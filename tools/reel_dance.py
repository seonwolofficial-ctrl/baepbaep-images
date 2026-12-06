"""One-image dance reel: 뱁뱁이 cut into parts (tools/rig_earphones.py) and moved part by part on the beat.

Usage: python3 tools/reel_dance.py "글귀(| = 줄바꿈)" OUT.mp4 [seconds] [bpm]
8-beat routine, repeated:
  beats 1-4  groove: hips sway left/right, body bounces on every beat, wings pump one at a time, feet step-touch
  beats 5-6  "you know it": both wings up together on 5, down on 6, with a head tilt
  beats 7-8  shimmy: quick small side shakes, wings flutter, tail wags fast
"""
import subprocess, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from rig_earphones import build

TEXT, OUT = sys.argv[1], sys.argv[2]
SEC = float(sys.argv[3]) if len(sys.argv) > 3 else 50.0
BPM = float(sys.argv[4]) if len(sys.argv) > 4 else 104.0
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
STAMP = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", 40)
LINES = TEXT.split("|")
size = 100
while size > 50 and max(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(l, font=ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", size)) for l in LINES) > 940:
    size -= 2
TFONT = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", size)

body, parts, (PW, PH) = build()
PAD = 160
def placed(img, dx=0, dy=0, ang=0.0, piv=(0, 0)):
    """Put a part on a padded canvas, rotated (degrees, + = counter-clockwise) around its pivot."""
    c = Image.new("RGBA", (PW + 2 * PAD, PH + 2 * PAD), (0, 0, 0, 0))
    c.alpha_composite(img, (PAD, PAD))
    if ang: c = c.rotate(ang, resample=Image.BICUBIC, center=(piv[0] + PAD, piv[1] + PAD))
    if dx or dy:
        c2 = Image.new("RGBA", c.size, (0, 0, 0, 0)); c2.alpha_composite(c, (round(dx), round(dy))) if dx >= 0 and dy >= 0 else c2.paste(c, (round(dx), round(dy)), c); c = c2
    return c

def hit(x, k=6.0):        # sharp pop at the start of a beat, decaying
    return math.exp(-k * x)
def smooth(x):            # 0..1 ease in-out
    return 0.5 - 0.5 * math.cos(math.pi * min(max(x, 0), 1))

def note(size, col=(60, 60, 60)):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = size // 5; x0, y0 = size // 4, size - r * 2 - 4
    d.ellipse([x0 - r, y0, x0 + r, y0 + int(r * 1.6)], fill=col)
    d.rectangle([x0 + r - 5, size // 6, x0 + r, y0 + r], fill=col)
    d.polygon([(x0 + r, size // 6), (x0 + r + size // 3, size // 3), (x0 + r, size // 3 + 8)], fill=col)
    return im
NOTE = note(90)

beat = 60.0 / BPM
frames = round(SEC * FPS)
bar = 8 * beat
bars = max(1, round(frames / FPS / bar)); bar = (frames / FPS) / bars; beat = bar / 8   # exact loop

SCALE = 820 / PW
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(frames):
    t = i / FPS
    b = (t % bar) / beat            # 0..8 position inside the routine
    n = int(b); f = b - n           # beat index, fraction inside the beat
    pop = hit(f)

    # defaults
    sway = 0.0; bounce = 0.0; squash = 0.0; tilt = 0.0
    wl = wr = 0.0                   # wing raise in degrees (positive = up/out)
    ll = lr = 0.0                   # foot lift in px
    tail = 0.0
    if n < 4:                       # groove
        side = 1 if n % 2 == 0 else -1
        sway = 6.0 * side * smooth(min(1, f * 2.2)) + (-6.0 * side) * (1 - smooth(min(1, f * 2.2))) * 0  # lean into the beat side
        sway = 6.0 * math.sin(math.pi * (n + f))      # continuous hip sway, one side per beat
        bounce = 18 * pop; squash = 0.05 * pop
        if n % 2 == 0: wl = 55 * math.sin(math.pi * min(1, f * 1.3))
        else:          wr = 55 * math.sin(math.pi * min(1, f * 1.3))
        if n % 2 == 0: lr = 22 * math.sin(math.pi * min(1, f * 1.6))
        else:          ll = 22 * math.sin(math.pi * min(1, f * 1.6))
        tail = 10 * math.sin(2 * math.pi * (n + f) / 2)
    elif n < 6:                     # "you know it": both wings up, head tilt
        up = smooth(min(1, (b - 4) * 3)) if n == 4 else 1 - smooth(min(1, f * 3))
        wl = wr = 62 * up
        tilt = 9 * up
        bounce = 22 * pop; squash = 0.06 * pop
        tail = 14 * up
    else:                           # shimmy
        q = (b - 6)
        sway = 3.5 * math.sin(2 * math.pi * q * 4)
        wl = 18 + 14 * math.sin(2 * math.pi * q * 4)
        wr = 18 + 14 * math.sin(2 * math.pi * q * 4 + math.pi)
        bounce = 10 * pop
        ll = 10 * max(0, math.sin(2 * math.pi * q * 2))
        lr = 10 * max(0, math.sin(2 * math.pi * q * 2 + math.pi))
        tail = 16 * math.sin(2 * math.pi * q * 4)

    fig = Image.new("RGBA", (PW + 2 * PAD, PH + 2 * PAD), (0, 0, 0, 0))
    img, piv = parts["tail"];  fig.alpha_composite(placed(img, ang=tail, piv=piv))
    img, piv = parts["leg_l"]; fig.alpha_composite(placed(img, dy=0, ang=-6 * (ll / 22), piv=piv), (0, -round(ll)))
    img, piv = parts["leg_r"]; fig.alpha_composite(placed(img, dy=0, ang=6 * (lr / 22), piv=piv), (0, -round(lr)))
    fig.alpha_composite(placed(body))
    img, piv = parts["wing_l"]; fig.alpha_composite(placed(img, ang=-wl, piv=piv))   # left wing lifts clockwise (out/up)
    img, piv = parts["wing_r"]; fig.alpha_composite(placed(img, ang=wr, piv=piv))    # right wing lifts counter-clockwise

    # whole-body sway/tilt around the feet, bounce, squash
    foot = (PW // 2 + PAD, PH + PAD - 10)
    fig = fig.rotate(sway + tilt, resample=Image.BICUBIC, center=foot)
    fw, fh = round(fig.width * SCALE * (1 + squash * 0.6)), round(fig.height * SCALE * (1 - squash))
    fig = fig.resize((fw, fh), Image.LANCZOS)

    fr = Image.new("RGBA", (W, H), (255, 255, 255, 255)); d = ImageDraw.Draw(fr)
    for j, ln in enumerate(LINES):
        d.text((W // 2, 520 - (len(LINES) - 1) * 60 + j * 120), ln, font=TFONT, fill=(30, 30, 30), anchor="mm")
    footx, footy = foot[0] * SCALE * (1 + squash * 0.6), foot[1] * SCALE * (1 - squash)
    fr.alpha_composite(fig, (round(W / 2 - footx), round(1490 - footy - bounce)))
    for k, (x0, off) in enumerate([(220, 0.0), (860, 0.5)]):
        q = ((t / (2 * beat)) + off) % 1.0; a = math.sin(math.pi * q)
        nn = NOTE.copy(); nn.putalpha(nn.getchannel("A").point(lambda v: round(v * a)))
        fr.alpha_composite(nn, (x0 - 45 + round(16 * math.sin(2 * math.pi * q)), 860 - round(170 * q)))
    d.text((40, 1590), "@baepbaep_official", font=STAMP, fill=(160, 160, 160))
    rgb = fr.convert("RGB"); proc.stdin.write(rgb.tobytes())
    if i < round(bar * FPS) and i % 4 == 0: rgb.resize((216, 384)).save(f"/tmp/dance_{i:04d}.jpg")
proc.stdin.close(); proc.wait()
