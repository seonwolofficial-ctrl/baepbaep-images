"""Reel draft: arrow lingers on 몸통박치기, finally picks 넵…, Baepbaep despairs.
Frames drawn on the 216x270 grid, x5 nearest, 30 fps, H.264."""
import os, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont
import compose as C

OUT = os.path.join(C.HERE, 'reel_frames')
FPS = 30
SLOW = 1.2  # overall pacing
W, H = 216, 270
f11 = ImageFont.truetype(C.F + 'Galmuri11.ttf', 12)
f9 = ImageFont.truetype(C.F + 'Galmuri9.ttf', 10)
gf = ImageFont.truetype(C.F + 'Gaegu-Bold.ttf', 34)
BIRD = C.bird_sprite()
STORK = C.stork_sprite()
MELT = Image.open(C.D + 'spread2_final.png').convert('RGBA'); MELT = MELT.crop(MELT.getbbox())
MOVES = [('넵…', C.BLACK), ('못 들은 척', C.BLACK), ('연차 (0)', C.GRAY), ('몸통박치기', C.BLACK)]
YELLOW, GREEN, RED = (240, 200, 32), (64, 184, 72), (232, 48, 40)


def frame(s):
    c = Image.new('RGB', (W, H), C.BG)
    d = ImageDraw.Draw(c)
    d.fontmode = '1'
    # opponent
    sx, sy = 150 + s.get('stork_dx', 0), 12
    d.ellipse([sx + 2, sy + 68, sx + 46, sy + 76], fill=C.SHADOW)
    c.paste(STORK, (sx, sy), STORK)
    if s.get('glint'):
        gx, gy = sx + 17, sy + 9  # just above-left of the lens: 4-point sparkle
        for p in [(gx, gy), (gx - 1, gy), (gx + 1, gy), (gx, gy - 1), (gx, gy + 1), (gx - 2, gy), (gx + 2, gy), (gx, gy - 2), (gx, gy + 2)]:
            c.putpixel(p, (255, 220, 40))
        c.putpixel((gx, gy), C.WHITE)
    ui = s.get('ui', True)
    if ui:
        C.text(d, (10, 12), '황새 팀장', f11)
        C.text(d, (92, 14), 'Lv.76', f9)
        C.text(d, (10, 29), '인내심', f9)
        pv = s['patience']
        C.bar(d, 44, 31, 70, pv / 85, GREEN if pv / 85 > 0.5 else YELLOW)
        C.text(d, (82, 39), f'{pv}/85', f9)
        d.line([(8, 52), (118, 52)], fill=C.BLACK)
        d.line([(118, 30), (118, 52)], fill=C.BLACK)
    # player
    bx, by = 20 + s.get('shake', 0) + s.get('bird_dx', 0), 88
    d.ellipse([bx + 6, by + 56, bx + 58, by + 64], fill=C.SHADOW)
    squash = s.get('squash', 0.0)  # 0 normal .. 1 flattened
    if s.get('melt'):
        c.paste(MELT, (bx + 32 - MELT.width // 2, by + 62 - MELT.height), MELT)
    elif squash:
        nh = max(20, int(64 * (1 - 0.45 * squash)))
        nw = int(64 * (1 + 0.15 * squash))
        b = BIRD.resize((nw, nh), Image.NEAREST)
        c.paste(b, (bx - (nw - 64) // 2, by + 64 - nh), b)
    else:
        c.paste(BIRD, (bx, by), BIRD)
    if ui:
        C.text(d, (110, 104), '뱁뱁이', f11)
        C.text(d, (180, 106), 'Lv.3', f9)
        C.text(d, (110, 121), '멘탈', f9)
        m = s['mental']
        C.bar(d, 134, 123, 70, m / 17, RED)
        C.text(d, (174, 131), f'{m}/17', f9)
        d.line([(106, 143), (208, 143)], fill=C.BLACK)
        d.line([(106, 116), (106, 143)], fill=C.BLACK)
    # dialog box
    C.box(d, 4, 154, 92, 252)
    if s.get('speaker'):
        C.text(d, (12, 164), s['speaker'], f9, (80, 80, 80))
    for i, line in enumerate(s.get('lines', [])):
        C.text(d, (12, 184 + i * 18), line, f11)
    # move box
    C.box(d, 96, 154, 212, 252)
    for i, (mv, col) in enumerate(MOVES):
        col2 = col
        if s.get('picked') == i and s.get('blink'):
            col2 = C.WHITE
        C.text(d, (116, 166 + i * 20), mv, f11, col2)
    a = s.get('arrow')
    if a is not None and s.get('arrow_on', True):
        ay = 166 + a * 20 + 3
        d.polygon([(104, ay), (104, ay + 8), (108, ay + 4)], fill=C.BLACK)
    big = c.resize((W * 5, H * 5), Image.NEAREST).convert('RGBA')
    if s.get('flash'):
        big = Image.blend(big, Image.new('RGBA', big.size, (255, 255, 255, 255)), s['flash'])
    ov = Image.new('RGBA', big.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).text((26, 1300), '@baepbaep_official', font=gf, fill=(0, 0, 0, 110))
    return Image.alpha_composite(big, ov).convert('RGB')


f24 = ImageFont.truetype(C.F + 'Galmuri11.ttf', 36)
fover = ImageFont.truetype(C.F + 'Galmuri11-Bold.ttf', 24)


def intro(colon=True, flash=0.0):
    c = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(c)
    d.fontmode = '1'
    t = '17:55' if colon else '17 55'
    tw = d.textlength(t, font=f24)
    d.text(((W - tw) // 2, 92), t, font=f24, fill=(255, 255, 255))
    sub = '퇴근 5분 전'
    sw = d.textlength(sub, font=f11)
    d.text(((W - sw) // 2, 140), sub, font=f11, fill=(255, 255, 255))
    big = c.resize((W * 5, H * 5), Image.NEAREST)
    if flash:
        big = Image.blend(big, Image.new('RGB', big.size, (255, 255, 255)), flash)
    return big


def ending(lines, over=False, n=None):
    c = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(c)
    d.fontmode = '1'
    if lines:
        lh = 22
        top = (H - lh * (n or len(lines))) // 2
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f11)
            d.text(((W - tw) // 2, top + i * lh), ln, font=f11, fill=(255, 255, 255))
    if over:
        t = 'GAME OVER'
        l, tp, r, bt = d.textbbox((0, 0), t, font=fover)
        x, y = (W - (r - l + 1)) // 2 - l, (H - (bt - tp)) // 2 - tp
        for dx in (0, 1):  # extra weight
            d.text((x + dx, y), t, font=fover, fill=(232, 48, 40))
    return c.resize((W * 5, H * 5), Image.NEAREST)


HOOKBG = Image.open(C.D + 'hook_bg190.png').convert('RGB')


def hook(lines=(), header=True, flash=0.0, clock_on=True, title=True):
    c = Image.new('RGB', (W, H), (16, 12, 32))
    c.paste(HOOKBG, (0, 0))
    d = ImageDraw.Draw(c)
    d.fontmode = '1'
    # company sign (drawn by code, wider than the original band)
    name = '뱁크셔 & 해서웨이'
    tw = d.textlength(name, font=f9)
    x0 = (W - tw) // 2 - 5
    d.rectangle([x0, 160, x0 + tw + 10, 175], fill=(250, 246, 236), outline=C.BLACK)
    d.text((x0 + 5, 162), name, font=f9, fill=C.BLACK)
    # title: honey "꿀직장" (our own lettering) + ironic subline
    ftitle = ImageFont.truetype(C.F + 'Galmuri11-Bold.ttf', 36)
    t = '꿀직장'
    l, tp, r, bt = d.textbbox((0, 0), t, font=ftitle)
    tx, ty = (W - (r - l)) // 2 - l, 14 - tp
    HONEY, DARK = (255, 194, 26), (74, 42, 0)
    for dx in (-1, 0, 1, 2):
        for dy in (-1, 0, 1, 2):
            if (dx, dy) != (0, 0):
                d.text((tx + dx, ty + dy), t, font=ftitle, fill=DARK)
    d.text((tx, ty), t, font=ftitle, fill=HONEY)
    # honey drips under the letters
    for x0, ln in [(tx + 6, 6), (tx + 21, 9), (tx + 44, 5), (tx + 63, 8), (tx + 85, 6), (tx + 98, 4)]:
        base = 14 + (bt - tp) - 1
        for yy in range(base, base + ln):
            d.point((x0, yy), fill=HONEY); d.point((x0 + 1, yy), fill=HONEY)
            d.point((x0 - 1, yy), fill=DARK); d.point((x0 + 2, yy), fill=DARK)
        d.rectangle([x0 - 1, base + ln, x0 + 2, base + ln + 1], fill=HONEY, outline=DARK)
    sub = '칼퇴 100% 보장'
    sw = d.textlength(sub, font=f9)
    sx0 = (W - sw) // 2
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            d.text((sx0 + dx, 66 + dy), sub, font=f9, fill=DARK)
    d.text((sx0, 66), sub, font=f9, fill=(255, 255, 255))
    # dialog box
    C.box(d, 4, 192, 212, 258)
    if header:
        d.text((12, 200), '뱁크셔 & 해서웨이 근무 수칙', font=f9, fill=(90, 90, 90))
    for i, ln in enumerate(lines):
        d.text((12, 216 + i * 18), ln, font=f11, fill=C.BLACK)
    big = c.resize((W * 5, H * 5), Image.NEAREST).convert('RGBA')
    ov = Image.new('RGBA', big.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).text((26, 1308), '@baepbaep_official', font=gf, fill=(255, 255, 255, 120))
    big = Image.alpha_composite(big, ov).convert('RGB')
    if flash:
        big = Image.blend(big, Image.new('RGB', big.size, (255, 255, 255)), flash)
    return big


f24 = ImageFont.truetype(C.F + 'Galmuri11.ttf', 36)
fover = ImageFont.truetype(C.F + 'Galmuri11-Bold.ttf', 24)


def build():
    seq = []  # (state or ('intro', kwargs), n_frames)
    # HOOK: company at dusk + rule (rule-horror), typed fast
    rule = '제1조. 17시 55분 이후,|팀장과 눈을 마주치지 마시오.'
    seq.append((('hook', dict(lines=[])), 4))
    shown = ''
    for ch in rule:
        shown += ch
        seq.append((('hook', dict(lines=shown.split('|'))), 2))
    seq.append((('hook', dict(lines=rule.split('|'))), 75))
    # clock card (separate, after the company scene)
    for k in range(4):
        seq.append((('intro', dict(colon=k % 2 == 0)), 10))
    for k in range(3):
        seq.append((('intro', dict(flash=1.0)), 3))
        seq.append((('intro', dict(flash=0.0)), 2))
    base = dict(patience=38, mental=2, speaker='', arrow=None)
    for k in range(20):
        t = 1 - (k + 1) / 20
        seq.append((dict(base, ui=False, stork_dx=int(80 * t), bird_dx=-int(110 * t)), 1))
    seq.append((dict(base, lines=['황새 팀장과', '눈이', '마주쳤다!']), 36))
    # typewriter, slower
    b0 = dict(base, speaker='황새 팀장:')
    shown = ''
    for ch in '이거|오늘까지|예요.':
        shown += ch
        seq.append((dict(b0, lines=shown.split('|')), 5))
    full = ['이거', '오늘까지', '예요.']
    seq.append((dict(b0, lines=full), 24))
    b2 = dict(b0, lines=full)
    seq.append((dict(b2, arrow=0), 18))
    for a in (1, 2, 3):
        seq.append((dict(b2, arrow=a), 8))
    # linger on 몸통박치기 4s
    for k in range(105):
        st = dict(b2, arrow=3, arrow_on=(k // 10) % 2 == 0,
                  shake=(1 if k % 4 < 2 else -1) if 35 < k < 88 else 0, glint=k >= 90)
        seq.append((st, 1))
    # heavy climb back
    for a in (2, 1, 0):
        seq.append((dict(b2, arrow=a), 24))
    seq.append((dict(b2, arrow=0), 12))
    for k in range(18):
        seq.append((dict(b2, arrow=0, picked=0, blink=(k // 4) % 2 == 0), 1))
    b3 = dict(base, speaker='뱁뱁이:', lines=['넵…'], arrow=None)
    seq.append((b3, 30))
    seq.append((dict(b3, mental=1, squash=0.3), 8))
    seq.append((dict(b3, mental=0, squash=0.6), 6))
    seq.append((dict(b3, mental=0, melt=True), 24))
    for k in range(20):
        seq.append((dict(b3, mental=0, melt=True, patience=38 + round(47 * (k + 1) / 20)), 1))
    seq.append((dict(b3, mental=0, melt=True, patience=85, speaker='', lines=['야근', '확정.']), 54))
    # ending: black card, typed lesson, GAME OVER
    def typed(text, hold):
        shown = ''
        for ch in text:
            shown += ch
            seq.append((('ending', dict(lines=shown.split('|'), n=text.count('|') + 1)), 4))
        seq.append((('ending', dict(lines=text.split('|'))), hold))
        seq.append((('ending', dict(lines=[])), 12))
    typed('야근 퀘스트를|수락했습니다.', 36)
    typed('오늘도 버틴|모든 뱁뱁이들,|수고했어요.', 45)
    seq.append((('ending', dict(lines=[], over=True)), 75))
    return seq


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    n = 0
    for st, k in build():
        im = ({'intro': intro, 'ending': ending, 'hook': hook}[st[0]](**st[1])) if isinstance(st, tuple) else frame(st)
        for _ in range(max(1, round(k * SLOW))):
            im.save(f'{OUT}/f{n:05d}.png')
            n += 1
    print('frames', n, 'seconds', n / FPS)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.png',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', os.path.join(C.HERE, 'reel_kkuljikjang.mp4')], check=True)


if __name__ == '__main__':
    main()
