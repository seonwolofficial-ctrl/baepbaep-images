"""emo_04(안녕)의 벌린 부리를 기준 부리(다른 표정과 같은 닫힌 부리)로 바꾼다. 새 AI 그림 0장.

방법: 옛 부리 자리를 주변 몸 색으로 메우고, emo_24의 부리를 눈 기울기에 맞춰 돌려 같은 자리에 얹는다.
실행: python3 fix_beak.py  ->  emo_04_fix.png
"""
import math
from collections import deque

from PIL import Image, ImageChops, ImageDraw, ImageFilter


def is_brown(p):
    r, g, b = p[:3]
    return 60 <= r <= 175 and 25 <= g <= 105 and b <= 75 and r - g >= 25 and g - b >= 5


def is_dark(p):
    r, g, b = p[:3]
    return (r * 299 + g * 587 + b * 114) // 1000 < 110


def components(im, test, box=None, min_size=30):
    w, h = im.size
    px = im.load()
    x0, y0, x1, y1 = box or (0, 0, w, h)
    seen = set()
    out = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            if (x, y) in seen or not test(px[x, y]):
                continue
            comp = []
            q = deque([(x, y)])
            seen.add((x, y))
            while q:
                a, b = q.popleft()
                comp.append((a, b))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (a + dx, b + dy)
                    if x0 <= n[0] < x1 and y0 <= n[1] < y1 and n not in seen and test(px[n]):
                        seen.add(n)
                        q.append(n)
            if len(comp) >= min_size:
                out.append(comp)
    return out


def bbox(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def beak_silhouette(im):
    """부리(검은 테 + 갈색 속)의 마스크와 상자."""
    browns = [c for c in components(im, is_brown) if len(c) > 150]
    pts = [p for c in browns for p in c]
    bx0, by0, bx1, by1 = bbox(pts)
    box = (bx0 - 30, by0 - 30, bx1 + 30, by1 + 30)
    seeds = set(pts)
    # 갈색과 이어진 어두운 픽셀(테두리, 가운데 선)
    px = im.load()
    sil = set(pts)
    q = deque(pts)
    while q:
        a, b = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (a + dx, b + dy)
            if box[0] <= n[0] < box[2] and box[1] <= n[1] < box[3] and n not in sil:
                if is_dark(px[n]) or is_brown(px[n]):
                    sil.add(n)
                    q.append(n)
    mask = Image.new("L", im.size, 0)
    mp = mask.load()
    for p in sil:
        mp[p] = 255
    return mask, bbox(sil)


def eye_angle(im, center):
    """부리 가까이의 두 눈(검은 동그라미)을 찾아 기울기(도)를 돌려준다."""
    cx, cy = center
    box = (max(0, cx - 220), max(0, cy - 200), min(im.width, cx + 220), min(im.height, cy + 120))
    eyes = []
    for c in components(im, is_dark, box, min_size=250):
        x0, y0, x1, y1 = bbox(c)
        w, h = x1 - x0, y1 - y0
        if 20 <= w <= 70 and 20 <= h <= 70 and len(c) > 0.6 * w * h:
            eyes.append(((x0 + x1) / 2, (y0 + y1) / 2))
    eyes = sorted(eyes)[:1] + sorted(eyes)[-1:]
    (ax, ay), (bx, by) = eyes
    return math.degrees(math.atan2(by - ay, bx - ax)), eyes


def main():
    src = Image.open("emo_04.png").convert("RGB")
    ref = Image.open("emo_24.png").convert("RGB")

    old_mask, (x0, y0, x1, y1) = beak_silhouette(src)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    angle, eyes = eye_angle(src, (cx, cy))
    print("old beak", (x0, y0, x1, y1), "eyes", eyes, "angle", round(angle, 1))

    # 1) 옛 부리 자리를 주변 몸 색으로 메운다
    grow = old_mask.filter(ImageFilter.MaxFilter(9))          # 테두리 번짐까지 덮기
    ring = ImageChops.subtract(grow.filter(ImageFilter.MaxFilter(15)), grow)
    rp, sp = ring.load(), src.load()
    acc = [0, 0, 0]
    n = 0
    for y in range(y0 - 20, y1 + 20):
        for x in range(x0 - 20, x1 + 20):
            if rp[x, y]:
                r, g, b = sp[x, y]
                if r > 200 and 120 < g < 200:                  # 몸 색만
                    acc[0] += r; acc[1] += g; acc[2] += b; n += 1
    body = tuple(v // n for v in acc)
    print("body colour", body, n)
    out = src.copy()
    out.paste(Image.new("RGB", src.size, body), (0, 0), grow.filter(ImageFilter.GaussianBlur(1.2)))

    # 2) 기준 부리를 눈 기울기만큼 돌려 같은 자리에 얹는다
    ref_mask, (rx0, ry0, rx1, ry1) = beak_silhouette(ref)
    pad = 14
    rbox = (rx0 - pad, ry0 - pad, rx1 + pad, ry1 + pad)
    patch = ref.crop(rbox).convert("RGBA")
    alpha = ref_mask.crop(rbox).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    patch.putalpha(alpha)
    patch = patch.rotate(-angle, resample=Image.BICUBIC, expand=True)
    out = out.convert("RGBA")
    out.alpha_composite(patch, (cx - patch.width // 2, cy - patch.height // 2))
    out.convert("RGB").save("emo_04_fix.png")

    # 확인용 확대: 전 / 후
    box = (cx - 170, cy - 150, cx + 170, cy + 130)
    a = src.crop(box).resize((680, 560), Image.LANCZOS)
    b = out.convert("RGB").crop(box).resize((680, 560), Image.LANCZOS)
    sheet = Image.new("RGB", (1380, 560), (255, 255, 255))
    sheet.paste(a, (0, 0)); sheet.paste(b, (700, 0))
    sheet.save("beak_before_after.jpg", quality=92)


if __name__ == "__main__":
    main()
