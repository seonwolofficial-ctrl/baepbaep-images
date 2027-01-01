"""「붉은 양의 해」 새해 인사 릴스 8판(69 문서). 작은 붉은 양이 한 호흡으로 커져 새해의 해가 된다. python3 hae.py [video|sound|sheet]
같은 폴더: yang.py(5판, 양 얼굴·복주머니), astro_bird.py, astro.py, crack2.py, voice.py, gaegu-latin.ttf. 유료 그림 0장"""
import os,yang as Y,deonjigi as DJ,jumeoni as J
from yang import *
S=.52;HY=1400;PAPER=(255,252,246);INK=(38,30,30);WR=(238,104,90);WD=(198,68,62)
Y.S=S;Y.RED,Y.RDK=WR,WD
# ── 시간표: 한 장면, 한 호흡 ──
B1=((-.35,0),(.55,1),(1.60,1),(2.35,-.04),(2.55,0));TL=2.95;T2=3.45;HP=5.25;LN_=5.55;G0,G1=6.25,10.75;T3=11.05;DIP=12.75;RET=16.55;T4=17.35
BW=20.35;B2=((BW-.3,0),(BW-.1,-.06),(BW+.70,1),(BW+1.95,1),(BW+2.85,-.04),(BW+3.05,0));DN=23.60;TH,HT=DJ.TR,DJ.THIT;SS=HT+.86;CK=HT+1.62;CE=CK+1.6;LO=CE+.45;LE=LO+1.5;SK0=LO+.75;T5=LO+2.75;T6=T5+1.55;T7=T6+1.25;CT_=[T7+.34+.90*i for i in range(4)];X2=CT_[3]+1.15;BYE=X2+1.25;SEC=BYE+2.1;FOL='구독' if os.environ.get('YT') else '팔로우'
HK=7.30;PE,QE,LE2=-HK+3.25,-HK+4.35,-HK+5.20                                    # 훅: 이야기 앞의 음수 시간. 눈 감고 인사 → 한쪽 눈 힐끔 → 어? → 보여요?
hk=lambda t:K(t,(-1.10,1),(-.68,0))
qn=lambda x:(lambda u:u*u*u*(u*(6*u-15)+10))(cl(x))
E_=lambda t:qn((t-G0)/(G1-G0))
def near(t):return K(t,(DIP,0),(DIP+.95,1.015),(DIP+1.2,1),(RET,1),(RET+.95,0))
def stroke(t):d=t-DIP;return K(d,(1.15,0),(1.95,1),(2.05,.98),(2.85,-.8),(2.95,-.78),(3.55,0))
def press(t):
    d=t-DIP;return K(d,(.86,0),(1.06,1.15),(1.28,.85),(1.6,1.05),(2.0,.85),(2.45,1.05),(2.9,.85),(3.4,1.15),(RET-DIP,1.0),(RET-DIP+.25,0))+K(t,(LN_-.02,0),(LN_+.22,1),(G0+1.1,1),(G0+1.9,0))*.8
def bow(t):return K(t,(BYE+.1,0),(BYE+.65,1),(BYE+1.32,1),(BYE+1.9,0)) if t>BYE else K(t,*[(a+.07,v) for a,v in B1]) if t<4 else K(t,*[(a+.10,v) for a,v in B2])
def hook(t):
    """훅에서 고개 숙인 정도. 숨 쉬듯 조금씩 깊어졌다가 들키면 번쩍 든다"""
    return K(t,(-HK-.1,.62),(-HK+1.45,.92),(-HK+2.85,.68),(PE,.66),(PE+.40,.50),(QE-.08,.54),(QE+.18,-.10),(QE+.42,0)) if t<0 else 0
def sur(t):return K(t,(DJ.STEP[2],0),(DJ.STEP[2]+.25,1),(CE+.1,1),(CE+.2,0))
def size(t):
    e=E_(t);return .70*(2.90/.70)**e*(1+.006*math.sin(t*2.2)*(1+e)),690-150*e**2.6
def cen(t):
    G,cx=size(t);e=E_(t);return G,cx,HY-205*G+255*e**1.35
def head(t):
    G,cx,cy=cen(t);e=E_(t);n=near(t);w=stroke(t-.11);p=press(t-.06);return G*(1-.24*e)*(1+.0*n),cx+10*(1-e)*(-p)+12*w*e,cy-(24+22*e)*G+(34*n+5*p)*e-30*sur(t)
def shead(t):
    g=lambda a,z,d=.35:K(t,(a,0),(a+d,1),(z,1),(z+d,0));x=y=0
    x-=8*g(TL+.5,T2+1.3);x-=7*g(LN_,G0+.5);q=g(G0+1.5,DIP-.35,.9);x-=9*q;y+=12*q;q=g(DIP+.1,RET+.2,.6);y+=11*q;q=g(DJ.HP,DJ.STEP[1],.3);x+=8*q;y+=13*q;q=g(LO+.3,LE,.35);y+=15*q
    r=-2*press(t-.05)*(1-E_(t))+3.4*stroke(t-.11)
    lid=blink(t,2.75,4.4,7.9,11.5,12.5,18.6,23.4,LE+.15,T5+.94)
    if .55<t<1.75 or LN_+.15<t<G0+1.15 or DIP+1.0<t<RET+.15 or BW+.62<t<BW+2.2 or t>T5+1.0:lid=0
    if t<0:
        lid=0 if t<QE+.05 else 1;q=K(t,(QE+.05,0),(QE+.3,1))*hk(t);y-=6*q;r+=5*q;x-=5*K(t,(LE2,0),(LE2+.25,1))*hk(t)
    return x,y,r,lid,bow(t)*(.7 if t>4 else 1)+hook(t)*.55
Y.head,Y.shead,Y.press,Y.sur,Y.rubx=head,shead,press,sur,lambda t:0
# ── 결: 종이와 스프레이 알갱이. 인쇄물처럼 가만히 있다 ──
_g=np.random.default_rng(2);from scipy.ndimage import gaussian_filter as GF
PAP=(1-.020*np.clip(GF(_g.normal(size=(H,W)),.7)*1.9,-1,1));PAP=(PAP/PAP.max()*256).astype(np.uint16)[...,None]
def _argb(rgb,a):
    h,w=a.shape;b=np.zeros((h,w,4),np.uint8);[b.__setitem__((...,i),(a*rgb[2-i]).astype(np.uint8)) for i in range(3)];b[...,3]=(a*255).astype(np.uint8);d=bytearray(b.tobytes());return C.ImageSurface(C.FORMAT_ARGB32,w,h,data=d,stride=w*4),d
yy,xx=np.mgrid[-700:700,-700:700]/700.;_n=_g.random((1400,1400))
_d=np.clip(((xx*.35+yy*.85)+.25)*.75,0,1)*np.clip(np.hypot(xx,yy),0,1)**.8;SHD=_argb((196,58,62),((_n<_d*.62)*.55))                       # 아래로 갈수록 짙어지는 알갱이
_l=np.clip((-(xx*.5+yy*.8)-.28)*1.1,0,1);LIT=_argb((255,176,140),((_g.random((1400,1400))<_l*.50)*.55))
yy,xx=np.mgrid[:H,:W].astype(float);_r=np.hypot(xx-540,(yy-1090));_p=np.clip(1-(_r-380)/620,0,1)**1.7;GLW=_argb((255,196,150),((_g.random((H,W))<_p*.46)*.62))
NL=19;_q=[2*math.pi*(i+.5)/NL+_g.uniform(-.03,.03) for i in range(NL)];LOB=[(132*math.cos(a),125*math.sin(a),39*_g.uniform(.94,1.07),a) for a in _q]
def wool(c,t):
    G,cx,cy=cen(t);b=bow(t);w=7.2*(1+.10*(G-.7));br=1+.006*math.sin(t*2.2+1);P=[(cx+x*G/br+(4*b)*G*.02,cy+y*G*br+3*b*G,r*G,a) for x,y,r,a in LOB]
    c.set_source_rgb(*[v/255 for v in INK])
    for x,y,r,_ in P:c.arc(x,y,r+w*.5,0,7);c.fill()
    def shape():
        for x,y,r,_ in P:c.new_sub_path();c.arc(x,y,r-w*.5,0,7)
        c.new_sub_path();c.save();c.translate(cx,cy);c.scale(134*G,127*G);c.arc(0,0,1,0,7);c.restore()
    shape();c.set_fill_rule(C.FILL_RULE_WINDING);col(c,WR);c.fill()
    c.save();shape();c.clip();z=178*G/700;c.translate(cx,cy);c.scale(z,z)
    for im in(SHD,LIT):c.set_source_surface(im[0],-700,-700);c.get_source().set_filter(C.FILTER_BILINEAR);c.paint()
    c.restore()
    for i,(x,y,r,a) in enumerate(P):                                            # 곱슬 선은 송이마다 하나
        c.new_path();c.arc(x,y,r*.50,a-.95,a+.70);col(c,WD);c.set_line_width(max(2.6,w*.62));c.stroke()
def leg(c,t):
    G,cx,cy=cen(t);z=3.6*(1+.1*(G-.7));m=22*G;f=cy+205*G
    for s in(-1,1):
        x=cx+s*48*G
        for lw,k,a,b in((m+2*z,INK,-90*G,-m/2-z),(m,FACE,-90*G,-m/2-z-8*G),(m,BEAKC,-m/2-z-2*G,-m/2-z)):c.move_to(x,f+a);c.line_to(x,f+b);col(c,k);c.set_line_width(lw);c.stroke()
# ── 뱁뱁이 ──
BX0=448
def pose(t):
    p=dict(x=BX0,y=HY,yaw=0,look=0,pitch=0,rot=0,sq=1+.010*math.sin(t*3.0),up=0,zoom=1,lid=1,eyes=None,cheek=0,sym=0,opA=0,opB=0,degA=-10,degB=-10,pray=0,shine=0,notail=0);A=lambda k,v:p.__setitem__(k,p[k]+v)
    for B,a in((B1,1),(B2,1)):
        if (B is B1)==(t<4):b=K(t,*B);A('pitch',62*b);A('sq',-.085*b)
    if t<0:
        b=hook(t);A('pitch',58*b);A('sq',-.08*b);A('rot',1.6*math.sin((t+HK)*1.7)*K(t,(PE-.5,1),(PE,0))+K(t,(PE,0),(PE+.42,7),(QE-.05,7),(QE+.2,0)));p['eyes']='shut' if t<PE else 'peek' if t<QE else None
        u=cl((t-QE)/.24);A('up',26*4*u*(1-u));A('sq',K(t,(QE-.05,0),(QE,-.07),(QE+.08,.07),(QE+.24,0))-jel(t-QE-.24,.06,22,9))
        k=K(t,(LE2-.16,0),(LE2,-.05),(LE2+.34,1.05),(LE2+.52,1))*hk(t);p['zoom']=1+.42*k;A('y',62*k);A('x',-18*k);A('rot',-9*k+1.5*k*math.sin(t*5));A('pitch',-6*k)
    if .46<t<1.72 or BW+.55<t<BW+2.10:p['eyes']='shut'
    p['pray']=K(t,(2.40,1),(2.85,0)) if t<4 else K(t,(T4-.25,0),(T4+.20,1),(DN-.45,1),(DN-.10,0))
    # 옆을 봄
    k=K(t,(TL,0),(TL+.42,1.03),(TL+.55,1),(DIP-.5,1),(DIP+.0,0));A('yaw',42*k);A('look',14*K(t,(TL-.06,0),(TL+.25,1),(HP,1),(HP+.2,0)))
    A('pitch',K(t,(TL+.55,0),(TL+.85,-9),(TL+1.15,-9),(TL+1.55,13),(TL+1.95,13),(HP-.1,0)));A('rot',K(t,(T2+.55,0),(T2+.85,-7),(HP-.35,-7),(HP-.1,0)))
    def hop(a,b,dx,dy,h,q=.07):
        u=cl((t-a)/(b-a));A('x',dx*sm(u));A('y',dy*sm(u));A('up',4*h*u*(1-u));A('sq',K(t,(a-.14,0),(a-.03,-q),(a+.05,.04),(b,0))-jel(t-b,q,22,9))
    hop(HP,HP+.24,16,0,20)
    # 살며시 기댐 → 자라는 양을 올려다봄
    q=K(t,(LN_-.05,0),(LN_+.30,1),(G0+1.1,1),(G0+1.9,0));A('rot',8*q);A('x',7*q);A('look',-10*q);A('sq',.03*q)
    if LN_+.12<t<G0+1.25:p['eyes']='smile'
    q=K(t,(G0+1.2,0),(G1-.6,1),(DIP+.35,1),(DIP+.95,0));A('pitch',-34*q);A('rot',-8*q);A('sq',.03*q);p['shine']=K(t,(G0+1.6,0),(G0+2.1,1),(DN-.3,1),(DN,0))
    # 볼을 맞댐
    w=stroke(t);q=press(t) if t>DIP else 0;A('x',11*w);A('rot',4.6*w);A('sq',-.040*q+.012*abs(w));A('look',7*w);A('pitch',-5*min(1,q))
    if DIP+.98<t<RET+.05:p['eyes']='smile'
    p['cheek']=K(t,(DIP+.9,0),(DIP+1.5,1))
    A('x',-96*K(t,(G0+1.3,0),(G1-.9,1)));hop(DIP-.66,DIP-.38,92,13,30);hop(DIP-.26,DIP+.02,80,13,26)
    if t>23.3:                                                                 # 자리를 비켜 섬 → (DJ: 기 모아 던지기) → 오른쪽으로 비켜서서 바라봄
        p['cheek']*=.55*K(t,(23.4,1),(23.8,0),(SS,0),(SS+.5,1))
        if t<DJ.A1:
            hop(23.46,23.70,-100,0,16);A('yaw',8*K(t,(23.46,0),(23.70,1)));k=K(t,(23.70,0),(DJ.A0-.01,1))
            if k>0:
                q,sp,_=DJ.CT.pose(t-DJ.OF);p['mixsway']=(k,sp['sway'],sp['hair'])
                for n,v in(('sq',sp.get('sq',q.get('sq',1))),('rot',q.get('rot',0)),('pitch',q.get('pitch',0)),('x',q['x']),('yaw',q['yaw'])):p[n]=p[n]*(1-k)+v*k
        elif t<(CE+LO)/2:A('yaw',3*K(t,(DJ.A1,1),(SS-.02,0)));hop(SS,SS+.26,199,0,34);hop(SS+.38,SS+.64,199,0,30);q=K(t,(SS,0),(SS+.3,1));A('look',-16*q);A('pitch',-9*K(t,(SS+.68,0),(SS+.95,1)))
        q=K(t,(T5-.02,0),(T5+.25,1.05),(T5+.4,1));A('rot',-5*q*(1-K(t,(T7,0),(T7+.3,1))))
        if t>T6-.1:                                                            # 더 받으려면: 한 날개를 내밂 → 보석을 하나씩 가리키며 폴짝 → 둘이 꾸벅
            k=K(t,(T6,0),(T6+.18,1.1),(T6+.3,1),(T7-.02,1),(T7+.12,.0));p['opB']=max(k,K(t,(T7+.15,0),(T7+.3,1),(BYE-.2,1),(BYE,0)));p['opA']=K(t,(T7+.15,0),(T7+.3,1),(BYE-.2,1),(BYE,0));p['degB']=-4+5*math.sin((t-T6)*8)*k;p['degA']=-8
            A('look',K(t,(T7+.1,0),(CT_[0],-17),(CT_[1]-.14,-17),(CT_[1],-6),(CT_[2]-.14,-6),(CT_[2],6),(CT_[3]-.14,6),(CT_[3],17),(X2-.12,17),(X2+.02,0)));A('pitch',-20*K(t,(T7+.1,0),(CT_[0],1),(BYE-.25,1),(BYE,0)))
            for i,q in enumerate(CT_):
                hop(q-.06,q+.16,0,0,30,.06);w_=-30*K(t,(q-.10,0),(q+.04,1.1),(q+.14,1),(q+.40,0))
                p['degA' if i<2 else 'degB']+=w_
            hop(X2-.06,X2+.24,0,0,62,.09);w_=-26*K(t,(X2-.10,0),(X2+.06,1.2),(X2+.2,1),(BYE-.3,1),(BYE-.1,0));p['degA']+=w_;p['degB']+=w_            # 다 누르면 ×2: 두 날개 번쩍
            b=K(t,(BYE,0),(BYE+.55,1),(BYE+1.25,1),(BYE+1.8,0));A('pitch',60*b);A('sq',-.08*b);p['pray']=K(t,(BYE-.05,0),(BYE+.25,1));p['eyes']='shut' if BYE+.35<t<BYE+1.45 else p['eyes']
    p['lid']=blink(t,QE+.50,LE2+.95,-.62,2.78,4.55,11.2,RET+.5,18.4,19.6,DJ.A1+.03,LE,T5+1.3)
    for (o,Sy),a in zip(VO_,VT_):
        if a-.05<t<a+len(o)/V.SR+.1:A('sq',-.011*sum(math.exp(-((t-a-u-.03)/.04)**2) for u,_ in Sy))
    q=p['yaw']+p['look'];p['sym']=sm(cl(1-abs(q)/10));return p
VO_=[V.line(a,**k) for a,k in (('어?',dict(rate=.9)),('보여요?',dict(rate=.9)),('새해 복, 많이 받으세요.',dict(rate=.97,pause=.18)),('양이 좀 적은데.',dict(rate=.95,con=1.)),('새해 복, 원하는 만큼, 양껏 받으세요.',dict(rate=.92,con=1.05,pause=.6)),('받았죠?',dict(rate=.95)),('더 받으려면요?',dict(rate=.95)),('사랑 두 배!',dict(rate=1.25)),('소원 세 배!',dict(rate=1.25)),('행운 칠십칠 배!',dict(rate=1.35)),('재물 백 배!!',dict(rate=1.05)),('다 누르면, 두 배!!',dict(rate=1.15,pause=.05)))];VT_=[QE+.05,LE2+.06,.35,T2,T4+.15,T5,T6+.08,*[q+.02 for q in CT_],X2+.02]
@functools.lru_cache(None)
def tail_():
    o=[];a=v=0;pv=None
    for i in range(int((SEC+HK)*240)+8):
        p=pose(i/240-HK);q=(p['x']+p['look']*4+p['rot']*5,-p['up']*(not p.get('clip'))+(1-p['sq'])*240);pv=pv or q;vx,vy=[cl((m-n)*240,-900,900) for m,n in zip(q,pv)];pv=q;g=cl(vy*.020-vx*.02,-16,16);v+=(300*(g-a)-2*.36*17.3*v)/240;a+=v/240;o.append(a)
    return o
def brd(c,t,p):
    p=dict(p);p['sway']=tail_()[max(0,round((t+HK)*240))];p['hair']=p['sway'];m=p.pop('mixsway',None)
    if m:p['sway']=p['sway']*(1-m[0])+m[1]*m[0];p['hair']=p['hair']*(1-m[0])+m[2]*m[0]
    x,y=p.pop('x'),p.pop('y');k=p.pop('clip',0);c.save()
    if k:c.rectangle(0,0,W,HY+3);c.clip()
    bird(c,x,y,p,None,S);c.restore()
# ── 글: 작고 조용하게, 명조 ──
FS_=lambda z,b='SemiBold':ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSerifCJK-{b}.ttc',z,index=1)
TX_=[(-99,PE+.62,('2027년','*福* 터질 사람에게만','보이는 인사입니다'),98,330),(QE+.0,LE2+.06,('어?',),104,470),(LE2+.02,-.62,('보여요?',),104,470),(-.30,TL+.0,('새해 복 많이 받으세요',),70,500),(T2,HP+.05,('*양*이 좀 적은데',),70,500),(T3,DIP+.9,('붉은 *양*의 해',),84,350),(T4,DN-.15,('새해 복, 원하는 만큼','*양*껏 받으세요'),74,290),(DJ.TU+.05,DJ.TW+.05,('*福* 모으는 중',),74,330),(T5,T6+.05,('받았죠?',),92,318),(T6+.05,T7+.05,('더 받으려면',),92,318)]
@functools.lru_cache(None)
def tx(i):
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);_,_,L,z,y=TX_[i];f=FS_(z);sp=z*.05
    for s in L:
        w=sum(d.textlength(q,font=f)+sp for q in s if q!='*')-sp;x=540-w/2;r=0
        for q in s:
            if q=='*':r^=1;continue
            d.text((x,y),q,font=f,fill=(WR if r else INK)+(255,),anchor='lm');x+=d.textlength(q,font=f)+sp
        y+=z*1.62
    a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return C.ImageSurface(C.FORMAT_ARGB32,W,H,data=a,stride=W*4),a
def words(c,t):
    for i,(a,b,*_) in enumerate(TX_):
        f=.14 if a in(QE,LE2+.02) else .45;k=min(1 if a<-90 else sm(cl((t-a)/f)),1-sm(cl((t-b+min(.30,f))/min(.30,f))))
        if k>0:c.save();c.translate(0,10*(1-k) if t<b-.4 else 0);c.set_source_surface(tx(i)[0],0,0);c.paint_with_alpha(k);c.restore()
# ── 복주머니와 금 한 줄 ──
PR_=340;PX,PY_=540,960+round(.17*340)
def pch(c,t):
    if t<TH:return
    x0,y0,r0,d0=DJ.held(DJ.CT.TR)[:4];lw0=min(9,3.2+r0*.03)
    if t<HT:u=cl((t-TH)/(HT-TH));r=r0/(1-(1-r0/515)*u);J.pouch(c,x0+(PX-x0)*u,y0+(PY_-y0)*u,r,d0+(7-d0)*u,1,1+.06*u,lw0+6*u,-.55*u)      # 원본과 같은 원근(가까울수록 빨리 커진다)
    else:                                                                       # 유리에 납작하게 착
        e=t-HT;j=math.exp(-e*10)*math.cos(e*30);p=.018*math.sin((t-CK)*9)*cl((t-CK)/.5)
        c.push_group();J.pouch(c,PX,PY_,PR_,7,1+.24*j+p,1-.18*j+p,12.3,1.3*math.exp(-e*3.2)*math.cos(e*11+2.2));g=c.pop_group();c.save();c.translate(26,34);c.set_source_rgba(.25,.10,.08,.20*cl(e/.08));c.mask(g);c.restore();c.set_source(g);c.paint()
def light(c,t):
    """복 → 빛. 가운데 글자부터 환해져 화면을 채우고 천천히 걷힌다"""
    if t<CK or t>LE:return
    a=math.radians(7);x,y_=PX-math.sin(a)*.16*PR_,PY_+math.cos(a)*.16*PR_;u=cl((t-CK)/(CE-CK))
    if t<CE:
        g=sm(cl(u/.22));b=sm(cl((u-.16)/.40));R_=90+300*u+2300*u**3.2
        c.arc(x,y_,.455*PR_,0,7);c.set_source_rgba(.98,.66,.25,g*.95);c.fill()                                                       # 동그라미가 달아오르고
        c.save();c.translate(x,y_);c.rotate(-.10+.16*(t-CK))                                                                          # 부드러운 햇살
        for i in range(14):
            L=R_*(2.5 if i%2 else 1.9);w=.085 if i%2 else .06;a0=2*math.pi*i/14;G=C.RadialGradient(0,0,0,0,0,L);[G.add_color_stop_rgba(s,1,.95,.72,v*b) for s,v in((0,.75),(.45,.42),(1,0))]
            c.move_to(0,0);c.line_to(L*math.cos(a0-w),L*math.sin(a0-w));c.line_to(L*math.cos(a0+w),L*math.sin(a0+w));c.close_path();c.set_source(G);c.fill()
        c.restore();G=C.RadialGradient(x,y_,0,x,y_,R_*1.7)
        for s,v,w in((0,1,.96),(.34,.97,.93),(.56,.66,.80),(.80,.20,.66),(1,0,.58)):G.add_color_stop_rgba(s,1,.995 if s<.5 else .92,w,v*b)
        c.set_source(G);c.paint()
        h=1-sm(cl((u-.60)/.25));z0=.66*PR_*(1+.5*u*u)
        for k,al,cc in((1.10,.30,(1,.90,.55)),(1.05,.45,(1,.93,.62)),(1,1,(1,1,.95))):c.save();c.translate(x,y_);c.rotate(a);J.fu(c,0,0,z0*k,[v*255 for v in cc],g*al*h);c.restore()
        v=sm(cl((u-.74)/.26))
    else:v=1-qn((t-LO)/(LE-LO))
    c.set_source_rgba(1,.996,.968,v);c.paint()
def draw(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);col(c,PAPER);c.paint();e=E_(t);d=t-HT
    if e>.02:c.set_source_surface(GLW[0],0,0);c.paint_with_alpha(sm(cl((e-.25)/.75)))
    if 0<=d<.5:q=48*math.exp(-d*8);c.translate(q*math.sin(d*88),q*math.cos(d*71))
    words(c,t);p=pose(t);hd=False
    if t<2.5:z=K(t,(-.75,1.52),(2.45,1.));c.translate(545,HY+20);c.scale(z,z);c.translate(-545,-HY-20)      # 훅은 가까이, 이야기가 시작되면 천천히 물러난다
    c.save()
    if e>0:c.rectangle(-60,-60,W+120,HY+62);c.clip()
    c.save()
    if e>0:c.rectangle(-60,-60,W+120,HY+62);c.clip()
    leg(c,t);wool(c,t)
    if not hd:AB.LW=1;sheep_front(c,t)
    c.restore();c.restore()
    k=qn((t-G0+.9)/3.6)
    if k>0:L=560*k;col(c,INK);c.set_line_width(6.5);c.move_to(590-L*1.1,HY+3);c.line_to(590+L*1.1,HY+3);c.stroke()                          # 수평선
    if hd:sheep_front(c,t)
    if DJ.A0<=t<DJ.A1:DJ.draw(c,t)
    else:brd(c,t,p)
    if t>=TH:pch(c,t)
    c.identity_matrix();mark(c,t);light(c,t);return s
def mark(c,t):
    c.set_source_surface(mk(t>=(CE+LO)/2)[0],0,0);c.paint()
@functools.lru_cache(None)
def mk(k=False):
    im=Image.new('RGBA',(W,H));ImageDraw.Draw(im).text((40,1640),'@baepbaep_official',font=ImageFont.truetype('gaegu-latin.ttf',32),fill=(70,50,44,255) if k else (150,140,134,255),stroke_width=7 if k else 0,stroke_fill=(255,250,240,255));a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return C.ImageSurface(C.FORMAT_ARGB32,W,H,data=a,stride=W*4),a
def raw(t):
    if t>=(CE+LO)/2:import hwangeum as HG;return HG.frame(t)
    n=20 if TH-.02<t<HT else 1;a=np.zeros((H,W,4),np.float32)
    for i in range(n):s=draw(t+(i-(n-1)/2)/n/60*.55);s.flush();a+=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)
    return ((a/n).round().astype(np.uint16)*PAP>>8).astype(np.uint8)
def sheet(T,fn,n=6,w=300):
    h=w*16//9;Z=Image.new('RGB',(n*(w+6),-(-len(T)//n)*(h+6)),'gray')
    for j,t in enumerate(T):im=Image.fromarray(raw(t)[...,2::-1]).resize((w,h),Image.LANCZOS);ImageDraw.Draw(im).text((4,3),f'{t:.2f}',font=F_(13,'Medium'),fill=(20,60,200));Z.paste(im,(j%n*(w+6),j//n*(h+6)))
    Z.save(fn)
def sound(fn='hae.wav'):
    SR=44100;n=int((SEC+HK)*SR);o=np.zeros(n+SR*6);g=np.random.default_rng(3);T_=lambda d:np.arange(int(d*SR))/SR
    def add(t,x,v):i=int((t+HK)*SR);o[i:i+len(x)]+=x*v
    band=lambda x,a,b:V.lp(x,b)-V.lp(x,a);ns=lambda d:g.normal(size=int(d*SR))
    def bell(f,d=2.6,k=1.9):u=T_(d);return (np.sin(2*np.pi*f*u)+.18*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*6))*np.exp(-u*k)*np.minimum(1,u/.006)
    def pad(f,d,a,r):u=T_(d);e=np.minimum(1,u/a)**1.6*np.minimum(1,(d-u)/r)**1.3;return sum(np.sin(2*np.pi*f*q*u+p)/(i+1)**1.5 for i,(q,p) in enumerate(((1,0),(1.003,1),(2,.5),(3,2))))*e
    def thud(f=120,d=.16,k=26):u=T_(d);return np.sin(2*np.pi*(f*u-f*1.4*u*u))*np.exp(-u*k)*np.minimum(1,u/.003)
    for i,f in enumerate((392,523.3,784)):add(-HK+.02+.25*i,pad(f,4.5-.25*i,.9,1.8),.045)
    for b,f in((.15,1046.5),(1.35,784),(2.55,880)):add(-HK+b,bell(f,2.8,1.7),.032)
    add(QE,np.sin(2*np.pi*(420*T_(.14)+1900*T_(.14)**2))*np.sin(np.pi*T_(.14)/.14)**.7,.30);add(QE+.24,thud(180,.08),.14);add(LE2-.05,np.sin(2*np.pi*(260*T_(.2)+900*T_(.2)**2))*np.exp(-T_(.2)*13)*np.minimum(1,T_(.2)/.004),.26)
    # 커지는 동안: 낮은 음에서 하나씩 쌓이는 화음
    for i,f in enumerate((130.8,196,261.6,329.6,392,523.3)):add(G0+.25+.62*i,pad(f,DIP+.6-G0-.25-.62*i,2.2,2.4),.060/(1+.14*i))
    add(T3,bell(1046.5),.060);add(T3+.03,bell(784),.045)
    for b,f in((0,523.3),(.75,784),(1.5,659.3),(2.25,1046.5),(3.0,880),(3.75,784)):add(DIP+.95+b,bell(f,2.2,2.0),.060)
    for b,f in((0,392),(.8,523.3),(1.6,659.3),(2.4,784),(3.3,698.5),(4.2,659.3),(5.0,523.3)):add(T4+b,bell(f,2.6,2.),.030)
    add(HP+.24,thud(190,.08),.12)
    for a in(DIP-.38,DIP+.02,23.70,SS+.26,SS+.64):add(a,thud(180,.08),.12)
    for a,d in((1.15,.7),(2.05,.7)):add(DIP+a,band(ns(d),300,1500)*np.sin(np.pi*T_(d)/d)**2,.16)
    tone_=lambda d,f0,f1,v=1,q=1.:np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*(T_(d)/d)**q)/SR)*v               # 기 모으는 소리: 하트 던지기와 같은 식
    u=T_(.12);add(DJ.TU+.05,np.sin(2*np.pi*(520*u+1500*u*u))*np.sin(np.pi*u/.12)**.7,.16)
    for j,s in enumerate(DJ.STEP):
        d=.34;u=T_(d);add(s-d,V.lp(ns(d),900+350*j)*(u/d)**2.2,.30);f=300*2**(j*3/12);d=.26;u=T_(d);x=tone_(d,f,f*1.7,1,.6);add(s,(x+.3*np.sin(2*np.pi*2*f*u))*np.exp(-u*9)*np.minimum(1,u/.03),.16)
        for h in range(3):u=T_(.3);add(s+.05+.05*h,np.sin(2*np.pi*f*4*2**(h*4/12)*u)*np.exp(-u*16)*np.minimum(1,u/.003),.07)
    d=DJ.TW-DJ.STEP[0];u=T_(d);add(DJ.STEP[0],np.sin(2*np.pi*np.cumsum(95+85*u/d)/SR)*(.6+.4*np.sin(2*np.pi*(7+5*u/d)*u))*(u/d)**.8*np.minimum(1,(d-u)/.08),.16)
    u=T_(.12);add(DJ.TW,tone_(.12,420,700)*np.sin(np.pi*u/.12)**.7,.16);u=T_(.16);add(DJ.TC,np.sin(2*np.pi*(180*u-300*u*u))*np.exp(-u*22),.2)
    d=TH-.1-DJ.TB;u=T_(d);add(DJ.TB,tone_(d,140,330,1,2.)*(u/d)**1.2*(.6+.4*np.sin(2*np.pi*22*u)),.18)
    d=HT-TH+.1;u=T_(d);add(TH-.1,V.lp(ns(d),3200)*np.sin(np.pi*u/d)**.9*(.4+u/d),.75);add(HT,thud(92,.45,10),.80);add(HT,V.lp(ns(.12),2600)*np.exp(-T_(.12)*34),.45)
    d=CE-CK+.5;u=T_(d);e=(u/d)**2.2*np.minimum(1,(d-u)/.45)                       # 빛이 차오름
    for f,v in((261.6,.10),(392,.09),(523.3,.08),(659.3,.06),(1046.5,.035),(1568,.02)):add(CK,np.sin(2*np.pi*f*u+.6*np.sin(2*np.pi*5*u))*e,v)
    add(CK,band(ns(d),2500,7000)*e,.10)
    for i,f in enumerate((130.8,196,261.6,329.6,392,523.3,659.3)):add(LO-.15+.05*i,pad(f,6.2,.5,4.2),.075/(1+.1*i))
    for i in range(70):add(LO+.45+2.6*(i/70)**1.1+g.uniform(0,.03),bell(float(g.choice((2093,2637,3136,3520,4186))),.5,9),.034*(1-i/95))    # 금은보화 짤랑
    for b,f in((0,784),(.22,1046.5),(.44,1318.5),(.78,1568),(1.02,2093)):add(SK0+b,bell(f,2.6,1.9),.060)
    for i,f in enumerate((174.6,220,261.6,349.2,440)):add(T6-.2+.05*i,pad(f,3.1,.5,1.6),.06/(1+.1*i))
    for i,f in enumerate((130.8,196,261.6,329.6,392,523.3)):add(T7+2.1+.05*i,pad(f,SEC-T7-2.0,.5,1.4),.065/(1+.1*i))
    for q,f in zip(CT_,(1046.5,1174.7,1318.5,1568)):add(q,bell(f,1.8,2.6),.075);add(q+.05,bell(f*2,1.2,4),.035)
    for i in range(80):add(CT_[3]+.10+2.2*(i/80)**1.1+g.uniform(0,.03),bell(float(g.choice((2093,2637,3136,3520,4186))),.5,9),.040*(1-i/100))      # 재물 10배: 한 번 더 쏟아진다
    for i,f in enumerate((523.3,659.3,784,1046.5,1318.5)):add(CT_[3]+.03*i,bell(f,2.4,2.),.050)
    add(X2,thud(100,.4,11),.55);add(X2,V.lp(ns(.1),2600)*np.exp(-T_(.1)*36),.28)
    for i,f in enumerate((1046.5,1318.5,1568,2093,2637)):add(X2+.05+.05*i,bell(f,2.2,2.2),.055)
    add(T7,V.lp(ns(.5),3000)*np.sin(np.pi*T_(.5)/.5)**2,.16)
    a=np.zeros(len(o))
    for (x,_),t in zip(VO_,VT_):i=int((t+HK)*SR);a[i:i+len(x)]+=x
    env=np.convolve(np.abs(a),np.ones(4000)/4000,'same');o=o*(1-.35*np.clip(env/.12,0,1))+a*.50
    o=o[:n]+V.lp(g.normal(size=n),420)*.006;o[-int(.5*SR):]*=np.linspace(1,0.02,int(.5*SR));o/=np.abs(o[:int((TH-.1+HK)*SR)]).max();o=np.tanh(o*1.7);o*=.50/np.abs(o).max()
    with wave.open(fn,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
def part(a,b,fn):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-threads','1','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(raw(i/60-HK).tobytes())
    p.stdin.close();assert p.wait()==0
if __name__=='__main__':
    m=sys.argv[1] if len(sys.argv)>1 else ''
    if m=='sound':sound()
    if m=='part':part(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    if m=='video':
        sound();N=round((SEC+HK)*60);q=[0,round(N*.60),N];[x.wait() for x in[subprocess.Popen([sys.executable,'hae.py','part',str(q[k]),str(q[k+1]),f'h{k}.mp4']) for k in(0,1)]]
        open('h.txt','w').write("file 'h0.mp4'\nfile 'h1.mp4'\n");subprocess.run('ffmpeg -y -loglevel error -f concat -i h.txt -i hae.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart hae.mp4'.split(),check=True)
