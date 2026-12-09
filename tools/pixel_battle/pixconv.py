"""Convert an official (smooth) Baepbaep image to palette pixel art by block sampling."""
from PIL import Image
import numpy as np

def convert(path, target_w, thr=0.22, pad=8):
    a = np.asarray(Image.open(path).convert('RGB')).astype(float) / 255
    ys, xs = np.where(a.min(axis=2) < 0.9)
    crop = a[ys.min()-pad:ys.max()+pad, xs.min()-pad:xs.max()+pad]
    h, w, _ = crop.shape; s = w / target_w; th = int(round(h / s))
    out = Image.new('RGBA', (target_w, th), (0, 0, 0, 0)); px = out.load()
    for j in range(th):
        for i in range(target_w):
            blk = crop[int(j*s):int((j+1)*s), int(i*s):int((i+1)*s)]
            r, g, b = blk[..., 0], blk[..., 1], blk[..., 2]
            dark = ((r < .25) & (g < .25) & (b < .25)).mean()
            brown = ((r > .3) & (r < .55) & (g < .3) & (b < .2)).mean()
            pink = ((r > .8) & (g > .5) & (g < .75) & (b > .5) & (b < .75)).mean()
            cream = ((r > .95) & (g > .93) & (b > .75) & (b < .9)).mean()
            if dark > thr: px[i, j] = (0, 0, 0, 255)
            elif brown > .25: px[i, j] = (100, 52, 24, 255)
            elif cream > .4: px[i, j] = (254, 249, 216, 255)
            elif pink > .45 or (pink + cream) > .5: px[i, j] = (236, 161, 156, 255)
    return out
