"""멈추면 나오는 2027 운세(62 문서). python3 fortune.py [cards|sheet|video]. 유료 그림 0장. 점성술사 편(astro.py)의 뼈대·모자·날개를 그대로 쓴다
0.1초(60장 기준 6장)마다 운세가 통째로 바뀐다. 겹침·번짐이 없어 어디서 멈춰도 한 장이 깨끗하다. 바탕·구슬 밝기는 고정(번쩍임 방지)"""
import astro as A,sys,subprocess,functools,wave
from astro import *
import astro_bird as Q
from clean_turn import hat_chain
SEC=12.;HOLD=4;S=.86;GY=1136;BX,BY,BR=540,1272,352;BG=(238,232,252);tau=2*math.pi
JUA='/home/claude/c/f/Jua-Regular.ttf'
from fortune_list import CARD
JK=len(CARD)-1
def order():
    """누구나 고르게 한두 번, 대박만 한 번. 같은 운세는 40칸 넘게 띄우고, 같은 그림이 이어서 나오지 않게 한다"""
    n=round(SEC*60/HOLD);JP=round(6.8*60)//HOLD
    for seed in range(27,2000):
        g=np.random.default_rng(seed);cnt=dict.fromkeys(range(JK),0);cap=dict.fromkeys(range(JK),2);o=[]
        for k in range(n):
            if k==JP:o.append(JK);continue
            ban=set(o[-40:])|(set(o[:40-(n-1-k)]) if n-1-k<40 else set());last=CARD[o[-1]][2] if o else '';c=[v for v in range(JK) if v not in ban and cnt[v]<cap[v] and CARD[v][2]!=last and not(k==n-1 and CARD[v][2]==CARD[o[0]][2])]
            if not c:break
            z=[v for v in c if cnt[v]==0];v=int(g.choice(z if z and (len(z)>=n-k-2 or g.random()<.62) else c));o.append(v);cnt[v]+=1
        if len(o)==n and min(cnt.values())>0:return o
    raise SystemExit('순서를 못 찾음')
ORD=order()
def idx(t):return ORD[int(round(t*60))//HOLD%len(ORD)]
# ── 몸짓: 12초가 이음매 없이 이어지도록 모두 12초의 약수로 ──
def spread(t):return K(t,(OP0-.10,0),(OP0+.10,1),(OP0+.52,1),(OP0+1.0,0))
def wave_(t,s):
    t%=SEC;a=tau*t/1.5+.5*math.sin(tau*t/6)+(0 if s<0 else math.pi*.86);z=1+.18*math.sin(tau*t/4);k=spread(t);e=K(t,(OP0-.22,0),(OP0-.06,1),(OP0+.08,0));g=(-26+6*math.sin((t-OP0)*17)*math.exp(-max(0,t-OP0)*4))
    return (66+24*z*math.sin(a))*(1-k)+g*k+14*e,(30+22*z*math.cos(a))*(1-k)+4*k+30*e
def pose(t):
    a=tau*t/1.5+.5*math.sin(tau*t/6)
    p=dict(x=540+9*math.sin(a-.9),y=GY,yaw=0,look=7*math.sin(a*1-.4),pitch=5+4*math.sin(tau*t/.75-.5),rot=3*math.sin(a-.7),sq=1+.014*math.sin(tau*t/.75),up=0,zoom=1,sym=0,lid=1,bur=False,front=0,cheek=0)
    t%=SEC;p['look']+=K(t,(.10,0),(.22,-17),(.40,-17),(.54,15),(.70,15),(.80,0));p['rot']+=K(t,(.10,0),(.24,-3),(.40,-3),(.56,3),(.70,3),(.80,0))
    e=K(t,(OP0-.18,0),(OP0-.04,1),(OP0+.05,0));u=K(t,(OP0-.02,0),(OP0+.12,1),(OP0+.34,.25),(OP0+.60,0));p['sq']+=-.055*e+.05*u+jel(t-OP0-.34,.035,20,6);p['pitch']+=9*e-10*u;p['up']+=16*u
    p['lid']=blink(t,.44,11.9-.35);return p
@functools.lru_cache(None)
def hatc():return hat_chain(lambda t:(lambda p:p['look']*.9+p['rot']*1.1)(pose(t)),SEC*2+1,lambda t:(lambda p:260*(p['sq']-1)-p['pitch']*1.2)(pose(t)))
def face(p,k,t=5):
    if t<OP0+.02 or t>CL0+.25:p['sym']=sm(cl(1-abs(p['look'])/10));return     # 천막 안에서는 멀뚱한 얼굴
    p['sym']=sm(cl(1-abs(p['look'])/10))
    if k in('smile','love'):p['eyes']='smile'
    if k=='love':p['cheek']=1
    if k=='shut':p['eyes']='shut'
    if k in('squint','joy'):p['eyes']='squint';p['cheek']=k=='joy'
    if k=='wink':p['eyes']='peek';p['peek']=1
    if k=='grave':p['lid']=.5;p['pitch']+=3
def ln(c,f,w=7):col(c,f);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(w);c.stroke()
def rr(c,x,y,w,h,r):
    c.new_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def icon(c,k,x,y):
    c.save();c.translate(x,y);bk=lambda w:(c.set_source_rgb(0,0,0),c.set_line_width(w),c.stroke())
    if k in('coin','heart','star','clover','jack'):A.item(c,dict(coin=0,heart=1,star=2,clover=3,jack=2)[k],0,0,84 if k!='clover' else 78,0)
    if k=='jack':
        for q,r,z in((-1,150,.42),(1,150,.42)):A.item(c,0,q*r,16,84*z*1.2,0)
    if k=='fish':
        c.new_path();c.move_to(66,-2);c.curve_to(84,-26,104,-40,122,-42);c.curve_to(112,-12,112,14,124,46);c.curve_to(104,42,84,28,66,10)
        c.curve_to(36,56,-52,66,-98,24);c.curve_to(-116,8,-116,-10,-98,-24);c.curve_to(-52,-64,36,-56,66,-2);c.close_path();ln(c,(236,170,92))
        c.arc(-70,-10,8,0,7);c.set_source_rgb(0,0,0);c.fill()
        c.arc(-62,2,40,-.85,.85);bk(6)
        for px,py in((4,-14),(4,18),(36,2)):c.new_path();c.arc(px,py,17,-1.1,1.1);bk(5.5)
    if k=='clock':
        for q in(-1,1):
            c.save();c.rotate(q*.62);c.new_path();c.arc(0,-84,24,math.pi,0);c.close_path();ln(c,(255,205,84));c.restore();c.move_to(q*42,58);c.line_to(q*58,82);bk(11)
        c.new_path();c.arc(0,0,74,0,7);ln(c,(244,121,126));c.arc(0,0,53,0,7);ln(c,(255,255,255),5);c.move_to(0,-32);c.line_to(0,0);c.line_to(24,14);bk(8)
    if k=='bowl':
        c.new_path();c.move_to(-84,2);c.curve_to(-80,-66,80,-66,84,2);c.close_path();ln(c,(255,255,255))
        c.new_path();c.move_to(-98,2);c.line_to(98,2);c.curve_to(92,58,54,82,34,82);c.line_to(-34,82);c.curve_to(-54,82,-92,58,-98,2);c.close_path();ln(c,(120,170,232))
        for q in(-34,0,34):c.move_to(q,-74);c.curve_to(q-14,-88,q+14,-96,q,-112);c.set_source_rgb(.55,.5,.62);c.set_line_width(6);c.stroke()
    if k=='light':
        rr(c,-112,-46,224,92,44);ln(c,(70,72,84))
        for q,f in((-68,(120,84,88)),(0,(126,112,80)),(68,(96,220,130))):c.new_path();c.arc(q,0,28,0,7);ln(c,f,5)
    if k=='mark':
        c.arc(0,0,66,0,7);c.set_source_rgb(.90,.25,.28);c.set_line_width(20);c.stroke()
    if k=='sun':
        for i in range(8):
            a=i*math.pi/4;c.move_to(74*math.cos(a),74*math.sin(a));c.line_to(98*math.cos(a),98*math.sin(a));c.set_source_rgb(0,0,0);c.set_line_width(20);c.stroke_preserve();c.set_source_rgb(1,.80,.33);c.set_line_width(8);c.stroke()
        c.new_path();c.arc(0,0,56,0,7);ln(c,(255,205,84))
    if k=='house':
        rr(c,30,-84,26,60,4);ln(c,(214,120,110));c.new_path();c.rectangle(-66,-14,132,86);ln(c,(255,246,224));c.new_path();c.move_to(-94,-10);c.line_to(0,-88);c.line_to(94,-10);c.close_path();ln(c,(244,121,126))
        c.save();c.translate(0,30);c.scale(1.25,1.25);A.item(c,1,0,0,24,0);c.restore()
    if k=='stairs':
        c.new_path();c.move_to(-100,72)
        for q in range(4):c.line_to(-100+50*q,36-36*q);c.line_to(-50+50*q,36-36*q)
        c.line_to(100,72);c.close_path();ln(c,(150,190,240))
        c.new_path();c.move_to(-92,-12);c.line_to(2,-84);bk(9);c.move_to(-28,-88);c.line_to(4,-86);c.line_to(-4,-54);bk(9)
    if k=='moon':
        c.new_path();c.arc(0,0,74,math.radians(50),math.radians(290));c.curve_to(-22,-52,-26,34,74*math.cos(math.radians(50)),74*math.sin(math.radians(50)));c.close_path();ln(c,(255,205,84));A.item(c,2,56,-26,24,0)
    if k=='pals':
        for q,f,h in((-1,(236,161,156),(254,249,216)),(1,(150,190,240),(255,255,255))):
            c.save();c.translate(q*54,6);c.new_path();c.move_to(-54,58);c.curve_to(-62,-84,62,-84,54,58);c.close_path();ln(c,f)
            for u in(-19,19):c.new_path();c.arc(u-q*7,-12,6.5,0,7);c.set_source_rgb(0,0,0);c.fill()
            c.new_path();c.move_to(-q*7-11,2);c.line_to(-q*7,-6);c.line_to(-q*7+11,2);c.line_to(-q*7,10);c.close_path();col(c,(100,52,24));c.fill();c.restore()
    if k=='idc':
        rr(c,-104,-62,208,128,16);ln(c,(214,236,250));rr(c,-84,-36,66,78,8);ln(c,(255,255,255),5);c.save();c.rectangle(-82,-34,62,74);c.clip();c.new_path();c.arc(-51,30,30,math.pi,0);c.line_to(-21,60);c.line_to(-81,60);c.close_path();ln(c,(236,161,156),5);c.new_path();c.arc(-51,-2,19,0,7);ln(c,(236,161,156),5);c.restore()
        for q,w in((-20,88),(6,88),(32,56)):c.move_to(0,q);c.line_to(w,q);c.set_source_rgb(.30,.36,.46);c.set_line_width(9);c.stroke()
    if k=='bill':
        c.save();c.rotate(-.10);rr(c,-112,-54,224,108,10);ln(c,(150,206,150));rr(c,-94,-37,188,74,6);c.set_source_rgb(.25,.45,.28);c.set_line_width(4);c.stroke();c.restore();A.item(c,0,0,0,30,-.1)
    if k=='bud':
        c.save();c.rotate(.16);rr(c,-15,-8,34,96,17);ln(c,(255,255,255));c.new_path();c.arc(-6,-30,44,0,7);ln(c,(255,255,255));c.save();c.translate(-34,-32);c.scale(15,24);c.new_path();c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(.35,.35,.4);c.fill();c.restore()
    c.restore()
def srf(im):
    a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return C.ImageSurface(C.FORMAT_ARGB32,im.width,im.height,data=a,stride=im.width*4),a
@functools.lru_cache(None)
def head():
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);d.text((540,296),'2027년 내 운세',font=ImageFont.truetype(JUA,124),fill=(255,250,240,255),anchor='mm')
    f=ImageFont.truetype(JUA,60);s='멈추면 나옴';w=f.getlength(s);z=Image.new('L',(W*4,120*4));ImageDraw.Draw(z).rounded_rectangle(((540-w/2-32)*4,40,(540+w/2+32)*4,40+84*4),42*4,fill=255);im.paste((255,205,84,255),(0,366),z.resize((W,120),Image.LANCZOS))
    d.text((540,418),s,font=f,fill=(52,36,98,255),anchor='mm');return srf(im)
@functools.lru_cache(None)
def mk():
    im=Image.new('RGBA',(W,H));ImageDraw.Draw(im).text((130,1690),'@baepbaep_official',font=ImageFont.truetype('gaegu-latin.ttf',32),fill=(120,108,150,255));return srf(im)
# ── 천막 ── 닫힘(얼굴만 쏙) → 걷힘 → 끝에 다시 닫혀 처음과 이어진다
OP0,CL0=.82,11.30
T1,T2=(84,64,146),(70,52,126)
def opened(t,y):
    """0=닫힘 1=걷힘. 아래쪽이 늦게 따라오고, 다 걷히면 한 번 출렁인다"""
    lag=.16*cl((y-520)/1100);d=t-OP0-lag;k=0
    if d>0:k=1-math.exp(-d*7.2)*(math.cos(d*9)+.62*math.sin(d*9)) if d<1.4 else 1
    d=t-CL0-lag*.6
    if d>0:k=1-sm(cl(d/.42))
    k-=.045*K(t,(OP0-.20,0),(OP0-.03,1),(OP0+.04,0))*(t<OP0+.1);return k
def gap(t,y):
    """가운데에서 천막 자락 안쪽까지의 거리"""
    peek=float(PEEKG(cl(y,470,1100)))
    if t<OP0+.4 or t>CL0+.1:peek+=5*math.sin(tau*t/1.5+y*.006)*cl((peek-10)/60)
    side=float(SIDEG(cl(y,470,1920)))+3*math.sin(tau*t/4+y*.004);k=opened(t,y);return peek+(side-peek)*k
PEEKG=PchipInterpolator((470,560,700,800,880,935,975,1100),(120,150,212,232,226,160,-6,-10))
SIDEG=PchipInterpolator((470,760,1120,1400,1920),(436,446,474,462,452))
def drapes(c,t):
    Y=np.arange(470,1975,14.);G=np.array([gap(t,y) for y in Y]);m=opened(t,1000.);z=9*sm(cl(m/.35));G=gaussian_filter1d(G,z,mode='nearest') if z>.3 else G;n=7   # 걷히는 동안은 자락이 둥글게 휜다
    for q in(-1,1):
        w=540-G                                                               # 자락 하나의 폭
        X=lambda u,j:540+q*(548-(w[j]+8)*u)
        c.new_path();c.move_to(540+q*560,Y[0]);[c.line_to(X(1,j),Y[j]) for j in range(len(Y))];c.line_to(540+q*560,Y[-1]);c.close_path();ln(c,T1,10)
        for i in range(n):                                                    # 주름: 걷히면 촘촘해진다
            a,b=(i+.12)/n,(i+.50)/n;c.new_path();[c.line_to(X(a,j),Y[j]) for j in range(len(Y))];[c.line_to(X(b,j),Y[j]) for j in range(len(Y)-1,-1,-1)];c.close_path();col(c,T2);c.fill()
        c.new_path();[c.line_to(X(1,j)+q*13,Y[j]) for j in range(len(Y))];col(c,GOLD);c.set_line_width(11);c.stroke()
        c.new_path();[c.line_to(X(1,j),Y[j]) for j in range(len(Y))];c.set_source_rgb(0,0,0);c.set_line_width(9);c.stroke()
def roof(c):
    n=6;w=W/n;c.new_path();c.move_to(-20,-20);c.line_to(-20,478);[c.curve_to(i*w+w*.12,528,i*w+w*.88,528,(i+1)*w,478) for i in range(n)];c.line_to(W+20,478);c.line_to(W+20,-20);c.close_path();ln(c,T1,18)
    c.new_path();c.move_to(0,464);[c.curve_to(i*w+w*.12,513,i*w+w*.88,513,(i+1)*w,464) for i in range(n)];col(c,GOLD);c.set_line_width(11);c.stroke()
@functools.lru_cache(None)
def card(i):
    a,b=CARD[i][:2];im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);big=i==JK
    z=132 if big else 78
    while ImageFont.truetype(JUA,z).getlength(a)>590:z-=1
    y=96 if not big else 70
    while ImageFont.truetype(JUA,y).getlength(b)>560:y-=1
    d.text((540,1314),a,font=ImageFont.truetype(JUA,z),fill=(28,24,40,255),anchor='mm');d.text((540,1424),b,font=ImageFont.truetype(JUA,y),fill=(196,30,72,255) if not big else (28,24,40,255),anchor='mm')
    return srf(im)
def glow(c):
    gr=C.RadialGradient(BX,BY,BR*.9,BX,BY,BR*1.42);gr.add_color_stop_rgba(0,.72,.58,1,.55);gr.add_color_stop_rgba(1,.80,.70,1,0);c.set_source(gr);c.arc(BX,BY,BR*1.42,0,7);c.fill()
def ball(c,t):
    bot=BY+BR;c.new_path();c.move_to(BX-190,bot-46);c.curve_to(BX-176,bot-4,BX-216,bot+4,BX-232,bot+34);c.line_to(BX+232,bot+34);c.curve_to(BX+216,bot+4,BX+176,bot-4,BX+190,bot-46);c.close_path();paint(c,GOLD,True,8)
    c.new_path();c.arc(BX,BY,BR,0,7);c.save();c.clip_preserve();gr=C.RadialGradient(BX,BY,BR*.45,BX,BY,BR*1.02)
    for k,q in((0,(255,253,255)),(.55,(240,230,255)),(.85,(200,176,246)),(1,(150,118,220))):gr.add_color_stop_rgb(k,*[v/255 for v in q])
    c.set_source(gr);c.paint()
    for i in range(9):                                                        # 가장자리를 도는 별빛. 글자 자리에는 들어가지 않는다
        a=tau*t/12+i*tau/9;z=8+15*max(0,math.sin(tau*t/3+i*2.1))**2;px,py=BX+BR*.90*math.cos(a),BY+BR*.90*math.sin(a);c.new_path()
        for j in range(8):b=math.pi*j/4;w=z if j%2==0 else z*.28;c.line_to(px+w*math.sin(b),py-w*math.cos(b))
        c.close_path();c.set_source_rgb(1,1,1);c.fill()
    c.restore();c.new_path();c.arc(BX,BY,BR,0,7);c.set_source_rgb(0,0,0);c.set_line_width(9);c.stroke();c.set_source_rgb(1,1,1);c.set_line_width(16);c.new_path();c.arc(BX,BY,BR*.86,math.radians(200),math.radians(226));c.stroke()
def surf(t,force=None):
    i=idx(t) if force is None else force;t=t%SEC;s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);col(c,BG);c.paint()
    A.S=S;p=pose(t);face(p,CARD[i][3],t);p['hat']=hatc()(t+SEC);p['sway']=6*math.sin(tau*t/1.5-1.6);p['wings']=[wing3(q,lambda u,q=q:wave_(u,q),t) for q in(-1,1)];p['fist']=0
    glow(c);c.set_source_surface(mk()[0],0,0);c.paint();c.new_path();bird(c,p['x'],p['y'],{k:v for k,v in p.items() if k not in('x','y','front','bur')},None,S);ball(c,t);A.lone(c,p)
    icon(c,CARD[i][2],540,{'sun':1138,'jack':1108}.get(CARD[i][2],1152));c.set_source_surface(card(i)[0],0,0);c.paint();c.new_path()
    drapes(c,t);roof(c);c.set_source_surface(head()[0],0,0);c.paint();s.flush();return s
def raw(t,f=None):
    s=surf(t,f);s.flush();b=bytes(s.get_data());del s;return np.frombuffer(b,np.uint8).reshape(H,W,4)   # 그림판을 놓기 전에 복사한다
def pil(t,f=None):return Image.fromarray(raw(t,f)[...,2::-1].copy())
def cards(fn,a=0,b=None):
    b=b or len(CARD);Z=Image.new('RGB',(10*204,-(-(b-a)//10)*243),'white')
    for n_,i in enumerate(range(a,b)):Z.paste(pil(1.9+i*.09,i).crop((130,660,950,1640)).resize((200,239),Image.LANCZOS) if b-a>50 else pil(1.9+i*.09,i).crop((130,660,950,1640)).resize((200,239),Image.LANCZOS),(n_%10*204,n_//10*243))
    Z=Z.crop((0,0,Z.width,Z.height));Z.save(fn,quality=94)
def sound(fn='fortune.wav'):
    """직접 합성. 0.1초마다 작은 유리 구슬 소리, 뱁뱁이 주문 세 번, 대박 자리에만 띠링. 끝과 처음이 이어지게 넘치는 소리는 앞으로 돌린다"""
    SR=44100;n=int(SEC*SR);o=np.zeros(n);T_=lambda d:np.arange(int(d*SR))/SR
    def add(t,x,v):np.add.at(o,(int(t*SR)+np.arange(len(x)))%n,x*v)
    def bell(f,d,k):u=T_(d);return (np.sin(2*np.pi*f*u)+.3*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*9))*np.exp(-u*k)*np.minimum(1,u/.003)*np.minimum(1,(d-u)/.02)
    P=[1047,1175,1319,1568,1760,2093,2349,2637]
    ns=lambda d:np.random.default_rng(5).normal(size=int(d*SR));cloth=lambda d,a,b:(V.lp(ns(d),b)-V.lp(ns(d),a))*np.sin(np.pi*T_(d)/d)**1.6
    add(OP0-.05,cloth(.55,300,3200),.55);add(CL0,cloth(.50,250,2400),.42);add(OP0+.10,bell(1568,1.2,4),.06);add(OP0+.17,bell(2349,1.2,4),.06)
    for i in range(len(ORD)):
        if not OP0<i*HOLD/60<CL0+.2:continue
        q=3.5+3.4*math.sin(tau*i/len(ORD)*8);add(i*HOLD/60,bell(P[int(round(q))%8],.16,30),.040 if i%2 else .062)
    for i in range(8):add(i*1.5,bell([523,659,587,784,523,698,659,587][i],1.6,3),.045)
    for i,f in enumerate((2093,2637,3136,4186)):add(6.80+.045*i,bell(f,1.1,5),.085)
    v=np.zeros(n);L=[(OP0+.02,'짜잔!'),(2.6,'수리수리 뱁뱁뱁'),(8.4,'수리수리 뱁뱁뱁')]
    for t,q in L:x,_=V.line(q,rate=1.0,con=.8);np.add.at(v,(int(t*SR)+np.arange(len(x)))%n,x)
    env=np.convolve(np.abs(v),np.ones(3000)/3000,'same');o=o*(1-.4*np.clip(env/.12,0,1))+v*.55
    o=np.tanh(o*1.1);o*=.70/np.abs(o).max()
    with wave.open(fn,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
def part(a,b,fn):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-threads','2','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(raw(i/60).tobytes())
    p.stdin.close();assert p.wait()==0
if __name__=='__main__':
    m=sys.argv[1]
    if m=='part':part(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    if m=='video':
        sound();N=round(SEC*60);K_=4;q=[N*k//K_ for k in range(K_+1)]
        R=[subprocess.Popen([sys.executable,'fortune.py','part',str(q[k]),str(q[k+1]),f'fo{k}.mp4']) for k in range(K_)];assert not any(x.wait() for x in R)
        open('fo.txt','w').write(''.join(f"file 'fo{k}.mp4'\n" for k in range(K_)));subprocess.run('ffmpeg -y -loglevel error -f concat -i fo.txt -i fortune.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart fortune.mp4'.split(),check=True)
    if m=='cards':cards('fortune_cards.jpg')
