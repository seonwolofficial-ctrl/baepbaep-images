"""Episode 2: Lord of the Rings new film. Dark theater look, characters cut from the raw white render."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

RAW, OUT = "elf_raw3.png", "ep02_lotr.png"
B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
M = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
W, H = 1080, 1350

raw = Image.open(RAW).convert("RGB")
scale = W / raw.width
raw = raw.resize((W, round(raw.height * scale)), Image.LANCZOS)
top = 260
raw = raw.crop((0, top, W, top + H))
a = np.asarray(raw).astype(int)

# background = near-white region connected to the border
white = (a.min(axis=2) > 235)
lab, n = ndimage.label(white)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border))
fg = ~bg
fg = ndimage.binary_opening(fg, iterations=1)
# drop the faint grey floor shadows (low saturation, light) that sit under the feet
alpha = Image.fromarray((fg * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))
chars = raw.convert("RGBA"); chars.putalpha(alpha)

# dark theater background
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.62) / (H * 0.7)) ** 2)
base = np.clip(28 - r * 26, 0, 255)
bgimg = np.stack([base * 0.9, base * 0.9, base * 1.1], axis=2)
canvas = Image.fromarray(bgimg.astype("uint8")).convert("RGBA")

def glow(cx, cy, rad, color, strength):
    g = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * rad ** 2)))[..., None] * strength
    layer = (np.array(color)[None, None, :] * g)
    return Image.fromarray(np.clip(layer, 0, 255).astype("uint8")).convert("RGBA")

for (cx, cy, rad, col, s) in [(300, 880, 260, (235, 225, 200), 0.55), (840, 1000, 230, (255, 190, 120), 0.6)]:
    canvas = Image.fromarray(np.clip(np.asarray(canvas).astype(int) + np.asarray(glow(cx, cy, rad, col, s)).astype(int), 0, 255).astype("uint8"))

# soft rim light around the characters
rim = alpha.filter(ImageFilter.GaussianBlur(14))
rim_layer = Image.new("RGBA", (W, H), (255, 236, 200, 0)); rim_layer.putalpha(rim.point(lambda v: int(v * 0.45)))
canvas.alpha_composite(rim_layer)
canvas.alpha_composite(chars)

d = ImageDraw.Draw(canvas)
d.text((W / 2, 150), "반지의 제왕 신작 개봉까지 1년 남음", font=ImageFont.truetype(M, 46), fill=(235, 230, 220), anchor="mm")
d.text((W / 2, 260), "나 벌써 엘프 됨", font=ImageFont.truetype(B, 96), fill=(255, 255, 255), anchor="mm")
d.text((835, 690), "(활은 문방구에서 삼)", font=ImageFont.truetype(M, 34), fill=(250, 225, 190), anchor="mm")
canvas.convert("RGB").save(OUT)
print(OUT)
