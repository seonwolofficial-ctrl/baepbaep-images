"""Reel: MBTI별 절대 안 어울리는 직업 — one 뱁뱁이, 16 disguises. Entrances rotate so cuts don't feel identical."""
import subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont

SRC = "/home/claude/mbti"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/mbti/reel_mbti.mp4"
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
JUA = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", s)
GAEGU = lambda s: ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", s)
random.seed(3)

CARDS = [  # type, job, line, bg
    ("ISTJ", "즉흥 개그맨", "애드리브는 내일까지 준비해 올게요", (214, 226, 240)),
    ("ISFJ", "독설 음식 평론가", "다 맛있는데요... 별 다섯 개", (255, 228, 225)),
    ("INFJ", "클럽 MC", "다 같이 소리 질러... 각자 내면에", (226, 214, 242)),
    ("INTJ", "키즈카페 풍선 아트", "이 강아지 구조가 비효율적임", (210, 236, 244)),
    ("ISTP", "콜센터 상담원", "...네.", (224, 224, 224)),
    ("ISFP", "빚 독촉 추심원", "혹시 괜찮으시면... 언젠가...", (255, 240, 205)),
    ("INFP", "구조조정 컨설턴트", "다들 사연이 있을 텐데...", (232, 222, 250)),
    ("INTP", "생방송 타임키퍼", "시간이라는 개념에 대해 생각해 봤는데", (216, 240, 226)),
    ("ESTP", "도서관 사서", "쉿! (제일 시끄러움)", (255, 222, 200)),
    ("ESFP", "회계 감사", "숫자 너무 귀엽다~", (255, 214, 232)),
    ("ENFP", "등대지기", "갈매기랑 3분 만에 절친 됨", (208, 232, 250)),
    ("ENTP", "군대 교관", "명령엔 토 달지 마... 근데 왜?", (226, 234, 206)),
    ("ESTJ", "즉흥 재즈 연주자", "다음 소절 계획서 주세요", (250, 236, 200)),
    ("ESFJ", "무인도 생존 유튜버", "구독자님들 밥은 드셨어요?", (206, 238, 236)),
    ("ENFJ", "근위병", "(웃음 참는 중)", (246, 216, 216)),
    ("ENTJ", "명상 강사", "5분 안에 내려놓으세요. 지금.", (228, 220, 206)),
]

def load(i, size):
    im = Image.open(f"{SRC}/m{i:02d}.png").convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im); rgb = bg.convert("RGB")
    # knock out white connected to the border so the bird sits on the card colour
    key = rgb.copy()
    from PIL import ImageDraw as D
    for pt in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
        D.floodfill(key, pt, (255, 0, 255), thresh=28)
    a = Image.new("L", im.size, 255); ap, kp = a.load(), key.load()
    for y in range(im.height):
        for x in range(im.width):
            if kp[x, y] == (255, 0, 255): ap[x, y] = 0
    out = rgb.convert("RGBA"); out.putalpha(a)
    out = out.crop(out.getbbox())
    s = size / max(out.width, out.height)
    return out.resize((round(out.width * s), round(out.height * s)), Image.LANCZOS)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def txt(d, xy, s, font, fill, anchor="mm", stroke=0, sf=None):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)

def bubble(fr, text, cy, alpha=1.0, scale=1.0):
    f = GAEGU(round(58 * scale))
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f)
    w, h = r - l + 70, b - t + 46
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, y0 = (W - w) // 2, cy - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=28, fill=(255, 255, 255, round(255 * alpha)), outline=(30, 30, 30, round(255 * alpha)), width=4)
    d.polygon([(W // 2 - 22, y0 + 2), (W // 2 + 22, y0 + 2), (W // 2 + 4, y0 - 34)], fill=(255, 255, 255, round(255 * alpha)))
    d.line([(W // 2 - 22, y0), (W // 2 + 4, y0 - 34), (W // 2 + 22, y0)], fill=(30, 30, 30, round(255 * alpha)), width=4)
    d.text((W // 2, cy), text, font=f, fill=(30, 30, 30, round(255 * alpha)), anchor="mm")
    fr.alpha_composite(lay)

STAMP = GAEGU(40)
def finish(fr):
    d = ImageDraw.Draw(fr)
    d.text((40, 1590), "@baepbaep_official", font=STAMP, fill=(255, 255, 255, 170), stroke_width=2, stroke_fill=(120, 120, 120, 120))
    return fr.convert("RGB")

proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
snaps = []; fc = [0]
def emit(fr):
    rgb = finish(fr); proc.stdin.write(rgb.tobytes())
    if fc[0] % 18 == 0: snaps.append(rgb.resize((216, 384)))
    fc[0] += 1

# ---------- opening (1.8 s)
op = load(0, 820)
for f in range(round(1.8 * FPS)):
    t = f / FPS
    fr = Image.new("RGBA", (W, H), (255, 246, 214, 255)); d = ImageDraw.Draw(fr)
    s = back(t / 0.35)
    title = JUA(round(96 * max(0.2, s)))
    txt(d, (W // 2, 330), "MBTI별", title, (40, 30, 30))
    txt(d, (W // 2, 450), "절대 안 어울리는 직업", JUA(round(84 * max(0.2, s))), (220, 70, 70), stroke=3, sf=(255, 255, 255))
    fr.alpha_composite(op, ((W - op.width) // 2, 560 + round(8 * math.sin(t * 6))))
    if t > 0.7: bubble(fr, "내 유형 나올 때까지 멈춰!", 1460, alpha=ease((t - 0.7) / 0.2))
    emit(fr)

# ---------- 16 cards (1.3 s each), four entrance styles in a shuffled order
styles = ["left", "pop", "drop", "right", "spin", "rise"]
order = [styles[(k * 5 + (k // 3)) % len(styles)] for k in range(16)]
DUR = 3.0
prev_bg = (255, 246, 214)
for k, (ty, job, line, bg) in enumerate(CARDS):
    bird = load(k + 1, 760)
    st = order[k]
    for f in range(round(DUR * FPS)):
        t = f / FPS
        # background wipes in from the side the bird comes from
        wipe = ease(t / 0.18)
        fr = Image.new("RGBA", (W, H), prev_bg + (255,))
        bgl = Image.new("RGBA", (W, H), bg + (255,))
        if st in ("left", "spin"):   fr.paste(bgl.crop((0, 0, round(W * wipe), H)), (0, 0))
        elif st in ("right",):      fr.paste(bgl.crop((W - round(W * wipe), 0, W, H)), (W - round(W * wipe), 0))
        else:                        fr.paste(bgl.crop((0, 0, W, round(H * wipe))), (0, 0))
        d = ImageDraw.Draw(fr)
        # header
        txt(d, (W // 2, 170), "MBTI별 절대 안 어울리는 직업", JUA(46), (90, 80, 80))
        # type label pops, job slides up
        sl = back((t - 0.05) / 0.25)
        txt(d, (W // 2, 330), ty, JUA(round(150 * max(0.05, sl))), (40, 30, 30), stroke=6, sf=(255, 255, 255))
        ja = ease((t - 0.15) / 0.2)
        if ja > 0.02: txt(d, (W // 2, 470 + round(30 * (1 - ja))), job, JUA(78), (220, 70, 70), stroke=3, sf=(255, 255, 255))
        # bird entrance
        e = ease(t / 0.28); bx, by = (W - bird.width) // 2, 560; im = bird; rot = 0
        if st == "left":  bx -= round(900 * (1 - e))
        elif st == "right": bx += round(900 * (1 - e))
        elif st == "drop":  by -= round(1100 * (1 - e) ** 2)
        elif st == "rise":  by += round(900 * (1 - e))
        elif st == "pop":
            s = max(0.1, back(t / 0.3)); im = bird.resize((round(bird.width * s), round(bird.height * s)))
            bx, by = (W - im.width) // 2, 560 + (bird.height - im.height) // 2
        elif st == "spin":
            s = max(0.1, ease(t / 0.3)); rot = 360 * (1 - s)
            im = bird.resize((round(bird.width * s), round(bird.height * s))).rotate(rot, expand=True, resample=Image.BICUBIC)
            bx, by = (W - im.width) // 2, 560 + (bird.height - im.height) // 2
        if t > 0.3: by += round(6 * math.sin((t - 0.3) * 10))  # idle bob
        fr.alpha_composite(im, (bx, by))
        if t > 0.32: bubble(fr, line, 1440, alpha=ease((t - 0.32) / 0.12), scale=1.0 if len(line) < 16 else 0.88)
        emit(fr)
    prev_bg = bg

# ---------- ending (2.4 s)
end = load(17, 860)
for f in range(round(2.4 * FPS)):
    t = f / FPS
    fr = Image.new("RGBA", (W, H), (255, 246, 214, 255)); d = ImageDraw.Draw(fr)
    a = ease(t / 0.3)
    txt(d, (W // 2, 360), "너는 몇 번이었어?", JUA(round(100 * max(0.2, back(t / 0.35)))), (40, 30, 30))
    fr.alpha_composite(end, ((W - end.width) // 2, 600 + round(20 * (1 - a))))
    if t > 0.6: bubble(fr, "친구 MBTI 찾아서 보내기", 1440, alpha=ease((t - 0.6) / 0.2))
    emit(fr)

proc.stdin.close(); proc.wait()
sheet = Image.new("RGB", (216 * 10, 384 * ((len(snaps) + 9) // 10)), "white")
for k, s_ in enumerate(snaps): sheet.paste(s_, ((k % 10) * 216, (k // 10) * 384))
sheet.save(OUT.replace(".mp4", "_sheet.jpg"))
