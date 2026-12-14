"""Reel: 뱁뱁이 MBTI 사전 — type a type into the search bar, a dictionary card with one-line definition pops up.

Usage: python3 reel_mbti_dict.py <repo> <new_art_dir> <out.mp4> [preview.jpg]
  - every type lasts exactly 2 bars of the 132 BPM theme (3.636 s), so cuts and sound effects land on the beat
  - the 16-cell overview is shown ONLY in the hook (user request 2026-12-14); the ending is a comment call-to-action
"""
import sys, os, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops

REPO, NEW, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PREVIEW = sys.argv[4] if len(sys.argv) > 4 else None
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutout import cutout
import rpg_sfx_ref as S   # square/noise helpers and the theme composed for the 직업 선택 reel

W, H, FPS = 1080, 1920, 30
E = 60 / S.BPM / 2            # one eighth note
PER = 16 * E                  # one type = 2 bars
HOOK = 16 * E
TAIL = 0.9
TOTAL = HOOK + 17 * PER + TAIL
FD = "/home/claude/fonts"
JUA = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", s)
GAEGU = lambda s: ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", s)
def SERIF(s):
    for i in range(8):
        f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", s, index=i)
        if "KR" in f.getname()[0]: return f
    return f

BG, INK, PAPER = (255, 236, 170), (25, 22, 22), (255, 253, 245)
BROWN, YEL = (110, 85, 50), (255, 225, 77)
GC = {"SJ": (70, 140, 210), "SP": (235, 170, 40), "NF": (90, 170, 110), "NT": (150, 110, 210)}
def grp(t):
    if "N" in t and "T" in t: return "NT"
    if "N" in t and "F" in t: return "NF"
    if "S" in t and "J" in t: return "SJ"
    return "SP"

P = "assets/mbti_like/props/"
D = [("ISTJ", "잇티제", "계획이 틀어지면 하루가 끝나는", "인간 엑셀", "NEW:istj_h_clean.png"),
     ("ISFJ", "잇프제", "괜찮다고 해 놓고 다 기억하는", "저장 장치", "NEW:isfj.png"),
     ("ESTJ", "엣티제", "약속 10분 전에 와서 시계 보는", "시간 경찰", P + "estj_h.png"),
     ("ESFJ", "엣프제", "친구 생일을 본인보다 먼저 챙기는", "걸어 다니는 달력", "assets/emotes/emo_20.png"),
     ("ISTP", "잇팁", "아무도 없는 집에서 제일 신나는", "혼자 놀기 고수", P + "istp_l.png"),
     ("ISFP", "잇프피", "하늘 예쁘면 가다 말고 찍는", "노을 수집가", P + "isfp_l.png"),
     ("ESTP", "엣팁", "내기만 걸리면 갑자기 진지해지는", "승부사", P + "entp_l.png"),
     ("ESFP", "엣프피", "새 옷 사면 약속부터 잡는", "오늘의 주인공", P + "esfp_l.png"),
     ("INFJ", "인프제", "웃으면서 속으로 손절하는", "미소 천사", P + "infj_h.png"),
     ("INFP", "인프피", "샤워하면서 영화 한 편 찍는", "감독", "NEW:infp.png"),
     ("ENFJ", "엔프제", "친구가 울기도 전에 휴지부터 꺼내는", "위로 담당", "NEW:enfj.png"),
     ("ENFP", "엔프피", "별거 아닌 얘기에도 박수 치는", "리액션 부자", "assets/emotes/emo_24.png"),
     ("INTJ", "인티제", "위로해 달랬더니 해결책 3개 들고 오는", "해결사", P + "estj_l.png"),
     ("INTP", "인팁", "궁금하면 새벽 4시까지 파는", "검색 요정", P + "intp_l.png"),
     ("ENTP", "엔팁", "진지한 분위기를 3초 만에 깨는", "드립 장인", "assets/emotes/emo_05.png"),
     ("ENTJ", "엔티제", "쉬는 날에도 목표가 있는", "자기계발 기계", P + "intj_l.png")]

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.9): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def art(p, body=280, hmax=432, wmax=640):
    """Cut the drawing out and scale it so the pink body is the same height on every card."""
    path = os.path.join(NEW, p[4:]) if p.startswith("NEW:") else os.path.join(REPO, p)
    im = cutout(path, 900); im = im.crop(im.getbbox())
    a = np.asarray(im).astype(int)
    m = (abs(a[..., 0] - 236) < 28) & (abs(a[..., 1] - 163) < 28) & (abs(a[..., 2] - 158) < 28) & (a[..., 3] > 200)
    rows = np.where(m.sum(1) > 8)[0]; ph = rows.max() - rows.min() + 1
    k = min(body / ph, hmax / im.height, wmax / im.width)
    if "emo_09" in p: k = min(350 / im.height, 620 / im.width)   # only the head shows above the blanket
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


def plan_sheet(stage):
    """ISTJ's day plan as a generic spreadsheet. stage 0: all on track, 1: bus missed, 2: everything after is an error."""
    w, h = 400, 372; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=14, fill="white", outline=INK, width=5)
    d.rounded_rectangle([0, 0, w - 1, 52], radius=14, fill=(222, 226, 232), outline=INK, width=5)
    d.rectangle([5, 40, w - 6, 52], fill=(222, 226, 232)); d.line([(0, 52), (w, 52)], fill=INK, width=5)
    for i, c in enumerate([(236, 110, 100), (240, 190, 70), (120, 190, 110)]):
        d.ellipse([16 + i * 26, 18, 32 + i * 26, 34], fill=c)
    d.text((100, 27), "오늘계획.xlsx", font=JUA(30), fill=INK, anchor="lm")
    cols = [5, 108, 300, w - 6]; rh = 54; y0 = 52
    rows = [("시간", "할 일", ""), ("07:00", "기상", "ok"), ("07:10", "샤워", "ok"), ("07:25", "버스 탑승", "x" if stage >= 1 else "ok"),
            ("08:00", "출근", "err" if stage >= 2 else ""), ("09:00", "인생", "err" if stage >= 2 else "")]
    for r, (a, b, st) in enumerate(rows):
        y = y0 + r * rh
        if r == 0: d.rectangle([5, y, w - 6, y + rh], fill=(232, 240, 250))
        if st in ("x", "err"): d.rectangle([5, y + 2, w - 6, y + rh], fill=(255, 222, 218))
        col = (200, 40, 40) if st in ("x", "err") else INK
        if st == "err":
            d.text(((cols[0] + cols[1]) // 2, y + rh // 2 + 2), a, font=JUA(30), fill=col, anchor="mm")
            d.text(((cols[1] + cols[3]) // 2, y + rh // 2 + 2), "#오류!", font=JUA(32), fill=col, anchor="mm")
        else:
            d.text(((cols[0] + cols[1]) // 2, y + rh // 2 + 2), a, font=JUA(30), fill=col, anchor="mm")
            d.text(((cols[1] + cols[2]) // 2, y + rh // 2 + 2), b, font=JUA(32 if r else 30), fill=col, anchor="mm")
            cx, cy = (cols[2] + cols[3]) // 2, y + rh // 2
            if st == "ok": d.line([(cx - 16, cy), (cx - 4, cy + 12), (cx + 18, cy - 14)], fill=(40, 150, 70), width=7)
            if st == "x": d.line([(cx - 14, cy - 14), (cx + 14, cy + 14)], fill=col, width=7); d.line([(cx + 14, cy - 14), (cx - 14, cy + 14)], fill=col, width=7)
        d.line([(5, y + rh), (w - 6, y + rh)], fill=(200, 205, 212), width=2)
    for x in cols[1:3]:
        d.line([(x, y0), (x, y0 + rh * (3 if stage >= 2 else 6))], fill=(200, 205, 212), width=2)
        if stage >= 2: d.line([(x, y0 + rh * 4), (x, y0 + rh * 4)], fill=(200, 205, 212), width=2)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=14, outline=INK, width=5)
    return im
SHEETS = [plan_sheet(i) for i in range(3)]
ARTS = [art(d[4]) for d in D]
ISTJ_ART = art(D[0][4], body=230, hmax=360, wmax=420)
THUMBS = [a.resize((max(1, round(a.width * 0.285)), max(1, round(a.height * 0.285))), Image.LANCZOS) for a in ARTS]
CTA_ART = art("assets/emotes/emo_11.png", body=300, hmax=460)

# ---------------------------------------------------------------- static pieces
def text_layer(s, font, fill, stroke=0):
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), s, font=font, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), s, font=font, fill=fill, stroke_width=stroke, stroke_fill=INK)
    return im

def searchbar_base():
    im = Image.new("RGBA", (W, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 10, 1020, 120], radius=55, fill="white", outline=INK, width=6)
    d.ellipse([100, 38, 150, 88], outline=INK, width=7); d.line([(142, 82), (166, 106)], fill=INK, width=8)
    return im
BAR = searchbar_base(); BAR_Y = 420; BARF = JUA(66)

def draw_bar(fr, text, t):
    fr.paste(BAR, (0, BAR_Y), BAR); d = ImageDraw.Draw(fr)
    d.text((196, BAR_Y + 65), text, font=BARF, fill=INK, anchor="lm")
    if int(t / 0.3) % 2 == 0:
        w = d.textlength(text, font=BARF); d.rectangle([204 + w, BAR_Y + 35, 210 + w, BAR_Y + 95], fill=INK)

def header(n):
    """Small title + 16 progress cells, the first n filled."""
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W // 2, 60), "뱁뱁이 MBTI 사전", font=JUA(60), fill=BROWN, anchor="mm")
    cw = 52; x0 = (W - 16 * cw - 3 * 14) // 2
    for k in range(16):
        x = x0 + k * cw + (k // 4) * 14; c = GC[grp(D[k][0])]
        d.rounded_rectangle([x + 3, 130, x + cw - 3, 176], radius=10, fill=c if k < n else (255, 250, 225), outline=c, width=4)
    d.text((W // 2, 220), f"{n} / 16", font=JUA(36), fill=(150, 120, 70), anchor="mm")
    return im
HEADERS = [header(n) for n in range(17)]; HEAD_Y = 120

CY, CH = 570, 920     # card layer origin and height (card itself is y 580-1480)
CX = (W + 36) // 2    # visual centre of the card (the index strip takes 36 px on the left)

def card_base(k):
    im = Image.new("RGBA", (W, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = GC[grp(D[k][0])] if k < 16 else (236, 161, 156)
    d.rounded_rectangle([60, 10, 1020, 910], radius=40, fill=PAPER, outline=INK, width=6)
    d.rounded_rectangle([60, 10, 96, 910], radius=18, fill=c, outline=INK, width=6)
    if k < 16:
        t, pr = D[k][0], D[k][1]
        d.text((140, 120), t, font=JUA(124), fill=INK, anchor="lm"); w = d.textlength(t, font=JUA(124))
        d.text((160 + w, 130), f"[{pr}]", font=SERIF(46), fill=(120, 120, 120), anchor="lm"); w2 = d.textlength(f"[{pr}]", font=SERIF(46))
        bx = 180 + w + w2
        d.rounded_rectangle([bx, 98, bx + 120, 162], radius=14, outline=c, width=5); d.text((bx + 60, 130), "명사", font=JUA(40), fill=c, anchor="mm")
        d.line([(130, 196), (990, 196)], fill=(225, 215, 190), width=4)
        d.text((150, 702), "1.", font=SERIF(44), fill=(120, 120, 120), anchor="lm")
    return im

SPEC = []
for k in range(17):
    if k < 16:
        SPEC.append(dict(label=D[k][0], base=card_base(k), art=ARTS[k], art_bottom=648,
                         pre=text_layer(D[k][2], JUA(next(z for z in range(54, 40, -1) if ImageDraw.Draw(Image.new("L",(1,1))).textlength(D[k][2], font=JUA(z)) <= 740)), INK), pre_cx=598, pre_y=702,
                         nick=text_layer(D[k][3], JUA(104), INK), nick_y=815))
    else:
        SPEC.append(dict(label="친구 유형은?", base=card_base(16), art=CTA_ART, art_bottom=520,
                         pre=text_layer("친구 유형 찾아서", JUA(76), INK), pre_y=640,
                         nick=text_layer("보내 주기", JUA(116), INK), nick_y=778))

def card_layer(k, u, rest=False):
    """Card k at local time u (seconds since its search started). rest=True: final still state."""
    sp = SPEC[k]; lay = sp["base"].copy()
    if rest: u = PER
    # illustration: pops at beat 3, then hops on every beat
    if u >= 3 * E:
        a = sp["art"]; s = 0.35 + 0.65 * back((u - 3 * E) / 0.25)
        hop = 0 if (rest or u < 3 * E + 0.25) else -9 * abs(math.sin(math.pi * (u - 3 * E - 0.25) / (2 * E)))
        if s != 1: a = a.resize((max(1, round(a.width * s)), max(1, round(a.height * s))), Image.BILINEAR)
        lay.alpha_composite(a, (sp.get("art_cx", CX) - a.width // 2, round(sp["art_bottom"] - a.height + hop)))
        if False:   # ISTJ plan sheet removed 2026-12-14 (user); kept for reuse. The plan sheet pops in with the bird, the bus row turns red with the highlighter, then everything after errors
            st = 2 if u >= 6 * E else (1 if u >= 5 * E else 0)
            sh = SHEETS[st]; s2 = 0.35 + 0.65 * back((u - 3 * E) / 0.25)
            if s2 != 1: sh = sh.resize((max(1, round(sh.width * s2)), max(1, round(sh.height * s2))), Image.BILINEAR)
            lay.alpha_composite(sh, (330 - sh.width // 2, 432 - sh.height // 2))
    if u >= 4 * E:
        p = sp["pre"]; al = ease((u - 4 * E) / 0.15)
        if al < 1: p = p.copy(); p.putalpha(p.getchannel("A").point(lambda v: int(v * al)))
        lay.alpha_composite(p, (sp.get("pre_cx", CX) - p.width // 2, sp["pre_y"] - p.height // 2))
    if u >= 5 * E:
        n = sp["nick"]; wipe = ease((u - 5 * E) / 0.3); s = 0.7 + 0.3 * back((u - 5 * E) / 0.2)
        x0, x1 = CX - n.width // 2 - 20, CX + n.width // 2 + 20
        ImageDraw.Draw(lay).rounded_rectangle([x0, sp["nick_y"] - 48, x0 + max(24, round((x1 - x0) * wipe)), sp["nick_y"] + 50], radius=12, fill=YEL)
        if s != 1: n = n.resize((max(1, round(n.width * s)), max(1, round(n.height * s))), Image.BILINEAR)
        lay.alpha_composite(n, (CX - n.width // 2, sp["nick_y"] - n.height // 2))
    return lay

DONE = [card_layer(k, PER, rest=True) for k in range(16)]

def fade(lay, a):
    if a >= 1: return lay
    out = lay.copy(); out.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); return out

STAMP = text_layer("@baepbaep_official", GAEGU(40), (120, 95, 60))

# ---------------------------------------------------------------- hook (the only place the 16-cell overview appears)
CS, GX, GY = 202, (W - 4 * 202) // 2, 640
def hook_base():
    fr = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(fr)
    d.text((W // 2, 200), "MBTI 16개", font=JUA(124), fill="white", anchor="mm", stroke_width=8, stroke_fill=INK)
    d.text((W // 2, 340), "사전에서 찾아봄", font=JUA(118), fill=(255, 222, 60), anchor="mm", stroke_width=8, stroke_fill=INK)
    d.text((80, 600), "검색 결과 16건", font=JUA(48), fill=BROWN, anchor="lm")
    for i, dd in enumerate(D):
        x, y = GX + (i % 4) * CS, GY + (i // 4) * CS; c = GC[grp(dd[0])]
        d.rounded_rectangle([x + 8, y + 8, x + CS - 8, y + CS - 8], radius=28, fill=PAPER, outline=c, width=7)
        d.text((x + CS // 2, y + CS - 34), dd[0], font=JUA(38), fill=c, anchor="mm")
    f = GAEGU(54); s = "내 유형 나올 때까지 멈춰!"; w = d.textlength(s, font=f)
    d.rounded_rectangle([W // 2 - w / 2 - 36, 1468, W // 2 + w / 2 + 36, 1548], radius=30, fill="white", outline=INK, width=5)
    d.text((W // 2, 1508), s, font=f, fill=INK, anchor="mm")
    return fr
HOOK_BASE = hook_base()

def hook(t):
    fr = HOOK_BASE.copy()
    draw_bar(fr, "MBTI 뜻", t)
    for i, th in enumerate(THUMBS):
        x, y = GX + (i % 4) * CS, GY + (i // 4) * CS
        ph = t / (2 * E) - (i % 4 + i // 4) * 0.22          # a little wave running across the grid, on the beat
        hop = -9 * max(0.0, math.sin(math.pi * 2 * ph)) if t > 0 else 0
        fr.paste(th, (x + (CS - th.width) // 2, round(y + 140 - th.height + hop)), th)
    return fr

# ---------------------------------------------------------------- frames
def scene(k, u, t):
    fr = Image.new("RGB", (W, H), BG)
    filled = 16 if k == 16 else (k + 1 if u >= 2 * E else k)
    hd = HEADERS[filled]; fr.paste(hd, (0, HEAD_Y), hd)
    label = SPEC[k]["label"]; n = min(len(label), int(u / (E / 2)) + 1)
    draw_bar(fr, label[:n], t)
    if k > 0 and u < 0.22:                                   # previous card drops away while the next type is typed
        a = 1 - ease(u / 0.22); old = fade(DONE[k - 1], a); fr.paste(old, (0, CY + round(40 * (1 - a))), old)
    if u >= 2 * E:
        p = (u - 2 * E) / 0.22; lay = fade(card_layer(k, u), ease(p))
        fr.paste(lay, (0, CY + round((1 - back(p)) * 150)), lay)
    fr.paste(STAMP, (44, 1494), STAMP)
    return fr

def frame_at(t):
    if t < HOOK: return hook(t)
    k = min(16, int((t - HOOK) // PER)); u = (t - HOOK) - k * PER
    fr = scene(k, u, t)
    if k == 0 and u < 0.25: fr = Image.blend(hook(HOOK), fr, ease(u / 0.25))
    return fr

# ---------------------------------------------------------------- sound (all synthesized here)
def section(roots, lead, tr=0):
    n_bars = len(roots); buf = np.zeros(int(S.SR * E * 8 * n_bars) + S.SR)
    for i, n in enumerate(lead or []):
        if n is None: continue
        s = S.sq(S.midi(n + tr), E * 0.9, 0.10, 0.25); j = int(i * E * S.SR); buf[j:j + len(s)] += s
    for b, r in enumerate(roots):
        for q, n in enumerate([r, r + 7, r, r + 7]):
            s = S.tri(S.midi(n + tr), E * 1.8, 0.16); j = int((b * 8 + q * 2) * E * S.SR); buf[j:j + len(s)] += s
    for i in range(8 * n_bars):
        if i % 2 == 1:
            s = S.noise(0.03, 0.035, seed=i); j = int(i * E * S.SR); buf[j:j + len(s)] += s
    return buf[:int(S.SR * E * 8 * n_bars)]

def swipe():   # highlighter: soft rising triangle "슝" (the old noise version was harsh, user 2026-12-14)
    n = int(S.SR * 0.16); f = np.linspace(520, 1040, n); ph = np.cumsum(f) / S.SR
    w = 4 * np.abs((ph % 1.0) - 0.5) - 1; env = np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return w * env * 0.07

def soft(freq, dur, vol, f_end=None):   # triangle blip with a smooth envelope
    n = int(S.SR * dur); f = np.full(n, float(freq)) if f_end is None else np.linspace(freq, f_end, n)
    ph = np.cumsum(f) / S.SR; w = 4 * np.abs((ph % 1.0) - 0.5) - 1
    a = int(S.SR * 0.006); env = np.linspace(1, 0, n) ** 1.6; env[:a] *= np.linspace(0, 1, a)
    return w * env * vol

def build_audio(path):
    keys = [0, 2, 4, 5]                                      # one step brighter for every group of four
    music = np.concatenate([section([41, 43], None)] + [section(S.ROOTS, S.LEAD, tr) for tr in keys]
                           + [section([48, 48], [72, 76, 79, 84, 88, None, 84, None, 91], 5)])
    n = int(S.SR * TOTAL); music = np.concatenate([music, np.zeros(max(0, n - len(music)))])[:n]
    f = int(S.SR * 1.6); music[-f:] *= np.linspace(1, 0, f)
    sfx = np.zeros(n + S.SR)
    def put(t, s):
        i = int(t * S.SR); sfx[i:i + len(s)] += s[:len(sfx) - i]
    put(0.0, S.SOUNDS["start"]())
    for k in range(17):
        t0 = HOOK + k * PER
        for j in range(min(4, len(SPEC[k]["label"])) if k < 16 else 6): put(t0 + j * E / 2, soft(1200, 0.025, 0.05))
        put(t0 + 2 * E, np.concatenate([soft(988, 0.07, 0.10), soft(1319, 0.12, 0.10)])); put(t0 + 3 * E, soft(440, 0.10, 0.10, f_end=880)); put(t0 + 5 * E, swipe())
    put(HOOK + 16 * PER + 7 * E, S.SOUNDS["end"]())
    sfx = sfx[:n]; sfx *= 0.6 / (np.abs(sfx).max() or 1)   # effects quieter than before (0.85)
    music *= 0.15 / (np.abs(music).max() or 1)               # steady low level, no ducking (user preference 2026-12-10)
    mix = np.clip(sfx * 0.8 + music, -0.95, 0.95)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- main
if PREVIEW:
    ts = [0.0, 1.5, HOOK + 0.1, HOOK + 0.3, HOOK + 0.6, HOOK + 0.8, HOOK + 1.2, HOOK + 1.3, HOOK + 2.5,
          HOOK + PER + 0.1, HOOK + 5 * PER + 3, HOOK + 9 * PER + 3, HOOK + 15 * PER + 3, HOOK + 16 * PER + 0.1, HOOK + 16 * PER + 3.5, TOTAL - 0.05]
    sheet = Image.new("RGB", (8 * 270 + 9 * 8, 2 * 480 + 3 * 8), (60, 60, 60))
    for i, t in enumerate(ts):
        sheet.paste(frame_at(t).resize((270, 480), Image.LANCZOS), (8 + (i % 8) * 278, 8 + (i // 8) * 488))
    sheet.save(PREVIEW, quality=88); print("preview", PREVIEW, "total", round(TOTAL, 2)); sys.exit()

tmpv, tmpa = OUT + ".v.mp4", OUT + ".wav"
build_audio(tmpa)
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)
N = round(TOTAL * FPS)
for f in range(N): proc.stdin.write(frame_at(f / FPS).tobytes())
proc.stdin.close(); proc.wait()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmpv, "-i", tmpa, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
os.remove(tmpv); os.remove(tmpa)
print("done", OUT, N, "frames", round(TOTAL, 2), "s")
