"""Five desk-neighbour villain birds as 64x64 pixel sprites, drawn in code (no AI images). All front views (two eyes), like Baepbaep."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
K = 8
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
BLK = hx('#000000')


def smooth(p, n=10):
    out = []
    for i in range(len(p)):
        a, b, c, d = (np.array(p[(i + j) % len(p)], float) for j in (-1, 0, 1, 2))
        for t in np.arange(n) / n:
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out


class S:
    def __init__(s):
        s.a = np.zeros((64, 64, 4), 'uint8')

    def mask(s, pts, curve=True):
        im = Image.new('L', (64 * K, 64 * K))
        ImageDraw.Draw(im).polygon([(x * K, y * K) for x, y in (smooth(pts) if curve else pts)], fill=255)
        return np.asarray(im).reshape(64, K, 64, K).mean((1, 3)) >= 128

    def blob(s, pts, col, line=True, clip=None, curve=True):
        m = s.mask(pts, curve)
        if clip is not None:
            m &= clip
        if line:
            p = np.pad(m, 1)
            o = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
            s.a[o & ~m] = BLK
        s.a[m] = hx(col)
        return m

    def ell(s, cx, cy, rx, ry, col, **k):
        t = np.linspace(0, 2 * np.pi, 40, endpoint=False)
        return s.blob([(cx + rx * np.cos(q), cy + ry * np.sin(q)) for q in t], col, curve=False, **k)

    def px(s, rows, x, y, pal):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.':
                    s.a[y + j, x + i] = hx(pal[ch])

    def feet(s, xs, y, col):
        for x in xs:                                    # leg + three front toes, outlined
            m = np.zeros((64, 64), bool)
            m[y:y + 3, x:x + 2] = 1
            for t in (-3, 0, 3):
                m[y + 3, x + t:x + t + 2] = 1
            m[y + 2, x - 2:x + 4] = 1
            p = np.pad(m, 1)
            o = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
            s.a[o & ~m] = BLK
            s.a[m] = hx(col)

    def im(s):
        return Image.fromarray(s.a)


def sym(p):
    """Right half of an outline (top to bottom) -> closed shape mirrored around x = 32."""
    return p + [(64 - x, y) for x, y in p[::-1] if x != 32]


def flip(p):
    return [(64 - x, y) for x, y in p]


def pair(s, rows, x, y, pal):
    """Eye/brow on the viewer's left at x, mirrored on the right."""
    s.px(rows, x, y, pal)
    s.px([r[::-1] for r in rows], 64 - x - len(rows[0]), y, pal)


def woodpecker():
    s, D, C, R, G = S(), '#2a2a30', '#f4f1e8', '#d83a2e', '#8a8a90'
    s.feet((23, 39), 58, G)
    s.blob([(27, 15), (27, 10), (30, 8), (37, 8), (35, 10), (38, 11), (37, 15)], R, curve=False)
    wing = [(46, 31), (51, 35), (53, 44), (50, 52), (45, 50)]
    for w in (wing, flip(wing)):
        s.blob(w, D)
    b = s.blob(sym([(32, 11), (41, 13), (46, 20), (47, 30), (49, 42), (45, 53), (36, 58)]), D)
    s.blob([(8, 0), (56, 0), (50, 19), (41, 18), (32, 21), (23, 18), (14, 19)], R, line=False, clip=b)
    for x in (24.5, 39.5):
        s.ell(x, 26, 8, 7.5, C, line=False, clip=b)
    s.ell(32, 47.5, 11.5, 10.5, C, line=False, clip=b)
    for x, y in ((48, 37), (50, 42), (48, 47)):
        s.px(['cc', 'cc'], x, y, {'c': C}); s.px(['cc', 'cc'], 62 - x, y, {'c': C})
    s.blob([(32, 24), (36, 27), (32, 40), (28, 27)], G, curve=False)
    pair(s, ['kk....', '.kkkk.', '...kkk', '......', '..kkk.', '..kkk.', '..kkk.'], 21, 20, {'k': '#000000'})
    return s.im()


def cuckoo():
    s, G, D, C, Y = S(), '#8f97a3', '#4a4f58', '#f0ead8', '#e8b830'
    s.feet((25, 37), 58, Y)
    s.blob([(38, 48), (45, 46), (58, 57), (55, 62), (46, 60), (38, 55)], D)
    for x, y in ((48, 54), (53, 58)):
        s.px(['cc', 'cc'], x, y, {'c': C})
    b = s.blob(sym([(32, 8), (40, 10), (44, 18), (43, 28), (46, 40), (43, 53), (35, 58)]), G)
    m = s.ell(32, 46, 11.5, 13, C, line=False, clip=b)
    ys, xs = np.nonzero(m)
    for y in (38, 42, 46, 50, 54):
        r = xs[ys == y]
        s.a[y, r.min() + 1:r.max()] = hx(D)
    wing = [(43, 31), (48, 36), (50, 46), (46, 55), (42, 47), (41, 38)]
    for w in (wing, flip(wing)):
        s.blob(w, D)
    s.blob([(32, 23), (36, 25.5), (32, 31), (28, 25.5)], D, curve=False)
    P = {'k': '#000000', 'y': Y, 'c': C}
    eye = ['kkkkkkkk', 'yccckkky', 'yccckkky', '.yyyyyy.']            # both pupils slide to the same side
    s.px(eye, 21, 18, P); s.px(eye, 35, 18, P)
    s.px(['kkkkkk'], 22, 15, P)
    s.px(['..kkkk.', 'kk....k'], 34, 12, P)                          # one brow up
    return s.im()


def penguin():
    s, N, C, O = S(), '#2b3142', '#f2efe6', '#f09a28'
    s.blob([(20, 57), (28, 56), (29, 61), (16, 61)], O)
    s.blob([(36, 56), (45, 57), (47, 61), (35, 61)], O)
    s.blob([(14, 32), (6, 33), (1, 27), (3, 24), (10, 26), (16, 26)], N)
    s.blob([(48, 27), (54, 26), (60, 23), (62, 26), (57, 33), (49, 34)], N)
    b = s.blob([(31, 9), (42, 12), (49, 22), (52, 36), (50, 49), (42, 57), (31, 58), (20, 57), (12, 49), (11, 36), (14, 22), (20, 12)], N)
    s.ell(22.5, 24, 8, 8, C, line=False, clip=b)
    s.ell(35.5, 24, 8, 8, C, line=False, clip=b)
    s.ell(30, 42.5, 15.5, 13.5, C, line=False, clip=b)
    s.blob([(29, 24.5), (34, 28), (28, 31), (22, 28)], O, curve=False)
    P = {'k': '#000000'}
    for x in (20, 35):
        s.px(['kkk', 'kkk', 'kkk'], x, 21, P)
    s.px(['..kk', 'kk..'], 19, 17, P)
    s.px(['kk..', '..kk'], 35, 17, P)
    return s.im()


def magpie():
    s, D, C, B, G = S(), '#1c1c22', '#f2f0ea', '#2f5fa8', '#7c828e'
    s.feet((24, 38), 58, G)
    s.blob([(38, 50), (46, 44), (58, 22), (62, 23), (60, 32), (50, 53), (42, 57)], D)
    s.blob([(47, 48), (53, 40), (59, 27), (59, 32), (53, 45), (48, 51)], B, line=False)
    b = s.blob(sym([(32, 8), (40, 10), (45, 18), (44, 28), (47, 40), (43, 53), (35, 58)]), D)
    s.ell(32, 48, 11.5, 10, C, line=False, clip=b)
    w = s.blob([(43, 32), (48, 36), (50, 46), (46, 54), (42, 47), (41, 38)], B)
    s.ell(44, 34, 6, 3.5, C, line=False, clip=w)
    w = s.blob([(20, 40), (12, 38), (7, 30), (9, 22), (14, 22), (18, 30), (23, 34)], B)      # wing up beside the beak: "just between us"
    s.ell(19, 38, 5, 4, C, line=False, clip=w)
    s.blob([(32, 23), (36.5, 26), (32, 32), (27.5, 26)], G, curve=False)
    eye = ['.cccccc.', 'cccccccc', 'ckkkcccc', 'ckkkcccc', 'ckkkcccc', '.cccccc.']            # both look toward the wing side
    P = {'k': '#000000', 'c': C}
    s.px(eye, 21, 16, P); s.px(eye, 35, 16, P)
    return s.im()


def goose():
    s, C, D, O = S(), '#f1ede2', '#d6d0c2', '#f08a24'
    s.feet((23, 39), 58, O)
    s.blob(sym([(32, 2), (39, 4), (42, 11), (40.5, 18), (38, 24), (38, 31), (46, 35), (52, 44), (49, 54), (39, 58)]), C)
    wing = [(46, 36), (53, 41), (56, 49), (52, 55), (46, 51), (43, 43)]
    for w in (wing, flip(wing)):
        s.blob(w, D)
    s.blob([(32, 14.5), (37, 16), (38, 19), (32, 21.5), (26, 19), (27, 16)], O)
    s.px(['k'], 30, 17, {'k': '#000000'}); s.px(['k'], 33, 17, {'k': '#000000'})             # nostrils
    pair(s, ['kkkkkk', 'dddddd', 'kkkkkk', '..kkk.'], 24, 7, {'k': '#000000', 'd': D})
    return s.im()


BIRDS = {'딱따구리': woodpecker, '뻐꾸기': cuckoo, '펭귄': penguin, '까치': magpie, '거위': goose}
FILES = {'딱따구리': 'v_woodpecker', '뻐꾸기': 'v_cuckoo', '펭귄': 'v_penguin', '까치': 'v_magpie', '거위': 'v_goose'}
if __name__ == '__main__':
    from rpg_select import BIRD
    here = os.path.dirname(os.path.abspath(__file__))
    z, sheet = 8, Image.new('RGB', (66 * 6, 66), (222, 226, 214))
    for i, (n, f) in enumerate(BIRDS.items()):
        im = f(); im.save(f'{here}/parts/{FILES[n]}.png')
        bb = im.getbbox(); print(n, 'h', bb[3] - bb[1], 'w', bb[2] - bb[0], 'colors', len(im.getcolors()) - 1)
        sheet.paste(im, (66 * i + 1, 1), im)
    sheet.paste(BIRD, (66 * 5 + 6, 63 - 43), BIRD)
    sheet = sheet.resize((sheet.width * z, sheet.height * z), 0)
    a = sheet.crop((0, 0, sheet.width // 2, sheet.height)); b = sheet.crop((sheet.width // 2, 0, sheet.width, sheet.height))
    o = Image.new('RGB', (a.width, a.height * 2)); o.paste(a, (0, 0)); o.paste(b, (0, a.height)); o.save('/home/claude/birds.png')
