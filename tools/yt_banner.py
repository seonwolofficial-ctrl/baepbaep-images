"""유튜브 채널 배너 시안 (새 AI 그림 0장: 기존 표정 그림 + 코드 합성)

2560x1440, 모든 기기 안전 영역은 가운데 1546x423.
실행: python3 banner.py
"""
from collections import deque

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 2560, 1440
SAFE = (507, 508, 2053, 931)  # 가운데 1546x423
BG = (255, 236, 170)          # 인스타 프로필 사진 배경색과 같게
BROWN = (100, 52, 24)         # 부리 색 #643418
PINK = (201, 113, 107)


def cutout(path):
    """흰 배경을 테두리에서부터 지운다. 검은 외곽선 안쪽의 흰색(이불, 배)은 남는다."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    removed = bytearray(w * h)
    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if x < 0 or y < 0 or x >= w or y >= h:
            continue
        i = y * w + x
        if removed[i]:
            continue
        r, g, b = px[x, y]
        if min(r, g, b) < 232:
            continue
        removed[i] = 1
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    mask = Image.frombytes("L", (w, h), bytes(255 if v == 0 else 0 for v in removed))
    # 지운 곳과 맞닿은 가장자리의 흰 테를 없앤다: 가장자리는 '검은 선 + 어두운 만큼의 불투명도'로 바꾼다
    edge = mask.filter(ImageFilter.MinFilter(5))
    rgba = im.convert("RGBA")
    out = rgba.load()
    m = mask.load(); e = edge.load()
    for y in range(h):
        for x in range(w):
            if m[x, y] == 0:
                out[x, y] = (0, 0, 0, 0)
            elif e[x, y] == 0:  # 가장자리 띠
                r, g, b, _ = out[x, y]
                lum = (r * 299 + g * 587 + b * 114) // 1000
                out[x, y] = (0, 0, 0, max(0, min(255, int((255 - lum) * 1.25))))
    return rgba.crop(rgba.getbbox())


def place(canvas, sprite, height, cx, bottom, flip=False, shadow=True):
    s = sprite.resize((round(sprite.width * height / sprite.height), height), Image.LANCZOS)
    if flip:
        s = s.transpose(Image.FLIP_LEFT_RIGHT)
    x = round(cx - s.width / 2)
    y = bottom - s.height
    if shadow:
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        d.ellipse((cx - s.width * 0.36, bottom - 14, cx + s.width * 0.36, bottom + 14), fill=(120, 90, 20, 60))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    canvas.alpha_composite(s, (x, y))
    return (x, y, x + s.width, y + s.height)


def fit_font(path, text, max_w, start):
    size = start
    while size > 20:
        f = ImageFont.truetype(path, size)
        l, t, r, b = f.getbbox(text)
        if r - l <= max_w:
            return f
        size -= 2
    return ImageFont.truetype(path, size)


def build():
    canvas = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(canvas)
    sx0, sy0, sx1, sy1 = SAFE
    cx = W // 2
    base = sy1 - 34  # 새들이 서는 바닥선

    hello = cutout("emo_04_fix.png")
    blanket = cutout("emo_09.png")
    happy = cutout("emo_24.png")
    cheer = cutout("emo_19.png")

    # 안전 영역 안: 왼쪽 인사, 오른쪽 이불
    place(canvas, hello, 268, sx0 + 205, base)
    place(canvas, blanket, 250, sx1 - 215, base)
    # 안전 영역 밖(넓은 PC 화면에서만 보임)
    place(canvas, happy, 230, 240, base, shadow=False)
    place(canvas, cheer, 230, W - 250, base, flip=True)

    # 글자: 가운데
    title = "뱁뱁이 BAEPBAEP"
    tag = "small bird, big feeling"
    f1 = fit_font("Gaegu-Bold.ttf", title, 760, 170)
    f2 = fit_font("Gaegu-Bold.ttf", tag, 620, 84)
    b1 = d.textbbox((0, 0), title, font=f1)
    b2 = d.textbbox((0, 0), tag, font=f2)
    h1, h2, gap = b1[3] - b1[1], b2[3] - b2[1], 30
    top = (sy0 + sy1) // 2 - (h1 + gap + h2) // 2 - 6
    d.text((cx - (b1[2] - b1[0]) / 2 - b1[0], top - b1[1]), title, font=f1, fill=BROWN)
    d.text((cx - (b2[2] - b2[0]) / 2 - b2[0], top + h1 + gap - b2[1]), tag, font=f2, fill=PINK)
    return canvas.convert("RGB")


if __name__ == "__main__":
    im = build()
    im.save("banner_2560x1440.jpg", quality=92)

    # 미리보기: 기기별로 잘려 보이는 범위
    sx0, sy0, sx1, sy1 = SAFE
    mobile = im.crop(SAFE)                       # 폰
    desktop = im.crop((0, sy0, W, sy1))          # PC (가로 전체, 세로는 같은 띠)
    pw = 1600
    tv = im.resize((pw, pw * H // W), Image.LANCZOS)
    dv = desktop.resize((pw, pw * desktop.height // desktop.width), Image.LANCZOS)
    mv = mobile.resize((pw, pw * mobile.height // mobile.width), Image.LANCZOS)
    label_f = ImageFont.truetype("Jua-Regular.ttf", 40)
    pad, lab = 40, 70
    total_h = pad + (lab + mv.height + pad) + (lab + dv.height + pad) + (lab + tv.height + pad)
    sheet = Image.new("RGB", (pw + pad * 2, total_h), (245, 245, 245))
    sd = ImageDraw.Draw(sheet)
    y = pad
    for name, view in (("폰에서 보이는 범위", mv), ("PC에서 보이는 범위", dv), ("TV에서 보이는 범위 (전체 그림)", tv)):
        sd.text((pad, y), name, font=label_f, fill=(40, 40, 40))
        y += lab
        sheet.paste(view, (pad, y))
        y += view.height + pad
    sheet.save("banner_preview.jpg", quality=88)
    print(im.size, sheet.size)
