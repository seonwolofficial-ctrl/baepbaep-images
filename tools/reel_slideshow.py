"""Megatrend reel: each cut gets its own entrance and motion (not one repeated effect)."""
import sys, subprocess, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

FD = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/fonts"
SRC = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/out_v8"
OUT = sys.argv[3] if len(sys.argv) > 3 else "/home/claude/reel1/reel_megatrend.mp4"
W, H, FPS = 1080, 1920, 30
BG = (238, 233, 226)
TOP = 210
random.seed(7)

jua = ImageFont.truetype(f"{FD}/Jua-Regular.ttf", 68)
base = Image.new("RGB", (W, H), BG)
ImageDraw.Draw(base).text((W // 2, 120), "중장기 전략 보고 날 생긴 일", font=jua, fill=(40, 30, 30), anchor="mm")
slides = [Image.open(f"{SRC}/0{i}.jpg").convert("RGB") for i in range(1, 10)]

def ease(t): return 1 - (1 - t) ** 3
def back(t, s=1.7): t -= 1; return t * t * ((s + 1) * t + s) + 1  # overshoot

def frame(img, dx=0, dy=0, scale=1.0, rot=0, focus=(0.5, 0.5), bright=1.0):
    """Slide placed in its 1080x1350 box; scale zooms around focus point inside the box (cropped to the box)."""
    fr = base.copy()
    if scale != 1.0:
        sw, sh = round(1080 * scale), round(1350 * scale)
        big = img.resize((sw, sh), Image.LANCZOS)
        if scale > 1:
            fx, fy = focus
            x0 = min(max(round(fx * sw - 540), 0), sw - 1080); y0 = min(max(round(fy * sh - 675), 0), sh - 1350)
            im = big.crop((x0, y0, x0 + 1080, y0 + 1350)); ox, oy = 0, 0
        else:
            im = big; ox, oy = (1080 - sw) // 2, (1350 - sh) // 2
    else:
        im, ox, oy = img, 0, 0
    if bright != 1.0: im = ImageEnhance.Brightness(im).enhance(bright)
    if rot:
        im = im.convert("RGBA").rotate(rot, resample=Image.BICUBIC, expand=True)
        fr.paste(im, ((W - im.width) // 2 + dx, TOP + 675 - im.height // 2 + dy), im)
    else:
        fr.paste(im, ((W - 1080) // 2 + ox + dx, TOP + oy + dy))
    return fr

def over(prev, cur, a):  # crossfade helper
    return Image.blend(prev, cur, a)

proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
class _F(list):  # keeps only the latest frame; frames[-1] still works
    def append(self, fr):
        proc.stdin.write(fr.tobytes()); self[:] = [fr]
        self.count += 1
        if self.count % 15 == 0: fr.resize((216, 384)).save(f"/tmp/rf_{self.count:04d}.jpg")
frames = _F(); frames.count = 0
def hold(fn, sec):
    n = round(sec * FPS)
    for f in range(n): frames.append(fn(f / max(n - 1, 1)))

last = base.copy()
# 1 cover: slow push-in toward the building sign
hold(lambda t: frame(slides[0], scale=1.0 + 0.08 * t, focus=(0.5, 0.8)), 1.8)
# 2 keynote: whip in from the right
prev = frames[-1]
hold(lambda t: frame(slides[1], dx=round(1080 * (1 - ease(min(t / 0.18, 1))))) if t < 0.18 else frame(slides[1], scale=1 + 0.03 * (t - 0.18)), 1.8)
# 3 wordart: pops in with overshoot and a little tilt
hold(lambda t: frame(slides[2], scale=max(0.3, 0.3 + 0.7 * back(min(t / 0.2, 1))) if t < 0.2 else 1.0, rot=(6 * (1 - min(t / 0.2, 1)))), 1.9)
# 4 rate U-turn: drops from top, lands with a bounce
def s4(t):
    k = min(t / 0.22, 1); y = round(-1400 * (1 - k) ** 2) if k < 1 else 0
    if 0.22 <= t < 0.3: y = round(-18 * math.sin((t - 0.22) / 0.08 * math.pi))
    return frame(slides[3], dy=y)
hold(s4, 2.1)
# 5 AI helper: soft crossfade from the previous cut (calm, friendly)
p5 = frames[-1]
hold(lambda t: over(p5, frame(slides[4]), ease(min(t / 0.25, 1))) if t < 0.25 else frame(slides[4]), 2.1)
# 6 red-eye robot: cut to black, then the slide fades up dark -> normal, slow creep zoom
hold(lambda t: frame(slides[5], bright=0.0 if t < 0.08 else min(1, 0.25 + (t - 0.08) / 0.25 * 0.75), scale=1 + 0.05 * t, focus=(0.5, 0.45)), 2.3)
# 7 doom report: red flash + screen shake that settles
def s7(t):
    sh = 22 * max(0, 1 - t / 0.35)
    fr = frame(slides[6], dx=round(random.uniform(-sh, sh)), dy=round(random.uniform(-sh, sh)))
    if t < 0.12: fr = Image.blend(fr, Image.new("RGB", (W, H), (220, 30, 30)), 0.55 * (1 - t / 0.12))
    return fr
hold(s7, 2.8)
# 8 shopping list: slides up from bottom like paper being handed over
hold(lambda t: frame(slides[7], dy=round(1500 * (1 - ease(min(t / 0.22, 1))))), 2.8)
# 9 executive room: hard cut, freeze, then slow push toward the eagle + 황팀장
hold(lambda t: frame(slides[8], scale=1.0 if t < 0.35 else 1.0 + 0.10 * ease((t - 0.35) / 0.65), focus=(0.62, 0.5)), 3.8)

proc.stdin.close(); proc.wait()
