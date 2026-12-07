"""Render scene.html through Chrome at 4K; emit the 4K master and a 1080 upload copy."""
import os, sys, json, re, subprocess
from playwright.sync_api import sync_playwright

OUT4K, OUT1080, AUDIO = sys.argv[1], sys.argv[2], sys.argv[3]
T = json.loads(re.sub(r"^window\.T=|;\s*$", "", open("timings.js").read().strip()))
DUR, FPS = T["duration"], 30
N = int(round(DUR * FPS))

cmd = ["ffmpeg","-y","-loglevel","error",
       "-f","image2pipe","-vcodec","png","-r",str(FPS),"-i","-",
       "-i",AUDIO,
       "-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","17",
       "-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest",
       "-movflags","+faststart", OUT4K,
       "-map","0:v","-map","1:a","-vf","scale=1080:1920","-c:v","libx264","-preset","medium",
       "-crf","23","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-ar","48000","-shortest",
       "-movflags","+faststart", OUT1080]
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
ff.stdin.close()
rc = ff.wait()
print("ffmpeg exit", rc)
