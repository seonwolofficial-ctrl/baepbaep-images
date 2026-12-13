"""「눈 내리는 창가」 글자 그림 릴스 (1080x1920, 30fps, 36초). 새 그림 0장.

공식 뒷모습 그림(dir_back.png)만 글자로 바꿔 쓰고, 나머지는 전부 코드로 칠한다.
사용: python3 -I xmas_reel.py <dl폴더> <출력.mp4>            영상(소리 없음)
      python3 -I xmas_reel.py <dl폴더> <출력폴더> stills t1 t2 ...   확인용 정지 장면
"""
import os, sys, math, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ascii_art import asciify, bbox_width, LINE_COL

DL, OUT = sys.argv[1], sys.argv[2]
STILLS = len(sys.argv) > 3 and sys.argv[3] == "stills"
W, H, FPS, DUR = 1080, 1920, 30, 36.0
CW, CH = 8, 16
C, R = W // CW, H // CH
rng = np.random.default_rng(3)

# ---------------- 시간표 ----------------
T_LIGHTS0, T_LIGHTS1 = 3.5, 18.0     # 마을 불이 하나씩 켜지는 구간
T_WARM = 23.0                        # 방 안쪽(오른쪽)에서 따뜻한 빛이 번지기 시작
T_COME0, T_COME1 = 25.5, 29.0        # 누군가 옆으로 와서 앉음
T_TITLE_OUT = (3.0, 4.2)             # 첫 문구가 사라지는 구간

# ---------------- 글자 모양 ----------------
FONT = ImageFont.truetype(os.path.join(DL, "fonts", "NanumGothicCoding-Bold.ttf"), 16)
RAMP = " .,:;-~=+*#%@"
GLYPHS = RAMP + "".join(ch for ch in ".+*|_/\\^oW&!" if ch not in RAMP)
GI = {ch: i for i, ch in enumerate(GLYPHS)}
ATLAS = np.zeros((len(GLYPHS), CH, CW), np.float32)
for i, ch in enumerate(GLYPHS):
    im = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(im).text((0, 0), ch, font=FONT, fill=255)
    ATLAS[i] = np.asarray(im, np.float32) / 255

def vgrad(top, bot, n):
    t = np.linspace(0, 1, n)[:, None]
    return np.array(top) * (1 - t) + np.array(bot) * t

def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)

yy, xx = np.mgrid[0:R, 0:C]
WX0, WX1, WY0, WY1 = 16, 119, 14, 90
win = (xx >= WX0) & (xx < WX1) & (yy >= WY0) & (yy < WY1)
MX = (WX0 + WX1) // 2
SY0 = WY1 + 1
SILL_Y = WY1 - 1

# ---------------- 바뀌지 않는 바탕(한 번만 칠함) ----------------
base = np.zeros((R, C, 3), np.float32)
bglyph = np.full((R, C), -1, np.int32)
base[:] = (20, 15, 20)
base += rng.normal(0, 2.2, (R, C, 1))
base[WY0:WY1, WX0:WX1] = vgrad((8, 12, 34), (30, 36, 76), WY1 - WY0)[:, None, :]
mx, my = 98, 22
d = np.hypot(xx - mx, (yy - my) * 2.0)
base += (np.clip(1 - d / 26, 0, 1) ** 2 * 50)[..., None] * np.array([0.8, 0.85, 1.0]) * win[..., None]
moon = (d < 5.2) & win
base[moon] = (236, 232, 214)
base[(np.hypot(xx - mx - 2.2, (yy - my + 0.6) * 2) < 4.6) & win] = base[WY0 + 9, WX0 + 70]
STARS = []
for _ in range(70):
    x, y = rng.integers(WX0, WX1), rng.integers(WY0, WY0 + 32)
    if np.hypot(x - mx, (y - my) * 2) > 12:
        STARS.append((y, x, 150 + rng.integers(0, 90), rng.uniform(0, 6.28)))

def ridge(b, amp, freq, seed):
    p = np.random.default_rng(seed).uniform(0, 6.28, 3)
    x = np.arange(C)
    return b - amp * (0.6 * np.sin(x * freq + p[0]) + 0.3 * np.sin(x * freq * 2.3 + p[1]) + 0.1 * np.sin(x * freq * 5.1 + p[2]))
for b_, amp, fq, sd, c in ((64, 6, 0.045, 1, (44, 52, 92)), (71, 4, 0.07, 2, (70, 78, 122))):
    top = ridge(b_, amp, fq, sd)
    m = (yy >= top[None, :]) & win
    base[m] = c
    base[m & (yy < top[None, :] + 1.2)] = np.array(c) * 1.5
GY = 80
gnd = (yy >= GY) & win
base[gnd] = vgrad((96, 104, 146), (140, 148, 186), WY1 - GY)[(yy[gnd] - GY)]

# 집: (가운데 열, 폭, 벽 높이, 지붕 높이, 바닥 행, 불 켜지는 순서 0~1)
HOUSES = [(54, 12, 5, 4, 81, 0.15), (67, 9, 4, 3, 79, 0.45), (80, 14, 6, 4, 82, 0.0), (95, 10, 5, 3, 80, 0.3),
          (109, 13, 6, 4, 82, 0.62), (22, 10, 4, 3, 79, 0.22), (36, 9, 5, 3, 81, 0.78), (115, 8, 4, 3, 78, 0.92)]
WINDOWS, BULBS, CHIMNEYS = [], [], []
def at_order(o):
    return T_LIGHTS0 + o * (T_LIGHTS1 - T_LIGHTS0)
for cx, w, wh, rh, by, order in HOUSES:
    x0, x1 = cx - w // 2, cx + w // 2
    ton = at_order(order)
    base[(xx >= x0) & (xx <= x1) & (yy > by - wh) & (yy <= by) & win] = (40, 38, 62)
    for k in range(rh + 1):
        y = by - wh - k
        xa, xb = x0 - 1 + k * 2, x1 + 1 - k * 2
        if xa > xb:
            break
        base[y, max(xa, WX0):min(xb, WX1 - 1) + 1] = (206, 214, 238) if k < rh else (230, 236, 250)
    for k, bx in enumerate(range(max(x0 - 1, WX0), min(x1 + 2, WX1), 2)):
        BULBS.append((by - wh, bx, [(255, 70, 70), (90, 230, 120), (255, 200, 80)][(k + cx) % 3], ton + 0.5 + k * 0.06, bx * 1.7 + cx))
    wy = by - wh // 2
    for wx in range(x0 + 2, x1 - 1, 4):
        WINDOWS.append((wy, wx, ton + (wx - x0) * 0.08))
    base[by - wh - rh: by - wh - 1, x1 - 2] = (40, 38, 62)
    CHIMNEYS.append((by - wh - rh - 1, x1 - 2, ton))
LAMPS = [(72, 74, at_order(0.05)), (69, 102, at_order(0.5))]
for ly, lx, _ in LAMPS:
    base[ly + 1:ly + 6, lx] = (30, 30, 50)

# 창틀·창살·창턱
FRAME = (54, 36, 30)
fr = ((xx >= WX0 - 2) & (xx < WX1 + 2) & (yy >= WY0 - 1) & (yy < WY1 + 1)) & ~win
mull = win & ((np.abs(xx - MX) <= 1) | (yy == 50))
FRAME_M = fr | mull
base[FRAME_M] = FRAME
base[WY0 - 1, WX0 - 2:WX1 + 2] = np.array(FRAME) * 1.3
base[SY0:SY0 + 2, WX0 - 5:WX1 + 5] = (78, 52, 40)
base[SY0, WX0 - 5:WX1 + 5] = (104, 72, 54)
for c in range(WX0 - 5, WX1 + 5):
    bglyph[SY0, c] = GI["_"] if c % 2 else GI["="]
spill = np.clip(1 - np.hypot((xx - MX) / 70, (yy - (WY1 + 4)) / 18), 0, 1) ** 1.6
spill[:WY1 + 1] = 0
base += (spill * 26)[..., None] * np.array([0.7, 0.8, 1.1])

# 따뜻한 방 빛(오른쪽 문 쪽에서): 세기 지도
warm_map = np.clip(1 - np.hypot((xx - C) / 95, (yy - 96) / 40), 0, 1) ** 1.5
warm_map[win] *= 0.15

# 뱁뱁이(공식 뒷모습) — 글자 칸 변환
BACK = os.path.join(DL, "dir_back.png")
def bird_cells(cols):
    rows = asciify(BACK, cell_px=bbox_width(BACK) / cols)
    out = []
    for r, row in enumerate(rows):
        on = [c for c, cell in enumerate(row) if cell is not None]
        if not on:
            continue
        for c in range(on[0], on[-1] + 1):
            out.append((r, c, row[c]))
    return out, len(rows)
BIRD, BH = bird_cells(40)
BX0, BY0 = 30, SY0 - BH + 1
FRIEND, FH = bird_cells(30)          # 옆에 와서 앉는 작은 그림자
FX_END, FY0 = 76, SY0 - FH + 1

# 초(창턱 오른쪽 끝)
CX, CY = 108, SY0 - 1

# 첫 문구(위쪽, 3초 뒤 사라짐)
TITLE = Image.new("RGBA", (W, 230), (0, 0, 0, 0))
_d = ImageDraw.Draw(TITLE)
ft = ImageFont.truetype(os.path.join(DL, "fonts", "Gaegu-Bold.ttf"), 64)
for i, line in enumerate(["혼자 보내는 크리스마스이브", "인 줄 알았는데"]):
    w_ = _d.textlength(line, font=ft)
    _d.text(((W - w_) / 2, 20 + i * 84), line, font=ft, fill=(244, 236, 220, 255))
TITLE_A = np.asarray(TITLE).astype(np.float32)

# 눈송이
FLAKES = []
for n, spd, ch, bri in ((170, 2.2, ".", 120), (90, 4.0, "+", 190), (40, 6.5, "*", 255)):
    for _ in range(n):
        FLAKES.append((rng.uniform(WX0, WX1), rng.uniform(-60, WY1), spd, GI[ch], bri, rng.uniform(0, 6.28)))
PILE_SHAPE = 0.75 + 0.25 * np.sin(np.arange(C) * 0.31) * np.sin(np.arange(C) * 0.07 + 1)

vy, vx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.55 * np.clip(np.hypot((vx - W / 2) / (W * 0.62), (vy - H * 0.36) / (H * 0.62)), 0, 1) ** 2.2).astype(np.float32)[..., None]
del vy, vx

def render(T):
    col = base.copy()
    glyph = bglyph.copy()
    lit = np.zeros((R, C), np.float32)
    glow = np.zeros((R, C, 3), np.float32)

    for y, x, v, ph in STARS:
        tw = 0.75 + 0.25 * math.sin(T * 1.3 + ph)
        col[y, x] = (v * tw, v * tw, min(255, (v + 20) * tw))
        glyph[y, x] = GI["." if v < 200 else "+"]
    for wy, wx, ton in WINDOWS:
        a = ease((T - ton) / 0.7)
        if a > 0:
            col[wy, wx:wx + 2] = np.array((40, 38, 62)) * (1 - a) + np.array((255, 178, 92)) * a
            lit[wy, wx:wx + 2] = a
    for y, x, c3, ton, ph in BULBS:
        a = ease((T - ton) / 0.4)
        if a > 0:
            tw = (0.55 + 0.45 * math.sin(T * 2.3 + ph)) * a
            col[y, x] = np.array(c3) * tw; glyph[y, x] = GI["o"]
            glow[y, x] = np.array(c3) * tw * 0.9
    for ly, lx, ton in LAMPS:
        a = ease((T - ton) / 0.8)
        col[ly, lx] = np.array((255, 196, 120)) * a + np.array((30, 30, 50)) * (1 - a); lit[ly, lx] = a
    for cy, cx, ton in CHIMNEYS:                          # 불이 켜진 집 굴뚝에서 연기
        if T > ton + 1:
            for k in range(4):
                ph = (T * 0.6 + k * 0.25) % 1.0
                y = int(cy - ph * 6); x = int(round(cx + math.sin(T + k) * 0.8 + ph * 2))
                if WY0 <= y < WY1 and WX0 <= x < WX1:
                    v = 90 * (1 - ph)
                    col[y, x] = col[y, x] * 0.5 + np.array((v, v, v + 10)); glyph[y, x] = GI["~"]

    pile = (0.8 + min(1.0, T / DUR) * 2.4) * PILE_SHAPE
    for x0, y0, spd, gi, bri, ph in FLAKES:
        span = (WY1 - WY0) + 60
        y = WY0 - 4 + ((y0 + spd * T - WY0 + 4) % span)
        x = x0 + math.sin(T * 0.8 + ph) * 1.5 * (spd / 4)
        r, c = int(y), int(x)
        if WY0 <= r < SILL_Y - pile[min(max(c, 0), C - 1)] and WX0 <= c < WX1 and not FRAME_M[r, c]:
            col[r, c] = (bri, bri, min(255, bri + 12)); glyph[r, c] = gi
    for c in range(WX0, WX1):
        h = pile[c]
        for k in range(int(math.ceil(h))):
            r = SILL_Y - k
            a = min(1.0, h - k)
            col[r, c] = col[r, c] * (1 - a) + np.array((222, 228, 246)) * a

    # 방 안 따뜻한 빛
    warm = ease((T - T_WARM) / 3.0)
    if warm > 0:
        col += (warm_map * 46 * warm)[..., None] * np.array([1.0, 0.66, 0.36])

    # 초
    fl = 0.85 + 0.15 * math.sin(T * 11) * math.sin(T * 7.3)
    col[CY - 3:CY + 1, CX:CX + 2] = (236, 226, 204); glyph[CY - 3:CY + 1, CX:CX + 2] = GI["#"]
    col[CY - 4, CX:CX + 2] = np.array((255, 196, 96)) * fl; glyph[CY - 4, CX] = GI["/"]; glyph[CY - 4, CX + 1] = GI["\\"]
    col[CY - 5, CX] = np.array((255, 226, 150)) * fl; glyph[CY - 5, CX] = GI["^"]
    glow[CY - 5:CY - 3, CX:CX + 2] = np.array((255, 160, 60)) * fl * 2.2
    cw_ = np.clip(1 - np.hypot((xx - CX) / 26, (yy - CY) / 9), 0, 1) ** 2
    col += (cw_ * 34 * fl)[..., None] * np.array([1.0, 0.62, 0.3]) * (~win)[..., None]

    bird_mask = np.zeros((R, C), bool)
    def put_bird(cells, x0, y0, rim, body_k, body_add, dark):
        for r, c, cell in cells:
            y, x = y0 + r, x0 + c
            if not (0 <= x < C):
                continue
            if cell is None:
                col[y, x] = (12, 9, 16); glyph[y, x] = GI[" "]
            elif cell[1] == LINE_COL:
                col[y, x] = rim; glyph[y, x] = GI.get(cell[0], GI[":"])
            else:
                col[y, x] = (np.array(dark) if dark is not None else np.array(cell[1]) * body_k + body_add)
                glyph[y, x] = GI.get(cell[0], GI["#"])
            bird_mask[y, x] = True
    # 뱁뱁이: 윤곽은 푸른 달빛 → 따뜻한 빛이 오면 오른쪽이 주황으로
    rim = np.array((150, 170, 225)) * (1 - 0.45 * warm) + np.array((255, 176, 104)) * 0.45 * warm
    put_bird(BIRD, BX0, BY0, rim, 0.66 + 0.12 * warm, np.array((0, 2, 14)) * (1 - warm) + np.array((14, 6, 0)) * warm, None)
    # 옆에 와서 앉는 작은 그림자(누군지는 보이지 않음)
    if T >= T_COME0:
        p = ease((T - T_COME0) / (T_COME1 - T_COME0))
        fx = int(round(C + 4 - (C + 4 - FX_END) * p))
        hop = int(round(abs(math.sin(p * math.pi * 5)) * 1.5 * (1 - p)))
        put_bird(FRIEND, fx, FY0 - hop, (255, 172, 96), 0, 0, (16, 11, 18))

    np.clip(col, 0, 255, out=col)
    lum = (0.3 * col[..., 0] + 0.59 * col[..., 1] + 0.11 * col[..., 2]) / 255
    idx = np.clip((lum ** 1.35) * (len(RAMP) - 1) * 1.6, 0, len(RAMP) - 1).astype(np.int32)
    idx = np.where(glyph >= 0, glyph, idx)
    gcol = col / np.maximum(lum[..., None], 0.08) * 0.62
    gcol = np.clip(np.where((lum < 0.08)[..., None], col * 3.2, gcol), 0, 255)
    bg = col * np.where(bird_mask[..., None], 0.45, 0.2)
    masks = ATLAS[idx][..., None]
    img = bg[:, :, None, None, :] * (1 - masks) + gcol[:, :, None, None, :] * masks
    img = img.transpose(0, 2, 1, 3, 4).reshape(H, W, 3)

    glow[lit > 0] += np.array((255, 160, 70)) * lit[lit > 0][:, None]
    glow[moon] = (180, 190, 230)
    g = cv2.resize(glow, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST)
    g = cv2.GaussianBlur(g, (0, 0), 6) * 1.6 + cv2.GaussianBlur(g, (0, 0), 18) * 1.2
    img += cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    img *= VIG
    # 첫 문구
    ta = 1 - ease((T - T_TITLE_OUT[0]) / (T_TITLE_OUT[1] - T_TITLE_OUT[0]))
    if ta > 0:
        y0 = 40
        a = TITLE_A[..., 3:4] / 255 * ta
        img[y0:y0 + TITLE_A.shape[0]] = img[y0:y0 + TITLE_A.shape[0]] * (1 - a) + TITLE_A[..., :3] * a
    # 도장(창턱 아래 왼쪽, 은은하게)
    return np.clip(img, 0, 255).astype(np.uint8)

STAMP = Image.new("RGBA", (420, 50), (0, 0, 0, 0))
ImageDraw.Draw(STAMP).text((0, 0), "@baepbaep_official", font=ImageFont.truetype(os.path.join(DL, "fonts", "Gaegu-Bold.ttf"), 32), fill=(150, 146, 160, 200))
STAMP_A = np.asarray(STAMP).astype(np.float32)
def stamp(img):
    y0, x0 = 1530, 54
    a = STAMP_A[..., 3:4] / 255
    reg = img[y0:y0 + 50, x0:x0 + 420].astype(np.float32)
    img[y0:y0 + 50, x0:x0 + 420] = (reg * (1 - a) + STAMP_A[..., :3] * a).astype(np.uint8)
    return img

if STILLS:
    os.makedirs(OUT, exist_ok=True)
    for t in map(float, sys.argv[4:]):
        Image.fromarray(stamp(render(t))).save(os.path.join(OUT, f"x_{t:05.1f}.jpg"), quality=90)
    print("stills ok")
else:
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE)
    for fi in range(N):
        p.stdin.write(stamp(render(fi / FPS)).tobytes())
    p.stdin.close(); p.wait()
    print("saved", OUT, N, "frames")
