"""동화 트랙: 「다시 만나서 반가워」 캐러셀 8장 합성 (Canva 그림 + 글귀 + 도장)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = f"{ROOT}/assets/fairy_snow"
OUT = f"{ROOT}/posts/fairy_snow"
FONTS = "/home/claude/fonts"
W, H = 1080, 1350

TEXT = [
    ("첫눈 오는 날,\n친구가 생겼다", "dark", None),
    ("우리는 매일\n같이 노을을 봤다", "dark", None),
    ("친구는 차가웠지만\n이상하게 따뜻했다", "light", None),
    ("날이 따뜻해지는 게\n처음으로 싫었다", "dark", None),
    (None, "dark", None),
    ("친구가 남긴 걸\n하나씩 둥지로 옮겼다", "dark", None),
    ("겨울은 다시 올 거야", "dark", None),
    ("다시 만나서 반가워!", "dark", "코는 새로 구했어"),
]

TEXT_EN = [
    ("On the first snowy day,\nI made a friend.", "dark", None),
    ("Every evening,\nwe watched the sunset together.", "dark", None),
    ("My friend was cold,\nbut somehow warm.", "light", None),
    ("For the first time,\nI didn't want it to get warmer.", "dark", None),
    (None, "dark", None),
    ("I carried home\nwhat my friend left behind.", "dark", None),
    ("Winter will come again.", "dark", None),
    ("Nice to see you again!", "dark", "Got you a new nose."),
]
LANG = os.environ.get("LANG_OUT", "ko")
if LANG == "en":
    TEXT, OUT = TEXT_EN, f"{ROOT}/posts/fairy_snow_en"

TXT_FONT = ImageFont.truetype(f"{FONTS}/GowunDodum-Regular.ttf", 58 if LANG == "en" else 64)
STAMP_FONT = ImageFont.truetype(f"{FONTS}/Gaegu-Bold.ttf", 32)
SUB_FONT = ImageFont.truetype(f"{FONTS}/Gaegu-Bold.ttf", 50)
SUB_POS = (800, 455, 5)  # 8장 작은 글씨: 뱁뱁이 머리 위(가운데 x, y, 기울기) — 뱁뱁이가 하는 말처럼


def fit(im):
    im = im.convert("RGB")
    k = W / im.width
    im = im.resize((W, round(im.height * k)), Image.LANCZOS)
    if im.height < H:
        k = H / im.height
        im = im.resize((round(im.width * k), H), Image.LANCZOS)
        x = (im.width - W) // 2
        return im.crop((x, 0, x + W, H))
    y = (im.height - H) // 2
    return im.crop((0, y, W, y + H))


DX = {3: -75, 7: 105} if os.environ.get("LANG_OUT", "ko") != "en" else {3: -150, 7: 105}  # 달·단풍잎을 피해 글자를 옆으로


def text_layer(txt, mode, sub=None, dx=0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not txt:
        return layer
    d = ImageDraw.Draw(layer)
    bbox = d.multiline_textbbox((0, 0), txt, font=TXT_FONT, spacing=22, align="center")
    tw = bbox[2] - bbox[0]
    x, y = (W - tw) // 2 + dx, 90
    fill = (74, 58, 72) if mode == "dark" else (255, 252, 246)
    glow = (255, 255, 255, 235) if mode == "dark" else (40, 40, 90, 200)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    gd.multiline_text((x, y), txt, font=TXT_FONT, fill=glow, spacing=22, align="center",
                      stroke_width=10, stroke_fill=glow)
    g = g.filter(ImageFilter.GaussianBlur(9))
    layer.alpha_composite(g)
    d.multiline_text((x, y), txt, font=TXT_FONT, fill=fill, spacing=22, align="center")
    if sub:
        cx, cy, ang = SUB_POS
        sb = ImageDraw.Draw(layer).textbbox((0, 0), sub, font=SUB_FONT)
        tw2, th2 = sb[2] - sb[0] + 60, sb[3] - sb[1] + 60
        t = Image.new("RGBA", (tw2, th2), (0, 0, 0, 0))
        g2 = Image.new("RGBA", (tw2, th2), (0, 0, 0, 0))
        ImageDraw.Draw(g2).text((30 - sb[0], 30 - sb[1]), sub, font=SUB_FONT, fill=glow, stroke_width=8, stroke_fill=glow)
        t.alpha_composite(g2.filter(ImageFilter.GaussianBlur(7)))
        ImageDraw.Draw(t).text((30 - sb[0], 30 - sb[1]), sub, font=SUB_FONT, fill=fill)
        t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
        layer.alpha_composite(t, (cx - t.width // 2, cy - t.height // 2))
    return layer


def stamp(im, mode):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    col = (90, 70, 85, 150) if mode == "dark" else (255, 255, 255, 170)
    d.text((34, H - 64), "@baepbaep_official", font=STAMP_FONT, fill=col)
    im.alpha_composite(layer)


FILES = [f"s{i}.png" for i in range(1, 9)]
if os.environ.get("NINE") == "1":
    # 9장판: 6장 뒤에 여름(겨울은 다시 올 거야), 가을은 글 없이
    FILES = ["s1.png", "s2.png", "s3.png", "s4.png", "s5.png", "s6.png", "summer_butterfly.png", "s7.png", "s8.png"]
    TEXT = TEXT[:6] + [TEXT[6], (None, "dark", None), TEXT[7]]
    OUT = OUT.replace("fairy_snow", "fairy_snow9")
    DX = {3: DX.get(3, 0)}

os.makedirs(OUT, exist_ok=True)
for i, (txt, mode, sub) in enumerate(TEXT, 1):
    im = fit(Image.open(f"{SRC}/{FILES[i - 1]}")).convert("RGBA")
    im.alpha_composite(text_layer(txt, mode, sub, DX.get(i, 0)))
    stamp(im, mode)
    im.convert("RGB").save(f"{OUT}/{i:02d}.jpg", quality=92)
print("done")
