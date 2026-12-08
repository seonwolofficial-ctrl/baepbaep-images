"""Reel: 신라 진골들 회의하는 법 — nobles (Silla court robes, exception allowed) whispering behind trees, then slandering 김춘추 at court.

Hook (first frame): deep forest, colorful nobles peeking from front and back trees + "신라 진골들 / 회의하는 법".
Other nobles are the same drawings with the body recolored in code; only one stays pink (the real 뱁뱁이).
"""
import subprocess, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from cutout import cutout

SRC = "assets/jingol"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/jingol/reel_jingol.mp4"
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
JUA = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", max(8, s))
GAEGU = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", 40)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def grad(top, bot):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(H):
        k = y / H; d.line([(0, y), (W, y)], fill=tuple(round(top[i] * (1 - k) + bot[i] * k) for i in range(3)) + (255,))
    return g

PINK = np.array([0xEC, 0xA1, 0x9C], float)
def recolor(im, rgb):
    """Swap the pink body/wing color for another, keeping the drawing's shading (cheeks, beak, robe untouched)."""
    a = np.asarray(im).astype(float)
    c = a[..., :3]
    m = (np.abs(c - PINK).sum(axis=2) < 70) & (a[..., 3] > 0)
    lum = c[m].mean(axis=1, keepdims=True) / PINK.mean()
    c[m] = np.clip(np.array(rgb, float) * lum, 0, 255)
    a[..., :3] = c
    return Image.fromarray(a.astype(np.uint8), "RGBA")

BLUE, MINT, LAV, YEL, GRAY = (150, 196, 236), (150, 214, 184), (192, 172, 232), (246, 214, 120), (196, 196, 204)

PEEK = cutout(f"{SRC}/r_peek.png", 500)
FAN = cutout(f"{SRC}/r_fan.png", 500)
STAND = cutout(f"{SRC}/r_stand.png", 300)
def small(im, s): return im.resize((round(im.width * s), round(im.height * s)))
def ball_cx(im):
    """몸통(공) 가운데 x: 옷·꼬리 폭이 달라도 새를 같은 자리에 세우려고 쓴다."""
    al = np.asarray(im)[..., 3]; xs = np.where(al[int(al.shape[0] * 0.35)] > 128)[0]
    return (xs.min() + xs.max()) / 2
CASUAL = {k: small(cutout(f"{SRC}/casual_{k}.png"), 0.64) for k in ("c1", "c2", "c3", "c4")}   # forest: noble everyday clothes, each a little different, standing at attention
DEER = cutout(f"{SRC}/deer.png", 340)

# ---------- forest: far birds + far trunks, then front birds + front trunks ----------
GROUND = 1500
FAR_GROUND = 1010
FAR = [(340, YEL, "c2"), (500, BLUE, "c4"), (860, MINT, "c3"), (40, LAV, "c1")]     # far tree x, body color, outfit
FRONT = [(240, None, "c3"), (720, GRAY, "c1")]                           # None = real pink 뱁뱁이
FAR_BIRDS = [small(recolor(CASUAL[v], c), 0.5) for _, c, v in FAR]
FRONT_PEEK = [CASUAL[v] if c is None else recolor(CASUAL[v], c) for _, c, v in FRONT]


def forest_bg():
    g = grad((206, 232, 204), (160, 204, 156)); d = ImageDraw.Draw(g)
    for x in range(-60, W + 120, 140):
        d.ellipse([x - 100, 560 + (x * 37) % 140, x + 100, 900 + (x * 37) % 140], fill=(140, 186, 136))
    d.rectangle([0, FAR_GROUND - 30, W, H], fill=(132, 166, 104))
    d.rectangle([0, GROUND - 40, W, H], fill=(116, 148, 88))
    return g
FOREST = forest_bg()

def trunk(d, x, top, bottom, w, col, line):
    d.rectangle([x - w, top, x + w, bottom], fill=col, outline=line, width=6)
    for y in range(top + 80, bottom - 40, 140):
        d.arc([x - w * 0.6, y, x + w * 0.1, y + 46], 200, 340, fill=line, width=5)

def forest(t, front_fan=False, nod=0.0):
    fr = FOREST.copy()
    for i, (x, _, _v) in enumerate(FAR):
        dy = -abs(math.sin(t * 7 + i)) * 16 * nod + 2 * math.sin(t * 2 + i)
        b = FAR_BIRDS[i]; fr.alpha_composite(b, (round(x + 38 - ball_cx(b)), round(FAR_GROUND - b.height + dy)))
    d = ImageDraw.Draw(fr)
    for x, _, _v in FAR: trunk(d, x, 0, FAR_GROUND + 6, 30, (150, 112, 82), (90, 66, 46))
    for i, (x, _, _v) in enumerate(FRONT):
        b = FRONT_PEEK[i]   # same drawing throughout: no sudden beard or fan
        dy = 3 * math.sin(t * 2 + i) - (abs(math.sin(t * 9)) * 10 if front_fan and i == 1 else 0)
        sx = 40 if (front_fan and i == 1) else 0   # speaker leans out a little while talking
        fr.alpha_composite(b, (round(x + 85 + sx - ball_cx(b)), round(GROUND - b.height + dy)))
    d = ImageDraw.Draw(fr)
    for x, _, _v in FRONT: trunk(d, x, 0, GROUND + 10, 58, (126, 88, 58), (60, 40, 26))
    return fr

# ---------- palace ----------
ROW = [(200, LAV), (370, BLUE), (540, None), (710, MINT), (880, YEL)]
ROW_BIRDS = [STAND if c is None else recolor(STAND, c) for _, c in ROW]
PAL_GROUND = 1470

def palace_bg():
    g = grad((250, 236, 214), (236, 214, 186)); d = ImageDraw.Draw(g)
    d.rectangle([0, 0, W, 260], fill=(60, 110, 100))                         # dancheong beam
    for x in range(0, W, 120):
        d.ellipse([x + 20, 60, x + 100, 140], fill=(230, 120, 80), outline=(250, 220, 120), width=6)
        d.rectangle([x, 200, x + 120, 260], fill=(200, 70, 60))
    for x in (60, W - 60):                                                    # red pillars
        d.rectangle([x - 50, 260, x + 50, PAL_GROUND], fill=(196, 56, 46), outline=(110, 30, 24), width=6)
    d.rectangle([330, 380, 750, 760], fill=(236, 200, 120), outline=(150, 110, 50), width=8)   # folding screen
    for i in range(1, 4): d.line([(330 + 105 * i, 380), (330 + 105 * i, 760)], fill=(150, 110, 50), width=5)
    d.polygon([(380, 700), (470, 560), (560, 680), (640, 590), (700, 700)], fill=(120, 150, 110))
    d.ellipse([600, 430, 680, 510], fill=(230, 110, 80))
    d.rectangle([0, PAL_GROUND - 20, W, H], fill=(170, 150, 120))
    for x in range(0, W, 135): d.line([(x, PAL_GROUND - 20), (x - 60, H)], fill=(150, 130, 100), width=4)
    return g
PALACE = palace_bg()

def palace(t, speaker=None, k=0.0, away=False, hop=False):
    fr = PALACE.copy()
    for i, ((x, _), b) in enumerate(zip(ROW, ROW_BIRDS)):
        if i == speaker: continue
        im = b.transpose(Image.FLIP_LEFT_RIGHT) if away and i % 2 else b
        dy = -abs(math.sin(t * 6 + i)) * 10 if (away or hop) else 0
        fr.alpha_composite(im, (round(x - im.width / 2), round(PAL_GROUND - im.height + dy)))
    if speaker is not None:   # speaker steps forward and grows
        x0 = ROW[speaker][0]; s = 1 + 0.75 * ease(k)
        b = small(ROW_BIRDS[speaker], s)
        x = x0 + (W / 2 - x0) * ease(k)
        fr.alpha_composite(b, (round(x - b.width / 2), round(PAL_GROUND + 160 * ease(k) - b.height)))
    return fr

# ---------- text helpers ----------
def text(fr, s, y, size, fill=(255, 255, 255), a=1.0, stroke=7, scale=1.0):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W // 2, y), s, font=JUA(round(size * scale)), fill=fill + (round(255 * a),), anchor="mm",
           stroke_width=stroke, stroke_fill=(40, 30, 30, round(255 * a)))
    fr.alpha_composite(lay)

def bubble(fr, lines, cx, cy, tail, t, size=58):
    k = back(t / 0.3)
    if k <= 0.01: return
    if isinstance(lines, str): lines = [lines]
    f = JUA(round(size * k)); d = ImageDraw.Draw(fr)
    w = max(d.textlength(l, font=f) for l in lines) + 70 * k; lh = size * 1.25 * k; h = lh * len(lines) + 46 * k
    d.polygon([(cx - 22, cy + h / 2 - 8), (cx + 22, cy + h / 2 - 8), tail], fill=(255, 255, 255), outline=(40, 30, 30))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=round(30 * k), fill=(255, 255, 255), outline=(40, 30, 30), width=6)
    d.polygon([(cx - 16, cy + h / 2 - 10), (cx + 16, cy + h / 2 - 10), (cx * 0.8 + tail[0] * 0.2, (cy + h / 2) * 0.8 + tail[1] * 0.2)], fill=(255, 255, 255))
    for j, l in enumerate(lines):
        d.text((cx, cy - h / 2 + 23 * k + lh * (j + 0.5)), l, font=f, fill=(40, 30, 30), anchor="mm")

# ---------- scenes ----------
def s_hook(t):
    fr = forest(t)
    text(fr, "신라 진골들", 330, 120); text(fr, "회의하는 법", 470, 130, fill=(255, 214, 90))
    return fr

def whisper(lines):
    def f(t):
        fr = forest(t, front_fan=True)
        bubble(fr, lines, 600, 720, (900, 1090), t - 0.2)
        return fr
    return f

def s_why(t):
    """뱁뱁이가 이유를 묻자, 이유는 내일 정하자는 진골."""
    fr = forest(t, front_fan=t > 1.6)
    bubble(fr, "뭐가 수상하오?", 420, 930, (400, 1080), t - 0.2, size=54)
    bubble(fr, "...그건 내일 정하세", 600, 720, (900, 1090), t - 1.7)
    return fr

def s_agree(t):
    """멀리 선 진골들: 맞소 / 맞소 / (딴소리) → 앞의 뱁뱁이가 되묻는다."""
    fr = forest(t, nod=1.0)
    for j, (x, _, _v) in enumerate(FAR[:2]):
        bubble(fr, "맞소", x + 40, 640 - 40 * (j % 2), (x + 40, 760), t - 0.15 - 0.3 * j, size=46)
    bubble(fr, ["근데 점심은", "뭐 먹소"], 805, 540, (900, 760), t - 0.9, size=46)
    bubble(fr, "...방금 누구요", 420, 930, (400, 1080), t - 2.2, size=54)
    return fr

def s_deer(t):
    fr = forest(t)
    e = ease(t / 0.6)
    fr.alpha_composite(DEER, (round(W + 40 - 360 * e), H - 130 - DEER.height))
    bubble(fr, ["저기...", "다 보이는데요"], 690, 1310, (880, 1560), t - 0.6, size=54)
    return fr

def s_card(t):
    fr = Image.new("RGBA", (W, H), (30, 26, 30, 255))
    text(fr, "다음 날, 선덕여왕 앞", H // 2 - 80, 110, a=ease(t / 0.2), scale=0.9 + 0.1 * back(t / 0.3))
    return fr

def s_court(t):
    fr = palace(t)
    text(fr, "폐하, 아뢰옵니다", 420, 96, a=ease(t / 0.3))
    return fr

def slander(i, lines):
    """한 마리가 억지 이유를 대면, 나머지가 다 같이 참수하라."""
    def f(t):
        fr = palace(t, speaker=i, k=t / 0.5, hop=t > 1.9)
        bubble(fr, lines, W // 2, 560, (W // 2, 820), t - 0.4, size=60)
        for j, (cx, cy) in enumerate(((250, 905), (830, 905), (250, 1030), (830, 1030))):
            bubble(fr, "참수하라!", cx, cy, (cx + (45 if cx < W / 2 else -45), cy + (118 if cy > 1000 else 0)), t - 1.9 - 0.1 * j, size=44)
        return fr
    return f

def s_king(t):
    """화면 밖 선덕여왕의 한마디(금색 말풍선) → 진골들 말문이 막힘."""
    fr = palace(t)
    k = back((t - 0.2) / 0.3)
    if k > 0.01:
        d = ImageDraw.Draw(fr); f = JUA(round(64 * k)); cx, cy = W // 2, 560
        lines = ["...그래서", "죄가 무엇이오?"]
        w = max(d.textlength(l, font=f) for l in lines) + 90 * k; lh = 80 * k; h = lh * 2 + 50 * k
        d.polygon([(cx - 26, cy - h / 2 + 8), (cx + 26, cy - h / 2 + 8), (cx, cy - h / 2 - 90 * k)], fill=(255, 244, 200), outline=(150, 110, 50))
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=round(34 * k), fill=(255, 244, 200), outline=(150, 110, 50), width=7)
        d.polygon([(cx - 19, cy - h / 2 + 10), (cx + 19, cy - h / 2 + 10), (cx, cy - h / 2 - 20 * k)], fill=(255, 244, 200))
        for j, l in enumerate(lines):
            d.text((cx, cy - h / 2 + 25 * k + lh * (j + 0.5)), l, font=f, fill=(90, 60, 20), anchor="mm")
    for j, i in enumerate((1, 2, 3)):
        bubble(fr, "...", ROW[i][0], 1090, (ROW[i][0], 1180), t - 1.5 - 0.15 * j, size=44)
    return fr

def s_end(t):
    fr = palace(t, away=True)
    text(fr, "진짜 사유:", 420, 110, a=ease(t / 0.3))
    text(fr, "질투", 590, 190, fill=(255, 120, 110), scale=back((t - 0.4) / 0.35) if t > 0.4 else 0.01)
    chorus(fr, t - 1.0)            # 통통 튀는 동안 다 같이 외침
    return fr

def chorus(fr, t):
    """진골들이 다 같이 똑같은 말풍선."""
    for j, (x, _) in enumerate(ROW):
        cx = min(max(x, 235), W - 235)            # 키 큰 폰에서 좌우가 잘려도 보이게
        cy = 1000 if j % 2 == 0 else 820
        bubble(fr, "참수하라!", cx, cy, (x, 1180), t - 0.12 * j, size=50)

def s_result(t):
    fr = palace(t)
    text(fr, "회의 결과:", 420, 110, a=ease(t / 0.3))
    text(fr, "만장일치", 590, 180, fill=(255, 214, 90), scale=back((t - 0.4) / 0.35) if t > 0.4 else 0.01)
    return fr

SCENES = [(1.8, s_hook),
          (3.0, whisper("요즘 김춘추가 수상하오")),
          (4.0, s_why), (4.4, s_agree), (3.0, s_deer), (1.2, s_card), (2.0, s_court),
          (3.6, slander(1, ["김춘추가 김유신만", "챙기옵니다"])),
          (3.6, slander(3, ["인사를 대충", "하옵니다"])),
          (3.6, slander(2, ["저희보다 인기가", "많사옵니다"])),
          (3.2, s_king), (4.0, s_end), (3.0, s_result)]
TRANS = ["cut", "fade", "cut", "cut", "cut", "fade", "fade", "cut", "cut", "cut", "cut", "flash", "cut"]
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
