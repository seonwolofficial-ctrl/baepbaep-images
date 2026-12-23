"""뱁뱁이 비행. python3 clean_fly.py [video] → fly.mp4. 32 문서 참고
날개는 어깨-팔꿈치-손목-깃털로 된 진짜 날개다. 내려칠 때는 활짝 펴고, 올릴 때는 손목을 접어 몸 가까이 끌어올린다.
깃털 끝은 손목보다 늦게 따라온다(휘어짐). 몸은 내려칠 때 떠오르고 올릴 때 살짝 가라앉는다."""
from clean_moves import *
import clean_kit as K
SHADE=(222,140,136)
def cyc(ph):
    """날갯짓 위상 0~1 → 0에서 맨 위, 내려치기 0~.46, 올리기 .46~1. 돌려주는 값 (팔 각도, 펼침 0~1, 깃털 휨)"""
    ph%=1;D=.46
    def ang(q):q%=1;return 1-2*sm(q/D) if q<D else -1+2*sm((q-D)/(1-D))
    a=ang(ph);lag=ang(ph-.085);s=1 if ph<D*.75 else 1-.62*sm(cl((ph-D*.75)/.22)) if ph<D*.75+.22 else .38+.62*sm(cl((ph-.76)/.22))
    return a,s,lag-a
def wing3(yaw,near,a,s,lag,amp=58,mean=12,span=1.):
    """날개 하나를 yaw 방향에서 본 모양으로 만든다. 돌려주는 값: 윤곽 점, 깃털 줄, 아랫면이 보이는지
    a=팔 높이(-1~1), s=펼침(0 접음~1 활짝), lag=깃털이 늦게 따라오는 휨.
    날개 안의 점은 (뼈 방향, 깃털 방향, 면 바깥)으로 적고, 세 방향을 각각 화면 벡터로 바꾼다.
    깃털 방향은 어느 각도에서도 뼈 방향과 겹치지 않게 정해서 날개가 선처럼 얇아지지 않는다."""
    th=math.radians(yaw);sy,cy=math.sin(th),math.cos(th);L=-1 if near else 1
    ph=math.radians(mean+amp*a);sp,cp=math.sin(ph),math.cos(ph);fold=1-s;kz=.62 if near else .5;ac=abs(cy)
    ss=lambda v,p,q:sm(cl((v-p)/(q-p)));wf=ss(ac,.25,.6) if (near and cy>=0) or (not near and cy<0) else ss(ac,.74,.96)
    E1=np.array([L*cp*cy,-sp-L*cp*sy*kz]);l=np.hypot(*E1);mn=.42
    if l<mn:E1=E1*(mn/max(l,1e-3)) if l>.04 else np.array([0,mn])           # 이쪽을 향해 뻗는 순간에도 너무 짧아지지 않게
    pp=np.array([E1[1],-E1[0]]) if L*cy<0 else np.array([-E1[1],E1[0]])     # 앞에서 본 모양: 깃털은 뼈에 직각으로 늘어진다
    Bk=pp/max(.5,np.hypot(*pp))*1.0*wf+np.array([-1.,.12+.42*cp*(0 if near else 1)])*(1-wf);Nn=np.array([-L*sp*cy,-cp+L*sp*sy*kz])*(.5+.5*ac)
    s2=np.array([-20*sy+L*(200-70*abs(sy))*cy,446.+(8 if near else -8)*abs(sy)])
    pt=math.radians(34*lag)                                                # 내려칠 때 깃털 끝이 위로, 올릴 때 아래로 밀린다
    def d(deg,el=0):
        r=math.radians(deg);b=-math.sin(r);v=np.array([math.cos(r),b*math.cos(pt),b*math.sin(pt)]);q=math.radians(el);return v*math.cos(q)+np.array([0,0,1.])*math.sin(q)
    M=np.stack([E1,Bk,Nn],1);pr=lambda p:s2+M@p
    S=np.zeros(3);U=112*span;H_=86*span
    W3=S+d(16+30*fold)*U;T3=W3+d(-8-100*fold,30*lag)*H_
    B_=[];n1,n2=4,3
    for i in range(n1):
        k=i/(n1-1);b=T3+(W3-T3)*k*.8;B_.append((b,b+d((-22-86*fold)-k*(54-34*fold),(50-12*i)*lag)*(164-8*i)*span*(1-.12*fold)))
    for i in range(1,n2+1):
        k=i/n2;b=W3+(S-W3)*k*.85;B_.append((b,b+d(-84-8*k,14*lag)*(148-12*i)*span))
    A=[pr(p) for p,_ in B_];Z=[pr(q) for _,q in B_];w2,t2=pr(W3),pr(T3);f_=-Bk*15
    P=[s2+f_*.5,(s2+w2)/2+f_*1.3,w2+f_*.9,t2*.5+Z[0]*.5+f_*.8];n=len(Z)
    for i,z in enumerate(Z):
        gap=np.hypot(*(Z[i-1]-z)) if i else 99
        if gap<30:                                                         # 접혀서 겹친 깃털은 끝점만 지나간다(까맣게 뭉치지 않게)
            if i==n-1:P.append(z)
            continue
        if i:q=(Z[i-1]+z)/2;P.append(q+((A[i-1]+A[i])/2-q)*.17)
        u=z-A[i];l=max(1,np.hypot(*u));u=u/l;nb=[np.hypot(*(Z[q]-z)) for q in(i-1,i+1) if 0<=q<n];g=min(23,max(7,.33*sum(nb)/len(nb)));t_=Z[min(i+1,n-1)]-Z[max(i-1,0)];o=np.array([-u[1],u[0]]);o=o if o@t_>0 else -o
        P+=[z-o*g-u*12,z+u*3,z+o*g-u*12]
    P.append(s2+(Z[-1]-A[-1])*.3)
    LN=[]
    for i in range(n-1):
        if np.hypot(*(Z[i]-Z[i+1]))<32:continue                            # 접혀서 겹친 깃털은 줄을 긋지 않는다
        q=(Z[i]+Z[i+1])/2;b=(A[i]+A[i+1])/2;LN.append((q+(b-q)*.24,q+(b-q)*.52))
    return P,LN,near and sp>.25 and sy>.3
def draw_wing(c,W3):
    P,LN,under=W3;curve(c,P);c.close_path();paint(c,SHADE if under else PINK)
    for a,b in LN:
        if np.hypot(*(b-a))>20:c.move_to(*a);c.line_to(*b)
    c.set_source_rgb(0,0,0);c.set_line_width(8.5);c.stroke()
def wings_for(yaw,near,far=None,**kw):
    """near·far=(팔 높이, 펼침, 휨). pose에 넣을 wings=(뒤, 앞) 함수 짝"""
    y=abs((yaw+180)%360-180);far=far or near;n=wing3(y,True,*near,**kw);f=wing3(y,False,*far,**kw);back=[f];fore=[]
    (fore if 22<y<158 else back).append(n)
    if y>158:fore,back=back,[]
    return (lambda c:[draw_wing(c,w) for w in back],lambda c:[draw_wing(c,w) for w in fore])
TUCK=dict(a=(-46,-26,62,90),b=(-26,-30,62,90))
# ── 비행 장면 ───────────────────────────
from scipy.interpolate import CubicSpline
SF=.52;GY=1560;UP0,DOWN=1.05,12.2;SEC=15.0
WAY=[(UP0,250,GY),(1.45,330,1340),(2.05,520,1090),(2.75,760,940),(3.45,830,790),(4.25,690,600),(5.05,400,590),(5.75,265,710),(6.35,275,870),(7.05,440,940),(7.75,720,800),(8.35,740,640),(9.05,590,560),(9.6,540,590),(10.7,540,620),(11.5,545,1130),(DOWN,545,GY)]
_t=[w[0] for w in WAY];_v0=(150,-420);_v1=(0,420)
CX=CubicSpline(_t,[w[1] for w in WAY],bc_type=((1,_v0[0]),(1,0)));CY=CubicSpline(_t,[w[2] for w in WAY],bc_type=((1,_v0[1]),(1,_v1[1])))
YAW=((0,35),(UP0,48),(1.5,60),(2.95,60),(3.8,-58),(4.4,-46),(5.3,-46),(6.3,56),(7.9,56),(8.7,4),(11.0,4),(DOWN,14),(13.2,14))
GL=((0,0),(4.1,0),(4.45,1),(5.75,1),(6.05,0),(6.55,0),(6.75,1),(7.25,1),(7.45,0),(20,0))      # 활강(날개를 편 채 미끄러짐)
FR=((0,6),(UP0,6.4),(2.4,4.4),(4,3.8),(7.6,4.8),(9.2,5.2),(10.7,4.6),(11.6,6.4),(20,6.4))    # 초당 날갯짓
_ph=[0.]
for i in range(int(SEC*240)+2):_ph.append(_ph[-1]+key(i/240,*FR)/240*(1-.75*key(i/240,*GL)) if i/240>UP0-.02 else 0.)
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
    bob=-(11+5*(9<t<11))*math.sin(p2-.9)*e*cl((t-UP0)/.4)*cl((DOWN-t)/.4);ax=float(CX(t,2))
    pitch_=math.degrees(math.atan2(vy,abs(vx)+260));rot=.5*pitch_*s_+cl(ax*.012,-11,11)*(1-abs(s_)*.5)+3*math.sin(p2-1.6)*e*s_-20*key(t,(11.3,0),(11.7,1),(DOWN,0))*s_
    return dict(x=x,y=y+bob,up=1.5,yaw=yw,rot=rot,sq=1+.03*math.sin(p2-.6)*e,pitch=cl(vy*.03,-16,16),look=0,tw=cl(abs(yw)/28) if 2.95<t<3.8 or 5.3<t<6.3 else 1,**blinks(t,2.2,3.3,6.0,8.4,9.9,10.2))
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
        p['wings']=wings_for(yw,(w[0]+b,w[1],w[2]),(w[0]-b,w[1],w[2]),span=1.2)
    return p,sp
def feather(c,x,y,deg,s=1.):
    """떨어지는 깃털 하나"""
    c.save();c.translate(x,y);c.rotate(math.radians(deg));c.scale(s,s);curve(c,[(-46,4),(-20,-15),(18,-17),(44,-4),(20,11),(-18,12),(-46,4)]);c.close_path();paint(c,PINK,True,6);c.move_to(-58,8);c.curve_to(-20,2,0,-2,28,-4);c.set_source_rgb(0,0,0);c.set_line_width(4.5);c.stroke();c.restore()
def fpos(t):
    d=t-10.35;T_=3.6;k=cl(d/T_);A_=(1-k)**.6*110;return 790+(549-790)*k*k+A_*math.sin(d*3.4),700+(GY-519*SF-700)*(k*.92+.08*k*k)-16*abs(math.cos(d*3.4))*(1-k)-9*0,26*math.cos(d*3.4)*(1-k)**.5+4*k
ST=Image.new('RGBA',(W,H));ImageDraw.Draw(ST).text((40,1612),'@baepbaep_official',font=gaegu(32),fill=(165,165,165,255))
def _sf(im):
    a=np.array(im).astype(np.uint16);b=np.dstack([a[...,2-j]*a[...,3]//255 for j in range(3)]+[a[...,3]]).astype(np.uint8);return C.ImageSurface.create_for_data(bytearray(b.tobytes()),C.FORMAT_ARGB32,W,H)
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
        for i in range(round(SEC*60)):p.stdin.write(bytes(draw_fly(i/60).get_data()))
        p.stdin.close();assert p.wait()==0
    else:
        S=Image.new('RGB',(8*330,4*330),'white')                             # 날갯짓 한 번을 8칸으로 (각도 4가지)
        for r_,yw in enumerate((82,58,36,4)):
            for j in range(8):
                im,c=new();bird16(c,540,900,yw,scale=.6,rot=8 if yw>30 else 0,wings=wings_for(yw,cyc(j/8),span=1.2),feet=TUCK if yw>30 else dict(a=(-60,-20,40,20),b=(60,-20,40,20)))
                q=pil(im).crop((190,330,890,1030)).resize((330,330));S.paste(q,(j*330,r_*330),q)
        S.save('v1.png')
        T_=[.95,1.02,1.12,1.3,1.6,2.0,2.4,2.9,3.2,3.4,3.6,4.0,4.8,5.4,5.7,5.85,6.1,6.6,7.0,7.6,8.1,8.6,9.4,9.5,9.6,10.5,11.4,11.8,12.1,12.3,13.2,14.4]
        S=Image.new('RGB',(16*160,2*285),'gray')
        for i,t in enumerate(T_):S.paste(fimg(t).resize((158,281)),(i%16*160,i//16*285))
        S.save('v2.png')
