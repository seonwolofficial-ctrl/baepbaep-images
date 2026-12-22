"""「꿀직장 빌런 도감」 1편: 옆자리 편.
Baepbaep scans desk-neighbour villains with the honey visor; each one opens an RPG-style status window
(portrait + two gauges + 특징 / 주의 / 대처). Last scan target is Baepbaep itself.
216x270 grid x5 -> 1080x1350, 30fps. No AI image tools: the five villain birds are drawn in code by
villain_birds.py (run it first; it writes parts/v_*.png)."""
import os, subprocess, sys
from PIL import Image, ImageDraw
import rpg_select as R
from rpg_select import canvas, box, bar, finish, tw, f7, f9, f11, f11b, BIRD, BLACK, WHITE, BG, GRAY, SHADOW, GREEN, RED

HONEY, HONEY_D, HONEY_L, HONEY_BG = (240, 200, 32), (200, 150, 16), (255, 236, 150), (255, 246, 200)
BLUE = (56, 112, 216)
FPS = 30

# name, type, Lv, (high gauge, value), (floor gauge, value), rows of (tag, lines)
VILLAINS = [
    ('딱따구리', '옆자리 소음형', 32, ('소음', 97), ('눈치', 4),
     [('특징', ['키보드를 쫀다.', '엔터는 더 세게 쫀다']), ('주의', ['눈 마주치면', '볼펜 딸깍이 추가됨']), ('대처', ['저소음 키보드 선물.', '생일 아니어도 됨'])]),
    ('뻐꾸기', '숟가락 얹기형', 45, ('발표력', 95), ('기여도', 3),
     [('특징', ['회의 땐 조용, 보고 땐', '"저희가 했습니다"']), ('주의', ['말로만 넘긴 아이디어는', '둥지째 가져감']), ('대처', ['메일로 남기고', '참조 걸기'])]),
    ('펭귄', '0.5인분형', 27, ('못하는 척', 98), ('업무량', 5),
     [('특징', ['"저 그거 못해서요"', '(퇴근 준비는 빠름)']), ('주의', ['대신 해 주면', '다음부터 내 일이 됨']), ('대처', ['해 주지 말고', '하는 법만 알려 주기'])]),
    ('까치', '소문 배달형', 52, ('전파력', 98), ('보안', 2),
     [('특징', ['"이거 너만 알아"를', '9명한테 함']), ('주의', ['한 명 거칠 때마다 바뀜.', '반차 → 퇴사 → 이민']), ('대처', ['날씨 얘기만 하기'])]),
    ('거위', '싸가지 실종형', 41, ('한숨', 96), ('싸가지', 0),
     [('특징', ['인사하면 고개만 까딱.', '답장은 "ㅇ"']), ('주의', ['팀장 앞에서는', '백조가 됨']), ('대처', ['용건은 메신저로.', '기록이 남게'])]),
]
SELF = ('넵무새', '본인', 2, ('넵', 99), ('거절', 0),
        [('특징', ['넵. 넵! 넵…']), ('주의', ['위험도: 본인한테만']), ('대처', ['없음'])])
TAGCOL = {'특징': BLUE, '주의': RED, '대처': GREEN}
P_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parts') + '/'
VILLAIN_SPRITES = {'딱따구리': P_ + 'v_woodpecker.png', '뻐꾸기': P_ + 'v_cuckoo.png', '펭귄': P_ + 'v_penguin.png',
                   '까치': P_ + 'v_magpie.png', '거위': P_ + 'v_goose.png'}


# ---------------- parts ----------------
def visor_bird(lit=0):
    """Front Baepbaep + honey visor (original prop: a band over both eyes with a honeycomb lens, side antenna).
    lit: 0 = idle lens, 1..3 = honeycomb cells lighting up, 4 = full flash."""
    im = BIRD.copy()
    px = im.load()
    x0, x1, y0, y1 = 8, 32, 12, 18
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1) or y in (y0, y1)
            px[x, y] = BLACK + (255,) if edge else HONEY + (255,)
    for x in range(x0 + 1, x1):                       # top highlight row
        px[x, y0 + 1] = HONEY_L + (255,)
    for y in range(y0 + 2, y1):                       # honeycomb dots, staggered
        for x in range(x0 + 1, x1):
            if (x + (2 if (y - y0) % 2 else 0)) % 4 == 1:
                n = (x - x0) // 6
                on = lit >= 4 or (lit and n < lit * 2)
                px[x, y] = (WHITE if on else HONEY_D) + (255,)
    if lit >= 4:
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                if px[x, y][:3] == HONEY:
                    px[x, y] = HONEY_L + (255,)
    for x in (5, 6, 7, 33, 34, 35):                   # strap to the sides of the head
        px[x, 15] = BLACK + (255,)
    for y in range(6, 12):                            # antenna on the viewer's left end, clear of the two hairs
        px[9, y] = BLACK + (255,)
    for x, y in [(8, 4), (9, 4), (8, 5), (9, 5)]:
        px[x, y] = (RED if lit else HONEY) + (255,)
    for x, y in [(7, 4), (7, 5), (10, 4), (10, 5), (8, 3), (9, 3)]:
        px[x, y] = BLACK + (255,)
    return im


def sprite(name):
    return Image.open(VILLAIN_SPRITES[name]).convert('RGBA')


def text2x(c, xy, s, f, fill, scale=2):
    """Pixel text enlarged by nearest neighbour (keeps the dot look for hook/name sizes)."""
    w, h = tw(ImageDraw.Draw(c), s, f) + 2, 16
    m = Image.new('L', (w, h), 0)
    dm = ImageDraw.Draw(m)
    dm.fontmode = '1'
    dm.text((0, 0), s, font=f, fill=255)
    m = m.resize((w * scale, h * scale), Image.NEAREST)
    c.paste(Image.new(c.mode, m.size, fill), xy, m)
    return w * scale


def w2x(s, f, scale=2):
    return (f.getbbox(s)[2] + 2) * scale


def header(d, right):
    d.rectangle([0, 0, 215, 15], fill=BLACK)
    d.text((6, 2), '꿀직장 · 빌런 도감', font=f9, fill=WHITE)
    d.text((216 - 6 - tw(d, right, f9), 2), right, font=f9, fill=HONEY)


def brackets(d, x0, y0, x1, y1, col, n=9):
    for (x, y, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.rectangle([min(x, x + sx * n), min(y, y + sy), max(x, x + sx * n), max(y, y + sy)], fill=col)
        d.rectangle([min(x, x + sx), min(y, y + sy * n), max(x, x + sx), max(y, y + sy * n)], fill=col)


# ---------------- hook ----------------
def hook_screen(t):
    c, d = canvas(216, 270)
    header(d, 'by 뱁뱁이')
    for i, s in enumerate(['옆자리 빌런', '분석해 봄']):
        text2x(c, ((216 - w2x(s, f11b)) // 2, 26 + i * 28), s, f11b, BLACK)
    lit = 0 if t < 18 else min(4, 1 + (t - 18) // 5)
    if t >= 44 and (t // 6) % 2 == 0:
        lit = 3
    b = visor_bird(lit)
    b = b.resize((b.width * 2, b.height * 2), Image.NEAREST)
    hop = [0, -2, -3, -4, -3, -2, 0][t - 18] if 18 <= t < 25 else 0
    bx, by = 46, 100 + hop
    d.ellipse([bx + 6, 100 + b.height - 8, bx + 74, 100 + b.height + 4], fill=SHADOW)
    c.paste(b, (bx, by), b)
    # arrow label: what the thing on its face is (shown from the first frame)
    vx, vy = bx + 36 * 2 + 5, 100 + 15 * 2          # clear of the head outline, at the visor's middle row (does not hop)
    ax = vx + (1 if (t // 8) % 2 else 0)
    d.rectangle([ax, vy - 1, ax + 13, vy], fill=BLACK)            # shaft
    for i in range(5):                                            # head, tip on the left
        d.rectangle([ax + i, vy - 1 - i, ax + i, vy + i], fill=BLACK)
    lx = vx + 18
    lw = tw(d, '꿀바이저', f11b) + 8
    d.rectangle([lx, vy - 9, lx + lw, vy + 6], fill=HONEY, outline=BLACK)
    d.text((lx + 4, vy - 8), '꿀바이저', font=f11b, fill=BLACK)
    d.text((lx + 1, vy + 10), '빌런 분석용', font=f9, fill=BLACK)
    box(d, 4, 208, 211, 250)
    msg = '삐빅. 옆자리에서 빌런 반응.'
    n = max(0, t - 4)
    d.text((14, 222), msg[:n], font=f11b, fill=BLACK)
    return c


# ---------------- scan scene (visor view) ----------------
TARGET = (75, 84, 146, 152)  # where the brackets lock


INK, STEEL, STEEL_L = (60, 60, 68), (150, 160, 176), (206, 212, 222)
WOOD, WOOD_D, LEAF, CREAM, SKY = (178, 128, 76), (130, 88, 48), (84, 160, 88), (250, 246, 232), (120, 170, 224)


def _b(d, x0, y0, x1, y1, fill):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=BLACK)


def desk_props(d, name):
    """What sits on / hangs from each villain's own desk. Same partition for everyone; items stay left of x = 73 (the bird)."""
    if name == '딱따구리':                                   # battered keyboard, keycaps popping off, clicky pens, peck holes
        _b(d, 46, 142, 73, 149, STEEL_L)
        for y in (144, 147):
            for x in range(48, 72, 3):
                if (x, y) not in ((54, 144), (63, 144), (66, 147)):
                    d.rectangle([x, y, x + 1, y], fill=INK)
        for x, y in ((52, 133), (62, 129), (68, 136)):
            _b(d, x, y, x + 4, y + 4, WHITE)
        for x, y, c in ((34, 131, RED), (37, 128, BLUE), (40, 132, GREEN)):
            d.rectangle([x, y, x + 1, 141], fill=c); d.rectangle([x, y - 2, x + 1, y - 1], fill=BLACK)
        _b(d, 32, 139, 43, 149, HONEY)
        for x, y in ((44, 165), (52, 173), (47, 184), (60, 163), (63, 180), (74, 170), (84, 186), (90, 166), (101, 177)):
            d.rectangle([x, y, x + 2, y + 2], fill=INK); d.point((x + 3, y + 3), fill=BLACK)
    elif name == '뻐꾸기':                                    # a nest of other birds' eggs, a trophy, borrowed notes on the panel
        for x, c in ((38, SKY), (46, (236, 161, 156)), (54, CREAM)):
            d.ellipse([x, 134, x + 8, 146], fill=c, outline=BLACK)
        d.polygon([(33, 141), (67, 141), (62, 149), (38, 149)], fill=WOOD, outline=BLACK)
        for x0, y0, x1, y1 in ((36, 143, 46, 147), (44, 147, 56, 143), (52, 144, 62, 146), (31, 140, 37, 143), (63, 143, 69, 139)):
            d.line([x0, y0, x1, y1], fill=WOOD_D)
        d.arc([154, 113, 160, 121], 90, 270, fill=BLACK); d.arc([168, 113, 174, 121], 270, 90, fill=BLACK)
        d.polygon([(157, 111), (171, 111), (169, 120), (166, 122), (162, 122), (159, 120)], fill=HONEY, outline=BLACK)
        d.rectangle([163, 122, 165, 125], fill=BLACK); _b(d, 159, 125, 169, 128, WOOD)
        for x, y, c in ((44, 164, HONEY_BG), (70, 168, (252, 208, 204)), (96, 163, (204, 226, 250)), (122, 169, (210, 238, 208))):
            _b(d, x, y, x + 20, y + 16, c)
            for k in (5, 9):
                d.line([x + 4, y + k, x + (15 if k == 5 else 11), y + k], fill=GRAY)
            d.rectangle([x + 9, y - 1, x + 11, y + 1], fill=RED)
    elif name == '펭귄':                                      # bag already packed, cobweb on an unused monitor, nothing on the panel
        d.arc([44, 118, 58, 132], 180, 360, fill=BLACK); d.arc([45, 119, 57, 131], 180, 360, fill=BLACK)
        d.rounded_rectangle([35, 124, 67, 149], 5, fill=BLUE, outline=BLACK)
        d.rounded_rectangle([40, 135, 62, 149], 3, fill=(96, 148, 236), outline=BLACK)
        d.line([40, 131, 62, 131], fill=BLACK); d.rectangle([50, 131, 52, 134], fill=HONEY)
        d.rectangle([49, 139, 53, 140], fill=BLACK)
        w = (214, 214, 214)                                  # cobweb, top-left corner of the monitor
        for x, y in ((166, 129), (160, 137), (151, 140)):
            d.line([151, 129, x, y], fill=w)
        d.line([157, 129, 151, 135], fill=w); d.line([162, 129, 157, 134], fill=w); d.line([157, 134, 151, 138], fill=w)
    elif name == '까치':                                      # desk phone off the hook, two mobiles, memos everywhere
        d.polygon([(38, 149), (41, 139), (59, 139), (62, 149)], fill=RED, outline=BLACK)
        for y in (142, 145):
            for x in (46, 49, 52):
                d.rectangle([x, y, x + 1, y + 1], fill=WHITE)
        d.arc([39, 128, 61, 142], 180, 360, fill=BLACK)      # handset, lifted
        d.arc([39, 129, 61, 143], 180, 360, fill=RED); d.arc([39, 130, 61, 144], 180, 360, fill=RED); d.arc([39, 131, 61, 145], 180, 360, fill=BLACK)
        _b(d, 37, 132, 43, 137, RED); _b(d, 57, 132, 63, 137, RED)
        for r_ in (3, 6):                                    # ringing marks
            d.arc([50 - r_ * 2, 122 - r_, 50 + r_ * 2, 122 + r_], 220, 320, fill=INK)
        _b(d, 65, 137, 72, 149, INK); d.rectangle([67, 139, 70, 146], fill=SKY)
        for x, y, c in ((36, 160, HONEY_BG), (54, 164, (204, 226, 250)), (72, 159, HONEY_BG), (90, 165, (252, 208, 204)), (108, 160, HONEY_BG),
                        (126, 164, (210, 238, 208)), (144, 159, HONEY_BG), (162, 165, (204, 226, 250)), (45, 182, (252, 208, 204)),
                        (81, 183, (210, 238, 208)), (117, 181, HONEY_BG), (152, 183, HONEY_BG)):
            _b(d, x, y, x + 14, y + 13, c); d.line([x + 3, y + 5, x + 10, y + 5], fill=GRAY); d.line([x + 3, y + 8, x + 8, y + 8], fill=GRAY)
    elif name == '거위':                                      # cactus, hand mirror for the swan look, keep-out sign
        d.rounded_rectangle([38, 124, 47, 143], 4, fill=LEAF, outline=BLACK)
        d.rounded_rectangle([31, 129, 36, 137], 2, fill=LEAF, outline=BLACK); d.rectangle([35, 134, 39, 136], fill=LEAF)
        d.rounded_rectangle([49, 126, 54, 135], 2, fill=LEAF, outline=BLACK); d.rectangle([46, 132, 50, 134], fill=LEAF)
        for x, y in ((41, 128), (44, 131), (41, 135), (33, 131), (51, 129)):
            d.point((x, y), fill=WHITE); d.point((x, y + 1), fill=WHITE)
        d.polygon([(35, 141), (50, 141), (48, 149), (37, 149)], fill=(214, 120, 72), outline=BLACK)
        d.ellipse([57, 124, 72, 141], fill=HONEY, outline=BLACK); d.ellipse([60, 127, 69, 138], fill=(222, 238, 250), outline=BLACK)
        d.line([62, 134, 66, 129], fill=WHITE); _b(d, 63, 141, 66, 149, HONEY)
        d.ellipse([92, 164, 122, 194], fill=RED, outline=BLACK); d.rectangle([98, 176, 116, 182], fill=WHITE, outline=BLACK)


def office(target, slide=0):
    c, d = canvas(216, 270)
    d.rectangle([0, 16, 215, 199], fill=(244, 244, 238))
    d.rectangle([0, 200, 215, 269], fill=(226, 226, 220))
    d.line([0, 200, 215, 200], fill=BLACK)
    d.ellipse([170, 30, 190, 50], fill=WHITE, outline=BLACK)          # wall clock
    d.line([180, 40, 180, 33], fill=BLACK); d.line([180, 40, 185, 40], fill=BLACK)
    d.rectangle([14, 38, 46, 60], fill=WHITE, outline=BLACK)          # notice on the wall
    for y in (44, 49, 54):
        d.line([19, y, 41, y], fill=(190, 190, 190))
    if target == 'mirror':                                             # last target: Baepbaep itself, at the plain desk
        s, x, sink = visor_bird(1), 86, 6
    else:
        s, x, sink = sprite(target), 79, 8
    c.paste(s, (x + slide, 150 - s.height + sink), s)                  # feet stay hidden behind the partition
    d.rectangle([150, 128, 178, 150], fill=(60, 60, 68), outline=BLACK)  # their monitor, seen from behind
    d.rectangle([30, 150, 185, 206], fill=(206, 212, 222), outline=BLACK)   # partition
    d.rectangle([30, 150, 185, 155], fill=(150, 160, 176), outline=BLACK)
    if target == 'mirror':
        d.rectangle([44, 166, 70, 184], fill=HONEY_BG, outline=BLACK)        # sticky note on the partition
    else:
        desk_props(d, target)
    return c


def scan_screen(target, t, page, lock=22):
    slide = max(0, 12 - t) * 9
    c = office(target, slide)
    tint = Image.new('RGB', (216, 254), (255, 216, 72))
    c.paste(Image.blend(c.crop((0, 16, 216, 270)), tint, 0.16), (0, 16))
    d = ImageDraw.Draw(c); d.fontmode = '1'
    header(d, page)
    d.rectangle([3, 19, 212, 207], outline=HONEY_D)
    d.text((8, 22), '꿀바이저 가동 중', font=f7, fill=HONEY_D)
    sy = 32 + (t * 6) % 168
    d.line([4, sy, 211, sy], fill=HONEY_L)
    x0, y0, x1, y1 = TARGET
    if t >= 10:
        k = max(0.0, 1 - (t - 10) / (lock - 10))
        m = int(60 * k)
        locked = t >= lock
        if not locked or (t // 4) % 2 == 0 or t >= lock + 8:
            brackets(d, x0 - m, y0 - m // 2, x1 + m, y1 + m // 2, RED if locked else HONEY_D)
    box(d, 4, 212, 211, 250)
    if t < lock:
        d.text((14, 225), '분석 중' + '.' * (1 + (t // 5) % 3), font=f11b, fill=BLACK)
    else:
        name = '...나?' if target == 'mirror' else target
        d.text((14, 225), '빌런 포착: ' + name, font=f11b, fill=BLACK)
    if t in (lock, lock + 1):
        c = Image.blend(c, Image.new('RGB', c.size, WHITE), 0.55)
    return c


# ---------------- status window ----------------
def plan(v):
    """Frames: floor gauge start, its fill length, hit frame, first typing frame; and row start frames."""
    lo0 = 28
    fill = 0 if v[4][1] == 0 else max(3, round(24 * v[4][1] / 99))
    hit = lo0 if fill == 0 else lo0 + fill + 2
    starts, f = [], hit + 12
    for tag, lines in v[5]:
        starts.append(f)
        f += sum(len(l) for l in lines) + 8
    return lo0, fill, hit, starts, f + 50      # hold ~1.7 s after the last line


def status_screen(v, t, page, portrait=None):
    name, typ, lv, hi, lo, rows = v
    c, d = canvas(216, 270)
    header(d, page)
    box(d, 4, 20, 211, 122)
    d.rectangle([10, 26, 83, 99], fill=HONEY_BG, outline=BLACK)
    p = portrait if portrait is not None else sprite(name)
    cell = Image.new('RGBA', (72, 72), (0, 0, 0, 0))
    cell.paste(p, ((72 - p.width) // 2, 72 - min(p.height, 66)), p)
    c.paste(cell, (11, 27), cell)
    brackets(d, 13, 29, 80, 96, RED, n=5)
    if t >= 3:
        pop = -2 if t < 7 else 0
        text2x(c, (92, 26 + pop), name, f11b, BLACK)
        bw = tw(d, typ, f9) + 8
        d.rectangle([92, 55, 92 + bw, 67], fill=BLACK)
        d.text((96, 56), typ, font=f9, fill=HONEY)
        s = f'Lv.{lv}'
        d.text((205 - tw(d, s, f9), 56), s, font=f9, fill=GRAY)
    lo0, fill, hit, starts, _ = plan(v)
    d.text((92, 71), hi[0], font=f9, fill=BLACK)
    v_hi = min(hi[1], max(0, int((t - 8) / 16 * hi[1]))) if t >= 8 else 0
    bar(d, 92, 84, 86, v_hi / 99, GREEN)
    d.text((184, 80), f'{v_hi:>2}', font=f11b, fill=BLACK)
    d.text((92, 93), lo[0], font=f9, fill=BLACK)
    v_lo = 0 if t < lo0 else lo[1] if fill == 0 else min(lo[1], int((t - lo0) / fill * lo[1]))
    bar(d, 92, 106, 86, v_lo / 99, RED)
    sh = (1 if (t - hit) % 2 == 0 else -1) if hit <= t < hit + 8 else 0
    d.text((184 + sh, 102), f'{v_lo:>2}', font=f11b, fill=RED if t >= hit else BLACK)

    box(d, 4, 127, 211, 252)
    for i, (tag, lines) in enumerate(rows):
        y = 135 + i * 38
        if t < starts[i] - 4:
            continue
        d.rectangle([10, y, 37, y + 13], fill=TAGCOL[tag])
        d.text((12, y + 1), tag, font=f9, fill=WHITE)
        n = max(0, t - starts[i])
        for j, ln in enumerate(lines):
            d.text((43, y + j * 15), ln[:n], font=f11, fill=BLACK)
            n = max(0, n - len(ln))
    if t < 3:
        c = Image.blend(c, Image.new('RGB', c.size, WHITE), [200, 120, 50][t] / 255)
    return c


# ---------------- ending ----------------
def end_screen(t):
    c = Image.new('RGB', (216, 270), BLACK)
    d = ImageDraw.Draw(c); d.fontmode = '1'
    for i, s in enumerate(['오늘도 버틴', '모든 뱁뱁이들,', '수고했어요.']):
        if t >= 6 + i * 16:
            d.text(((216 - tw(d, s, f11b)) // 2, 98 + i * 20), s, font=f11b, fill=WHITE)
    if t >= 70:
        s = '꿀직장 by 뱁뱁이'
        d.text(((216 - tw(d, s, f9)) // 2, 190), s, font=f9, fill=HONEY)
    return c


# ---------------- checks ----------------
def check_text():
    """Every status line must fit the text column (43..205)."""
    c, d = canvas(216, 270)
    bad = []
    for v in VILLAINS + [SELF]:
        for tag, lines in v[5]:
            for ln in lines:
                w = tw(d, ln, f11)
                if 43 + w > 205:
                    bad.append((v[0], ln, w))
        if 92 + w2x(v[0], f11b) > 207:
            bad.append((v[0], 'name', w2x(v[0], f11b)))
        if 96 + tw(d, v[1], f9) + 4 + tw(d, f'Lv.{v[2]}', f9) + 6 > 205:
            bad.append((v[0], 'type+Lv', tw(d, v[1], f9)))
    return bad


# ---------------- reel ----------------
def build():
    frames, ev = [], []

    def at(name, frame=None):
        ev.append(((len(frames) if frame is None else frame) / FPS, name))

    at('start')
    for t in range(60):                                   # hook 2 s = 1 bar (15 frames a beat, see villain_music.py)
        if t == 18:
            at('select')
        if 4 <= t < 4 + 16 and t % 2 == 0:
            at('type')
        frames.append(hook_screen(t))
    targets = [(v, v[0], f'{i + 1:02d}/05') for i, v in enumerate(VILLAINS)] + [(SELF, 'mirror', '??/05')]
    for v, target, page in targets:
        mirror = target == 'mirror'
        lock, scan_len = (45, 75) if mirror else (30, 60)       # on the beat; leaves time to look at the desk
        for t in range(scan_len):
            if 10 <= t < lock and (t - 10) % 6 == 0:
                at('cursor')
            if t == lock:
                at('buzz' if mirror else 'select')
            frames.append(scan_screen(target, t, page, lock))
        lo0, fill, hit, starts, length = plan(v)
        assert length <= 240 - scan_len, (v[0], length)
        length = 240 - scan_len                             # every bird = 4 bars = 8 s
        for t in range(length):
            if t == 3:
                at('pop')
            if 8 <= t <= 24 and (t - 8) % 3 == 0:
                at(('tick', 400 + (t - 8) * 40))
            if fill and lo0 <= t <= lo0 + fill and (t - lo0) % 2 == 0:
                at(('tick', 700 - (t - lo0) * 14))
            if t == hit:
                at('bbak' if v[4][1] == 0 else 'buzz')
            for (tag, lines), s0 in zip(v[5], starts):
                total = sum(len(l) for l in lines)
                if s0 <= t < s0 + total and (t - s0) % 2 == 0:
                    at('type')
            frames.append(status_screen(v, t, page, portrait=visor_bird(1) if mirror else None))
    at('end')
    for t in range(120):                                  # ending 4 s
        frames.append(end_screen(t))
    return frames, ev


def render(path):
    import villain_music
    frames, ev = build()
    total = len(frames) / FPS
    wav = path[:-4] + '.wav'
    villain_music.render(ev, total, wav)
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                             '-s', '1080x1350', '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast',
                             '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                             '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for fr in frames:
        proc.stdin.write(finish(fr, 5, 1300).tobytes())
    proc.stdin.close(); proc.wait()
    os.remove(wav)
    print(path, round(total, 1), 's', len(frames), 'frames', len(ev), 'sfx')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/villain'
    os.makedirs(out, exist_ok=True)
    print('text overflow:', check_text())
    if 'preview' in sys.argv:
        finish(hook_screen(0), 5, 1300).save(out + '/p0_hook_first.png')
        for i, v in enumerate(VILLAINS):
            finish(scan_screen(v[0], 36, f'{i + 1:02d}/05'), 5, 1300).save(out + f'/p3_lock{i + 1}.png')
            finish(status_screen(v, 400, f'{i + 1:02d}/05'), 5, 1300).save(out + f'/p4_stat{i + 1}.png')
        finish(scan_screen('mirror', 50, '??/05', 40), 5, 1300).save(out + '/p5_mirror.png')
        finish(status_screen(SELF, 400, '??/05', visor_bird(1)), 5, 1300).save(out + '/p6_self.png')
        finish(end_screen(119), 5, 1300).save(out + '/p7_end.png')
    else:
        render(out + '/reel_villain_draft9.mp4')
