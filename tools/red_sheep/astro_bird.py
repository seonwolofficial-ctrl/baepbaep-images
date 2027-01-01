"""뱁뱁이·봄봄이 뼈대. 좌표는 clean_girl.py와 같다. 더한 것: 날개 한쪽만 펴기(opA 뒤쪽, opB 바라보는 쪽), 선글라스(shade 0=머리 위 1=눈, crook=삐뚤어짐), zoom에도 같은 선 굵기"""
import cairocffi as C, math, numpy as np
from scipy.interpolate import PchipInterpolator
PINK,CREAM,BEAKC=(236,161,156),(254,249,216),(100,52,24)
GIRL=dict(tint=(251,240,224),belly=(255,255,255),lash=1,deco=1,size=.9)
LW=1
cl=lambda v,a=0,b=1:max(a,min(b,v))
A3=(0,45,90)
PROF=[(246,0),(247,.12),(251,.25),(259,.38),(270,.49),(294,.645),(318,.755),(342,.835),(366,.9),(390,.945),(414,.977),(438,.995),(474,1),(510,.998),(534,.975),(558,.945),(582,.89),(606,.82),(630,.73),(654,.6),(678,.39),(690,.15),(692,0)]
HALF=(236,230,228)
NEAR=[[(-230,470),(-270,530),(-266,563),(-229,549),(-209,588),(-180,565),(-170,514)],[(-215,458),(-257,530),(-240,570),(-214,557),(-178,600),(-124,550),(-120,507)],[(-72,483),(-117,535),(-97,553),(-74,548),(-64,590),(13,545),(25,492)]]
FAR0=[(200,470),(236,476),(268,548),(255,588),(238,596),(200,590)]
TAIL=[[(-221,608),(-335,597),(-394,604),(-414,617),(-378,633),(-402,653),(-396,661),(-309,658),(-193,644)],[(-220,597),(-343,587),(-410,592),(-427,608),(-385,628),(-412,647),(-370,659),(-290,653),(-197,633)],[(-197,598),(-347,584),(-400,590),(-418,605),(-382,622),(-410,645),(-362,655),(-270,648),(-170,634)]]
BEAK=[[(-17,444),(16,428),(48,447),(18,461)],[(89,448),(115,427),(146,446),(119,464)],[(204,453),(226,432),(257,453),(226,473)]]
HAIR=[[(-2,250),(-14,207),(-45,182),(-30,228),(-64,206)],[(-9,247),(-22,202),(-65,176),(-35,222),(-84,204)],[(-1,250),(-18,207),(-58,181),(-32,224),(-78,205)]]
BELLY=[(-1,588,166,99,0),(93,592,146,94,-16),(212,652,186,140,-38)]
EYE1=[(-74,402,17.5),(26,404,20),(142,412,18.5)];EYE2=((0,45,66,76),[(94,402,17.5),(154,393,17),(203,395,8),(216,396,0)])
LEGA,LEGB=(-77,-84,-37),(77,70,18)
TOEA=[[(-53,13),(-32,29),(0,32),(8,-6)],[(4,42),(30,34),(43,18),(-19,-3)],[(27,31),(44,17),(47,0),(-24,5)]]
TOEB=[[(0,32),(32,29),(53,13),(-8,-6)]]+TOEA[1:]
OFF_W=[(4,-44),(27,-71),(57,-95),(87,-111),(117,-114),(136,-99),(131,-76),(116,-58),(101,-50),(116,-45),(127,-29),(120,-5),(98,8),(71,11),(83,18),(86,33),(72,52),(45,57),(18,53),(-4,44)]
_L={}
def lerp(th,val,ang=A3):
    k=id(val)
    if k not in _L:_L[k]=(PchipInterpolator(ang,np.asarray(val,float),axis=0),val)
    return _L[k][0](cl(th,ang[0],ang[-1]))
def cr(P,closed=False,n=8):
    P=[tuple(p) for p in P];Q=[P[-1]]+P+[P[0],P[1]] if closed else [P[0]]+P+[P[-1]];o=[]
    for i in range(1,len(Q)-2):
        a,b,d,e=Q[i-1:i+3]
        for k in range(n):
            t=k/n;o.append(tuple(.5*(2*b[j]+(d[j]-a[j])*t+(2*a[j]-5*b[j]+4*d[j]-e[j])*t*t+(3*b[j]-a[j]-3*d[j]+e[j])*t**3) for j in(0,1)))
    return o+[Q[-2]]
def tips(P):
    P=np.array(P,float)
    if len(P)==7:
        Q=[]
        for i,p in enumerate(P):
            if i in(2,4):o=p+[0,5];Q+=[o+.3*(P[i-1]-o)*[1,.5],o+.3*(P[i+1]-o)*[1,.5]]
            else:Q.append(p)
        P=np.array(Q)
    return cr(P)
def even(P,n=44):
    Q=np.array(cr(P));s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];u=np.linspace(0,s[-1],n);return np.c_[np.interp(u,s,Q[:,0]),np.interp(u,s,Q[:,1])]
def wpt(side,deg,px,py):
    k=cl(px/130);a=math.radians(deg*(.62+.38*k));return side*(208+px*math.cos(a)-py*math.sin(a)),498+px*math.sin(a)+py*math.cos(a)
def openw(side,deg):return even([wpt(side,deg,*q) for q in OFF_W])
def col(c,k):c.set_source_rgb(*[v/255 for v in k])
def paint(c,fill=None,line=True,w=13.5):
    if fill:col(c,fill);(c.fill_preserve if line else c.fill)()
    if line:c.set_source_rgb(0,0,0);c.set_line_width(LW*w);c.stroke()
def body_path(c,h):
    P=[(h*w,y) for y,w in PROF];Q=P+[(-x,y) for x,y in P[-2:0:-1]]
    for q in cr(Q,True):c.line_to(*q)
    c.close_path()
PRAY=[(-122,528),(-94,511),(-62,504),(-32,511),(-9,529),(-5,552),(-17,580),(-46,609),(-84,621),(-122,612),(-152,590)]   # 가지런히 모은 날개(공식 표정 16, clean_wish.py)
NUB=[(-206,492),(-176,486),(-146,494),(-124,514),(-118,538),(-128,560),(-150,574),(-176,580),(-204,574)]
def fold(N,side,q):
    """몸 옆 날개가 카메라 앞을 지나 가슴 앞에 모인다: 뿌리 쪽으로 짧아졌다가 앞에서 다시 자란다"""
    m=np.array([-side,1]);o=np.array([side*196,520.])
    if q<.5:k=q*2;return o+(even(N)-o)*(1-.8*k*k*(3-2*k))
    k=(q-.5)*2;k=k*k*(3-2*k);T=even(NUB)*m;T=T+(even(PRAY)*m-T)*cl(k*1.25-.25);return o+(T-o)*(.2+.8*cl(k*1.8))
def world(x,y,p,st,s,X,Y):
    """몸 좌표 → 화면 좌표"""
    s*=(st or {}).get('size',1)*p.get('zoom',1);sq=p.get('sq',1);w=sq**-.6;sg=-1 if p['yaw']<0 else 1;X=X*sg*w;Y=(Y-693)*sq-64+(1-sq)*110;r=math.radians(p.get('rot',0));a,b=math.cos(r),math.sin(r)
    return x+s*(X*a-Y*b),y-p.get('up',0)+s*(X*b+Y*a)
def shades(c,E,fs,k,crook,pit,h):
    """선글라스: 까만 렌즈 둘 + 다리 + 흰 반짝임 하나씩. 삐뚤어지면 뒤쪽 렌즈를 축으로 돌아 가까운 눈이 드러난다"""
    L=sorted((ex,ey,er/18.5,n) for n,ex,ey,er in E);
    if len(L)<2:return
    c.save();a,b=L[0],L[1];c.translate(0,-(1-k)*98)
    if crook:c.translate(b[0],b[1]);c.rotate(math.radians(27*crook));c.translate(-b[0],-b[1]);c.translate(6*crook,8*crook)
    y=(a[1]+b[1])/2-12;c.set_source_rgb(0,0,0);c.set_line_width(LW*12);c.move_to(a[0],y-6);c.line_to(b[0],y-6);c.stroke()
    e=h*(.93 if k>.5 else .66);c.set_line_width(LW*10)
    for o,q in((a,-1),(b,1)):
        z=o[0]+q*52*o[2]
        if q*(q*e-z)>4:c.move_to(z,y-10);c.line_to(q*e,y-16);c.stroke()
    for ex,ey,q,n in L:
        w=58*q;c.move_to(ex-w,ey-28);c.line_to(ex+w,ey-28);c.curve_to(ex+w*1.06,ey+14,ex+w*.62,ey+38,ex,ey+38);c.curve_to(ex-w*.62,ey+38,ex-w*1.06,ey+14,ex-w,ey-28);c.close_path();c.set_source_rgb(.07,.07,.08);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(LW*9);c.stroke()
        c.move_to(ex-w*.55,ey+4);c.line_to(ex-w*.22,ey-14);c.set_source_rgb(1,1,1);c.set_line_width(LW*8);c.stroke()
    c.restore()
def bird(c,x,y,p,st=None,s=.55):
    global LW
    g=lambda k,d=0:p.get(k,d)
    st=st or {};z_=st.get('size',1)*g('zoom',1);LW=1/z_;s*=z_;tint=st.get('tint',PINK);up=g('up');air=cl(up/12);yaw=g('yaw');th=abs(yaw);sg=-1 if yaw<0 else 1;sq=g('sq',1);wide=sq**-.6
    oA,oB=g('opA'),g('opB');tf=th+g('look')*sg;fs=1 if tf>=0 else -1;tf=min(90,abs(tf));pit=g('pitch');h=float(lerp(th,HALF))
    c.save();c.translate(x,y-up);c.scale(s,s);r=math.radians(g('rot'));cs,sn=math.cos(r),math.sin(r)
    for L_,T_ in((LEGB,TOEB),(LEGA,TOEA)):
        q_=1/g('zoom',1)**.5                                               # 몸이 부풀어도 발은 덜 커진다
        hx=float(lerp(th,L_));qx,qy=hx*wide*.9*sg,693+(1-sq)*110-26-757;c.move_to(qx*cs-qy*sn,qx*sn+qy*cs);ax=hx*sg*(1-.12*air)-10*sg*air;ay=-35*q_-9*air;c.line_to(ax,ay)
        for tx,ty in lerp(th,T_):c.move_to(ax,ay);c.line_to(ax+tx*sg*q_,ay+ty*q_*(1-.3*air))
        c.set_source_rgb(0,0,0);c.set_line_width(LW*13);c.stroke()
    c.rotate(r);c.translate(0,-757+693+(1-sq)*110);c.scale(sg*wide,sq);c.translate(0,-693)
    P=lerp(th,TAIL);P=np.vstack([P[0]+[45,4],P,P[-1]+[45,-6]]);qx,qy=(P[0]+P[-1])/2;c.save();c.translate(qx,qy);c.rotate(math.radians(g('sway')));c.translate(-qx,-qy);g('notail') or ([c.line_to(*q) for q in cr(P)],paint(c,tint));c.restore()
    A=tips(lerp(th,NEAR));B=tips(np.array(FAR0)*[1-.25*min(th,60)/45,1])
    if oA>.01:A=even(A)*(1-oA)+openw(-1,g('degA',-10))*oA
    if oB>.01:B=even(B)*(1-oB)+openw(1,g('degB',-10))*oB
    pr=g('pray')
    if pr>.01:A,B=[fold(q,d,pr)+np.array([0,max(0,pit)*.72*max(0,2*pr-1)]) for q,d in((A,-1),(B,1))]
    front=pr>=.5
    if 'wings' not in p and not front:[c.line_to(*q) for q in B];paint(c,tint)
    if oA>.15:[c.line_to(*q) for q in A];paint(c,tint)
    body_path(c,h);paint(c,tint,False);b=lerp(th,BELLY);c.save();body_path(c,h);c.clip();c.translate(b[0],b[1]+max(0,pit)*.95*g('pray'));c.rotate(math.radians(b[4]));c.scale(b[2],b[3]);c.arc(0,0,1,0,7);col(c,st.get('belly',CREAM));c.fill();c.restore()
    E=[];e=lerp(tf,EYE1);E.append((1,fs*e[0],e[1]+pit,e[2]));e=lerp(tf,EYE2[1],EYE2[0])
    if tf<72:E.append((-1,fs*e[0],e[1]+pit,e[2]))
    sy=g('sym')
    if sy:E=[(n,ex-10*sy*fs,ey,er) for n,ex,ey,er in E]
    if g('cheek')>.02:
        ck=g('cheek');c.save();body_path(c,h);c.clip()
        for n,ex,ey,er in E:c.save();c.translate(ex-50*n*fs,ey+48);c.scale(36*ck,25*ck);c.arc(0,0,1,0,7);c.restore();col(c,(250,150,158) if not st else (250,178,176));c.fill()
        c.restore()
    body_path(c,h);paint(c)
    for o_,P_,sd in((oA,A,-1),(oB,B,1)):                                        # 펼친 날개는 몸에서 그대로 이어진다: 몸과 날개 사이의 선을 지운다
        k_=max(0,min(1,(o_-.15)/.22))
        if k_>0 and not front:
            Q=np.array(P_);i0,i1=Q[0],Q[-1];c.save();c.set_line_join(1);[c.line_to(*q) for q in Q];c.line_to(i1[0]-sd*34,i1[1]);c.line_to(i0[0]-sd*34,i0[1]);c.close_path();c.clip();c.set_source_rgba(*[v/255 for v in tint],k_);c.paint();c.restore();[c.line_to(*q) for q in Q];paint(c)
    if oA<=.15 and 'wings' not in p and not front:[c.line_to(*q) for q in A];paint(c,tint)
    lid=g('lid',1)
    for n,ex,ey,er in E:
        q=er/18.5;o_=-n*fs
        if g('eyes')=='shut' or (g('eyes')=='peek' and n==g('peek',1)):
            c.move_to(ex-24*q,ey-3);c.curve_to(ex-16*q,ey+15,ex+16*q,ey+15,ex+24*q,ey-3);c.set_source_rgb(0,0,0);c.set_line_width(LW*12);c.stroke()
            if st.get('lash'):c.move_to(ex+o_*19*q,ey+5);c.line_to(ex+o_*33*q,ey+13);c.set_line_width(LW*9);c.stroke()
        elif g('eyes')=='smile':c.move_to(ex-22*q,ey+9);c.curve_to(ex-14*q,ey-15,ex+14*q,ey-15,ex+22*q,ey+9);c.set_source_rgb(0,0,0);c.set_line_width(LW*12.5);c.stroke()
        elif g('eyes')=='squint':
            d_=n*fs;c.move_to(ex+d_*20*q,ey-19*q);c.line_to(ex-d_*16*q,ey);c.line_to(ex+d_*20*q,ey+19*q);c.set_source_rgb(0,0,0);c.set_line_width(LW*12);c.stroke()
        else:
            c.save();c.translate(ex,ey);z=1+.42*g('shine')*(lid>.3);c.scale(er*z*(1 if lid>.3 else 1.35),max(20*z*lid,6));c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(0,0,0);c.fill()
            if g('shine')>.15 and lid>.6:c.arc(ex-8*q,ey-10,8*g('shine'),0,7);c.set_source_rgb(1,1,1);c.fill();c.arc(ex+8*q,ey+9,3.6*g('shine'),0,7);c.fill()
            if st.get('lash') and er>9 and lid>.4:c.move_to(ex+o_*14*q,ey-3);c.curve_to(ex+o_*22*q,ey-3,ex+o_*28*q,ey-5,ex+o_*32*q,ey-10);c.set_line_width(LW*9);c.stroke()
    [c.line_to(*q) for q in (lerp(tf,BEAK)-[16*sy,0])*[fs,1]+[0,pit*1.1]];c.close_path();paint(c,BEAKC)
    if front:
        for P_,sd in((A,-1),(B,1)):                                            # 뿌리 칠은 몸 끝까지, 그 위에 몸 선을 다시
            c.save();body_path(c,h);c.clip();[c.line_to(*q) for q in P_];c.line_to(sd*(h+30),P_[-1][1]);c.line_to(sd*(h+30),P_[0][1]);c.close_path();paint(c,tint,False);c.restore()
        body_path(c,h);paint(c)
        for P_ in(A,B):[c.line_to(*q) for q in P_];paint(c,tint)
    if 'hat' not in p:                                                          # 정수리 털 두 가닥(공식 그대로)
        b,m1,t1,m2,t2=lerp(th,HAIR)
        for m_,t_,w in((m1,t1,13.5),(m2,t2,11.5)):c.move_to(*b);c.curve_to(*b,m_[0]-g('hair')*.4,m_[1],t_[0]-g('hair'),t_[1]);c.set_source_rgb(0,0,0);c.set_line_width(LW*w);c.stroke()
    if 'hat' in p:hat(c,yaw+g('look')*.5,*p['hat'],tilt=9-pit*.22,h=h)
    for i_,P_ in enumerate(p.get('wings',())):wdraw(c,P_,tint,i_ and g('fist')>.5)
    if 'shade' in p:shades(c,E,fs,p['shade'],g('crook'),pit,h)
    c.restore()

# ── 점성술사 부품(2026-12-29) ──
VIO,VIOD,GOLD=(126,96,190),(96,70,156),(255,205,84)
_PY,_PW=[np.array(v,float) for v in zip(*PROF)];HKN=(0,.2,.42,.64,.84,1.)
def star_path(c,x,y,r,deg=0,k=.52,rd=.16):
    """모서리가 둥근 별"""
    V=[(x+r*(1 if i%2==0 else k)*math.sin(math.radians(deg)+math.pi*i/5),y-r*(1 if i%2==0 else k)*math.cos(math.radians(deg)+math.pi*i/5)) for i in range(10)];c.new_path()
    for i in range(10):
        p,q,s_=V[i-1],V[i],V[(i+1)%10];u=rd*1.9 if i%2==0 else rd
        A=(q[0]+(p[0]-q[0])*u,q[1]+(p[1]-q[1])*u);B=(q[0]+(s_[0]-q[0])*u,q[1]+(s_[1]-q[1])*u);c.line_to(*A);c.curve_to(A[0]+(q[0]-A[0])*.66,A[1]+(q[1]-A[1])*.66,B[0]+(q[0]-B[0])*.66,B[1]+(q[1]-B[1])*.66,*B)
    c.close_path()
def hat(c,yaw,tip,lift=0,tilt=9,h=234,y0=322,starrot=0):
    """고깔모자. clean_turn.hat(입체 산타모자)의 뼈대에서 높이·굵기·끝만 바꿈. 테두리는 머리 윤곽을 감고, 천은 다섯 마디 용수철로 늦게 따라온다"""
    Y=math.radians(yaw);tn=math.tan(math.radians(tilt));K=.12;al=np.linspace(-math.pi/2,math.pi/2,33);R=np.full(33,h*.74)
    for _ in range(12):yt=y0-tn*R*np.cos(al-Y);R=.5*R+.5*(h*np.interp(yt,_PY[:12],_PW[:12])+1)
    bx=R*np.sin(al);by=yt-R*np.cos(al)*K;X0=(bx[0]+bx[-1])/2;Z0=(by[0]+by[-1])/2;hw=math.hypot(bx[-1]-bx[0],by[-1]-by[0])/2
    u=np.linspace(0,1,72);tip,lf=[np.broadcast_to(np.asarray(v,float),(5,)) for v in(tip,lift)];sp=lambda v:PchipInterpolator(HKN,v)(u)
    A=np.radians(sp((tip[0],*tip)));ro=sp((0,3,14,46,92,138));ht=sp((0,86,164+5*lf[1],228+8*lf[2],262+34*lf[3],252+70*lf[4]));wd=sp((hw-4,hw*.70,84,50,26,13))
    dr=np.diff(ro,prepend=0);bk=ht*tn;dp=np.cumsum(dr*np.cos(A))-bk*math.cos(Y);X=X0+np.cumsum(dr*np.sin(A))-bk*math.sin(Y);Z=Z0-6-ht-dp*.17
    T=np.stack([np.gradient(X),np.gradient(Z)],1);T/=np.maximum(1e-6,np.hypot(*T.T))[:,None];fl=np.interp(u,(0,.25,.5,.7),(.16,.4,.8,1))
    def discs(g,k):
        col(c,k)
        for n in range(72):c.save();c.translate(X[n],Z[n]);c.rotate(math.atan2(T[n,1],T[n,0]));c.scale(max(1,wd[n]*fl[n]+g),max(1,wd[n]+g));c.arc(0,0,1,0,7);c.restore();c.fill()
    c.save();c.move_to(-700,-600);c.line_to(-700,by[0]);[c.line_to(*q) for q in zip(bx,by)];c.line_to(700,by[-1]);c.line_to(700,-600);c.close_path();c.clip();q=6.75*LW;discs(q,(0,0,0));discs(-q,VIO);c.restore()
    for w,k in((52,(0,0,0)),(52-27*LW,VIOD)):
        c.new_path();[c.line_to(*q) for q in zip(bx,by)];c.set_line_width(w);col(c,k);c.stroke()
    star_path(c,X[-1],Z[-1]-8,50,math.degrees(math.atan2(X[-1]-X[-14],-(Z[-1]-Z[-14])))*.6+starrot);paint(c,GOLD,True,12)
OW=np.array(cr(OFF_W,False,6))
def wdraw(c,P,tint=PINK,closed=False):
    [c.line_to(*q) for q in P];c.close_path();paint(c,tint,bool(closed))
    if not closed:[c.line_to(*q) for q in P[WT]];paint(c)
WT=np.nonzero(OW[:,0]>=24)[0]                                                # 어깨 쪽 선은 긋지 않는다
def wing3(side,f,t,lag=.055,D=430):
    """길이가 변하지 않는 날개를 어깨를 축으로 3차원으로 돌린다. f(t)=(내린 각도, 이쪽으로 향한 각도 0~90). 끝으로 갈수록 lag초 늦게 따라온다"""
    k=np.clip(OW[:,0]/130,0,1);o=[]
    G=[f(t-lag*q) for q in np.linspace(0,1,9)];a=np.radians(np.interp(k,np.linspace(0,1,9),[G[0][0]+26*math.tanh((g[0]-G[0][0])/26) for g in G]));ph=np.radians(np.interp(k,np.linspace(0,1,9),[g[1] for g in G]))
    a=a*(.62+.38*k);l=OW[:,0]*np.cos(ph);z=OW[:,0]*np.sin(ph);w=OW[:,1];m=D/(D-z)
    return np.c_[side*(204+(l*np.cos(a)-w*np.sin(a))*m),498+(l*np.sin(a)+w*np.cos(a))*m]
_a=[(58,-84),(87,-108),(117,-114),(136,-99),(131,-76),(116,-58),(101,-50),(116,-45),(127,-29),(120,-5),(98,8),(71,11),(83,18),(86,33),(72,52),(45,57),(20,46),(6,14),(8,-26),(26,-60)]
PAW=(np.array(cr(_a,True,6))-[76,-28])                                          # 이쪽으로 곧게 뻗은 날개: 끝의 깃털 세 갈래만 보이고 팔은 그 뒤에 가려진다
def paw(side,x,y,z,deg):
    a=math.radians(deg);q=PAW*z;return np.c_[side*(x+q[:,0]*math.cos(a)-q[:,1]*math.sin(a)),y+q[:,0]*math.sin(a)+q[:,1]*math.cos(a)]

def _fit(P,n,k0):
    P=np.roll(P[:-1],-k0,0);P=np.vstack([P,P[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];u=np.linspace(0,s[-1],n);return np.c_[np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])]
PAW=_fit(PAW,len(OW),int(np.argmin(np.hypot(PAW[:-1,0]+50,PAW[:-1,1]+32))))
