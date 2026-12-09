"""Create the Foresee Exposure product film from local, authentic demo captures."""

import argparse
from functools import lru_cache
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1080, 1920
FPS = 30
DEFAULT_TIMELINE = (0, 5.58, 12.10, 19.18, 21)
FONT_PAIRS = (
    (("/System/Library/Fonts/HelveticaNeue.ttc", 0), ("/System/Library/Fonts/HelveticaNeue.ttc", 1)),
    (("/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf", 0),
     ("/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf", 0)),
    (("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 0),
     ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 0)),
    (("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0),
     ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0)),
)
DEFAULT_COPY = (
    ("EXPOSURE OVERVIEW", "What can the", "internet reach?",
     "Start with the gateway", "the assessment found."),
    ("EVIDENCE TRAIL", "HTTPS", "answered.",
     "The external assessment", "recorded HTTPS on TCP 443."),
    ("ANALYST REVIEW", "Evidence in.", "Decision next.",
     "Platform Security reviews", "the recommended access restriction."),
)
DEFAULT_CLOSE = "Evidence your team can act on."


def find_ffmpeg():
    named = os.environ.get("FORESEE_FFMPEG")
    if named:
        resolved = shutil.which(named)
        if not resolved:
            raise OSError("FORESEE_FFMPEG must name an executable FFmpeg")
        return resolved
    system = shutil.which("ffmpeg")
    if system:
        return system
    try:
        import imageio_ffmpeg
        bundled = shutil.which(imageio_ffmpeg.get_ffmpeg_exe())
        if bundled:
            return bundled
    except (ImportError, RuntimeError):
        pass
    raise OSError("Install FFmpeg or set FORESEE_FFMPEG to its executable path")


def choose_fonts(regular, bold):
    default = next((pair for pair in FONT_PAIRS if all(Path(path).is_file() for path, _ in pair)), None)
    regular = regular or os.environ.get("FORESEE_REGULAR_FONT")
    bold = bold or os.environ.get("FORESEE_BOLD_FONT")
    requested = tuple((name, 0) if name else default[i] if default else None for i, name in enumerate((regular, bold)))
    if any(font is None or not Path(font[0]).is_file() for font in requested):
        raise OSError("Install Liberation Sans or pass both --regular-font and --bold-font")
    return requested


@lru_cache
def load_font(spec, size):
    path, index = spec
    return ImageFont.truetype(path, size, index=index)


def read_config(path):
    if path is None:
        return DEFAULT_COPY, DEFAULT_CLOSE, DEFAULT_TIMELINE
    config = json.loads(path.read_text())
    if not isinstance(config, dict) or set(config) - {"chapters", "closing_line", "times"}:
        raise ValueError("Config must contain only chapters, closing_line or times")
    chapters = config.get("chapters", DEFAULT_COPY)
    if not isinstance(chapters, (list, tuple)) or len(chapters) != 3:
        raise ValueError("Supply three chapters with label, two headline lines and two caption lines per chapter")
    for chapter in chapters:
        if not isinstance(chapter, (list, tuple)) or len(chapter) != 5:
            raise ValueError("Each chapter needs five text lines")
    times = config.get("times", DEFAULT_TIMELINE[1:])
    if (not isinstance(times, (list, tuple)) or len(times) != 4
            or not all(type(value) in (int, float) and math.isfinite(value) for value in times)):
        raise ValueError("Supply four numeric times for Evidence, Review, Close and End")
    timeline = (0, *times)
    phase_durations = tuple(b - a for a, b in zip(timeline, timeline[1:]))
    if any(length < min_length for length, min_length in zip(phase_durations, (2.5, 2.5, 2.5, 1.25))) or timeline[-1] > 90:
        raise ValueError("Use at least 2.5 seconds per chapter and 1.25 seconds for the close. Total is at most 90 seconds")
    return chapters, config.get("closing_line", DEFAULT_CLOSE), timeline


def remap_time(t, playback, native):
    if playback == native:
        return t
    for segment, (start, end) in enumerate(zip(playback, playback[1:])):
        if t < end:
            return mix(native[segment], native[segment + 1], (t - start) / (end - start))
    return native[-1]


def mix(a, b, t):
    return a + (b - a) * t


def clamp(value, minimum=0, maximum=1):
    return max(minimum, min(maximum, value))


def ease(t, start, end):
    p = clamp((t - start) / (end - start))
    return p * p * (3 - 2 * p)


def join(a, b, t):
    return tuple(mix(x, y, t) for x, y in zip(a, b))


def make_backdrop():
    texture = Image.new("RGB", (270, 480))
    pixels = []
    for y in range(texture.height):
        for x in range(texture.width):
            center = math.exp(-(((x - 157) / 128) ** 2 + ((y - 225) / 126) ** 2))
            top = math.exp(-(((x - 98) / 170) ** 2 + ((y + 30) / 110) ** 2))
            floor = math.exp(-(((x - 100) / 147) ** 2 + ((y - 350) / 21) ** 2)) * .45
            pixels.append(tuple(
                round(base + glow * center + cap * top + glow * floor)
                for base, glow, cap in [(4, 16, 9), (8, 31, 17), (16, 52, 28)]
            ))
    texture.putdata(pixels)
    return texture.resize((WIDTH, HEIGHT), Image.Resampling.BICUBIC)


def load_capture(capture_dir, name, expected_size):
    with Image.open(capture_dir / name) as image:
        if image.format != "PNG" or image.size != expected_size:
            raise ValueError(f"{name} needs an authentic Foresee demo PNG at {expected_size[0]} × {expected_size[1]}")
        rgb = image.convert("RGB")
        if all(high - low < 32 for low, high in rgb.getextrema()):
            raise ValueError(f"{name} is blank or incomplete")
        return rgb


def read_row(capture_dir):
    coords = json.loads((capture_dir / "coords.json").read_text())
    if not isinstance(coords, dict) or coords.get("pixelRatio") != 2:
        raise ValueError("Capture coordinates need pixelRatio: 2")
    row = coords.get("rowBounds")
    if not isinstance(row, dict) or not all(
        type(row.get(key)) in (int, float) and math.isfinite(row[key]) for key in ("x", "y", "width", "height")
    ):
        raise ValueError("Capture coordinates need a numeric rowBounds")
    if not (
        0 <= row["x"] <= 1440 - row["width"]
        and 0 <= row["y"] <= 900 - row["height"]
        and row["height"] > 6 and row["width"] >= 217
    ):
        raise ValueError("Captured asset row is outside the aligned 1440 × 900 viewport")
    return row


def get_logo(overview):
    # The capture contains the same Foresee wordmark displayed in the app.
    region = overview.crop((24, 16, 350, 106)).convert("RGBA")
    pixels = []
    for r, g, b, _ in region.getdata():
        brightness = max(r, g, b)
        alpha = round(255 * clamp((brightness - 15) / 72))
        pixels.append((r, g, b, alpha))
    region.putdata(pixels)
    bounds = region.getbbox()
    if bounds is None:
        raise ValueError("Capture is missing the visible Foresee wordmark")
    trimmed = region.crop(bounds)
    return trimmed.resize((430, round(trimmed.height * 430 / trimmed.width)), Image.Resampling.LANCZOS)


def prepare_chapters(logo, values, close_text, fonts):
    def write(draw, x, y, text, size, fill, font_index=0, right=984, bottom=None):
        if not isinstance(text, str) or not text.strip() or any(ord(char) < 32 for char in text):
            raise ValueError("On-screen copy must be a single, non-empty text line")
        font = load_font(fonts[font_index], size)
        left, top, end, base = font.getbbox(text, anchor="lt")
        if x + left < 0 or x + end > right or y + top < 0 or (bottom and y + base > bottom):
            raise ValueError(f"On-screen copy will clip. Shorten: {text!r}")
        draw.text((x, y), text, fill=fill, font=font, anchor="lt")

    chapters = []
    mini_logo = logo.resize((208, round(logo.height * 208 / logo.width)), Image.Resampling.LANCZOS)
    for step, first, second, line_a, line_b in values:
        top = Image.new("RGBA", (1080, 510))
        top.paste(mini_logo, (86, 120), mini_logo)
        d = ImageDraw.Draw(top)
        d.ellipse((809, 142, 819, 152), fill="#83b8fc")
        write(d, 834, 137, "DEMO DATA", 22, "#d3deee", 1, bottom=170)
        write(d, 85, 247, step, 25, "#9bc9ff", 1, bottom=285)
        write(d, 79, 298, first, 94, "#f0f6ff", 1, bottom=396)
        write(d, 79, 400, second, 94, "#a7cfff", 1, bottom=510)

        lower = Image.new("RGBA", (1080, 118))
        d = ImageDraw.Draw(lower)
        d.rounded_rectangle((87, 4, 90, 99), radius=2, fill="#88bbff")
        write(d, 116, 6, line_a, 36, "#e0edfd", right=898, bottom=52)
        write(d, 116, 54, line_b, 36, "#e0edfd", right=898, bottom=104)
        chapters.append((top, lower))

    end = Image.new("RGBA", (1080, 375))
    end.paste(logo, (85, 35), logo)
    d = ImageDraw.Draw(end)
    d.line((87, 180, 975, 180), fill="#416082", width=2)
    write(d, 82, 217, close_text, 49, "#e6f1ff", 1, bottom=280)
    write(d, 86, 288, "foresee.clairsights.com", 32, "#9dbce1", bottom=340)
    return chapters, end


def paint(canvas, layer, offset, opacity=1):
    if opacity <= 0:
        return
    if opacity < .999:
        mask = layer.getchannel("A").point(lambda alpha: round(alpha * opacity))
    else:
        mask = layer.getchannel("A")
    canvas.paste(layer, offset, mask)


def make_crop(image, width, height, camera):
    cx, cy, span = camera
    span = min(span, image.width, image.height * width / height)
    scale = width / span
    left = clamp(cx - span / 2, 0, image.width - span)
    vertical = height / scale
    top = clamp(cy - vertical / 2, 0, image.height - vertical)
    crop = image.transform(
        (width, height), Image.Transform.AFFINE,
        (1 / scale, 0, left, 0, 1 / scale, top),
        resample=Image.Resampling.BICUBIC,
    )
    return crop, scale, left, top


class Film:
    def __init__(self, capture_dir, chapters, close_text, fonts, timeline):
        self.overview = load_capture(capture_dir, "assets.png", (2880, 1800))
        self.detail = load_capture(capture_dir, "evidence.png", (2880, 1800))
        self.review = load_capture(capture_dir, "drawer.png", (1152, 1800))
        if self.overview.tobytes() == self.detail.tobytes():
            raise ValueError("The asset-list capture and the open-drawer capture are identical")
        self.row = read_row(capture_dir)
        self.timeline = timeline
        self.chapters, self.end = prepare_chapters(get_logo(self.overview), chapters, close_text, fonts)
        self.backdrop = make_backdrop()
        self.masks = {}

    def panel_mask(self, width, height):
        size = width, height
        mask = self.masks.get(size)
        if mask is None:
            mask = Image.new("L", size, 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - 1, height - 1), radius=22, fill=255)
            if len(self.masks) >= 20:
                self.masks.clear()
            self.masks[size] = mask
        return mask

    def render(self, t):
        t = remap_time(t, self.timeline, DEFAULT_TIMELINE)
        canvas = self.backdrop.copy()
        enter = ease(t, 0, 1.15)
        push = ease(t, 2.02, 5.55)
        open_drawer = ease(t, 5.04, 5.92)
        pan_down = ease(t, 11.62, 12.84)
        finish = ease(t, 18.45, 19.18)
        dim = join((62, 632 + (1 - enter) * 59, 954, 598), (57, 559, 946, 872), push)
        target = (49, 542, 963, 956)
        x, y, width, height = map(round, join(dim, target, open_drawer))
        framew, frameh = width - 16, height - 16

        if finish < 1:
            camera = join((1440, 895, 2870), (1140, 793, 1420), push)
            if open_drawer < 1:
                viewport, scl, cropx, cropy = make_crop(self.overview, framew, frameh, camera)
                selected = ease(t, 2.80, 3.46) * (1 - open_drawer)
                if selected > .02:
                    self.mark_selection(viewport, t, scl, cropx, cropy, selected)

            if open_drawer > 0 and pan_down < 1:
                camera = join((2312, 522, 1158), (2268, 611, 1062), ease(t, 6.15, 11.35))
                detail, *_ = make_crop(self.detail, framew, frameh, camera)
                viewport = detail if open_drawer >= 1 else Image.blend(viewport, detail, open_drawer)

            if pan_down > 0:
                camera = join((530, 780, 1045), (515, 850, 1000), ease(t, 12.40, 17.50))
                finding, *_ = make_crop(self.review, framew, frameh, camera)
                viewport = finding if pan_down >= 1 else Image.blend(viewport, finding, pan_down)

            product = Image.new("RGBA", (width, height))
            d = ImageDraw.Draw(product)
            d.rounded_rectangle((0, 0, width - 1, height - 1), radius=31, fill="#0d1b2a", outline="#6486ae", width=2)
            d.rounded_rectangle((4, 4, width - 5, height - 5), radius=26, outline="#3d526b", width=1)
            product.paste(viewport, (8, 8), self.panel_mask(framew, frameh))
            angle = mix(5, 0, push)
            if angle > .02:
                rotated = product.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
                x -= (rotated.width - width) // 2
                y -= (rotated.height - height) // 2
                product = rotated

            paint(canvas, product, (x, y), (.82 + .18 * enter) * (1 - finish))

        phase = 2 if t >= 12.10 else 1 if t >= 5.58 else 0
        starts = (0, 5.58, 12.10)
        text_enter = .8 + .2 * ease(t, starts[phase], starts[phase] + .32)
        paint(canvas, self.chapters[phase][0], (0, round(8 * (1 - text_enter))), text_enter * (1 - finish))
        paint(canvas, self.chapters[phase][1], (0, 1538), text_enter * (1 - ease(t, 17.96, 18.45)))
        paint(canvas, self.end, (0, round(732 + (1 - finish) * 20)), finish)
        return canvas

    def mark_selection(self, image, t, scale, left, top, intensity):
        row = self.row
        ratio = 2
        x = ((row["x"] + 8) * ratio - left) * scale
        y = ((row["y"] + 3) * ratio - top) * scale
        width = 209 * ratio * scale
        height = (row["height"] - 6) * ratio * scale
        d = ImageDraw.Draw(image)
        outline = tuple(round(mix(a, b, intensity)) for a, b in zip((30, 67, 102), (144, 194, 255)))
        d.rounded_rectangle((x, y, x + width, y + height), radius=7, outline=outline, width=2)
        opacity = ease(t, 3.37, 3.65) * (1 - ease(t, 4.94, 5.31))
        if opacity > .05:
            arrive = ease(t, 3.49, 4.59)
            px = x + width * .74 + (1 - arrive) * 72
            py = y + height * .52 + (1 - arrive) * 86
            d.polygon([(px, py), (px + 17, py + 16), (px + 9, py + 18), (px + 5, py + 24)],
                      fill="#e4f0ff", outline="#132339", width=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stills", action="store_true", help="Validate and write the five-frame review sheet only")
    parser.add_argument("--captures", type=Path, default=ROOT, help="Directory with the four Foresee demo capture inputs")
    parser.add_argument("--config", type=Path, help="Optional JSON with chapter copy and timing adjustments")
    parser.add_argument("--regular-font", help="Regular font file, or use FORESEE_REGULAR_FONT")
    parser.add_argument("--bold-font", help="Bold font file, or use FORESEE_BOLD_FONT")
    parser.add_argument("--output", type=Path, help="MP4 path. Defaults to the capture directory")
    args = parser.parse_args()
    chapters, close_text, timeline = read_config(args.config)
    font_pair = choose_fonts(args.regular_font, args.bold_font)
    film = Film(args.captures, chapters, close_text, font_pair, timeline)
    output = (args.output or args.captures / "foresee-console-film-picture.mp4").resolve()
    if output.suffix.lower() != ".mp4" or not output.parent.is_dir():
        raise ValueError("Choose an .mp4 output path in an existing directory")
    times = (0.92, 4.12, 8.85, 15.40, 19.82)
    proof = Image.new("RGB", (5 * 250, 444))
    for i, t in enumerate(times):
        playback = remap_time(t, DEFAULT_TIMELINE, timeline)
        still = film.render(playback).resize((250, 444), Image.Resampling.LANCZOS)
        proof.paste(still, (250 * i, 0))
    review_path = output.with_name("foresee-console-film-review.jpg")
    proof.save(review_path, quality=92, subsampling=0)
    if args.stills:
        print(review_path)
        return
    ffmpeg = find_ffmpeg()
    frames = round(timeline[-1] * FPS)
    encoded = output.with_name(output.stem + ".encoding.mp4")
    command = [
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{WIDTH}x{HEIGHT}",
        "-framerate", str(FPS), "-i", "pipe:0", "-an",
        "-vf", "scale=out_color_matrix=bt709,setsar=1",
        "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-preset", "veryfast", "-crf", "17", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-colorspace", "bt709", "-movflags", "+faststart", str(encoded),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        try:
            for index in range(frames):
                encoder.stdin.write(film.render(index / FPS).tobytes())
                if index % 120 == 0:
                    print(f"Rendered {index}/{frames} frames", flush=True)
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("FFmpeg refused the video stream")
        except BaseException:
            if encoder.poll() is None:
                encoder.kill()
            encoded.unlink(missing_ok=True)
            raise
    os.replace(encoded, output)
    print(output, flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Foresee film failed: {error}")
