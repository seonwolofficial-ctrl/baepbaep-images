"""Reel: 문무 오마주 — 고구려 장군 뱁뱁이 (serious, fades) → reveal: watching the drama on the sofa."""
import subprocess, math, sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from cutout import cutout

SRC = "assets/yeon"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/yeon/reel_yeon.mp4"
W, H, FPS = 1080, 1920, 30
SERIF = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", s, index=1)
JUA = lambda s: ImageFont.truetype("/home/claude/fonts/Jua-Regular.ttf", s)
GAEGU = ImageFont.truetype("/home/claude/fonts/Gaegu-Bold.ttf", 40)
random.seed(4)

hero = cutout(f"{SRC}/z00.png", 760)
sofa = cutout(f"{SRC}/z01.png", 820)
hug = cutout(f"{SRC}/z02.png", 800)
sil = hero.copy(); sil = Image.merge("RGBA", (*[Image.new("L", sil.size, 30)] * 3, sil.getchannel("A")))

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def grad(top, bot):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(H):
        k = y / H; d.line([(0, y), (W, y)], fill=tuple(round(top[i] * (1 - k) + bot[i] * k) for i in range(3)) + (255,))
    return g
NIGHT = grad((14, 18, 40), (44, 52, 90)); DAWN = grad((60, 50, 90), (250, 160, 90)); ROOM = grad((255, 236, 210), (250, 214, 180))

def text(fr, s, y, font, fill=(245, 240, 225), a=1.0, stroke=0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W // 2, y), s, font=font, fill=fill + (round(255 * a),), anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0, round(160 * a)))
    fr.alpha_composite(lay)

def flag(fr, x, y, h, t, col, w=120, phase=0.0):
    d = ImageDraw.Draw(fr)
    d.line([(x, y), (x, y - h)], fill=(30, 25, 25), width=max(2, h // 60))
    pts = []
    for i in range(13):
        u = i / 12; wav = math.sin(t * 5 + u * 5 + phase) * w * 0.12 * u
        pts.append((x + u * w, y - h + wav))
    for i in range(12, -1, -1):
        u = i / 12; wav = math.sin(t * 5 + u * 5 + phase) * w * 0.12 * u
        pts.append((x + u * w, y - h + w * 0.6 + wav))
    d.polygon(pts, fill=col)

def wall(fr, top, light=1.0):
    d = ImageDraw.Draw(fr)
    base = tuple(round(c * light) for c in (92, 84, 78)); line = tuple(round(c * light) for c in (60, 54, 50))
    d.rectangle([0, top, W, H], fill=base)
    for r, y in enumerate(range(top, H, 70)):
        d.line([(0, y), (W, y)], fill=line, width=4)
        off = 0 if r % 2 == 0 else 80
        for x in range(-off, W, 160): d.line([(x, y), (x, y + 70)], fill=line, width=4)
    for x in range(0, W, 180): d.rectangle([x, top - 70, x + 100, top], fill=base, outline=line, width=4)  # battlements

ARMY = sorted([(random.randint(-40, W), random.randint(0, 420), random.random() * 6) for _ in range(48)], key=lambda a: a[1])

def scene(k, t, dur):
    if k == 0:   # 645년, 요동
        fr = NIGHT.copy(); flag(fr, 380, 1300, 520, t, (150, 30, 30), w=300)
        text(fr, "645년, 요동", 520, SERIF(96), a=ease((t - 0.4) / 0.8))
    elif k == 1: # army on the horizon
        fr = NIGHT.copy(); d = ImageDraw.Draw(fr); hy = 1150
        d.rectangle([0, hy, W, H], fill=(20, 22, 34))
        for x, dy, ph in ARMY:
            s = 0.3 + dy / 700; c = 120 + round(dy / 5)
            flag(fr, x, hy + dy, round(240 * s), t, (c + 60, c + 30, 60), w=round(90 * s), phase=ph)
        text(fr, "당 태종의 대군이 몰려왔다", 520, SERIF(76), a=ease((t - 0.3) / 0.8))
    elif k == 2: # 장군 뱁뱁이 on the wall, slow push
        fr = NIGHT.copy(); flag(fr, 860, 1420, 530, t, (150, 30, 30), w=170); wall(fr, 1380, 0.8)
        z = 1 + 0.06 * t / dur; im = hero.resize((round(hero.width * z), round(hero.height * z)))
        fr.alpha_composite(im, ((W - im.width) // 2 - 60, 1390 - im.height))
        text(fr, "고구려는 물러서지 않았다", 400, SERIF(80), a=ease((t - 0.4) / 0.8))
    elif k == 3: # close-up, no text
        fr = NIGHT.copy()
        z = 2.0 + 0.15 * t / dur; im = hero.resize((round(hero.width * z), round(hero.height * z)))
        fr.alpha_composite(im, ((W - im.width) // 2, 1250 - round(im.height * 0.62)))
        d = ImageDraw.Draw(fr)
        for i in range(6):  # wind
            y = 300 + i * 230; x = (t * 900 + i * 300) % (W + 400) - 200
            d.line([(x, y), (x + 160, y - 6)], fill=(200, 210, 240, 120), width=4)
    elif k == 4: # dawn, silhouette
        fr = DAWN.copy(); d = ImageDraw.Draw(fr)
        r = 170; cy = 1180 - round(80 * t / dur); d.ellipse([W // 2 - r, cy - r, W // 2 + r, cy + r], fill=(255, 220, 150))
        flag(fr, 860, 1420, 530, t, (40, 25, 30), w=170); wall(fr, 1380, 0.35)
        fr.alpha_composite(sil, ((W - sil.width) // 2 - 60, 1390 - sil.height))
        text(fr, "과연 요동을 지켜낼 수 있을까", 420, SERIF(68), fill=(40, 28, 30), a=ease((t - 0.4) / 0.8))
    elif k == 5: # reveal: sofa
        fr = ROOM.copy(); d = ImageDraw.Draw(fr)
        d.rectangle([0, 1420, W, H], fill=(214, 176, 140))
        fr.alpha_composite(sofa, ((W - sofa.width) // 2, 1450 - sofa.height))
        text(fr, "...이라는 드라마를", 300, JUA(80), fill=(60, 40, 30), a=ease((t - 0.2) / 0.4))
        text(fr, "요즘 매주 본다", 410, JUA(96), fill=(220, 80, 50), a=ease((t - 0.9) / 0.4), stroke=0)
        if t < 0.25: fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 1 - t / 0.25)
    else:        # ending
        fr = ROOM.copy()
        fr.alpha_composite(hug, ((W - hug.width) // 2, 1480 - hug.height + round(10 * math.sin(t * 4))))
        text(fr, "문무 보느라 주말 순삭", 300, JUA(88), fill=(60, 40, 30), a=ease(t / 0.4))
        text(fr, "다음 화 언제 나와요", 420, JUA(96), fill=(220, 80, 50), a=ease((t - 0.7) / 0.4))
    ImageDraw.Draw(fr).text((40, 1590), "@baepbaep_official", font=GAEGU, fill=(200, 200, 200, 200))
    return fr

def hook(t, dur):    # first frame must already say what this is: no fade from black
    fr = NIGHT.copy(); wall(fr, 1500, 0.8); flag(fr, 900, 1540, 560, t, (150, 30, 30), w=190)
    z = 1.05 + 0.05 * t / dur; im = hero.resize((round(hero.width * z), round(hero.height * z)))
    fr.alpha_composite(im, ((W - im.width) // 2 - 40, 1510 - im.height))
    text(fr, "사극 보다가", 330, JUA(110), fill=(255, 255, 255), stroke=6)
    text(fr, "장군 된 뱁새", 470, JUA(130), fill=(255, 214, 90), stroke=6)
    ImageDraw.Draw(fr).text((40, 1590), "@baepbaep_official", font=GAEGU, fill=(200, 200, 200, 200))
    return fr

_scene = scene
def scene(k, t, dur):
    return hook(t, dur) if k == 0 else _scene(k - 1, t, dur)

DURS = [1.8, 3.0, 3.2, 3.8, 2.6, 3.4, 3.6, 3.4]
FADE = 0.6                     # crossfade length between the serious scenes
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
starts = [sum(DURS[:i]) for i in range(len(DURS))]; total = sum(DURS); snaps = []
for i in range(round(total * FPS)):
    t = i / FPS
    k = max(j for j in range(len(DURS)) if starts[j] <= t)
    lt = t - starts[k]
    fr = scene(k, lt, DURS[k])
    if 1 <= k <= 5 and lt < FADE:   # crossfade from the previous scene (the sofa reveal cuts with a white flash instead)
        prev = scene(k - 1, DURS[k - 1] - FADE + lt, DURS[k - 1])
        fr = Image.blend(prev, fr, ease(lt / FADE))
    if k == 7 and lt < 0.4:
        prev = scene(6, DURS[6] - 0.4 + lt, DURS[6]); fr = Image.blend(prev, fr, ease(lt / 0.4))
    if t > total - 0.6:       # gentle fade out at the end
        fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.0)
    rgb = fr.convert("RGB"); proc.stdin.write(rgb.tobytes())
    if i % 15 == 0: snaps.append(rgb.resize((216, 384)))
proc.stdin.close(); proc.wait()
sheet = Image.new("RGB", (216 * 10, 384 * ((len(snaps) + 9) // 10)), "white")
for k, s_ in enumerate(snaps): sheet.paste(s_, ((k % 10) * 216, (k // 10) * 384))
sheet.save(OUT.replace(".mp4", "_sheet.jpg"))
