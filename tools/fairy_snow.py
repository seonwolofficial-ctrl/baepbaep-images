"""동화 트랙: 「다시 만나서 반가워」 캐러셀 8장 합성 (Canva 그림 + 글귀 + 도장)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = f"{ROOT}/assets/fairy_snow"
OUT = f"{ROOT}/posts/fairy_snow"
FONTS = "/home/claude/fonts"
W, H = 1080, 1350

TEXT = [
    ("첫눈 오는 날,\n친구가 생겼다", "dark"),
    ("우리는 매일\n같이 노을을 봤다", "dark"),
    ("친구는 차가웠지만\n이상하게 따뜻했다", "light"),
    ("날이 조금씩\n따뜻해졌다", "dark"),
    ("봄이 왔다", "dark"),
    ("친구가 남긴 걸\n하나씩 둥지로 옮겼다", "dark"),
    ("그렇게 계절이 지났다", "dark"),
    ("다시 만나서 반가워", "dark"),
]

TXT_FONT = ImageFont.truetype(f"{FONTS}/GowunDodum-Regular.ttf", 64)
STAMP_FONT = ImageFont.truetype(f"{FONTS}/Gaegu-Bold.ttf", 32)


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


def text_layer(txt, mode):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    bbox = d.multiline_textbbox((0, 0), txt, font=TXT_FONT, spacing=22, align="center")
    tw = bbox[2] - bbox[0]
    x, y = (W - tw) // 2, 90
    fill = (74, 58, 72) if mode == "dark" else (255, 252, 246)
    glow = (255, 255, 255, 235) if mode == "dark" else (40, 40, 90, 200)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    gd.multiline_text((x, y), txt, font=TXT_FONT, fill=glow, spacing=22, align="center",
                      stroke_width=10, stroke_fill=glow)
    g = g.filter(ImageFilter.GaussianBlur(9))
    layer.alpha_composite(g)
    d.multiline_text((x, y), txt, font=TXT_FONT, fill=fill, spacing=22, align="center")
    return layer


def stamp(im, mode):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    col = (90, 70, 85, 150) if mode == "dark" else (255, 255, 255, 170)
    d.text((34, H - 64), "@baepbaep_official", font=STAMP_FONT, fill=col)
    im.alpha_composite(layer)


os.makedirs(OUT, exist_ok=True)
for i, (txt, mode) in enumerate(TEXT, 1):
    im = fit(Image.open(f"{SRC}/s{i}.png")).convert("RGBA")
    im.alpha_composite(text_layer(txt, mode))
    stamp(im, mode)
    im.convert("RGB").save(f"{OUT}/{i:02d}.jpg", quality=92)
print("done")
