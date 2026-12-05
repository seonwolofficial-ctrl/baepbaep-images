"""Reel: '반지의 제왕 신작 개봉까지 1년 남음 / 나 벌써 엘프 됨' — title tease, slam reveal, elf heron, then 뱁뱁이 punchline."""
import subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

SRC = "/home/claude/reel3/ep02_clean.png"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/reel3/reel_elf.mp4"
W, H, FPS, TOP = 1080, 1920, 30, 250
B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
M = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
GAEGU = "/home/claude/fonts/Gaegu-Bold.ttf"
scene = Image.open(SRC).convert("RGB")

def ease(t): return 1 - (1 - min(max(t, 0), 1)) ** 3
def back(t, s=1.8):
    t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def text_layer(txt, font, size, color, alpha=1.0, scale=1.0):
    f = ImageFont.truetype(font, max(8, round(size * scale)))
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), txt, font=f)
    im = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 10 - t), txt, font=f, fill=color + (round(255 * alpha),))
    return im

def paste_c(fr, im, cx, cy): fr.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))

proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
stamp = text_layer("@baepbaep_official", GAEGU, 40, (255, 255, 255), 0.55)
snaps = []
TOTAL = 9.0
for i in range(round(TOTAL * FPS)):
    t = i / FPS
    # scene lighting: dark until the slam (2.0 s), then lights up fast
    light = 0.0 if t < 2.0 else ease((t - 2.0) / 0.25)
    # camera: wide, then (from 4.2 s) a slow push toward 뱁뱁이 (lower right)
    z = 1.0 + (0.22 * ease((t - 4.2) / 1.4) if t > 4.2 else 0)
    sw, sh = round(1080 * z), round(1350 * z)
    big = scene.resize((sw, sh), Image.LANCZOS) if z != 1 else scene
    fx, fy = 0.80, 0.72
    x0 = min(max(round(fx * sw - 540 * (1 + (z - 1) * 1.0)), 0), sw - 1080) if z != 1 else 0
    y0 = min(max(round(fy * sh - 675 * (1 + (z - 1) * 1.0)), 0), sh - 1350) if z != 1 else 0
    view = big.crop((x0, y0, x0 + 1080, y0 + 1350))
    view = ImageEnhance.Brightness(view).enhance(0.12 + 0.88 * light)
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    fr.paste(view, (0, TOP))
    # flash on the slam
    if 2.0 <= t < 2.2:
        fl = Image.new("RGBA", (W, H), (255, 250, 235, round(120 * (1 - (t - 2.0) / 0.2))))
        fr.alpha_composite(fl)
    # line 1 fades/slides in, stays until the push-in
    a1 = ease((t - 0.3) / 0.5) * (1 - ease((t - 4.2) / 0.4))
    if a1 > 0.01:
        paste_c(fr, text_layer("반지의 제왕 신작 개봉까지 1년 남음", M, 46, (235, 230, 220), a1), 540, TOP + 150 - round(20 * (1 - ease((t - 0.3) / 0.5))))
    # line 2 slams in with overshoot
    if t >= 2.0:
        s = 1.45 - 0.45 * back((t - 2.0) / 0.3)
        a2 = 1 - ease((t - 4.2) / 0.4)
        if a2 > 0.01:
            paste_c(fr, text_layer("나 벌써 엘프 됨", B, 96, (255, 255, 255), a2, s), 540, TOP + 260)
    # punchline pops near 뱁뱁이 after the push-in, with a tiny wobble
    if t >= 5.4:
        k = back((t - 5.4) / 0.25)
        im = text_layer("(활은 문방구에서 삼)", M, 54, (250, 225, 190), 1.0, max(0.2, k))
        im = im.rotate(3 * math.sin((t - 5.4) * 6) * max(0, 1 - (t - 5.4) / 1.2), resample=Image.BICUBIC, expand=True)
        paste_c(fr, im, 700, 760)
    fr.alpha_composite(stamp, (30, TOP + 1350 - 70))
    rgb = fr.convert("RGB")
    proc.stdin.write(rgb.tobytes())
    if i % 15 == 0: snaps.append(rgb.resize((216, 384)))
proc.stdin.close(); proc.wait()
sheet = Image.new("RGB", (216 * 9, 384 * ((len(snaps) + 8) // 9)), "white")
for k, s_ in enumerate(snaps): sheet.paste(s_, ((k % 9) * 216, (k // 9) * 384))
sheet.save(OUT.replace(".mp4", "_sheet.jpg"))
