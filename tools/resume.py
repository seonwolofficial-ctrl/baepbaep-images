import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math
photo, crop_box, name, sign, out = sys.argv[1], tuple(map(int,sys.argv[2].split(','))), sys.argv[3], sys.argv[4], sys.argv[5]
np.random.seed(3)
B="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
M="/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
R="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W,H=1080,1350
base=np.ones((H,W,3))*np.array([248,244,234])
base+=np.random.normal(0,2.2,(H,W,1))
bl=Image.fromarray((np.random.rand(H//60,W//60)*255).astype('uint8')).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(60))
base+=((np.array(bl)/255.0-0.5)*8)[...,None]
yy,xx=np.mgrid[0:H,0:W]
r=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)
base-=(np.clip(r-0.8,0,1)**2*25)[...,None]
def fold(d,amp,w): return amp*np.tanh(d/w)*np.exp(-(d/(w*4))**2)
base+=(fold(yy-660,-3.5,18)+fold(xx-540,-3,18))[...,None]
ring=np.exp(-((np.sqrt((xx-150)**2+(yy-1240)**2)-70)/6)**2)
base-=(ring*5)[...,None]*np.array([0.6,0.9,1.4])
paper=Image.fromarray(np.clip(base,0,255).astype('uint8')).convert("RGBA")
L_=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L_)
ink=(40,38,35,240); lab=(226,220,205,175)
def fit(t,fp,s,mw):
    while s>18:
        f=ImageFont.truetype(fp,s)
        if d.textlength(t,font=f)<=mw: return f
        s-=2
    return ImageFont.truetype(fp,s)
d.text((W/2,95),"이   력   서",font=ImageFont.truetype(B,74),fill=ink,anchor="mm")
Lx,Rx=60,1020; T=170; PH=400; rr=PH//4; px1=Lx+300
rows_r=[("성명",name),("생년월일","기억 안 남"),("신장","10cm (털 포함 12cm)"),("MBTI","그날그날 다름 (I는 확실)")]
labw=170
for i,(k,v) in enumerate(rows_r):
    y0=T+i*rr; y1=y0+rr
    d.rectangle((px1,y0,px1+labw,y1),fill=lab)
    d.text((px1+labw/2,(y0+y1)/2),k,font=fit(k,B,34,labw-20),fill=ink,anchor="mm")
    d.text((px1+labw+24,(y0+y1)/2),v,font=fit(v,M,40,Rx-px1-labw-40),fill=ink,anchor="lm")
    d.line((px1,y1,Rx,y1),fill=ink,width=2)
rows=[("주소","우리 집 이불 속"),("보유 기술","추우면 0.3초 만에 1.5배 동그래지기"),("특기","날 수 있음. 근데 귀찮음"),("희망 근무지","여러분 엄지손가락 아래"),("희망 연봉","좋아요 1개당 해바라기씨 1알"),("특이 사항","정수리 털은 눌러도 다시 섬")]
labw2=200; y=T+PH; rh=70
for k,v in rows:
    d.rectangle((Lx,y,Lx+labw2,y+rh),fill=lab)
    d.text((Lx+labw2/2,y+rh/2),k,font=fit(k,B,34,labw2-24),fill=ink,anchor="mm")
    d.text((Lx+labw2+24,y+rh/2),v,font=fit(v,M,37,Rx-Lx-labw2-40),fill=ink,anchor="lm")
    y+=rh; d.line((Lx,y,Rx,y),fill=ink,width=2)
iy0=y; iy1=y+190
d.rectangle((Lx,iy0,Lx+labw2,iy1),fill=lab)
d.text((Lx+labw2/2,(iy0+iy1)/2),"자기소개",font=ImageFont.truetype(B,34),fill=ink,anchor="mm")
lines=sys.argv[6].split("|") if len(sys.argv)>6 else ["기쁘면 동그래지고, 슬프면 납작해져요.","계획은 잘 세우는데 실행은 내일의 몫.","낯가리지만, 여기선 용기 내 볼게요."]
fsz=min(fit(t,M,35,Rx-Lx-labw2-44).size for t in lines); f=ImageFont.truetype(M,fsz)
for j,t in enumerate(lines): d.text((Lx+labw2+24,iy0+42+j*54),t,font=f,fill=ink,anchor="lm")
d.rectangle((Lx,T,Rx,iy1),outline=ink,width=4)
for x in (px1,px1+labw): d.line((x,T,x,T+PH),fill=ink,width=2)
d.line((Lx,T+PH,Rx,T+PH),fill=ink,width=2); d.line((Lx+labw2,T+PH,Lx+labw2,iy1),fill=ink,width=2)
fy=iy1+48
d.text((W/2,fy),"위 기재 사항은 대체로 사실입니다.",font=ImageFont.truetype(R,30),fill=(95,90,85,230),anchor="mm")
d.text((860,fy+66),"2026. 12.   "+sign,font=ImageFont.truetype(M,34),fill=ink,anchor="rm")
st=Image.new("RGBA",(120,120),(0,0,0,0)); sd=ImageDraw.Draw(st); red=(196,45,45,190); cx,cy=60,78
for ang in (-35,0,35):
    a=math.radians(ang-90); sd.line((cx,cy,cx+math.cos(a)*48,cy+math.sin(a)*48),fill=red,width=11)
sd.line((cx,cy,cx,cy+28),fill=red,width=10)
L_.alpha_composite(st.rotate(-12,resample=Image.BICUBIC),(890,fy+6))
paper.alpha_composite(L_)
ph=Image.open(photo).convert("RGB").crop(crop_box).resize((300,PH),Image.LANCZOS)
paper.alpha_composite(ph.convert("RGBA"),(Lx,T))
ImageDraw.Draw(paper).rectangle((Lx,T,px1,T+PH),outline=(40,38,35),width=2)
paper.convert("RGB").save(out)
