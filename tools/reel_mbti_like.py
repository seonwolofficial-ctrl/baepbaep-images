"""Reel: MBTI별 좋아하는 것 vs 진짜 싫어하는 것 (MBTI 시리즈 4편).

Hook (first frame): split screen, heart-eyed 뱁뱁이 on top / disgusted 뱁뱁이 below, title over the top.
Each card: type badge, top half 좋아함 (pops in), bottom half 싫어함 (drops in at 1.2s with a shake).
8 expression drawings are rotated across the 16 cards.
"""
import subprocess, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from cutout import cutout

SRC = "assets/mbti_like"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/mlike/reel_mbti_like.mp4"
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
JUA = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", max(8, s))
GAEGU = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", 40)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

LIKE = [cutout(f"{SRC}/l{i}.png", 400) for i in range(1, 5)]   # plain expressions: hook/ending, and fallback
HATE = [cutout(f"{SRC}/h{i}.png", 400) for i in range(1, 5)]
def prop(typ, kind, fallback):
    f = f"{SRC}/props/{typ.lower()}_{kind}.png"   # one drawing per type with the item itself as a prop
    if not os.path.exists(f): return fallback
    im = cutout(f, 800); im = im.crop(im.getbbox())   # trim empty margins so every bird reads at the same size
    k = min(400 / im.height, 470 / im.width)   # same height for every card, wide props only shrink if they'd overflow
    return im.resize((round(im.width * k), round(im.height * k)))

DATA = [("ISTJ", "정리된 서랍", "대충 끝낸 일"), ("ISFJ", "손편지", "갑자기 오는 전화"),
        ("INFJ", "비 오는 날 창가", "겉과 속이 다른 사람"), ("INTJ", "계획대로 끝난 하루", "비효율"),
        ("ISTP", "아무도 없는 집", "잔소리"), ("ISFP", "노을", "억지 리액션 강요"),
        ("INFP", "새벽 감성 플레이리스트", "꿈 깨는 현실 조언"), ("INTP", "새벽 3시 지식 탐험", "의미 없는 스몰토크"),
        ("ESTP", "즉흥 번개", "긴 회의"), ("ESFP", "새 옷 첫 개시", "조용한 주말"),
        ("ENFP", "택배 언박싱", "반복 업무"), ("ENTP", "토론에서 이길 때", "이유 없는 규칙"),
        ("ESTJ", "체크리스트 전부 체크", "약속 늦는 사람"), ("ESFJ", "단톡방 반응 폭발", "단톡방 읽씹"),
        ("ENFJ", "\"네 덕분이야\" 한마디", "분위기 싸해질 때"), ("ENTJ", "목표 달성 그래프", "결정 못 하는 사람")]

def group_color(t):
    if "N" in t and "T" in t: return (150, 110, 210)   # NT
    if "N" in t and "F" in t: return (90, 170, 110)    # NF
    if "S" in t and "J" in t: return (70, 140, 210)    # SJ
    return (235, 170, 40)                              # SP

TOP0, TOP1, BOT0, BOT1 = 300, 900, 930, 1530

def halves(fr):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle([40, TOP0, W - 40, TOP1], radius=40, fill=(255, 232, 236))
    d.rounded_rectangle([40, BOT0, W - 40, BOT1], radius=40, fill=(232, 234, 240))
    for x in range(80, W - 60, 90):   # tiny pattern so cards don't feel flat
        d.ellipse([x, TOP1 - 40, x + 12, TOP1 - 28], fill=(255, 210, 220))
        d.line([(x, BOT1 - 40), (x + 14, BOT1 - 26)], fill=(210, 212, 222), width=4); d.line([(x + 14, BOT1 - 40), (x, BOT1 - 26)], fill=(210, 212, 222), width=4)

def wrap(s, f, maxw, d):
    words, lines, cur = s.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def heart(d, cx, cy, r, fill):
    pts = []
    for j in range(40):
        a = 2 * math.pi * j / 40
        pts.append((cx + 16 * math.sin(a) ** 3 * r / 16, cy - (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * r / 16))
    d.polygon(pts, fill=fill)

def half(fr, y0, y1, bird, label, label_col, txt, k, dy=0, dx=0):
    if k <= 0.01: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    b = bird.resize((round(bird.width * 0.9 * k), round(bird.height * 0.9 * k)))
    lay.alpha_composite(b, (round(250 - b.width / 2 + dx), round(y1 - 40 - b.height + dy)))
    # label: a filled pill badge with an icon, same size for both halves, clearly different from the sentence
    cx, cy = 730 + dx, y0 + 105 + dy
    d.rounded_rectangle([cx - 150, cy - 52, cx + 150, cy + 52], radius=52, fill=label_col)
    if label == "좋아":
        heart(d, cx - 78, cy + 2, 30, (255, 255, 255))
    else:
        d.line([(cx - 102, cy - 24), (cx - 54, cy + 24)], fill=(255, 255, 255), width=12); d.line([(cx - 54, cy - 24), (cx - 102, cy + 24)], fill=(255, 255, 255), width=12)
    d.text((cx + 30, cy), label, font=JUA(76), fill=(255, 255, 255), anchor="mm")
    f = JUA(92); lines = wrap(txt, f, 440, d)
    ty = (y0 + y1) / 2 + 70 - (len(lines) - 1) * 54
    for j, l in enumerate(lines):
        d.text((730 + dx, ty + j * 108 + dy), l, font=f, fill=(40, 30, 30), anchor="mm")
    fr.alpha_composite(lay)

def badge(fr, t, col, k):
    if k <= 0.01: return
    d = ImageDraw.Draw(fr); w, h = round(380 * k), round(150 * k)
    d.rounded_rectangle([W // 2 - w // 2, 160 - h // 2, W // 2 + w // 2, 160 + h // 2], radius=round(46 * k), fill=col, outline=(40, 30, 30), width=7)
    d.text((W // 2, 160), t, font=JUA(round(110 * k)), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(40, 30, 30))

PROP_L, PROP_H = {}, {}
def card(i, t):
    typ, like, hate = DATA[i]
    if typ not in PROP_L:
        PROP_L[typ] = prop(typ, "l", LIKE[i % 4]); PROP_H[typ] = prop(typ, "h", HATE[(i * 3 + 1) % 4])
    fr = Image.new("RGBA", (W, H), (255, 250, 244, 255)); halves(fr)
    badge(fr, typ, group_color(typ), back(t / 0.3))
    half(fr, TOP0, TOP1, PROP_L[typ], "좋아", (236, 86, 120), like, back((t - 0.15) / 0.35))
    if t > 1.2:
        lt = t - 1.2; slide = 1100 * (1 - back(lt / 0.4, 1.2)); shake = 10 * math.sin(lt * 50) * max(0, 1 - (lt - 0.4) / 0.4) if lt > 0.4 else 0
        half(fr, BOT0, BOT1, PROP_H[typ], "싫어", (96, 100, 122), hate, 1.0, dx=slide + shake)   # slides in from the right, then shudders
    return fr

def s_hook(t):
    fr = Image.new("RGBA", (W, H), (255, 250, 244, 255)); halves(fr)
    d = ImageDraw.Draw(fr)
    b = LIKE[0]; fr.alpha_composite(b, (W // 2 - b.width // 2, TOP1 - 30 - b.height + round(-8 * abs(math.sin(t * 5)))))
    b = HATE[0]; fr.alpha_composite(b, (W // 2 - b.width // 2 + round(6 * math.sin(t * 40)), BOT1 - 30 - b.height))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.text((W // 2, 110), "MBTI별", font=JUA(100), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(40, 30, 30))
    dl.text((W // 2, 230), "좋아하는 것 vs 진짜 싫어하는 것", font=JUA(70), fill=(255, 214, 90), anchor="mm", stroke_width=6, stroke_fill=(40, 30, 30))
    fr.alpha_composite(lay)
    return fr

def s_end(t):
    fr = Image.new("RGBA", (W, H), (255, 250, 244, 255))
    b = HATE[3].resize((560, round(HATE[3].height * 560 / HATE[3].width)))
    fr.alpha_composite(b, (W // 2 - b.width // 2, 1450 - b.height))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    a = round(255 * ease(t / 0.3))
    dl.text((W // 2, 420), "싫어하는 거 하는 친구한테", font=JUA(78), fill=(255, 255, 255, a), anchor="mm", stroke_width=7, stroke_fill=(40, 30, 30, a))
    dl.text((W // 2, 560), "몰래 보내기", font=JUA(110), fill=(255, 214, 90, a), anchor="mm", stroke_width=7, stroke_fill=(40, 30, 30, a))
    fr.alpha_composite(lay)
    return fr

SCENES = [(1.8, s_hook)] + [(3.5, (lambda i: (lambda t: card(i, t)))(i)) for i in range(16)] + [(2.6, s_end)]
TD = 0.3
ENTRY = ["right", "up", "left", "zoom", "down", "flash"]

def frame(k, lt):
    fr = SCENES[k][1](lt)
    if k > 0 and lt < TD:
        p = ease(lt / TD); prev = SCENES[k - 1][1](SCENES[k - 1][0] - TD + lt)
        how = ENTRY[k % len(ENTRY)]
        out = Image.new("RGBA", (W, H), (255, 250, 244, 255))
        if how == "right": out.alpha_composite(prev, (round(-W * p), 0)); out.alpha_composite(fr, (round(W * (1 - p)), 0))
        elif how == "left": out.alpha_composite(prev, (round(W * p), 0)); out.alpha_composite(fr, (round(-W * (1 - p)), 0))
        elif how == "up": out.alpha_composite(prev, (0, round(-H * p))); out.alpha_composite(fr, (0, round(H * (1 - p))))
        elif how == "down": out.alpha_composite(prev, (0, round(H * p))); out.alpha_composite(fr, (0, round(-H * (1 - p))))
        elif how == "zoom":
            s = 0.6 + 0.4 * p; z = fr.resize((round(W * s), round(H * s)))
            out = prev.copy(); out.alpha_composite(z, ((W - z.width) // 2, (H - z.height) // 2))
        else: out = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 1 - p)
        fr = out
    ImageDraw.Draw(fr).text((40, 1590), "@baepbaep_official", font=GAEGU, fill=(170, 130, 120, 230))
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
