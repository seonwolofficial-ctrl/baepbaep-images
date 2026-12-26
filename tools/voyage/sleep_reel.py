"""릴스 「잠든 행성」. python3 sleep_reel.py [video] → sleep.mp4 / 없이 돌리면 검수 그림
핵심은 조는 동작: 눈꺼풀이 먼저 무거워지고 → 몸이 좌우로 살짝 흔들리고 → 고개가 계단처럼 떨어지고 → 화들짝 → 세 번째에 폰 위로 콩 → 깃털이 부풀며 잠듦 → 뒤척여 볼을 붙임
뱁뱁이는 단색 칠 + 끝이 가늘어지는 선. 음영·광택 없음. 같은 폴더: sleep.c, clean_turn·clean_motion·clean_kit, sleep_voice.py, sleep_still.py"""
import sys
_a=sys.argv;sys.argv=['x']
from sleep_still import *
sys.argv=_a
import ctypes as T,cv2,subprocess
from functools import lru_cache
from scipy.ndimage import gaussian_filter1d
cv2.setNumThreads(1);SEC=36.
LIB=T.CDLL('./sleep.so');P_=lambda a:a.ctypes.data_as(T.c_void_p)
sm=lambda k:k*k*(3-2*k)
cl=lambda v,a=0,b=1:max(a,min(b,v))
# ── 때 ──
PEEK,OUT,OUTE=9.3,12.9,15.1                                               # 머리털 쏙, 이불 밖으로 나옴(카메라가 물러나는 동안)
N1,W1=17.15,18.35                                                         # 첫 끄덕, 깸
N2,W2=19.35,20.85                                                         # 두 번째(더 깊게), 화들짝
N3,HIT=21.75,23.15                                                        # 세 번째, 폰 위로 콩
OFF,ROLL,DRM,DARK=28.4,29.0,28.7,34.6                                     # 폰 꺼짐, 뒤척임, 꿈이 핌, 다시 어둠
def breath(t):
    """4초에 한 번. 들숨보다 날숨이 길고, 다 내쉰 뒤 잠깐 멈춘다"""
    u=(t%4)/4
    return sm(u/.38) if u<.38 else 1-sm((u-.38)/.47) if u<.85 else 0
def damp(d,a,w,z):return 0 if d<0 else a*math.exp(-d*z)*math.sin(d*w)
def lid(t):
    """눈 뜬 정도. 졸릴수록 내려오는 데 오래 걸리고, 뜰 때는 한 번에. 반쯤 감겼을 때 파르르 떨린다"""
    v=key(t,(15.35,1),(15.40,1),(15.46,.05),(15.50,.05),(15.60,1),            # 보통 깜빡(0.2초)
        (16.05,1),(16.45,.42),(16.62,.42),(16.80,.88),                         # 무거워짐 → 버팀
        (16.95,.86),(17.75,.0),(W1-.02,.0),(W1+.07,1.12),(W1+.22,1),           # 감김 → 퍼뜩
        (18.75,.95),(19.15,.40),(19.32,.46),(20.0,.0),(W2-.02,.0),(W2+.06,1.22),(W2+.30,1.12),(W2+.44,1.),  # 화들짝: 눈이 커짐
        (21.22,1),(21.27,.05),(21.31,.05),(21.40,1),(21.47,.05),(21.51,.05),(21.60,.9),                      # 안 잤다는 듯 두 번 깜빡
        (22.35,.25),(22.55,.36),(22.95,0),(99,0))
    for a,b in((16.42,16.66),(19.12,19.36),(22.32,22.56)):                    # 떨림
        if a<t<b:v+=.05*math.sin((t-a)*70)*math.sin(math.pi*(t-a)/(b-a))
    return max(0,v)
def nod(t):
    """고개가 내려간 정도(0~1). 힘이 풀리는 대로 조금 떨어졌다 버티고, 더 떨어진다. 깰 때는 0.13초에 튕겨 오르고 살짝 지나친다"""
    v=key(t,(N1,0),(N1+.42,.13),(N1+.62,.12),(W1-.10,.42),(W1,.45),(W1+.13,-.10),(W1+.34,.03),(W1+.6,0),
        (N2,0),(N2+.45,.20),(N2+.62,.185),(N2+1.0,.42),(N2+1.12,.41),(W2-.06,.72),(W2,.73),(W2+.12,-.12),(W2+.32,.05),(W2+.55,0),
        (N3,0),(N3+.5,.22),(N3+.68,.21),(N3+1.02,.40),(N3+1.1,.40))
    if t>N3+1.1:k=cl((t-N3-1.1)/(HIT-N3-1.1));v=.40+.60*k**2.1               # 마지막은 중력대로 점점 빨라진다
    if t>HIT:v=1-.085*math.exp(-(t-HIT)*7)*abs(math.sin((t-HIT)*13))          # 콩, 작게 한 번 튀고 가라앉음
    return v
roll=lambda t:key(t,(ROLL,0),(ROLL+.35,-.12),(ROLL+1.25,1.05),(ROLL+1.7,1))    # 뒤척여 볼 붙이기
@lru_cache(8192)
def pose(i):
    """1/240초마다의 자세. 단위는 공식 그림(1024) 좌표"""
    t=i/240;b=breath(t);n=nod(t);r=roll(t);l=lid(t)
    asleep=key(t,(HIT,0),(HIT+2.2,1))
    rise=-300*key(t,(PEEK,1.45),(PEEK+.17,1.02),(PEEK+.29,1.12),(PEEK+.42,1.085),(OUT,1.085),(OUT+.25,1.16),(OUT+1.35,-.05),(OUT+1.8,0))   # 이불 속에서 올라옴(나오기 전에 한 번 움츠림)
    sway=key(t,(15.6,0),(16.6,1),(HIT-.3,1),(HIT,0))*math.sin((t-15.6)*2.05)  # 졸린 새는 고개를 몸에 붙이고 좌우로 흔들린다
    fl=.045*asleep+.02*b*asleep                                              # 잠들면 깃털이 부푼다
    drop=(74-20*cl((t-HIT+.3)/.3))*n-18*r-7*b*(.5+.5*asleep)
    pit=62*n*(1-.80*r)+3*sway*0
    rot=2.1*sway*(1-n)+(-3.2*n if t<W1+.5 else 4.0*n if t<N3 else -2.0*n)*(1-r)+10.5*r
    sq=1+.010*b-.045*max(0,n)-.105*damp(t-HIT,1,19,7.5)+.055*key(t,(W2-.02,0),(W2+.08,1),(W2+.3,-.25),(W2+.45,0))+.03*key(t,(W1-.02,0),(W1+.08,1),(W1+.25,0))-.02*r
    x=7*sway*(1-n)+13*r
    if 0<t-OUT<1.9:sq+=.05*math.sin((t-OUT)*7.5)*math.exp(-(t-OUT)*1.7);rot+=2.6*math.sin((t-OUT)*7)*cl((OUTE-t)/1.4)   # 꼬물꼬물
    munch=0
    for a in(30.75,31.12,31.62):munch+=math.sin(math.pi*cl((t-a)/.30))        # 잠결에 냠
    lk=key(t,(15.0,0),(15.12,-5),(15.32,-5),(15.65,5),(16.0,4),(16.6,0))      # 화면 글을 읽는 눈
    return dict(x=x,drop=drop,pit=pit,rot=rot,sq=sq,fl=fl,lid=l,rise=rise,munch=munch,look=lk,n=n,r=r,wide=max(0,l-1))
def springs():
    """머리털: 고개 움직임을 늦게 따라가며 출렁인다. 두 가닥은 빠르기가 다르다"""
    n=int(SEC*240)+2;s=[0,0,0,0];O=[]
    Q=[pose(i) for i in range(n)];Y=np.array([q['drop']-q['rise']+q['pit'] for q in Q]);R=np.array([q['rot'] for q in Q]);X=np.array([q['x'] for q in Q])
    vy,vr,vx=[np.gradient(gaussian_filter1d(v,3))*240 for v in(Y,R,X)]
    for i in range(n):
        g=cl(-.045*vy[i]+.32*vr[i]+.10*vx[i],-46,46)+1.6*math.sin(i/240*1.57)
        for k,(w,z) in enumerate(((17,.20),(22,.17))):s[2*k+1]+=(w*w*(g-s[2*k])-2*z*w*s[2*k+1])/240;s[2*k]+=s[2*k+1]/240
        O.append((s[0],s[2]))
    return O
HAIR=springs()
# ── 몸: 공식 정면의 폭을 재서 매끈하게 편 윤곽(각진 데 없이). 옆선이 곧아 식빵처럼 보이지 않게 아래로 갈수록 통통하게
_py,_pw=[np.array(v,float) for v in zip(*PROF)]
def _contour():
    q=np.linspace(0,math.pi/2,120);A=np.c_[240*np.sin(q)**.94,480-234*np.cos(q)]                              # 위: 거의 원에 가까운 돔
    q=np.linspace(0,math.pi/2,120)[1:];B=np.c_[240*np.cos(q)**.80*(1+.030*np.sin(2*q)),480+212*np.sin(q)];w,y=np.vstack([A,B]).T
    Q=np.vstack([np.c_[w,y],np.c_[-w,y][::-1]]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];u=np.linspace(0,d[-1],721)[:-1];G=np.c_[np.interp(u,d,Q[:,0]),np.interp(u,d,Q[:,1])]
    M=G.mean(0);return M+(gaussian_filter1d(G,6,axis=0,mode='wrap')-M)*1.008
CONT=_contour();LWD=11.2
def go(c,P):[c.line_to(*q) for q in P]
def ink(c):c.set_source_rgb(0,0,0)
def stroke_t(c,P,w,e=.3,lo=.28):
    """양 끝이 붓처럼 가늘어지는 선"""
    P=np.asarray(P,float);n=len(P);u=np.linspace(0,1,n);d=np.gradient(P,axis=0);d/=np.hypot(*d.T)[:,None]+1e-6;k=np.minimum(1,np.minimum(u,1-u)/e);h=w*.5*(lo+(1-lo)*np.sin(k*np.pi/2));q=np.c_[-d[:,1],d[:,0]]*h[:,None]
    ink(c);c.new_path();go(c,P+q);go(c,(P-q)[::-1]);c.close_path();c.fill()
    for j in(0,-1):c.arc(*P[j],h[j],0,7);c.fill()
def taper(c,b,m,t,w):
    u=np.linspace(0,1,30)[:,None];b,m,t=[np.array(v,float) for v in(b,m,t)];P=(1-u)**2*b+2*u*(1-u)*m+u*u*t;d=np.gradient(P,axis=0);d/=np.hypot(*d.T)[:,None];q=np.c_[-d[:,1],d[:,0]]*(w*.5*(1-.60*u**1.5))
    ink(c);c.new_path();go(c,P+q);go(c,(P-q)[::-1]);c.close_path();c.fill();c.arc(*P[-1],w*.20,0,7);c.fill()
def eye(c,x,y,l,wide):
    """공식 정면 눈(17.5×20). 윗눈꺼풀이 위에서 덮어 내려오고, 다 감기면 공식 08처럼 아래로 둥근 선이 된다. 납작해지지 않는다"""
    u=np.linspace(-1,1,31);k=1+.55*wide;rx,ry=17.8*k,20.3*k
    if l>.97:c.save();c.translate(x,y);c.scale(rx,ry);c.arc(0,0,1,0,7);c.restore();ink(c);c.fill();return
    m=sm(cl(1-l));ytop=y-ry+2*ry*(1-l)*.86;sag=-5+17*m                       # 눈꺼풀 높이와 휘는 정도
    if l>.07:
        c.save();c.rectangle(x-60,y-60,120,0);c.new_path();E=[(x+ (rx+9)*q,ytop+sag*(1-q*q)) for q in u];go(c,E);c.line_to(x+60,y+60);c.line_to(x-60,y+60);c.close_path();c.clip();c.translate(x,y);c.scale(rx,ry);c.arc(0,0,1,0,7);ink(c);c.fill();c.restore()
    if l>.86:return
    w=rx+2+9*m;stroke_t(c,np.c_[x+w*u,ytop+sag*(1-np.abs(u)**2.1)],9+4.2*m,.34,.34)
def beak(c,x,y,m):
    P=np.array([(-32.5,-1),(0,-17.5),(32.5,-1),(1,16.5+13*m)]);Q=[]
    for i in range(4):
        a,b_,d=P[i-1],P[i],P[(i+1)%4];s=b_+(a-b_)*.20;e=b_+(d-b_)*.20;Q+=[(1-q)**2*s+2*q*(1-q)*b_+q*q*e for q in np.linspace(0,1,7)]
    c.save();c.translate(x,y);go(c,Q);c.close_path();col(c,BEAK);c.fill_preserve();ink(c);c.set_line_width(LWD);c.stroke()
    c.restore()
WING=[(-330,500)]+[(x-44,y+22) for x,y in PRAY]+[(-330,572)]
def bird(c,p,hair,phone,body=True):
    """원점 = 두 발 사이 바닥(공식 757). 이불이 아래를 가린다"""
    sq=p['sq'];wd=(sq**-.7)*(1+p['fl']);pit=p['pit'];r=p['r']
    c.save();c.scale(-1,1);c.translate(p['x'],p['drop']);c.translate(0,-160);c.rotate(math.radians(p['rot']));c.translate(0,160);c.scale(wd,sq);c.translate(0,-757)
    def full():go(c,CONT);c.close_path()
    # 머리털(몸 뒤에서 나와 정수리에 붙는다)
    ty=247+.10*pit;h1,h2=hair;ps=.16*pit
    full();col(c,PINK);c.fill()
    c.save();full();c.clip();c.translate(-1,592+.25*pit);c.scale(166,102);c.arc(0,0,1,0,7);col(c,CREAM);c.fill();c.restore()
    full();ink(c);c.set_line_width(LWD);c.stroke()
    taper(c,(-1,ty),(-12-h1*.35,ty-36+ps+abs(h1)*.10),(-44-h1,ty-64+ps+abs(h1)*.42),13.2)
    taper(c,(-4,ty),(-28-h2*.30,ty-20+ps*.7),(-63-h2*.9,ty-42+ps+abs(h2)*.35),11.4)
    fx=.0+p['look']+14*r;s=1-.16*pit/62*(1-r)                               # 고개를 숙이면 얼굴이 아래로 내려가며 세로로 눌려 보인다
    for ex in(-84,84):eye(c,10+ex+fx,403+pit,p['lid'],p['wide'])
    beak(c,15+fx*1.15,444.5+pit*1.10,p['munch'])
    if phone:
        dy,deg,flat=phone;c.save();c.translate(0,dy);c.translate(0,600);c.rotate(math.radians(deg));c.scale(1,flat);c.translate(0,-600)
        x0,y0,w,h,q=-60,484,120,190,21;c.new_path()
        for a,b,t in((x0+w-q,y0+q,-90),(x0+w-q,y0+h-q,0),(x0+q,y0+h-q,90),(x0+q,y0+q,180)):c.arc(a,b,q,math.radians(t),math.radians(t+90))
        c.close_path();c.set_source_rgb(.16,.18,.235);c.fill_preserve();ink(c);c.set_line_width(LWD);c.stroke()
        c.arc(x0+29,y0+30,8.5,0,7);c.set_source_rgb(.05,.06,.085);c.fill();c.restore()
        c.save();full();c.clip()
        for m in(-1,1):
            Q=np.array(cr([(x*m*-1 if m>0 else x,y+dy) for x,y in WING]));c.new_path();go(c,Q);col(c,PINK);c.fill();c.new_path();stroke_t(c,Q[8:-8],LWD,.06,.7)
        c.restore();c.save();c.rectangle(-400,430,800,400);c.clip();c.new_path();full();ink(c);c.set_line_width(LWD);c.stroke();c.restore()
    c.restore()
def phone_at(t):
    """졸면 손힘이 풀려 폰이 스르르 처지고, 깨면 다시 든다. 마지막엔 뒤로 넘어가 눕는다"""
    if t<OUT or t>HIT+.02:return None
    n=max(0,nod(t));f=key(t,(HIT-.30,0),(HIT-.02,1));up=key(t,(OUT+.7,150),(OUT+1.7,0));return up+42*n+120*f,-5*n*(1 if t<W1+.4 else -1.3),1-.8*f
# ── 빛 ──
R_=np.random.default_rng(12);NT=2048
def fil(s,g):
    r=np.random.default_rng(s);v=gaussian_filter1d(r.normal(size=NT),g,mode='wrap');return (v-v.mean())/v.std()
RA=(.17*fil(1,60)+.10*fil(2,16)+.06*fil(3,5)).astype(np.float32);RB=(.15*fil(4,48)+.09*fil(5,13)+.05*fil(6,4)).astype(np.float32)
NOISE=np.random.default_rng(1).normal(.5,.9,(H,W)).astype(np.float32)
fl_=lambda t:1+.035*math.sin(t*2.3)+.025*math.sin(t*5.1+1)+.02*math.sin(t*9.7+2)     # 화면이 바뀔 때마다 폰 빛이 아주 조금 흔들림
DUST=None
def dreams():
    """꿈의 바탕과 별 세 겹(따로 반짝이고 따로 흐른다)"""
    global DUST
    if DUST is None:DUST=dream_parts()
    return DUST
def dream_at(t):
    D,S=dreams();e=t-DRM;z=1.04+.010*e;M=np.float32([[z,0,540*(1-z)+3*e],[0,z,640*(1-z)-2.*e]]);o=cv2.warpAffine(D,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    for k,L in enumerate(S):
        z=1.04+(.012+.007*k)*e;M=np.float32([[z,0,540*(1-z)+3*e],[0,z,640*(1-z)-2.*e]]);q=cv2.warpAffine(L,M,(W,H),flags=cv2.INTER_LINEAR);o=cv2.addWeighted(o,1,q,.80+.20*math.sin(e*(1.3+.5*k)+k*2.1),0)
    return o
ZERO=np.zeros((H,W,3),np.uint8);DZ=np.zeros((H,W),np.float32)
SUBS=[(.8,4.5,'여기, 작은 행성이 하나 있습니다.'),(5.0,8.9,'4초에 한 번, 부풀었다 가라앉습니다.'),(9.6,13.5,'지적 생명체는, 아직 발견되지 않았습니다.'),(14.2,18.3,'이제, 우주의 끝으로 떠나 보겠습니다.'),(24.2,28.2,'우주의 끝을 본 사람은, 아직 없습니다.'),(29.8,34.2,'다들, 그 전에 잠들었습니다.')]
@lru_cache(None)
def mask(s,font,x,anchor):
    q=Image.new('L',(W,100));ImageDraw.Draw(q).text((x,50),s,font=f if font else mk,fill=255,anchor=anchor);return np.array(q)
def lay(im,m,y,rgb,k):
    v=im[y-50:y+50];a=(m.astype(np.float32)*k/255)[...,None];v[:]=(v*(1-a)+np.array(rgb,np.float32)*a).astype(np.uint8)
def draw(t,raw=False):
    i=min(len(HAIR)-1,round(t*240));p=pose(i);b=breath(t);back=t>35.0
    Z=1+1.236*(1-key(t,(OUT+.15,0),(OUTE,1))) if not back else 2.236
    zk=(Z-1)/1.236;crest=950+180*zk-(11*Z*b if t<HIT else (11+3*key(t,(HIT,0),(HIT+2,1)))*Z*b)-3*damp(t-HIT,-1,22,8);R=760*Z
    ph=fl_(t);G=key(t,(0,1),(OUT,1),(OUTE,.92),(HIT-.06,.92),(HIT+.05,.52),(OFF,.42),(OFF+.35,.03),(DRM+.6,.05),(DRM+2.2,.55),(DARK-.4,.55),(DARK+.35,0),(35.1,0),(35.95,1))*(ph if t<OFF else 1)
    sc=S*Z;gy=crest+(GY-CR)*Z-p['rise']*sc+0*b
    wall=key(t,(PEEK-.1,0),(PEEK+.25,1.25),(OUT,1.25),(OUTE,1),(HIT-.05,1),(HIT+.03,.10),(OFF,.10),(OFF+.3,0))*ph
    cor=key(t,(HIT-.03,0),(HIT+.09,1.30),(HIT+.45,.92),(HIT+1.3,1),(OFF,1),(OFF+.10,.55),(OFF+.16,.7),(OFF+.42,0))*(ph if t<OFF else 1)*(1+.08*(b-.5))
    lit=key(t,(HIT-.05,1),(HIT+.03,0),(DRM+.7,0),(DRM+2.0,1),(DARK-.4,1),(DARK+.3,0));dk=key(t,(DRM,0),(DRM+1.2,1),(DARK-.5,1),(DARK+.35,0));bl=key(t,(DRM,60),(DRM+3.6,1500))
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H)
    if t>PEEK-.05 and not back:
        c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.translate(540,gy);c.scale(sc,sc);bird(c,p,HAIR[i],phone_at(t))
    B=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4);cx,cy=540-p['x']*sc,gy+(p['drop']-757+440)*sc;D=DZ
    if cor>.002:
        m=cv2.resize(B[...,3],(W//2,H//2),interpolation=cv2.INTER_AREA);d2=cv2.distanceTransform((m<128).astype(np.uint8),cv2.DIST_L2,5);D=cv2.resize(d2*2,(W,H),interpolation=cv2.INTER_LINEAR);D=np.maximum(0,D-1.5).astype(np.float32)
    par=np.array([crest,R,G,400+140*(1-zk),(470*zk+330*(1-zk)),zk,wall,540,gy+(p['drop']+(420-757))*sc if t<PEEK+99 else 800,cor,cx,cy,lit,dk,bl,8*(1-zk)*(1 if t<HIT else .25+.6*dk),.8+.2*zk,14*math.sin(t*.5)+t*2.2],np.float32)
    out=np.empty((H,W,3),np.uint8);LIB.compose(P_(out),W,H,P_(par),P_(np.ascontiguousarray(B)),P_(D),P_(RA),P_(RB),NT,P_(dream_at(t) if dk>.002 else ZERO),P_(NOISE),(round(t*60)*7919*13)%(W*H-W))
    for a,z,x in SUBS:
        k=cl((t-a)/.35)*cl((z-t)/.45)
        if k>0:lay(out,mask(x,1,540,'mm'),1400,(206,212,224),k)
    lay(out,mask('@baepbaep_official',0,40,'lm'),1510,(92,98,112),1);return out
def part(a):
    i0,i1,fn=a;p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-threads','1',fn],stdin=subprocess.PIPE)
    for i in range(i0,i1):p.stdin.write(draw(i/60).tobytes())
    p.stdin.close();assert p.wait()==0
def sheet(T_,fn,cols=10,w=216,crop=None):
    h=w*16//9 if not crop else int(w*(crop[3]-crop[1])/(crop[2]-crop[0]));Z=np.full((-(-len(T_)//cols)*(h+4),cols*(w+4),3),90,np.uint8)
    for i,t in enumerate(T_):
        q=draw(t);q=q if not crop else q[crop[1]:crop[3],crop[0]:crop[2]];Z[i//cols*(h+4):i//cols*(h+4)+h,i%cols*(w+4):i%cols*(w+4)+w]=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA)
    cv2.imwrite(fn,Z[...,::-1])
if __name__=='__main__' and 'video' in sys.argv:
    from multiprocessing import Pool
    N=round(SEC*60);E=np.linspace(0,N,9).astype(int);dreams()
    with Pool(2) as q:q.map(part,[(a,b,f'_s{i}.mp4') for i,(a,b) in enumerate(zip(E,E[1:]))],1)
    open('_s.txt','w').write(''.join(f"file '_s{i}.mp4'\n" for i in range(8)));subprocess.run('ffmpeg -y -loglevel error -f concat -i _s.txt -i sleep.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart sleep.mp4',shell=True,check=True)
elif __name__=='__main__':
    sheet([1,3,9.25,9.4,9.7,12.9,13.4,13.9,14.4,15.1, 16.5,17.6,18.3,18.42,18.7,20.2,20.8,20.92,21.3,22.4, 23.0,23.1,23.2,23.6,26,28.5,28.7,29.3,29.9,30.4, 30.9,31.3,32.5,33.8,34.6,34.9,35.3,35.6,35.8,35.98],'sheet.png')
    sheet([15.1,15.46,16.45,17.2,17.5,18.0,18.33,18.40,18.48,18.7,19.3,19.9,20.4,20.8,20.88,20.96,21.27,21.5,22.45,22.9,23.05,23.12,30.2,30.9,31.3],'face.png',5,400,(260,560,820,1000))
