"""「눈 내리는 창가」 글자 그림 — 시험 장면 1장. 새 그림 0장(공식 뒷모습 그림 dir_back.png만 사용).

장면을 칸 단위 색 그림으로 먼저 칠하고(칸 = 8x16px), 밝기에 맞는 글자로 바꾼 뒤 빛 번짐을 더한다.
사용: python3 -I xmas_window.py <dl폴더> <출력.jpg> [시각t초]
"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

DL, OUT = sys.argv[1], sys.argv[2]
T = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
W, H = 1080, 1920
CW, CH = 8, 16
C, R = W // CW, H // CH            # 135 x 120
rng = np.random.default_rng(3)

# ---------------- 글자 모양(한 번만 그려 둠) ----------------
FONT = ImageFont.truetype(os.path.join(DL, "fonts", "NanumGothicCoding-Bold.ttf"), 16)
RAMP = " .,:;-~=+*#%@"
SNOW = ".+*"
GLYPHS = RAMP + "".join(ch for ch in SNOW + "|_/\\^oW&!" if ch not in RAMP)
GI = {ch: i for i, ch in enumerate(GLYPHS)}
ATLAS = np.zeros((len(GLYPHS), CH, CW), np.float32)
for i, ch in enumerate(GLYPHS):
    im = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(im).text((0, 0), ch, font=FONT, fill=255)
    ATLAS[i] = np.asarray(im, np.float32) / 255

def vgrad(top, bot, n):
    t = np.linspace(0, 1, n)[:, None]
    return np.array(top) * (1 - t) + np.array(bot) * t

# ---------------- 칠하기 ----------------
col = np.zeros((R, C, 3), np.float32)          # 칸마다 색(0~255)
glyph = np.full((R, C), -1, np.int32)          # -1이면 밝기로 고름
yy, xx = np.mgrid[0:R, 0:C]

# 방 벽: 거의 검은 따뜻한 색 + 결
col[:] = (20, 15, 20)
col += rng.normal(0, 2.2, (R, C, 1))

# 창 (바깥이 보이는 곳)
WX0, WX1, WY0, WY1 = 16, 119, 14, 90         # 창 안쪽 칸 범위
win = (xx >= WX0) & (xx < WX1) & (yy >= WY0) & (yy < WY1)
sky = vgrad((8, 12, 34), (30, 36, 76), WY1 - WY0)
col[WY0:WY1, WX0:WX1] = sky[:, None, :]

# 달(오른쪽 위, 은은하게)
mx, my = 98, 22
d = np.hypot((xx - mx) / 1.0, (yy - my) * 2.0)
halo = np.clip(1 - d / 26, 0, 1) ** 2
col += (halo * 50)[..., None] * np.array([0.8, 0.85, 1.0]) * win[..., None]
moon = (d < 5.2) & win
col[moon] = (236, 232, 214)
col[(np.hypot(xx - mx - 2.2, (yy - my + 0.6) * 2) < 4.6) & win] = col[WY0 + 9, WX0 + 70]   # 초승달로 깎기

# 별
for _ in range(70):
    x, y = rng.integers(WX0, WX1), rng.integers(WY0, WY0 + 32)
    if np.hypot(x - mx, (y - my) * 2) > 12:
        v = 150 + rng.integers(0, 90)
        col[y, x] = (v, v, min(255, v + 20)); glyph[y, x] = GI["." if v < 200 else "+"]

# 먼 산(두 겹, 눈 덮임)
def ridge(base, amp, freq, seed):
    p = np.random.default_rng(seed).uniform(0, 6.28, 3)
    x = np.arange(C)
    return base - amp * (0.6 * np.sin(x * freq + p[0]) + 0.3 * np.sin(x * freq * 2.3 + p[1]) + 0.1 * np.sin(x * freq * 5.1 + p[2]))
for base, amp, fq, sd, c in ((64, 6, 0.045, 1, (44, 52, 92)), (71, 4, 0.07, 2, (70, 78, 122))):
    top = ridge(base, amp, fq, sd)
    m = (yy >= top[None, :]) & win
    col[m] = c
    edge = m & (yy < top[None, :] + 1.2)
    col[edge] = np.array(c) * 1.5

# 땅(눈밭)
GY = 80
gnd = (yy >= GY) & win
col[gnd] = vgrad((96, 104, 146), (140, 148, 186), WY1 - GY)[(yy[gnd] - GY)]

# 마을 집들: (가운데 열, 폭, 벽 높이, 지붕 높이, 바닥 행, 창문 켜지는 시각)
HOUSES = [(54, 12, 5, 4, 81, 1.0), (67, 9, 4, 3, 79, 3.2), (80, 14, 6, 4, 82, 0.4), (95, 10, 5, 3, 80, 2.1),
          (109, 13, 6, 4, 82, 4.4), (22, 10, 4, 3, 79, 1.6), (36, 9, 5, 3, 81, 5.3), (115, 8, 4, 3, 78, 6.5)]
BULBS = []
WINDOWS = []                                   # (행, 열, 켜지는 시각)
for cx, w, wh, rh, by, ton in HOUSES:
    x0, x1 = cx - w // 2, cx + w // 2
    wall = (xx >= x0) & (xx <= x1) & (yy > by - wh) & (yy <= by) & win
    col[wall] = (40, 38, 62)
    for k in range(rh + 1):                    # 눈 덮인 세모 지붕
        y = by - wh - k
        xa, xb = x0 - 1 + k * 2, x1 + 1 - k * 2
        if xa > xb:
            break
        col[y, max(xa, WX0):min(xb, WX1 - 1) + 1] = (206, 214, 238) if k < rh else (230, 236, 250)
    # 처마 전구
    for k, bx in enumerate(range(max(x0 - 1, WX0), min(x1 + 2, WX1), 2)):
        y = by - wh
        tw = 0.55 + 0.45 * math.sin(T * 2.3 + bx * 1.7 + cx)
        c3 = [(255, 70, 70), (90, 230, 120), (255, 200, 80)][(k + cx) % 3]
        if T > ton - 0.5:
            col[y, bx] = np.array(c3) * tw; glyph[y, bx] = GI["o"]; BULBS.append((y, bx, c3, tw))
    # 창문(2칸 x 1행)
    wy = by - wh // 2
    for wx in range(x0 + 2, x1 - 1, 4):
        WINDOWS.append((wy, wx, ton + (wx - x0) * 0.13))
    # 굴뚝
    col[by - wh - rh: by - wh - 1, x1 - 2] = (40, 38, 62)

# 가로등 두 개(따뜻한 점)
LAMPS = [(72, 74), (69, 102)]

# 창문 불빛
lit = np.zeros((R, C), np.float32)
for wy, wx, ton in WINDOWS:
    a = np.clip((T - ton) / 0.6, 0, 1)
    if a > 0:
        col[wy, wx:wx + 2] = np.array((40, 38, 62)) * (1 - a) + np.array((255, 178, 92)) * a
        lit[wy, wx:wx + 2] = a
for ly, lx in LAMPS:
    col[ly, lx] = (255, 196, 120); lit[ly, lx] = 1
    col[ly + 1:ly + 6, lx] = (30, 30, 50)

# 떨어지는 눈(세 겹 깊이) — 바닥·창틀에 닿으면 쌓인다
SILL_Y = WY1 - 1
pile = np.zeros(C, np.float32)               # 창틀 바깥에 쌓인 눈 높이(칸)
flakes = []
for layer, (n, spd, chs, bri) in enumerate(((150, 2.2, ".", 120), (80, 4.0, "+", 190), (34, 6.5, "*", 255))):
    for _ in range(n):
        x0, y0 = rng.uniform(WX0, WX1), rng.uniform(-60, WY1)
        ph = rng.uniform(0, 6.28)
        flakes.append((x0, y0, spd, chs, bri, ph))
for x0, y0, spd, chs, bri, ph in flakes:
    y = y0 + spd * T
    span = (WY1 - WY0) + 60
    y = WY0 - 4 + ((y - WY0 + 4) % span)
    x = x0 + math.sin(T * 0.8 + ph) * 1.5 * (spd / 4)
    r, c = int(y), int(x)
    if WY0 <= r < SILL_Y - pile[min(max(c, 0), C - 1)] and WX0 <= c < WX1:
        col[r, c] = (bri, bri, min(255, bri + 12))
        glyph[r, c] = GI[chs]
# 창틀 바깥 눈 더미(시간에 따라 높아짐)
grow = min(1.0, T / 30) * 2.6 + 0.8
xs = np.arange(C)
pile = grow * (0.75 + 0.25 * np.sin(xs * 0.31) * np.sin(xs * 0.07 + 1))
for c in range(WX0, WX1):
    h = pile[c]
    for k in range(int(math.ceil(h))):
        r = SILL_Y - k
        a = min(1.0, h - k)
        col[r, c] = col[r, c] * (1 - a) + np.array((222, 228, 246)) * a

# 창틀(나무) + 십자 창살
FRAME = (54, 36, 30)
fr = ((xx >= WX0 - 2) & (xx < WX1 + 2) & (yy >= WY0 - 1) & (yy < WY1 + 1)) & ~win
col[fr] = FRAME
MX = (WX0 + WX1) // 2
mull = win & ((np.abs(xx - MX) <= 1) | (yy == 50))
col[mull] = FRAME
for mx_ in (MX - 1, MX + 1):                  # 창살 위에도 눈이 살짝
    pass
col[WY0 - 1, WX0 - 2:WX1 + 2] = np.array(FRAME) * 1.3
# 창턱(안쪽, 넓은 선반)
SY0, SY1 = WY1 + 1, WY1 + 3
col[SY0:SY1, WX0 - 5:WX1 + 5] = (78, 52, 40)
col[SY0, WX0 - 5:WX1 + 5] = (104, 72, 54)
for c in range(WX0 - 5, WX1 + 5):
    glyph[SY0, c] = GI["_"] if c % 2 else GI["="]

# 창에서 들어오는 푸른 달빛: 창턱·벽에 닿는 빛
spill = np.clip(1 - np.hypot((xx - MX) / 70, (yy - (WY1 + 4)) / 18), 0, 1) ** 1.6
spill[:WY1 + 1] = 0
col += (spill * 26)[..., None] * np.array([0.7, 0.8, 1.1])

# ---------------- 뱁뱁이(공식 뒷모습, 창턱에 앉아 밖을 봄) ----------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ascii_art import asciify, bbox_width, LINE_COL
BCOLS = 40
info = {}
brows = asciify(os.path.join(DL, "dir_back.png"), cell_px=bbox_width(os.path.join(DL, "dir_back.png")) / BCOLS, info=info)
BH, bw = len(brows), len(brows[0])
bx0, by0 = 30, SY0 - BH + 1
bird_mask = np.zeros((R, C), bool)
# 실루엣(빈칸 메우기용): 행마다 처음~끝 칸
for r, row in enumerate(brows):
    on = [c for c, cell in enumerate(row) if cell is not None]
    if not on:
        continue
    for c in range(on[0], on[-1] + 1):
        y, x = by0 + r, bx0 + c
        cell = row[c]
        if cell is None:
            col[y, x] = (12, 9, 16); glyph[y, x] = GI[" "]
        elif cell[1] == LINE_COL:                     # 윤곽 = 창에서 오는 푸른 테두리 빛
            col[y, x] = (150, 170, 225); glyph[y, x] = GI.get(cell[0], GI[":"])
        else:                                         # 몸(등은 그늘이라 조금 어둡게)
            col[y, x] = np.array(cell[1]) * 0.66 + np.array((0, 2, 14)); glyph[y, x] = GI.get(cell[0], GI["#"])
        bird_mask[y, x] = True

# 창턱 위 작은 초(오른쪽) — 따뜻한 빛 하나
CX, CY = 96, SY0 - 1
col[CY - 3:CY + 1, CX:CX + 2] = (236, 226, 204); glyph[CY - 3:CY + 1, CX:CX + 2] = GI["#"]
fl = 0.85 + 0.15 * math.sin(T * 11) * math.sin(T * 7.3)
col[CY - 4, CX:CX + 2] = np.array((255, 196, 96)) * fl; glyph[CY - 4, CX] = GI["/"]; glyph[CY - 4, CX + 1] = GI["\\"]
col[CY - 5, CX] = np.array((255, 226, 150)) * fl; glyph[CY - 5, CX] = GI["^"]
CANDLE = (CY - 4, CX, fl)
warm = np.clip(1 - np.hypot((xx - CX) / 26, (yy - CY) / 9), 0, 1) ** 2
col += (warm * 34 * fl)[..., None] * np.array([1.0, 0.62, 0.3]) * (~win)[..., None]

np.clip(col, 0, 255, out=col)

# ---------------- 글자로 바꾸기 ----------------
lum = (0.3 * col[..., 0] + 0.59 * col[..., 1] + 0.11 * col[..., 2]) / 255
idx = np.clip((lum ** 1.35) * (len(RAMP) - 1) * 1.6, 0, len(RAMP) - 1).astype(np.int32)
idx = np.where(glyph >= 0, glyph, idx)
# 몸은 글자가 빽빽하게(형체가 읽히게)
gcol = col / np.maximum(lum[..., None], 0.08) * 0.62           # 글자 색: 같은 색을 밝게
gcol = np.clip(np.where((lum < 0.08)[..., None], col * 3.2, gcol), 0, 255)
bg = col * np.where(bird_mask[..., None], 0.45, 0.2)                                                  # 칸 바탕: 같은 색을 어둡게

masks = ATLAS[idx]                                               # (R,C,CH,CW)
img = bg[:, :, None, None, :] * (1 - masks[..., None]) + gcol[:, :, None, None, :] * masks[..., None]
img = img.transpose(0, 2, 1, 3, 4).reshape(H, W, 3)

# ---------------- 빛 번짐(따뜻한 불빛·달) ----------------
glow_src = np.zeros((R, C, 3), np.float32)
glow_src[lit > 0] = (np.array((255, 160, 70)) * lit[lit > 0][:, None])
glow_src[moon] = (180, 190, 230)
for y, x, c3, tw in BULBS:
    glow_src[y, x] = np.array(c3) * tw * 0.9
glow_src[CANDLE[0] - 1:CANDLE[0] + 1, CANDLE[1]:CANDLE[1] + 2] = np.array((255, 160, 60)) * CANDLE[2] * 2.2
g = cv2.resize(glow_src, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST)
g = cv2.GaussianBlur(g, (0, 0), 6) * 1.6 + cv2.GaussianBlur(g, (0, 0), 18) * 1.2
img += cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
# 가장자리 어둡게(비네트)
vy, vx = np.mgrid[0:H, 0:W]
vig = 1 - 0.55 * np.clip(np.hypot((vx - W / 2) / (W * 0.62), (vy - H * 0.36) / (H * 0.62)), 0, 1) ** 2.2
img *= vig[..., None]
out = np.clip(img, 0, 255).astype(np.uint8)
Image.fromarray(out).save(OUT, quality=93)
print("saved", OUT, "grid", C, R, "bird", bw, BH)
