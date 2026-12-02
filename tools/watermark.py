"""Add a small handle mark to the bottom-right corner of a post image.

Usage: python3 watermark.py IN.png OUT.jpg [TEXT]
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageStat

src, out = sys.argv[1], sys.argv[2]
text = sys.argv[3] if len(sys.argv) > 3 else "@baepbaep_official"
FONT = "/home/claude/fonts/Gaegu-Bold.ttf"  # BAEPBAEP stamp font (OFL)

import os, urllib.request
if not os.path.exists(FONT):  # fresh workspace: fetch the stamp font (Gaegu, OFL)
    os.makedirs(os.path.dirname(FONT), exist_ok=True)
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/gaegu/Gaegu-Bold.ttf", FONT)

im = Image.open(src).convert("RGB")
W, H = im.size
size = max(20, round(W * 0.03))  # ~32px on 1080 wide (Gaegu runs small)
font = ImageFont.truetype(FONT, size)
margin = round(W * 0.03)

d = ImageDraw.Draw(im)
l, t, r, b = d.textbbox((0, 0), text, font=font)
tw, th = r - l, b - t
y = H - margin - th

# bottom-left blank corner by default; right corner only if the left one is busy
def busyness(x):
    p = im.crop((x - 12, y - 12, x + tw + 12, y + th + 12)).convert("L")
    return ImageStat.Stat(p).stddev[0]
x_right, x_left = W - margin - tw, margin
x = x_left if busyness(x_left) <= busyness(x_right) + 4 else x_right

# pick dark or light ink from the brightness behind the mark
patch = im.crop((x - 6, y - 6, x + tw + 6, y + th + 6)).convert("L")
light_bg = ImageStat.Stat(patch).mean[0] > 128
ink = (40, 38, 35, 120) if light_bg else (255, 255, 255, 150)

layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
ImageDraw.Draw(layer).text((x - l, y - t), text, font=font, fill=ink)
im = Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")
im.save(out, "JPEG", quality=92)
print(out, im.size)
