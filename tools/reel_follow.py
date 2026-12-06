"""Reel: 좋아요 누르면 생기는 일 — like/follow ask, sequel to the blanket reel.

Hook (first frame): "좋아요 누르면 / 생기는 일" over the blanket lump.
♥+1 -> a foot comes out, ♥+2 -> a wing comes out, "팔로우하면 이불 밖으로 나옴" + follow button tap -> out of the blanket, waving.
"""
import subprocess, math, sys, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from cutout import cutout

SRC = "assets/blanket"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/follow/reel_follow.mp4"
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
JUA = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", max(8, s))
GAEGU = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", 40)
random.seed(3)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def grad(top, bot):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(H):
        k = y / H; d.line([(0, y), (W, y)], fill=tuple(round(top[i] * (1 - k) + bot[i] * k) for i in range(3)) + (255,))
    return g

def bedroom(warm=False):
    g = grad((255, 226, 200), (250, 206, 176)) if warm else grad((176, 196, 226), (214, 222, 240))
    d = ImageDraw.Draw(g)
    for _ in range(18):   # falling snow dots instead of a window, so text and the follow button have room
        x, y = random.randint(40, W - 40), random.randint(120, 1380); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 255, 255, 180))
    d.rectangle([0, 1430, W, H], fill=(196, 170, 150) if not warm else (214, 176, 140))
    return g

BED, WARM = bedroom(), bedroom(True)
LUMP, FOOT, WING = cutout(f"{SRC}/b00.png", 640), cutout(f"{SRC}/b01.png", 690), cutout(f"{SRC}/b02.png", 760)
WAVE = cutout(f"{SRC}/f_wave.png", 720)

def text(fr, s, y, size, fill=(255, 255, 255), a=1.0, stroke=7, scale=1.0):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W // 2, y), s, font=JUA(round(size * scale)), fill=fill + (round(255 * a),), anchor="mm",
           stroke_width=stroke, stroke_fill=(40, 30, 30, round(255 * a)))
    fr.alpha_composite(lay)

def place(fr, im, x=0, y=0, scale=1.0, base=1500):
    if scale != 1.0: im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))))
    fr.alpha_composite(im, ((W - im.width) // 2 + round(x), base - im.height + round(y)))

def heart(d, cx, cy, r, fill):
    pts = []
    for i in range(60):
        a = 2 * math.pi * i / 60
        x = 16 * math.sin(a) ** 3; y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * r / 16, cy + y * r / 16))
    d.polygon(pts, fill=fill, outline=(40, 30, 30), width=6)

def like_pop(fr, t, n):
    s = back(t / 0.35)
    if s <= 0.01: return
    d = ImageDraw.Draw(fr)
    heart(d, 300, 560, 90 * s, (240, 80, 90))
    d.text((300 + 170 * s, 560), f"+{n}", font=JUA(round(110 * s)), fill=(240, 80, 90), anchor="mm", stroke_width=7, stroke_fill=(255, 255, 255))
    for k in range(6):   # little burst
        a = k * math.pi / 3; r = 150 + 60 * ease(t / 0.4)
        x, y = 300 + r * math.cos(a), 560 + r * math.sin(a)
        if t < 0.6: d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 190, 80))

def wobble(t, t0):  # small squash right after the swap
    k = max(0.0, 1 - (t - t0) / 0.4)
    return 1 + 0.06 * k * math.sin((t - t0) * 30)

def follow_button(fr, t):
    tapped = t > 1.2
    s = back(t / 0.35)
    w, h = round(420 * s), round(120 * s)
    cx, cy = W // 2, 640
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], radius=round(24 * s),
                        fill=(225, 228, 234) if tapped else (0, 149, 246))
    d.text((cx, cy), "팔로잉" if tapped else "팔로우", font=JUA(round(64 * s)), fill=(40, 40, 50) if tapped else (255, 255, 255), anchor="mm")
    if 1.0 < t < 1.6:   # tap ripple
        p = (t - 1.0) / 0.6; r = 30 + 90 * p
        d.ellipse([cx + 175 - r, cy + 25 - r, cx + 175 + r, cy + 25 + r], outline=(255, 255, 255, round(255 * (1 - p))), width=8)
        d.ellipse([cx + 160, cy + 10, cx + 190, cy + 40], fill=(255, 255, 255))

def s_hook(t):
    fr = BED.copy(); place(fr, LUMP, scale=1.0 + 0.03 * math.sin(t * 4))
    text(fr, "좋아요 누르면", 330, 120)
    text(fr, "생기는 일", 480, 140, fill=(255, 214, 90))
    return fr

def s_like1(t):
    fr = BED.copy(); place(fr, FOOT, scale=wobble(t, 0))
    like_pop(fr, t, 1); text(fr, "발 나옴", 820, 96, a=ease((t - 0.3) / 0.3))
    return fr

def s_like2(t):
    fr = BED.copy(); place(fr, WING, scale=wobble(t, 0))
    like_pop(fr, t, 2); text(fr, "날개 나옴", 820, 96, a=ease((t - 0.3) / 0.3))
    return fr

def s_follow(t):
    fr = BED.copy(); place(fr, WING, x=6 * math.sin(t * 25) if t > 1.2 else 0)   # shiver of excitement after the tap
    text(fr, "팔로우하면", 330, 118)
    text(fr, "이불 밖으로 나옴", 470, 118, fill=(255, 214, 90))
    follow_button(fr, t)
    return fr

def s_out(t):
    fr = WARM.copy()
    place(fr, WAVE, y=-40 * (1 - back(t / 0.5, 1.4)) + 6 * math.sin(t * 6))
    text(fr, "나왔다!", 360, 150, fill=(255, 140, 120), a=ease(t / 0.3))
    text(fr, "내일도 같이 버텨요", 520, 92, a=ease((t - 0.6) / 0.4))
    return fr

SCENES = [(2.0, s_hook), (2.2, s_like1), (2.2, s_like2), (2.8, s_follow), (3.2, s_out)]
TRANS = ["cut", "cut", "cut", "fade", "flash"]
TD = 0.3

def frame(k, lt):
    fr = SCENES[k][1](lt)
    if k > 0 and lt < TD and TRANS[k] != "cut":
        p = lt / TD
        if TRANS[k] == "fade":
            fr = Image.blend(SCENES[k - 1][1](SCENES[k - 1][0] - TD + lt), fr, ease(p))
        else:
            fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 1 - ease(p))
    ImageDraw.Draw(fr).text((40, 1590), "@baepbaep_official", font=GAEGU, fill=(255, 255, 255, 200))
    return fr

proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
starts = []; acc = 0
for d_, _ in SCENES: starts.append(acc); acc += d_
for i in range(round(acc * FPS)):
    t = i / FPS; k = max(j for j in range(len(SCENES)) if starts[j] <= t)
    proc.stdin.write(frame(k, t - starts[k]).convert("RGB").tobytes())
proc.stdin.close(); proc.wait()
print(OUT, round(acc, 1), "s")
