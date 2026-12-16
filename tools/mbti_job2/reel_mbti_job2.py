"""Reel: MBTI별 천직 (MBTI 직업 2편) — 단점이 스펙이 되는 직업. Same frame as tools/reel_mbti.py (1편).

  python3 tools/mbti_job2/reel_mbti_job2.py <repo root> <out.mp4> [frames dir]

Every bird is drawn at the same scale (K), feet on one line. Text, tags, bubbles and the stamp are code.
No sound in this draft. Planning doc: project doc 23_MBTI_천직_시리즈_기획.
"""
import subprocess, math, sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = sys.argv[1]; OUT = sys.argv[2]; SNAP = sys.argv[3] if len(sys.argv) > 3 else None
sys.path.insert(0, os.path.join(ROOT, "tools"))
from cutout import cutout

W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
_fc = {}
def JUA(s):
    if ("j", s) not in _fc: _fc[("j", s)] = ImageFont.truetype(f"{FD}/Jua-Regular.ttf", s)
    return _fc[("j", s)]
def GAEGU(s):
    if ("g", s) not in _fc: _fc[("g", s)] = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", s)
    return _fc[("g", s)]

A = "assets/"
CARDS = [  # type, 단점 딱지, 천직, 한마디, 그림, 1편에서 이 직업을 맡았던 유형(재배치), 배경
    ("ISTJ", "쪼잔함", "회계 감사", "1원 차이 찾았다. 짜릿해.", A + "mbti/m10.png", "ESFP", (214, 226, 240)),
    ("ISFJ", "과몰입", "손편지 대필 작가", "남의 고백 쓰다가 내가 욺", A + "mbti_like/props/isfj_l.png", None, (255, 228, 225)),
    ("ESTJ", "잔소리", "군대 교관", "명령엔 토 달지 마. (끝)", A + "mbti/m12.png", "ENTP", (226, 234, 206)),
    ("ESFJ", "수다", "동네 미용실 원장", "그래서 그 집 딸은 어떻게 됐어?", A + "mbti_job2/esfj.png", None, (206, 238, 236)),
    ("ISTP", "연락 두절", "등대지기", "갈매기도 말 안 검. 최고.", A + "mbti/m11.png", "ENFP", (208, 232, 250)),
    ("ISFP", "예쁜 것만 밝힘", "꽃집 사장", "제일 예쁜 건 안 팔아요", A + "mbti_job2/isfp.png", None, (255, 240, 205)),
    ("ESTP", "무계획", "무인도 생존 유튜버", "살아남는 건 쉬움. 편집이 귀찮음.", A + "mbti/m14.png", "ESFJ", (255, 222, 200)),
    ("ESFP", "혼자 신남", "야구장 응원단장", "지고 있는데 제일 신남", A + "mbti_job2/esfp.png", None, (255, 214, 232)),
    ("INFJ", "낯가림", "심야 라디오 작가", "얼굴 안 보고 하는 위로 전문", A + "mbti_like/props/infj_l.png", None, (226, 214, 242)),
    ("INFP", "새벽 감성", "플레이리스트 채널 주인", "제목 짓는 데만 3시간", A + "mbti_like/props/infp_l.png", None, (232, 222, 250)),
    ("ENFJ", "칭찬 남발", "유치원 선생님", "숨 쉬었어? 우와 대단해!", A + "mbti_job2/enfj.png", None, (246, 216, 216)),
    ("ENFP", "시작만 함", "언박싱 리뷰어", "뜯는 것까지가 제 일이에요", A + "mbti_like/props/enfp_l.png", None, (250, 236, 200)),
    ("INTJ", "꿍꿍이", "방탈출 설계자", "아무도 못 나감. 완벽해.", A + "mbti_job2/intj.png", None, (210, 236, 244)),
    ("INTP", "딴 길로 샘", "도서관 사서", "쉿. 지금 읽는 중. (정리는 내일)", A + "mbti/m09.png", "ESTP", (216, 240, 226)),
    ("ENTP", "청개구리", "게임 버그 테스터", "하지 말라는 것만 함. 월급 나옴.", A + "mbti_like/props/entp_h.png", None, (228, 220, 206)),
    ("ENTJ", "독재", "패키지여행 가이드", "자유 시간 7분 드립니다.", A + "mbti_job2/entj.png", None, (224, 224, 236)),
]
CREAM = (255, 246, 214); INK = (40, 30, 30); RED = (220, 70, 70)
K = 0.95                 # one scale for all 16 drawings (tallest one, INTP with books, is 689px -> 655px)
FEET_Y = 1310            # every bird stands on this line
HOOK, DUR, END = 2.0, 3.2, 4.0
REF_PINK = np.array([236, 161, 156])

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def fit(font_fn, text, size, max_w):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    while size > 20 and d.textlength(text, font=font_fn(size)) > max_w: size -= 2
    return size

def load(path, fix_pink=False):
    im = cutout(os.path.join(ROOT, path))
    if fix_pink:   # ISFP came out a touch lighter than the reference pink: move the body colour onto it
        a = np.asarray(im).astype(np.int16).copy(); rgb = a[..., :3]
        m = (np.abs(rgb - REF_PINK).sum(2) < 60) & (a[..., 3] > 200)
        med = np.median(rgb[m], axis=0); rgb[m] = np.clip(rgb[m] + (REF_PINK - med).round().astype(np.int16), 0, 255)
        im = Image.fromarray(a.astype(np.uint8), "RGBA")
    return im.resize((round(im.width * K), round(im.height * K)), Image.LANCZOS)

def txt(d, xy, s, font, fill, anchor="mm", stroke=0, sf=None):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)

def bubble_layer(text, cy):
    size = fit(GAEGU, text, 58, 750); f = GAEGU(size)   # 750: bubble stays left of x=950 (Instagram buttons on the right)
    l, t, r, b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), text, font=f)
    w, h = r - l + 70, 104
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, y0 = (W - w) // 2, cy - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=30, fill=(255, 255, 255, 255), outline=(30, 30, 30, 255), width=4)
    d.polygon([(W // 2 - 22, y0 + 2), (W // 2 + 22, y0 + 2), (W // 2 + 4, y0 - 34)], fill=(255, 255, 255, 255))
    d.line([(W // 2 - 22, y0), (W // 2 + 4, y0 - 34), (W // 2 + 22, y0)], fill=(30, 30, 30, 255), width=4)
    d.text((W // 2, cy), text, font=f, fill=(30, 30, 30, 255), anchor="mm")
    return lay, (x0, y0 - 34, x0 + w, y0 + h), size

def fade(layer, a):
    if a >= 0.999: return layer
    out = layer.copy(); out.putalpha(out.getchannel("A").point(lambda v: round(v * a))); return out

STAMP_F = GAEGU(40)
def finish(fr):
    d = ImageDraw.Draw(fr)
    d.text((40, 1590), "@baepbaep_official", font=STAMP_F, fill=(255, 255, 255, 170), stroke_width=2, stroke_fill=(120, 120, 120, 120))
    return fr.convert("RGB")

def spec_stamp():
    f = JUA(54); lay = Image.new("RGBA", (200, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([8, 12, 192, 98], radius=16, outline=(225, 45, 45, 255), width=6, fill=(255, 255, 255, 235))
    d.text((100, 55), "스펙", font=f, fill=(225, 45, 45, 255), anchor="mm")
    return lay.rotate(10, expand=True, resample=Image.BICUBIC)
SPEC = spec_stamp()

proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
fc = [0]; report = {"cards": []}
def emit(fr, tag=None):
    rgb = finish(fr); proc.stdin.write(rgb.tobytes())
    if SNAP and tag: rgb.save(os.path.join(SNAP, f"{tag}.jpg"), quality=90)
    fc[0] += 1

# ---------- hook (2.0 s): everything is on screen from the very first frame
op = load(A + "mbti/m00.png")
hook_bub, hb_box, _ = bubble_layer("내 유형 나올 때까지 멈춰!", 1455)
for f in range(round(HOOK * FPS)):
    t = f / FPS
    fr = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(fr)
    p = 1 + 0.06 * math.sin(min(t / 0.45, 1) * math.pi)          # one soft pulse, never smaller than full size
    txt(d, (W // 2, 300), "성격 고치지 말고", JUA(round(108 * p)), INK)
    txt(d, (W // 2, 440), "직업을 바꾸자", JUA(round(132 * p)), RED, stroke=4, sf=(255, 255, 255))
    txt(d, (W // 2, 560), "MBTI별 천직 16", JUA(54), (110, 95, 90))
    fr.alpha_composite(op, ((W - op.width) // 2, 1350 - op.height + round(8 * math.sin(t * 6))))
    fr.alpha_composite(hook_bub)
    emit(fr, "hook_first" if f == 0 else ("hook_mid" if f == 30 else None))

# ---------- 16 cards (3.2 s each)
styles = ["left", "pop", "drop", "right", "spin", "rise"]
order = [styles[(k * 5 + (k // 3)) % len(styles)] for k in range(16)]
prev_bg = CREAM
for k, (ty, weak, job, line, path, came, bg) in enumerate(CARDS):
    bird = load(path, fix_pink=(ty == "ISFP")); st = order[k]
    bub, bub_box, bub_size = bubble_layer(line, 1450)
    job_size = fit(JUA, job, 84, 960); wf = JUA(52)
    md = ImageDraw.Draw(Image.new("L", (1, 1)))
    ww = md.textlength(weak, font=wf); jw = md.textlength(job, font=JUA(job_size))
    pill = [W // 2 - ww / 2 - 34, 422, W // 2 + ww / 2 + 34, 502]
    spec_xy = (round(pill[2] + 14), 398)
    bird_xy = ((W - bird.width) // 2, FEET_Y - bird.height)
    report["cards"].append({"type": ty, "job_font": job_size, "job_w": round(jw), "bubble_font": bub_size, "bubble_box": bub_box,
                            "weak_w": round(ww), "spec_right": spec_xy[0] + SPEC.width, "bird_box": [bird_xy[0], bird_xy[1], bird_xy[0] + bird.width, FEET_Y],
                            "bird_size": bird.size})

    def texts(fr, t):
        d = ImageDraw.Draw(fr)
        txt(d, (W // 2, 120), "MBTI별 천직", JUA(46), (90, 80, 80))
        if came:
            s = f"1편에서 {came}가 못 버틴 자리"; f_ = JUA(34); w_ = d.textlength(s, font=f_)
            d.rounded_rectangle([W // 2 - w_ / 2 - 24, 166, W // 2 + w_ / 2 + 24, 222], radius=28, fill=(98, 92, 170))
            txt(d, (W // 2, 194), s, f_, (255, 255, 255))
        sl = back((t - 0.03) / 0.22)
        txt(d, (W // 2, 320), ty, JUA(round(150 * max(0.05, sl))), INK, stroke=6, sf=(255, 255, 255))
        wa = ease((t - 0.22) / 0.15)
        if wa > 0.02:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle(pill, radius=40, fill=(240, 240, 240, 255), outline=(150, 150, 150, 255), width=3)
            ld.text((W // 2, 462), weak, font=wf, fill=(110, 110, 110, 255), anchor="mm")
            sa = ease((t - 0.50) / 0.14)
            if sa > 0: ld.line([pill[0] + 22, 462, pill[0] + 22 + (pill[2] - pill[0] - 44) * sa, 462], fill=(110, 110, 110, 255), width=6)
            fr.alpha_composite(fade(lay, wa))
        if t > 0.66:
            s = 1 + 1.2 * (1 - ease((t - 0.66) / 0.16))
            sp = SPEC if s < 1.01 else SPEC.resize((round(SPEC.width * s), round(SPEC.height * s)), Image.BICUBIC)
            fr.alpha_composite(sp, (spec_xy[0] - (sp.width - SPEC.width) // 2, spec_xy[1] - (sp.height - SPEC.height) // 2))
        ja = ease((t - 0.85) / 0.18)
        if ja > 0.02:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.text((W // 2, 588 + round(26 * (1 - ja))), job, font=JUA(job_size), fill=RED + (255,), anchor="mm", stroke_width=4, stroke_fill=(255, 255, 255, 255))
            fr.alpha_composite(fade(lay, ja))
        if t > 1.10: fr.alpha_composite(fade(bub, ease((t - 1.10) / 0.12)))

    still = None
    for f in range(round(DUR * FPS)):
        t = f / FPS
        if t >= 1.3:                      # everything but the bird has settled: reuse one cached frame
            if still is None:
                still = Image.new("RGBA", (W, H), bg + (255,)); texts(still, t)
            fr = still.copy()
            fr.alpha_composite(bird, (bird_xy[0], bird_xy[1] + round(6 * math.sin((t - 0.3) * 10))))
        else:
            wipe = ease(t / 0.18)
            fr = Image.new("RGBA", (W, H), prev_bg + (255,)); bgl = Image.new("RGBA", (W, H), bg + (255,))
            if st in ("left", "spin"): fr.paste(bgl.crop((0, 0, round(W * wipe), H)), (0, 0))
            elif st == "right":        fr.paste(bgl.crop((W - round(W * wipe), 0, W, H)), (W - round(W * wipe), 0))
            else:                      fr.paste(bgl.crop((0, 0, W, round(H * wipe))), (0, 0))
            e = ease(t / 0.28); bx, by = bird_xy; im = bird
            if st == "left":    bx -= round(900 * (1 - e))
            elif st == "right": bx += round(900 * (1 - e))
            elif st == "drop":  by -= round(1100 * (1 - e) ** 2)
            elif st == "rise":  by += round(900 * (1 - e))
            elif st == "pop":
                s = max(0.1, back(t / 0.3)); im = bird.resize((max(1, round(bird.width * s)), max(1, round(bird.height * s))))
                bx, by = (W - im.width) // 2, bird_xy[1] + (bird.height - im.height)
            elif st == "spin":
                s = max(0.1, ease(t / 0.3))
                im = bird.resize((max(1, round(bird.width * s)), max(1, round(bird.height * s)))).rotate(360 * (1 - s), expand=True, resample=Image.BICUBIC)
                bx, by = (W - im.width) // 2, bird_xy[1] + (bird.height - im.height) // 2
            if t > 0.3: by += round(6 * math.sin((t - 0.3) * 10))
            fr.alpha_composite(im, (bx, by))      # bird first, words on top of it
            texts(fr, t)
        emit(fr, f"card_{k + 1:02d}_{ty}" if f == round(2.4 * FPS) else (f"anim_{k + 1:02d}_{ty}_{f:02d}" if (k in (0, 5, 13) and f in (4, 16, 24, 31)) else None))
    prev_bg = bg

# ---------- ending (4.0 s)
end = load(A + "emotes/emo_12.png")   # 사랑해. emo_19(응원해)는 깃발 + 각오한 눈썹이라 바로 앞 ENTJ 카드와 겹쳐 보여 바꿈
end_bub, eb_box, eb_size = bubble_layer("천직 찾아 주고 싶은 친구한테 보내기", 1455)
for f in range(round(END * FPS)):
    t = f / FPS
    fr = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(fr)
    txt(d, (W // 2, 320), "쓸모없는 성격은 없음", JUA(round(96 * max(0.2, back(t / 0.3)))), INK)
    if t > 0.9: txt(d, (W // 2, 460), "자리가 틀렸을 뿐", JUA(round(120 * max(0.2, back((t - 0.9) / 0.3)))), RED, stroke=4, sf=(255, 255, 255))
    fr.alpha_composite(end, ((W - end.width) // 2, 1350 - end.height + round(6 * math.sin(t * 8))))
    if t > 1.8: fr.alpha_composite(fade(end_bub, ease((t - 1.8) / 0.2)))
    emit(fr, "end_1" if f == 20 else ("end_2" if f == 100 else None))

proc.stdin.close(); proc.wait()
report["frames"] = fc[0]; report["seconds"] = round(fc[0] / FPS, 2); report["end_bubble_font"] = eb_size; report["end_bubble_box"] = eb_box
print(json.dumps(report, ensure_ascii=False))
