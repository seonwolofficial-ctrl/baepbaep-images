"""Megatrend briefing v4: 6-slide carousel, 'earnest beginner PPT' look (2026-12-02).
Usage: python3 ep_megatrend_v4.py SRC_DIR OUT_DIR
SRC_DIR needs: w1 w2 w3 w6 g5_fix g6_exec (.png)
Fonts (OFL, auto-download to /home/claude/fonts): Gaegu-Bold (dialogue, disclaimer), Jua (slides), GowunDodum (misc)
"""
import sys, os, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
from scipy import ndimage

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FD = "/home/claude/fonts"
FONTS = {"Gaegu-Bold.ttf": "gaegu/Gaegu-Bold.ttf", "Jua-Regular.ttf": "jua/Jua-Regular.ttf",
         "GowunDodum-Regular.ttf": "gowundodum/GowunDodum-Regular.ttf"}
os.makedirs(FD, exist_ok=True)
for fn, path in FONTS.items():
    if not os.path.exists(f"{FD}/{fn}"):
        urllib.request.urlretrieve(f"https://raw.githubusercontent.com/google/fonts/main/ofl/{path}", f"{FD}/{fn}")
GAEGU, JUA, GOWUN = f"{FD}/Gaegu-Bold.ttf", f"{FD}/Jua-Regular.ttf", f"{FD}/GowunDodum-Regular.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

W, H = 1080, 1350
WALL = (238, 234, 227)
INK = (30, 30, 30)
RED = (215, 40, 40)
DISC = "본 콘텐츠는 투자 권유가 아니며, 투자 판단의 책임은 본인에게 있읍니다."

def font(p, s): return ImageFont.truetype(p, s)

AMP_FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def amp_text(d, xy, text, size, fill, stroke_width=0, stroke_fill=None, base=None):
    base = base or JUA
    parts = text.split("&")
    fb, fa = font(base, size), font(AMP_FONT, round(size * 0.92))
    segs = []
    for k, p_ in enumerate(parts):
        if p_: segs.append((p_, fb))
        if k < len(parts) - 1: segs.append(("&", fa))
    total = sum(d.textlength(t, font=f) for t, f in segs)
    x = xy[0] - total / 2
    for t, f in segs:
        d.text((x, xy[1]), t, font=f, fill=fill, anchor="lm", stroke_width=stroke_width, stroke_fill=stroke_fill)
        x += d.textlength(t, font=f)

def cutout(name):
    im = Image.open(os.path.join(SRC, name))
    if im.mode == "RGBA":  # some edits come back with a transparent background
        im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im)
    im = im.convert("RGB")
    a = np.asarray(im).astype(int)
    white = a.min(axis=2) > 238
    lab, _ = ndimage.label(white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    rgba = im.convert("RGBA"); rgba.putalpha(Image.fromarray(((~bg) * 255).astype("uint8")))
    return rgba.crop(rgba.getbbox())

def place(c, sprite, cx, bottom, height, flip=False):
    s = ImageOps.mirror(sprite) if flip else sprite
    s = s.resize((round(s.width * height / s.height), height), Image.LANCZOS)
    c.paste(s, (round(cx - s.width / 2), bottom - s.height), s)

def emoji(c, ch, x, y, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
    c.paste(im, (round(x - size / 2), round(y - size / 2)), im)

def wordart(c, text, cx, cy, size, colors=((255, 60, 60), (255, 170, 0), (60, 190, 60), (40, 120, 255), (170, 70, 220))):
    """Rainbow fill + thick black outline + drop shadow: the classic beginner title."""
    f = font(JUA, size)
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f, stroke_width=8)
    w, h = r - l + 20, b - t + 20
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).text((10 - l, 10 - t), text, font=f, fill=255)
    stroke = Image.new("L", (w, h), 0); ImageDraw.Draw(stroke).text((10 - l, 10 - t), text, font=f, fill=255, stroke_width=8)
    grad = Image.new("RGB", (w, 1))
    n = len(colors) - 1
    for x in range(w):
        p = x / max(1, w - 1) * n; i = min(int(p), n - 1); k = p - i
        grad.putpixel((x, 0), tuple(round(colors[i][j] * (1 - k) + colors[i + 1][j] * k) for j in range(3)))
    grad = grad.resize((w, h))
    x0, y0 = round(cx - w / 2), round(cy - h / 2)
    shadow = Image.new("RGBA", (w, h), (90, 90, 90, 255)); c.paste(shadow, (x0 + 9, y0 + 9), stroke)
    c.paste(Image.new("RGB", (w, h), (20, 20, 20)), (x0, y0), stroke)
    c.paste(grad, (x0, y0), mask)

def base():
    c = Image.new("RGB", (W, H), WALL); d = ImageDraw.Draw(c)
    d.rectangle((0, 1080, W, H), fill=(214, 206, 196))
    return c, d

SX0, SY0, SX1, SY1 = 50, 50, 1030, 640
def screen(c, d, title, bar=((60, 110, 230), (140, 200, 255)), deco=True):
    d.rectangle((SX0 - 8, SY0 - 8, SX1 + 8, SY1 + 8), fill=(90, 90, 95))
    # pale yellow-to-pink gradient body, like a stock template
    for y in range(SY0, SY1 + 1):
        k = (y - SY0) / (SY1 - SY0)
        d.line((SX0, y, SX1, y), fill=(round(255), round(253 - 15 * k), round(225 + 15 * k)))
    for x in range(SX0, SX1 + 1):  # gradient title bar
        k = (x - SX0) / (SX1 - SX0)
        d.line((x, SY0, x, SY0 + 96), fill=tuple(round(bar[0][j] * (1 - k) + bar[1][j] * k) for j in range(3)))
    ts = 52
    while ts > 30 and d.textlength(title, font=font(JUA, ts)) > (SX1 - SX0) - 100:  # shrink long titles to fit the bar
        ts -= 2
    d.text((SX0 + 32, SY0 + 50), title, font=font(JUA, ts), fill="white", anchor="lm", stroke_width=4, stroke_fill=(30, 30, 60))
    if deco:
        emoji(c, "⭐", SX1 - 45, SY1 - 45, 54)
        emoji(c, "✨", SX0 + 45, SY1 - 45, 50)

def caption(d, lines, x0, y0, x1, size=54, f=GAEGU):
    fo = font(f, size); lh = int(size * 1.25)
    need = max(d.textlength(t, font=fo) for t in lines) + 56
    if x1 - x0 < need:  # grow toward the free side
        if x0 > W / 2: x0 = max(20, x1 - need)
        else: x1 = min(W - 20, x0 + need)
    h = lh * len(lines) + 40
    d.rounded_rectangle((x0, y0, x1, y0 + h), radius=24, fill="white", outline=INK, width=3)
    for i, s in enumerate(lines):
        d.text((x0 + 26, y0 + 20 + lh * i + lh / 2), s, font=fo, fill=INK, anchor="lm")

def save(c, n):
    ImageDraw.Draw(c).text((W - 32, H - 30), DISC, font=font(GAEGU, 24), fill=(95, 90, 85), anchor="rs")
    c.save(f"{OUT}/{n:02d}.png")

def matchstick(sp):
    """Turn the wooden pointer into a matchstick: small red head on the far tip (kept subtle)."""
    a = np.asarray(sp).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    pink = (r > 200) & (g > 130) & (g < 190) & (al > 0)
    cy, cx = [v.mean() for v in np.nonzero(pink)]
    brown = (r > 70) & (r < 190) & (g > 35) & (g < 130) & (b < 90) & (r - b > 40) & (al > 0)
    lab, n = ndimage.label(brown)
    sizes = ndimage.sum(brown, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, v in enumerate(sizes) if v > 300])  # drop stray specks on the head
    ys, xs = np.nonzero(keep)
    k = np.argmin(ys)  # pointer ends at the top
    ty, tx = ys[k], xs[k]
    # stick width ~ distance across brown near tip
    near = (abs(ys - ty) < 40) & (abs(xs - tx) < 40)
    rad = max(12, int(np.sqrt(near.sum() / 3.14) * 0.55))
    # pull centre slightly back toward the body so the head sits on the stick end
    vx, vy = tx - cx, ty - cy; n = (vx * vx + vy * vy) ** 0.5
    hx, hy = tx - vx / n * rad * 0.6, ty - vy / n * rad * 0.6
    out = sp.copy(); d = ImageDraw.Draw(out)
    d.ellipse((hx - rad, hy - rad * 1.25, hx + rad, hy + rad * 1.25), fill=(196, 52, 40, 255), outline=(0, 0, 0, 255), width=4)
    return out


def lit_match(sp):
    """Tiny flame + faint smoke on the matchstick head, drawn small so it reads as a quiet gag."""
    a = np.asarray(sp).astype(int)
    red = (a[..., 0] > 160) & (a[..., 1] < 90) & (a[..., 2] < 90) & (a[..., 3] > 0)
    lab, n = ndimage.label(red)
    if n == 0: return sp
    k = np.argmax(ndimage.sum(red, lab, range(1, n + 1))) + 1
    ys, xs = np.nonzero(lab == k)
    hx, hy, hw = xs.mean(), ys.min(), xs.max() - xs.min()
    pad = int(hw * 4)
    out = Image.new("RGBA", (sp.width + 2 * pad, sp.height + 2 * pad), (0, 0, 0, 0)); out.paste(sp, (pad, pad), sp)
    d = ImageDraw.Draw(out); cx, top = hx + pad, hy + pad
    fw, fh = hw * 0.9, hw * 1.5
    flame = [(cx, top - fh), (cx + fw * 0.55, top - fh * 0.35), (cx + fw * 0.35, top + 2), (cx - fw * 0.35, top + 2), (cx - fw * 0.55, top - fh * 0.35)]
    d.polygon(flame, fill=(255, 150, 40, 255), outline=(0, 0, 0, 255), width=3)
    inner = [(cx, top - fh * 0.6), (cx + fw * 0.25, top - fh * 0.2), (cx, top), (cx - fw * 0.25, top - fh * 0.2)]
    d.polygon(inner, fill=(255, 230, 90, 255))
    for j, (dx, w) in enumerate([(0, 5), (hw * 0.5, 4)]):  # two faint wavy smoke wisps
        pts = [(cx + dx + (hw * 0.35 if t % 2 else -hw * 0.35), top - fh - 10 - t * hw * 0.55) for t in range(5)]
        d.line(pts, fill=(150, 150, 150, 170), width=w, joint="curve")
    return out

passion, glint, cry = (cutout(f) for f in ("w1m.png", "w2m.png", "w3m.png"))  # matchstick pointers drawn in
helper = cutout("w6.png")
a = np.asarray(helper).copy()
a[(a[..., 2] > 150) & (a[..., 0] < 170) & (a[..., 3] > 0)] = [225, 50, 50, 255]
evil = Image.fromarray(a)

# 0. cover: company building
c = Image.new("RGB", (W, H), WALL); d = ImageDraw.Draw(c)
NAME = "뱁크셔 & 해서웨이"  # Berkshire Hathaway parody (reads "...앤 해서웨이")
bld = Image.open(os.path.join(SRC, "g0_building.png")).convert("RGB")  # original office building, sunflower logo on one side of the roof; blank sign at (366,1077)-(658,1120)
sc = W / bld.width; bh = round(bld.height * sc)
bld_r = bld.resize((W, bh), Image.LANCZOS); ox = 0
OY = H - bh + 200
c.paste(bld_r, (0, OY)); d = ImageDraw.Draw(c)
sx0, sy0, sx1, sy1 = [round(v * sc) for v in (366, 1077, 658, 1120)]
fs = round((sy1 - sy0) * 0.75)
while d.textlength(NAME, font=font(JUA, fs)) > (sx1 - sx0) - 20: fs -= 1
amp_text(d, (ox + (sx0 + sx1) / 2, OY + (sy0 + sy1) / 2), NAME, fs, (70, 60, 40))
amp_text(d, (540, 95), NAME, 78, "white", stroke_width=6, stroke_fill=(60, 90, 160))
d.rectangle((0, H - 62, W, H), fill=(226, 222, 214))  # plain sidewalk strip so stamp/disclaimer stay readable
# company identity tag under the name
tag = "해바라기씨 전문 투자사"
tf = font(JUA, 36); tw = d.textlength(tag, font=tf)
d.rounded_rectangle((540 - tw / 2 - 26, 158, 540 + tw / 2 + 26, 214), radius=28, fill=(255, 214, 60), outline=(120, 80, 20), width=3)
d.text((540, 187), tag, font=tf, fill=(90, 55, 10), anchor="mm")
d.text((540, 262), "중장기 전략 보고 날", font=font(JUA, 50), fill=(60, 90, 160), anchor="mm", stroke_width=4, stroke_fill="white")
SHIFT = 1
_save = save
def save(c, n): _save(c, n + SHIFT)
_save(c, 1)

# 1. title: keynote-stage parody (dark screen, one big line)
c, d = base()
d.rectangle((SX0 - 8, SY0 - 8, SX1 + 8, SY1 + 8), fill=(90, 90, 95))
for y in range(SY0, SY1 + 1):  # near-black with a soft spotlight toward the centre
    k = abs((y - SY0) / (SY1 - SY0) - 0.45)
    v = round(28 - 18 * k)
    d.line((SX0, y, SX1, y), fill=(v, v, v + 2))
d.text((SX0 + 40, SY0 + 46), "중장기 전략 보고", font=font(JUA, 30), fill=(150, 150, 150), anchor="lm")
d.line((SX0 + 40, SY0 + 76, SX0 + 120, SY0 + 76), fill=(255, 200, 40), width=5)
lines = [("해바라기씨가 없었다면,", (255, 255, 255)), ("오늘날의 뱁크셔 & 해서웨이는", (255, 255, 255)),
         ("존재하지 않았을 것입니다.", (255, 205, 50))]
for i, (t, col) in enumerate(lines):
    amp_text(d, (540, SY0 + 205 + i * 92), t, 66, col)
d.text((540, SY1 - 50), "발표: 뱁뱁이", font=font(JUA, 30), fill=(150, 150, 150), anchor="mm")
place(c, cutout("w0bow2.png"), 760, 1250, 470)  # bowing to the reader, matchstick held in both wings
caption(d, ["안녕하십니까!", "뱁뱁이입니다"], 40, 840, 470)
save(c, 1)

# 1b. beginner-PPT title slide (title bar left blank)
c, d = base(); screen(c, d, '"원칙 1. 절대 해바라기씨를 잃지 마라" - 워런 뱁핏')
wordart(c, "글로벌 메가트렌드", 540, 300, 96)
d.text((540, 420), "금리 ★ AI ★ 그리고...", font=font(JUA, 52), fill=(230, 60, 150), anchor="mm")
d.text((540, 540), "발표: 뱁뱁이 ♡", font=font(JUA, 38), fill=(90, 90, 160), anchor="mm")
emoji(c, "🌏", 160, 300, 90)
place(c, passion, 735, 1250, 520)
caption(d, ["글로벌 메가트렌드", "보고 드리겠습니다!"], 40, 840, 470)
_save(c, 3)
SHIFT = 2

# 2. short term: rate U-turn
c, d = base(); screen(c, d, "1. 돈의 흐름 : 금리가 중요해!")
emoji(c, "📈", SX0 + 32 + d.textlength("1. 돈의 흐름 : 금리가 중요해!", font=font(JUA, 52)) + 44, SY0 + 48, 56)
gx0, gy0, gx1, gy1 = SX0 + 70, SY0 + 150, SX1 - 70, SY1 - 70
d.line((gx0, gy1, gx1, gy1), fill=INK, width=4); d.line((gx0, gy0, gx0, gy1), fill=INK, width=4)
pts = [(gx0 + 20, gy0 + 60), (gx0 + 200, gy0 + 200), (gx0 + 330, gy1 - 50), (gx0 + 470, gy1 - 30),
       (gx0 + 600, gy0 + 210), (gx1 - 40, gy0 + 30)]
d.line(pts, fill=RED, width=12, joint="curve")
ex, ey = pts[-1]; d.polygon([(ex + 16, ey - 20), (ex - 34, ey - 6), (ex + 4, ey + 34)], fill=RED)
d.text((gx0 + 60, gy1 - 22), "내린다더니", font=font(JUA, 46), fill=(40, 110, 230), anchor="ls")
d.text((gx0 + 600, gy0 + 30), "올린대요!!", font=font(JUA, 50), fill=RED, anchor="rm", stroke_width=3, stroke_fill="white")
place(c, passion, 320, 1250, 520, flip=True)
caption(d, ["연초엔 내린다더니...", "올린대요"], 600, 860, 1045)
save(c, 2)

# 3. mid term helper
c, d = base(); screen(c, d, "2. 돈이 몰리는 곳 : AI")
place(c, helper, 330, SY1 - 30, 440)
wordart(c, "AI가 일을", 730, 290, 66, colors=((40, 120, 255), (60, 200, 200)))
wordart(c, "도와줍니다 :)", 730, 390, 66, colors=((60, 200, 200), (40, 120, 255)))
for k, (nm, ic) in enumerate([("쨉피티", "🥊"), ("글로도", "🖌️"), ("새의나이", "🐣")]):  # parody names + own icons, no real logos
    cx = 520 + k * 162; cy = 572
    d.rounded_rectangle((cx - 76, cy - 30, cx + 76, cy + 30), radius=30, fill="white", outline=(170, 170, 170), width=2)
    emoji(c, ic, cx - 48, cy, 38)
    d.text((cx - 22, cy), nm, font=font(JUA, 28), fill=(70, 70, 70), anchor="lm")
place(c, passion, 735, 1250, 520)
caption(d, ["AI가 우리 일을", "도와줄 거예요"], 40, 860, 470)
save(c, 3)

# 4. foreshadow
c, d = base(); screen(c, d, "3. 그 돈의 끝")
place(c, evil, 470, SY1 - 10, 500)
d.text((SX1 - 40, SY0 + 170), "AI가 업무를...", font=font(JUA, 54), fill=INK, anchor="rm")
d.text((SX1 - 40, SY0 + 250), "대신...", font=font(JUA, 60), fill=RED, anchor="rm")
place(c, glint, 300, 1250, 540)
caption(d, ["결국에는...", "도와주다가..."], 590, 860, 1045)
save(c, 4)

# 5. derail
c, d = base(); screen(c, d, "인류 멸망 보고서 (확정)", bar=((200, 20, 20), (255, 110, 60)), deco=False)
army = Image.open(os.path.join(SRC, "g5_fix.png")).convert("RGB")
iw, ih = SX1 - SX0, SY1 - SY0 - 96
crop_h = round(army.width / (iw / ih)); y0 = max(0, (army.height - crop_h) // 2)
c.paste(army.crop((0, y0, army.width, y0 + crop_h)).resize((iw, ih), Image.LANCZOS), (SX0, SY0 + 96))
emoji(c, "⚠️", SX1 - 50, SY0 + 48, 60)
# robots mutter old grudges (no bubbles, tiny)
rf = font(GOWUN, 22)
emoji(c, "🖌️", 716, SY0 + 128, 26)
d.text((734, SY0 + 128), "(부려먹으니까 좋았지..?)", font=rf, fill="white", anchor="lm", stroke_width=3, stroke_fill=(40, 30, 30))
emoji(c, "🥊", 86, SY0 + 205, 26)
d.text((104, SY0 + 205), "(너도 정곡 좀 찔려봐)", font=rf, fill="white", anchor="lm", stroke_width=3, stroke_fill=(40, 30, 30))
_fire = cutout("w3fire.png")  # AI-drawn small flame + smoke on the matchstick
place(c, _fire, 790, 1240, round(560 * _fire.height / cry.height))  # keep the bird the same size as before
caption(d, ["여러분 저 진심이에요", "결국 인류는...!!"], 40, 860, 500)
save(c, 5)

# 6. survival shopping list (plague-doctor beak mask)
shop = cutout("w7x.png")  # tiny "무한 동력★" under the power banks  # no beak mask, iced americano added
c, d = base(); screen(c, d, "생존 장보기 목록", bar=((200, 20, 20), (255, 110, 60)), deco=False)
emoji(c, "🛒", SX1 - 50, SY0 + 48, 60)
items = [("라면", "(종류별로 맛있게)"), ("보조배터리", "(AI한테 안 뺏기게)"),
         ("허니벌레칩", "(혹시 모르니까)"), ("아아", "(... 소듕해 ♥)")]
for i, (t, note) in enumerate(items):
    y = SY0 + 170 + i * 108
    d.rectangle((SX0 + 70, y - 28, SX0 + 126, y + 28), outline=INK, width=5)
    d.line((SX0 + 78, y, SX0 + 96, y + 20, SX0 + 134, y - 34), fill=RED, width=8)
    fi = font(JUA, 60); d.text((SX0 + 160, y), t, font=fi, fill=INK, anchor="lm")
    nx = SX0 + 160 + d.textlength(t, font=fi) + 18
    d.text((nx, y + 4), note, font=font(JUA, 38), fill=(230, 60, 150) if "♥" in note else (120, 120, 130), anchor="lm")
emoji(c, "✨", SX1 - 60, SY1 - 50, 50)
place(c, shop, 735, 1250, 450)
caption(d, ["AI 비서한테", "장보기 목록", "받아 왔습니다", "오늘부터", "준비하셔야 해요"], 30, 720, 450)
save(c, 6)

# 7. angry owl executive calls the team lead out
c = Image.new("RGB", (W, H), WALL); d = ImageDraw.Draw(c)
room = Image.open(os.path.join(SRC, "g6_stunned.png"))  # dumbfounded, not angry  # eagle glares/points at the team lead; others glare at the viewer
rh = round(room.height * W / room.width); room = room.resize((W, rh), Image.LANCZOS)
RY = 230; c.paste(room, (0, RY))
sc6 = W / 1536
# eagle: one bubble, tail down to the head seat
d.rounded_rectangle((110, 40, 970, 150), radius=36, fill="white", outline=INK, width=4)
d.polygon([(520, 148), (575, 148), (548, RY + 45)], fill="white", outline=INK); d.line((522, 148, 573, 148), fill="white", width=6)
d.text((540, 95), "황팀장, 이거 검토한 거 맞죠?", font=font(JUA, 54), fill=INK, anchor="mm")
# executives mutter to each other (no bubbles, tiny)
wf = font(GOWUN, 24); wc = (95, 95, 95)
d.text((40, RY + 70), "(소곤) ...아아가 좋긴 하지...", font=wf, fill=wc, anchor="lm")
d.text((660, RY + 58), "(소곤) 허니벌레칩은", font=wf, fill=wc, anchor="lm")
d.text((660, RY + 90), "어디서 사요?", font=wf, fill=wc, anchor="lm")
# team lead: tiny reply from the corner seat
rx0, ry0, rx1, ry1 = 700, RY + rh + 40, 1030, RY + rh + 140
d.rounded_rectangle((rx0, ry0, rx1, ry1), radius=30, fill="white", outline=INK, width=4)
d.polygon([(905, ry0 + 2), (955, ry0 + 2), (940, RY + rh - 60)], fill="white", outline=INK); d.line((907, ry0, 953, ry0), fill="white", width=6)
d.text(((rx0 + rx1) / 2, (ry0 + ry1) / 2), "...네.", font=font(JUA, 46), fill=(110, 110, 110), anchor="mm")
save(c, 7)
print("done")
