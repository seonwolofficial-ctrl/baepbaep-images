"""Reel: 신라 진골들 회의하는 법 — nobles whispering from behind trees, 1400 years later the same from behind office plants.

Hook (first frame): forest, three noble 뱁뱁이s peeking from behind trees + "신라 진골들 / 회의하는 법".
Trees and office objects are drawn in code IN FRONT of the birds so only the peeking half shows.
"""
import subprocess, math, sys, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from cutout import cutout

SRC = "assets/jingol"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/jingol/reel_jingol.mp4"
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
JUA = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", max(8, s))
GAEGU = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", 40)
random.seed(7)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def grad(top, bot):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(H):
        k = y / H; d.line([(0, y), (W, y)], fill=tuple(round(top[i] * (1 - k) + bot[i] * k) for i in range(3)) + (255,))
    return g

GROUND = 1500
TREES = [230, 700]
OBJ_X = [230, 700]

def forest_bg():
    g = grad((196, 226, 196), (150, 196, 150)); d = ImageDraw.Draw(g)
    for x in range(-40, W + 80, 120):   # far trees
        d.ellipse([x - 90, 700 + (x * 37) % 120, x + 90, 1000 + (x * 37) % 120], fill=(120, 170, 120))
    d.rectangle([0, GROUND - 20, W, H], fill=(120, 150, 90))
    return g

def trunks(fr):
    d = ImageDraw.Draw(fr)
    for x in TREES:
        d.rectangle([x - 80, 0, x + 80, GROUND + 10], fill=(132, 92, 60), outline=(60, 40, 26), width=8)   # tall trunk, crown off-screen
        for y in range(120, GROUND, 150):
            d.arc([x - 50, y, x + 10, y + 50], 200, 340, fill=(90, 60, 40), width=6)

def office_bg():
    g = grad((246, 244, 236), (232, 230, 222)); d = ImageDraw.Draw(g)
    d.rectangle([60, 520, 460, 820], fill=(214, 228, 240), outline=(170, 180, 190), width=10)    # window
    d.line([(260, 520), (260, 820)], fill=(170, 180, 190), width=8)
    d.rectangle([620, 560, 1000, 760], fill=(250, 250, 250), outline=(180, 180, 180), width=6)  # whiteboard
    d.rectangle([0, GROUND - 20, W, H], fill=(186, 176, 164))
    return g

def office_objects(fr):
    d = ImageDraw.Draw(fr)
    x = OBJ_X[0]   # potted plant
    d.polygon([(x - 90, GROUND - 230), (x + 90, GROUND - 230), (x + 70, GROUND + 10), (x - 70, GROUND + 10)], fill=(200, 120, 80), outline=(100, 60, 40), width=7)
    for a, r in [(-50, 230), (-20, 280), (10, 300), (40, 260), (70, 220), (-80, 200)]:
        ex, ey = x + r * math.sin(math.radians(a)), GROUND - 230 - r * math.cos(math.radians(a)) * 0.9
        d.line([(x, GROUND - 230), (ex, ey)], fill=(60, 120, 60), width=10)
        d.ellipse([ex - 60, ey - 32, ex + 60, ey + 32], fill=(90, 160, 90), outline=(40, 90, 40), width=5)
    x = OBJ_X[1]   # water dispenser
    d.rounded_rectangle([x - 100, GROUND - 520, x + 100, GROUND + 10], radius=18, fill=(236, 240, 244), outline=(120, 130, 140), width=7)
    d.ellipse([x - 80, GROUND - 760, x + 80, GROUND - 500], fill=(170, 210, 240), outline=(90, 130, 170), width=7)
    d.rectangle([x - 30, GROUND - 400, x + 30, GROUND - 370], fill=(80, 140, 220)); d.rectangle([x + 40, GROUND - 400, x + 80, GROUND - 370], fill=(220, 80, 80))
    return
    x = 0   # (copy machine unused)
    d.rounded_rectangle([x - 120, GROUND - 420, x + 120, GROUND + 10], radius=14, fill=(210, 212, 216), outline=(110, 112, 118), width=7)
    d.rectangle([x - 100, GROUND - 470, x + 100, GROUND - 420], fill=(180, 182, 188), outline=(110, 112, 118), width=6)
    d.rectangle([x - 80, GROUND - 300, x + 80, GROUND - 250], fill=(240, 240, 240), outline=(110, 112, 118), width=4)

FOREST, OFFICE = forest_bg(), office_bg()
NOBLE = cutout(f"{SRC}/noble.png", 520)
PEEK = cutout(f"{SRC}/peek.png", 520)
FREEZE = cutout(f"{SRC}/freeze.png", 480)
DEER = cutout(f"{SRC}/deer.png", 360)
STORK = cutout("assets/stork_lead_pearl.png", 900)

def put(fr, im, cx, base=GROUND, dy=0, rot=0, flip=False):
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(im, (round(cx - im.width / 2), round(base - im.height + dy)))

def text(fr, s, y, size, fill=(255, 255, 255), a=1.0, stroke=7, scale=1.0):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W // 2, y), s, font=JUA(round(size * scale)), fill=fill + (round(255 * a),), anchor="mm",
           stroke_width=stroke, stroke_fill=(40, 30, 30, round(255 * a)))
    fr.alpha_composite(lay)

def bubble(fr, s, cx, cy, tail, t, size=60):
    k = back(t / 0.3)
    if k <= 0.01: return
    f = JUA(round(size * k)); d = ImageDraw.Draw(fr)
    w = d.textlength(s, font=f) + 60 * k; h = (size + 50) * k
    d.polygon([(cx - 20, cy + h / 2 - 6), (cx + 20, cy + h / 2 - 6), tail], fill=(255, 255, 255), outline=(40, 30, 30))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=round(30 * k), fill=(255, 255, 255), outline=(40, 30, 30), width=6)
    d.polygon([(cx - 14, cy + h / 2 - 8), (cx + 14, cy + h / 2 - 8), (tail[0] * 0.15 + cx * 0.85, tail[1] * 0.15 + (cy + h / 2) * 0.85)], fill=(255, 255, 255))
    d.text((cx, cy), s, font=f, fill=(40, 30, 30), anchor="mm")

PEEK_DX = 175   # bird sits to the right of its tree/object: left half hidden

def forest(t, lean=0.0, nod=False):
    fr = FOREST.copy()
    for i, x in enumerate(TREES):
        dy = -abs(math.sin(t * 6 + i)) * 14 if nod else 2 * math.sin(t * 2 + i)
        rot = -lean if i == 1 else 0
        put(fr, NOBLE, x + PEEK_DX, dy=dy, rot=rot)
    trunks(fr)
    return fr

def office(t, im=PEEK, nod=False):
    fr = OFFICE.copy()
    for i, x in enumerate(OBJ_X):
        dy = -abs(math.sin(t * 6 + i)) * 12 if nod else 0
        put(fr, im, x + PEEK_DX, dy=dy)
    office_objects(fr)
    return fr

def s_hook(t):
    fr = forest(t)
    text(fr, "신라 진골들", 200, 120); text(fr, "회의하는 법", 340, 130, fill=(255, 214, 90))
    return fr

def s_whisper(t):
    fr = forest(t, lean=8 * ease(t / 0.4))
    bubble(fr, "요즘 그쪽 집안이 수상하오", 560, 640, (620, 900), t - 0.2)
    return fr

def s_deer(t):
    fr = forest(t, nod=True)
    e = ease(t / 0.6)
    put(fr, DEER, W + 200 - 380 * e, base=H - 120)
    bubble(fr, "...다 보이는데요", 720, 1300, (860, 1520), t - 0.7, size=56)
    return fr

def s_office(t):
    if t < 0.9:   # time card
        fr = Image.new("RGBA", (W, H), (30, 28, 34, 255))
        text(fr, "1400년 후", H // 2 - 80, 140, a=ease(t / 0.2), scale=0.9 + 0.1 * back(t / 0.3))
        return fr
    lt = t - 0.9
    fr = office(lt, nod=lt > 0.8)
    bubble(fr, "팀장님 오늘 기분 어떰?", 560, 640, (440, 900), lt - 0.3)
    return fr

def s_stork(t):
    fr = office(t, im=FREEZE)
    x = -300 + (W + 600) * (t / 2.6)
    put(fr, STORK, x, base=GROUND + 40, dy=-abs(math.sin(t * 7)) * 10)
    text(fr, "얼음", 300, 160, fill=(150, 210, 255), scale=back(t / 0.3))
    return fr

def s_end(t):
    fr = office(t + 3, nod=False)
    text(fr, "1400년 지나도", 230, 110, a=ease(t / 0.3))
    text(fr, "회의 장소는 안 바뀜", 370, 110, fill=(255, 214, 90), a=ease((t - 0.4) / 0.3))
    return fr

SCENES = [(1.8, s_hook), (3.0, s_whisper), (3.0, s_deer), (3.4, s_office), (2.6, s_stork), (3.0, s_end)]
TRANS = ["cut", "fade", "cut", "cut", "flash", "fade"]
TD = 0.3

def frame(k, lt):
    fr = SCENES[k][1](lt)
    if k > 0 and lt < TD and TRANS[k] != "cut":
        p = lt / TD
        if TRANS[k] == "fade":
            fr = Image.blend(SCENES[k - 1][1](SCENES[k - 1][0] - TD + lt), fr, ease(p))
        else:
            fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 1 - ease(p))
    ImageDraw.Draw(fr).text((40, 1590), "@baepbaep_official", font=GAEGU, fill=(255, 255, 255, 220))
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
