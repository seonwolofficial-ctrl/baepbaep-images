"""릴스 「우주 산책」. python3 voyage.py [video] → voyage.mp4 / 없이 돌리면 검수 그림
지구 뒤에서 쏙 → 달에서 느린 폴짝과 재주넘기 → 목성 곁을 헤엄 → 토성 고리 미끄럼 → 우리 은하 앞에서 멍 → 은하들 사이 둥둥 → 이불로 폭. 끝의 이불이 처음의 지구로 바뀌며 이어진다.
같은 폴더: voyage.c, voyage_tex.py(먼저 한 번), sleep.c(이불), clean_fly·clean_moves·clean_turn·clean_motion·clean_kit"""
import sys,re
_a=sys.argv;sys.argv=['x']
import clean_turn as CT
# ── 몸 뼈대는 clean_turn 그대로, 선만 다듬는다: 둥근 윤곽, 덮이는 눈꺼풀, 끝이 가늘어지는 머리털, 어둠에서 보이는 다리·머리털 색
_s=open('clean_turn.py').read();_s=_s[_s.index('def bird16'):];_s=_s[:re.search(r'\n(?=\S)',_s).start()]
def _r(a,b,n=1):
    global _s
    assert _s.count(a)>=1,a;_s=_s.replace(a,b)
_r("c.save();c.translate(fs*ex+eye*max(.25,math.cos(rf)),ey+eyey+pitch);c.scale(er*(1 if lid>.3 else 1.2),max(min(20,er*1.9)*lid,5));c.arc(0,0,1,0,7);c.restore();col(c,(0,0,0));c.fill()","EYE_(c,fs*ex+eye*max(.25,math.cos(rf)),ey+eyey+pitch,lid,er)")
_r("else:c.move_to(X_-28*q,Y_+12);c.curve_to(X_-22*q,Y_-24,X_+22*q,Y_-24,X_+28*q,Y_+12)","else:SMILE_(c,X_,Y_,q);continue")
_r("col(c,(0,0,0));c.set_line_width(13*(1+.35*(z_-1)));c.stroke()","col(c,LEGC[0]);c.set_line_width(13*(1+.35*(z_-1)));c.stroke()")
_r("col(c,(0,0,0));c.set_line_width(13);c.stroke()\n    c.translate(0,693","col(c,LEGC[0]);c.set_line_width(13);c.stroke()\n    c.translate(0,693")
_h=_s.index('lerp(th,A5,HAIR5)');_l0=_s.rindex('\n',0,_h)+1;_rest=_s[_l0:];HAIRSRC=_rest
_s=_s[:_l0]+"    b,m1,t1,m2,t2=lerp(th,A5,HAIR5);k=hair\n    for m,t,w,j in((m1,t1,14.,1),(m2,t2,12.,.86)):TAPER_(c,b,(m[0]-k*.35*j,m[1]+abs(k)*.10),(t[0]-k*j,t[1]+abs(k)*.36),w)\n    c.restore();c.restore()\n"
from sleep_reel import *
import sleep_reel as SR
from clean_fly import wings_for,cyc
sys.argv=_a
LEGC=[(0,0,0)]
def EYE_(c,x,y,l,er):
    q=er/17.5;c.save();c.translate(x,y);c.scale(max(.3,min(1.05,q)),1);c.translate(-x,-y);eye(c,x,y,min(l,1.25),max(0,l-1));c.restore()
def SMILE_(c,x,y,q):
    u=np.linspace(-1,1,25);stroke_t(c,np.c_[x+27*q*u,y-15+27*np.abs(u)**2.1],14,.3,.4)
def TAPER_(c,b,m,t,w):
    u=np.linspace(0,1,30)[:,None];b,m,t=[np.array(v,float) for v in(b,m,t)];P=(1-u)**2*b+2*u*(1-u)*m+u*u*t;d=np.gradient(P,axis=0);d/=np.hypot(*d.T)[:,None];q=np.c_[-d[:,1],d[:,0]]*(w*.5*(1-.55*u**1.5));col(c,LEGC[0]);c.new_path();go(c,P+q);go(c,(P-q)[::-1]);c.close_path();c.fill();c.arc(*P[-1],w*.225,0,7);c.fill()
def _bp(c,h,dx=0):go(c,CONT*[h/240,1]);c.close_path()
_g=dict(vars(CT));_g.update(body_path=_bp,EYE_=EYE_,SMILE_=SMILE_,TAPER_=TAPER_,LEGC=LEGC,paint=lambda c,f=None,line=True,w=13.5:CT.paint(c,f,line,w*.88));exec(_s,_g);birdv=_g['bird16']
SEC=36.;V=T.CDLL('./voyage_c.so');F=T.c_float
TX={k:np.load(f'tex/{k}.npy') for k in('earth','cloud','moon','jup','sat','galaxy','small','web')}
_y,_x=np.mgrid[0:2200,0:2200];_q=np.exp(-(np.hypot(_x-1100,_y-1100)/250)**2)[...,None];TX['galaxy']=(TX['galaxy']*(1-_q*np.array([.0,.13,.36]))).astype(np.uint8)      # 가운데는 따뜻한 금빛
def mips(a,n=5):
    o=[a]
    for _ in range(n):a=cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA);o.append(np.ascontiguousarray(a))
    return o
MP={k:mips(TX[k]) for k in('earth','cloud','moon','jup','sat','galaxy')};MP['web']=mips(TX['web'],2)
pick=lambda k,need:MP[k][int(cl(math.floor(math.log2(max(1,MP[k][0].shape[1]/max(need,8)))),0,len(MP[k])-1))]
def pch(*P):
    q=PchipInterpolator(*zip(*P));a,b=P[0][0],P[-1][0];return lambda t:float(q(cl(t,a,b)))
def nrm(*v):v=np.array(v,np.float32);return v/np.linalg.norm(v)
def rotm(lat,lon,roll=0):
    a,b,c=[math.radians(v) for v in(lat,lon,roll)];ez=np.array([math.cos(a)*math.cos(b),math.cos(a)*math.sin(b),math.sin(a)]);ex=np.array([-math.sin(b),math.cos(b),0]);ey=np.cross(ez,ex);ex,ey=ex*math.cos(c)+ey*math.sin(c),-ex*math.sin(c)+ey*math.cos(c);return np.ascontiguousarray(np.stack([ex,ey,ez],1).astype(np.float32))
Z2=np.zeros((2,2),np.uint8)
def ball(im,kind,name,x,y,r,M,L,gain=1,amb=.02,clo=0,ring=None):
    if r<1.2:return
    t=pick(name,r*6.3*1.1);k=pick('cloud',r*6.3) if kind==0 else Z2
    V.sphere(P_(im),W,H,kind,F(x),F(y),F(r),P_(M),P_(L),P_(t),t.shape[1],t.shape[0],P_(k),k.shape[1],k.shape[0],F(clo),F(gain),F(amb),P_(ring) if ring is not None else None)
# ── 때 ──
WAKE,POP=.85,1.95                                                         # 눈 뜸, 지구 뒤에서 튀어 오름
M1,M2,MO=7.45,9.20,9.52                                                   # 달에 첫 착지, 둘째 착지, 떠남
R0,R1=15.55,18.35                                                         # 고리 미끄럼
GAL,DEEP,HOME,LAND=19.3,24.6,30.35,31.35                                  # 은하에서 빠져나옴, 은하들 사이, 집으로, 이불에 폭
# ── 천체의 자리(시각에 따라) ──
E_x,E_y,E_r=pch((0,540),(2.2,540),(3.6,470),(4.9,390),(6.3,330)),pch((0,1710),(2.2,1710),(3.6,1270),(4.9,1000),(6.3,1010)),pch((0,math.log(760)),(2.2,math.log(760)),(3.6,math.log(470)),(4.9,math.log(262)),(6.3,math.log(40)),(7.2,math.log(3)))
MR=pch((0,math.log(900)),(9.75,math.log(900)),(10.5,math.log(300)),(11.3,math.log(52)),(12.2,math.log(6)));Mx=pch((0,720),(9.75,720),(10.5,420),(11.3,250),(12.2,200));My=pch((0,1930+1050),(5.9,1930+1050),(7.25,1930),(9.75,1930),(10.5,1490),(11.3,1190),(12.2,1080))
Jx=pch((0,800),(10.6,800),(12.0,520),(14.0,400),(14.9,-150),(15.5,-1500)),;Jx=Jx[0];Jy=pch((0,520),(10.6,520),(12.0,740),(14.0,820),(14.9,900),(15.5,1000));JR=pch((0,math.log(2)),(10.6,math.log(5)),(12.0,math.log(350)),(14.0,math.log(450)),(14.9,math.log(620)),(15.5,math.log(860)))
Sx=pch((0,1000),(14.3,1000),(15.2,560),(18.4,540),(19.4,380),(20.2,330));Sy=pch((0,560),(14.3,600),(15.2,820),(18.4,830),(19.4,960),(20.2,1000));SR_=pch((0,math.log(2)),(14.2,math.log(6)),(15.2,math.log(176)),(18.4,math.log(200)),(19.4,math.log(34)),(20.2,math.log(3)))
TL,SB=-.30,.36
def moon_y(t,x):r=math.exp(MR(t));return My(t)-math.sqrt(max(1,r*r-(x-Mx(t))**2))+2
def ring_at(t,ph,rho=1.78):
    r=math.exp(SR_(t));u,v=rho*math.cos(ph),rho*math.sin(ph)*SB;return Sx(t)+r*(u*math.cos(TL)-v*math.sin(TL)),Sy(t)-r*(u*math.sin(TL)+v*math.cos(TL))
slide=lambda t:math.pi+.30+(math.pi-.42)*(lambda k:.30*k+.70*k*k*(1.55-.55*k))(cl((t-R0)/(R1-R0)))          # 천천히 출발해 미끄러지며 빨라진다
def rsc(t):return .215*(1-.24*math.sin(slide(t)))
BC_=277.                                                                  # 발에서 몸 가운데까지(그림 단위)
W_=[(0,540,877,.80),(1.55,540,877,.80),(1.86,540,908,.80),(2.2,540,640,.78),(2.55,545,545,.73),(3.4,650,560,.58),(4.3,640,470,.48),(5.2,480,430,.43),(6.2,470,560,.41),(M1,600,0,.40),
    (M2,700,0,.40),(MO,712,0,.40),(10.3,640,620,.36),(11.4,770,570,.36),(12.8,715,545,.35),(14.0,590,480,.33),(14.9,330,560,.27),(R0,0,0,0),(R1,0,0,0),(19.1,850,640,.23),(20.0,700,920,.33),(21.0,545,1110,.40),(23.4,540,1105,.40),(24.6,585,1010,.38),(26.0,620,870,.33),(27.6,500,770,.235),(29.2,540,730,.115),(HOME,540,720,.062),(30.85,540,560,.30),(31.12,540,600,.62),(LAND,540,893,.80),(36.1,540,877,.80)]
def _fix():
    O=[]
    for t,x,y,s in W_:
        if t in(M1,M2,MO):y=moon_y(t,x)-s*BC_+2
        if t in(R0,R1):s=rsc(t);x,y=ring_at(t,slide(t));y-=s*BC_-3
        O.append((t,x,y,math.log(s)))
    return np.array(O)
_W=_fix();_N=int(SEC*240)+4;_T=np.arange(_N)/240
def track():
    o=[]
    for k in(1,2,3):
        v=PchipInterpolator(_W[:,0],_W[:,k])(_T);g=gaussian_filter1d(v,.11*240,mode='nearest');w=np.ones(_N)
        for a in(1.7,M1,M2,MO,R0,R1,LAND):w*=1-np.exp(-((_T-a)/.16)**4)
        w[(_T>M1-.05)&(_T<MO+.05)]=0;w[(_T>R0-.02)&(_T<R1+.02)]=0;w[(_T<1.95)|(_T>30.9)]=0;o.append(v*(1-w)+g*w)
    X,Y,S_=o
    for i in np.where((_T>=M1)&(_T<=MO))[0]:                                  # 달의 약한 중력: 높고 느리게 뜬다
        t=_T[i];a,b=M1+.26,M2;k=cl((t-a)/(b-a));x=600+100*k if t<M2 else 700+12*(t-M2)/(MO-M2);X[i]=x;Y[i]=moon_y(t,x)-.40*BC_+2-(330*4*k*(1-k) if t<M2 else 0)
    for i in np.where((_T>=R0)&(_T<=R1))[0]:
        t=_T[i];s=rsc(t);x,y=ring_at(t,slide(t));X[i],Y[i],S_[i]=x,y-s*BC_+3,math.log(s)
    m=(_T>=LAND);d=_T[m]-LAND;Y[m]=877+np.where(d<4.6,16*np.exp(-d*5)*np.cos(d*17),0);return X,Y,np.exp(S_)
X_,Y_,S__=track()
YW=pch((0,0),(2.2,0),(2.7,30),(3.5,52),(4.3,10),(4.9,-46),(5.7,-40),(6.6,26),(M1,34),(M2,40),(MO,30),(10.4,-20),(11.3,-56),(13.6,-50),(14.5,-62),(15.2,20),(R0,62),(R1,66),(19.1,58),(19.9,110),(20.7,180),(23.2,180),(24.0,250),(24.8,322),(26.3,335),(29.4,352),(30.3,360),(36.1,360))
RT=pch((0,0),(2.3,0),(2.8,12),(3.5,14),(4.3,0),(5.0,-14),(5.8,-8),(6.8,6),(M1,0),(M1+.30,-6),(M2-.12,356),(M2,360),(MO,364),(10.2,378),(11.2,352),(12.4,346),(13.8,338),(14.8,346),(R0,372),(19.0,346),(19.9,362),(21,360),(24.5,360),(25.4,366),(29.3,720),(36.1,720))      # 달에서 한 바퀴, 은하들 사이에서 느리게 한 바퀴
_yaw=gaussian_filter1d(np.array([YW(t) for t in _T]),12);_rot=gaussian_filter1d(np.array([RT(t) for t in _T]),14)
for i in np.where((_T>=R0-.1)&(_T<=R1+.1))[0]:                              # 고리 위에서는 비탈을 따라 기운다
    t=min(max(_T[i],R0),R1-.01);a,b=ring_at(t,slide(t)),ring_at(t,slide(t)+.02);g=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));k=sm(cl((_T[i]-R0+.1)/.2))*sm(cl((R1+.1-_T[i])/.2));_rot[i]=_rot[i]*(1-k)+(360+g*.85-7+2.5*math.sin(t*9))*k
FR=pch((0,0),(POP-.02,0),(POP,6.5),(2.7,6),(3.5,2.2),(4.2,1.15),(6.4,1.15),(7.2,2.6),(M1,2.6),(MO,1.2),(MO+.02,3.6),(10.3,1.6),(11.2,1.05),(15.0,1.05),(R1,1.2),(R1+.05,4.2),(19.3,1.4),(20.3,1.0),(24,.9),(HOME,.9),(30.6,5.5),(LAND,6.5))
_ph=np.cumsum([FR(t)/240 for t in _T])
OP=pch((0,0),(POP-.12,0),(POP+.06,1),(M1-.05,1),(M1+.15,.5),(M1+.40,1),(M2,1),(M2+.12,.6),(MO,1),(20.1,1),(20.6,0),(23.5,0),(24.1,1),(LAND+.05,1),(LAND+.40,0))
GLD=pch((0,0),(M1+.2,0),(M1+.45,1),(M2,1),(M2+.05,0),(R0-.2,0),(R0,1),(R1,1),(R1+.05,0),(25.3,0),(25.9,1),(29.8,1),(30.4,0))      # 날개를 편 채 가만히 있는 정도
def lidv(t):
    v=key(t,(WAKE,0),(WAKE+.35,.42),(WAKE+.50,.36),(WAKE+.62,1),(33.70,1),(33.78,0))
    for a in(1.62,3.9,5.5,7.0,11.0,12.6,14.6,19.6,24.9,31.75,32.2):
        if abs(t-a)<.2:v=min(v,key(t,(a-.05,1),(a,.05),(a+.04,.05),(a+.12,1)))
    return v*(1+.16*key(t,(12.0,0),(12.3,1),(13.6,1),(13.9,0))+.20*key(t,(24.9,0),(25.2,1),(25.7,1),(26,0)))
def body(i):
    t=i/240;p=dict(x=X_[i],y=Y_[i],s=S__[i],yaw=_yaw[i],rot=_rot[i],lid=lidv(t),sq=1.,pit=0.,look=0.,eyes=None)
    fl=1 if 2.6<t<HOME and not(M1-.1<t<MO+.3) and not(R0-.1<t<R1+.2) else 0
    p['y']+=fl*7*math.sin(t*1.9)*min(1,p['s']/.4);p['rot']+=fl*2.2*math.sin(t*1.3+.6)
    if t<POP:
        b=breath(t);p['y']-=6*b;p['sq']=1+.01*b-.10*key(t,(1.55,0),(1.86,1),(POP+.02,0));p['look']=0;p['pit']=key(t,(1.0,0),(1.2,-8),(1.5,-8),(1.8,10))
    p['sq']+=.09*key(t,(POP-.04,0),(POP+.10,1),(POP+.45,0))
    for a,k in((M1,.20),(M2,.17)):p['sq']*=1-k*math.exp(-(t-a)*9)*math.cos((t-a)*17) if t>=a else 1
    p['sq']*=1-.17*key(t,(M1+.10,0),(M1+.20,1),(M1+.27,-.3),(M1+.6,0))-.20*key(t,(M2+.12,0),(MO-.06,1),(MO+.03,-.4),(MO+.4,0))
    if M1+.35<t<M2-.05 or R0+.35<t<R1+.5:p['eyes']='smile'
    if R0<t<R1:p['sq']*=.90+.02*math.sin(t*13)
    if 20.8<t<23.3:p['pit']=-10;p['rot']+=3.5*math.sin((t-20.8)*1.5)
    if 26.2<t<29.6:p['eyes']='smile'
    if t>=LAND:
        d=t-LAND;b=breath(t);p['sq']=1-.24*math.exp(-d*6)*math.cos(d*19)+.01*b;p['y']-=6*b*cl(d);p['rot']=720+key(t,(LAND+.5,0),(LAND+.62,3.2),(LAND+.76,-3.2),(LAND+.90,2.4),(LAND+1.05,0));p['eyes']='smile' if LAND+.55<t<33.75 else None      # 부비적부비적
        p['pit']=key(t,(33.6,0),(34.3,7),(35.0,7),(35.9,0))
    return p
def springs2():
    """꼬리·머리털: 무중력에서는 느리게 떠다니고, 움직이면 늦게 따라온다"""
    vx,vy=np.gradient(gaussian_filter1d(X_/S__,8))*240,np.gradient(gaussian_filter1d(Y_/S__,8))*240;vr=np.gradient(_rot)*240;vy_=np.gradient(gaussian_filter1d(_yaw,6))*240;s=[0]*4;O=[]
    for i in range(_N):
        a=math.radians(_rot[i]);sg=1 if ((_yaw[i]+180)%360-180)>=0 else -1;u=(vx[i]*math.cos(a)+vy[i]*math.sin(a))*sg;v=-vx[i]*math.sin(a)+vy[i]*math.cos(a);z=1 if 2.2<_T[i]<HOME else 0
        G=(cl(-v*.020+vr[i]*sg*.05,-26,26)+z*6*math.sin(_T[i]*1.5),cl(u*.035+vr[i]*sg*.09+vy_[i]*sg*.05-v*.012,-46,46)+z*9*math.sin(_T[i]*1.7+1)+1.5*math.sin(_T[i]*1.4))
        for k,(w,q) in enumerate(((12,.30),(15,.22))):s[2*k+1]+=(w*w*(G[k]-s[2*k])-2*q*w*s[2*k+1])/240;s[2*k]+=s[2*k+1]/240
        O.append((s[0],s[2]))
    return O
SPG=springs2()
def draw_bird(c,i):
    t=i/240;p=body(i);sw,hr=SPG[i];o=OP(t);yw=p['yaw'];ab=abs((yw+180)%360-180);LEGC[0]=tuple(int(q*key(t,(2.0,0),(2.5,1),(30.7,1),(31.1,0))) for q in PINK);w=None
    if o>.03:
        a,s,l=cyc(_ph[i]);g=GLD(t);a=a*(1-g)+(.45+.16*math.sin(t*2.2))*g;s=s*(1-g)+g;l=l*(1-g)+.08*g;a=a*o-.75*(1-o);s=s*o+.08*(1-o);l*=o;back=ab>95
        if not(back and o<.5):w=wings_for(yw,(a,s,l),(a+(.12*math.sin(t*2.9) if g>.3 else 0),s,l))
    elif t<POP or t>LAND:w=(lambda c:None,lambda c:None)
    f=1-abs(math.sin(math.radians(ab)));r_=lambda k:float(lerp(ab,*(LEGA if k=='a' else LEGB)));kk=math.sin(t*2.6)*7
    T_={'a':(r_('a')-40*(1-f)+kk,-26,58-34*f,ab),'b':(r_('b')-32*(1-f)-kk,-30,58-34*f,ab)}                    # 떠 있을 때 접은 다리
    G_={'a':(r_('a'),0,0,ab),'b':(r_('b'),0,0,ab)};D_={'a':(r_('a')+kk,10,20,ab),'b':(r_('b')-kk,14,20,ab)};Q_={'a':(r_('a')+46,-6,-38,ab),'b':(r_('b')+58,-2,-34,ab)}
    mx=lambda A,B,k:{q:tuple(u+(v-u)*k for u,v in zip(A[q],B[q])) for q in 'ab'}
    gr=key(t,(M1-.22,0),(M1-.05,1),(M1+.27,1),(M1+.45,0),(M2-.2,0),(M2-.05,1),(MO,1),(MO+.2,0));dg=key(t,(20.0,0),(20.6,1),(23.8,1),(24.4,0));sl=key(t,(R0-.2,0),(R0,1),(R1,1),(R1+.25,0));ft=mx(mx(mx(T_,D_,dg),G_,gr),Q_,sl)
    sit=.0;c.save();c.translate(p['x'],p['y']);c.rotate(math.radians(p['rot']));s=p['s']
    birdv(c,0,BC_*s,yw,scale=s,sq=p['sq'],lid=p['lid'],pitch=p['pit'],look=p['look'],sway=sw,hair=hr,feet=ft if t>POP-.2 and t<LAND else None,wings=w,eyes=p['eyes'],lift=False,tw=0 if (t<POP+.05 or t>LAND-.05) else cl(abs((yw+180)%360-180)/14) if 4.0<t<4.6 or 6.0<t<6.6 or 10<t<10.6 or 14.6<t<15.3 or t>29.4 else 1,sym=sym_of((yw+180)%360-180) if 2.4<t<30.9 else 0)
    c.restore()
# ── 별 바탕, 은하들, 먼지 ──
def stars(seed,n,r0,r1,b0,b1):
    R=np.random.default_rng(seed);im=np.zeros((2048,1536,3),np.float32)
    for _ in range(n):
        x,y=R.uniform(12,1524),R.uniform(12,2036);r=r0+(r1-r0)*R.random()**5;k=int(r*6)+2;X,Y=int(x),int(y);yy_,xx_=np.mgrid[-k:k+1,-k:k+1];q=np.hypot(xx_+X-x,yy_+Y-y);c=((205,226,255),(255,255,255),(150,196,255),(255,232,200))[R.choice(4,p=[.4,.3,.2,.1])];s=im[max(0,Y-k):Y+k+1,max(0,X-k):X+k+1];s+=((np.exp(-(q/(r*.8))**2)+.16*np.exp(-q/(r*1.8)))*(b0+(b1-b0)*R.random()**2.5))[k-min(k,Y):,k-min(k,X):][:s.shape[0],:s.shape[1],None]*np.array(c,np.float32)
    return np.clip(im,0,255).astype(np.uint8)
ST=[stars(1,1500,.8,1.1,.10,.42),stars(2,340,1.0,1.7,.25,.75),stars(3,60,1.4,2.7,.5,1.)]
def _neb():
    n=[noise(620,s,6) for s in(41,42,43)];b=np.exp(-((xx-540-190*np.sin(yy/520+.8)-60*n[0])/300)**2);d=b*np.exp(.38*n[1])*np.clip(.75+.35*n[2],0,2);d=d/(1+.42*d)
    return np.clip(d[...,None]*np.array([10,30,82.])+(np.maximum(d-.7,0)**1.5)[...,None]*np.array([16,26,62.])+(np.exp(-((xx-760)/260)**2-((yy-560)/380)**2)*np.exp(.3*n[2]))[...,None]*np.array([20,8,40.]),0,120).astype(np.uint8)
NEB=_neb()
SKY=pch((0,0),(2,0),(6,260),(9.6,420),(11,760),(15,1100),(19.3,1500),(24,1620),(30,1700),(36,1760))      # 카메라가 올라간 만큼 별이 내려간다
ZO=pch((0,1),(GAL-.4,1),(GAL+1.6,.80),(DEEP,.74),(28,.60),(36,.60))
_R=np.random.default_rng(23);GS=[]
for i in range(48):                                                        # 멀리 있는 은하 48가지: 기울기와 방향이 제각각
    a=TX['small'][i%5].astype(np.float32);q=_R.uniform(.22,1);th=_R.uniform(0,360);M=cv2.getRotationMatrix2D((256,256),_R.uniform(0,360),1);a=cv2.warpAffine(a,M,(512,512));M=np.float32([[1,0,0],[0,q,256*(1-q)]]);a=cv2.warpAffine(a,M,(512,512));M=cv2.getRotationMatrix2D((256,256),th,1);a=cv2.warpAffine(a,M,(512,512))
    if i%4==3:u=np.mgrid[-256:256,-256:256].astype(np.float32);r=np.hypot(u[1],u[0]/max(.5,q));a=(np.exp(-(r/16)**.62*1.1)*330)[...,None].clip(0,255)*np.array([1,.86,.66],np.float32)      # 타원 은하
    tint=np.array([(1,.96,.92),(.86,.95,1.1),(1.05,.90,.82),(.95,.9,1.1)][_R.integers(4)],np.float32);GS.append(mips(np.clip(a*tint,0,255).astype(np.uint8),5))
GP=[(_R.uniform(-1,1)*2600,_R.uniform(-1,1)*4200,_R.uniform(.35,1.),(17+175*_R.random()**4.2),int(_R.integers(48)),_R.uniform(.35,1)) for _ in range(1500)];GP=[g for g in GP if math.hypot(g[0],g[1])>300]
GZ=pch((0,math.log(7)),(DEEP-.6,math.log(7)),(25.4,math.log(1.35)),(26.8,math.log(.78)),(29.0,math.log(.42)),(HOME,math.log(.30)))
def add_sprite(im,a,x,y,sz,k):
    a=a[int(cl(math.floor(math.log2(max(1,512/max(sz,16)))),0,5))];n=max(3,int(math.ceil(sz))+2);x0,y0=int(math.floor(x-n/2)),int(math.floor(y-n/2))
    if x0+n<=0 or y0+n<=0 or x0>=W or y0>=H:return
    f=sz/a.shape[0];M=np.float32([[f,0,x-x0-sz/2],[0,f,y-y0-sz/2]]);q=cv2.warpAffine(a,M,(n,n),flags=cv2.INTER_LINEAR);u0,v0,u1,v1=max(0,x0),max(0,y0),min(W,x0+n),min(H,y0+n);im[v0:v1,u0:u1]+=q[v0-y0:v1-y0,u0-x0:u1-x0]*np.float32(k)
def tilew(a,z,ox,oy):
    M=np.float32([[z,0,540-z*(768+ox)],[0,z,700-z*(1024+oy)]]);return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
GR=pch((0,math.log(5200)),(GAL-.3,math.log(4200)),(20.5,math.log(1050)),(21.8,math.log(640)),(DEEP-.4,math.log(520)),(25.6,math.log(150)),(27.2,math.log(56)),(29,math.log(20)),(HOME,math.log(10)))
def galaxy(im,t,k):
    R=math.exp(GR(t));a=pick('galaxy',R*2/.94*1.0);N=a.shape[0];f=R/(N*.47);w=math.radians(-(t-19)*2.4+40);pa=math.radians(-24);q=.42;c,s=math.cos(w),math.sin(w);A=np.array([[c,-s],[s*q,c*q]]);B=np.array([[math.cos(pa),-math.sin(pa)],[math.sin(pa),math.cos(pa)]])@A*f;cx,cy=540,key(t,(GAL,720),(DEEP,690),(29,700));o=np.array([cx,cy])-B@[N/2,N/2]
    g=cv2.warpAffine(a,np.float32(np.c_[B,o]),(W,H),flags=cv2.INTER_LINEAR).astype(np.float32);im+=g*np.float32(k)
    if R<900:u=np.exp(-np.hypot(xx-cx,(yy-cy)*1.35)/(R*.42));im+=(u*26*k*cl((900-R)/400))[...,None]*np.array([.62,.72,1.],np.float32)
_R=np.random.default_rng(9);DS=[(a+_R.uniform(0,.03),_R.uniform(-1,1),_R.uniform(.35,1),_R.uniform(1.6,4.6),_R.uniform(-60,60)) for a in(M1,M2,MO) for _ in range(20)]
def grains(im_c,t):
    """달 먼지: 공기가 없어 흩날리지 않고 포물선으로 천천히 떨어진다. 고리에서는 얼음 알갱이가 뒤로 튄다"""
    for a,dx,v,r,o in DS:
        e=t-a
        if 0<e<1.5:
            x0=600 if a<M1+.1 else 700;x=x0+o*.5+dx*150*e;y=moon_y(t,x)-150*v*e+115*e*e
            if y<moon_y(t,x)+2:im_c.arc(x,y,r*(1-.4*e/1.5),0,7);im_c.set_source_rgb(.74,.74,.77);im_c.fill()
    if R0<t<R1+.6:
        for n in range(46):
            b=R0+n*(R1-R0)/46;e=t-b
            if 0<e<.62:
                q=(n*.618)%1;x,y=ring_at(b,slide(b),1.70+.16*q);x+=-20*e*(1+q);y-=(70+90*q)*e-150*e*e;k=1-e/.62;im_c.arc(x,y,(1.5+2.2*((n*.37)%1))*k,0,7);im_c.set_source_rgb(.95,.97,1);im_c.fill()
def over_bird(im,fn,pad=None):
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);fn(c);B=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4);x,y,w,h=cv2.boundingRect(B[...,3])
    if w:v=im[y:y+h,x:x+w];b=B[y:y+h,x:x+w].astype(np.float32);v*=1-b[...,3:]/255;v+=b[...,2::-1]
ZB=np.zeros((H,W,4),np.uint8)
def blanket(b,G,wall):
    par=np.array([950-11*b,760,G,540,330,0,wall,540,800,0,540,800,1,0,0,8,.95,0],np.float32);o=np.empty((H,W,3),np.uint8);LIB.compose(P_(o),W,H,P_(par),P_(ZB),P_(DZ),P_(RA),P_(RB),NT,P_(ZERO),P_(np.zeros((H,W),np.float32)),0);return o
CRM=lambda b:np.clip(760-np.hypot(xx-540,yy-(950-11*b+760))+.5,0,1)[...,None]
SUN=nrm(-.55,.62,.56)
LINES=[(.7,4.6,'여기는, 지구입니다.'),(6.5,9.6,'달을 지나,'),(11.5,16.9,'목성과 토성을 지나,'),(20.0,23.0,'우리 은하를 지나,'),(25.6,29.2,'더 멀리까지 가 봤는데,'),(31.9,35.4,'이불 속이, 제일 좋았습니다.')]
def lay2(im,m,y,rgb,k):
    v=im[y-50:y+50].astype(np.float32);sh=cv2.GaussianBlur(m,(0,0),7).astype(np.float32)/255;v*=1-(np.clip(sh*1.1,0,.62)*k)[...,None];a=(m.astype(np.float32)*k/255)[...,None];im[y-50:y+50]=(v*(1-a)+np.array(rgb,np.float32)*a).astype(np.uint8)
def frame(t):
    i=min(_N-1,round(t*240));im=np.empty((H,W,3),np.float32);tb=t if t<35.35 else t-SEC;z,o=ZO(tb),SKY(tb);dip=cl((35.35-t)/.7) if t<35.35 else cl((t-35.35)/.6);dip=1 if t<34 else sm(dip)      # 끝에서 별이 한 번 꺼졌다 켜지며 처음 하늘로 돌아간다
    home=sm(cl((t-30.45)/.75))
    st=[tilew(L,1.0+.30*k*(z-1)*2+(z-1),tb*3*(k+1),-o*(.25+.35*k)) for k,L in enumerate(ST)];sky=cv2.add(cv2.add(st[0],cv2.convertScaleAbs(st[1],alpha=.90+.10*math.sin(t*2.1))),cv2.convertScaleAbs(st[2],alpha=.88+.12*math.sin(t*1.6+1)))
    dp=key(t,(DEEP-.2,1),(DEEP+1.4,.35),(28,.18),(HOME,.12),(31.2,.65),(35.2,.6),(35.4,1))*dip;nb=key(t,(0,.42),(3,.55),(10,.80),(15,.95),(19,1),(21,.55),(26,.45),(29,.25),(31.2,.55),(35.2,.42))*dip;q=1.30+.10*(z-1)+.0015*tb;NB=cv2.warpAffine(NEB,np.float32([[q,0,540*(1-q)+20*math.sin(tb*.12)],[0,q,960*(1-q)-240+.27*o*(1 if o<1780 else 1)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);cv2.addWeighted(sky,dp,NB,nb,0,dtype=cv2.CV_32F,dst=im);im+=np.array([2,3,8],np.float32)
    if GAL-.5<t<31:galaxy(im,t,sm(cl((t-GAL-.05)/.95))*(1-home))
    if DEEP-.6<t<31:
        Z=math.exp(GZ(t));k0=cl((t-DEEP+.6)/.5)*(1-home)*(1-.45*sm(cl((t-28.2)/1.4)));zc=Z
        for x,y,d,sz,n,b in GP:
            f=Z*(.55+.75*d);X=540+x*f;Y=700+y*f*.9
            if -120<X<W+120 and -120<Y<H+120:s=sz*(.35+Z*.9)*(.6+.6*d);add_sprite(im,GS[n],X,Y,cl(s,3,420),k0*b*(1 if s>7 else .8))
    wb=key(t,(27.5,0),(29.3,1.12),(HOME+.05,1.12),(31.0,0))
    if wb>.01:q=1.75-.85*sm(cl((t-27.5)/3.2));a=TX['web'];M=np.float32([[q,0,540-q*1024],[0,q,700-q*1024]]);cv2.accumulateWeighted;im+=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)*np.float32(wb)
    bird_=lambda:over_bird(im,lambda c:(grains(c,t),draw_bird(c,i)))
    earth=lambda b=0,x=None:ball(im,0,'earth',E_x(t),E_y(t)-11*b,math.exp(E_r(t)),rotm(24-6*cl(t/5),129+t*2.0,-6),SUN,1.04,.015,.06+t*.0011)
    if t<2.32:bird_();earth(breath(t)*(1-sm(cl((t-1.5)/.4))));return end(im,t)
    if t<7.3:earth()
    if 5.9<t<12.3:ball(im,1,'moon',Mx(t),My(t),math.exp(MR(t)),rotm(52-(t-6)*1.5,30+(t-6)*2.2,12),nrm(-.72,.60,.34),1.05,.012)
    if 10.5<t<15.6:ball(im,2,'jup',Jx(t),Jy(t),math.exp(JR(t)),rotm(3,20+(t-10.5)*9,7),nrm(-.50,.40,.77),1.02,.015)
    if 14.2<t<20.3:
        r=math.exp(SR_(t));L=nrm(-.55,.42,.72);a=(Sx(t),Sy(t),r);rg=np.array([1,0,math.sqrt(1-SB*SB),SB],np.float32)
        if r>2:V.ring(P_(im),W,H,F(a[0]),F(a[1]),F(r),F(TL),F(SB),P_(L),F(1.05),-1);ball(im,3,'sat',*a,rotm(21.1,t*7,17.2),L,1.04,.015,0,rg);V.ring(P_(im),W,H,F(a[0]),F(a[1]),F(r),F(TL),F(SB),P_(L),F(1.05),1)
    if t<30.9:bird_();return end(im,t)
    b=breath(t)+(1.6*math.exp(-(t-LAND)*5)*-math.cos((t-LAND)*17) if t>LAND else 0);up=key(t,(30.9,760),(31.28,0));gw=cl((t-31.0)/.5)*(1-sm(cl((t-34.7)/1.1)))
    im+=(np.exp(-((xx-540)/430)**2-((yy-800)/400)**2)*.55*gw)[...,None]*np.array([42,54,86],np.float32);bird_()
    if up>1:m=np.roll(CRM(b),int(up),0);m[:int(up)]=0;q=np.roll(blanket(b,.95,0).astype(np.float32),int(up),0)
    else:m,q=CRM(b),blanket(b,.95,0).astype(np.float32)
    im*=1-m;im+=q*m;k=sm(cl((t-34.3)/1.45))
    if k>0:
        e=im.copy();ball(e,0,'earth',540,1710-11*breath(t),760,rotm(24,129+(t-SEC)*2.0,-6),SUN,1.04,.015,.06+(t-SEC)*.0011);im*=1-k;im+=e*np.float32(k)
    return end(im,t)
def end(im,t):
    o=np.empty((H,W,3),np.uint8);V.finish(P_(o),P_(im),P_(ZB),P_(NOISE),W,H,(round(t*60)*7919*13)%(W*H-W),F(1))
    for a,z,x in LINES:
        k=cl((t-a)/.35)*cl((z-t)/.45)
        if k>0:lay2(o,mask(x,1,540,'mm'),262,(222,227,236),k)
    lay2(o,mask('@baepbaep_official',0,40,'lm'),1510,(128,134,148),1);return o
SR.draw=frame
def part(a):
    i0,i1,fn=a;p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-threads','1',fn],stdin=subprocess.PIPE)
    for i in range(i0,i1):p.stdin.write(frame(i/60).tobytes())
    p.stdin.close();assert p.wait()==0
if __name__=='__main__' and 'video' in sys.argv:
    from multiprocessing import Pool
    N=round(SEC*60);E=np.linspace(0,N,13).astype(int)
    with Pool(2) as q:q.map(part,[(a,b,f'_v{i}.mp4') for i,(a,b) in enumerate(zip(E,E[1:]))],1)
    open('_v.txt','w').write(''.join(f"file '_v{i}.mp4'\n" for i in range(12)));subprocess.run('ffmpeg -y -loglevel error -f concat -i _v.txt -i voyage.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart voyage.mp4',shell=True,check=True)
elif __name__=='__main__':sheet([0,1.2,2.1,2.7,3.4,4.3,5.3,6.3,7.0,7.5, 8.0,8.5,9.0,9.4,10.0,10.8,11.6,12.4,13.6,14.6, 15.1,15.8,16.6,17.4,18.2,18.8,19.6,20.4,21.4,22.8, 24.2,25.2,26.2,27.4,28.6,29.8,30.7,31.1,31.6,33.0],'vs.png')
