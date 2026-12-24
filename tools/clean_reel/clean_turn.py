"""뱁뱁이 회전 뼈대(128방향 이상). 공식 8방향 그림에서 잰 부위 좌표를 각도별 기준점으로 두고 사이 각도를 이어서 그린다.
yaw: 0 앞 → 90 화면 오른쪽 → 180 뒤. 음수면 왼쪽(좌우 반전). 아무 각도나 된다."""
from clean_motion import *
A5=(0,45,90,135,180)
from scipy.interpolate import PchipInterpolator
_L={}
def lerp(th,ang,val):
    """각도별 기준값 사이를 꺾임 없이 잇는다(64방향 이상). val은 숫자나 좌표 목록"""
    k=id(val)
    if k not in _L:_L[k]=(PchipInterpolator(ang,np.asarray(val,float),axis=0),val)
    return _L[k][0](max(ang[0],min(ang[-1],th)))
def snap(yaw,n=128):
    """가장 가까운 n방향(128이면 2.8125도 단위). 안 쓰면 각도가 끊김 없이 이어진다"""
    return round(yaw*n/360)*360/n
def sym_of(yaw,w=8):
    """정면을 지날 때만 1이 되는 값(w도 밖에서는 0). bird16(sym=…)"""
    k=max(0,1-abs(yaw)/w);return k*k*(3-2*k)
def dir64(yaw):return snap(yaw,64)
# 좌표는 모두 (몸 중심에서 x, 1024 그림의 y)
HALF=(236,230,228,227,240)
PROF=[(246,0),(247,.12),(251,.25),(259,.38),(270,.49),(294,.645),(318,.755),(342,.835),(366,.9),(390,.945),(414,.977),(438,.995),(474,1),(510,.998),(534,.975),(558,.945),(582,.89),(606,.82),(630,.73),(654,.6),(678,.39),(690,.15),(692,0)]
NEAR=[[(-230,470),(-270,530),(-266,563),(-229,549),(-209,588),(-180,565),(-170,514)],
      [(-215,458),(-257,530),(-240,570),(-214,557),(-178,600),(-124,550),(-120,507)],
      [(-72,483),(-117,535),(-97,553),(-74,548),(-64,590),(13,545),(25,492)],
      [(150,505),(142,552),(160,580),(182,566),(208,602),(256,552),(222,468)],
      [(202,528),(192,570),(216,600),(236,560),(258,586),(280,550),(236,458)]]
FAR0=[(200,470),(236,476),(268,548),(255,588),(238,596),(200,590)]
TAIL5=[[(-221,608),(-335,597),(-394,604),(-414,617),(-378,633),(-402,653),(-396,661),(-309,658),(-193,644)],
       [(-220,597),(-343,587),(-410,592),(-427,608),(-385,628),(-412,647),(-370,659),(-290,653),(-197,633)],
       [(-197,598),(-347,584),(-400,590),(-418,605),(-382,622),(-410,645),(-362,655),(-270,648),(-170,634)],
       [(-122,642),(-258,634),(-312,642),(-328,660),(-290,680),(-314,704),(-238,704),(-170,688),(-102,656)],
       [(-30,642),(-37,700),(-38,740),(-22,770),(-2,746),(20,770),(37,740),(36,700),(26,646)]]
BEAK5=[[(-17,444),(16,428),(48,447),(18,461)],[(89,448),(115,427),(146,446),(119,464)],[(204,453),(226,432),(257,453),(226,473)],[(196,415),(224,394),(250,415),(222,436)],[(-20,430),(0,410),(20,430),(0,450)]]
HAIR5=[[(-2,250),(-14,207),(-45,182),(-30,228),(-64,206)],[(-9,247),(-22,202),(-65,176),(-35,222),(-84,204)],[(-1,250),(-18,207),(-58,181),(-32,224),(-78,205)],[(0,252),(-12,205),(-48,178),(-28,222),(-66,202)],[(20,250),(14,202),(-10,174),(0,222),(-36,196)]]
BELLY5=((0,45,90,125),[(-1,588,166,99,0),(93,592,146,94,-16),(212,652,186,140,-38),(430,660,190,140,-38)])
EYE1=((0,45,90,135,152),[(-74,402,17.5),(26,404,20),(142,412,18.5),(192,400,10),(216,400,0)])
EYE2=((0,45,66,76),[(94,402,17.5),(154,393,17),(203,395,8),(216,396,0)])
LEGA=((0,45,90,135,180),(-77,-84,-37,70,82));LEGB=((0,45,90,135,180),(77,70,18,-72,-82))
TOEA=[[(-53,13),(-32,29),(0,32),(8,-6)],[(4,42),(30,34),(43,18),(-19,-3)],[(27,31),(44,17),(47,0),(-24,5)],[(42,22),(48,5),(35,-11),(-15,18)],[(28,-8),(0,-14),(-28,-8),(0,30)]]
TOEB=[[(0,32),(32,29),(53,13),(-8,-6)]]+TOEA[1:]
CHEEK=(251,176,182)
def cr(P,closed=False,n=8):
    """점들을 지나는 부드러운 곡선"""
    Q=[P[-1]]+P+[P[0],P[1]] if closed else [P[0]]+P+[P[-1]]
    o=[]
    for i in range(1,len(Q)-2):
        a,b,d,e=Q[i-1:i+3]
        for k in range(n):
            t=k/n;o.append(tuple(.5*(2*b[j]+(d[j]-a[j])*t+(2*a[j]-5*b[j]+4*d[j]-e[j])*t*t+(3*b[j]-a[j]-3*d[j]+e[j])*t**3) for j in(0,1)))
    return o+[Q[-2]]
def col(c,k):c.set_source_rgb(*[v/255 for v in k])
def body_path(c,h,dx=0):
    P=[(h*w,y) for y,w in PROF];Q=P+[(-x,y) for x,y in P[-2:0:-1]]
    for q in cr(Q,True,8):c.line_to(*q)
    c.close_path()
def curve(c,P):
    for q in cr([tuple(p) for p in P],False,8):c.line_to(*q)
HKN=(0,.2,.42,.64,.84,1.)                                                  # 모자 마디: 테두리, 밑동, 중간, 접힌 곳, 끝, 방울
_PY,_PW=[np.array(v,float) for v in zip(*PROF)]
def hat(c,yaw,tip,lift=0,tilt=9,h=234,y0=316):
    """입체 산타모자. yaw=머리 방향, tip=모자 끝이 넘어간 방향(둘 다 화면 기준 각도: 0 카메라 쪽, 90 화면 오른쪽, 180 뒤), lift=끝이 들리는 정도 0~1(음수면 눌림)
    tip·lift에 마디 다섯 개 값을 주면 마디마다 따로 휘어 천이 채찍처럼 따라온다(hat_chain)
    테두리는 머리 윤곽(PROF)을 그대로 감는다: 높이마다 머리 폭을 읽어 양 끝이 항상 머리 가장자리에 닿고, 천의 밑폭도 거기에 맞춘다. h=그 방향의 몸 폭, y0=눌러쓴 높이
    테두리는 머리를 두르는 고리라 뒤로 젖혀 쓴 기울기가 방향에 따라 바뀌고, 방울은 몸통 앞·뒤로 돌아간다. 카메라가 모자보다 아래라서 뒤쪽일수록 화면에서 조금 내려간다"""
    Y=math.radians(yaw);tn=math.tan(math.radians(tilt));K=.12
    al=np.linspace(-math.pi/2,math.pi/2,33);R=np.full(33,h*.74)                  # al=화면 기준. 얼굴 쪽이 높다
    for _ in range(12):yt=y0-tn*R*np.cos(al-Y);R=.5*R+.5*(h*np.interp(yt,_PY[:12],_PW[:12])+1)
    bx=R*np.sin(al);by=yt-R*np.cos(al)*K;X0=(bx[0]+bx[-1])/2;Z0=(by[0]+by[-1])/2;hw=math.hypot(bx[-1]-bx[0],by[-1]-by[0])/2
    u=np.linspace(0,1,64);kn=HKN;tip,lf=[np.broadcast_to(np.asarray(v,float),(5,)) for v in(tip,lift)]
    sp=lambda v:PchipInterpolator(kn,v)(u)
    A=np.radians(sp((tip[0],*tip)));ro=sp((0,4,40,122,196,232));ht=sp((0,82,150+6*lf[1],176-6*lf[2]+10*min(0,lf[2]),150+44*lf[3],112+84*lf[4]));wd=sp((hw-4,hw*.74,82,49,28,18))
    dr=np.diff(ro,prepend=0);bk=ht*tn;dp=np.cumsum(dr*np.cos(A))-bk*math.cos(Y);X=X0+np.cumsum(dr*np.sin(A))-bk*math.sin(Y);Z=Z0-6-ht-dp*.17
    T=np.stack([np.gradient(X),np.gradient(Z)],1);T/=np.maximum(1e-6,np.hypot(*T.T))[:,None];fl=np.interp(u,(0,.25,.5,.7),(.16,.4,.85,1))
    def discs(a,b,g,k):
        col(c,k)
        for n in range(a,b):c.save();c.translate(X[n],Z[n]);c.rotate(math.atan2(T[n,1],T[n,0]));c.scale(wd[n]*fl[n]+g,wd[n]+g);c.arc(0,0,1,0,7);c.restore();c.fill()
    RED=(214,48,56);cut=31;front=dp[-1]>0
    def ball():c.arc(X[-1],Z[-1]+4,37,0,7);paint(c,(255,255,255))
    def part(b):discs(0,b,6.5,(0,0,0));discs(0,b,-6.5,RED)                    # 0~b 마디까지 한 덩어리 실루엣
    def hide():c.arc(X[-1],Z[-1]+4,45,0,7);c.clip();c.push_group();part(cut+3);c.pop_group_to_source();c.paint()      # 한 번에 덮어야 경계에 옅은 고리가 안 생긴다. 방울이 모자 몸통 뒤로 들어간 부분만 다시 덮는다
    def cloth(*F):
        """천은 테두리 위로만 보인다"""
        c.save();c.move_to(-700,-500);c.line_to(-700,by[0])
        for q in zip(bx,by):c.line_to(*q)
        c.line_to(700,by[-1]);c.line_to(700,-500);c.close_path();c.clip()
        for f in F:f()
        c.restore()
    def brim():
        for w,k in((66,(0,0,0)),(42,(255,255,255))):
            for q in zip(bx,by):c.line_to(*q)
            c.set_line_width(w);col(c,k);c.stroke()
    cloth(lambda:part(64))
    if front:brim();ball()
    else:ball();cloth(hide);brim()
def hat_chain(yaw,sec,high=None,ahead=150,fps=480):
    """모자를 다섯 마디 용수철 사슬로 계산한다. 앞 마디를 다음 마디가 늦게 따라가고, 빨리 돌면 바깥으로 들리고, 몸이 위아래로 움직이면 끝이 반대로 출렁인다
    yaw(t)=머리 각도(이어지는 값), high(t)=머리 높이(1024 그림 단위). t→(마디 방향 5개, 마디 들림 5개). bird16(santa=…)에 그대로 준다"""
    n=int(sec*fps)+2;dt=1/fps;W_=np.array((46,38,32,27,24.));Z_=np.array((.62,.50,.42,.36,.33));LIM=np.array((10,17,24,26,22.));Vw=np.array((26,22,19,17,16.));G=np.array((0,.10,.35,.75,1.))
    y0=yaw(0)+ahead;a=np.full(5,y0);v=np.zeros(5);l=np.zeros(5);lv=np.zeros(5);A=[];L=[];H=[high(i*dt) if high else 0 for i in range(n)]
    for i in range(n):
        pa=np.concatenate([[yaw(i*dt)+ahead],a[:-1]]);v+=(W_*W_*(pa-a)-2*Z_*W_*v)*dt;a=a+v*dt
        q=yaw(i*dt)+ahead
        for k in range(5):
            d=a[k]-q
            if abs(d)>LIM[k]:                                                  # 천이 꼬이지 않게 앞 마디에서 너무 벗어나지 못한다(부드럽게 막음)
                e_=LIM[k]+(abs(d)-LIM[k])*.35;a[k]=q+math.copysign(min(e_,LIM[k]*1.5),d)
            q=a[k]
        hv=(H[min(n-1,i+4)]-H[max(0,i-4)])/(8*dt);goal=G*np.clip(np.abs(v)/900,0,.9)-G*np.clip(hv/1100,-.7,.7)
        lv+=(Vw*Vw*(goal-l)-2*.38*Vw*lv)*dt;l=l+lv*dt;A.append(a.copy());L.append(np.clip(l,-.55,1.15))
    A,L=np.array(A),np.array(L)
    def f(t):
        x=min(max(t*fps,0),n-2);i=int(x);k=x-i;return A[i]*(1-k)+A[i+1]*k,L[i]*(1-k)+L[i+1]*k
    return f
def bird16(c,x,y,yaw=0,walk=None,scale=.53,up=0,sq=1,rot=0,lid=1,eye=0,flap=0,sway=0,wide=None,swing=30,look=0,eyey=0,hair=None,gait=1,kick=None,lift=True,pitch=0,arms=None,hold=None,tw=1,feet=None,rise=0,front=False,wings=None,eyes=None,blush=0,near=1,brow=None,cheek=0,glasses=False,santa=None,sym=0):
    """walk=걸음 위상(None이면 서 있음, 1에 두 걸음). up=뛴 높이, sq=납작한 정도, rot=기울기, lid=눈 뜬 정도,
    eye=눈동자 옆으로, flap=날개 들린 정도(0~1), sway=꼬리 각도(+면 위로), hair=머리털 쏠림(+면 뒤로)
    look=얼굴만 먼저 도는 각도, eyey=눈동자 위아래(-면 위), gait=걸음 세기 0~1, kick=공중에서 발 버둥 위상, lift=쓰러질 때 바닥 보정
    pitch=고개 위아래(-면 올려다봄), arms=dict(n=(x,y), f=(x,y)) 가까운·먼 날개를 뻗을 곳(몸 중심 기준 x, 1024 그림 y)
    hold=함수(c): 날개와 몸 사이에 들고 있는 물건을 같은 좌표로 그린다, tw=꼬리 드러난 정도(정면을 지나 반대로 돌 때 0)
    feet=dict(a=(x,y,발목 꺾임,발 각도), b=…) 땅을 딛은 발. clean_moves.steps()가 계산한다. 없으면 예전처럼 몸에 붙은 다리. rise=까치발로 몸을 든 높이
    wings=(뒤에 그릴 함수, 앞에 그릴 함수) 비행용 날개(clean_fly.py). 주면 접힌 날개는 그리지 않는다
    eyes='squint'(> <, 공식 ㅋㅋㅋ) / 'smile'(^ ^, 공식 신남) / 'glare'(가늘게 뜬 눈, 공식 삐짐), blush=돌아선 볼의 홍조 0~1(공식 삐짐)
    near=가까운 발(a)이 카메라 쪽으로 다가온 만큼 크게(1~2)
    brow=눈썹(보통 눈 위에만). 1 미간 찌푸림(공식 13 빡침), 0 수평, -1 당황해서 안쪽이 올라감(공식 07). None이면 없음
    cheek=정면·반측면 볼 홍조 0~1(공식 02 고마워·24 신남의 분홍 볼). 눈 바깥 아래에 붙어 같이 돈다
    glasses=동그란 검은 테 안경(INTJ 표시). 눈을 따라 돈다
    santa=(마디 방향, 마디 들림) 입체 산타모자. hat_chain()이 만들어 준다. 멈춘 그림은 (yaw+150, 0). 머리털 두 가닥은 모자 속으로
    sym=정면 얼굴의 좌우 치우침을 없앤 정도 0~1. 공식 정면 그림은 눈·부리가 한쪽으로 조금 치우쳐 있어, 정면을 지나 반대로 돌 때 한 장 만에 건너뛴다. 지나는 동안만 sym_of(yaw)를 준다"""
    yaw=(yaw+180)%360-180
    if yaw==-180:yaw=180
    th=abs(yaw);r=math.radians(th);vx,vy=math.sin(r),math.cos(r)*.5
    a=(walk or 0)*2*math.pi;W_=walk is not None;bob=abs(math.sin(a))*14*gait if W_ else 0;swing*=gait
    roll=(4.5*math.sin(a)*(1-.35*vx)+3.5*vx)*gait if W_ else 0
    tf=th+(look if yaw>=0 else -look);fs=1 if tf>=0 else -1;tf=min(180,abs(tf));rf=math.radians(tf);arms=arms or {}
    if hair is None:
        if W_:sway+=5*math.sin(a-.9)
        hair=sway*1.3
    c.save();c.translate(x,y-up)
    if yaw<0:c.scale(-1,1);rot=-rot;eye=-eye
    if lift and abs(rot)>20:c.translate(0,-abs(math.sin(math.radians(rot)))*240*scale)
    if feet:
        cs,sn=math.cos(math.radians(rot)),math.sin(math.radians(rot));w_=wide or sq**-.6
        def foot(k,L,TO):
            fx,fy,tl,fyaw=feet[k];hx=lerp(th,*L);qx,qy=hx*w_*.9,693+(1-sq)*(110 if sq<1 else 20)-26*sq-rise-757
            px,py=qx*cs-qy*sn,qx*sn+qy*cs;ax,ay=fx,-35+fy;d=math.hypot(ax-px,ay-py);b=.42*math.sqrt(max(0,58**2-d*d)) if d<58 else 0;b=min(b,15)
            c.save();c.scale(scale,scale);c.move_to(px,py);mx,my=(px+ax)/2-b*vx+(1 if hx>0 else -1)*b*.35*(1-vx),(py+ay)/2;c.curve_to(mx,my,mx,my,ax,ay)
            f=abs(fyaw);s_=math.sin(math.radians(f));t_=math.radians(tl)*s_;ct,st=math.cos(t_),math.sin(t_)
            z_=near if k=='a' else 1
            for tx,ty in lerp(f,A5,TO):
                tx,ty=tx*z_,ty*z_
                ty2=ty*(max(.25,1+tl/55*(1-s_)) if tl>-60 else .25-1.35*min(1,(-60-tl)/35)*(1-s_)) if tl<0 else ty*(1-.25*tl/50*(1-s_));c.move_to(ax,ay);c.line_to(ax+tx*ct-ty2*st,ay+tx*st+ty2*ct)
            col(c,(0,0,0));c.set_line_width(13*(1+.35*(z_-1)));c.stroke();c.restore()
        foot('b',LEGB,TOEB)
        if not front:foot('a',LEGA,TOEA)
    c.save();c.rotate(math.radians(rot));c.scale(scale,scale);c.translate(0,-757)
    # 다리: 먼 쪽부터
    legs=[(lerp(th,*LEGB),lerp(th,A5,TOEB),0),(lerp(th,*LEGA),lerp(th,A5,TOEA),math.pi)]
    for hx,toes,ph in ([] if feet else legs):
        ox=oy=0
        if W_:q=(a+ph)%(2*math.pi);s=-math.cos(q) if q<math.pi else 1-2*(q-math.pi)/math.pi;ox=vx*swing*s;oy=vy*swing*s-24*gait*max(0,math.sin(q))
        if kick is not None:ox+=17*math.sin(2*math.pi*kick+ph);oy+=6
        ax,ay=hx+ox,722+oy
        c.move_to(hx,676-bob);c.line_to(ax,ay)
        for tx,ty in toes:c.move_to(ax,ay);c.line_to(ax+tx,ay+ty)
        col(c,(0,0,0));c.set_line_width(13);c.stroke()
    c.translate(0,693+(1-sq)*(110 if sq<1 else 20)-rise);c.rotate(math.radians(roll));c.scale(wide or sq**-.6,sq);c.translate(0,-693-bob)
    h=lerp(th,A5,HALF)
    def tail():
        P=lerp(th,A5,TAIL5)
        if th<124:u=45*min(1,(124-th)/24);P=np.vstack([P[0]+[u,u*.09],P,P[-1]+[u,-u*.13]])
        px,py=(P[0]+P[-1])/2;c.save();c.translate(px,py);c.rotate(math.radians(sway*.9));c.scale(max(.02,tw),1);c.translate(-px,-py);curve(c,P);paint(c,PINK);c.restore()
    def wing(P,side):
        if wings:return
        """side: 화면에서 날개가 몸의 어느 쪽인지(-1 왼쪽, 1 오른쪽). 들면 그쪽 바깥으로 돈다"""
        P=np.array(P,float)
        if len(P)==7:                               # 깃털 끝 두 개를 둥글게
            Q=[]
            for i,p in enumerate(P):
                if i in(2,4):o=p+[0,5];Q+=[o+.3*(P[i-1]-o)*[1,.5],o+.3*(P[i+1]-o)*[1,.5]]
                else:Q.append(p)
            P=np.array(Q)
        px,py=(P[0]+P[-1])/2;c.save();c.translate(px,py+10);c.rotate(math.radians(-side*(95*flap+(5*math.sin(2*a) if W_ else 0))));c.translate(-px,-py-10);curve(c,P)
        if flap>.12:c.close_path()
        paint(c,PINK);c.restore()
    def beak():
        P=(lerp(tf,A5,BEAK5)-[16*sym,0])*[fs,1]+[0,pitch*1.1]
        for q in P:c.line_to(*q)
        c.close_path();paint(c,BEAK)
    def arm(k):
        """날개를 손처럼 뻗는다: 어깨에서 넓게 나와 끝이 깃털 두 갈래"""
        S=(NEARS(th) if k=='n' else np.array([lerp(th,(0,45,90,180),(200,190,110,-200)),505.]));T=np.array(arms[k],float)
        if k=='n':S=S+[np.clip((T[0]-S[0])-150,0,170),14*np.clip((T[0]-S[0])/200,0,1)]   # 몸 앞으로 뻗을 때는 어깨도 앞으로 나온다
        d=T-S;L=max(60,np.hypot(*d));u=d/L;q=np.array([-u[1],u[0]])
        if L>225:T=S+u*225;L=225.
        P=[S-u*4+q*30,S+u*L*.5+q*47,T-u*22+q*43,T+u*4+q*24,T-u*16+q*4,T-u*4-q*20,T-u*36-q*38,S+u*L*.4-q*43,S-u*4-q*30]
        curve(c,P);paint(c,PINK)
    NEARS=lambda a:(lerp(a,A5,NEAR)[0]+lerp(a,A5,NEAR)[-1])/2+np.array([0,8.])
    def show(k,x0,x1,left,fn,*a):
        """몸 가장자리(x0)에서 안쪽(x1)으로 k만큼 드러낸다. 투명도를 쓰지 않아 비쳐 보이지 않는다"""
        if k<=0:return
        if k>=1:return fn(*a)
        e=x0+(x1-x0)*k;c.save();c.rectangle(*((-900,-200,900+e,1400) if left else (e,-200,900,1400)));c.clip();fn(*a);c.restore()
    n=lerp(th,A5,NEAR);ns=-1 if th<=100 else 1
    fz=.7+.3*min(1,max(0,(th-95)/45));far_on=fz>.85     # 뒤쪽 날개: 선 굵기보다 많이 나왔을 때부터 그린다
    far_back=np.array(NEAR[4])*[-1,1]*[fz,1];far_back[0]=far_back[1]+(far_back[0]-far_back[1])*min(1,max(.05,(th-120)/22))
    if th<124:tail()
    if 88<tf<146:beak()
    if wings and wings[0]:wings[0](c)
    if 'f' in arms and th>=30:arm('f')
    if th<=60 and 'f' not in arms:wing(np.array(FAR0)*[1-.25*(th/45),1],1)
    mid=60<th<125
    if flap>.12 and not mid and 'n' not in arms:wing(n,ns)
    if flap>.12 and far_on:wing(far_back,-1)
    body_path(c,h);paint(c,PINK,False)
    if th<125:
        bx,by,rx,ry,ro=lerp(th,*BELLY5);c.save();body_path(c,h);c.clip();c.translate(bx,by+pitch*.4);c.rotate(math.radians(ro));c.scale(rx,ry);c.arc(0,0,1,0,7);col(c,CREAM);c.fill();c.restore()
    body_path(c,h);paint(c)
    if flap<=.12 and far_on:wing(far_back,-1)
    if (flap<=.12 or mid) and 'n' not in arms:wing(n,ns)
    show((th-94)/36,-225,-60,True,tail)
    if blush>0 and tf>70:
        c.save();body_path(c,h);c.clip();c.translate(fs*float(lerp(tf,(70,100,140),(160,172,176))),478+pitch);c.scale(40*blush,36*blush);c.arc(0,0,1,0,7);c.restore();col(c,(240,137,134));c.fill();body_path(c,h);paint(c)
    if cheek>.02:
        for n_,E_ in enumerate((EYE1,EYE2)):
            if tf<E_[0][-1]:
                ex,ey,er=lerp(tf,*E_)
                if er<4:continue
                q=min(1.05,er/18.5);k_=(1 if n_==0 else -1)*fs*q;c.save();body_path(c,h);c.clip();c.translate(fs*ex-46*k_,ey+pitch+43);c.scale(33*max(.35,q)*cheek,24*cheek);c.arc(0,0,1,0,7);col(c,CHEEK);c.fill();c.restore()
        body_path(c,h);paint(c)
        if (flap<=.12 or mid) and 'n' not in arms:wing(n,ns)
    for n_,E_ in enumerate((EYE1,EYE2)):
        if tf<E_[0][-1]:
            ex,ey,er=lerp(tf,*E_);ex-=10*sym
            if er<4:continue
            if eyes and n_==1 and er<11:continue
            if eyes in('squint','smile'):
                X_,Y_=fs*ex,ey+pitch;q=er/19;s_=(1 if n_==0 else -1)*fs
                if eyes=='squint':c.move_to(X_-28*s_*q,Y_-20);c.line_to(X_+26*s_*q,Y_+2);c.line_to(X_-28*s_*q,Y_+22)
                else:c.move_to(X_-28*q,Y_+12);c.curve_to(X_-22*q,Y_-24,X_+22*q,Y_-24,X_+28*q,Y_+12)
                col(c,(0,0,0));c.set_line_width(13);c.stroke();continue
            if eyes=='glare':
                X_,Y_=fs*min(ex,150),ey+pitch;c.save();c.rectangle(X_-60,Y_+1,120,60);c.clip();c.translate(X_,Y_);c.scale(max(er,13),20);c.arc(0,0,1,0,7);c.restore();col(c,(0,0,0));c.fill();c.move_to(X_-34*fs,Y_-11);c.line_to(X_+24*fs,Y_+6);c.set_line_width(12);c.stroke();continue
            if brow is not None:
                X_,Y_=fs*ex,ey+pitch;q=min(1.1,er/18.5);k_=(1 if n_==0 else -1)*fs*q;u_=max(0,brow);v_=max(0,-brow)
                bo=(X_-16*k_,Y_-31+3*(1-u_)+10*v_);bi=(X_+25*k_,Y_-9-19*(1-u_)-12*v_)      # 바깥 끝, 안쪽 끝(13번 그림에서 잰 값)
                c.save();e_=(bi[0]-bo[0])*3,(bi[1]-bo[1])*3;c.move_to(bo[0]-e_[0],bo[1]-e_[1]);c.line_to(bi[0]+e_[0],bi[1]+e_[1]);c.line_to(bi[0]+e_[0],Y_+200);c.line_to(bo[0]-e_[0],Y_+200);c.close_path();c.clip()
            c.save();c.translate(fs*ex+eye*max(.25,math.cos(rf)),ey+eyey+pitch);c.scale(er*(1 if lid>.3 else 1.2),max(min(20,er*1.9)*lid,5));c.arc(0,0,1,0,7);c.restore();col(c,(0,0,0));c.fill()
            if brow is not None:c.restore();c.save();body_path(c,h);c.clip();c.move_to(*bo);c.line_to(*bi);c.set_line_width(12.5*max(.6,min(1,q)));c.stroke();c.restore()
    if glasses:
        L_=[]
        for n_,E_ in enumerate((EYE1,EYE2)):
            if tf<E_[0][-1]:
                ex,ey,er=lerp(tf,*E_)
                if er>=6:L_.append((fs*ex,ey+pitch+2,min(1.04,er/18.5),n_))
        c.set_line_width(11);col(c,(0,0,0))
        if L_:
            gx,gy,gq,_=L_[0];sg=-fs;c.move_to(gx+sg*47*gq,gy-4);c.line_to(sg*h*float(np.interp(tf,(0,14,45,65,100),(.92,.90,.62,.32,-.1))),gy-12) if tf<100 else None;c.stroke()      # 가까운 쪽 다리
        if len(L_)==2:
            (ax_,ay_,aq,_),(bx_,by_,bq,_)=L_;c.move_to(ax_+fs*47*aq,ay_-8);c.curve_to(ax_+fs*47*aq+fs*6,ay_-18,bx_-fs*47*bq-fs*6,by_-18,bx_-fs*47*bq,by_-8);c.stroke()
            if bx_*fs+47*bq<h*.90:c.move_to(bx_+fs*47*bq,by_-4);c.line_to(fs*h*.90,by_-12);c.stroke()
        for gx,gy,gq,_ in L_:
            c.save();c.translate(gx,gy);c.scale(47*gq,47);c.arc(0,0,1,0,7);c.restore();c.set_line_width(12);col(c,(0,0,0));c.stroke()
            if gq>.6:c.move_to(gx+12*gq,gy-30);c.line_to(gx+27*gq,gy-15);c.set_line_width(7);col(c,(255,255,255));c.stroke()
    if fs>0:show((104-tf)/10,236,190,False,beak)
    elif tf<104:beak()
    if 'f' in arms and th<30:arm('f')
    if wings and wings[1]:wings[1](c)
    if hold:c.save();hold(c);c.restore()
    if 'n' in arms:arm('n')
    b,m1,t1,m2,t2=lerp(th,A5,HAIR5)*[1-sym,1];k=hair
    if santa is not None:
        g_=-1 if yaw<0 else 1;c.save();c.scale(g_,1);hat(c,yaw+look*.5,*santa,tilt=9-pitch*.25,h=h);c.restore()      # 좌우 반전을 풀고 화면 기준으로 그린다
    for m,t_,w in () if santa is not None else((m1,t1,13.5),(m2,t2,11.5)):
        c.move_to(*b);c.curve_to(*b,m[0]-k*.4,m[1],t_[0]-k,t_[1]);col(c,(0,0,0));c.set_line_width(w);c.stroke()
    c.restore()
    if feet and front:foot('a',LEGA,TOEA)     # 머리 긁기처럼 발이 몸 앞으로 올라올 때
    c.restore()
def stride(dist,sec,scale=.53):
    """발이 미끄러지지 않는 걸음. dist px를 sec초에 갈 때 (초당 걸음 위상, 보폭)을 준다
    r,sw=stride(…); bird16(…, walk=r*(t-시작), swing=sw)"""
    n=max(1,round(dist/(4*57*scale)));return n/sec,dist/(4*scale*n)
def springs(pose,sec,fps=120):
    """꼬리·머리털을 용수철로 계산한다. pose(t)→(x, y(위가 작음), 몸 각도). 돌려주는 함수는 t→dict(sway,hair)"""
    n=int(sec*fps)+2;dt=1/fps;P=[pose(i*dt) for i in range(n)];S=[];st=[0,0,0,0]
    for i in range(n):
        a,b=P[max(0,i-1)],P[i];vx,vy=(b[0]-a[0])/dt,(b[1]-a[1])/dt;dyaw=(b[2]-a[2])/dt;f=1 if b[2]>=0 else -1
        goal=(max(-38,min(38,vy*.028)),max(-46,min(46,f*vx*.034+dyaw*.05+vy*.012)))
        for k,(w,z) in enumerate(((19,.26),(25,.2))):
            acc=w*w*(goal[k]-st[k*2])-2*z*w*st[k*2+1];st[k*2+1]+=acc*dt;st[k*2]+=st[k*2+1]*dt
        S.append((st[0],st[2]))
    return lambda t:dict(zip(('sway','hair'),S[min(n-1,max(0,round(t*fps)))]))
if __name__=='__main__':
    S=Image.new('RGB',(5*400,2*400+260),'white')
    for i,(n,th) in enumerate((('front',0),('front34_right',45),('side_right',90),('back34_right',135),('back',180))):
        off=Image.open(f'dir_{n}.png').convert('RGB');cx={0:491,45:575,90:562,135:530,180:504}[th]
        if th==0:off=off.transpose(Image.FLIP_LEFT_RIGHT);cx=1023-491
        s,c=new();bird16(c,512,757,th,scale=1);a=pil(s);m=Image.new('RGB',(W,H),'white');m.paste(a,(0,0),a)
        S.paste(off.crop((cx-450,120,cx+450,820)).resize((400,311)),(i*400,0));S.paste(m.crop((62,120,962,820)).resize((400,311)),(i*400,330))
    s,c=new()
    for i in range(9):bird16(c,118+i*105,200,i*22.5,scale=.12)
    a=pil(s).crop((0,0,1080,240)).resize((2000,444));S.paste(a,(0,650),a);S.save('t.png')
