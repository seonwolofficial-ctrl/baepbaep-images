"""흥! 삼총사(파일 이름은 처음 떼춤일 때 그대로). python3 clean_flock.py [video] → flock.mp4. 32 문서 참고
리듬: 뻥(1박) 그 발이 제자리로 쿵(2박) 흥!(3박) 정지(4박). 움직임은 앞에 몰고 한 묶음의 4분의 1은 딱 멈춘다. 원곡 Mafia In House 「Cundere」(136BPM)에 맞춤. 영상에는 소리가 없고 앱에서 곡을 얹는다.
곡의 박(인스타 기본 구간 기준, 초): 쿵 0.17 0.83 / 쿵 1.49 1.93 2.37 2.81 / 모으기 3.26 / 뻥 3.70 / 제자리 쿵 4.14 / 흥! 4.57, 그 뒤로 1.765초마다 반복. 마지막만 뻥 9.00 / 흥 9.66 / 흥 10.09.
흥은 60도만 돌아 얼굴이 보인다. 첫 흥! 무렵 친구 둘이 양옆에서 통통 뛰어 들어온다(많아야 3마리). 셋이 똑같이 춘다. 빡침 표시가 쿵과 흥에 맞춰 튀어나온다. 도입은 연말에 오르는 나이, 첫 발차기로 숫자를 찬다. '흥!' 글자는 없다(원곡이 말해 줌)."""
import sys,types
LONG='long' in sys.argv                                                    # long: 곡의 첫 쿵(0.17)부터 10.27초판. 기본: 앱이 틀어 주는 빠른 쿵쿵쿵쿵(곡의 1.49초)부터 8.83초판
_a=sys.argv;sys.argv=['x'];from clean_hmph import wings2,cr;sys.argv=_a
from clean_trend import *
from clean_trend import _sf
from clean_turn import col,hat_chain
from scipy.interpolate import PchipInterpolator
BT=.4412;SC=.86;I0=3.70/BT;NB=4;SEC=10.50                                    # 마지막 흥(9.66) 흥(10.09) 하고 0.5초쯤 멈췄다 끝낸다(10.53초에 곡의 다음 부분 시작). 시간은 박자로 센다. I0=첫 발차기(곡의 3.70초)
T0=0 if LONG else 1.49                                                    # 영상 0초 = 곡의 T0초(첫 쿵이 영상 0초). 사용자: 발차기가 살짝 느려 → 1.44에서 당김
KE=.20                                                                    # 발은 박보다 이만큼(박자 단위, 0.09초) 먼저 뻗고, 찬 지 0.27초 만에 제자리에 딛는다(기준 릴스 0.25초, 원본 춤 0.14~0.2초)
CHN=('x','up','sq','rot','yaw','look','pitch','fx','fy','tl','near','deg','fold')
O=(0,0,0,1.);SH=(68,1.)
def kick(s):
    """s=-1 화면 오른발(왼쪽으로 기댐), 1 화면 왼발. 0박에 정확히 뻗고 잠깐 버틴다"""
    return [(-.13, 8*s,0,1.000, 4*s,14*s,0, 1, 18,-34,-14,1.25,  2,0),(0.,12*s,5,1.050,10*s,15*s,0,-6, 66,-109,-95,2.0,-24,0),(.10,12*s,2,1.035,10*s,15*s,0,-5, 66,-108,-95,1.98,-19,0),(.27,12*s,0,1.028, 9*s,15*s,0,-4, 64,-105,-93,1.92,-17,0)]
def huh(s,a,fr,L=.50):
    """흥!: s=-1 왼쪽, 1 오른쪽. a=착지하는 박, fr=돌기 전 몸 방향, L=도는 데 쓰는 박(짧으면 확 돌아 보인다)"""
    g=62*s-fr
    return [(a-L, 0,0,.930,0,fr-4*s,-2*s, 4)+O+(36,.35),(a-.74*L, 2*s,6,.995,0,fr+g*.16,22*s,0)+O+(48,.62),(a-.48*L, 4*s,10,1.018,s,fr+g*.46,24*s,-4)+O+(60,.9),(a-.22*L, 8*s,6,1.015,2*s,fr+g*.80,12*s,-10)+O+SH,
            (a,10*s,0,.925,3*s,fr+g*.985,2*s,-13)+O+SH,(a+.13,10*s,0,1.018,4*s,65*s,0,-19)+O+SH,(a+.30, 9*s,0,1.000,3*s,62*s,0,-16)+O+SH]
def bar(s,last=False):
    """한 묶음. 한쪽 발만 쓴다(원본 춤과 같음): 0박 앞으로 뻥 → 1박 그 발이 제자리로 돌아와 쿵 → 2박에 흥, 그 뒤로 멈춤. 마지막 묶음은 반 박자 당겨서 흥(1.5박) 흥(2.5박)"""
    R=[(-.50,2,0,.940,2,-10,0,5)+O+(42,.45),(-.41,-1,1,.995,-1,-13,0,1,4,-20,-2,1.05,16,.05)]+[(r[0]-KE,)+r[1:] for r in kick(-1)[:3]]+[(.02,-11,0,1.02,-8,-15,0,-3,60,-96,-84,1.8,-12,.0)]
    R+=[(.18,-6,1,1.0,-4,-14,0,0,30,-50,-30,1.25,2,.0),(.31,0,2,1.0,-1,-13,0,1,6,-16,-3,1.05,16,.05),(.41,2,0,.905,1,-12,0,8)+O+(36,.10),(.54,2,0,1.018,1,-12,0,3)+O+(28,.06),(.70,2,0,1.,1,-12,0,4)+O+(30,.08)]
    if last:R+=huh(s,1.42,-9,.50)+huh(-s,2.30,60*s,.56)
    else:R+=[(.88,2,0,1.,1,-12,0,4)+O+(30,.08),(1.,2,0,.955,1,-12,0,7)+O+(36,.12),(1.12,2,0,1.012,1,-11,0,3)+O+(30,.10),(1.26,2,0,1.,1,-11,0,3)+O+(32,.12)]+huh(s,1.90,-9,.50)
    e=R[-1];R+=[(3.10,)+(e[1],0,1.0,e[4],e[5],0,-17)+O+SH,(3.22,e[1]*.6,0,.965,e[4]*.5,e[5]*.78,-20*s,-6)+O+SH,(3.34,0,2,.975,0,e[5]*.36,-14*s,0)+O+(58,.85)] if not last else [(9.,)+(e[1],0,1.0,e[4],e[5],0,-17)+O+SH]
    return R
DIR=(-1,-1,-1,-1)                                                          # 흥!은 계속 왼쪽, 맨 마지막만 오른쪽(원본 춤과 같음)
def stomp(b,s):
    """팔짱 낀 채 발 한 번 쿵. 곡이 바로 비므로 딱 멈춘다"""
    return [(b-.36,3*s,0,1.012,4*s,9*s,0,-1,6,-34,-2,1.05,68,1.),(b-.14,5*s,3,1.03,6*s,11*s,0,-4,12,-66,-8,1.2,62,1.),(b,0,0,.895,-2*s,9*s,0,7)+O+(60,1.),(b+.15,1*s,0,1.018,1*s,9*s,0,-3)+O+(70,1.),(b+.30,0,0,1.,0,9*s,0,-2)+O+SH]
# 도입(우리만의 부분): 연말이라 나이가 쿵마다 오른다. 쿵마다 하루씩 12월 24일(.17, 29.9781살) … 28일(2.37, 빡침) → 29일 쿵에 숫자가 떨어짐(2.81) → 바닥에서도 30일(3.26) 31일(3.48, 29.9973살) → 30살 되기 직전에 첫 뻥으로 찬다(3.70)
q_=lambda t:t/BT
def tick(t,yw,lk,rt,x,p=-14,dn=.93,hop=0):
    """숫자가 오를 때 움찔하고 올려다본다"""
    return [(t-.10,x*.6,0,1.,rt*.4,yw*.7,lk*.5,p+3)+O+SH,(t,x,0,dn,rt*.6,yw,lk,p+6)+O+SH,(t+.10,x,hop,1.025,rt,yw,lk,p-3)+O+SH,(t+.22,x,0,1.,rt,yw,lk,p)+O+SH]
INTRO=[(q_(a),)+tuple(r) for a,*r in [(0,0,0,1.,0,6,0,-4)+O+SH]+tick(.17,8,6,0,0)+[(.60,0,0,1.,0,8,6,-14)+O+SH]+tick(.83,-10,-12,-6,-4)+[(1.28,-4,0,1.,-6,-10,-12,-14)+O+SH]
 +tick(1.49,12,12,7,4,-15,.91,6)+tick(1.93,-9,-6,0,0,-10,.90)]
INTRO+=stomp(q_(2.37),1)+stomp(q_(2.81),-1)
INTRO+=[(I0-1.36,0,0,1.,0,-8,0,2)+O+SH,(I0-1.12,0,4,1.03,0,-6,0,-2)+O+(64,.7),(I0-1.,0,0,.93,0,-5,0,8)+O+(56,.15),(I0-.82,0,0,1.015,0,-6,0,4)+O+(46,0.),(I0-.6,0,0,1.,0,-7,0,4)+O+(46,0.)]
def curves():
    R=list(INTRO)
    for n in range(NB):
        B_=bar(DIR[n],n==NB-1)
        R+=[(I0+n*4+r[0],)+tuple(r[1:]) for r in B_]
    R=np.array(R,float);assert (np.diff(R[:,0])>0).all(),R[:-1][np.diff(R[:,0])<=0]
    return {k:PchipInterpolator(R[:,0]*BT,R[:,i+1],extrapolate=True) for i,k in enumerate(CHN)}
LAG=dict(look=-.015,deg=.02,fold=.015,rot=.008)
def maker(CV):
    val=lambda k,t:float(CV[k](min(max(t-LAG.get(k,0),0),SEC+1)))
    def f(t):
        p={k:val(k,t) for k in('x','up','sq','rot','yaw','look','pitch','near')};p['up']=max(0,p['up']);p['tw']=cl(abs(p['yaw'])/11)
        p['ft']=dict(a=(val('fx',t),val('fy',t),val('tl',t)));p['front']=val('fy',t)<-40 and val('tl',t)<-30
        d,g=val('deg',t),cl(val('fold',t));v=(val('deg',t+.01)-val('deg',t-.01))/.02;p['_w']=(d,g,cl(-v*.02,-18,18))
        return p
    return f
MAIN=maker(curves());SM=spring_of(MAIN,SEC,SC)
# 자리: (가로, 앞뒤, 들어오는 묶음). 많아야 3마리. 앞 가운데가 주인공, 뒤 양옆에 친구 둘. 서로 닿지 않게(꼬리까지)
SPOT=[(0,0,0),(-440,-640,1),(440,-640,1)]
PROP=({},dict(glasses=True),dict(santa=1))                                # 앞=그대로, 뒤 왼쪽=안경(인티제), 뒤 오른쪽=산타모자(사용자 지정)
g_=np.random.default_rng(3);OFF=[0]+[float(v) for v in g_.uniform(-.010,.012,len(SPOT)-1)]
# 친구 등장: 화면 양옆에서 통통 뛰어 들어온다(사용자: 위에서 갑자기 떨어지는 것보다 옆에서 등장하는 게 자연스러움). 착지는 모두 반 박에 맞고, 왼쪽이 1/4박 먼저
from clean_moves import hops
def hop_list(lands,dirn,last):
    """lands=착지하는 박, dirn=가는 쪽(1 오른쪽), last=마지막에 서는 각도. 거리와 높이는 들쭉날쭉하게"""
    o=[]
    for k,(b,dx,h) in enumerate(zip(lands,(196,184,168,134),(56,46,52,34))):
        A=.175 if k<3 else .19;o.append(((I0+b)*BT-A,A,dx*dirn,(76*dirn,70*dirn,64*dirn,last)[k],h))
    return o
COME=[None,(hop_list((1.25,1.75,2.25,2.75),1,26),1,2.85),(hop_list((1.5,2.,2.5,3.),-1,-48),-1,3.02)]       # (뜀 목록, 가는 쪽, 춤에 합류하기 시작하는 박)
def friend(i):
    H,dn,jb=COME[i];D=sum(h[2] for h in H)
    def f(t):
        M=MAIN(t);w=sm(cl((t/BT-I0-jb)/(3.36-jb)))
        if w>=1:return M
        h=hops(t,H,76*dn);air=cl(h.get('up',0)/40);y_=h['yaw']
        p=dict(x=h['x']-D,up=h.get('up',0),sq=1+(h['sq']-1)*.5,rot=dn*4*air,yaw=y_,look=0,pitch=-6*air,near=1.);p={k:v*(1-w)+M[k]*w for k,v in p.items()}
        p['tw']=cl(abs(p['yaw'])/11);p['ft']={'a':tuple(v*w for v in M['ft']['a'])};p['front']=False;p['_w']=tuple(a*(1-w)+b*w for a,b in zip((68,1.,0),M['_w']))
        return p
    return f
FR=[MAIN,friend(1),friend(2)];SMS=[SM,spring_of(FR[1],SEC,SC),spring_of(FR[2],SEC,SC)]
SHOW=[None]+[COME[i][0][0][0]-.03 for i in(1,2)]                           # 이때부터 그린다(아직 화면 밖). 착지 눌림은 hops의 절반만 쓴다(연달아 뛰면 납작함이 튀어 보임)
def cam(b):return .58,1265                                                # 화면 크기는 처음부터 끝까지 하나. 컷도 줌도 없다(사용자: 갑자기 세명으로 바뀔 때 전환이 부자연스러워)
HATS=hat_chain(lambda t:FR[2](t)['yaw']+FR[2](t)['look']*.5,SEC,lambda t:FR[2](t)['up']/SC+(FR[2](t)['sq']-1)*440)      # 다섯 마디 모자. 뛰어 들어올 때도 출렁인다
# 빡침 표시(공식 표정 13의 십자 모양): (뜨는 박, 사라지는 박, 머리의 어느 쪽, 다시 튀는 박들). 얼굴 반대쪽 머리 위
ANGER=[(q_(2.37),I0-.4,1,(q_(2.81),I0-1))]+[(I0+n*4+1.9,I0+n*4+3.15,-DIR[n],()) for n in range(NB-1)]+[(I0+NB*4-2.58,I0+NB*4-2.2,-DIR[-1],()),(I0+NB*4-1.7,99,DIR[-1],())]
def anger(c,x,y,s,rot=8):
    c.save();c.translate(x,y);c.rotate(math.radians(rot));c.scale(s,s)
    c.arc(0,0,24,0,7);col(c,(0,0,0));c.fill()
    for w,k in((33,(0,0,0)),(16,(241,85,109))):
        for q in range(4):c.save();c.rotate(q*math.pi/2);c.move_to(-11,-47);c.curve_to(-12,-14,-14,-12,-47,-11);c.restore();col(c,k);c.set_line_width(w);c.stroke()
    c.restore()
def txt(s,f,k=(20,20,20)):
    a=Image.new('RGBA',(W,H));ImageDraw.Draw(a).text((540,960),s,font=f,fill=(*k,255),anchor='mm',stroke_width=round(f.size*.075),stroke_fill=(255,255,255,255));return _sf(a)
def put_t(c,T,x=0,y=0,s=1):
    if s<.03:return
    c.save();c.translate(x,y);c.scale(s,s);c.translate(-540,-960);c.set_source_surface(T,0,0);c.paint();c.restore()
pop=lambda e:key(e,(0,.3),(.06,1.16),(.12,1)) if e>0 else 0
# 나이는 실제로 계산한다: 1월 1일에 1살 오르고 그 사이는 날마다 똑같이(1/365) 오른다. 그날 0시 기준. 12-24 = 29+357/365
from datetime import date
def age_on(d,base=29):y0=date(d.year,1,1);return base+(d-y0).days/(date(d.year+1,1,1)-y0).days
DAYS=[(a,date(2026,12,24+i)) for i,a in enumerate((.17,.83,1.49,1.93,2.37,2.81,3.26,3.48) if LONG else (1.49,1.93,2.15,2.37,2.59,2.81,3.26,3.44))]      # 쿵마다 하루. 3.70의 뻥이 1월 1일(30살) 직전
D0=DAYS[0][0]
AGE=[(a,txt(f'{age_on(d):.4f}살',F(166,'Bold'),(20,20,20) if a<2.3 else (226,50,72))) for a,d in DAYS]
DATE=[(a,txt(f'{d.month}월 {d.day}일',F(76,'Bold'),(90,90,90))) for a,d in DAYS]
T_UP=txt(f'{1/365:.4f}',F(56,'Bold'),(226,50,72))
def age(c,t):
    if t<(.12 if LONG else 0) or t>4.3:return
    T,a0=next((T,a) for a,T in reversed(AGE) if t>=a-.04 or a==D0);e=t-a0+.04
    k=key(e,(0,(.4 if LONG else .9) if a0==D0 else .86),(.05,1.2),(.13,1));n=sum(t>=a for a,_ in AGE)
    x,y,rt,s=540,690-8*min(n,5),0,k
    if t>2.37:x+=5*math.sin(t*95)*(t<2.81)                                     # 화가 난 숫자처럼 부들부들
    if t>2.81:
        e=t-2.81;G=1214;f=cl(e/.33);y=650+(G-650)*f*f;x=540+42*f;rt=-7*f;s=k*(1-.45*f)
        if e>.33:g=e-.33;y=G-32*max(0,math.sin(cl(g/.12)*math.pi))*(g<.12);rt=-7+4*sm(cl(g/.12))
    if t>3.585:e=t-3.585;x=582+1650*e;y=1214-2700*e+1500*e*e;rt=-3+900*e;s=.55+1.4*e
    c.save();c.translate(x,y);c.rotate(math.radians(rt));put_t(c,T,s=s);c.restore()
    D=next(T for a,T in reversed(DATE) if t>=a-.04 or a==D0)
    if t<3.80:put_t(c,D,540,492,(pop(t-.13) if LONG else 1)*key(t-a0+.04,(0,.94),(.05,1.07),(.12,1))*(1-sm(cl((t-3.61)/.08))))     # 날짜는 위에 계속 떠 있다
    if t<2.81:
        if t>D0+.3:                                                            # 오를 때마다 빨간 ▲0.01
            u=key(e,(0,0),(.05,1.15),(.11,1),(.34,1),(.42,0))
            if u>.05:
                c.save();c.translate(872,y-128-18*cl(e/.4));c.scale(u,u);put_t(c,T_UP,24,0);c.move_to(-112,18);c.line_to(-90,-20);c.line_to(-68,18);c.close_path();col(c,(226,50,72));c.fill();c.restore()
_k=Image.new('RGBA',(W,H));ImageDraw.Draw(_k).text((40,1612),'@baepbaep_official',font=gaegu(32),fill=(165,165,165,255));MARK=_sf(_k)
ORD=sorted(range(len(SPOT)),key=lambda i:SPOT[i][1])
BR=((1.43,0),(1.55,.35),(1.88,.35),(2.0,.65),(2.25,.65),(2.36,1)) if LONG else ((1.88,0),(1.98,.5),(2.22,.6),(2.36,1))
CUTE=3.86                                                                 # 숫자를 차고 발을 딛는 순간부터 귀여운 얼굴(사용자: 첨에 빡친 표정, 그다음은 귀엽게 해야 웃김)
FACE='basic'                                                              # basic: 처음부터 끝까지 기본 표정(사용자: 첨부터 그냥 기본 표정으로 해보자) / 'flip': 빡침 → 귀여움 반전
def face(t):
    if FACE=='basic':return {}
    if t<CUTE:return dict(brow=None if t<BR[0][0] else key(t,*BR))
    return dict(cheek=key(t,(CUTE,.3),(CUTE+.06,1.2),(CUTE+.13,1)),**(dict(eyes='smile') if t<CUTE+.42 else {}))     # 딛자마자 방긋(^ ^) → 초롱초롱한 점 눈 + 발그레한 볼
def draw_f(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint();c.set_source_surface(MARK,0,0);c.paint()
    b=t/BT;S,Y=cam(b)
    for i in ORD:
        x,z,n=SPOT[i]
        if n and t<SHOW[i]:continue
        u=max(0,t+OFF[i]);p=dict(FR[i](u));p.update(face(t));p.update(PROP[i]);p.update(dict(santa=HATS(t)) if 'santa' in p else {});d,g,bd=p.pop('_w');q=dict(SMS[i](u))
        if g<.999:p['wings']=wings2(p['yaw'],d,d,g,bd)
        f=S/SC;p['x']*=f;p['up']*=f;pose_draw(c,mixp(p,blinks(t,1.08 if LONG else 1.70,(I0+6.75+(i*.61)%.6)*BT)),540+x*S,Y+z*S,S,q)
        for a0,a1,sd,re in ANGER:
            e,o=(b-a0)*BT,(a1-b)*BT
            if e>0 and o>0 and not(n and b<I0+3.4):
                k=key(e,(0,.3),(.05,1.35),(.12,1))*cl(o/.05)
                for v in re:k*=1+.32*key((b-v)*BT,(-.01,0),(.04,1),(.14,0))
                mx,my=(302,372) if 'santa' in p else (172,478)          # 모자 쓴 애는 테두리·방울을 피해 볼 옆에
                anger(c,540+x*S+p['x']+sd*mx*S,Y+z*S-p['up']-(my+(q.get('sq',1)-1)*400)*S,S*1.2*k)
    age(c,t)
    return s
def img(t):s=draw_f(t);return Image.fromarray(np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)[...,2::-1])
if __name__=='__main__':
    if 'video' in sys.argv:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-an','-movflags','+faststart','flock.mp4'],stdin=subprocess.PIPE)
        for i in range(round((SEC-T0)*60)):s=draw_f(T0+i/60);p.stdin.write(bytes(s.get_data()))
        p.stdin.close();assert p.wait()==0
    else:
        A=[q_(v) for v in(.1,.2,.95,1.6)]+[I0-5+k for k in(-.36,-.14,0,.3,.64,.86,1,1.3,2.86,3,3.3,3.88,4,4.3)]+[I0+k for k in(-.27,0,.45,1,1.7,2,2.5,3.3)]+[I0+4,I0+6.1,I0+6.7,I0+7.2,I0+9,I0+10.1]+[I0+8+k for k in(2.6,3.1,3.4,5.,6.1,6.7,7.1,7.4)]
        S=Image.new('RGB',(10*200,4*280),'gray')
        for i,b in enumerate(A):S.paste(img(b*BT).crop((0,250,1080,1750)).resize((198,275)),(i%10*200,i//10*280))
        S.save('fl.png');print('길이',SEC)
