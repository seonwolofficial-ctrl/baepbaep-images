import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
FD = sys.argv[1]; SRC = "/home/claude/out_v8"; OUT = "/home/claude/reel1"
W, H, FPS = 1080, 1920, 30
BG = (238, 233, 226)
jua = ImageFont.truetype(f"{FD}/Jua-Regular.ttf", 68)
durs = [1.6, 1.6, 1.9, 2.1, 2.1, 2.1, 2.7, 2.7, 3.6]
base = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(base)
d.text((W // 2, 120), "중장기 전략 보고 날 생긴 일", font=jua, fill=(40, 30, 30), anchor="mm")
TOP = 210  # slide top; leaves ~360px at bottom for reel UI
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"{OUT}/reel_megatrend.mp4"], stdin=subprocess.PIPE)
for i, dur in enumerate(durs):
    sl = Image.open(f"{SRC}/0{i+1}.jpg").convert("RGB")
    n = round(dur * FPS)
    for f in range(n):
        t = min(1, f / 5)  # quick pop-in over 5 frames
        s = 0.94 + 0.06 * (1 - (1 - t) ** 3)
        fr = base.copy()
        im = sl.resize((round(1080 * s), round(1350 * s)), Image.LANCZOS) if s < 1 else sl
        fr.paste(im, ((W - im.width) // 2, TOP + (1350 - im.height) // 2))
        p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait()
fr.save(f"{OUT}/cover_last.jpg")
