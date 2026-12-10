"""뱁크셔 & 해서웨이 메가트렌드 보고 릴스 (v2).

캐러셀 9장(posts/megatrend_v8)을 그대로 쓰되,
- 그림을 0.82배로 줄여 가운데에 둔다(키 큰 폰에서 좌우가 잘려도 말풍선까지 보이게).
- 위 230px(앱 상단바)과 아래 440px(계정·캡션·버튼)은 비운다.
- 첫 프레임부터 큰 훅 문구가 보인다. 훅이 끝나면 작은 제목으로 줄어든다.
- 글이 있는 컷은 3초 이상.
컷마다 등장 방식이 다르다(같은 효과를 되풀이하지 않는다).
"""
import sys, subprocess, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

FD = "/home/claude/fonts"
SRC = sys.argv[1] if len(sys.argv) > 1 else "posts/megatrend_v8"
OUT = sys.argv[2] if len(sys.argv) > 2 else "posts/reels/reel_megatrend.mp4"
W, H, FPS = 1080, 1920, 30
BG = (238, 233, 226)
BW, BH = 886, 1108                     # 그림 상자(4:5)
BX, BY = (W - BW) // 2, 340            # 평소 자리
HOOK = 2.4                             # 훅이 크게 보이는 시간
random.seed(7)

def JUA(s): return ImageFont.truetype(f"{FD}/Jua-Regular.ttf", s)
slides = [Image.open(f"{SRC}/0{i}.jpg").convert("RGB") for i in range(1, 10)]

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def box(img, dx=0, dy=0, scale=1.0, rot=0, focus=(0.5, 0.5), bright=1.0):
    """1080x1350 상자 안에서 그림을 움직인다(상자 밖은 잘린다)."""
    b = Image.new("RGB", (1080, 1350), BG)
    if scale != 1.0:
        sw, sh = round(1080 * scale), round(1350 * scale)
        big = img.resize((sw, sh), Image.LANCZOS)
        if scale > 1:
            fx, fy = focus
            x0 = min(max(round(fx * sw - 540), 0), sw - 1080); y0 = min(max(round(fy * sh - 675), 0), sh - 1350)
            im = big.crop((x0, y0, x0 + 1080, y0 + 1350)); ox, oy = 0, 0
        else:
            im = big; ox, oy = (1080 - sw) // 2, (1350 - sh) // 2
    else:
        im, ox, oy = img, 0, 0
    if bright != 1.0: im = ImageEnhance.Brightness(im).enhance(bright)
    if rot:
        im = im.convert("RGBA").rotate(rot, resample=Image.BICUBIC, expand=True)
        b.paste(im, (540 - im.width // 2 + dx, 675 - im.height // 2 + dy), im)
    else:
        b.paste(im, (ox + dx, oy + dy))
    return b

SHADOW = Image.new("RGBA", (W, H), (0, 0, 0, 0))
def _shadow(x, y, w, h):
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle([x - 4, y + 6, x + w + 4, y + h + 16], radius=18, fill=(70, 50, 40, 70))
    return s.filter(ImageFilter.GaussianBlur(12))
SH_NORMAL = _shadow(BX, BY, BW, BH)

def fit(text, size, maxw):
    f = JUA(size)
    while f.getlength(text) > maxw: size -= 2; f = JUA(size)
    return f

H1, H2 = "전략 보고하다가", "인류 멸망까지 간 뱁새"
F1, F2 = fit(H1, 104, 850), fit(H2, 104, 850)
TITLE = "뱁크셔 & 해서웨이 중장기 전략 보고"
FT = fit(TITLE, 46, 840)

def outlined(d, xy, text, font, fill, stroke=8):
    d.text(xy, text, font=font, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(30, 22, 22))

def compose(b, T):
    """b: 1080x1350 상자 그림, T: 영상 전체 시간(초)."""
    fr = Image.new("RGB", (W, H), BG).convert("RGBA")
    k = ease((T - HOOK) / 0.5)                           # 0: 훅(그림 작게, 아래) → 1: 평소
    s = 0.86 + 0.14 * k
    w, h = round(BW * s), round(BH * s)
    x, y = (W - w) // 2, round(BY + (1 - k) * 170)
    fr.alpha_composite(SH_NORMAL if k >= 1 else _shadow(x, y, w, h))
    fr.paste(b.resize((w, h), Image.LANCZOS), (x, y))
    d = ImageDraw.Draw(fr)
    if k < 1:                                            # 훅: 첫 프레임부터 크게
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        outlined(ld, (W // 2, 296), H1, F1, (255, 255, 255))
        outlined(ld, (W // 2, 416), H2, F2, (255, 214, 90))
        if k > 0: lay.putalpha(lay.getchannel("A").point(lambda v: round(v * (1 - k))))
        fr.alpha_composite(lay)
    if k > 0:                                            # 작은 제목
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((W // 2, 284), TITLE, font=FT, fill=(60, 45, 45), anchor="mm")
        if k < 1: lay.putalpha(lay.getchannel("A").point(lambda v: round(v * k)))
        fr.alpha_composite(lay)
    return fr.convert("RGB")

# ---- 컷별 연출 (t: 그 컷 안에서 흐른 시간, 초)
def c1(t): return box(slides[0], scale=1.0 + 0.05 * min(t / 3.0, 1), focus=(0.5, 0.8))
def c2(t): return box(slides[1], dx=round(1080 * (1 - ease(t / 0.35)))) if t < 0.35 else box(slides[1], scale=1 + 0.02 * min((t - 0.35) / 3, 1))
def c3(t): return box(slides[2], scale=max(0.3, 0.3 + 0.7 * back(t / 0.4)) if t < 0.4 else 1.0, rot=6 * (1 - min(t / 0.4, 1)))
def c4(t):
    k = min(t / 0.45, 1); y = round(-1400 * (1 - k) ** 2) if k < 1 else 0
    if 0.45 <= t < 0.62: y = round(-18 * math.sin((t - 0.45) / 0.17 * math.pi))
    return box(slides[3], dy=y)
def c5(t): return Image.blend(box(slides[3]), box(slides[4]), ease(t / 0.5)) if t < 0.5 else box(slides[4])
def c6(t): return box(slides[5], bright=0.0 if t < 0.15 else min(1, 0.25 + (t - 0.15) / 0.5 * 0.75), scale=1 + 0.04 * min(t / 3.4, 1), focus=(0.5, 0.45))
def c7(t):
    sh = 22 * max(0, 1 - t / 0.8)
    b = box(slides[6], dx=round(random.uniform(-sh, sh)), dy=round(random.uniform(-sh, sh)))
    if t < 0.3: b = Image.blend(b, Image.new("RGB", b.size, (220, 30, 30)), 0.55 * (1 - t / 0.3))
    return b
def c8(t): return box(slides[7], dy=round(1500 * (1 - ease(t / 0.5))))
def c9(t): return box(slides[8], scale=1.0 if t < 1.4 else 1.0 + 0.06 * ease((t - 1.4) / 2.6), focus=(0.6, 0.4))

CUTS = [(3.2, c1), (3.2, c2), (3.2, c3), (3.2, c4), (3.4, c5), (3.4, c6), (3.6, c7), (3.8, c8), (4.6, c9)]

def main():
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    T = 0.0
    for dur, fn in CUTS:
        for f in range(round(dur * FPS)):
            proc.stdin.write(compose(fn(f / FPS), T).tobytes()); T += 1 / FPS
    proc.stdin.close(); proc.wait()
    print(OUT, round(T, 1), "s")

if __name__ == "__main__":
    main()
