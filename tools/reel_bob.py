"""One-image loop reel (text may contain | for a line break): a single line of text + 뱁뱁이 bobbing to the beat. Loops seamlessly.

Usage: python3 tools/reel_bob.py IMAGE.png "글귀" OUT.mp4 [seconds] [bpm]
"""
import subprocess, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from cutout import cutout

IMG, TEXT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SEC = float(sys.argv[4]) if len(sys.argv) > 4 else 8.0
BPM = float(sys.argv[5]) if len(sys.argv) > 5 else 120.0
W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts"
GAEGU = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", 92)
STAMP = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", 40)
BG = (255, 255, 255)
LINES = TEXT.split("|")                            # '|' = line break
size = 100
while size > 50 and max(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(l, font=ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", size)) for l in LINES) > 940:
    size -= 2
TFONT = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", size)

bird = cutout(IMG, 760)
# pad so rotation never clips, pivot at the feet
pad = 120
canvas_b = Image.new("RGBA", (bird.width + 2 * pad, bird.height + 2 * pad), (0, 0, 0, 0))
canvas_b.alpha_composite(bird, (pad, pad))
pivot = (canvas_b.width // 2, pad + bird.height - 10)

def note(size, col=(60, 60, 60)):
    """A small eighth note drawn with shapes (the fonts have no ♪)."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = size // 5; x0, y0 = size // 4, size - r * 2 - 4
    d.ellipse([x0 - r, y0, x0 + r, y0 + int(r * 1.6)], fill=col)
    d.rectangle([x0 + r - 5, size // 6, x0 + r, y0 + r], fill=col)
    d.polygon([(x0 + r, size // 6), (x0 + r + size // 3, size // 3), (x0 + r, size // 3 + 8)], fill=col)
    return im
NOTE = note(90)

beat = 60.0 / BPM
frames = round(SEC * FPS)
SEC = frames / FPS
period = 2 * beat                                  # left-right-left = two beats
cycles = max(1, round(SEC / period)); period = SEC / cycles   # make the loop exact

proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(frames):
    t = i / FPS
    ph = (t % period) / period                     # 0..1 over one left-right swing
    ang = 7.0 * math.sin(2 * math.pi * ph)         # 까딱까딱
    hit = abs(math.cos(2 * math.pi * ph))          # 1 at each beat (the turning points)
    sq = 0.035 * hit ** 6                          # tiny squash on the beat
    fr = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(fr)
    for j, ln in enumerate(LINES):
        d.text((W // 2, 560 - (len(LINES) - 1) * 60 + j * 120), ln, font=TFONT, fill=(30, 30, 30), anchor="mm")
    b = canvas_b.resize((canvas_b.width, round(canvas_b.height * (1 - sq))))
    piv = (pivot[0], round(pivot[1] * (1 - sq)))
    b = b.rotate(ang, resample=Image.BICUBIC, center=piv)
    fr.alpha_composite(b, (W // 2 - piv[0], 1450 - piv[1]))
    # two notes rising on alternate beats, looping with the swing
    for k, (x0, off) in enumerate([(250, 0.0), (830, 0.5)]):
        q = (ph + off) % 1.0
        a = math.sin(math.pi * q)
        n = NOTE.copy(); n.putalpha(n.getchannel("A").point(lambda v: round(v * a)))
        n = n.rotate(12 * math.sin(2 * math.pi * q) * (1 if k else -1), expand=True, resample=Image.BICUBIC)
        fr.alpha_composite(n, (x0 - n.width // 2 + round(18 * math.sin(2 * math.pi * q)), 930 - round(170 * q)))
    d.text((40, 1590), "@baepbaep_official", font=STAMP, fill=(160, 160, 160))
    proc.stdin.write(fr.convert("RGB").tobytes())
    if i == frames // 4: fr.convert("RGB").save(OUT.replace(".mp4", "_frame.jpg"), quality=90)
proc.stdin.close(); proc.wait()
