"""진골 평상복 그림: 옷(아랫부분)을 몸통보다 넓게 키운다. 머리(몸통)가 옷보다 커 보이던 문제."""
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
SRC, DST = sys.argv[1], sys.argv[2]; SX = float(sys.argv[3]) if len(sys.argv) > 3 else 1.24; SY = float(sys.argv[4]) if len(sys.argv) > 4 else 1.12
im = Image.open(SRC).convert("RGBA"); a = np.array(im).astype(int)
H, W = a.shape[:2]
r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
pink = (abs(r - 0xEC) < 34) & (abs(g - 0xA1) < 34) & (abs(b - 0x9C) < 34) & (al > 200)
pinkish = (r > 200) & (abs(g - 0xA1) < 45) & (abs(b - 0x9C) < 45)
grey = (abs(r - g) < 30) & (abs(g - b) < 30) & (r < 235)
rr = np.maximum(r, 1)
pinkline = (abs(g / rr - 0.68) < 0.09) & (abs(b / rr - 0.66) < 0.10)
cream = (r > 240) & (g > 235) & (b < 236) & (b > 180)
robe = ndi.binary_opening((al > 200) & ~pinkish & ~grey & ~pinkline & ~cream, iterations=2)
PINK = tuple(int(np.median(a[..., c][pink])) for c in range(3)) + (255,)
CREAM = tuple(int(np.median(a[..., c][cream & (al > 200)])) for c in range(3)) + (255,)
pts = []
for y in range(330, 440, 4):
    xs = np.where(pink[y])[0]; pts += [(xs.min(), y), (xs.max(), y)]
P = np.array(pts, float)
A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]; sol = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]
cx, cy = sol[0], sol[1]; R = np.sqrt(sol[2] + cx * cx + cy * cy); RO = R + 6
yy, xx = np.mgrid[0:H, 0:W]; rad = np.hypot(xx - cx, yy - cy)
Y0 = 500
top = np.full(W, -1)
for x in range(W):
    ys = np.where(robe[Y0:, x])[0]
    if len(ys): top[x] = Y0 + ys[0] - 17
valid = np.where(top >= 0)[0]
top = np.interp(np.arange(W), valid, top[valid]).round().astype(int)       # columns outside the robe take the nearest edge value
top = ndi.minimum_filter1d(top, 5)
low = yy >= top[None, :]
lower = a.copy(); lower[~low] = 0
lower[low & (yy < top[None, :] + 14) & (pinkish | cream) & ~grey] = 0     # body colour carried above the robe line stays behind
upper = a.copy(); upper[low] = 0
# underlay: the body continues under the robe (belly colour carried straight down)
under = np.zeros_like(a)
inside = low & (rad <= RO)
src_y = np.clip(top - 4, 0, H - 1)
colour_above = a[src_y, np.arange(W)]                                       # (W, 4)
is_cream = (colour_above[:, 0] > 240) & (colour_above[:, 1] > 235) & (colour_above[:, 2] < 236)
under[inside] = PINK
under[inside & is_cream[None, :]] = CREAM
lay = Image.new("L", (W * 3, H * 3), 0)
ImageDraw.Draw(lay).ellipse([3 * (cx - RO - 5), 3 * (cy - RO - 5), 3 * (cx + RO + 5), 3 * (cy + RO + 5)], outline=255, width=30)
k = np.array(lay.resize((W, H), Image.LANCZOS)).astype(float) / 255 * low
for c in range(3): under[..., c] = (under[..., c] * (1 - k)).round()
under[..., 3] = np.maximum(under[..., 3], (k * 255).round())
# scale the robe part
ya = int(top[valid].min())
L = Image.fromarray(np.clip(lower, 0, 255).astype(np.uint8), "RGBA")
PAD, UP = 140, 18                                                          # wider canvas for the tail; robe sits a little higher so no gap opens at the collar
# output x = PAD + cx + (x - cx) * SX, output y = ya - UP + (y - ya) * SY
L = L.transform((W + 2 * PAD, H + 60), Image.AFFINE, (1 / SX, 0, cx - (PAD + cx) / SX, 0, 1 / SY, ya - (ya - UP) / SY), Image.BICUBIC)
res = Image.new("RGBA", (W + 2 * PAD, H + 60), (0, 0, 0, 0))
res.alpha_composite(Image.fromarray(np.clip(under, 0, 255).astype(np.uint8), "RGBA"), (PAD, 0))
res.alpha_composite(Image.fromarray(np.clip(upper, 0, 255).astype(np.uint8), "RGBA"), (PAD, 0))
res.alpha_composite(L)
res.save(DST)
