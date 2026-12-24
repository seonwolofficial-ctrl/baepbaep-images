"""뱁뱁이 하트 융단폭격. python3 clean_carpet.py [video] → carpet.mp4. 같은 폴더에 clean_heart, clean_fly, clean_moves, clean_turn, clean_motion, clean_kit 필요
위에서 본 편대 → 옆모습 한 마리 크게 + 뒤로 끝없는 줄 → 하트 망원경에 안 웃는 새 → 배 밑에서 하트 우수수 → 떨어지는 하트 하나 → 마을에 멀리서부터 차례로 펑펑 → 하트 더미에서 쏙
원근은 전부 카메라 계산(cam)으로 낸다. 세계 좌표: X 오른쪽, Y 위, Z 앞(깊이). 새 몸 폭이 약 1"""
import sys
_a=sys.argv;sys.argv=['x']
from clean_fly import *
from clean_fly import _sf
from clean_heart import _H,HS
sys.argv=_a
import wave
from scipy.signal import lfilter
UH=_H/(HS*16);RED=(241,96,106);DEEP=(236,66,82);PK=(255,176,190);SB=.002
TB,TV,TC,TD,TE,TF,SEC=2.1,4.4,5.8,8.7,10.1,13.25,16.0                       # 장면이 바뀌는 때
REL=TC+.55                                                                  # 투하
G=lambda s:np.random.default_rng(s)
# ── 부품 ─────────────────────────────
def heart(c,x,y,r,deg=0,fill=RED,lw=None,fin=False,sx=1.,sy=1.):
    """하트 폭탄. fin=꽁무니 날개(움푹한 곳에 꽂힌 작은 깃)"""
    c.save();c.translate(x,y);c.rotate(math.radians(deg));c.scale(r*sx,r*sy);l=(lw or min(9,1.6+r*.055))/r
    if fin and r>9:
        for q in((-.30,-1.22),(-.30,-.98),(0,-.72),(0,-.30)),((.30,-1.22),(.30,-.98),(0,-.72),(0,-.30)):
            c.move_to(*q[0]);c.line_to(*q[1]);c.line_to(*q[3]);c.line_to(0,-1.0);c.close_path();c.set_source_rgb(1,.86,.42);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(l*.8);c.stroke()
    for q in UH[::16 if r>70 else 40 if r>14 else 80]:c.line_to(*q)
    c.close_path();c.set_source_rgb(*[z/255 for z in fill]);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(l);c.stroke()
    if r>24:c.set_source_rgb(1,1,1);c.set_line_width(.07);c.arc(-.50,-.36,.335,math.radians(196),math.radians(240));c.stroke()
    c.restore()
def cam(px,py,pz,pitch=0,yaw=0,f=1150,cx=540,cy=960):
    """pitch +면 내려다봄. 돌려주는 함수: (X,Y,Z)→(화면x, 화면y, 1단위의 픽셀 수). 카메라 뒤는 k=0"""
    cp,s_=math.cos(math.radians(pitch)),math.sin(math.radians(pitch));cw,sw=math.cos(math.radians(yaw)),math.sin(math.radians(yaw))
    def P(X,Y,Z):
        a,b,d=X-px,Y-py,Z-pz;x=a*cw-d*sw;z=a*sw+d*cw;y=b*cp+z*s_;z=z*cp-b*s_
        if z<.12:return 0,0,0
        k=f/z;return cx+x*k,cy-y*k,k
    return P
FT=lambda yw,ph:(lambda ab,w:{'a':(float(lerp(ab,*LEGA))-22,-30+w,30,ab),'b':(float(lerp(ab,*LEGB))-14,-34-w,30,ab)})(abs(yw),3*math.sin(ph*6.28))
def bird(c,x,y,s,yw,ph,hold=1,prop=None,rot=0,t=0,**kw):
    """날고 있는 뱁뱁이. (x,y)=몸 가운데, s=그림 배율, ph=날갯짓 위상. hold=발에 든 하트"""
    w=cyc(ph);b=math.sin(2*math.pi*ph-.9);gy=y+277*s-5*s*b;sg=-1 if yw<0 else 1
    if hold>0:heart(c,x-10*sg*s,gy+22*s,112*s*hold,6*math.sin(ph*3.1)*sg,DEEP,max(1.,7.5*s),True)
    a=dict(glasses=True) if prop=='g' else dict(santa=(np.array([yw-sg*(178-6*k) for k in range(5)])+4*math.sin(t*5),np.array([0,.1,.3,.55,.7])+.12*b)) if prop=='s' else {}
    bird16(c,x,gy,yw,scale=s,rot=rot+1.2*math.sin(2*math.pi*ph-1.6),sq=1+.012*b,sway=8+5*math.sin(ph*4.2),hair=20+6*math.sin(ph*5.1),feet=FT(yw,ph),wings=wings_for(yw,w),**a,**kw)
def sky(c,A,h0=0,h1=H):
    g=C.LinearGradient(0,h0,0,h1)
    for k,v in A:g.add_color_stop_rgb(k,*[z/255 for z in v])
    c.set_source(g);c.paint()
def fillr(c,rgb,y0,y1):c.rectangle(0,y0,W,y1-y0);c.set_source_rgb(*[z/255 for z in rgb]);c.fill()
def _txt(*L):
    q=Image.new('RGBA',(W,H));d=ImageDraw.Draw(q)
    for y,s,z,col in L:d.text((540,y),s,font=F(z,'Bold'),fill=col+(255,),anchor='mm',stroke_width=round(z*.10),stroke_fill=(255,255,255,255))
    return _sf(q)
INK=(20,20,20);M1=_txt((330,'안 웃는 새 발견',92,INK));M2=_txt((330,'하트 투하!',108,INK));M3=_txt((330,'이래도 안 웃어?',98,INK))
def show(c,im,k,y=330):
    if k>.05:c.save();c.translate(540,y);c.scale(k,k);c.translate(-540,-y);c.set_source_surface(im,0,0);c.paint();c.restore()
_w=Image.new('RGBA',(W,H));ImageDraw.Draw(_w).text((40,1612),'@baepbaep_official',font=gaegu(32),fill=(255,255,255,235));STW=_sf(_w)
HZ=.0
# ── 편대: 자리마다 날갯짓 빠르기·시작·떨림이 조금씩 다르다
def unit(n):g=G(900+n);return g.uniform(0,1),g.uniform(4.3,5.3),g.uniform(0,6.28),g.uniform(.7,1.4)
U=[unit(n) for n in range(200)]
def phs(n,t):a,b,_,_2=U[n];return a+b*t
def wob(n,t):_,_1,q,v=U[n];return .05*math.sin(t*1.3*v+q),.045*math.sin(t*1.7*v+q*2)
SKYA=((0,(96,170,206)),(1,(58,128,172)))
def shotA(c,t):
    """높은 데서 내려다본 세 줄. 멀리서부터 이어진다"""
    sky(c,((0,(176,218,230)),(.45,(112,180,210)),(1,(78,150,190))))
    e=t/TB;P=cam(.9-1.5*e,8.2-.5*e,-4.2+.5*e,33,5-4*e,1500,540,960);L=[]
    for r in range(17):
        for q in range(3):n=r*3+q;dx,dy=wob(n,t);L.append((P(-2.35+q*2.5+.42*r-.55*t+dx,dy,1.1+r*1.95+.45*q),n))
    for (x,y,k),n in sorted(L,key=lambda v:v[0][2]):
        if k and -150<x<W+150:bird(c,x,y,k*SB,-68,phs(n,t),t=t,prop={4:'g',9:'s'}.get(n))
ROW=[(2.2,.12)]+[(4.9+2.0*n,-1.62-.62*n) for n in range(4)]+[(5.0+2.1*n,2.0-.50*n) for n in range(17)]      # (깊이, 옆)
def shotB(c,t):
    """옆모습. 앞에 한 마리 크게, 뒤로 끝없는 줄"""
    e=t-TB;hz=690;sky(c,((0,(188,220,232)),(1,(246,250,248))),0,hz);g=C.LinearGradient(0,hz,0,H);g.add_color_stop_rgb(0,.86,.94,.95);g.add_color_stop_rgb(.25,.62,.81,.88);g.add_color_stop_rgb(1,.36,.62,.76);c.rectangle(0,hz,W,H-hz);c.set_source(g);c.fill()
    P=cam(.16*e,1.02,0,0,0,1150,540,hz);L=[]
    for n,(z,x) in enumerate(ROW):
        dx,dy=wob(n+60,t);L.append((P(x+dx-(.05*e if n else 0),dy,z),n))
    for (x,y,k),n in sorted(L,key=lambda v:v[0][2]):
        kw={}
        if n==0:lk=key(e,(.75,0),(.98,44),(1.75,44),(1.98,0));kw=dict(look=-0+lk,**blinks(e,.80,1.42,1.80))      # 이쪽을 힐끔
        yw=-74;bird(c,x,y,k*SB,yw,phs(n+60,t),t=t,prop={1:'g',6:'s'}.get(n),**kw)
def shotV(c,t):
    """하트 모양 망원경 속, 안 웃는 새"""
    e=t-TV;c.set_source_rgb(.07,.07,.09);c.paint();z=key(e,(0,.2),(.16,1.06),(.24,1));x=540+12*math.sin(e*3.1);y=1010+10*math.sin(e*4.3)
    c.save();c.translate(x,y-30);c.scale(470*z,470*z)
    for q in UH[::8]:c.line_to(*q)
    c.close_path();c.restore();c.save();c.clip_preserve();sky(c,((0,(214,232,238)),(.58,(236,243,244)),(.581,(214,220,216)),(1,(200,208,204))),500,1500)
    sg=key(e,(.45,0),(.7,1),(1.0,-.6),(1.25,0));bird16(c,540,1290,6,scale=.62,sq=1+.03*sg,brow=-1,pitch=12,look=0,eyey=5,hair=-4,sway=-22,**blinks(e,.62))
    c.restore();c.set_source_rgb(1,1,1);c.set_line_width(12);c.stroke();show(c,M1W,key(e,(.12,0),(.24,1.08),(.32,1)))
_v=Image.new('RGBA',(W,H));ImageDraw.Draw(_v).text((540,330),'안 웃는 새 발견',font=F(92,'Bold'),fill=(255,255,255,255),anchor='mm');M1W=_sf(_v)
# ── 투하: 새마다 조금씩 엇갈려 계속 떨어뜨린다. 떨어질수록 뒤로 처지고, 빨라지다 일정한 빠르기가 된다
def fall(a):q=a+.55*(math.exp(-a/.55)-1);return 6.4*q,.95*q                 # (떨어진 거리, 뒤로 처진 거리)
CR=[(2.35,-.92)]+[(3.9+1.5*n,.52+.60*n) for n in range(13)]+[(5.6+1.9*n,-2.7+.80*n) for n in range(10)]
def shotC(c,t):
    """배 밑에서 본 편대. 하트가 우수수"""
    e=t-TC;hz=1500;sky(c,((0,(120,186,214)),(.55,(196,225,234)),(1,(247,250,248))),0,H)
    P=cam(-.30-.03*e,-.70-.045*e,0,-14,0,1050,540,800);L=[];cl_=lambda n:REL+.035*n
    for n,(z,x) in enumerate(CR):
        dx,dy=wob(n+90,t);x+=dx;p=P(x,dy,z);t0=cl_(n);o=t>=t0;h=1 if not o else cl(((t-t0)%.34-.16)/.12);L.append((z,0,p,n,h))
        if o:
            for j in range(int((t-t0)/.17)+1):
                a=t-t0-j*.17;g=G(5000+n*97+j);d,b=fall(a);X=x+b+g.uniform(-.16,.16)*cl(a*2);p=P(X,dy-.56-d,z+g.uniform(-.3,.3)*cl(a*2))
                if p[2] and p[1]<H+260 and -200<p[0]<W+200:L.append((z+.02,1,p,(g.uniform(-16,16)*math.sin(a*5+j)+ -10*cl(a),int(g.integers(0,5)),g.uniform(.8,1.1)),0))
    for z,kd,(x,y,k),q,h in sorted(L,key=lambda v:-v[0]):
        if not k:continue
        if kd:heart(c,x,y,k*.112*2*q[2],q[0],(RED,DEEP,RED,DEEP,PK)[q[1]],None,k>90)
        else:
            up=.05*math.exp(-((t-cl_(q))%.34)*14) if t>=cl_(q) else 0;bird(c,x,y-up*k,k*SB,-72,phs(q+90,t),h,{1:'g',14:'s'}.get(q),t=t,**(dict(eyes='squint') if q==0 and REL-.12<t<REL+.35 else {}))
    show(c,M2,key(t,(REL-.03,0),(REL+.09,1.12),(REL+.17,1)))
def shotD(c,t):
    """떨어지는 하트 하나를 따라간다. 위로 멀어지는 편대"""
    e=t-TD;sky(c,((0,(92,160,200)),(.6,(170,212,228)),(1,(240,248,248))))
    for n in range(24):
        r,q=divmod(n,8);z=1/(1+.50*e);x=540+((q-3.5)*158+(r-1)*36-26*e)*z*1.15;y=560+(r-1)*150*z-40*e;s=.118*z*(1-.0*r);bird(c,x,y,s,-66,phs(n+30,t),0,t=t)
    g=G(31)
    for n in range(46):
        x,d,v,q=g.uniform(-60,1140),g.uniform(0,1),g.uniform(.5,1.2),g.uniform(-20,20);y=(d*2100+e*v*560)%2100-90;r=10+34*(v-.5)
        if abs(x-540)>300 or y<700:heart(c,x,y,r,q*math.sin(e*4+n),(RED,DEEP,PK)[n%3],None,True)
    z=key(e,(0,.86),(1.4,1.12));w=math.sin(e*5.2);heart(c,540+26*w,1130+16*math.sin(e*3.3),285*z,-9*w,RED,11,True)
# ── 마을
PAL=((255,196,176),(255,222,150),(178,224,206),(176,208,240),(224,196,236),(255,186,200));GR=((206,208,210),(192,196,200),(216,216,214))
ROOF=((226,110,104),(240,150,96),(98,172,160),(104,148,206),(160,122,196),(232,104,132))
_g=G(12);HOUSE=[];TREE=[]
for r in range(11):
    for q in range(-5,6):
        X=q*2.75+(r%2)*1.2+_g.uniform(-.22,.22);Z=3.3+r*2.6+_g.uniform(-.2,.2)
        if r<1 and abs(X)<2.2:continue
        if r==1 and abs(X)<1.5:continue
        HOUSE.append((X,Z,_g.uniform(1.35,1.75),_g.uniform(1.1,1.5),_g.uniform(1.0,2.1),int(_g.integers(0,6)),_g.uniform(-.09,.09)))
        if _g.random()<.75 and not(Z<9 and abs(X+1.38)<1.5):TREE.append((X+1.38,Z-.55+_g.uniform(-.4,.4),_g.uniform(.55,.9)))
hitT=lambda X,Z:TE+.30+(31-Z)*.069+.05*math.sin(X*2.3)                     # 멀리서부터 차례로
TS=TE+2.62                                                                  # 안 웃는 새 머리 위에 떨어지는 때
mixc=lambda a,b,k:tuple(p+(q-p)*k for p,q in zip(a,b))
def poly(c,Q,col_,lw):
    for q in Q:c.line_to(*q[:2])
    c.close_path();c.set_source_rgb(*[z/255 for z in col_]);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(lw);c.stroke()
def house(c,P,h,t):
    X,Z,w,d,hh,cn,_r=h;ht=hitT(X,Z);e=t-ht;k=sm(cl(e/.18));b=1 if e<0 else 1-.34*math.exp(-e*7)*math.cos(e*24);A=mixc(GR[cn%3],PAL[cn],k);R=mixc((158,162,168),ROOF[cn],k)
    x0,x1,z0,z1=X-w/2,X+w/2,Z-d/2,Z+d/2;Y=hh*b;T_=Y+.55*b;p=P(X,0,Z)
    if not p[2] or not -260<p[0]<W+260 or p[1]<-100 or p[1]>H+700:return
    l=max(1.1,min(6,p[2]*.030));pp=lambda *a:P(*a)
    xs=x1 if p[0]<540 else x0
    poly(c,[pp(xs,0,z0),pp(xs,Y,z0),pp(xs,T_,Z),pp(xs,Y,z1),pp(xs,0,z1)],mixc(A,(120,120,130),.18),l)
    poly(c,[pp(x0,0,z0),pp(x1,0,z0),pp(x1,Y,z0),pp(x0,Y,z0)],A,l)
    o=.10;poly(c,[pp(x0-o,T_,Z),pp(x1+o,T_,Z),pp(x1+o,Y-.03,z1+o),pp(x0-o,Y-.03,z1+o)],mixc(R,(90,90,100),.2),l);poly(c,[pp(x0-o,Y-.05,z0-o),pp(x1+o,Y-.05,z0-o),pp(x1+o,T_,Z),pp(x0-o,T_,Z)],R,l)
    if p[2]>42:
        for u in((-.27,.27)):
            for v in ((.30,.70) if hh>1.5 else (.5,)):a,q=X+u*w,v*Y;poly(c,[pp(a-.15,q-.14*b,z0),pp(a+.15,q-.14*b,z0),pp(a+.15,q+.14*b,z0),pp(a-.15,q+.14*b,z0)],mixc((236,240,242),(255,244,190),k),l*.7)
def tree(c,P,h,t):
    X,Z,s=h;e=t-hitT(X,Z);k=sm(cl(e/.2));b=1 if e<0 else 1-.3*math.exp(-e*6)*math.cos(e*22);p=P(X,0,Z);q=P(X,s*1.15*b,Z)
    if not p[2] or not -100<p[0]<W+100:return
    l=max(1.1,min(6,p[2]*.030));c.move_to(*p[:2]);c.line_to(*q[:2]);c.set_source_rgb(0,0,0);c.set_line_width(l*2);c.stroke();c.save();c.translate(*q[:2]);c.scale(s*.42*p[2]*b**-.5,s*.46*p[2]*b);c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(*[z/255 for z in mixc((176,186,180),(146,206,150),k)]);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(l);c.stroke()
_g=G(44);BOMB=[]
for (X,Z,w,d,hh,cn,_r) in HOUSE:
    BOMB.append((X,Z,hitT(X,Z),hh+.4,.36,int(_g.integers(0,1000))))
    for _ in range(2):x,z=X+_g.uniform(-1.4,1.4),Z+_g.uniform(-1.3,1.3);BOMB.append((x,z,hitT(x,z)+_g.uniform(-.05,.22),.1,.28,int(_g.integers(0,1000))))
BOMB=[b for b in BOMB if not(b[1]<4.4 and abs(b[0])<1.3)]
def puff(c,x,y,k,e,sd):
    """펑! 분홍 뭉게 + 튀어 오르는 하트"""
    g=G(sd);q=1-math.exp(-e*13);v=max(0,1-cl((e-.20)/.34));l=max(1.,min(6,k*.028));O=[]
    if v>.03:
        for j in range(7):a=j*.9+g.uniform(-.3,.3);O.append((x+math.cos(a)*.62*q*k,y-(.30+.34*math.sin(a))*q*k-.25*e*k,(.30+.12*g.random())*k*q*v))
        O.append((x,y-.35*k*q-.25*e*k,.52*k*q*v))
        c.set_source_rgb(0,0,0);[(c.new_sub_path(),c.arc(a,b,r+l,0,7),c.fill()) for a,b,r in O]
        for (a,b,r),f in zip(O,((255,214,222),(255,196,208),(255,226,232))*3):c.new_sub_path();c.arc(a,b,r,0,7);c.set_source_rgb(1,.80,.85);c.fill()
        a,b,r=O[-1];c.arc(a-r*.2,b-r*.25,r*.62,0,7);c.set_source_rgb(1,.92,.94);c.fill()
    for j in range(5):
        a=g.uniform(-2.7,-.44);s=g.uniform(1.6,3.4);u=e*s*math.cos(a);w=e*s*-math.sin(a)*1.25-2.5*e*e;z=min(1,e/.08)*(1-cl((e-.55)/.35))
        if z>.05:heart(c,x+u*k,y-(.3+w)*k,.15*k*z*g.uniform(.8,1.5),g.uniform(-30,30)+120*e*math.cos(a),(RED,DEEP,PK)[j%3],max(1.,k*.022))
def shotE(c,t):
    """마을. 펑펑펑 다가온다. 하트가 닿은 집은 알록달록해진다"""
    e=t-TE;P=cam(0,6.6-.6*e/3,-4.1+.2*e,29,0,1180,540,1060);hz=1060-1180*math.tan(math.radians(29));sky(c,((0,(188,220,232)),(1,(246,250,248))),0,max(hz,220));q=0
    for a in range(0,18):
        y0=P(0,0,2+a*2)[1];y1=P(0,0,4+a*2)[1]
    w=sm(cl((t-TE-.3)/2.2));fillr(c,(226,230,226),max(0,hz),H);yw=(H if t>TS-.25 else P(0,0,max(1.2,31-(t-TE-.30)/.069))[1]) if t>TE+.3 else hz
    if yw>hz:fillr(c,(214,238,212),hz,min(H,yw))
    s=sum(5*math.exp(-(t-b[2])*16)*(P(b[0],0,b[1])[2]/250)**1.5 for b in BOMB if 0<t-b[2]<.3);s=min(s,16);c.save();c.translate(s*math.sin(t*88),s*math.cos(t*71))
    L=[(h[1],0,h) for h in HOUSE]+[(h[1],1,h) for h in TREE]+[(b[1]-.75,2,b) for b in BOMB if -.62<t-b[2]<.9]+[(3.35,3,None)]
    for z,kd,h in sorted(L,key=lambda v:-v[0]):
        if kd==0:house(c,P,h,t)
        elif kd==1:tree(c,P,h,t)
        elif kd==2:
            X,Z,T_,Y,r,sd=h;d=t-T_
            if d<0:x,y,k=P(X-.7*d*0-1.0*d,Y-d*13.5,Z);(heart(c,x,y,r*k,14*math.sin(d*9+sd)-8,(RED,DEEP)[sd%2],None,k>70) if k else 0)
            else:x,y,k=P(X,Y*.75,Z);puff(c,x,y,k,d,sd)
        else:
            x,y,k=P(0,0,3.35);d=t-TE;lk=key(t,(TE+.55,0),(TE+.75,1),(TS-.45,1));sc=k*.0024
            st=key(t,(TS-.62,0),(TS-.5,1));bird16(c,x,y+40*sc,6,scale=sc,sq=(1+.02*math.sin(t*4))*(1-.12*st),brow=-1,pitch=12-34*lk,eyey=6-12*lk,hair=-4+10*lk,sway=-20+26*lk,rot=1.6*math.sin(t*70)*st,**blinks(t,TE+.5,TE+1.5))
    c.restore()
    d=t-TS                                                                   # 마지막 큰 하트가 안 웃는 새 위로
    if d>-.5:
        x,y,k=P(0,1.15,3.2)
        if d<0:u=1+d/.5;heart(c,x+30*(1-u),-260+(y-60+260)*u*u,150+30*u,8*math.sin(d*12),RED,9,True)
        else:puff(c,x,y+60,k*(1+1.2*cl(d/.2)),min(d,.2),7);r=150+3400*cl(d/.30)**2;heart(c,x,y,r,0,mixc(PK,PKB,cl(d/.3)),12) if d>.06 else 0
PKB=(255,226,231)
# ── 하트 더미
_g=G(7);HEAP=[]
for n in range(330):
    x=_g.uniform(-40,1120);top=1330+150*abs((x-540)/560)**1.7;y=top+(1990-top)*_g.random()**1.25;HEAP.append((x,y,_g.uniform(44,80),_g.uniform(-38,38),(RED,DEEP,PK,RED,(255,206,214))[int(_g.integers(0,5))],_g.uniform(0,6.28),_g.uniform(0,.22)))
HEAP.sort(key=lambda q:q[1])
_g=G(9);RAIN=[(_g.uniform(20,1060),_g.uniform(0,1),_g.uniform(330,470),_g.uniform(16,30),_g.uniform(0,6.28),n%3) for n in range(15)]
TP=TF+.62                                                                   # 쏙
def shotF(c,t):
    """하트 더미에서 쏙. 드디어 웃는다"""
    e=t-TF;sky(c,((0,(255,240,242)),(1,PKB)));d=t-TP
    for n in range(3):bird(c,1330-e*330+n*150+(0,8,0)[n],600+(26,-14,26)[n]+8*math.sin(t*3+n),.17,-72,phs(n+8,t),0,(None,'g','s')[n],t=t)
    for x,o,v,r,ph,q in RAIN:
        y=(o*1500+v*e)%1500-60
        if y<1330 and not(y<560 and 180<x<900) and abs(x-540)>200:heart(c,x+18*math.sin(t*2+ph),y,r,16*math.sin(t*2.4+ph),(RED,DEEP,PK)[q],None)
    rise=0 if d<0 else 1-math.exp(-d*13)*math.cos(d*15);peek=key(t,(TF+.22,0),(TF+.32,1));gy=1905-60*peek-330*rise
    def pile(A,sh):
        for x,y,r,dg,f,ph,dl in A:
            q=max(0,1-math.hypot(x-540,y-1420)/330);j=0 if d<0 else math.exp(-d*6)*math.sin(d*22+ph)*q;dy=-(0 if d<0 else 520*d*math.exp(-d*7)*q)
            heart(c,x+(x-540)*.10*q*min(1,rise)+7*j,y+dy+5*j+sh,r,dg+10*j,f,5)
    back=[h for h in HEAP if h[1]<1440];front=[h for h in HEAP if h[1]>=1440];pile(back,0)
    if peek>0:
        sw=math.sin((t-TP)*7.2);smile=t>TP+.42;p=dict(eyes='smile',cheek=key(t,(TP+.42,0),(TP+.6,1))) if smile else blinks(t,TP+.2)
        s_=1 if d<0 else jelly(d,.16,24,8);r_=(4.2*sw if smile else 0);bird16(c,540,gy,6 if not smile else 6+5*sw,scale=.74,sq=s_,rot=r_,hair=-6*sw,brow=None if t>TP+.1 else -1,flap=0,**p)
        if d>-.05:                                                           # 머리 위에 얹힌 하트
            a=math.radians(r_);h_=505*.74*s_;x=540+h_*math.sin(a);y=gy-64*.74-h_*math.cos(a)+40;hop=0 if d<.1 else -46*abs(math.sin(min(1,(d-.1)/.32)*math.pi))*(d<.42);heart(c,x,y-30+hop,58,-r_*1.5,RED,7)
    pile(front,0);show(c,M3,key(t,(TP+.12,0),(TP+.24,1.1),(TP+.32,1)))
SH=((0,shotA),(TB,shotB),(TV,shotV),(TC,shotC),(TD,shotD),(TE,shotE),(TF,shotF))
def draw(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);[f for a,f in SH if t>=a-1e-6][-1](c,t);c.identity_matrix();c.reset_clip();c.set_source_surface(ST if t>=TE else STW,0,-300 if t>=TF else 0);c.paint();return s
def img(t):s=draw(t);return Image.fromarray(np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)[...,2::-1])
def _part(a):
    i0,i1,fn=a;p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for i in range(i0,i1):s=draw(i/60);p.stdin.write(bytes(s.get_data()))
    p.stdin.close();assert p.wait()==0
def sheet(T,fn,cols=8,w=240):
    h=w*16//9;S=Image.new('RGB',(cols*(w+4),-(-len(T)//cols)*(h+4)),'gray')
    for i,t in enumerate(T):S.paste(img(t).resize((w,h),Image.LANCZOS),(i%cols*(w+4),i//cols*(h+4)))
    S.save(fn)
SR=44100
def sound(fn):
    """전부 새로 만든 소리: 떼로 파닥이는 웅웅 → 두둥 → 뾱뾱 투하 → 휘유웅 → 멀리서부터 펑펑펑 → 큰 펑 → 쏙, 삐욕"""
    n=int(SEC*SR);o=np.zeros(n);g=np.random.default_rng(5);T_=lambda d:np.arange(int(d*SR))/SR;u_=np.arange(n)/SR
    def add(t,s,v=1):
        i=int(t*SR);e=min(n,i+len(s));o[i:e]+=s[:max(0,e-i)]*v
    def lp(x,f):q=1-math.exp(-2*math.pi*f/SR);return lfilter([q],[1,-(1-q)],x)
    def sweep(d,f0,f1,cv=1.):u=T_(d);return np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*(u/d)**cv)/SR)
    def boom(t,v,f=1.):u=T_(.32);add(t,np.sin(2*np.pi*f*(150*u-130*u*u))*np.exp(-u*13),v);u=T_(.2);add(t,lp(g.normal(size=len(u)),1500)*np.exp(-u*18)*np.minimum(1,u/.004),v*1.1)
    def bell(t,f,v,k=5.):u=T_(.9);add(t,(np.sin(2*np.pi*f*u)+.25*np.sin(2*np.pi*2.76*f*u)*np.exp(-u*14))*np.exp(-u*k)*np.minimum(1,u/.004),v)
    ev=np.interp(u_,(0,.5,TB,TB+.05,TV,TV+.06,TC-.03,TC+.05,TD,TD+.1,TE,TE+.2,TS,TF),(.25,.7,.75,1.,1.,.12,.12,1.,1.,.35,.3,.35,.2,0))
    hum=sum(np.sin(2*np.pi*f*u_+.8*np.sin(2*np.pi*r*u_))*(.6+.4*np.sin(2*np.pi*r*u_+p)) for f,r,p in((98,4.6,0),(147,5.0,1.3),(196.6,4.3,2.6),(98.7,5.2,4)));o+=hum*ev*.045
    o+=lp(lp(g.normal(size=n),1400),1800)*sum(np.maximum(0,np.sin(2*np.pi*r*u_+p))**3 for r,p in((4.6,0),(5.1,1),(4.4,2.4),(4.9,4)))*ev*.42      # 파닥파닥
    u=T_(.25);add(TB+.80,np.sin(2*np.pi*(1500*u+900*u*u))*np.sin(np.pi*u/.25)**.7,.05)                                      # 힐끔
    for d_,f in((.02,1.),(.24,.8)):u=T_(.6);add(TV+d_,np.sin(2*np.pi*f*(110*u-40*u*u))*np.exp(-u*7)+.4*np.sin(2*np.pi*f*220*u)*np.exp(-u*9),.42)      # 두둥
    d=.45;u=T_(d);add(TV+.55,sweep(d,520,330)*np.sin(np.pi*u/d)*(1+.1*np.sin(2*np.pi*7*u)),.10)                            # 한숨
    for m in range(23):                                                      # 투하: 뾱 + 떨어지는 휘파람
        t0=REL+.035*m;v=1/(1+.16*m)
        for j in range(int((TD-t0)/.34)):
            f=g.uniform(520,900);u=T_(.07);add(t0+j*.34,np.sin(2*np.pi*(f*u+f*4*u*u))*np.sin(np.pi*u/.07)**.6,.13*v)
        if m<9:d=1.5;u=T_(d);add(t0+.1,sweep(d,1900-70*m,760,.8)*np.sin(np.pi*u/d)*(1+.0*u),.035)
    d=TE-TD+.35;u=T_(d);add(TD,sweep(d,1750,520,.9)*(1+.12*np.sin(2*np.pi*6*u))*np.minimum(1,u/.05)*np.minimum(1,(d-u)/.1),.15)      # 휘유웅
    for X,Z,t0,Y,r,sd in BOMB:                                               # 펑펑펑: 가까울수록 크게, 낮게
        if abs(X)<9:v=min(1,3.6/Z);boom(t0,.62*v**1.15,1.3-.5*v+g.uniform(-.1,.1));(bell(t0+.03,(523.3,659.3,784,1046.5,1318.5)[sd%5],.035*v,8) if sd%3==0 else 0)
    d=.55;u=T_(d);add(TS-d,sweep(d,1300,420,1.2)*(u/d)**.6*np.minimum(1,(d-u)/.02),.15);boom(TS,1.1,.75);boom(TS+.06,.6,.9)
    for j,f in enumerate((523.3,659.3,784,1046.5)):bell(TS+.10+.05*j,f,.07,4)
    u=T_(.25);add(TF+.22,lp(g.normal(size=len(u)),2600)*np.sin(np.pi*u/.25),.30);u=T_(.11);add(TP,np.sin(2*np.pi*(380*u+2900*u*u))*np.sin(np.pi*u/.11)**.6,.38);u=T_(.3);add(TP+.02,lp(g.normal(size=len(u)),3000)*np.exp(-u*12),.3)      # 부스럭, 쏙
    for j,f in enumerate((784,1046.5,1318.5,1568)):bell(TP+.42+.07*j,f,.075,4)
    for d_,L_,f0,f1,v_ in((.62,.085,2100,2750,.10),(.74,.17,2500,3150,.12),(1.45,.085,2200,2850,.08),(1.56,.16,2600,3200,.09)):
        u=T_(L_);q=u/L_;f=f0+(f1-f0)*np.sin(np.pi*q*.8)+70*np.sin(2*np.pi*26*u);p_=2*np.pi*np.cumsum(f)/SR;add(TP+d_,(np.sin(p_)+.2*np.sin(2*p_))*np.sin(np.pi*q)**.7,v_)
    o*=np.minimum(1,(SEC-u_)/.15);o=np.tanh(o*1.1);o*=.52/np.abs(o).max()
    with wave.open(fn,'wb') as w_:w_.setnchannels(1);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__' and 'video' in sys.argv:
    from multiprocessing import Pool
    N=round(SEC*60);m=N*48//100;fs=['_c0.mp4','_c1.mp4'];sound('_cs.wav')
    with Pool(2) as P_:P_.map(_part,[(0,m,fs[0]),(m,N,fs[1])],1)
    open('_c.txt','w').write(''.join(f"file '{f}'\n" for f in fs))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i','_c.txt','-i','_cs.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','carpet.mp4'],check=True)
if __name__=='__main__' and 'video' not in sys.argv:
    import time;T=[.1,1.0,2.0,2.3,3.2,4.2,4.9,5.5, 5.9,6.6,7.3,8.5,8.9,9.8,10.2,10.9, 11.5,12.1,12.6,12.85,13.0,13.6,14.1,15.6]
    for t in(1.,3.,7.8,9.,12.,15.):a=time.time();draw(t);print(t,round(time.time()-a,3))
    sheet(T,'cp.png')
