"""Reel: 팔로우 부탁하는 뱁뱁이 — one image (sign held with both wings), bob loop + text beats.

Hook (first frame): "잠깐만요 / 1초만요!" with the bird already on screen.
"""
import subprocess, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from cutout import cutout

OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/plz/reel_plz.mp4"
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
JUA = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", max(8, s))
GAEGU = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", 40)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

BG = Image.new("RGBA", (W, H)); _d = ImageDraw.Draw(BG)
for y in range(H):
    k = y / H; _d.line([(0, y), (W, y)], fill=(round(255 - 12 * k), round(236 - 14 * k), round(226 - 6 * k), 255))
for i, (x, y, c) in enumerate([(120, 260, (255, 190, 90)), (930, 380, (140, 200, 240)), (180, 900, (240, 140, 160)), (900, 1050, (255, 190, 90)),
                               (80, 1300, (140, 200, 240)), (990, 760, (240, 140, 160))]):
    _d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=c + (255,))
_d.rectangle([0, 1500, W, H], fill=(236, 206, 190, 255))

# the bird with the sign written on it (sign blank area found at x 91-473, y 351-500 of the 720px cutout)
BIRD = cutout("assets/follow/sign.png", 720)
_b = ImageDraw.Draw(BIRD)
SX0, SX1, SY0, SY1 = 91, 473, 351, 500
scx, scy = (SX0 + SX1) // 2, (SY0 + SY1) // 2
_b.text((scx - 34, scy), "팔로우", font=JUA(92), fill=(40, 30, 30), anchor="mm")
def heart(d, cx, cy, r, fill, outline=(40, 30, 30), width=5):
    pts = []
    for i in range(60):
        a = 2 * math.pi * i / 60
        x = 16 * math.sin(a) ** 3; y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * r / 16, cy + y * r / 16))
    d.polygon(pts, fill=fill, outline=outline, width=width)
heart(_b, scx + 140, scy + 2, 34, (240, 80, 90))

def text(fr, s, y, size, fill=(255, 255, 255), a=1.0, stroke=7, scale=1.0):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W // 2, y), s, font=JUA(round(size * scale)), fill=fill + (round(255 * a),), anchor="mm",
           stroke_width=stroke, stroke_fill=(40, 30, 30, round(255 * a)))
    fr.alpha_composite(lay)

def bird(fr, rot=0.0, sq=1.0, dx=0, dy=0, scale=1.25):
    im = BIRD.resize((round(BIRD.width * scale), round(BIRD.height * scale * sq)))
    pad = Image.new("RGBA", (im.width * 2, im.height * 2), (0, 0, 0, 0))   # rotate around the feet
    pad.alpha_composite(im, (im.width // 2, 0))
    pad = pad.rotate(rot, resample=Image.BICUBIC, center=(im.width, im.height))
    fr.alpha_composite(pad, (W // 2 - im.width + round(dx), 1560 - im.height + round(dy)))

BPM = 112; BEAT = 60 / BPM
DUR = 12.0
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(round(DUR * FPS)):
    t = i / FPS; fr = BG.copy()
    if t < 1.6:   # hook: urgent little hop
        hop = abs(math.sin(t * 9)) * 30
        bird(fr, rot=4 * math.sin(t * 18), dy=-hop)
        text(fr, "잠깐만요", 300, 130)
        text(fr, "1초만요!", 460, 150, fill=(255, 214, 90))
    elif t < 7.6:  # the ask, swaying on the beat
        lt = t - 1.6; ph = (lt / BEAT) % 1
        bird(fr, rot=6 * math.sin(lt / BEAT * math.pi), sq=1 - 0.04 * math.exp(-ph * 6))
        text(fr, "팔로우해 주면", 300, 110, a=ease(lt / 0.3), scale=0.85 + 0.15 * back(lt / 0.35))
        text(fr, "매일 당신 편 들어 드림", 440, 86, fill=(255, 214, 90), a=ease((lt - 0.5) / 0.3), scale=0.85 + 0.15 * back((lt - 0.5) / 0.35))
    else:          # the warm ending: hearts float up, a thank-you line
        lt = t - 7.6
        bird(fr, rot=3 * math.sin(lt * 4), dy=-abs(math.sin(lt * 5)) * 12)
        text(fr, "팔로우해 주면", 300, 110)
        text(fr, "매일 당신 편 들어 드림", 440, 86, fill=(255, 214, 90))
        s = back(lt / 0.35)
        if s > 0.01:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((W // 2, 580), "오늘도 진짜 수고했어요", font=JUA(round(74 * s)), fill=(240, 100, 120), anchor="mm", stroke_width=6, stroke_fill=(255, 255, 255))
            fr.alpha_composite(lay)
        d = ImageDraw.Draw(fr)
        for j, (x0, ph, r) in enumerate([(140, 0.0, 30), (940, 0.5, 36), (230, 1.1, 24), (860, 1.6, 28), (110, 2.1, 22)]):
            age = lt - ph * 0.6
            if age > 0:
                y = 1250 - (age * 260) % 700; x = x0 + 20 * math.sin(age * 3 + j)
                heart(d, x, y, r, (240, 90, 110), outline=(255, 255, 255), width=4)
    ImageDraw.Draw(fr).text((40, 1590), "@baepbaep_official", font=GAEGU, fill=(150, 110, 100, 230))
    proc.stdin.write(fr.convert("RGB").tobytes())
proc.stdin.close(); proc.wait()
print(OUT, DUR, "s")
