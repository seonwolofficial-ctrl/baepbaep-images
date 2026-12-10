"""동화 「다시 만나서 반가워」 릴스판: 동화책 페이지를 넘기는 전환 (1080x1920, 30fps).

완성본 posts/fairy_snow/01~08.jpg(글귀·도장 포함)를 그대로 쓴다.
전환: 현재 장이 왼쪽 책등(경첩)을 축으로 원근감 있게 접히며 넘어가고,
다음 장 위에는 넘어가는 종이의 그림자가 진다.
"""
import math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG = os.environ.get("LANG_OUT", "ko")
NINE = os.environ.get("NINE") == "1"
SRC = f"{ROOT}/posts/fairy_snow" + ("9" if NINE else "") + ("_en" if LANG == "en" else "")
OUT = f"{ROOT}/posts/reels/reel_fairy_snow" + ("9" if NINE else "") + ("_en" if LANG == "en" else "") + ".mp4"
TXT = {
    "ko": ("이 작은 새가", "다음 겨울까지 지킨 것", "뱁뱁이의 겨울 동화", "다시 만나서 반가워"),
    "en": ("What this tiny bird", "kept safe until next winter", "A Winter Tale by BAEPBAEP", "See You Again"),
}[LANG]
FONTS = "/home/claude/fonts"
W, H, FPS = 1080, 1920, 30
PW, PH = 800, 1000                 # 페이지 크기(4:5) — 키 큰 폰에서 좌우가 잘려도 안전하게
PX, PY = (W - PW) // 2, 470        # 위 ~250px 앱 상단바, 아래 ~450px 캡션·버튼 자리 비움

HOLD = [6.5, 5.2, 5.4, 5.4, 4.6, 5.4, 5.0, 7.0] if not NINE else [6.5, 5.2, 5.4, 5.4, 4.6, 5.2, 5.2, 4.6, 7.0]   # 장별 머무는 시간(1장은 훅 포함)
TURN = 1.6                                          # 넘기는 시간
HOOK = 2.6                                          # 훅 문구가 보이는 시간

TITLE = ImageFont.truetype(f"{FONTS}/Jua-Regular.ttf", 66 if os.environ.get("LANG_OUT") != "en" else 54)
SMALL = ImageFont.truetype(f"{FONTS}/GowunDodum-Regular.ttf", 34)
BOOK = ImageFont.truetype(f"{FONTS}/GowunDodum-Regular.ttf", 62)

pages = [Image.open(f"{SRC}/{i:02d}.jpg").convert("RGB").resize((PW, PH), Image.LANCZOS) for i in range(1, (10 if NINE else 9))]


def background():
    """따뜻한 종이색 바탕 + 책 테두리."""
    rng = np.random.default_rng(3)
    base = np.zeros((H, W, 3), float)
    top, bot = np.array([246, 238, 226]), np.array([236, 224, 210])
    for y in range(H):
        base[y] = top + (bot - top) * y / H
    base += rng.normal(0, 3.0, (H, W, 1))
    bg = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(bg)
    # 책 표지(페이지 뒤 두꺼운 판)
    d.rounded_rectangle((PX - 22, PY - 18, PX + PW + 22, PY + PH + 26), 18, fill=(196, 150, 142))
    # 페이지 두께(오른쪽·아래 종이 결)
    for k in range(6, 0, -1):
        c = 250 - k * 6
        d.rectangle((PX + k * 2, PY + k * 2, PX + PW + k * 2, PY + PH + k * 2), fill=(c, c - 4, c - 12))
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle((PX - 22, PY - 4, PX + PW + 30, PY + PH + 44), 22, fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    dark = Image.new("RGB", (W, H), (120, 90, 80))
    out = Image.composite(dark, Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)), sh)
    out.paste(bg.crop((PX - 22, PY - 18, PX + PW + 34, PY + PH + 38)), (PX - 22, PY - 18))
    return out


BG = background()


def text_center(d, y, s, font, fill, glow=None):
    b = d.textbbox((0, 0), s, font=font)
    x = (W - (b[2] - b[0])) // 2
    if glow:
        d.text((x, y), s, font=font, fill=glow, stroke_width=6, stroke_fill=glow)
    d.text((x, y), s, font=font, fill=fill)


def band(t):
    """페이지 위 띠: 처음엔 훅, 그다음엔 그림책 제목."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if t < HOOK:
        text_center(d, 268, TXT[0], TITLE, (92, 60, 70), (255, 250, 244))
        text_center(d, 352, TXT[1], TITLE, (214, 96, 104), (255, 250, 244))
    else:
        a = min(1, (t - HOOK) / 0.8)
        al = int(255 * a)
        text_center(d, 290, TXT[2], SMALL, (176, 120, 120, al))
        text_center(d, 340, TXT[3], BOOK, (96, 64, 72, al))
    return layer


def turn_frame(cur, nxt, p):
    """p: 0→1. cur가 왼쪽 경첩을 축으로 접힌다(0~90도)."""
    ease = 0.5 - 0.5 * math.cos(math.pi * p)
    ang = ease * math.pi / 2
    canvas = nxt.copy()
    w = PW * math.cos(ang)
    lift = PH * 0.045 * math.sin(ang)            # 오른쪽 끝이 다가오며 커 보이는 원근
    # 다음 장 위 그림자(넘어가는 종이 아래)
    sh = np.zeros((PH, PW), float)
    edge = max(w, 1)
    xs = np.arange(PW)
    fall = np.clip(1 - (xs - edge) / 160, 0, 1) * (xs >= edge)
    sh += fall[None, :] * 0.35 * math.sin(ang * 2 if ang < math.pi / 4 else math.pi / 2)
    sh += (xs < edge)[None, :] * 0.10 * math.sin(ang)
    arr = np.asarray(canvas).astype(float) * (1 - sh[..., None])
    canvas = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if w > 10:
        # 접히는 장: 원근 변형(왼쪽 변 고정, 오른쪽 변이 좁아지고 위아래로 벌어짐)
        quad_dst = [(0, 0), (0, PH), (w, PH + lift), (w, -lift)]
        # PIL QUAD는 출력 좌표마다 입력 사각형 네 꼭짓점을 받으므로 역방향 사상
        E = 8                                    # 가장자리 색을 바깥으로 늘려 둔다(변형 때 검은 줄이 생기지 않게)
        src = Image.fromarray(np.pad(np.asarray(cur.convert("RGB")), ((E, E), (E, E), (0, 0)), mode="edge"))
        top_pad = int(math.ceil(lift)) + 2
        out_w, out_h = int(math.ceil(w)), PH + top_pad * 2
        coeffs = _persp((0, top_pad), (0, PH + top_pad), (w, PH + lift + top_pad), (w, -lift + top_pad),
                        (E, E), (E, PH + E), (PW + E, PH + E), (PW + E, E))
        warped = src.transform((out_w, out_h), Image.PERSPECTIVE, coeffs, Image.BICUBIC)
        mask = Image.new("L", (out_w * 3, out_h * 3), 0)      # 3배로 그려 줄여서 가장자리를 매끈하게
        ImageDraw.Draw(mask).polygon([(0, top_pad * 3), (0, (PH + top_pad) * 3), (w * 3, (PH + lift + top_pad) * 3), (w * 3, (-lift + top_pad) * 3)], fill=255)
        mask = mask.resize((out_w, out_h), Image.LANCZOS)
        # 접힐수록 어두워지고, 오른쪽 끝에 빛 띠
        shade = np.linspace(1.0, 1.0 - 0.45 * math.sin(ang), out_w)[None, :, None]
        wa = np.asarray(warped).astype(float) * shade
        hl = np.exp(-((np.arange(out_w) - out_w + 6) / 10.0) ** 2)[None, :, None] * 40 * math.sin(ang)
        warped = Image.fromarray(np.clip(wa + hl, 0, 255).astype(np.uint8))
        return canvas, (warped, mask, top_pad)
    return canvas, None


def _persp(d0, d1, d2, d3, s0, s1, s2, s3):
    """출력(d) 좌표 → 입력(s) 좌표 원근 변환 계수."""
    A, B = [], []
    for (x, y), (u, v) in zip((d0, d1, d2, d3), (s0, s1, s2, s3)):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def compose(page_img, flap, t):
    fr = BG.copy()
    fr.paste(page_img, (PX, PY))
    # 책등 그림자(왼쪽)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for k in range(26):
        gd.line((PX + k, PY, PX + k, PY + PH), fill=(60, 30, 30, int(70 * (1 - k / 26))))
    fr = Image.alpha_composite(fr.convert("RGBA"), g)
    if flap:
        warped, mask, pad = flap
        fr.paste(warped, (PX, PY - pad), mask)
    fr = Image.alpha_composite(fr, band(t))
    return fr.convert("RGB")


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t = 0.0
    for i, pg in enumerate(pages):
        for _ in range(int(HOLD[i] * FPS)):
            pr.stdin.write(compose(pg, None, t).tobytes()); t += 1 / FPS
        if i < len(pages) - 1:
            n = int(TURN * FPS)
            for k in range(n):
                img, flap = turn_frame(pg, pages[i + 1], (k + 1) / n)
                pr.stdin.write(compose(img, flap, t).tobytes()); t += 1 / FPS
    pr.stdin.close(); pr.wait()
    print(OUT, round(t, 1), "s")


if __name__ == "__main__":
    main()
