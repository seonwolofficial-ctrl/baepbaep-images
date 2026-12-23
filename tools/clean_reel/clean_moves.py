"""뱁뱁이 기본 동작 모음. 32_뱁뱁이_기본_동작_사전.md 참고. python3 clean_moves.py [video] → 24종 영상
동작 함수는 모두 '그 순간의 자세(dict)'를 돌려준다. 여러 개를 mixp()로 겹쳐 쓰고 pose_draw()로 그린다.
x,y=바닥 위치(화면 px), up=뜬 높이, 나머지는 bird16 값."""
from clean_turn import *
sm=lambda k:k*k*(3-2*k)
cl=lambda v,a=0,b=1:max(a,min(b,v))
ADD=('x','y','up','yaw','rot','look','pitch','eye','eyey','flap','rise');MUL=('sq','tw')
def mixp(*A):
    o={}
    for a in A:
        for k,v in a.items():
            if k in ADD:o[k]=o.get(k,0)+v
            elif k in MUL:o[k]=o.get(k,1)*v
            elif k=='lid':o[k]=min(o.get(k,1),v)
            elif k=='ft':
                q=dict(o.get('ft',{}))
                for z,u in v.items():w=q.get(z,(0,0,0));q[z]=tuple(w[j]+u[j] for j in range(3))
                o['ft']=q
            elif k=='front':o[k]=o.get(k,False) or v
            elif k=='arms':o[k]={**o.get(k,{}),**v}
            else:o[k]=v
    return o
def pose_draw(c,p,x=0,y=0,scale=.53,spring=None):
    p=dict(p);X,Y=x+p.pop('x',0),y+p.pop('y',0)
    if spring:
        s=spring;p['sway']=p.get('sway',0)+s['sway'];p['hair']=p.get('hair',0)+s['hair'];p['sq']=s.get('sq',p.get('sq',1))
        if 'feet' in s:p['feet']=add_ft(s['feet'],p.get('ft'))
    p.pop('ft',None)
    bird16(c,X,Y,p.pop('yaw',0),scale=scale,**p)
def spring_of(fn,sec,scale=.53):
    """동작 함수 하나를 통째로 미리 계산해 꼬리·머리털·눌림을 자연스럽게 만든다. pose_draw(spring=…(t))로 넘긴다"""
    def P(t):
        p=fn(t);return p.get('x',0),p.get('y',0)-p.get('up',0)+(1-p.get('sq',1))*150,p.get('yaw',0)+p.get('look',0)*.6
    f=springs(P,sec);n=int(sec*240)+2;q=[];v=fn(0).get('sq',1)
    for i in range(n):v+=(fn(i/240).get('sq',1)-v)*.28;q.append(v)      # 눌림이 한 장 만에 바뀌지 않게
    G=steps(fn,sec,scale)
    return lambda t:{**f(t),'sq':q[min(n-1,round(t*240))],'feet':G[min(n-1,round(t*240))]}
# ── 발: 바닥을 딛고, 떼고, 옮긴다 ──────────────────
def add_ft(F_,ft):
    """계산된 발 위에 발짓(ft=dict(a=(앞뒤,위아래,발목),b=…))을 더한다. a=가까운 발"""
    if not ft:return F_
    return {k:(v[0]+ft.get(k,(0,0,0))[0],v[1]+ft.get(k,(0,0,0))[1],v[2]+ft.get(k,(0,0,0))[2],v[3]) for k,v in F_.items()}
def steps(fn,sec,scale=.53):
    """몸 동작(fn)에서 두 발의 자리를 자동으로 계산한다.
    땅에서: 딛은 발은 그 자리에 붙어 있다가, 몸이 멀어지거나 많이 돌면 한 발씩 들어 옮긴다. 가만히 있으면 어긋난 발을 살짝 고쳐 딛는다.
    공중에서: 밀어내며 뒤로 뻗고 → 오므리고 → 앞으로 내밀어 한 발씩 닿는다."""
    n=int(sec*240)+2;P=[fn(i/240) for i in range(n)];X=[p.get('x',0) for p in P];Y=[p.get('y',0) for p in P];U=[p.get('up',0) for p in P];TH=[p.get('yaw',0) for p in P]
    SG=[1 if v>=0 else -1 for v in TH];R=lambda k,v:float(lerp(abs(v),*(LEGA if k=='a' else LEGB)));O=[];fly=[u>.8 for u in U];i=0;S={};jump_no=0
    def plant(i,off=(0,0)):return {k:dict(x=X[i]+SG[i]*scale*(R(k,TH[i])+o),y=Y[i],yaw=abs(TH[i]),st=None) for k,o in zip('ab',off)}
    S=plant(0,(5,-4));last=-1.;turn='a';still=0.
    while i<n:
        if fly[i]:
            j=i
            while j<n and fly[j]:j+=1
            e=min(j,n-1);amp=min(1.15,max(U[i:e+1])/38+.15);jump_no+=1;stag=(7,-6) if jump_no%2 else (-6,7);x0,xe=X[i],X[e]
            for q in range(i,j):
                u=(q-i)/max(1,j-i);d=(xe-x0)*SG[q];dr=max(-1,min(1,d/40)) or 0;o={}
                for k,lag,sg_ in zip('ab',(0,.07),stag):
                    v=max(0,min(1,u-lag*(1 if jump_no%2 else -1)*math.sin(math.pi*u)));kk=P[q].get('kick')
                    rx=dr*key(v,(0,0),(.22,-24),(.52,-8),(.8,17),(1,0))+sg_*v;ry=key(v,(0,0),(.2,21),(.5,-9),(.8,9),(1,0));tl=key(v,(0,0),(.2,50),(.52,34),(.8,-26),(1,0))
                    if kk is not None:w=math.sin(2*math.pi*kk+(0 if k=='a' else math.pi));rx+=16*w;tl+=22*w
                    o[k]=(R(k,TH[q])+rx*amp,ry*amp,tl*amp,abs(TH[q]))
                O.append(o)
            i=j
            if i<n:S=plant(i,stag);last=i/240;still=0
            continue
        t=i/240
        if i and SG[i]!=SG[i-1] and not fly[i-1]:S['a'],S['b']=S['b'],S['a']
        vx=(X[min(n-1,i+4)]-X[max(0,i-4)])/(8/240);still=still+1/240 if abs(vx)<6 and abs(TH[i]-TH[max(0,i-1)])<.05 else 0
        busy=any(s['st'] is not None for s in S.values())
        if not busy and t-last>.02:
            er={k:max(abs(S[k]['x']-(X[i]+SG[i]*scale*R(k,TH[i])))/scale/(4 if still>.3 else 14),abs(S[k]['yaw']-abs(TH[i]))/(8 if still>.3 else 26)) for k in 'ab'}
            k=max(er,key=lambda z:er[z]+(.25 if z==turn else 0))
            if er[k]>1:s=S[k];s['st']=t;s['fr']=(s['x'],s['y'],s['yaw']);s['big']=min(1.2,.45+er[k]*(4 if still>.3 else 14)/40);turn='b' if k=='a' else 'a'
        o={}
        for k,s in S.items():
            ly=tl=0
            if s['st'] is not None:
                D=.125;u=min(1,(t-s['st'])/D);tx=X[i]+SG[i]*scale*R(k,TH[i])+vx*(D*(1-u)+.05);v=sm(u);a,b,y_=s['fr'];s['x']=a+(tx-a)*v;s['y']=b+(Y[i]-b)*v;s['yaw']=y_+(abs(TH[i])-y_)*v
                ly=-23*s['big']*math.sin(math.pi*u);tl=(38*math.sin(math.pi*min(1,u*2)) if u<.5 else -20*math.sin(math.pi*(u*2-1)))*s['big']
                if u>=1:s['st']=None;last=t
            o[k]=((s['x']-X[i])/scale*SG[i],(s['y']-Y[i])/scale+ly,tl,s['yaw'])
        O.append(o);i+=1
    return O
def tap(t,a,b,per=.36,k='a'):
    """발 까딱까딱: 뒤꿈치는 붙이고 발끝만 들었다 톡"""
    if not a<=t<b:return {}
    u=(t-a)%per/per;v=key(u,(0,0),(.42,1),(.62,1),(.76,0));return dict(ft={k:(3*v,-7*v,-40*v)})
def tiptoe(k):
    """까치발: k=0~1. 몸이 올라가고 뒤꿈치가 들린다"""
    return dict(rise=22*k,ft=dict(a=(-3*k,-13*k,30*k),b=(-3*k,-13*k,30*k)))
def scrabble(t,a,b,hz=6.5):
    """버티며 버둥버둥: 앞으로 뻗은 두 발이 번갈아 미끄러진다"""
    if not a<=t<b:return {}
    e=sm(cl((t-a)/.12));o={}
    for k,ph in(('a',0),('b',.5)):u=((t-a)*hz+ph)%1;o[k]=((24-26*u if u<.7 else 6+18*sm((u-.7)/.3))*e,-15*math.sin(math.pi*(u-.7)/.3)*e if u>=.7 else 0,-14*e if u<.7 else 20*e)
    return dict(ft=o)
def stomp(t,a,b,per=.17):
    """동동 구르기: 두 발을 번갈아 쿵쿵"""
    if not a<=t<b:return {}
    u=(t-a)/per;i=int(u);f=u-i;h=math.sin(math.pi*min(1,f*1.25));return dict(ft={'ab'[i%2]:(0,-34*h,20*h)},rot=(4 if i%2 else -4)*h,sq=1-.05*max(0,1-f*4) if i else 1)
def one_leg(t,a,b):
    """한 발로 서기: 한 발을 배 깃털 속에 넣는다"""
    k=key(t,(a,0),(a+.22,1),(b,1),(b+.2,0));return dict(ft=dict(b=(-12*k,-52*k,40*k)),rot=2.5*k+1.2*math.sin(t*3)*k)
def scratch(t,a,b):
    """발로 머리 긁기: 몸을 기울이고 발을 뺨까지 올려 바르르"""
    k=key(t,(a,0),(a+.2,1),(b,1),(b+.2,0));return dict(rot=-17*k,look=8*k,pitch=22*k,lid=1-.95*k,ft=dict(a=(46*k+10*math.sin(t*80)*k,-282*k+13*math.sin(t*80)*k,-20*k)),front=k>.3)
# ── 공통 ─────────────────────────────
def snap(t,*K):
    """새 고갯짓: 휙 바뀌고 살짝 지나쳤다 멈춘다. K=(시각,값)…"""
    v=K[0][1]
    for at,to in K[1:]:
        if t<at:break
        d=t-at;v=to if d>.24 else to+(v-to)*math.exp(-d*36)*math.cos(d*32)
    return v
def blinks(t,*A):
    v=1
    for a in A:v=min(v,key(t,(a,1),(a+.045,.04),(a+.075,.04),(a+.13,1)))
    return dict(lid=v)
def breathe(t,v=1):return dict(sq=1+.012*v*math.sin(t*4.4))
def jelly(d,a=.16,w=34,z=15):
    """눌렸다 출렁이며 돌아옴. d=닿은 뒤 지난 시간"""
    return 1 if d<0 else 1-a*math.exp(-d*z)*math.cos(d*w)
# ── 1. 시선·고개 ───────────────────────
def gaze(t,*K):
    """보는 방향: K=(시각, 좌우각도, 위아래). 눈이 0.04초 먼저, 고개가 바로 따라가고, 몸이 조금 기운다. 눈만 돌아간 채로 남지 않는다"""
    A=[(k[0],k[1]) for k in K];B=[(k[0],k[2] if len(k)>2 else 0) for k in K]
    L=[(a+.05,v) for a,v in A];M=[(a+.05,v) for a,v in B];hx,hy=snap(t,*L),snap(t,*M);ex,ey=snap(t,*A),snap(t,*B)
    bx=snap(t,*[(a+.1,v) for a,v in A]);by=snap(t,*[(a+.1,v) for a,v in B])
    return dict(look=hx,pitch=hy,eye=(ex-hx)*.6,eyey=(ey-hy)*.6,rot=bx*.11+by*.12*(1 if bx>=0 else -1),sq=1-by*.0016)
def tilt(t,a,b,deg=11):return dict(rot=snap(t,(0,0),(a,deg),(b,0)))
def nod(t,a,n=2,amp=26,per=.3):
    d=t-a
    if d<0 or d>n*per:return {}
    k=(1-math.cos(d/per*2*math.pi))/2;return dict(pitch=amp*k,sq=1-.045*k)
def shake_no(t,a,n=3,amp=34,per=.26):
    d=t-a
    if d<0 or d>n*per:return {}
    e=math.sin(math.pi*d/(n*per))**.5;s=math.sin(d/per*2*math.pi)*e;return dict(look=amp*s,rot=2.5*s,lid=.05 if .1<d<n*per-.1 else 1)
# ── 2. 이동(두 발로 통통) ─────────────────
def hops(t,H,yaw0=0):
    """H=(시작, 시간, dx, 끝 각도, 높이[, dy])…. 도는 것과 가는 것을 한 번의 뜀에 같이 한다"""
    x=y=0;yaw=yaw0;last=None;cross=False
    def rest(u):return jelly(u-last[0],.07+last[1]*.0024) if last else 1
    for h in H:
        s,d,dx,to,hh=h[:5];dy=h[5] if len(h)>5 else 0
        if t<s-.05:break
        if t<s:return dict(x=x,y=y,yaw=yaw,sq=rest(t)*(1-.13*sm((t-s+.05)/.05)))
        if t<s+d:
            k=(t-s)/d;Y=yaw+(to-yaw)*sm(k);p=dict(x=x+dx*k,y=y+dy*k,up=hh*4*k*(1-k),yaw=Y,sq=.9+.2*math.sin(k*math.pi))
            if yaw*to<0:p['tw']=cl(abs(Y)/28)          # 정면을 지나 반대로 돌 때 꼬리는 몸 뒤로 숨었다 나온다
            return p
        x+=dx;y+=dy;yaw=to;last=(s+d,hh)
    return dict(x=x,y=y,yaw=yaw,sq=rest(t))
def wiggle(t,a,b,deg=4.5):
    """뛰기 전 웅크리고 엉덩이 씰룩"""
    if not a<=t<b:return {}
    k=sm(cl((t-a)/.1));return dict(sq=1-.25*k,rot=deg*math.sin((t-a)*2*math.pi*8)*k)
def leap(t,a,dx,h,air=.5):
    """높이 뛰기: 늘어남 → 날개 파닥 → 떨어짐 → 납작"""
    d=t-a
    if d<0:return {}
    if d<air:k=d/air;v=1-2*k;return dict(x=dx*k,up=h*4*k*(1-k),sq=1+.13*abs(v),flap=.5+.4*math.sin(d*42),kick=t*2.6,pitch=-14*v)
    return dict(x=dx,sq=jelly(d-air,.34,24,10))
# ── 3. 물건 ───────────────────────────
def carry(t,at=(236,560),shake=0):
    """두 날개로 들기. at=물건 가운데"""
    j=(9 if int(t*30)%2 else -9)*shake;x,y=at;return dict(arms=dict(n=(x-2+j,y+34),f=(x+40+j,y+6)))
def phone_at(x,y,deg=0,s=1,shake=0,t=0,screen=False,label_=None):
    """들고 있는 폰(뒷면 또는 화면)"""
    def f(c):
        j=(9 if int(t*30)%2 else -9)*shake;c.translate(x+j,y);c.rotate(math.radians(deg+j*.35));c.scale(s,s)
        def rr(w,h,r,col_,lw):
            c.new_sub_path()
            for cx,cy,a in((w/2-r,-h/2+r,-90),(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180)):c.arc(cx,cy,r,math.radians(a),math.radians(a+90))
            c.close_path();paint(c,col_,True,lw)
        rr(112,196,24,(62,65,72),13.5)
        if screen:rr(84,160,12,(255,255,255),6)
        else:
            c.arc(-26,-66,12,0,7);paint(c,(150,156,166),True,6)
    return f
def reach(t,a,b,p0,p1,who='nf'):
    """날개를 p0에서 p1로 뻗었다가(b까지) 거둔다. 뻗을 때 몸도 따라 나간다"""
    k=snap(t,(0,0),(a,1),(b,0));P=(p0[0]+(p1[0]-p0[0])*k,p0[1]+(p1[1]-p0[1])*k)
    return dict(arms={w:(P[0]+(18 if w=='f' else -14),P[1]+(0 if w=='f' else 26)) for w in who},rot=9*k,x=10*k,sq=1+.03*k)
def strain(t,a,b,deg=-10):
    """힘주기: 기울이고 부들부들"""
    if t<a:return {}
    k=sm(cl((t-a)/.15))*(1 if t<b else math.exp(-(t-b)*14));return dict(rot=deg*k+1.1*math.sin(t*75)*k,sq=1-.08*k,lid=1-.75*k)
# ── 4. 감정·리액션 ─────────────────────────
def startle(t,a,arms=True):
    d=t-a
    if d<0:return {}
    up=34*4*(d/.16)*(1-d/.16) if d<.16 else 0
    return dict(up=up,sq=1.13 if d<.16 else jelly(d-.16,.13)*(1+.05*math.exp(-(d-.16)*3)),hair=-26*math.exp(-d*5),**(dict(arms=dict(n=(-320,440),f=(320,440))) if arms and d<.42 else {}))
def tremble(t,a,b):return dict(x=2.4*math.sin(t*92),rot=.9*math.sin(t*81),sq=.95) if a<t<b else {}
def sigh(t,a):
    """후—: 부풀었다가 푹 꺼짐"""
    k=key(t,(a,0),(a+.45,.09),(a+.6,.09),(a+1.2,-.2),(a+2.1,-.2),(a+2.5,0));return dict(sq=1+k,pitch=key(t,(a,0),(a+.45,-20),(a+.6,-20),(a+1.2,26),(a+2.1,26),(a+2.5,0)),lid=key(t,(a+.5,1),(a+.8,.06),(a+1.9,.06),(a+2.1,1)))
def smug(t,a,b):
    """정신 승리: 깃털을 옆으로 부풀려 동그랗게(위로 늘리면 길쭉해져 덜 귀엽다), 턱 들고 눈 감고, 혼자 끄덕끄덕"""
    k=snap(t,(0,0),(a,1),(b,0));n=nod(t,a+.75,2,15,.42)
    return mixp(dict(sq=1+.012*k,wide=1+.055*k,pitch=-24*k,rot=-7*k,lid=1-.96*cl((t-a-.12)/.1)*(1 if t<b else 0)),{},{q:v for q,v in n.items()})
def joy(t,a,n=4,per=.3,h=38):
    d=t-a
    if d<0 or d>n*per:return {}
    k=d%per/per;i=int(d/per);return dict(up=h*4*k*(1-k),sq=.88+.24*math.sin(k*math.pi),rot=(7 if i%2 else -7)*math.sin(k*math.pi),arms=dict(n=(-330,400+34*math.sin(d*38)),f=(330,400-34*math.sin(d*38+.6))))
def ruffle(t,a,d_=.42):
    """깃털 부르르 털기"""
    d=t-a
    if d<0 or d>d_:return {}
    e=math.sin(math.pi*d/d_);return dict(rot=6*math.sin(d*85)*e,sq=1+.05*e,flap=.3*e,lid=.05,sway=16*math.sin(d*85+1)*e,hair=20*math.sin(d*85+2)*e)

# ── 모음 영상 ───────────────────────────
T=5.0
def B(t,*A):return mixp(breathe(t),*A)
def cup(c,x,y,phi):
    """연습용 찬장. phi=문 각도"""
    r=math.radians(phi);shape(c,[(x,y-330),(x+190,y-330),(x+190,y),(x,y)],(155,184,196),r=14,lw=6);shape(c,[(x+18,y-310),(x+176,y-310),(x+176,y-120),(x+18,y-120)],(226,240,246),r=10,lw=5)
    w=176*math.cos(r);e=22*math.sin(r);X=x+184-w;shape(c,[(X,y-318-e),(x+184,y-318),(x+184,y-112),(X,y-112+e)],(172,199,209) if phi<62 else (240,244,245),r=8,lw=6)
    if phi<62:shape(c,[(X+20*math.cos(r),y-240),(X+20*math.cos(r),y-190)],None,False,lw=10)
    return X
S_=.40
CELLS=[]
def cell(page,name):
    def d(f):CELLS.append((page,name,f));return f
    return d
P1,P2,P3,P4='1. 시선과 고개','2. 이동','3. 물건 다루기','4. 감정'
@cell(P1,'옆 보기')
def _(t):return B(t,dict(yaw=18),gaze(t,(0,0),(.8,42),(2.1,0),(3,-46),(4.2,0)),blinks(t,.82,3.02))
@cell(P1,'올려다보기')
def _(t):return B(t,dict(yaw=22),gaze(t,(0,0,0),(.8,16,-42),(3.4,0,0)),blinks(t,2.2,3.42))
@cell(P1,'내려다보기')
def _(t):return B(t,dict(yaw=22),gaze(t,(0,0,0),(.8,10,40),(3.4,0,0)),blinks(t,2.0,3.42))
@cell(P1,'갸웃')
def _(t):return B(t,dict(yaw=10),tilt(t,.8,1.9,13),tilt(t,2.4,3.8,-13),blinks(t,1.3,3.0))
@cell(P1,'끄덕끄덕')
def _(t):return B(t,dict(yaw=20),nod(t,.8,2),nod(t,2.7,3,20,.24),blinks(t,2.0))
@cell(P1,'도리도리')
def _(t):return B(t,dict(yaw=.01),shake_no(t,.9,3),shake_no(t,3.0,2,24,.34))
@cell(P2,'돌면서 출발')
def _(t):return B(t,dict(x=-110),gaze(t,(0,0),(.6,34),(.86,0)),hops(t,[(.8,.17,34,42,30,-5),(1.0,.17,62,84,42,-3),(1.21,.18,78,92,48,5),(1.44,.15,40,74,26,3),(2.6,.17,0,20,30),(2.82,.15,0,8,18)],8),blinks(t,.86,2.62))
@cell(P2,'갔다가 되돌아오기')
def _(t):return B(t,dict(x=-90),hops(t,[(.5,.17,70,86,44),(.7,.18,84,90,50),(.92,.15,36,76,30),(1.5,.17,-10,24,34,6),(1.7,.17,-46,-52,40,2),(1.9,.17,-74,-88,46,-6),(2.1,.17,-70,-90,44,-2),(2.31,.15,10,-60,24),(3.4,.16,0,-10,26),(3.62,.16,0,40,26)],70),blinks(t,1.52,3.42))
@cell(P2,'가다가 멈칫')
def _(t):return B(t,dict(x=-110),hops(t,[(.5,.17,64,88,42),(.7,.17,60,92,44),(2.3,.17,58,86,40),(2.5,.17,54,90,40)],84),gaze(t,(0,0),(1.05,-52),(1.75,0)),blinks(t,1.35,3.4))
@cell(P2,'슬금슬금 뒷걸음')
def _(t):return B(t,dict(x=70),gaze(t,(0,0,0),(.4,0,-20)),hops(t,[(.9+.42*i,.2,-34+5*(i%2)*2,64+(i%2)*4,14) for i in range(5)],62),blinks(t,3.4))
@cell(P2,'씰룩하고 점프')
def _(t):return B(t,dict(x=-90,yaw=80),gaze(t,(0,0,0),(.4,0,-34),(1.7,0,0)),wiggle(t,.9,1.6),leap(t,1.6,170,150,.52),blinks(t,2.9))
@cell(P2,'떨어져서 착지')
def _(t):
    d=t-.6;p=dict(up=520,yaw=95)
    if d>0:k=cl(d/.42);p=dict(up=520*(1-k*k),yaw=95-60*k,flap=.5+.4*math.sin(t*44) if k<1 else 0,sq=1.12 if k<1 else jelly(d-.42,.4,22,8),kick=t*3 if k<1 else None)
    return B(t,p,ruffle(t,2.0),hops(t,[(2.8,.16,0,-24,24)],0) if t>2.7 else {},blinks(t,3.4))
def holdp(t,base=(212,560),deg=10,shake=0,k=1):
    x,y=base;return dict(arms=carry(t,(x,y),shake)['arms'],hold=phone_at(x+12,y-22,deg,.92,shake,t))
@cell(P3,'폰 들고 보기')
def _(t):return B(t,dict(yaw=38),gaze(t,(0,6,30),(2.4,-20,-6),(3.4,6,30)),holdp(t,(212,560+5*math.sin(t*4.4))),blinks(t,1.4,2.42,3.42))
@cell(P3,'울려서 깜짝')
def _(t):
    r=1 if any(a<t<a+.55 for a in(1,1.8,2.6,3.4)) else 0
    return B(t,dict(yaw=38),startle(t,1.02,False),gaze(t,(0,4,26),(1.02,-8,-22),(1.5,10,32)),holdp(t,(212,560),10,r),blinks(t,1.9,3.0))
@cell(P3,'내밀어서 넣기')
def _(t):
    k=snap(t,(0,0),(1.5,1),(2.5,0));x,y=205+118*k,560-150*k;p=B(t,dict(yaw=64,x=-105),gaze(t,(0,0,24),(.7,6,-26),(2.9,-56,0),(4.2,0,0)),dict(rot=10*k,sq=1+.05*k),blinks(t,3.2,3.5))
    if t<2.5:p=mixp(p,dict(arms=dict(n=(x-2,y+34),f=(x+36,y+6)),hold=phone_at(x+12,y-20,10-10*k,.8)))
    else:p=mixp(p,dict(arms=dict(n=(202+118*k,594-150*k))) if t<2.75 else {})
    p['_cup']=(76,84,t>=2.5);return p
@cell(P3,'당겨서 열기')
def _(t):
    o=key(t,(1.7,0),(1.85,12),(2.25,80));X=170-160*math.cos(math.radians(o))
    p=B(t,dict(x=-92),hops(t,[(1.72,.17,-22,70,20),(1.95,.17,-26,66,22)],72),strain(t,.95,1.72,-11),gaze(t,(0,0,0),(.4,0,-20),(2.6,0,-30)),blinks(t,3.2))
    if .55<t<2.2:w=(20+(170-166*math.cos(math.radians(o))));p=mixp(p,dict(arms=dict(n=(322,520),f=(336,490))))
    p['_cup']=(40,o,False);return p
@cell(P3,'밀어서 닫기')
def _(t):
    o=key(t,(1.5,80),(1.95,0)) if t<1.95 else 5*abs(math.sin((t-1.95)*17))*math.exp(-(t-1.95)*11);k=snap(t,(0,0),(1.0,.5),(1.5,1),(2.3,0))
    p=B(t,dict(x=-118,yaw=78),wiggle(t,.55,1.0,2),dict(rot=13*k,x=34*k),gaze(t,(0,0,-10),(2.6,-58,0),(4.1,0,0)),blinks(t,2.9,3.2))
    if .9<t<2.4:p=mixp(p,dict(arms=dict(n=(330,530),f=(345,495))))
    p['_cup']=(40,o,False);return p
@cell(P3,'내려놓고 모른 척')
def _(t):
    k=key(t,(.8,0),(1.3,1));p=B(t,dict(x=60),hops(t,[(1.9,.17,-44,30,30),(2.1,.17,-52,-40,36),(2.31,.17,-40,-66,30)],60),gaze(t,(0,6,30),(1.45,0,0),(3.1,44,10),(3.7,0,0)),dict(rot=9*math.sin(math.pi*cl((t-.8)/.75))),blinks(t,1.5,3.12))
    if t<1.35:p=mixp(p,dict(arms=dict(n=(210+20*k,594+60*k),f=(252,566+50*k)),hold=phone_at(224+26*k,538+96*k,10+70*k,.92)))
    p['_down']=t>=1.35;return p
@cell(P4,'움찔')
def _(t):return B(t,dict(yaw=24),startle(t,.9),startle(t,3.0),gaze(t,(0,0),(.92,40),(1.8,0)),blinks(t,1.5,2.4))
@cell(P4,'덜덜')
def _(t):return B(t,dict(yaw=20),tremble(t,.7,3.6),gaze(t,(0,0,0),(1.6,36,-6),(2.3,-40,-6),(3.0,0,0)),ruffle(t,3.9))
@cell(P4,'한숨')
def _(t):return B(t,dict(yaw=26),sigh(t,.8),blinks(t,4.2))
@cell(P4,'정신 승리')
def _(t):return B(t,dict(yaw=30),smug(t,.7,4.3),blinks(t,.3))
@cell(P4,'신남')
def _(t):return B(t,dict(yaw=14),joy(t,.7,4),joy(t,2.8,5,.24,30),blinks(t,2.2))
@cell(P4,'삐쳐서 등 돌리기')
def _(t):return B(t,hops(t,[(.7,.16,-6,70,30),(.92,.16,-6,132,26),(1.13,.17,0,168,34),(4.3,.16,4,110,24),(4.52,.17,8,30,30)],20),gaze(t,(0,0),(2.5,-62),(3.0,0),(3.4,-60),(3.65,0)),dict(sway=0),blinks(t,2.75,3.45),dict(rot=2.6*math.sin(t*15)*(1 if 1.6<t<2.3 else 0)))
PAGES=[P1,P2,P3,P4]
_SP={}
def frame(t):
    pg=PAGES[min(3,int(t/T))];u=t%T;im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im);d.text((540,120),pg,font=F(54,'Bold'),fill=(20,20,20),anchor='mm')
    s,c=new();C6=[x for x in CELLS if x[0]==pg]
    for i,(g,n,f) in enumerate(C6):
        X,Y=270+540*(i%2),620+500*(i//2);p=f(u)
        if n not in _SP:_SP[n]=spring_of(f,T,S_)
        cu=p.pop('_cup',None);dn=p.pop('_down',False)
        c.save();c.rectangle(X-266,Y-395,532,440);c.clip()
        if cu:
            import clean_kit as K;K.rnd.seed(7)
            cup(c,X+cu[0],Y,cu[1])
            if cu[2]:c.save();c.translate(X+cu[0]+66,Y-170);c.scale(.4,.4);phone_at(0,0,0,.8)(c);c.restore()
        if dn:c.save();c.translate(X+168,Y-14);c.scale(S_,S_);phone_at(0,0,82,.92)(c);c.restore()
        pose_draw(c,p,X,Y,S_,_SP[n](u));c.restore()
        d.text((X,Y+76),n,font=F(36),fill=(90,90,90),anchor='mm')
    a=pil(s);im.paste(a,(0,0),a);return im
if __name__=='__main__':
    for i in range(4):stills(frame,[i*T+u for u in(.3,1.1,1.65,2.2,3.1,3.7)],f'p{i+1}.png',330)
    if 'video' in sys.argv:film(frame,4*T,'moves24.mp4',60)
