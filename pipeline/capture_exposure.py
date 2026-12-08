#!/usr/bin/env python3
"""Render the Foresee Exposure template with a verified narration track."""

import argparse
from array import array
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile


WIDTH, HEIGHT, FPS = 1080, 1920, 30
AUDIO_RATE = 48000
PNG_IHDR = b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR"

READ_TEMPLATE = """async () => {
    if (!window.FORESEE_READY) throw new Error(window.FORESEE_ERROR);
    await document.fonts.ready;
    const logos = [...document.querySelectorAll("img[data-logo]")];
    if (!logos.length) throw new Error("Missing Foresee wordmark");
    await Promise.all(logos.map(logo => logo.decode()));
    const config = window.foreseeRender;
    const frame = document.getElementById("stage").getBoundingClientRect();
    return {
        width: config.width, height: config.height, fps: config.fps,
        duration: config.duration, externalConfig: config.externalConfig,
        scenes: config.sceneStarts, captions: config.captionStarts,
        frame: [frame.x, frame.y, frame.width, frame.height],
        scale: window.devicePixelRatio,
    };
}"""

CHECK_FRAME = """time => {
    const shot = window.seek(time);
    return {scene: shot.scene, issues: window.foreseeRender.checkLayout()};
}"""


def read_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, default=Path(__file__).with_name("exposure.html"))
    parser.add_argument("--narration", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--chromium", type=Path, help="Use an installed Chromium or Chrome executable")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="FFmpeg executable (default: ffmpeg on PATH)")
    return parser.parse_args()


def read_timeline(page, template):
    page.goto(template.as_uri(), wait_until="load", timeout=20000)
    page.wait_for_function(
        "window.FORESEE_READY === true || typeof window.FORESEE_ERROR === 'string'",
        timeout=10000,
    )
    config = page.evaluate(READ_TEMPLATE)
    if not config["externalConfig"]:
        raise ValueError("The template did not load external demo data from timings.js")
    if (config["width"], config["height"], config["fps"]) != (WIDTH, HEIGHT, FPS):
        raise ValueError("The template must declare 1080 × 1920 at 30 fps")
    if config["frame"] != [0, 0, WIDTH, HEIGHT] or config["scale"] != 1:
        raise ValueError("The template stage must fill the output canvas at device scale 1")
    if not config["captions"]:
        raise ValueError("The narrated export requires at least one on-screen caption")
    count = round(config["duration"] * FPS)
    if not 1 <= count <= 90 * FPS:
        raise ValueError("The template duration must be between one frame and 90 seconds")
    return count, config["scenes"], config["captions"]


def seek_checked(page, seconds):
    shot = page.evaluate(CHECK_FRAME, seconds)
    if shot["issues"]:
        details = ", ".join(shot["issues"])
        raise ValueError(f"Layout at {seconds:.3f}s in {shot['scene']}: {details}")


def preflight_layout(page, seconds, scenes, captions):
    for start, end in zip(scenes, [*scenes[1:], seconds]):
        for time in (start, min(start + 0.17, end), (start + end) / 2, end - 1 / FPS):
            seek_checked(page, max(start, time))
    for start in captions:
        seek_checked(page, start)


def verify_narration(ffmpeg, path, seconds):
    decoded = subprocess.run(
        [
            ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", str(path),
            "-map", "0:a:0", "-t", f"{seconds + 2 / FPS:.6f}",
            "-ac", "1", "-ar", str(AUDIO_RATE), "-f", "s16le", "pipe:1",
        ],
        capture_output=True,
    )
    if decoded.returncode:
        raise ValueError(f"Narration does not decode: {decoded.stderr.decode(errors='replace').strip()}")
    audio = array("h", decoded.stdout)
    if sys.byteorder != "little":
        audio.byteswap()
    if not audio or max(max(audio), -min(audio)) < 32:
        raise ValueError("Narration is empty or too quiet to verify")
    if len(audio) / AUDIO_RATE > seconds + 1 / FPS:
        raise ValueError("Narration extends past the video")


def render_frames(page, ffmpeg, narration, output, count):
    command = [
        ffmpeg, "-nostdin", "-v", "error", "-xerror",
        "-framerate", str(FPS), "-f", "image2pipe", "-c:v", "png", "-i", "pipe:0",
        "-i", str(narration), "-map", "0:v:0", "-map", "1:a:0",
        "-vf",
        "scale=out_color_matrix=bt709,setsar=1,"
        "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
        "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-colorspace", "bt709", "-c:a", "aac", "-ac", "1",
        "-ar", str(AUDIO_RATE), "-b:a", "128k", "-af", "apad",
        "-t", f"{count / FPS:.6f}", "-movflags", "+faststart", str(output),
    ]
    error_path = output.with_name("encoder.log")
    with error_path.open("wb") as errors, subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=errors
    ) as encoder:
        try:
            for index in range(count):
                seek_checked(page, index / FPS)
                frame = page.screenshot(type="png", scale="css", timeout=10000)
                if not frame.startswith(PNG_IHDR) or struct.unpack_from(">II", frame, 16) != (WIDTH, HEIGHT):
                    raise ValueError(f"Wrong screenshot geometry at frame {index + 1}")
                encoder.stdin.write(frame)
            encoder.stdin.close()
        except BrokenPipeError as error:
            encoder.wait()
            raise RuntimeError(f"FFmpeg stopped accepting frames: {error_path.read_text().strip()}") from error
        except BaseException:
            encoder.kill()
            raise
        if encoder.wait():
            raise RuntimeError(f"FFmpeg encoding failed: {error_path.read_text().strip()}")


def main():
    args = read_args()
    from playwright.sync_api import sync_playwright

    template = args.template.resolve(strict=True)
    narration = args.narration.resolve(strict=True)
    output = args.output.resolve()
    ffmpeg = shutil.which(args.ffmpeg)
    if ffmpeg is None:
        raise FileNotFoundError(f"FFmpeg executable is unavailable: {args.ffmpeg}")
    if output.suffix.lower() != ".mp4" or output in (template, narration):
        raise ValueError("Choose a separate MP4 output path")

    launch_options = {"headless": True}
    if args.chromium is not None:
        launch_options["executable_path"] = str(args.chromium.resolve(strict=True))
    with tempfile.TemporaryDirectory(prefix=".foresee-render-", dir=output.parent) as work:
        encoded = Path(work) / "foresee.mp4"
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(**launch_options)
            try:
                page = browser.new_page(
                    viewport={"width": WIDTH, "height": HEIGHT},
                    device_scale_factor=1,
                    reduced_motion="no-preference",
                )
                count, scenes, captions = read_timeline(page, template)
                preflight_layout(page, count / FPS, scenes, captions)
                verify_narration(ffmpeg, narration, count / FPS)
                render_frames(page, ffmpeg, narration, encoded, count)
            finally:
                browser.close()
        subprocess.run(
            [
                ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", str(encoded),
                "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-",
            ],
            check=True,
        )
        os.replace(encoded, output)
    print(f"Verified {count} frames with narration at {WIDTH} × {HEIGHT}, {FPS} fps")
    print(output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Exposure render failed: {error}") from error
