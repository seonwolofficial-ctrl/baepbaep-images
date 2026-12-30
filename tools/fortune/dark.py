"""어두운 점성술사 뱁뱁이: 10초 안에 멈추면 2027 운세, 못 멈추면 꽝(62 문서). python3 dark.py video. 유료 그림 0장
RPG 대사창으로 규칙 → 커튼이 확 걷힘 → 구슬을 덮은 천을 낚아챔 → 10초 동안 운세 120개 → 꽝"""
import fortune as F
from fortune import *
from dark_list import CARD
from dark_text import X,LANG,KOR,LINES
import astro_bird as Q
F.CARD=CARD;JK=F.JK=len(CARD)-1;F.card=functools.lru_cache(3)(F.card.__wrapped__)
Q.VIO,Q.VIOD=(88,64,150),(58,40,108)
OP0,WH,KO,CL0,SEC=5.20,6.00,26.00,34.20,34.70;SH=27.30;HOLD=2.5;S=.86;GY=1136;NS=480
WINE,WINED,CLO,CLOD=(98,26,54),(70,16,38),(56,42,98),(42,30,76);INK=(16,10,28)
GM='/home/claude/c/f/galmuri/package/dist/Galmuri11-Bold.ttf'
# 고전 RPG 오프닝: 글이 아래에서 위로 흘러가고 마지막 「꽝」만 가운데에 멈춘다. (글, 바로 앞 줄과의 간격, 크기)
CRAWL=[(s,g,z) for s,g,z in zip(X['crawl'],(0,122,200,122,200,146),(84,84,84,84,84,112))]
OFF=[int(v) for v in np.cumsum([g for _,g,_ in CRAWL])];C0,CEND,TS=1180,1130,5.56;DT=1.15
TX,TZ=7.1,1.34                                                                 # 맛보기: 맨 앞 1.3초는 돌아가는 구슬(장면 시각 TX부터)을 보여 주고 커튼이 확 닫힌다
def crawl_y(t):
    """첫 줄의 높이. 일정한 빠르기로 오르다가 끝에서 부드럽게 멈춘다"""
    D=C0+OFF[-1]-CEND;a=.35;v=D/(TS-a/2);return C0-(v*t if t<TS-a else v*(TS-a)+(v*a/2)*(1-(1-cl((t-TS+a)/a))**2))
def order():
    """480개가 꼭 한 번씩만 나온다. 엉뚱한 것과 큰 소원을 번갈아 섞고, 같은 그림은 이어서 나오지 않게"""
    JP=287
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
if not KOR:                                                                   # 외국어판: 나오는 순서와 그림은 그대로, 글자만 바꾼다
    WORD={ORD[k]:LINES[k] for k in range(NS)};CF=lambda z:ImageFont.truetype('/home/claude/c/f/'+('MPLUSRounded1c-Black.ttf' if LANG=='ja' else 'Baloo2.ttf'),z)
    def cf(z):
        f=CF(z)
        if LANG!='ja':f.set_variation_by_axes([800])
        return f
    def mid(d,s,y,z,mx,ink):
        while cf(z).getlength(s)>mx:z-=1
        f=cf(z)
        if LANG=='ja':d.text((540,y),s,font=f,fill=ink,anchor='mm')
        else:d.text((540,y-f.getbbox('H',anchor='ls')[1]/2-z*.03),s,font=f,fill=ink,anchor='ms')
    @functools.lru_cache(3)
    def card_(i):
        im=Image.new('RGBA',(W,H));q=ImageDraw.Draw(im);a,b=WORD[i];big=i==JK;mid(q,a,1314,(118 if LANG!='ja' else 132) if big else 78,590,(28,24,40,255));mid(q,b,1424,70 if big else 96,560,(28,24,40,255) if big else (196,30,72,255));return srf(im)
    F.card=card_
def idx(t):return ORD[max(0,min(NS-1,int(round((t-WH)*60)/HOLD+1e-6)))]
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
QUEEN=16.0;LAUGH=((QUEEN,9,.55,1,.7),) if os.path.exists('lau/queen.wav') else ()
def beats(q):
    """웃음 한 번의 마디 시각. 첫 마디는 길게 끌고 뒤로 갈수록 살짝 느려진다"""
    s,n,r_,_,_=q;t=s;o=[]
    for i in range(n):o.append(t);t+=((.21 if i==0 else .135)*(1+.05*max(0,i-n+3)))/r_
    return o
LB=[(b,q[4]) for q in LAUGH for b in beats(q)]
from talk_lines import made
TK=[(t_-DT,len(x_)/V.SR,[t_-DT+u for u,_ in sy_]) for t_,x_,sy_ in made()]
def pose(t):
    p=dict(x=540,y=GY,yaw=0,look=4*math.sin(t*1.1),pitch=11,rot=1.2*math.sin(t*1.3),sq=1+.010*math.sin(t*2.6),up=0,zoom=1,sym=0,lid=1,bur=False,front=0,cheek=0)
    e=K(t,(WH-.36,0),(WH-.10,1),(WH-.02,1),(WH+.06,0));u=K(t,(WH-.03,0),(WH+.12,1.08),(WH+.24,1),(WH+.50,1),(WH+.9,0));p['rot']+=-7*e+9*u;p['sq']+=-.06*e+.045*u+jel(t-WH-.14,.05,22,6);p['up']+=20*u;p['look']+=-9*e+14*u;p['pitch']+=5*e-6*u
    k=K(t,(WH+.6,0),(WH+1.1,1),(KO-.05,1),(KO+.1,0));a=tau*(t-WH)/1.5;p['x']+=9*math.sin(a-.9)*k;p['rot']+=2.6*math.sin(a-.7)*k;p['pitch']+=3*math.sin(2*a-.5)*k;p['look']+=6*math.sin(a*.5)*k
    h=K(t,(KO+.20,0),(KO+.36,1),(KO+1.0,1),(KO+1.16,0));p['rot']+=8*h;p['sq']+=-.03*h;p['pitch']-=3*h
    e=t-SH-1.15;p['look']+=K(e,(1.15,0),(1.27,-26),(1.42,-26),(1.56,24),(1.72,24),(1.84,0));p['rot']+=K(e,(1.70,0),(1.86,-5),(3.7,-5),(3.95,0));p['zoom']+=K(e,(1.68,0),(1.84,.085),(1.94,.07),(3.7,.07),(3.95,0));p['pitch']+=K(e,(1.68,0),(1.84,5),(3.7,5),(3.95,0));p['up']-=K(e,(1.68,0),(1.84,12),(3.7,12),(3.95,0))
    for b,v in LB:                                                            # 웃을 때마다 몸이 들썩
        u=t-b
        if 0<u<.3:w=v*math.exp(-u*13)*math.sin(min(u*24,math.pi));p['up']+=15*w;p['sq']+=.034*w;p['pitch']-=5*w
    for q in LAUGH:e=beats(q)[-1]+.16;p['pitch']-=5*K(t,(q[0]-.10,0),(q[0]+.06,1),(e,1),(e+.22,0));p['rot']+=2.2*math.sin((t-q[0])*9)*K(t,(q[0],0),(q[0]+.1,1),(e,1),(e+.2,0))
    for i,(a_,L_,Sy) in enumerate(TK):                                       # 말할 때: 음절마다 까딱, 말하는 동안 살짝 앞으로
        if a_-.2<t<a_+L_+.4:
            for u in Sy:
                w=math.exp(-((t-u-.055)/.045)**2);p['sq']-=.022*w;p['pitch']+=4.2*w
            k=K(t,(a_-.14,0),(a_+.04,1.08),(a_+.14,1),(a_+L_,1),(a_+L_+.24,0));p['zoom']+=(.020,.025,.045)[i]*k;p['pitch']+=(1,-3,3)[i]*k;p['rot']+=(0,-9,0)[i]*k;p['look']+=(0,-7,0)[i]*k
    if t>=SH:p['x']-=158;p['y']+=26;p['zoom']*=.97
    p['lid']*=blink(t,OP0+.42,WH+.62,WH+3.1,WH+5.9,WH+8.4,WH+11.2,WH+14.1,WH+17.3,KO+.62,SH+.8,SH+3.9,SH+5.6);p['sym']=sm(cl(1-abs(p['look'])/10));return p
@functools.lru_cache(None)
def hatd():return hat_chain(lambda t:(lambda p:p['look']*.9+p['rot']*1.1)(pose(t)),SEC+1,lambda t:(lambda p:p['up']/S+260*(p['sq']-1)-p['pitch']*1.2)(pose(t)))
# ── 커튼 ──
SG=PchipInterpolator((470,760,1120,1400,1920),(452,460,484,476,470))
def opn(t,y):
    lag=.10*cl((y-470)/1300)
    if t+DT<TZ:return 1-sm(cl((t+DT-1.0-lag)/.20))
    d=t-OP0-lag;k=0
    if d>0:k=1-math.exp(-d*10.5)*(math.cos(d*12)+.70*math.sin(d*12)) if d<1.3 else 1
    d=t-CL0-lag*.6
    if d>0:k=1-sm(cl(d/.30))
    k*=1-K(t+lag*.5,(SH-.25,0),(SH-.03,1),(SH+.06,1),(SH+.40,0))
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
    d=K(t,(OP0-.2,.34),(OP0+.3,0),(CL0,0),(SEC,.34))*K(t+DT,(1.0,0),(1.3,1));gr=C.RadialGradient(540,1000,260,540,1000,1150);gr.add_color_stop_rgba(0,.05,.01,.06,d*.55);gr.add_color_stop_rgba(1,.03,.0,.05,K(t+DT,(1.0,.16),(1.3,1))*K(t,(SH-.01,.62),(SH,.10),(CL0,.10),(SEC,.62)));c.set_source(gr);c.paint()
def roof(c):
    n=6;w=W/n;c.new_path();c.move_to(-20,-20);c.line_to(-20,478);[c.curve_to(i*w+w*.12,528,i*w+w*.88,528,(i+1)*w,478) for i in range(n)];c.line_to(W+20,478);c.line_to(W+20,-20);c.close_path();ln(c,(62,15,36),18);c.save();c.rectangle(0,0,W,470);g=LG(0,0,0,470,(0,(22,6,16)),(.55,(74,18,38)),(1,(62,15,36)));c.set_source(g);c.fill();c.restore()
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
HM='/home/claude/c/f/serif/hm.ttf'                                           # 함렛(OFL). 돌에 새긴 듯 각진 굵은 명조
@functools.lru_cache(None)
def hf(z,w=900):
    if LANG=='ja':return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc',z,index=0)
    f=ImageFont.truetype(HM,z);f.set_variation_by_axes([w]);return f
GOLDS=((0,(255,246,208)),(.34,(246,206,120)),(.52,(196,138,54)),(.60,(150,96,36)),(.74,(232,184,96)),(1,(255,226,150)))
BLOOD=((0,(255,170,140)),(.35,(232,60,52)),(.60,(130,14,22)),(.78,(204,40,40)),(1,(255,120,96)))
BONE=((0,(255,252,240)),(.55,(240,226,198)),(1,(206,184,146)))
def fit(s,z,w,mx):
    while hf(z,w).getlength(s)>mx:z-=1
    return hf(z,w)
def carve(im,xy,s,font,anchor='mm',st=GOLDS,edge=4,glow=None,drop=6):
    """금속에 새긴 글씨: 위아래로 결이 다른 금빛 + 어두운 테두리 + 묵직한 그림자"""
    from PIL import ImageFilter
    x0,y0,x1,y1=font.getbbox(s,anchor=anchor);x0,y0,x1,y1=int(xy[0]+x0)-40,int(xy[1]+y0)-40,int(xy[0]+x1)+40,int(xy[1]+y1)+40;w,h=x1-x0,y1-y0;p=(xy[0]-x0,xy[1]-y0);M=lambda k:(lambda m:(ImageDraw.Draw(m).text(p,s,font=font,fill=255,anchor=anchor,stroke_width=k),m)[1])(Image.new('L',(w,h)))
    body,rim=M(0),M(edge)
    if glow:g=M(edge+4).filter(ImageFilter.GaussianBlur(14));im.alpha_composite(Image.merge('RGBA',[Image.new('L',(w,h),v) for v in glow[:3]]+[g.point(lambda v:int(v*glow[3]))]),(max(0,x0),max(0,y0)))
    sh=M(edge).filter(ImageFilter.GaussianBlur(3));im.alpha_composite(Image.merge('RGBA',[Image.new('L',(w,h),v) for v in(6,2,8)]+[sh]),(max(0,x0),max(0,y0+drop)))
    im.alpha_composite(Image.merge('RGBA',[Image.new('L',(w,h),v) for v in(22,10,12)]+[rim]),(max(0,x0),max(0,y0)))
    u=np.clip((np.arange(h)-40)/max(1,h-80),0,1);ks=[k for k,_ in st];gr=np.stack([np.interp(u,ks,[q[c] for _,q in st]) for c in range(3)],1);G=np.repeat(gr[:,None],w,1).astype(np.uint8);im.alpha_composite(Image.fromarray(np.dstack([G,np.array(body)])),(max(0,x0),max(0,y0)))
    a=np.array(body).astype(int);hi=np.clip(a-np.roll(a,2,0),0,255);im.alpha_composite(Image.fromarray(np.dstack([np.full((h,w),255,np.uint8),np.full((h,w),250,np.uint8),np.full((h,w),225,np.uint8),(hi*.75).astype(np.uint8)])),(max(0,x0),max(0,y0)))      # 윗면 모서리에 빛
@functools.lru_cache(None)
def head():
    im=Image.new('RGBA',(W,H));carve(im,(540,292),X['head'][0],fit(X['head'][0],122,900,900),glow=(255,150,60,.28));d=ImageDraw.Draw(im);f=hf(54,800);s=X['head'][1];w=f.getlength(s)
    carve(im,(540,412),s,f,st=BONE,edge=3,drop=4)
    for q in(-1,1):                                                           # 양옆 새김 무늬
        a=540+q*(w/2+34);b=a+q*150;d.line((a+q*18,413,b,413),fill=(214,160,76,255),width=4);d.polygon([(a+q*8-9,413),(a+q*8,402),(a+q*8+9,413),(a+q*8,424)],fill=(240,196,110,255));d.polygon([(b-5,413),(b,407),(b+5,413),(b,419)],fill=(240,196,110,255))
    return srf(im)
@functools.lru_cache(None)
def mk():
    im=Image.new('RGBA',(W,H));ImageDraw.Draw(im).text((130,1748),'@baepbaep_official',font=ImageFont.truetype('gaegu-latin.ttf',32),fill=(176,162,208,255));return srf(im)
@functools.lru_cache(None)
def bust():
    im=Image.new('RGBA',(W,H));carve(im,(540,1238),X['bust'][0],fit(X['bust'][0],160,900,560),st=BLOOD,edge=5,glow=(220,30,30,.40),drop=7);carve(im,(540,1372),X['bust'][1],fit(X['bust'][1],58,800,560),st=BONE,edge=3,drop=4);return srf(im)
@functools.lru_cache(None)
def crawl_im():
    im=Image.new('RGBA',(W,2000))
    for (s,_,z),y in zip(CRAWL,OFF):
        if y==OFF[-1]:carve(im,(540,300+y),s,fit(s,z,900,900),st=BLOOD,edge=5,glow=(230,30,30,.40),drop=6)
        else:carve(im,(540,300+y),s,fit(s,z,850,900),edge=4)
    d=ImageDraw.Draw(im)
    for a,b in((1,2),(3,4)):                                            # 문단 사이 작은 마름모
        y=300+(OFF[a]+OFF[b])/2;d.polygon([(531,y),(540,y-11),(549,y),(540,y+11)],fill=(200,146,66,255));[d.line((540+q*24,y,540+q*110,y),fill=(150,104,48,255),width=3) for q in(-1,1)]
    a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return C.ImageSurface(C.FORMAT_ARGB32,W,2000,data=a,stride=W*4),a
def embers(c,t,k=1,n=34):
    """아래에서 피어오르는 불티"""
    for i in range(n):
        a,b,e=(i*.618)%1,(i*.377+.13)%1,(i*.271+.4)%1;u=(t*(.10+.10*b)+a)%1;y=1900-1420*u;x=40+1000*e+34*math.sin(t*(1+b)+i)+30*u*math.sin(i*2.3);z=(2.2+3.4*b)*(1-.5*u);f=k*min(1,u*8)*(1-u)**.7*(.55+.45*math.sin(t*9+i*1.9))
        if f<=.02:continue
        gr=C.RadialGradient(x,y,0,x,y,z*4.5);gr.add_color_stop_rgba(0,1,.62,.22,.75*f);gr.add_color_stop_rgba(.25,1,.40,.10,.32*f);gr.add_color_stop_rgba(1,.8,.15,.02,0);c.set_source(gr);c.new_path();c.arc(x,y,z*4.5,0,7);c.fill()
def crawl(c,t):
    T=t+DT
    if t>OP0+.10:return
    k=K(t,(OP0-.05,1),(OP0+.10,0))*K(T,(1.24,0),(1.42,1))
    if k<=0:return
    c.new_path();c.rectangle(0,440,W,H);c.set_source_rgba(.03,.01,.05,.66*k);c.fill();embers(c,t,k);c.push_group();c.set_source_surface(crawl_im()[0],0,round(crawl_y(T)-300,2));c.paint();P=c.pop_group();gr=C.LinearGradient(0,520,0,1840)
    for u,a in((0,0),(.13,1),(.80,1),(1,0)):gr.add_color_stop_rgba(u,0,0,0,a*k)
    c.save()
    if T>TS-.02:e=T-TS;z=1+.16*math.exp(-e*9)*math.cos(e*26);c.translate(540,CEND);c.scale(z,z);c.translate(-540,-CEND)
    c.set_source(P);c.mask(gr);c.restore();c.new_path()
# ── 다크 약팔이: 확률업 포션 상점. 한 줄에 포션 → 효과 → 사용법이 바로 읽히게(2026-12-30 사용자) ──
SHOP=[(a,b,k) for (a,b),k in zip(X['shop'],((255,120,136),(120,220,136),(120,180,255),(206,146,255),(255,190,76)))]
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
def LG(x0,y0,x1,y1,*S):
    g=C.LinearGradient(x0,y0,x1,y1);[g.add_color_stop_rgb(k,*[v/255 for v in q]) for k,q in S];return g
STEEL=((0,(250,252,255)),(.45,(176,188,206)),(.55,(104,114,136)),(1,(206,216,230)));AUR=((0,(255,242,190)),(.45,(236,184,84)),(.58,(150,96,32)),(1,(246,206,120)))
def fo_(c,src,w=5):c.set_source(src);c.fill_preserve();c.set_source_rgb(.06,.03,.05);c.set_line_width(w);c.stroke()
def relic(c,k,t):
    """다섯 가지 물건: 심장 포션, 깃펜, 방패, 검, 왕관. 가운데가 0,0이고 반지름 40쯤"""
    c.save();c.new_path()
    if k==0:                                                                  # 붉은 심장 포션
        c.move_to(-9,-30);c.line_to(-9,-20);c.curve_to(-42,-8,-38,38,0,38);c.curve_to(38,38,42,-8,9,-20);c.line_to(9,-30);c.close_path();fo_(c,LG(-30,0,30,0,(0,(120,130,150)),(.3,(230,238,246)),(1,(96,104,126))))
        c.save();c.new_path();c.arc(0,9,24,0,7);c.clip();s=2.5*math.sin(t*4);c.move_to(-30,-2+s);c.curve_to(-10,-8+s,10,4-s,30,-2-s);c.line_to(30,40);c.line_to(-30,40);c.close_path();c.set_source(LG(0,-6,0,36,(0,(255,110,110)),(1,(130,8,28))));c.fill();c.restore()
        A.item(c,1,0,12,11,0);rr(c,-13,-40,26,12,4);fo_(c,LG(0,-40,0,-28,(0,(206,150,90)),(1,(110,66,34))),4);c.new_path();c.arc(0,8,27,math.radians(195),math.radians(235));c.set_source_rgba(1,1,1,.85);c.set_line_width(4);c.stroke()
    if k==1:                                                                  # 깃펜
        c.rotate(.62);c.move_to(0,42);c.curve_to(-5,20,-22,10,-19,-14);c.curve_to(-17,-32,-4,-42,8,-46);c.curve_to(22,-26,22,2,5,22);c.line_to(1,42);c.close_path();fo_(c,LG(-20,-40,20,20,(0,(255,255,250)),(.5,(226,228,214)),(1,(140,150,140))))
        c.move_to(0,40);c.curve_to(0,14,2,-10,7,-36);c.set_source_rgb(.42,.36,.28);c.set_line_width(3);c.stroke()
        for y in(-22,-8,6):c.move_to(3,y+6);c.line_to(-13,y-3);c.move_to(4,y+4);c.line_to(15,y-7)
        c.set_source_rgba(.30,.32,.28,.7);c.set_line_width(2.6);c.stroke();c.new_path();c.move_to(-6,28);c.line_to(7,28);c.line_to(0,52);c.close_path();fo_(c,LG(0,34,0,50,*AUR),3)
    if k==2:                                                                  # 방패
        c.move_to(0,-40);c.curve_to(12,-32,24,-29,34,-29);c.curve_to(36,8,22,32,0,43);c.curve_to(-22,32,-36,8,-34,-29);c.curve_to(-24,-29,-12,-32,0,-40);c.close_path();fo_(c,LG(-30,-36,30,40,*STEEL))
        c.save();c.scale(.74,.74);c.move_to(0,-40);c.curve_to(12,-32,24,-29,34,-29);c.curve_to(36,8,22,32,0,43);c.curve_to(-22,32,-36,8,-34,-29);c.curve_to(-24,-29,-12,-32,0,-40);c.close_path();fo_(c,LG(0,-36,0,40,(0,(110,176,255)),(1,(22,54,128))),4);c.restore()
        c.new_path();c.rectangle(-4,-26,8,52);c.rectangle(-22,-9,44,8);c.set_source(LG(-20,-26,20,26,*AUR));c.fill();c.new_path();c.arc(0,-5,8,0,7);fo_(c,LG(-6,-12,6,4,*AUR),3)
    if k==3:                                                                  # 검
        c.rotate(.70);c.move_to(0,-52);c.line_to(9,-38);c.line_to(8,18);c.line_to(-8,18);c.line_to(-9,-38);c.close_path();fo_(c,LG(-9,0,9,0,(0,(255,255,255)),(.48,(200,190,236)),(.52,(104,84,160)),(1,(196,176,240))));c.move_to(0,-42);c.line_to(0,16);c.set_source_rgba(.30,.20,.52,.8);c.set_line_width(2.4);c.stroke()
        rr(c,-24,17,48,9,4);fo_(c,LG(0,17,0,26,*AUR),4);c.new_path();c.rectangle(-5,26,10,17);fo_(c,LG(-5,0,5,0,(0,(120,70,50)),(1,(56,28,24))),4);c.new_path();c.arc(0,48,7,0,7);fo_(c,LG(-6,42,6,54,(0,(226,170,255)),(1,(110,40,170))),4)
    if k==4:                                                                  # 전설의 왕관
        c.move_to(-36,26);c.line_to(-42,-20);c.line_to(-20,2);c.line_to(0,-38);c.line_to(20,2);c.line_to(42,-20);c.line_to(36,26);c.close_path();fo_(c,LG(0,-38,0,26,*AUR));rr(c,-37,20,74,15,5);fo_(c,LG(0,20,0,35,(0,(255,226,150)),(1,(150,92,30))),4)
        for x,y,r_ in((-42,-23,5.5),(0,-41,7),(42,-23,5.5)):c.new_path();c.arc(x,y,r_,0,7);fo_(c,LG(0,y-6,0,y+6,(0,(255,250,220)),(1,(214,150,50))),3)
        for x,q in((-20,((130,200,255),(20,70,160))),(0,((255,130,130),(150,10,30))),(20,((150,240,170),(20,110,60)))):c.new_path();c.arc(x,27.5,5,0,7);fo_(c,LG(0,22,0,33,(0,q[0]),(1,q[1])),2.6)
    c.restore()
CT=1000                                                                       # 계산대 윗면이 시작되는 높이
SPOT=((232,1140,1.75),(540,1140,1.75),(848,1140,1.75),(330,1504,1.95),(750,1510,1.95))
def grain(c,x,y,w,h,base,seed,plank=0,horiz=True,dark=.30):
    """나무결: 널판마다 밝기가 다르고 결이 휘며 흐른다"""
    R=np.random.default_rng(seed);c.save();c.rectangle(x,y,w,h);c.clip();n=max(1,round((h if horiz else w)/plank));s=(h if horiz else w)/n
    for i in range(n):
        f=R.uniform(.84,1.10);k=[min(255,v*f) for v in base];a=(x,y+i*s,w,s+1) if horiz else (x+i*s,y,s+1,h);g=LG(a[0],a[1],a[0]+(0 if horiz else a[2]),a[1]+(a[3] if horiz else 0),(0,[min(255,v*1.16) for v in k]),(.2,k),(.85,[v*.86 for v in k]),(1,[v*.52 for v in k]));c.rectangle(*a);c.set_source(g);c.fill()
        for _ in range(int(26*(w if horiz else h)/1000)):
            l=R.uniform(80,420);u=R.uniform(-60,(w if horiz else h));v=R.uniform(4,s-4);q=R.uniform(-5,5)
            P=[(0,0),(l*.3,q),(l*.7,-q),(l,q*.6)];P=[(x+u+m,y+i*s+v+o) if horiz else (x+i*s+v+o,y+u+m) for m,o in P];c.new_path();c.move_to(*P[0]);c.curve_to(*P[1],*P[2],*P[3]);li=R.random()<.35;c.set_source_rgba(*((1,.80,.52) if li else (.10,.03,.01)),R.uniform(.05,.12) if li else R.uniform(.10,dark));c.set_line_width(R.uniform(1,3.2));c.stroke()
        if R.random()<.55:                                                    # 옹이
            u,v=R.uniform(.1,.9)*(w if horiz else h),s*R.uniform(.35,.65);a,b=(x+u,y+i*s+v) if horiz else (x+i*s+v,y+u)
            for m in(15,10,5):c.save();c.translate(a,b);c.scale(m*(1.7 if horiz else .8),m*(.8 if horiz else 1.7));c.new_path();c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(.12,.04,.02,.26);c.fill()
    c.restore()
def jar(c,x,y,k,z,f):
    """선반 위 물건. y는 바닥"""
    c.save();c.translate(x,y);c.scale(z,z);c.new_path();lt,dk=[min(255,v*1.5) for v in f],[v*.45 for v in f]
    if k==0:                                                                  # 항아리
        c.move_to(-20,-84);c.line_to(20,-84);c.curve_to(22,-66,44,-58,44,-32);c.curve_to(44,-8,26,0,0,0);c.curve_to(-26,0,-44,-8,-44,-32);c.curve_to(-44,-58,-22,-66,-20,-84);c.close_path();fo_(c,LG(-44,0,44,0,(0,f),(.28,lt),(1,dk)));rr(c,-25,-94,50,13,5);fo_(c,LG(-25,0,25,0,(0,f),(.3,lt),(1,dk)))
    if k==1:                                                                  # 긴 병
        c.move_to(-9,-104);c.line_to(9,-104);c.line_to(9,-76);c.curve_to(26,-66,25,-56,25,-40);c.line_to(25,-6);c.line_to(-25,-6);c.line_to(-25,-40);c.curve_to(-25,-56,-26,-66,-9,-76);c.close_path();fo_(c,LG(-25,0,25,0,(0,f),(.25,lt),(1,dk)));rr(c,-11,-116,22,15,4);fo_(c,LG(0,-116,0,-100,(0,(180,130,80)),(1,(90,54,30))),4)
    if k==2:                                                                  # 책 더미
        for i,(w,q) in enumerate(((78,f),(66,(150,60,50)),(72,(60,90,80)))):rr(c,-w/2+3*(i%2),-22*(i+1),w,21,3);fo_(c,LG(0,-22*(i+1),0,-22*i,(0,[min(255,v*1.3) for v in q]),(1,[v*.55 for v in q])),4)
    if k==3:                                                                  # 나무 상자
        rr(c,-42,-58,84,58,4);fo_(c,LG(0,-58,0,0,(0,(170,112,62)),(1,(82,46,24))));[(c.move_to(-42,q),c.line_to(42,q)) for q in(-38,-18)];c.set_source_rgba(.1,.04,.02,.8);c.set_line_width(4);c.stroke()
    c.restore()
@functools.lru_cache(None)
def shop_back():
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_join(1);c.set_line_cap(1);grain(c,0,440,W,600,(92,56,36),3,118,False);R=np.random.default_rng(12);PAL=((150,72,52),(70,108,120),(110,86,140),(92,120,72),(176,128,62),(128,60,84))
    for n,y in enumerate((716,900)):
        for i,x in enumerate(range(118,1010,92)):k=int(R.choice(4,p=(.42,.34,.14,.10)));jar(c,x+R.uniform(-9,9),y,k,R.uniform(.84,1.08),PAL[int(R.integers(6))])
        c.new_path();c.rectangle(0,y,W,24);fo_(c,LG(0,y,0,y+24,(0,(176,116,66)),(.4,(120,72,42)),(1,(58,32,20))));g=C.LinearGradient(0,y+24,0,y+64);g.add_color_stop_rgba(0,0,0,0,.55);g.add_color_stop_rgba(1,0,0,0,0);c.rectangle(0,y+24,W,40);c.set_source(g);c.fill()
    c.rectangle(0,440,W,640);c.set_source_rgba(.07,.02,.05,.50);c.fill();g=C.RadialGradient(380,820,40,380,820,640);g.add_color_stop_rgba(0,1,.62,.26,.40);g.add_color_stop_rgba(.5,.9,.40,.14,.14);g.add_color_stop_rgba(1,0,0,0,0);c.rectangle(0,440,W,640);c.set_source(g);c.fill();s.flush();return s
@functools.lru_cache(None)
def shop_table():
    """계산대: 윗면 널판 + 앞면. 가운데가 밝다"""
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_join(1);c.set_line_cap(1);grain(c,0,CT,W,790,(164,102,56),8,132,True,.34);c.rectangle(0,1786,W,134);c.set_source_rgb(.10,.05,.03);c.fill();grain(c,0,1812,W,108,(96,56,34),9,108,True);c.rectangle(0,1782,W,34);fo_(c,LG(0,1782,0,1816,(0,(214,146,84)),(.45,(142,86,48)),(1,(66,36,22))),6)
    c.new_path();c.rectangle(-10,CT-3,W+20,20);fo_(c,LG(0,CT-3,0,CT+17,(0,(226,160,96)),(1,(130,78,44))),7)
    g=C.RadialGradient(540,1340,120,540,1380,820);g.add_color_stop_rgba(0,1,.78,.42,.26);g.add_color_stop_rgba(.45,.4,.16,.04,.10);g.add_color_stop_rgba(1,.05,.01,.02,.78);c.rectangle(0,CT+17,W,H);c.set_source(g);c.fill()
    s.flush();return s
def paper(c,x,y,w,h,seed,tail=None,lit=1):
    """가장자리가 해진 양피지"""
    R=np.random.default_rng(seed);P=[];n=max(3,int(w/26));m=max(2,int(h/26));P+=[(x-w/2+w*i/n,y-h/2+R.uniform(-3,3)) for i in range(n)];P+=[(x+w/2+R.uniform(-3,3),y-h/2+h*i/m) for i in range(m)]
    P+=[(x+w/2-w*i/n,y+h/2+R.uniform(-3,3)) for i in range(n)];P+=[(x-w/2+R.uniform(-3,3),y+h/2-h*i/m) for i in range(m)]
    if tail:k=len(P)-max(1,m//2);P[k:k]=[(x-w/2,y+16),tail,(x-w/2,y-14)]
    c.new_path();[c.line_to(a+4,b+8) for a,b in P];c.close_path();c.set_source_rgba(.05,.01,.01,.5);c.fill();c.new_path();[c.line_to(*q) for q in P];c.close_path();g=C.RadialGradient(x,y,8,x,y,max(w,h)*.62);g.add_color_stop_rgb(0,.99*lit,.93*lit,.78*lit);g.add_color_stop_rgb(1,.86*lit,.72*lit,.50*lit);c.set_source(g);c.fill_preserve();c.set_source_rgb(.24,.12,.07);c.set_line_width(5);c.stroke()
INKS=((176,24,40),(20,104,52),(24,72,160),(104,32,156),(172,84,0))
@functools.lru_cache(None)
def tag(i):
    """물건 앞 가격표: 「댓글 달면 / 확률 +5%」"""
    x,y,z=SPOT[i];big=i>2;w,h=(384,162) if big else (292,140);z=(70 if i==4 else 62) if big else 54;z=fit(SHOP[i][1],z,900,w-44).size;z1=(50 if big else 42) if KOR else min(50 if big else 42,z-3);y=(1482 if not big else 1690)-(180 if not big else 0)
    y=1302 if not big else 1690;s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_join(1);paper(c,x,y,w,h,20+i);s.flush();im=Image.frombuffer('RGBA',(W,H),bytes(s.get_data()),'raw','BGRA',0,1).copy();d=ImageDraw.Draw(im);d.text((x,y-(42 if big else 32)),SHOP[i][0],font=fit(SHOP[i][0],z1,850,w-44),fill=(52,24,16,255),anchor='mm')
    z=(70 if i==4 else 62) if big else 54
    while hf(z).getlength(SHOP[i][1])>w-44:z-=1
    d.text((x,y+(34 if big else 26)),SHOP[i][1],font=hf(z),fill=INKS[i]+(255,),anchor='mm')
    return srf2(im)
def srf2(im):
    a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return C.ImageSurface(C.FORMAT_ARGB32,W,H,data=a,stride=W*4),a
@functools.lru_cache(None)
def sign():
    """천장에 매단 나무 간판"""
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_join(1);c.set_line_cap(1)
    for x in(680,912):
        for i in range(5):c.save();c.translate(x,478+i*17);c.scale(5 if i%2 else 7,10);c.new_path();c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(.12,.07,.05);c.set_line_width(8);c.stroke_preserve();c.set_source_rgb(.72,.55,.32);c.set_line_width(4);c.stroke()
    rr(c,616,552,360,112,10);c.save();c.clip();grain(c,616,552,360,112,(132,78,44),21,56);c.restore();rr(c,616,552,360,112,10);c.set_source_rgb(.09,.04,.03);c.set_line_width(12);c.stroke_preserve();c.set_source(LG(616,552,976,664,*AUR));c.set_line_width(6);c.stroke()
    for x in(632,960):
        for y in(568,648):c.new_path();c.arc(x,y,5,0,7);fo_(c,LG(x-4,y-4,x+4,y+4,*AUR),2.5)
    s.flush();im=Image.frombuffer('RGBA',(W,H),bytes(s.get_data()),'raw','BGRA',0,1).copy();carve(im,(796,606),X['sign'],fit(X['sign'],54,900,316),edge=4,drop=4);return srf2(im)
@functools.lru_cache(12)
def talk(m):
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_join(1);paper(c,802,786,348,168,41,(604,838));s.flush();im=Image.frombuffer('RGBA',(W,H),bytes(s.get_data()),'raw','BGRA',0,1).copy();d=ImageDraw.Draw(im);(a,b),f=X['talk'],fit(max(X['talk'],key=hf(48,850).getlength),48,850,308)
    d.text((648,756),a[:m],font=f,fill=(52,24,16,255),anchor='lm');d.text((648,818),b[:max(0,m-len(a))],font=f,fill=(52,24,16,255),anchor='lm');return srf2(im)
TALK=sum(map(len,X['talk']))
@functools.lru_cache(None)
def note():
    im=Image.new('RGBA',(W,H));carve(im,(540,1862),X['note'],fit(X['note'],42,800,900),edge=3,drop=3);return srf2(im)
def shopscene(c,t,p,B,WI):
    """뱁뱁이네 가게. 뒷벽 선반 → 뱁뱁이 → 계산대와 물건 → 날개"""
    d=t-SH;P=lambda q:(c.set_source_surface(q,0,0),c.paint(),c.new_path());P(shop_back());fl=1+.06*math.sin(t*9)+.04*math.sin(t*17)
    def warm(f):
        c.push_group();f();c.set_operator(C.OPERATOR_ATOP);g=C.LinearGradient(0,540,0,1000);g.add_color_stop_rgba(0,.16,.05,.05,.26);g.add_color_stop_rgba(1,.30,.12,.02,.04);c.set_source(g);c.paint();c.set_operator(C.OPERATOR_OVER);c.pop_group_to_source();c.paint();c.new_path()
    warm(B)
    sw=.030*math.exp(-max(0,d-.1)*1.3)*math.sin(d*6.2)+.006*math.sin(t*1.8);c.save();c.translate(796,470);c.rotate(sw);c.translate(-796,-470);P(sign()[0]);c.restore()
    P(shop_table());cur=sum(d>=q for q in SEL)-1
    for i,(x,y,z) in enumerate(SPOT):
        e=d-.34-.09*i
        if e<0:continue
        f=cl(e/.16);yy=y-150*(1-f)**2+(-9*math.sin(math.pi*cl((e-.16)/.14)) if e<.30 else 0);hop=ro=0;zz=z
        if i==cur:
            g=d-SEL[i];hop=-22*abs(math.sin(g*5.2))*math.exp(-g*.75);zz*=1+.10*math.exp(-g*8);ro=.12*math.sin(g*15)*math.exp(-g*4);q=C.RadialGradient(x,y,10,x,y,150*z/1.75);k=min(1,g/.1);q.add_color_stop_rgba(0,1,.86,.46,.62*k*fl);q.add_color_stop_rgba(1,1,.60,.16,0);c.set_source(q);c.arc(x,y,170*z/1.75,0,7);c.fill()
        c.save();c.translate(x+6,y+45*z);c.scale(58*z,14*z);q=C.RadialGradient(0,0,0,0,0,1);q.add_color_stop_rgba(0,.06,.01,.01,.70*f*f);q.add_color_stop_rgba(1,.06,.01,.01,0);c.set_source(q);c.new_path();c.arc(0,0,1,0,7);c.fill();c.restore()
        c.save();c.translate(x,yy+hop);c.rotate(ro);c.scale(zz,zz);relic(c,i,t);c.restore()
        if e>.12:
            k=1-.25*math.exp(-(e-.12)*16)*math.cos((e-.12)*24);ty=1302 if i<3 else 1690;z2=k*(1+(.07*math.exp(-(d-SEL[i])*6) if i==cur else 0));c.save();c.translate(x,ty);c.scale(z2,z2);c.translate(-x,-ty);P(tag(i)[0]);c.restore()
    if cur>=4:
        for i,(a,b) in enumerate(((-92,-70),(88,-84),(104,30),(-104,40),(0,-112))):
            z=max(0,math.sin(d*5+i*1.7))**3*20+.01;X_,Y=SPOT[4][0]+a,SPOT[4][1]+b;c.new_path()
            for j in range(8):q=math.pi*j/4;w=z if j%2==0 else z*.22;c.line_to(X_+w*math.sin(q),Y-w*math.cos(q))
            c.close_path();c.set_source_rgb(1,.96,.74);c.fill()
    if cur>=3:
        g=cl((d-SEL[3])/.34)
        if 0<g<1:c.new_path();c.arc(SPOT[3][0]-50+124*g,SPOT[3][1]+62-150*g,16*math.sin(math.pi*g),0,7);c.set_source_rgba(1,1,1,.9);c.fill()
    warm(WI)
    if d>2.86:
        e=d-2.86;k=1-math.exp(-e*15)*math.cos(e*18);m=int(cl((d-2.95)*17/TALK)*TALK+1e-6);c.save();c.translate(612,836);c.scale(k,k);c.translate(-612,-836);P(talk(m)[0]);c.restore()
    P(note()[0]);g=C.RadialGradient(540,1150,420,540,1150,1080);g.add_color_stop_rgba(0,0,0,0,0);g.add_color_stop_rgba(1,.04,.0,.03,.55);c.set_source(g);c.paint();embers(c,t,.5,18)
# ── 회중시계: 20.00에서 0.00까지 줄어든다. 바깥 눈금도 함께 줄고, 마지막 5초는 붉게 뛴다 ──
WX,WY,WR=860,674,118
@functools.lru_cache(None)
def digit(ch,red):
    im=Image.new('RGBA',(200,220));carve(im,(100,110),ch,hf(58),st=BLOOD if red else GOLDS,edge=4,drop=3);a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return C.ImageSurface(C.FORMAT_ARGB32,200,220,data=a,stride=800),a
def watch(c,t):
    if not OP0-.05<t<SH:return
    tq=math.floor(t*60+1e-6)/60;left=max(0,min(20,KO-tq));red=left<=5;e=t-OP0-.30;drop=-330*(1-cl(e/.22))**2 if e<.22 else 0
    if e<0:return
    sw=.10*math.exp(-e*2.2)*math.sin(e*8)+.012*math.sin(t*2.3);z=1
    if red and t<KO:u=left%1;u=1-u;z=1+.075*math.exp(-u*9)
    if t>=KO:q=t-KO;sw+=.16*math.exp(-q*4)*math.sin(q*38)
    c.save();c.translate(WX,470);c.rotate(sw);c.translate(-WX,-470+drop)
    for i in range(5):c.save();c.translate(WX,474+i*15);c.scale(5 if i%2 else 7,9);c.new_path();c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(.10,.05,.04);c.set_line_width(8);c.stroke_preserve();c.set_source_rgb(.80,.61,.34);c.set_line_width(4);c.stroke()
    c.translate(WX,WY);c.scale(z,z);c.new_path();c.arc(0,-WR-8,15,0,7);c.set_source_rgb(.08,.04,.04);c.set_line_width(15);c.stroke_preserve();c.set_source(LG(-15,-WR-20,15,-WR+6,*AUR));c.set_line_width(7);c.stroke()
    c.new_path();c.arc(0,0,WR,0,7);fo_(c,LG(-WR,-WR,WR,WR,*AUR),7);c.new_path();c.arc(0,0,WR-13,0,7);g=C.RadialGradient(0,-20,8,0,0,WR);g.add_color_stop_rgb(0,*((.30,.07,.09) if red else (.23,.14,.20)));g.add_color_stop_rgb(1,.05,.02,.05);fo_(c,g,5)
    f=left/20;a0=-math.pi/2;n=40                                              # 바깥 눈금 40개가 하나씩 꺼진다
    for i in range(n):
        a=a0+tau*(i+.5)/n;on=(i+.5)/n<=f;c.new_path();c.move_to((WR-31)*math.cos(a),(WR-31)*math.sin(a));c.line_to((WR-20)*math.cos(a),(WR-20)*math.sin(a));c.set_source_rgba(*(((1,.30,.26,1) if red else (1,.80,.42,1)) if on else (.6,.45,.4,.20)));c.set_line_width(5.5);c.stroke()
    s=f'{left:05.2f}' if left>=10 else f'{left:.2f}';wd=[17 if ch=='.' else 37 for ch in s];x=-sum(wd)/2
    for ch,w in zip(s,wd):c.set_source_surface(digit(ch,red)[0],x+w/2-100,-110);c.paint();x+=w
    c.new_path();c.arc(0,0,WR-22,math.radians(205),math.radians(248));c.set_source_rgba(1,1,1,.20);c.set_line_width(7);c.stroke();c.restore();c.new_path()
# ── 구슬이 도는 동안 하는 말: 왼쪽 위 빈자리에 작은 쪽지. 음절에 맞춰 글자가 나온다 ──
CAPS=X['caps']
@functools.lru_cache(16)
def note_im(i,m):
    L=CAPS[i];f=fit(max(L,key=hf(40,850).getlength),40,850,222);w=max(f.getlength(q) for q in L)+52;h=48*len(L)+40;x,y=228,604;s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_join(1);tl=[(x+w/2-58,y+h/2-6),(x+w/2+22,y+h/2+44),(x+w/2-20,y+h/2-6)]
    c.new_path();[c.line_to(a+3,b+6) for a,b in tl];c.close_path();c.set_source_rgba(.05,.01,.01,.4);c.fill();paper(c,x,y,w,h,60+i);c.new_path();[c.line_to(*q) for q in tl];c.set_source_rgb(.88,.75,.53);c.fill_preserve();c.set_source_rgb(.24,.12,.07);c.set_line_width(5);c.stroke();c.new_path();c.move_to(tl[0][0]+5,tl[0][1]-3);c.line_to(tl[2][0]-5,tl[2][1]-3);c.set_source_rgb(.88,.75,.53);c.set_line_width(11);c.stroke()
    s.flush();im=Image.frombuffer('RGBA',(W,H),bytes(s.get_data()),'raw','BGRA',0,1).copy();d=ImageDraw.Draw(im);k=m
    if not KOR:n=len(TK[i][2]);all_=sum(map(len,L));k=math.ceil(all_*m/n)
    for j,q in enumerate(L):
        u=''
        if not KOR:u=q[:max(0,k)];k-=len(q);q=''
        for ch in q:
            if '가'<=ch<='힣':
                if k<=0:break
                k-=1
            u+=ch
        d.text((x-w/2+26,y+(j-(len(L)-1)/2)*48),u,font=f,fill=(52,24,16,255),anchor='lm')
    return srf2(im)
def capt(c,t):
    for i,(a,l,Sy) in enumerate(TK):
        if a-.08<t<a+l+.75:
            m=sum(u<=t+.02 for u in Sy);k=K(t,(a-.08,0),(a+.05,1.10),(a+.13,1),(a+l+.55,1),(a+l+.72,0));k=max(.001,k);c.save();c.translate(330,700);c.scale(k,k);c.translate(-330,-700);c.set_source_surface(note_im(i,m)[0],0,0);c.paint();c.restore();c.new_path()
SHOW=319
def surf(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);P=lambda q:(c.set_source_surface(q[0],0,0),c.paint(),c.new_path());col(c,INK);c.paint();t0=t;tz=t+DT<TZ;t=TX+t+DT if tz else t
    if SH<=t<CL0+.45:
        A.S=S;p=pose(t);p['hat']=hatd()(t);p['sway']=6*math.sin(t*4-1.6);p['wings']=[wing3(q,lambda u,q=q:wv(u,q),t) for q in(-1,1)];p['fist']=0;shopscene(c,t,p,lambda:bird(c,p['x'],p['y'],{k:v for k,v in p.items() if k not in('x','y','front','bur')},None,S),lambda:A.lone(c,p))
    elif OP0-.1<t<SH:
        back(c,t);P(mk());A.S=S;p=pose(t);p['hat']=hatd()(t);p['sway']=6*math.sin(t*4-1.6);p['wings']=[wing3(q,lambda u,q=q:wv(u,q),t) for q in(-1,1)];p['fist']=0
        shaded(c,t,lambda:bird(c,p['x'],p['y'],{k:v for k,v in p.items() if k not in('x','y','front','bur')},None,S));c.new_path();F.ball(c,t)
        if t<KO:i=ORD[SHOW+int((math.floor((t-TX)*60+1e-6))/HOLD)] if tz else idx(t);icon(c,CARD[i][2],540,{'sun':1138,'jack':1108}.get(CARD[i][2],1152));P(F.card(i))
        else:
            c.new_path();c.arc(BX,BY,BR-4,0,7);gr=C.RadialGradient(BX,BY,60,BX,BY,BR);gr.add_color_stop_rgba(0,.20,.13,.34,.97);gr.add_color_stop_rgba(1,.10,.06,.19,.93);c.set_source(gr);c.fill();d=t-KO;z=1-.35*math.exp(-d*16)*math.cos(d*26);c.save();c.translate(540,1272);c.scale(z,z);c.translate(-540,-1272);P(bust());c.restore()
        cloth(c,t);candles(c,t);embers(c,t,.55*K(t,(OP0,0),(OP0+.5,1),(WH,1),(WH+.4,0),(SH,0),(SH+.5,1)),22);shaded(c,t,lambda:A.lone(c,p));c.new_path()
        if not tz:capt(c,t);watch(c,t)
    t=t0;c.new_path();drapes(c,t);crawl(c,t);roof(c);P(head())
    s.flush();return s
def raw(t):
    M=WH-.03<t<WH+.62 or OP0-.02<t<OP0+.34 or .96<t+DT<TS or -.27<=t-SH<.42;N_=6 if M else 1;a=np.zeros((H,W,4),np.float32)            # 빠른 순간만 살짝 번지게. 운세 글자는 같은 칸 안에서만 겹친다
    for i in range(N_):
        s=surf(t+(i/N_)/60*.5);b=bytes(s.get_data());del s;a+=np.frombuffer(b,np.uint8).reshape(H,W,4)
    return (a/N_).round().astype(np.uint8)
def pil(t):return Image.fromarray(raw(t)[...,2::-1].copy())
if __name__=='__main__' and sys.argv[1]=='sheet':
    T=[.3,1.5,3.5,4.3,4.53,4.58,4.65,4.8,5.0,5.2,5.27,5.33,5.38,5.43,5.5,5.6,5.8,8,10.72,14.9,15.35,15.6,16.2,16.85];Z=Image.new('RGB',(12*240,2*426))
    for n,t in enumerate(T):Z.paste(pil(t).resize((236,420),Image.LANCZOS),(n%12*240,n//12*426))
    Z.save('dk.png')

def laughs(n):
    """예쁜 마녀의 웃음. 배음을 하나씩 더해 여자 목소리의 입 모양(오→호→하)을 만들고, 숨소리와 긴 울림을 얹는다"""
    from scipy.signal import butter,sosfilt,fftconvolve
    SR=44100;o=np.zeros(n);G=np.random.default_rng(66)
    def mouth(f,F):return sum(g/(1+((f-c)/b)**2) for c,b,g in F)+.012
    OH=((500,95,1.),(930,120,.55),(2850,220,.16),(3900,320,.09));HO=((560,110,1.),(1050,140,.55),(2900,230,.20),(3950,330,.11));HA=((880,140,1.),(1480,170,.62),(2950,240,.26),(4050,340,.14))
    for z,q in enumerate(LAUGH):
        s,m,r_,h,v=q;B=beats(q);top=(690,720,770,800)[z]
        for i,b in enumerate(B):
            last=i==m-1;gap=(B[i+1]-b) if not last else .30/r_;L=gap*(1.02 if i==0 else .92) if not last else .42;u=np.arange(int(L*SR))/SR;x=u/L
            if i==0:f=top*(.60+.36*np.sin(x*np.pi/2)**1.6)
            else:p=top*(1.06-.36*((i-1)/max(1,m-2))**1.15);f=p*(1.035-.075*x) if not last else p*(1.03-.20*x**1.3)
            f=f*(1+.014*np.sin(2*np.pi*5.8*(u+b))*min(1,L/.2))*(1+.004*np.interp(u,np.linspace(0,L,8),G.normal(size=8)));ph=2*np.pi*np.cumsum(f)/SR;bright=(z>=2) or i>m//2;F=OH if i==0 else (HA if bright and z==3 else HO);y=np.zeros(len(u))
            for k in range(1,14):
                fk=k*f
                if fk.min()>8500:break
                y+=np.sin(k*ph+G.uniform(0,.5))*k**-.95*mouth(fk,F)
            at=.07 if i==0 else .022;e=np.minimum(1,u/at)**1.3*np.minimum(1,(L-u)/(.40*L if not last else .75*L))**1.5;ns=G.normal(size=len(u));br=sum(sosfilt(butter(2,[c-w,c+w],'band',fs=SR,output='sos'),ns)*g for c,w,g in((1100,350,.7),(2900,700,.8),(5200,1200,.45)))
            y=y*e+br*(.05*e+(.34*np.exp(-u*34) if i else .05));y/=max(.01,np.abs(y).max());a=int((b+DT)*SR);k=min(len(y),n-a);o[a:a+k]+=y[:k]*v*(.62 if i==0 else (.86+.14*(i==1)-.035*i))*.36
    u=np.arange(int(1.3*SR))/SR;ir=G.normal(size=len(u))*np.exp(-u*4.6)*np.minimum(1,u/.012);ir=sosfilt(butter(2,[350,5200],'band',fs=SR,output='sos'),ir);ir/=np.sqrt((ir**2).sum());w=fftconvolve(o,ir)[:n]
    return o+w*.30
def queen(n):
    """대마왕 여왕의 웃음(만들어 둔 음성)"""
    o=np.zeros(n)
    if LAUGH:
        w=wave.open('lau/queen.wav');x=np.frombuffer(w.readframes(-1),'<i2').reshape(-1,w.getnchannels()).mean(1)/32768;x=x/np.abs(x).max()*.62;a=int((QUEEN+DT)*44100);o[a:a+len(x)]+=x[:n-a]
    return o
def sound(fn='dark.wav'):
    """전부 직접 합성: 낮게 깔리는 울림, 대사창 타닥, 커튼, 천 낚아채기, 구슬 똑딱(막판에 높아짐), 대박 띠링, 꽝"""
    SR=44100;n=int((SEC+DT)*SR);o=np.zeros(n+SR*4);T_=lambda d:np.arange(int(d*SR))/SR;G=np.random.default_rng(9)
    def add(t,x,v):i=max(0,int((t+DT)*SR));o[i:i+len(x)]+=x*v
    def bell(f,d,k):u=T_(d);return (np.sin(2*np.pi*f*u)+.3*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*9))*np.exp(-u*k)*np.minimum(1,u/.003)*np.minimum(1,(d-u)/.02)
    def gong(f,d):u=T_(d);return sum(np.sin(2*np.pi*f*m*u)*np.exp(-u*k)*a for m,k,a in((1,1.3,1),(1.48,1.9,.55),(2.09,2.6,.45),(2.9,3.8,.3),(4.2,6,.18)))*np.minimum(1,u/.006)*np.minimum(1,(d-u)/.05)
    def thud(f,d):u=T_(d);return np.sin(2*np.pi*(f*u-f*1.1*u*u))*np.exp(-u*16)*np.minimum(1,u/.003)
    cl_=lambda d,a,b:(lambda x:V.lp(x,b)-V.lp(x,a))(G.normal(size=int(d*SR)))*np.sin(np.pi*T_(d)/d)**1.5
    u=T_(SEC+DT);dr=sum(np.sin(2*np.pi*f*u+1.3*np.sin(2*np.pi*.11*u+i)) for i,f in enumerate((110,164.8,220,261.6)))*np.minimum(1,u/.4)*(.75+.25*np.sin(2*np.pi*.23*u));sw=np.interp(u-DT,(OP0-.6,OP0,WH,KO-3,KO,KO+.08,SEC-.3,SEC),(0,.8,1,1.25,1.5,.35,.5,.4));add(-DT,dr*sw,.022)
    add(OP0-.05,cl_(.42,250,3400),.75);add(OP0+.30,thud(95,.25),.35);add(OP0+.32,gong(130.8,2.6),.14)
    add(WH-.30,cl_(.24,300,1500),.25);add(WH-.03,cl_(.50,500,5200),1.0);add(WH+.10,gong(196,2.4),.13)
    for i,f in enumerate((440,523.3,659.3,880,1046.5)):add(WH+.10+.05*i,bell(f*2,1.4,4),.05)
    MN=(440,523.3,587.3,659.3,784,880,1046.5,1174.7)
    for i in range(0,NS,2):
        t=WH+i*HOLD/60;f=i/NS;up=2 if f>.8 else 1;q=3.5+3.4*math.sin(tau*f*9);add(t,bell(MN[int(round(q))%8]*2*(1.26 if f>.8 else 1)*(1.19 if f>.93 else 1),.14,32),(.036 if i%4 else .056)*(1+.5*max(0,f-.7)/.3))
    for i in range(14):add(WH+.7+i*1.4,bell((440,349.2,392,329.6,349.2,293.7,329.6)[i%7],1.8,2.6),.055)
    for i,f in enumerate((2093,2637,3136,4186)):add(WH+287*HOLD/60+.045*i,bell(f,1.1,5),.09)
    for i in range(5):add(KO-5+i,thud(74,.22),.42);add(KO-5+i,bell(1480,.10,45),.10);add(KO-4.78+i,thud(66,.18),.24)                # 마지막 5초 심장 소리
    add(KO,thud(70,.40),.60);add(KO,gong(82.4,1.7),.26);add(KO+.02,cl_(.30,300,1800),.35);add(SH-.27,cl_(.28,300,2800),.62);add(SH+.05,cl_(.34,300,3200),.62);[add(SH+.48+.09*i,thud(150+26*i,.10),.30) for i in range(5)];[add(SH+q,bell((523.3,587.3,659.3,784,1046.5)[i]*2,.6,8),.10) for i,q in enumerate(SEL)];[add(SH+2.50+.05*i,bell(f,1.3,4.5),.07) for i,f in enumerate((2093,2637,3136,4186))];add(SH+4.2,bell(2637,.4,9),.07);add(SH+4.28,bell(3520,.9,6),.07);add(CL0,cl_(.34,250,2600),.55);add(CL0+.28,thud(90,.12),.22)
    v=np.zeros(len(o))
    for t,q,k in((.20-DT,'그대, 운명을 보러 왔는가.',dict(rate=1.03,pause=.6)),(2.60-DT,'구슬은 단 이십초.',dict(rate=.95)),(4.30-DT,'처음 멈춘 것이 진짜 운명.',dict(rate=1.0)),(6.36-DT,'멈추지 못하면.',dict(rate=1.12)),(TS+.04-DT,'꽝.',dict(rate=.6)),(OP0+.38,'흠.',dict(rate=.8)),(WH+1.0,'수리수리 뱁뱁뱁',dict(rate=.85)),(WH+7.2,'수리수리 뱁뱁뱁',dict(rate=.9)),(WH+14.6,'수리수리 뱁뱁뱁',dict(rate=1.0)),(KO+.30,'꽝.',dict(rate=.7)),(SH+2.93,'쉿, 그대에게만 파는 것이오.',dict(rate=1.15))):
        x,_=V.line(q,con=.6,base=1000.,**k);i=int((t+DT)*SR);v[i:i+len(x)]+=x
    v+=queen(len(v));q_=np.arange(len(o))/SR-DT;o*=np.interp(q_,(OP0,WH+.3,WH+1.2,KO-5,KO-.1,KO,SEC),(1,1,1.5,1.5,1.2,1,1))
    env=np.convolve(np.abs(v),np.ones(3000)/3000,'same');o=o*(1-.4*np.clip(env/.12,0,1))+v*.55;o=o[:n];o[-int(.06*SR):]*=np.linspace(1,.4,int(.06*SR));o=np.tanh(o/np.abs(o).max()*2.0);o*=.80/np.abs(o).max()
    w=wave.open('bgm/opening.wav');M=np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2)/32768;S2=np.stack([o,o],1);k=min(len(M),n,int(12*SR));g=1-.38*np.clip(env[:k]/.10,0,1);M=M[:k]*g[:,None]*np.interp(np.arange(k)/SR,(0,.02,9.2,11.5),(0,1,1,0))[:,None];S2[:k]+=M/np.abs(M).max()*.30;S2*=.62/np.abs(S2).max()
    with wave.open(fn,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((S2*32767).astype('<i2').tobytes())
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
