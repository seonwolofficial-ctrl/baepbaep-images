"""Reel: 2000 vs 2026 '도와주세요' meme — top panel first, a pause, then the bottom panel drops in."""
import subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/reel4/reel_then_now.mp4"
W, H, FPS = 1080, 1920, 30
R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
M = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
GAEGU = "/home/claude/fonts/Gaegu-Bold.ttf"
JUA = "/home/claude/fonts/Jua-Regular.ttf"
PW, PH = 1080, 673
TOP = 250                      # the 1080x1350 meme sits at y=250..1600
random.seed(1)

def panel(path):
    im = Image.open(path).convert("RGB"); w, h = im.size
    ch = round(w * PH / PW); y0 = max(0, (h - ch) // 2)
    return im.crop((0, y0, w, y0 + ch)).resize((PW, PH), Image.LANCZOS)

top = panel("assets/baby_v1.png")
bot = panel("assets/meme/adult_v9.png")
tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))

def badge_img(text):
    f = ImageFont.truetype(R, 66); l, t, r, b = tmp.textbbox((0, 0), text, font=f)
    im = Image.new("RGBA", (r - l + 68, b - t + 36), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=16, fill="black")
    d.text((34 - l, 18 - t), text, font=f, fill="white"); return im

def caption_img(text):
    lines = text.split("|"); f = ImageFont.truetype(M, 52); lh = 70
    bw = round(max(tmp.textlength(s, font=f) for s in lines)) + 64; bh = lh * len(lines) + 36
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=14, fill="black")
    for i, s in enumerate(lines): d.text((bw / 2, 18 + lh * i + lh / 2), s, font=f, fill="white", anchor="mm")
    return im

B1, B2 = badge_img("2000"), badge_img("2026")
C1, C2 = caption_img("내가 크면 가난한 사람들을|도와주면서 살아갈거야"), caption_img("도와주세요")
hook_f = ImageFont.truetype(JUA, 64); stamp_f = ImageFont.truetype(GAEGU, 40); mid_f = ImageFont.truetype(JUA, 60)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def scaled(im, s):
    s = max(s, 0.05); return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)

proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
snaps = []
T_DROP = 3.6
for i in range(round(9.5 * FPS)):
    t = i / FPS
    fr = Image.new("RGBA", (W, H), (255, 255, 255, 255)); d = ImageDraw.Draw(fr)
    d.text((W // 2, 140), "어릴 적 꿈 근황", font=hook_f, fill=(30, 30, 30), anchor="mm")
    # shake after the drop
    sx = sy = 0
    if T_DROP + 0.25 <= t < T_DROP + 0.6:
        k = 1 - (t - T_DROP - 0.25) / 0.35; sx, sy = round(random.uniform(-14, 14) * k), round(random.uniform(-10, 10) * k)
    # top panel: fades/slides up in the first 0.4 s
    a = ease(t / 0.4)
    tp = top.copy().convert("RGBA"); tp.putalpha(round(255 * a))
    fr.alpha_composite(tp, (sx, TOP + round(40 * (1 - a)) + sy))
    if t > 0.35: fr.alpha_composite(scaled(B1, back((t - 0.35) / 0.25)), (W - 30 - round(B1.width * back((t - 0.35) / 0.25)), TOP + 30 + sy))
    if t > 0.8:  # caption box grows in
        c = scaled(C1, back((t - 0.8) / 0.3)); fr.alpha_composite(c, ((W - c.width) // 2 + sx, TOP + PH - 40 - C1.height + (C1.height - c.height) // 2 + sy))
    # divider
    d.rectangle([0, TOP + PH, W, TOP + PH + 3], fill="black")
    # waiting area before the drop
    if 2.0 <= t < T_DROP:
        k = ease((t - 2.0) / 0.3)
        d.text((W // 2, TOP + PH + 4 + PH // 2), "그리고 26년 후...", font=mid_f, fill=(90, 90, 90, round(255 * k)), anchor="mm")
    # bottom panel drops in from above with a thud
    if t >= T_DROP:
        k = min((t - T_DROP) / 0.25, 1); y = TOP + PH + 4 - round((PH + 200) * (1 - k) ** 2)
        fr.alpha_composite(bot.convert("RGBA"), (sx, y + sy))
        d.rectangle([0, TOP + PH, W, TOP + PH + 3], fill="black")
        if t > T_DROP + 0.3:
            fr.alpha_composite(scaled(B2, back((t - T_DROP - 0.3) / 0.25)), (W - 30 - round(B2.width * back((t - T_DROP - 0.3) / 0.25)), TOP + PH + 4 + 30 + sy))
        if t > T_DROP + 1.1:  # the punchline lands a beat later
            c = scaled(C2, back((t - T_DROP - 1.1) / 0.3)); fr.alpha_composite(c, ((W - c.width) // 2 + sx, TOP + 1350 - 40 - C2.height + (C2.height - c.height) // 2 + sy))
    d.text((40, TOP + 1350 - 60), "@baepbaep_official", font=stamp_f, fill=(150, 150, 150))
    rgb = fr.convert("RGB"); proc.stdin.write(rgb.tobytes())
    if i % 15 == 0: snaps.append(rgb.resize((216, 384)))
proc.stdin.close(); proc.wait()
sheet = Image.new("RGB", (216 * 10, 384 * ((len(snaps) + 9) // 10)), "white")
for k, s_ in enumerate(snaps): sheet.paste(s_, ((k % 10) * 216, (k // 10) * 384))
sheet.save(OUT.replace(".mp4", "_sheet.jpg"))
