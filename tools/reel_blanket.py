"""Reel: 겨울 아침, 이불 밖 탈출 난이도 — hook question first frame, Lv.1~5 then Lv.MAX (commute rolled in the blanket).

Hook (first frame, no fade): "이불 밖 탈출, / 몇 단계까지 버팀?" over the blanket lump with a ringing alarm clock.
"""
import subprocess, math, sys, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from cutout import cutout

SRC = "assets/blanket"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/blanket/reel_blanket.mp4"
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
    # window with snow
    d.rounded_rectangle([690, 560, 990, 900], radius=20, fill=(172, 204, 238) if not warm else (160, 196, 236), outline=(255, 255, 255), width=14)
    d.line([(840, 560), (840, 900)], fill=(255, 255, 255), width=10); d.line([(690, 730), (990, 730)], fill=(255, 255, 255), width=10)
    for _ in range(14):
        x, y = random.randint(710, 970), random.randint(580, 880); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255))
    d.rectangle([0, 1430, W, H], fill=(196, 170, 150) if not warm else (214, 176, 140))   # floor
    return g

def bathroom():
    g = grad((200, 232, 230), (176, 214, 214)); d = ImageDraw.Draw(g)
    for y in range(0, 1430, 120):
        for x in range(0, W, 120): d.rectangle([x, y, x + 120, y + 120], outline=(150, 196, 196), width=4)
    d.rounded_rectangle([340, 520, 740, 900], radius=40, fill=(230, 244, 246), outline=(120, 160, 170), width=10)   # mirror
    d.rectangle([0, 1430, W, H], fill=(150, 186, 190))
    return g

def entrance():
    g = grad((236, 226, 210), (222, 210, 192)); d = ImageDraw.Draw(g)
    d.rectangle([0, 1290, W, H], fill=(176, 164, 152))                                         # floor (back edge at 1290)
    d.rectangle([300, 520, 780, 1290], fill=(150, 104, 72), outline=(96, 64, 44), width=12)    # door stands on the floor line
    d.ellipse([700, 930, 750, 980], fill=(230, 196, 90), outline=(120, 90, 30), width=6)
    d.rectangle([250, 1290, 830, 1320], fill=(150, 140, 130))                                  # door sill
    return g

def subway(t):
    g = Image.new("RGBA", (W, H), (232, 236, 240, 255)); d = ImageDraw.Draw(g)
    d.rectangle([0, 0, W, 360], fill=(214, 220, 228))                                           # ceiling
    for x in range(40, W, 260): d.rectangle([x, 380, x + 220, 440], fill=(250, 250, 250), outline=(200, 206, 214), width=4)  # ad panels
    for x0 in (60, 580):                                                                        # windows: morning sky, buildings rushing past (above-ground section)
        win = Image.new("RGBA", (440, 300), (0, 0, 0, 255)); wd = ImageDraw.Draw(win)
        for y in range(300):
            k = y / 300; wd.line([(0, y), (440, y)], fill=(round(150 + 90 * k), round(200 + 40 * k), round(245 - 10 * k)))
        wd.ellipse([300, 30, 380, 110], fill=(255, 244, 200))                                  # morning sun
        off = int(t * 700 + x0) % 1200
        for j, (bw, bh, col) in enumerate([(110, 170, (196, 208, 224)), (80, 120, (176, 190, 210)), (130, 210, (206, 216, 230)),
                                           (90, 140, (186, 198, 216)), (120, 190, (200, 210, 226)), (100, 130, (180, 194, 212))]):
            bx = j * 200 - off
            while bx < -200: bx += 1200
            wd.rectangle([bx, 300 - bh, bx + bw, 300], fill=col)
            for wy in range(300 - bh + 20, 290, 34):
                for wx in range(bx + 14, bx + bw - 14, 30): wd.rectangle([wx, wy, wx + 12, wy + 16], fill=(240, 246, 255))
        m = Image.new("L", (440, 300), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 439, 299], radius=36, fill=255)
        g.paste(win, (x0, 600), m)
        d.rounded_rectangle([x0, 600, x0 + 440, 900], radius=36, outline=(170, 178, 190), width=12)
    d.line([(0, 470), (W, 470)], fill=(160, 166, 176), width=12)                                # handle bar
    for x in range(90, W, 180):
        sw = math.sin(t * 5 + x) * 5
        d.line([(x, 470), (x + sw, 530)], fill=(160, 166, 176), width=6)
        d.ellipse([x + sw - 32, 530, x + sw + 32, 594], outline=(240, 200, 60), width=10)
    d.rounded_rectangle([20, 960, W - 20, 1100], radius=30, fill=(70, 110, 190))                # seat back
    d.rounded_rectangle([0, 1090, W, 1210], radius=24, fill=(60, 98, 176))                      # seat
    d.rectangle([0, 1210, W, 1290], fill=(190, 196, 204))                                       # seat base
    d.rectangle([0, 1290, W, H], fill=(150, 156, 166))                                          # floor
    d.rectangle([150, 360, 172, 1290], fill=(240, 200, 60))                                     # yellow pole
    return g

BED, BED_WARM, BATH, DOOR = bedroom(), bedroom(True), bathroom(), entrance()
IM = [cutout(f"{SRC}/b0{i}.png", 760) for i in range(8)]
IM[1] = cutout(f"{SRC}/b01.png", 900)   # flat lump is wider than Lv.2; match head size

def text(fr, s, y, size, fill=(255, 255, 255), a=1.0, stroke=7, scale=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W // 2, y), s, font=JUA(round(size * scale)), fill=fill + (round(255 * a),), anchor="mm",
           stroke_width=stroke, stroke_fill=(40, 30, 30, round(255 * a)))
    fr.alpha_composite(lay)

def badge(fr, lv, t, red=False):
    s = back(t / 0.35)
    if s <= 0.01: return
    w, h = round((300 if len(lv) <= 4 else 400) * s), round(130 * s)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([W // 2 - w // 2, 300 - h // 2, W // 2 + w // 2, 300 + h // 2], radius=round(40 * s),
                        fill=(230, 60, 60) if red else (255, 206, 60), outline=(40, 30, 30), width=8)
    d.text((W // 2, 300), lv, font=JUA(round(92 * s)), fill=(255, 255, 255) if red else (40, 30, 30), anchor="mm")
    fr.alpha_composite(lay)

def place(fr, im, x=0, y=0, scale=1.0, rot=0.0, base=1500):
    if scale != 1.0: im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))))
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(im, ((W - im.width) // 2 + round(x), base - im.height + round(y)))

def alarm_clock(fr, t):
    sh = math.sin(t * 60) * 10
    cx, cy = 150 + sh, 1400
    d = ImageDraw.Draw(fr)
    d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], fill=(240, 90, 80), outline=(40, 30, 30), width=8)
    d.ellipse([cx - 66, cy - 66, cx + 66, cy + 66], fill=(255, 255, 255), outline=(40, 30, 30), width=5)
    d.line([(cx, cy), (cx, cy - 50)], fill=(40, 30, 30), width=6)                       # minute hand at 12
    d.line([(cx, cy), (cx - 32 * 0.866, cy + 32 * 0.5)], fill=(40, 30, 30), width=9)       # hour hand at 8 -> 8:00 AM
    for dx in (-60, 60): d.ellipse([cx + dx - 32, cy - 128, cx + dx + 32, cy - 72], fill=(240, 90, 80), outline=(40, 30, 30), width=6)
    for k in range(3):   # ring lines
        a0 = -150 + k * 25; r = 130 + 10 * math.sin(t * 20)
        x1, y1 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
        d.line([(x1, y1), (x1 - 30 * math.cos(math.radians(a0)) * -1, y1 - 30 * math.sin(math.radians(a0)) * -1)], fill=(40, 30, 30), width=6)

def wind(fr, t):
    d = ImageDraw.Draw(fr)
    for i in range(7):
        y = 1050 + i * 55; x = (t * 1300 + i * 260) % (W + 400) - 300
        d.line([(x, y), (x + 170, y - 4)], fill=(120, 150, 190), width=7)

# (duration, draw)
def s_hook(t):
    fr = BED.copy()
    place(fr, IM[0], x=90, y=0, scale=1.0 + 0.04 * t); alarm_clock(fr, t)
    text(fr, "겨울 아침 이불 중독", 300, 104)
    text(fr, "몇 레벨까지 가봤니?", 440, 116, fill=(255, 214, 90))
    return fr

def s_lv(bg, im, lv, line, entry, red=False, extra=None, base=1500):
    def f(t):
        fr = (bg(t) if callable(bg) else bg).copy()
        if extra: extra(fr, t)
        e = ease(t / 0.45)
        if entry == "pop":     place(fr, im, scale=0.6 + 0.4 * back(t / 0.4), base=base)
        elif entry == "left":  place(fr, im, x=-900 * (1 - e), base=base)
        elif entry == "drop":  place(fr, im, y=-1100 * (1 - back(t / 0.5, 1.2)), base=base)
        elif entry == "tilt":  place(fr, im, scale=0.8 + 0.2 * e, rot=12 * (1 - e), base=base)
        elif entry == "right": place(fr, im, x=900 * (1 - e), base=base)
        elif entry == "zoom":  place(fr, im, scale=1.25 - 0.25 * e, base=base)
        else:                  place(fr, im)
        badge(fr, lv, t, red)
        text(fr, line, 450, 96, a=ease((t - 0.25) / 0.3))
        return fr
    return f

SCENES = [
    (2.0, s_hook),
    (3.0, s_lv(BED, IM[1], "Lv.1", "발가락 정찰", "pop")),
    (3.0, s_lv(BED, IM[2], "Lv.2", "날개만 출동", "left")),
    (3.0, s_lv(BED, IM[3], "Lv.3", "이불 망토 장착", "drop")),
    (3.0, s_lv(BATH, IM[4], "Lv.4", "이불 입고 양치", "tilt")),
    (3.0, s_lv(DOOR, IM[5], "Lv.5", "현관 앞 대치", "right", base=1500)),
    (3.6, s_lv(subway, IM[6], "Lv.MAX", "이불째 출근", "zoom", red=True, base=1500)),
]
def s_end(t):
    fr = BED_WARM.copy(); place(fr, IM[7], y=round(8 * math.sin(t * 3)))
    text(fr, "이불 밖은", 330, 120, a=ease(t / 0.4))
    text(fr, "위험해", 480, 140, fill=(255, 140, 120), a=ease((t - 0.5) / 0.4))
    return fr
SCENES.append((3.2, s_end))

TRANS = ["cut", "whip", "slide", "flash", "fade", "whip", "flash", "fade"]   # how scene k is entered
TD = 0.3
def frame(k, lt):
    fr = SCENES[k][1](lt)
    tr = TRANS[k]
    if k > 0 and lt < TD and tr != "cut":
        p = lt / TD; prev = SCENES[k - 1][1](SCENES[k - 1][0] - TD + lt)
        if tr == "fade":
            fr = Image.blend(prev, fr, ease(p))
        elif tr == "flash":
            fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 1 - ease(p))
        elif tr == "slide":
            out = Image.new("RGBA", (W, H)); o = round(W * ease(p))
            out.alpha_composite(prev, (-o, 0)); out.alpha_composite(fr, (W - o, 0)); fr = out
        elif tr == "whip":
            out = Image.new("RGBA", (W, H)); o = round(W * ease(p))
            out.alpha_composite(prev, (0, o)); out.alpha_composite(fr, (0, o - H)); fr = out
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
