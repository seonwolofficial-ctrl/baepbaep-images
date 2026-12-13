"""「월급.py」 글자 그림 릴스 (1080x1920, 30fps, 소리 없음). 새 그림 0장.

사용: python3 -I reel.py <dl폴더> <출력.mp4>          전체 영상
      python3 -I reel.py <dl폴더> <출력폴더> stills   확인용 정지 장면만
"""
import os, sys, math, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from ascii_art import asciify, bbox_width, LINE_COL

DL, OUT = sys.argv[1], sys.argv[2]
STILLS = len(sys.argv) > 3 and sys.argv[3] == "stills"
W, H, FPS = 1080, 1920, 30
BG = (16, 18, 24)
F = lambda name, s: ImageFont.truetype(os.path.join(DL, "fonts", name), s)
JUA, MONO, MONOB, GAEGU = "Jua-Regular.ttf", "NanumGothicCoding-Regular.ttf", "NanumGothicCoding-Bold.ttf", "Gaegu-Bold.ttf"
GREEN, YELLOW, RED = (120, 230, 140), (255, 205, 60), (255, 96, 96)

# ---------------- 시간표 ----------------
ITEMS = [("월세", 1.4, 72), ("카드값", 1.3, 40), ("통신비", 1.1, 33), ("보험료", 0.9, 27),
         ("구독료", 0.9, 24), ("축의금", 0.9, 14), ("배달 ×11", 1.2, 0)]
# 결제 한 번마다 한 단계씩 더 절망: 헐 → 시무룩 → 울먹 → 오열 → 넋 나감 → 털썩 → 녹아내림 → (0원) 영혼 나감
STAGES = ["06", "07", "16", "15", "17", "03", "10"]
T_LOOP = 4.0
PAY_T = []
_t = T_LOOP
for _n, _d, _b in ITEMS:
    PAY_T.append(_t); _t += _d
T_EMPTY = _t                      # 11.0
T_END = T_EMPTY + 10.0
# 코드 줄: (조각들, 치기 시작, 치기 끝)
CMT = (140, 214, 160)
KW, ID, FN, OP, STR, DIM = (255, 123, 172), (230, 233, 242), (130, 200, 255), (160, 166, 186), (190, 230, 130), (96, 102, 122)
CODE = [
    ([("월급", ID), (" = ", OP), ("입금", FN), ("()", OP)], -1, -1),
    ([("for", KW), (" 결제 ", ID), ("in", KW), (" 이번_달", ID), (":", OP)], 2.0, 3.0),
    ([("    월급 ", ID), ("-=", OP), (" 결제", ID)], 3.1, 3.8),
    ([("print", FN), ("(", OP), ("월급", ID), (")", OP)], T_EMPTY + 0.3, T_EMPTY + 1.0),
    ([("print", FN), ("(", OP), ('"다음 월급까지 D-30"', STR), (")", OP)], T_EMPTY + 2.5, T_EMPTY + 3.9),
    ([("# 이번 달도 버틴 모든 뱁뱁이들,", CMT)], T_EMPTY + 4.9, T_EMPTY + 6.1),     # 마지막 위로 한마디(주석)
    ([("# 수고했어요.", CMT)], T_EMPTY + 6.3, T_EMPTY + 7.0),
]
T_OUT0, T_OUT1 = T_EMPTY + 1.2, T_EMPTY + 4.1          # "0원", "다음 월급까지 D-30" 출력 시각

# ---------------- 배치 ----------------
HOOK_Y = 130
ROW_H = 26                       # 동전 줄 간격
PILE_ROWS = [20, 15, 10]         # 아래부터
BASE_Y = 1037                    # 맨 아래 동전 줄의 위쪽 y
FLOOR_Y = BASE_Y + 30
BAR_Y = 1082
WX0, WY0, WX1, WY1 = 50, 1130, 1030, 1500
S = 16; CW, CH = S // 2, S

# ---------------- 미리 그려 두는 것 ----------------
random.seed(11)
fa = F(MONOB, S)
SWAP = {"#": "#%&", "@": "@0O", "o": "oc", "|": "|!", "*": "*+", "W": "W", "-": "-=", "+": "+", ":": ":."}

def sprite(rows, seed, block=0.42, overlays=()):
    """rows의 칸: (글자, 색) 또는 (글자, 색, 바탕색). overlays: (글자, 글꼴, 색, 중심x, 중심y) — 얼굴용 큰 글자."""
    rnd = random.Random(seed)
    im = Image.new("RGBA", (len(rows[0]) * CW, len(rows) * CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            if cell is None:
                continue
            ch, col = cell[0], cell[1]
            px, py = c * CW, r * CH
            if len(cell) > 2:                                  # 바탕색을 직접 정한 칸(눈 흰자·땀·영혼)
                d.rectangle((px, py, px + CW - 1, py + CH - 1), fill=cell[2] + (255,))
                if rnd.random() < 0.10:
                    ch = rnd.choice(SWAP.get(ch, ch))
                d.text((px, py), ch, font=fa, fill=col + (255,))
                continue
            if ch == "W":
                d.rectangle((px, py, px + CW - 1, py + CH - 1), fill=(108, 58, 28, 255))
                d.text((px, py), "W", font=fa, fill=(150, 92, 54, 255))
                continue
            if rnd.random() < 0.10:
                ch = rnd.choice(SWAP.get(ch, ch))
            if col != LINE_COL:
                b = tuple(int(v * block + g * (1 - block)) for v, g in zip(col, BG))
                d.rectangle((px, py, px + CW - 1, py + CH - 1), fill=b + (255,))
            d.text((px, py), ch, font=fa, fill=col + (255,))
    for item in overlays:
        if item[0] == "__img__":
            _, pic, cx, cy = item
            im.alpha_composite(pic, (int(cx - pic.width / 2), int(cy - pic.height / 2)))
            continue
        txt, font, col, cx, cy = item
        l, t, r_, b_ = d.textbbox((0, 0), txt, font=font)
        d.text((cx - (l + r_) / 2, cy - (t + b_) / 2), txt, font=font, fill=col + (255,))
    return im

CELL_PX = bbox_width(os.path.join(DL, "emotes", "emo_24.png")) / 82
PINK = (236, 161, 156)
EMO = lambda k: os.path.join(DL, "emotes", f"emo_{k}.png")
def to_xy(info, sx, sy):          # 원본 좌표 -> 스프라이트 픽셀
    return (sx - info["x0"]) / CELL_PX * CW, (sy - info["y0"]) / (CELL_PX * 2) * CH
def to_cell(info, sx, sy):
    x, y = to_xy(info, sx, sy)
    return int(y // CH), int(x // CW)

BIRDS = {}
# 24 신남: 공식 그림 그대로 변환
info = {}
rows = asciify(EMO("24"), cell_px=CELL_PX, info=info)
BIRDS["24"] = ([sprite(rows, s) for s in (1, 2, 3)], info["belly_col"] * CW)
K = CW / CELL_PX                                   # 원본 픽셀 -> 화면 픽셀 배율

# 15 오열: 공식 그림의 얼굴 그대로 — 질끈 감은 눈 > < 와 위로 뾰족하게 벌린 갈색 부리(검은 테)
im15 = Image.open(EMO("15")).convert("RGB")
ImageDraw.Draw(im15).polygon([(485, 338), (540, 418), (485, 462), (430, 418)], fill=PINK)
for bx_ in ((374, 326, 438, 372), (550, 326, 612, 372)):       # 감은 눈 선 자리(글자 > < 를 얹을 바탕)
    ImageDraw.Draw(im15).rectangle(bx_, fill=PINK)
_bk = Image.open(EMO("15")).convert("RGB").crop((436, 344, 534, 456))
_bk = _bk.resize((int(98 * 0.6), int(112 * 0.6)), Image.LANCZOS)
im15.paste(_bk, (485 - _bk.width // 2, 416 - _bk.height // 2))
info = {}
rows = asciify(im15, cell_px=CELL_PX, info=info, brown_min=0.10)
ov = [(">", F(JUA, 62), (30, 20, 26)) + to_xy(info, 406, 357), ("<", F(JUA, 62), (30, 20, 26)) + to_xy(info, 580, 357)]
BIRDS["15"] = ([sprite(rows, s, overlays=ov) for s in (1, 2, 3)], info["belly_col"] * CW)

# 06 헐(충격) — 글자 그림용 얼굴: 테 없는 새하얀 동그란 눈 + 콩알 눈동자 + 땀방울
im06 = Image.open(EMO("06")).convert("RGB")
_dd = ImageDraw.Draw(im06)
EYES06 = [(410, 400), (578, 400)]
DARK06 = (40, 24, 30)
for cx, cy in EYES06:
    _dd.ellipse((cx - 50, cy - 57, cx + 50, cy + 57), fill=PINK)
info = {}
rows = asciify(im06, cell_px=CELL_PX, info=info, brown_min=0.10)
ov = [("●", F(MONOB, 32), DARK06) + to_xy(info, cx, cy + 4) for cx, cy in EYES06]
BIRDS["06"] = ([sprite(rows, s, overlays=ov) for s in (1, 2, 3)], info["belly_col"] * CW)

# 17 영혼 나감 — 몸: 빙글빙글 눈(@ @). 영혼은 따로 떼어 둥실둥실 움직인다
src17 = Image.open(EMO("17")).convert("RGB")
body17 = src17.copy()
_dd = ImageDraw.Draw(body17)
_dd.rectangle((536, 0, 1023, 300), fill=(255, 255, 255))
_dd.rectangle((574, 300, 1023, 376), fill=(255, 255, 255))
EYES17 = [(402, 524), (578, 522)]
for cx, cy in EYES17:
    _dd.ellipse((cx - 42, cy - 42, cx + 42, cy + 42), fill=PINK)
info = {}
rows = asciify(body17, cell_px=CELL_PX, info=info, brown_min=0.10)
feye = F(JUA, 64)
ov = [("@", feye, (40, 22, 28)) + to_xy(info, cx, cy) for cx, cy in EYES17]
BIRDS["17"] = ([sprite(rows, s, overlays=ov) for s in (1, 2, 3)], info["belly_col"] * CW)

def build_soul():
    """마지막 영혼: 하얀 아기 뱁뱁이(머리털 두 가닥·부리·볼터치·작은 날개) + 유령 꼬리. 날개를 파닥인다. 전부 글자 칸."""
    base = [
        "           )/           ",
        "        .oooooo.        ",
        "      .oooooooooo.      ",
        "     :oooooooooooo:     ",
        "     :oooooooooooo:     ",
        "     :oooooooooooo:     ",
        "     :oooooooooooo:     ",
        "      'oooooooooo'      ",
        "        'ooooooo        ",
        "          oooo:         ",
        "           ooo          ",
        "            o:          ",
        "             .          ",
    ]
    WHITE, WB = (255, 255, 255), (214, 222, 240)
    BLUSH, BLUSH_B = (255, 200, 214), (236, 170, 190)
    wings = {
        "up":   [(2, 1), (2, 2), (3, 2), (3, 3), (3, 4), (4, 4)],
        "mid":  [(4, 2), (4, 3), (4, 4), (5, 1), (5, 2), (5, 3), (5, 4)],
        "down": [(5, 4), (6, 2), (6, 3), (6, 4), (7, 1), (7, 2), (7, 3)],
    }
    frames = []
    for seed, pose in enumerate(("up", "mid", "down", "mid")):
        rows = []
        for line in base:
            row = []
            for ch in line.ljust(24):
                if ch == " ":
                    row.append(None)
                elif ch == "o":
                    row.append(("o", WHITE, WB))
                else:                                   # 가장자리·머리털: 바탕 없이 흰 글자만
                    row.append((ch, WHITE, BG))
            rows.append(row)
        for r, c in wings[pose]:
            rows[r][c] = ("o", WHITE, WB); rows[r][23 - c] = ("o", WHITE, WB)
        for c in (11, 12):                              # 부리(공식 갈색)
            rows[5][c] = ("v", (170, 104, 62), (108, 58, 28))
        for c in (7, 8, 15, 16):                        # 볼터치
            rows[5][c] = ("o", BLUSH, BLUSH_B)
        fe = F(MONOB, 20)
        ov = [("●", fe, (40, 34, 48), (c + 0.5) * CW, 4.5 * CH + 1) for c in (9, 14)]
        frames.append(sprite(rows, 40 + seed, overlays=ov))
    return frames
SOUL = build_soul()
CREAM = (254, 249, 216)
DARK = (40, 24, 30)

# 07 시무룩 — 배고파 표정에서 그릇·꼬르륵을 지우고, 얼굴은 글자로: / ● ● \
im07 = Image.open(EMO("07")).convert("RGB")
_dd = ImageDraw.Draw(im07)
_dd.rectangle((368, 660, 625, 712), fill=(255, 255, 255))
_dd.rectangle((340, 712, 640, 840), fill=(255, 255, 255))
_dd.rectangle((540, 556, 622, 650), fill=CREAM)
EYES07 = [(392, 447), (562, 447)]
for cx, cy in EYES07:
    _dd.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=PINK)
_dd.rectangle((358, 396, 420, 428), fill=PINK); _dd.rectangle((532, 392, 596, 424), fill=PINK)
info = {}
rows = asciify(im07, cell_px=CELL_PX, info=info, brown_min=0.10)
fdot, fbrow = F(MONOB, 34), F(JUA, 54)
ov = [("●", fdot, DARK) + to_xy(info, cx, cy + 6) for cx, cy in EYES07]
ov += [("/", fbrow, DARK) + to_xy(info, 388, 406), ("\\", fbrow, DARK) + to_xy(info, 566, 404)]
BIRDS["07"] = ([sprite(rows, s, overlays=ov) for s in (1, 2, 3)], info["belly_col"] * CW)

# 16 울먹 — 감동 표정에서 반짝이를 지우고, 그렁그렁한 눈 + 눈물 고임
im16 = Image.open(EMO("16")).convert("RGB")
_dd = ImageDraw.Draw(im16)
for box in ((250, 190, 350, 305), (712, 285, 808, 395), (150, 468, 241, 582)):
    _dd.rectangle(box, fill=(255, 255, 255))
EYES16 = [(394, 380), (574, 380)]
for cx, cy in EYES16:
    _dd.ellipse((cx - 46, cy - 42, cx + 50, cy + 66), fill=PINK)
_dd.ellipse((596, 430, 650, 500), fill=PINK)
info = {}
rows = asciify(im16, cell_px=CELL_PX, info=info, brown_min=0.10)
TEAR, TEAR_B = (170, 220, 255), (58, 108, 168)
for cx, cy in EYES16:                               # 눈 밑에 고인 눈물
    r, c0 = to_cell(info, cx - 36, cy + 50)
    for c in range(c0, c0 + 8):
        rows[r][c] = ("~", TEAR, TEAR_B)
r, c = to_cell(info, 624, 470)
rows[r][c] = ("'", TEAR, TEAR_B); rows[r + 1][c] = ("U", TEAR, TEAR_B)
fbig, fhi = F(MONOB, 52), F(MONOB, 18)
ov = []
for cx, cy in EYES16:
    ov.append(("●", fbig, DARK) + to_xy(info, cx, cy + 6))
    ov.append(("●", fhi, (255, 255, 255)) + to_xy(info, cx - 10, cy - 8))
BIRDS["16"] = ([sprite(rows, s, overlays=ov) for s in (1, 2, 3)], info["belly_col"] * CW)

# 03 털썩(엎드림) — 질끈 감은 눈 > <,  10 녹아내림 — 일자 눈 ㅡ ㅡ
fface = F(JUA, 62)
im03 = Image.open(EMO("03")).convert("RGB")
_dd = ImageDraw.Draw(im03)
for cx in (395, 565):
    _dd.ellipse((cx - 36, 558 - 46, cx + 36, 558 + 30), fill=PINK)
info = {}
rows = asciify(im03, cell_px=CELL_PX, info=info, brown_min=0.10)
ov = [(">", fface, DARK) + to_xy(info, 395, 560), ("<", fface, DARK) + to_xy(info, 565, 560)]
BIRDS["03"] = ([sprite(rows, s, overlays=ov) for s in (1, 2, 3)], info["belly_col"] * CW)

im10 = Image.open(EMO("10")).convert("RGB")
_dd = ImageDraw.Draw(im10)
for cx in (380, 542):
    _dd.rectangle((cx - 34, 512, cx + 34, 544), fill=PINK)
info = {}
rows = asciify(im10, cell_px=CELL_PX, info=info, brown_min=0.10)
ov = [("ㅡ", fface, DARK) + to_xy(info, cx, 528) for cx in (380, 542)]
BIRDS["10"] = ([sprite(rows, s, overlays=ov) for s in (1, 2, 3)], info["belly_col"] * CW)

fc = F(MONOB, 26)
def text_sprite(txt, font, fill, stroke=0, pad=8):
    tmp = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = tmp.textbbox((0, 0), txt, font=font, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    return im
COIN = text_sprite("(₩)", fc, YELLOW + (255,), pad=2)
COIN_D = text_sprite("(₩)", fc, (200, 150, 30, 255), pad=2)
COIN_W = COIN.width - 4

def faded(im, a):
    if a >= 0.999:
        return im
    out = im.copy()
    out.putalpha(out.getchannel("A").point(lambda v: int(v * a)))
    return out
COIN_FADE = [faded(COIN, a) for a in (1.0, 0.75, 0.5, 0.25)]
ftag = F(JUA, 66)
TAGS = [text_sprite("-" + n.replace("×", "x"), ftag, RED + (255,), stroke=7) for n, _, _ in ITEMS]

# 동전 더미: 위 줄부터 사라지도록 번호를 매긴다(아래 줄 = 마지막)
PILE = []
for row, n in enumerate(PILE_ROWS):
    x0 = (W - n * COIN_W) / 2
    for k in range(n):
        PILE.append((row, x0 + k * COIN_W + random.randint(-3, 3), BASE_Y - row * ROW_H, (row == 0 and k % 3 == 0)))
ORDER = sorted(range(len(PILE)), key=lambda i: (-PILE[i][0], random.random()))   # 사라지는 순서
NCOIN = len(PILE)
def coins_left(pct):
    return round(NCOIN * pct / 100)
FLY = {}                          # 동전 번호 -> (떠나는 시각, 속도)
prev = NCOIN
for i, (n, dur, pct) in enumerate(ITEMS):
    left = coins_left(pct)
    for j in ORDER[NCOIN - prev: NCOIN - left]:
        FLY[j] = (PAY_T[i] + random.uniform(0, 0.12), (random.uniform(420, 900), random.uniform(-950, -520)))
    prev = left

# 비처럼 떨어지는 동전(훅~코드 입력 구간)
RAIN = [(random.randint(20, W - 80), random.uniform(0, 1.0), random.uniform(0.75, 1.05)) for _ in range(26)]
RAIN_TOP, RAIN_STOP = 415, 3.7

# 바탕(안 바뀌는 것): 훅 글자, 창 틀, 도장
BASE = Image.new("RGB", (W, H), BG)
_d = ImageDraw.Draw(BASE)
fh = F(JUA, 118)
for i, line in enumerate(["월급이 통장을", "스쳐 가는 15초"]):
    w = _d.textlength(line, font=fh)
    _d.text(((W - w) / 2, HOOK_Y + i * 140), line, font=fh, fill=YELLOW if i else (255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
_d.rounded_rectangle((WX0, WY0, WX1, WY1), 22, fill=(30, 33, 44), outline=(60, 64, 80), width=2)
_d.rounded_rectangle((WX0, WY0, WX1, WY0 + 56), 22, fill=(44, 48, 62))
_d.rectangle((WX0 + 2, WY0 + 34, WX1 - 2, WY0 + 56), fill=(44, 48, 62))
for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
    _d.ellipse((WX0 + 24 + i * 34, WY0 + 18, WX0 + 44 + i * 34, WY0 + 38), fill=c)
ft = F(MONO, 28)
_d.text((WX0 + 140, WY0 + 13), "월급.py", font=ft, fill=(200, 204, 220))
OUT_Y = WY0 + 56 + 14 + 3 * 50 + 8            # 출력 칸 시작
_d.line((WX0 + 20, OUT_Y - 4, WX1 - 20, OUT_Y - 4), fill=(60, 64, 80), width=2)
_d.text((54, 1512), "@baepbaep_official", font=F(GAEGU, 32), fill=(150, 154, 170))

fm, fcode, fnum, fout, foutb = F(MONOB, 34), F(MONOB, 38), F(MONO, 28), F(MONOB, 34), F(MONOB, 40)

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def bar_value(t):
    v = 100.0
    for i, (n, dur, pct) in enumerate(ITEMS):
        if t >= PAY_T[i]:
            v0 = 100.0 if i == 0 else ITEMS[i - 1][2]
            v = v0 + (pct - v0) * ease((t - PAY_T[i]) / 0.35)
    return v

def pay_index(t):
    k = -1
    for i, pt in enumerate(PAY_T):
        if t >= pt:
            k = i
    return k

def frame(t, fi):
    im = BASE.copy()
    d = ImageDraw.Draw(im)
    k = pay_index(t)
    pct = bar_value(t)

    # --- 떨어지는 동전 ---
    tr = t + 2.3                                   # 첫 프레임부터 이미 떨어지는 중
    for x, ph, fall in RAIN:
        per = 1.15
        n0 = int((tr - ph) / per) if tr >= ph else -1
        for n in (n0, n0 - 1):
            if n < 0:
                continue
            t0 = ph + n * per
            if t0 > RAIN_STOP + 2.3:
                continue
            p = (tr - t0) / fall
            if 0 <= p < 1:
                y = RAIN_TOP + (BASE_Y - 40 - RAIN_TOP) * p * p * 0.6 + (BASE_Y - 40 - RAIN_TOP) * p * 0.4
                im.paste(COIN, (int(x), int(y)), COIN)

    # --- 동전 더미 ---
    top_row = -1
    for j, (row, x, y, dim) in enumerate(PILE):
        if j in FLY and t >= FLY[j][0]:
            dt = t - FLY[j][0]
            if dt < 0.5:
                vx, vy = FLY[j][1]
                sp = COIN_FADE[min(3, int(dt / 0.5 * 4))]
                im.paste(sp, (int(x + vx * dt), int(y + vy * dt + 500 * dt * dt)), sp)
            continue
        top_row = max(top_row, row)
        sp = COIN_D if dim else COIN
        im.paste(sp, (int(x), int(y)), sp)

    # --- 뱁뱁이 ---
    key = "24" if k < 0 else STAGES[k]
    sprs, belly_x = BIRDS[key]
    sp = sprs[(fi // 5) % 3]
    target = (BASE_Y - top_row * ROW_H + 4) if top_row >= 0 else FLOOR_Y
    frame.foot += (target - frame.foot) * 0.25
    bx = W / 2 - belly_x
    by = frame.foot - sp.height
    if key == "24":
        by -= abs(math.sin(t * math.pi * 2.2)) * 12
    if k >= 0 and t - PAY_T[k] < 0.3 and t < T_EMPTY:
        bx += math.sin((t - PAY_T[k]) * 60) * 7 * (1 - (t - PAY_T[k]) / 0.3)
    bxs = int(round(bx / CW) * CW)
    im.paste(sp, (bxs, int(by)), sp)
    if t >= T_EMPTY:                                  # 0원: 녹아내린 몸에서 영혼이 쏙 빠져나와 둥실둥실
        tt = t - T_EMPTY
        rise = (1 - ease(tt / 0.9)) * 90
        so = SOUL[(fi // 4) % 4]
        sx = bxs + belly_x + 24 - so.width / 2 + math.sin(tt * 1.5) * 8
        sy = by - so.height + 6 + rise + math.sin(tt * 2.4) * 7
        so2 = faded(so, min(1.0, tt / 0.35))
        im.paste(so2, (int(sx), int(sy)), so2)

    # --- 결제 이름표 ---
    if 0 <= k and t < PAY_T[k] + ITEMS[k][1] and t < T_EMPTY:
        p = (t - PAY_T[k]) / ITEMS[k][1]
        tg = TAGS[k]
        a = 1.0 if p < 0.7 else max(0.0, 1 - (p - 0.7) / 0.3)
        pop = ease(p / 0.12)
        tg2 = faded(tg, a)
        tx = min(W - tg.width - 16, int(885 - tg.width / 2))
        im.paste(tg2, (tx, int(540 - 60 * ease(p) - tg.height / 2 + (1 - pop) * 20)), tg2)

    # --- 잔액 막대 ---
    col = GREEN if pct > 50 else (YELLOW if pct > 18 else RED)
    blink = pct < 0.5 and int(t * 3) % 2 == 0
    d.text((150, BAR_Y - 4), "잔액", font=fm, fill=col)
    x0, x1 = 250, 800
    d.rounded_rectangle((x0, BAR_Y, x1, BAR_Y + 32), 6, outline=(RED if not blink else (120, 50, 50)) if pct < 0.5 else col, width=3)
    fillw = (x1 - x0 - 16) * pct / 100
    for s in range(20):
        xa = x0 + 8 + s * 26.8
        xb = min(xa + 21, x0 + 8 + fillw)
        if xb > xa:
            d.rectangle((xa, BAR_Y + 7, xb, BAR_Y + 25), fill=col)
    lab = f"{round(pct)}%"
    d.text((822, BAR_Y - 4), lab, font=fm, fill=(120, 50, 50) if blink else col)

    # --- 코드 창 ---
    running = t < T_OUT1
    d.text((WX1 - 190, WY0 + 13), "● 실행 중" if running else "● 끝", font=ft, fill=GREEN if running else DIM)
    started = [i for i, (_, a, b) in enumerate(CODE) if t >= a]
    show = started[-3:]
    if len(started) < 3:
        show = started
    active = started[-1]
    for slot, li in enumerate(show):
        segs, a, b = CODE[li]
        ly = WY0 + 56 + 14 + slot * 50
        hl = (li == active) or li >= 5            # 위로 주석 두 줄은 끝까지 밝게
        if li == 2 and T_LOOP <= t < T_EMPTY:           # 반복문이 돌 때마다 번쩍
            flash = k >= 0 and t - PAY_T[k] < 0.18
            d.rectangle((WX0 + 2, ly - 4, WX1 - 2, ly + 44), fill=(92, 60, 48) if flash else (52, 58, 40))
        elif hl:
            d.rectangle((WX0 + 2, ly - 4, WX1 - 2, ly + 44), fill=(52, 58, 40))
        d.text((WX0 + 22, ly + 6), str(li + 1), font=fnum, fill=DIM)
        total = sum(len(s) for s, _ in segs)
        nshow = total if b <= a or t >= b else int(total * (t - a) / (b - a))
        x = WX0 + 84
        left = nshow
        for txt, c in segs:
            part = txt[:max(0, left)]
            left -= len(txt)
            if not part:
                break
            cc = c if (hl or (li == 2 and T_LOOP <= t < T_EMPTY)) else tuple(int(v * 0.6 + 30 * 0.4) for v in c)
            d.text((x, ly), part, font=fcode, fill=cc)
            x += d.textlength(part, font=fcode)
        if b > a and a <= t < b + 0.25 and int(t * 6) % 2 == 0:   # 커서
            d.rectangle((x + 2, ly + 2, x + 20, ly + 40), fill=(230, 233, 242))
        done = (li == 0) or (li in (1, 2) and t >= T_EMPTY) or (li == 3 and t >= T_OUT0) or (li == 4 and t >= T_OUT1)
        if done:
            d.line((WX1 - 72, ly + 20, WX1 - 60, ly + 32, WX1 - 38, ly + 6), fill=GREEN, width=6, joint="curve")

    # --- 출력 칸 ---
    outs = [("> 결제: " + ITEMS[i][0], RED, fout) for i in range(k + 1)] if k >= 0 else []
    if t >= T_OUT0:
        outs.append(("> 0원", RED, foutb))
    if t >= T_OUT1:
        outs.append(("> 다음 월급까지 D-30", YELLOW, foutb))
    if not outs and t >= 0:
        outs = [("> 입금 완료", GREEN, fout)]
    vis = outs[-3:]
    for slot, (txt, c, f) in enumerate(vis):
        newest = slot == len(vis) - 1
        cc = c if newest else tuple(int(v * 0.5 + 30 * 0.5) for v in c)
        d.text((WX0 + 26, OUT_Y + 6 + slot * 48), txt, font=f, fill=cc)
    return im
frame.foot = BASE_Y - (len(PILE_ROWS) - 1) * ROW_H + 4

N = int(T_END * FPS)
if STILLS:
    os.makedirs(OUT, exist_ok=True)
    want = {round(tt * FPS): tt for tt in [0, 2.6] + [round(p + 0.55, 2) for p in PAY_T] + [T_EMPTY + 0.4, T_EMPTY + 1.6, T_END - 0.3]}
    for fi in range(N):
        im = frame(fi / FPS, fi)
        if fi in want:
            im.save(os.path.join(OUT, f"s_{want[fi]:06.2f}.jpg"), quality=88)
    print("stills", len(want))
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE)
    for fi in range(N):
        p.stdin.write(frame(fi / FPS, fi).tobytes())
    p.stdin.close(); p.wait()
    print("saved", OUT, N, "frames", N / FPS, "s")
