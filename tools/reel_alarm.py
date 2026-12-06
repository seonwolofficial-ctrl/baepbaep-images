"""Reel: 알람 5개 맞춘 사람의 아침 — big digital clock on top, alarm rings shake it, 뱁뱁이 sinks deeper each time, then panic and sprint."""
import subprocess, math, sys, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from cutout import cutout

SRC = "assets/alarm"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/alarm/reel_alarm.mp4"
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
JUA = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", max(8, s))
GAEGU = lambda s: ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", max(8, s))
random.seed(9)

SCENES = [  # time, line, seconds, alarm rings?, panic?
    ("7:30", "오늘은 진짜 일찍 일어날 거임", 3.0, True, False),
    ("7:40", "10분만...", 2.6, True, False),
    ("7:50", "이건 예비 알람이니까", 2.8, True, False),
    ("8:00", "아직 괜찮음 (괜찮지 않음)", 3.0, True, False),
    ("8:10", "마지막 알람은 진짜 마지막임", 3.2, True, False),
    ("8:47", "...?", 2.6, False, True),
    ("8:48", "(전력 질주)", 2.6, False, True),
]

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def clock(fr, text, cx, cy, red=False, shake=(0, 0), scale=1.0):
    w, h = round(600 * scale), round(250 * scale)
    lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([20, 20, w + 20, h + 20], radius=round(46 * scale), fill=(38, 40, 52), outline=(20, 20, 26), width=8)
    d.rounded_rectangle([46, 46, w - 6, h - 6], radius=round(30 * scale), fill=(20, 22, 30))
    col = (255, 70, 70) if red else (120, 255, 170)
    d.text(((w + 40) // 2, (h + 40) // 2 + 4), text, font=JUA(round(170 * scale)), fill=col, anchor="mm")
    d.text((w - 8, 78), "AM", font=JUA(round(36 * scale)), fill=col, anchor="rm")
    fr.alpha_composite(lay, (cx - lay.width // 2 + shake[0], cy - lay.height // 2 + shake[1]))

def bubble(fr, text, cy, alpha=1.0):
    f = GAEGU(60); tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f); w, h = r - l + 70, b - t + 46
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); A = round(255 * alpha)
    x0, y0 = (W - w) // 2, cy - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=28, fill=(255, 255, 255, A), outline=(30, 30, 30, A), width=4)
    d.text((W // 2, cy), text, font=f, fill=(30, 30, 30, A), anchor="mm"); fr.alpha_composite(lay)

def ring_text(fr, t):
    """'삐비빅' bursts on both sides of the clock while the alarm rings."""
    if t > 0.9: return
    a = 1 - max(0, (t - 0.6) / 0.3); d = ImageDraw.Draw(fr)
    for (x, y, rot) in [(150, 250, 14), (930, 250, -14)]:
        lay = Image.new("RGBA", (300, 120), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((150, 60), "삐비빅!", font=JUA(64), fill=(230, 60, 60, round(255 * a)), anchor="mm", stroke_width=4, stroke_fill=(255, 255, 255, round(255 * a)))
        lay = lay.rotate(rot + 6 * math.sin(t * 40), expand=True, resample=Image.BICUBIC)
        fr.alpha_composite(lay, (x - lay.width // 2, y - lay.height // 2))

STAMP = GAEGU(40)
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
snaps = []; fc = [0]
def emit(fr):
    ImageDraw.Draw(fr).text((40, 1590), "@baepbaep_official", font=STAMP, fill=(150, 150, 150, 200))
    rgb = fr.convert("RGB"); proc.stdin.write(rgb.tobytes())
    if fc[0] % 18 == 0: snaps.append(rgb.resize((216, 384)))
    fc[0] += 1

MORNING = (252, 247, 236); PANIC = (255, 226, 222)
birds = [cutout(f"{SRC}/l{i:02d}.png", 860) for i in range(8)]

# title (1.8 s) — big text, and the very first frame is already readable (it can become the cover)
for f in range(round(1.8 * FPS)):
    t = f / FPS; fr = Image.new("RGBA", (W, H), MORNING + (255,)); d = ImageDraw.Draw(fr); s = 0.75 + 0.25 * back(t / 0.3)
    d.text((W // 2, 560), "알람 5개 맞춘", font=JUA(round(150 * s)), fill=(40, 30, 30), anchor="mm")
    d.text((W // 2, 740), "사람의 아침", font=JUA(round(170 * s)), fill=(230, 90, 60), anchor="mm", stroke_width=6, stroke_fill=(255, 255, 255))
    clock(fr, "7:29", W // 2, 1110, scale=1.15)
    emit(fr)

prev_bird = None; prev_bg = MORNING
for k, (tm, line, dur, rings, panic) in enumerate(SCENES):
    bird = birds[k]; bg = PANIC if panic else MORNING
    for f in range(round(dur * FPS)):
        t = f / FPS
        fr = Image.new("RGBA", (W, H), bg + (255,))
        if panic and k == 5 and t < 0.25:  # red flash on waking up late
            fr = Image.blend(fr, Image.new("RGBA", (W, H), (235, 50, 50, 255)), 0.6 * (1 - t / 0.25))
        sh = (0, 0)
        if rings and t < 0.9: sh = (round(random.uniform(-10, 10)), round(random.uniform(-6, 6)))
        if panic and k == 5 and t < 0.6: sh = (round(random.uniform(-22, 22)), round(random.uniform(-14, 14)))
        if panic and k == 6: sh = (round(random.uniform(-5, 5)), 0)
        blink = panic and int(t * 4) % 2 == 0
        clock(fr, tm, W // 2, 300, red=panic, shake=sh, scale=1.0 if not blink else 1.04)
        if rings: ring_text(fr, t)
        # bird: scenes 1-5 crossfade from the previous bed pose, 6 jolts up, 7 sprints across
        bx, by = (W - bird.width) // 2, 520 + (860 - bird.height) // 2
        if k == 6:
            bx = round(-bird.width + (W + bird.width) * 0.45 * min(1, t / 1.0) + max(0, t - 1.6) * 900)
            by += round(14 * abs(math.sin(t * 16)))
        if k == 5:
            by -= round(60 * (1 - ease(t / 0.25)) * math.sin(min(1, t / 0.25) * math.pi))
        if prev_bird is not None and k <= 4 and t < 0.3:
            a = ease(t / 0.3)
            pb = prev_bird.copy(); pb.putalpha(pb.getchannel("A").point(lambda v: round(v * (1 - a))))
            fr.alpha_composite(pb, ((W - pb.width) // 2, 520 + (860 - pb.height) // 2))
            nb = bird.copy(); nb.putalpha(nb.getchannel("A").point(lambda v: round(v * a)))
            fr.alpha_composite(nb, (bx, by))
        else:
            fr.alpha_composite(bird, (bx, by))
        if t > 0.35: bubble(fr, line, 1470, ease((t - 0.35) / 0.15))
        emit(fr)
    prev_bird = bird; prev_bg = bg

# ending (3 s)
end = birds[7]
for f in range(round(3.0 * FPS)):
    t = f / FPS; fr = Image.new("RGBA", (W, H), MORNING + (255,)); d = ImageDraw.Draw(fr)
    d.text((W // 2, 330), "알람 5개 동지", font=JUA(round(100 * max(0.2, back(t / 0.35)))), fill=(40, 30, 30), anchor="mm")
    d.text((W // 2, 450), "여기 손", font=JUA(round(90 * max(0.2, back((t - 0.2) / 0.35)))), fill=(230, 90, 60), anchor="mm", stroke_width=4, stroke_fill=(255, 255, 255))
    fr.alpha_composite(end, ((W - end.width) // 2, 560 + round(10 * math.sin(t * 5))))
    if t > 0.7: bubble(fr, "알람 5개 동지 소환하기", 1470, ease((t - 0.7) / 0.2))
    emit(fr)
proc.stdin.close(); proc.wait()
sheet = Image.new("RGB", (216 * 10, 384 * ((len(snaps) + 9) // 10)), "white")
for k, s_ in enumerate(snaps): sheet.paste(s_, ((k % 10) * 216, (k // 10) * 384))
sheet.save(OUT.replace(".mp4", "_sheet.jpg"))
