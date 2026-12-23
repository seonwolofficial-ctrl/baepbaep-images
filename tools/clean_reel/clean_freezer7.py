"""냉동실 편 7판(싸가지 없는 판): 폰 들고 있음 → 울림 → 팀장님 영상통화 → 상황 화풀이("아오 좀!! / 일요일엔 / 제발 / 쉬자구요!!") → 갑자기 침착 → 냉동실에 넣음("시원하시쥬?") → 문 쾅 → "연봉 동결이면 연락도 동결" → 안에서 또 울리면 보지도 않고 발로 뻥
python3 clean_freezer7.py [video]   같은 폴더에 clean_kit, clean_motion, clean_turn, clean_moves 필요
날개 끝은 to_art()로 화면 위 한 점(손잡이·문 끝·선반)에 고정한다. 문은 뱁뱁이가 끄는 만큼만 움직인다."""
from clean_moves import *
import clean_kit as K, wave
from scipy.signal import lfilter
SC=.53;D=1.1;EX=2.5;SEC=10.7+D+EX;X0,G0=235,1500
# ---- 시간표 ----
RING0,ZOOM,CUT,BACK=.95,1.28,1.44,2.45
LOOK=3.0;GRIP,PULL,POP=3.98,4.08,4.62;PUT,DROP=5.5,5.74;GRAB,DRAG=6.74+D,6.86+D;SMUG,SAY=8.2+D,8.36+D
HOPS=[(3.16,.17,62,64,34,6),(3.37,.18,66,86,42,8),(3.60,.15,29,80,22,6),      # 냉장고로
      (POP,.20,-74,60,50,0),                                                  # 뽁! 하고 뒤로 밀림
      (5.06,.17,88,80,36,3),(5.27,.16,78,84,28,2),                            # 다가가서
      (6.12+D,.17,118,93,38,4),(6.33+D,.18,142,87,48,3),(6.55+D,.15,116,82,26,3),   # 문 끝으로
      (DRAG,.19,-128,80,26,-3),(DRAG+.23,.18,-150,76,32,-4),(DRAG+.45,.17,-217,70,34,-6),   # 뒤로 뛰며 문을 끈다
      (7.72+D,.16,-22,18,30,-4)]
SLAM=DRAG+.45+.17
HX,DW=1075,575;TOP,MID,BOT=352,1040,1492
HANDLE=(552,1366);SLOT=(658,1379);PH_S=1.1;OPEN=82
RING=[(RING0,1.42),(1.5,1.95),(2.08,2.42),(2.6,3.05),(3.25,3.7),(3.9,4.35),(4.55,5.0),(5.2,5.65),(5.85,6.3),(6.5,6.95),(7.15,7.6),(7.85,8.25),(8.4,SLAM)]
MUFF=[(8.9+D,9.42+D)];KICK=9.42+D
# 욕하는 동안(SW0~SW0+EX)은 이야기 시간이 멈춘다. t=영상 시각, U(t)=이야기 시각
SW0=2.52
def U(t):return t if t<SW0 else SW0 if t<SW0+EX else t-EX
CUSS=[(2.56,1),(3.1,.8),(3.5,.8),(3.86,1.6)]                            # 말풍선이 터지는 시각과 폭발 세기
CEND=4.86
on=lambda t,R:any(a<=t<b for a,b in R)
# ---- 몸 ----
def body(t):
    p=mixp(dict(x=X0,y=G0),breathe(t),hops(t,HOPS,38),startle(t,RING0+.03,False),
        gaze(t,(0,6,30),(RING0+.03,-8,-20),(1.2,8,32),(LOOK,34,-8),(3.3,0,0),(3.85,0,4),(POP+.04,4,-26),(5.0,0,6),(5.84,0,20),(6.06+D,0,0),(6.7+D,6,4),(7.9+D,0,0)),
        strain(t,PULL,POP,-10),
        blinks(t,.45,2.62,2.86,LOOK+.02,4.9,6.3,6.4+D,7.76+D))
    p=mixp(p,tap(t,.08,RING0-.02,.42),scrabble(t,PULL+.04,POP))
    if PUT<t<6.1:k=key(t,(PUT,0),(PUT+.17,1),(DROP+.08,1),(6.0,0));p=mixp(p,dict(rot=7*k,sq=1+.03*k),tiptoe(k))
    if DRAG<t<SLAM:p=mixp(p,dict(rot=-6*sm(cl((t-DRAG)/.1))*(1-sm(cl((t-SLAM+.06)/.06))),lid=.35))
    if t>7.95+D:p=mixp(p,ruffle(t,7.95+D,.24))
    if t>SMUG:
        s=smug(t,SMUG,99);q=key(t,(KICK-.2,0),(KICK-.09,-.35),(KICK,1),(KICK+.1,1),(KICK+.32,0))      # 안에서 또 울리면 눈도 안 뜨고 옆발차기
        p=mixp(p,s,dict(rot=-15*max(0,q)+7*min(0,q)*-1,ft=dict(b=(104*q,-58*max(0,q)-14*abs(min(0,q)),-34*max(0,q)))),nod(t,10.0+D,2,15,.3),tap(t,SMUG+.5,8.86+D,.34),tap(t,9.95+D,99,.34))
    return p
def rage(t):
    """화풀이: 말할 때마다 펄쩍, 마지막에는 발을 동동 구르며 부르르"""
    if not SW0<=t<SW0+EX:return {}
    p=dict(sq=1,up=0,rot=0)
    for i,(a,d) in enumerate(CUSS):
        u=t-a;w=.16+.02*(d>1)
        if 0<=u<w:k=u/w;p=dict(up=32*d*4*k*(1-k),sq=1.08,rot=(-7 if i%2 else 7)*math.sin(k*math.pi))
        elif w<=u<w+.32:p=dict(up=0,sq=jelly(u-w,.12+.05*d,36,13),rot=0)
    if CUSS[0][0]<t<CEND-.12:p=mixp(p,dict(x=2.2*math.sin(t*95),rot=1.1*math.sin(t*83)))
    p=mixp(p,stomp(t,CUSS[-1][0]+.2,CEND-.14,.115))
    if t>CEND-.05:p=mixp(p,blinks(t,CEND+.04,CEND+.2))
    return p
def bodyT(t):return mixp(body(U(t)),rage(t))
SPR=spring_of(bodyT,SEC)
def to_art(p,X,Y):
    """화면 점 → 뱁뱁이 그림 좌표(arms·hold에 쓰는 값)"""
    r=math.radians(-p.get('rot',0));dx,dy=X-p['x'],Y-(p['y']-p.get('up',0));dx,dy=dx*math.cos(r)-dy*math.sin(r),dx*math.sin(r)+dy*math.cos(r)
    q=p['sq'];return dx/SC/q**-.6,(dy/SC+757-693-(1-q)*(110 if q<1 else 20)+p.get('rise',0))/q+693
def bird_at(T_):
    p=bodyT(T_);p['sq']=SPR(T_)['sq'];t=U(T_);r=on(t,RING) or CUSS[0][0]<T_<CEND-.12;A={};hd=None
    if t<DROP:                                          # 폰은 가까운 날개로 든다
        k=key(t,(PUT,0),(PUT+.19,1));c=key(t,(3.1,0),(3.4,1));bx,by=212-c*22,560+c*10+4*math.sin(t*4.4);sx,sy=to_art(p,*SLOT);x,y=bx+(sx-bx)*k,by+(sy-by)*k
        j=(8 if int(t*30)%2 else -8)*r;A['n']=(x-14+j,y+42);hd=phone_at(x+j,y,(10+r*(3 if int(t*30)%2 else -3))*(1-k),PH_S)
        if t<3.1:A['f']=(x+38+j,y+10)
    elif t<6.0:
        k=key(t,(DROP,0),(DROP+.2,1));sx,sy=to_art(p,*SLOT);A['n']=(sx-14-k*110,sy+42+k*20)
    if GRIP<t<POP+.03:A['f']=to_art(p,*HANDLE)
    if GRAB<t<SLAM+.1:h=to_art(p,edge(t)+6,1392);A['n']=h;A['f']=(h[0]+4,h[1]-34)
    if A:p['arms']=A
    if hd:p['hold']=hd
    return p
# ---- 문 ----
_x=lambda t:X0+hops(t,HOPS,38)['x']
GAP=HX-DW*math.cos(math.radians(OPEN))-_x(GRAB)
def phi(t):
    if t<PULL:return 0
    if t<POP:return 1.6*sm(cl((t-PULL)/.3))+.5*math.sin(t*70)*cl((t-PULL)/.3)
    if t<DRAG:d=t-POP;return OPEN*(1-math.exp(-d*9)*math.cos(d*11)) if d<.9 else OPEN
    if t<SLAM:return math.degrees(math.acos(cl((HX-_x(t)-GAP)/DW,math.cos(math.radians(OPEN)),1)))
    d=t-SLAM;return 4*abs(math.sin(d*17))*math.exp(-d*11) if d<.4 else 0
def edge(t):return HX-DW*math.cos(math.radians(phi(t)))
def door(c,t):
    f=phi(t);r=math.radians(f);x=HX-DW*math.cos(r);e=46*math.sin(r);out=f<60;K.rnd.seed(9)
    shape(c,[(x,MID+4-e),(HX,MID+4),(HX,BOT-4),(x,BOT-4+e)],(155+int(10*math.sin(r)),184+int(8*math.sin(r)),196+int(6*math.sin(r))) if out else (240,244,245),r=16 if f>3 else 24,wob=1.2)
    if out:k=x+52*math.cos(r);shape(c,[(k,1180),(k,1396)],None,False,lw=17)
_KEEP=[]
def surf(im):
    a=np.array(im.convert('RGBA')).astype(np.uint16);b=np.empty((im.height,im.width,4),np.uint8);b[...,3]=a[...,3]
    for i in range(3):b[...,i]=a[...,2-i]*a[...,3]//255
    d=bytearray(b.tobytes());_KEEP.append(d);return C.ImageSurface.create_for_data(d,C.FORMAT_ARGB32,im.width,im.height)   # d를 붙잡아 두지 않으면 왼쪽 위에 점이 찍힌다
def box():
    K.rnd.seed(4);s,c=new();B=(155,184,196)
    shape(c,[(428,400),(500,TOP),(500,1500),(428,1462)],(128,158,172));shape(c,[(500,TOP),(1160,TOP),(1160,1500),(500,1500)],B,r=26)
    shape(c,[(524,1500),(584,1500),(578,1532),(530,1532)],(70,74,78),r=6)
    shape(c,[(502,MID),(1160,MID)],None,False);shape(c,[(552,800),(552,990)],None,False,lw=17)
    shape(c,[(540,MID+44),(1042,MID+44),(1042,1440),(540,1440)],(226,240,246),r=20)
    P=[(560,MID+48)]+[(x+50,MID+48+h) for x,h in((540,48),(566,12),(592,70),(622,14),(650,38),(680,8))]+[(740,MID+48)];shape(c,P,(255,255,255),r=9,lw=6)
    shape(c,[(884,1290),(1000,1290),(990,1438),(894,1438)],(242,205,160),r=10);shape(c,[(874,1262),(1010,1262),(1010,1298),(874,1298)],(255,250,240),r=10)
    shape(c,[(722,1212),(856,1204),(862,1436),(718,1438)],(246,214,108),r=14);shape(c,[(724,1242),(856,1234)],None,False,lw=5)
    return surf(label(pil(s),(790,1330),'만두',46))
def waves(c,x,y,r,t,n=2,sides=(0,math.pi)):
    """울림 표시: 양옆 짧은 곡선"""
    for i in range(n):
        q=r+i*20+(3 if int(t*30)%2 else 0)
        for a in sides:c.new_sub_path();c.arc(x,y,q,a-.42,a+.42)
    c.set_source_rgb(0,0,0);c.set_line_width(6.5);c.stroke()
# ---- 화면 확대 ----
def closeup():
    K.rnd.seed(2);s,c=new()
    shape(c,[(200,300),(880,300),(880,1560),(200,1560)],(62,65,72),r=92,lw=11);shape(c,[(236,340),(844,340),(844,1520),(236,1520)],(250,250,250),r=62,lw=7)
    c.arc(540,690,118,0,7);paint(c,(214,219,226),True,9)
    c.save();c.arc(540,690,113,0,7);c.clip();dot(c,540,662,44,(150,157,168));c.save();c.translate(540,800);c.scale(84,76);c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(150/255,157/255,168/255);c.fill();c.restore()
    for x,k,rot in((388,(226,88,80),135),(692,(92,180,112),0)):
        c.arc(x,1330,76,0,7);paint(c,k,True,9)
        c.save();c.translate(x,1330);c.rotate(math.radians(rot));c.arc_negative(30,-30,62,math.radians(172),math.radians(98));c.set_source_rgb(1,1,1);c.set_line_width(17);c.stroke()
        for u,v in((-31,-26),(26,31)):c.save();c.translate(u,v);c.rotate(0);dot(c,0,0,15,(255,255,255));c.restore()
        c.restore()
    im=pil(s);d=ImageDraw.Draw(im);d.text((540,450),'일요일 오후 2:10',font=F(46),fill=(110,114,122,255),anchor='mm');d.text((540,930),'팀장님',font=F(136,'Bold'),fill=(25,25,25,255),anchor='mm');d.text((540,1056),'영상통화가 왔어요',font=F(62),fill=(70,74,82,255),anchor='mm')
    s2,c=new()
    for sgn in(1,-1):                                   # 화면을 잡은 날개 끝
        c.save();c.translate(540,0);c.scale(sgn,1);curve(c,[(-600,1240),(-450,1130),(-330,1090),(-256,1122),(-262,1186),(-318,1214),(-246,1236),(-240,1300),(-306,1346),(-440,1392),(-600,1470)]);paint(c,PINK,True,11);c.restore()
    im.alpha_composite(pil(s2));return surf(im)
# ---- 냉장고 메모(깨알 재미) ----
_HF={}
def hand(d,xy,txt,size,fill=(45,45,50)):
    """손글씨(Gaegu 한글). 글자마다 들어 있는 조각 글꼴을 찾아 쓴다"""
    from fontTools.ttLib import TTFont
    gaegu(20);x,y=xy
    for ch in txt:
        if ch not in _HF:
            for f in sorted(glob.glob('package/files/gaegu-*-700-normal.woff2')):
                q=TTFont(f)
                if ord(ch) in q.getBestCmap():
                    o='hand_'+os.path.basename(f)[:-6]+'.ttf'
                    if not os.path.exists(o):q.flavor=None;q.save(o)
                    _HF[ch]=o;break
            else:raise ValueError('글꼴에 없는 글자 '+ch)
        F_=ImageFont.truetype(_HF[ch],size);d.text((x,y),ch,font=F_,fill=fill,anchor='ls');x+=F_.getlength(ch)
    return x
def memo(x,y,w,h,col_,mag,lines,size,checks=None):
    """자석으로 붙인 쪽지. checks=체크 여부 목록(둘째 줄부터)"""
    K.rnd.seed(int(x));s,c=new();shape(c,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],col_,r=6,lw=6,wob=1)
    if checks:
        c.move_to(x+24,y+92);c.line_to(x+w-24,y+92);c.set_source_rgb(.2,.2,.2);c.set_line_width(3);c.stroke()
        for i,k in enumerate(checks):
            yy=y+116+i*62;shape(c,[(x+26,yy),(x+58,yy),(x+58,yy+32),(x+26,yy+32)],(255,255,255),r=4,lw=4.5,wob=.6)
            if k:c.move_to(x+30,yy+12);c.line_to(x+42,yy+26);c.line_to(x+66,yy-10);c.set_source_rgb(*((.86,.2,.2) if i==len(checks)-1 else (.1,.1,.1)));c.set_line_width(8);c.stroke()
    c.arc(x+w/2,y+2,17,0,7);paint(c,mag,True,6);im=pil(s);d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        if checks and i:hand(d,(x+80,y+146+(i-1)*62),l,size)
        else:hand(d,(x+28,y+(72 if checks else 74+i*56)),l,size+(4 if checks else 0))
    return surf(im)
M1=(640,440,330,372);M2=(782,846,262,166);_L=['냉동실 재고','만두','아이스크림','내 연봉','팀장님']
MEMO=[memo(*M1,(255,236,150),(226,88,80),_L,46,[1,1,1,k]) for k in(0,1)];MEMO2=memo(*M2,(250,205,210),(92,160,200),['다이어트는','내일부터'],46)
def memos(c,t):
    """문이 쾅 닫히면 쪽지가 자석을 축으로 흔들리고, 재고 목록의 팀장님 칸에 체크가 생긴다"""
    d=t-SLAM if t<KICK else t-KICK;w=math.exp(-d*3.2)*math.sin(d*19) if d>0 else 0
    for im,(x,y,ww,_),a in((MEMO[t>SLAM+.1],M1,-2.2+7*w),(MEMO2,M2,3+9*w)):
        c.save();c.translate(x+ww/2,y);c.rotate(math.radians(a));c.translate(-x-ww/2,-y);c.set_source_surface(im,0,0);c.paint();c.restore()
BOX=box();CL=closeup()
TALK=[((262,1034),['일요일','너무 좋다'],(262,1168),0,RING0+.02),((420,1010),['시원하시쥬?'],(462,1166),5.86,6.1+D),((300,1010),['연봉 동결이면','연락도 동결'],(330,1160),SAY,99)]
BUB=[(surf(bubble(*c,l,tp)),tp,a,z) for c,l,tp,a,z in TALK]
CB=[((202,1080),['아오 좀!!'],(236,1182),56),((648,1112),['일요일엔'],(408,1218),54),((172,890),['제발'],(208,980),54),((664,868),['쉬자구요!!'],(448,1006),96)]
CBUB=[(surf(bubble(*c,l,tp,sz)),tp) for c,l,tp,sz in CB]
def anger(c,x,y,s):
    """화남 표정(공식 13번)의 빠직 표시"""
    c.save();c.translate(x,y);c.scale(s,s)
    for i in range(4):
        c.save();c.rotate(math.pi/2*i+.2);c.move_to(9,-30);c.curve_to(9,-12,12,-9,30,-9);c.restore()
    c.set_source_rgb(0,0,0);c.set_line_width(19);c.stroke_preserve();c.set_source_rgb(.88,.24,.28);c.set_line_width(9);c.stroke();c.restore()
STAMP=Image.new('RGBA',(W,H));ImageDraw.Draw(STAMP).text((40,1562),'@baepbaep_official',font=gaegu(32),fill=(165,165,165,255));STAMP=surf(STAMP)
def shake(t):
    d=t-SLAM if t<KICK else t-KICK;v=(11 if t<KICK else 15)*math.exp(-d*7)*math.cos(d*60) if d>=0 else 0
    return v+(3 if int(t*30)%2 else -3)*on(t,MUFF)+(1.5*math.sin(t*70) if PULL+.1<t<POP else 0)
def draw_frame(T_):
    t=U(T_)
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint()
    def put(im,x=0):c.set_source_surface(im,x,0);c.paint()
    if CUT<=t<BACK:
        r=on(t,RING);k=key(t,(CUT,.9),(CUT+.08,1.03),(CUT+.15,1));k*=1+.02*(t-CUT);c.translate(540,960);c.scale(k,k);c.rotate(math.radians((1.3 if int(t*30)%2 else -1.3)*r));c.translate(-540+(6 if int(t*30)%2 else -6)*r,-960);put(CL)
        if r:waves(c,540,900,424,t,2)
        return s
    p=bird_at(T_);c.save()
    if ZOOM<t<CUT:
        k=((t-ZOOM)/(CUT-ZOOM))**2;z=1+4.2*k;fx,fy=350,1395;c.translate(fx+(540-fx)*k,fy+(900-fy)*k);c.scale(z,z);c.translate(-fx,-fy)
    sh=shake(t);put(BOX,sh);c.save();c.translate(sh,0)
    if t>=DROP and t<SLAM:
        r=on(t,RING);b=max(0,1-(t-DROP)/.25)
        c.save();c.translate(SLOT[0]+(2.5 if int(t*30)%2 else -2.5)*r,SLOT[1]);c.scale(SC,SC);phone_at(0,0,(3*(1 if int(t*30)%2 else -1))*r+5*b*math.sin(b*14),PH_S)(c);c.restore()
        if r and t<GRAB:waves(c,SLOT[0],SLOT[1]-6,52,t,1)
    door(c,t);memos(c,t)
    if on(t,MUFF):waves(c,720,1290,58,t,2)
    c.restore();put(STAMP)
    for B,tp,a,z in BUB:
        if a<=t<z:
            k=1 if a==0 else key(t-a,(0,.55),(.09,1.07),(.17,1));c.save();c.translate(*tp);c.scale(k,k);c.translate(-tp[0],-tp[1]);put(B);c.restore()
    pose_draw(c,p,0,0,SC,SPR(T_))
    if CUSS[0][0]<=T_<CEND:
        for (B,tp),(a,_) in zip(CBUB,CUSS):
            if T_>=a:
                k=key(T_-a,(0,.4),(.07,1.12),(.14,1))*(1+(.012*math.sin(T_*88+a*9) if a==CUSS[-1][0] else 0));k*=key(T_,(CEND-.08,1),(CEND,.0));c.save();c.translate(*tp);c.scale(max(k,.01),max(k,.01));c.translate(-tp[0],-tp[1]);put(B);c.restore()
    if CUSS[0][0]<=T_<CEND:
        anger(c,p['x']+92,p['y']-p.get('up',0)-250,key(T_,(CUSS[0][0],0),(CUSS[0][0]+.1,1.25),(CUSS[0][0]+.18,1),(CEND-.08,1),(CEND,0))*(1+.12*math.sin(T_*30)))
    if t<DROP and on(t,RING):
        j=p['arms']['n'];x,y=p['x']+(j[0]+14)*SC,p['y']-p.get('up',0)+(j[1]-42-757)*SC
        if t<PUT:waves(c,x,y,56,t,2,(0,))
    if 0<=t-KICK<.16:                                                       # 뻥! 타격 표시
        q=(t-KICK)/.16;kx,ky=p['x']+158,p['y']-52
        for a_ in(-150,-105,-60,-15,30):
            e=math.radians(a_);c.move_to(kx+math.cos(e)*(26+34*q),ky+math.sin(e)*(26+34*q));c.line_to(kx+math.cos(e)*(50+44*q),ky+math.sin(e)*(50+44*q))
        c.set_source_rgb(0,0,0);c.set_line_width(8);c.stroke()
    c.restore();return s
def frame(t):
    s=draw_frame(t);return Image.fromarray(np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)[...,2::-1])
# ---- 소리(전부 합성) ----
SR=44100
def sound(fn):
    n=int(SEC*SR);o=np.zeros(n);g=np.random.default_rng(3);T=lambda d:np.arange(int(d*SR))/SR
    def add(t,s,v=1,raw=False):t=t if raw or t<SW0 else t+EX;i=int(t*SR);e=min(n,i+len(s));o[i:e]+=s[:e-i]*v
    def lp(x,f):a=1-math.exp(-2*math.pi*f/SR);return lfilter([a],[1,-(1-a)],x)
    def buzz(d):
        u=T(d);w=np.tanh(3*np.sin(2*np.pi*158*u))*(.65+.35*np.sign(np.sin(2*np.pi*39*u)));w=lp(w,1500)+.12*lp(g.normal(size=len(u)),3000)*(np.sin(2*np.pi*39*u)>0)
        return w*np.minimum(1,np.minimum(u/.015,(d-u)/.04))
    for a,b in RING:add(a,buzz(b-a),.2 if CUT<=a<BACK else .13 if a<2 else .07)
    for a,b in MUFF:add(a,lp(lp(buzz(b-a),340),340),.3)
    for s_,d,dx,to,h,*_ in HOPS:
        u=T(.08);f=470+h*4.2+g.uniform(-45,45);add(s_+d,(np.sin(2*np.pi*(f*u-1000*u*u))*np.exp(-u*62)+.18*np.sin(2*np.pi*2.02*f*u)*np.exp(-u*120))*(.16+h*.0032))
    d=POP-PULL;u=T(d);f=210+120*(u/d)**2+14*np.sin(2*np.pi*11*u);ph=2*np.pi*np.cumsum(f)/SR;add(PULL,lp(np.tanh(2.2*np.sin(ph))*(.5+.5*np.sin(2*np.pi*23*u)),1500)*np.sin(np.pi*u/d)**.5,.07)   # 끙
    u=T(.09);add(POP,np.sin(2*np.pi*(260*u+3200*u*u))*np.exp(-u*32),.55)                                   # 뽁
    u=T(.32);add(POP+.03,lp(g.normal(size=len(u)),1500)*np.sin(np.pi*u/.32)**2,.28)                         # 문 휙
    u=T(.07);add(DROP,(np.sin(2*np.pi*900*u)+.6*np.sin(2*np.pi*1480*u))*np.exp(-u*85),.26)                  # 탁
    d=SLAM-DRAG;u=T(d);f=300+240*(u/d)**2+20*np.sin(2*np.pi*13*u);ph=2*np.pi*np.cumsum(f)/SR;add(DRAG,lp(np.tanh(2.2*np.sin(ph))*(.55+.45*np.sin(2*np.pi*27*u)),1900)*np.sin(np.pi*np.minimum(1,u/d*1.02))**.6,.07)
    u=T(.6);b=np.sin(2*np.pi*(95*u-55*u*u))*np.exp(-u*11)*1.1+lp(g.normal(size=len(u)),900)*np.exp(-u*26)*2.4+lp(g.normal(size=len(u)),5000)*np.exp(-u*90)*.7;add(SLAM,np.tanh(b*1.3),.72)
    u=T(.24);add(7.95+D,lp(g.normal(size=len(u)),2600)*(.5+.5*np.sin(2*np.pi*27*u))*np.sin(np.pi*u/.24),.22)    # 부르르
    for i,(a,d) in enumerate(CUSS):                                         # 삑! 하고 지르는 새소리와 쿵 내려앉는 소리
        L=.1+.09*d;u=T(L);f=2300+300*i+900*np.sin(np.pi*u/L)+160*np.sin(2*np.pi*31*u);ph=2*np.pi*np.cumsum(f)/SR
        add(a,(np.sin(ph)+.25*np.sin(2*ph))*np.sin(np.pi*np.minimum(1,u/L))**.6,.1+.03*d,True)
        u=T(.12);add(a+.16,np.sin(2*np.pi*(240*u-650*u*u))*np.exp(-u*36),.34+.14*d,True)
    for k in range(int((CEND-.14-CUSS[-1][0]-.2)/.115)):u=T(.07);add(CUSS[-1][0]+.2+.115*(k+.8),np.sin(2*np.pi*((300 if k%2 else 260)*u-900*u*u))*np.exp(-u*55),.3,True)   # 동동동
    u=T(.45);b=np.sin(2*np.pi*(118*u-70*u*u))*np.exp(-u*14)*1.1+lp(g.normal(size=len(u)),1300)*np.exp(-u*34)*2.2;add(KICK,np.tanh(b*1.3),.66)     # 뻥
    o/=max(1,np.abs(o).max()/.8)
    with wave.open(fn,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
def render(out):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-i','_a7.wav','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(round(SEC*60)):s=draw_frame(i/60);p.stdin.write(bytes(s.get_data()))
    p.stdin.close();assert p.wait()==0
if __name__=='__main__':
    if 'video' in sys.argv:sound('_a7.wav');render('freezer7.mp4')
    else:stills(frame,(2.0,2.64,2.9,3.18,3.58,3.95,4.4,5.0),'f1.png',310);stills(frame,(7.6,8.2,9.8,11.4,12.2,12.35,12.46,12.55),'f2.png',310)
