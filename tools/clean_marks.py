"""Find and erase stray marks around the character (tremble squiggles, motion lines, loose dots).

The image model sometimes adds small black strokes beside the wings/body. They are not part of the
character, so erasing them does not touch the IP (03 doc, IP rule 4). Props stay: anything coloured
(sweat drops, sparkles, coins), anything with an enclosed shape (a book, a ghost), anything large.

Usage:
  python3 tools/clean_marks.py DIR_OR_FILES... [--apply] [--keep FILE:IDX,...] [--preview OUT.jpg]
Without --apply it only reports and writes the preview (stray marks boxed in red, kept loose items in green).
Exit code 1 when stray marks remain (so it can gate a render).
"""
import sys, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

def analyse(path):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    rgb = np.asarray(bg.convert("RGB")).astype(int)
    ink = (rgb.min(axis=2) < 236)                       # anything that is not paper
    lab, n = ndi.label(ink, structure=np.ones((3, 3)))
    if n == 0: return bg.convert("RGB"), [], []
    sizes = ndi.sum(ink, lab, range(1, n + 1)); main = int(np.argmax(sizes)) + 1
    H, W = ink.shape; stray, kept = [], []
    plab, pn = ndi.label(~ink)
    edge = np.unique(np.concatenate([plab[0], plab[-1], plab[:, 0], plab[:, -1]]))
    outside = np.isin(plab, edge[edge > 0])            # paper connected to the border
    near_out = ndi.binary_dilation(outside, iterations=2)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    coloured = (mx - mn > 45) & (mx > 90)               # has a hue (not black/grey line work)
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        if i == main: continue
        m = lab[sl] == i; area = int(m.sum())
        if not near_out[sl][m].any(): continue          # inside an eye, a hat, a prop: part of the drawing
        if area < 12: stray.append((i, sl, "dot")); continue
        h, w = m.shape
        col_frac = float(coloured[sl][m].mean())
        holes = int(ndi.binary_fill_holes(m).sum()) - area   # enclosed paper = a drawn object, not a stroke
        big = max(h, w) > 0.16 * max(H, W) or area > 0.012 * H * W
        if col_frac < 0.10 and holes < 0.08 * area and not big:
            stray.append((i, sl, "stroke"))
        else:
            kept.append((i, sl, "colour" if col_frac >= 0.10 else ("shape" if holes >= 0.08 * area else "big")))
    return bg.convert("RGB"), stray, kept, lab

def main():
    args = sys.argv[1:]; apply = "--apply" in args
    keep = set(); preview = None; paths = []
    it = iter(args)
    for a in it:
        if a == "--apply": continue
        if a == "--keep": keep |= {tuple(x.split(":")) for x in next(it).split(",")}; continue
        if a == "--preview": preview = next(it); continue
        paths += sorted(glob.glob(os.path.join(a, "*.png"))) if os.path.isdir(a) else [a]
    tiles = []; remaining = 0
    for p in paths:
        res = analyse(p)
        if len(res) == 3: continue
        rgb, stray, kept, lab = res
        name = os.path.basename(p)
        stray = [s for s in stray if (name, str(s[0])) not in keep]
        view = rgb.copy(); d = ImageDraw.Draw(view)
        for i, sl, why in kept:
            d.rectangle([sl[1].start - 4, sl[0].start - 4, sl[1].stop + 4, sl[0].stop + 4], outline=(40, 170, 80), width=3)
        for i, sl, why in stray:
            d.rectangle([sl[1].start - 6, sl[0].start - 6, sl[1].stop + 6, sl[0].stop + 6], outline=(230, 30, 30), width=5)
            d.text((sl[1].start - 6, sl[0].start - 30), str(i), fill=(230, 30, 30))
        print(f"{name}: stray {len(stray)} {[(i, why) for i, _, why in stray]}  kept-loose {len(kept)}")
        if stray:
            tiles.append((name, view))
            if apply:
                arr = np.asarray(rgb).copy()
                mask = np.isin(lab, [i for i, _, _ in stray])
                mask = ndi.binary_dilation(mask, iterations=4)      # also take the soft edge
                arr[mask] = 255
                Image.fromarray(arr).save(p)
            else:
                remaining += len(stray)
    if preview and tiles:
        S = 420; cols = min(5, len(tiles)); rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (S * cols, (S + 28) * rows), "white"); d = ImageDraw.Draw(sheet)
        for k, (name, v) in enumerate(tiles):
            x, y = (k % cols) * S, (k // cols) * (S + 28)
            sheet.paste(v.resize((S, S)), (x, y + 28)); d.text((x + 6, y + 6), name, fill="black")
        sheet.save(preview, quality=88)
    sys.exit(1 if remaining else 0)

if __name__ == "__main__":
    main()
