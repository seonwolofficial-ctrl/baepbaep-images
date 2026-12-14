"""「christmas.py」 스노볼 글자 그림 릴스 (1080x1920, 30fps). 새 그림 0장.

아래 코드 창에 한 줄이 실행되는 순간, 그 줄이 위쪽 스노볼 그림을 실제로 만들거나 바꾼다.
뱁뱁이는 공식 표정 23번(추워·털찐)을 글자로 바꿔 광장 벤치에 앉힌다.
사용: python3 -I globe_reel.py <dl폴더> <출력.mp4>
      python3 -I globe_reel.py <dl폴더> <출력폴더> stills t1 t2 ...
"""
import os, sys, math, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ascii_art import asciify, LINE_COL

DL, OUT = sys.argv[1], sys.argv[2]
STILLS = len(sys.argv) > 3 and sys.argv[3] == "stills"
W, H, FPS = 1080, 1920, 30
CW, CH = 8, 16
C, R = W // CW, H // CH
rng = np.random.default_rng(12)

def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def eout(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3

# ================= 코드 대본: (조각들, 치기 시작, 치기 끝) — 끝난 뒤 0.15초에 실행 =================
KW, ID, FN, OP, NUM, STR, CMT = (255, 123, 172), (230, 233, 242), (130, 200, 255), (160, 166, 186), (255, 196, 110), (190, 230, 130), (110, 120, 140)
CODE = [
    ([("# christmas.py", CMT)], -1, -1),
    ([("globe", ID), (" = ", OP), ("Glass", FN), ("(radius=", OP), ("0.42", NUM), (")", OP)], -1, -1),
    ([("town", ID), ("  = ", OP), ("globe", ID), (".add(", OP), ("Village", FN), ("(", OP), ("7", NUM), ("))", OP)], 2.6, 3.8),
    ([("sky", ID), ("   = ", OP), ("Night", FN), ("(stars=", OP), ("120", NUM), (")", OP)], 5.4, 6.4),
    ([("snow", ID), ("  = ", OP), ("Snow", FN), ("(count=", OP), ("0", NUM), (")", OP)], 8.0, 9.0),
    ([("for", KW), (" w ", ID), ("in", KW), (" town.windows: ", ID), ("w.light", FN), ("()", OP)], 12.4, 14.0),
    ([("town.square.add(", ID), ("Tree", FN), ("(lights=", OP), ("True", KW), ("))", OP)], 17.4, 19.0),
    ([("town.bench.add(", ID), ("baepbaep", STR), (")", OP)], 21.0, 22.2),
    ([("globe", ID), (".shake", FN), ("()", OP)], 24.4, 25.2),
    ([("while", KW), (" not ", KW), ("christmas", ID), (": ", OP), ("wait", FN), ("()", OP)], 28.6, 30.2),
]
EX = [b + 0.15 if b > 0 else 0 for _, a, b in CODE]
EX[1] = 0.0                            # 첫 줄은 첫 프레임에 이미 실행 중(훅)
T_GLASS, T_TOWN, T_SKY, T_SNOW0 = EX[1], EX[2], EX[3], EX[4]
T_EDIT0, T_EDIT1 = 10.0, 10.8          # count=0 → 800 고쳐 치기
T_SNOW = T_EDIT1 + 0.15
T_WIN, T_TREE, T_BIRD, T_SHAKE, T_WAIT = EX[5], EX[6], EX[7], EX[8], EX[9]
DUR = 35.0

def code_text(i, t):
    """t 시각에 화면에 보이는 i번째 줄의 조각들(고쳐 치기 반영)."""
    segs = [list(s) for s in CODE[i][0]]
    if i == 4:
        if t >= T_EDIT0:
            k = min(3, int((t - T_EDIT0) / ((T_EDIT1 - T_EDIT0) / 4)))   # 지우기 1번 + 800 세 글자
            segs[4][0] = ["", "8", "80", "800"][k] if k > 0 else ""
    return segs

# ================= 글자 모양 =================
FONT = ImageFont.truetype(os.path.join(DL, "fonts", "NanumGothicCoding-Bold.ttf"), 16)
RAMP = " .,:;-~=+*#%@"
GLYPHS = RAMP + "".join(ch for ch in ".+*|_/\\^oW&!()" if ch not in RAMP)
GI = {ch: i for i, ch in enumerate(GLYPHS)}
ATLAS = np.zeros((len(GLYPHS), CH, CW), np.float32)
for i, ch in enumerate(GLYPHS):
    im = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(im).text((0, 0), ch, font=FONT, fill=255)
    ATLAS[i] = np.asarray(im, np.float32) / 255

# ================= 장면 기하(칸 좌표) =================
yy, xx = np.mgrid[0:R, 0:C]
GCX, GCY, GR = 67.5, 42.0, 380.0                     # 유리구 중심(칸)·반지름(px)
PX = (xx + 0.5 - GCX) * CW; PY = (yy + 0.5 - GCY) * CH
DIST = np.hypot(PX, PY)
ANG = (np.degrees(np.arctan2(PY, PX)) + 360) % 360
INSIDE = DIST < GR - 10
RING = np.abs(DIST - GR) < 9
GROUND_Y = GCY + 9 + 1.5 * np.cos((xx - GCX) / 18.0)  # 눈 덮인 땅 윗선(행)
GROUND = INSIDE & (yy >= GROUND_Y)
PED_TOP = int(GCY + GR / CH) - 1                     # 받침대
PED = np.zeros((R, C), bool)
for r in range(PED_TOP, PED_TOP + 10):
    half = 40 - (r - PED_TOP) * 0.6 if r < PED_TOP + 7 else 45
    PED[r, int(GCX - half):int(GCX + half)] = True
PED &= ~INSIDE

# 바깥 배경: 남색 + 흐린 따뜻한 불빛(초점 나간 전구)
BG = np.zeros((R, C, 3), np.float32)
BG[:] = np.array((10, 10, 24))
BG += (np.clip(1 - DIST / 900, 0, 1) ** 2 * 22)[..., None] * np.array([0.6, 0.65, 1.0])
BOKEH = [(rng.uniform(0, W), rng.uniform(0, 1150), rng.uniform(14, 36), [(255, 170, 80), (255, 120, 90), (255, 210, 140), (140, 200, 255)][rng.integers(0, 4)], rng.uniform(0, 6.28)) for _ in range(22)]

# 집 7채: (가운데 열, 폭, 벽 높이, 지붕 높이, 불 켜지는 순서)
HOUSES = [(36, 9, 4, 3, 0.0), (47, 8, 5, 3, 0.35), (58, 10, 4, 4, 0.15), (79, 9, 5, 3, 0.55), (90, 10, 4, 3, 0.25), (100, 8, 4, 3, 0.7), (69, 6, 3, 2, 0.45)]
def house_base(cx):
    return int(GROUND_Y[0, int(cx)]) + 1
WINDOWS = []
for k, (cx, w, wh, rh, order) in enumerate(HOUSES):
    by = house_base(cx)
    for wx in range(cx - w // 2 + 2, cx + w // 2 - 1, 3):
        WINDOWS.append((by - wh // 2 - 1, wx, order, k))
TREE_X, TREE_BASE = 84, house_base(84) + 6
BENCH_X0, BENCH_X1, BENCH_Y = 50, 74, None

# 뱁뱁이(23 추워·털찐): 눈송이·떨림 선을 지우고(가장 큰 덩어리만) 글자로
src = np.asarray(Image.open(os.path.join(DL, "emotes", "emo_23.png")).convert("RGB")).copy()
nonw = (src.min(axis=2) < 225).astype(np.uint8)
n, lab, stats, _ = cv2.connectedComponentsWithStats(cv2.dilate(nonw, np.ones((5, 5), np.uint8)), 8)
keep = (lab == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]))
src[~keep] = 255
_bimg = Image.fromarray(src)
from ascii_art import bbox_width
_cpx = bbox_width(_bimg) / 26 if False else None
_tmp = os.path.join(os.path.dirname(OUT) if not STILLS else OUT, "_emo23_clean.png")
os.makedirs(os.path.dirname(_tmp), exist_ok=True); _bimg.save(_tmp)
_cpx = bbox_width(_tmp) / 26
_info = {}
BIRD = asciify(_tmp, cell_px=_cpx, info=_info)
for ex_, ey_ in ((392, 404), (536, 404)):            # 감은 눈(ㅡ)을 다시 그려 넣음
    r_, c_ = int((ey_ - _info["y0"]) / (_cpx * 2)), int((ex_ - _info["x0"]) / _cpx)
    for dc in (0, 1):
        BIRD[r_][c_ + dc] = ("-", (120, 66, 70))
BH, BW = len(BIRD), len(BIRD[0])

# 눈송이(유리구 안, px 좌표)
NFLAKE = 520
FL = np.zeros((NFLAKE, 5), np.float32)              # x, y, 속도, 흔들림 위상, 깊이(0~1)
FL[:, 0] = rng.uniform(-GR, GR, NFLAKE); FL[:, 1] = rng.uniform(-GR, GR, NFLAKE)
FL[:, 2] = rng.uniform(18, 46, NFLAKE); FL[:, 3] = rng.uniform(0, 6.28, NFLAKE); FL[:, 4] = rng.uniform(0, 1, NFLAKE)

# 코드 창
CODE_X0, CODE_Y0, CODE_X1, CODE_Y1 = 44, 1232, 1036, 1530
FC = ImageFont.truetype(os.path.join(DL, "fonts", "NanumGothicCoding-Bold.ttf"), 31)
FCN = ImageFont.truetype(os.path.join(DL, "fonts", "NanumGothicCoding-Regular.ttf"), 26)
LINE_H = 44
SHOW = 5

vy, vx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.6 * np.clip(np.hypot((vx - W / 2) / (W * 0.7), (vy - H * 0.33) / (H * 0.6)), 0, 1) ** 2.4).astype(np.float32)[..., None]
del vy, vx

def render(t, fi):
    col = BG.copy()
    glyph = np.full((R, C), -1, np.int32)
    glow = np.zeros((R, C, 3), np.float32)
    flash = 0.0
    for e in EX[1:] + [T_SNOW]:
        if 0 <= t - e < 0.35:
            flash = max(flash, 1 - (t - e) / 0.35)

    # 흐린 불빛(배경)
    for bx, by, rad, c3, ph in BOKEH:
        a = 0.35 + 0.25 * math.sin(t * 0.7 + ph)
        cx_, cy_ = int(bx / CW), int(by / CH)
        if 0 <= cx_ < C and 0 <= cy_ < R and not INSIDE[cy_, cx_]:
            glow[cy_, cx_] += np.array(c3) * a * rad / 30

    # ---- 유리구 ----
    gp = eout((t - T_GLASS + 0.25) / 1.1)
    if gp > 0:
        inside_a = ease((t - T_GLASS - 0.6) / 0.8)
        col[INSIDE] = col[INSIDE] * (1 - inside_a) + np.array((16, 20, 40)) * inside_a
        ring = RING & (((ANG - 270) % 360) <= gp * 360)
        col[ring] = (120, 140, 190); glyph[ring] = GI[":"]
        hl = RING & (ANG > 195) & (ANG < 245) & ring
        col[hl] = (220, 232, 255); glyph[hl] = GI["#"]
        refl = INSIDE & (np.abs(DIST - GR * 0.8) < 8) & (ANG > 205) & (ANG < 235)
        col[refl] = col[refl] * 0.5 + np.array((150, 165, 210)) * 0.5 * inside_a; glyph[refl] = np.where(inside_a > 0.5, GI["/"], glyph[refl])
        # 받침대
        pa = ease((t - T_GLASS - 0.3) / 0.8)
        pc = np.array((120, 78, 40)) * pa + col[PED] * (1 - pa) if False else None
        col[PED] = col[PED] * (1 - pa) + np.array((122, 80, 42)) * pa
        top = PED & (yy == PED_TOP)
        col[top] = col[top] * (1 - pa) + np.array((210, 160, 80)) * pa
        band = PED & (yy == PED_TOP + 5)
        col[band] = col[band] * (1 - pa) + np.array((230, 186, 96)) * pa

    # ---- 밤하늘 ----
    sp = ease((t - T_SKY) / 1.5)
    if sp > 0:
        skyc = np.array((8, 12, 34)) + (yy - (GCY - GR / CH))[..., None] / (GR / CH * 2) * np.array((22, 26, 46))
        m = INSIDE & ~GROUND
        col[m] = col[m] * (1 - sp) + skyc[m] * sp
        srng = np.random.default_rng(5)
        for k in range(120):
            x = srng.integers(int(GCX - 44), int(GCX + 44)); y = srng.integers(int(GCY - 22), int(GCY + 4))
            if INSIDE[y, x] and k < sp * 120:
                v = 140 + srng.integers(0, 110) * (0.75 + 0.25 * math.sin(t * 1.4 + k))
                col[y, x] = (v, v, min(255, v + 20)); glyph[y, x] = GI["." if v < 200 else "+"]

    # ---- 마을 ----
    tp = (t - T_TOWN)
    if tp > 0:
        ga = ease(tp / 0.6)
        gcol = np.array((104, 112, 150)) + (yy - GROUND_Y)[..., None] * np.array((3, 3, 3))
        col[GROUND] = col[GROUND] * (1 - ga) + np.clip(gcol[GROUND], 0, 240) * ga
        for k, (cx, w, wh, rh, order) in enumerate(HOUSES):
            h = eout((tp - 0.3 - k * 0.12) / 0.7)
            if h <= 0:
                continue
            by = house_base(cx)
            x0, x1 = cx - w // 2, cx + w // 2
            top_wall = by - int(round(wh * h))
            col[top_wall:by + 1, x0:x1 + 1] = (44, 40, 66)
            for j in range(rh + 1):
                y = top_wall - 1 - j
                xa, xb = x0 - 1 + j * 2, x1 + 1 - j * 2
                if xa > xb:
                    break
                col[y, xa:xb + 1] = (210, 218, 240) if j < rh else (236, 240, 252)
        # 벤치
        if tp > 1.2:
            by = house_base(62) + 7
            col[by, BENCH_X0:BENCH_X1] = (120, 82, 54); glyph[by, BENCH_X0:BENCH_X1] = GI["="]
            col[by + 1, BENCH_X0 + 1] = col[by + 1, BENCH_X1 - 2] = (90, 60, 40); glyph[by + 1, BENCH_X0 + 1] = glyph[by + 1, BENCH_X1 - 2] = GI["|"]
        # 창문 불: 반복문이 도는 동안 하나씩
        for wy, wx, order, k in WINDOWS:
            ton = T_WIN + 0.2 + order * 2.6 + (wx % 3) * 0.1
            h = eout((tp - 0.3 - k * 0.12) / 0.7)
            if h < 1:
                continue
            a = ease((t - ton) / 0.4)
            c3 = np.array((48, 44, 70)) * (1 - a) + np.array((255, 180, 90)) * a
            col[wy, wx] = c3; glyph[wy, wx] = GI["#"] if a > 0.5 else -1
            if a > 0:
                glow[wy, wx] += np.array((255, 160, 70)) * a * 1.1

    # ---- 나무(광장, 작게) ----
    trp = t - T_TREE
    if trp > 0:
        gh = eout(trp / 0.9)
        TH = int(round(11 * gh))
        for j in range(TH):
            y = TREE_BASE - 2 - j
            half = (TH - j) * 0.45 + 0.5
            x0, x1 = int(round(TREE_X - half)), int(round(TREE_X + half))
            col[y, x0:x1 + 1] = (34, 96, 60); glyph[y, x0:x1 + 1] = GI["^"] if j % 2 else GI["*"]
        col[TREE_BASE - 1:TREE_BASE + 1, TREE_X] = (90, 60, 40); glyph[TREE_BASE - 1:TREE_BASE + 1, TREE_X] = GI["|"]
        if TH > 0:
            star_y = TREE_BASE - 2 - TH
            col[star_y, TREE_X] = (255, 220, 120); glyph[star_y, TREE_X] = GI["*"]; glow[star_y, TREE_X] += (255, 200, 90)
        brng = np.random.default_rng(7)
        for b in range(16):
            j = brng.integers(0, 10); side = brng.uniform(-1, 1)
            if j >= TH:
                continue
            y = TREE_BASE - 2 - j; x = int(round(TREE_X + side * ((TH - j) * 0.45)))
            on = ease((trp - 0.9 - b * 0.06) / 0.2)
            if on > 0:
                c3 = [(255, 80, 80), (255, 210, 90), (120, 220, 255), (255, 140, 200)][b % 4]
                tw = on * (0.55 + 0.45 * math.sin(t * 3 + b * 1.9))
                col[y, x] = np.array(c3) * tw; glyph[y, x] = GI["o"]; glow[y, x] += np.array(c3) * tw * 0.8

    # ---- 뱁뱁이(벤치에 폴짝) ----
    bp = t - T_BIRD
    if bp > 0:
        by_seat = house_base(62) + 7
        hop = max(0.0, math.sin(min(bp, 0.6) / 0.6 * math.pi)) * 5 if bp < 0.6 else 0
        land = eout(bp / 0.25)
        y0 = int(round(by_seat - BH + 3 - hop - (1 - land) * 3))
        x0 = int(round((BENCH_X0 + BENCH_X1) / 2 - BW / 2))
        for r, row in enumerate(BIRD):
            for c, cell in enumerate(row):
                y, x = y0 + r, x0 + c
                if cell is None or not (0 <= y < R):
                    continue
                if cell[1] == LINE_COL:
                    col[y, x] = (230, 220, 210)
                else:
                    col[y, x] = cell[1]
                glyph[y, x] = GI.get(cell[0], GI["#"])

    # ---- 눈(유리구 안) ----
    if t >= T_SNOW:
        n = int(NFLAKE * eout((t - T_SNOW) / 1.4))
        sh = t - T_SHAKE
        swirl = math.exp(-max(sh, 0) / 1.6) * (sh > 0)
        wait_slow = 1 - 0.6 * ease((t - T_WAIT) / 3)
        for i in range(n):
            x0, y0, spd, ph, dep = FL[i]
            y = y0 + spd * wait_slow * (t - T_SNOW)
            x = x0 + math.sin(t * 0.9 + ph) * 10
            if swirl > 0.01:
                a = ph + sh * (2.2 + dep)
                rr = 120 + 200 * ((i * 37) % 100) / 100
                x = x * (1 - swirl) + math.cos(a) * rr * swirl
                y = (y - 260 * swirl) * (1 - swirl) + math.sin(a) * rr * 0.8 * swirl
            span = 2 * GR
            y = -GR + ((y + GR) % span)
            c_ = int(GCX + x / CW); r_ = int(GCY + y / CH)
            if 0 <= r_ < R and 0 <= c_ < C and INSIDE[r_, c_] and not (GROUND[r_, c_] and swirl < 0.2):
                v = 170 + 85 * dep
                col[r_, c_] = (v, v, min(255, v + 10)); glyph[r_, c_] = GI["*" if dep > 0.88 else ("+" if dep > 0.55 else ".")]

    # 흔들기: 유리구·받침대가 좌우로 흔들림
    if 0 <= t - T_SHAKE < 1.6:
        off = int(round(math.sin((t - T_SHAKE) * 26) * 3 * (1 - (t - T_SHAKE) / 1.6)))
        if off:
            band = slice(int(GCY - GR / CH) - 1, PED_TOP + 11)
            col[band] = np.roll(col[band], off, axis=1); glyph[band] = np.roll(glyph[band], off, axis=1); glow[band] = np.roll(glow[band], off, axis=1)

    # ---- 글자로 ----
    np.clip(col, 0, 255, out=col)
    lum = (0.3 * col[..., 0] + 0.59 * col[..., 1] + 0.11 * col[..., 2]) / 255
    idx = np.clip((lum ** 1.3) * (len(RAMP) - 1) * 1.55, 0, len(RAMP) - 1).astype(np.int32)
    idx = np.where(glyph >= 0, glyph, idx)
    gcol = np.clip(np.where((lum < 0.08)[..., None], col * 3.0, col / np.maximum(lum[..., None], 0.08) * 0.64), 0, 255)
    bgc = col * 0.22
    masks = ATLAS[idx][..., None]
    img = bgc[:, :, None, None, :] * (1 - masks) + gcol[:, :, None, None, :] * masks
    img = img.transpose(0, 2, 1, 3, 4).reshape(H, W, 3)
    g = cv2.resize(glow, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST)
    g = cv2.GaussianBlur(g, (0, 0), 5) * 1.6 + cv2.GaussianBlur(g, (0, 0), 16) * 1.4
    img += cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    if flash > 0:
        img[:1200] += 26 * flash
    img *= VIG
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

    # ---- 코드 창 ----
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((CODE_X0, CODE_Y0, CODE_X1, CODE_Y1), 20, fill=(22, 24, 34), outline=(52, 56, 72), width=2)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((CODE_X0 + 20 + i * 30, CODE_Y0 + 16, CODE_X0 + 38 + i * 30, CODE_Y0 + 34), fill=c)
    d.text((CODE_X0 + 130, CODE_Y0 + 10), "christmas.py", font=FCN, fill=(170, 176, 196))
    started = [i for i, (_, a, b) in enumerate(CODE) if a < 0 or t >= a]
    show = started[-SHOW:]
    active = started[-1]
    for slot, i in enumerate(show):
        segs = code_text(i, t)
        a, b = CODE[i][1], CODE[i][2]
        ly = CODE_Y0 + 50 + slot * LINE_H
        hl = i == active
        ran = i > 0 and t >= EX[i] and t - EX[i] < 0.5
        if hl or ran:
            d.rectangle((CODE_X0 + 2, ly - 4, CODE_X1 - 2, ly + 38), fill=(48, 58, 44) if ran else (34, 38, 52))
        d.text((CODE_X0 + 18, ly + 4), str(i + 1), font=FCN, fill=(84, 90, 110))
        total = sum(len(s[0]) for s in segs)
        if a < 0 or t >= b:
            nshow = total
        else:
            nshow = int(total * (t - a) / (b - a))
        x = CODE_X0 + 66
        left = nshow
        cur_x = None
        for txt, c in segs:
            part = txt[:max(0, left)]; left -= len(txt)
            if part:
                cc = c if hl or ran else tuple(int(v * 0.62 + 22 * 0.38) for v in c)
                d.text((x, ly), part, font=FC, fill=cc)
                x += d.textlength(part, font=FC)
            if i == 4 and txt in ("", "8", "80", "800", "0") and T_EDIT0 - 0.3 <= t < T_EDIT1 + 0.3:
                cur_x = x
        if i == 4 and cur_x is not None and T_EDIT0 - 0.3 <= t < T_EDIT1 + 0.2:
            if int(t * 6) % 2 == 0:
                d.rectangle((cur_x + 1, ly + 2, cur_x + 16, ly + 36), fill=(230, 233, 242))
        elif hl and (a < 0 or t < b + 0.4 or i == len(CODE) - 1) and int(t * 3) % 2 == 0:
            d.rectangle((x + 2, ly + 2, x + 17, ly + 36), fill=(230, 233, 242))
    # 도장
    d.text((48, 1542), "@baepbaep_official", font=ImageFont.truetype(os.path.join(DL, "fonts", "Gaegu-Bold.ttf"), 30), fill=(120, 124, 142))
    return out

if STILLS:
    os.makedirs(OUT, exist_ok=True)
    for tt in map(float, sys.argv[4:]):
        render(tt, int(tt * FPS)).save(os.path.join(OUT, f"g_{tt:05.1f}.jpg"), quality=90)
    print("stills ok")
else:
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE)
    for fi in range(N):
        p.stdin.write(render(fi / FPS, fi).tobytes())
    p.stdin.close(); p.wait()
    print("saved", OUT, N, "frames")
