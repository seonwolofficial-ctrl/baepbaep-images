"""뱁뱁이 하트 던지기. python3 clean_throw.py [video] → throw.mp4. 같은 폴더에 clean_heart, clean_fly, clean_moves, clean_turn, clean_motion, clean_kit 필요
멀고 높은 곳에서 날아와 착지 → 한 템포 쉼 → 손하트 동작으로 하트를 띄워 기를 모음 → 머리 위에서 두 손으로 받쳐 들고 그대로 온 힘을 다해 던짐 → 액정이 깨짐 → 하트와 별이 쏟아지며 폭발"""
import sys
_a=sys.argv;sys.argv=['x']
from clean_fly import *
from clean_fly import _sf
from clean_heart import _H,HS
sys.argv=_a
import wave
from scipy.signal import lfilter
from scipy.interpolate import PchipInterpolator
UH=_H/(HS*16)                                                             # 크기 1짜리 하트(가로 ±1.02, 위 -.88, 아래 .86)
SC,GY=.52,1560;RED=(241,96,106);DEEP=(236,66,82);SEC=13.1                 # 하트색: 앞 하트 릴스(244,121,126)보다 살짝 더 빨강(사용자)
TL,TU=2.62,3.46                                                           # 착지, (한 템포 쉬고) 손을 듦
HP=TU+.16                                                                 # 손끝에서 작은 하트가 톡 튀어나오는 때(하트 릴스와 같은 간격)
STEP=(4.10,4.72,5.34,5.96,6.58,7.81);RS=(40.6,92,160,235,310,385,460)      # 기가 들어갈 때마다 커지는 하트. 마지막은 두 손으로 받친 뒤 한 번 더
TW,TC,TB,TR,THIT=7.45,7.75,8.05,8.55,8.79                                 # 하트를 살짝 띄움, 두 손으로 받음, 웅크리기 시작, 놓음, 화면에 쾅
CRK=(THIT,THIT+.32,THIT+.54);TX=10.05;TO=10.74;TE=11.14                      # 금이 가는 세 번, 폭발, 빛이 걷히기 시작, 마지막 인사
LX=440                                                                    # 하트를 오른손에 들 자리를 비우려고 왼쪽에 앉는다. 하트를 띄우면서 그 밑(가운데)으로 폴짝 들어간다
# ── 날아오기(첫 판의 길 그대로. 사용자: 너무 날아오는 걸 오바했어, 아까 전 내려오는 모습이 나아). 크기는 거리의 반비례(가까울수록 빨리 커진다)
Zf=PchipInterpolator((0,.8,1.5,2.1,TL),(8.4,4.4,2.35,1.4,1.));SZ=lambda t:SC/float(Zf(cl(t/TL)*TL))
PX=CubicSpline((0,.55,1.1,1.6,2.1,TL),(880,660,340,350,540,LX),bc_type=((1,-330),(1,-60)))
PY=PchipInterpolator((0,.55,1.1,1.6,2.1,TL),(490,560,650,770,1010,GY))
YW=((0,-40),(.95,-36),(1.35,34),(1.95,34),(2.35,-10),(TL+.32,-10),(TU-.2,8),(TW,8),(TC,3),(TO,3),(TE,8))
# 날아올 때 끊겨 보이지 않게: 길·방향의 꺾이는 곳을 둥글린다. 양 끝(시작점과 착지점)은 그대로
from scipy.ndimage import gaussian_filter1d as _gf
_ft=np.arange(0,round(TL*480)+1)/480
def _smooth(f,sg):
    v=np.array([float(f(x)) for x in _ft]);n=int(sg*480*4);e=np.r_[2*v[0]-v[n:0:-1],v,2*v[-1]-v[-2:-n-2:-1]];return CubicSpline(_ft,_gf(e,sg*480)[n:-n])
PX,PY,YWs=_smooth(PX,.045),_smooth(PY,.07),_smooth(lambda x:key(x,*YW),.05)
GL=((0,0),(.62,0),(.8,1),(1.42,1),(1.58,0),(9,0))
_ph=[0.]
for i in range(int(TL*240)+80):t_=i/240;_ph.append(_ph[-1]+(5.0+1.4*sm(cl((t_-1.9)/.6)))/240*(1-.85*key(t_,*GL)))
def phase(t):return float(np.interp(t*240,np.arange(len(_ph)),_ph))      # 정수로 자르면 가끔 한 장이 덜 움직인다
def grow(t):
    """하트 크기. 원기옥처럼 천천히 쭉 부푼다(사용자: 커지는 속도가 너무 빨라)"""
    if t<HP+.02:return 0
    r=RS[0]*key(t-HP,(0,0),(.11,1.35),(.2,.92),(.28,1))                     # 톡 튀어나오는 정도도 하트 릴스와 같다
    for s,a,b in zip(STEP,RS,RS[1:]):
        if t>s:w=(t-s)*(4.6 if s<TW else 9);r+=(b-a)*(1-math.exp(-w)*(1+w))
    return r
def push(t):return sum((.35 if s<TW else 1)*min(1,(t-s)/.12)*math.exp(-(t-s)*5) for s in STEP if t>=s)          # 기가 들어온 순간 몸이 꾹 눌리는 정도
heavy=lambda t:key(t,(STEP[2],0),(TW-.3,.45),(TW,.45),(TW+.06,0))+key(t,(TC+.1,0),(TC+.3,1),(TR-.1,1),(TR-.05,0))      # 하트가 커질수록 무겁다
load=lambda t:key(t,(TB,0),(TB+.18,1),(TR-.11,1.12),(TR-.01,0))          # 던지기 직전 그 자리에서 웅크려 힘을 모은 정도(손을 뒤로 빼지 않는다)
fwd=lambda t:key(t,(TR-.10,0),(TR+.03,1),(TR+.12,1.12),(TR+.62,1),(TR+1.05,0))      # 앞으로 내지른 정도
zoom=lambda t:SZ(t) if t<TL else SC*(1+.62*fwd(t))                        # 던질 때 화면 쪽으로 확 뛰어든다
def fly(t):
    yw=float(YWs(t)) if t<TL else key(t,*YW);S_=math.sin(math.radians(yw))
    if t<TL:
        vx,vy=float(PX(t,1)),float(PY(t,1));g=key(t,*GL);p2=2*math.pi*phase(t);k=SZ(t)/SC;L=cl((TL-t)/.3)
        return dict(x=float(PX(t)),y=float(PY(t))-3*k*math.sin(p2-.9)*(1-g)*L,up=1.5,yaw=yw,rot=cl(vx*.022,-15,15)*L+.9*math.sin(p2-1.6)*(1-g)*L,sq=1+.014*math.sin(p2-.6)*(1-g)*L,pitch=8*L,tw=cl(abs(yw)/10),**blinks(t,1.75))
    h=heavy(t);w,v=load(t),fwd(t)
    p=mixp(breathe(t),dict(x=LX+(540-LX)*sm(cl((t-TW)/(TC-TW))),up=34*4*(h_:=cl((t-TW)/(TC-TW)))*(1-h_),y=GY,yaw=yw,sq=jelly(t-TL,.30,24,9)),ruffle(t,TL+.12,.26),
           gaze(t,(0,0,0),(TW,4,-40),(TC+.2,0,0)),blinks(t,TL+.42,HP+.79-.16+.16,HP+.96,TE+1.1))
    p['tw']=cl(abs(yw)/8)
    K_=key(t,(TU-.1,0),(TU+.12,1.25),(TU+.28,1),(TW,1),(TC,0));p=mixp(p,dict(rot=-6*K_,sq=1-.045*K_))      # 하트 릴스의 갸웃(tilt_)과 같은 값
    p=mixp(p,dict(x=2.6*math.sin(t*88)*h,rot=(3.2*math.sin(t*6.3)+.9*math.sin(t*71))*h,sq=1-.05*h-.075*min(1,push(t))))
    u=cl((t-TR+.1)/.2);shk=math.sin(t*95)*w*(t<TR-.1)                      # 힘을 꽉 모아 부들부들
    p=mixp(p,dict(rot=1.2*shk,sq=(1-.21*w)*(1+.13*key(t,(TR-.1,0),(TR,1),(TR+.14,0))),x=4*shk,up=80*4*u*(1-u),pitch=-6*w+16*v))
    if t>TR+.1:p=mixp(p,dict(sq=jelly(t-TR-.1,.24,25,9)))
    e=key(t,(TO,0),(TE,1));p=mixp(p,dict(rot=-6*e+2.2*e*math.sin(t*10)))
    if STEP[5]-.04<t<TX:p['eyes']='squint'                       # 끙차
    if t>TX:p['eyes']='smile'
    return p
SPR=spring_of(fly,SEC,SC)
# ── 손: 하트 릴스의 손하트와 같은 날개(어깨에서 나와 끝이 깃털 두 갈래). 길이 167은 그대로 두고 어깨를 축으로 돌린다
AL=167.;AG=-70.4
def arm(t,yw):
    """(오른손 끝, 왼손 끝). 그림 좌표. 안 쓰는 손은 None. 왼손은 두 손으로 받칠 때만"""
    a=key(t,(TU,AG),(TC,AG),(TC+.12,-62),(TB+.18,-66),(TR-.10,-74),(TR+.03,30),(TR+.2,42))+3*heavy(t)*math.sin(t*60)+6*min(1,push(t))*cl((t-TC)/.1)
    k=key(t,(TU-.02,0),(TU+.16,1.06),(TU+.28,1),(TR+.55,1),(TR+.8,0));kl=key(t,(TW-.02,0),(TW+.18,1.06),(TW+.28,1),(TR+.55,1),(TR+.8,0));al=a
    if t>TX:k=key(t,(TX,0),(TX+.2,1));a=AG+8+15*math.sin((t-TE)*12);kl=0
    def H(k,a,sx,sy,sd):L=34+(AL-34)*k;q=math.radians(a*k+25*(1-k));return sx+sd*L*math.cos(q),sy+L*math.sin(q)
    if t<TW:                                                               # 하트 릴스의 손하트 그대로: 깃털 두 갈래를 세우며 얼굴 옆으로 톡
        k=key(t,(TU-.04,0),(TU+.14,1.1),(TU+.26,1));q=cl((TW-t)/.2);return ((232+22*k,520-172*k+3*math.sin(t*5)*k*q) if t>TU-.04 else None),None
    n=lerp(yw,A5,NEAR);return (H(k,a,float(lerp(yw,(0,45,90,180),(200,190,110,-200))),505,1) if k>.01 else None),(H(kl,al,float((n[0]+n[-1])[0]/2),512,-1) if kl>.01 else None)
def pose(t):
    p=fly(t);sp=dict(SPR(t));yw=p['yaw'];T_=None
    if t<TL:
        g=key(t,*GL);p['up']=0;f=1-abs(math.sin(math.radians(yw)));ab=abs(yw);r_=lambda k:float(lerp(ab,*(LEGA if k=='a' else LEGB)))
        T_a={'a':(r_('a')-50*(1-f),-34,66-34*f,ab),'b':(r_('b')-40*(1-f),-39,66-34*f,ab)}
        L_={'a':(r_('a')+12,12,-26,ab),'b':(r_('b')+16,10,-26,ab)};sp['feet']=mixf(T_a,L_,key(t,(TL-.45,0),(TL-.12,1)))
    if t>=TL:p['y']+=150*fwd(t)                                             # 앞으로 뛰어들면 화면 아래쪽(발 계산 뒤에 더해야 발이 안 뜬다)
    if t<TU-.04:p['sym']=sym_of(yw)                                         # 정면을 지날 때 눈·부리·머리털이 한 장 만에 건너뛰지 않게
    if t<TL+.22:
        a,s,l=cyc(phase(t));g=key(t,*GL);a=a*(1-g)+(.36+.08*math.sin(t*5))*g;s=s*(1-g)+g;l=l*(1-g)+.1*g
        if t>TL:k=key(t,(TL,0),(TL+.22,1));a=a*(1-k)-.75*k;s=s*(1-k)+.05*k;l*=1-k
        p['wings']=wings_for(yw,(a,s,l))
    if t>=TL+.22:
        R_,L_=arm(t,yw);A={}
        if R_:A['f']=R_
        if L_:A['n']=L_
        if A:p['arms']=A
        T_=R_
    return p,sp,T_
def scr(t,x,y,q=None):
    """그림 좌표 → 화면 좌표"""
    p,sp,_=q or pose(t);s=sp.get('sq',1);S=zoom(t);x=x*s**-.6;y=(y-693)*s-64;r=math.radians(p.get('rot',0));return p['x']+S*(x*math.cos(r)-y*math.sin(r)),p['y']-p.get('up',0)+S*(x*math.sin(r)+y*math.cos(r))
def tip(t):
    """오른손 끝의 화면 좌표"""
    q=pose(t);x,y=q[2] or (232,520);return scr(t,x+10,y-26,q)
def heart_c(c,x,y,rx,ry,deg=0,fill=RED,lw=None,shine=1):
    c.save();c.translate(x,y);c.rotate(math.radians(deg));c.scale(rx,ry)
    for q in UH[::16 if rx>60 else 40]:c.line_to(*q)
    c.close_path();c.restore();c.set_source_rgb(*[z/255 for z in fill]);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(lw or min(8,3.4+rx*.05));c.stroke()
    if shine and rx>26:
        c.save();c.translate(x,y);c.rotate(math.radians(deg));c.scale(rx,ry);c.set_source_rgb(1,1,1);c.set_line_width(.07)
        c.arc(-.50,-.36,.335,math.radians(196),math.radians(240));c.stroke();c.arc(-.50+.335*math.cos(math.radians(172)),-.36+.335*math.sin(math.radians(172)),.035,0,7);c.fill();c.restore()
def held(t):
    """들고 있는 하트. 한 손: 손끝 위에 떠 있음(원기옥처럼 살짝 떨어져 있다) → 두 손: 머리 위에 띄움"""
    r=grow(t);k=cl(r/385);e=t-HP;wob=(2+5*math.sin(5*e))*(1-k)+heavy(t)*(3.*math.sin(t*6.3-.8)+math.sin(t*66));b=-5*abs(math.sin(e*4))*cl(e/.4)*(1-k)
    d=wob+8-15*k;a=math.radians(d);L=.86*r;x,y=tip(t);y-=22+44*k+5*math.sin(t*2.6);P1=(x-20*k+L*math.sin(a),y+b-L*math.cos(a),d);g=min(1,push(t))
    if t>TW:
        u=cl((t-TW)/(TC-TW));m_=sm(u);q=pose(t);x,y=scr(t,0,246,q);y-=52+5*math.sin(t*2.6);d2=wob*.3+q[0].get('rot',0)*.3;a=math.radians(d2);L=.80*r;P2=(x+L*math.sin(a),y-L*math.cos(a),d2)
        P1=tuple(p+(z-p)*m_ for p,z in zip(P1,P2));P1=(P1[0],P1[1]-20*4*u*(1-u),P1[2])
    j=1
    return P1[0],P1[1],r*(1+.05*g)*(2-j),r*(1-.03*g)*j,P1[2]
def hcol(t):
    """처음엔 하트 릴스의 진한 작은 하트, 커지면서 하트색으로"""
    k=sm(cl((grow(t)-45)/130));return tuple(a+(b-a)*k for a,b in zip(DEEP,RED))
_g=np.random.default_rng(4);PT=[]
for n,s in enumerate(STEP[:5]):
    for j in range(9+2*n):h_=s+_g.uniform(-.35,.45);PT.append((h_-_g.uniform(.55,.75),h_,_g.uniform(-3.5,.36),_g.uniform(430,640),_g.uniform(.55,1.),_g.uniform(-30,30)))
def ki(c,t):
    """사방에서 빨려 들어오는 작은 하트들"""
    if t<HP+.1 or t>STEP[4]+.5:return
    x,y=tip(t);r=grow(t);cy=held(t)[1]
    for a,b,an,R,s,dg in PT:
        if a<t<b and a>HP+.1:
            u=(t-a)/(b-a);q=R*(1-u**2.1);A=an+1.1*u;k=min(1,u/.2)*(1-.55*u);X,Y=x+q*math.cos(A),cy+q*math.sin(A)*.9
            if Y<GY-20 and k*s>.2:heart_c(c,X,Y,30*s*k,30*s*k,dg+60*u,DEEP,5,0)
# ── 금: 진짜로 박살 난 핸드폰 액정(사용자: 금 쪽 쫙 폭력적으로 현실적으로). 맞은 자리는 하얗게 으스러지고, 굵은 금이 세 번에 걸쳐 화면 끝까지 순식간에 뻗는다.
# 유리 조각마다 뒤 그림이 조금씩 어긋나 보인다(굴절). 조각마다 밝기를 크게 다르게 하면 거울처럼 보이므로 하지 않는다
from scipy.spatial import Delaunay
from scipy.ndimage import label as _lab
CC=(540,860);_g=np.random.default_rng(47);SEG=[]                         # (x0,y0,x1,y1,굵기,나타나는 시각)
def _hit(a,b,p,q):
    """두 선분이 만나는 자리(0~1). 안 만나면 None"""
    d=(b[0]-a[0])*(q[1]-p[1])-(b[1]-a[1])*(q[0]-p[0])
    if abs(d)<1e-6:return None
    u=((p[0]-a[0])*(q[1]-p[1])-(p[1]-a[1])*(q[0]-p[0]))/d;v=((p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0]))/d;return u if 1e-3<u<=1 and 0<=v<=1 else None
_D=lambda x,y:math.hypot(x-CC[0],y-CC[1])
_far=lambda d:max(.42,1.25-d/900)                                         # 멀어질수록 가늘게
def _run(x,y,h,w,drift,L,when):
    """금 한 줄기: 거의 곧게, 가끔 툭 꺾이며 간다. 다른 금을 만나면 멈춘다. when(거리)=나타나는 시각"""
    own=len(SEG);go=0
    while go<L:
        s=_g.uniform(28,95);b=(x+s*math.cos(h),y+s*math.sin(h));H_=[u for p in SEG[:own] if (u:=_hit((x,y),b,p[:2],p[2:4])) is not None];T_=when(_D(x,y),go)
        if H_:u=min(H_);SEG.append((x,y,x+(b[0]-x)*u,y+(b[1]-y)*u,w*_far(_D(x,y)),T_));return
        SEG.append((x,y,*b,w*_far(_D(x,y)),T_));x,y=b;go+=s;h+=_g.normal(0,drift)+(_g.choice((-1,1))*_g.uniform(.12,.3) if _g.random()<.13 else 0)
        if not(-60<x<W+60 and -60<y<H+60):return
VC=8500.                                                                   # 금이 뻗는 빠르기(px/초). 눈 깜짝할 사이
_an=np.sort((np.arange(23)+_g.uniform(-.36,.36,23))*2*math.pi/23);_big=set(int(v) for v in _g.permutation(23)[:13]);_rad=[]
for n,a in enumerate(_an):                                                # 맞은 자리에서 사방으로
    big=n in _big;R0=_g.uniform(230,430);st=1 if n%2 else 2;own=len(SEG);keep,SEG=SEG,[]
    _run(CC[0]+16*math.cos(a),CC[1]+16*math.sin(a),a,7.2 if big else 4.0,.045,2400 if big else _g.uniform(150,420),lambda d,go:CRK[0]+d/VC if d<R0 or not big else CRK[st]+(d-R0)/VC)
    _rad.append(SEG);SEG=keep+SEG
def _onrad(k,R):
    """k번째 줄기에서 거리 R인 점"""
    for x,y,x1,y1,*_ in _rad[k]:
        a,b=_D(x,y),_D(x1,y1)
        if a<=R<=b:u=(R-a)/max(1e-6,b-a);return x+(x1-x)*u,y+(y1-y)*u
for R,pr in((34,.95),(58,.95),(88,.9),(128,.8),(180,.66),(250,.5),(345,.4),(480,.28),(660,.2)):      # 줄기 사이를 잇는 짧은 금. 거리가 제각각이라 거미줄처럼 가지런하지 않다
    for n in range(23):
        if _g.random()<pr:
            p,q=_onrad(n,R*_g.uniform(.74,1.24)),_onrad((n+1)%23,R*_g.uniform(.74,1.24))
            if p and q:SEG.append((*p,*q,3.6*_far(R),CRK[0]+R/VC+.012 if R<300 else CRK[1]+.03 if R<500 else CRK[2]+.03))
for n in range(84):                                                       # 비스듬히 갈라져 나온 금과 머리카락 금
    for _ in range(300):
        s=SEG[int(_g.integers(0,len(SEG)))];u=_g.uniform(.05,.95);x,y=s[0]+(s[2]-s[0])*u,s[1]+(s[3]-s[1])*u;d=_D(x,y)
        if 70<d<1250 and _g.random()<math.exp(-d/520):break
    h=math.atan2(s[3]-s[1],s[2]-s[0])+_g.choice((-1,1))*_g.uniform(.4,1.3);t0=s[5];_run(x+3*math.cos(h),y+3*math.sin(h),h,float(_g.uniform(3.2,4.8) if n%3 else 1.9),.05,_g.uniform(120,900),lambda d,go:t0+go/VC+.02)
def _jag(x,y,x1,y1,w):
    """곧은 선에 유리다운 잔 톱니"""
    L=math.hypot(x1-x,y1-y);k=max(1,int(L/15));nx,ny=-(y1-y)/max(L,1e-6),(x1-x)/max(L,1e-6);J=np.r_[0,_g.normal(0,min(1.5,.35*w),k-1) if k>1 else [],0];return [(x+(x1-x)*i/k+nx*J[i],y+(y1-y)*i/k+ny*J[i]) for i in range(k+1)]
LINE=[(_jag(x,y,x1,y1,w),w,T_,float(_g.uniform(.45,1)),(nx:=(1 if (x1-x)>0 else -1))) for x,y,x1,y1,w,T_ in SEG]
_a=_g.uniform(0,2*math.pi,420);_r=np.abs(_g.normal(0,1,420))**1.15*34*(1+.45*np.sin(_a*3+1)+.3*np.sin(_a*7));_P0=np.c_[CC[0]+_r*np.cos(_a),CC[1]+_r*np.sin(_a)]
CRUSH=[(_P0[q],float(_g.random())) for q in Delaunay(_P0).simplices if max(np.hypot(*(_P0[q[k]]-_P0[q[k-1]])) for k in range(3))<34]      # 으스러진 가운데: 유리 가루처럼 잘고 가장자리가 들쭉날쭉
CHIP=[]                                                                    # 금을 따라 떨어져 나간 잔 조각
for _ in range(230):
    s=SEG[int(_g.integers(0,len(SEG)))];u=_g.random();x,y=s[0]+(s[2]-s[0])*u+_g.normal(0,3),s[1]+(s[3]-s[1])*u+_g.normal(0,3);d=_D(x,y)
    if _g.random()<math.exp(-d/380)+.12:q=_g.uniform(3,11)*_far(d);a=_g.uniform(0,6.28);CHIP.append(([(x+q*_g.uniform(.5,1.2)*math.cos(a+v),y+q*_g.uniform(.5,1.2)*math.sin(a+v)) for v in(0,2.0,4.1)],float(_g.random()),s[5]))
def _shards():
    """금으로 나뉜 유리 조각마다 뒤 그림을 몇 px씩 어긋나게 하는 지도"""
    M=[]
    for st in range(3):
        im=Image.new('L',(W//2,H//2),255);d=ImageDraw.Draw(im)
        for P,w,T_,*_ in LINE:
            if T_<CRK[st]+.25:d.line([(x/2,y/2) for x,y in P],fill=0,width=2)
        L,n=_lab(np.asarray(im)>0);sz=np.bincount(L.ravel(),minlength=n+1);g=np.random.default_rng(5+st);A=np.where(sz<9000,15,8)*np.where(sz>120000,.35,1);an=g.uniform(0,6.28,n+1);am=g.uniform(.45,1,n+1)*A;am[0]=0;lt=np.where(sz>60000,1,1+g.uniform(-.05,.0,n+1));lt[0]=1
        L=np.repeat(np.repeat(L,2,0),2,1);yy,xx=np.mgrid[:H,:W];M.append((np.clip(yy+(np.sin(an)*am)[L].round().astype(int),0,H-1)*W+np.clip(xx+(np.cos(an)*am)[L].round().astype(int),0,W-1),(lt[L]*256).astype(np.uint32)[...,None]))
    return M
_SH=[]
def refract(s,t):
    if not _SH:_SH.extend(_shards())
    k=sum(t>=v+.035 for v in CRK)-1
    if k<0:return
    s.flush();B=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4);idx,lt=_SH[k];O=np.minimum(B.reshape(-1,4)[idx].astype(np.uint32)*lt>>8,255).astype(np.uint8);B[:]=O;s.mark_dirty()
def cracks(c,t,glow=0):
    if t<CRK[0]:return
    V=[(P,w*min(1,(t-T_)/.02+.4),hl) for P,w,T_,hl,_ in LINE if t>=T_]
    def web(f,rgb,al=1,dx=0,dy=0,vary=False):
        c.set_source_rgba(*rgb,al)
        for P,w,hl in V:
            if vary:c.set_source_rgba(*rgb,al*hl)
            c.move_to(P[0][0]+dx,P[0][1]+dy);[c.line_to(x+dx,y+dy) for x,y in P[1:]];c.set_line_width(f(w));c.stroke()
    web(lambda w:w*2.6,(1,1,1),.26)                                         # 금 둘레가 뿌옇게 일어남
    web(lambda w:w*.95+.6,(1,1,1),1,2.2,1.8,True)                          # 깨진 단면에 비친 빛
    web(lambda w:w*.58,(.05,.05,.07))
    web(lambda w:max(.7,w*.22),(1,1,1),.55,-.6,-.6,True)
    for q,z in CRUSH:
        [c.line_to(*p) for p in q];c.close_path();c.set_source_rgba(*((1,1,1,.90) if z<.55 else (.86,.88,.92,.80) if z<.78 else (1,1,1,.25) if z<.92 else (.08,.08,.10,.85)));c.fill_preserve();c.set_source_rgba(.12,.12,.16,.62);c.set_line_width(1.);c.stroke()
    for q,z,T_ in CHIP:
        if t>=T_+.02:[c.line_to(*p) for p in q];c.close_path();c.set_source_rgba(*((1,1,1,.95) if z<.6 else (.06,.06,.08,.95)));c.fill()
    if glow>.01:web(lambda w:w+24*glow,(1,.86,.42),.20*glow);web(lambda w:w+9*glow,(1,.94,.66),.60*glow);web(lambda w:w+1,(1,1,.95),glow)
_g=np.random.default_rng(77);FLY=[(CRK[k],_g.uniform(0,6.28),_g.uniform(500,2300)*(1 if k==0 else .7),_g.uniform(7,30),_g.uniform(-900,900),[(v+_g.uniform(-.4,.4),_g.uniform(.45,1.15)) for v in(0,1.6,3.1,4.7)][:int(_g.integers(3,5))],_g.uniform(40,420) if k else 20) for k,n in((0,46),(1,16),(2,22)) for _ in range(n)]
def splinters(c,t):
    """부딪힐 때마다 튀어나와 떨어지는 유리 파편"""
    for t0,a,v,sz,sp_,sh,r0 in FLY:
        e=t-t0
        if 0<e<.9:
            q=r0+v*(1-math.exp(-e*4))/4;x=CC[0]+q*math.cos(a);y=CC[1]+q*math.sin(a)-120*e+1500*e*e;s=sz*(1+.9*e);b=math.radians(sp_*e);f=.35+.65*abs(math.cos(b*1.7+a))      # 빙글빙글 돌며 얇아졌다 넓어짐
            [c.line_to(x+s*rr*math.cos(an+b)*f,y+s*rr*math.sin(an+b)) for an,rr in sh];c.close_path();c.set_source_rgba(.93,.96,1,.88);c.fill_preserve();c.set_source_rgba(.10,.11,.14,1);c.set_line_width(2.2);c.stroke()
# ── 빛
_g=np.random.default_rng(21);RAY=[(a+_g.uniform(-.06,.06),_g.uniform(.035,.10),_g.uniform(.65,1),j%3) for j,a in enumerate(np.linspace(0,2*math.pi,26,endpoint=False))]
RC=((1,.88,.45),(1,.74,.80),(1,.97,.80))
def rays(c,t,k,al,spin=.35):
    for a,w,l,j in RAY:
        a+=spin*(t-TX);R=1500*k*l;g=C.RadialGradient(*CC,20,*CC,max(R,30));g.add_color_stop_rgba(0,*RC[j],al);g.add_color_stop_rgba(.55,*RC[j],al*.75);g.add_color_stop_rgba(1,*RC[j],0)
        c.move_to(*CC);c.line_to(CC[0]+R*math.cos(a-w),CC[1]+R*math.sin(a-w));c.line_to(CC[0]+R*math.cos(a+w),CC[1]+R*math.sin(a+w));c.close_path();c.set_source(g);c.fill()
def glowball(c,R,al=1):
    g=C.RadialGradient(*CC,0,*CC,max(R,1));g.add_color_stop_rgba(0,1,1,1,al);g.add_color_stop_rgba(.55,1,.99,.90,al);g.add_color_stop_rgba(.8,1,.93,.66,al*.75);g.add_color_stop_rgba(1,1,.80,.72,0);c.set_source(g);c.arc(*CC,R,0,7);c.fill()
def star(c,x,y,r,col,deg=0):
    c.save();c.translate(x,y);c.rotate(math.radians(deg))
    for i in range(8):a=i*math.pi/4;q=r if i%2==0 else r*.30;c.line_to(q*math.cos(a),q*math.sin(a))
    c.close_path();c.restore();c.set_source_rgb(*[z/255 for z in col]);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(min(4.5,r*.13));c.stroke()
_g=np.random.default_rng(8);BIT=[(_g.uniform(0,6.283),_g.uniform(420,2500),_g.uniform(13,46),_g.uniform(-180,180),_g.uniform(0,6),int(_g.integers(0,6)),_g.uniform(.75,1.35) if n%6==0 else _g.uniform(-.5,.25),(0,.10,.24)[n%3]) for n in range(250)]
TWK=[(_g.uniform(20,1060),_g.uniform(150,1500),_g.uniform(10,30),_g.uniform(0,6.28),_g.uniform(4,8)) for _ in range(70)]      # 반짝이는 별빛(테두리 없음)
BC_=(RED,DEEP,(255,176,190),(255,214,92),(255,214,92),(255,232,150))
def bits(c,t):
    """폭발에서 튀어나와 팔랑팔랑 내려오는 하트와 별"""
    if t<TX+.04:return
    for x,y,r,ph,sp_ in TWK:                                                # 별빛
        k=cl((t-TX-.15)/.2)*max(0,math.sin((t-TX)*sp_+ph))**2*(1-.45*cl((t-TE)/1.6))
        if k>.08 and not(t>TE-.25 and 235<y<470 and 210<x<870):
            q=r*k*1.5;c.save();c.translate(x,y);[c.line_to((q if i%2==0 else q*.2)*math.cos(i*math.pi/4),(q if i%2==0 else q*.2)*math.sin(i*math.pi/4)) for i in range(8)];c.close_path();c.restore();c.set_source_rgb(1,.80,.30);c.fill()
    for a,v,r,dg,ph,kd,vz,dl in sorted(BIT,key=lambda q:q[6]):               # 넷 중 하나는 보는 사람 쪽으로 튀어나와 커지며 화면을 벗어난다
        e=t-TX-.04-dl
        if e<=0:continue
        dz=1/max(.12,1-vz*e*.9) if vz>.5 else 1+vz*cl(e)
        if vz>.5 and 1-vz*e*.9<.16:continue
        q=v*(1-math.exp(-e*2.6))/2.6;x=CC[0]+q*math.cos(a)*1.0+26*math.sin(e*3+ph)*cl(e);y=CC[1]+q*math.sin(a)*1.25+105*max(0,e-.3)**1.6;k=min(1,e/.24)*dz
        if vz>.5:x=CC[0]+(x-CC[0])*(1+(dz-1)*.45);y=CC[1]+(y-CC[1])*(1+(dz-1)*.45)
        elif t>TE-.25 and 235<y<470 and 210<x<870:k*=1-cl((t-TE+.25)/.2)      # 글자를 가리지 않는다
        if -300<x<W+300 and -300<y<(1545 if vz<=.5 else 2300):
            if y>1440 and vz<=.5:k*=cl((1545-y)/105)
            if k>.3:(star(c,x,y,r*1.05*k,BC_[kd],dg*e*.5) if kd>=3 else heart_c(c,x,y,r*k,r*k,24*math.sin(e*3.2+ph)+dg*.12,BC_[kd],min(4.5,r*k*.16)*max(1,dz*.8),0))
# ── 글자
def _txt(*L):
    q=Image.new('RGBA',(W,H));d=ImageDraw.Draw(q)
    for y,s,z,col in L:d.text((540,y),s,font=F(z,'Bold'),fill=col+(255,),anchor='mm',stroke_width=round(z*.09),stroke_fill=(255,255,255,255))
    return _sf(q)
B_=(20,20,20);M1=_txt((330,'거기 딱 있어 봐',92,B_));M2=_txt((330,'마음 모으는 중',92,B_));M4=_txt((315,'받았지?',104,B_),(414,'(반사 금지)',48,(120,120,120)))
def show(c,im,k,y=330):
    if k>.05:c.save();c.translate(540,y);c.scale(k,k);c.translate(-540,-y);c.set_source_surface(im,0,0);c.paint();c.restore()
def thrown(t):
    """날아가는 하트 → 화면에 박힌 하트. 돌려주는 값 (x, y, 가로, 세로, 기울기)"""
    x0,y0,r0,_,d0=held(TR)
    if t<THIT:
        u=(t-TR)/(THIT-TR);z=1/(1-(1-r0/1120)*u);m=u;r=r0*z;return x0+(540-x0)*m,y0+(CC[1]-y0)*m,r,r*(1+.06*u),d0*(1-u)
    e=t-THIT;j=math.exp(-e*10)*math.cos(e*30);q=1+.05*cl((t-CRK[2])/.3)+.006*math.sin(t*90)*cl((t-CRK[1])/.4);return 540,CC[1],740*(1+.24*j)*q,740*(1-.18*j)*q,0
def draw(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint();c.set_source_surface(ST,0,0);c.paint()
    e=t-THIT
    if 0<=e<.5:q=48*math.exp(-e*8);c.translate(q*math.sin(e*88),q*math.cos(e*71))              # 쾅! 화면이 흔들린다
    for k0 in CRK[1:]:
        e=t-k0
        if 0<=e<.25:q=22*math.exp(-e*12);c.translate(q*math.sin(e*90),q*math.cos(e*80))
    show(c,M1,key(t,(TL-.2,1),(TL-.08,0)));show(c,M2,key(t,(TU+.05,0),(TU+.16,1.08),(TU+.24,1),(TW-.05,1),(TW+.08,0)))
    p,sp,_=pose(t);b=t<TR;behind=t>=(TW+TC)/2
    if t<TX+.25:
        if b and t>HP+.02 and behind:heart_c(c,*held(t),fill=hcol(t),shine=grow(t)>62)               # 두 손으로 받칠 때는 머리 뒤에 얹고 손이 하트 앞으로 나온다
        pose_draw(c,p,0,0,zoom(t),sp)
    if b:
        ki(c,t)
        if t>HP+.02 and not behind:heart_c(c,*held(t),fill=hcol(t),shine=grow(t)>62)
    elif t<TX+.25:
        gl=key(t,(CRK[2]+.20,0),(CRK[2]+.42,.45),(TX,1.15));x,y,rx,ry,d=thrown(t);q=cl((t-CRK[2]-.2)/(TX-CRK[2]-.2))**2*.55;heart_c(c,x,y,rx,ry,d,tuple(z+(255-z)*q*f for z,f in zip(RED,(1,1,.75))),lw=9+cl(rx/700)*3)
        c.save();c.identity_matrix();refract(s,t);cracks(c,t,gl)              # 금은 화면(유리)에 난 것이라 흔들림을 따라가지 않는다
        if t<TX:splinters(c,t)
        c.restore()
        if gl>.02:rays(c,t,.35+.75*cl((t-CRK[2]-.2)/(TX-CRK[2]-.2)),.55*min(1,gl))
        if t>CRK[2]+.2:glowball(c,30+320*cl((t-CRK[2]-.2)/(TX-CRK[2]-.2))**1.6,.95)
    if t>=TX:
        e=t-TX;fade=1-sm(cl((t-TO)/.5))                                      # 폭발: 빛이 화면을 덮고, 살이 돌다가 걷힌다
        if fade>0:
            c.push_group();R=300+2300*(1-math.exp(-e*7));glowball(c,R,1)
            if e>.10:c.set_source_rgba(1,.985,.90,cl((e-.10)/.12));c.paint()
            rays(c,t,1.25,.95*cl(e/.12),.9);glowball(c,520+120*math.sin(e*9),.95);c.pop_group_to_source();c.paint_with_alpha(fade)
        bits(c,t)
        if t>TO:                                                            # 뱁뱁이는 조각에 가리지 않게 맨 앞에
            c.push_group();pose_draw(c,p,0,0,zoom(t),sp);c.pop_group_to_source();c.paint_with_alpha(1-fade)
        show(c,M4,key(t,(TE,0),(TE+.12,1.08),(TE+.2,1)))
    return s
NB=20
def frame(t):
    """영상 한 장. 날아오는 동안만 한 장 사이의 움직임을 20번 나눠 겹쳐 움직임이 이어져 보이게 한다(모션 블러). 돌려주는 값은 BGR0 바이트"""
    w=.55/60*cl((TL-t)/.12)
    if w<=0:s=draw(t);return bytes(s.get_data())
    A=np.zeros((H,W,4),np.uint16)
    for j in range(NB):s=draw(max(0,t+w*((j+.5)/NB-.5)));A+=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)
    return ((A+NB//2)//NB).astype(np.uint8).tobytes()
def img(t):s=draw(t);return Image.fromarray(np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)[...,2::-1])
SR=44100
def sound(fn):
    """전부 새로 만든 소리: 날갯짓 → 콩 → 기 모으는 웅↗(점점 높아짐) → 휘익 → 쾅 쩌적 → 빛이 차오름 → 퍼엉 + 종소리 → 삐욕"""
    n=int(SEC*SR);o=np.zeros(n);g=np.random.default_rng(5);T_=lambda d:np.arange(int(d*SR))/SR
    def add(t,s,v=1):
        i=int(t*SR);e=min(n,i+len(s));o[i:e]+=s[:e-i]*v
    def lp(x,f):q=1-math.exp(-2*math.pi*f/SR);return lfilter([q],[1,-(1-q)],x)
    def tone(d,f0,f1,v=1,curve=1.):u=T_(d);q=u/d;return np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*q**curve)/SR)*v
    for i in range(1,int(TL*240)):
        if int(_ph[i])!=int(_ph[i-1]):
            t=i/240;k=.15+.85*(SZ(t)/SC);u=T_(.075);add(t,lp(g.normal(size=len(u)),1500)*np.sin(np.pi*u/.075)**1.5,.55*k)
    u=T_(.2);add(TL,np.sin(2*np.pi*(230*u-420*u*u))*np.exp(-u*20),.55)
    u=T_(.12);add(TU+.05,np.sin(2*np.pi*(520*u+1500*u*u))*np.sin(np.pi*u/.12)**.7,.16)
    for j,s in enumerate(STEP):                                              # 빨려 들어오는 소리 + 커지는 뿅
        d=.34;u=T_(d);add(s-d,lp(g.normal(size=len(u)),900+350*j)*(u/d)**2.2,.30);f=300*2**(j*3/12)
        d=.26;u=T_(d);x=tone(d,f,f*1.7,1,.6);add(s,(x+.3*np.sin(2*np.pi*2*f*u))*np.exp(-u*9)*np.minimum(1,u/.03),.14)
        for h in range(3):u=T_(.3);add(s+.05+.05*h,np.sin(2*np.pi*f*4*2**(h*4/12)*u)*np.exp(-u*16)*np.minimum(1,u/.003),.07)
    d=TW-STEP[0];u=T_(d);trem=.6+.4*np.sin(2*np.pi*(7+5*u/d)*u);add(STEP[0],np.sin(2*np.pi*np.cumsum(95+85*u/d)/SR)*trem*(u/d)**.8*np.minimum(1,(d-u)/.08),.16)   # 웅웅
    u=T_(.12);add(TW,tone(.12,420,700)*np.sin(np.pi*u/.12)**.7,.16);u=T_(.16);add(TC,np.sin(2*np.pi*(180*u-300*u*u))*np.exp(-u*22),.2)      # 두 손
    d=TR-.1-TB;u=T_(d);add(TB,tone(d,140,330,1,2.)*(u/d)**1.2*(.6+.4*np.sin(2*np.pi*22*u)),.18)      # 끄으응
    d=THIT-TR+.1;u=T_(d);add(TR-.1,lp(g.normal(size=len(u)),3800)*np.sin(np.pi*u/d)**.8*(.5+u/d),1.0)      # 휘익!
    u=T_(.5);add(THIT,np.sin(2*np.pi*(120*u-95*u*u))*np.exp(-u*9),1.15);u=T_(.18);add(THIT,lp(g.normal(size=len(u)),4200)*np.exp(-u*26),1.1)      # 쾅
    for q_,(k0,cn) in enumerate(zip(CRK,(34,22,32))):                         # 쩍, 쩌적: 짧은 균열음 + 유리 짤랑
        u=T_(.05);[add(k0+d_,g.normal(size=len(u))*np.exp(-u*90),v_) for d_,v_ in((0,.75),(.018,.5),(.037,.6),(.071,.35),(.10,.25))]
        for _ in range(cn):f=g.uniform(2600,6800);u=T_(.22);add(k0+g.uniform(.02,.34),np.sin(2*np.pi*f*u)*np.exp(-u*g.uniform(20,40)),g.uniform(.03,.08))
    d=TX-CRK[2]-.15;u=T_(d);q=u/d;add(CRK[2]+.15,sum(np.sin(2*np.pi*np.cumsum(f0*2**(1.6*q))/SR) for f0 in(220,277,330))*q**2.2,.13)      # 빛이 차오름
    u=T_(1.1);add(TX,np.sin(2*np.pi*(95*u-32*u*u))*np.exp(-u*4.2),.75);add(TX,lp(g.normal(size=len(u)),2400)*np.exp(-u*4.5)*np.minimum(1,u/.01),.55)      # 퍼엉
    for j_,f in enumerate((523.3,659.3,784,1046.5,1318.5,1568,2093)):u=T_(1.6);add(TX+.04+.045*j_,(np.sin(2*np.pi*f*u)+.25*np.sin(2*np.pi*2.76*f*u)*np.exp(-u*12))*np.exp(-u*2.6)*np.minimum(1,u/.004),.10)      # 찬란한 종소리
    for d_,L_,f0,f1,v_ in((.10,.085,2100,2750,.11),(.21,.17,2500,3150,.13)):
        u=T_(L_);q=u/L_;f=f0+(f1-f0)*np.sin(np.pi*q*.8)+70*np.sin(2*np.pi*26*u);p_=2*np.pi*np.cumsum(f)/SR;add(TE+d_,(np.sin(p_)+.2*np.sin(2*p_))*np.sin(np.pi*q)**.7,v_)
    u_=np.arange(n)/SR;g_v=np.interp(u_,(0,.5,1.4,2.1,2.5),(0,.2,.7,.8,0));o+=lp(lp(g.normal(size=n),800),1000)*g_v*.25      # 미끄러지는 바람
    o=np.tanh(o*1.1)
    o/=max(1,np.abs(o).max()/.52)
    with wave.open(fn,'wb') as w_:w_.setnchannels(1);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__' and 'video' in sys.argv:
    sound('_t.wav');p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-i','_t.wav','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','throw.mp4'],stdin=subprocess.PIPE)
    for i in range(round(SEC*60)):p.stdin.write(frame(i/60))
    p.stdin.close();assert p.wait()==0
if __name__=='__main__' and 'video' not in sys.argv:
    T=[3.62,3.8,4.1,4.4,4.7,5.0,5.3,5.6,5.9,6.2, 6.5,6.8,7.1,7.4,7.5,7.6,7.7,7.8,7.95,8.1, 8.3,8.45,8.5,8.55,8.6,8.66,8.72,8.78,8.9,9.3]
    S=Image.new('RGB',(10*195,-(-len(T)//10)*347),'gray')
    for i,t in enumerate(T):S.paste(img(t).resize((193,343)),(i%10*195,i//10*347))
    S.save('th.png')
