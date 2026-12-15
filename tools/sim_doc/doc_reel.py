"""뱁뱁이 다큐: 이 세상은 가짜일까? (시뮬레이션 가설 릴스, 약 52초)

새 AI 그림 0장. 기존 그림(표정·8방향·알람 편 질주·생일 편 망원경)을 코드로 잘라 쓰고,
배경·자막·계기판·로또·도장은 전부 코드로 그린다.
사용: python3 doc_reel.py <출력폴더> [preview 초,초,...]
  출력: <폴더>/video.mp4(소리 없음), <폴더>/timeline.json(소리 시간표)
"""
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
PREVIEW = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 and sys.argv[2] == 'preview' else None
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: Image.open(os.path.join(HERE, 'parts', n + '.png')).convert('RGBA')

W, H, FPS, DUR = 1080, 1920, 30, 62.5
NOTO_B = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
NOTO_K = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
GAEGU = '/home/claude/fonts/Gaegu-Bold.ttf'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
F = lambda p, s: ImageFont.truetype(p, s)
SUB, SUB_SMALL, LABEL = F(NOTO_B, 56), F(NOTO_B, 40), F(NOTO_B, 32)
BUB, END, STAMP = F(GAEGU, 66), F(GAEGU, 78), F(GAEGU, 34)
WARN, GAUGE, BIGQ = F(NOTO_K, 46), F(NOTO_B, 30), F(NOTO_K, 120)

EVENTS = []          # 소리 시간표
def ev(t, kind, **kw):
    EVENTS.append(dict(t=round(t, 3), kind=kind, **kw))

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(x):
    x = clamp(x); return x * x * (3 - 2 * x)

def back(x):  # 살짝 튀어나왔다 들어가는 등장
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- 캐릭터: 어두운 배경에서도 보이게 흰 테두리(스티커) ----------
def sticker(img, edge=9):
    a = np.array(img.split()[3])
    pad = edge + 4
    big = Image.new('RGBA', (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    big.alpha_composite(img, (pad, pad))
    al = np.array(big.split()[3])
    import cv2
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * edge + 1, 2 * edge + 1))
    dil = cv2.dilate((al > 40).astype(np.uint8) * 255, k)
    dil = cv2.GaussianBlur(dil, (5, 5), 0)
    base = Image.new('RGBA', big.size, (255, 255, 255, 0))
    base.putalpha(Image.fromarray(dil))
    base.alpha_composite(big)
    return base

CH = {k: sticker(P(k)) for k in ['think', 'meong', 'cheer', 'front', 'scope', 'run', 'lotto']}
CH_PLAIN = {k: P(k) for k in ['cheer']}
_cache = {}
def fit(name, h, plain=False):
    key = (name, int(h), plain)
    if key not in _cache:
        src = (CH_PLAIN if plain else CH)[name]
        s = h / src.height
        _cache[key] = src.resize((max(1, int(src.width * s)), int(h)), Image.LANCZOS)
    return _cache[key]

def put(canvas, img, cx, cy, alpha=1.0):
    if alpha <= 0:
        return
    if alpha < 1:
        img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * alpha)))
    canvas.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))

# ---------- 배경 ----------
rng = random.Random(7)
def gradient(top, bot):
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(top)[None, None] * (1 - g) + np.array(bot)[None, None] * g)
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    return Image.fromarray(arr, 'RGB').convert('RGBA')

SPACE = gradient((6, 8, 20), (18, 22, 52))
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.choice([1.2, 1.6, 2.2, 3.0]), rng.uniform(0, 6.28)) for _ in range(170)]
_d = ImageDraw.Draw(SPACE)
for x, y, r, _ in STARS[:120]:
    v = rng.randint(120, 230)
    _d.ellipse([x - r / 2, y - r / 2, x + r / 2, y + r / 2], fill=(v, v, min(255, v + 20), 255))
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([-300, 700, 900, 1500], fill=(60, 50, 120, 70))
SPACE.alpha_composite(glow.filter(ImageFilter.GaussianBlur(160)))

def twinkle(canvas, t, strength=1.0):
    d = ImageDraw.Draw(canvas)
    for x, y, r, ph in STARS[120:]:
        v = (0.5 + 0.5 * math.sin(t * 2.3 + ph)) * strength
        if v < 0.15:
            continue
        rr = r * (0.8 + 0.6 * v)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 235, int(230 * v)))

WARM = gradient((255, 246, 214), (255, 226, 150))

ROOM = gradient((10, 8, 18), (22, 16, 30))
_lamp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
_ld = ImageDraw.Draw(_lamp)
_ld.polygon([(470, 300), (610, 300), (930, 1250), (150, 1250)], fill=(255, 210, 130, 70))
_ld.ellipse([140, 1150, 940, 1350], fill=(255, 205, 120, 90))
ROOM.alpha_composite(_lamp.filter(ImageFilter.GaussianBlur(40)))
_ld = ImageDraw.Draw(ROOM)
_ld.line([(540, 0), (540, 250)], fill=(70, 60, 70, 255), width=6)
_ld.polygon([(460, 310), (620, 310), (580, 240), (500, 240)], fill=(60, 52, 66, 255), outline=(20, 16, 24, 255))
_ld.ellipse([515, 292, 565, 322], fill=(255, 240, 200, 255))

# ---------- 글자 ----------
def text_w(font, s):
    l, t_, r, b = font.getbbox(s); return r - l

def draw_lines(canvas, lines, cy, font, fill=(255, 255, 255), stroke=(0, 0, 0), sw=5, alpha=1.0, gap=1.32, dy=0):
    if alpha <= 0:
        return
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    lh = font.size * gap
    y0 = cy - lh * (len(lines) - 1) / 2 + dy
    for i, ln in enumerate(lines):
        y = y0 + i * lh
        if '^' in ln:                      # 위첨자: "10^-35^m"
            parts = ln.split('^')
            small = F(font.path, int(font.size * 0.6))
            total = sum(text_w(small if j % 2 else font, s) for j, s in enumerate(parts))
            x = W / 2 - total / 2
            for j, s in enumerate(parts):
                f_ = small if j % 2 else font
                yy = y - font.size * 0.32 if j % 2 else y
                d.text((x, yy), s, font=f_, fill=fill, anchor='lm', stroke_width=sw if stroke else 0, stroke_fill=stroke)
                x += text_w(f_, s)
        else:
            d.text((W / 2, y), ln, font=font, fill=fill, anchor='mm', stroke_width=sw if stroke else 0, stroke_fill=stroke)
    if alpha < 1:
        layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
    canvas.alpha_composite(layer)

def subtitle(canvas, t, cues, cy=1390, font=SUB, **kw):
    """cues: [(시작, 끝, [줄...])] 0.18초 페이드"""
    for a, b, lines in cues:
        if a <= t < b:
            al = min(clamp((t - a) / 0.18), clamp((b - t) / 0.18))
            draw_lines(canvas, lines, cy, font, alpha=al, dy=(1 - ease((t - a) / 0.25)) * 14, **kw)

def bubble(canvas, t, a, b, lines, cx, cy, tail=(0, 1), font=BUB):
    if not (a <= t < b):
        return
    s = back((t - a) / 0.22) if t - a < 0.22 else 1.0
    al = clamp((b - t) / 0.15)
    lh = font.size * 1.15
    tw = max(text_w(font, ln) for ln in lines)
    bw, bh = tw + 70, lh * len(lines) + 46
    layer = Image.new('RGBA', (int(bw) + 80, int(bh) + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ox, oy = 40, 30
    tx = ox + bw / 2 + tail[0] * bw * 0.3
    if tail[1] > 0:
        d.polygon([(tx - 22, oy + bh - 8), (tx + 22, oy + bh - 8), (tx - 6 + tail[0] * 30, oy + bh + 36)], fill=(255, 255, 255), outline=(0, 0, 0))
    d.rounded_rectangle([ox, oy, ox + bw, oy + bh], 34, fill=(255, 255, 255), outline=(0, 0, 0), width=6)
    if tail[1] > 0:
        d.polygon([(tx - 18, oy + bh - 10), (tx + 18, oy + bh - 10), (tx - 6 + tail[0] * 30, oy + bh + 28)], fill=(255, 255, 255))
        d.line([(tx - 20, oy + bh - 3), (tx - 6 + tail[0] * 30, oy + bh + 33), (tx + 20, oy + bh - 3)], fill=(0, 0, 0), width=6)
    for i, ln in enumerate(lines):
        d.text((ox + bw / 2, oy + 23 + lh * (i + 0.5)), ln, font=font, fill=(30, 24, 20), anchor='mm')
    if s != 1:
        layer = layer.resize((max(1, int(layer.width * s)), max(1, int(layer.height * s))), Image.BICUBIC)
    put(canvas, layer, cx, cy, al)

def top_label(canvas, warm=False):
    d = ImageDraw.Draw(canvas)
    col = (90, 62, 40, 170) if warm else (255, 255, 255, 140)
    txt = '뱁뱁이 다큐  |  우리가 사는 세상은 시뮬레이션일까?'
    d.text((60, 214), txt, font=LABEL, fill=col, anchor='lm')
    d.line([(60, 242), (60 + text_w(LABEL, txt), 242)], fill=col, width=3)

def stamp(canvas, warm=False):
    d = ImageDraw.Draw(canvas)
    col = (60, 44, 30, 120) if warm else (255, 255, 255, 140)
    d.text((40, 1830), '@baepbaep_official', font=STAMP, fill=col, anchor='ls')

def emoji_img(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((70, 70), ch, font=f, embedded_color=True, anchor='mm')
    im = im.crop(im.getbbox())
    return im.resize((size, size), Image.LANCZOS)

# ================= 장면 =================
# 1컷 훅 0~3.2
def scene1(t):
    c = SPACE.copy() if t > 0.55 else Image.new('RGBA', (W, H), (0, 0, 0, 255))
    if t > 0.55:
        twinkle(c, t, clamp((t - 0.55) / 0.6))
        star_fade = Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - clamp((t - 0.55) / 0.5)))))
        c.alpha_composite(star_fade)
    if t < 0.75:                                   # 화면 깨짐
        r = random.Random(int(t * 30))
        d = ImageDraw.Draw(c)
        for _ in range(14):
            y = r.randint(0, H); hh = r.randint(4, 60)
            col = r.choice([(255, 40, 80), (40, 220, 255), (240, 240, 240), (120, 255, 120)])
            d.rectangle([r.randint(-200, 600), y, r.randint(500, 1300), y + hh], fill=col + (r.randint(60, 200),))
    if t > 0.3:
        al = clamp((t - 0.3) / 0.2)
        jit = (random.Random(int(t * 30)).randint(-14, 14) if (t < 0.8 or 2.2 < t < 2.35) else 0)
        draw_lines(c, ['과학자들이 진짜로 연구하는 질문'], 640, SUB_SMALL, alpha=al, sw=3, fill=(200, 210, 255))
        if t > 0.55:
            a2 = clamp((t - 0.55) / 0.15)
            if jit:                                # 색 번짐
                draw_lines(c, ['이 세상은', '가짜일까?'], 880 + 0, BIGQ, fill=(255, 40, 90), stroke=None, alpha=a2 * 0.6, dy=jit)
                draw_lines(c, ['이 세상은', '가짜일까?'], 880, BIGQ, fill=(40, 220, 255), stroke=None, alpha=a2 * 0.6, dy=-jit)
            draw_lines(c, ['이 세상은', '가짜일까?'], 880, BIGQ, alpha=a2, sw=6)
    if t > 1.45:
        k = back((t - 1.45) / 0.3)
        im = fit('think', 380)
        tilt = math.sin(t * 2.4) * 3
        im = im.rotate(tilt, expand=True, resample=Image.BICUBIC)
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))))
        put(c, im, 800, 1440)
        d = ImageDraw.Draw(c)
        for j, (x, y, r) in enumerate([(600, 1300, 13), (545, 1270, 19), (400, 1240, 0)]):
            if t > 1.75 + j * 0.15:
                if r:
                    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 235), outline=(0, 0, 0, 255), width=4)
                else:                                  # 생각 구름: 토성 + 물음표
                    kk = back((t - 1.75 - j * 0.15) / 0.25)
                    cl = Image.new('RGBA', (300, 200), (0, 0, 0, 0)); cd = ImageDraw.Draw(cl)
                    for bx_, by_, br in [(80, 110, 62), (150, 80, 72), (220, 110, 62), (150, 135, 60)]:
                        cd.ellipse([bx_ - br, by_ - br, bx_ + br, by_ + br], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=5)
                    for bx_, by_, br in [(80, 110, 57), (150, 80, 67), (220, 110, 57), (150, 135, 55)]:
                        cd.ellipse([bx_ - br, by_ - br, bx_ + br, by_ + br], fill=(255, 255, 255, 255))
                    cd.ellipse([95, 75, 155, 135], fill=(255, 205, 110, 255), outline=(0, 0, 0, 255), width=4)
                    cd.ellipse([70, 98, 180, 114], outline=(0, 0, 0, 255), width=4)
                    cd.text((210, 105), '?', font=F(NOTO_K, 86), fill=(60, 60, 90), anchor='mm')
                    cl = cl.resize((max(1, int(300 * kk)), max(1, int(200 * kk))))
                    put(c, cl, x - 40, y - 40)
    return c

# 2컷 보스트롬 3.2~11.6
def mini_world(size):
    s = 600
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sky = gradient((120, 190, 255), (200, 235, 255)).resize((s, s))
    m = Image.new('L', (s, s), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, s - 1, s - 1], 60, fill=255)
    im.paste(sky, (0, 0), m)
    d.ellipse([-120, 410, 720, 900], fill=(120, 200, 110, 255))
    d.ellipse([430, 70, 530, 170], fill=(255, 220, 90, 255))
    b = P('front'); b = b.resize((int(b.width * 300 / b.height), 300), Image.LANCZOS)
    im.alpha_composite(b, (s // 2 - b.width // 2, 230))
    d.rounded_rectangle([0, 0, s - 1, s - 1], 60, outline=(255, 255, 255, 255), width=14)
    return im.resize((size, size), Image.LANCZOS)

GRID_N = [(3.2, 1), (6.3, 2), (7.1, 4), (7.9, 8)]
TILES = {n: mini_world(int(640 / n - (6 if n > 1 else 0) * (1 if n < 8 else 0.5))) for _, n in GRID_N}
GOLD = (5, 2)
def scene2(t):
    c = SPACE.copy(); twinkle(c, t)
    n, ta = 1, 3.2
    for a, k in GRID_N:
        if t >= a:
            n, ta = k, a
    pop = back((t - ta) / 0.3)
    area = 640; cx, cy = 540, 800
    tile = TILES[n]
    step = area / n
    for i in range(n):
        for j in range(n):
            x = cx - area / 2 + step * (i + 0.5); y = cy - area / 2 + step * (j + 0.5)
            im = tile
            if pop < 1 or pop > 1:
                ss = max(0.05, pop)
                im = tile.resize((max(1, int(tile.width * ss)), max(1, int(tile.height * ss))))
            dim = 0.45 if (t > 9.6 and n == 8 and (i, j) != GOLD) else 1.0
            put(c, im, x, y, dim)
    if t > 9.6 and n == 8:
        x = cx - area / 2 + step * (GOLD[0] + 0.5); y = cy - area / 2 + step * (GOLD[1] + 0.5)
        if int((t - 9.6) * 4) % 2 == 0 or t > 10.4:
            d = ImageDraw.Draw(c)
            d.rounded_rectangle([x - step / 2 - 4, y - step / 2 - 4, x + step / 2 + 4, y + step / 2 + 4], 12, outline=(255, 210, 60, 255), width=7)
        draw_lines(c, ['진짜는?'], y - step / 2 - 46, SUB_SMALL, fill=(255, 215, 80), alpha=clamp((t - 9.7) / 0.2), sw=4)
    subtitle(c, t, [(3.35, 5.4, ['2003년, 철학자 닉 보스트롬']),
                    (5.4, 7.75, ['세상을 통째로 흉내 낼 수 있는 문명이라면', '그런 세상을 하나만 만들진 않을 것']),
                    (7.75, 9.6, ['그러면 가짜 세상이', '진짜보다 훨씬 많아진다']),
                    (9.6, 11.6, ['우리가 진짜일 확률은?'])], cy=1300)
    if t > 10.3:
        k = back((t - 10.3) / 0.3)
        im = fit('meong', 330); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))))
        put(c, im, 800, 1570)
    return c

FRONT_H = 640
DOT_SMALL = None
def dot_bird():
    global DOT_SMALL
    if DOT_SMALL is None:
        src = P('front')
        w = 34; h = int(src.height * w / src.width)
        sm = src.resize((w, h), Image.BOX)
        a = np.array(sm); a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
        DOT_SMALL = Image.fromarray(a)
    return DOT_SMALL

# 3컷 최소 길이 11.6~18.6: 계속 확대해 들어가다 맨 끝에서 "공사 중" 발견
LENS_C, LENS_R = (540, 790), 380
def lens_mask():
    m = Image.new('L', (2 * LENS_R, 2 * LENS_R), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * LENS_R - 1, 2 * LENS_R - 1], fill=255)
    return m
LMASK = lens_mask()

def lv_bird(t):
    im = Image.new('RGBA', (2 * LENS_R, 2 * LENS_R), (24, 30, 64, 255))
    b = fit('front', 480); im.alpha_composite(b, (LENS_R - b.width // 2, LENS_R - b.height // 2 + 10))
    return im
def draw_feather(img, x0, y0, ang, sc):
    """진짜 새 깃털: 깃대(아래 깃촉) + 좌우 폭이 다른 깃판 + 갈라진 틈 + 아래쪽 솜털"""
    S = 420
    f = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(f)
    base, tip = (S * 0.5, S * 0.93), (S * 0.52, S * 0.05)
    def spine(u):                                   # 살짝 휜 깃대
        x = base[0] + (tip[0] - base[0]) * u + 28 * math.sin(u * math.pi) * 0.8
        y = base[1] + (tip[1] - base[1]) * u
        return x, y
    def width(u, side):
        if u < 0.18:
            return 0
        k = (u - 0.18) / 0.82
        k = min(1.0, max(0.0, k))
        w = (math.sin(min(1, k * 1.25) * math.pi / 2) ** 0.8) * max(0.0, 1 - k ** 3) ** 0.5
        return w * (62 if side > 0 else 40)
    notch = {1: (0.52, 0.6), -1: (0.70, 0.77)}     # 깃판이 갈라진 자리
    for side in (1, -1):
        pts = []
        for i in range(0, 61):
            u = 0.18 + 0.82 * i / 60
            sx, sy = spine(u)
            w = width(u, side)
            n0, n1 = notch[side]
            if n0 < u < n1:
                w *= 0.55 + 0.45 * abs((u - (n0 + n1) / 2) / ((n1 - n0) / 2))
            pts.append((sx + side * w, sy - w * 0.35))
        poly = [spine(0.18)] + pts + [spine(1.0)]
        d.polygon(poly, fill=(248, 200, 194, 255))
        d.line(pts, fill=(222, 146, 142, 255), width=5)
        for i in range(4, 60, 4):                   # 깃가지: 깃대에서 끝 쪽으로 비스듬히
            u = 0.18 + 0.82 * i / 60
            sx, sy = spine(u)
            ex, ey = pts[i]
            d.line([(sx, sy), ((sx + ex) / 2 + side * 4, (sy + ey) / 2 - 6), (ex, ey)], fill=(236, 172, 166, 255), width=3)
    for k in range(9):                              # 아래쪽 보송한 솜털
        u = 0.12 + k * 0.012
        sx, sy = spine(u)
        for side in (1, -1):
            d.arc([sx - 30 if side < 0 else sx, sy - 22, sx + 30 if side > 0 else sx, sy + 22], 180 if side < 0 else 270, 270 if side < 0 else 360, fill=(255, 236, 232, 255), width=4)
    d.line([spine(i / 40) for i in range(0, 41)], fill=(214, 136, 132, 255), width=7)
    d.line([spine(0.0), (base[0], base[1] + 18)], fill=(255, 246, 238, 255), width=9)   # 깃촉
    f = f.rotate(ang, expand=True, resample=Image.BICUBIC)
    if sc != 1:
        f = f.resize((int(f.width * sc), int(f.height * sc)), Image.LANCZOS)
    img.alpha_composite(f, (int(x0 - f.width / 2), int(y0 - f.height / 2)))

def lv_feather(t):
    S = 2 * LENS_R
    im = Image.new('RGBA', (S, S), (253, 228, 224, 255))
    puff = Image.new('RGBA', (S, S), (253, 228, 224, 0)); pd = ImageDraw.Draw(puff)
    r = random.Random(8)
    for _ in range(36):                               # 배경: 몽글몽글 솜털
        x, y, rr = r.uniform(-40, S + 40), r.uniform(-40, S + 40), r.uniform(60, 130)
        col = r.choice([(255, 238, 234), (248, 206, 200), (252, 218, 212), (255, 246, 238)])
        pd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (190,))
    im.alpha_composite(puff.filter(ImageFilter.GaussianBlur(18)))
    draw_feather(im, 270, 360, 24, 1.5)
    draw_feather(im, 500, 400, -20, 1.55)
    d = ImageDraw.Draw(im)
    for _ in range(9):                                # 반짝이
        x, y, sz = r.uniform(80, 680), r.uniform(80, 680), r.uniform(10, 16)
        d.polygon([(x, y - sz), (x + sz * 0.3, y - sz * 0.3), (x + sz, y), (x + sz * 0.3, y + sz * 0.3), (x, y + sz), (x - sz * 0.3, y + sz * 0.3), (x - sz, y), (x - sz * 0.3, y - sz * 0.3)], fill=(255, 255, 255, 240))
    return im
def lv_cell(t):
    im = Image.new('RGBA', (2 * LENS_R, 2 * LENS_R), (250, 214, 205, 255)); d = ImageDraw.Draw(im)
    r = random.Random(5)
    for i in range(-1, 5):
        for j in range(-1, 5):
            cx_, cy_ = i * 190 + (j % 2) * 95 + r.randint(-15, 15), j * 170 + r.randint(-15, 15)
            pts = [(cx_ + math.cos(a) * (88 + r.randint(-8, 8)), cy_ + math.sin(a) * (80 + r.randint(-8, 8))) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
            d.polygon(pts, fill=(244, 186, 178, 255), outline=(200, 120, 118, 255), width=6)
            d.ellipse([cx_ - 22, cy_ - 22, cx_ + 22, cy_ + 22], fill=(190, 100, 120, 255))
    return im
def lv_atom(t):
    im = Image.new('RGBA', (2 * LENS_R, 2 * LENS_R), (12, 16, 40, 255)); d = ImageDraw.Draw(im)
    c = LENS_R
    for k, ang in enumerate([0, 60, 120]):
        orb = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(orb)
        od.ellipse([c - 300, c - 110, c + 300, c + 110], outline=(120, 200, 255, 200), width=5)
        e = t * 3 + k * 2.1
        ex, ey = c + 300 * math.cos(e), c + 110 * math.sin(e)
        od.ellipse([ex - 18, ey - 18, ex + 18, ey + 18], fill=(140, 230, 255, 255))
        im.alpha_composite(orb.rotate(ang, center=(c, c), resample=Image.BICUBIC))
    d.ellipse([c - 34, c - 34, c + 34, c + 34], fill=(255, 120, 110, 255))
    return im
def lv_nucleus(t):
    im = Image.new('RGBA', (2 * LENS_R, 2 * LENS_R), (12, 16, 40, 255)); d = ImageDraw.Draw(im)
    r = random.Random(9); c = LENS_R
    balls = [(c + r.uniform(-150, 150), c + r.uniform(-150, 150), r.random() < 0.5) for _ in range(16)]
    for x, y, p in sorted(balls, key=lambda b: b[1]):
        col = (240, 90, 90) if p else (150, 170, 210)
        d.ellipse([x - 72, y - 72, x + 72, y + 72], fill=col + (255,), outline=(0, 0, 0, 255), width=5)
        d.ellipse([x - 40, y - 46, x - 10, y - 18], fill=(255, 255, 255, 120))
    return im
def lv_foam(t):
    im = Image.new('RGBA', (2 * LENS_R, 2 * LENS_R), (10, 12, 30, 255)); d = ImageDraw.Draw(im)
    r = random.Random(int(t * 12))
    for _ in range(70):
        x, y, s = r.uniform(0, 2 * LENS_R), r.uniform(0, 2 * LENS_R), r.uniform(20, 110)
        d.ellipse([x - s, y - s, x + s, y + s], outline=(160, 150, 255, r.randint(40, 140)), width=4)
    d.text((LENS_R, LENS_R), '???', font=F(NOTO_K, 120), fill=(220, 220, 255, 230), anchor='mm')
    return im
CONE = emoji_img('🚧', 120) if True else None
def lv_sign(t):
    im = Image.new('RGBA', (2 * LENS_R, 2 * LENS_R), (18, 18, 28, 255)); d = ImageDraw.Draw(im)
    def tape(y, ang):
        tp = Image.new('RGBA', (1400, 70), (0, 0, 0, 0)); td = ImageDraw.Draw(tp)
        for k in range(0, 1400, 60):
            td.polygon([(k, 0), (k + 30, 0), (k + 60, 70), (k + 30, 70)], fill=(20, 20, 20, 255))
            td.polygon([(k + 30, 0), (k + 60, 0), (k + 90, 70), (k + 60, 70)], fill=(250, 205, 40, 255))
        tp = tp.rotate(ang, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(tp, (LENS_R - tp.width // 2, y - tp.height // 2))
    tape(LENS_R + 230, 8); tape(LENS_R - 250, -6)
    d.rounded_rectangle([LENS_R - 290, LENS_R - 170, LENS_R + 290, LENS_R + 150], 26, fill=(255, 250, 235, 255), outline=(240, 130, 30, 255), width=14)
    d.text((LENS_R, LENS_R - 60), '여기부터는', font=F(NOTO_K, 66), fill=(40, 30, 25), anchor='mm')
    d.text((LENS_R, LENS_R + 30), '아직 공사 중', font=F(NOTO_K, 76), fill=(230, 90, 20), anchor='mm')
    d.text((LENS_R, LENS_R + 112), '- 우주 관리팀 -', font=F(NOTO_B, 34), fill=(120, 100, 90), anchor='mm')
    im.alpha_composite(CONE, (LENS_R - 60, LENS_R - 330))
    return im

LEVELS = [(11.6, lv_bird, '뱁뱁이  ·  약 10cm'), (12.5, lv_feather, '깃털  ·  약 1mm'), (13.3, lv_cell, '세포  ·  약 0.01mm'),
          (14.1, lv_atom, '원자  ·  약 10^-10^m'), (14.9, lv_nucleus, '원자핵  ·  약 10^-15^m'),
          (15.6, lv_foam, '더, 더 작게'), (16.2, lv_sign, '플랑크 길이  ·  약 1.6×10^-35^m')]
_lvcache = {}
def circ(im):
    a = np.array(im); a[..., 3] = np.minimum(a[..., 3], np.array(LMASK)); return Image.fromarray(a)
def lv_img(i, t):
    fn = LEVELS[i][1]
    if fn in (lv_atom, lv_foam):
        return circ(fn(t))
    if i not in _lvcache:
        _lvcache[i] = circ(fn(t))
    return _lvcache[i]

def scene3(t):
    c = SPACE.copy(); twinkle(c, t)
    i = max(k for k, (a, _, _) in enumerate(LEVELS) if t >= a)
    lens = Image.new('RGBA', (2 * LENS_R, 2 * LENS_R), (0, 0, 0, 0))
    nxt = LEVELS[i + 1][0] if i + 1 < len(LEVELS) else 99
    tr = 0.45
    u = clamp((t - (nxt - tr)) / tr)          # 다음 단계로 빨려 들어가는 정도
    slow = 1 + 0.25 * clamp((t - LEVELS[i][0]) / max(0.1, nxt - LEVELS[i][0] - tr))
    cur = lv_img(i, t)
    s1 = slow * (1 + 5 * u * u)
    im = cur.resize((int(cur.width * s1), int(cur.height * s1)), Image.BILINEAR)
    if u > 0:
        im.putalpha(im.split()[3].point(lambda v: int(v * (1 - u))))
    lens.alpha_composite(im, (LENS_R - im.width // 2, LENS_R - im.height // 2))
    if u > 0 and i + 1 < len(LEVELS):
        nx = lv_img(i + 1, t); s2 = 0.15 + 0.85 * u
        im2 = nx.resize((max(1, int(nx.width * s2)), max(1, int(nx.height * s2))), Image.BILINEAR)
        im2.putalpha(im2.split()[3].point(lambda v: int(v * u)))
        lens.alpha_composite(im2, (LENS_R - im2.width // 2, LENS_R - im2.height // 2))
    if i == len(LEVELS) - 1:                       # 공사 중 팻말: 쿵 하고 등장
        k = back((t - LEVELS[i][0]) / 0.3)
        if k < 1:
            lens = Image.new('RGBA', lens.size, (18, 18, 28, 255))
            s = lv_img(i, t).resize((max(1, int(2 * LENS_R * k)), max(1, int(2 * LENS_R * k))))
            lens.alpha_composite(s, (LENS_R - s.width // 2, LENS_R - s.height // 2))
    out = Image.new('RGBA', lens.size, (0, 0, 0, 0)); out.paste(lens, (0, 0), LMASK)
    c.alpha_composite(out, (LENS_C[0] - LENS_R, LENS_C[1] - LENS_R))
    d = ImageDraw.Draw(c)
    d.ellipse([LENS_C[0] - LENS_R - 6, LENS_C[1] - LENS_R - 6, LENS_C[0] + LENS_R + 6, LENS_C[1] + LENS_R + 6], outline=(220, 225, 255, 255), width=8)
    li = i + 1 if (u > 0.5 and i + 1 < len(LEVELS)) else i
    draw_lines(c, [LEVELS[li][2]], LENS_C[1] + LENS_R + 52, SUB_SMALL, fill=(180, 230, 255), sw=3)
    subtitle(c, t, [(11.7, 14.1, ['더 작게, 더 작게 들어가 보면']),
                    (14.1, 16.2, ['지금 물리학으로는', '더 작게 설명할 수 없는 크기가 나온다']),
                    (16.6, 18.6, ['화면의 픽셀 같은 최소 단위라는', '해석도 있다 (아직 증명은 안 됨)'])], cy=1420)
    return c


# ---------- 달리기: 몸·날개 레이어 + 코드로 그리는 다리(실제 걷기 동작) ----------
RUN_BODY, RUN_WING = P('run_body2_noeyes'), P('run_farwing')
EYE_L, EYE_R = P('run_eyeL'), P('run_eyeR')
HIPS = [(478, 650), (652, 650)]
def draw_leg(d, hx, hy, ang, lift, col=(0, 0, 0, 255)):
    L = 46
    fx, fy = hx + L * math.sin(ang), hy + L * math.cos(ang) - lift
    w = 11
    d.line([(hx, hy), (fx, fy)], fill=col, width=w)
    for x_, y_ in [(hx, hy), (fx, fy)]:
        d.ellipse([x_ - w / 2, y_ - w / 2, x_ + w / 2, y_ + w / 2], fill=col)
    toe_tilt = ang * 0.6
    for ta, tl in [(-0.15, 24), (0.35, 26), (0.85, 22), (math.pi + 0.5, 13)]:
        a_ = ta - toe_tilt
        tx, ty = fx + math.cos(a_) * tl, fy + math.sin(a_) * tl
        d.line([(fx, fy), (tx, ty)], fill=col, width=w - 2)
        d.ellipse([tx - 4.5, ty - 4.5, tx + 4.5, ty + 4.5], fill=col)

def draw_eyes(cv, d, expr, phase, t, bob):
    cL, cR = (594, 415 + bob), (725, 422 + bob)
    if expr == 'det':                     # 원래 눈, 발 디딜 때마다 살짝 찡그림
        sq = 1 - 0.22 * abs(math.cos(phase))
        for im, (x0, y0) in [(EYE_L, (568, 388)), (EYE_R, (701, 396))]:
            e = im.resize((im.width, max(1, int(im.height * sq))))
            cv.alpha_composite(e, (x0, int(y0 + bob + (im.height - e.height) / 2)))
    elif expr == 'strain':                # > <  힘주는 눈 + 이마 땀
        k = 3 * math.sin(phase * 2)
        w = 10
        d.line([(cL[0] - 16, cL[1] - 15 + k), (cL[0] + 14, cL[1]), (cL[0] - 16, cL[1] + 15 - k)], fill=(0, 0, 0, 255), width=w, joint='curve')
        d.line([(cR[0] + 16, cR[1] - 15 + k), (cR[0] - 14, cR[1]), (cR[0] + 16, cR[1] + 15 - k)], fill=(0, 0, 0, 255), width=w, joint='curve')
    elif expr == 'dizzy':                 # 뱅글뱅글 눈
        for cx_, cy_ in (cL, cR):
            pts = []
            for i in range(60):
                th = i / 59 * 4 * math.pi + t * 9
                r_ = 2 + 18 * i / 59
                pts.append((cx_ + math.cos(th) * r_, cy_ + math.sin(th) * r_))
            d.line(pts, fill=(0, 0, 0, 255), width=6)

def sweat(d, t, bob):
    for j in range(3):                    # 머리 뒤로 날아가는 땀방울
        u = ((t * 2.2 + j / 3) % 1)
        x = 470 - 160 * u; y = 300 + bob - 40 * j + 60 * u * u
        s_ = 14 * (1 - 0.4 * u)
        d.polygon([(x + s_ * 1.6, y), (x, y - s_ * 0.8), (x - s_ * 0.6, y), (x, y + s_ * 0.8)], fill=(120, 200, 255, int(255 * (1 - u))))
        d.ellipse([x - s_ * 0.9, y - s_ * 0.8, x + s_ * 0.7, y + s_ * 0.8], fill=(120, 200, 255, int(255 * (1 - u))))

def runner(phase, moving, squash=0.0, expr='det', t=0.0):
    """phase: 걸음 위상(라디안). moving=False면 서 있는 자세."""
    import cv2
    cv = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(cv)
    bob = -abs(math.sin(phase)) * 14 if moving else 0
    for k, (hx, hy) in enumerate(HIPS):
        if moving:
            p = phase + k * math.pi
            draw_leg(d, hx, hy + bob * 0.3, 0.75 * math.sin(p - 0.7), max(0.0, math.cos(p - 0.7)) * 16, (0, 0, 0, 90))  # 잔상
            draw_leg(d, hx, hy + bob * 0.3, 0.75 * math.sin(p), max(0.0, math.cos(p)) * 16)
        else:
            draw_leg(d, hx, hy, 0.12 if k == 0 else -0.12, 0)
    flap = math.sin(t * 2 * math.pi * 7) * 30 if moving else (math.sin(t * 20) * 8 if expr == 'dizzy' else 0)
    wing = RUN_WING.rotate(flap, center=(398, 398), resample=Image.BICUBIC)   # 뒤쪽 날개: 몸 뒤에서 파닥
    cv.alpha_composite(wing, (0, int(bob)))
    cv.alpha_composite(RUN_BODY, (0, int(bob)))
    draw_eyes(cv, d, expr, phase, t, int(bob))
    if expr == 'strain':
        sweat(d, t, bob)
    if moving:
        cv = cv.rotate(-6, center=(580, 560), resample=Image.BICUBIC)
    if squash:
        w_, h_ = int(1024 * (1 - 0.18 * squash)), int(1024 * (1 + 0.1 * squash))
        cv = cv.resize((w_, h_), Image.BICUBIC)
    al = np.array(cv.split()[3])
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))
    dil = cv2.GaussianBlur(cv2.dilate((al > 40).astype(np.uint8) * 255, k), (5, 5), 0)
    base = Image.new('RGBA', cv.size, (255, 255, 255, 0)); base.putalpha(Image.fromarray(dil))
    base.alpha_composite(cv)
    return base
RUN_S = 0.64           # 1024 캔버스 → 화면 배율

# 4컷 제한속도 18.6~26.6
def gauge(c, v, t, warn):
    cx, cy, R = 540, 640, 230
    d = ImageDraw.Draw(c)
    d.pieslice([cx - R - 18, cy - R - 18, cx + R + 18, cy + R + 18], 180, 360, fill=(15, 18, 40, 230), outline=(255, 255, 255, 200), width=5)
    d.arc([cx - R + 14, cy - R + 14, cx + R - 14, cy + R - 14], 330, 360, fill=(255, 60, 70, 255), width=18)
    labels = [(0.0, '0'), (0.25, '자전거'), (0.5, 'KTX'), (0.75, '로켓'), (1.0, '빛')]
    for f_, s in labels:
        ang = math.pi * (1 - f_)
        x1, y1 = cx + math.cos(ang) * (R - 30), cy - math.sin(ang) * (R - 30)
        x2, y2 = cx + math.cos(ang) * (R - 6), cy - math.sin(ang) * (R - 6)
        d.line([(x1, y1), (x2, y2)], fill=(255, 255, 255, 230), width=5)
        lx, ly = cx + math.cos(ang) * (R + 62), cy - math.sin(ang) * (R + 62) - 8
        d.text((lx, ly), s, font=WARN if s == '빛' else GAUGE, fill=(255, 90, 90) if s == '빛' else (230, 235, 255), anchor='mm')
    ang = math.pi * (1 - v)
    d.line([(cx, cy), (cx + math.cos(ang) * (R - 40), cy - math.sin(ang) * (R - 40))], fill=(255, 210, 60, 255), width=10)
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(255, 210, 60, 255))
    if warn and int(t * 6) % 2 == 0:
        d.rounded_rectangle([170, cy + 40, 910, cy + 140], 20, fill=(220, 30, 50, 240), outline=(255, 255, 255), width=5)
        d.text((cx, cy + 90), '⚠ 제한속도 초과 불가', font=WARN, fill=(255, 255, 255), anchor='mm')

def scene4(t):
    c = SPACE.copy(); twinkle(c, t)
    d = ImageDraw.Draw(c)
    hit = 23.6
    moving = t < hit
    tt = min(t, hit)
    d.rectangle([0, 1130, W, 1190], fill=(40, 40, 60, 255))
    off = (tt * 260) % 160
    for k in range(-1, 9):
        x = k * 160 - off
        d.rectangle([x, 1155, x + 80, 1165], fill=(230, 230, 120, 255))
    if False:
        r = random.Random(int(t * 30))
        for _ in range(9):
            y = r.randint(700, 1120); x = r.randint(-100, 900)
            d.line([(x, y), (x + r.randint(120, 300), y)], fill=(255, 255, 255, 120), width=4)
    # 시계 18:00
    if t > 18.7:
        al = int(255 * clamp((t - 18.7) / 0.2))
        d.rounded_rectangle([760, 300, 1020, 380], 16, fill=(0, 0, 0, al), outline=(120, 255, 160, al), width=4)
        d.text((890, 340), '18:00 퇴근', font=SUB_SMALL, fill=(120, 255, 160, al), anchor='mm')
    # 속도계
    v = 0.0
    if t > 19.4:
        v = 0.965 * ease((t - 19.4) / 3.4)
    if 22.8 < t < hit:
        v = 0.965 + 0.02 * math.sin(t * 60)
    if t >= hit:
        v = 0.965 * (1 - ease((t - hit) / 1.2))
    gauge(c, v, t, 22.9 < t < 24.4)
    # 뱁뱁이: 실제로 달려서 화면을 가로지름
    t_run = 19.2
    if t < t_run:
        bx, phase, mv = 290, 0.0, False
    elif t < hit:
        u = (t - t_run) / (hit - t_run)
        bx = 290 + 355 * u ** 1.5
        phase = 2 * math.pi * (5.0 * (t - t_run) + 2.0 * (t - t_run) ** 2 / (hit - t_run))
        mv = True
    else:
        k = clamp((t - hit) / 0.35)
        bx = 645 - 60 * ease(k)
        phase, mv = 0.0, False
    sq = math.sin(clamp((t - hit) / 0.35) * math.pi) if t >= hit else 0.0
    expr = 'dizzy' if t >= hit + 0.1 else ('strain' if t >= 20.8 else 'det')
    rimg = runner(phase, mv, sq, expr, t)
    rimg = rimg.resize((int(rimg.width * RUN_S), int(rimg.height * RUN_S)), Image.BILINEAR)
    by = 999
    put(c, rimg, bx, by)
    if mv:                                         # 몸 뒤 속도선
        r = random.Random(int(t * 15))
        for j in range(4):
            y = by - 60 + j * 45 + r.randint(-6, 6)
            x1 = bx - 330 - r.randint(0, 60)
            d.line([(x1, y), (x1 + 120 + r.randint(0, 60), y)], fill=(255, 255, 255, 200), width=6)
    if t >= hit:
        fl = clamp(1 - (t - hit) / 0.5)
        d.line([(835, 720), (835, 1180)], fill=(150, 220, 255, int(255 * fl)), width=12)
        for k in range(3):                         # 머리 위 별
            ang = t * 5 + k * 2.09
            sx_, sy_ = bx + 30 + math.cos(ang) * 120, by - 150 + math.sin(ang) * 30
            star(d, sx_, sy_, 26)
    subtitle(c, t, [(18.7, 20.4, ['우주에는 제한속도가 있다']),
                    (20.4, 22.4, ['빛, 초속 약 30만 km']),
                    (22.4, 24.6, ['어떤 정보도 이보다 빨리 전달될 수 없다', '컴퓨터의 처리 속도 한계와 닮았다는 해석']),
                    (24.6, 26.6, ['퇴근하는 뱁새도 예외 없음'])], cy=1400)
    return c

def star(d, x, y, r):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    d.polygon(pts, fill=(255, 220, 60, 255), outline=(0, 0, 0, 255))

# 5컷 측정(로또) 26.6~36.2
def scene5(t):
    c = ROOM.copy()
    if not (33.6 <= t < 34.15):
        pass
    im = fit('lotto', 560)
    bob = math.sin(t * 2.2) * 5
    put(c, im, 540, 960 + bob)
    subtitle(c, t, [(26.7, 28.9, ['양자 세계의 입자는', "측정하기 전엔 '확률'로만 존재한다"]),
                    (28.9, 30.6, ['측정하는 순간, 하나로 정해진다']),
                    (30.6, 32.0, ['게임이 볼 때만 화면을 그리는 것과', '닮았다는 해석'])], cy=1420)
    bubble(c, t, 32.0, 33.6, ['확인하는 순간', '꽝으로 정해지니까 안 봄'], 540, 520, tail=(0, 1))
    if t >= 34.15:
        k = back((t - 34.15) / 0.25)
        f_ = F(NOTO_K, int(84 * k)) if k > 0.05 else None
        if f_:
            draw_lines(c, ['(이미 꽝임)'], 1430, f_, fill=(255, 235, 120), sw=6)
    return c

# 6컷 검증 시도 36.2~45.6: 망원경으로 버그 찾기 → 지나가던 새
def blue_dotbird():
    sm = dot_bird()
    a = np.array(sm).astype(int)
    pinkm = (a[..., 0] > 180) & (a[..., 1] < 200) & (a[..., 3] > 0) & (a[..., 0] - a[..., 2] > 40)
    a[pinkm, 0], a[pinkm, 1], a[pinkm, 2] = 130, 180, 235
    return Image.fromarray(a.astype(np.uint8))
BLUE_DOT = None
SKY = None
BLUE_FRAMES = None

_WING = {}
def wing_layer(col):
    """날개 한 장: 둥근 몸통 + 끝 깃 세 개를 합친 모양에 바깥 테두리를 자동으로 두름. 뿌리 = (360, 150)"""
    if col in _WING:
        return _WING[col]
    import cv2
    m = Image.new('L', (420, 300), 0); md = ImageDraw.Draw(m)
    md.ellipse([140, 98, 385, 202], fill=255)
    for x, y, r in [(150, 112, 44), (128, 152, 44), (150, 194, 40)]:
        md.ellipse([x - r, y - r, x + r, y + r], fill=255)
    mk = np.array(m)
    ring = cv2.dilate(mk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    a = np.zeros((300, 420, 4), np.uint8)
    a[ring > 0] = (0, 0, 0, 255)
    a[mk > 0] = col
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    _WING[col] = im
    return im

def blue_bird(ph):
    """지나가던 파랑새(익명 새, 코드로 그림): 몸은 고정, 두 날개가 어깨에서 위아래로 파닥"""
    S = 800
    cv = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    BL, BODY, DARK, CREAM = (0, 0, 0, 255), (120, 190, 240, 255), (88, 150, 212, 255), (254, 249, 216, 255)
    cx, cy = 430, 420
    flap = 40 * math.sin(ph * 2 * math.pi)
    def put_wing(col, root, ang, sc):
        w = wing_layer(col)
        if sc != 1:
            w = w.resize((int(w.width * sc), int(w.height * sc)), Image.LANCZOS)
        big = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        rx, ry = 360 * sc, 150 * sc
        big.alpha_composite(w, (int(root[0] - rx), int(root[1] - ry)))
        big = big.rotate(-ang, center=root, resample=Image.BICUBIC)
        cv.alpha_composite(big)
    d = ImageDraw.Draw(cv)
    tail = [(cx - 150, cy + 5), (cx - 265, cy - 35), (cx - 240, cy + 20), (cx - 268, cy + 72), (cx - 140, cy + 62)]
    d.polygon(tail, fill=BODY, outline=BL, width=10)
    put_wing(DARK, (cx - 20, cy - 90), flap + 14, 0.68)    # 먼 쪽 날개 (몸 뒤)
    d = ImageDraw.Draw(cv)
    d.ellipse([cx - 170, cy - 140, cx + 170, cy + 140], fill=BODY)
    belly = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(belly).ellipse([cx - 70, cy + 5, cx + 175, cy + 150], fill=CREAM)
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse([cx - 168, cy - 138, cx + 168, cy + 138], fill=255)
    cv.paste(belly, (0, 0), Image.fromarray(np.minimum(np.array(belly.split()[3]), np.array(m))))
    d = ImageDraw.Draw(cv)
    d.ellipse([cx - 170, cy - 140, cx + 170, cy + 140], outline=BL, width=12)
    d.line([(cx + 20, cy - 138), (cx + 2, cy - 185)], fill=BL, width=9)
    d.line([(cx + 38, cy - 136), (cx + 50, cy - 180)], fill=BL, width=9)
    d.ellipse([cx + 62, cy - 62, cx + 92, cy - 30], fill=BL)
    d.ellipse([cx + 70, cy - 56, cx + 80, cy - 46], fill=(255, 255, 255, 255))
    d.ellipse([cx + 82, cy - 14, cx + 122, cy + 6], fill=(255, 170, 190, 200))
    beak = [(cx + 152, cy - 30), (cx + 205, cy - 8), (cx + 152, cy + 14), (cx + 138, cy - 8)]
    d.polygon(beak, fill=(100, 52, 24, 255), outline=BL, width=7)
    put_wing(BODY, (cx - 10, cy - 5), flap, 0.78)          # 가까운 쪽 날개 (몸 위)
    return cv.crop((60, 120, 760, 720))          # 고정 틀 (몸이 튀지 않게)

def scope_view(t):
    global BLUE_DOT, SKY
    global BLUE_FRAMES
    if BLUE_DOT is None:
        BLUE_DOT = blue_dotbird()
        SKY = gradient((10, 14, 40), (30, 30, 80)).resize((1800, 1200))
        d = ImageDraw.Draw(SKY); r = random.Random(11)
        for _ in range(420):
            x, y, s = r.uniform(0, 1800), r.uniform(0, 1200), r.choice([1.5, 2, 3, 4])
            v = r.randint(150, 255); d.ellipse([x - s, y - s, x + s, y + s], fill=(v, v, 255, 255))
    pan = 120 * math.sin((t - 40.8) * 0.9)
    zoom = 1.0 + 1.6 * ease((t - 41.9) / 0.7)
    tx, ty = 1180, 560                              # 버그가 있는 하늘 위치
    view = Image.new('RGBA', (2 * LENS_R, 2 * LENS_R), (0, 0, 0, 255))
    tx = tx + 40 * max(0.0, t - 41.0)
    cx_ = 900 + pan + (tx - 900 - pan) * clamp((t - 41.9) / 0.7)
    cy_ = 600 + (ty - 600) * clamp((t - 41.9) / 0.7)
    w = 2 * LENS_R / zoom
    crop = SKY.crop((int(cx_ - w / 2), int(cy_ - w / 2), int(cx_ + w / 2), int(cy_ + w / 2))).resize(view.size, Image.BILINEAR)
    view.alpha_composite(crop)
    # 버그(사실은 멀리 있는 새): 처음엔 깨진 픽셀 덩어리, 확대하면 파란 새
    bx = (tx - (cx_ - w / 2)) * zoom
    by = (ty - (cy_ - w / 2)) * zoom + math.sin(t * 10) * 4 * zoom
    if t >= 41.4:
        if t < 42.6:
            r = random.Random(int(t * 12)); d = ImageDraw.Draw(view)
            for _ in range(10):
                q = 9 * zoom
                x, y = bx + r.randint(-3, 3) * q, by + r.randint(-3, 3) * q
                d.rectangle([x, y, x + q, y + q], fill=r.choice([(255, 60, 120, 255), (60, 255, 200, 255), (255, 255, 255, 255)]))
        else:
            h = 70 * zoom
            im = BLUE_DOT.resize((int(BLUE_DOT.width * h / BLUE_DOT.height), int(h)), Image.NEAREST)
            view.alpha_composite(im, (int(bx - im.width / 2), int(by - im.height / 2)))
    return view

def scene6(t):
    c = SPACE.copy(); twinkle(c, t, 1.3)
    d = ImageDraw.Draw(c)
    if t < 40.8:
        d.ellipse([-400, 1080, 1480, 1900], fill=(12, 14, 28, 255))
        put(c, fit('scope', 560), 470, 900)
        subtitle(c, t, [(36.3, 38.3, ['2012년, 물리학자들이', '확인할 방법을 제안했다']),
                        (38.3, 40.8, ['세상이 격자 위에서 계산된다면', '우주에서 날아오는 가장 센 입자에', '흔적이 남을 수 있다'])], cy=1430)
        bubble(c, t, 39.0, 40.8, ['버그 찾으면', '신고하려고'], 780, 470, tail=(-0.4, 1))
    else:
        k = ease((t - 40.8) / 0.3)
        view = scope_view(t)
        out = Image.new('RGBA', view.size, (0, 0, 0, 0)); out.paste(view, (0, 0), LMASK)
        c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        s = 0.6 + 0.4 * k
        out = out.resize((int(out.width * s), int(out.height * s)))
        put(c, out, LENS_C[0], LENS_C[1])
        d = ImageDraw.Draw(c)
        rr = LENS_R * s
        d.ellipse([LENS_C[0] - rr - 6, LENS_C[1] - rr - 6, LENS_C[0] + rr + 6, LENS_C[1] + rr + 6], outline=(150, 120, 60, 255), width=14)
        d.line([(LENS_C[0] - 24, LENS_C[1]), (LENS_C[0] + 24, LENS_C[1])], fill=(255, 255, 255, 120), width=3)
        d.line([(LENS_C[0], LENS_C[1] - 24), (LENS_C[0], LENS_C[1] + 24)], fill=(255, 255, 255, 120), width=3)
        bubble(c, t, 41.6, 42.75, ['찾았다!! 버그다!!'], 540, 1300, tail=(0, -1))
        if t >= 42.8:
            kk = back((t - 42.8) / 0.25)
            if kk > 0.05:
                draw_lines(c, ['(아님. 지나가던 새)'], 1330, F(NOTO_K, int(70 * kk)), fill=(255, 235, 120), sw=6)
        subtitle(c, t, [(44.0, 45.6, ['진짜 흔적은', '아직 아무도 못 찾았다'])], cy=1500)
    return c

# 7컷 위로 45.6~54.5 + 8컷 팔로워 메시지 54.5~58
EMO = emoji_img('🐣', 74)
CHEER2 = P('cheer2_full')
FLAG_F = F(NOTO_K, 96)
def flag_cloth(text, col, t, ph, flip):
    w_, h_ = 320, 210
    fl = Image.new('RGBA', (w_ + 20, h_ + 70), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
    fd.rectangle([6, 35, 6 + w_, 35 + h_], fill=col + (255,), outline=(0, 0, 0, 255), width=9)
    a = np.array(fl)
    import cv2
    xs = np.arange(a.shape[1])[None, :].repeat(a.shape[0], 0).astype(np.float32)
    ys = np.arange(a.shape[0])[:, None].repeat(a.shape[1], 1).astype(np.float32)
    ys2 = ys + 16 * (xs / w_) * np.sin(xs / 60 - t * 7 + ph)
    a = cv2.remap(a, xs, ys2.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    im = Image.fromarray(a)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    cxp = im.width / 2
    dy = 8 * math.sin(cxp / 60 - t * 7 + ph) * 0.5
    ImageDraw.Draw(im).text((cxp, 35 + h_ / 2 + dy), text, font=FLAG_F, fill=(70, 45, 30), anchor='mm')
    return im

def cheer_frame(t):
    cv = Image.new('RGBA', (1400, 1300), (0, 0, 0, 0)); ox, oy = 190, 260
    d = ImageDraw.Draw(cv)
    poles = [((215, 428), -16 + 7 * math.sin(t * 3.2), '위로', (255, 214, 90), True),
             ((752, 586), 20 - 7 * math.sin(t * 3.2), '공감', (160, 215, 255), False)]
    flags = []
    for (hx, hy), ang, txt, col, left in poles:
        L = 430
        r_ = math.radians(ang)
        tx_, ty_ = ox + hx + math.sin(r_) * L, oy + hy - math.cos(r_) * L
        d.line([(ox + hx, oy + hy + 20), (tx_, ty_)], fill=(110, 75, 40, 255), width=14)
        d.ellipse([tx_ - 14, ty_ - 14, tx_ + 14, ty_ + 14], fill=(255, 205, 60, 255), outline=(0, 0, 0, 255), width=4)
        fl = flag_cloth(txt, col, t, 0 if left else 1.5, left)
        flags.append((fl, (int(tx_ - fl.width + 8) if left else int(tx_ - 8), int(ty_ - 22))))
    cv.alpha_composite(CHEER2, (ox, oy))
    for fl, pos in flags:
        cv.alpha_composite(fl, pos)
    return cv


CHEER2 = P('cheer2_full')
CHEER2_BB = CHEER2.getbbox()
BANNER_F = F(NOTO_K, 84)
def banner(t):
    """옆으로 긴 깃발 천: 「위로와 공감」, 깃대 쪽은 고정되고 끝으로 갈수록 크게 펄럭임"""
    import cv2
    w_, h_ = 560, 170
    fl = Image.new('RGBA', (w_ + 30, h_ + 80), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
    fd.rectangle([8, 40, 8 + w_, 40 + h_], fill=(255, 214, 90, 255), outline=(0, 0, 0, 255), width=10)
    fd.text((8 + w_ / 2, 40 + h_ / 2), '위로와 공감', font=BANNER_F, fill=(70, 45, 30), anchor='mm')
    a = np.array(fl)
    xs = np.arange(a.shape[1])[None, :].repeat(a.shape[0], 0).astype(np.float32)
    ys = np.arange(a.shape[0])[:, None].repeat(a.shape[1], 1).astype(np.float32)
    ys2 = ys + 10 * (xs / w_) * np.sin(xs / 70)       # 천은 살짝 굽은 모양으로 고정
    a = cv2.remap(a, xs, ys2.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return Image.fromarray(a)

SEEDS = [(random.Random(i).uniform(0, 6.28), random.Random(i + 50).uniform(0.7, 1.2), random.Random(i + 99).uniform(-0.9, 0.6)) for i in range(14)]
def dandelion(d, cx, cy, R, t):
    """민들레 씨앗 공: 가운데에서 뻗은 가는 털 + 끝마다 작은 솜"""
    r = random.Random(21)
    d.ellipse([cx - R - 22, cy - R - 22, cx + R + 22, cy + R + 22], fill=(255, 255, 255, 215))   # 은은한 솜 뭉치
    for layer, (n, rmin, col, tuft) in enumerate([(100, 0.78, (205, 205, 205, 255), (175, 175, 175, 255)), (130, 0.9, (190, 190, 190, 255), (150, 150, 150, 255))]):
        for i in range(n):
            a = i / n * 2 * math.pi + r.uniform(-0.04, 0.04) + layer * 0.02
            rr = R * r.uniform(rmin, 1.0)
            ex, ey = cx + math.cos(a) * rr, cy + math.sin(a) * rr
            d.line([(cx, cy), (ex, ey)], fill=col, width=2)
            for da in (-0.6, -0.3, 0, 0.3, 0.6):              # 끝 솜털
                d.line([(ex, ey), (ex + math.cos(a + da) * 18, ey + math.sin(a + da) * 18)], fill=tuft, width=2)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(150, 130, 80, 255), outline=(0, 0, 0, 255), width=4)

def cheer_flag(t):
    """원래 응원 그림에서 작은 깃발을 지우고, 날개에 민들레 꽃줄기를 쥐여 줌 (줄기는 고정, 씨앗 몇 개만 천천히 날아감)"""
    W_, H_ = 1500, 1400
    cv = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); ox, oy = 300, 420
    hx, hy = ox + 215, oy + 430                       # 줄기를 쥔 날개 끝
    d = ImageDraw.Draw(cv)
    pts = [(hx + 6 * math.sin(u * 2.2) - 24 * u, hy + 30 - 300 * u) for u in np.linspace(0, 1, 30)]
    d.line(pts, fill=(0, 0, 0, 255), width=18, joint='curve')
    d.line(pts, fill=(120, 180, 80, 255), width=9, joint='curve')
    lx, ly = pts[12]                                  # 작은 잎 하나
    leaf = [(lx, ly), (lx - 60, ly - 30), (lx - 95, ly - 10), (lx - 55, ly + 12)]
    d.polygon(leaf, fill=(130, 190, 90, 255), outline=(0, 0, 0, 255), width=6)
    tx, ty = pts[-1]
    dandelion(d, tx, ty - 100, 140, t)
    hx_, hy_ = tx, ty - 100
    for k, (ph, sp, ang0) in enumerate(SEEDS):        # 바람에 날려 오른쪽 위로 흩어지는 씨앗
        u = ((t * 0.16 * sp + k / len(SEEDS)) % 1)
        sx0, sy0 = hx_ + math.cos(ang0) * 120, hy_ + math.sin(ang0) * 120
        sx = sx0 + u * 700 + 35 * math.sin(t * 1.6 + ph) * u
        sy = sy0 - u * 200 + 25 * math.sin(t * 2.1 + ph * 2) * u
        al = int(255 * min(1, 5 * (1 - u), 6 * u))
        tilt = 0.5 * math.sin(t * 1.6 + ph)
        d.line([(sx, sy), (sx - math.sin(tilt) * 24, sy + math.cos(tilt) * 24)], fill=(140, 140, 140, al), width=3)
        for da in (-0.9, -0.45, 0, 0.45, 0.9):
            d.line([(sx, sy), (sx + math.sin(da + tilt) * 18, sy - math.cos(da + tilt) * 18)], fill=(115, 115, 115, al), width=2)
    cv.alpha_composite(CHEER2, (ox, oy))
    return cv, (ox + (CHEER2_BB[0] + CHEER2_BB[2]) / 2, oy + (CHEER2_BB[1] + CHEER2_BB[3]) / 2)

def scene7(t):
    T0 = 45.6
    k = ease((t - T0) / 0.45)
    sp = SPACE.copy(); twinkle(sp, t)
    c = Image.blend(sp, WARM, k)
    if k > 0.5:
        d = ImageDraw.Draw(c)
        for x, y, r, ph in STARS[120:160]:
            v = 0.5 + 0.5 * math.sin(t * 2 + ph)
            if y < 1100:
                d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255, int(200 * v * (k - 0.5) * 2)))
    bob = math.sin(t * 3) * 8
    if t < 57.6:
        cvf, (bcx, bcy) = cheer_flag(t)
        sc = 440 / (CHEER2_BB[3] - CHEER2_BB[1])
        cvf = cvf.resize((int(cvf.width * sc), int(cvf.height * sc)), Image.LANCZOS)
        al = k * clamp((57.6 - t) / 0.4)
        im = cvf.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * al)))
        c.alpha_composite(im, (int(500 - bcx * sc), int(800 + bob - bcy * sc)))
    brown = (74, 50, 36)
    def say(lines, cy, a, b=None, emojis=None, font=END):
        if t < a:
            return
        al = clamp((t - a) / 0.45) * (clamp((b - t) / 0.35) if b else 1)
        dy = (1 - ease((t - a) / 0.5)) * 12
        draw_lines(c, lines, cy, font, fill=brown, stroke=None, alpha=al, dy=dy)
        if emojis and t > a + 0.3:
            lh = font.size * 1.32
            y0 = cy - lh * (len(lines) - 1) / 2 + dy
            for li, em in emojis.items():
                lw = text_w(font, lines[li])
                put(c, em, 540 + lw / 2 + 50, y0 + li * lh + 4, clamp((t - a - 0.3) / 0.3) * al)
    say(['진짜인지 가짜인지', '아직 아무도 몰라요'], 1300, T0 + 0.4, T0 + 3.4)
    say(['혹시 튜토리얼이라면,', '넘어져도 괜찮아요', '다시 하면 되니까'], 1330, T0 + 3.6, T0 + 7.4)
    say(['진짜라면,', '오늘을 버텨 낸 당신이', '이 세상에서 제일 진짜예요'], 1330, T0 + 7.6, 57.6, emojis={2: EMO})
    # 8컷: 팔로워에게 전하는 말 (글자 + 이모지)
    say(['오늘도 봐 줘서 고마워요', '', '진짜든 가짜든,', '여기서 만난 우리는', '진짜니까'], 900, 58.0, emojis={0: HEART, 4: EMO})
    say(['- 뱁뱁이 -'], 1330, 59.4, font=F(GAEGU, 56))
    return c

HEART = emoji_img('💛', 70)

SCENES = [(0, 3.2, scene1), (3.2, 11.6, scene2), (11.6, 18.6, scene3), (18.6, 26.6, scene4),
          (26.6, 36.2, scene5), (36.2, 45.6, scene6), (45.6, DUR, scene7)]

def frame(t):
    for a, b, fn in SCENES:
        if a <= t < b:
            c = fn(t); break
    warm = t >= 46.0
    top_label(c, warm)
    stamp(c, warm)
    # 장면 사이 짧은 암전(7컷은 페이드로 넘어가니 제외)
    for a, b, fn in SCENES[1:6]:
        if abs(t - a) < 0.12:
            c.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - abs(t - a) / 0.12)))))
    return c.convert('RGB')

# ---------- 소리 시간표 ----------
ev(0.0, 'glitch', dur=0.75); ev(2.2, 'glitch', dur=0.15)
ev(0.55, 'hit_low')
ev(1.45, 'pop')
for a, n in GRID_N[1:]:
    ev(a, 'tick', n=n)
ev(9.6, 'blink'); ev(10.3, 'pop')
for a, _, _ in LEVELS[1:]:
    ev(a - 0.45, 'whoosh', dur=0.6)
ev(LEVELS[-1][0], 'thud')
ev(18.7, 'clock')
ev(19.0, 'run', dur=4.6)
ev(19.4, 'rise', dur=3.4)
ev(22.95, 'beep'); ev(23.28, 'beep')
ev(23.6, 'thud'); ev(23.65, 'stars', dur=1.3)
ev(33.6, 'silence', dur=0.55)
ev(34.15, 'ddiriri')
ev(39.0, 'pop')
ev(40.8, 'whoosh', dur=0.5)
ev(41.4, 'glitch', dur=0.5); ev(41.6, 'pop')
ev(41.9, 'whoosh', dur=0.7)
ev(42.8, 'fall')
ev(45.6, 'warm_in')
for a, b, fn in SCENES[1:6]:
    ev(a, 'cut')


if __name__ == '__main__':
    json.dump({'dur': DUR, 'events': EVENTS}, open(os.path.join(OUT, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)
    if PREVIEW:
        for s in PREVIEW:
            frame(s).save(os.path.join(OUT, f'still_{s:05.2f}.jpg'), quality=85)
        sys.exit()
    n = int(DUR * FPS)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', os.path.join(OUT, 'video.mp4')], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 150 == 0:
            print('frame', i, '/', n, flush=True)
    p.stdin.close(); p.wait()
    print('done')
