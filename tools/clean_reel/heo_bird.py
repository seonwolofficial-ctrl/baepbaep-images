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
    P=lerp(th,TAIL);P=np.vstack([P[0]+[45,4],P,P[-1]+[45,-6]]);qx,qy=(P[0]+P[-1])/2;c.save();c.translate(qx,qy);c.rotate(math.radians(g('sway')));c.translate(-qx,-qy);[c.line_to(*q) for q in cr(P)];paint(c,tint);c.restore()
    A=tips(lerp(th,NEAR));B=tips(np.array(FAR0)*[1-.25*min(th,60)/45,1])
    if oA>.01:A=even(A)*(1-oA)+openw(-1,g('degA',-10))*oA
    if oB>.01:B=even(B)*(1-oB)+openw(1,g('degB',-10))*oB
    [c.line_to(*q) for q in B];paint(c,tint)
    if oA>.15:[c.line_to(*q) for q in A];paint(c,tint)
    body_path(c,h);paint(c,tint,False);b=lerp(th,BELLY);c.save();body_path(c,h);c.clip();c.translate(b[0],b[1]);c.rotate(math.radians(b[4]));c.scale(b[2],b[3]);c.arc(0,0,1,0,7);col(c,st.get('belly',CREAM));c.fill();c.restore()
    E=[];e=lerp(tf,EYE1);E.append((1,fs*e[0],e[1]+pit,e[2]));e=lerp(tf,EYE2[1],EYE2[0])
    if tf<72:E.append((-1,fs*e[0],e[1]+pit,e[2]))
    sy=g('sym')
    if sy:E=[(n,ex-10*sy*fs,ey,er) for n,ex,ey,er in E]
    if g('cheek')>.02:
        ck=g('cheek');c.save();body_path(c,h);c.clip()
        for n,ex,ey,er in E:c.save();c.translate(ex-50*n*fs,ey+48);c.scale(36*ck,25*ck);c.arc(0,0,1,0,7);c.restore();col(c,(250,150,158) if not st else (250,178,176));c.fill()
        c.restore()
    body_path(c,h);paint(c)
    if oA<=.15:[c.line_to(*q) for q in A];paint(c,tint)
    lid=g('lid',1)
    for n,ex,ey,er in E:
        q=er/18.5;o_=-n*fs
        if g('eyes')=='shut' or (g('eyes')=='peek' and n==g('peek',1)):
            c.move_to(ex-24*q,ey-3);c.curve_to(ex-16*q,ey+15,ex+16*q,ey+15,ex+24*q,ey-3);c.set_source_rgb(0,0,0);c.set_line_width(LW*12);c.stroke()
            if st.get('lash'):c.move_to(ex+o_*19*q,ey+5);c.line_to(ex+o_*33*q,ey+13);c.set_line_width(LW*9);c.stroke()
        else:
            c.save();c.translate(ex,ey);c.scale(er*(1 if lid>.3 else 1.35),max(20*lid,6));c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(0,0,0);c.fill()
            if st.get('lash') and er>9 and lid>.4:c.move_to(ex+o_*14*q,ey-3);c.curve_to(ex+o_*22*q,ey-3,ex+o_*28*q,ey-5,ex+o_*32*q,ey-10);c.set_line_width(LW*9);c.stroke()
    [c.line_to(*q) for q in (lerp(tf,BEAK)-[16*sy,0])*[fs,1]+[0,pit*1.1]];c.close_path();paint(c,BEAKC)
    b,m1,t1,m2,t2=lerp(th,HAIR)
    if st.get('deco'):
        n=1-.3*math.sin(math.radians(th));c.translate(0,240);c.rotate(math.radians(-5+g('hair')*.4));c.scale(n,1)
        for q in(-1,1):c.move_to(0,0);c.curve_to(q*16,-26,q*50,-40,q*58,-26);c.curve_to(q*64,-10,q*64,12,q*56,22);c.curve_to(q*46,32,q*16,18,0,0);c.close_path();paint(c,PINK,True,12)
        c.scale(1/n,1);c.arc(0,-1,11,0,7);paint(c,PINK,True,11)
    else:
        for m_,t_,w in((m1,t1,13.5),(m2,t2,11.5)):c.move_to(*b);c.curve_to(*b,m_[0]-g('hair')*.4,m_[1],t_[0]-g('hair'),t_[1]);c.set_source_rgb(0,0,0);c.set_line_width(LW*w);c.stroke()
    if 'shade' in p:shades(c,E,fs,p['shade'],g('crook'),pit,h)
    c.restore()
