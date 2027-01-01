"""마지막 장면(69 문서 8판): 진짜 같은 금은보화. Blender로 뽑은 그림(r3/)을 빛마다 섞어 빛이 훑고 지나가게 하고, 보물이 솟구치고, 하트·네잎클로버·별 보석이 떠오른다"""
import math,functools,os,numpy as np,cv2,cairocffi as C
from PIL import Image,ImageDraw
from tone import rd,tone
import hae as A
K,cl,sm,qn=A.K,A.cl,A.sm,A.qn;W,H=1080,1920;R='r3/';Z2=.74;FY=1001
LO,LE,T0=A.LO,A.LE,(A.CE+A.LO)/2;BU=LO+.55
# ── 산 ──
@functools.lru_cache(None)
def pile():
    Y=760;a=rd(R+'L_base.exr')[Y:];L=[a[...,:3]]+[rd(R+f'L_s{i}.exr')[Y:][...,:3] for i in range(4)];al=a[...,3:];return Y,[np.minimum(x,40).astype(np.float32) for x in L],al.astype(np.float32)
def sweep(t):
    """네 줄기 빛이 왼쪽에서 오른쪽으로, 다시 왼쪽으로"""
    p=1.5-1.9*math.cos((t-LO-.3)*1.75);return [1.]+[.22+1.75*math.exp(-((p-i)/.62)**2) for i in range(4)]
def rise(t):return 560*(1-cl((t-LO+.15)/(LE+.25-LO)))**3
def glowof(x):return np.maximum(x-1.25,0)
@functools.lru_cache(None)
def spots():
    """가장 밝게 빛나는 자리들. 여기서 별빛이 튄다"""
    Y,L,al=pile();o=[];g=np.random.default_rng(8)
    for i,x in enumerate(L):
        m=cv2.GaussianBlur(x.max(-1)*al[...,0],(0,0),2.2)
        for _ in range(16 if i else 10):
            y,q=np.unravel_index(m.argmax(),m.shape);o.append((q,y+Y,i,g.uniform(0,6.28),g.uniform(.75,1.35)));m[max(0,y-46):y+46,max(0,q-46):q+46]=0
    return o
@functools.lru_cache(None)
def flare(r):
    """네 갈래 별빛 + 번짐"""
    n=int(r*2+1);y,x=np.mgrid[-r:r+1,-r:r+1]/r;d=np.hypot(x,y);a=np.exp(-np.abs(x)*26)*np.clip(1-np.abs(y),0,1)**2.2+np.exp(-np.abs(y)*26)*np.clip(1-np.abs(x),0,1)**2.2;u,v=(x+y)*.707,(x-y)*.707;b=(np.exp(-np.abs(u)*34)*np.clip(1-np.abs(v)*2.1,0,1)**2+np.exp(-np.abs(v)*34)*np.clip(1-np.abs(u)*2.1,0,1)**2)*.45;return ((a+b+np.exp(-d*9)*.9)*np.clip(1-d,0,1)**.5).astype(np.float32)
def addf(F,x,y,r,k,col=(1.,.93,.76)):
    r=int(r)
    if r<4 or k<.02:return
    f=flare(r//4*4+4);r=f.shape[0]//2;x,y=int(round(x)),int(round(y));x0,x1,y0,y1=max(0,x-r),min(W,x+r+1),max(0,y-r),min(H,y+r+1)
    if x0<x1 and y0<y1:F[y0:y1,x0:x1]+=f[y0-y+r:y1-y+r,x0-x+r:x1-x+r,None]*np.array(col,np.float32)*k
# ── 3D로 돌린 보석과 동전 ──
@functools.lru_cache(None)
def spr(n):
    o=[];i=0
    while os.path.exists(R+f'{n}_{i:02d}.exr'):
        a=rd(R+f'{n}_{i:02d}.exr');al=np.clip(a[...,3:],0,1);x=a[...,:3]/np.maximum(al,1e-3);o.append(np.concatenate([tone(x,1.55)*al,al,np.minimum(glowof(a[...,:3]*1.55),12)],-1).astype(np.float32));i+=1
    return o
def sprite(F,G,n,ph,x,y,r,deg=0,blur=0,wrap=True,k=1.):
    """ph: 몇 번째 장(소수는 앞뒤 장을 섞는다). r: 화면에서 반지름"""
    if r<1.5:return
    S=spr(n);N=len(S);i=int(math.floor(ph));u=ph-i;im=S[i%N]*(1-u)+S[(i+1)%N if wrap else min(i+1,N-1)]*u;h=im.shape[0];z=2*r/h;m=int(r*1.02+3*blur)+2;x0,y0=int(math.floor(x))-m,int(math.floor(y))-m
    if x0>=W or y0>=H or x0+2*m<=0 or y0+2*m<=0:return
    M=cv2.getRotationMatrix2D((h/2,h/2),deg,z);M[:,2]+=(x-x0-h/2,y-y0-h/2);a=im if z>.6 else cv2.GaussianBlur(im,(0,0),min(14,.35/z))
    q=np.dstack([cv2.warpAffine(a[...,:4],M,(2*m,2*m),flags=cv2.INTER_LINEAR),cv2.warpAffine(a[...,4:],M,(2*m,2*m),flags=cv2.INTER_LINEAR)])
    if blur>.4:q=np.dstack([cv2.GaussianBlur(q[...,:4],(0,0),blur),cv2.GaussianBlur(q[...,4:],(0,0),blur)])
    X0,X1,Y0,Y1=max(0,x0),min(W,x0+2*m),max(0,y0),min(H,y0+2*m);q=q[Y0-y0:Y1-y0,X0-x0:X1-x0]*k;s=(slice(Y0,Y1),slice(X0,X1));F[s]=F[s]*(1-q[...,3:4])+q[...,:3];G[s]=G[s]*(1-q[...,3:4])+q[...,4:]
# ── 배경: 깊은 금빛 ──
yy,xx=np.mgrid[:H,:W].astype(np.float32);_d=np.hypot((xx-540)/1.0,(yy-690)/1.25)
def _ramp(d,S):
    X=[s[0] for s in S];return np.stack([np.interp(d,X,[s[1][i] for s in S]) for i in range(3)],-1).astype(np.float32)
BG=_ramp(_d,((0,(1.,.90,.62)),(260,(.99,.77,.38)),(480,(.84,.50,.17)),(760,(.50,.22,.09)),(1100,(.20,.07,.05)),(1500,(.10,.03,.03))));_an=np.arctan2(yy-690,xx-540)
_sh=sum(np.cos(_an*k+p)*w for k,p,w in((9,.4,.5),(14,2.,.35),(23,1.,.3)));_g=np.random.default_rng(5)
DUST=[(_g.uniform(0,W),_g.uniform(0,H),_g.uniform(6,30),_g.uniform(.2,1),_g.uniform(0,6.28),_g.uniform(1.5,7)) for _ in range(90)]
_an2=(_an+math.pi)/(2*math.pi)*4096;_tab=sum(np.cos(np.linspace(0,2*math.pi,4097)*k+p)*w for k,p,w in((9,.4,.5),(13,2.,.35),(22,1.,.3)))
def rays(t):
    a=np.interp((_an2+t*26)%4096,np.arange(4097),_tab);b=np.interp((_an2-t*19)%4096,np.arange(4097),_tab);return (np.clip(a*b*1.3+.25*a,0,1)*np.clip(1-_d/1350,0,1)**1.1*np.clip(_d/240,0,1)).astype(np.float32)
# ── 솟구치는 보물: 중력 그대로. 앞으로 튀는 것은 커지며 화면 밖으로 나간다 ──
GR=2100.;_g=np.random.default_rng(31);BUR=[]
for i in range(78):
    fr=i%3==0;v=_g.uniform(1150,2050);a=_g.uniform(-.62,.62) if not fr else (1 if i%2 else -1)*_g.uniform(.34,.85);BUR.append((BU+_g.uniform(0,.85)**1.3,540+(_g.uniform(-170,170) if not fr else (1 if i%2 else -1)*_g.uniform(190,330)),v*math.sin(a)*.85,-v*math.cos(a)*(.9 if fr else 1),['coin','coin','scoin' if os.path.exists(R+'scoin_00.exr') else 'coin','ruby','coin','emer','coin','diam'][i%8],_g.uniform(34,58)*(1 if i%8 in(0,1,2,4,6) else .72),_g.uniform(14,34)*(1 if i%2 else -1),_g.uniform(0,24),_g.uniform(0,360),_g.uniform(-160,160),fr,_g.uniform(.25,.85)))
for i in range(110):                                                            # 재물 10배: 더 크게 한 번 더
    fr=i%3==0;v=_g.uniform(1250,2250);a=_g.uniform(-.70,.70) if not fr else (1 if i%2 else -1)*_g.uniform(.34,.85);BUR.append((A.CT_[3]+.02+_g.uniform(0,.95)**1.3,540+(_g.uniform(-190,190) if not fr else (1 if i%2 else -1)*_g.uniform(190,330)),v*math.sin(a)*.85,-v*math.cos(a)*(.9 if fr else 1),['coin','coin','coin','ruby','coin','emer','coin','diam'][i%8],_g.uniform(36,62)*(1 if i%8 in(0,1,2,4,6) else .72),_g.uniform(14,34)*(1 if i%2 else -1),_g.uniform(0,24),_g.uniform(0,360),_g.uniform(-160,160),fr,_g.uniform(.25,.85)))
def burst(F,G,t,front):
    for t0,x,vx,vy,n,r,w,p0,d0,dw,fr,vz in BUR:
        e=t-t0
        if fr!=front or e<=0:continue
        z=1/max(.25,1-vz*e*.62) if fr else 1.;X=540+(x+vx*e-540)*z;Y=FY+20+rise(t)*.6+(vy*e+.5*GR*e*e)*z
        if Y>H+260 or (not fr and Y>FY+150 and vy+GR*e>0):continue
        N=len(spr(n));s=min(1,e/.10);sp=math.hypot(vx,vy+GR*e);sprite(F,G,n,(p0+w*e)%N,X,Y,r*z*s*1.08,d0+dw*e,min(7,.0006*sp*z+max(0,z-1.5)*3.2))
# ── 하늘의 보석: 사랑, 행운, 성공 ──
SKY=[('heart',176,428,168,0,-7),('clover',540,146,140,.20,4),('star',904,428,168,.40,8)];ROW=dict(heart=(142,0),talk=(404,1),clover=(666,2),star=(930,3));LAB=[('좋아요','사랑 2배'),('댓글','소원 3배'),('저장','행운 77배'),(A.FOL,'재물 100배')];SM=[('star',318,236,46,.62,-12),('heart',764,236,44,.70,12),('clover',82,700,50,.78,-14),('clover',1000,706,50,.86,14),('heart',984,172,36,.94,16),('star',92,176,38,1.0,-10)]
def back(u,s=1.5):u-=1;return 1+(s+1)*u**3+s*u*u
def sky(F,G,t):
    if t>A.T7-.05:SK_=SKY+[('talk',540,760,10,A.T7-A.SK0-.55,0)]
    else:SK_=SKY
    for big,L in((0,SM),(1,SK_)):
        for i,(n,x,y,r,d,tl) in enumerate(L):
            e=t-A.SK0-d
            if e<=0:continue
            u=cl(e/.95);m=back(u) if u<1 else 1.;q=math.sin(math.pi*cl(u));X=540+(x-540)*m;Y=800+(y-800)*m-70*q*(1-u);N=len(spr(n));am=.5+.5*math.cos(e*1.55+i*1.2+(0 if big else 1.))*(1 if e>.0 else 0);ph=(am*.94+.03)*(N-1);b=7*math.sin(e*1.7+i*1.4)
            if t>A.T7:                                                         # 보석이 한 줄로 모여 버튼이 된다
                if big:
                    rx,ix=ROW[n];v=cl((t-A.T7-.07*ix)/.62);mv=back(v,1.3);X+=(rx-X)*mv;Y+=(160-Y)*mv-60*math.sin(math.pi*v)*(1-v);r+=(100-r)*sm(v);d_=t-A.CT_[ix];r*=1+(.26*math.exp(-d_*5.5)*math.cos(d_*15) if d_>0 else 0)
                    if d_>0:addf(G,X,Y,330*min(1,d_/.1),2.*math.exp(-d_*3.))
                else:r*=1-sm(cl((t-A.T7)/.3))
                if r<2:continue
            sprite(F,G,n,ph,X,Y+b*cl(e),r*sm(cl(e/.42)),-tl+3*math.sin(e*1.3+i),0 if big else 1.1,False)
            if u<1:
                for k in range(10):                                            # 지나간 자리에 금가루
                    v=cl(u-.035*k)
                    if v>0:mm=back(v);addf(G,540+(x-540)*mm+9*math.sin(k*7+e*20),800+(y-800)*mm-70*math.sin(math.pi*v)*(1-v)+9*math.cos(k*5),(20-k)*(1.5 if big else .8),.9*(1-u)*(1-k/10))
def lay(F,fn,G=None,a=1.):
    """뱁뱁이와 양(그림)을 얹는다"""
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);fn(c);s.flush();q=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4).astype(np.float32)/255;F*=1-q[...,3:]*a;F+=q[...,2::-1]*a
    if G is not None:G*=1-q[...,3:]
def fit(c,o):c.translate(540,FY+o);c.scale(Z2,Z2);c.translate(-540,-1426)
def text(c,t):
    c.save();A.words(c,t);c.restore()
@functools.lru_cache(None)
def cap(i):
    s=A.tx(i)[0];a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)[...,3].astype(np.float32)/255;return a,np.clip(cv2.GaussianBlur(a,(0,0),9)*1.5,0,1)
@functools.lru_cache(None)
def label(i):
    o=[]
    for s,z,yy_ in((LAB[i][0],40,34),(LAB[i][1],53,94)):im=Image.new('L',(300,150));ImageDraw.Draw(im).text((150,yy_),s,font=A.FS_(z,'Bold' if z<50 else 'Black'),fill=255,anchor='mm');o.append(np.array(im).astype(np.float32)/255)
    return o
def labels(F,t):
    for i,q in enumerate(A.CT_):
        e=t-q
        if e<=0:continue
        z=sm(cl(e/.14))*(1+.28*math.exp(-e*8)*math.cos(e*20));M=cv2.getRotationMatrix2D((150,80),0,max(.05,z));p,b=[cv2.warpAffine(q_,M,(300,150)) for q_ in label(i)];a=np.maximum(p,b);s=np.clip(cv2.GaussianBlur(a,(0,0),8)*1.9+cv2.dilate(a,np.ones((7,7)))*.5,0,.90);x=[142,404,666,930][i]
        X0,X1=max(0,x-150),min(W,x+150);v=(slice(250,400),slice(X0,X1));p,b,s=[q_[:,X0-x+150:X1-x+150,None] for q_ in(p,b,s)];F[v]=F[v]*(1-s)+np.array((.28,.08,.03),np.float32)*s
        for q_,k_ in((p,(1.,.97,.88)),(b,(1.,.90,.52))):F[v]=F[v]*(1-q_)+np.array(k_,np.float32)*q_
@functools.lru_cache(None)
def x2():
    o=[]
    for s,z,xx_,yy_ in(('다 누르면',104,285,152),('×2',236,672,140)):im=Image.new('L',(900,300));ImageDraw.Draw(im).text((xx_,yy_),s,font=A.FS_(z,'Black') if z<200 else A.F_(z,'Black'),fill=255,anchor='mm');o.append(np.array(im).astype(np.float32)/255)
    return o
def times2(F,G,t):
    """다 누르면 ×2: 금은보화 위에 쾅 찍힌다"""
    e=t-A.X2
    if e<-.07:return
    z=1+1.3*(1-cl((e+.07)/.09))**2+.16*math.exp(-max(0,e)*9)*math.sin(max(0,e)*34)+.012*math.sin(e*5);M=cv2.getRotationMatrix2D((450,150),-3+1.5*math.exp(-max(0,e)*5)*math.sin(e*30),z);M[:,2]+=(90,150);k=cl((e+.07)/.06)
    p,b=[cv2.warpAffine(q_,M,(1080,600),flags=cv2.INTER_LINEAR)[...,None]*k for q_ in x2()];a=np.maximum(p,b)[...,0];s=np.clip(cv2.GaussianBlur(a,(0,0),30)*1.5+cv2.GaussianBlur(cv2.dilate(a,np.ones((21,21))),(0,0),2)*.95,0,.95)[...,None];v=slice(1010,1610)
    F[v]=F[v]*(1-s)+np.array((.26,.05,.03),np.float32)*s;g=np.linspace(1.,0.,600,dtype=np.float32)[:,None,None];c2=np.array((1.,.95,.62),np.float32)*g+np.array((1.,.70,.20),np.float32)*(1-g)
    F[v]=F[v]*(1-p)+np.array((1.,.98,.90),np.float32)*p;F[v]=F[v]*(1-b)+c2*b
def frame(t):
    o=rise(t);F=(BG*(1.+.04*math.sin(t*2.1))).copy();F+=rays(t)[...,None]*np.array((.34,.25,.12),np.float32);G=np.zeros((H,W,3),np.float32)
    for x,y,r,k,p,v in DUST:
        Y=(y-t*v*9)%(H+80)-40;X=x+18*math.sin(t*.5+p);cv2.circle(F,(int(X*8),int(Y*8)),int(r*.55*8),[float(q) for q in np.array((1.,.86,.52))*0+F[int(min(H-1,max(0,Y))),int(min(W-1,max(0,X)))]+np.array((.10,.075,.035))*k*(.6+.4*math.sin(t*2+p))],-1,cv2.LINE_AA,3)
    lit=.10*K(t,(LO,0),(LO+.6,1),(LE+.8,.35));sky(F,G,t);burst(F,G,t,False)
    def sh(c):fit(c,o);A.wool(c,t);A.AB.LW=1;A.sheep_front(c,t)
    lay(F,sh,G)
    Y,L,al=pile();w=sweep(t);h=int(round(o));v=slice(Y+h,H);n=H-Y-h
    if n>0:x=sum(l[:n]*k for l,k in zip(L,w))*1.18;a=al[:n];F[v]=F[v]*(1-a)+tone(x)*a;G[v]=G[v]*(1-a)+np.minimum(glowof(x),10)
    p=A.pose(t)
    def shd(c):
        c.save();c.translate(540,FY+o+4);c.scale(92,12)
        for k in range(8):c.arc(0,0,1-k*.1,0,7);c.set_source_rgba(.25,.08,0,.075);c.fill()
        c.restore()
    def bd(c):fit(c,o);A.brd(c,t,p)
    lay(F,shd);lay(F,bd,G);burst(F,G,t,True)
    for x,y,i,ph,r in spots():
        k=max(0,math.sin(t*(2.3+r)+ph))**7*(.35+.45*w[i])*(1 if i else .8);addf(G,x,y+o,92*r*(.45+.55*k),min(1.3,k)*1.5)
    for j,(n_,x,y,r,d,tl) in enumerate(SKY):
        e=t-A.SK0-d-.9
        if 0<e and t<A.T7:
            for m_,(dx,dy) in enumerate(((-.42,-.36),(.38,.22),(.05,-.62))):k=max(0,math.sin(e*2.2+m_*2.1+j*1.3))**8;addf(G,x+dx*r,y+dy*r,110*(.4+.6*k),1.3*k)
    if t>A.X2:addf(G,800,1230,520*min(1,(t-A.X2)/.08),1.5*math.exp(-(t-A.X2)*3.2));addf(G,905,1215,150,1.1*max(0,math.sin((t-A.X2)*3.1))**6)
    g=cv2.resize(G,(W//4,H//4),interpolation=cv2.INTER_AREA);b=sum(cv2.GaussianBlur(g,(0,0),s)*k for s,k in((1.6,.30),(6,.30),(20,.34)));l=min(1.,.8+.2*math.sin(t*3));q_=cv2.resize(b,(W,H))*l+np.minimum(G,1.3)*.5;F=1-(1-np.clip(F,0,1))*np.exp(-q_*1.15)
    for i,(a_,b_,*_) in enumerate(A.TX_):
        k=sm(cl((t-a_)/.3))*(1-sm(cl((t-b_+.25)/.25))) if a_>=A.T5 else 0
        if k>0:m,s=cap(i);F*=1-(s*.80*k)[...,None]*(1-np.array((.28,.10,.05),np.float32));F=F*(1-(m*k)[...,None])+(m*k)[...,None]*np.array((1.,.97,.88),np.float32)
    labels(F,t);times2(F,G,t)
    lay(F,lambda c:A.mark(c,t));v=1. if t<LO else 1-qn((t-LO)/(LE-LO))
    F=F*(1-v)+np.array((1.,.996,.968),np.float32)*(A.PAP.astype(np.float32)/256)*v if v>0 else F
    q=np.zeros((H,W,4),np.uint8);q[...,2::-1]=(np.clip(F,0,1)*255+.5).astype(np.uint8);return q
