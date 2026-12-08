"""팔로워 100명 기념 짤 (글자 없음). 기존 표정 emo_02(고마워)만 쓰고, 나머지는 코드로 그림.

Usage: python3 tools/ep_follow100.py  ->  posts/follow100.jpg
"""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from cutout import cutout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, S = 1080, 1350, 2           # draw at 2x, shrink at the end
BG = (232, 238, 251)
INK = (0, 0, 0)
PINK = (236, 161, 156)
CREAM = (254, 249, 216)
RED = (232, 72, 85)
FONT = "/home/claude/fonts/Gaegu-Bold.ttf"
if not os.path.exists(FONT):
    import urllib.request
    os.makedirs(os.path.dirname(FONT), exist_ok=True)
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/gaegu/Gaegu-Bold.ttf", FONT)

im = Image.new("RGB", (W * S, H * S), BG)
d = ImageDraw.Draw(im)
s = lambda v: round(v * S)

# floor
d.ellipse((s(-200), s(1120), s(1280), s(1600)), fill=(214, 223, 244))

# confetti
random.seed(7)
cols = [PINK, (255, 206, 84), (120, 196, 240), (150, 214, 150), RED]
for _ in range(46):
    x, y = random.randint(40, 1040), random.randint(40, 1100)
    if 150 < x < 930 and 120 < y < 470:   # keep the card clear
        continue
    c = random.choice(cols)
    if random.random() < 0.5:
        r = random.randint(7, 11)
        d.ellipse((s(x - r), s(y - r), s(x + r), s(y + r)), fill=c)
    else:
        a = random.uniform(0, math.pi)
        dx, dy = 16 * math.cos(a), 16 * math.sin(a)
        d.line((s(x - dx), s(y - dy), s(x + dx), s(y + dy)), fill=c, width=s(9))

# notification card
cx0, cy0, cx1, cy1 = 170, 140, 910, 450
d.rounded_rectangle((s(cx0 + 10), s(cy0 + 14), s(cx1 + 10), s(cy1 + 14)), s(70), fill=(205, 214, 238))
d.rounded_rectangle((s(cx0), s(cy0), s(cx1), s(cy1)), s(70), fill="white", outline=INK, width=s(7))
# person icon in a pink circle
px, py, pr = 330, 295, 92
d.ellipse((s(px - pr), s(py - pr), s(px + pr), s(py + pr)), fill=PINK, outline=INK, width=s(7))
d.ellipse((s(px - 30), s(py - 58), s(px + 30), s(py + 2)), fill="white", outline=INK, width=s(6))
d.chord((s(px - 56), s(py + 8), s(px + 56), s(py + 112)), 180, 360, fill="white", outline=INK, width=s(6))
d.line((s(px - 56), s(py + 60), s(px + 56), s(py + 60)), fill=INK, width=s(6))
# "100"
f = ImageFont.truetype(FONT, s(230))
d.text((s(470), s(300)), "100", font=f, fill=INK, anchor="lm")
# little hearts popping off the card
def heart(x, y, r, col):
    pts = []
    for i in range(80):
        t = i / 80 * 2 * math.pi
        hx = 16 * math.sin(t) ** 3
        hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((s(x + hx * r / 16), s(y + hy * r / 16)))
    d.polygon(pts, fill=col, outline=INK, width=s(5))
heart(905, 150, 46, RED)
heart(985, 245, 28, RED)
heart(150, 455, 30, RED)

# thank-you line under the card
ft = ImageFont.truetype(FONT, s(92))
d.text((s(W/2 + 5), s(548 + 5)), "팔로워 100명 감사합니다!", font=ft, fill=(205, 214, 238), anchor="mm")
d.text((s(W/2), s(548)), "팔로워 100명 감사합니다!", font=ft, fill=INK, anchor="mm")

# a few hearts around the bird
heart(190, 860, 40, RED)
heart(900, 800, 34, RED)
heart(930, 940, 24, RED)
heart(150, 1000, 24, RED)

# bird: emo_02 (thank you), standing in the middle
bird = cutout(os.path.join(ROOT, "assets/emotes/emo_02.png"), size=s(610))
bx = (W * S - bird.width) // 2 + s(40)
by = s(1255) - bird.height
shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
ImageDraw.Draw(shadow).ellipse((bx + s(110), s(1225), bx + s(460), s(1275)), fill=(150, 160, 190, 110))
im = Image.alpha_composite(im.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(s(6))))
im.alpha_composite(bird, (bx, by))

im = im.convert("RGB").resize((W, H), Image.LANCZOS)
raw = os.path.join(ROOT, "posts/follow100_raw.png")
out = os.path.join(ROOT, "posts/follow100.jpg")
im.save(raw)
subprocess.run([sys.executable, os.path.join(ROOT, "tools/watermark.py"), raw, out], check=True)
os.remove(raw)
