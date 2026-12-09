"""Battle screen draft: Baepbaep vs stork team lead (overtime order).
Native canvas 216x270, upscaled x5 nearest to 1080x1350."""
from PIL import Image, ImageDraw, ImageFont, ImageOps
from collections import deque
import sys

import os
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'parts') + '/'
F = os.path.join(HERE, 'fonts') + '/'  # Galmuri11/9/11-Bold, Gaegu-Bold (see README)
BLACK, WHITE, BG = (0, 0, 0), (255, 255, 255), (248, 248, 248)
PINK = (236, 161, 156)
GRAY = (168, 168, 168)
SHADOW = (208, 208, 208)


def fill_holes(im, color):
    """Transparent pixels not reachable from the edge become `color`."""
    w, h = im.size
    px = im.load()
    seen = set()
    q = deque([(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)])
    while q:
        x, y = q.popleft()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h) or px[x, y][3] > 0:
            continue
        seen.add((x, y))
        q.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0 and (x, y) not in seen:
                px[x, y] = color + (255,)
    return im


def bird_sprite():
    # code-converted from the official 8-direction sheet (dir_back34_right.png), no AI
    im = Image.open(D + 'conv_fixed.png').convert('RGBA')
    canvas = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    canvas.alpha_composite(im, (3, 6))
    return fill_holes(canvas, PINK)


def stork_sprite():
    im = Image.open(D + '5bb0_0.png').convert('RGBA')
    im = fill_holes(im, WHITE)
    return ImageOps.mirror(im)


def box(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=BLACK)
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], outline=BLACK)


def bar(d, x, y, w, ratio, color):
    d.rectangle([x, y, x + w, y + 4], fill=WHITE, outline=BLACK)
    if ratio > 0:
        d.rectangle([x + 1, y + 1, x + 1 + max(1, int((w - 2) * ratio)), y + 3], fill=color)


def text(d, xy, s, font, fill=BLACK):
    d.text(xy, s, font=font, fill=fill)


def main(out_prefix):
    f11 = ImageFont.truetype(F + 'Galmuri11.ttf', 12)
    f9 = ImageFont.truetype(F + 'Galmuri9.ttf', 10)
    W, H = 216, 270
    c = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(c)
    d.fontmode = '1'  # no anti-aliasing: crisp pixel text

    # --- opponent (top right) ---
    st = stork_sprite()
    sx, sy = 150, 12
    d.ellipse([sx + 2, sy + 68, sx + 46, sy + 76], fill=SHADOW)
    c.paste(st, (sx, sy), st)
    # glasses glint: find the lens ring and add 2 white pixels inside top-left
    # (lens located by inspection, see notes)
    for gx, gy in GLINT:
        c.putpixel((sx + gx, sy + gy), WHITE)

    # opponent info (top left)
    text(d, (10, 12), '황새 팀장', f11)
    text(d, (92, 14), 'Lv.76', f9)
    text(d, (10, 29), '인내심', f9)
    bar(d, 44, 31, 70, 38 / 85, (240, 200, 32))
    text(d, (82, 39), '38/85', f9)
    d.line([(8, 52), (118, 52)], fill=BLACK)
    d.line([(118, 30), (118, 52)], fill=BLACK)

    # --- player (bottom left) ---
    bd = bird_sprite()
    bx, by = 20, 88
    d.ellipse([bx + 6, by + 56, bx + 58, by + 64], fill=SHADOW)
    c.paste(bd, (bx, by), bd)
    # sweat drop
    # player info (right)
    text(d, (110, 104), '뱁뱁이', f11)
    text(d, (180, 106), 'Lv.3', f9)
    text(d, (110, 121), '멘탈', f9)
    bar(d, 134, 123, 70, 2 / 17, (232, 48, 40))
    text(d, (174, 131), '2/17', f9)
    d.line([(106, 143), (208, 143)], fill=BLACK)
    d.line([(106, 116), (106, 143)], fill=BLACK)

    # --- bottom menu ---
    box(d, 4, 154, 92, 252)
    text(d, (12, 164), '황새 팀장:', f9, (80, 80, 80))
    text(d, (12, 184), '이거', f11)
    text(d, (12, 202), '오늘까지', f11)
    text(d, (12, 220), '예요.', f11)

    box(d, 96, 154, 212, 252)
    moves = [('넵…', BLACK), ('못 들은 척', BLACK), ('연차 (0)', GRAY), ('몸통박치기', BLACK)]
    for i, (m, col) in enumerate(moves):
        text(d, (116, 166 + i * 20), m, f11, col)
    ay = 166 + 3 * 20 + 3
    d.polygon([(104, ay), (104, ay + 8), (108, ay + 4)], fill=BLACK)

    c.save(out_prefix + '_native.png')
    big = c.resize((W * 5, H * 5), Image.NEAREST)

    # stamp (smooth text at full size, semi-transparent)
    ov = Image.new('RGBA', big.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    gf = ImageFont.truetype(F + 'Gaegu-Bold.ttf', 34)
    od.text((26, 1300), '@baepbaep_official', font=gf, fill=(0, 0, 0, 110))
    big = Image.alpha_composite(big.convert('RGBA'), ov).convert('RGB')
    big.save(out_prefix + '.png')
    big.save(out_prefix + '.jpg', quality=95, subsampling=0)


GLINT = []
if __name__ == '__main__':
    import json
    if len(sys.argv) > 2:
        GLINT = json.loads(sys.argv[2])
    main(sys.argv[1])
