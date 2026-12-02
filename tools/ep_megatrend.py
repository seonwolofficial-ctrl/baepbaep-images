"""'뱁뱁이의 메가트렌드 브리핑' 6-slide carousel.
Usage: python3 ep_megatrend.py SRC_DIR OUT_DIR
SRC_DIR needs: w1.png(passionate) w2.png(glint) w3.png(crying) w6.png(helper robot) g5.png(robot army) g4.png(silent meeting)
"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy import ndimage

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
M = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
W, H = 1080, 1350
WALL = (238, 234, 227)
INK = (30, 30, 30)

def cutout(name):
    im = Image.open(os.path.join(SRC, name)).convert("RGB")
    a = np.asarray(im).astype(int)
    white = a.min(axis=2) > 238
    lab, _ = ndimage.label(white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    alpha = Image.fromarray(((~bg) * 255).astype("uint8"))
    rgba = im.convert("RGBA"); rgba.putalpha(alpha)
    return rgba.crop(rgba.getbbox())

def font(p, s): return ImageFont.truetype(p, s)

def base():
    c = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(c)
    d.rectangle((0, 1080, W, H), fill=(214, 206, 196))  # floor
    return c, d

SX0, SY0, SX1, SY1 = 50, 50, 1030, 640
def screen(d, title, title_color=INK):
    d.rectangle((SX0 - 8, SY0 - 8, SX1 + 8, SY1 + 8), fill=(90, 90, 95))
    d.rectangle((SX0, SY0, SX1, SY1), fill="white")
    d.rectangle((SX0, SY0, SX1, SY0 + 96), fill=(246, 244, 240))
    d.text((SX0 + 36, SY0 + 48), title, font=font(B, 48), fill=title_color, anchor="lm")

def caption(d, lines, x0, y0, x1, size=40):
    f = font(M, size); lh = int(size * 1.45)
    h = lh * len(lines) + 40
    d.rounded_rectangle((x0, y0, x1, y0 + h), radius=20, fill="white", outline=INK, width=3)
    for i, s in enumerate(lines):
        d.text((x0 + 26, y0 + 20 + lh * i + lh / 2), s, font=f, fill=INK, anchor="lm")

def place(c, sprite, cx, bottom, height, flip=False):
    s = sprite.copy()
    if flip: s = ImageOps.mirror(s)
    s = s.resize((round(s.width * height / s.height), height), Image.LANCZOS)
    c.paste(s, (round(cx - s.width / 2), bottom - s.height), s)

passion, glint, cry = cutout("w1.png"), cutout("w2.png"), cutout("w3.png")
helper = cutout("w6.png")

# 1. title
c, d = base(); screen(d, "뱁뱁이의 메가트렌드 브리핑")
d.text((540, 300), "2030 거시경제 전망", font=font(B, 70), fill=INK, anchor="mm")
d.text((540, 400), "단기 · 중기 · 장기", font=font(M, 48), fill=(110, 110, 110), anchor="mm")
d.text((540, 560), "발표자: 뱁뱁이", font=font(M, 34), fill=(130, 130, 130), anchor="mm")
place(c, passion, 735, 1270, 520)
caption(d, ["거시경제랑 메가트렌드", "단기·중기·장기로", "정리해 왔습니다"], 40, 820, 470)
c.save(f"{OUT}/01.png")

# 2. short term charts
c, d = base(); screen(d, "① 단기 (1년)")
gx0, gy0, gx1, gy1 = SX0 + 70, SY0 + 140, SX1 - 60, SY1 - 70
d.line((gx0, gy1, gx1, gy1), fill=INK, width=3); d.line((gx0, gy0, gx0, gy1), fill=INK, width=3)
series = [("금리", (214, 80, 80), [0.55, 0.62, 0.58, 0.5, 0.46, 0.44]),
          ("환율", (70, 120, 200), [0.4, 0.48, 0.52, 0.6, 0.57, 0.62]),
          ("물가", (90, 160, 90), [0.7, 0.66, 0.6, 0.57, 0.55, 0.52])]
for name, col, ys in series:
    pts = [(gx0 + (gx1 - gx0) * i / (len(ys) - 1), gy1 - (gy1 - gy0) * y) for i, y in enumerate(ys)]
    d.line(pts, fill=col, width=7, joint="curve")
for i, (name, col, _) in enumerate(series):  # legend, no overlapping labels
    lx = gx0 + 40 + i * 190
    d.line((lx, gy0 + 10, lx + 50, gy0 + 10), fill=col, width=8)
    d.text((lx + 62, gy0 + 10), name, font=font(B, 34), fill=col, anchor="lm")
place(c, passion, 320, 1270, 520, flip=True)
caption(d, ["단기적으로는", "금리랑 환율 흐름을", "보셔야 하고요"], 600, 820, 1045)
c.save(f"{OUT}/02.png")

# 3. mid term helper robot
c, d = base(); screen(d, "② 중기 (3~5년)")
place(c, helper, 360, SY1 - 30, 440)
d.text((720, 300), "AI가 업무를", font=font(B, 52), fill=INK, anchor="mm")
d.text((720, 380), "도와줍니다 :)", font=font(B, 52), fill=(70, 120, 200), anchor="mm")
place(c, passion, 735, 1270, 520)
caption(d, ["중기적으로는", "AI가 우리 일을", "도와줄 겁니다"], 40, 820, 470)
c.save(f"{OUT}/03.png")

# 4. long term: robot grows, eye turns red
c, d = base(); screen(d, "③ 장기 (10년~)")
a = np.asarray(helper).copy()
blue = (a[..., 2] > 150) & (a[..., 0] < 170) & (a[..., 3] > 0)
a[blue] = [225, 50, 50, 255]
evil = Image.fromarray(a)
place(c, evil, 540, SY1 - 10, 520)
d.text((SX1 - 40, SY0 + 160), "AI가 업무를…", font=font(B, 44), fill=INK, anchor="rm")
d.text((SX1 - 40, SY0 + 230), "대신…", font=font(B, 44), fill=(200, 40, 40), anchor="rm")
place(c, glint, 300, 1270, 540)
caption(d, ["장기적으로는…", "도와주다가…"], 590, 860, 1045)
c.save(f"{OUT}/04.png")

# 5. derail: humanity extinction report
c, d = base(); screen(d, "부록: 인류 멸망 보고서", (200, 30, 30))
army = Image.open(os.path.join(SRC, "g5.png")).convert("RGB")
iw, ih = SX1 - SX0, SY1 - SY0 - 96
ar = army.width / army.height
crop_h = round(army.width / (iw / ih))
y0 = max(0, (army.height - crop_h) // 2)
army = army.crop((0, y0, army.width, y0 + crop_h)).resize((iw, ih), Image.LANCZOS)
c.paste(army, (SX0, SY0 + 96))
place(c, cry, 760, 1290, 600)
caption(d, ["여러분 저 진심이에요", "결국 인류는…!!"], 40, 860, 500)
c.save(f"{OUT}/05.png")

# 6. silence
c = Image.new("RGB", (W, H), WALL); d = ImageDraw.Draw(c)
room = Image.open(os.path.join(SRC, "g4.png")).convert("RGB")
rh = round(room.height * W / room.width)
room = room.resize((W, rh), Image.LANCZOS)
c.paste(room, (0, 230))
d.text((540, 120), "( 정적 )", font=font(M, 54), fill=(120, 120, 120), anchor="mm")
# team lead speech bubble
bx0, by0, bx1, by1 = 120, 1000, 960, 1230
d.rounded_rectangle((bx0, by0, bx1, by1), radius=40, fill="white", outline=INK, width=4)
d.polygon([(230, by0 + 2), (270, by0 + 2), (210, by0 - 70)], fill="white", outline=INK)
d.line((232, by0, 268, by0), fill="white", width=6)
d.text((540, by0 + 70), "그래서", font=font(B, 52), fill=INK, anchor="mm")
d.text((540, by0 + 150), "내년 우리 팀 예산은요?", font=font(B, 52), fill=INK, anchor="mm")
c.save(f"{OUT}/06.png")
print("done")
