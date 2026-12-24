"""흥! 춤. python3 clean_hmph.py [video] → hmph.mp4. 32 문서 참고
한 묶음(4박자)을 자세 20개로 나누고 그 사이를 끊김 없이 잇는다. 고개가 먼저, 몸이 따라가고, 날개와 꼬리가 늦게 따라온다.
날개는 길이가 변하지 않는다. 어깨를 축으로 돌기만 한다(사용자 2026-12-24: 날개가 늘어나는 건 거부감). 표정은 처음부터 끝까지 그대로."""
from clean_trend import *
from clean_trend import _sf
from clean_fly import OFF_W
import wave
from scipy.signal import lfilter
from scipy.interpolate import PchipInterpolator
SC=.86;GX,GY=540,1360;BT=60/122;BAR=4*BT;T0=6*BT;NB=4;SEC=round(T0+(NB+.5)*BAR,2)
TURN=.63                                                                  # 한 묶음 안에서 '흥!'이 나오는 때(0~1)
CHN=('x','up','sq','rot','yaw','look','pitch','fx','fy','tl','near','deg','fold')
# 때      x  뜸  눌림 기울  몸방향 고개 턱   찬발(앞뒤,위아래,발목) 크기 날개각(68=접음, 0=옆, -면 위) 오므림
BARS=[
(.000,  0, 0, .960,  0, -12,  0,  0,   0,   0,   0, 1.00,  30, .10),   # 디딤, 날개 벌림
(.050, -7, 0,1.000, -2, -12,  0,  0,  -3, -12,  14, 1.00,  24, .05),   # 무게를 한쪽 발로
(.100,-14, 0,1.020, -5, -13, -3,  0, -10, -38,  36, 1.00,  14, .00),   # 발을 뒤로 든다
(.150,-16, 0,1.015, -6, -13, -4,  2, -14, -52,  46, 1.00,  10, .00),   # 뒤에서 잠깐 머묾
(.195,-16, 0, .985, -5, -12,  0,  3,   6, -22,  10, 1.10,  16, .00),   # 앞으로 쓸어 옴
(.235,-15, 0,1.010, -8, -11,  3, -3,  46, -70, -50, 1.55,   2, .00),   # 차올리는 중
(.270,-14, 0,1.035,-12, -11,  4, -7,  66,-108, -95, 1.95, -14, .00),   # 뻥
(.305,-14, 0,1.030,-11, -11,  4, -6,  64,-102, -93, 1.90, -12, .00),   # 뻗은 채 머묾
(.345,-13, 0,1.000, -7, -12,  2,  0,  34, -58, -52, 1.40,   4, .00),   # 거둔다
(.390,-10, 0, .965, -3, -12,  0,  4,   4,  -4,  -8, 1.00,  18, .00),   # 발끝 톡
(.435,-12, 0,1.000, -4, -12,  0,  1,  -6, -32,  28, 1.00,  14, .00),   # 다시 뒤로
(.480,-14, 0,1.015, -5, -10,  2,  0, -14, -52,  46, 1.00,  12, .00),   # 까딱
(.525,-11, 0, .955, -2,  -4,  4,  4, -20, -30,  28, 1.00,  26, .15),   # 반대로 살짝 감으며 웅크림(준비)
(.565, -4, 5, .985,  2, -16,-26,  0, -18,  -8,   8, 1.00,  44, .50),   # 고개가 먼저 돈다
(.605,  4,13,1.025,  4, -46,-30, -5,  -8,   0,   0, 1.00,  58, .85),   # 살짝 떠서 몸이 따라 돈다
(.645, 10, 9,1.015,  4, -80,-20, -9,   0,   0,   0, 1.00,  68,1.00),   # 지나가는 중
(.685, 13, 0, .955,  3,-105, -6,-13,   0,   0,   0, 1.00,  68,1.00),   # 착지하며 눌림
(.730, 12, 0,1.012,  3,-112,  0,-16,   0,   0,   0, 1.00,  68,1.00),   # 턱을 들며 살짝 지나침
(.775, 11, 0,1.000,  3,-109,  0,-14,   0,   0,   0, 1.00,  68,1.00),   # 자리 잡고
(.845, 11, 0,1.004,  3,-109,  0,-14,   0,   0,   0, 1.00,  68,1.00),   # 새침하게 버팀
(.885,  9, 0, .970,  2,-102, 20, -8,   0,   0,   0, 1.00,  68,1.00),   # 고개가 먼저 돌아옴
(.925,  6, 7,1.015,  0, -70, 24, -3,   0,   0,   0, 1.00,  64, .95),
(.965,  2, 6,1.012, -1, -34, 12,  0,   0,   0,   0, 1.00,  48, .50)]
# 마지막 묶음의 끝: 왼쪽 흥! → 앞을 지나 반대로 크게 돌아 오른쪽 흥! 하고 멈춤(사용자 2026-12-24: 마지막에는 좌우 번갈아서 흥흥)
_=(0,0,0,1.,68,1.)
# 두 '흥' 사이는 딱 한 박자. 첫 흥은 짧게 찍고 튕기듯 넘어간다(사용자: 좌우 흥흥은 템포가 더 빨라야)
LAST=[r for r in BARS if r[0]<.70]+[
(.722, 12, 0,1.010,  3,-111,  0,-15)+_,(.750, 11, 0, .985,  3,-108, 10,-12)+_,(.778,  9, 0, .952,  3,-100, 28, -7)+_,(.808,  5, 7,1.000,  2, -62, 34, -3)+_,(.838,  0,14,1.024,  0,  -8, 30,  0)+_,
(.868, -6,12,1.020, -2,  48, 20, -4)+_,(.897,-11, 3, .985, -3,  90,  8,-10)+_,(.922,-13, 0, .948, -3, 107,  2,-14)+_,(.958,-12, 0,1.015, -3, 113,  0,-18)+_,(1.00,-11, 0,1.000, -3, 109,  0,-14)+_,(1.2,-11, 0,1.004, -3, 109,  0,-14)+_,(3.0,-11, 0,1.0, -3, 109,  0,-14)+_]
# 시작(박자 단위): 볼 매만지기 → 날개 내려 벌리기 → 좌우로 흔들흔들
INTRO=[
(0.00,0,0,1.0, 0,-12,0,0,0,0,0,1, 68,1.0),(0.80,0,0,1.0, 0,-12,0,0,0,0,0,1, 68,1.0),
(1.05,0,0,.970,0,-12,0,4,0,0,0,1, 50,.55),(1.30,0,0,1.01,0,-12,0,3,0,0,0,1,-20,.10),(1.55,0,0,.985,0,-12,0,8,0,0,0,1,-66,.05),(1.75,0,0,.975,0,-12,0,10,0,0,0,1,-82,.05),
(2.00,0,0,.985,2,-12,-3,9,0,0,0,1,-74,.05),(2.25,0,0,.972,2.5,-12,-3,10,0,0,0,1,-86,.05),(2.50,0,0,.985,-2,-12,3,9,0,0,0,1,-74,.05),(2.75,0,0,.972,-2.5,-12,3,10,0,0,0,1,-86,.05),
(3.00,0,0,1.0, 0,-12,0,4,0,0,0,1,-78,.05),(3.25,0,0,1.02,0,-12,0,-3,0,0,0,1,-22,.0),(3.50,0,0,.970,0,-12,0,1,0,0,0,1, 26,.05),(3.75,0,0,1.0,0,-12,0,0,0,0,0,1, 30,.10),
(4.00,-7,0,.975,-5,-12,-3,0,0,0,0,1, 28,.10),(4.50,0,0,1.01,0,-12,0,0,0,0,0,1, 24,.05),(5.00,7,0,.975,5,-12,3,0,0,0,0,1, 28,.10),(5.50,0,0,1.01,0,-12,0,0,0,0,0,1, 24,.05),(6.00,0,0,.960,0,-12,0,0,0,0,0,1, 30,.10)]
def _curves():
    """자세표를 이어 붙여 채널마다 하나의 매끄러운 곡선으로 만든다"""
    R=[(r[0]*BT,)+tuple(r[1:]) for r in INTRO[:-1]]
    for n in range(NB):R+=[(T0+(n+r[0])*BAR,)+tuple(r[1:]) for r in(LAST if n==NB-1 else BARS)]
    R=np.array(R,float);return {k:PchipInterpolator(R[:,0],R[:,i+1],extrapolate=True) for i,k in enumerate(CHN)}
CV=_curves()
LAG=dict(look=-.02,pitch=.01,deg=.035,fold=.03,rot=.015)                     # 부위마다 조금씩 다른 때에 움직인다
def val(k,t):return float(CV[k](min(max(t-LAG.get(k,0),0),SEC+.5)))
def _even(P,n=44):
    """선을 같은 간격의 점 n개로 바꾼다. 모양이 다른 두 날개를 점끼리 이어 변하게 하려고"""
    Q=np.array(cr([tuple(p) for p in P],False,8));s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];u=np.linspace(0,s[-1],n);return np.c_[np.interp(u,s,Q[:,0]),np.interp(u,s,Q[:,1])]
def _open(x,y,deg,sx,bend,fold):
    """펼친 날개(공식 모양)를 어깨에서 deg만큼 돌린 점들. 길이는 그대로"""
    P=[]
    for px,py in OFF_W:
        px*=1-.2*fold;py*=1-.16*fold*min(1,abs(px)/60);k=cl(px/130);a=math.radians(deg*(.62+.38*k)+bend*k*k);P.append((x+(px*math.cos(a)-py*math.sin(a))*sx,y+px*math.sin(a)+py*math.cos(a)))
    return _even(P)
def _shut(P):
    """접은 날개의 점들(bird16의 기본 날개와 똑같이 깃털 끝을 둥글린다)"""
    P=np.array(P,float)
    if len(P)==7:
        Q=[]
        for i,p in enumerate(P):
            if i in(2,4):o=p+[0,5];Q+=[o+.3*(P[i-1]-o)*[1,.5],o+.3*(P[i+1]-o)*[1,.5]]
            else:Q.append(p)
        P=Q
    return _even(P)
def wings2(yaw,dn,df,fold,bend):
    """길이가 고정된 날개 두 장. 접힐수록 펼친 모양에서 접은 모양으로 서서히 바뀐다(한 장 만에 툭 바뀌지 않게)"""
    th=abs(yaw);y=min(90,th);m_=sm(cl((fold-.25)/.75));I_=lambda a,b:float(np.interp(y,a,b))
    nx,ny=I_((0,45,90),(-208,-168,-22)),I_((0,45,90),(498,498,492));fx,fy=I_((0,30,60,90),(208,200,158,80)),I_((0,30,60,90),(498,496,488,480));fs=I_((0,30,65,90),(1,.9,.3,.05))   # 먼 날개는 도는 만큼 몸 뒤로 숨는다
    A=_open(nx,ny,dn,-1,bend,fold);A=A+(_shut(lerp(th,A5,NEAR))-A)*m_;B_=_open(fx,fy,df,fs,bend,fold)
    B_=B_+(_shut(np.array(FAR0)*[1-.25*(min(th,60)/45),1])-B_)*m_
    def D(c,P):[c.line_to(*q) for q in P];paint(c,PINK)
    N=lambda c:D(c,A);F_=lambda c:D(c,B_);back=th>=17 or m_>.55
    return ((F_ if back else None),(N if back else lambda c:(F_(c),N(c))))
def dance(t):
    p={k:val(k,t) for k in('x','up','sq','rot','yaw','look','pitch','near')};p['up']=max(0,p['up']);p['tw']=cl(abs(p['yaw'])/28) if t>T0+(NB-.25)*BAR else 1
    p['ft']=dict(a=(val('fx',t),val('fy',t),val('tl',t)));p['front']=val('fy',t)<-40 and val('tl',t)<-30
    d,f=val('deg',t),cl(val('fold',t));v=(val('deg',t+.012)-val('deg',t-.012))/.024
    if f<.999:s_=4*math.sin(t*2*math.pi/BT)*(1-f);p['wings']=wings2(p['yaw'],d+s_,d-s_,f,cl(-v*.03,-16,16))      # 끝은 늦게 따라온다
    return mixp(p,blinks(t,.35,T0-1.3*BT,T0+.42*BAR,T0+1.4*BAR,T0+2.76*BAR,T0+4.27*BAR))
SPR=spring_of(dance,SEC,SC)
HM=[T0+(i+TURN)*BAR for i in range(NB)]+[T0+(NB-1+TURN+.25)*BAR];HX_=[230]*NB+[850]                   # '흥!'이 뜨는 때와 자리
_w=Image.new('RGBA',(W,H));ImageDraw.Draw(_w).text((230,560),'흥!',font=F(150,'Bold'),fill=(20,20,20,255),anchor='mm');HW=_sf(_w)
def draw_d(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint();c.set_source_surface(MARK,0,0);c.paint()
    for i,h in enumerate(HM):
        e=t-h;L=(.24 if i<NB-1 else .15 if i==NB-1 else 9)*BAR;X=HX_[i]
        if 0<e<L+.1:k=key(e,(0,.4),(.07,1.18),(.13,1),(L,1),(L+.08,0));c.save();c.translate(X,560);c.rotate(math.radians(-9 if X<540 else 9));c.scale(max(k,.01),max(k,.01));c.translate(-230,-560);c.set_source_surface(HW,0,0);c.paint();c.restore()
    p=dance(t);pose_draw(c,p,GX,GY,SC,SPR(t));return s
_k=Image.new('RGBA',(W,H));ImageDraw.Draw(_k).text((40,1612),'@baepbaep_official',font=gaegu(32),fill=(165,165,165,255));MARK=_sf(_k)
def img(t):s=draw_d(t);return Image.fromarray(np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)[...,2::-1])
SR=44100
def sound(fn):
    """새로 만든 박자: 쿵·짝, 통통 튀는 베이스와 실로폰, 찰 때 휙, 돌아설 때 '흥' 새소리"""
    n=int(SEC*SR);o=np.zeros(n);g=np.random.default_rng(7);T_=lambda d:np.arange(int(d*SR))/SR
    def add(t,s,v=1):
        i=int(t*SR)
        if i<0 or i>=n:return
        e=min(n,i+len(s));o[i:e]+=s[:e-i]*v
    def lp(x,f):q=1-math.exp(-2*math.pi*f/SR);return lfilter([q],[1,-(1-q)],x)
    N_=lambda k:440*2**((k-69)/12)
    def pluck(f,d=.22):u=T_(d);return (np.sin(2*np.pi*f*u)+.35*np.sin(2*np.pi*4*f*u)*np.exp(-u*40))*np.exp(-u*14)*np.minimum(1,u/.003)
    def bass(f,d=.2):u=T_(d);return (np.sin(2*np.pi*f*u)+.3*np.sin(4*np.pi*f*u))*np.exp(-u*9)*np.minimum(1,u/.004)
    end=T0+(NB-1+.9)*BAR
    CH=((60,64,67),(57,60,64),(65,69,72),(67,71,74));ML=((72,None,76,79,None,76,74,None),(69,None,72,76,None,72,71,None),(77,None,76,72,None,74,76,None),(74,74,None,79,None,None,None,None))
    for b in range(int(SEC/BT)+1):
        t=b*BT
        if t<3*BT:
            if b>=1:u=T_(.05);add(t,lp(g.normal(size=len(u)),5000)*np.exp(-u*90),.12)
            continue
        if t>end:break
        q=b-6
        u=T_(.16);add(t,np.sin(2*np.pi*(120*u-260*u*u))*np.exp(-u*22),.6 if q%2==0 else .28)
        if q%2==1:u=T_(.12);add(t,(g.normal(size=len(u))-lp(g.normal(size=len(u)),900))*np.exp(-u*42),.13)
        for h in(0,.5):u=T_(.03);x=g.normal(size=len(u));add(t+h*BT,(x-lp(x,6000))*np.exp(-u*160),.05)
        if q>=0:
            c_=CH[(q//4)%4]
            for h in(0,.5):add(t+h*BT,bass(N_(c_[0]-24+(12 if h else 0))),.3 if h==0 else .17)
            for h in(0,1):
                z=ML[(q//4)%4][(q%4)*2+h]
                if z and not(q%4==3 and h):add(t+h*.5*BT,pluck(N_(z)),.16)
        else:add(t,pluck(N_((67,69,71)[b-3]) if b>=3 else 440),.14)
    for i in range(NB):k=T0+(i+.215)*BAR;u=T_(.13);x=g.normal(size=len(u));add(k,lp(x,2600)*np.sin(np.pi*u/.13)**2,.3)      # 발차기 휙
    for i,h in enumerate(HM):
        u=T_(.09);add(h+.05*BAR,np.sin(2*np.pi*(170*u-500*u*u))*np.exp(-u*32),.5)                     # 쿵 딛기
        L_=.2;u=T_(L_);q=u/L_;f=(1500 if i<NB else 1750)+900*np.exp(-q*5)+500*q*q+45*np.sin(2*np.pi*30*u);ph=2*np.pi*np.cumsum(f)/SR;add(h,(np.sin(ph)+.3*np.sin(2*ph))*np.sin(np.pi*q)**.5,.17)
    for z,d in((72,0),(76,.06),(79,.12),(84,.18)):add(end+.12+d,pluck(N_(z),.7),.15)
    o=np.tanh(o*1.15);o/=np.abs(o).max()/.82
    with wave.open(fn,'wb') as w_:w_.setnchannels(1);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__':
    if 'video' in sys.argv:
        sound('_d.wav');p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-i','_d.wav','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','hmph.mp4'],stdin=subprocess.PIPE)
        for i in range(round(SEC*60)):s=draw_d(i/60);p.stdin.write(bytes(s.get_data()))
        p.stdin.close();assert p.wait()==0
    else:
        A=[k*BT for k in(.5,1.2,1.4,1.75,2.25,2.75,3.15,3.3,3.6,5.0)]+[T0+BAR*(1+k) for k in(.0,.1,.15,.2,.24,.27,.33,.39,.48,.525,.565,.59,.61,.63,.65,.67,.69,.73,.8,.885,.91,.93,.95,.98)]+[T0+3*BAR+BAR*k for k in(.72,.75,.78,.8,.82,.84,.86,.88,.91,.96,1.3)]
        S=Image.new('RGB',(10*210,5*210),'gray')
        for i,t in enumerate(A):S.paste(img(t).crop((20,430,1060,1470)).resize((208,208)),(i%10*210,i//10*210))
        S.save('hm.png');print('길이',SEC)
