"""「산타 뱁뱁이 선물 수레」 reel (25 doc). 216x270 grid x5 -> 1080x1350, 30 fps.
No AI images, no PixelLab: bird is code-converted from the official side view (santa_parts.py),
everything else is code. Sound: original 8-bit melody + effects synthesized in santa_sfx.py.
Run: python3 santa_reel.py <out_dir> [preview]"""
import os, sys, subprocess, random
from PIL import Image, ImageDraw, ImageFont
import santa_parts as P
from compose import HERE

F = os.path.join(HERE, 'fonts') + '/'
W, H, S, FPS = 216, 270, 5, 30
BLACK, WHITE = (0, 0, 0), (255, 255, 255)
YEL, GRAY = (250, 214, 64), (150, 150, 160)
GREEN, RED = (64, 184, 72), (232, 48, 40)
SKY = [(14, 18, 44), (20, 28, 64), (28, 40, 86), (38, 54, 108)]
GROUND, GROUND_D = (226, 234, 246), (186, 200, 224)
BAND = (10, 12, 28)


def font(n, s):
    return ImageFont.truetype(F + n, s)


fH, fB, f11, f9, f7 = (font('Galmuri11-Bold.ttf', 24), font('Galmuri11-Bold.ttf', 12),
                       font('Galmuri11.ttf', 12), font('Galmuri9.ttf', 10), font('Galmuri7.ttf', 8))
STAMP = ImageFont.truetype(F + 'Gaegu-Bold.woff', 34)

TICKERS = ['ANT', 'SPCX', 'NVDA', 'PLTR', 'SOXL']
# name, effect, side effect  (25 doc, 선물표)
ITEMS = [
    ('미국 주식 선물 세트', '새벽 3시에 안 깨도 됨', '산타 걸음이 느려서\n1월 6일 도착 가능'),
    ('로또 1등', '월요일이 안 무서움', '연락 끊긴 친구 전원 복귀'),
    ('건강', '계단 올라가면서\n말할 수 있음', '병가 못 씀'),
    ('연애', '주말에 약속 생김', '주말에 약속 생김'),
    ('결혼', '명절 질문 하나 사라짐', '다음 질문이 도착함'),
    ('젊음', '체력이 20대', '월급도 20대'),
    ('장수', '100살까지 건강', '월요일도 100살까지'),
]
DISC = ('본 콘텐츠는 투자 권유가 아니며,', '투자 판단의 책임은 본인에게 있읍니다.')


def tw(d, s, f):
    return d.textbbox((0, 0), s, font=f)[2]


def outlined(d, xy, s, f, fill=WHITE, edge=BLACK, k=1):
    x, y = xy
    for dx in range(-k, k + 1):
        for dy in range(-k, k + 1):
            if dx or dy:
                d.text((x + dx, y + dy), s, font=f, fill=edge)
    d.text((x, y), s, font=f, fill=fill)


def center(d, y, s, f, **kw):
    outlined(d, ((W - tw(d, s, f)) // 2, y), s, f, **kw)


# ---------------- static background (drawn once) ----------------
def _bg():
    c = Image.new('RGB', (W, H), SKY[0])
    px = c.load()
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    for y in range(0, 222):
        t = y / 222 * (len(SKY) - 1)
        i = min(int(t), len(SKY) - 2); fr = t - i
        for x in range(W):
            px[x, y] = SKY[i + 1] if fr * 16 > bayer[y % 4][x % 4] else SKY[i]
    d = ImageDraw.Draw(c)
    rnd = random.Random(3)
    for _ in range(40):                                   # stars
        x, y = rnd.randrange(W), rnd.randrange(4, 150)
        d.point((x, y), fill=(200, 210, 240) if rnd.random() < .7 else YEL)
    # distant village on the horizon (left side, behind the bird)
    for x0, w, h in [(2, 14, 10), (18, 10, 14), (30, 16, 9), (48, 12, 12), (186, 14, 11), (202, 12, 8)]:
        d.rectangle([x0, 214 - h, x0 + w, 214], fill=(24, 26, 54))
        d.polygon([(x0 - 1, 214 - h), (x0 + w // 2, 214 - h - 5), (x0 + w + 1, 214 - h)], fill=(24, 26, 54))
        d.rectangle([x0 + 3, 214 - h + 3, x0 + 5, 214 - h + 5], fill=YEL)
    # snowy ground with a gentle hill line
    for x in range(W):
        top = 214 + int(4 * (1 - ((x - 60) / 160) ** 2)) if 0 <= x else 214
        d.line([(x, top), (x, 243)], fill=GROUND)
    d.line([(0, 232), (W, 230)], fill=GROUND_D)          # path edge
    d.rectangle([0, 244, W, H], fill=BAND)
    return c


BG = _bg()
SNOW = [(random.Random(i).randrange(W), random.Random(i * 7).randrange(240), 1 + i % 2) for i in range(70)]


def snow(c, f, under=243):
    d = ImageDraw.Draw(c)
    for x0, y0, sp in SNOW:
        y = (y0 + f * sp // 2) % 240
        x = (x0 + (f // 9 + y0) % 3 - 1) % W
        if y < under:
            d.point((x, y), fill=(240, 244, 255) if sp == 2 else (170, 180, 210))


# ---------------- cart scene ----------------
CART_X0, CART_X1, BED_Y = 82, 206, 206
STACK = [  # (gift index, x, y_bottom, w, h)  pile on the bed; bottom row first
    (2, 86, BED_Y, 38, 30), (1, 125, BED_Y, 40, 32), (6, 166, BED_Y, 36, 28),
    (3, 98, BED_Y - 30, 36, 28), (4, 136, BED_Y - 32, 38, 30),
    (5, 114, BED_Y - 60, 34, 28),
    (0, 120, BED_Y - 88, 30, 26),
]
BIRD_XY = (20, 192)       # top-left of bird sprite in the cart scene


def cart_scene(f, walking=True, step=0, numbers=False, empty=False, sweat=True, bird=True):
    c = BG.copy()
    d = ImageDraw.Draw(c)
    d.fontmode = '1'
    hx, hy = P.cart_bed(d, CART_X0, BED_Y, CART_X1, step)
    if not empty:
        order = sorted(range(len(STACK)), key=lambda k: -STACK[k][2])   # draw from bottom row up
        for k in order:
            gi, x, yb, w, h = STACK[k]
            g = P.gift(gi, w, h)
            c.paste(g, (x, yb - g.height + 1), g)
        # tags with tickers on the top box (stocks)
        gi, x, yb, w, h = STACK[6]
        if numbers:
            for k, (gi, x, yb, w, h) in enumerate(STACK):
                n = str(gi + 1)
                cx, cy = x + w // 2 + 1, yb - h // 2 + 2
                d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=WHITE, outline=BLACK)
                d.text((cx - tw(d, n, fB) // 2 + 1, cy - 7), n, font=fB, fill=BLACK)
    if bird:
        bx, by = BIRD_XY
        b = P.bird(f, walking=walking)
        bob = 1 if walking and (f // 4) % 2 else 0
        # rope: from bird's back to the handle
        d.line([(bx + 29, by + P.PAD_T + 16 + bob), (hx, hy)], fill=(110, 70, 40))
        c.paste(b, (bx, by + bob), b)
        if sweat:
            t = f % 24
            if t < 16:
                d.point([(bx + 24 + t // 6, by + 8 + t // 2), (bx + 24 + t // 6, by + 9 + t // 2)], fill=(120, 200, 255))
    return c, d


def finish(c):
    d = ImageDraw.Draw(c)
    d.fontmode = '1'
    for i, s in enumerate(DISC):
        d.text((W - 4 - tw(d, s, f7), 249 + i * 10), s, font=f7, fill=(150, 150, 170))
    big = c.resize((W * S, H * S), Image.NEAREST).convert('RGBA')
    ov = Image.new('RGBA', big.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).text((22, 1290), '@baepbaep_official', font=STAMP, fill=(255, 255, 255, 120))
    return Image.alpha_composite(big, ov).convert('RGB')


# ---------------- screens ----------------
def hook(f):
    c, d = cart_scene(f)
    center(d, 18, '산타랠리가 3년째', fH)
    center(d, 46, '안 온 이유', fH, fill=YEL)
    s = 'S&P500 기준, 2023~2025 연말 구간'
    d.text(((W - tw(d, s, f7)) // 2, 74), s, font=f7, fill=(150, 160, 200))
    snow(c, f)
    return c


def status_box(d, x, y):
    d.rectangle([x, y, x + 92, y + 40], fill=WHITE, outline=BLACK)
    d.rectangle([x + 2, y + 2, x + 90, y + 38], outline=BLACK)
    d.text((x + 6, y + 4), '산타 뱁뱁이 Lv.1', font=f9, fill=BLACK)
    d.text((x + 6, y + 15), '키   10cm', font=f9, fill=BLACK)
    d.text((x + 6, y + 26), '속도 0.3km/h', font=f9, fill=RED)


def scene1(f, n):
    step = 1 if f > n - 20 else 0                 # wheel moves one notch near the end
    c, d = cart_scene(f, step=step)
    center(d, 22, '배달부가', fB)
    center(d, 38, '10cm임', fH, fill=YEL)
    status_box(d, 6, 140)
    snow(c, f)
    return c


def scene2(f):
    c, d = cart_scene(f, step=1)
    center(d, 22, '근데 올해는', fB)
    center(d, 38, '진짜 싣고 옴', fH, fill=YEL)
    snow(c, f)
    return c


def wrap_lines(s):
    return s.split('\n')


def item_screen(k, t):
    """t: frame inside this item (0..89)."""
    name, good, bad = ITEMS[k]
    c = BG.copy()
    snow(c, t + k * 90)
    d = ImageDraw.Draw(c)
    d.fontmode = '1'
    d.rectangle([0, 0, W, 13], fill=BLACK)
    d.text((5, 2), '산타 뱁뱁이 선물 배달', font=f9, fill=YEL)
    pg = f'{k + 1}/7'
    d.text((W - 5 - tw(d, pg, f9), 2), pg, font=f9, fill=WHITE)
    # window
    x0, y0, x1, y1 = 8, 22, 208, 236
    d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=BLACK)
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], outline=BLACK)
    pop = -2 if 2 <= t < 5 else 0
    g = P.gift(k, 30, 24)
    g2 = g.resize((g.width * 2, g.height * 2), Image.NEAREST)
    c.paste(g2, (20, 34 + pop), g2)
    d.text((92, 34), f'선물 {k + 1}', font=f9, fill=GRAY)
    # name, wrap if too wide
    nm = name if tw(d, name, fB) <= 108 else name.replace(' 선물 ', '\n선물 ')
    for i, ln in enumerate(nm.split('\n')):
        d.text((92, 48 + i * 15), ln, font=fB, fill=BLACK)
    y = 104
    if k == 0:                                         # ticker chips
        x = 18
        for i, tk in enumerate(TICKERS):
            if t < 6 + i * 3:
                break
            wdt = tw(d, tk, f9) + 8
            d.rectangle([x, y, x + wdt, y + 14], fill=(236, 242, 255), outline=BLACK)
            d.text((x + 4, y + 2), tk, font=f9, fill=(40, 70, 170))
            x += wdt + 4
        y += 32
    else:
        y += 14
    # effect (appears at 0.5s), side effect (at 1.4s)
    if t >= 15:
        d.text((18, y), '효과', font=f9, fill=GREEN)
        for i, ln in enumerate(wrap_lines(good)):
            d.text((48, y - 1 + i * 14), ln, font=f11, fill=BLACK)
    y += 14 * len(wrap_lines(good)) + 22
    if t >= 42:
        sh = (2 if (t - 42) % 4 < 2 else -2) if t < 48 else 0
        d.text((18 + sh, y), '부작용', font=f9, fill=RED)
        for i, ln in enumerate(wrap_lines(bad)):
            d.text((58 + sh, y - 1 + i * 14), ln, font=f11, fill=RED)
    # small santa bird resting bottom-right of the window
    b = P.bird(t, walking=False)
    c.paste(b, (158, 236 - b.height - 2), b)
    return c


def choose(f):
    c, d = cart_scene(f, walking=False, step=1, numbers=True, sweat=False)
    center(d, 18, '하나만 가져갈 수 있음', fB)
    center(d, 36, '몇 번?', fH, fill=YEL)
    snow(c, f)
    return c


def ending(f, phase):
    c, d = cart_scene(f, walking=False, step=1, empty=True, bird=False)
    # spread bird (existing dot part) on the ground next to the empty cart, hat fallen beside
    sp = P.flopped()
    c.paste(sp, (12, 232 - sp.height), sp)
    hat = Image.new('RGBA', (40, 30), (0, 0, 0, 0))
    P._hat(ImageDraw.Draw(hat), 0, 14)
    hat = hat.crop(hat.getbbox()).rotate(20, resample=Image.NEAREST, expand=True)
    c.paste(hat, (8, 232 - sp.height - hat.height + 6), hat)
    if phase == 0:
        center(d, 24, '산타 몫:', fB)
        center(d, 40, '없음', fH, fill=(150, 160, 190))
    else:
        center(d, 24, '올해 버틴 사람은', fB)
        center(d, 42, '그냥 다 가져가요', fH, fill=YEL)
    snow(c, f)
    return c


# ---------------- timeline ----------------
def build():
    fr, ev = [], []

    def at(name, k=None):
        ev.append(((len(fr) if k is None else k) / FPS, name))

    at('bell')
    for f in range(int(2.5 * FPS)):
        if f % 16 == 8:
            at('step')
        fr.append(hook(f))
    n = int(3.5 * FPS)
    at('cursor')
    for f in range(n):
        if f % 16 == 8:
            at('step')
        if f == n - 20:
            at('creak')
        fr.append(scene1(f + 75, n))
    at('bell')
    for f in range(int(3.5 * FPS)):
        fr.append(scene2(f + 180))
    for k in range(7):
        at('select')
        for t in range(90):
            if t == 15:
                at('pop')
            if k == 0 and 6 <= t <= 18 and (t - 6) % 3 == 0:
                at('type')
            if t == 42:
                at('buzz')
            fr.append(item_screen(k, t))
    at('end')
    for f in range(int(3.5 * FPS)):
        fr.append(choose(f))
    at('flop')
    for f in range(int(2.0 * FPS)):
        fr.append(ending(f, 0))
    at('orgel')
    for f in range(int(3.8 * FPS)):
        fr.append(ending(f + 60, 1))
    return fr, ev


def render(out):
    import santa_sfx
    fr, ev = build()
    total = len(fr) / FPS
    wav = os.path.join(out, 'santa.wav')
    santa_sfx.render(ev, total, wav)
    mp4 = os.path.join(out, 'reel_santa_cart.mp4')
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264',
                          '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                          '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    for c in fr:
        p.stdin.write(finish(c).tobytes())
    p.stdin.close(); p.wait()
    os.remove(wav)
    print(mp4, round(total, 2), 's', len(ev), 'sfx')


def stills(out):
    shots = {'00_hook': hook(0), '01_scene1': scene1(150, 105), '02_scene2': scene2(200),
             '10_choose': choose(10), '11_end0': ending(10, 0), '12_end1': ending(80, 1)}
    for k in range(7):
        shots[f'0{3 + k}_item{k + 1}' if k < 7 else ''] = item_screen(k, 80)
    for n, c in shots.items():
        finish(c).save(os.path.join(out, n + '.png'))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/santa'
    os.makedirs(out, exist_ok=True)
    stills(out) if 'preview' in sys.argv else render(out)
