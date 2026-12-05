"""Reel 2: Sunday 11:59 PM vs Friday 5:59 PM — 2D motion from the base character only (shape never redrawn)."""
import subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

FD = "/home/claude/fonts"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/reel2/reel_mon_fri.mp4"
W, H, FPS = 1080, 1920, 30
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# --- cut the character out of its white background (flood from the corners, belly stays inside the outline)
src = Image.open("assets/base_v1.png").convert("RGB")
key = src.copy()
for pt in [(0, 0), (src.width - 1, 0), (0, src.height - 1), (src.width - 1, src.height - 1)]:
    ImageDraw.floodfill(key, pt, (255, 0, 255), thresh=40)
px, ka = key.load(), Image.new("L", src.size, 255)
kp = ka.load()
for y in range(src.height):
    for x in range(src.width):
        if px[x, y] == (255, 0, 255): kp[x, y] = 0
bird = src.convert("RGBA"); bird.putalpha(ka)
bird = bird.crop(bird.getbbox())
BW = 620
bird = bird.resize((BW, round(bird.height * BW / bird.width)), Image.LANCZOS)
gray = ImageEnhance.Color(bird).enhance(0.45)
gray = ImageEnhance.Brightness(gray).enhance(0.92)

jua = lambda s: ImageFont.truetype(f"{FD}/Jua-Regular.ttf", s)
gaegu = lambda s: ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", s)

def emoji_img(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    return im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)

def scene_bg(top, bottom, title, sub, ink=(40, 30, 30), ink2=(70, 60, 60)):
    bg = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(round(top[i] * (1 - k) + bottom[i] * k) for i in range(3)))
    d.rectangle([0, 1380, W, H], fill=tuple(max(0, c - 25) for c in bottom))  # floor
    d.text((W // 2, 300), title, font=jua(96), fill=ink, anchor="mm")
    d.text((W // 2, 410), sub, font=gaegu(60), fill=ink2, anchor="mm")
    return bg

MON = scene_bg((28, 34, 64), (60, 66, 104), "일요일 11:59 PM", "내일 출근인 나", ink=(245, 240, 230), ink2=(200, 200, 215))
FRI = scene_bg((255, 236, 170), (255, 196, 120), "금요일 5:59 PM", "퇴근 1분 전의 나")
STAMP = ImageFont.truetype(f"{FD}/Gaegu-Bold.ttf", 40)

def put(bg, img, cx, footy, sx=1.0, sy=1.0, rot=0.0):
    w, h = round(img.width * sx), round(img.height * sy)
    im = img.resize((w, h), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    bg.paste(im, (round(cx - im.width / 2), round(footy - im.height)), im)

def stamp(fr):
    lay = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((40, 1560), "@baepbaep_official", font=STAMP, fill=(255, 255, 255, 150))
    return Image.alpha_composite(fr.convert("RGBA"), lay).convert("RGB")

proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
snaps = []
def emit(fr, i):
    fr = stamp(fr); proc.stdin.write(fr.tobytes())
    if i % 20 == 0: snaps.append(fr.resize((270, 480)))

i = 0
cloud = emoji_img("🌧️", 150)
# Part A — Sunday night: flattened, slow sway, rain cloud drifting, "..." blinking (5 s)
for f in range(5 * FPS):
    t = f / FPS
    fr = MON.copy()
    sway = 3 * math.sin(t * 1.6)
    sink = 0.06 * min(1, t / 2)                 # slowly melts flatter
    put(fr, gray, 540, 1400, 1.08 + sink * 0.6, 0.86 - sink, sway)
    fr.paste(cloud, (round(470 + 25 * math.sin(t * 0.9)), 640), cloud)
    if int(t * 2) % 2 == 0:
        ImageDraw.Draw(fr).text((800, 900), "...", font=jua(90), fill=(220, 220, 235), anchor="mm")
    emit(fr, i); i += 1

# quick white flash between scenes
for f in range(4):
    emit(Image.blend(FRI, Image.new("RGB", (W, H), "white"), 1 - f / 4), i); i += 1

# Part B — Friday: bouncing on a beat (2 hops/s), squash & stretch, side-to-side, sparkles (6.5 s)
spark = emoji_img("✨", 110); party = emoji_img("🎉", 120)
BEAT = 0.5
for f in range(round(6.5 * FPS)):
    t = f / FPS
    ph = (t % BEAT) / BEAT                       # 0..1 within a hop
    hop = math.sin(ph * math.pi)                 # 0 on the ground, 1 at the top
    land = max(0, 1 - ph / 0.18) if ph < 0.18 else 0  # squash right after landing
    sx = 1.0 + 0.16 * land - 0.06 * hop
    sy = 1.0 - 0.18 * land + 0.10 * hop
    side = 70 * math.sin(t * math.pi / BEAT / 2)  # left-right every two hops
    rot = -9 * math.sin(t * math.pi / BEAT / 2)
    fr = FRI.copy()
    # shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    r = round(230 - 70 * hop)
    ImageDraw.Draw(sh).ellipse([540 + side - r, 1385, 540 + side + r, 1425], fill=(120, 70, 20, 70))
    fr = Image.alpha_composite(fr.convert("RGBA"), sh).convert("RGB")
    put(fr, bird, 540 + side, 1400 - 170 * hop, sx, sy, rot)
    for k, (ex, ey, ph0) in enumerate([(170, 780, 0.0), (900, 700, 0.33), (880, 1150, 0.66), (200, 1180, 0.5)]):
        s = 0.5 + 0.5 * math.sin((t * 3 + ph0) * math.pi * 2)
        if s > 0.2:
            sz = round(70 + 50 * s); im = spark.resize((sz, sz))
            fr.paste(im, (ex - sz // 2, ey - sz // 2), im)
    if t > 0.4:
        pz = round(120 * min(1, (t - 0.4) / 0.2))
        im = party.resize((pz, pz)); fr.paste(im, (760 - pz // 2, 560 - pz // 2), im)
    emit(fr, i); i += 1

proc.stdin.close(); proc.wait()
sheet = Image.new("RGB", (270 * 8, 480 * ((len(snaps) + 7) // 8)), "white")
for k, s in enumerate(snaps): sheet.paste(s, ((k % 8) * 270, (k // 8) * 480))
sheet.save(OUT.replace(".mp4", "_sheet.jpg"))
