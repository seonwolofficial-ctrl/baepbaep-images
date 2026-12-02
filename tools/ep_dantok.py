"""'단톡은 황새가 본다' two-panel layout with drawn messenger overlays."""
import sys
from PIL import Image, ImageDraw, ImageFont

P1, P2, OUT = sys.argv[1:4]
B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
M = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W, H = 1080, 1350
PH = (H - 4) // 2
canvas = Image.new("RGB", (W, H), "white")

def fit(path, box):
    im = Image.open(path).convert("RGB")
    if box: im = im.crop(box)
    w, h = im.size; ch = round(w * PH / W)
    y0 = max(0, (h - ch) // 2)
    return im.crop((0, y0, w, y0 + ch)).resize((W, PH), Image.LANCZOS)

canvas.paste(fit(P1, None), (0, 0))
CROP2 = tuple(map(int, sys.argv[4].split(","))) if len(sys.argv) > 4 else None
canvas.paste(fit(P2, CROP2), (0, PH + 4))
d = ImageDraw.Draw(canvas, "RGBA")
d.rectangle((0, PH, W, PH + 3), fill="black")

MSG = ["팀장님 따라 회의실 가다가", "가랑이 찢어질 뻔ㅋㅋ", "보폭이 2m임"]
BUBBLE = (255, 236, 150)  # generic warm yellow, no app branding
fm = ImageFont.truetype(M, 30)

def my_bubble(x1, y, unread):
    """Right-aligned 'sent' bubble ending at x1. Returns bottom y."""
    lh = 42; pad = 20
    tw = max(d.textlength(s, font=fm) for s in MSG)
    bw, bh = tw + 2 * pad, lh * len(MSG) + 2 * pad - 8
    x0 = x1 - bw
    d.rounded_rectangle((x0, y, x1, y + bh), radius=22, fill=BUBBLE, outline=(40, 40, 40), width=2)
    for i, s in enumerate(MSG):
        d.text((x0 + pad, y + pad + i * lh), s, font=fm, fill=(30, 30, 30))
    if unread:
        d.text((x0 - 12, y + bh - 6), unread, font=ImageFont.truetype(B, 30), fill=(235, 170, 0), anchor="rd")
    return y + bh

def card(x0, y0, x1, y1, title):
    d.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=(255, 255, 255, 235), outline=(40, 40, 40), width=3)
    d.line((x0, y0 + 64, x1, y0 + 64), fill=(200, 200, 200), width=2)
    d.text(((x0 + x1) / 2, y0 + 33), title, font=ImageFont.truetype(B, 30), fill=(30, 30, 30), anchor="mm")

# panel 1: what Baepbaep thinks they sent
my_bubble(1040, 70, unread="7")  # 8-person room: 7 unread right after sending

# panel 2: the real room, read by the team lead
y0 = PH + 4 + 36
card(30, y0, 560, y0 + 430, "팀 단톡방 8")
by = my_bubble(535, y0 + 90, unread=None)  # everyone has read it
fr = ImageFont.truetype(M, 30)
d.ellipse((50, by + 30, 104, by + 84), fill=(245, 245, 245), outline=(40, 40, 40), width=2)
d.text((77, by + 57), "황", font=ImageFont.truetype(B, 26), fill=(30, 30, 30), anchor="mm")
d.text((118, by + 26), "황팀장", font=ImageFont.truetype(R, 24), fill=(90, 90, 90))
d.rounded_rectangle((118, by + 58, 118 + d.textlength("확인했습니다", font=fr) + 40, by + 118), radius=22, fill="white", outline=(40, 40, 40), width=2)
d.text((138, by + 66), "확인했습니다", font=fr, fill=(30, 30, 30))

# punchline
lines = ["낮말은 새가 듣고", "단톡은 황새가 본다"]
fc = ImageFont.truetype(B, 50)
bw = max(d.textlength(s, font=fc) for s in lines) + 64
bh = 2 * 68 + 30
bx0 = (W - bw) / 2; by0 = H - 36 - bh
d.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), radius=14, fill="black")
for i, s in enumerate(lines):
    d.text((W / 2, by0 + 15 + 34 + i * 68), s, font=fc, fill="white", anchor="mm")
canvas.save(OUT)
print(OUT)
