"""Megatrend briefing v3: 6-slide carousel (executive briefing) (2026-12-02).
Usage: python3 ep_megatrend.py SRC_DIR OUT_DIR
SRC_DIR needs: w1 w2 w3 w6 g5 g6_exec (.png)
Adds the investment disclaimer (Gaegu) at bottom-right of every slide.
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

GAEGU = "/home/claude/fonts/Gaegu-Bold.ttf"
if not os.path.exists(GAEGU):
    import urllib.request
    os.makedirs(os.path.dirname(GAEGU), exist_ok=True)
    urllib.request.urlretrieve("https://raw.githubusercontent.com/google/fonts/main/ofl/gaegu/Gaegu-Bold.ttf", GAEGU)
DISC = "본 콘텐츠는 투자 권유가 아니며, 투자 판단의 책임은 본인에게 있습니다."
RED = (200, 40, 40)

def disclaimer(c):
    d = ImageDraw.Draw(c); f = font(GAEGU, 24)
    d.text((W - 32, H - 30), DISC, font=f, fill=(95, 90, 85), anchor="rs")

def emoji(ch, size):
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, size), Image.LANCZOS)

def save(c, n):
    disclaimer(c); c.save(f"{OUT}/{n:02d}.png")

passion, glint, cry = cutout("w1.png"), cutout("w2.png"), cutout("w3.png")
helper = cutout("w6.png")
a = np.asarray(helper).copy()
blue = (a[..., 2] > 150) & (a[..., 0] < 170) & (a[..., 3] > 0)
a[blue] = [225, 50, 50, 255]
evil = Image.fromarray(a)

# 1. title
c, d = base(); screen(d, "글로벌 메가트렌드 보고")
d.text((540, 300), "글로벌 메가트렌드", font=font(B, 72), fill=INK, anchor="mm")
d.text((540, 400), "단기 · 중기 · 장기", font=font(M, 48), fill=(110, 110, 110), anchor="mm")
d.text((540, 560), "발표: 뱁뱁이", font=font(M, 34), fill=(130, 130, 130), anchor="mm")
place(c, passion, 735, 1250, 520)
caption(d, ["글로벌 메가트렌드", "보고 드리겠습니다!"], 40, 840, 470)
save(c, 1)

# 2. short term: rate U-turn
c, d = base(); screen(d, "① 단기: 금리")
gx0, gy0, gx1, gy1 = SX0 + 70, SY0 + 150, SX1 - 70, SY1 - 60
d.line((gx0, gy1, gx1, gy1), fill=INK, width=3); d.line((gx0, gy0, gx0, gy1), fill=INK, width=3)
pts = [(gx0 + 20, gy0 + 60), (gx0 + 200, gy0 + 200), (gx0 + 330, gy1 - 50), (gx0 + 470, gy1 - 30),
       (gx0 + 600, gy0 + 210), (gx1 - 40, gy0 + 30)]
d.line(pts, fill=RED, width=9, joint="curve")
ex, ey = pts[-1]; d.polygon([(ex + 14, ey - 18), (ex - 30, ey - 6), (ex + 4, ey + 30)], fill=RED)
d.text((gx0 + 60, gy1 - 20), "내린다더니", font=font(B, 40), fill=(70, 120, 200), anchor="ls")
d.text((gx0 + 560, gy0 + 20), "올린대요", font=font(B, 40), fill=RED, anchor="rm")
place(c, passion, 320, 1250, 520, flip=True)
caption(d, ["연초엔 내린다더니…", "올린대요"], 600, 860, 1045)
save(c, 2)

# 3. mid term helper
c, d = base(); screen(d, "② 중기")
place(c, helper, 360, SY1 - 30, 440)
d.text((720, 300), "AI가 일을", font=font(B, 56), fill=INK, anchor="mm")
d.text((720, 390), "도와줍니다 :)", font=font(B, 56), fill=(70, 120, 200), anchor="mm")
place(c, passion, 735, 1250, 520)
caption(d, ["AI가 우리 일을", "도와줄 거예요"], 40, 860, 470)
save(c, 3)

# 4. foreshadow
c, d = base(); screen(d, "③ 장기")
place(c, evil, 540, SY1 - 10, 520)
d.text((SX1 - 40, SY0 + 160), "AI가 업무를…", font=font(B, 44), fill=INK, anchor="rm")
d.text((SX1 - 40, SY0 + 230), "대신…", font=font(B, 44), fill=RED, anchor="rm")
place(c, glint, 300, 1250, 540)
caption(d, ["장기적으로는…", "도와주다가…"], 590, 860, 1045)
save(c, 4)

# 5. derail
c, d = base(); screen(d, "부록: 인류 멸망 보고서 (확정)", RED)
army = Image.open(os.path.join(SRC, "g5.png")).convert("RGB")
iw, ih = SX1 - SX0, SY1 - SY0 - 96
crop_h = round(army.width / (iw / ih)); y0 = max(0, (army.height - crop_h) // 2)
army = army.crop((0, y0, army.width, y0 + crop_h)).resize((iw, ih), Image.LANCZOS)
c.paste(army, (SX0, SY0 + 96))
place(c, cry, 790, 1270, 560)
caption(d, ["여러분 저 진심이에요", "결국 인류는…!!"], 40, 860, 500)
save(c, 5)

# 6. flustered executive
c = Image.new("RGB", (W, H), WALL); d = ImageDraw.Draw(c)
room = Image.open(os.path.join(SRC, "g6_exec.png")).convert("RGB")
rh = round(room.height * W / room.width); room = room.resize((W, rh), Image.LANCZOS)
c.paste(room, (0, 160))
d.text((540, 85), "( 정적 )", font=font(M, 54), fill=(120, 120, 120), anchor="mm")
bx0, by0, bx1, by1 = 120, 960, 960, 1190
d.rounded_rectangle((bx0, by0, bx1, by1), radius=40, fill="white", outline=INK, width=4)
d.polygon([(500, by0 + 2), (560, by0 + 2), (540, 160 + rh - 40)], fill="white", outline=INK)
d.line((502, by0, 558, by0), fill="white", width=6)
d.text((540, by0 + 70), "그, 그래서…", font=font(B, 52), fill=INK, anchor="mm")
d.text((540, by0 + 150), "내년 예산은요…?", font=font(B, 52), fill=INK, anchor="mm")
save(c, 6)
print("done")
