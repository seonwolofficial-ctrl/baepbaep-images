"""새해 인사 「양이 좀 적은데?」 (69 문서). python3 yang.py [video|sound|motion|sheet a b n 파일]. 유료 그림 0장
같은 폴더: astro_bird.py(뱁뱁이 뼈대), voice.py(공식 목소리), gaegu-latin.ttf"""
from astro_bird import *
import astro_bird as AB,astro as AS,crack2 as CR,voice as V,sys,subprocess,wave,functools
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;S=.74;GY=1270;SX=765                       # 양 얼굴 자리는 끝까지 그대로
RED,RDK=(230,104,94),(190,68,62);FACE=(254,246,226);HORN=(222,184,128);EAR=(244,190,176)
# ── 시간표 ──
LOOK=2.30;SAY2=2.95;PECK=4.74;PUF1=4.80;NO=5.50;RUB=6.42;PUF2=7.92;BACK=9.05;RUN=9.80;HIT=10.30;STILL=11.25;HAIR_=12.10;POP=12.84;SAY3=13.95;SEC=32.0
sm=lambda k:k*k*(3-2*k)
def K(t,*Q):
    if t<=Q[0][0]:return Q[0][1]
    for (a,u),(b,v) in zip(Q,Q[1:]):
        if t<b:return u+(v-u)*sm((t-a)/(b-a))
    return Q[-1][1]
def jel(d,a,w=21,z=8):return a*math.exp(-d*z)*math.sin(d*w) if d>0 else 0
def blink(t,*A):return min([1]+[K(t,(a,1),(a+.05,.05),(a+.08,.05),(a+.15,1)) for a in A])
BOW1=((-.25,0),(.45,1),(1.35,1),(1.85,-.06),(2.0,0));B3=SAY3+2.75                # 천천히, 깊게, 오래
BOW3=((B3-.30,0),(B3-.12,-.10),(B3+.45,1),(B3+1.75,1),(B3+2.35,-.06),(B3+2.55,0));YES=B3+2.72;NZ=B3+3.95
# ── 반전: 인사하다 말고 털 속에서 복주머니를 꺼내 화면에 던진다 ──
TW0,DUCK,UPP,LD=23.75,24.25,25.05,25.92;THR=26.35;GL=CR.HIT_;BST=CR.FALL;E1=29.45
# 볼 비비기: 다가옴 → 닿으며 서로 눌림 → 위, 아래, 위(점점 느긋하게) → 지그시 기대고 토닥토닥
def near(t):return K(t,(NZ+.26,0),(NZ+.70,1.03),(NZ+.86,1),(UPP-.12,1),(UPP+.12,0))      # 양이 고개를 숙여 옆으로 다가온 정도
def aside(t):return K(t,(NZ+.30,0),(NZ+.62,1),(DUCK+.20,1),(DUCK+.24,0))                 # 뱁뱁이가 왼쪽으로 비켜 앉은 정도
def stroke(t):
    d=t-NZ;return K(d,(.92,0),(1.04,-.25),(1.36,1),(1.44,.96),(1.84,-1),(1.93,-.95),(2.34,.72),(2.42,.70),(2.80,0))
def press(t):
    d=t-NZ;return K(d,(.66,0),(.78,1.35),(.90,.70),(1.0,.9),(1.20,1.15),(1.40,.75),(1.64,1.15),(1.88,.75),(2.12,1.1),(2.38,.8),(2.82,1.25),(3.1,1.2),(DUCK-NZ-.06,1.0),(DUCK-NZ+.05,0))
def pat(t):return sum(K(t-NZ-a,(-.10,0),(-.02,1),(.07,-.35),(.18,0)) for a in(2.62,2.90))
def sur(t):return K(t,(UPP+.04,0),(UPP+.16,1),(E1-.25,1),(E1-.05,0))                    # 양이 깜짝 놀란 정도
# ── 양: 얼굴·다리·몸이 통째로 자란다. 몸은 발밑을 기준으로 G배 ──
def grow(d,k=9.5,w=16):return 0 if d<=0 else 1-math.exp(-d*k)*math.cos(d*w) if d<1.4 else 1
def _wool():
    g=np.random.default_rng(5);B=[(0,0,126,0)];n=13
    for i in range(n):q=2*math.pi*(i+.5)/n+g.uniform(-.05,.05);B.append((121*math.cos(q),110*math.sin(q),50*g.uniform(.94,1.08),q+g.uniform(-.4,.4)))
    for i in range(7):q=2*math.pi*i/7+.3;B.append((74*math.cos(q),66*math.sin(q),44,q))
    hx,hy=640,1120;P=[]                                                       # 마지막에 화면을 채우는 털
    for j in range(17):
        for i in range(12):
            x=-170+i*132+(66 if j%2 else 0)+g.uniform(-18,18);y=-170+j*140+g.uniform(-16,16);d=math.hypot(x-hx,(y-hy)*.8);P.append((x,y,118*g.uniform(.92,1.1),HIT-.04+.66*(d/1300)**.8,hx+(x-hx)*.45,hy+(y-hy)*.45,-math.pi/2+g.uniform(-.7,.7)))
    return B,sorted(P,key=lambda p:p[1]+g.uniform(-60,60))
BODY,FILL=_wool()
def size(t):
    """몸 크기 G와 발밑 x. 콕 → 1.45배, 비빌수록 조금씩, 퐁 → 2.2배"""
    r=K(t,(RUB,0),(PUF2,1));G=1.05+.45*grow(t-PUF1)+.13*r+.035*abs(rubx(t))*(t<PUF2)+.80*grow(t-PUF2,8,13)
    return G,SX+14*grow(t-PUF1)+14*r-123*grow(t-PUF2,8,13)
def head(t):
    """얼굴 크기와 자리(화면 좌표)"""
    G,cx=size(t);wy=wj(t);x=cx-20*(G-1);y=GY-228*G*wy-sup(t);e=grow(t-HIT-.10,6.5,9);x+=(540-x)*e;y+=(875-y)*e;G+=(2.9-G)*e
    s=settle(t);n=near(t);w=stroke(t-.07);return G-.38*s,x+222*n-9*press(t-.03),y+40*s+258*n+26*math.sin(math.pi*cl((t-NZ-.26)/.44))*(-1)+17*w-205*K(t,(UPP-.02,0),(UPP+.16,1.08),(UPP+.30,1),(E1-.4,1),(E1,0))+(5*math.sin(t*70)*K(t,(UPP+.1,1),(UPP+.5,0)) if UPP<t<UPP+.6 else 0)
def bowk(t):return K(t,*[(a+.05,v) for a,v in BOW1]) if t<3 else K(t,*[(a+.08,v) for a,v in BOW3])
def wj(t):
    """털 전체의 눌림(세로 배율)"""
    v=1+.008*math.sin(t*3.1)
    for a,k in((PECK,-.07),(PUF1,.12),(PUF2,.10),(HIT,-.05),(POP,.05)):v+=jel(t-a,k,20,6)
    v-=.06*K(t,(PUF2-.24,0),(PUF2-.03,1),(PUF2+.03,0));v-=.045*bowk(t)
    return v
def settle(t):return K(t,(POP-.02,0),(POP+.40,1.10),(POP+.62,.97),(POP+.82,1))
def rubx(t):
    d=t-RUB;return math.sin(d*2*math.pi*2.6+.35*math.sin(d*5))*K(t,(RUB,0),(RUB+.16,1),(PUF2-.12,1),(PUF2,.0)) if d>0 else 0
def body(t):
    G,cx=size(t);wy=wj(t);wx=1/wy**.7;b=bowk(t);hop=sup(t);o=[]
    for i,(x,y,r,q) in enumerate(BODY):
        X=x+1.2*math.sin(t*2.1+i*1.7);Y=y-205+1.2*math.sin(t*2.5+i*2.3);X+=(-7*rubx(t)+5*b)*(-Y)/300;o.append((cx+X*G*wx,GY+Y*G*wy-hop,r*G,q))
    return o
def fill(t):
    s=settle(t);o=[]
    for i,(x,y,r,b,ox,oy,q) in enumerate(FILL):
        e=grow(t-b,11,19)
        if e<=.02:continue
        X=ox+(x-ox)*e+2.2*math.sin(t*2.1+i*1.7);Y=oy+(y-oy)*e+2.2*math.sin(t*2.5+i*2.3)
        if s>0 and Y<1500:                                                      # 화면을 채웠던 털이 내려앉으며 둥근 윗선이 보인다
            dip=668+150*((X-540)/640)**2;Y2=1500-(1500-Y)*(1500-dip)/(1500+170);Y+=(Y2-Y)*s;Y+=10*bowk(t)*math.sin(X/170)
        o.append((X,Y,r*e,q))
    return o
def black(c,P,g=5):
    c.set_source_rgb(0,0,0)
    for x,y,r,_ in P:c.arc(x,y,r+g,0,7);c.fill()
def red(c,P,g=5,line=6,s=0):
    for x,y,r,q in P:
        c.arc(x,y,max(1,r-g),0,7);col(c,RED);c.fill()
    for i,(x,y,r,q) in enumerate(P[1:] if len(P)<60 else P):
        thin=1-cl(s) if i%5 in(0,2,3) and y<1500 else 1
        if len(P)>100:thin*=cl((math.hypot((x-540)/500,(y-910)/360)-1)*7)*cl(max((x-1000)/50,(80-x)/50,(1150-y)/50,(y-1690)/50))
        if thin<.05 or line==0:continue
        z=r*.56;c.new_path()
        if r>70 and int(q*1000)%5<2:
            for u in np.linspace(0,1,22):a=q-1.5+5.2*u;R_=z*(.86-.56*u);c.line_to(x+R_*math.cos(a),y+R_*math.sin(a))
        else:c.arc(x+r*.10*math.cos(q),y+r*.10*math.sin(q),z,q-.95,q+.75)
        col(c,RDK);c.set_line_width(line*thin*min(1,r/45));c.stroke()
def sup(t):return 30*max(0,math.sin(math.pi*cl((t-PUF1)/.26)))+52*max(0,math.sin(math.pi*cl((t-PUF2)/.32)))
def shead(t):
    """양 고개: (보는 쪽 x, y), 기울기, 눈. y가 +면 내려다봄"""
    b=bowk(t);g=lambda a,z:K(t,(a,0),(a+.18,1),(z,1),(z+.18,0));x=-9*g(LOOK+.50,PECK-.45);y=0
    q=g(PUF1+.42,RUB);x-=10*q;y+=9*q                                             # 1.45배: 살짝 내려다봄
    q=g(RUB+.05,PUF2-.05);x-=8*q;y+=7*q
    q=g(PUF2+.34,HIT-.05);x-=12*q;y+=15*q                                        # 2.2배: 한참 내려다봄
    x+=-13*g(STILL-.05,STILL+.34)+13*g(STILL+.36,STILL+.76);q=g(HAIR_+.12,SAY3-.10);y+=17*q   # 두리번 → 간질간질한 쪽을 내려다봄
    r=2.5*rubx(t)+K(t,(PECK,0),(PECK+.05,5),(PECK+.3,0))-3*g(PUF2+.34,HIT-.05)-7*near(t)-2.2*press(t-.03)+2.6*stroke(t-.07)
    lid=blink(t,1.45,3.7,PUF1+.40,5.95,PUF2+.30,PUF2+1.05,STILL+.0,STILL+.40,HAIR_+.14,POP+.62,SAY3+1.2,YES+.55)
    if .42<t<1.42 or B3+.42<t<B3+1.9 or NZ+.70<t<TW0+.10 or t>E1+.75:lid=0
    x+=-11*g(NZ,NZ+.7)-10*g(TW0+.02,UPP-.12);y+=9*g(NZ,NZ+.7)+5*g(TW0+.02,DUCK-.1)+13*g(DUCK-.05,UPP-.1)+13*g(UPP+.24,THR-.05)
    return x,y,r,lid,b
FK=1.66                                                                   # 얼굴 크기(몸 크기 1일 때)
def sheep_front(c,t):
    """동그란 얼굴, 웃는 인상. 선 굵기는 커져도 거의 그대로"""
    AB.LW=1;px,py,r,lid,b=shead(t);G,x,y=head(t);k=FK*G;L=1+.16*(G-1);w=S*13.5*L/k;px*=.8;c.save();c.translate(x+(px*.55+7*rubx(t)/G)*G,y+(py*.9+34*max(b,-.4))*G);c.rotate(math.radians(r));c.scale(k*(1-.022*press(t-.02)),k*(1+.014*press(t-.02)))
    c.set_line_join(1);c.set_line_cap(1);u=-py*.32-b*3
    for s in(-1,1):                                                             # 귀
        c.save();c.translate(s*58-px*.2,-6+u);c.rotate(math.radians(s*(20+4*math.sin(t*2.6+s))));c.save();c.translate(s*17,0);c.scale(27,15.5);c.arc(0,0,1,0,7);c.restore();paint(c,FACE,True,w);c.save();c.translate(s*21,1);c.scale(14,6.5);c.arc(0,0,1,0,7);c.restore();col(c,EAR);c.fill();c.restore()
    P=[(0,-54),(34,-48),(57,-22),(62,8),(50,37),(26,52),(0,56),(-26,52),(-50,37),(-62,8),(-57,-22),(-34,-48)]
    [c.line_to(*q) for q in cr(P,True)];c.close_path();paint(c,FACE,True,w)
    for s in(-1,1):                                                             # 돌돌 말린 작은 뿔
        hx,hy=s*55-px*.25,-43+u
        for q,h in((24+w*.5,(0,0,0)),(24-w*.5,HORN)):c.arc(hx,hy,q,0,7);col(c,h);c.fill()
        for q in np.linspace(0,1,40):a=-2.9+7.2*q;z=16.5-13*q;c.line_to(hx+s*z*math.cos(a),hy+z*math.sin(a))
        c.set_source_rgb(0,0,0);c.set_line_width(min(w*.8,5));c.stroke()
    T=[(-25,-52,19),(25,-53,19),(0,-60,24)];g=w*.5;v=py*.38+b*4
    for i,h in((1,(0,0,0)),(-1,RED)):
        for a,z,q in T:c.arc(a+px*.15,z+v,q+g*i,0,7);col(c,h);c.fill()
    for a,z,q in T[:2]:c.arc(a+px*.15,z+v+2,q*.5,-2.4,-.9);col(c,RDK);c.set_line_width(w*.6);c.stroke()
    c.save();[c.line_to(*q) for q in cr(P,True)];c.close_path();c.clip()
    for s in(-1,1):                                                             # 볼
        c.save();c.translate(s*41+px,22+py*.7);c.scale(12,7.8);c.arc(0,0,1,0,7);c.restore();col(c,(250,164,160));c.fill()
    c.restore();[c.line_to(*q) for q in cr(P,True)[23:-23]];c.set_source_rgb(0,0,0);c.set_line_width(w);c.stroke()
    n=G**-.30
    for s in(-1,1):
        ex,ey=s*28+px,5+py
        if lid<=0:c.move_to(ex-11,ey+4);c.curve_to(ex-7,ey-9,ex+7,ey-9,ex+11,ey+4);c.set_source_rgb(0,0,0);c.set_line_width(6*n);c.stroke()
        else:c.save();c.translate(ex,ey);c.scale(9.8*(1+.20*sur(t)),max(10.8*lid*(1+.22*sur(t)),3));c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(0,0,0);c.fill()
        if lid>.6:c.set_source_rgb(1,1,1);c.arc(ex-3.2,ey-4,2.9,0,7);c.fill();c.arc(ex+3.4,ey+4.2,1.4,0,7);c.fill()
    X=px*1.15;Y=py*1.05;c.save();c.translate(X,16+Y);c.scale(7,4.8);c.arc(0,0,1,0,7);c.restore();col(c,BEAKC);c.fill()
    if sur(t)>.4:c.save();c.translate(X,33+Y);c.scale(5.6,7.2);c.arc(0,0,1,0,7);c.restore();col(c,(120,52,46));c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(3.4*n);c.stroke()
    else:c.move_to(X-13,25+Y);c.curve_to(X-11,34+Y,X-2,34+Y,X,26+Y);c.curve_to(X+2,34+Y,X+11,34+Y,X+13,25+Y);c.set_source_rgb(0,0,0);c.set_line_width(4.6*n);c.stroke()
    c.restore()
def legs(c,t):
    G,cx=size(t);u=sup(t);z=9.5*(1+.16*(G-1));m=24*G
    for s in(-1,1):
        x=cx+s*50*G
        for lw,k,a,b in((m+2*z,(0,0,0),-90*G,-m/2-z),(m,FACE,-90*G,-m/2-z-9*G),(m,BEAKC,-m/2-z-2*G,-m/2-z)):c.move_to(x,GY+a-u);c.line_to(x,GY+b-u);col(c,k);c.set_line_width(lw);c.stroke()
# ── 뱁뱁이 ──
def pose(t):
    p=dict(x=372,y=GY,yaw=0,look=0,pitch=0,rot=0,sq=1+.011*math.sin(t*4.1),up=0,zoom=1,lid=1,eyes=None,cheek=0,sym=0,opB=0,degB=-10,opA=0,degA=-10);A=lambda k,v:p.__setitem__(k,p[k]+v)
    b=K(t,*BOW1)
    p['pray']=K(t,(1.86,1),(2.14,0)) if t<3 else 0;p['shine']=0
    if t<2.05:A('pitch',66*b);A('sq',-.10*b);A('y',4*b);p['eyes']='shut' if .32<t<1.42 else None
    # 옆의 양을 위아래로 훑어봄
    k=K(t,(LOOK,0),(LOOK+.03,0),(LOOK+.24,1.06),(LOOK+.34,1));back=K(t,(SAY3-.2,0),(SAY3,1)) if t>12 else 0
    if t<HIT+.6:
        A('yaw',44*k);A('look',16*K(t,(LOOK-.05,0),(LOOK+.12,1),(PECK-.5,1),(PECK-.3,.3)))
        A('pitch',K(t,(LOOK+.36,0),(LOOK+.50,-13),(LOOK+.74,-13),(LOOK+.94,18),(LOOK+1.22,18),(LOOK+1.40,4),(PECK-.3,4),(PECK-.15,0)))
        A('rot',K(t,(SAY2+.5,0),(SAY2+.68,-9),(PECK-.72,-9),(PECK-.54,0)))
    def hop(a,b,dx,h,sql=.09):
        A('x',dx*sm(cl((t-a)/(b-a)))*.5+dx*cl((t-a)/(b-a))*.5);u=(t-a)/(b-a)
        if 0<u<1:A('up',4*h*u*(1-u))
        A('sq',K(t,(a-.10,0),(a-.02,-sql),(a+.05,.05),(b-.03,.03),(b,0))-jel(t-b,sql,26,10))
    hop(PECK-.56,PECK-.34,-24,34)                                                # 폴짝 다가가서
    d=t-PECK;q=K(d,(-.26,0),(-.10,-1),(0,1.6),(.045,1.6),(.17,-.35),(.30,0));A('rot',11*q);A('pitch',9*q);A('x',14*q);A('yaw',22*K(d,(-.3,0),(-.1,1),(.2,1),(.4,0)))   # 콕
    q=K(t,(PUF1,0),(PUF1+.09,1),(PUF1+.35,0));A('x',-46*K(t,(PUF1,0),(PUF1+.22,1)));A('up',34*math.sin(math.pi*cl((t-PUF1)/.24)));A('sq',.07*q-jel(t-PUF1-.24,.09,25,9))
    A('pitch',K(t,(PUF1+.30,0),(PUF1+.42,-17),(NO,-17),(NO+.12,6),(NO+.78,6),(NO+.9,0)))
    A('look',21*math.sin((t-NO-.10)*2*math.pi*2.3)*K(t,(NO+.10,0),(NO+.22,1),(NO+.60,.7),(NO+.78,0)))                                                                      # 도리도리: 아직 적음
    # 온몸으로 비비기
    hop(RUB-.36,RUB-.10,118,42);r=rubx(t);m=K(t,(RUB-.05,0),(RUB+.10,1),(PUF2-.02,1),(PUF2+.03,0))
    A('x',(15*r));A('rot',10*r+7*m);A('sq',-.05*m-.022*math.cos((t-RUB)*2*math.pi*5.2)*m);A('look',-22*m);A('up',4*m*abs(r));A('yaw',14*m)
    if RUB+.02<t<PUF2:p['eyes']='squint'
    # 퐁!! 밀려남
    u=cl((t-PUF2)/.40);A('x',-212*(1-(1-u)**2.2));A('up',150*4*u*(1-u)*(t<PUF2+.4));A('rot',-16*math.sin(math.pi*u));A('sq',.12*math.sin(math.pi*u)-jel(t-PUF2-.40,.17,24,8))
    if PUF2<=t<PUF2+.5:A('opA',K(t,(PUF2,0),(PUF2+.08,1),(PUF2+.36,1),(PUF2+.5,0)));p['opB']=p['opA'];p['degA']=p['degB']=-34+20*math.sin((t-PUF2)*46)
    A('rot',-9*K(t,(PUF2+.45,0),(PUF2+.66,1),(BACK-.3,1),(BACK-.12,0)));A('pitch',K(t,(PUF2+.45,0),(PUF2+.62,-27),(BACK-.3,-27),(BACK-.15,4),(BACK+.5,4)));A('look',-60*K(t,(PUF2+.95,0),(PUF2+1.05,1),(BACK+.18,1),(BACK+.30,0)))                    # 올려다보다가 이쪽을 한 번 봄
    # 뒷걸음 → 웅크림 → 뛰어듦
    hop(BACK+.32,BACK+.50,-26,22,.05);c_=K(t,(BACK+.52,0),(RUN-.05,1),(RUN+.03,0));A('sq',-.20*c_);A('rot',-6*c_+16*K(t,(RUN-.03,0),(RUN+.10,1)));A('x',1.8*math.sin(t*80)*c_)
    if t>=RUN:
        u=(t-RUN)/(HIT+.10-RUN);v=min(1,u);A('x',420*v**1.1);A('up',270*v-250*v*v);A('sq',.13*K(t,(RUN,0),(RUN+.08,1)));p['eyes']='squint';p['opA']=p['opB']=K(t,(RUN,0),(RUN+.1,1));p['degA']=p['degB']=-38;A('yaw',12*v);w=K(t,(HIT-.02,0),(HIT+.22,1));p['zoom']=1-.30*w;A('x',40*w);A('rot',10*w)
    p['in']=t>HIT+.75
    if t>=HAIR_-.1:                                                            # 털 속에서 쏙
        p.update(notail=1,zoom=1.1,x=540,y=NEST+HID,yaw=0,look=0,pitch=0,rot=0,up=0,eyes=None,sq=1+.011*math.sin(t*4.1),opA=0,opB=0)
        A('up',K(t,(HAIR_,0),(HAIR_+.11,134),(HAIR_+.20,118),(POP-.16,118),(POP-.06,70)));A('x',K(t,(HAIR_+.26,0),(HAIR_+.35,-14),(HAIR_+.44,12),(HAIR_+.53,0)))
        o=K(t,(POP-.06,0),(POP+.12,1.13),(POP+.25,.96),(POP+.37,1));A('up',(HID-20)*o);A('sq',K(t,(POP,0),(POP+.08,.12),(POP+.22,-.05),(POP+.34,0)))
        q=K(t,(POP+.24,0),(POP+.40,1),(SAY3-.18,1),(SAY3-.02,0));A('pitch',-32*q);A('sq',.02*q)                       # 커다란 양과 눈을 맞춤
        b=K(t,*BOW3);A('pitch',58*b);A('sq',-.09*b);A('up',-16*max(b,-.4))
        p['pray']=K(t,(SAY3-.42,0),(SAY3-.10,1));p['shine']=K(t,(POP+.26,0),(POP+.40,1));p['cheek']=K(t,(POP+.4,0),(POP+.8,.9))
        if B3+.32<t<B3+1.85:p['eyes']='shut'
        q=K(t,(YES-.10,0),(YES,-.4),(YES+.12,1),(YES+.62,1),(YES+.80,0));A('up',16*q);A('sq',.03*q);A('pitch',-6*q)          # 꼭이요!
        a_=aside(t);w=stroke(t);q=press(t);d=t-NZ                                # 볼 비비기: 몸이 볼 쪽으로 기대고, 비빌 때마다 위아래로 밀려 다닌다
        p['x']-=206*a_;A('up',30*math.sin(math.pi*cl((d-.30)/.32)));A('sq',-.07*K(d,(.20,0),(.29,1),(.36,0))-jel(d-.62,.09,24,10))
        g_=K(d,(0,0),(.16,1),(.60,1),(.74,0));A('look',26*g_);A('pitch',-20*g_)                                                       # 다가오는 얼굴을 올려다봄
        A('x',13*q);A('rot',6.5*q+3.4*w);A('up',23*w-9*min(1,q));A('sq',.040*q+.020*w);A('look',9*min(1,q));A('pitch',-7*w+3*q)
        A('sq',.022*K(d,(2.60,0),(2.86,1),(3.10,-.7)))                                                                              # 후우 하고 편안해짐
        if t>NZ+.2:p['pray']=K(t,(NZ+.22,1),(NZ+.46,0))
        if t<DUCK+.1:p['opB']=K(d,(.60,0),(.80,1),(TW0-NZ+.34,1),(DUCK-NZ-.02,0));p['degB']=-12-9*w+17*pat(t)+3*math.sin(d*3)*(d>.8)
        if NZ+.70<t<TW0:p['eyes']='smile'
        if t>=TW0:                                                             # 문득 정색 → 털 속으로 쏙 → 복주머니를 들고 솟음 → 던짐 → 태연
            q=K(t,(TW0,0),(TW0+.07,1));p['shine']*=1-q;A('sq',.04*jel(t-TW0,1,20,7)+.03*K(t,(TW0,0),(TW0+.06,1),(TW0+.2,0)));p['pray']=0
            A('sq',-.12*K(t,(DUCK-.12,0),(DUCK-.02,1),(DUCK+.04,0)))
            if t<UPP:A('up',-400*K(t,(DUCK,0),(DUCK+.17,1)))
            else:A('up',-400*(1-K(t,(UPP-.02,0),(UPP+.14,1.10),(UPP+.26,.97),(UPP+.36,1))));A('sq',K(t,(UPP,0),(UPP+.08,.10),(UPP+.24,-.06),(UPP+.38,0)))
            h=K(t,(UPP+.3,0),(UPP+.45,1),(THR-.05,1),(THR,0));l=K(t,(LD,0),(LD+.18,1),(THR-.10,1.1),(THR-.01,0));f=K(t,(THR-.08,0),(THR+.05,1),(THR+.14,1.1),(THR+.6,1),(THR+1.0,0))
            A('x',2.4*math.sin(t*84)*h+3.5*math.sin(t*95)*l);A('rot',(2.6*math.sin(t*6.2)+.8*math.sin(t*70))*h*(1-min(1,l)));A('sq',-.04*h-.17*l+.12*K(t,(THR-.06,0),(THR+.03,1),(THR+.16,0)));p['zoom']+=.42*f;A('up',-34*f);A('pitch',14*f)
            o_=K(t,(UPP-.05,0),(UPP,1),(THR+.62,1),(THR+.9,0)) if t>UPP-.06 else 0;p['opA']=o_;p['opB']=max(o_,p['opB'] if t<UPP-.2 else 0);p['degA']=K(t,(LD,-38),(THR-.08,-46),(THR+.05,26),(THR+.2,34))+2.5*math.sin(t*62)*h
            if t>UPP-.2:p['degB']=p['degA']
            if UPP+.2<t<GL+.25:p['eyes']='squint'
            p['cheek']*=1-.5*q
            q=K(t,(E1-.02,0),(E1+.16,1.1),(E1+.28,1));A('rot',-6*q);A('look',9*q)
            A('sq',-.05*K(t,(BON,0),(BON+.04,1),(BON+.16,0)))
    p['lid']=min(p['lid'],blink(t,2.02,LOOK+.02,SAY2+.30,PUF1+.48,5.98,PUF2+.52,PUF2+.70,BACK+.1,POP+.80,SAY3+.55,SAY3+1.9,B3+2.0,YES+.5,TW0+.22,E1-.35,E1+.62))
    for (o,Sy),a in zip(VO,VT):
        if a-.05<t<a+len(o)/V.SR+.1:A('sq',-.014*sum(math.exp(-((t-a-u-.03)/.035)**2) for u,_ in Sy))
    q=p['yaw']+p['look'];p['sym']=sm(cl(1-abs(q)/10));return p
NEST=1676;HID=360
LN=[('새해 복, 많이 받으세요.',dict(rate=1.22,pause=.12)),('양이 좀 적은데?',dict(rate=1.05,con=1.15)),('새해 복, 원하는 만큼, 양껏 받으세요.',dict(rate=.98,con=1.1,pause=.5)),('꼭이요!',dict(rate=.92,con=1.2)),('받았죠?',dict(rate=1.0,con=1.1))]
VO=[V.line(a,**k) for a,k in LN];VT=[.30,SAY2,SAY3,YES,E1]
@functools.lru_cache(None)
def tail():
    o=[];a=v=0;pv=None
    for i in range(int(SEC*240)+8):
        p=pose(i/240);q=(p['x']+p['look']*4+p['rot']*5,-p['up']+(1-p['sq'])*240);pv=pv or q;vx,vy=[cl((m-n)*240,-1500,1500) for m,n in zip(q,pv)];pv=q;g=cl(vy*.022-vx*.02,-20,20);v+=(361*(g-a)-2*.32*19*v)/240;a+=v/240;o.append(a)
    return o
# ── 글자: '양'만 붉게 ──
F_=lambda z,b='Bold':ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{b}.ttc',z,index=1)
TX=[(-1,LOOK+.15,(('새해 복',100),('많이 받으세요',100)),430),(SAY2,PECK-.02,(('*양*이 좀 적은데?',112),),520),(SAY3-.04,DUCK,(('새해 복, 원하는 만큼',92),('*양*껏 받으세요',124)),262),(E1-.03,99,(('받았죠?',132),),300)]
@functools.lru_cache(None)
def txt(i):
    im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im);y=TX[i][3]
    for s,z in TX[i][2]:
        f=F_(z);x=540-d.textlength(s.replace('*',''),font=f)/2
        for j,q in enumerate(s.split('*')):d.text((x,y),q,font=f,fill=RED if j%2 else (22,22,22),anchor='lm');x+=d.textlength(q,font=f)
        y+=136
    a=bytearray(np.dstack([np.array(im)[...,::-1],np.full((H,W),255,np.uint8)]).tobytes());return C.ImageSurface(C.FORMAT_RGB24,W,H,data=a,stride=W*4),a
@functools.lru_cache(None)
def mark(k):
    im=Image.new('RGBA',(W,H));ImageDraw.Draw(im).text((40,1640),'@baepbaep_official',font=ImageFont.truetype('gaegu-latin.ttf',32),fill=(255,226,220,215) if k else (165,165,165,255));a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return C.ImageSurface(C.FORMAT_ARGB32,W,H,data=a,stride=W*4),a
def text(c,t):
    for i,(a,b,_,y) in enumerate(TX):
        y+=68*(i!=1)
        if a<=t<b:d=t-a;k=1 if a<0 else 1-.14*math.exp(-d*26)*math.cos(d*30);c.save();c.translate(540,y);c.scale(k,k);c.translate(-540,-y);c.set_source_surface(txt(i)[0],0,0);c.paint();c.restore()
def birdx(c,p,t):p=dict(p);p['sway']=tail()[max(0,round(t*240))];p['hair']=p['sway']*1.1;x,y=p.pop('x'),p.pop('y');p.pop('in');bird(c,x,y,p,None,S)
def collar(t):
    """뱁뱁이 앞을 덮는 털"""
    b=grow(t-HAIR_+.12);w=4*math.sin(t*2.2);j=-14*jel(t-POP,1,20,6);o=[]
    for i,(x,y,r) in enumerate(((336,1634,116),(744,1636,116),(442,1614,94),(638,1616,96),(540,1624,98))):o.append((x-206*aside(t)+w*math.sin(i),y+10+j+3*math.sin(t*2.4+i),r,-math.pi/2+(i-2)*.3))
    return o
@functools.lru_cache(None)
def yes():
    im=Image.new('RGBA',(W,H));ImageDraw.Draw(im).text((918,1420),'꼭이요!',font=F_(74),fill=(255,250,240,255),anchor='mm');a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return C.ImageSurface(C.FORMAT_ARGB32,W,H,data=a,stride=W*4),a
JADE,JADD,CRM=(98,182,172),(66,140,134),(255,247,222);BON=30.05
def pouch(c,x,y,r,deg=0,sx=1,sy=1,lw=9):
    """복주머니: 통통한 몸, 오므린 목, 주름진 입, 노란 끈과 술, 가운데 복"""
    c.save();c.translate(x,y);c.rotate(math.radians(deg));c.scale(r*sx,r*sy);w=lw/r;Y=(255,208,92)
    def st(f,z=1):col(c,f);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(w*z);c.stroke()
    P=[(-.30,-.80),(-.46,-1.02),(-.58,-1.22),(-.40,-1.18),(-.24,-1.30),(-.08,-1.19),(.08,-1.31),(.24,-1.19),(.42,-1.28),(.56,-1.18),(.45,-1.0),(.30,-.80)]
    [c.line_to(*q) for q in cr(P)];c.close_path();st(JADE)
    for a in(-.2,0,.2):c.move_to(a*.9,-.86);c.line_to(a*1.35,-1.07);col(c,JADD);c.set_line_width(w*.8);c.stroke()
    B=[(0,-.80),(.30,-.76),(.72,-.42),(.98,.10),(.86,.60),(.42,.88),(0,.93),(-.42,.88),(-.86,.60),(-.98,.10),(-.72,-.42),(-.30,-.76)]
    [c.line_to(*q) for q in cr(B,True)];c.close_path();st(JADE)
    for s in(-1,1):c.move_to(s*.16,-.66);c.curve_to(s*.24,-.52,s*.34,-.44,s*.46,-.36);col(c,JADD);c.set_line_width(w*.8);c.stroke()
    for s in(-1,1):                                                             # 끈과 술
        c.move_to(s*.18,-.78);c.curve_to(s*.62,-.92,s*.98,-.72,s*.92,-.38);c.set_source_rgb(0,0,0);c.set_line_width(.075+w*1.5);c.stroke_preserve();col(c,Y);c.set_line_width(.075);c.stroke()
        c.save();c.translate(s*.92,-.38);c.rotate(math.radians(-s*8));c.move_to(-.07,0);c.line_to(.07,0);c.line_to(.13,.30);c.line_to(-.13,.30);c.close_path();st(Y,.8);c.restore()
    c.save();c.translate(0,-.79);c.scale(.40,.095);c.arc(0,0,1,0,7);c.restore();st(Y)
    c.arc(0,.16,.47,0,7);st(CRM,.8);im=bok();c.save();c.translate(0,.16);z=.74/300;c.scale(z,z);c.set_source_surface(im[0],-150,-150);c.paint();c.restore()
    c.arc(-.66,.02,.24,math.radians(165),math.radians(235));c.set_source_rgb(1,1,1);c.set_line_width(.07);c.stroke();c.restore()
@functools.lru_cache(None)
def bok():
    im=Image.new('RGBA',(300,300));ImageDraw.Draw(im).text((150,146),'복',font=F_(270,'Black'),fill=(214,76,66,255),anchor='mm');a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return C.ImageSurface(C.FORMAT_ARGB32,300,300,data=a,stride=1200),a
def held(t):
    """머리 위 복주머니(그림보다 크고 무겁다)"""
    p=pose(t);X,Y=world(p['x'],p['y'],p,None,S,0,250);r=176;d=p['rot']*1.5+3*math.sin(t*6.2-.7)*K(t,(UPP+.3,0),(UPP+.5,1));a=math.radians(d);j=jel(t-UPP-.12,.16,22,7);return X+r*.86*math.sin(a),Y-r*.84*math.cos(a)+8,r,d,1+j,1-j
_g=np.random.default_rng(12);LUCK=[(int(_g.choice(4,p=(.36,.34,.16,.14))),_g.uniform(0,6.283),_g.uniform(500,2700),_g.uniform(34,66),_g.uniform(-4,4),_g.uniform(.8,1.3) if i%5==0 else _g.uniform(-.35,.25),(0,.07,.16)[i%3]) for i in range(120)]
RAIN=[(int(_g.choice(4,p=(.36,.34,.16,.14))),(_g.uniform(25,215) if i%2 else _g.uniform(865,1055)),BST+.55+_g.uniform(0,2.9),_g.uniform(26,46),_g.uniform(420,640),_g.uniform(-3,3),_g.uniform(0,6)) for i in range(46)]
def finale(c,s,t):
    """던진 복주머니 → 액정에 쾅 → 금 → 와장창 깨지며 복이 쏟아짐"""
    if THR<=t<BST:
        x0,y0,r0,d0,_,_=held(THR-.001);cx,cy=CR.CC
        if t<GL:u=(t-THR)/(GL-THR);r=r0/(1-(1-r0/600)*u);pouch(c,x0+(cx-x0)*u,y0+(cy-y0)*u-60*math.sin(math.pi*u),r,d0+(12-d0)*u,1,1+.08*u,9+5*u)
        else:e=t-GL;j=math.exp(-e*10)*math.cos(e*30);q=1+.010*math.sin(t*92)*cl((t-CR.C2)/.05);pouch(c,cx,cy+34*cl((t-GL-.3)/1.2),420*q,12,1+.26*j,1-.20*j,14)
    if GL<=t<BST:c.save();c.identity_matrix();CR.draw(c,t);c.restore()
    d=t-BST
    if d<0:return
    for k,x,b,r,v,w,h in RAIN:                                                  # 살랑살랑 계속 내리는 복
        e=t-b
        if e>0:
            Y=-60+v*e
            if Y<1990 and not(t>E1-.3 and 190<Y<410 and 250<x<830):AS.item(c,k,x+16*math.sin(e*2.6+h),Y,r,.45*math.sin(e*3+h),math.cos(e*w*2) if k==0 else 1)
    for k,a,v,r,w,vz,dl in sorted(LUCK,key=lambda q:q[5]):
        e=d-dl
        if e<=0:continue
        if vz>.5:
            z=1-vz*e*.95
            if z<.2:continue
            dz=1/z
        else:dz=1+vz*cl(e)
        q=v*.12+v*(1-math.exp(-e*2.7))/2.7;x=CR.CC[0]+q*math.cos(a)*(1 if vz<.5 else 1+(dz-1)*.5);Y=CR.CC[1]+q*math.sin(a)*1.2-90*e+820*e*e
        if -300<x<W+300 and Y<2300:AS.item(c,k,x,Y,r*dz*min(1,.35+e/.16),w*e,math.cos(e*9) if k==0 else 1)
    if d<1.7:CR.fall(c,t)
    if t>BON-.45:                                                               # 마지막 동전 하나가 머리 위에 톡
        p=pose(t);X,Y=world(p['x'],p['y'],p,None,S,34,236);e=t-BON
        Y=Y-22-(1500*(-e)**1+0 if e<0 else 60*abs(math.sin(e*9))*math.exp(-e*6));AS.item(c,0,X,Y,40,0 if e>0 else e*3,1 if e>0 else math.cos(e*14))
def pops(c,t):
    """꼭이요! 와 마음 하나"""
    d=t-YES;out=K(t,(NZ-.10,1),(NZ+.04,0))
    if d<=0 or out<.02:return
    c.save();c.translate(540,1440);c.scale(out,out);c.translate(-540,-1440);pops_(c,t,d);c.restore()
def heart_(c):
    c.move_to(0,.88);c.curve_to(-.45,.55,-1.05,.18,-1.05,-.36);c.curve_to(-1.05,-.72,-.8,-.9,-.54,-.9);c.curve_to(-.28,-.9,-.08,-.74,0,-.5);c.curve_to(.08,-.74,.28,-.9,.54,-.9);c.curve_to(.8,-.9,1.05,-.72,1.05,-.36);c.curve_to(1.05,.18,.45,.55,0,.88);c.close_path();col(c,(255,205,205));c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(.135);c.stroke()
    c.arc(-.5,-.38,.28,math.radians(190),math.radians(250));c.set_source_rgb(1,1,1);c.set_line_width(.13);c.stroke();c.restore()
def coo(c,t):
    """지그시 기댔을 때 둘 사이에서 떠오르는 작은 마음 둘"""
    for a,x,s in((2.45,232,56),(2.80,318,38)):
        d=t-NZ-a;o=K(t,(TW0,1),(TW0+.10,0))
        if d>0 and o>.02:k=(1-math.exp(-d*11)*math.cos(d*17))*o;c.save();c.translate(x+9*math.sin(d*3.2),1085-78*(1-math.exp(-d*1.8)));c.rotate(math.radians(-10+8*math.sin(d*2.6)));c.scale(s*k,s*k);heart_(c)
def pops_(c,t,d):
    k=1-math.exp(-d*13)*math.cos(d*20);c.save();c.translate(918,1420);c.rotate(math.radians(-7+2*math.sin(t*2.4)));c.scale(k,k);c.translate(-918,-1420);c.set_source_surface(yes()[0],0,0);c.paint();c.restore()
    d-=.16
    if d<=0:return
    k=(1-math.exp(-d*11)*math.cos(d*17))*(1+.05*math.sin(d*5));e=1-math.exp(-d*6);c.save();c.translate(540-345*e,1480-60*e-6*math.sin(t*2.2));c.rotate(math.radians(-14+4*math.sin(t*2.1)));c.scale(74*k,74*k)
    heart_(c)
def surf(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint()
    for k0,A_ in zip((GL,CR.C2,BST),(46,16,34)):
        e=t-k0
        if 0<=e<.5:q=A_*math.exp(-e*9);c.translate(q*math.sin(e*88),q*math.cos(e*71))
    text(c,t);p=pose(t)
    F=fill(t);full=t>HIT+.80
    if not full:
        c.set_source_surface(mark(0)[0],0,0);c.paint();legs(c,t);B=body(t);black(c,B);red(c,B,line=6.5)
        under=t<RUN
        if under:sheep_front(c,t)
        if not p['in']:birdx(c,p,t)
        if F:black(c,F);red(c,F,line=8)
        if not under:sheep_front(c,t)
        if RUN<=t<HIT+.05:birdx(c,p,t)
    else:
        black(c,F);red(c,F,line=8,s=settle(t));sheep_front(c,t)
        if UPP-.02<t<THR:h=held(t);c.save();c.rectangle(-60,-60,W+120,1620);c.clip();pouch(c,h[0],h[1],h[2],h[3],h[4],h[5]);c.restore()
        if t>=HAIR_-.05:
            L=collar(t);c.push_group();c.save();c.rectangle(0,0,W,1620);c.clip();birdx(c,p,t);c.restore();c.set_operator(C.OPERATOR_ATOP);black(c,L);c.set_operator(C.OPERATOR_OVER);c.pop_group_to_source();c.paint();red(c,L,line=0);pops(c,t);coo(c,t)
        c.set_source_surface(mark(1)[0],0,0);c.paint();finale(c,s,t)
    return s
def fast(t):return THR<t<GL or DUCK+.02<t<DUCK+.15 or RUN<t<HIT+.03 or PUF2<t<PUF2+.3 or POP-.05<t<POP+.14
def raw(t):
    n=8 if fast(t) else 1;a=np.zeros((H,W,4),np.float32)
    for i in range(n):s=surf(t+(i-(n-1)/2)/n/60*.55);s.flush();a+=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)
    return (a/n).round().astype(np.uint8)
def sheet(T,fn,n=8,w=230,box=(0,0,1080,1920)):
    h=w*(box[3]-box[1])//(box[2]-box[0]);Z=Image.new('RGB',(n*(w+4),-(-len(T)//n)*(h+4)),'gray')
    for j,t in enumerate(T):im=Image.fromarray(raw(t)[...,2::-1]).crop(box).resize((w,h),Image.LANCZOS);ImageDraw.Draw(im).text((4,3),f'{t:.2f}',font=F_(15,'Medium'),fill=(20,60,200));Z.paste(im,(j%n*(w+4),j//n*(h+4)))
    Z.save(fn)
def sound(fn='yang.wav'):
    """전부 직접 합성. 말소리는 뱁뱁이 공식 목소리, 양은 낮은 '메'"""
    SR=44100;n=int(SEC*SR);o=np.zeros(n+SR*3);g=np.random.default_rng(3);T_=lambda d:np.arange(int(d*SR))/SR
    def add(t,x,v):i=int(t*SR);o[i:i+len(x)]+=x*v
    band=lambda x,a,b:V.lp(x,b)-V.lp(x,a);ns=lambda d:g.normal(size=int(d*SR))
    def bell(f,d=.9,k=5):u=T_(d);return (np.sin(2*np.pi*f*u)+.3*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*7))*np.exp(-u*k)*np.minimum(1,u/.003)
    def pop(f,d=.12,s=1.7,k=26):u=T_(d);return np.sin(2*np.pi*(f*u+f*s*u*u*3))*np.exp(-u*k)*np.minimum(1,u/.003)*np.minimum(1,(d-u)/.02)
    def thud(f=120,d=.16):u=T_(d);return np.sin(2*np.pi*(f*u-f*1.6*u*u))*np.exp(-u*26)*np.minimum(1,u/.003)
    def swish(d,a=500,b=2600):return band(ns(d),a,b)*np.sin(np.pi*T_(d)/d)**1.8
    def baa(d=.52,f=196):
        u=T_(d);f_=f*(1-.10*u/d)*(1+.03*np.sin(2*np.pi*8.5*u));ph=2*np.pi*np.cumsum(f_)/SR;x=sum(np.sin(ph*h)*np.exp(-((h*f-620)/330)**2)+.5*np.sin(ph*h)*np.exp(-((h*f-1750)/420)**2)+.25*np.sin(ph*h)*(h<3) for h in range(1,16));return x/3*(.72+.28*np.sin(2*np.pi*8.5*u))*np.minimum(1,u/.05)*np.minimum(1,(d-u)/.16)
    add(PECK-.56,pop(420,.07,.8),.16);add(PECK,thud(430,.07),.34);add(PUF1,pop(500,.15),.46)
    for i in range(4):add(PUF1+.05+.05*i,pop(620+90*i,.08),.14)
    add(RUB-.10,thud(150,.1),.18);t=RUB+.08;i=0
    while t<PUF2-.12:add(t,swish(.17,700+30*i,3400),.42);t+=.192;i+=1
    for i in range(6):add(RUB+.42+.17*i,pop(560+70*i,.08),.20)
    add(PUF2,pop(270,.26,1.3,13),.62);add(PUF2,thud(90,.25),.36)
    for i in range(9):add(PUF2+.05+.035*i,pop(g.uniform(380,680),.09),.13)
    add(PUF2+.40,thud(140,.14),.34);add(BACK+.50,thud(210,.08),.18);add(RUN-.02,swish(.42,500,3200),.65);add(HIT+.02,thud(80,.3),.42);add(HIT+.02,band(ns(.7),200,1500)*np.exp(-T_(.7)*5),.42)
    add(HIT+.04,pop(150,.45,.9,7),.55)
    for i in range(20):add(HIT+.08+.034*i,pop(g.uniform(230,520),.10),.12*(1-.02*i))
    add(STILL+.42,baa(),.30);add(HAIR_+.02,pop(760,.10),.26);add(HAIR_+.30,pop(1000,.05),.08);add(HAIR_+.42,pop(1000,.05),.08);add(POP,pop(520,.14,2.2),.44);add(POP+.04,swish(.55,250,1500),.55)
    for i,(b,f) in enumerate(((0,523),(1,784),(2,1047),(3,784),(4,587),(5,880),(6,1175),(7,880),(8,494),(9,784),(10,988),(11,784),(12,523),(13,784),(14,1047),(15,1319),(16,1568),(18,2093))):add(SAY3+.05+.40*b,bell(f,1.8,2.6),.030)      # 인사하는 동안 잔잔한 오르골
    add(YES+.16,pop(700,.12,2),.22);add(YES+.18,bell(2093,1.2,4),.05)
    add(NZ+.30,pop(420,.08,.8),.14);add(NZ+.72,pop(330,.14,.8,20),.26)
    for a,b in((1.04,.30),(1.46,.36),(1.95,.38)):add(NZ+a,swish(b,350,1900),.34)
    for a in(2.62,2.90):add(NZ+a,thud(190,.09),.16)
    add(NZ+2.46,pop(760,.10,1.6),.13);add(NZ+2.81,pop(920,.09,1.6),.10)
    add(TW0,pop(1250,.05,.4),.16)
    add(DUCK,pop(600,.13,-.9),.34)
    for i in range(5):add(DUCK+.24+.10*i,swish(.10,500,2400),.40)
    add(UPP,pop(330,.22,1.9,14),.55);add(UPP+.12,thud(120,.2),.36)
    d=THR-.08-LD;u=T_(d);add(LD,np.sin(2*np.pi*np.cumsum(140+190*(u/d)**2)/SR)*(u/d)**1.2*(.6+.4*np.sin(2*np.pi*22*u)),.18)
    d=GL-THR+.08;u=T_(d);add(THR-.08,V.lp(ns(d),3800)*np.sin(np.pi*u/d)**.8*(.5+u/d),.9)
    u=T_(.5);add(GL,np.sin(2*np.pi*(120*u-95*u*u))*np.exp(-u*9),1.0);add(GL,V.lp(ns(.18),4200)*np.exp(-T_(.18)*26),.9)
    for x_,v in((0,.7),(.36,.8),(.68,.9)):                                       # 쩌적... 쩌저적... 쩍
        b_=CR.C1+x_*(CR.C2-CR.C1)
        for i in range(7):add(b_+.022*i+g.uniform(0,.008),band(ns(.03),1500,7000)*np.exp(-T_(.03)*110),v)
    for k0,cn in zip((CR.C2,BST),(22,70)):
        for d_,v_ in((0,.6),(.018,.4),(.037,.5),(.071,.3)):add(k0+d_,ns(.05)*np.exp(-T_(.05)*90),v_)
        for _ in range(cn):f=g.uniform(2600,6800);u=T_(.22);add(k0+g.uniform(.02,.34 if k0<BST else .7),np.sin(2*np.pi*f*u)*np.exp(-u*g.uniform(20,40)),g.uniform(.03,.07))
    add(BST,thud(85,.35),.8);add(BST,V.lp(ns(.6),2400)*np.exp(-T_(.6)*6),.45)
    for i,f in enumerate((523.3,659.3,784,1046.5,1318.5,1568,2093)):add(BST+.05+.05*i,bell(f,1.6,2.6),.085)
    for i in range(34):add(BST+.25+g.uniform(0,3.0),bell(g.choice([2349,2637,2960,3136,3520,3951]),.3,14),.022)
    add(BON,bell(2637,.5,9),.09);add(BON,thud(320,.06),.14)
    a=np.zeros(len(o))
    for (x,_),t in zip(VO,VT):i=int(t*SR);a[i:i+len(x)]+=x
    env=np.convolve(np.abs(a),np.ones(3000)/3000,'same');o=o*(1-.45*np.clip(env/.12,0,1))+a*.62
    o=o[:n]+V.lp(g.normal(size=n),500)*.007;o[-int(.12*SR):]*=np.linspace(1,.25,int(.12*SR));o/=np.abs(o[:int((THR-.2)*SR)]).max();o=np.tanh(o*2.2);o*=.60/np.abs(o).max()
    with wave.open(fn,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
def part(a,b,fn):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-threads','1','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(raw(i/60).tobytes())
    p.stdin.close();assert p.wait()==0
def motion():
    """한 장 사이에 갑자기 튀는 곳"""
    N=round(SEC*60);P=[pose(i/60) for i in range(N)]
    for k,l in(('x',16),('up',40),('rot',4),('yaw',9),('look',10),('pitch',11),('sq',.06),('opA',.3)):
        d=[abs(b[k]-a[k]) for a,b in zip(P,P[1:])];i=int(np.argmax(d));print(k,round(max(d),3),round((i+1)/60,2),[round((j+1)/60,2) for j,v in enumerate(d) if v>l][:14])
    Q=np.array([shead(i/60)[:3] for i in range(N)]);Q=np.c_[Q,[head(i/60) for i in range(N)]];d=np.abs(np.diff(Q,axis=0));print('양 얼굴',d.max(0).round(1),((d.argmax(0)+1)/60).round(2))
if __name__=='__main__':
    m=sys.argv[1] if len(sys.argv)>1 else ''
    if m=='sheet':sheet(np.linspace(float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4])),sys.argv[5])
    if m=='sound':sound()
    if m=='motion':motion()
    if m=='part':part(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    if m=='video':
        sound();N=round(SEC*60);q=[0,round(N*.56),N]
        [x.wait() for x in[subprocess.Popen([sys.executable,'yang.py','part',str(q[k]),str(q[k+1]),f'y{k}.mp4']) for k in(0,1)]]
        open('y.txt','w').write("file 'y0.mp4'\nfile 'y1.mp4'\n");subprocess.run('ffmpeg -y -loglevel error -f concat -i y.txt -i yang.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart yang.mp4'.split(),check=True)
