"""「월급.py」 릴스 시험 장면 1장(훅 장면). 사용: python3 -I test_frame.py <dl폴더> <출력.jpg>"""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from ascii_art import asciify, draw_cells, size_of

DL, OUT = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
BG = (16, 18, 24)
F = lambda name, s: ImageFont.truetype(os.path.join(DL, "fonts", name), s)
JUA, MONO, MONOB, GAEGU = "Jua-Regular.ttf", "NanumGothicCoding-Regular.ttf", "NanumGothicCoding-Bold.ttf", "Gaegu-Bold.ttf"

im = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(im)

# 1) 훅 글자 (위 1/4, Jua 110 이상, 검은 테두리)
hook = ["월급이 통장을", "스쳐 가는 15초"]
fh = F(JUA, 118)
y = 150
for i, line in enumerate(hook):
    w = d.textlength(line, font=fh)
    col = (255, 214, 64) if i == 1 else (255, 255, 255)
    d.text(((W - w) / 2, y), line, font=fh, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
    y += 140

# 2) 글자 그림 장면
S = 16                      # 글자 크기
CW, CH = S / 2, S           # 고정폭 반각 칸
fa = F(MONOB, S)
SC_TOP, SC_BOT = 470, 1090
bird = asciify(os.path.join(DL, "emotes", "emo_24.png"), cols=82)
bw, bh = size_of(bird, CW, CH)
bx = int((W - bw) / 2 / CW) * CW
by = SC_BOT - 78 - bh
# 동전 더미(아래)와 떨어지는 동전
random.seed(7)
COIN = (255, 205, 60)
COIN_D = (200, 150, 30)
fc = F(MONOB, 26)
def coin(x, y, dim=False):
    d.text((x, y), "(₩)", font=fc, fill=COIN_D if dim else COIN)
cw3 = d.textlength("(₩)", font=fc)
# 더미: 가운데가 높은 언덕 모양
base_y = SC_BOT - 30
for row in range(4):
    n = 20 - row * 4
    if n <= 0:
        break
    x0 = (W - n * cw3) / 2 + (cw3 / 2 if row % 2 else 0) * 0
    for k in range(n):
        coin(x0 + k * cw3 + random.randint(-3, 3), base_y - row * 26, dim=(row == 0 and k % 3 == 0))
# 떨어지는 동전(새 몸은 피해서)
slots = [(gx, gy) for gx in range(40, W - 90, 150) for gy in range(SC_TOP + 20, SC_BOT - 200, 105)]
random.shuffle(slots)
for gx, gy in slots[:22]:
    x = gx + random.randint(-25, 25)
    yy = gy + random.randint(-25, 25)
    if bx - 70 < x < bx + bw + 20 and by - 40 < yy < by + bh + 10:
        continue
    coin(x, yy)
    d.text((x + cw3 / 2 - 4, yy - 22), "'", font=fc, fill=COIN_D)
draw_cells(d, bird, bx, by, fa, CW, CH)

# 3) 잔액 막대
fm = F(MONOB, 34)
GREEN = (120, 230, 140)
d.text((150, 1100), "잔액", font=fm, fill=GREEN)
bx0, bx1, byy = 250, 800, 1104
d.rounded_rectangle((bx0, byy, bx1, byy + 32), 6, outline=GREEN, width=3)
for k in range(20):
    xx = bx0 + 8 + k * 26.8
    d.rectangle((xx, byy + 7, xx + 21, byy + 25), fill=GREEN)
d.text((822, 1100), "100%", font=fm, fill=GREEN)

# 4) 코드 창
X0, Y0, X1, Y1 = 50, 1160, 1030, 1500
d.rounded_rectangle((X0, Y0, X1, Y1), 22, fill=(30, 33, 44), outline=(60, 64, 80), width=2)
d.rounded_rectangle((X0, Y0, X1, Y0 + 56), 22, fill=(44, 48, 62))
d.rectangle((X0, Y0 + 34, X1, Y0 + 56), fill=(44, 48, 62))
for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
    d.ellipse((X0 + 24 + i * 34, Y0 + 18, X0 + 44 + i * 34, Y0 + 38), fill=c)
ft = F(MONO, 28)
d.text((X0 + 140, Y0 + 13), "월급.py", font=ft, fill=(200, 204, 220))
d.text((X1 - 190, Y0 + 13), "● 실행 중", font=ft, fill=(120, 230, 140))
fcode = F(MONOB, 38)
KW, ID, FN, OP, NUM, DIM = (255, 123, 172), (230, 233, 242), (130, 200, 255), (160, 166, 186), (255, 205, 60), (96, 102, 122)
lines = [
    [("월급", ID), (" = ", OP), ("입금", FN), ("()", OP)],
    [],
    [("for", KW), (" 결제 ", ID), ("in", KW), (" 이번_달", ID), (":", OP)],
    [("    월급 ", ID), ("-=", OP), (" 결제", ID)],
    [("print", FN), ("(", OP), ("잔액", ID), (")", OP)],
]
ly = Y0 + 78
for i, segs in enumerate(lines):
    if i == 0:   # 지금 실행 중인 줄
        d.rectangle((X0 + 2, ly - 6, X1 - 2, ly + 44), fill=(52, 58, 40))
        d.line((X1 - 72, ly + 20, X1 - 60, ly + 32, X1 - 38, ly + 6), fill=(120, 230, 140), width=6, joint="curve")
    d.text((X0 + 22, ly + 4), f"{i+1}", font=F(MONO, 30), fill=DIM)
    x = X0 + 84
    for t, c in segs:
        col = c if i in (0,) else tuple(int(v * 0.55 + 30 * 0.45) for v in c)  # 아직 안 돈 줄은 흐리게
        d.text((x, ly), t, font=fcode, fill=col)
        x += d.textlength(t, font=fcode)
    ly += 52

# 5) 도장 (버튼 자리 바로 위, 왼쪽)
fs = F(GAEGU, 32)
d.text((54, 1512), "@baepbaep_official", font=fs, fill=(150, 154, 170))

# 버튼 자리(아래 360px)는 비움
im.save(OUT, quality=92)
print("saved", OUT, "bird cells", len(bird[0]), "x", len(bird))
