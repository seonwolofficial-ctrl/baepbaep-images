"""유행 릴스에서 배운 동작 8종. python3 clean_trend.py [video] → trend8.mp4. 32 문서 참고
눕기·구르기: roll(각도)이 몸이 바닥에 닿는 높이를 계산한다. 발은 몸에 붙어 같이 돈다(loose)."""
from clean_moves import *
import clean_kit as K
S8=.42;T8=6.0;R_=228.;D_=287.                                             # 몸 반지름, 발에서 몸 가운데까지(1024 그림)
def roll(rot,pivot=False,S=S8,sq=1):
    """바닥에서 기울거나 눕거나 뒤집힌 자세. pivot=True면 몸 가운데가 제자리, 아니면 발을 축으로 넘어간다"""
    a=math.radians(rot);cs,sn=math.cos(a),math.sin(a);u=max(0,R_-D_*cs)
    if cs<-.7:u+=(sq-1)*447*(-cs)
    return dict(rot=rot,up=u*S,lift=False,loose=True,x=-D_*sn*S if pivot else 0)
def topple(t,a,to=90,d=.62):
    """뻣뻣하게 넘어감: 처음엔 느리다가 확 빨라지고, 닿으면 두 번 작게 튄다"""
    if t<a:return 0.
    u=(t-a)/d
    if u<1:return to*(math.exp(3.6*u)-1)/(math.exp(3.6)-1)
    e=t-a-d;s=1 if to>0 else -1
    for n_,(L,h) in enumerate(((.2,13),(.13,4))):
        if e<L:return to-s*h*4*(e/L)*(1-e/L)
        e-=L
    return to
def hmph(t,a,s=1,hold_=.95):
    """흥!: 날개를 벌리며 한 발 톡 → 홱 돌아서서 턱 들고 딱 멈춤. s=1 오른쪽, -1 왼쪽"""
    d=t-a;b=.36+.13+hold_
    if d<0 or d>b+.22:return {}
    o=dict(yaw=key(d,(.36,0),(.49,112*s),(b,112*s),(b+.2,0)));o['tw']=cl(abs(o['yaw'])/40)
    if d<.4:
        k=key(d,(0,0),(.12,1),(.28,1),(.4,0));o.update(up=16*math.sin(math.pi*cl(d/.36)),rot=-9*s*k,sq=1+.05*k,eyes='smile' if .05<d else None,ft={('b' if s>0 else 'a'):(46*k*s,-52*k,-34*k)})
        if k>.12:o['arms']=dict(n=(-200-150*k,560-130*k),f=(200+150*k,560-130*k))
    if .45<d<b+.05:o.update(eyes='glare',blush=1,pitch=-20*key(d,(.45,0),(.55,1.25),(.66,1)),rot=(5*key(d,(.45,0),(.55,1.6),(.68,1),(b,1),(b+.1,0)))*s*-1,sq=jelly(d-.49,.1,36,14))
    return o
def m1(t):return B(t,hmph(t,.35,1),hmph(t,2.15,-1),hmph(t,3.95,1,1.1))
def cup(c,x,y,deg=0,fill=.7,s=1.,colr=(247,205,96)):
    """유리컵(1024 그림 좌표)"""
    c.save();c.translate(x,y);c.rotate(math.radians(deg));c.scale(s,s);c.move_to(-46,-62);c.line_to(46,-62);c.line_to(36,62);c.line_to(-36,62);c.close_path();c.set_source_rgb(1,1,1);c.fill_preserve();c.save();c.clip()
    if fill>0:c.rotate(-math.radians(deg));c.rectangle(-120,62-124*fill*(1 if abs(deg)<30 else .8),240,300);c.set_source_rgb(*[v/255 for v in colr]);c.fill()
    c.restore();c.move_to(-46,-62);c.line_to(46,-62);c.line_to(36,62);c.line_to(-36,62);c.close_path();c.set_source_rgb(0,0,0);c.set_line_width(12);c.stroke();c.restore()
def gulp(t,*A):
    s=1
    for a in A:
        d=t-a
        if 0<d<.3:s*=1+.05*math.sin(d/.3*2*math.pi)
    return dict(sq=s)
def m2(t):
    """홀짝: 컵을 내려다봄 → 들어 올려 꿀꺽꿀꺽 → 캬"""
    k=key(t,(.8,0),(1.15,1.06),(1.25,1),(2.55,1),(2.8,0));k2=key(t,(4.2,0),(4.45,1),(4.8,1),(5.05,0));q=max(k,k2*.8);x,y=226+28*q,596-104*q;f=key(t,(1.3,.78),(2.5,.34),(4.4,.34),(4.8,.2),(5.6,.2),(5.95,.78))
    p=mixp(B(t,dict(yaw=68)),gaze(t,(0,0,0),(.35,8,26),(.8,0,0)),dict(rot=-13*q,pitch=-20*q),gulp(t,1.35,1.68,2.0,2.3,4.5),blinks(t,.4,5.4),dict(arms=dict(n=(x-6,y+34),f=(x+34,y+10)),hold=lambda c:cup(c,x+8,y-6,-62*q,f)))
    if q>.5:p['lid']=.05
    if 2.9<t<3.75:p=mixp(p,ruffle(t,2.95,.4),dict(eyes='smile',sq=1+.03*math.sin((t-2.9)*3.7)))
    return p
def m3(t):
    """멀쩡한 척하다 픽: 굳음 → 휘청휘청(점점 크게) → 뻣뻣하게 넘어감 → 다리만 움찔"""
    p=B(t,dict(yaw=18,x=-60),blinks(t,.3));s=key(t,(.75,0),(2.0,1));A=2.45
    p=mixp(p,dict(rot=8*s*math.sin((t-.75)*5.8) if .75<t<A else 0,sq=1+.03*key(t,(.6,0),(.7,1),(5.4,1),(5.5,0))))
    if t>=A-.02 and t<5.42:
        r0=8*math.sin((A-.75)*5.8);r=topple(t,A)+r0*math.exp(-max(0,t-A)*7);p.update(rot=0);p=mixp(p,roll(r));p['lid']=key(t,(A+.55,1),(A+.7,.05));w=max(0,1-abs(t-3.95)/.22);p['kick']=t*7 if w>0 else None
        if p['kick'] is None:p.pop('kick')
    elif t>=5.42:p=mixp(p,dict(x=0),getup(t,5.42,90))
    return p
def getup(t,a,fr=90,d=.34,h=44):
    """벌떡: 누운 자리에서 튕겨 일어남"""
    u=(t-a)/d
    if u<0:return roll(fr)
    if u<1:
        r=fr*(1-sm(u));p=roll(r);p['up']=p['up']*(1-u*.3)+h*4*u*(1-u);p['sq']=1+.08*math.sin(math.pi*u);p['kick']=t*3;return p
    return dict(sq=jelly(t-a-d,.2,28,11))
def m4(t):
    """죽은 척: 누운 채 실눈 → 좌우 살핌 → 다시 질끈 → 아무도 없으면 벌떡"""
    p=B(t,dict(yaw=18,x=-60))
    if t<3.75:p=mixp(p,roll(90),dict(lid=key(t,(.7,.05),(.85,.5),(2.1,.5),(2.16,.05),(2.75,.05),(2.85,1),(3.7,1)),eye=snap(t,(0,0),(1.05,-13),(1.6,13),(2.1,0),(3.0,-13),(3.35,13)),look=.6*snap(t,(0,0),(1.05,-14),(1.6,14),(2.1,0),(3.0,-18),(3.35,18))))
    elif t<5.2:p=mixp(p,getup(t,3.75,90),gaze(t,(0,0,0),(4.35,-40,0),(4.75,34,0),(5.1,0,0)))
    else:p=mixp(p,roll(topple(t,5.2,90,.5)),dict(lid=key(t,(5.55,1),(5.65,.05))))
    return p
def m5(t):
    """휙 던져져서 철퍼덕: 빙글빙글 → 머리로 착지 → 거꾸로 멈춤 → 스르륵 옆으로 쿵"""
    a,b=.25,1.05;p=B(t,dict(yaw=22))
    if t<a:return mixp(p,dict(x=-900))
    if t<b:
        u=(t-a)/(b-a);r=-360+540*u;q=roll(r,True);g=roll(180,True)['up'];return mixp(p,q,dict(x=-330*(1-u),up=-q['up']+g*u+(-60)*(1-u)+105*4*u*(1-u),kick=t*3.4,sq=1.05))
    if t<3.1:
        s=jelly(t-b,.3,26,8);q=roll(180,True,sq=s);w=any(abs(t-c)<.17 for c in(1.95,2.5));o=mixp(p,q,dict(sq=s,lid=key(t,(b,.05),(b+.55,.05),(b+.6,1)),rot=3.5*math.sin((t-b)*13)*math.exp(-(t-b)*3)))
        if w:o['kick']=t*6
        return mixp(o,blinks(t,2.2))
    if t<5.1:r=180-topple(t,3.1,90,.75);return mixp(p,roll(r,True),dict(x=D_*S8*key(t,(3.1,0),(3.85,.75)),lid=key(t,(3.8,1),(3.86,.05),(4.2,.05),(4.3,1)),look=0),blinks(t,4.7))
    u=cl((t-5.1)/.36);x0=D_*S8*.75;q=roll(90-90*sm(u),True);q['up']+=30*4*u*(1-u);return mixp(p,q,dict(x=x0*(1-sm(cl((t-5.1)/.7)))),dict(sq=jelly(t-5.46,.16))) if u<1 else mixp(p,dict(x=x0*(1-sm(cl((t-5.1)/.7))),sq=jelly(t-5.46,.16)))
def m6(t):
    """푹 숙였다가 전력 질주: 점이 될 때까지 달려갔다가 다시 달려와 급정거"""
    a,b,c_,d=.95,2.75,3.25,4.75;z=key(t,(a,0),(a+.25,.12),(b,1)) if t<c_ else key(t,(c_,1),(d-.2,.02),(d,-.12),(d+.35,0));s=1/(1+4.2*z) if z>0 else 1-z
    yw=key(t,(.35,0),(.8,176)) if t<b else key(t,(b+.1,176),(c_,0));run=a<t<b or c_<t<d
    p=B(t,dict(yaw=yw,y=-235*(1-s) if s<1 else 40*(s-1),S=S8*s,tw=1))
    if .4<t<a:k=key(t,(.4,0),(.7,1),(a-.06,1),(a,0));p=mixp(p,dict(sq=1-.27*k,pitch=24*k,rot=3*math.sin(t*50)*k))
    if run:
        q=(t-(a if t<b else c_))*4.6;p=mixp(p,dict(walk=q,loose=True,gait=1.35,swing=44,up=abs(math.sin(q*2*math.pi))*15*s,rot=3*math.sin(q*2*math.pi)));p['eyes']='squint' if t>c_ else None
        if p['eyes'] is None:p.pop('eyes')
    elif t>=d:p=mixp(p,dict(sq=jelly(t-d,.27,24,8)),blinks(t,d+.55,d+.72))
    return p
def m7(t):
    """낄낄: 참다가 터져서 뒤로 넘어가 배 잡고 발 버둥(공식 표정 ㅋㅋㅋ)"""
    k=key(t,(1.05,0),(1.3,1.12),(1.42,1),(5.2,1),(5.5,0));L=key(t,(.3,0),(.45,.35),(1.0,.5),(1.3,1),(2.9,1),(3.2,.12),(3.6,.12),(3.75,1),(5.0,1),(5.2,0));w=math.sin(t*2*math.pi*6.2)
    r=(-27+7*math.sin(t*5.2)*L)*k;p=B(t,dict(yaw=14));x=44*k*S8
    q=roll(r);q['up']=max(0,-26*k)*S8
    if k>.02:p=mixp(p,q,dict(y=22*k*S8*2.0,x=x))
    p=mixp(p,dict(sq=1+.045*w*L,x=1.2*w*L));p['eyes']='squint' if L>.6 else 'smile' if L>.3 else None
    p['sway']=30*k+4*w*L                                                    # 꼬리가 바닥을 뚫지 않게 든다
    if k>.02:p['kick']=t*(3.6 if L>.5 else .8)
    if L>.1:p['arms']=dict(n=(-74,560+6*w*L),f=(84,556-6*w*L))
    if not p['eyes']:p.pop('eyes');p['lid']=.05 if 3.2<t<3.6 else 1
    return p
def m8(t):
    """몰래 톡톡: 이쪽저쪽 살핌 → 딴 데 보면서 날개만 뻗어 가루 넣기 → 휘파람 부는 척"""
    k=key(t,(1.5,0),(1.85,1.05),(1.95,1),(3.05,1),(3.25,0));j=0
    for a in(2.15,2.45,2.75):
        d=t-a
        if 0<d<.2:j+=math.sin(d/.2*2*math.pi)
    p=B(t,dict(yaw=58,x=-70),gaze(t,(0,0,0),(.4,-74,0),(.95,14,-4),(1.4,-70,-6),(3.35,-52,-30),(5.5,0,0)),dict(rot=7*k),tap(t,3.7,5.4,.42),blinks(t,1.0,3.5,4.6))
    if k>.03:
        x,y=196+140*k,560-158*k+9*j;p['arms']=dict(f=(x,y));p['hold']=lambda c:(c.save(),c.translate(x+10,y+14),c.rotate(math.radians(118*k+14*j)),c.rectangle(-22,-34,44,68),c.set_source_rgb(1,1,1),c.fill_preserve(),c.set_source_rgb(0,0,0),c.set_line_width(10),c.stroke(),c.restore()) and None
    return p
M8=[('흥!',m1),('홀짝 마시고 캬',m2),('멀쩡한 척하다 픽',m3),('죽은 척하며 살피기',m4),('던져져서 철퍼덕',m5),('전력 질주',m6),('배 잡고 웃기',m7),('몰래 톡톡 넣기',m8)]
def put(c,p,X,Y,S,sp):
    p=dict(p);sp=dict(sp);S=p.pop('S',S)
    if p.pop('loose',False):sp.pop('feet',None);p.pop('ft',None)
    pose_draw(c,p,X,Y,S,sp)
_Q={}
def extra(c,i,u,X,Y):
    """바닥에 놓인 컵과 가루"""
    if i!=7:return
    x=X+100;f=key(u,(2.2,0),(3.0,1),(5.4,1),(5.8,0));cup(c,x,Y-62*S8,0,.7,S8,tuple(247+(196-247)*f if j==0 else 205+(222-205)*f if j==1 else 96+(120-96)*f for j in range(3)))
    for a in(2.2,2.5,2.8):
        for n_ in range(4):
            d=u-a-n_*.03
            if 0<d<.24:c.arc(x-6+n_*4,Y-168*S8-28+560*d*d+40*d,3.2,0,7);c.set_source_rgb(.35,.35,.38);c.fill()
def frame8(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint();c.set_source_surface(LAB,0,0);c.paint();u=t%T8
    for i,(n,f) in enumerate(M8):
        if n not in _Q:_Q[n]=spring_of(f,T8,S8)
        X,Y=270+540*(i%2),510+415*(i//2);c.save();c.rectangle(540*(i%2),0,540,H);c.clip();extra(c,i,u,X,Y);put(c,f(u),X,Y,S8,_Q[n](u));c.restore()
    return s
def _lab():
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);d.text((540,150),'요즘 릴스에서 배운 동작',font=F(56,'Bold'),fill=(20,20,20,255),anchor='mm')
    for i,(n,_) in enumerate(M8):d.text((270+540*(i%2),510+415*(i//2)+52),n,font=F(36),fill=(90,90,90,255),anchor='mm')
    return im
def _sf(im):
    a=np.array(im).astype(np.uint16);b=np.dstack([a[...,2-j]*a[...,3]//255 for j in range(3)]+[a[...,3]]).astype(np.uint8);d=bytearray(b.tobytes());_KEEP.append(d);return C.ImageSurface.create_for_data(d,C.FORMAT_ARGB32,W,H)
_KEEP=[];LAB=_sf(_lab())
def strip(i,T,z=300):
    """한 동작을 여러 순간으로 늘어놓아 확인"""
    n,f=M8[i];Q=spring_of(f,T8,S8);Z=Image.new('RGB',(len(T)*z,z),'white')
    for j,t in enumerate(T):
        s=C.ImageSurface(C.FORMAT_RGB24,540,540);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint();extra(c,i,t,270,440);put(c,f(t),270,440,S8,Q(t))
        Z.paste(Image.fromarray(np.frombuffer(bytes(s.get_data()),np.uint8).reshape(540,540,4)[...,2::-1]).resize((z-2,z-2)),(j*z,0))
    return Z
if __name__=='__main__':
    if 'video' in sys.argv:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','trend8.mp4'],stdin=subprocess.PIPE)
        for i in range(int(T8*60)):s=frame8(i/60);p.stdin.write(bytes(s.get_data()))
        p.stdin.close();assert p.wait()==0
    else:
        TT=[(.2,.5,.7,.8,.87,1.2,2.4,2.7,3.0,3.8),(.3,.6,1.0,1.2,1.7,2.5,2.7,3.1,3.4,4.6),(.3,1.3,2.0,2.5,2.8,3.0,3.1,3.4,3.95,5.6),(.3,1.2,1.8,2.4,3.1,3.85,3.95,4.2,4.5,5.6),(.35,.55,.75,.95,1.1,1.3,2.0,3.6,4.0,5.3),(.3,.7,1.0,1.3,1.8,2.6,3.2,3.8,4.6,5.0),(.2,.7,1.1,1.25,1.6,2.0,3.4,4.2,5.35,5.8),(.3,.7,1.2,1.7,2.2,2.5,2.9,3.2,3.6,4.5)]
        A=Image.new('RGB',(2000,1600),'white')
        for i,T in enumerate(TT):A.paste(strip(i,T,200),(0,i*200))
        A.save('t8.png')
