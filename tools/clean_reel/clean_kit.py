"""깔끔 미니멀 릴스 공용 부품. 사용법은 31_깔끔_미니멀_릴스_틀.md
준비: pip install --break-system-packages cairocffi pillow numpy scipy fonttools brotli  (ffmpeg, Noto Sans CJK 필요)
편별 파일은 clean_reel.py를 복사해 장면·대사만 바꾼다."""
import cairocffi as C, math, random, os, sys, glob, subprocess, urllib.request, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
W,H=1080,1920; LW=7.5; FPS=30
BASE_URL='https://raw.githubusercontent.com/seonwolofficial-ctrl/baepbaep-images/7fceb02f5550ce94be727e29efc54722a3bf9751/assets/base_v1.png'
rnd=random.Random(4)

def F(size,w='Medium'):
    return ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc',size,index=1)
def base_png():
    if not os.path.exists('base_v1.png'): urllib.request.urlretrieve(BASE_URL,'base_v1.png')
    return 'base_v1.png'
def gaegu(size):
    if not os.path.exists('gaegu-latin.ttf'):
        subprocess.run('npm pack @fontsource/gaegu --silent && tar xzf fontsource-gaegu-*.tgz',shell=True,check=True,stdout=subprocess.DEVNULL)
        from fontTools.ttLib import TTFont
        f=TTFont('package/files/gaegu-latin-700-normal.woff2');f.flavor=None;f.save('gaegu-latin.ttf')
    return ImageFont.truetype('gaegu-latin.ttf',size)

def new():
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);return s,c
def pil(s):
    a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4).astype(np.float32)
    al=a[...,3:];rgb=np.where(al>0,a[...,:3]*255/np.maximum(al,1),0)[...,::-1]
    return Image.fromarray(np.concatenate([rgb,al],2).clip(0,255).astype(np.uint8),'RGBA')
def shape(c,P,fill=None,closed=True,r=16,lw=LW,wob=1.5,stroke=(0,0,0)):
    """꼭짓점 P를 잇는 검은 선(모서리 둥글게, 아주 살짝 흔들림) + 단색 칠. closed=False면 선만"""
    Q=[];n=len(P)
    if closed:
        for i in range(n):
            a,b,d=P[i-1],P[i],P[(i+1)%n]
            la,ld=math.dist(a,b),math.dist(b,d);q=min(r,la/2,ld/2)
            s=(b[0]+(a[0]-b[0])*q/la,b[1]+(a[1]-b[1])*q/la);e=(b[0]+(d[0]-b[0])*q/ld,b[1]+(d[1]-b[1])*q/ld)
            Q+=[tuple((1-t)**2*s[j]+2*t*(1-t)*b[j]+t*t*e[j] for j in(0,1)) for t in(0,.25,.5,.75,1)]
        Q.append(Q[0])
    else: Q=P
    R=[]
    for a,b in zip(Q,Q[1:]):
        L=max(1,int(math.dist(a,b)/12));R+=[(a[0]+(b[0]-a[0])*k/L,a[1]+(b[1]-a[1])*k/L) for k in range(L)]
    R.append(Q[-1]);p=[rnd.uniform(0,6.3) for _ in range(4)];T=[];d=0
    for i,(x,y) in enumerate(R):
        if i:d+=math.dist(R[i],R[i-1])
        T.append((x+wob*(math.sin(d/60+p[0])+.5*math.sin(d/23+p[1])),y+wob*(math.sin(d/66+p[2])+.5*math.sin(d/25+p[3]))))
    for q in T:c.line_to(*q)
    if closed:c.close_path()
    if fill:c.set_source_rgb(*[v/255 for v in fill]);c.fill_preserve()
    c.set_source_rgb(*stroke);c.set_line_width(lw);c.stroke()
def dot(c,x,y,r,col):
    c.arc(x,y,r,0,7);c.set_source_rgb(*[v/255 for v in col]);c.fill()
def label(im,xy,txt,size,w='Bold'):
    ImageDraw.Draw(im).text(xy,txt,font=F(size,w),fill=(30,30,30,255),anchor='mm');return im
def bubble(cx,cy,lines,tail,size=52):
    """말풍선. 크기는 글자 길이에 맞춰 자동. tail = 꼬리 끝(말하는 쪽)"""
    w=max(F(size).getlength(l) for l in lines)+128;h=62+size*1.38*len(lines)
    s,c=new();N=60;P=[];dl=.17;e=.78
    a0=math.atan2((tail[1]-cy)/h,(tail[0]-cx)/w)
    for i in range(N+1):
        t=a0+dl+(2*math.pi-2*dl)*i/N;co,si=math.cos(t),math.sin(t)
        P.append((cx+w/2*math.copysign(abs(co)**e,co),cy+h/2*math.copysign(abs(si)**e,si)))
    P.append(tail);shape(c,P,(255,255,255),r=4,wob=1);im=pil(s);d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):d.text((cx,cy+(i-(len(lines)-1)/2)*size*1.28),l,font=F(size),fill=(20,20,20,255),anchor='mm')
    return im
def bird(scale=.53,flip=False,path=None):
    """공식 기준 v1을 그대로 오려 온다. path로 다른 확정 그림(흰 배경 1024)을 넣을 수 있다"""
    im=Image.open(path or base_png()).convert('RGB');k=im.copy()
    for q in((0,0),(1023,0),(0,1023),(1023,1023)):ImageDraw.floodfill(k,q,(0,255,0),thresh=60)
    out=(np.array(k)==[0,255,0]).all(2);o=np.array(im).astype(int)
    if not path: out|=(o.min(2)>235)&(np.indices(out.shape)[0]>690)   # v1 발가락 사이 흰 틈
    m=1-gaussian_filter(out.astype(float),.8)
    r=Image.fromarray(np.dstack([o,m*255]).clip(0,255).astype(np.uint8),'RGBA')
    ys,xs=np.where(~out);r=r.crop((xs.min()-6,ys.min()-6,xs.max()+7,ys.max()+7))
    if flip:r=r.transpose(Image.FLIP_LEFT_RIGHT)
    return r.resize((int(r.width*scale),int(r.height*scale)),Image.LANCZOS)
def fade(im,k):
    if k>=1:return im
    im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:int(v*k)));return im
def ramp(t,a,b,f=.16):return max(0,min(1,1 if a==0 else (t-a)/f,(b-t)/f))

class Reel:
    """layers: 정지 그림 목록. shake: [(그림, [(시작,끝)…])] 그 시간에만 떨림. talk: [(말풍선, 시작, 끝)]"""
    def __init__(s,layers,shake,talk,sec,bird_xy=(52,1486),bird_im=None,stamp=(40,1512)):
        s.base=Image.new('RGBA',(W,H),(255,)*4)
        for l in layers:s.base.alpha_composite(l)
        ImageDraw.Draw(s.base).text(stamp,'@baepbaep_official',font=gaegu(32),fill=(165,165,165,255))
        s.shake,s.talk,s.sec,s.xy,s.b=shake,talk,sec,bird_xy,bird_im or bird()
        assert talk[0][1]==0,'첫 말풍선은 0초에 떠 있어야 한다(훅)'
        assert sec<=10,'10초 이내'
    def frame(s,t):
        im=s.base.copy()
        for p,on in s.shake:
            dx=(-3,3)[int(t*15)%2] if any(a<=t<b for a,b in on) else 0
            im.alpha_composite(p if not dx else p.transform((W,H),Image.AFFINE,(1,0,dx,0,1,0)))
        b=s.b.resize((s.b.width,int(s.b.height*(1+.012*math.sin(t*2*math.pi/1.6)))),Image.LANCZOS)
        im.alpha_composite(b,(s.xy[0],s.xy[1]-b.height))
        for B,a,z in s.talk:
            r=ramp(t,a,z)
            if r>0:im.alpha_composite(fade(B,r))
        return im.convert('RGB')
    def sheet(s,out='check.png'):
        """대사가 바뀔 때마다 한 장씩 뽑아 나란히 놓은 검수 그림"""
        T=[0]+[a+.3 for _,a,_ in s.talk if a>0]
        S=Image.new('RGB',(370*len(T)-10,640),'gray')
        for i,t in enumerate(T):S.paste(s.frame(t).resize((360,640),Image.LANCZOS),(370*i,0))
        S.save(out)
    def video(s,out):
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for i in range(int(s.sec*FPS)):p.stdin.write(s.frame(i/FPS).tobytes())
        p.stdin.close();assert p.wait()==0
def main(reel,name):
    reel.sheet()
    if 'video' in sys.argv:reel.video(name)
