"""뱁뱁이 하트 비행. python3 clean_heart.py [video] → heart.mp4. 같은 폴더에 clean_fly, clean_moves, clean_turn, clean_motion, clean_kit 필요
하트 가운데(움푹한 곳)에서 시작해 오른쪽 → 아래 끝 → 왼쪽 → 다시 가운데로 돌아와 앉는다.
물리: 내려갈 때는 날개를 펴고 미끄러지며 빨라지고, 올라갈 때는 파닥이며 느려진다."""
from clean_fly import *
from clean_fly import _sf
import wave
from scipy.signal import lfilter
from scipy.ndimage import gaussian_filter1d
SC=.44;GY=1560;HS=21.5;HX,HY=540,900;BC=(757-470)*SC                        # BC=발에서 몸 가운데까지
FS=240;T0,TH=1.05,2.75                                                    # 이륙, 하트 그리기 시작
RED=(244,121,126);LW=8.5                                                  # 하트 색, 선 굵기(뱁뱁이 선과 비슷하게)
def _shape():
    """통통하고 끝이 둥근 하트. 가운데는 얕게 파여 뱁뱁이가 앉기 좋다"""
    bz=lambda p,q:np.array([[(1-k)**3*p[i]+3*(1-k)**2*k*q[0][i]+3*(1-k)*k*k*q[1][i]+k**3*q[2][i] for i in(0,1)] for k in np.linspace(0,1,400,endpoint=False)])
    R=np.vstack([bz((0,-.50),((.10,-.74),(.30,-.88),(.54,-.88))),bz((.54,-.88),((.82,-.88),(1.02,-.66),(1.02,-.36))),bz((1.02,-.36),((1.02,.16),(.42,.56),(0,.86)))])
    P=np.vstack([R,[[0,.86]],(R*[-1,1])[:0:-1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([P,P[:1]]),axis=0).T))];n=4000
    Q=np.array([np.interp(np.linspace(0,s[-1],n,endpoint=False),s,np.r_[P[:,k],P[0,k]]) for k in(0,1)])
    soft=np.array([gaussian_filter1d(q,95,mode='wrap') for q in Q]);edge_=np.array([gaussian_filter1d(q,5,mode='wrap') for q in Q]);k=np.exp(-((np.arange(n)-n/2)/330)**4)
    Q=(edge_*(1-k)+soft*k).T;return np.vstack([Q,Q[:1]])
_H=_shape()*HS*16
def hp(u):
    """하트 위의 점. u=0 가운데 움푹한 곳, 오른쪽으로 돌아 u=1에 제자리"""
    k=u*(len(_H)-1);return HX+float(np.interp(k,np.arange(len(_H)),_H[:,0])),HY+float(np.interp(k,np.arange(len(_H)),_H[:,1]))
_U=np.linspace(0,1,6001);_P=np.array([hp(u) for u in _U]);_S=np.r_[0,np.cumsum(np.hypot(*np.diff(_P,axis=0).T))];LEN=_S[-1]
_dy=gaussian_filter1d(np.gradient(_P[:,1],_S+np.arange(6001)*1e-9),90)
at=lambda s:np.array([np.interp(s,_S,_P[:,0]),np.interp(s,_S,_P[:,1])])
# 하트를 따라가는 속도: 내려가면 빨라지고 올라가면 느려진다. 아래 끝에서는 방향을 바꾸느라 잠깐 느려진다
s_=0.;v=330.;SS=[]
while s_<LEN-1 and len(SS)<20*FS:
    d=float(np.interp(s_,_S,_dy));tip=abs(s_-LEN/2);goal=(455+(330*d if d>0 else 130*d))*(1-.45*math.exp(-(tip/90)**2))
    left=LEN-s_;goal=min(goal,90+left*2.6)
    v+=(goal-v)*(1-math.exp(-1/FS*7));s_+=v/FS;SS.append(min(s_,LEN))
TE=TH+len(SS)/FS;SEC=round(TE+5.4,1);MT=TE+1.1;FH=MT+1.85   # FH=손하트하는 시각, MT=마지막 문구가 뜨고 날개를 펴는 시각
SS=np.array(SS)
def sat(t):return float(np.interp(t,TH+np.arange(len(SS))/FS,SS,left=0,right=LEN))
# 몸이 지나가는 길: 이륙 곡선 + 하트(모서리는 몸이 둥글게 돈다)
N=int(SEC*FS)+2;X=np.zeros(N);Y=np.zeros(N)
c0=hp(0);TK=CubicSpline([T0,1.6,2.2,TH],[[540,GY-BC],[438,GY-BC-250],[430,1010],[c0[0],c0[1]]],bc_type=((1,(-90,-560)),(1,(230,-190))))
for i in range(N):
    t=i/FS;X[i],Y[i]=(540,GY-BC) if t<T0 else TK(t) if t<TH else at(sat(t))
a,b=int(T0*FS),int(TE*FS);xx=gaussian_filter1d(X,.055*FS,mode='nearest');yy=gaussian_filter1d(Y,.055*FS,mode='nearest')
w=np.array([cl((i-a)/40)*cl((b-i)/40) for i in range(N)]);X=X*(1-w)+xx*w;Y=Y*(1-w)+yy*w
SIT=24.                                                                    # 앉을 때 발이 하트 선보다 살짝 아래
Y=Y+BC                                                                    # 이제 Y는 발 위치
land=c0[1]+SIT;k0=np.array([sm(cl((i/FS-(TE-.55))/.55)) for i in range(N)]);Y=Y+(land-(c0[1]+BC))*k0
VX=np.gradient(gaussian_filter1d(X,10))*FS;VY=np.gradient(gaussian_filter1d(Y,10))*FS;AX=np.gradient(gaussian_filter1d(VX,20))*FS
G=gaussian_filter1d(np.array([1. if (a+60<i<b-110 and VY[i]>150) else 0. for i in range(N)]),16)
FQ=np.clip(6.4-VY*.0066,4.6,9.6)+np.array([2.6*cl((i/FS-(TE-.6))/.3) for i in range(N)])
PH=np.cumsum(np.where((np.arange(N)>a-4)&(np.arange(N)<b+50),FQ/FS*(1-.8*G),0))
I=lambda A,t:float(np.interp(t*FS,np.arange(N),A))
YAW=((0,18),(T0,-30),(1.6,-34),(2.2,34),(TH,58),(TH+.9,60))
def yaw_at(t):
    if t<TH+.6:return key(t,*YAW)
    f=sat(t)/LEN;return key(f,(.17,60),(.31,-52),(.70,-60),(.86,56),(.95,50),(1.0,8))
POPS=((TE+1.65,250,560,-34,2.3,-14),(TE+1.95,850,540,34,1.8,14),(TE+2.5,182,640,-30,1.6,-20),(TE+2.85,905,625,30,2.2,17))   # 작은 하트가 뽁뽁 떠오른다(시각, x, y, 옆으로 흐름, 크기, 기울기)
def heart_s(t):
    """앉을 때 푹신하게 눌리는 정도 (가로, 세로). 박동은 넣지 않는다(사용자: 심장처럼 뛰는 건 무서워)"""
    d=t-TE;y=1-.12*math.exp(-d*7)*math.sin(d*23) if d>0 else 1
    return 1+(1-y)*.35 if y<1 else 1+(y-1)*.9,y
TIPY=hp(.5)[1]
def sit_y(t):return TIPY+(land-TIPY)*heart_s(t)[1]
def tilt_(t):
    """손하트하면서 고개를 갸웃, 몸은 동그랗게"""
    k=key(t,(FH-.1,0),(FH+.12,1.25),(FH+.28,1));return dict(rot=-6*k,sq=1-.045*k)
def fly(t):
    yw=yaw_at(t);S_=math.sin(math.radians(yw))
    if t<T0:
        q=key(t,(0,1),(.72,1),(.9,.72),(T0-.03,.72),(T0,1.05));return mixp(breathe(t),dict(x=540,y=GY,yaw=yw,sq=q),gaze(t,(0,0,0),(.28,8,-44)),blinks(t,.26))
    if t>=TE:
        d=t-TE;p=mixp(breathe(t),dict(x=540,y=sit_y(t),yaw=8,sq=jelly(d,.26,24,9)),ruffle(t,TE+.36,.36),gaze(t,(0,0,0),(TE+.6,6,34),(MT-.08,0,0)),blinks(t,TE+.8,MT+.75))
        return mixp(p,dict(up=0,sq=1+.05*key(t,(MT,0),(MT+.14,1),(MT+1.35,1),(MT+1.6,0))),tilt_(t),blinks(t,FH+.95,FH+1.12))
    vx,vy,ph,g=I(VX,t),I(VY,t),2*math.pi*I(PH,t),I(G,t);e=1-g;p_=math.degrees(math.atan2(vy,abs(vx)+300))
    rot=.46*p_*S_+cl(I(AX,t)*.010,-12,12)*(1-abs(S_)*.5)+2.6*math.sin(ph-1.6)*e*S_
    return dict(x=I(X,t),y=I(Y,t)-6*math.sin(ph-.9)*e*cl((t-T0)/.3)*cl((TE-t)/.4),up=1.5,yaw=yw,rot=rot*cl((TE-t)/.25),sq=1+.03*math.sin(ph-.6)*e,pitch=cl(vy*.03,-18,18),tw=cl(abs(yw)/28) if T0+.6<t<TE-.6 else 1,**blinks(t,2.0,TH+1.5,TH+3.3,TE-.9))
SPR=spring_of(fly,SEC,SC)
def bird_h(t):
    p=fly(t);sp=dict(SPR(t));yw=p['yaw']
    if T0<=t<TE:
        p['up']=0;f=1-abs(math.sin(math.radians(yw)));ab=abs(yw);r_=lambda k:float(lerp(ab,*(LEGA if k=='a' else LEGB)))
        T_={'a':(r_('a')-50*(1-f),-34,66-34*f,ab),'b':(r_('b')-40*(1-f),-39,66-34*f,ab)};O={'a':(r_('a')-16,16,46,ab),'b':(r_('b')-16,16,46,ab)};L_={'a':(r_('a')+12,12,-26,ab),'b':(r_('b')+16,10,-26,ab)}
        sp['feet']=mixf(mixf(O,T_,key(t,(T0+.05,0),(T0+.35,1))),L_,key(t,(TE-.5,0),(TE-.15,1)))
    if T0-.17<=t<TE+.22:
        a_,s,l=cyc(I(PH,t));g=I(G,t);a_=a_*(1-g)+(.34+.08*math.sin(t*5))*g;s=s*(1-g)+g;l=l*(1-g)+.1*g
        if t<T0+.02:k=key(t,(T0-.17,0),(T0-.02,1));a_,s,l=-.7+1.7*k,.15+.85*k,-.25*k
        if t>TE:k=key(t,(TE,0),(TE+.22,1));a_=a_*(1-k)-.75*k;s=s*(1-k)+.05*k;l*=1-k
        b_=cl(I(AX,t)*.00028,-.16,.16)*(1-abs(math.sin(math.radians(yw))));p['wings']=wings_for(yw,(a_+b_,s,l),(a_-b_,s,l))
    if MT-.02<t<MT+1.62:                                                    # 이만~큼! 날개를 활짝 폈다가 접는다
        k=key(t,(MT-.02,0),(MT+.16,1.12),(MT+.28,1),(MT+1.35,1),(MT+1.62,0));p['wings']=wings_for(yw,(-.75+1.2*k+.05*math.sin(t*9)*k,min(1,.05+.95*k),.06*math.sin(t*9-1)))
    if t>FH-.04:                                                            # 손하트: 날개 끝 깃털 두 갈래를 세운다
        k=key(t,(FH-.04,0),(FH+.14,1.1),(FH+.26,1));p['arms']=dict(f=(232+22*k,520-172*k+3*math.sin(t*5)*k))
    return p,sp
def trail(c,s1):
    """지나간 자리: 뱁뱁이와 같은 검은 선 한 줄"""
    if s1<3:return
    n=max(2,int(s1/7));[c.line_to(*at(s1*i/n)) for i in range(n+1)]
    if s1>=LEN:c.close_path()
    c.set_source_rgb(0,0,0);c.set_line_width(LW);c.stroke()
def mini(c,x,y,s,deg,col=RED):
    if s<.45:return                                                         # 너무 작아지면 검은 점처럼 보인다
    c.save();c.translate(x,y);c.rotate(math.radians(deg));c.scale(s,s)
    for i in range(41):
        q=hp(i/40);c.line_to((q[0]-HX)/HS,(q[1]-HY)/HS)
    c.close_path();c.restore();paint(c,col,True,6)
# 위쪽 문구: 연인에게 보내는 말. 날아가는 동안 앞 문구, 하트에 앉아 날개를 펴며 뒤 문구
def _txt(*L):
    q=Image.new('RGBA',(W,H));d=ImageDraw.Draw(q)
    for y,s,z,col in L:d.text((540,y),s,font=F(z,'Bold'),fill=col+(255,),anchor='mm')
    return _sf(q)
M1=_txt((345,'말로 하긴 쑥스러워서',80,(20,20,20)));M2=_txt((315,'이만큼 좋아해',104,(20,20,20)),(414,'(그리다 날개 빠질 뻔)',46,(120,120,120)))
def draw_h(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint();c.set_source_surface(ST,0,0);c.paint()
    if t>TH:
        sx,sy=heart_s(t);c.save();c.translate(HX,TIPY);c.scale(sx,sy);c.translate(-HX,-TIPY)
        if t>TE:                                                          # 다 그리면 가운데서부터 차오른다
            r=key(t,(TE,0),(TE+.42,660));c.save();[c.line_to(*q) for q in _P[::20]];c.close_path();c.clip();c.arc(HX,HY-90,max(r,.1),0,7);c.set_source_rgb(*[z/255 for z in RED]);c.fill()
            k=key(t,(TE+.32,0),(TE+.5,1))                                 # 왼쪽 위 반짝: 짧은 곡선 하나와 점 하나
            if k>0:
                R=HS*16;c.set_source_rgb(1,1,1);c.set_line_width(24);c.new_path();c.arc(HX-.50*R,HY-.36*R,.335*R,math.radians(196),math.radians(196+44*k));c.stroke();c.arc(HX-.50*R+.335*R*math.cos(math.radians(172)),HY-.36*R+.335*R*math.sin(math.radians(172)),12*k,0,7);c.fill()
            c.restore()
        trail(c,LEN if t>=TE else max(0,sat(t-.05)));c.restore()
    for b_,x,y,dx,sz,dg in POPS:
        e=t-b_
        if .02<e<1.6:k=key(e,(0,0),(.12,1.25),(.2,1),(1.35,1),(1.65,0));mini(c,x+dx*sm(cl(e/1.2)),y-80*(1-math.exp(-e*1.7)),sz*max(k,.01),dg+7*math.sin(e*6))
    for im,k in((M1,key(t,(TE+.5,1),(TE+.62,0))),(M2,key(t-MT,(0,0),(.1,1.08),(.18,1)))):
        if k>.05:c.save();c.translate(540,345);c.scale(k,k);c.translate(-540,-345);c.set_source_surface(im,0,0);c.paint();c.restore()
    p,sp=bird_h(t);pose_draw(c,p,0,0,SC,sp)
    e=t-FH-.16
    if e>.02:                                                               # 깃털 끝에서 톡 튀어나온 작은 하트
        k=key(e,(0,0),(.11,1.35),(.2,.92),(.28,1));x,y=p['arms']['f'];r_=math.radians(p['rot']);u,v=(x+16)*SC,(y-757-82)*SC;mini(c,p['x']+u*math.cos(r_)-v*math.sin(r_),p['y']+u*math.sin(r_)+v*math.cos(r_)-5*abs(math.sin(e*4))*cl(e/.4),2.15*k,10+5*math.sin(e*5),(236,66,82))
    return s
def himg(t):s=draw_h(t);return Image.fromarray(np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)[...,2::-1])
SR=44100
def sound(fn):
    """날개 파닥(내려칠 때마다), 활강 바람, 쏙 앉는 소리, 작은 하트 뽁"""
    n=int(SEC*SR);o=np.zeros(n);g=np.random.default_rng(5);T_=lambda d:np.arange(int(d*SR))/SR
    def add(t,s,v=1):i=int(t*SR);e=min(n,i+len(s));o[i:e]+=s[:e-i]*v
    def lp(x,f):q=1-math.exp(-2*math.pi*f/SR);return lfilter([q],[1,-(1-q)],x)
    for i in range(a,b+30):
        if int(PH[i])!=int(PH[i-1]) and G[i]<.6:u=T_(.075);add(i/FS,lp(g.normal(size=len(u)),1500)*np.sin(np.pi*u/.075)**1.5,.42*(1-G[i]));add(i/FS,np.sin(2*np.pi*(190*u-700*u*u))*np.exp(-u*45),.12)
    env=np.interp(np.arange(n)/SR*FS,np.arange(N),G*np.clip(np.hypot(VX,VY)/650,0,1.2));o+=lp(lp(g.normal(size=n),700),900)*env*.34
    u=T_(.13);add(T0-.01,np.sin(2*np.pi*(280*u+1300*u*u))*np.sin(np.pi*u/.13),.2)
    u=T_(.2);add(TE,np.sin(2*np.pi*(230*u-420*u*u))*np.exp(-u*20),.5);u=T_(.14);add(TE+.08,np.sin(2*np.pi*(330*u+1900*u*u))*np.sin(np.pi*u/.14)**.8,.2)
    for i,(b_,*_) in enumerate(POPS):u=T_(.09);add(b_,np.sin(2*np.pi*((430+70*i)*u+3000*u*u))*np.exp(-u*34)*np.minimum(1,u/.004),.26)     # 뽁
    u=T_(.12);add(MT,np.sin(2*np.pi*(520*u+1500*u*u))*np.sin(np.pi*u/.12)**.7,.2)                          # 문구 뿅
    # 손하트: 뾱(튀어나옴) → 띠링(맑은 종 두 음) → 삐욕(뱁뱁이 애교)
    u=T_(.1);add(FH+.16,np.sin(2*np.pi*(420*u+4200*u*u))*np.exp(-u*30)*np.minimum(1,u/.003),.42)
    for d_,f,v_ in((.23,1318.5,.17),(.32,1975.5,.19),(.41,2637,.08)):
        u=T_(.9);add(FH+d_,(np.sin(2*np.pi*f*u)+.32*np.sin(2*np.pi*2.76*f*u)*np.exp(-u*14)+.12*np.sin(2*np.pi*2*f*u))*np.exp(-u*5.5)*np.minimum(1,u/.004),v_)
    for d_,L_,f0,f1,v_ in((.78,.085,2100,2750,.11),(.89,.17,2500,3150,.13)):
        u=T_(L_);q=u/L_;f=f0+(f1-f0)*np.sin(np.pi*q*.8)+70*np.sin(2*np.pi*26*u);ph=2*np.pi*np.cumsum(f)/SR;add(FH+d_,(np.sin(ph)+.2*np.sin(2*ph))*np.sin(np.pi*q)**.7,v_)
    o/=max(1,np.abs(o).max()/.8)
    with wave.open(fn,'wb') as w_:w_.setnchannels(1);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__':
    bad=sum(1 for i in range(a,b) if G[i]>.5 and VY[i]<=0);print('길이',SEC,'하트',round(TE-TH,2),'초  활강 중 상승',bad,'  속력 내려갈 때 최대',round(float(np.hypot(VX,VY)[a+400:b].max())),' 오를 때 평균',round(float(np.hypot(VX,VY)[a+400:b][VY[a+400:b]<-150].mean())))
    if 'video' in sys.argv:
        sound('_h.wav');p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-i','_h.wav','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','heart.mp4'],stdin=subprocess.PIPE)
        for i in range(round(SEC*60)):s=draw_h(i/60);p.stdin.write(bytes(s.get_data()))
        p.stdin.close();assert p.wait()==0
    else:
        K_=[.5,1.0,1.4,2.2]+[TH+(TE-TH)*k for k in(.05,.13,.22,.32,.42,.5,.56,.65,.75,.84,.9,.96)]+[TE+d for d in(.02,.12,.35,.7,1.0,1.7,2.4,2.8)]
        S=Image.new('RGB',(8*250,3*446),'gray')
        for i,t in enumerate(K_):S.paste(himg(t).resize((248,441)),(i%8*250,i//8*446))
        S.save('hh.png')
