"""어두운 점성술사 뱁뱁이: 10초 안에 멈추면 2027 운세, 못 멈추면 꽝(62 문서). python3 dark.py video. 유료 그림 0장
RPG 대사창으로 규칙 → 커튼이 확 걷힘 → 구슬을 덮은 천을 낚아챔 → 10초 동안 운세 120개 → 꽝"""
import fortune as F
from fortune import *
from dark_list import CARD
import astro_bird as Q
F.CARD=CARD;JK=F.JK=len(CARD)-1;F.card.cache_clear()
Q.VIO,Q.VIOD=(88,64,150),(58,40,108)
OP0,WH,KO,CL0,SEC=4.50,5.30,25.30,33.50,34.00;SH=26.60;HOLD=5;S=.86;GY=1136;NS=240
WINE,WINED,CLO,CLOD=(98,26,54),(70,16,38),(56,42,98),(42,30,76);INK=(16,10,28)
GM='/home/claude/c/f/galmuri/package/dist/Galmuri11-Bold.ttf'
SAY=[(.15,'그대, 운명을 보러 왔는가.'),(1.15,'구슬은 단 20초만 빛난다.'),(2.10,'처음 멈춘 것이 그대의 운명.'),(3.10,'멈추지 못하면…'),(3.86,' 꽝.')];CPS=22
def typed():return [(a+i/CPS,ch) for a,s in SAY for i,ch in enumerate(s) if ch!=' ']
def order():
    """240개가 꼭 한 번씩만 나온다. 엉뚱한 것과 큰 소원을 번갈아 섞고, 같은 그림은 이어서 나오지 않게"""
    JP=143
    for seed in range(5,3000):
        g=np.random.default_rng(seed);R=set(range(JK));o=[]
        for k in range(NS):
            if k==JP:o.append(JK);continue
            last=CARD[o[-1]][2] if o else '';c=[v for v in R if CARD[v][2]!=last]
            if not c:break
            ct={}
            for v in R:ct[CARD[v][2]]=ct.get(CARD[v][2],0)+1
            new=len([v for v in R if CARD[v][4]==0])/len(R);w=np.array([ct[CARD[v][2]]**.9*((1.6-new) if (CARD[v][4]==0)==(k%5 in(0,2,4)) else .35) for v in c],float);w=np.maximum(w,.01);v=int(g.choice(c,p=w/w.sum()));o.append(v);R.discard(v)
        if len(o)==NS:return o
    raise SystemExit('순서를 못 찾음')
ORD=order()
def idx(t):return ORD[max(0,min(NS-1,int(round((t-WH)*60))//HOLD))]
# ── 몸짓: 낮게 깔아 보다가 천을 낚아채고, 구슬을 부리고, 꽝에서는 날개만 으쓱 ──
def con(t,s):
    a=tau*(t-WH)/1.5+(0 if s<0 else math.pi*.86);z=1+.18*math.sin(tau*t/4);return 66+24*z*math.sin(a),30+22*z*math.cos(a)
def wv(t,s):
    a,p=60+2*math.sin(t*2.4+s),30;R=s>0
    e=K(t,(WH-.36,0),(WH-.10,1),(WH-.02,1),(WH+.05,0));a+=9*e;p+=16*e                      # 천을 꾹 움켜쥠
    if R:k=K(t,(WH-.04,0),(WH+.13,1.10),(WH+.24,1),(WH+.52,1),(WH+.95,0));a+=-132*k;p+=-26*k
    else:k=K(t,(WH-.02,0),(WH+.16,1),(WH+.50,1),(WH+.95,0));a+=-34*k
    u=K(t,(WH+.50,0),(WH+1.0,1),(KO-.02,1),(KO+.12,0));b,q=con(t,s);a+=(b-a)*u;p+=(q-p)*u
    h=K(t,(KO+.22,0),(KO+.36,1.08),(KO+.46,1),(KO+1.0,1),(KO+1.16,0));a+=(-6-a)*h;p+=(8-p)*h;b=K(t,(SH+.02,0),(SH+.22,1));a+=(62+4*math.sin(t*2.4+s)-a)*b;p+=(30-p)*b
    if R:n=K(t,(SH+2.83,0),(SH+2.99,1.06),(SH+3.09,1),(SH+4.70,1),(SH+4.90,0));a+=(-52+3*math.sin(t*6)-a)*n;p+=(50-p)*n          # 입가를 가리고 소곤소곤
    else:q=t-SH-1.15;a+=-34*K(q,(3.95,0),(4.10,1),(4.75,1),(4.95,0))
    return a,p
def pose(t):
    p=dict(x=540,y=GY,yaw=0,look=4*math.sin(t*1.1),pitch=11,rot=1.2*math.sin(t*1.3),sq=1+.010*math.sin(t*2.6),up=0,zoom=1,sym=0,lid=1,bur=False,front=0,cheek=0)
    e=K(t,(WH-.36,0),(WH-.10,1),(WH-.02,1),(WH+.06,0));u=K(t,(WH-.03,0),(WH+.12,1.08),(WH+.24,1),(WH+.50,1),(WH+.9,0));p['rot']+=-7*e+9*u;p['sq']+=-.06*e+.045*u+jel(t-WH-.14,.05,22,6);p['up']+=20*u;p['look']+=-9*e+14*u;p['pitch']+=5*e-6*u
    k=K(t,(WH+.6,0),(WH+1.1,1),(KO-.05,1),(KO+.1,0));a=tau*(t-WH)/1.5;p['x']+=9*math.sin(a-.9)*k;p['rot']+=2.6*math.sin(a-.7)*k;p['pitch']+=3*math.sin(2*a-.5)*k;p['look']+=6*math.sin(a*.5)*k
    h=K(t,(KO+.20,0),(KO+.36,1),(KO+1.0,1),(KO+1.16,0));p['rot']+=8*h;p['sq']+=-.03*h;p['pitch']-=3*h
    e=t-SH-1.15;p['look']+=K(e,(1.15,0),(1.27,-26),(1.42,-26),(1.56,24),(1.72,24),(1.84,0));p['rot']+=K(e,(1.70,0),(1.86,-5),(3.7,-5),(3.95,0));p['zoom']+=K(e,(1.68,0),(1.84,.085),(1.94,.07),(3.7,.07),(3.95,0));p['pitch']+=K(e,(1.68,0),(1.84,5),(3.7,5),(3.95,0));p['up']-=K(e,(1.68,0),(1.84,12),(3.7,12),(3.95,0))
    p['lid']*=blink(t,OP0+.42,WH+.62,WH+3.1,WH+5.9,WH+8.4,WH+11.2,WH+14.1,WH+17.3,KO+.62,SH+.8,SH+3.9,SH+5.6);p['sym']=sm(cl(1-abs(p['look'])/10));return p
@functools.lru_cache(None)
def hatd():return hat_chain(lambda t:(lambda p:p['look']*.9+p['rot']*1.1)(pose(t)),SEC+1,lambda t:(lambda p:p['up']/S+260*(p['sq']-1)-p['pitch']*1.2)(pose(t)))
# ── 커튼 ──
SG=PchipInterpolator((470,760,1120,1400,1920),(452,460,484,476,470))
def opn(t,y):
    lag=.10*cl((y-470)/1300);d=t-OP0-lag;k=0
    if d>0:k=1-math.exp(-d*10.5)*(math.cos(d*12)+.70*math.sin(d*12)) if d<1.3 else 1
    d=t-CL0-lag*.6
    if d>0:k=1-sm(cl(d/.30))
    return k-.03*K(t,(OP0-.16,0),(OP0-.03,1),(OP0+.03,0))
def drapes(c,t):
    Y=np.arange(470,1975,14.);G=np.array([-9+(float(SG(cl(y,470,1920)))+3*math.sin(t*1.5+y*.004)+9)*opn(t,y)+(2.5*math.sin(t*2.2+y*.005) if t<OP0 else 0) for y in Y]);n=7
    for q in(-1,1):
        w=540-G;X=lambda u,j:540+q*(548-(w[j]+8)*u)
        c.new_path();c.move_to(540+q*560,Y[0]);[c.line_to(X(1,j),Y[j]) for j in range(len(Y))];c.line_to(540+q*560,Y[-1]);c.close_path();ln(c,WINE,10)
        for i in range(n):
            a,b=(i+.12)/n,(i+.52)/n;c.new_path();[c.line_to(X(a,j),Y[j]) for j in range(len(Y))];[c.line_to(X(b,j),Y[j]) for j in range(len(Y)-1,-1,-1)];c.close_path();col(c,WINED);c.fill()
        c.new_path();[c.line_to(X(1,j)+q*13,Y[j]) for j in range(len(Y))];col(c,(212,164,72));c.set_line_width(10);c.stroke()
        c.new_path();[c.line_to(X(1,j),Y[j]) for j in range(len(Y))];c.set_source_rgb(0,0,0);c.set_line_width(9);c.stroke()
    d=K(t,(OP0-.2,.34),(OP0+.3,0),(CL0,0),(SEC,.34));gr=C.RadialGradient(540,1000,260,540,1000,1150);gr.add_color_stop_rgba(0,.05,.01,.06,d*.55);gr.add_color_stop_rgba(1,.03,.0,.05,.62);c.set_source(gr);c.paint()
def roof(c):
    n=6;w=W/n;c.new_path();c.move_to(-20,-20);c.line_to(-20,478);[c.curve_to(i*w+w*.12,528,i*w+w*.88,528,(i+1)*w,478) for i in range(n)];c.line_to(W+20,478);c.line_to(W+20,-20);c.close_path();ln(c,(62,15,36),18)
    c.new_path();c.move_to(0,464);[c.curve_to(i*w+w*.12,513,i*w+w*.88,513,(i+1)*w,464) for i in range(n)];col(c,(212,164,72));c.set_line_width(10);c.stroke()
# ── 구슬을 덮은 천: 오른 날개 끝에 잡힌 점이 먼저 가고, 먼 곳일수록 늦게 끌려간다 ──
def tipxy(t):
    p=pose(t);P=wing3(1,lambda u:wv(u,1),t);k=int(np.argmax(OW[:,0]));return np.array(world(p['x'],p['y'],p,None,S,*P[k]))
@functools.lru_cache(None)
def _rel():
    r=WH+.10;return r,tipxy(r)
def grip(t):
    r,P=_rel()
    if t<=r:return tipxy(t)
    d=t-r;return P+np.array([1500*d+5200*d*d,-1500*d+900*d*d])
def rest(u,v):
    """u -1~1 가로, v 0~1 위에서 아래"""
    R=BR+20;a=v/.62*math.pi/2 if v<.62 else math.pi/2;hw=R*math.sin(a)+(max(0,v-.62)/.38)*26;y=BY-R*math.cos(a)+(max(0,v-.62)/.38)*(R+44)
    return np.array([BX+u*hw,y+(16*math.cos(u*math.pi*3.5) if v>.99 else 0)])
def cloth(c,t):
    if t>WH+.75:return
    G0=tipxy(WH-.04)
    def P(u,v):
        q=rest(u,v);d=float(np.hypot(*(q-G0)));tt=t-.17*d/700
        if tt<=WH-.04:return q+np.array([1.5*math.sin(t*2+v*4),0])
        g=grip(tt);k=sm(cl((tt-WH+.04)/.22));r=(q-G0)*(1-.42*k);return g+r+np.array([18*k*math.sin(d*.022-t*30),26*k*math.cos(d*.018-t*26)])
    U=np.linspace(-1,1,29);Vv=np.linspace(0,1,26);E=[P(-1,v) for v in Vv]+[P(u,1) for u in U]+[P(1,v) for v in Vv[::-1]]
    c.new_path();[c.line_to(*q) for q in E];c.close_path();col(c,CLO);c.fill_preserve();c.save();c.clip_preserve()
    for i in range(6):
        a,b=-.93+i*.333,-.93+i*.333+.15;c.new_path();[c.line_to(*P(a+(b-a)*0,v)) for v in Vv[5:]];[c.line_to(*P(b,v)) for v in Vv[:4:-1]];c.close_path();col(c,CLOD);c.fill()
    c.new_path();[c.line_to(*P(u,.955)) for u in U];col(c,(212,164,72));c.set_line_width(12);c.stroke()
    for u,v,r in((-.45,.50,24),(.30,.40,17),(.02,.66,30),(-.62,.78,17),(.58,.72,22),(-.12,.28,14),(.30,.86,15)):
        q=P(u,v);star_path(c,q[0],q[1],r,u*30);col(c,(212,164,72));c.fill()
    c.restore();c.new_path();[c.line_to(*q) for q in E];c.close_path();c.set_source_rgb(0,0,0);c.set_line_width(10);c.stroke()
def lit(t):return K(t,(WH,0),(WH+.22,1),(KO,1),(KO+.16,.12),(SH+.05,.12),(SH+.40,.62))
def back(c,t):
    col(c,INK);c.paint();k=.45+.55*lit(t);gr=C.RadialGradient(540,900,60,540,900,900);gr.add_color_stop_rgba(0,.40,.27,.66,.95*k);gr.add_color_stop_rgba(.5,.22,.14,.42,.80*k);gr.add_color_stop_rgba(1,.08,.05,.15,0);c.set_source(gr);c.paint()
    k=lit(t);gr=C.RadialGradient(BX,BY,BR*.9,BX,BY,BR*1.7);gr.add_color_stop_rgba(0,.68,.50,1,.75*k);gr.add_color_stop_rgba(1,.55,.38,.95,0);c.set_source(gr);c.paint()
def shaded(c,t,f):
    """뱁뱁이에게만 드리우는 그늘. 구슬이 켜지면 아래에서 빛이 올라온다"""
    c.push_group();f();c.set_operator(C.OPERATOR_ATOP);k=lit(t);gr=C.LinearGradient(0,560,0,960);gr.add_color_stop_rgba(0,.09,.04,.20,.30-.12*k);gr.add_color_stop_rgba(1,.09,.04,.20,.26*(1-k)+.01);c.set_source(gr);c.paint()
    gr=C.LinearGradient(0,800,0,1000);gr.add_color_stop_rgba(0,.80,.62,1,0);gr.add_color_stop_rgba(1,.80,.62,1,.22*k);c.set_source(gr);c.paint();c.set_operator(C.OPERATOR_OVER);c.pop_group_to_source();c.paint()
def candles(c,t):
    if t>SH+.30:return                                                        # 진열대 뒤로 가려진 뒤
    f=cl((t-WH)/(KO-WH));h=300-232*f
    for q,x in((0,152),(1,928)):
        y=1690;c.new_path();c.save();c.translate(x,y+4);c.scale(58,17);c.arc(0,0,1,0,7);c.restore();ln(c,(150,108,40),8)
        rr(c,x-29,y-h,58,h+2,13);ln(c,(240,226,200),8);c.new_path();c.move_to(x-15,y-h+4);c.curve_to(x-15,y-h+40,x-15,y-h+min(h*.5,70),x-9,y-h+min(h*.5,70));c.set_source_rgb(.80,.70,.58);c.set_line_width(7);c.stroke()
        c.move_to(x,y-h);c.line_to(x,y-h-18);c.set_source_rgb(0,0,0);c.set_line_width(7);c.stroke();m=1-K(t,(KO-.02,0),(KO+.08,1));yy=y-h-14
        if m>.02:
            b=(1+.07*math.sin(t*11+q*2)+.04*math.sin(t*23+q))*m;sw=5*math.sin(t*5.3+q*1.7)-60*K(t,(WH,0),(WH+.10,1),(WH+.45,0))*(1 if q else -.5)*-1
            gr=C.RadialGradient(x,yy-30,6,x,yy-30,150);gr.add_color_stop_rgba(0,1,.72,.30,.50*m);gr.add_color_stop_rgba(1,1,.55,.20,0);c.set_source(gr);c.arc(x,yy-30,150,0,7);c.fill()
            for z,k in((1,(250,150,50)),(.55,(255,232,150))):
                c.new_path();c.move_to(x,yy+3);c.curve_to(x-26*z*b,yy-4,x-22*z*b,yy-38*z*b,x+sw*z,yy-78*z*b);c.curve_to(x+22*z*b,yy-38*z*b,x+26*z*b,yy-4,x,yy+3);c.close_path()
                if z==1:ln(c,k,7)
                else:col(c,k);c.fill()
        elif t<KO+1.25:
            d=t-KO;c.new_path()
            for i in range(24):u=i/23;c.line_to(x+9*u*math.sin(u*7-d*4+q),yy-14-u*150*cl(d/.5))
            c.set_source_rgba(.75,.70,.85,.55*(1-cl((d-.5)/.9)));c.set_line_width(7);c.stroke()
@functools.lru_cache(None)
def head():
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);d.text((540,296),'2027년 내 운세',font=ImageFont.truetype(JUA,124),fill=(255,244,222,255),anchor='mm')
    f=ImageFont.truetype(JUA,56);s='멈추면 나옴';w=f.getlength(s);z=Image.new('L',(W*4,480));ImageDraw.Draw(z).rounded_rectangle(((540-w/2-32)*4,40,(540+w/2+32)*4,376),168,fill=255);im.paste((222,172,76,255),(0,366),z.resize((W,120),Image.LANCZOS))
    d.text((540,418),s,font=f,fill=(56,12,32,255),anchor='mm');return srf(im)
@functools.lru_cache(None)
def mk():
    im=Image.new('RGBA',(W,H));ImageDraw.Draw(im).text((130,1738),'@baepbaep_official',font=ImageFont.truetype('gaegu-latin.ttf',32),fill=(176,162,208,255));return srf(im)
@functools.lru_cache(None)
def bust():
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);d.text((540,1240),'꽝',font=ImageFont.truetype(JUA,250),fill=(255,244,222,255),anchor='mm');d.text((540,1430),'(다시 보면 됨)',font=ImageFont.truetype(JUA,66),fill=(198,180,232,255),anchor='mm');return srf(im)
@functools.lru_cache(None)
def dlg(n):
    im=Image.new('RGBA',(W,H));f=ImageFont.truetype(GM,60);d=ImageDraw.Draw(im);x0,y0,x1,y1=70,790,1010,1330
    for g,k in((0,(0,0,0,255)),(8,(222,172,76,255)),(16,(14,8,24,255)),(26,(120,88,44,255)),(30,(14,8,24,255))):d.rectangle((x0+g,y0+g,x1-g,y1-g),fill=k)
    for x in(x0,x1-28):
        for y in(y0,y1-28):d.rectangle((x,y,x+28,y+28),fill=(0,0,0,255));d.rectangle((x+7,y+7,x+21,y+21),fill=(222,172,76,255))
    L=[SAY[0][1],SAY[1][1],SAY[2][1],SAY[3][1]+SAY[4][1]];T_=[a+i/CPS for a,s in SAY for i in range(len(s))];k=n
    for i,s in enumerate(L):
        u=s[:max(0,k)];k-=len(s)
        if i<3:d.text((132,850+i*112),u,font=f,fill=(240,232,214,255))
        else:
            a,b=u[:len(SAY[3][1])],u[len(SAY[3][1]):];d.text((132,850+i*112),a,font=f,fill=(240,232,214,255));d.text((132+f.getlength(SAY[3][1]),850+i*112),b,font=f,fill=(244,84,92,255))
    return srf(im)
NCH=[a+i/CPS for a,s in SAY for i in range(len(s))]
# ── 다크 약팔이: 확률업 아이템. 앱 버튼 모양이 든 물약(대놓고 요구하는 말은 쓰지 않는다. 인스타가 추천에서 뺀다고 밝힘) ──
SHOP=[('하트 물약','일반','+1%',(240,104,120)),('말풍선 물약','고급','+5%',(110,200,124)),('책갈피 물약','희귀','+10%',(100,164,250)),('종이비행기 물약','영웅','+50%',(190,120,250)),('뱁뱁이 단골 물약','전설','+99%',(255,178,62))]
SEL=(.95,1.33,1.71,2.09,2.47)
PITCH='쉿, 그대에게만 파는 것이오.'
PX,PY,PW_,PH=84,992,912,716
def sicon(c,k,x,y,f):
    c.save();c.translate(x,y);c.new_path()
    if k==0:A.item(c,1,0,0,27,0)
    if k==1:rr(c,-28,-25,56,42,14);ln(c,f,6);c.new_path();c.move_to(-13,15);c.line_to(-15,30);c.line_to(4,17);c.close_path();ln(c,f,6);[(c.new_path(),c.arc(u,-4,4,0,7),c.set_source_rgb(0,0,0),c.fill()) for u in(-13,0,13)]
    if k==2:c.move_to(-19,-28);c.line_to(19,-28);c.line_to(19,28);c.line_to(0,12);c.line_to(-19,28);c.close_path();ln(c,f,6)
    if k==3:c.move_to(-30,-8);c.line_to(30,-28);c.line_to(8,30);c.line_to(-4,6);c.close_path();ln(c,f,6);c.move_to(-4,6);c.line_to(30,-28);c.set_source_rgb(0,0,0);c.set_line_width(5);c.stroke()
    if k==4:c.arc(-6,-13,14,0,7);ln(c,f,6);c.new_path();c.arc(-6,28,25,math.pi,0);c.close_path();ln(c,f,6);[(c.move_to(*a),c.line_to(*b),c.set_source_rgb(*[v/255 for v in f]),c.set_line_width(8),c.stroke()) for a,b in(((16,-8),(34,-8)),((25,-17),(25,1)))]
    c.restore()
def flask(c,k,f,t):
    """동그란 물약 병. 약물이 찰랑이고 거품이 오른다"""
    c.new_path();c.rectangle(-10,-42,20,22);ln(c,(214,224,236),6);rr(c,-13,-50,26,13,4);ln(c,(176,122,74),6);c.new_path();c.arc(0,6,33,0,7);ln(c,(228,236,246),6)
    c.save();c.new_path();c.arc(0,6,30,0,7);c.clip();s=3*math.sin(t*4+k);c.move_to(-40,-10+s);c.curve_to(-14,-17+s,14,-3-s,40,-10-s);c.line_to(40,50);c.line_to(-40,50);c.close_path();col(c,f);c.fill()
    for i in range(3):u=(t*.7+i*.37+k*.2)%1;c.new_path();c.arc(-16+16*i,34-44*u,3.2,0,7);c.set_source_rgba(1,1,1,.55);c.fill()
    c.restore();c.save();c.translate(0,9);c.scale(.60,.60);sicon(c,k,0,0,(255,255,255));c.restore();c.new_path();c.arc(0,6,24,math.radians(196),math.radians(238));c.set_source_rgb(1,1,1);c.set_line_width(5);c.stroke()
def slotx(i):return PX+38+i*170
@functools.lru_cache(None)
def shop(n,cur,m):
    """위: 진열 칸 다섯 + 고른 물건 설명. 아래: 대사창"""
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);x0,x1=PX,PX+PW_;fo=lambda z:ImageFont.truetype(GM,z);GD=(222,172,76,255);IN=(14,8,24,255);CR=(240,232,214,255)
    def frame(a,b):
        for g,k in((0,(0,0,0,255)),(8,GD),(16,IN),(26,(120,88,44,255)),(30,IN)):d.rectangle((x0+g,a+g,x1-g,b-g),fill=k)
    d.rectangle((x0,PY+490,x1,PY+520),fill=(0,0,0,255));frame(PY,PY+500);frame(PY+512,PY+716)
    d.text((540,PY+66),'확률업 아이템',font=fo(48),fill=(255,226,150,255),anchor='mm')
    for i in range(5):
        x,y=slotx(i),PY+104;f=SHOP[i][3];on=i<n;s=i==cur
        d.rectangle((x-2,y-2,x+158,y+158),fill=(0,0,0,255));d.rectangle((x+4,y+4,x+152,y+152),fill=(f if on else (70,58,90))+(255,));d.rectangle((x+11,y+11,x+145,y+145),fill=(66,44,96,255) if s else (32,22,50,255))
        if on:d.text((x+78,y+192),SHOP[i][2],font=fo(48 if i>3 else 36),fill=f+(255,),anchor='mm')
    d.line((x0+50,PY+338,x1-50,PY+338),fill=(120,88,44,255),width=4)
    if cur>=0:
        a,g,v,f=SHOP[cur];d.text((x0+60,PY+388),a,font=fo(48),fill=f+(255,),anchor='lm');d.text((x1-60,PY+388),g,font=fo(36),fill=f+(255,),anchor='rm');d.text((x0+60,PY+446),'운명이 이루어질 확률 '+v,font=fo(36),fill=CR,anchor='lm');d.text((x1-60,PY+446),'0원',font=fo(48),fill=(255,226,150,255),anchor='rm')
    d.text((x0+60,PY+580),PITCH[:m],font=fo(48),fill=CR,anchor='lm')
    if m>=len(PITCH):d.text((x0+60,PY+650),'(효과는 뱁뱁이 피셜)',font=fo(36),fill=(170,156,204,255),anchor='lm')
    return srf(im)
def store(c,t):
    if t<SH:return
    d=t-SH;up=780*(math.exp(-d*9)*math.cos(d*9) if d<.9 else 0);n=sum(d>=.40+.09*i for i in range(5));cur=sum(d>=q for q in SEL)-1;m=int(cl((d-2.92)*17/len(PITCH))*len(PITCH)+1e-6);c.save();c.translate(0,up);c.set_source_surface(shop(n,cur,m)[0],0,0);c.paint();c.new_path()
    for i in range(n):
        e=d-.40-.09*i;z=1.44*(1+.35*math.exp(-e*13)*math.cos(e*20));hop=0
        if i==cur:g=d-SEL[i];hop=-10*abs(math.sin(g*5))*math.exp(-g*.5);z*=1+.12*math.exp(-g*9)
        c.save();c.translate(slotx(i)+78,PY+190+hop);c.scale(z,z);flask(c,i,SHOP[i][3],t);c.restore()
    if cur>=0:                                                                # 고르는 손가락 대신 금빛 세모가 칸 위에서 까딱
        g=d-SEL[cur];x=slotx(cur)+78;px=slotx(cur-1)+78 if cur else x;x=px+(x-px)*sm(cl(g/.10));y=PY+94+5*math.sin(d*9);c.new_path();c.move_to(x-20,y-22);c.line_to(x+20,y-22);c.line_to(x,y+4);c.close_path();ln(c,(255,226,150),7)
    if cur==4:
        for i,(x,y) in enumerate(((14,20),(140,34),(24,136),(136,128))):
            z=max(0,math.sin(d*6+i*1.7))**3*16+.01;X_,Y=slotx(4)+x,PY+104+y;c.new_path()
            for j in range(8):b=math.pi*j/4;w=z if j%2==0 else z*.28;c.line_to(X_+w*math.sin(b),Y-w*math.cos(b))
            c.close_path();c.set_source_rgb(1,.95,.7);c.fill()
    if m>=len(PITCH) and int((d-3.8)*4)%2==0:c.new_path();c.move_to(930,PY+668);c.line_to(958,PY+668);c.line_to(944,PY+686);c.close_path();col(c,(222,172,76));c.fill()
    c.restore()
def surf(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);P=lambda q:(c.set_source_surface(q[0],0,0),c.paint(),c.new_path());col(c,INK);c.paint()
    if OP0-.1<t<CL0+.45:
        back(c,t);P(mk());A.S=S;p=pose(t);p['hat']=hatd()(t);p['sway']=6*math.sin(t*4-1.6);p['wings']=[wing3(q,lambda u,q=q:wv(u,q),t) for q in(-1,1)];p['fist']=0
        shaded(c,t,lambda:bird(c,p['x'],p['y'],{k:v for k,v in p.items() if k not in('x','y','front','bur')},None,S));c.new_path();F.ball(c,t)
        if t<KO:i=idx(t);icon(c,CARD[i][2],540,{'sun':1138,'jack':1108}.get(CARD[i][2],1152));P(F.card(i))
        else:
            c.new_path();c.arc(BX,BY,BR-4,0,7);gr=C.RadialGradient(BX,BY,60,BX,BY,BR);gr.add_color_stop_rgba(0,.20,.13,.34,.97);gr.add_color_stop_rgba(1,.10,.06,.19,.93);c.set_source(gr);c.fill();d=t-KO;z=1-.35*math.exp(-d*16)*math.cos(d*26);c.save();c.translate(540,1272);c.scale(z,z);c.translate(-540,-1272);P(bust());c.restore()
        cloth(c,t);candles(c,t);store(c,t);shaded(c,t,lambda:A.lone(c,p));c.new_path()
    c.new_path();drapes(c,t);roof(c);P(head())
    if t<OP0+.06:
        k=K(t,(0,.90),(.10,1.02),(.16,1),(OP0-.04,1),(OP0+.05,.0));k=max(.001,k);c.save();c.translate(540,1060);c.scale(1 if t<1 else 1,k);c.translate(-540,-1060);P(dlg(sum(a<=t for a in NCH)));c.restore()
        if 4.02<t<OP0-.05 and int((t-4.02)*5)%2==0:c.new_path();c.move_to(930,1262);c.line_to(962,1262);c.line_to(946,1284);c.close_path();col(c,(222,172,76));c.fill()
    s.flush();return s
def raw(t):
    M=WH-.03<t<WH+.62 or OP0-.02<t<OP0+.34;N_=6 if M else 1;a=np.zeros((H,W,4),np.float32)            # 빠른 순간만 살짝 번지게. 운세 글자는 같은 칸 안에서만 겹친다
    for i in range(N_):
        s=surf(max(0,t+(i/N_)/60*.5));b=bytes(s.get_data());del s;a+=np.frombuffer(b,np.uint8).reshape(H,W,4)
    return (a/N_).round().astype(np.uint8)
def pil(t):return Image.fromarray(raw(t)[...,2::-1].copy())
if __name__=='__main__' and sys.argv[1]=='sheet':
    T=[.3,1.5,3.5,4.3,4.53,4.58,4.65,4.8,5.0,5.2,5.27,5.33,5.38,5.43,5.5,5.6,5.8,8,10.72,14.9,15.35,15.6,16.2,16.85];Z=Image.new('RGB',(12*240,2*426))
    for n,t in enumerate(T):Z.paste(pil(t).resize((236,420),Image.LANCZOS),(n%12*240,n//12*426))
    Z.save('dk.png')

def sound(fn='dark.wav'):
    """전부 직접 합성: 낮게 깔리는 울림, 대사창 타닥, 커튼, 천 낚아채기, 구슬 똑딱(막판에 높아짐), 대박 띠링, 꽝"""
    SR=44100;n=int(SEC*SR);o=np.zeros(n+SR*4);T_=lambda d:np.arange(int(d*SR))/SR;G=np.random.default_rng(9)
    def add(t,x,v):i=int(t*SR);o[i:i+len(x)]+=x*v
    def bell(f,d,k):u=T_(d);return (np.sin(2*np.pi*f*u)+.3*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*9))*np.exp(-u*k)*np.minimum(1,u/.003)*np.minimum(1,(d-u)/.02)
    def gong(f,d):u=T_(d);return sum(np.sin(2*np.pi*f*m*u)*np.exp(-u*k)*a for m,k,a in((1,1.3,1),(1.48,1.9,.55),(2.09,2.6,.45),(2.9,3.8,.3),(4.2,6,.18)))*np.minimum(1,u/.006)*np.minimum(1,(d-u)/.05)
    def thud(f,d):u=T_(d);return np.sin(2*np.pi*(f*u-f*1.1*u*u))*np.exp(-u*16)*np.minimum(1,u/.003)
    cl_=lambda d,a,b:(lambda x:V.lp(x,b)-V.lp(x,a))(G.normal(size=int(d*SR)))*np.sin(np.pi*T_(d)/d)**1.5
    u=T_(SEC);dr=sum(np.sin(2*np.pi*f*u+1.3*np.sin(2*np.pi*.11*u+i)) for i,f in enumerate((110,164.8,220,261.6)))*np.minimum(1,u/.4)*(.75+.25*np.sin(2*np.pi*.23*u));sw=np.interp(u,(0,OP0,WH,KO-3,KO,KO+.08,SEC-.3,SEC),(.8,.8,1,1.25,1.5,.35,.5,.4));add(0,dr*sw,.022)
    for k,(t,ch) in enumerate(typed()):
        if ch in '.,…':continue
        q=.75 if t>3.8 else 1;add(t,bell((330,349,330,294)[k%4]*2*q,.07,40),.10)
    add(3.88,gong(98,2.2),.13)
    add(OP0-.05,cl_(.42,250,3400),.75);add(OP0+.30,thud(95,.25),.35);add(OP0+.32,gong(130.8,2.6),.14)
    add(WH-.30,cl_(.24,300,1500),.25);add(WH-.03,cl_(.50,500,5200),1.0);add(WH+.10,gong(196,2.4),.13)
    for i,f in enumerate((440,523.3,659.3,880,1046.5)):add(WH+.10+.05*i,bell(f*2,1.4,4),.05)
    MN=(440,523.3,587.3,659.3,784,880,1046.5,1174.7)
    for i in range(NS):
        t=WH+i*HOLD/60;f=i/NS;up=2 if f>.8 else 1;q=3.5+3.4*math.sin(tau*f*9);add(t,bell(MN[int(round(q))%8]*2*(1.26 if f>.8 else 1)*(1.19 if f>.93 else 1),.14,32),(.036 if i%2 else .058)*(1+.5*max(0,f-.7)/.3))
    for i in range(14):add(WH+.7+i*1.4,bell((440,349.2,392,329.6,349.2,293.7,329.6)[i%7],1.8,2.6),.055)
    for i,f in enumerate((2093,2637,3136,4186)):add(WH+143*HOLD/60+.045*i,bell(f,1.1,5),.09)
    add(KO,thud(70,.40),.60);add(KO,gong(82.4,1.7),.26);add(KO+.02,cl_(.30,300,1800),.35);add(SH-.02,cl_(.30,300,2400),.45);add(SH+.30,thud(110,.16),.30);[add(SH+.40+.09*i,thud(260+30*i,.07),.16) for i in range(5)];[add(SH+q,bell((523.3,587.3,659.3,784,1046.5)[i]*2,.6,8),.10) for i,q in enumerate(SEL)];[add(SH+2.50+.05*i,bell(f,1.3,4.5),.07) for i,f in enumerate((2093,2637,3136,4186))];add(SH+4.2,bell(2637,.4,9),.07);add(SH+4.28,bell(3520,.9,6),.07);add(CL0,cl_(.34,250,2600),.55);add(CL0+.28,thud(90,.12),.22)
    v=np.zeros(len(o))
    for t,q,k in((OP0+.38,'흠.',dict(rate=.8)),(WH+1.0,'수리수리 뱁뱁뱁',dict(rate=.85)),(WH+7.2,'수리수리 뱁뱁뱁',dict(rate=.9)),(WH+14.6,'수리수리 뱁뱁뱁',dict(rate=1.0)),(KO+.30,'꽝.',dict(rate=.7)),(SH+2.93,'쉿, 그대에게만 파는 것이오.',dict(rate=1.15))):
        x,_=V.line(q,con=.6,base=1000.,**k);i=int(t*SR);v[i:i+len(x)]+=x
    env=np.convolve(np.abs(v),np.ones(3000)/3000,'same');o=o*(1-.4*np.clip(env/.12,0,1))+v*.55;o=o[:n];o[-int(.06*SR):]*=np.linspace(1,.4,int(.06*SR));o=np.tanh(o*1.1);o*=.70/np.abs(o).max()
    with wave.open(fn,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
def part(a,b,fn):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-threads','2','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(raw(i/60).tobytes())
    p.stdin.close();assert p.wait()==0
if __name__=='__main__':
    m=sys.argv[1]
    if m=='sound':sound()
    if m=='part':part(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    if m=='video':
        sound();N=round(SEC*60);q=[N*k//3 for k in range(4)]
        R=[subprocess.Popen([sys.executable,'dark.py','part',str(q[k]),str(q[k+1]),f'da{k}.mp4']) for k in range(3)];assert not any(x.wait() for x in R)
        open('da.txt','w').write(''.join(f"file 'da{k}.mp4'\n" for k in range(3)));subprocess.run('ffmpeg -y -loglevel error -f concat -i da.txt -i dark.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart dark.mp4'.split(),check=True)
