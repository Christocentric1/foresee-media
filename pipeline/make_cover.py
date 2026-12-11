"""Make a catchy 1080x1920 cover for a Foresee video.

python3 -I make_cover.py out.png "PILL TEXT" "LINE 1" "LINE 2" "HIGHLIGHT LINE" "kicker line"
Key text sits inside the centre 1080x1080 so square/4:5 grid crops still read.
"""
import sys, math, random, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
OUT, PILL, L1, L2, HL, KICK = sys.argv[1:7]
W, H = 1080, 1920
here = os.path.dirname(os.path.abspath(__file__))
F = lambda n, s: ImageFont.truetype(f"/usr/share/fonts/opentype/inter/{n}.otf", s)
bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip((10, 22, 48), (4, 9, 20))))
# subtle grid
for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(18, 34, 62))
for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(18, 34, 62))
# identity graph: hub + nodes, one flagged red
random.seed(7)
hub = (540, 560); nodes = []
for i in range(9):
    a = -math.pi / 2 + i * 2 * math.pi / 9; r = 300 + (i % 2) * 40
    nodes.append((hub[0] + r * math.cos(a), hub[1] + r * 0.72 * math.sin(a)))
flag = nodes[2]
glow = Image.new("RGB", (W, H)); gd = ImageDraw.Draw(glow)
gd.ellipse((flag[0]-170, flag[1]-170, flag[0]+170, flag[1]+170), fill=(255, 40, 60))
gd.ellipse((hub[0]-200, hub[1]-200, hub[0]+200, hub[1]+200), fill=(30, 110, 230))
bg = ImageChops.add(bg, glow.filter(ImageFilter.GaussianBlur(90)).point(lambda v: int(v * 0.5)))
d = ImageDraw.Draw(bg)
for n in nodes:
    col = (255, 70, 90) if n is flag else (70, 140, 230)
    d.line([hub, n], fill=col, width=5 if n is flag else 3)
for n in nodes:
    r = 34 if n is flag else 24; col = (255, 70, 90) if n is flag else (90, 160, 240)
    hexp = [(n[0] + r * math.cos(math.pi/6 + k*math.pi/3), n[1] + r * math.sin(math.pi/6 + k*math.pi/3)) for k in range(6)]
    d.polygon(hexp, fill=(10, 20, 40), outline=col, width=5)
d.ellipse((hub[0]-46, hub[1]-46, hub[0]+46, hub[1]+46), fill=(12, 26, 52), outline=(90, 170, 255), width=6)
icon = Image.open(os.path.join(here, "logo-icon.png")).convert("RGBA").resize((56, 56), Image.LANCZOS)
bg.paste(icon, (hub[0]-28, hub[1]-28), icon)
# darken text band
shade = Image.new("L", (W, H)); sd = ImageDraw.Draw(shade)
for y in range(H):
    a = 200 if 860 < y < 1560 else max(0, 200 - abs(y - (860 if y <= 860 else 1560)) * 2)
    sd.line([(0, y), (W, y)], fill=a)
bg = Image.composite(Image.new("RGB", (W, H), (5, 11, 24)), bg, shade); d = ImageDraw.Draw(bg)
def fit(t, name, size, maxw):
    while d.textlength(t, font=F(name, size)) > maxw: size -= 4
    return F(name, size)
def ct(y, t, f, fill):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=fill)
# pill
f = F("Inter-ExtraBold", 40); tw = d.textlength(PILL, font=f); px = (W - tw) / 2 - 34
d.rounded_rectangle((px, 210, px + tw + 68, 290), 40, fill=(225, 29, 52)); d.text((px + 34, 224), PILL, font=f, fill="white")
fb = fit(L1, "InterDisplay-Black", 150, 960); ct(890, L1, fb, "white")
fb2 = fit(L2, "InterDisplay-Black", 150, 960); ct(1050, L2, fb2, "white")
fh = fit(HL, "InterDisplay-Black", 120, 880); w = d.textlength(HL, font=fh); x = (W - w) / 2
d.rounded_rectangle((x - 34, 1240, x + w + 34, 1392), 26, fill=(46, 133, 222)); d.text((x, 1254), HL, font=fh, fill="white")
ct(1430, KICK, fit(KICK, "InterDisplay-ExtraBold", 76, 900), (160, 205, 255))
logo = Image.open(os.path.join(here, "logo-full.png")); lw = 330
logo = logo.resize((lw, int(lw * logo.height / logo.width)), Image.LANCZOS)
pw, ph = lw + 56, logo.height + 40; ppx = (W - pw) // 2; ppy = 1650
m = Image.new("L", (pw, ph)); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw-1, ph-1), 22, fill=255)
bg.paste((255, 255, 255), (ppx, ppy), m); bg.paste(logo, (ppx + 28, ppy + 20), logo)
bg.save(OUT); print(OUT)
