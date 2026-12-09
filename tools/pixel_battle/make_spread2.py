"""Spread (squashed onto the floor) Baepbaep, back-right 3/4, same scale as the battle sprite."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from pixconv import convert

src = np.asarray(Image.open('/home/claude/ref/back34_right.png').convert('RGB')).astype(float) / 255
H, W, _ = src.shape
sil = nd.binary_fill_holes(src.min(axis=2) < 0.9)
ys, xs = np.where(sil); X0, X1 = xs.min(), xs.max()
scale = ((X1 - X0) + 16) / 58                      # same as battle sprite conversion
legs = np.zeros_like(sil); legs[697:, int(W * 0.42):] = True
src = src.copy(); src[legs] = 1.0; sil &= ~legs
ys, xs = np.where(sil); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
crop = src[y0:y1 + 1, x0:x1 + 1]
ch, cw = crop.shape[:2]
SX, SY = 1.06, 0.78
nw, nh = int(cw * SX), int(ch * SY)
img = Image.fromarray((crop * 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)
out = Image.new('RGB', (nw + 80, nh + 80), (255, 255, 255)); out.paste(img, (40, 40))
out.save('spread2_smooth.png')
p = convert('spread2_smooth.png', int(round((nw + 16) / scale)))
p.save('spread2_px.png'); print(p.size)
