"""Shared cut-out for character art drawn on white paper.

Removes only the paper that is connected to the image border (so the cream belly, white props and
white eyes stay), and gives the 3px edge band a soft alpha with the white taken out of it.
Without that, a light fringe and loose specks show up when the bird sits on a dark or coloured card.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def cutout(path, size=None):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    rgb = np.asarray(bg.convert("RGB")).astype(np.float32)
    mn, mx = rgb.min(axis=2), rgb.max(axis=2)
    paper = mn >= 232
    lab, n = ndi.label(paper)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    outside = np.isin(lab, border[border > 0])
    src_a = np.asarray(im)[..., 3]
    outside |= (src_a < 20) & paper                    # paper already transparent in the source, even when enclosed (e.g. gap between tail and a held prop)
    alpha = np.where(outside, 0.0, 1.0).astype(np.float32)
    band = ndi.binary_dilation(outside, iterations=3) & ~outside
    grey = band & (mx - mn < 40)                      # anti-aliased black line over white paper
    a = np.clip((232.0 - mn) / (232.0 - 40.0), 0.0, 1.0)
    alpha[grey] = a[grey]
    out = rgb.copy()
    aa = np.clip(alpha, 0.05, 1.0)[..., None]
    out[grey] = np.clip((rgb[grey] - (1 - aa[grey]) * 255.0) / aa[grey], 0, 255)   # take the white back out
    # loose specks: tiny opaque islands sitting alone in the outside paper
    solid = alpha > 0.5
    lab2, n2 = ndi.label(solid, structure=np.ones((3, 3)))
    if n2 > 1:
        sizes = ndi.sum(solid, lab2, range(1, n2 + 1))
        alpha[np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s < 12])] = 0
    res = Image.fromarray(np.dstack([out, alpha * 255]).astype(np.uint8), "RGBA")
    res = res.crop(res.getbbox())
    if size:
        s = size / max(res.width, res.height)
        res = res.resize((round(res.width * s), round(res.height * s)), Image.LANCZOS)
    return res
