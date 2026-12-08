"""진골 평상복 그림: 머리 옆에 귀처럼 돋은 날개 조각을 지우고 몸 윤곽선을 이어 그린다(소매 속 날개 두 개만 남김)."""
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
SRC, DST = sys.argv[1], sys.argv[2]
a = np.array(Image.open(SRC).convert("RGBA")).astype(int)
H, W = a.shape[:2]
r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
pink = (abs(r - 0xEC) < 34) & (abs(g - 0xA1) < 34) & (abs(b - 0x9C) < 34) & (al > 200)
pinkish = (r > 200) & (abs(g - 0xA1) < 45) & (abs(b - 0x9C) < 45)
grey = (abs(r - g) < 30) & (abs(g - b) < 30) & (r < 235)
rr = np.maximum(r, 1)
pinkline = (abs(g / rr - 0.68) < 0.09) & (abs(b / rr - 0.66) < 0.10)
cream = (r > 240) & (g > 235) & (b < 236) & (b > 180)
robe = (al > 200) & ~pinkish & ~grey & ~pinkline & ~cream
robe = ndi.binary_opening(robe, iterations=2)
PINK = tuple(int(np.median(a[..., c][pink])) for c in range(3)) + (255,)
pts = []
for y in range(330, 440, 4):
    xs = np.where(pink[y])[0]; pts += [(xs.min(), y), (xs.max(), y)]
P = np.array(pts, float)
A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]; sol = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]
cx, cy = sol[0], sol[1]; R = np.sqrt(sol[2] + cx * cx + cy * cy); RO = R + 6
yy, xx = np.mgrid[0:H, 0:W]; rad = np.hypot(xx - cx, yy - cy)
Y0, Y1 = 440, 622
# per column: where the robe starts (minus its outline)
top = np.full(W, Y1)
for x in range(W):
    ys = np.where(robe[Y0:Y1, x])[0]
    if len(ys): top[x] = Y0 + ys[0] - 14
top = ndi.minimum_filter1d(top, 33)
above = (yy > Y0) & (yy < top[None, :]) & (abs(xx - cx) > R - 95) & (abs(xx - cx) < R + 115)
out = a.copy()
out[above & (rad > RO + 4)] = 0                                            # the ear-like flap
inner = above & ~cream & (rad <= RO + 4) & (rad > R - 80)
out[inner] = PINK                                                          # its line drawn over the body
out[above & (rad <= RO) & (out[..., 3] < 250)] = PINK
lay = Image.new("L", (W * 3, H * 3), 0)
ImageDraw.Draw(lay).ellipse([3 * (cx - RO - 5), 3 * (cy - RO - 5), 3 * (cx + RO + 5), 3 * (cy + RO + 5)], outline=255, width=30)
arc_rows = (yy > Y0 - 6) & (yy < top[None, :] + 8) & (abs(xx - cx) > R - 95)
k = np.array(lay.resize((W, H), Image.LANCZOS)).astype(float) / 255 * arc_rows
for c in range(3): out[..., c] = (out[..., c] * (1 - k)).round()
out[..., 3] = np.maximum(out[..., 3], (k * 255).round())
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA").save(DST)
