"""뱁뱁이 비행. python3 clean_fly.py [video] → fly.mp4. 32 문서 참고
날개는 공식 표정 「헐」(06)·「신남」(24)의 든 날개 모양을 그대로 쓴다. 비행용 날개를 새로 만들지 않는다(2026-12-23 사용자 지적).
작은 날개라 빠르게 파닥인다. 내려칠 때 펴고 올릴 때 오므리며, 끝이 늦게 따라온다. 몸은 내려칠 때 떠오른다."""
from clean_moves import *
import clean_kit as K
def cyc(ph):
    """날갯짓 위상 0~1 → 0에서 맨 위, 내려치기 0~.46, 올리기 .46~1. 돌려주는 값 (팔 각도, 펼침 0~1, 깃털 휨)"""
    ph%=1;D=.46
    def ang(q):q%=1;return 1-2*sm(q/D) if q<D else -1+2*sm((q-D)/(1-D))
    a=ang(ph);lag=ang(ph-.085);s=1 if ph<D*.75 else 1-.62*sm(cl((ph-D*.75)/.22)) if ph<D*.75+.22 else .38+.62*sm(cl((ph-.76)/.22))
    return a,s,lag-a
# 공식 표정 「헐」·「신남」의 든 날개를 그대로 잰 좌표(뿌리 가운데 = 0,0). 처음과 끝이 뿌리이고 그 사이는 선을 긋지 않는다
OFF_W=[(4,-44),(27,-71),(57,-95),(87,-111),(117,-114),(136,-99),(131,-76),(116,-58),(101,-50),(116,-45),(127,-29),(120,-5),(98,8),(71,11),(83,18),(86,33),(72,52),(45,57),(18,53),(-4,44)]
def wing_off(c,x,y,deg,sx=1.,bend=0.,fold=0.,size=1.,fill=None):
    """공식 날개를 뿌리(x,y)에서 deg만큼 돌려 그린다(-면 위로). sx=-1이면 왼쪽 날개, bend=끝이 늦게 따라오는 휨, fold=오므림(0~1)"""
    P=[]
    for px,py in OFF_W:
        px*=1-.2*fold;py*=1-.16*fold*min(1,abs(px)/60)
        k=cl(px/130);a=math.radians(deg*(.62+.38*k)+bend*k*k);u,v=px*math.cos(a)-py*math.sin(a),px*math.sin(a)+py*math.cos(a)
        P.append((x+u*size*sx,y+v*size))
    curve(c,P);paint(c,fill or PINK)                                       # 칠은 뿌리까지 메우고 선은 열어 둔다
def wings_for(yaw,near,far=None,size=1.12):
    """near·far=(팔 높이 -1~1, 펼침 0~1, 휨). bird16의 wings=(뒤, 앞)에 넣는다. 모양은 언제나 공식 날개 하나뿐"""
    y=min(90,abs((yaw+180)%360-180));far=far or near
    def deg(a):return 18-40*a if a>0 else 18-50*a                           # 위로 -22도, 아래로 +68도(0도가 공식 그림의 각도)
    nx,ny=lerp(y,(0,45,90),(-208,-168,-22)),lerp(y,(0,45,90),(498,498,492));fx,fy=lerp(y,(0,30,60,90),(208,196,120,64)),lerp(y,(0,30,60,90),(498,470,356,318))
    fs=float(lerp(y,(0,28,40,55,90),(1,.92,.45,-.62,-.95)))
    N=lambda c:wing_off(c,float(nx),float(ny),deg(near[0]),-1,near[2]*30,1-near[1],size)
    F_=lambda c:wing_off(c,float(fx),float(fy),deg(far[0]),fs,far[2]*30,1-far[1],size)
    return ((None if y<30 else F_),(lambda c:(F_(c),N(c))) if y<30 else N)
TUCK=dict(a=(-46,-26,62,90),b=(-26,-30,62,90))
# ── 비행 장면 ───────────────────────────
from scipy.interpolate import CubicSpline
SF=.52;GY=1560;UP0,DOWN=1.05,12.2;SEC=15.0
WAY=[(UP0,250,GY),(1.45,330,1340),(2.05,520,1090),(2.75,760,900),(3.45,835,700),(4.15,735,560),(4.75,560,590),(5.3,385,690),(5.8,268,830),(6.3,262,915),(6.95,420,850),(7.5,630,715),(7.95,770,690),(8.35,800,745),(8.8,715,700),(9.25,585,610),(9.65,540,590),   # 활강 구간(GL)에서는 반드시 내려간다
     (10.7,540,620),(11.5,545,1130),(DOWN,545,GY)]
_t=[w[0] for w in WAY];_v0=(150,-420);_v1=(0,420)
CX=CubicSpline(_t,[w[1] for w in WAY],bc_type=((1,_v0[0]),(1,0)));CY=CubicSpline(_t,[w[2] for w in WAY],bc_type=((1,_v0[1]),(1,_v1[1])))
YAW=((0,35),(UP0,48),(1.5,66),(2.95,66),(3.8,-64),(4.4,-54),(5.45,-54),(6.4,62),(8.2,62),(9.1,4),(11.0,4),(DOWN,14),(13.2,14))
GL=((0,0),(4.25,0),(4.45,1),(5.7,1),(5.9,0),(7.95,0),(8.08,1),(8.28,1),(8.4,0),(20,0))      # 활강(날개를 편 채 미끄러짐). 날개를 멈추면 가라앉으며 빨라진다
def flaps(t):
    """초당 날갯짓: 올라갈수록 빠르게, 내려갈 때는 느긋하게. 올라가는 힘은 날갯짓에서만 나온다"""
    v=float(CY(min(max(t,UP0),DOWN),1));return cl(6.2-v*.0062,4.4,9.2)+key(t,(9.1,0),(9.5,1.2),(10.7,1.2),(11.3,3.2),(DOWN,4))
_ph=[0.]
for i in range(int(SEC*240)+2):_ph.append(_ph[-1]+flaps(i/240)/240*(1-.75*key(i/240,*GL)) if i/240>UP0-.02 else 0.)
def phase(t):return _ph[min(len(_ph)-1,int(t*240))]
def wingstate(t):
    a,s,l=cyc(phase(t));g=key(t,*GL)
    a=a*(1-g)+(.42+.09*math.sin(t*4.6))*g;s=s*(1-g)+g;l=l*(1-g)+(.10+.05*math.sin(t*9))*g
    if t<UP0+.02:k=key(t,(UP0-.17,0),(UP0-.02,1));a,s,l=-.7+1.7*k,.15+.85*k,-.25*k
    fl=key(t,(11.35,0),(11.65,1),(DOWN-.05,1),(DOWN+.1,0));a=a*(1-.35*fl)+.3*fl;s=s+(1-s)*.7*fl      # 착지 전에 날개를 활짝 세워 속도를 줄인다
    if t>DOWN:k=key(t,(DOWN,0),(DOWN+.22,1),);a=a*(1-k)-.75*k;s=s*(1-k)+.05*k;l*=1-k
    return a,s,l
def fly(t):
    if t<UP0:
        q=key(t,(0,1),(.72,1),(.9,.72),(UP0-.03,.72),(UP0,1.05));return mixp(breathe(t),dict(x=250,y=GY,yaw=key(t,*YAW),sq=q),gaze(t,(0,0,0),(.3,6,-40)),blinks(t,.28))
    if t>=DOWN:
        d=t-DOWN;return mixp(breathe(t),dict(x=545,y=GY,yaw=key(t,*YAW),sq=jelly(d,.3,24,9)),ruffle(t,DOWN+.3,.4),gaze(t,(0,0,0),(12.95,-34,-30),(13.45,24,-34),(13.95,0,-44)),blinks(t,12.93,13.44,14.3,14.45))
    x,y=float(CX(t)),float(CY(t));vx,vy=float(CX(t,1)),float(CY(t,1));yw=key(t,*YAW);s_=math.sin(math.radians(yw));p2=2*math.pi*phase(t);g=key(t,*GL);e=1-g
    bob=-(7+3*(9<t<11))*math.sin(p2-.9)*e*cl((t-UP0)/.4)*cl((DOWN-t)/.4);ax=float(CX(t,2))
    pitch_=math.degrees(math.atan2(vy,abs(vx)+260));rot=.5*pitch_*s_+cl(ax*.012,-11,11)*(1-abs(s_)*.5)+3*math.sin(p2-1.6)*e*s_-20*key(t,(11.3,0),(11.7,1),(DOWN,0))*s_
    return dict(x=x,y=y+bob,up=1.5,yaw=yw,rot=rot,sq=1+.03*math.sin(p2-.6)*e,pitch=cl(vy*.03,-16,16),look=0,tw=cl(abs(yw)/28) if 2.95<t<3.8 or 5.45<t<6.4 else 1,**blinks(t,2.2,3.3,6.0,8.4,9.9,10.2))
SPR=spring_of(fly,SEC,SF)
def mixf(A,B,k):return {q:tuple(a+(b-a)*k for a,b in zip(A[q],B[q])) for q in 'ab'}
def bird_fly(t):
    p=fly(t);sp=dict(SPR(t));yw=p['yaw']
    if UP0<=t<DOWN:
        p['up']=0;f=1-abs(math.sin(math.radians(yw)));r_=lambda k:float(lerp(abs(yw),*(LEGA if k=='a' else LEGB)))
        ab=abs(yw);T={'a':(r_('a')-50*(1-f),-34,66-34*f,ab),'b':(r_('b')-40*(1-f),-39,66-34*f,ab)};O={'a':(r_('a')-16,16,46,ab),'b':(r_('b')-16,16,46,ab)};L_={'a':(r_('a')+16,12,-26,ab),'b':(r_('b')+20,10,-26,ab)}
        FT=mixf(O,T,key(t,(UP0+.05,0),(UP0+.35,1)));sp['feet']=mixf(FT,L_,key(t,(11.3,0),(11.75,1)))
    if UP0-.17<=t<DOWN+.22:
        w=wingstate(t);ax=float(CX(t,2)) if UP0<t<DOWN else 0;b=cl(ax*.00035,-.16,.16)*(1-abs(math.sin(math.radians(yw))))      # 도는 쪽 날개는 낮게, 바깥 날개는 높게
        p['wings']=wings_for(yw,(w[0]+b,w[1],w[2]),(w[0]-b,w[1],w[2]))
    return p,sp
def feather(c,x,y,deg,s=1.):
    """떨어지는 깃털 하나"""
    c.save();c.translate(x,y);c.rotate(math.radians(deg));c.scale(s,s);curve(c,[(-46,4),(-20,-15),(18,-17),(44,-4),(20,11),(-18,12),(-46,4)]);c.close_path();paint(c,PINK,True,6);c.move_to(-58,8);c.curve_to(-20,2,0,-2,28,-4);c.set_source_rgb(0,0,0);c.set_line_width(4.5);c.stroke();c.restore()
def fpos(t):
    d=t-10.35;T_=3.6;k=cl(d/T_);A_=(1-k)**.6*110;return 790+(549-790)*k*k+A_*math.sin(d*3.4),700+(GY-519*SF-700)*(k*.92+.08*k*k)-16*abs(math.cos(d*3.4))*(1-k)-9*0,26*math.cos(d*3.4)*(1-k)**.5+4*k
ST=Image.new('RGBA',(W,H));ImageDraw.Draw(ST).text((40,1612),'@baepbaep_official',font=gaegu(32),fill=(165,165,165,255))
_KEEP=[]
def _sf(im):
    a=np.array(im).astype(np.uint16);b=np.dstack([a[...,2-j]*a[...,3]//255 for j in range(3)]+[a[...,3]]).astype(np.uint8);d=bytearray(b.tobytes());_KEEP.append(d);return C.ImageSurface.create_for_data(d,C.FORMAT_ARGB32,W,H)   # d를 붙잡아 두지 않으면 왼쪽 위에 점이 찍힌다
ST=_sf(ST)
def draw_fly(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint();c.set_source_surface(ST,0,0);c.paint()
    p,sp=bird_fly(t);pose_draw(c,p,0,0,SF,sp)
    if t>10.35:x,y,r_=fpos(t);feather(c,x,y+(1-p.get('sq',1))*110*SF*(t>13.9),r_,.95)
    return s
def fimg(t):return Image.fromarray(np.frombuffer(bytes(draw_fly(t).get_data()),np.uint8).reshape(H,W,4)[...,2::-1])
if __name__=='__main__':
    if 'video' in sys.argv:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','fly.mp4'],stdin=subprocess.PIPE)
        for i in range(round(SEC*60)):s=draw_fly(i/60);p.stdin.write(bytes(s.get_data()))
        p.stdin.close();assert p.wait()==0
    else:
        S=Image.new('RGB',(8*330,4*330),'white')                             # 날갯짓 한 번을 8칸으로 (각도 4가지)
        for r_,yw in enumerate((82,58,36,4)):
            for j in range(8):
                im,c=new();bird16(c,540,900,yw,scale=.6,rot=8 if yw>30 else 0,wings=wings_for(yw,cyc(j/8)),feet=TUCK if yw>30 else dict(a=(-60,-20,40,20),b=(60,-20,40,20)))
                q=pil(im).crop((190,330,890,1030)).resize((330,330));S.paste(q,(j*330,r_*330),q)
        S.save('v1.png')
        T_=[.95,1.02,1.12,1.3,1.6,2.0,2.4,2.9,3.2,3.4,3.6,4.0,4.8,5.4,5.7,5.85,6.1,6.6,7.0,7.6,8.1,8.6,9.4,9.5,9.6,10.5,11.4,11.8,12.1,12.3,13.2,14.4]
        S=Image.new('RGB',(16*160,2*285),'gray')
        for i,t in enumerate(T_):S.paste(fimg(t).resize((158,281)),(i%16*160,i//16*285))
        S.save('v2.png')
