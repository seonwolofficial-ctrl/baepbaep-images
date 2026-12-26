"""「잠든 행성」 정지 화면: 지평선 / 방 / 일식. 우주는 무늬 없이 빛 하나로만 그린다. 뱁뱁이는 clean_turn.bird16 그대로"""
import sys
_a=sys.argv;sys.argv=['x']
from clean_turn import *
sys.argv=_a
import cairocffi as C
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, gaussian_filter1d as g1
W,H=1080,1920
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-DemiLight.ttc',42,index=1)
mk=ImageFont.truetype('gaegu-latin.ttf',32) if os.path.exists('gaegu-latin.ttf') else gaegu(32)
def layer(fn):
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);fn(c)
    b=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4).astype(np.float32);return b[...,2::-1],b[...,3:]/255
def over(im,L):return im*(1-L[1])+L[0]
def limb(crest,R,gain=1,lx=430,spread=520,air=1):
    """둥근 지평선에 걸린 빛. 가장자리는 희고 날카롭게, 안쪽은 푸르게 스러지고, 바깥에는 아주 얇은 공기층"""
    cy=crest+R;d=R-np.hypot(xx-540,yy-cy)                                   # +면 안쪽
    side=np.exp(-((xx-lx)/spread)**2)
    ins=np.clip(d+.5,0,1);z=np.maximum(d,0)
    hot=np.exp(-z/3.2)*side**1.2;mid=np.exp(-z/17)*side;deep=np.exp(-z/95)*side**.8;vast=np.exp(-z/330)*side**.6
    A=ins[...,None]*(hot[...,None]*np.array([235,238,240.])+mid[...,None]*np.array([64,104,160.])+deep[...,None]*np.array([13,30,66.])+vast[...,None]*np.array([4,8,20.]))
    o=np.maximum(-d,0);a=(1-ins)*side**1.6
    A+=air*a[...,None]*(np.exp(-o/5)[...,None]*np.array([90,130,190.])+np.exp(-o/26)[...,None]*np.array([20,40,82.])+np.exp(-o/120)[...,None]*np.array([4,8,20.]))
    return A*gain,ins
def finish(im,line,fn):
    im=im+np.random.default_rng(1).normal(0,1.0,(H,W,1))                    # 어두운 곳에 띠가 안 생기게 아주 고운 입자
    q=Image.fromarray(np.clip(im,0,255).astype(np.uint8));d=ImageDraw.Draw(q)
    d.text((540,1440),line,font=f,fill=(206,212,224),anchor='mm');d.text((40,1610),'@baepbaep_official',font=mk,fill=(88,94,108),anchor='lm');q.save(fn);return q
S=.80;TOP=690;GY=TOP+S*(757-246);CR=950
def bird_(c,**k):bird16(c,540,GY,0,scale=S,tw=0,wings=(lambda *a:None,lambda *a:None),**k)      # 이불 속이라 꼬리와 옆 날개는 안 보인다
def horizon(line='여기, 작은 행성이 하나 있습니다.',peek=False,fn='s1.png',up=0):
    A,ins=limb(1130-up,1700,1.0,lx=400,spread=470);im=np.array([2,3,7.])+A
    if peek:                                                                # 지평선 너머로 머리털 두 가닥
        im=im+(np.exp(-(((xx-540)/330)**2+((yy-1090)/210)**2))*(1-ins))[...,None]*np.array([40,54,90.]);q=layer(lambda c:bird16(c,540,1130+1.5*(757-256),0,scale=1.5,tw=0,wings=(lambda *a:None,)*2));k=(1-ins)[...,None];im=over(im,(q[0]*k,q[1]*k))
    return finish(im,line,fn)
PRAY=[(-216,506),(-176,498),(-130,501),(-84,514),(-40,534),(-2,558),(12,577),(2,590),(-16,588),(-29,580),(-22,596),(-29,611),(-50,617),(-78,611),(-124,607),(-168,594),(-206,566)]
def room():
    im=np.zeros((H,W,3),np.float32)+np.array([5,7,14.],np.float32)
    g=np.exp(-(((xx-540)/430)**2+((yy-800)/400)**2))[...,None];im=im+g*np.array([44,56,88.])      # 폰 빛이 벽에 번진 자리
    im=over(im,layer(lambda c:bird_(c,lid=.42,eyey=5)))
    def phone(c):
        c.translate(540,GY);c.scale(S,S);c.translate(0,-757)
        x0,y0,w,h,r=-62,476,124,176,20
        c.new_path()
        for a,b,t in((x0+w-r,y0+r,-90),(x0+w-r,y0+h-r,0),(x0+r,y0+h-r,90),(x0+r,y0+r,180)):c.arc(a,b,r,math.radians(t),math.radians(t+90))
        c.close_path();c.set_source_rgb(.13,.15,.20);c.fill_preserve();c.set_source_rgb(0,0,0);c.set_line_width(12);c.stroke()
        c.arc(x0+30,y0+32,9,0,7);c.set_source_rgb(.04,.05,.07);c.fill()
        for m in(-1,1):
            P=[(x*m+(-m*44),y+22) for x,y in PRAY];P=[(-m*330,P[0][1]-6)]+P+[(-m*330,P[-1][1]+6)]      # 날개 뿌리는 몸 끝까지 채우고 단면이 안 보이게 몸 안으로만 그린다
            c.save();body_path(c,236);c.clip();c.new_path();[c.line_to(*q) for q in cr(P)];paint(c,PINK);c.restore()
        c.save();c.rectangle(-400,440,800,400);c.clip();c.new_path();body_path(c,236);paint(c);c.restore()
    im=over(im,layer(phone))
    A,ins=limb(CR,760,.92,lx=540,spread=330,air=0);im=im*(1-ins[...,None])+(A+np.array([4,6,14.]))*ins[...,None]
    return finish(im,'이제, 우주의 끝으로 떠나 보겠습니다.','s2.png')
def eclipse():
    rgb,a=layer(lambda c:bird_(c,lid=0));m=a[...,0]
    d=edt(m<.5).astype(np.float32);cx,cy=540,TOP+S*(440-246)
    th=np.arctan2(yy-cy,xx-cx);n=2048;R=np.random.default_rng(12)
    def fil(sg):v=g1(R.normal(size=n),sg,mode='wrap');v=(v-v.mean())/v.std();return np.interp((th+np.pi)/(2*np.pi)*n,np.arange(n),v).astype(np.float32)
    ray=np.exp(.22*fil(60)+.13*fil(16)+.08*fil(5))                          # 코로나의 결
    k=.72+.28*np.cos(th+2.2)                                                # 빛이 조금 더 센 쪽
    L=np.exp(-d/2.6)[...,None]*np.array([255,250,240.])+(np.exp(-d/15)*ray**.5)[...,None]*np.array([150,168,205.])+(np.exp(-d/62)*ray**1.5)[...,None]*np.array([62,84,132.])+(np.exp(-d/190)*ray**2)[...,None]*np.array([14,22,44.])
    im=np.array([2,3,7.])+L*k[...,None];im*=(1-m)[...,None]
    A,ins=limb(CR,760,.42,lx=540,spread=250,air=0);im=im*(1-ins[...,None])+(A+np.array([1,2,5.]))*ins[...,None]
    return finish(im,'우주의 끝을 본 사람은, 아직 없습니다.','s3.png')
def noise(sc,seed,oct=5):
    R=np.random.default_rng(seed);o=np.zeros((H,W),np.float32);a=1
    for i in range(oct):
        h,w=int(H/sc)+3,int(W/sc)+3;q=Image.fromarray(R.normal(size=(h,w)).astype(np.float32)).resize((W,H),Image.BICUBIC);o+=a*np.asarray(q);a*=.55;sc/=2
    return (o-o.mean())/o.std()
def dream():
    """꿈: 이 장면에만 깊은 파랑과 별빛을 쏟는다. 글자·선·도형 없음"""
    n1,n2,n3=noise(520,3),noise(300,9),noise(210,21)
    ax=540+150*np.sin((yy-200)/420)+70*n1;band=np.exp(-((xx-ax)/235)**2)*(1/(1+np.exp((yy-1120)/90)))      # 머리 위로 피어오르는 별 먼지
    dust=band*np.exp(.34*n2+.26*noise(90,31,6))/(1+.45*band*np.exp(.34*n2));dark=np.clip(1-.55*np.exp(-((xx-ax-18*n3)/46)**2)*np.clip(.7+.5*n3,0,1.4),.2,1)
    im=np.array([3,6,18.])+(np.exp(-((xx-540)/620)**2-((yy-640)/760)**2)*np.exp(.18*n1))[...,None]*np.array([8,26,72.])
    im=im+(dust*dark)[...,None]*np.array([16,52,112.])+(np.minimum(dust*dark,1.5)**2.2)[...,None]*np.array([26,34,34.])
    im=im+(np.exp(-((xx-ax-120)/170)**2-((yy-520)/330)**2)*np.exp(.2*n3))[...,None]*np.array([24,10,38.])
    R=np.random.default_rng(5);L=np.zeros((H,W,3),np.float32);dens=(dust*dark);pk=dens.max()
    def star(x,y,r,c,b):
        w=int(r*9)+3;X,Y=int(x),int(y);x0,x1,y0,y1=max(0,X-w),min(W,X+w+1),max(0,Y-w),min(H,Y+w+1)
        q=np.hypot(xx[y0:y1,x0:x1]-x,yy[y0:y1,x0:x1]-y);L[y0:y1,x0:x1]+=((np.exp(-(q/(r*.8))**2)+.20*np.exp(-q/(r*1.9)))*b)[...,None]*np.array(c,np.float32)
    C_=((190,220,255),(235,242,255),(120,190,255),(255,226,190))
    for i in range(26000):
        x,y=R.uniform(0,W-1),R.uniform(0,1250)
        if R.random()<.07+1.0*dens[int(y),int(x)]/pk:star(x,y,.75+.5*R.random(),C_[R.choice(4,p=[.4,.25,.27,.08])],.18+.55*R.random()**2)
    for i in range(130):
        x,y=R.uniform(0,W-1),R.uniform(0,1100);star(x,y,1.3+2.4*R.random()**4,C_[R.choice(4,p=[.35,.3,.25,.1])],.6+.4*R.random())
    im=im+L
    im=over(im,layer(lambda c:bird_(c,lid=0)))
    A,ins=limb(CR,760,.55,lx=540,spread=360,air=0);im=im*(1-ins[...,None])+(A+np.array([3,6,18.]))*ins[...,None]
    return finish(im,'다들, 그 전에 잠들었습니다.','s4.png')
def dream_parts():
    """꿈: 이 장면에만 깊은 파랑과 별빛을 쏟는다. 글자·선·도형 없음"""
    n1,n2,n3=noise(520,3),noise(300,9),noise(210,21)
    ax=540+150*np.sin((yy-200)/420)+70*n1;band=np.exp(-((xx-ax)/235)**2)*(1/(1+np.exp((yy-1120)/90)))      # 머리 위로 피어오르는 별 먼지
    dust=band*np.exp(.34*n2+.26*noise(90,31,6))/(1+.45*band*np.exp(.34*n2));dark=np.clip(1-.55*np.exp(-((xx-ax-18*n3)/46)**2)*np.clip(.7+.5*n3,0,1.4),.2,1)
    im=np.array([3,6,18.])+(np.exp(-((xx-540)/620)**2-((yy-640)/760)**2)*np.exp(.18*n1))[...,None]*np.array([8,26,72.])
    im=im+(dust*dark)[...,None]*np.array([16,52,112.])+(np.minimum(dust*dark,1.5)**2.2)[...,None]*np.array([26,34,34.])
    im=im+(np.exp(-((xx-ax-120)/170)**2-((yy-520)/330)**2)*np.exp(.2*n3))[...,None]*np.array([24,10,38.])
    R=np.random.default_rng(5);LS=[np.zeros((H,W,3),np.float32) for _ in range(3)];L=LS[0];dens=(dust*dark);pk=dens.max()
    def star(x,y,r,c,b,L):
        w=int(r*9)+3;X,Y=int(x),int(y);x0,x1,y0,y1=max(0,X-w),min(W,X+w+1),max(0,Y-w),min(H,Y+w+1)
        q=np.hypot(xx[y0:y1,x0:x1]-x,yy[y0:y1,x0:x1]-y);L[y0:y1,x0:x1]+=((np.exp(-(q/(r*.8))**2)+.20*np.exp(-q/(r*1.9)))*b)[...,None]*np.array(c,np.float32)
    C_=((190,220,255),(235,242,255),(120,190,255),(255,226,190))
    for i in range(26000):
        L=LS[i%3]
        x,y=R.uniform(0,W-1),R.uniform(0,1250)
        if R.random()<.07+1.0*dens[int(y),int(x)]/pk:star(x,y,.75+.5*R.random(),C_[R.choice(4,p=[.4,.25,.27,.08])],.18+.55*R.random()**2,L)
    for i in range(130):
        x,y=R.uniform(0,W-1),R.uniform(0,1100);L=LS[i%3];star(x,y,1.3+2.4*R.random()**4,C_[R.choice(4,p=[.35,.3,.25,.1])],.6+.4*R.random(),L)
    u=lambda v:np.clip(v+np.random.default_rng(2).random((H,W,1))-.5,0,255).astype(np.uint8)
    return u(im),[np.clip(q,0,255).astype(np.uint8) for q in LS]
if __name__=='__main__':
    Q=[horizon(),room(),eclipse(),dream()];c=Image.new('RGB',(W*4+120,H),(60,62,68))
    for i,q in enumerate(Q):c.paste(q,(i*(W+40),0))
    c.resize((2220,960),Image.LANCZOS).save('/home/claude/work/잠든행성_정지화면.png')
