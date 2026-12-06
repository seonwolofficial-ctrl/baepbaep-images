"""Cut the earphone 뱁뱁이 (assets/bob/earphones.png) into parts so each can move on its own.

Parts: body (with head, face, hair, earphones), left wing, right wing, left leg, right leg, tail.
Coordinates are in the cropped cut-out (cutout() at original scale, 692x595). Where a wing used to overlap
the body, the body is repainted and its outline redrawn, so a raised wing never leaves a second wing behind.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from cutout import cutout

SRC = "assets/bob/earphones.png"

PARTS = {
    # name: (polygon in cut-out coords, pivot)
    "wing_l": ([(0, 268), (47, 268), (47, 405), (0, 405)], (46, 292)),
    "wing_r": ([(432, 348), (470, 326), (503, 314), (526, 338), (548, 388), (546, 418), (522, 430), (500, 424), (490, 442), (452, 438), (432, 420)], (472, 336)),
    "leg_l": ([(130, 522), (240, 522), (240, 595), (130, 595)], (198, 522)),
    "leg_r": ([(320, 522), (420, 522), (420, 595), (320, 595)], (356, 522)),
    "tail": ([(482, 420), (692, 420), (692, 512), (482, 512)], (478, 468)),
}
# body outline under the right wing, redrawn after the wing is lifted off
L_EDGE = [(57, 266), (52, 300), (50, 340), (53, 380), (60, 408)]
R_EDGE = [(501, 300), (499, 330), (494, 362), (487, 392), (478, 418), (468, 440), (458, 455)]

def build(scale_to=None):
    im = cutout(SRC)
    base = np.asarray(im).copy()
    layers = {}
    for name, (poly, piv) in PARTS.items():
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255)
        mk = np.asarray(m) > 0
        part = np.zeros_like(base); part[mk] = base[mk]
        layers[name] = (Image.fromarray(part, "RGBA"), piv)
        if name == "wing_r":
            body_pink = tuple(int(v) for v in base[200, 300, :3])
            fillmask = mk & (base[..., 3] > 0)
            # repaint only inside the body (left of the old outline); outside becomes transparent
            inner = Image.new("L", im.size, 0); ImageDraw.Draw(inner).polygon(R_EDGE + [(300, 455), (300, 300)], fill=255)
            ImageDraw.Draw(inner).line(R_EDGE, fill=255, width=4)
            inner = np.asarray(inner) > 0
            base[fillmask & inner] = body_pink + (255,)
            base[fillmask & ~inner] = 0
        else:
            base[mk] = 0
    body = Image.fromarray(base, "RGBA")
    for edge in (L_EDGE, R_EDGE):
        ImageDraw.Draw(body).line(edge, fill=(0, 0, 0, 255), width=11, joint="curve")
        for p in (edge[0], edge[-1]):
            ImageDraw.Draw(body).ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=(0, 0, 0, 255))
    return body, layers, im.size

if __name__ == "__main__":
    body, layers, size = build()
    out = Image.new("RGBA", size, (255, 255, 255, 255))
    for n in ("tail", "leg_l", "leg_r"): out.alpha_composite(layers[n][0])
    out.alpha_composite(body)
    for n in ("wing_l", "wing_r"): out.alpha_composite(layers[n][0])
    out.convert("RGB").save("/home/claude/bob/rig_rest.png")
    b2 = Image.new("RGBA", size, (255, 255, 255, 255)); b2.alpha_composite(body); b2.convert("RGB").save("/home/claude/bob/rig_body.png")
