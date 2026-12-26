"""릴스 「우주 산책」 초안 6. python3 voyage5.py video → voyage5.mp4
시각은 -20~56초(영상 시각 uu = t+20). 앞부분(행성들)은 초안 4의 영상 시각 u로 적혀 있고 uo(t)로 바꿔 읽는다. 돌아본 태양계는 uu로 적는다(VV)
지구 뒤에서 쏙 → 달에서 느린 폴짝과 재주넘기 → 목성 곁을 헤엄 → 토성 고리 미끄럼 → 우리 은하 앞에서 멍 → 은하들 사이 둥둥 → 이불로 폭. 끝의 이불이 처음의 지구로 바뀌며 이어진다.
같은 폴더: voyage.c, voyage_tex.py(먼저 한 번), sleep.c(이불), clean_fly·clean_moves·clean_turn·clean_motion·clean_kit"""
import sys,re,os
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
from clean_fly import wing_off
def wings_back(yaw,near,far,size=1.12):
    """뒤에서 본 비행: 옆(90도)에서 뒤(180도)로 돌면 가까운 날개는 몸 가운데를 지나 바깥으로, 먼 날개는 반대쪽 옆구리에서 나온다"""
    y=abs((yaw+180)%360-180);deg=lambda a:18-40*a if a>0 else 18-50*a;l=lambda *K:float(np.interp(y,[k[0] for k in K],[k[1] for k in K]))
    nx,ny,ns=l((90,-22),(120,60),(142,140),(160,192),(180,206)),l((90,492),(180,492)),l((90,-1),(116,-.80),(128,-.46),(138,.42),(152,.88),(180,1));ns=math.copysign(max(.34,abs(ns)),ns);fx,fy,fs=l((90,64),(118,-60),(140,-150),(160,-194),(180,-206)),l((90,318),(125,400),(155,480),(180,492)),l((90,-.95),(130,-.9),(180,-1))
    N_=lambda c:wing_off(c,nx,ny,deg(near[0]),ns,near[2]*30,1-near[1],size);F_=lambda c:wing_off(c,fx,fy,deg(far[0]),fs,far[2]*30,1-far[1],size)
    return (None,lambda c:(F_(c),N_(c))) if y>152 else (F_,N_)
SEC=76.;T0=-20.;PH0=39.877155;V=T.CDLL('./voyage_c.so');NB_=T.CDLL('./nebula.so');GV=T.CDLL('./galview.so');NB_.init(11);F=T.c_float
TX={k:np.load(f'tex/{k}.npy') for k in('earth','cloud','moon','jup','sat','galaxy','small','web','mars','ura','nep')}
_y,_x=np.mgrid[0:2200,0:2200];_q=np.exp(-(np.hypot(_x-1100,_y-1100)/250)**2)[...,None];TX['galaxy']=(TX['galaxy']*(1-_q*np.array([.0,.13,.36]))).astype(np.uint8)      # 가운데는 따뜻한 금빛
def mips(a,n=5):
    o=[a]
    for _ in range(n):a=cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA);o.append(np.ascontiguousarray(a))
    return o
MP={k:mips(TX[k]) for k in('earth','cloud','moon','jup','sat','galaxy','mars','ura','nep')};MP['web']=mips(TX['web'],2)
pick=lambda k,need:MP[k][int(cl(math.floor(math.log2(max(1,MP[k][0].shape[1]/max(need,8)))),0,len(MP[k])-1))]
def pch(*P):
    q=PchipInterpolator(*zip(*P));a,b=P[0][0],P[-1][0];return lambda t:float(q(cl(t,a,b)))
uo=lambda t:t+20 if t<-17.8 else 2.2 if t<-16.8 else t+19
VV=lambda *K:[(a-20,*b) for a,*b in K]
VB=lambda *K:[(a-24,*b) for a,*b in K]
UU=lambda *K:[(a-20 if a<=2.2 else a-19,b) for a,b in K]                                       # 영상 시각으로 적은 앞부분 → 안쪽 시각
def sp(*K,s=.22,lg=False):
    """행성의 자리와 크기: 꺾임 없이 다가와 스르르 멈추고 스르르 떠난다"""
    a,b=zip(*K);q=PchipInterpolator(a,np.log(b) if lg else b);g=np.arange(0,38,1/120);y=gaussian_filter1d(q(np.clip(g,a[0],a[-1])),s*120,mode='nearest');return lambda t:float(np.interp(uo(t),g,y))
def nrm(*v):v=np.array(v,np.float32);return v/np.linalg.norm(v)
def rotm(lat,lon,roll=0):
    a,b,c=[math.radians(v) for v in(lat,lon,roll)];ez=np.array([math.cos(a)*math.cos(b),math.cos(a)*math.sin(b),math.sin(a)]);ex=np.array([-math.sin(b),math.cos(b),0]);ey=np.cross(ez,ex);ex,ey=ex*math.cos(c)+ey*math.sin(c),-ex*math.sin(c)+ey*math.cos(c);return np.ascontiguousarray(np.stack([ex,ey,ez],1).astype(np.float32))
Z2=np.zeros((2,2),np.uint8)
def ball(im,kind,name,x,y,r,M,L,gain=1,amb=.02,clo=0,ring=None):
    if r<1.2:return
    t=pick(name,r*6.3*1.1);k=pick('cloud',r*6.3) if kind==0 else Z2
    V.sphere(P_(im),W,H,kind,F(x),F(y),F(r),P_(M),P_(L),P_(t),t.shape[1],t.shape[0],P_(k),k.shape[1],k.shape[0],F(clo),F(gain),F(amb),P_(ring) if ring is not None else None)
# ── 때 ──
WAKE,POP=-19.15,-18.05                                                    # 눈 뜸, 지구 뒤에서 튀어 오름
M1,M2,MO=-10.30,-8.55,-8.23                                                # 달에 첫 착지, 둘째 착지, 떠남
R0,R1=6.0,8.8                                                           # 고리 미끄럼
GAL,DEEP,HOME,LAND=32.6,40.6,50.35,51.35                                  # 은하 위로 떠오름, 은하들 사이, 집으로, 이불에 폭
# ── 천체의 자리(시각에 따라) ──
E_x=sp((0,540),(2.75,540),(3.9,450),(5.4,335),(7.0,245),(8.7,215),(11,205),(13,190));E_y=sp((0,1710),(2.75,1710),(3.9,1290),(5.4,960),(7.0,650),(8.7,520),(11,520),(13,640));E_r=sp((0,760),(2.75,760),(3.9,450),(5.4,205),(7.0,72),(8.7,38),(11,31),(12.4,9),(13.6,1.3),lg=True)
MR=sp((2.6,3),(3.8,9),(5.2,42),(6.6,200),(7.7,560),(8.5,900),(11.1,900),(12.3,390),(13.4,96),(14.5,16),(15.4,2),lg=True);Mx=sp((2.6,900),(5.2,850),(6.6,770),(8.5,720),(11.1,720),(12.3,540),(13.4,350),(14.5,265));My=sp((2.6,400),(3.8,430),(5.2,560),(6.6,1010),(7.7,1560),(8.5,1930),(11.1,1930),(12.3,1610),(13.4,1300),(14.5,1190))
AR=sp((10.9,1.2),(12.2,5),(13.2,26),(14.1,115),(14.9,250),(15.6,340),(16.4,430),(17.3,580),(18.4,800),lg=True);Ax=sp((10.9,840),(12.6,830),(14.1,720),(14.9,620),(15.6,550),(16.4,440),(17.3,250),(18.4,-60));Ay=sp((10.9,420),(12.6,470),(14.1,830),(14.9,1060),(15.6,1210),(16.4,1420),(17.3,1850),(18.4,2700))
JR=sp((14.2,1.2),(15.6,4),(16.5,18),(17.3,80),(18.1,210),(18.9,335),(19.8,410),(20.7,520),(21.6,700),(22.6,900),lg=True);Jx=sp((14.2,850),(16.5,820),(17.3,760),(18.1,630),(18.9,490),(19.8,390),(20.7,130),(21.6,-420),(22.6,-1500));Jy=sp((14.2,470),(15.6,540),(16.5,650),(17.3,775),(18.1,835),(18.9,855),(19.8,860),(20.7,860),(21.6,915),(22.6,1000))
SR_=sp((20.4,1.2),(21.6,2.2),(22.4,5),(23.1,14),(23.7,42),(24.3,98),(24.9,155),(25.4,180),(27.8,200),(28.5,128),(29.3,40),(30.2,8),(31,1.2),lg=True);Sx=sp((20.4,700),(22.4,680),(23.7,625),(24.9,552),(25.4,540),(27.7,540),(28.6,440),(29.5,350),(31,310));Sy=sp((20.4,690),(22.4,705),(23.7,755),(24.9,818),(25.4,830),(27.7,830),(28.6,915),(29.5,980),(31,1010))
UR=sp((28.2,1.2),(29.4,4),(30.2,18),(30.9,62),(31.6,122),(32.3,170),(33.0,235),(33.9,340),lg=True);Ux=sp((28.2,430),(30.2,400),(30.9,370),(31.6,325),(32.3,220),(33.0,-20),(33.9,-560));Uy=sp((28.2,560),(30.2,610),(30.9,680),(31.6,770),(32.3,860),(33.0,960),(33.9,1130))
NR=sp((30.2,1.2),(31.5,5),(32.3,24),(33.0,74),(33.6,122),(34.2,165),(34.8,220),(35.6,320),lg=True);Nx=sp((30.2,690),(32.3,722),(33.0,760),(33.6,812),(34.2,930),(34.8,1170),(35.6,1800));Ny=sp((30.4,500),(32.6,560),(33.3,630),(33.9,700),(34.6,790),(35.4,920),(36.2,1080))
TL,SB=-.30,.36
def moon_y(t,x):r=math.exp(MR(t));return My(t)-math.sqrt(max(1,r*r-(x-Mx(t))**2))+2
def ring_at(t,ph,rho=1.78):
    r=math.exp(SR_(t));u,v=rho*math.cos(ph),rho*math.sin(ph)*SB;return Sx(t)+r*(u*math.cos(TL)-v*math.sin(TL)),Sy(t)-r*(u*math.sin(TL)+v*math.cos(TL))
slide=lambda t:math.pi+.30+(math.pi-.42)*(lambda k:.30*k+.70*k*k*(1.55-.55*k))(cl((t-R0)/(R1-R0)))          # 천천히 출발해 미끄러지며 빨라진다
def rsc(t):return .215*(1-.24*math.sin(slide(t)))
BC_=277.                                                                  # 발에서 몸 가운데까지(그림 단위)
W_=[(a-20,*b) for a,*b in((0,540,877,.80),(1.55,540,877,.80),(1.86,540,908,.80),(2.2,540,640,.78))]+VV((2.65,545,548,.73),(3.5,585,535,.64))+[(a-19,*b) for a,*b in((3.4,650,560,.58),(4.5,620,480,.47),(5.7,500,470,.42),(6.8,505,600,.41),(7.8,570,770,.405))]+[(M1,600,0,.40),(M2,700,0,.40),(MO,712,0,.40)]+[(a-19,*b) for a,*b in((11.7,655,640,.37),(12.9,560,560,.33),(14.2,480,680,.30),(15.2,560,760,.28),(16.0,680,720,.29),(17.0,650,560,.32),(18.2,745,560,.345),(19.4,735,550,.345),(20.5,620,580,.29),(21.6,560,820,.19),(22.6,520,960,.13),(23.5,410,890,.135),(24.4,300,660,.20))]+[(R0,0,0,0),(R1,0,0,0)]+[(a-19,*b) for a,*b in((28.7,850,640,.23),(29.9,760,740,.235),(31.0,650,790,.23),(32.1,570,800,.21),(33.2,500,830,.20),(34.3,520,930,.23))]+VB((40.8,590,1090,.235),(42.6,625,1130,.225),(44.6,610,1140,.235),(46.6,585,1155,.27))+[
    (24.6,560,1170,.29),(26.0,440,1120,.25),(27.4,620,1080,.22),(28.8,575,1090,.19),(30.2,520,1040,.15),(31.4,545,985,.105),(32.4,640,1080,.085),(33.6,850,1420,.080),(35.4,800,1290,.072),(37.4,560,960,.064),(39.2,270,560,.060),(40.4,235,470,.078),(41.2,400,640,.17),(42.0,620,870,.33),(43.6,505,775,.24),(45.4,560,735,.15),(47.6,530,728,.092),(HOME,540,720,.062),(50.85,540,560,.30),(51.12,540,600,.62),(LAND,540,893,.80),(56.1,540,877,.80)]
def _fix():
    O=[]
    for t,x,y,s in W_:
        if t in(M1,M2,MO):y=moon_y(t,x)-s*BC_+2
        if t in(R0,R1):s=rsc(t);x,y=ring_at(t,slide(t));y-=s*BC_-3
        O.append((t,x,y,math.log(s)))
    return np.array(O)
_W=_fix();_N=int(SEC*240)+4;_T=np.arange(_N)/240+T0
def track():
    o=[]
    for k in(1,2,3):
        v=PchipInterpolator(_W[:,0],_W[:,k])(_T);q=np.clip((_T-22)/2.5,0,1);g=gaussian_filter1d(v,.17*240,mode='nearest')*(1-q)+gaussian_filter1d(v,.11*240,mode='nearest')*q;w=np.ones(_N)
        for a in(-18.3,M1,M2,MO,R0,R1,LAND):w*=1-np.exp(-((_T-a)/.16)**4)
        w[(_T>M1-.05)&(_T<MO+.05)]=0;w[(_T>R0-.02)&(_T<R1+.02)]=0;w[(_T<POP)|(_T>50.9)]=0;o.append(v*(1-w)+g*w)
    X,Y,S_=o
    for i in np.where((_T>=M1)&(_T<=MO))[0]:                                  # 달의 약한 중력: 높고 느리게 뜬다
        t=_T[i];a,b=M1+.26,M2;k=cl((t-a)/(b-a));x=600+100*k if t<M2 else 700+12*(t-M2)/(MO-M2);X[i]=x;Y[i]=moon_y(t,x)-.40*BC_+2-(330*4*k*(1-k) if t<M2 else 0)
    for i in np.where((_T>=R0)&(_T<=R1))[0]:
        t=_T[i];s=rsc(t);x,y=ring_at(t,slide(t));X[i],Y[i],S_[i]=x,y-s*BC_+3,math.log(s)
    m=(_T>=LAND);d=_T[m]-LAND;Y[m]=877+np.where(d<4.6,16*np.exp(-d*5)*np.cos(d*17),0);return X,Y,np.exp(S_)
X_,Y_,S__=track()
YW=pch(*UU((0,0),(2.2,0)),*VV((2.8,28),(3.6,46)),*UU((3.5,50),(4.6,38),(6,46),(7.6,34),(8.7,34),(10.45,40),(10.77,30),(12,34),(13.2,48),(14.4,42),(15.4,28),(16.4,30),(17.2,44),(18.4,-34),(19.6,-54),(20.7,-44),(21.7,-14),(22.6,38),(23.3,46),(24.2,-34),(24.6,-26),(25.0,62),(27.8,66),(28.7,50),(30.4,-40),(31.7,-36),(32.8,30),(34.2,56)),*VB((40.2,104),(41.2,172),(43.0,190),(44.8,186),(46.0,206)),(23.3,192),(24.2,176),(25.4,208),(26.7,158),(28.0,184),(31.4,180),(32.6,166),(33.8,205),(35.2,249),(39.4,250),(40.4,262),(41.2,322),(42.3,335),(46.5,346),(50.3,360),(56.1,360))
RT=pch(*UU((0,0),(2.2,0)),*VV((2.9,11),(3.7,14)),*UU((3.5,12),(4.5,2),(5.6,-9),(6.8,4),(7.8,7),(8.7,0),(9.0,-6),(10.33,356),(10.45,360),(10.77,364),(11.6,375),(12.9,362),(14.2,372),(15.3,366),(16.4,350),(17.4,366),(18.6,350),(19.8,346),(21,347),(22.2,366),(23.1,366),(24.1,353),(25.0,372),(28.6,350),(30,354),(31.5,351),(33,362),(34.3,368)),*VB((40.8,358),(42.6,363),(44.8,357)),(23.3,362),(24.6,360),(25.4,352),(26.7,369),(28,360),(32.4,358),(33.8,352),(36,340),(39.6,338),(41.4,366),(48.2,720),(56.1,720))      # 달에서 한 바퀴, 은하들 사이에서 느리게 한 바퀴
_yaw=gaussian_filter1d(np.array([YW(t) for t in _T]),12);_rot=gaussian_filter1d(np.array([RT(t) for t in _T]),14)
for i in np.where((_T>=R0-.1)&(_T<=R1+.1))[0]:                              # 고리 위에서는 비탈을 따라 기운다
    t=min(max(_T[i],R0),R1-.01);a,b=ring_at(t,slide(t)),ring_at(t,slide(t)+.02);g=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));k=sm(cl((_T[i]-R0+.1)/.2))*sm(cl((R1+.1-_T[i])/.2));_rot[i]=_rot[i]*(1-k)+(360+g*.85-7+2.5*math.sin(t*9))*k
FR=pch(*UU((0,0),(1.93,0),(1.95,6.5),(2.2,6.3)),*VV((2.8,5.8),(3.7,2.3)),*UU((4.2,1.15),(7.4,1.15),(8.3,2.6),(8.7,2.6),(10.77,1.2),(10.79,3.6),(11.7,1.6),(12.6,1.1),(20.6,1.15),(24.2,1.25),(27.8,1.2),(27.85,4.2),(28.9,1.5),(30.2,1.1)),(24,1.1),(31.5,1.0),(33,1.5),(40,1.5),(41,1.0),(HOME,.9),(50.6,5.5),(LAND,6.5))
_ph=np.cumsum([FR(t)/240 for t in _T])
_ph+=PH0-_ph[round(46*240)]                                             # 뒷부분과 날갯짓 박자를 맞춘다
OP=pch((T0,0),(POP-.12,0),(POP+.06,1),(M1-.05,1),(M1+.15,.5),(M1+.40,1),(M2,1),(M2+.12,.6),(MO,1),(LAND+.05,1),(LAND+.40,0))
GLD=pch(*UU((0,0),(8.9,0),(9.15,1),(10.45,1),(10.5,0),(14.5,0),(15.0,1),(15.8,1),(16.3,0),(24.8,0),(25.0,1),(27.8,1),(27.85,0)),(29.6,0),(30.2,.9),(31.6,.9),(32.2,0),(36.2,0),(36.8,1),(38.2,1),(38.8,0),(41.3,0),(41.9,1),(49.8,1),(50.4,0))      # 날개를 편 채 가만히 있는 정도
def lidv(t):
    v=key(t,(WAKE,0),(WAKE+.35,.42),(WAKE+.50,.36),(WAKE+.62,1),(53.7,1),(53.78,0))
    for a in(-18.38,-16.1,-13.5,-11.6,-6.8,-5.0,-2.3,.3,2.4,4.6,10.4,13.2,22.9,40.9,51.75,52.2):
        if abs(t-a)<.2:v=min(v,key(t,(a-.05,1),(a,.05),(a+.04,.05),(a+.12,1)))
    return v*(1+.16*key(t,(-.8,0),(-.5,1),(1.0,1),(1.3,0))+.20*key(t,(40.9,0),(41.2,1),(41.7,1),(42,0)))
def body(i):
    t=i/240+T0;p=dict(x=X_[i],y=Y_[i],s=S__[i],yaw=_yaw[i],rot=_rot[i],lid=lidv(t),sq=1.,pit=0.,look=0.,eyes=None)
    fl=1 if -17.4<t<HOME and not(M1-.1<t<MO+.3) and not(R0-.1<t<R1+.2) else 0
    p['y']+=fl*7*math.sin(t*1.9)*min(1,p['s']/.4);p['rot']+=fl*2.2*math.sin(t*1.3+.6)
    if t<POP:
        b=breath(t);p['y']-=6*b;p['sq']=1+.01*b-.10*key(t,(-18.45,0),(-18.14,1),(POP+.02,0));p['look']=0;p['pit']=key(t,(-19,0),(-18.8,-8),(-18.5,-8),(-18.2,10))
    p['sq']+=.09*key(t,(POP-.04,0),(POP+.10,1),(POP+.45,0))
    for a,k in((M1,.20),(M2,.17)):p['sq']*=1-k*math.exp(-(t-a)*9)*math.cos((t-a)*17) if t>=a else 1
    p['sq']*=1-.17*key(t,(M1+.10,0),(M1+.20,1),(M1+.27,-.3),(M1+.6,0))-.20*key(t,(M2+.12,0),(MO-.06,1),(MO+.03,-.4),(MO+.4,0))
    if M1+.35<t<M2-.05 or -4.1<t<-2.9 or R0+.35<t<R1+.5:p['eyes']='smile'
    if R0<t<R1:p['sq']*=.90+.02*math.sin(t*13)
    p['pit']+=-9*key(t,(24.2,0),(24.8,1),(27.8,1),(28.6,0))
    if 42.2<t<44.0:p['eyes']='smile'
    if t>=LAND:
        d=t-LAND;b=breath(t);p['sq']=1-.24*math.exp(-d*6)*math.cos(d*19)+.01*b;p['y']-=6*b*cl(d);p['rot']=720+key(t,(LAND+.5,0),(LAND+.62,3.2),(LAND+.76,-3.2),(LAND+.90,2.4),(LAND+1.05,0));p['eyes']='smile' if LAND+.55<t<53.75 else None      # 부비적부비적
        p['pit']=key(t,(53.6,0),(54.3,7),(55,7),(55.9,0))
    return p
def springs2():
    """꼬리·머리털: 무중력에서는 느리게 떠다니고, 움직이면 늦게 따라온다"""
    vx,vy=np.gradient(gaussian_filter1d(X_/S__,8))*240,np.gradient(gaussian_filter1d(Y_/S__,8))*240;vr=np.gradient(_rot)*240;vy_=np.gradient(gaussian_filter1d(_yaw,6))*240;s=[0]*4;O=[]
    for i in range(_N):
        a=math.radians(_rot[i]);sg=1 if ((_yaw[i]+180)%360-180)>=0 else -1;u=(vx[i]*math.cos(a)+vy[i]*math.sin(a))*sg;v=-vx[i]*math.sin(a)+vy[i]*math.cos(a);z=1 if -17.8<_T[i]<HOME else 0
        G=(cl(-v*.020+vr[i]*sg*.05,-26,26)+z*6*math.sin(_T[i]*1.5),cl(u*.035+vr[i]*sg*.09+vy_[i]*sg*.05-v*.012,-46,46)+z*9*math.sin(_T[i]*1.7+1)+1.5*math.sin(_T[i]*1.4))
        for k,(w,q) in enumerate(((12,.30),(15,.22))):s[2*k+1]+=(w*w*(G[k]-s[2*k])-2*q*w*s[2*k+1])/240;s[2*k]+=s[2*k+1]/240
        O.append((s[0],s[2]))
    return O
SPG=springs2()
def draw_bird(c,i):
    t=i/240+T0;p=body(i);sw,hr=SPG[i];o=OP(t);yw=p['yaw'];ab=abs((yw+180)%360-180);LEGC[0]=tuple(int(q*key(t,(-18,0),(-17.5,1),(50.7,1),(51.1,0))) for q in PINK);w=None
    if o>.03:
        a,s,l=cyc(_ph[i]);g=GLD(t);a=a*(1-g)+(.45+.16*math.sin(t*2.2))*g;s=s*(1-g)+g;l=l*(1-g)+.08*g;a=a*o-.75*(1-o);s=s*o+.08*(1-o);l*=o;back=ab>95
        if not(back and o<.5):w=(wings_back if ab>90 else wings_for)(yw,(a,s,l),(a+(.12*math.sin(t*2.9) if g>.3 else 0),s,l))
    elif t<POP or t>LAND:w=(lambda c:None,lambda c:None)
    f=1-abs(math.sin(math.radians(ab)));r_=lambda k:float(lerp(ab,*(LEGA if k=='a' else LEGB)));kk=math.sin(t*2.6)*7
    T_={'a':(r_('a')-40*(1-f)+kk,-26,58-34*f,ab),'b':(r_('b')-32*(1-f)-kk,-30,58-34*f,ab)}                    # 떠 있을 때 접은 다리
    G_={'a':(r_('a'),0,0,ab),'b':(r_('b'),0,0,ab)};D_={'a':(r_('a')+kk,10,20,ab),'b':(r_('b')-kk,14,20,ab)};Q_={'a':(r_('a')+46,-6,-38,ab),'b':(r_('b')+58,-2,-34,ab)}
    mx=lambda A,B,k:{q:tuple(u+(v-u)*k for u,v in zip(A[q],B[q])) for q in 'ab'}
    gr=key(t,(M1-.22,0),(M1-.05,1),(M1+.27,1),(M1+.45,0),(M2-.2,0),(M2-.05,1),(MO,1),(MO+.2,0));dg=key(t,(23.4,0),(24.0,1),(40.2,1),(40.8,0));sl=key(t,(R0-.2,0),(R0,1),(R1,1),(R1+.25,0));ft=mx(mx(mx(T_,D_,dg),G_,gr),Q_,sl)
    sit=.0;c.save();c.translate(p['x'],p['y']);c.rotate(math.radians(p['rot']));s=p['s']
    birdv(c,0,BC_*s,yw,scale=s,sq=p['sq'],lid=p['lid'],pitch=p['pit'],look=p['look'],sway=sw,hair=hr,feet=ft if t>POP-.2 and t<LAND else None,wings=w,eyes=p['eyes'],lift=False,tw=0 if (t<POP+.05 or t>LAND-.05) else cl(abs((yw+180)%360-180)/14),sym=sym_of((yw+180)%360-180) if -17.6<t<50.9 else 0)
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
SKY=pch(*UU((0,0),(2,0),(7,260),(10.8,420),(13,640),(16.5,850),(20.5,1060),(25,1240),(29,1330),(34.5,1460)),(33,1560),(40,1620),(46,1700),(56,1760))      # 카메라가 올라간 만큼 별이 내려간다
ZO=pch((T0,1),(GAL-.4,1),(GAL+1.6,.80),(DEEP,.74),(44,.60),(56,.60))
_R=np.random.default_rng(23);GS=[]
for i in range(48):                                                        # 멀리 있는 은하 48가지: 기울기와 방향이 제각각
    a=TX['small'][i%5].astype(np.float32);q=_R.uniform(.22,1);th=_R.uniform(0,360);M=cv2.getRotationMatrix2D((256,256),_R.uniform(0,360),1);a=cv2.warpAffine(a,M,(512,512));M=np.float32([[1,0,0],[0,q,256*(1-q)]]);a=cv2.warpAffine(a,M,(512,512));M=cv2.getRotationMatrix2D((256,256),th,1);a=cv2.warpAffine(a,M,(512,512))
    if i%4==3:u=np.mgrid[-256:256,-256:256].astype(np.float32);r=np.hypot(u[1],u[0]/max(.5,q));a=(np.exp(-(r/16)**.62*1.1)*330)[...,None].clip(0,255)*np.array([1,.86,.66],np.float32)      # 타원 은하
    tint=np.array([(1,.96,.92),(.86,.95,1.1),(1.05,.90,.82),(.95,.9,1.1)][_R.integers(4)],np.float32);GS.append(mips(np.clip(a*tint,0,255).astype(np.uint8),5))
GP=[(_R.uniform(-1,1)*2600,_R.uniform(-1,1)*4200,_R.uniform(.35,1.),(17+175*_R.random()**4.2),int(_R.integers(48)),_R.uniform(.35,1)) for _ in range(1500)];GP=[g for g in GP if math.hypot(g[0],g[1])>300]
GZ=pch((0,math.log(7)),(DEEP-.6,math.log(7)),(41.4,math.log(1.35)),(42.8,math.log(.78)),(47.0,math.log(.42)),(HOME,math.log(.30)))
def add_sprite(im,a,x,y,sz,k):
    a=a[int(cl(math.floor(math.log2(max(1,512/max(sz,16)))),0,5))];n=max(3,int(math.ceil(sz))+2);x0,y0=int(math.floor(x-n/2)),int(math.floor(y-n/2))
    if x0+n<=0 or y0+n<=0 or x0>=W or y0>=H:return
    f=sz/a.shape[0];M=np.float32([[f,0,x-x0-sz/2],[0,f,y-y0-sz/2]]);q=cv2.warpAffine(a,M,(n,n),flags=cv2.INTER_LINEAR);u0,v0,u1,v1=max(0,x0),max(0,y0),min(W,x0+n),min(H,y0+n);im[v0:v1,u0:u1]+=q[v0-y0:v1-y0,u0-x0:u1-x0]*np.float32(k)
def tilew(a,z,ox,oy):
    M=np.float32([[z,0,540-z*(768+ox)],[0,z,700-z*(1024+oy)]]);return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
# ── 은하 속: 별이 태어나는 구름과 별이 잠드는 고리(nebula.c) ──
CZ=pch((22.4,-3.4),(24.0,-1.0),(26.2,2.9),(28.3,6.6),(29.8,9.6),(31.3,13.6),(32.2,17.4),(33.2,21.5));CX=pch((22.4,.1),(24.6,.0),(26.4,-.22),(28,.12),(29.6,.12),(31.4,.17),(33.2,.17));CY=pch((22.4,.10),(24.6,.22),(27.5,.34),(29.6,.12),(31.4,-.10),(33.2,-.10));CP=pch((22.4,.12),(26,.15),(28.4,.04),(30,.0),(33.2,.0))
FOC,RZ,RR=1.15,16.6,1.5;NW,NHt=(432,768) if 'video' in sys.argv else (324,576)
_R=np.random.default_rng(31);FS=np.c_[_R.uniform(-7,7,2600),_R.uniform(-10,10,2600),_R.uniform(-3,34,2600)];FB=_R.random(2600)**3;FC=np.array([(.72,.84,1),(1,1,1),(1,.90,.74),(1,.74,.52)],np.float32)[_R.choice(4,2600,p=[.35,.35,.2,.1])]
LS=np.array([(.15,1.35,7.2),(.02,1.44,7.35),(.27,1.27,7.1),(.20,1.52,7.4),(-.10,1.22,7.3)]);LB_=(1.,.62,.55,.42,.36)
VG=(1-.42*np.clip((yy-1050)/870,0,1)**1.4-.10*np.clip((500-yy)/500,0,1))[...,None].astype(np.float32)
def glow(im,x,y,r,col,k):
    n=int(r*4)+2;x0,y0,x1,y1=max(0,int(x-n)),max(0,int(y-n)),min(W,int(x+n+1)),min(H,int(y+n+1))
    if x1<=x0 or y1<=y0:return
    v_,u_=np.mgrid[y0:y1,x0:x1].astype(np.float32);q=np.hypot(u_-x,v_-y);im[y0:y1,x0:x1]+=((np.exp(-(q/(r*.55))**2)*1.0+.22*np.exp(-q/r))*k*255)[...,None]*np.float32(col)
def nebula(im,t):
    """im에 구름을 입힌다. 뒤의 별은 구름에 가린다"""
    gk=sm(cl((t-22.95)/1.6));z=CZ(t);ya=-.05*math.sin((t-23)*.55);cp,sp=math.cos(CP(t)),math.sin(CP(t));o=np.empty((NHt,NW,4),np.float32);end_=1-sm(cl((t-32.1)/1.0))
    NB_.render(P_(o),NW,NHt,F(CX(t)),F(CY(t)),F(z),F(ya),F(CP(t)),F(0),F(FOC),0,F(11.5),F(RZ),F(RR),F(gk if z<11.4 else 0),F(sm(cl((t-24.6)/2))*end_))
    o=cv2.GaussianBlur(o,(0,0),.62);o=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC);T_=np.clip(o[...,3:],0,1);im*=T_
    def proj(P):
        d=P-np.array([CX(t),CY(t),z]);cY,sY=math.cos(ya),math.sin(ya);x=d[:,0]*cY-d[:,2]*sY;zz=d[:,0]*sY+d[:,2]*cY;y=d[:,1]*cp-zz*sp;zz=d[:,1]*sp+zz*cp;return 540+960*FOC*x/np.maximum(zz,1e-3),960-960*FOC*y/np.maximum(zz,1e-3),zz
    X,Y,Z=proj(FS)
    for x,y,d,b,c in zip(X,Y,Z,FB,FC):
        if .5<d<16 and -20<x<W+20 and -20<y<H+20:
            a=(T_[int(cl(y,0,H-1)),int(cl(x,0,W-1)),0] if d>2.2 else 1)*cl((d-.5)/.8)*cl((16-d)/5)*gk*end_
            if a*b>.02:glow(im,x,y,cl(.9+2.6*b/d**.6,.9,3.4),c,a*(.18+.9*b))
    c=o[...,:3]*np.float32(1.75)*VG;im+=(1-np.exp(-c))*np.float32(248)
    X,Y,Z=proj(LS)
    for x,y,d,b in zip(X,Y,Z,LB_):
        if d>.6 and -300<x<W+300 and -300<y<H+300:a=T_[int(cl(y,0,H-1)),int(cl(x,0,W-1)),0];a=.25+.75*a;q=cl((d-.6)/1.2)*gk;glow(im,x,y,cl(16*b/d**.55,2.,11),(.74,.86,1.),1.0*q*a);glow(im,x,y,cl(120*b/d**.6,10,70),(.30,.50,1.),.22*q*a)
    X,Y,Z=proj(np.array([(0,0,RZ)]));d=Z[0]                                 # 다 타고 남은 하얀 별(백색왜성)
    if d>.35:q=cl((d-.35)/.8)*sm(cl((t-25)/2));glow(im,X[0],Y[0],cl(5.5/d**.45,1.6,5),(.86,.94,1.),.95*q);glow(im,X[0],Y[0],cl(60/d**.6,6,40),(.35,.62,1.),.16*q)
# ── 거대한 우리 은하: 원반을 스치듯 떠올라 비스듬히 내려다본다. 은하는 돌지 않는다(한 바퀴에 2억 년이 넘는다) ──
G4=np.load('tex/galaxy4.npy');_n=G4.shape[0];_y,_x=np.mgrid[0:_n,0:_n].astype(np.float32);_r=np.hypot(_x-_n/2,_y-_n/2)/(_n*.47)
_q=G4.astype(np.float32);_q*=(1-.34*np.exp(-(_r/.11)**2)-.26*np.exp(-(_r/.24)**2))[...,None]*np.float32([1.02,.90,.72])**(np.exp(-(_r/.17)**2)[...,None]);G4=np.clip(_q,0,255).astype(np.uint8);del _q,_x,_y;GM=[np.ascontiguousarray(G4)]
for _ in range(7):a=GM[-1];GM.append(np.ascontiguousarray(cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA)))
_ptr=(T.c_void_p*8)(*[a.ctypes.data for a in GM]);_sz=(T.c_int*8)(*[a.shape[0] for a in GM])
def _gstars(n=70000):
    R=np.random.default_rng(12);m=GM[3].astype(np.float32).max(2);k=m.shape[0];p=(m**.75).ravel()+3*(_r[::8,::8][:k,:k].ravel()<.95);i=R.choice(k*k,n,p=p/p.sum());u=((i%k)+R.random(n)-k/2)/(k*.47);w=((i//k)+R.random(n)-k/2)/(k*.47);r=np.hypot(u,w);h=R.normal(size=n)*(.010+.055*np.exp(-(r/.11)**2));b=R.random(n)**6*1.0+.05;young=np.clip(r*2.2,0,1);c=np.stack([1-.32*young*R.random(n),.86+.05*young,.62+.38*young],1);pk=R.random(n)<.02*young;c[pk]=(1,.42,.55);return np.ascontiguousarray(np.c_[u,w,h,b,c].astype(np.float32))
GST=_gstars()
GD=pch((32,math.log(.60)),(34,math.log(.62)),(37,math.log(.74)),(39.2,math.log(.98)),(40.4,math.log(1.9)),(41.6,math.log(7.5)),(43.2,math.log(20)),(47,math.log(62)),(HOME,math.log(110)));GE=pch((32,8),(33.4,15),(35.5,28),(38,39),(40.5,41),(51,41));GO=pch((32,-24),(36,-30),(41,-28),(51,-24));GTX=pch((32,.24),(35,.13),(38,.03),(40.4,0),(51,0));GTY=pch((32,.22),(35,.10),(38,.0),(40.4,0),(51,0));GCY=pch((32,960),(35,930),(39,900),(41.6,700),(51,700))
def galaxy(im,t,k):
    d=math.exp(GD(t));el=math.radians(GE(t));az=math.radians(62);ro=math.radians(GO(t));f=1120.;tg=np.array([GTX(t),GTY(t),0]);fw=-np.array([math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)]);cam=tg-fw*d;rt=np.cross(fw,[0,0,1]);rt/=np.linalg.norm(rt);up=np.cross(rt,fw);c,s=math.cos(ro),math.sin(ro);rt,up=rt*c+up*s,-rt*s+up*c
    A=np.array([*cam,*rt,*up,*fw,f,540,GCY(t)],np.float32);GV.view(P_(im),W,H,P_(A),_ptr,_sz,8,F(k*1.12));sk=k*cl((9-d)/5)
    if sk>0:GV.stars(P_(im),W,H,P_(A),P_(GST),len(GST),F(sk))
TR_=[]
def trail(c,t):
    """지나온 길에 남는 옅은 별가루: 점만 한 뱁뱁이를 눈으로 따라가게"""
    k=key(t,(32.6,0),(34,1),(39.6,1),(40.6,0))
    if k<=0:return
    for n in range(90):
        e=n*.030;tt=t-e
        if tt<32.2:break
        i=int((tt-T0)*240);q=(n*.618+int(tt*33)*.37)%1;a=(1-e/2.7)**1.8*k;c.arc(X_[i]+(q-.5)*11*e,Y_[i]+(((q*7)%1)-.5)*13*e,max(.5,3.0*(1-e/2.9)),0,7);c.set_source_rgba(1,.95,.84,.80*a);c.fill()
def moons(im,t,front):
    """갈릴레이 위성 넷: 크기와 떨어진 거리의 비가 실제와 같다(목성 반지름의 5.9·9.4·15·26배)"""
    r=math.exp(JR(t));a=math.radians(-7)
    for dst,rad,ph,w,col in((5.9,.0261,.6,.30,(228,206,120)),(9.4,.0223,2.6,.15,(214,204,190)),(15.,.0377,3.75,.075,(168,156,142)),(26.4,.0345,-.45,.032,(120,110,100))):
        th=ph+w*(t+2.5);x,z=dst*math.cos(th),dst*math.sin(th)
        if (z>0)!=front:continue
        y=-z*.055;X=Jx(t)+r*(x*math.cos(a)-y*math.sin(a));Y=Jy(t)-r*(x*math.sin(a)+y*math.cos(a));R_=max(.9,r*rad*(1+z/200))
        if -40<X<W+40 and -40<Y<H+40:
            u_=np.arange(int(-R_-2),int(R_+3));x0,y0=int(X),int(Y)
            if x0+u_[0]<0 or y0+u_[0]<0 or x0+u_[-1]>=W or y0+u_[-1]>=H:continue
            q,p=np.meshgrid(u_-(X-x0),u_-(Y-y0));dd=np.hypot(q,p);cv_=np.clip(R_-dd+.5,0,1);nz=np.sqrt(np.clip(1-(dd/R_)**2,0,1));li=np.clip((-.50*q/R_-.40*p/R_+.77*nz)*1.15,.02,1);v_=im[y0+u_[0]:y0+u_[-1]+1,x0+u_[0]:x0+u_[-1]+1];v_*=(1-cv_)[...,None].astype(np.float32);v_+=((cv_*li)[...,None]*np.array(col)*min(1,.5+r/200)).astype(np.float32)
def mars_air(im,x,y,r):
    """화성의 얇은 대기: 가장자리에 옅은 먼지빛"""
    if r<20:return
    m=int(r*1.05)+3;x0,y0,x1,y1=max(0,int(x-m)),max(0,int(y-m)),min(W,int(x+m)),min(H,int(y+m))
    if x1<=x0 or y1<=y0:return
    v_,u_=np.mgrid[y0:y1,x0:x1].astype(np.float32);d=np.hypot(u_-x,v_-y);li=np.clip(.35-.62*(u_-x)/r-.55*(v_-y)/r,0,1);k=np.exp(-np.clip(d-r,0,None)/(r*.011))*(d>r-2)*li*.62;im[y0:y1,x0:x1]+=(k*255)[...,None]*np.float32([.92,.66,.52])
def urings(im,x,y,r,front):
    """천왕성은 옆으로 누워 돈다. 가늘고 어두운 고리가 세로로 선다"""
    if r<10:return
    def fn(c):
        c.translate(x,y);c.rotate(math.radians(8))
        for q,w,a in((1.64,.006,.16),(1.75,.006,.16),(1.86,.007,.18),(2.0,.016,.46)):
            n=np.linspace(0,math.pi,80)+(0 if front else math.pi);X=q*r*.24*np.sin(n);Y=q*r*np.cos(n);c.new_path();go(c,np.c_[X,Y]);c.set_line_width(max(.7,w*r));c.set_source_rgba(.70,.76,.80,a*min(1,r/40));c.stroke()
    over_bird(im,fn)
# ── 태양 ── 지구에서 본 태양의 지름은 0.53도(이 화면에서 약 10픽셀). 우주에서는 하얗다
def _bloom(n=1500):
    v_,u_=np.mgrid[0:n,0:n].astype(np.float32)-n/2+.5;d=np.hypot(u_,v_)+.01;b=1.9*np.exp(-(d/6.2)**3)+.95*np.exp(-d/13)+.34*np.exp(-d/52)+.135*np.exp(-d/190)*(1-np.clip(d/(n/2),0,1))**.5;a=np.arctan2(v_,u_)
    s=sum(np.exp(-(np.abs(np.sin(a-q))*d/1.5)**1.1)*np.exp(-d/l)*w for q,l,w in((.32,150,.50),(.32+1.047,105,.34),(.32+2.094,125,.40)));return np.clip(b+s,0,None)[...,None]*np.clip(1-d/(n/2),0,1)[...,None]**.3
BLM=_bloom()
def put_bloom(im,x,y,sc,k,col):
    n=int(1500*sc);x0,y0=x-n/2,y-n/2;a0,b0,a1,b1=max(0,int(x0)),max(0,int(y0)),min(W,int(x0+n)),min(H,int(y0+n))
    if a1-a0<2 or b1-b0<2 or k<=0:return
    q=cv2.warpAffine(BLM[...,0],np.float32([[sc,0,x0-a0],[0,sc,y0-b0]]),(a1-a0,b1-b0),flags=cv2.INTER_LINEAR);im[b0:b1,a0:a1]+=(q*k*255)[...,None]*np.float32(col)
sunrise=lambda t:(0,0,0.,0.,SUN)      # 지구 뒤에서 떠오르는 태양은 뺐다(사용자 2026-12-26: 너무 무서운 느낌). 그 판은 voyage4.py
# ── 해왕성 너머에서 돌아본 태양계 ── 궤도 크기의 비는 실제와 같다(천문단위). 궤도 선은 알아보기 쉽게 그린 것이고 실제로는 보이지 않는다
PAN=pch((T0,0),(15.0,0),(17.35,1),(21.0,1),(23.3,0),(57,0));_pk=gaussian_filter1d(np.array([PAN(q) for q in np.arange(T0,57,1/60)]),14);PAN=lambda t:float(np.interp(t,np.arange(T0,T0+len(_pk)/60-1e-9,1/60)[:len(_pk)],_pk))
SD=pch((15,math.log(33.5)),(17.4,math.log(37)),(19.6,math.log(52)),(21.4,math.log(78)),(23.6,math.log(230)))
PLN=((.39,2.2,(.80,.74,.68),.40),(.72,4.4,(1.,.95,.80),.75),(1.0,.55,(.42,.70,1.),.95),(1.52,3.3,(1.,.55,.36),.60),(5.2,2.55,(1.,.86,.70),1.),(9.54,5.35,(1.,.88,.62),.90),(19.2,3.75,(.64,.96,1.),.70),(30.1,5.95,(.46,.68,1.),.75))
def solar(im,t,P):
    d=math.exp(SD(t));el=math.radians(23);ro=math.radians(-14);k=sm(cl((t-15.4)/1.3))*(1-sm(cl((t-21.6)/1.6)));cx,cy=530-1500*(1-P),720;f=1104.
    if k<=0:return
    def pj(X,Y):                                                           # 황도면 위의 점(천문단위) → 화면
        z=d+Y*math.cos(el);x=f*X/z;y=-f*(Y*math.sin(el))/z;return cx+x*math.cos(ro)-y*math.sin(ro),cy+x*math.sin(ro)+y*math.cos(ro),z
    q=f/d;v_=((xx-cx)*math.cos(ro)+(yy-cy)*math.sin(ro))/(q*5.2),(-(xx-cx)*math.sin(ro)+(yy-cy)*math.cos(ro))/(q*1.5);im+=(np.exp(-np.sqrt(v_[0]**2+v_[1]**2)*1.25)*k*84)[...,None]*np.float32([1.,.90,.76])      # 황도광: 행성들이 도는 면에 깔린 먼지빛
    def fn(c):
        for a,ph,col,b in PLN:
            n=140;fade=k*cl((f*a/d-9)/14)
            if fade<=0:continue
            A=ph-np.linspace(0,2*math.pi*.93,n);S_=[pj(a*math.cos(w),a*math.sin(w)) for w in A]
            for i in range(n-1):
                e=(1-i/n)**1.35;(x0,y0,z0),(x1,y1,z1)=S_[i],S_[i+1]
                if min(z0,z1)<d*.12:continue
                c.move_to(x0,y0);c.line_to(x1,y1);c.set_line_width(2.0);c.set_line_cap(0);c.set_source_rgba(*[.35+.65*w for w in col],(.12+.62*e)*fade);c.stroke()
            c.set_line_cap(1)
    over_bird(im,fn)
    for a,ph,col,b in PLN:
        x,y,z=pj(a*math.cos(ph),a*math.sin(ph))
        if z>d*.12:r=cl(3.3*b*(45/d)**.5,1.5,4.2)*(1+.30*(a>4))*(1+.12*math.sin(t*3+a));glow(im,x,y,r,col,k*b*1.0*cl((f*a/d-3)/5));glow(im,x,y,r*4.6,col,k*b*.34*cl((f*a/d-3)/9))
    put_bloom(im,cx,cy,cl(.60*(45/d)**.4,.22,.7),k*1.15,(1.,.97,.92))
def oball(im,ob,tilt,kind,name,x,y,r,*a):
    """빠른 자전으로 납작해진 행성: 목성 0.935, 토성 0.90"""
    m=int(r*1.12)+4;x0,y0,x1,y1=max(0,int(x-m)),max(0,int(y-m)),min(W,int(x+m)),min(H,int(y+m))
    if r<4 or x1<=x0 or y1<=y0:return ball(im,kind,name,x,y,r,*a)
    c,s=math.cos(tilt),math.sin(tilt);Q=np.array([[c,-s],[s,c]]);S_=Q@np.diag([1,ob])@Q.T;o=np.array([x,y]);tmp=np.zeros((H,W,3),np.float32);ball(tmp,kind,name,x,y,r,*a)
    M=np.float32(np.c_[S_,o-S_@o]);M[:,2]=o+S_@(np.array([x0,y0])-o)-0;A=np.c_[S_,o-S_@o];A[:,2]-=[x0,y0];b=cv2.warpAffine(tmp,np.float32(A),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
    v_,u_=np.mgrid[y0:y1,x0:x1].astype(np.float32);p,q=(u_-x)*c+(v_-y)*s,-(u_-x)*s+(v_-y)*c;w=np.clip((1-np.hypot(p/r,q/(r*ob)))*r*ob+.2,0,1)[...,None].astype(np.float32);z=im[y0:y1,x0:x1];z*=1-w;z+=b*w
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
def over_bird(im,fn,sh=1.):
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);fn(c);B=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4);x,y,w,h=cv2.boundingRect(B[...,3])
    if w:v=im[y:y+h,x:x+w];b=B[y:y+h,x:x+w].astype(np.float32);v*=1-b[...,3:]/255;v+=b[...,2::-1]*np.float32([sh**.55,sh,sh**1.05])
ZB=np.zeros((H,W,4),np.uint8)
def blanket(b,G,wall):
    par=np.array([950-11*b,760,G,540,330,0,wall,540,800,0,540,800,1,0,0,8,.95,0],np.float32);o=np.empty((H,W,3),np.uint8);LIB.compose(P_(o),W,H,P_(par),P_(ZB),P_(DZ),P_(RA),P_(RB),NT,P_(ZERO),P_(np.zeros((H,W),np.float32)),0);return o
CRM=lambda b:np.clip(760-np.hypot(xx-540,yy-(950-11*b+760))+.5,0,1)[...,None]
SUN=nrm(-.55,.62,.56)
LINES=[(-19.3,-15.5,'여기는, 지구입니다.'),(-11.1,-8.1,'달을 지나,'),(-1.1,1.6,'목성을 지나,'),(2.4,8.2,'한참을 더 가서, 토성을 지나,'),(32.9,35.8,'커다란 우리 은하를 건너,'),(36.3,38.8,'우주는 이렇게 넓은데,'),(39.1,43.4,'우리는 무슨 고민을 하며 사는 걸까요?'),(44.4,48.8,'더 멀리까지 가 봤는데,'),(51.9,55.4,'이불 속이, 제일 좋았습니다.')]
DIST=[]      # 거리 글자는 넣지 않는다(사용자 2026-12-26: 전달하는 메시지보다 영상미가 핵심). 구름·고리 구간은 글자도 말도 없다
_mk={}
def mask2(s):
    if s not in _mk:m=mask(s,1,540,'mm');q=cv2.warpAffine(m,np.float32([[.74,0,540*.26],[0,.74,m.shape[0]/2*.26]]),(m.shape[1],m.shape[0]),flags=cv2.INTER_AREA);_mk[s]=q
    return _mk[s]
def lay2(im,m,y,rgb,k):
    v=im[y-50:y+50].astype(np.float32);sh=cv2.GaussianBlur(m,(0,0),7).astype(np.float32)/255;v*=1-(np.clip(sh*1.1,0,.62)*k)[...,None];a=(m.astype(np.float32)*k/255)[...,None];im[y-50:y+50]=(v*(1-a)+np.array(rgb,np.float32)*a).astype(np.uint8)
def frame(t):
    i=min(_N-1,round((t-T0)*240));u=uo(t);uu=t+20;P=PAN(t);sk=sunrise(t);im=np.empty((H,W,3),np.float32);tb=t if t<55.35 else t-SEC;z,o=ZO(tb),SKY(tb);dip=cl((55.35-t)/.7) if t<55.35 else cl((t-55.35)/.6);dip=1 if t<54 else sm(dip)      # 끝에서 별이 한 번 꺼졌다 켜지며 처음 하늘로 돌아간다
    home=sm(cl((t-50.45)/.75))
    PX=1500*(P+sk[3]);st=[tilew(L,1.0+.30*k*(z-1)*2+(z-1),tb*3*(k+1)-PX,-o*(.25+.35*k)) for k,L in enumerate(ST)];sky=cv2.add(cv2.add(st[0],cv2.convertScaleAbs(st[1],alpha=.90+.10*math.sin(t*2.1))),cv2.convertScaleAbs(st[2],alpha=.88+.12*math.sin(t*1.6+1)))
    dp=(1-.94*sk[2])*key(t,(1.4,1),(2.8,1.9),(5.2,1.9),(6.4,1),(8.6,1),(10.4,1.7),(22.6,1.7),(24,1),(DEEP-.2,1),(DEEP+1.4,.35),(44,.18),(HOME,.12),(51.2,.65),(55.2,.6),(55.4,1))*dip;nb=(1-.93*sk[2])*key(t,(-20,.42),(-16,.55),(-7,.80),(1,.80),(5,.62),(15,.50),(18,.24),(21,.24),(22.8,.42),(24.4,.12),(33,.10),(40,.30),(42,.42),(45,.25),(51.2,.55),(55.2,.42))*dip;q=1.30+.10*(z-1)+.0015*tb;NB=cv2.warpAffine(NEB,np.float32([[q,0,540*(1-q)+20*math.sin(tb*.12)+PX*.8],[0,q,960*(1-q)-240+.27*o*(1 if o<1780 else 1)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);cv2.addWeighted(sky,dp,NB,nb,0,dtype=cv2.CV_32F,dst=im);im+=np.array([2,3,8],np.float32)
    if 22.95<t<33.1:nebula(im,t)
    if t>32 and t<51:galaxy(im,t,sm(cl((t-32.0)/1.5))*(1-home))
    if DEEP-.6<t<51:
        Z=math.exp(GZ(t));k0=cl((t-DEEP+.6)/.5)*(1-home)*(1-.45*sm(cl((t-45.6)/2.4)));zc=Z
        for x,y,d,sz,n,b in GP:
            f=Z*(.55+.75*d);X=540+x*f;Y=700+y*f*.9
            if -120<X<W+120 and -120<Y<H+120:s=sz*(.35+Z*.9)*(.6+.6*d);add_sprite(im,GS[n],X,Y,cl(s,3,420),k0*b*(1 if s>7 else .8))
    wb=key(t,(43.5,0),(47.2,1.12),(HOME+.05,1.12),(51,0))
    if wb>.01:q=1.75-.85*sm(cl((t-43.5)/7.0));a=TX['web'];M=np.float32([[q,0,540-q*1024],[0,q,700-q*1024]]);cv2.accumulateWeighted;im+=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)*np.float32(wb)
    bird_=lambda:over_bird(im,lambda c:(trail(c,t),grains(c,t),draw_bird(c,i)),1-.27*sk[2])
    earth=lambda b=0,x=None:ball(im,0,'earth',E_x(t),E_y(t)-11*b,math.exp(E_r(t)),rotm(24-6*cl(u/5),129+uu*1.6*(1 if uu<9 else 1),-6),sk[4],1.04,.012,.06+uu*.0011)
    if uu<2.2:bird_();earth(breath(t)*(1-sm(cl((uu-1.5)/.4))));return end(im,t)
    if u<37:
        def dot(x,y,r,col,a,z):                                              # 멀리서는 별처럼 반짝이는 점, 가까워지면 둥근 행성
            k=sm(cl((u-a)/1.1))*cl((z-u)/.7)*cl((9-r)/5)
            if k>0:glow(im,x,y,1.5+r*.35,col,k)
        if u<13.7:earth()
        if 2.6<u<15.4:q=(Mx(t),My(t),math.exp(MR(t)));h=sm(cl((u-11)/2));dot(*q,(.92,.92,.95),2.6,15.4);ball(im,1,'moon',*q,rotm(52-(u-7)*1.0,30+(u-7)*1.4,12),nrm(-.72+.17*h,.60-.15*h,.34+.36*h),1.05,.012)
        if 10.9<u<18.5:q=(Ax(t),Ay(t),math.exp(AR(t)));dot(*q,(1,.62,.40),10.9,99);mars_air(im,*q);ball(im,2,'mars',*q,rotm(33+3*sm(cl((u-13)/4)),-70+(u-14)*4,-14),nrm(-.55,.50,.67),1.10,.012)
        if 14.2<u<22.6:q=(Jx(t),Jy(t),math.exp(JR(t)));dot(*q,(1,.90,.76),14.2,99);moons(im,t,False);oball(im,.935,math.radians(-7),2,'jup',*q,rotm(3,20+(u-16.8)*5,7),nrm(-.50,.40,.77),1.02,.015);moons(im,t,True)
        if 20.4<u<31:
            r=math.exp(SR_(t));L=nrm(-.55,.42,.72);a=(Sx(t),Sy(t),r);rg=np.array([1,0,math.sqrt(1-SB*SB),SB],np.float32);dot(*a,(1,.90,.68),20.4,31)
            if r>3:V.ring(P_(im),W,H,F(a[0]),F(a[1]),F(r),F(TL),F(SB),P_(L),F(1.05),-1);oball(im,.90,-TL,3,'sat',*a,rotm(21.1,t*7,17.2),L,1.04,.015,0,rg);V.ring(P_(im),W,H,F(a[0]),F(a[1]),F(r),F(TL),F(SB),P_(L),F(1.05),1)
        if 28.2<u<34:q=(Ux(t),Uy(t),math.exp(UR(t)));dot(*q,(.72,.96,1),28.2,99);urings(im,*q,False);ball(im,2,'ura',*q,rotm(8,(u-28)*4,82),nrm(-.45,.40,.80),.98,.012);urings(im,*q,True)
        if 30.4<u<36.2:q=(Nx(t),Ny(t),math.exp(NR(t)));dot(*q,(.60,.80,1),30.4,99);ball(im,2,'nep',*q,rotm(12,-30+(u-31)*8,28),nrm(-.62,.40,.68),.98,.012)
    if 15.2<t<23.8:solar(im,t,P)
    if t<50.9:bird_();return end(im,t)
    b=breath(t)+(1.6*math.exp(-(t-LAND)*5)*-math.cos((t-LAND)*17) if t>LAND else 0);up=key(t,(50.9,760),(51.28,0));gw=cl((t-51)/.5)*(1-sm(cl((t-54.7)/1.1)))
    im+=(np.exp(-((xx-540)/430)**2-((yy-800)/400)**2)*.55*gw)[...,None]*np.array([42,54,86],np.float32);bird_()
    if up>1:m=np.roll(CRM(b),int(up),0);m[:int(up)]=0;q=np.roll(blanket(b,.95,0).astype(np.float32),int(up),0)
    else:m,q=CRM(b),blanket(b,.95,0).astype(np.float32)
    im*=1-m;im+=q*m;k=sm(cl((t-54.3)/1.45))
    if k>0:
        e=im.copy();ball(e,0,'earth',540,1710-11*breath(t),760,rotm(24,129+(t-56)*1.6,-6),SUN,1.04,.015,.06+(t-56)*.0011);im*=1-k;im+=e*np.float32(k)
    return end(im,t)
def end(im,t):
    o=np.empty((H,W,3),np.uint8);V.finish(P_(o),P_(im),P_(ZB),P_(NOISE),W,H,(round(t*60)*7919*13)%(W*H-W),F(1))
    for a,z,x in LINES:
        k=cl((t-a)/.35)*cl((z-t)/.45)
        if k>0:lay2(o,mask(x,1,540,'mm'),262,(222,227,236),k)
    for a,z,x in DIST:
        k=cl((t-a)/.5)*cl((z-t)/.45)
        if k>0:lay2(o,mask2(x),1430,(222,227,236),k*.92)
    lay2(o,mask('@baepbaep_official',0,40,'lm'),1510,(128,134,148),1);return o
SR.draw=frame
def part(a):
    i0,i1,fn=a
    if os.path.exists(fn):return
    fo,fn=fn,'tmp'+fn;p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-threads','1',fn],stdin=subprocess.PIPE)
    for i in range(i0,i1):p.stdin.write(frame(i/60+T0).tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(fn,fo)
if __name__=='__main__' and 'video' in sys.argv:
    from multiprocessing import Pool
    N=round(SEC*60);E=np.linspace(0,N,39).astype(int)
    with Pool(2) as q:q.map(part,[(a,b,f'_v5_{i}.mp4') for i,(a,b) in enumerate(zip(E,E[1:]))],1)
    open('_v5.txt','w').write(''.join(f"file '_v5_{i}.mp4'\n" for i in range(38)));subprocess.run('ffmpeg -y -loglevel error -f concat -i _v5.txt -i voyage5.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart voyage5.mp4',shell=True,check=True)
elif __name__=='__main__' and len(sys.argv)>1:sheet([float(q) for q in sys.argv[2].split(',')],sys.argv[1])
