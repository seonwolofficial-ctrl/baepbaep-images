"""파스텔 색연필 느낌의 작은 흰 나비를 코드로 그려 얹는다(그림 다시 뽑지 않기)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def butterfly(size=92, angle=-22, seed=5):
    S = 6
    n = size * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = n // 2, n // 2
    edge, fill, tint = (150, 140, 190, 255), (255, 253, 246, 255), (255, 232, 170, 255)

    def wing(dx, dy, rx, ry, rot):
        w = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        wd = ImageDraw.Draw(w)
        wd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=edge)
        k = 0.86
        wd.ellipse((cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k), fill=fill)
        wd.ellipse((cx - rx * .36, cy - ry * .36 + ry * .2, cx + rx * .36, cy + ry * .36 + ry * .2), fill=tint)
        w = w.rotate(rot, resample=Image.BICUBIC, center=(cx, cy))
        im.alpha_composite(Image.new("RGBA", (n, n), (0, 0, 0, 0)))
        im.paste(w, (int(dx), int(dy)), w)

    u = n * 0.01
    wing(-17 * u, -11 * u, 15 * u, 21 * u, 32)     # 왼쪽 위
    wing(17 * u, -11 * u, 15 * u, 21 * u, -32)     # 오른쪽 위
    wing(-12 * u, 14 * u, 10 * u, 13 * u, -28)     # 왼쪽 아래
    wing(12 * u, 14 * u, 10 * u, 13 * u, 28)       # 오른쪽 아래
    d = ImageDraw.Draw(im)
    d.ellipse((cx - 2.6 * u, cy - 15 * u, cx + 2.6 * u, cy + 17 * u), fill=(120, 96, 110, 255))
    for sgn in (-1, 1):
        d.line((cx, cy - 13 * u, cx + sgn * 8 * u, cy - 27 * u), fill=(120, 96, 110, 255), width=int(1.3 * u))
    im = im.rotate(angle, resample=Image.BICUBIC)
    im = im.resize((size, size), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    # 색연필 결: 알파와 밝기에 잔 무늬
    rng = np.random.default_rng(seed)
    a = np.asarray(im).astype(float)
    g = rng.normal(0, 1, (size, size))
    g = np.asarray(Image.fromarray(((g - g.min()) / (g.max() - g.min()) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(float) / 255
    a[..., 3] *= 0.80 + 0.28 * g
    a[..., :3] *= (0.95 + 0.07 * g)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    import sys
    src, out = sys.argv[1], sys.argv[2]
    x, y = int(sys.argv[3]), int(sys.argv[4])
    base = Image.open(src).convert("RGBA")
    b = butterfly(size=int(sys.argv[5]) if len(sys.argv) > 5 else 92)
    base.alpha_composite(b, (x - b.width // 2, y - b.height // 2))
    base.convert("RGB").save(out)
