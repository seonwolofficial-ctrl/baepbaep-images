"""Generic 'one card per item' reel (opening → N cards → ending), driven by a JSON config.

Usage: python3 tools/reel_cards.py config.json out.mp4
Config keys: src, files (list: opening, cards..., ending), header, open_lines [[text,size,color]], open_bubble,
cards [{label, sub, line, bg}], end_title, end_bubble, dur, label_style ("big" | "calendar"), open_bg, end_bg
"""
import subprocess, math, sys, json
from PIL import Image, ImageDraw, ImageFont

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
JUA = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", max(8, s))
GAEGU = lambda s: ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", max(8, s))

def load(path, size):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im); rgb = bg.convert("RGB")
    key = rgb.copy()
    for pt in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
        ImageDraw.floodfill(key, pt, (255, 0, 255), thresh=28)
    a = Image.new("L", im.size, 255); ap, kp = a.load(), key.load()
    for y in range(im.height):
        for x in range(im.width):
            if kp[x, y] == (255, 0, 255): ap[x, y] = 0
    out = rgb.convert("RGBA"); out.putalpha(a); out = out.crop(out.getbbox())
    s = size / max(out.width, out.height)
    return out.resize((round(out.width * s), round(out.height * s)), Image.LANCZOS)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def bubble(fr, text, cy, alpha=1.0):
    scale = 1.0 if len(text) < 16 else 0.88
    f = GAEGU(round(58 * scale)); tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f); w, h = r - l + 70, b - t + 46
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); A = round(255 * alpha)
    x0, y0 = (W - w) // 2, cy - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=28, fill=(255, 255, 255, A), outline=(30, 30, 30, A), width=4)
    d.polygon([(W // 2 - 22, y0 + 2), (W // 2 + 22, y0 + 2), (W // 2 + 4, y0 - 34)], fill=(255, 255, 255, A))
    d.line([(W // 2 - 22, y0), (W // 2 + 4, y0 - 34), (W // 2 + 22, y0)], fill=(30, 30, 30, A), width=4)
    d.text((W // 2, cy), text, font=f, fill=(30, 30, 30, A), anchor="mm"); fr.alpha_composite(lay)

def calendar_label(fr, text, cy, k):
    """Tear-off calendar page that flips in (k: 0..1)."""
    w, h = 420, 230; page = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(page)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill="white", outline=(40, 40, 40), width=5)
    d.rounded_rectangle([0, 0, w - 1, 62], radius=22, fill=(226, 72, 72), outline=(40, 40, 40), width=5)
    d.rectangle([5, 40, w - 6, 62], fill=(226, 72, 72)); d.line([(0, 62), (w, 62)], fill=(40, 40, 40), width=5)
    for x in (110, w - 110): d.ellipse([x - 12, 18, x + 12, 42], fill=(40, 40, 40))
    d.text((w // 2, 148), text, font=JUA(110), fill=(40, 30, 30), anchor="mm")
    sy = max(0.02, back(k)); im = page.resize((w, max(1, round(h * sy))))
    fr.alpha_composite(im, ((W - w) // 2, cy - im.height // 2))

STAMP = GAEGU(40)
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
snaps = []; fc = [0]
def emit(fr):
    d = ImageDraw.Draw(fr)
    d.text((40, 1590), "@baepbaep_official", font=STAMP, fill=(255, 255, 255, 170), stroke_width=2, stroke_fill=(120, 120, 120, 120))
    rgb = fr.convert("RGB"); proc.stdin.write(rgb.tobytes())
    if fc[0] % 20 == 0: snaps.append(rgb.resize((216, 384)))
    fc[0] += 1

files = [f"{cfg['src']}/{f}" for f in cfg["files"]]
OB = tuple(cfg.get("open_bg", (255, 246, 214))); EB = tuple(cfg.get("end_bg", OB))

# opening
op = load(files[0], 820)
for f in range(round(2.0 * FPS)):
    t = f / FPS; fr = Image.new("RGBA", (W, H), OB + (255,)); d = ImageDraw.Draw(fr); s = max(0.2, back(t / 0.35))
    for (txt, size, col), y in zip(cfg["open_lines"], (330, 450)):
        d.text((W // 2, y), txt, font=JUA(round(size * s)), fill=tuple(col), anchor="mm", stroke_width=3, stroke_fill=(255, 255, 255))
    fr.alpha_composite(op, ((W - op.width) // 2, 560 + round(8 * math.sin(t * 6))))
    if t > 0.7: bubble(fr, cfg["open_bubble"], 1460, ease((t - 0.7) / 0.2))
    emit(fr)

# cards
styles = ["left", "pop", "drop", "right", "spin", "rise"]
DUR = cfg.get("dur", 3.0); prev = OB
TS = cfg.get("transition_scale", 1.0)  # >1 = slower entrances
for k, c in enumerate(cfg["cards"]):
    bird = load(files[k + 1], 760); st = styles[(k * 5 + k // 3) % len(styles)]; bg = tuple(c["bg"])
    for f in range(round(DUR * FPS)):
        t = f / FPS; wipe = ease(t / (0.18 * TS))
        fr = Image.new("RGBA", (W, H), prev + (255,)); bgl = Image.new("RGBA", (W, H), bg + (255,))
        if st in ("left", "spin"): fr.paste(bgl.crop((0, 0, round(W * wipe), H)), (0, 0))
        elif st == "right": fr.paste(bgl.crop((W - round(W * wipe), 0, W, H)), (W - round(W * wipe), 0))
        else: fr.paste(bgl.crop((0, 0, W, round(H * wipe))), (0, 0))
        d = ImageDraw.Draw(fr)
        d.text((W // 2, 170), cfg["header"], font=JUA(46), fill=(90, 80, 80), anchor="mm")
        if cfg.get("label_style") == "calendar":
            calendar_label(fr, c["label"], 330, (t - 0.02) / (0.3 * TS)); d = ImageDraw.Draw(fr); sub_y = 495
        else:
            sl = max(0.05, back((t - 0.05) / 0.25))
            d.text((W // 2, 330), c["label"], font=JUA(round(130 * sl)), fill=(40, 30, 30), anchor="mm", stroke_width=6, stroke_fill=(255, 255, 255)); sub_y = 470
        ja = ease((t - 0.15 * TS) / (0.2 * TS))
        if ja > 0.02: d.text((W // 2, sub_y + round(30 * (1 - ja))), c["sub"], font=JUA(72), fill=(220, 70, 70), anchor="mm", stroke_width=3, stroke_fill=(255, 255, 255))
        e = ease(t / (0.28 * TS)); top = 580; bx, by = (W - bird.width) // 2, top; im = bird
        if st == "left": bx -= round(900 * (1 - e))
        elif st == "right": bx += round(900 * (1 - e))
        elif st == "drop": by -= round(1100 * (1 - e) ** 2)
        elif st == "rise": by += round(900 * (1 - e))
        elif st in ("pop", "spin"):
            s = max(0.1, back(t / (0.3 * TS)) if st == "pop" else ease(t / (0.3 * TS)))
            im = bird.resize((round(bird.width * s), round(bird.height * s)))
            if st == "spin": im = im.rotate(360 * (1 - s), expand=True, resample=Image.BICUBIC)
            bx, by = (W - im.width) // 2, top + (bird.height - im.height) // 2
        if t > 0.3 * TS: by += round(6 * math.sin((t - 0.3) * 10))
        fr.alpha_composite(im, (bx, by))
        if t > 0.32 * TS: bubble(fr, c["line"], 1440, ease((t - 0.32 * TS) / (0.12 * TS)))
        emit(fr)
    prev = bg

# ending
end = load(files[-1], 860)
for f in range(round(2.6 * FPS)):
    t = f / FPS; fr = Image.new("RGBA", (W, H), EB + (255,)); d = ImageDraw.Draw(fr); a = ease(t / 0.3)
    d.text((W // 2, 360), cfg["end_title"], font=JUA(round(96 * max(0.2, back(t / 0.35)))), fill=(40, 30, 30), anchor="mm")
    fr.alpha_composite(end, ((W - end.width) // 2, 600 + round(20 * (1 - a))))
    if t > 0.6: bubble(fr, cfg["end_bubble"], 1440, ease((t - 0.6) / 0.2))
    emit(fr)
proc.stdin.close(); proc.wait()
sheet = Image.new("RGB", (216 * 10, 384 * ((len(snaps) + 9) // 10)), "white")
for k, s_ in enumerate(snaps): sheet.paste(s_, ((k % 10) * 216, (k // 10) * 384))
sheet.save(OUT.replace(".mp4", "_sheet.jpg"))
