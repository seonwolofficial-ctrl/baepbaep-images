"""「꿀직장 직업 선택」 MBTI 16 jobs as an old RPG character-select screen.
- reel: 216x270 grid x5 -> 1080x1350, 30fps (hook grid -> 16 stat screens -> PRESS START)
- overview: one image, 360x450 grid x3 -> 1080x1350
No AI images: bird front is code-converted from assets/turnaround/dir_front.png, items are letter grids."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from compose import fill_holes, HERE
import pixconv
from rpg_icons import icon

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
F = os.path.join(HERE, 'fonts') + '/'
BLACK, WHITE, BG, GRAY, SHADOW = (0, 0, 0), (255, 255, 255), (248, 248, 248), (120, 120, 120), (208, 208, 208)
PINK = (236, 161, 156)
GREEN, RED = (64, 184, 72), (232, 48, 40)
GROUP = {'SJ': (56, 112, 216), 'SP': (224, 160, 24), 'NF': (52, 160, 80), 'NT': (138, 80, 200)}

# type, job (\n = line break), (best, 99-ish), (worst, value), skill, item
DATA = [
    ('ISTJ', '결재 기사', ('마감 준수', 99), ('융통성', 12), '규정집 낭독', '도장'),
    ('ISFJ', '탕비실 힐러', ('배려', 99), ('거절', 3), '"제가 할게요"', '과자 바구니'),
    ('ESTJ', '회의실 성기사', ('통솔', 99), ('휴식', 6), '일정표 정렬', '달력 방패'),
    ('ESFJ', '단톡방 사제', ('친화력', 99), ('혼밥', 0), '"다 같이 하자"', '종'),
    ('ISTP', '무소음 도적', ('손재주', 95), ('말수', 4), '17:59 은신', '렌치'),
    ('ISFP', '칼퇴 음유시인', ('감성', 99), ('야근 내성', 8), '이어폰 장착', '이어폰'),
    ('ESTP', '회식 돌격대장', ('추진력', 99), ('보고서', 10), '"2차 가실 분?"', '마이크'),
    ('ESFP', '분위기 무희', ('텐션', 99), ('통장 잔고', 7), '"오늘 저녁 뭐 함?"', '미러볼'),
    ('INFJ', '눈치 예언자', ('분위기 감지', 99), ('속마음 표현', 20), '퇴사 3개월 전 예측', '수정구'),
    ('INFP', '이불 마법사', ('상상력', 99), ('기상', 2), '퇴사(망상) 시뮬레이션', '별 지팡이'),
    ('ENFJ', '동기부여\n전도사', ('리더십', 95), ('오지랖', 99), '"우린 할 수 있어" (내 일 아님)', '확성기'),
    ('ENFP', '아이디어\n폭죽술사', ('아이디어', 99), ('마무리', 11), '일 벌리기 (마무리는 미래의 나)', '폭죽'),
    ('INTJ', '혼자 다 짠\n책사', ('전략', 99), ('회식 참석', 5), '플랜 B부터 Z까지', '체스 말'),
    ('INTP', '딴생각\n연금술사', ('지식', 97), ('회의 집중력', 9), '"왜요?"', '플라스크'),
    ('ENTJ', '승진 군주', ('야망', 99), ('수면', 15), '팀장 자리 찬탈', '왕관'),
    ('ENTP', '반박 검사', ('말빨', 99), ('공감', 30), '"반대로 생각해 보면"', '검'),
]


def group(t):
    if t[1] == 'S':
        return 'SJ' if t[3] == 'J' else 'SP'
    return 'NF' if t[2] == 'F' else 'NT'


def font(name, size):
    return ImageFont.truetype(F + name, size)


f9, f11, f11b, f7 = font('Galmuri9.ttf', 10), font('Galmuri11.ttf', 12), font('Galmuri11-Bold.ttf', 12), font('Galmuri7.ttf', 8)
STAMP = ImageFont.truetype(F + 'Gaegu-Bold.woff', 34)
def front_bird():
    im = pixconv.convert(os.path.join(ROOT, 'assets/turnaround/dir_front.png'), 50)
    px = im.load()
    # the conversion merges the two head hairs into one blob: clear rows 0-5 and redraw two separate strands
    for y in range(6):
        for x in range(im.width):
            px[x, y] = (0, 0, 0, 0)
    for x, y in [(21, 5), (21, 4), (21, 3), (22, 2), (22, 1), (23, 0),   # long, steep strand
                 (23, 5), (24, 4), (25, 4), (26, 3)]:                     # short, flatter strand
        px[x, y] = (0, 0, 0, 255)
    return fill_holes(im, PINK)


BIRD = front_bird()
ICON = {d[5]: icon(d[5]) for d in DATA}
ICON2 = {k: v.resize((v.width * 2, v.height * 2), Image.NEAREST) for k, v in ICON.items()}


def tw(d, s, f):
    return d.textbbox((0, 0), s, font=f)[2]


def box(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=BLACK)
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], outline=BLACK)


def bar(d, x, y, w, ratio, color):
    d.rectangle([x, y, x + w, y + 5], fill=WHITE, outline=BLACK)
    if ratio > 0:
        d.rectangle([x + 1, y + 1, x + 1 + max(1, int((w - 2) * ratio)), y + 4], fill=color)


def canvas(w, h):
    c = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(c)
    d.fontmode = '1'
    return c, d


def finish(c, scale, stamp_y):
    big = c.resize((c.width * scale, c.height * scale), Image.NEAREST).convert('RGBA')
    ov = Image.new('RGBA', big.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).text((26, stamp_y), '@baepbaep_official', font=STAMP, fill=(0, 0, 0, 110))
    return Image.alpha_composite(big, ov).convert('RGB')


# ---------------- reel: grid screen (216x270) ----------------
GX0, GY0, CW, CH, GAP = 4, 50, 50, 48, 3


def cell_xy(i):
    return GX0 + (i % 4) * (CW + GAP), GY0 + (i // 4) * (CH + GAP)


def grid_screen(cursor=None, blink=True, title=('MBTI 직장 RPG', '캐릭터를 선택하세요'), press=False, flash_cell=None):
    c, d = canvas(216, 270)
    d.rectangle([0, 0, 215, 15], fill=BLACK)
    d.text((6, 2), '꿀직장', font=f9, fill=(240, 200, 32))
    d.text((216 - 6 - tw(d, 'by 뱁뱁이', f9), 2), 'by 뱁뱁이', font=f9, fill=WHITE)
    d.text(((216 - tw(d, title[0], f11b)) // 2, 20), title[0], font=f11b, fill=BLACK)
    d.text(((216 - tw(d, title[1], f9)) // 2, 35), title[1], font=f9, fill=GRAY)
    for i, row in enumerate(DATA):
        x, y = cell_xy(i)
        col = GROUP[group(row[0])]
        sel = (i == cursor)
        bgc = (255, 246, 200) if sel else WHITE
        if flash_cell == i:
            bgc = (255, 255, 255)
        d.rectangle([x, y, x + CW - 1, y + CH - 1], fill=bgc, outline=BLACK)
        d.rectangle([x + 1, y + 1, x + CW - 2, y + 11], fill=col)
        d.text((x + (CW - tw(d, row[0], f9)) // 2, y + 1), row[0], font=f9, fill=WHITE)
        ic = ICON2[row[5]]
        c.paste(ic, (x + (CW - ic.width) // 2, y + 13 + (CH - 15 - ic.height) // 2), ic)
        if sel:
            d.rectangle([x - 1, y - 1, x + CW, y + CH], outline=BLACK)
            d.rectangle([x - 2, y - 2, x + CW + 1, y + CH + 1], outline=BLACK)
    if press and blink:
        s = 'PRESS START'
        d.text(((216 - tw(d, s, f11b)) // 2 + 20, 255), '▶ ' + s, font=f11b, fill=BLACK)
    return c


# ---------------- reel: stat screen ----------------
LO0 = 48  # frame where the worst bar starts


def lo_plan(v, skill):
    """Worst-stat timing scaled to its value: fill frames, hit frame, shake length, typing start, screen length."""
    fill = 0 if v == 0 else max(3, round(30 * v / 99))
    hit = LO0 if v == 0 else LO0 + fill + 2
    shake = 16 if v >= 90 else 8
    typing = hit + (40 if v >= 90 else 12)
    length = max(150, typing + 2 * len(skill) + 36)
    return fill, hit, shake, typing, length


def lo_value(v, t, fill):
    if t < LO0:
        return 0
    if fill == 0:
        return v
    return min(v, int((t - LO0) / fill * v))

def stat_screen(k, t):
    """k: index in DATA, t: frames since this screen started."""
    typ, job, hi, lo, skill, item = DATA[k]
    col = GROUP[group(typ)]
    c, d = canvas(216, 270)
    # header
    d.rectangle([0, 0, 215, 15], fill=BLACK)
    d.text((6, 2), '꿀직장 · 직업 선택', font=f9, fill=WHITE)
    pg = f'{k + 1:02d}/16'
    d.text((216 - 6 - tw(d, pg, f9), 2), pg, font=f9, fill=(240, 200, 32))

    # portrait + name box
    box(d, 4, 20, 211, 122)
    hop = [0, -2, -3, -4, -4, -3, -2, -1, 0][t - 3] if 3 <= t < 12 else 0
    bx, by = 34, 44 + hop
    d.ellipse([bx + 2, 44 + BIRD.height - 4, bx + BIRD.width - 2, 44 + BIRD.height + 3], fill=SHADOW)
    c.paste(BIRD, (bx, by), BIRD)
    ic = ICON2[item]
    ix, iy = bx - ic.width + 9, by + BIRD.height - ic.height - 4  # held at the left wing (tail is on the right)
    c.paste(ic, (ix, iy), ic)
    d.text((12, 103), f'아이템: {item}', font=f9, fill=GRAY)

    if t >= 3:
        pop = -2 if 3 <= t < 7 else 0
        bw = tw(d, typ, f11b) + 10
        d.rectangle([100, 30 + pop, 100 + bw, 45 + pop], fill=col)
        d.text((105, 31 + pop), typ, font=f11b, fill=WHITE)
        for i, ln in enumerate(job.split('\n')):
            d.text((100, 52 + pop + i * 16), ln, font=f11b, fill=BLACK)
    # mini map of 16
    for i in range(16):
        mx, my = 160 + (i % 4) * 11, 88 + (i // 4) * 7
        g = GROUP[group(DATA[i][0])]
        d.rectangle([mx, my, mx + 8, my + 4], fill=g if i == k else WHITE, outline=g)

    # stats
    box(d, 4, 127, 211, 190)
    d.text((13, 135), '만렙', font=f9, fill=GREEN)
    d.text((40, 135), hi[0], font=f9, fill=BLACK)
    v_hi = min(hi[1], max(0, int((t - 12) / 30 * hi[1]))) if t >= 12 else 0
    bar(d, 13, 149, 150, v_hi / 99, GREEN)
    d.text((172, 146), f'{v_hi:>2}', font=f11b, fill=BLACK)

    d.text((13, 161), '바닥', font=f9, fill=RED)
    d.text((40, 161), lo[0], font=f9, fill=BLACK)
    fill, hit, shk, typing, _ = lo_plan(lo[1], skill)
    v_lo = lo_value(lo[1], t, fill)
    bar(d, 13, 175, 150, v_lo / 99, RED)
    sh = (1 if (t - hit) % 2 == 0 else -1) if hit <= t < hit + shk else 0
    d.text((172 + sh, 172), f'{v_lo:>2}', font=f11b, fill=RED if t >= hit else BLACK)

    # skill
    box(d, 4, 195, 211, 250)
    d.text((13, 203), '필살기', font=f9, fill=GRAY)
    n = max(0, (t - typing) // 2)
    shown = skill[:n]
    if t >= typing:
        fs = f11b if tw(d, skill, f11b) <= 186 else f9
        d.text((14, 222), shown, font=fs, fill=BLACK)
        if n >= len(skill) and (t // 8) % 2 == 0:
            d.polygon([(198, 238), (206, 238), (202, 243)], fill=BLACK)  # ▼ next
    # flash on entry
    if t < 3:
        a = [200, 120, 50][t]
        c = Image.blend(c, Image.new('RGB', c.size, WHITE), a / 255)
    return c


# ---------------- overview (360x450, x3) ----------------
def overview(path):
    W, H = 360, 450
    c, d = canvas(W, H)
    d.rectangle([0, 0, W - 1, 21], fill=BLACK)
    d.text((8, 5), '꿀직장', font=f11b, fill=(240, 200, 32))
    s = 'by 뱁뱁이'
    d.text((W - 8 - tw(d, s, f9), 6), s, font=f9, fill=WHITE)
    t1, t2 = 'MBTI 직장 RPG · 직업표', '너는 무슨 직업 나왔음?'
    d.text(((W - tw(d, t1, f11b)) // 2, 27), t1, font=f11b, fill=BLACK)
    d.text(((W - tw(d, t2, f9)) // 2, 43), t2, font=f9, fill=GRAY)
    cw, ch, gap, x0, y0 = 86, 88, 3, 6, 56
    for i, (typ, job, hi, lo, skill, item) in enumerate(DATA):
        x, y = x0 + (i % 4) * (cw + gap), y0 + (i // 4) * (ch + gap)
        col = GROUP[group(typ)]
        d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=WHITE, outline=BLACK)
        d.rectangle([x + 1, y + 1, x + cw - 2, y + 12], fill=col)
        d.text((x + 4, y + 2), typ, font=f9, fill=WHITE)
        ic = ICON[item]
        c.paste(ic, (x + cw - ic.width - 4, y + 41 - ic.height), ic)
        lines = job.split('\n')
        for j, ln in enumerate(lines):
            d.text((x + 4, y + 16 + j * 12), ln, font=f9, fill=BLACK)
        yy = y + 42
        d.text((x + 4, yy), '▲', font=f7, fill=GREEN)
        d.text((x + 12, yy), f'{hi[0]} {hi[1]}', font=f7, fill=BLACK)
        d.text((x + 4, yy + 11), '▼', font=f7, fill=RED)
        d.text((x + 12, yy + 11), f'{lo[0]} {lo[1]}', font=f7, fill=BLACK)
        sk = skill.replace('"', '')
        d.text((x + 4, yy + 24), '★', font=f7, fill=(224, 160, 24))
        # wrap skill at ~9 chars on a space
        if tw(d, sk, f7) > cw - 16 and ' ' in sk:
            words, l1 = sk.split(' '), ''
            while words and tw(d, (l1 + ' ' + words[0]).strip(), f7) <= cw - 16:
                l1 = (l1 + ' ' + words.pop(0)).strip()
            d.text((x + 12, yy + 24), l1, font=f7, fill=BLACK)
            d.text((x + 6, yy + 33), ' '.join(words), font=f7, fill=BLACK)  # 2nd line starts under the star for room
        else:
            d.text((x + 12, yy + 24), sk, font=f7, fill=BLACK)
    legend = [('SJ', '관리자'), ('SP', '탐험가'), ('NF', '외교관'), ('NT', '분석가')]
    lx = 140
    for g, name in legend:
        d.rectangle([lx, 425, lx + 6, 431], fill=GROUP[g])
        d.text((lx + 9, 424), name, font=f7, fill=GRAY)
        lx += 54
    big = finish(c, 3, 1306)
    big.save(path, quality=95, subsampling=0)


# ---------------- reel ----------------
def reel(path, idx=range(16), part=None, fps=30):
    """idx: which types to visit. part: None (all), 1 or 2 (split into two reels).
    8-bit sound effects (rpg_sfx) are placed on the same frame clock and muxed in."""
    import rpg_sfx
    frames, ev = [], []

    def at(name, frame=None):
        ev.append(((len(frames) if frame is None else frame) / fps, name))

    head = 'MBTI 직장 RPG' + (f' {part}편' if part else '')
    at('start')
    for f in range(int(2.5 * fps)):
        frames.append(grid_screen(cursor=idx[0] if (f // 6) % 2 == 0 else None, title=(head, '캐릭터를 선택하세요')))
    for k in idx:
        # 1.6s: cursor rests on this cell and blinks; the title shows which job it is
        name = DATA[k][1].replace('\n', ' ')
        at('cursor')
        for f in range(int(1.6 * fps)):
            frames.append(grid_screen(cursor=k if (f // 6) % 2 == 0 else None,
                                      title=(f'▶ {DATA[k][0]}', name)))
        at('select', len(frames) - 4)
        start = len(frames)
        skill = DATA[k][4]
        lo_v = DATA[k][3][1]
        fill, hit, shk, typing, length = lo_plan(lo_v, skill)
        last_px, last_tick = 0, -9
        for t in range(length):
            if t == 3:
                at('pop')
            if 12 <= t <= 42 and (t - 12) % 3 == 0:          # green bar ticks, rising
                at(('tick', 400 + (t - 12) * 28))
            if fill and LO0 <= t < LO0 + fill + 1:             # red bar: one tick per visible growth step
                px = int(148 * lo_value(lo_v, t, fill) / 99)
                if px > last_px and t - last_tick >= (1 if lo_v < 10 else 2):
                    up = lo_v >= 90                            # 99 in the worst slot climbs like a disaster
                    at(('tick', 400 + px * 6 if up else 700 - px * 6))
                    last_tick = t
                last_px = px
            if t == hit:
                at('bbak' if lo_v == 0 else 'alarm' if lo_v >= 90 else 'buzz')
            if t >= typing and (t - typing) % 2 == 0 and (t - typing) // 2 < len(skill) and skill[(t - typing) // 2] != ' ':
                at('type')
            frames.append(stat_screen(k, t))
    end2 = '내 유형 없으면 2편에서' if part == 1 else '댓글에 너의 직업 남기기'
    at('end')
    for f in range(int(4.5 * fps)):
        if f >= 20 and f % 20 == 0:
            at('blink')
        frames.append(grid_screen(cursor=None, blink=(f // 10) % 2 == 0,
                                  title=('너는 무슨 직업 나왔음?', end2), press=True))
    total = len(frames) / fps
    wav = path[:-4] + '.wav'
    rpg_sfx.render(ev, total, wav, music=True)
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                             '-s', '1080x1350', '-r', str(fps), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast',
                             '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                             '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for fr in frames:
        proc.stdin.write(finish(fr, 5, 1300).tobytes())
    proc.stdin.close(); proc.wait()
    os.remove(wav)
    print(path, round(total, 1), 's', len(ev), 'sfx')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/rpg'
    os.makedirs(out, exist_ok=True)
    if 'preview' in sys.argv:
        finish(grid_screen(cursor=0), 5, 1300).save(out + '/p_grid.png')
        for k in (0, 7, 11, 15):
            finish(stat_screen(k, 200), 5, 1300).save(out + f'/p_stat{k}.png')
        overview(out + '/p_overview.jpg')
    else:
        overview(out + '/mbti_rpg.jpg')
        reel(out + '/reel_mbti_rpg.mp4')
        reel(out + '/reel_mbti_rpg_part1.mp4', list(range(8)), 1)   # SJ + SP
        reel(out + '/reel_mbti_rpg_part2.mp4', list(range(8, 16)), 2)  # NF + NT
