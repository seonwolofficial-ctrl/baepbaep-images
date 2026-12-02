"""Two-panel 'then vs now' meme layout (year badge + caption box per panel).

Usage: python3 meme_then_now.py top.png bottom.png "2000" "top caption" "2026" "bottom caption" out.png
Captions may contain '|' for a line break.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

top, bot, y1, c1, y2, c2, out = sys.argv[1:8]
R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
M = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
W, H = 1080, 1350
PH = (H - 4) // 2  # two panels + 4px divider

canvas = Image.new("RGB", (W, H), "white")

def panel(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    ch = round(w * PH / W)
    y0 = max(0, (h - ch) // 2)
    return im.crop((0, y0, w, y0 + ch)).resize((W, PH), Image.LANCZOS)

canvas.paste(panel(top), (0, 0))
canvas.paste(panel(bot), (0, PH + 4))
d = ImageDraw.Draw(canvas)
d.rectangle((0, PH, W, PH + 3), fill="black")

def badge(text, y):
    f = ImageFont.truetype(R, 66)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    pw, ph = 34, 18
    x1 = W - 40; x0 = x1 - (r - l) - 2 * pw
    d.rounded_rectangle((x0, y, x1, y + (b - t) + 2 * ph), radius=16, fill="black")
    d.text((x0 + pw - l, y + ph - t), text, font=f, fill="white")

def caption(text, bottom):
    lines = text.split("|")
    f = ImageFont.truetype(M, 52)
    lh = 70
    widths = [d.textlength(s, font=f) for s in lines]
    bw = max(widths) + 2 * 32
    bh = lh * len(lines) + 2 * 18
    x0 = (W - bw) / 2; y0 = bottom - bh
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=14, fill="black")
    for i, s in enumerate(lines):
        d.text((W / 2, y0 + 18 + lh * i + lh / 2), s, font=f, fill="white", anchor="mm")

badge(y1, 36)
badge(y2, PH + 4 + 36)
caption(c1, PH - 40)
caption(c2, H - 40)
canvas.save(out)
print(out)
