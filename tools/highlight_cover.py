# 하이라이트 커버 4장 (확정 표정 + 단색, 새 AI 그림 0장)
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import os
W,H=1080,1920
SET=[('1_웃음',24,'FFECAA'),('2_사랑',12,'FFDCE0'),('3_생각',18,'D2E3F2'),('4_행운',20,'D3EBD2')]
SC=1.06
os.makedirs('out',exist_ok=True)
tiles=[]
for name,n,hexc in SET:
    im=np.asarray(Image.open(f'repo/assets/emotes/emo_{n:02d}.png').convert('RGB')).astype(float)
    bg=np.array([int(hexc[i:i+2],16) for i in (0,2,4)],float)
    near=im.min(2)>238
    lab,_=nd.label(near); out=lab==lab[2,2]
    # 선 안에 갇힌 흰 조각도 바탕으로 (머리털과 나비 사이)
    l0,k0=nd.label(im.min(2)>245)
    for i in range(1,k0+1):
        m=l0==i
        if n==18 and m.sum()>60: out|=m
    # 바닥 그림자 지우기
    if n==24:
        yy=np.arange(1024)[:,None]; sh=(im.max(2)-im.min(2)<14)&(im.mean(2)>130)&(yy>800)&~out
        sh=nd.binary_dilation(sh,iterations=3)&(yy>800); im[sh]=255; out|=sh
    # 부리 안 검은 점 메우기 (닫힌 부리)
    if n==18:
        br=(np.abs(im-np.array([105,56,28])).sum(2)<60); lb,kb=nd.label(br); z=nd.sum(br,lb,range(1,kb+1)); br=lb==1+np.argmax(z)
        full=nd.binary_fill_holes(nd.binary_closing(br,iterations=3)); hole=full&~br
        print('부리 점 메움',hole.sum()); im[nd.binary_dilation(hole,iterations=2)&full]=np.median(im[br],0)
    ink=~out
    ring=nd.binary_dilation(out,iterations=3)
    r=np.where(ring[...,None],im*bg/255,im)
    # 몸통 중심: 분홍+크림 가장 큰 덩어리
    pink=(np.abs(im-np.array([236,161,156])).sum(2)<60)|(np.abs(im-np.array([254,249,216])).sum(2)<40)
    pink=nd.binary_opening(pink,iterations=25)
    l3,k3=nd.label(pink); b=l3==(1+np.argmax(nd.sum(pink,l3,range(1,k3+1))))
    ys,xs=np.where(b); bx=(xs.min()+xs.max())/2; by=(ys.min()+ys.max())/2; bw=xs.max()-xs.min()
    Y,X=np.where(ink)
    # 전체를 감싸는 가장 작은 원에 가깝게 중심 이동
    c=np.array([bx,by]); P=np.c_[X,Y][::7].astype(float); q=c.copy()
    for t in range(1,3000):
        d=P-q; f=d[np.argmax((d**2).sum(1))]; q+=f/(t+1)
    cen=q
    rad=np.sqrt(((P-cen)**2).sum(1)).max()*SC
    im2=Image.fromarray(r.clip(0,255).astype('uint8')).resize((round(1024*SC),)*2,Image.LANCZOS)
    cv=Image.new('RGB',(W,H),tuple(int(v) for v in bg))
    cv.paste(im2,(round(W/2-cen[0]*SC),round(H/2-cen[1]*SC)))
    cv.save(f'out/highlight_{name}.jpg',quality=95,subsampling=0)
    def near_c(t):
        m=np.abs(im-np.array(t)).sum(2)<30; return np.median(im[m],0) if m.any() else None
    print(name,im.shape,'몸폭',round(bw*SC),'전체 반지름',round(rad),'/540 몸색',near_c((236,161,156)),'배',near_c((254,249,216)),'부리',near_c((100,52,24)))
    tiles.append(cv)
# 미리보기: 실제 프로필처럼
S=Image.new('RGB',(1080,760),(15,17,20)); d=ImageDraw.Draw(S)
from PIL import ImageFont
import glob
fp=(glob.glob('/usr/share/fonts/**/NotoSansCJK-Regular.ttc',recursive=True)+glob.glob('/usr/share/fonts/**/Nanum*.ttf',recursive=True))[0]
def circ(cv,D):
    q=cv.crop((0,420,1080,1500)).resize((D,D),Image.LANCZOS); m=Image.new('L',(D*4,D*4),0); ImageDraw.Draw(m).ellipse((0,0,D*4-1,D*4-1),fill=255); return q,m.resize((D,D),Image.LANCZOS)
for bgc,y0 in(((15,17,20),0),((255,255,255),380)):
    d.rectangle((0,y0,1080,y0+380),fill=bgc); fc=(240,)*3 if y0==0 else (20,)*3
    for i,(cv,s) in enumerate(zip(tiles,SET)):
        q,m=circ(cv,200); x=40+i*265; S.paste(q,(x,y0+60),m); t=s[0][2:]; f=ImageFont.truetype(fp,34)
        d.text((x+100,y0+290),t,font=f,fill=fc,anchor='mm')
S.save('out/preview.png')
T=Image.new('RGB',(4*90,90),(15,17,20))
for i,cv in enumerate(tiles):
    q,m=circ(cv,80); T.paste(q,(5+i*90,5),m)
T.resize((1440,360),Image.NEAREST).save('small.png')
B=Image.new('RGB',(2160,2160))
for i,cv in enumerate(tiles): B.paste(cv.crop((0,420,1080,1500)),(i%2*1080,i//2*1080))
B.save('big.png')

C=Image.new('RGB',(1400,700))
a=Image.open('out/highlight_3_생각.jpg'); C.paste(a.crop((330,780,590,1040)).resize((700,700)),(0,0)); C.paste(a.crop((390,540,650,800)).resize((700,700)),(700,0)); C.save('chk.png')
