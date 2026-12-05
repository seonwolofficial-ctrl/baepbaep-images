"""Enlarged contact sheet for the wing count check: python3 tools/wing_check.py DIR OUT.jpg
Look at every tile: exactly two wings. A wing holding a prop must be the side wing itself, not an extra one."""
import sys, glob, os
from PIL import Image, ImageDraw
fs = sorted(glob.glob(os.path.join(sys.argv[1], "*.png"))); S = 560; cols = 5
sh = Image.new("RGB", (S * cols, (S + 26) * ((len(fs) + cols - 1) // cols)), "white"); d = ImageDraw.Draw(sh)
for k, f in enumerate(fs):
    im = Image.open(f).convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im)
    box = bg.convert("RGB").point(lambda v: 255 - v).getbbox() or (0, 0) + im.size
    pad = 30; box = (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))
    t = bg.convert("RGB").crop(box); t.thumbnail((S, S))
    x, y = (k % cols) * S, (k // cols) * (S + 26); sh.paste(t, (x + (S - t.width) // 2, y + 26 + (S - t.height) // 2)); d.text((x + 6, y + 6), os.path.basename(f), fill="black")
sh.save(sys.argv[2], quality=90)
