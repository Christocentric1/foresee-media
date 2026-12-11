"""Finish a HeyGen render for posting: lay the ElevenLabs narration over it, duck
HeyGen's music bed, replace the last seconds with the Foresee end card, and run QA.

Usage:
    python3 -I finish_heygen.py heygen.mp4 narration.mp3 out.mp4 [endcard_start_s] [cover.png]

cover.png (from make_cover.py) is shown full-frame for the first 0.8 s and fades
out, so every platform's thumbnail (Buffer thumbnailOffset 300) is the cover.

narration.mp3 may be "-" to keep HeyGen's own audio (used when HeyGen narrated).
endcard_start_s defaults to 4.2 s before the end of the video.
Prints QA results; exits non-zero if the output fails decode or contains no audio.
"""
import sys, subprocess, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, VOICE, OUT = sys.argv[1:4]
probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams",
                                   "-show_format", SRC], capture_output=True, text=True).stdout)
vs = next(s for s in probe["streams"] if s["codec_type"] == "video")
W, H = int(vs["width"]), int(vs["height"])
DUR = float(probe["format"]["duration"])
EC = float(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != "-" else max(0.0, DUR - 4.2)
COVER = sys.argv[5] if len(sys.argv) > 5 else None
here = os.path.dirname(os.path.abspath(__file__))

# ---- end card at the video's own resolution ----
s = W / 720
bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip((12, 27, 44), (9, 30, 70))))
g = Image.new("RGB", (W, H)); ImageDraw.Draw(g).ellipse((int(60*s), int(300*s), int(660*s), int(900*s)), fill=(46, 133, 222))
bg = Image.blend(bg, g.filter(ImageFilter.GaussianBlur(160 * s)), 0.35); d = ImageDraw.Draw(bg)
logo = Image.open(os.path.join(here, "logo-full.png")); lw = int(440 * s)
logo = logo.resize((lw, int(lw * logo.height / logo.width)), Image.LANCZOS)
pw, ph = lw + int(80*s), logo.height + int(64*s); px, py = (W - pw)//2, int(430*s)
m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw-1, ph-1), int(26*s), fill=255)
bg.paste((255, 255, 255), (px, py), m); bg.paste(logo, (px + int(40*s), py + int(32*s)), logo)
F = lambda w, z: ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", int(z * s))
def ct(y, txt, f, c):
    d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=c)
y0 = py + ph
d.rounded_rectangle((W//2 - int(60*s), y0 + int(44*s), W//2 + int(60*s), y0 + int(50*s)), int(3*s), fill=(46, 133, 222))
ct(y0 + int(80*s), "Detect. Investigate. Stay in control.", F("SemiBold", 34), (255, 255, 255))
ct(y0 + int(138*s), "AGENTIC SOC  ·  12 MODULES  ·  ONE CONSOLE", F("Medium", 19), (140, 180, 230))
ct(int(1040*s), "foresee.clairsights.com", F("SemiBold", 28), (96, 165, 250))
ct(int(1084*s), "a product of ClairSights", F("Regular", 22), (170, 185, 205))
bg.save("/tmp/endcard.png")

# ---- composite ----
vf = (f"[1:v]format=rgba,fade=in:st={EC}:d=0.45:alpha=1[ec];"
      f"[0:v][ec]overlay=enable='gte(t,{EC})':shortest=1[v0]")
if COVER:
    Image.open(COVER).convert("RGB").resize((W, H), Image.LANCZOS).save("/tmp/cover_sized.png")
    vf += (";[CV:v]format=rgba,fade=out:st=0.55:d=0.25:alpha=1[cv];"
           "[v0][cv]overlay=enable='lt(t,0.8)',format=yuv420p[v]")
else:
    vf += ";[v0]format=yuv420p[v]"
if VOICE != "-":
    inputs = ["-i", SRC, "-loop", "1", "-t", f"{DUR}", "-i", "/tmp/endcard.png", "-i", VOICE]
    cv_idx = 3
    af = "[0:a]volume=0.22[m];[2:a]volume=1.0[vo];[vo][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    hasaud = any(s_["codec_type"] == "audio" for s_ in probe["streams"])
    if not hasaud:
        af = "[2:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
else:
    inputs = ["-i", SRC, "-loop", "1", "-t", f"{DUR}", "-i", "/tmp/endcard.png"]
    af = "[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    cv_idx = 2
if COVER:
    inputs += ["-loop", "1", "-t", "1", "-i", "/tmp/cover_sized.png"]
    vf = vf.replace("[CV:v]", f"[{cv_idx}:v]")
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", vf + ";" + af,
       "-map", "[v]", "-map", "[a]", "-t", f"{DUR}", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)

# ---- QA ----
err = subprocess.run(["ffmpeg", "-v", "error", "-i", OUT, "-f", "null", "-"], capture_output=True, text=True).stderr
size = os.path.getsize(OUT) / 1e6
for t in (0.5, DUR * 0.25, DUR * 0.5, DUR * 0.75, DUR - 1):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", OUT, "-frames:v", "1",
                    f"/tmp/qa_{t:.1f}.png"])
print(json.dumps({"out": OUT, "width": W, "height": H, "duration": round(DUR, 2), "endcard_from": EC,
                  "size_mb": round(size, 1), "decode_errors": err.strip()[:300],
                  "qa_frames": sorted(f for f in os.listdir("/tmp") if f.startswith("qa_"))}))
sys.exit(1 if err.strip() else 0)
