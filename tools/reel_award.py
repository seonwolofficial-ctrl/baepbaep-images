"""Reel: 오늘 버틴 나에게 주는 상장 — certificate unrolls, stamp slams, 뱁뱁이 reacts. Grand prize on gold."""
import subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont

SRC = "assets/award"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/award/reel_award.mp4"
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
SERIF_B = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", s, index=1)
SERIF_M = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Medium.ttc", s, index=1)
JUA = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", max(8, s))
GAEGU = lambda s: ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", max(8, s))
random.seed(5)

AWARDS = [
    ("월요일 출근상", "위 새는 알람을 세 번 끄고도|끝내 출근하였으므로|이 상장을 수여함"),
    ("답장 완료상", "위 새는 메시지를 읽은 지|6시간 만에 답장하는 용기를|보였으므로 이 상장을 수여함"),
    ("메뉴 결정상", "위 새는 30분 고민 끝에|어제와 같은 메뉴를 골랐으므로|이 상장을 수여함"),
    ("참을 인 세 번 상", "위 새는 오늘 회의에서|세 번 참았으므로|이 상장을 수여함"),
    ("거절 실패상", "위 새는 부탁을 거절하지 못하고|웃으며 수락하였으므로|이 상장을 수여함"),
    ("퇴근 후 샤워상", "위 새는 소파에 누운 뒤|다시 일어나 씻는 기적을|이루었으므로 이 상장을 수여함"),
    ("금요일 생존상", "위 새는 월화수목을 버티고|금요일에 도달하였으므로|이 상장을 수여함"),
    ("대상: 오늘도 버팀상", "위 새는 특별한 일은 없었지만|오늘 하루를 무사히 버텼으므로|이 상장을 수여함"),
]

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from cutout import cutout
def load(i, size): return cutout(f"{SRC}/a{i:02d}.png", size)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

CW, CH = 900, 760
def certificate(name, body, grand=False, extra=None):
    c = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    paper = (255, 251, 236) if not grand else (255, 247, 214)
    d.rectangle([0, 0, CW - 1, CH - 1], fill=paper)
    gold = (196, 150, 52)
    d.rectangle([14, 14, CW - 15, CH - 15], outline=gold, width=10)
    d.rectangle([34, 34, CW - 35, CH - 35], outline=gold, width=3)
    for (x, y) in [(34, 34), (CW - 35, 34), (34, CH - 35), (CW - 35, CH - 35)]:
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=gold)
    d.text((CW // 2, 120), "상    장", font=SERIF_B(92), fill=(50, 35, 25), anchor="mm")
    d.text((CW // 2, 225), name, font=SERIF_B(52 if len(name) < 10 else 46), fill=(170, 40, 40) if grand else (60, 45, 35), anchor="mm")
    d.text((CW - 90, 300), "성명: 뱁뱁이", font=SERIF_M(38), fill=(60, 45, 35), anchor="rm")
    for i, line in enumerate(body.split("|")):
        d.text((CW // 2, 400 + i * 62), line, font=SERIF_M(42), fill=(50, 40, 30), anchor="mm")
    y_extra = 400 + len(body.split("|")) * 62
    if extra: d.text((CW // 2, y_extra + 10), extra, font=SERIF_B(46), fill=(170, 40, 40), anchor="mm")
    d.text((CW // 2 - 60, CH - 95), "하루 버티기 시상위원회", font=SERIF_M(36), fill=(60, 45, 35), anchor="mm")
    return c

def make_stamp(D=230, ink=(214, 38, 38)):
    """'참 잘했어요' teacher stamp with a red-ink 뱁뱁이 line drawing (from base_v1, never redrawn)."""
    import numpy as np
    st = Image.new("RGBA", (D, D), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.ellipse([6, 6, D - 7, D - 7], outline=ink + (235,), width=9)
    sd.ellipse([20, 20, D - 21, D - 21], outline=ink + (200,), width=3)
    b = Image.open("assets/base_v1.png").convert("L")
    from PIL import ImageFilter
    b = b.crop(Image.eval(b, lambda v: 255 - v).getbbox()); b.thumbnail((round(D * 0.62), round(D * 0.62)), Image.LANCZOS)
    b = b.filter(ImageFilter.MinFilter(3))   # thicker lines so it reads as a stamp
    a = np.clip((150 - np.asarray(b).astype(int)) * 3, 0, 235).astype("uint8")   # only the black line work becomes ink
    face = Image.new("RGBA", b.size, ink + (0,)); face.putalpha(Image.fromarray(a))
    st.alpha_composite(face, ((D - face.width) // 2, round(D * 0.10)))
    sd.text((D // 2, round(D * 0.75)), "참 잘했어요", font=SERIF_B(round(D * 0.115)), fill=ink + (235,), anchor="mm")
    return st.rotate(-12, resample=Image.BICUBIC, expand=True)
STAMP = make_stamp()

def bubble(fr, text, cy, alpha=1.0):
    f = GAEGU(58); tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f); w, h = r - l + 70, b - t + 46
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); A = round(255 * alpha)
    x0, y0 = (W - w) // 2, cy - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=28, fill=(255, 255, 255, A), outline=(30, 30, 30, A), width=4)
    d.text((W // 2, cy), text, font=f, fill=(30, 30, 30, A), anchor="mm"); fr.alpha_composite(lay)

def sparkles(fr, t, n=14):
    d = ImageDraw.Draw(fr)
    for k in range(n):
        x = (k * 173 + 61) % W; y = 230 + (k * 311) % 1300
        s = 0.5 + 0.5 * math.sin(t * 5 + k)
        if s > 0.3:
            r = round(10 + 16 * s)
            d.polygon([(x, y - r), (x + r // 4, y - r // 4), (x + r, y), (x + r // 4, y + r // 4), (x, y + r), (x - r // 4, y + r // 4), (x - r, y), (x - r // 4, y - r // 4)], fill=(255, 255, 255, 220))

proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
snaps = []; fc = [0]
STF = GAEGU(40)
def emit(fr):
    ImageDraw.Draw(fr).text((40, 1590), "@baepbaep_official", font=STF, fill=(255, 255, 255, 170), stroke_width=2, stroke_fill=(120, 120, 120, 120))
    rgb = fr.convert("RGB"); proc.stdin.write(rgb.tobytes())
    if fc[0] % 20 == 0: snaps.append(rgb.resize((216, 384)))
    fc[0] += 1

BG = (232, 240, 250); GOLD_BG = (255, 226, 140)
# opening (2.2 s)
op = load(0, 760)
for f in range(round(2.2 * FPS)):
    t = f / FPS; fr = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(fr); s = max(0.2, back(t / 0.35))
    d.text((W // 2, 330), "오늘 버틴 나에게", font=JUA(round(90 * s)), fill=(40, 30, 30), anchor="mm")
    d.text((W // 2, 450), "주는 상장", font=JUA(round(110 * s)), fill=(196, 130, 30), anchor="mm", stroke_width=4, stroke_fill=(255, 255, 255))
    fr.alpha_composite(op, ((W - op.width) // 2, 600 + round(6 * math.sin(t * 14))))  # nervous jitter
    if t > 0.8: bubble(fr, "시상식 시작합니다", 1460, ease((t - 0.8) / 0.2))
    emit(fr)

DUR = 4.2
prev = BG
for k, (name, body) in enumerate(AWARDS):
    grand = k == len(AWARDS) - 1
    bird = load(k + 1, 560)
    cert = certificate(name, body, grand, "진짜 잘했어." if grand else None)
    bg = GOLD_BG if grand else BG
    dur = DUR + (1.6 if grand else 0)
    for f in range(round(dur * FPS)):
        t = f / FPS
        fr = Image.new("RGBA", (W, H), (prev if t < 0.25 else bg) + (255,))
        if t < 0.25:  # background crossfade
            fr = Image.blend(fr, Image.new("RGBA", (W, H), bg + (255,)), ease(t / 0.25))
        d = ImageDraw.Draw(fr)
        d.text((W // 2, 160), "오늘 버틴 나에게 주는 상장", font=JUA(46), fill=(90, 80, 80), anchor="mm")
        if grand: sparkles(fr, t)
        # certificate unrolls from the top edge
        u = ease((t - 0.1) / 0.55)
        if u > 0.01:
            vis = cert.crop((0, 0, CW, max(1, round(CH * u))))
            fr.alpha_composite(vis, ((W - CW) // 2, 230))
            ImageDraw.Draw(fr).rounded_rectangle([(W - CW) // 2 - 16, 230 + round(CH * u) - 14, (W + CW) // 2 + 16, 230 + round(CH * u) + 14], radius=14, fill=(186, 140, 60))
            ImageDraw.Draw(fr).rounded_rectangle([(W - CW) // 2 - 16, 216, (W + CW) // 2 + 16, 244], radius=14, fill=(186, 140, 60))
        # stamp slams at 1.6 s with a little shake
        sx = sy = 0
        if t >= 1.6:
            s = max(1.0, 2.2 - 1.2 * ease((t - 1.6) / 0.15))
            st = STAMP.resize((round(STAMP.width * s), round(STAMP.height * s)))
            if t < 1.9: sx, sy = round(random.uniform(-8, 8)), round(random.uniform(-6, 6))
            fr.alpha_composite(st, ((W + CW) // 2 - 150 - st.width // 2 + sx, 230 + CH - 150 - st.height // 2 + sy))
        # bird pops up from below after the certificate opens
        b = back((t - 0.5) / 0.35)
        if t > 0.5:
            by = 1010 + round(500 * (1 - min(1, b))) + round(5 * math.sin(t * 6))
            fr.alpha_composite(bird, ((W - bird.width) // 2, by))
        emit(fr)
    prev = bg

# ending (3 s)
end = load(9, 700)
for f in range(round(3.0 * FPS)):
    t = f / FPS; fr = Image.new("RGBA", (W, H), (36, 44, 78, 255)); d = ImageDraw.Draw(fr); a = ease(t / 0.4)
    for k in range(18):  # night stars
        x, y = (k * 197 + 40) % W, 120 + (k * 263) % 520; r = 3 + (k % 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 245, 200, round(200 * (0.6 + 0.4 * math.sin(t * 3 + k)))))
    d.text((W // 2, 380), "오늘도 수고했어", font=JUA(round(96 * max(0.2, back(t / 0.4)))), fill=(255, 245, 220), anchor="mm")
    fr.alpha_composite(end, ((W - end.width) // 2, 600 + round(20 * (1 - a))))
    if t > 0.8: bubble(fr, "오늘 버틴 친구한테 상장 보내기", 1460, ease((t - 0.8) / 0.25))
    emit(fr)
proc.stdin.close(); proc.wait()
sheet = Image.new("RGB", (216 * 10, 384 * ((len(snaps) + 9) // 10)), "white")
for k, s_ in enumerate(snaps): sheet.paste(s_, ((k % 10) * 216, (k // 10) * 384))
sheet.save(OUT.replace(".mp4", "_sheet.jpg"))
