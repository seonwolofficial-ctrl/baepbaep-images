"""공식 표정 그림(흰 배경 PNG)을 색 입힌 글자 그림으로 바꾼다. 새 그림 생성 없음.

asciify(path, cols) -> rows: [[(글자, (r,g,b)) 또는 None, ...], ...]
draw_cells(draw, rows, x, y, font, cw, ch) 로 그린다.
"""
import numpy as np
from PIL import Image, ImageDraw

LINE_COL = (205, 200, 190)   # 몸 밖의 가는 선(다리·머리털·움직임 선)


def _bg_mask(rgb):
    """테두리와 이어진 흰색만 배경으로 본다(몸 안의 흰색은 남긴다)."""
    h, w, _ = rgb.shape
    white = (rgb.min(axis=2) > 232)
    m = Image.fromarray((white * 255).astype(np.uint8), "L")
    # 테두리 한 줄을 흰색으로 둘러 한 번에 채운다
    pad = Image.new("L", (w + 2, h + 2), 255)
    pad.paste(m, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128, thresh=0)
    a = np.asarray(pad)[1:-1, 1:-1]
    return a == 128


def bbox_width(path):
    rgb = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    bg = _bg_mask(rgb)
    xs = np.where(~bg)[1]
    return int(xs.max() - xs.min() + 12)


def asciify(path, cols=None, cell_aspect=2.0, crop_pad=6, drop_gray=True, cell_px=None, info=None, brown_min=0.22):
    im = (path if isinstance(path, Image.Image) else Image.open(path)).convert("RGB")
    rgb = np.asarray(im).astype(np.int16)
    bg = _bg_mask(rgb)
    ys, xs = np.where(~bg)
    x0, x1 = max(xs.min() - crop_pad, 0), min(xs.max() + crop_pad, rgb.shape[1])
    y0, y1 = max(ys.min() - crop_pad, 0), min(ys.max() + crop_pad, rgb.shape[0])
    if info is not None:
        info["x0"], info["y0"] = int(x0), int(y0)
    rgb, bg = rgb[y0:y1, x0:x1], bg[y0:y1, x0:x1]
    H, W, _ = rgb.shape
    if cell_px:                                   # 표정끼리 몸 크기가 같도록 원본 픽셀 기준으로 자른다
        cols = int(np.ceil(W / cell_px))
        cw = cell_px
    else:
        cw = W / cols
    if info is not None:                          # 배(크림색) 중심 열 → 표정을 바꿔도 몸 위치가 안 튐
        belly = (~bg) & (rgb[..., 0] > 240) & (rgb[..., 1] > 235) & (rgb[..., 2] > 185) & (rgb[..., 2] < 236)
        bx = np.where(belly)[1]
        info["belly_col"] = float(bx.mean() / cw) if bx.size else cols / 2
    chh = cw * cell_aspect
    nrows = int(np.ceil(H / chh))

    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    dark = (~bg) & (lum < 85) & (sat < 40)          # 검은 선
    fill = (~bg) & (~dark)                           # 색 면(부리 갈색 포함)
    gray = fill & (sat < 14) & (lum < 225)          # 바닥 그림자
    if drop_gray:
        fill = fill & (~gray)
    brown = fill & (lum < 95) & (rgb[..., 0] > rgb[..., 2] + 30)   # 부리

    kind = np.zeros((nrows, cols), np.uint8)         # 0 빈칸 1 면 2 선
    colr = np.zeros((nrows, cols, 3), np.uint8)
    cov = np.zeros((nrows, cols), np.float32)
    dfr = np.zeros((nrows, cols), np.float32)
    for r in range(nrows):
        ya, yb = int(r * chh), min(int((r + 1) * chh), H)
        if yb <= ya:
            continue
        for c in range(cols):
            xa, xb = int(c * cw), min(max(int((c + 1) * cw), int(c * cw) + 1), W)
            if xb <= xa:
                continue
            f = fill[ya:yb, xa:xb]
            d = dark[ya:yb, xa:xb]
            n = f.size
            ff, df = f.sum() / n, d.sum() / n
            cov[r, c], dfr[r, c] = ff, df
            bf = brown[ya:yb, xa:xb].sum() / n
            if bf >= brown_min:
                kind[r, c] = 1
                colr[r, c] = np.median(rgb[ya:yb, xa:xb][brown[ya:yb, xa:xb]], axis=0)
            elif df >= 0.24:
                kind[r, c] = 2
            elif ff >= 0.30:
                kind[r, c] = 1
                px = rgb[ya:yb, xa:xb][f]
                colr[r, c] = np.median(px, axis=0)
            elif df >= 0.12:
                kind[r, c] = 2
    rows = []
    for r in range(nrows):
        row = []
        for c in range(cols):
            k = kind[r, c]
            if k == 0:
                row.append(None)
            elif k == 1:
                col = tuple(int(v) for v in colr[r, c])
                row.append((_fill_char(col, cov[r, c]), col))
            else:
                # 선: 주변에 색 면이 있으면(몸 안·윤곽) 어두운 틈으로 두고,
                # 몸 밖의 가는 선만 밝은 글자로 그린다.
                nb = kind[max(r - 1, 0):r + 2, max(c - 1, 0):c + 2]
                if (nb == 1).sum() >= 5 or (dfr[r, c] < 0.2 and (nb == 1).sum() >= 1):
                    row.append(None)
                else:
                    row.append((_line_char(dfr[r, c]), LINE_COL))
        rows.append(row)
    return rows


def _fill_char(col, cov):
    r, g, b = col
    lum = (r + g + b) / 3
    if cov < 0.55:
        return "+"
    if lum < 100 and r > b + 30:       # 부리 갈색
        return "W"
    if b > r + 25:                      # 파랑(눈물)
        return "|"
    if r > 235 and g > 190 and b < 120:  # 노랑(반짝이)
        return "*"
    if lum > 215 and g > 228:           # 배·흰색
        return "@"
    if lum > 195 and g < 215 and r > 240:  # 볼터치
        return "o"
    if lum < 185 and abs(r - g) < 18:   # 회색(그림자)
        return "-"
    return "#"                          # 몸 분홍


def _line_char(d):
    return ":" if d < 0.3 else ("+" if d < 0.5 else "#")


def draw_cells(draw, rows, x, y, font, cw, ch, block=0.42, bg=(16, 18, 24)):
    """칸마다 같은 색의 어두운 바탕을 깔고 그 위에 글자를 얹는다(모양이 또렷해짐)."""
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            if cell is None:
                continue
            chx, col = cell
            px, py = x + c * cw, y + r * ch
            if chx == "W":                      # 부리: 어두운 바탕에서도 보이게 밝힌다
                draw.rectangle((px, py, px + cw - 1, py + ch - 1), fill=(150, 84, 44))
                draw.text((px, py), chx, font=font, fill=(232, 170, 120))
                continue
            if block and col != LINE_COL:
                bcol = tuple(int(v * block + b * (1 - block)) for v, b in zip(col, bg))
                draw.rectangle((px, py, px + cw - 1, py + ch - 1), fill=bcol)
            draw.text((px, py), chx, font=font, fill=col)


def size_of(rows, cw, ch):
    return len(rows[0]) * cw, len(rows) * ch
