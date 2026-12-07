"""Render scene.html through Chrome at 4K and mux the narration."""
import os, sys, json, re, subprocess
from playwright.sync_api import sync_playwright

OUT   = sys.argv[1] if len(sys.argv) > 1 else "foresee-01-4k.mp4"
AUDIO = sys.argv[2] if len(sys.argv) > 2 else None

T = json.loads(re.sub(r"^window\.T=|;\s*$", "", open("timings.js").read().strip()))
DUR, FPS = T["duration"], 30
N = int(round(DUR * FPS))

cmd = ["ffmpeg","-y","-loglevel","error",
       "-f","image2pipe","-vcodec","png","-r",str(FPS),"-i","-"]
if AUDIO:
    cmd += ["-i", AUDIO, "-c:a","aac","-b:a","192k","-ar","48000","-shortest"]
cmd += ["-c:v","libx264","-preset","medium","-crf","17",
        "-pix_fmt","yuv420p","-movflags","+faststart", OUT]
ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome",
        args=["--no-sandbox","--disable-dev-shm-usage","--force-color-profile=srgb",
              "--hide-scrollbars","--font-render-hinting=none","--disable-lcd-text"])
    pg = b.new_page(viewport={"width":1080,"height":1920}, device_scale_factor=2)
    pg.goto("file://"+os.path.abspath("scene.html"), wait_until="networkidle")
    pg.wait_for_timeout(600)
    for i in range(N):
        pg.evaluate("t => window.seek(t)", i/FPS)
        ff.stdin.write(pg.screenshot(type="png"))
        if i % 150 == 0: print(f"  {i}/{N}", flush=True)
    b.close()
ff.stdin.close(); ff.wait()
print("encoded", OUT)
