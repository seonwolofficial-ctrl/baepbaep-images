"""「christmas.py」 v3 — 바쁘게 입력되는 코드가 그 자리에서 스노볼을 짓는 릴스 (1080x1920, 30fps). 새 그림 0장.

v3(2026-12-15): 맨 앞 0.8초에 완성 장면(훅·반복 재생 이음매), 모두 모인 뒤 마지막에 나무 불 켜기(절정, 음악 마디에 맞춤),
눈·별은 바탕 없이 글자만 얹어 섬세하게, 빛 번짐·지평선 온기·받침대 글자, 끝에 천천히 다가가기.

- 코드는 빠르게(초당 약 40자) 쉬지 않고 쳐진다. 한 줄이 끝나는 순간 그 줄이 그림을 바꾸고,
  반복문은 도는 동안 줄 끝에 진행 숫자(# 57/120)가 올라가며 그림이 하나씩 채워진다.
- 뱁뱁이는 옆모습(공식 옆모습 그림의 색·모양)을 작은 글자 칸으로 옮긴 것. 나는 방향을 보고,
  날갯짓하며 오르고 미끄러지듯 내려오는 뱁새식 물결 비행을 한다. 길은 코드에 적힌 식 그대로.
사용: python3 -I globe2_reel.py <dl폴더> <출력.mp4>
      python3 -I globe2_reel.py <dl폴더> <출력폴더> stills t1 t2 ...
      python3 -I globe2_reel.py <dl폴더> <출력.json> timeline      (소리용 시간표)
"""
import os, sys, math, re, json, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

DL, OUT = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else "video"
W, H, FPS = 1080, 1920, 30
CW, CH = 8, 16
C, R = W // CW, H // CH
rng = np.random.default_rng(12)

def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def eout(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3

# ================= 코드 대본 =================
NWIN = 15
# (줄, 사건 이름, 반복 횟수, 반복에 걸리는 초)
SCRIPT = [
    ("import snowglobe as sg", None, 0, 0),
    ("from math import sin, cos", None, 0, 0),
    ("g = sg.Glass(r=0.42)", "glass", 0, 0),
    ("g.base(color='#7a5028', text='MERRY CHRISTMAS')", "base", 0, 0),
    ("g.fill(top='#0a1030', bottom='#2a2f66')", "sky", 0, 0),
    ("g.hill(y=0.62, wave=0.02)", "ground", 0, 0),
    ("HOUSES = [(0.20, 9, 4), (0.30, 8, 5),", None, 0, 0),
    ("          (0.40, 10, 4), (0.52, 6, 3),", None, 0, 0),
    ("          (0.62, 9, 5), (0.71, 10, 4),", None, 0, 0),
    ("          (0.80, 8, 4)]", None, 0, 0),
    ("for x, w, h in HOUSES:", None, 0, 0),
    ("    g.house(x, w, h, roof='snow')", "houses", 7, 1.3),
    ("for s in range(120):", None, 0, 0),
    ("    g.star(rand(), rand()*0.5, tw=rand())", "stars", 120, 1.6),
    ("moon = g.moon(x=0.76, y=0.17, phase=0.32)", "moon", 0, 0),
    ("snow = g.particles(n=0, speed=1.2)", None, 0, 0),
    ("snow.n = 800", "snow", 0, 0),
    ("snow.wind = lambda t: 0.3*sin(t*0.7)", "wind", 0, 0),
    ("for w in g.windows():", None, 0, 0),
    ("    w.glow('#ffb45a', delay=0.08)", "windows", NWIN, 2.2),
    ("for h in g.houses:", None, 0, 0),
    ("    h.chimney(smoke=True, drift=0.4)", "smoke", 7, 1.2),
    ("g.lamp(x=0.27, y=0.66); g.lamp(x=0.84, y=0.66)", "lamps", 0, 0),
    ("tree = g.tree(x=0.66, h=11)", "tree", 0, 0),
    ("kids = g.spawn('child', n=2, x=0.45)", "kids", 0, 0),
    ("for part in ['base', 'body', 'head', 'hat', 'nose']:", None, 0, 0),
    ("    kids.build('snowman', part)", "build", 5, 3.2),
    ("cat = g.spawn('cat', x=0.56, tail='swish')", "cat", 0, 0),
    ("santa = g.spawn('santa', x=0.77, sack=True)", "santa", 0, 0),
    ("santa.wave(every=1.5)", "wave", 0, 0),
    ("bird = g.spawn('baepbaep', scale=0.3)", "bird", 0, 0),
    ("bird.fly(lambda t: (0.5 + 0.35*sin(t*0.6),", None, 0, 0),
    ("                    0.28 + 0.06*sin(t*2.1)))", "fly", 0, 0),
    ("PALETTE = ['#ff5050', '#ffd25a', '#78dcff', '#ff8cc8']", None, 0, 0),
    ("for k in range(16):", None, 0, 0),
    ("    tree.bulb(k, PALETTE[k % 4])", "bulbs", 16, 1.4),
    ("tree.star('#ffdc78'); tree.lights(on=True)", "treestar", 0, 0),      # 절정: 다 같이 나무 불 켜기
    ("for i in range(3):", None, 0, 0),
    ("    g.shake(power=0.3 + 0.25*i)", "shake", 3, 1.2),
    ("while not christmas:", None, 0, 0),
    ("    g.render(); wait(1/30)", "wait", 0, 0),
]
PRE = 0                      # 미리 쳐져 있는 줄 없음: 빈 화면(어둠)에서 시작
CPS = 50.0                   # 초당 글자 수
PAUSE = 0.12
T_PREV, LEAD = 0.0, 0.0      # 미리보기 없음(사용자: 예고하지 말고 어둠에서 시작). 영상 시각 = 대본 시각
BAR0, BAR = 0.35, 3 * 60 / 84   # 음악 마디(영상 시각): 나무 불 켜는 순간을 마디 첫 박에 맞춘다
ZMAX = 0.07                  # 마지막에 천천히 다가가는 정도
LINES = []                   # (글, 시작, 끝, 사건, 반복, 반복초)
t = 0.2
for i, (txt, ev, n, d) in enumerate(SCRIPT):
    if i < PRE:
        LINES.append((txt, -1.0, 0.0, ev, n, d)); continue
    indent = len(txt) - len(txt.lstrip())
    typed = len(txt) - indent
    a = t; b = a + typed / CPS
    if ev == "treestar":                                   # 숨 고르기(잠깐 멈춤) 뒤, 마디 첫 박에 실행
        kbar = math.ceil((t + 0.45 + typed / CPS + LEAD - BAR0) / BAR)
        b = BAR0 + kbar * BAR - LEAD; a = b - typed / CPS
    LINES.append((txt, a, b, ev, n, d))
    t = b + PAUSE + (0.25 if ev in ("glass", "houses", "stars", "windows", "bulbs", "fly", "shake") else 0) + (0.9 if ev == "treestar" else 0)
EV = {ev: (b if b > 0 else 0.0) for (txt, a, b, ev, n, d) in LINES if ev}
LOOP = {ev: (n, d) for (txt, a, b, ev, n, d) in LINES if ev and n}
END_TYPING = LINES[-1][2]
DUR = math.ceil((END_TYPING + LEAD + 4.8) * 2) / 2
TF = DUR - LEAD              # 마지막 프레임의 대본 시각(맨 앞 미리보기가 여기서 이어져 반복 재생이 매끄럽다)

if MODE == "timeline":
    clicks = []
    for txt, a, b, ev, n, d in LINES:
        if a < 0:
            continue
        indent = len(txt) - len(txt.lstrip())
        k = len(txt) - indent
        clicks += [LEAD + a + (b - a) * j / k for j in range(k) if txt[indent + j] != " "]
    json.dump({"clicks": clicks, "events": {k: v + LEAD for k, v in EV.items()}, "loops": LOOP, "dur": DUR, "lead": LEAD}, open(OUT, "w"))
    print("video-time events", {k: round(v + LEAD, 2) for k, v in EV.items()}, "end typing", round(END_TYPING + LEAD, 2), "dur", DUR); sys.exit()

def loop_progress(ev, t):
    n, d = LOOP[ev]
    return min(n, max(0, int((t - EV[ev]) / d * n + 0.999))) if t >= EV[ev] else 0

# ================= 글자 모양 =================
FONT = ImageFont.truetype(os.path.join(DL, "fonts", "NanumGothicCoding-Bold.ttf"), 16)
RAMP = " .,:;-~=+*#%@"
GLYPHS = RAMP + "".join(ch for ch in ".+*|_/\\^oW&!()<>v'n[]ACEHIMRSTY" if ch not in RAMP) + "●"
GI = {ch: i for i, ch in enumerate(GLYPHS)}
ATLAS = np.zeros((len(GLYPHS), CH, CW), np.float32)
for i, ch in enumerate(GLYPHS):
    im = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(im).text((0, 0), ch, font=FONT, fill=255)
    ATLAS[i] = np.asarray(im, np.float32) / 255

# ================= 장면 기하 =================
yy, xx = np.mgrid[0:R, 0:C]
GCX, GCY, GR = 67.5, 40.0, 372.0
PX = (xx + 0.5 - GCX) * CW; PY = (yy + 0.5 - GCY) * CH
DIST = np.hypot(PX, PY)
ANG = (np.degrees(np.arctan2(PY, PX)) + 360) % 360
INSIDE = DIST < GR - 10
RING = np.abs(DIST - GR) < 9
GROUND_Y = GCY + 9 + 1.5 * np.cos((xx - GCX) / 18.0)
GROUND = INSIDE & (yy >= GROUND_Y)
PED_TOP = int(GCY + GR / CH) - 1
PED = np.zeros((R, C), bool)
for r in range(PED_TOP, PED_TOP + 9):
    half = 40 - (r - PED_TOP) * 0.6 if r < PED_TOP + 6 else 45
    PED[r, int(GCX - half):int(GCX + half)] = True
PED &= ~INSIDE

BG = np.zeros((R, C, 3), np.float32)
BG[:] = (10, 10, 24)
BG += (np.clip(1 - DIST / 900, 0, 1) ** 2 * 22)[..., None] * np.array([0.6, 0.65, 1.0])
BOKEH = [(rng.uniform(0, W), rng.uniform(0, 1150), rng.uniform(14, 36), [(255, 170, 80), (255, 120, 90), (255, 210, 140), (140, 200, 255)][rng.integers(0, 4)], rng.uniform(0, 6.28)) for _ in range(22)]

HFRAC = [(0.20, 9, 4), (0.30, 8, 5), (0.40, 10, 4), (0.52, 6, 3), (0.62, 9, 5), (0.71, 10, 4), (0.80, 8, 4)]
X_L, X_R = GCX - GR / CW, GCX + GR / CW
HOUSES = [(int(round(X_L + f * (X_R - X_L))), w, h, 3 if h < 5 else 4) for f, w, h in HFRAC]
def house_base(cx):
    return int(GROUND_Y[0, int(cx)]) + 1
WINDOWS = []
for k, (cx, w, wh, rh) in enumerate(HOUSES):
    by = house_base(cx)
    for wx in range(cx - w // 2 + 2, cx + w // 2 - 1, 3):
        WINDOWS.append((by - wh // 2 - 1, wx, k))
assert len(WINDOWS) >= NWIN, len(WINDOWS)
WINDOWS = WINDOWS[:NWIN]
TREE_X = int(round(X_L + 0.66 * (X_R - X_L))) + 1
TREE_BASE = house_base(TREE_X) + 6
srng = np.random.default_rng(5)
STARS = []
while len(STARS) < 120:
    x = srng.integers(int(GCX - 44), int(GCX + 44)); y = srng.integers(int(GCY - 22), int(GCY + 5))
    if INSIDE[y, x]:
        STARS.append((y, x, 140 + srng.integers(0, 110), srng.uniform(0, 6.28)))
brng = np.random.default_rng(7)
BULBS = [(brng.integers(0, 10), brng.uniform(-1, 1)) for _ in range(16)]
PAL = [(255, 80, 80), (255, 210, 90), (120, 220, 255), (255, 140, 200)]

# ================= 뱁뱁이 옆모습(작게, 공식 옆모습의 색·모양) =================
PINK, PINK_D, CREAM, BEAK, LINE = (236, 161, 156), (196, 116, 112), (254, 249, 216), (100, 52, 24), (40, 26, 30)
# 왼쪽을 보는 모습. P 몸, C 배, B 부리, E 눈, T 꼬리, H 머리털, w 날개(몸 옆)
BODY = [
    "     H/       ",
    "   PPPPPP     ",
    " BPEPPPPPP    ",
    "  CCPwwPPPTTT ",
    "   CCPPPP  TT ",
]
WING_UP = [(0, 6, "/"), (0, 7, "\\"), (1, 5, "/"), (1, 8, "\\")]
WING_DN = [(4, 5, "\\"), (4, 8, "/"), (5, 6, "\\"), (5, 7, "/")]
def bird_cells(face_right, wing):
    cells = []
    for r, row in enumerate(BODY):
        for c, ch in enumerate(row):
            if ch == " ":
                continue
            if ch == "w" and wing != "mid":
                ch = "P"
            m = {"P": ("#", PINK), "C": ("@", CREAM), "B": ("<", BEAK), "E": ("●", LINE), "T": ("=", PINK),
                 "H": ("'", LINE), "/": ("/", LINE), "w": ("v", PINK_D)}[ch]
            cells.append((r, c, m[0], m[1]))
    if wing == "up":
        cells += [(r, c, g, PINK_D) for r, c, g in WING_UP]
    elif wing == "down":
        cells += [(r, c, g, PINK_D) for r, c, g in WING_DN]
    if face_right:
        flip = {"<": ">", "/": "\\", "\\": "/"}
        wmax = max(len(x) for x in BODY) - 1
        cells = [(r, wmax - c, flip.get(g, g), col) for r, c, g, col in cells]
    return cells
BIRD_W, BIRD_H = len(BODY[0]), 6

def bird_state(t):
    """코드에 적힌 길 그대로: x = 0.5+0.35·sin(0.6t), y = 0.28+0.06·sin(2.1t) (유리구 안 비율, 위가 0)."""
    tt = t - EV["fly"]
    if tt < 0:                                            # 날기 전: 광장에서 폴짝 대기
        return 0.5, 0.60 - 0.01 * abs(math.sin(t * 6)), False, "mid"
    lift = eout(tt / 1.4)
    slow = 1 - 0.4 * ease((t - EV["wait"]) / 3)
    u = tt * slow
    x = 0.5 + 0.35 * math.sin(u * 0.6)
    y = 0.28 + 0.06 * math.sin(u * 2.1)
    sh = t - EV["shake"]
    if 0 < sh < 2.6:
        w_ = math.sin(min(sh / 2.6, 1) * math.pi)
        a = sh * 2.6
        x = x * (1 - w_) + (0.5 + 0.38 * math.cos(a)) * w_
        y = y * (1 - w_) + (0.40 + 0.22 * math.sin(a)) * w_
    y = 0.60 + (y - 0.60) * lift
    dx = math.cos(u * 0.6)
    if 0 < sh < 2.6:
        dx = -math.sin(sh * 2.6)
    vy = math.cos(u * 2.1)                               # 올라가는 중(vy<0 = 화면 위로)
    rising = vy > -0.2 or tt < 1.4
    if rising:                                           # 날갯짓(초당 9번)
        ph = (tt * 9) % 1
        wing = "up" if ph < 0.33 else ("mid" if ph < 0.5 or ph > 0.83 else "down")
    else:                                                # 미끄러지듯 내려옴: 날개 접음
        wing = "mid"
    return x, y, dx > 0, wing

# ================= 광장의 작은 인물들(글자 칸, 코드로 그림) =================
WHITE, SKIN, RED, BLUE, GREEN_C, DARK, BROWN, ORANGE, GOLD = (236, 240, 252), (244, 204, 170), (220, 56, 56), (80, 140, 230), (70, 170, 90), (30, 24, 30), (130, 86, 50), (230, 150, 70), (255, 210, 90)
def sprite(rows, legend):
    out = []
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch != " ":
                g_, col_ = legend[ch]
                out.append((r, c, g_, col_))
    return out, len(rows), max(len(x) for x in rows)
SM_LG = {"[": ("[", DARK), "#": ("#", DARK), "]": ("]", DARK), "=": ("=", DARK), "(": ("(", WHITE), ")": (")", WHITE),
         "o": ("o", DARK), ">": (">", ORANGE), "*": ("*", DARK), "_": ("_", WHITE), "@": ("@", (214, 220, 240))}
SM_ROWS = ["   [###]   ",
           "  =======  ",
           "  (@o@o@)  ",
           "  (@@>@@)  ",
           " (@@@*@@@) ",
           " (@@@*@@@) ",
           "(@@@@*@@@@)",
           "(@@@@@@@@@)",
           " (@@@@@@@) "]
SM_PARTS = {"base": [6, 7, 8], "body": [4, 5], "head": [2, 3], "hat": [0, 1], "nose": []}
def snowman(nparts):
    order = ["base", "body", "head", "hat", "nose"][:nparts]
    rows_on = sum((SM_PARTS[p_] for p_ in order), [])
    rows = [SM_ROWS[r] if r in rows_on else " " * 11 for r in range(9)]
    if "head" in order and "nose" not in order:
        rows[3] = "  (@@@@@)  "
    return sprite(rows, SM_LG)
def kid(coat, pose):
    # pose: 0 차렷, 1 오른쪽으로 밀기, 2 왼쪽으로 밀기, 3 손 흔들기
    arms = {0: "/###\\", 1: " ###=", 2: "=### ", 3: "/###/"}[pose]
    rows = ["  *  ", " /n\\ ", " (o) ", arms, " ### ", " | | "]
    lg = {"*": ("*", WHITE), "n": ("^", coat), "/": ("/", coat), "\\": ("\\", coat), "(": ("(", SKIN), ")": (")", SKIN),
          "o": ("o", SKIN), "#": ("#", coat), "=": ("=", SKIN), "|": ("|", DARK)}
    sp_, h_, w_ = sprite(rows, lg)
    sp_ = [(r, c, g, (SKIN if r == 3 and g == "=" else col_)) for r, c, g, col_ in sp_]
    return sp_, h_, w_
CAT_LG = {"/": ("/", ORANGE), "\\": ("\\", ORANGE), "_": ("_", ORANGE), "(": ("(", ORANGE), ")": (")", ORANGE), "o": ("o", DARK),
          ".": (".", (255, 190, 150)), "~": ("~", ORANGE), "w": ("=", (255, 210, 170))}
CAT = [sprite([" /\\_/\\ ", "( o.o )", " w   w ", " (___)~"], CAT_LG),
       sprite([" /\\_/\\ ", "( o.o )", " w   w ", " (___))"], CAT_LG)]
def santa(wave):
    rows = ["      *  ",
            "   /^^\\  ",
            "  =====  ",
            "  (o o)" + (" /" if wave else "  "),
            " (@@@@@) ",
            "[#######]",
            "[###=###]",
            "  ## ##  ",
            "  dd dd  "]
    lg = {"*": ("*", WHITE), "/": ("/", RED), "^": ("^", RED), "\\": ("\\", RED), "=": ("=", WHITE), "(": ("(", SKIN), ")": (")", SKIN),
          "o": ("o", DARK), "@": ("@", WHITE), "[": ("[", RED), "]": ("]", RED), "#": ("#", RED), "d": ("#", DARK)}
    sp_, h_, w_ = sprite(rows, lg)
    sp_ = [(r, c, g, (DARK if (r == 6 and g == "=") else (WHITE if (r == 4 and g in "()") else (SKIN if (r == 3 and c == 8) else col_)))) for r, c, g, col_ in sp_]
    return sp_, h_, 9
SACK = sprite(["  @@ ", " @@@@", "@@@@@", "@@@@@"], {"@": ("@", BROWN)})
def scale_sprite(spr, k):
    cells, h_, w_ = spr
    grid = {(r, c): (g, cc) for r, c, g, cc in cells}
    H2, W2 = int(round(h_ * k)), int(round(w_ * k))
    out = []
    for r in range(H2):
        for c in range(W2):
            v = grid.get((int(r / k), int(c / k)))
            if v:
                out.append((r, c, v[0], v[1]))
    return out, H2, W2
def put_sprite(col, glyph, ov, spr, cx, base, pop=1.0, seed=0):
    cells, h_, w_ = spr
    x0 = int(round(cx - w_ / 2)); y0 = base - h_ + 1
    for r, c, g, cc in cells:
        y, x = y0 + r, x0 + c
        if 0 <= y < R and 0 <= x < C and (pop > 0.99 or ((r * 7 + c * 3 + seed) % 10) < pop * 10):
            col[y, x] = cc; glyph[y, x] = GI.get(g, GI["#"]); ov[y, x] = -1
def fx_col(f):
    return X_L + f * (X_R - X_L)

# ================= 눈송이 =================
NFLAKE = 800
FL = np.zeros((NFLAKE, 4), np.float32)
FL[:, 0] = rng.uniform(-GR, GR, NFLAKE); FL[:, 1] = rng.uniform(-GR, GR, NFLAKE)
FL[:, 2] = rng.uniform(18, 46, NFLAKE); FL[:, 3] = rng.uniform(0, 1, NFLAKE)
FLPH = rng.uniform(0, 6.28, NFLAKE)

# ================= 코드 창 =================
CODE_X0, CODE_Y0, CODE_X1 = 40, 1180, 1040
FC = ImageFont.truetype(os.path.join(DL, "fonts", "NanumGothicCoding-Bold.ttf"), 25)
FCN = ImageFont.truetype(os.path.join(DL, "fonts", "NanumGothicCoding-Regular.ttf"), 22)
LH, SHOW = 34, 9
CODE_Y1 = CODE_Y0 + 46 + SHOW * LH + 8
KW = {"import", "from", "as", "for", "in", "while", "not", "lambda"}
TOK = re.compile(r"('[^']*'?)|(\d+\.?\d*)|([A-Za-z_]\w*)|(\s+)|(.)")
CK, CS, CN, CF, CI, CO = (255, 123, 172), (190, 230, 130), (255, 196, 110), (130, 200, 255), (230, 233, 242), (150, 156, 178)
def highlight(txt):
    out = []
    for m in TOK.finditer(txt):
        s_, n_, w_, sp, o_ = m.groups()
        if s_:
            out.append((s_, CS))
        elif n_:
            out.append((n_, CN))
        elif w_:
            nxt = txt[m.end():m.end() + 1]
            out.append((w_, CK if w_ in KW else (CF if nxt == "(" else CI)))
        else:
            out.append((sp or o_, CO))
    return out

vy, vx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.6 * np.clip(np.hypot((vx - W / 2) / (W * 0.7), (vy - H * 0.33) / (H * 0.6)), 0, 1) ** 2.4).astype(np.float32)[..., None]
del vy, vx
STAMP_F = ImageFont.truetype(os.path.join(DL, "fonts", "Gaegu-Bold.ttf"), 28)

RIMMAP = (np.clip(1 - (GR - 10 - DIST) / 70, 0, 1) ** 2 * INSIDE).astype(np.float32)
SKY_TOP = GCY - GR / CH
SKYF = np.clip((yy - SKY_TOP) / np.maximum(GROUND_Y - SKY_TOP, 1), 0, 1)
SKYC = np.array((10, 16, 48)) + (SKYF ** 1.4)[..., None] * (np.array((42, 47, 102)) - np.array((10, 16, 48)))
HAZE = (np.exp(-np.clip(GROUND_Y - yy, 0, 99) / 6.0) * (INSIDE & ~GROUND)).astype(np.float32)
STAR_RC = (TREE_BASE - 13, TREE_X)
_qy, _qx = np.mgrid[0:H // 4, 0:W // 4]
BLOOM = np.exp(-(((_qx * 4 - (TREE_X + 0.5) * CW) ** 2 + (_qy * 4 - (STAR_RC[0] + 0.5) * CH) ** 2) / (2 * 200.0 ** 2))).astype(np.float32)[..., None]
del _qy, _qx
BASE_TEXT = "M E R R Y   C H R I S T M A S"

def render(t):
    col = BG.copy()
    glyph = np.full((R, C), -1, np.int32)
    glow = np.zeros((R, C, 3), np.float32)
    ov = np.full((R, C, 3), -1.0, np.float32)      # 바탕은 그대로 두고 글자만 얹는 칸(눈·별·반짝이): 네모 얼룩 없이 섬세하게
    flash = 0.0
    for k, e in EV.items():
        if k and 0 <= t - e < 0.3:
            flash = max(flash, 0.6 * (1 - (t - e) / 0.3))
    lit = t - EV["treestar"]                         # 나무 불이 켜진 뒤 흐른 시간
    on = eout(lit / 0.5) if lit >= 0 else 0.0
    pulse = math.exp(-lit / 1.5) if lit >= 0 else 0.0
    cheer = 0 <= lit < 4.5
    litf = loop_progress("windows", t) / NWIN if t >= EV["windows"] else 0.0
    for bx, by, rad, c3, ph in BOKEH:
        cx_, cy_ = int(bx / CW), int(by / CH)
        if 0 <= cx_ < C and 0 <= cy_ < R and not INSIDE[cy_, cx_]:
            glow[cy_, cx_] += np.array(c3) * (0.45 + 0.25 * math.sin(t * 0.7 + ph)) * rad / 30 * (1 + 0.6 * on) * ease((t - EV["glass"]) / 2.5)

    # 유리구
    gp = eout((t - EV["glass"]) / 1.0)
    ring = RING & (((ANG - 270) % 360) < gp * 360)
    col[ring] = (150, 170, 220); glyph[ring] = GI[":"]
    hl = ring & (ANG > 190) & (ANG < 250)
    col[hl] = (232, 240, 255); glyph[hl] = GI["#"]
    hl2 = ring & (ANG > 15) & (ANG < 40)
    col[hl2] = (190, 205, 245); glyph[hl2] = GI["+"]
    ia = ease((t - EV["glass"] - 0.5) / 0.8)
    col[INSIDE] = col[INSIDE] * (1 - ia) + np.array((16, 20, 40)) * ia
    # 받침대 + 새긴 글자
    pa = ease((t - EV["base"]) / 0.5)
    if pa > 0:
        col[PED] = col[PED] * (1 - pa) + np.array((122, 80, 42)) * pa
        for rr, cc in ((PED_TOP, (220, 170, 90)), (PED_TOP + 4, (236, 192, 104))):
            m = PED & (yy == rr); col[m] = col[m] * (1 - pa) + np.array(cc) * pa
        nshow = int(len(BASE_TEXT) * ease((t - EV["base"]) / 0.9))
        x0 = int(GCX - len(BASE_TEXT) / 2)
        for i, ch in enumerate(BASE_TEXT[:nshow]):
            if ch != " ":
                ov[PED_TOP + 2, x0 + i] = (255, 222, 150); glyph[PED_TOP + 2, x0 + i] = GI[ch]
    # 밤하늘 (지평선 쪽이 밝고, 창문 불이 켜질수록 마을 위로 따뜻한 기운)
    sp = ease((t - EV["sky"]) / 0.7)
    if sp > 0:
        m = INSIDE & ~GROUND
        col[m] = col[m] * (1 - sp) + SKYC[m] * sp
        if litf > 0:
            col += (HAZE * litf * (1 + 0.5 * on))[..., None] * np.array((44, 22, 8))
    # 달(초승달)
    if t >= EV["moon"]:
        ma = eout((t - EV["moon"]) / 0.6)
        mcx = X_L + 0.76 * (X_R - X_L); mcy = (GCY - GR / CH) + 0.17 * (2 * GR / CH)
        dm = np.hypot((xx - mcx) * CW, (yy - mcy) * CH)
        col += (np.clip(1 - dm / 190, 0, 1) ** 2 * 54 * ma)[..., None] * np.array([0.8, 0.85, 1.0]) * INSIDE[..., None]
        disc = (dm < 34) & ~(np.hypot((xx - mcx - 2.4) * CW, (yy - mcy + 0.6) * CH) < 30) & INSIDE
        col[disc] = np.array((244, 240, 222)) * ma
        glow[disc] += np.array((150, 160, 200)) * ma * 0.7
    # 별(반복문)
    if t >= EV["stars"]:
        ns = loop_progress("stars", t)
        for k in range(ns):
            y, x, v, ph = STARS[k]
            v = v * (0.7 + 0.3 * math.sin(t * 1.4 + ph))
            ov[y, x] = (v, v, min(255, v + 24)); glyph[y, x] = GI["." if v < 190 else "+"]
    # 땅
    ga = ease((t - EV["ground"]) / 0.5)
    if ga > 0:
        gcol = np.array((112, 122, 168)) + (yy - GROUND_Y)[..., None] * np.array((3, 3, 3))
        col[GROUND] = col[GROUND] * (1 - ga) + gcol[GROUND] * ga
    # 유리 안쪽 가장자리에 도는 은은한 빛
    col += (RIMMAP * 20 * ia)[..., None] * np.array([0.6, 0.78, 1.0])
    # 집(반복문: 한 채씩 솟음)
    if t >= EV["houses"]:
        n_, d_ = LOOP["houses"]
        for k, (cx, w, wh, rh) in enumerate(HOUSES):
            h = eout((t - EV["houses"] - k * d_ / n_) / 0.35)
            if h <= 0:
                continue
            by = house_base(cx)
            x0, x1 = cx - w // 2, cx + w // 2
            topw = by - int(round(wh * h))
            col[topw:by + 1, x0:x1 + 1] = (50, 44, 72)
            for j in range(rh + 1):
                y = topw - 1 - j; xa, xb = x0 - 1 + j * 2, x1 + 1 - j * 2
                if xa > xb:
                    break
                col[y, xa:xb + 1] = (210, 218, 240) if j < rh else (236, 240, 252)
    # 창문(반복문)
    if t >= EV["windows"]:
        nw = loop_progress("windows", t)
        n_, d_ = LOOP["windows"]
        for k in range(nw):
            wy, wx, hk = WINDOWS[k]
            a = ease((t - EV["windows"] - k * d_ / n_) / 0.25)
            col[wy, wx] = np.array((48, 44, 70)) * (1 - a) + np.array((255, 186, 96)) * a; glyph[wy, wx] = GI["#"]
            glow[wy, wx] += np.array((255, 160, 70)) * a * (1.5 + 0.9 * pulse)
            if a > 0.5 and GROUND[wy + 3, wx]:                     # 창에서 눈밭으로 떨어지는 불빛
                glow[wy + 3, wx] += np.array((255, 150, 60)) * 0.35
    # 굴뚝 연기(반복문)
    if t >= EV["smoke"]:
        ns = loop_progress("smoke", t)
        for k in range(ns):
            cx, w, wh, rh = HOUSES[k]
            by = house_base(cx); topy = by - wh - rh - 1; chx = cx + w // 2 - 2
            col[topy:topy + 2, chx] = (50, 44, 72)
            for j in range(5):
                ph = (t * 0.5 + j * 0.2 + k * 0.13) % 1.0
                y = int(topy - 1 - ph * 7); x = int(round(chx + ph * 3 + math.sin(t * 1.3 + j) * 0.7))
                if INSIDE[y, x]:
                    v = 150 * (1 - ph)
                    ov[y, x] = (v, v, v + 14); glyph[y, x] = GI["~"]
    # 가로등
    if t >= EV["lamps"]:
        la = eout((t - EV["lamps"]) / 0.4)
        for fx_ in (0.27, 0.84):
            lx = int(round(X_L + fx_ * (X_R - X_L))); ly = house_base(lx) + 1
            col[ly - 4:ly + 1, lx] = (60, 56, 70); glyph[ly - 4:ly + 1, lx] = GI["|"]
            col[ly - 5, lx] = np.array((255, 214, 140)) * la; glyph[ly - 5, lx] = GI["o"]
            glow[ly - 5, lx] += np.array((255, 190, 110)) * la * 2.0
            glow[ly + 1, lx] += np.array((255, 170, 90)) * la * 0.8
    # 나무: 전구는 먼저 달아만 두고(희미), 마지막에 별과 함께 한꺼번에 켠다
    if t >= EV["tree"]:
        TH = int(round(11 * eout((t - EV["tree"]) / 0.7)))
        tcol = np.array((28, 80, 52)) * (1 - on) + np.array((40, 122, 70)) * on
        for j in range(TH):
            y = TREE_BASE - 2 - j; half = (TH - j) * 0.45 + 0.5
            x0, x1 = int(round(TREE_X - half)), int(round(TREE_X + half))
            col[y, x0:x1 + 1] = tcol; glyph[y, x0:x1 + 1] = GI["^"] if j % 2 else GI["*"]
        col[TREE_BASE - 1:TREE_BASE + 1, TREE_X] = (90, 60, 40); glyph[TREE_BASE - 1:TREE_BASE + 1, TREE_X] = GI["|"]
        if t >= EV["bulbs"]:
            nb = loop_progress("bulbs", t)
            for b in range(nb):
                j, side = BULBS[b]
                if j >= TH:
                    continue
                y = TREE_BASE - 2 - j; x = int(round(TREE_X + side * ((TH - j) * 0.45)))
                tw = 0.34 * (1 - on) + (0.62 + 0.38 * math.sin(t * 3 + b * 1.9)) * on
                col[y, x] = np.array(PAL[b % 4]) * tw; glyph[y, x] = GI["o"]
                glow[y, x] += np.array(PAL[b % 4]) * tw * (0.15 + 1.0 * on)
        if lit >= 0:
            sy, sx = STAR_RC
            col[sy, sx] = np.array((255, 228, 130)) * on; glyph[sy, sx] = GI["*"]
            glow[sy, sx] += np.array((255, 200, 90)) * on * (2.0 + 2.4 * pulse)
            ray = 0.45 + 0.55 * pulse + 0.15 * math.sin(t * 4)
            for dy, dx, g_ in ((0, -1, "-"), (0, 1, "-"), (-1, 0, "|")):
                ov[sy + dy, sx + dx] = np.array((255, 220, 130)) * min(1.0, ray) * on; glyph[sy + dy, sx + dx] = GI[g_]
            glow[TREE_BASE - 5, TREE_X] += np.array((255, 190, 110)) * on * 1.2      # 나무가 주위 눈밭을 물들임
            glow[TREE_BASE + 1, TREE_X] += np.array((255, 170, 90)) * on * 1.0
    # 눈: 먼 눈은 작고 흐리게, 가까운 눈은 크고 밝게
    if t >= EV["snow"]:
        n = int(NFLAKE * eout((t - EV["snow"]) / 1.2))
        wind = ease((t - EV["wind"]) / 1.0) * 0.3 * math.sin(t * 0.7) * 90
        sh = t - EV["shake"]
        swirl = math.exp(-max(sh, 0) / 1.6) * (sh > 0)
        slow = 1 - 0.6 * ease((t - EV["wait"]) / 3)
        for i in range(n):
            x0, y0, spd, dep = FL[i]
            y = y0 + spd * (0.45 + 0.75 * dep) * slow * (t - EV["snow"])
            x = x0 + math.sin(t * 0.9 + FLPH[i]) * 10 + wind * (0.5 + dep)
            if swirl > 0.01:
                a = FLPH[i] + sh * (2.2 + dep)
                rr = 120 + 200 * ((i * 37) % 100) / 100
                x = x * (1 - swirl) + math.cos(a) * rr * swirl
                y = (y - 260 * swirl) * (1 - swirl) + math.sin(a) * rr * 0.8 * swirl
            y = -GR + ((y + GR) % (2 * GR))
            c_ = int(GCX + x / CW); r_ = int(GCY + y / CH)
            if 0 <= r_ < R and 0 <= c_ < C and INSIDE[r_, c_] and not (GROUND[r_, c_] and swirl < 0.2):
                v = 70 + 185 * dep ** 1.7
                ov[r_, c_] = (v, v, min(255, v + 12)); glyph[r_, c_] = GI["*" if dep > 0.9 else ("+" if dep > 0.62 else ".")]
    # 광장 앞쪽: 아이들이 눈사람을 만듦, 고양이, 산타 (나무 밑동 앞줄). 불이 켜지면 다 같이 환호
    FG = TREE_BASE + 1
    if t >= EV["kids"]:
        building = EV["build"] <= t < EV["build"] + LOOP["build"][1] + 0.2
        nparts = loop_progress("build", t) if t >= EV["build"] else 0
        if nparts:
            put_sprite(col, glyph, ov, snowman(nparts), fx_col(0.405), FG, 1.0, 1)
        for k, (f_, coat) in enumerate(((0.30, RED), (0.51, BLUE))):
            pk = eout((t - EV["kids"] - k * 0.2) / 0.4)
            if pk <= 0:
                continue
            if building:
                pose = (1 if k == 0 else 2) if int(t * 4) % 2 == 0 else 0
            elif cheer:
                pose = 3 if int(t * 5 + k) % 2 == 0 else 0
            elif nparts >= 5:
                pose = 3 if int(t * 1.5 + k * 2) % 4 == 0 else 0
            else:
                pose = 0
            hop = 1 if (cheer and math.sin(t * 9 + k * 2) > 0.2) else 0
            put_sprite(col, glyph, ov, kid(coat, pose), fx_col(f_), FG - hop, pk, 3 + k)
    if t >= EV["cat"]:
        put_sprite(col, glyph, ov, CAT[int(t * 1.6) % 2], fx_col(0.585), FG, eout((t - EV["cat"]) / 0.4), 5)
    if t >= EV["santa"]:
        ps = eout((t - EV["santa"]) / 0.5)
        waving = t >= EV["wave"] and (cheer or ((t - EV["wave"]) % 1.5) < 0.7) and int((t - EV["wave"]) * 6) % 2 == 0
        put_sprite(col, glyph, ov, santa(waving), fx_col(0.765), FG, ps, 7)
        put_sprite(col, glyph, ov, SACK, fx_col(0.765) + 7, FG, ps, 8)
    # 뱁뱁이
    if t >= EV["bird"]:
        fx, fy, right, wing = bird_state(t)
        pop = eout((t - EV["bird"]) / 0.3)
        cx_ = X_L + fx * (X_R - X_L); cy_ = (GCY - GR / CH) + fy * (2 * GR / CH)
        x0 = int(round(cx_ - BIRD_W / 2)); y0 = int(round(cy_ - BIRD_H / 2))
        if t >= EV["fly"]:                                   # 지나간 자리 반짝이
            for k in range(1, 10):
                ax, ay, _, _ = bird_state(t - k * 0.08)
                c2 = int(round(X_L + ax * (X_R - X_L))); r2 = int(round((GCY - GR / CH) + ay * (2 * GR / CH))) + 1
                if 0 <= r2 < R and 0 <= c2 < C and INSIDE[r2, c2] and (glyph[r2, c2] < 0 or ov[r2, c2, 0] >= 0):
                    a = (1 - k / 10) * (0.6 + 0.4 * math.sin(t * 9 + k))
                    ov[r2, c2] = np.array((255, 214, 120)) * a; glyph[r2, c2] = GI["." if k > 4 else "+"]
                    glow[r2, c2] += np.array((255, 190, 90)) * a * 0.5
        for r, c, g, cc in bird_cells(right, wing):
            y, x = y0 + r, x0 + c
            if 0 <= y < R and 0 <= x < C and (pop > 0.99 or (r + c) % 3 < pop * 3):
                col[y, x] = cc; glyph[y, x] = GI.get(g, GI["#"]); ov[y, x] = -1
        glow[min(R - 1, max(0, int(cy_))), min(C - 1, max(0, int(cx_)))] += np.array((255, 190, 150)) * 0.9 * pop
    # 유리 반사(맨 위에 얹음)
    if ia > 0.5:
        refl = INSIDE & (np.abs(DIST - GR * 0.8) < 8) & (ANG > 205) & (ANG < 235)
        ov[refl] = (170, 186, 230); glyph[refl] = GI["/"]
    # 흔들기
    if 0 <= t - EV["shake"] < 1.6:
        off = int(round(math.sin((t - EV["shake"]) * 26) * 3 * (1 - (t - EV["shake"]) / 1.6)))
        if off:
            band = slice(int(GCY - GR / CH) - 1, PED_TOP + 10)
            for arr in (col, glyph, glow, ov):
                arr[band] = np.roll(arr[band], off, axis=1)

    # 글자로
    np.clip(col, 0, 255, out=col)
    lum = (0.3 * col[..., 0] + 0.59 * col[..., 1] + 0.11 * col[..., 2]) / 255
    idx = np.clip((lum ** 1.3) * (len(RAMP) - 1) * 1.55, 0, len(RAMP) - 1).astype(np.int32)
    idx = np.where(glyph >= 0, glyph, idx)
    gcol = np.clip(np.where((lum < 0.08)[..., None], col * 3.0, col / np.maximum(lum[..., None], 0.08) * 0.66), 0, 255)
    gcol = np.where(ov[..., :1] >= 0, ov, gcol)
    gcol = np.where((glyph == GI["●"])[..., None] | (glyph == GI["'"])[..., None], np.array((30, 20, 24)), gcol)
    bgc = col * 0.24
    masks = ATLAS[idx][..., None]
    img = bgc[:, :, None, None, :] * (1 - masks) + gcol[:, :, None, None, :] * masks
    img = img.transpose(0, 2, 1, 3, 4).reshape(H, W, 3)
    g = cv2.resize(glow, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST)
    g = cv2.GaussianBlur(g, (0, 0), 5) * 1.9 + cv2.GaussianBlur(g, (0, 0), 16) * 2.0
    if on > 0:                                               # 나무 불이 켜지는 순간 번지는 따뜻한 빛
        g += BLOOM * np.array((255, 186, 104), np.float32) * (0.09 * on + 0.30 * pulse)
    img += cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    if flash > 0:
        img[:1170] += 18 * flash
    img *= 1.1
    img *= VIG
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

    # 코드 창
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((CODE_X0, CODE_Y0, CODE_X1, CODE_Y1), 18, fill=(22, 24, 34), outline=(52, 56, 72), width=2)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((CODE_X0 + 18 + i * 28, CODE_Y0 + 15, CODE_X0 + 34 + i * 28, CODE_Y0 + 31), fill=c)
    d.text((CODE_X0 + 120, CODE_Y0 + 10), "christmas.py", font=FCN, fill=(170, 176, 196))
    run = "● running" if t < EV["wait"] else "● waiting for christmas"
    d.text((CODE_X1 - 20 - d.textlength(run, font=FCN), CODE_Y0 + 10), run, font=FCN, fill=(120, 230, 140) if int(t * 2) % 2 or t < EV["wait"] else (90, 170, 110))
    started = [i for i, L in enumerate(LINES) if L[1] < 0 or t >= L[1]]
    cur = started[-1] if started else -1
    if cur < 0 and int(t * 3) % 2 == 0:
        d.rectangle((CODE_X0 + 60, CODE_Y0 + 49, CODE_X0 + 72, CODE_Y0 + 77), fill=(230, 233, 242))
    first = max(0, cur - SHOW + 1)
    for slot, i in enumerate(range(first, cur + 1)):
        txt, a, b, ev, n, dd = LINES[i]
        ly = CODE_Y0 + 48 + slot * LH
        indent = len(txt) - len(txt.lstrip())
        if a < 0 or t >= b:
            vis = txt
        else:
            vis = txt[:indent + int((len(txt) - indent) * (t - a) / (b - a))]
        ran = ev and 0 <= t - EV[ev] < 0.45
        if ran:
            d.rectangle((CODE_X0 + 2, ly - 3, CODE_X1 - 2, ly + LH - 5), fill=(44, 60, 42))
        elif i == cur:
            d.rectangle((CODE_X0 + 2, ly - 3, CODE_X1 - 2, ly + LH - 5), fill=(32, 36, 50))
        d.text((CODE_X0 + 14, ly + 3), f"{i + 1:>2}", font=FCN, fill=(80, 86, 106))
        x = CODE_X0 + 58
        for tok, cc in highlight(vis):
            d.text((x, ly), tok, font=FC, fill=cc)
            x0_ = x
            x += d.textlength(tok, font=FC)
            mhex = re.fullmatch(r"'#([0-9a-f]{6})'", tok)
            if mhex:                                         # 색 코드 옆 작은 색 견본
                hx = mhex.group(1); rgb = tuple(int(hx[j:j + 2], 16) for j in (0, 2, 4))
                d.rectangle((x + 3, ly + 7, x + 17, ly + 21), fill=rgb, outline=(90, 94, 110)); x += 20
        if i == cur and (t < b + 0.3 or i == len(LINES) - 1) and (t < b or int(t * 3) % 2 == 0):
            d.rectangle((x + 2, ly + 1, x + 14, ly + 29), fill=(230, 233, 242))
        if ev in LOOP and t >= EV[ev]:                       # 반복 진행 숫자
            nn, _ = LOOP[ev]
            k = loop_progress(ev, t)
            tag = f"# {k}/{nn}"
            done = k >= nn
            d.text((CODE_X1 - 24 - d.textlength(tag, font=FCN), ly + 3), tag, font=FCN, fill=(120, 230, 140) if not done else (96, 104, 124))
    d.text((44, CODE_Y1 + 8), "@baepbaep_official", font=STAMP_F, fill=(120, 124, 142))
    return out

def zoom(arr, z):
    if z <= 1.0005:
        return arr
    M = np.float32([[z, 0, (1 - z) * 540], [0, z, (1 - z) * 648]])
    return cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def frame(tau):
    """영상 시각 → 프레임. 0~0.8초: 완성 장면(마지막 프레임에서 이어짐), ~1.3초: 빈 유리구로 디졸브, 이후 짓기."""
    if tau < T_PREV:
        return zoom(np.asarray(render(TF + tau)), 1 + ZMAX)
    if tau < LEAD:
        a = ease((tau - T_PREV) / (LEAD - T_PREV))
        A = np.asarray(render(TF + tau)).astype(np.float32); B = np.asarray(render(tau - LEAD)).astype(np.float32)
        return zoom((A * (1 - a) + B * a).astype(np.uint8), 1 + ZMAX * (1 - a))
    t = tau - LEAD
    return zoom(np.asarray(render(t)), 1 + ZMAX * ease((t - EV["wait"] - 0.4) / (TF - EV["wait"] - 0.4)))

if MODE == "stills":
    os.makedirs(OUT, exist_ok=True)
    for tt in map(float, sys.argv[4:]):
        Image.fromarray(frame(tt)).save(os.path.join(OUT, f"k_{tt:05.1f}.jpg"), quality=90)
    print("stills ok; video-time events", {k: round(v + LEAD, 2) for k, v in EV.items()}, "end typing", round(END_TYPING + LEAD, 2), "dur", DUR)
else:
    N = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE)
    for fi in range(N):
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait()
    print("saved", OUT, N, "frames", DUR, "s")
