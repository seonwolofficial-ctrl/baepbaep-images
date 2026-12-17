"""Santa Baepbaep sprites for the gift-cart reel. All code, no AI images:
- bird: official side view (assets/turnaround/dir_side_left.png) converted with pixconv, beak fixed,
  head hairs tucked under a code-drawn Santa hat (exception for this episode only), legs drawn per walk frame.
- cart, gift boxes, ant: letter grids / shapes."""
import os
from PIL import Image, ImageDraw
import pixconv
from compose import fill_holes, HERE

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BLACK = (0, 0, 0, 255)
PINK = (236, 161, 156, 255)
BROWN = (100, 52, 24, 255)
RED = (214, 40, 40, 255)
RED_D = (150, 24, 32, 255)
WHITE = (255, 255, 255, 255)
SNOWW = (232, 240, 248, 255)
CLEAR = (0, 0, 0, 0)

PAD_T, PAD_R = 12, 8          # room for the hat above the head and its tip behind


def _base():
    im = pixconv.convert(os.path.join(ROOT, 'assets/turnaround/dir_side_left.png'), 40)
    px = im.load()
    for y in range(0, 5):                      # head hairs: hidden inside the hat
        for x in range(im.width):
            px[x, y] = CLEAR
    for y in range(30, im.height):             # converted legs: redrawn per frame
        for x in range(im.width):
            px[x, y] = CLEAR
    # beak: small closed brown diamond pointing left, no split line (03 doc, 2026-12-11)
    for (x, y), c in {(0, 15): CLEAR, (1, 15): BLACK, (2, 15): BROWN, (3, 15): BLACK,
                      (0, 16): BLACK, (1, 16): BROWN, (2, 16): BROWN, (3, 16): BLACK,
                      (0, 17): CLEAR, (1, 17): BLACK, (2, 17): BROWN, (3, 17): BLACK}.items():
        px[x, y] = c
    # close row 4-5 top outline (hair removal left a gap)
    for x in range(10, 22):
        if px[x, 5] == CLEAR:
            px[x, 5] = BLACK
    im = fill_holes(im, PINK[:3])
    out = Image.new('RGBA', (im.width + PAD_R, im.height + PAD_T + 4), CLEAR)
    out.alpha_composite(im, (0, PAD_T))
    return out


def _hat(d, ox, oy):
    """Santa hat on the head top (head spans x 8..24 at sprite row 6). Tip flops backwards (right)."""
    y = oy
    # cone: polygon from band (x 8..25, y 6) up to tip at (31, -9) relative to body rows
    cone = [(ox + 9, y + 6), (ox + 14, y - 2), (ox + 21, y - 7), (ox + 29, y - 9), (ox + 31, y - 6),
            (ox + 27, y - 3), (ox + 25, y + 6)]
    d.polygon(cone, fill=RED, outline=BLACK)
    d.line([(ox + 15, y - 1), (ox + 22, y - 5)], fill=RED_D)              # fold shade
    d.rectangle([ox + 7, y + 4, ox + 26, y + 8], fill=WHITE, outline=BLACK)  # fur band
    d.point([(ox + 11, y + 6), (ox + 16, y + 6), (ox + 21, y + 6)], fill=SNOWW)
    d.ellipse([ox + 29, y - 11, ox + 35, y - 5], fill=WHITE, outline=BLACK)  # pompom


BASE = _base()


def bird(frame=0, walking=True, hat=True):
    """frame: walk cycle step. Returns RGBA sprite (48 x 50). Feet line at y = 30 + PAD_T + 3."""
    im = BASE.copy()
    d = ImageDraw.Draw(im)
    if hat:
        _hat(d, 0, PAD_T)
    ph = (frame // 4) % 2 if walking else 0
    top = 30 + PAD_T
    # two short legs; toes point left (facing direction); alternate stride
    for lx, fwd in ((13, ph == 0), (18, ph == 1)):
        x = lx - (1 if fwd else -1) if walking else lx
        d.line([(lx, top), (x, top + 2)], fill=BLACK)
        d.line([(x - 2, top + 3), (x + 1, top + 3)], fill=BLACK)          # 3 front toes as a short bar
        d.point((x - 2, top + 2), fill=BLACK)
    return im


def bird_static():
    return bird(0, walking=False)


# ---------------- gift boxes ----------------
GIFTS = [  # (box color, ribbon color)
    ((32, 150, 150), (250, 214, 64)),    # 1 stocks: teal + gold (blue+gold read as a flag)
    ((250, 196, 40), (214, 40, 40)),     # 2 lotto: gold + red
    ((64, 172, 88), (255, 255, 255)),    # 3 health: green + white
    ((240, 120, 160), (255, 255, 255)),  # 4 love: pink + white
    ((255, 255, 255), (214, 40, 40)),    # 5 marriage: white + red
    ((138, 80, 200), (250, 214, 64)),    # 6 youth: purple + gold
    ((232, 96, 40), (64, 172, 88)),      # 7 long life: orange + green
]


def gift(i, w, h):
    """Box with lid, ribbon cross and bow. w x h is the body+lid size; bow adds 4 rows on top."""
    body, rib = GIFTS[i]
    im = Image.new('RGBA', (w + 2, h + 5), CLEAR)
    d = ImageDraw.Draw(im)
    lid = max(4, h // 5)
    d.rectangle([1, 4 + lid, w, h + 4], fill=body + (255,), outline=BLACK)             # body
    d.rectangle([0, 4, w + 1, 4 + lid], fill=body + (255,), outline=BLACK)             # lid
    shade = tuple(int(c * 0.78) for c in body) + (255,)
    d.line([(2, 5 + lid), (w - 1, 5 + lid)], fill=shade)                                # lid shadow
    cx = w // 2 + 1
    rw = max(1, w // 10)
    d.rectangle([cx - rw, 5, cx + rw, h + 3], fill=rib + (255,))                         # vertical ribbon
    if h > 16:
        my = 4 + lid + (h - lid) // 2
        d.rectangle([2, my - rw + 1, w - 1, my + rw - 1], fill=rib + (255,))             # horizontal ribbon
    # bow
    d.polygon([(cx, 4), (cx - 5, 0), (cx - 6, 3), (cx - 1, 5)], fill=rib + (255,), outline=BLACK)
    d.polygon([(cx + 1, 4), (cx + 6, 0), (cx + 7, 3), (cx + 2, 5)], fill=rib + (255,), outline=BLACK)
    d.rectangle([cx - 1, 3, cx + 2, 5], fill=rib + (255,), outline=BLACK)
    return im


ANT = ['#..........',
       '.#.........',
       '.###.##.###.',
       '.###.##.####',
       '..#.#..#.#..',
       '.#..#..#..#.']


def ant():
    im = Image.new('RGBA', (12, 6), CLEAR)
    px = im.load()
    for y, row in enumerate(ANT):
        for x, ch in enumerate(row):
            if ch == '#':
                px[x, y] = BLACK
    return im


# ---------------- hand cart ----------------
WOOD = (176, 112, 56, 255)
WOOD_D = (120, 72, 32, 255)


def wheel(d, cx, cy, r, step):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WOOD_D, outline=BLACK)
    d.ellipse([cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2], fill=WOOD, outline=BLACK)
    import math
    for k in range(4):                     # 4 spokes; step rotates by 22.5 degrees
        a = math.radians(k * 45 + step * 22.5)
        d.line([(cx, cy), (cx + round((r - 2) * math.cos(a)), cy + round((r - 2) * math.sin(a)))], fill=BLACK)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=BLACK)


def cart_bed(d, x0, y0, x1, step=0):
    """Flat wooden bed from x0..x1 at top y0 with two wheels and a pull handle to the left."""
    d.rectangle([x0, y0, x1, y0 + 6], fill=WOOD, outline=BLACK)
    for x in range(x0 + 10, x1, 14):
        d.line([(x, y0 + 1), (x, y0 + 5)], fill=WOOD_D)
    d.rectangle([x0 - 2, y0 - 8, x0 + 2, y0 + 1], fill=WOOD, outline=BLACK)      # front post
    d.rectangle([x1 - 2, y0 - 8, x1 + 2, y0 + 1], fill=WOOD, outline=BLACK)      # back post
    # handle: shaft going left and down a little
    d.line([(x0, y0 + 3), (x0 - 22, y0 + 8)], fill=BLACK, width=3)
    d.line([(x0, y0 + 3), (x0 - 22, y0 + 8)], fill=WOOD)
    wheel(d, x0 + 22, y0 + 15, 11, step)
    wheel(d, x1 - 22, y0 + 15, 11, step)
    return (x0 - 22, y0 + 8)   # handle end (rope point)



def flopped():
    """Exhausted bird: official emote 10 「출근 싫어」 (melted flat, closed eyes) code-converted to dots.
    Fixes: beak back to a closed brown diamond, the two head hairs separated."""
    im = pixconv.convert(os.path.join(ROOT, 'assets/emotes/emo_10.png'), 50)
    px = im.load()
    for y in (0, 1):
        for x in range(im.width):
            px[x, y] = CLEAR
    for x, y in [(21, 1), (20, 0), (23, 1), (24, 0)]:
        px[x, y] = BLACK
    for (x, y), c in {(18, 12): BLACK, (19, 12): BROWN, (20, 12): BROWN, (21, 12): BLACK,
                      (18, 13): BLACK, (19, 13): BROWN, (20, 13): BROWN, (21, 13): BLACK,
                      (19, 14): BLACK, (20, 14): BLACK}.items():
        px[x, y] = c
    return fill_holes(im, PINK[:3])
