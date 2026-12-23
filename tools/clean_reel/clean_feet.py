"""뱁뱁이 발 동작 8종. python3 clean_feet.py [video] → feet8.mp4. 32 문서 참고
걷기·돌기·고쳐 딛기는 clean_moves.steps()가 몸 움직임에서 자동으로 만든다. 까딱·동동 같은 발짓만 따로 부른다."""
from clean_moves import *
T8=6.0;S8=.44
def wander(t,K):
    """미끄러지듯 이어지는 이동: K=(시각,x)…"""
    return dict(x=key(t,*K))
def c1(t):return B(t,wander(t,((.6,-80),(2.2,90),(3.4,90),(5.0,-80))),dict(yaw=key(t,(.4,20),(.8,84),(2.1,84),(2.35,20),(3.2,20),(3.6,-84),(4.9,-84),(5.2,20)),rise=7,rot=2.2*math.sin(t*26)*(1 if .7<t<2.2 or 3.5<t<5 else 0)),blinks(t,2.5,3.2))
def c2(t):
    y=key(t,(.6,0),(1.9,88),(2.5,88),(4.4,-60),(5.0,-60),(5.8,-14))      # 정면을 지나 반대로 돌 때 꼬리는 몸 뒤로 숨었다 나온다
    return B(t,dict(yaw=y,tw=cl(abs(y)/28) if 2.5<t<4.4 else 1,look=key(t,(.45,0),(.75,26),(1.8,0),(2.4,0),(2.7,-28),(4.2,0))),blinks(t,.7,2.6,5))
def c3(t):return B(t,dict(yaw=30,lid=.45 if 1<t<5 else 1),tap(t,.7,5.2,.42),blinks(t,.6,5.3))
def c4(t):k=key(t,(.8,0),(1.15,1),(2.6,1),(2.8,0),(3.5,0),(3.8,1),(4.9,1),(5.1,0));return B(t,dict(yaw=62),tiptoe(k),gaze(t,(0,0,0),(.75,4,-34),(2.8,0,0),(3.45,4,-34),(5.1,0,0)),dict(rot=1.5*math.sin(t*11)*k,arms=dict(n=(215+75*k,560-60*k))) if k>.05 else {})
def c5(t):return B(t,dict(yaw=80),strain(t,.8,4.6,-13),scrabble(t,.9,4.6),dict(arms=dict(n=(322,500),f=(336,470))) if .5<t<4.9 else {})
def c6(t):return B(t,dict(yaw=16),stomp(t,.7,2.6),stomp(t,3.4,5.3,.13),dict(lid=.3) if .7<t<2.6 or 3.4<t<5.3 else {})
def c7(t):return B(t,dict(yaw=24),one_leg(t,.8,4.9),dict(lid=key(t,(1.6,1),(2.6,.05),(4.5,.05),(4.7,1))))
def c8(t):return B(t,dict(yaw=40),scratch(t,.8,2.4),ruffle(t,2.8),scratch(t,3.8,5.0))
F8=[('총총 잔걸음',c1),('제자리에서 돌기',c2),('발 까딱까딱',c3),('까치발',c4),('버티며 버둥버둥',c5),('동동 구르기',c6),('한 발로 서기',c7),('발로 머리 긁기',c8)]
_Q={}
def frame8(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint();c.set_source_surface(LAB,0,0);c.paint();u=t%T8
    for i,(n,f) in enumerate(F8):
        if n not in _Q:_Q[n]=spring_of(f,T8,S8)
        X,Y=270+540*(i%2),500+420*(i//2)
        if i==4:shape_wall(c,X+158,Y)
        pose_draw(c,f(u),X,Y,S8,_Q[n](u))
    return s
def shape_wall(c,x,y):
    import clean_kit as K;K.rnd.seed(3);shape(c,[(x,y-210),(x+70,y-210),(x+70,y),(x,y)],(155,184,196),r=10,lw=6);shape(c,[(x-12,y-150),(x-12,y-80)],None,False,lw=11)
def _lab():
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);d.text((540,140),'5. 발',font=F(54,'Bold'),fill=(20,20,20,255),anchor='mm')
    for i,(n,_) in enumerate(F8):d.text((270+540*(i%2),500+420*(i//2)+58),n,font=F(36),fill=(90,90,90,255),anchor='mm')
    a=np.array(im).astype(np.uint16);b=np.dstack([a[...,2-j]*a[...,3]//255 for j in range(3)]+[a[...,3]]).astype(np.uint8);return C.ImageSurface.create_for_data(bytearray(b.tobytes()),C.FORMAT_ARGB32,W,H)
LAB=_lab()
def img(t):return Image.fromarray(np.frombuffer(bytes(frame8(t).get_data()),np.uint8).reshape(H,W,4)[...,2::-1])
def zoom(i,T,out):
    n,f=F8[i];Z=Image.new('RGB',(len(T)*300,300),'white');Q=spring_of(f,T8,.53)
    for j,t in enumerate(T):
        s,c=new();c.save();c.translate(540,900);c.scale(1.6,1.6);p=f(t);p['x']=0
        pose_draw(c,p,0,0,.53,Q(t));c.restore();a=pil(s).crop((300,480,780,960)).resize((300,300));Z.paste(a,(j*300,0),a)
    return Z
if __name__=='__main__':
    if 'video' in sys.argv:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','feet8.mp4'],stdin=subprocess.PIPE)
        for i in range(int(T8*60)):s=frame8(i/60);p.stdin.write(bytes(s.get_data()))
        p.stdin.close();assert p.wait()==0
    else:stills(img,(.3,1.0,1.1,1.25,1.5,1.9),'g1.png',420)
