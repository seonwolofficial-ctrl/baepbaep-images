"""「2027년 대박 날 사람에게만 보이는 릴스」 점성술사 뱁뱁이(54 문서). python3 astro.py [video|sound|sheet a b n 파일|check]. 유료 그림 0장
같은 폴더: astro_bird.py(뼈대·모자·날개), voice.py(목소리), gaegu-latin.ttf"""
from astro_bird import *
import voice as V,sys,subprocess,wave,functools
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter1d
import os
WORD=os.environ.get('ASTRO_WORD','릴스는')                                     # 유튜브판은 ASTRO_WORD=쇼츠는
W,H=1080,1920;S=.90;GY=1330;BX_,BY,BR=540,1312,172
# ── 시간표 ──
PEEK=3.86;TILT=4.72;LEAN=5.22;J1,L1=6.36,6.86;PT=7.00;TAP=(7.98,8.20);J2,L2_=8.86,9.34
G1=9.94;G2=11.86;SWELL=14.10;BOOM=15.25;OUT=15.58;FALL,PLOP=16.98,17.30;STAR=17.86;POPUP=18.98;ASK=19.42;PAY=20.52;WINK=22.42;SEC=23.6
VT=[.12,TILT+.06,LEAN+.06,PT+.05,G1+.12,G2+.10,BOOM+.36,ASK,PAY]
sm=lambda k:k*k*(3-2*k)
def K(t,*Q):
    if t<=Q[0][0]:return Q[0][1]
    for (a,u),(b,v) in zip(Q,Q[1:]):
        if t<b:return u+(v-u)*sm((t-a)/(b-a))
    return Q[-1][1]
def jel(d,a,w=21,z=8):return a*math.exp(-d*z)*math.sin(d*w) if d>0 else 0
def blink(t,*A):return min([1]+[K(t,(a,1),(a+.05,.05),(a+.08,.05),(a+.15,1)) for a in A])
HEART=[G2+.02+d for d in(0,.24,.48,.66,.82,.96,1.10)]                       # 하트가 튀어나오는 때
# ── 날개: (내린 각도, 이쪽으로 향한 각도) ──
def con(t,s):
    """구슬 위로 휘휘. 양쪽이 반 바퀴 어긋나 돌고, 빠르기와 크기가 계속 달라진다"""
    ph=2*math.pi*(1.02*t+.10*math.sin(t*2.1))+(0 if s<0 else math.pi*.86);A=1+.18*math.sin(t*1.7)
    u=K(t,(1.62,0),(1.90,1),(2.16,1),(2.40,0));return (72+25*A*math.sin(ph))*(1-u)+(-8+5*math.sin(t*50))*u,(34+24*A*math.cos(ph))*(1-u)+14*u
def wing(t,s):
    if t<PEEK+.02:return con(t,s)
    a,p=con(PEEK+.02,s);R=s>0
    if t<TILT:return a+1.2*math.sin((t-PEEK)*3),p
    k=K(t,(TILT,0),(TILT+.22,1));a,p=a+(78-a)*k,p+(20-p)*k                   # 살며시 내림
    a+=K(t,(LEAN,0),(LEAN+.2,18),(6.1,18),(6.3,0));p+=K(t,(LEAN,0),(LEAN+.2,24),(6.1,24),(6.3,0))
    a+=K(t,(6.18,0),(J1,28),(J1+.13,-118),(L1-.06,-88),(L1+.10,4),(PT+2,4))
    if R:                                                                     # 지목: 뒤로 뺐다가 확, 유리를 톡톡
        a+=K(t,(PT-.12,0),(PT-.02,-66),(PT+.09,26),(8.62,26),(8.80,0))
        a+=2.2*math.sin(t*5)*K(t,(PT+.2,0),(PT+.4,1),(8.5,1),(8.7,0))
    else:a+=K(t,(PT-.05,0),(PT+.12,20),(8.62,20),(8.8,0))+3*math.sin(t*4.1)*K(t,(L1,0),(PT+.3,1),(8.5,1),(8.8,0))
    a+=K(t,(8.70,0),(J2,24),(J2+.13,-112),(L2_-.05,-84),(L2_+.12,-10),(L2_+.3,0))
    def cast(g,big):                                                          # 얍: 위로 모았다가 내리꽂고, 손끝이 떨리다 풀린다
        nonlocal a,p
        d=t-g;lift=K(d,(-.46,0),(-.20,1),(-.13,1.06),(0,0));a+=-112*big*lift+(8 if s<0 else -8)*lift;p+=-8*lift+K(d,(-.13,0),(.02,34),(.55,30),(.85,10),(1.2,0));a+=K(d,(-.02,0),(.03,20),(.16,8),(.8,6),(1.2,0))+5*math.exp(-max(0,d)*5)*math.sin(d*46)*(d>0)
    cast(G1,.96)
    cast(G2,1.05)
    for i,q in enumerate(HEART[1:]):a+=(-30 if (i%2==0)==R else -8)*K(t,(q-.02,0),(q+.07,1),(q+.24,0))      # 하트가 튈 때마다 한쪽씩 번쩍
    h=K(t,(SWELL+.10,0),(SWELL+.42,1),(BOOM,1),(BOOM+.05,0));tr=K(t,(SWELL,0),(BOOM,1),(BOOM+.03,0));a+=(-44*h-26*K(t,(SWELL+.2,0),(BOOM,1)))*(t<BOOM)+6*tr*math.sin(t*75+s);p+=34*h                      # 구슬을 꾹 누름
    if t>=BOOM:                                                               # 날아가며 파닥파닥
        a,p=-6+46*math.sin((t-BOOM)*2*math.pi*8),6
    if t>=FALL:a,p=-50+18*math.sin(t*40),6
    if t>=PLOP:
        a,p=70,8
        k=K(t,(POPUP-.05,0),(POPUP+.12,1),(POPUP+.42,0));a-=96*k
        if R:
            u=K(t,(ASK-.06,0),(ASK+.12,1.10),(ASK+.24,1),(PAY-.05,1),(PAY+.12,0));a+=(-74-p)*u*1.0;p+=26*u;a+=5*u*math.sin((t-ASK)*9)      # 복채는: 손바닥 내밀기
            v=K(t,(PAY+.62,0),(PAY+.74,-.25),(PAY+.86,1.12),(PAY+.98,1),(SEC,1));a+=10*v      # 이쪽을 콕
    return a,p
def fist(t):
    """지목: 날개 끝이 화면 쪽으로 곧게 온다. (섞는 정도, 크기, 기울기, x, y). 톡톡 두드릴 때 뒤로 뺐다가 유리에 닿는다"""
    if t<12:
        k=K(t,(PT-.02,0),(PT+.07,1),(8.60,1),(8.74,0));z=K(t,(PT-.02,.7),(PT+.09,2.12),(PT+.19,1.80),(8.5,1.84),(8.74,.8));d=-70+4*math.sin(t*3.6)
        for q in TAP:z+=K(t,(q-.12,0),(q-.05,-.36),(q,.26),(q+.05,.20),(q+.13,0));d+=10*K(t,(q-.12,0),(q-.05,1),(q,0))
        return k,z,d,176,580
    k=K(t,(PAY+.72,0),(PAY+.82,1));z=K(t,(PAY+.72,.7),(PAY+.86,1.75),(PAY+.97,1.46),(SEC,1.5));z+=.16*K(t,(WINK-.08,0),(WINK+.04,1),(WINK+.2,0));return k,z,-70+3*math.sin(t*3.2),212,556
def pose(t):
    p=dict(x=540,y=GY,yaw=0,look=0,pitch=0,rot=0,sq=1+.011*math.sin(t*4.1),up=0,zoom=1,lid=1,eyes=None,cheek=0,front=0);A=lambda k,v:p.__setitem__(k,p[k]+v)
    c=K(t,(PEEK-.10,1),(PEEK,0))                                              # 주문 외우기: 몸은 손 반대로 천천히, 고개는 말 박자에 끄덕
    if c:
        w=2*math.pi*(1.02*t+.10*math.sin(t*2.1));A('rot',3.4*math.sin(w-.7)*c);A('x',9*math.sin(w-.9)*c);A('look',13*math.sin(w*.5+.3)*c);A('pitch',(9+4*math.sin(w*2-.5))*c);A('sq',.016*math.sin(w*2)*c)
        u=K(t,(1.56,0),(1.84,1),(2.16,1),(2.36,0));A('pitch',-20*u);A('sq',.045*u);A('x',2.2*math.sin(t*95)*u*c)      # 수리수리: 두 날개를 들고 바르르
    A('pitch',K(t,(PEEK,0),(PEEK+.09,4)))if t<TILT else A('pitch',4*K(t,(TILT,1),(TILT+.1,0)))
    if t<PEEK:p['eyes']='shut'
    elif t<TILT:p['eyes']='peek';p['peek']=-1;p['lid']=K(t,(PEEK,.1),(PEEK+.07,1))
    A('rot',K(t,(TILT-.04,0),(TILT+.05,-3),(TILT+.17,12),(TILT+.25,10),(LEAN,10),(LEAN+.18,-3),(LEAN+.28,0)));A('look',K(t,(TILT,0),(TILT+.12,9),(LEAN,9),(LEAN+.14,0)))
    n=K(t,(LEAN-.05,0),(LEAN+.05,-.25),(LEAN+.24,1.06),(LEAN+.36,1),(6.12,1),(6.30,0));A('zoom',.17*n);A('pitch',9*n);A('y',18*n);p['lid']=min(p['lid'],blink(t,TILT-.02,LEAN+.42,LEAN+.62)) # 고개를 쑥 내밀고 깜빡깜빡
    big=lambda *q:K(t,*q)
    # 구슬을 훌쩍 넘어 화면 앞으로
    def leap(a,b,h,z0,z1,y0,y1):
        A('sq',K(t,(a-.20,0),(a-.05,-.17),(a,-.10),(a+.07,.13),(b-.10,.05),(b,-.02),(b+.02,0)))
        if a<=t<b:u=(t-a)/(b-a);A('up',4*h*u*(1-u));e=u if z1>z0 else u;p['zoom']+=(z1-z0)*e**(1.5 if z1>z0 else .75);p['y']+=(y1-y0)*e
        elif t>=b:p['zoom']+=z1-z0;p['y']+=y1-y0
        A('sq',-jel(t-b,.17,24,7.5))
    leap(J1,L1,400,1,1.52,GY,1610);leap(J2,L2_,400,1.52,1,1610,GY)
    p['front']=1 if (J1+L1)/2<t<(J2+L2_)/2 else 0
    k=K(t,(PT-.12,0),(PT-.02,-.35),(PT+.10,1.15),(PT+.22,1),(8.62,1),(8.82,0));A('rot',-6*k);A('look',-10*k);A('x',-34*k);A('zoom',.07*k);A('pitch',5*k)
    for q in TAP:A('sq',-.022*K(t,(q-.05,0),(q+.02,1),(q+.14,0)));A('pitch',5*K(t,(q-.06,0),(q+.02,1),(q+.14,0)))
    p['lid']=min(p['lid'],blink(t,L1+.02,8.46,L2_+.10,10.62,13.45,13.70))
    # 얍 두 번
    for g,b in((G1,1),(G2,1.15)):
        d=t-g;q=K(d,(-.46,0),(-.14,1),(-.08,1),(.01,0));A('sq',.07*q*b);A('pitch',-13*q*b);A('up',10*q*b);A('sq',-K(d,(-.06,0),(.02,.13*b),(.05,.13*b),(.10,.05))*(d<.12)-(jel(d-.10,.09*b,22,7)+.05*math.exp(-max(0,d-.10)*12))*(d>=.12));A('pitch',K(d,(-.08,0),(.02,14),(.10,10),(.22,0)))
        if -.30<d<0:p['eyes']='shut'
    f=lambda d:K(d,(.05,0),(.16,-1),(.42,-1),(.62,0));A('pitch',26*f(t-G1));cx=K(t,(G1+.40,0),(G1+.62,-1),(G1+1.50,-1),(G1+1.66,0));A('look',30*cx);A('pitch',19*max(0,-cx));A('rot',-3*max(0,-cx))      # 동전을 눈으로 따라간다
    for a in(G1+.98,G1+1.20):A('pitch',9*K(t,(a,0),(a+.08,1),(a+.20,0)))                                            # 끄덕끄덕
    for i,q in enumerate(HEART):                                              # 하트가 튈 때마다 좌우로 들썩
        r=1 if i%2 else -1;e=K(t,(q-.03,0),(q+.07,1),(q+.28,0));A('rot',6*r*e);A('look',17*r*e);A('up',12*e);A('sq',.03*e-.05*K(t,(q-.06,0),(q-.01,1),(q+.05,0)))
    j=K(t,(HEART[-1]+.25,0),(HEART[-1]+.45,1),(SWELL-.12,1),(SWELL+.05,0));A('rot',5*j*math.sin((t-HEART[-1])*8.2));A('up',10*j*abs(math.sin((t-HEART[-1])*8.2)))
    if HEART[2]<t<SWELL-.02:p['eyes']='smile';p['cheek']=K(t,(HEART[2],0),(HEART[2]+.25,1),(SWELL-.25,1),(SWELL-.03,0))
    s=K(t,(SWELL,0),(BOOM,1)) if t<BOOM else 0;h=K(t,(SWELL+.12,0),(SWELL+.42,1)) if t<BOOM else 0
    if SWELL+.05<t<BOOM:p['lid']=min(p['lid'],blink(t,SWELL+.10));A('pitch',17*h);A('x',(2+9*s)*math.sin(t*88)*s);A('rot',(1+3*s)*math.sin(t*61)*s);A('sq',-.05*h+.03*math.sin(t*70)*s);A('y',-max(0,BRs(t)-1.16)*BR*1.75*h)
    if SWELL+.34<t<BOOM:p['eyes']='squint'
    if BOOM<=t<FALL:
        d=t-BOOM;p['y']=GY;p['up']=3900*d+150;p['rot']=-150*d;p['sq']=1.16;p['eyes']='squint';p['front']=0
        if d>.45:p['up']=3000
    if FALL<=t<PLOP:u=(t-FALL)/(PLOP-FALL);p['up']=1500*(1-u*u)-HID*u*u;p['sq']=1.10;p['rot']=8*(1-u);p['eyes']='squint'
    if t>=PLOP:
        d=t-PLOP;o=K(t,(POPUP-.10,0),(POPUP-.02,-.10),(POPUP+.13,1.14),(POPUP+.25,.95),(POPUP+.36,1));p['up']=-HID-55*math.exp(-d*7)*math.sin(d*20)*(d<1.5)+(HID+RISE)*o
        s=[(STAR,0),(STAR+.11,182),(STAR+.19,168)];A('up',K(t,*s,(STAR+.72,168),(STAR+.86,0)));A('x',K(t,(STAR+.26,0),(STAR+.38,-46),(STAR+.54,-46),(STAR+.68,40),(STAR+.84,0)))                 # 별만 쏙 내밀고 두리번
        A('sq',K(t,(POPUP-.02,0),(POPUP+.08,.12),(POPUP+.20,-.04),(POPUP+.32,0)));p['lid']=blink(t,POPUP+.30,POPUP+.46,PAY+.35)
        k=K(t,(ASK-.10,0),(ASK+.10,1.1),(ASK+.22,1),(PAY,1),(PAY+.18,0));A('rot',5*k);A('look',14*k);A('pitch',-5*k)
        k=K(t,(PAY+.62,0),(PAY+.74,-.3),(PAY+.88,1.1),(PAY+1.0,1));A('rot',-4*k);A('look',-6*k);A('pitch',3*k)
        for i in(4,5,6,7,8)[::2]:a=PAY+V.VO[8][1][i][0];A('pitch',5*K(t,(a,0),(a+.06,1),(a+.15,0)))
        w=K(t,(WINK-.06,0),(WINK+.05,1),(WINK+.48,1),(WINK+.58,0));A('rot',-5*w);A('sq',-.02*w)
        if WINK<t<WINK+.52:p['eyes']='peek';p['peek']=1
    for (o,Sy),a in zip(V.VO,VT):                                             # 말하는 음절마다 몸이 살짝 통
        if a-.05<t<a+len(o)/V.SR+.1:A('sq',-.014*sum(math.exp(-((t-a-u-.03)/.035)**2) for u,_ in Sy))
    q=p['yaw']+p['look'];v=cl(1-abs(q)/10);p['sym']=sm(v);return p
HID=330;RISE=128
# ── 수정구슬 ──
def BRs(t):
    v=1+K(t,(LEAN,0),(LEAN+.2,.03),(J1,0))
    for g,b in((G1,.10),(G2,.13)):
        d=t-g
        if d>0:v+=jel(d,b,26,6)
    n=sum(1-math.exp(-max(0,t-q)*14)*math.cos(max(0,t-q)*24) for q in HEART if t>q);v+=.034*n
    if t<BOOM:v+=.40*K(t,(SWELL,0),(SWELL+.35,.30),(SWELL+.55,.36),(SWELL+.85,.78),(BOOM,1))+.018*math.sin(t*66)*K(t,(SWELL,0),(BOOM,1))
    else:d=t-BOOM;v=.95+(.70)*math.exp(-d*5)+.03*math.sin(d*40)*(d<1.5)
    return v
def ball(c,t,glow_only=False):
    r=BR*BRs(t);d1=t-G1;d2=t-G2;e=(math.exp(-d1*7) if d1>0 else 0)+(math.exp(-d2*7) if d2>0 else 0);sq=1-sum(.17*sm(cl(d/.04))*math.exp(-d*7)*math.cos(d*25) for d in(d1,d2) if d>0)
    sh=K(t,(SWELL,0),(BOOM,1),(BOOM+1.2,0));x=BX_+7*sh*math.sin(t*81);bot=BY+BR;y=bot-r*sq
    glow=.62+.12*math.sin(t*3.1)+.5*e+.5*sh
    if L1-.2<t<J2+.2:glow=.45
    if glow_only:
        if True:                                                          # 둘레로 번지는 은은한 빛
            R=r*(1.55+.10*math.sin(t*2.3)+.3*e+.25*sh);gr=C.RadialGradient(x,y,r*.8,x,y,R);gr.add_color_stop_rgba(0,.80,.66,1,.55*min(1,glow));gr.add_color_stop_rgba(1,.88,.80,1,0);c.set_source(gr);c.arc(x,y,R,0,7);c.fill()
        return
    # 받침
    c.new_path();c.move_to(x*0+BX_-92,bot-16);c.curve_to(BX_-84,bot+18,BX_-112,bot+26,BX_-122,bot+44);c.line_to(BX_+122,bot+44);c.curve_to(BX_+112,bot+26,BX_+84,bot+18,BX_+92,bot-16);c.close_path();paint(c,GOLD,True,7.5/LW)
    c.save();c.translate(x,y);c.scale(r*(2-sq),r*sq);c.arc(0,0,1,0,7);c.restore();c.save();c.clip_preserve()
    gr=C.RadialGradient(x-r*.30,y-r*.38,r*.08,x,y,r*1.08)
    for k,q in((0,(250,244,255)),(.42,(212,190,250)),(.80,(158,124,226)),(1,(120,88,196))):gr.add_color_stop_rgb(k,*[v/255 for v in q])
    c.set_source(gr);c.paint()
    for i in range(5):                                                        # 안에서 도는 안개
        a=t*(1.15+.13*i)+i*1.26;px,py=x+r*.46*math.cos(a),y+r*.16+r*.34*math.sin(a*1.0+.4);q=r*(.46+.06*math.sin(a*1.7));gr=C.RadialGradient(px,py,0,px,py,q);k=((1,.86,.97),(.80,.90,1),(1,1,1))[i%3];gr.add_color_stop_rgba(0,*k,.50+.2*min(1,e+sh));gr.add_color_stop_rgba(1,*k,0);c.set_source(gr);c.paint()
    for i in range(6):                                                        # 작은 별빛
        a=t*.7+i*1.047;q=.30+.42*((i*.618)%1);z=max(0,math.sin(t*2.6+i*2.1))**2*r*.085+r*.012;px,py=x+r*q*math.cos(a),y+r*.12+r*q*.8*math.sin(a);c.new_path()
        for j in range(8):b=math.pi*j/4;w=z if j%2==0 else z*.28;c.line_to(px+w*math.sin(b),py-w*math.cos(b))
        c.close_path();c.set_source_rgb(1,1,1);c.fill()
    c.restore();c.save();c.translate(x,y);c.scale(r*(2-sq),r*sq);c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(0,0,0);c.set_line_width(8);c.stroke()
    c.set_source_rgb(1,1,1);c.set_line_width(r*.075);c.arc(x,y,r*.76,math.radians(196),math.radians(236));c.stroke();c.arc(x+r*.76*math.cos(math.radians(182)),y+r*.76*math.sin(math.radians(182)),r*.037,0,7);c.fill()
    return x,y-r*sq
# ── 복: 동전·하트·별·네잎클로버. 튀어나와 쌓이는 움직임은 물리 계산 ──
def _hs():
    bz=lambda p,q:np.array([[(1-k)**3*p[i]+3*(1-k)**2*k*q[0][i]+3*(1-k)*k*k*q[1][i]+k**3*q[2][i] for i in(0,1)] for k in np.linspace(0,1,200,endpoint=False)])
    R=np.vstack([bz((0,-.50),((.10,-.74),(.30,-.88),(.54,-.88))),bz((.54,-.88),((.82,-.88),(1.02,-.66),(1.02,-.36))),bz((1.02,-.36),((1.02,.16),(.42,.56),(0,.86)))]);P=np.vstack([R,[[0,.86]],(R*[-1,1])[:0:-1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([P,P[:1]]),axis=0).T))]
    Q=np.array([np.interp(np.linspace(0,s[-1],800,endpoint=False),s,np.r_[P[:,k],P[0,k]]) for k in(0,1)]);sf=np.array([gaussian_filter1d(q,19,mode='wrap') for q in Q]);ed=np.array([gaussian_filter1d(q,1,mode='wrap') for q in Q]);k=np.exp(-((np.arange(800)-400)/66)**4);return (ed*(1-k)+sf*k).T[::8]
HS_=_hs();RED,GRN=(244,121,126),(126,196,122)
def item(c,k,x,y,r,a,fl=1.):
    """k: 0 동전 1 하트 2 별 3 클로버. fl=동전이 뒤집히는 폭"""
    c.save();c.translate(x,y);c.rotate(a);c.scale(r,r);lw=7/r
    def ln(f):col(c,f);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(lw);c.stroke()
    if k==0:
        c.save();c.scale(max(.10,abs(fl)),1);c.arc(0,0,1,0,7);c.restore();ln(GOLD)
        if abs(fl)>.3:
            c.scale(fl if fl>0 else -fl,1);c.arc(0,0,.74,0,7);col(c,(232,164,42));c.set_line_width(.085);c.stroke();c.set_source_rgb(.48,.30,.06)
            for q in(-.26,.26):c.save();c.translate(q,-.10);c.scale(.085,.105);c.arc(0,0,1,0,7);c.restore();c.fill()
            for q in((-.17,.16),(0,.05),(.17,.16),(0,.29)):c.line_to(*q)
            c.close_path();c.fill()
    elif k==1:
        for q in HS_:c.line_to(q[0]*.98,q[1]*.98+.03)
        c.close_path();ln(RED);c.set_source_rgb(1,1,1);c.set_line_width(.11);c.arc(-.48,-.34,.30,math.radians(196),math.radians(244));c.stroke()
    elif k==2:star_path(c,0,.04,1.12);ln(GOLD)
    else:
        c.move_to(0,0);c.curve_to(.10,.5,.22,.8,.42,1.02);c.set_source_rgb(0,0,0);c.set_line_width(lw*2.7);c.stroke_preserve();col(c,GRN);c.set_line_width(lw*1.1);c.stroke()
        for q in range(4):
            c.save();c.rotate(math.pi/4+q*math.pi/2);c.move_to(0,0)
            c.curve_to(-.62,-.22,-.62,-.86,-.24,-.90);c.curve_to(-.10,-.91,0,-.82,0,-.74);c.curve_to(0,-.82,.10,-.91,.24,-.90);c.curve_to(.62,-.86,.62,-.22,0,0);c.close_path();c.restore();ln(GRN)
    c.restore()
FS=240
def simulate(seed,layer):
    """layer 0 앞(구슬·새보다 앞), 1 뒤. 돌려주는 값: 종류, 반지름, 나오는 때, 자리[프레임], 각도[프레임]"""
    g=np.random.default_rng(seed);k,r,t0,V0=[],[],[],[]
    if layer==0:
        k.append(0);r.append(66);t0.append(G1+.02);V0.append((-330,-1180))
        for i,q in enumerate(HEART):k.append(1);r.append((48,54,50,58,50,60,54)[i]);t0.append(q);V0.append(((1 if i%2 else -1)*(640,560,720,500,660,590,690)[i],-(1010,1060,900,1130,960,1040,930)[i]))
    n=50 if layer==0 else 30
    for i in range(n):
        k.append(int(g.choice(4,p=(.42,.30,.13,.15))));r.append(float(g.uniform(48,66)));t0.append(BOOM+.02+1.55*(i/n)**1.15);a=g.uniform(-1,1);V0.append((a*560,-g.uniform(900,1420)))
    k,r,t0,V0=map(np.array,(k,r,t0,V0));N=len(k);P=np.zeros((N,2));v=np.zeros((N,2));an=g.uniform(-.5,.5,N);an[:8 if layer==0 else 0]*=.4;om=np.zeros(N);live=np.zeros(N,bool);n_=int(SEC*FS)+2;OP=np.zeros((n_,N,2),np.float32);OA=np.zeros((n_,N),np.float32);FL=1610 if layer==0 else 1540;LX,RX=-14,1094;dt=1/FS;hits=[]
    done=False
    for f in range(n_):
        t=f/FS
        for i in np.nonzero(~live&(t0<=t))[0]:live[i]=True;P[i]=(BX_+g.uniform(-30,30)*(i>7),BY+BR-2*BR*BRs(t)+26);v[i]=V0[i];om[i]=v[i,0]/220+g.uniform(-3,3)
        if live.any() and not done:
            L=np.nonzero(live)[0];age=t-t0[L];v[L,1]+=3000*dt;P0_=P[L].copy();P[L]+=v[L]*dt;sol=age>.42;Q=P[L];rr=r[L]
            for it in range(8):
                D=Q[:,None]-Q[None];d=np.sqrt((D**2).sum(2))+1e-6;ov=(rr[:,None]+rr[None])*.965-d;np.fill_diagonal(ov,0);ov=np.where((ov>0)&sol[:,None]&sol[None],ov,0);Q=Q+(D/d[...,None]*ov[...,None]*.5*.55).sum(1).clip(-9,9)
                Q[:,0]=np.clip(Q[:,0],LX+rr*.4,RX-rr*.4);Q[:,1]=np.where(age>.2,np.minimum(Q[:,1],FL-rr),Q[:,1])
            nv=(Q-P0_)/dt;ground=(Q[:,1]>=FL-rr-.5)&(age>.2);im=v[L,1]
            for j in np.nonzero(ground&(im>420))[0]:nv[j,1]=-.30*im[j];hits.append((t,int(L[j]),float(im[j])))
            touch=ground|((D**2).sum(2)<((rr[:,None]+rr[None])*1.01)**2).sum(1).__gt__(1)&sol
            nv=np.where(touch[:,None],nv*[.962,.985],nv*[.9985,1]);up_=(age>.42)&(nv[:,1]<v[L,1]-60);nv[up_,1]=v[L,1][up_]*.4+nv[up_,1]*.1;nv=np.clip(nv,-1500,2600);sd=(age>.42);nv[sd,0]=np.clip(nv[sd,0],-700,700);om[L]=np.where(touch,om[L]*.90+.10*nv[:,0]/rr,om[L]);slow=(np.hypot(*nv.T)<26)&touch;nv[slow]*=.72;om[L[slow]]*=.7;Q[slow]=P0_[slow]+(Q[slow]-P0_[slow])*.35
            P[L]=Q;v[L]=nv;an[L]+=om[L]*dt
            for T_,h,xs in((PLOP,420,330),(POPUP+.02,560,250)):               # 새가 떨어지고 튀어나올 때 둘레가 들썩
                if abs(t-T_)<dt/2:
                    dx=P[L,0]-540;w=np.exp(-(dx/xs)**2)*np.clip((1420-P[L,1])/260,0,1);v[L,1]-=h*w;v[L,0]+=np.sign(dx)*h*.42*w;om[L]+=np.sign(dx)*4*w
            if t>POPUP+1.5:done=True
        OP[f]=P;OA[f]=an
    return k,r,t0,OP,OA,hits
@functools.lru_cache(None)
def sims():
    import os,pickle
    if os.path.exists('sim.pkl') and '--new' not in sys.argv:return pickle.load(open('sim.pkl','rb'))
    v=(simulate(7,0),simulate(11,1));pickle.dump(v,open('sim.pkl','wb'));return v
def items(c,t,layer,sel=None):
    k,r,t0,P,A,_=sims()[layer];x=t*FS;i=int(x);u=x-i;Q=P[i]*(1-u)+P[i+1]*u;a=A[i]*(1-u)+A[i+1]*u;a=a.copy()
    if layer==0:a[0]-=A[int((G1+1.55)*FS),0]
    for j in np.nonzero(t0+.004<t)[0]:
        if sel is not None and not sel(j):continue
        d=t-t0[j];z=.34+.66*sm(cl(d/.34));z*=1+.12*math.exp(-d*5)*math.sin(d*17)
        fl=math.cos(d*13)*1. if k[j]==0 and d<.95 else 1.
        if k[j]==0 and .72<d<.95:q=sm((d-.72)/.23);fl=fl*(1-q)+q
        item(c,k[j],Q[j,0],Q[j,1],r[j]*z,a[j],fl)
# ── 용수철(모자·꼬리) ──
def high(t):p=pose(t);return p['up']/S+260*(p['sq']-1)-p['pitch']*1.2
@functools.lru_cache(None)
def hatc():
    from clean_turn import hat_chain
    return hat_chain(lambda t:(lambda p:p['yaw']+p['look']*.9+p['rot']*(1.1 if t<BOOM or t>FALL else 0))(pose(t)),SEC,high)
@functools.lru_cache(None)
def tail():
    o=[];a=v=0;pv=None
    for i in range(int(SEC*240)+4):
        p=pose(i/240);q=(p['x']+p['look']*4+p['rot']*5,-p['up']+(1-p['sq'])*240);pv=pv or q;vx,vy=[(m-n)*240 for m,n in zip(q,pv)];pv=q;g=cl(vy*.022-vx*.02,-20,20);v+=(361*(g-a)-2*.32*19*v)/240;a+=v/240;o.append(a)
    return o
# ── 글자 ──
F_=lambda z,b:ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{b}.ttc',z,index=1)
TX=[(-1,PEEK+.60,((f'이 {WORD} 2027년',76),('대박 날 사람에게만 보입니다',76))),(TILT+.03,LEAN+.0,(('어?',104),)),(LEAN+.03,J1-.02,(('보여요?',104),)),(PT+.02,J2-.08,(('당신이네!!',132),)),(G1+.06,G2-.22,(('돈 들어옵니다',100),)),(G2+.06,SWELL+.35,(('좋은 사람도 들어옵니다',92),)),(BOOM+.33,PLOP+.42,(('복이 너무 들어와서',92),('문이 안 닫힙니다',92))),(ASK,PAY,(('복채는',100),)),(PAY,99,(('복채는',100),('잘되는 걸로 받을게요',92)))]
LANG=os.environ.get('ASTRO_LANG','ko')
TR=dict(it=[('Solo chi farà il botto nel 2027','può vedere questo Short'),('Eh?',),('Lo vedi?',),('Sei tu!!',),('Arrivano soldi',),('E anche belle persone',),('Arriva così tanta fortuna','che la porta non si chiude'),('Quanto mi devi?',),('Quanto mi devi?','Mi basta che ti vada bene')],
es=[('Solo quienes triunfarán en 2027','pueden ver este Short'),('¿Eh?',),('¿Puedes verlo?',),('¡¡Eres tú!!',),('Viene dinero en camino',),('Y también buena gente',),('Llega tanta suerte','que la puerta no cierra'),('¿Que cuánto cobro?',),('¿Que cuánto cobro?','Con que te vaya bien me basta')],
en=[("Only 2027's big winners",'can see this Short'),('Huh?',),('You can see this?',),("It's YOU!!",),("Money's on its way",),('So are good people',),('So much luck,',"the door won't close"),('My fee?',),('My fee?','You doing great')],
ja=[('2027年に大成功する人にしか','見えないショートです'),('あれ？',),('見えてます？',),('あなたですね!!',),('お金、入ってきます',),('いいご縁も、やってきます',),('福が入りすぎて','ドアが閉まりません'),('お代は',),('お代は','出世払いでいいですよ')])
if LANG in TR:                                                                 # 화면 글자만 바꾼다. 넓으면 960px 안으로 줄인다
    def _fit_(s,z):
        while ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',z,index=0 if LANG=='ja' else 1).getlength(s)>960:z-=1
        return s,z
    TX=[(a_,b_,(lambda B:tuple((s,min(z for _,z in B)) for s,_ in B))([_fit_(s,q[1]) for s,q in zip(L,O)])) for (a_,b_,O),L in zip(TX,TR[LANG])]
    F_=lambda z,b:ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{b}.ttc',z,index=0 if LANG=='ja' else 1)
@functools.lru_cache(None)
def txt(i):
    im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im);y=322
    for s,z in TX[i][2]:d.text((540,y),s,font=F_(z,'Bold'),fill=(22,22,22),anchor='mm');y+=118
    a=bytearray(np.dstack([np.array(im)[...,::-1],np.full((H,W),255,np.uint8)]).tobytes());return C.ImageSurface(C.FORMAT_RGB24,W,H,data=a,stride=W*4),a
@functools.lru_cache(None)
def mark():
    im=Image.new('RGBA',(W,H));ImageDraw.Draw(im).text((40,1640),'@baepbaep_official',font=ImageFont.truetype('gaegu-latin.ttf',32),fill=(165,165,165,255));a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return C.ImageSurface(C.FORMAT_ARGB32,W,H,data=a,stride=W*4),a
def text(c,t):
    for i,(a,b,_) in enumerate(TX):
        if a<=t<b:
            d=t-a;k=1 if a<0 or i==8 else 1-.14*math.exp(-d*26)*math.cos(d*30);c.save();c.translate(540,360);c.scale(k,k);c.translate(-540,-360);c.set_source_surface(txt(i)[0],0,0);c.paint();c.restore()
def one(c,t):
    p=pose(t);p['hat']=hatc()(t);p['sway']=tail()[max(0,round(t*240))];p['wings']=[wing3(s,lambda q:wing(q,s),t) for s in(-1,1)];k,z,d_,fx,fy=fist(t);p['fist']=k;p['wings'][1]=p['wings'][1]*(1-k)+paw(1,fx,fy,max(.1,z),d_)*k;buried=p['bur']=t>=PLOP-.12
    c.set_operator(C.OPERATOR_OVER);items(c,t,1)
    vis=p['up']<2600;ball(c,t,True)
    B=lambda:vis and birdx(c,p)
    if p['front']:
        ball(c,t);items(c,t,0);B()
        for q in TAP:                                                         # 유리를 톡톡: 가는 동그라미 하나
            d=t-q
            if 0<d<.34:
                x,y=world(p['x'],p['y'],p,None,S,164,560);R=118+120*(1-math.exp(-d*8));c.new_path();c.arc(x,y,R,0,7);c.set_source_rgb(0,0,0);c.set_line_width(7*(1-d/.34)+.6);c.stroke()
    else:
        B();ball(c,t)
        if vis and not buried and t<BOOM:c.save();lone(c,p);c.restore()      # 두 날개만 구슬 앞에 다시
        items(c,t,0,None)
        if buried:pw=dict(p);p['fist']>.02 and lone(c,p,right=True)
def birdx(c,p):
    if p['bur']:c.save();c.rectangle(0,0,W,1560);c.clip()
    bird(c,p['x'],p['y'],{k:v for k,v in p.items() if k not in('x','y','front','bur')},None,S)
    if p['bur']:c.restore()
def lone(c,p,right=False):
    """날개만 다시 그린다. 구슬(또는 더미) 앞에 오게"""
    import astro_bird as Q
    z=p['zoom'];Q.LW=1/z;s=S*z;sq=p['sq'];c.save();c.translate(p['x'],p['y']-p['up']);c.scale(s,s);c.rotate(math.radians(p['rot']));c.translate(0,-757+693+(1-sq)*110);c.scale(sq**-.6,sq);c.translate(0,-693)
    for i,P in enumerate(p['wings']):
        if right and i==0:continue
        wdraw(c,P,PINK,i and p['fist']>.5)
    c.restore()
NB=14
def fast(t):return J1-.02<t<L1+.02 or J2-.02<t<L2_+.02 or BOOM<=t<OUT+.1 or FALL<=t<PLOP
def surf(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint();text(c,t);c.set_source_surface(mark()[0],0,0);c.paint();one(c,t);return s
def raw(t):
    if not fast(t):s=surf(t);s.flush();return np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)
    a=np.zeros((H,W,4),np.float32)
    for i in range(NB):s=surf(max(BOOM if t>=BOOM else 0,t+(i-(NB-1)/2)/NB/60*.55));s.flush();a+=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)
    return (a/NB).round().astype(np.uint8)
def sheet(T,fn,n=8,w=230,box=(0,0,1080,1920)):
    h=w*(box[3]-box[1])//(box[2]-box[0]);Z=Image.new('RGB',(n*(w+4),-(-len(T)//n)*(h+4)),'gray')
    for j,t in enumerate(T):im=Image.fromarray(raw(t)[...,2::-1]).crop(box).resize((w,h),Image.LANCZOS);ImageDraw.Draw(im).text((4,3),f'{t:.2f}',font=F_(15,'Medium'),fill=(200,60,60));Z.paste(im,(j%n*(w+4),j//n*(h+4)))
    Z.save(fn)
def sound(fn='astro.wav'):
    """전부 직접 합성. 말소리는 뱁뱁이 공식 목소리"""
    SR=44100;n=int(SEC*SR);o=np.zeros(n+SR*3);g=np.random.default_rng(3);T_=lambda d:np.arange(int(d*SR))/SR
    def add(t,x,v):i=int(t*SR);o[i:i+len(x)]+=x*v
    band=lambda x,a,b:V.lp(x,b)-V.lp(x,a);ns=lambda d:g.normal(size=int(d*SR))
    def bell(f,d=.9,k=5):u=T_(d);return (np.sin(2*np.pi*f*u)+.35*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*7)+.12*np.sin(2*np.pi*f*5.4*u)*np.exp(-u*16))*np.exp(-u*k)*np.minimum(1,u/.003)
    def pop(f,d=.09,s=1.7):u=T_(d);return np.sin(2*np.pi*(f*u+f*s*u*u*3))*np.exp(-u*32)*np.minimum(1,u/.003)
    def thud(f=120,d=.16):u=T_(d);return np.sin(2*np.pi*(f*u-f*1.6*u*u))*np.exp(-u*26)*np.minimum(1,u/.003)
    def swish(d,a=500,b=2600):return band(ns(d),a,b)*np.sin(np.pi*T_(d)/d)**1.8
    def slide(d,f0,f1):u=T_(d);return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**(u/d))/SR)*np.sin(np.pi*u/d)**.6
    P=[1047,1175,1319,1568,1760,2093,2349,2637]
    for i,t in enumerate(np.arange(.25,3.7,.43)):add(t,bell(P[[0,3,2,4,1,3,5,2][i%8]]*.5,1.3,3.6),.030)          # 주문: 유리잔처럼 옅게
    for i in range(6):add(1.62+.05*i,bell(P[i+2],.7,6),.030)
    add(PEEK-.01,pop(900,.05),.10)
    add(J1-.02,swish(.40),.55);add(L1,thud(105,.2),.42);add(PT-.03,swish(.16,900,4200),.75)
    for q in TAP:add(q,thud(420,.07),.30);add(q,bell(2900,.12,38),.10)                                         # 유리 톡톡
    add(J2-.02,swish(.42),.50);add(L2_,thud(135,.16),.32)
    for a,k in((G1,0),(G2,1)):
        add(a-.34,slide(.30,420,900+150*k),.05);add(a-.07,swish(.16,700,3800),.75);add(a,thud(150,.14),.35)
        for i in range(4+k):add(a+.015+.035*i,bell(P[i+2+k],.8,6),.045)
    add(G1+.05,bell(2637,.5,9),.09);add(G1+.12,bell(3520,.8,6),.09)                                            # 띠링
    for i,q in enumerate(HEART):add(q,pop([523,587,659,784,880,1047,1175][i],.12),.30)
    d=BOOM-SWELL;u=T_(d);am=.6+.4*np.sin(2*np.pi*np.cumsum(9+20*(u/d)**2)/SR);add(SWELL,np.sin(2*np.pi*np.cumsum(150+330*(u/d)**2)/SR)*am*(u/d)**1.2*np.minimum(1,(d-u)/.02),.17);add(SWELL,band(ns(d),200,900)*(u/d)**2*am*np.minimum(1,(d-u)/.02),.35)
    add(BOOM,thud(85,.35),.60);add(BOOM,band(ns(.30),400,6000)*np.exp(-T_(.30)*14),.50);add(BOOM+.02,slide(.42,700,2300),.09)
    for i in range(8):add(BOOM+.03+.045*i,bell(P[i],1.,5),.045)
    last=-1;H=sorted((t,i,v) for L in(0,1) for t,i,v in sims()[L][5])
    for t,i,v in H:
        if t-last<.028 or t>SEC-.6:continue
        last=t;q=min(1,v/1300);k=t<BOOM;add(t,bell([2349,2637,2960,3136,3520,3951][i%6]*(1 if i%3 else .5),.35,13),(.075 if k else .040)*q);add(t,thud(210,.06),.07*q)
    for t in np.arange(BOOM+.10,PLOP-.05,.052):add(t+g.uniform(0,.02),bell(g.choice([2349,2637,3136,3520,3951]),.22,18),.020)
    add(FALL-.38,slide(.66,2100,520),.075);add(PLOP-.02,thud(95,.24),.50);add(PLOP,band(ns(.28),900,6000)*np.exp(-T_(.28)*13),.34)
    for i in range(5):add(PLOP+.05+.07*i,bell([3136,2637,3520,2349,2960][i],.25,16),.028*(1-.13*i))
    add(STAR+.02,pop(760,.10),.24);add(STAR+.30,pop(1050,.05),.08);add(STAR+.58,pop(1050,.05),.08);add(STAR+.76,pop(520,.07,.4),.12)
    add(POPUP+.02,pop(560,.14,2.2),.40);add(POPUP+.05,band(ns(.22),1500,6500)*np.exp(-T_(.22)*16),.22);add(PAY+.74,swish(.14,900,4200),.45)
    add(WINK,bell(2093,.9,5),.075);add(WINK+.07,bell(3136,1.1,4.5),.075)
    a=np.zeros(len(o))
    for (x,_),t in zip(V.VO,VT):i=int(t*SR);a[i:i+len(x)]+=x
    env=np.convolve(np.abs(a),np.ones(3000)/3000,'same');duck=1-.45*np.clip(env/.12,0,1);o=o*duck+a*.62                # 말할 때 효과음은 조금 낮춘다
    o=o[:n]+V.lp(g.normal(size=n),500)*.007;o[-int(.12*SR):]*=np.linspace(1,.25,int(.12*SR));o=np.tanh(o*1.1);o*=.70/np.abs(o).max()
    with wave.open(fn,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
def part(a,b,fn):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-threads','1','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(raw(i/60).tobytes())
    p.stdin.close();assert p.wait()==0
def motion():
    """한 장 사이에 갑자기 튀는 곳 찾기"""
    N=round(SEC*60);P=[pose(i/60) for i in range(N)];out=[]
    for k,l in(('x',14),('y',30),('up',60),('rot',4),('look',9),('pitch',11),('sq',.07),('zoom',.05)):
        d=[abs(b[k]-a[k]) for a,b in zip(P,P[1:])];i=int(np.argmax(d));out.append((k,round(max(d),3),round((i+1)/60,2),[round((j+1)/60,2) for j,v in enumerate(d) if v>l][:12]))
    for s in(-1,1):
        w=np.array([wing(i/60,s) for i in range(N)]);d=np.abs(np.diff(w,axis=0)).max(1);out.append((f'날개{s}',round(d.max(),1),round((d.argmax()+1)/60,2),[round((j+1)/60,2) for j in np.nonzero(d>32)[0]][:12]))
    L=[max(np.hypot((OW[:,0]*0+1),0)) for _ in(0,)];[print(*q) for q in out]
if __name__=='__main__':
    m=sys.argv[1] if len(sys.argv)>1 else ''
    if m=='sheet':sheet(np.linspace(float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4])),sys.argv[5])
    if m=='sound':sound()
    if m=='motion':motion()
    if m=='part':part(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    if m=='video':
        sims();sound();N=round(SEC*60);q=[0,round(N*.5),N]
        [x.wait() for x in[subprocess.Popen([sys.executable,'astro.py','part',str(q[k]),str(q[k+1]),f'as{k}.mp4']) for k in(0,1)]]
        open('as.txt','w').write("file 'as0.mp4'\nfile 'as1.mp4'\n");subprocess.run('ffmpeg -y -loglevel error -f concat -i as.txt -i astro.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart astro.mp4'.split(),check=True)
