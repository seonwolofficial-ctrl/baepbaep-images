"""뱁뱁이 릴스·쇼츠 커버. 새 AI 그림 0장: 이미 있는 그림·영상 장면 + 글자. python3 cov.py [이름...] → out/이름_언어.jpg (1080x1920)
제목은 인스타 프로필에서 보이는 가운데 3:4(세로 240~1680) 안에 든다"""
import sys,os,colorsys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
os.chdir('/home/claude/it/w');os.makedirs('out',exist_ok=True);W,H=1080,1920;INK=(24,22,28)
def font(kind,z):
    if kind=='es':kind='en'
    f=ImageFont.truetype({'ko':'f/Jua-Regular.ttf','en':'f/Baloo2.ttf','ja':'f/MPLUSRounded1c-Black.ttf','px':'f/galmuri/package/dist/Galmuri11-Bold.ttf','se':'/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc','sj':'/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc','bh':'f/BlackHanSans-Regular.ttf'}[kind],z,index=1 if kind=='se' else 0)
    if kind=='en':f.set_variation_by_axes([800])
    return f
hx=lambda s:tuple(int(s[i:i+2],16) for i in(1,3,5))
def white(im,box=None):
    """흰 바탕만 투명하게. 몸 안쪽 흰색·크림색은 그대로"""
    a=np.array(im.convert('RGB').crop(box) if box else im.convert('RGB'));h,w=a.shape[:2];m=np.zeros((h+2,w+2),np.uint8);b=cv2.copyMakeBorder(a,1,1,1,1,cv2.BORDER_CONSTANT,value=(255,255,255));m=np.zeros((h+4,w+4),np.uint8)
    cv2.floodFill(b.copy(),m,(0,0),0,(70,)*3,(70,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(255<<8));o=cv2.dilate(m[2:-2,2:-2],np.ones((5,5),np.uint8))>0
    f=a.astype(float);al=np.where(o,1-f.min(2)/255,1.);c=np.where(o[...,None],(f-255*(1-al[...,None]))/np.maximum(al,1e-3)[...,None],f).clip(0,255);return trim(Image.fromarray(np.dstack([c,al*255]).round().astype(np.uint8)))
def trim(im):
    b=im.getchannel('A').point(lambda v:255 if v>14 else 0).getbbox();return im.crop(b)
def png(p):
    im=Image.open('a/assets/'+p).convert('RGBA')
    return trim(im) if im.getchannel('A').getextrema()[0]<10 else white(im)
R=lambda n:Image.open(f'r/{n}.png').convert('RGB')
def put(cv,im,w,cx,bot=None,cy=None):
    s=w/im.width;im=im.resize((round(w),round(im.height*s)),Image.LANCZOS);x=round(cx-w/2);y=round(bot-im.height if bot else cy-im.height/2);cv.alpha_composite(im,(max(0,x),max(0,y)),(max(0,-x),max(0,-y)));return y
def flat(c,c2=None,cy=1150,r=470):
    q=Image.new('RGB',(W*2,H*2),hx(c))
    if c2:ImageDraw.Draw(q).ellipse(((540-r)*2,(cy-r)*2,(540+r)*2,(cy+r)*2),fill=hx(c2))
    return q.resize((W,H),Image.LANCZOS).convert('RGBA')
def title(cv,L,kind,col=((255,255,255),(255,214,64)),z=168,y=458,edge=INK,ew=.13,glow=0,mw=960,z1=None):
    """줄마다 따로 폭에 맞춘다. 둘째 줄이 강조라 더 크다"""
    k=2;Z=[]
    for i,s in enumerate(L):
        v=z if i==len(L)-1 else (z1 or round(z*.86))
        while font(kind,v).getlength(s)>mw-v*ew:v-=1
        Z.append(v)
    t=sum(Z)*1.10;Y=[];u=y-t/2
    for v in Z:Y.append(u+v*.55);u+=v*1.10
    q=Image.new('RGBA',(W*k,H*k));d=ImageDraw.Draw(q);o=.05 if kind in('en','es') else 0
    for s,v,p in zip(L,Z,Y):d.text((540*k,(p+v*o)*k),s,font=font(kind,v*k),fill=edge+(255,),anchor='mm',stroke_width=round(v*ew*.625*k),stroke_fill=edge+(255,))
    for s,v,p,c in zip(L,Z,Y,col):d.text((540*k,(p+v*o)*k),s,font=font(kind,v*k),fill=c+(255,),anchor='mm')
    q=q.resize((W,H),Image.LANCZOS);b=q.getchannel('A').getbbox()
    if glow:
        a=q.getchannel('A').filter(ImageFilter.GaussianBlur(24)).point(lambda v:min(200,int(v*1.3)));cv.alpha_composite(Image.merge('RGBA',[Image.new('L',(W,H),v) for v in edge]+[a]))
    cv.alpha_composite(q);assert b[0]>=36 and b[2]<=1044 and b[1]>=262,(L,b);print(L,Z,b);return b
def tag(cv,dark):
    t=Image.new('RGBA',(W,H));ImageDraw.Draw(t).text((40,1612),'@baepbaep_official',font=ImageFont.truetype('/home/claude/w/gaegu-latin.ttf',32),fill=(255,255,255,190) if dark else (40,36,44,150));cv.alpha_composite(t)
def night(top,bot,n=170,seed=3):
    y=np.linspace(0,1,H)[:,None,None];a=np.array(hx(top))*(1-y)+np.array(hx(bot))*y;a=np.repeat(a,W,1).astype(np.uint8);q=Image.fromarray(a).convert('RGBA');d=ImageDraw.Draw(q);g=np.random.default_rng(seed)
    for _ in range(n):x,yy,r=g.uniform(0,W),g.uniform(0,H),g.uniform(1,3.4);d.ellipse((x-r,yy-r,x+r,yy+r),fill=(255,250,225,255))
    return q
def full(im,w,cx,cy):                                                        # 배경 사진을 원하는 만큼 확대해 깐다
    s=w/im.width;q=im.resize((round(w),round(im.height*s)),Image.LANCZOS);cv=Image.new('RGBA',(W,H),q.getpixel((3,3)));cv.paste(q,(round(540-cx*s),round(cy)));return cv
YEL=(255,214,64);WHT=(255,255,255);PNK=(255,150,160)
C={}
def cover(**T):
    def g(f):C[f.__name__]=(f,T);return f
    return g
# ── 쇼츠 + 인스타 공통 (4개 언어) ──
@cover(ko=('2027년 대박 날','사람만 보임'),en=("Only 2027's",'big winners see this'),ja=('2027年に大成功する','人にだけ見えます'),es=('Solo lo ven quienes','triunfarán en 2027'))
def astro(L,g):
    cv=night('#0E1540','#26357E');gl=Image.new('L',(W,H));ImageDraw.Draw(gl).ellipse((120,640,960,1640),fill=170);cv.alpha_composite(Image.merge('RGBA',[Image.new('L',(W,H),v) for v in(255,206,110)]+[gl.filter(ImageFilter.GaussianBlur(110))]))
    put(cv,white(R('astro2.05')),700,532,bot=1610);title(cv,L,g,(WHT,YEL),edge=(12,16,52));tag(cv,1);return cv
@cover(ko=('2026년 주요 업적','(전부 사실임)'),en=('My 2026 wins','(100% true)'),ja=('2026年の主な実績','（全部ほんと）'),es=('Mis logros de 2026','(100 % reales)'))
def heo(L,g):
    cv=flat('#FFC93C','#FFE08A',1180,480);put(cv,white(R('heo11.1'),(0,850,1080,1560)),1050,540,bot=1590);title2(cv,L,g,(220,52,60));tag(cv,0);return cv
@cover(ko=('나는','왜 사는가'),en=('What am I','living for?'),ja=('なんのために','生きてるんだろう'),es=('¿Para qué','vivo?'))
def mind(L,g):
    b=np.asarray(R('mind2').crop((0,430,1080,1110)),float);s=np.zeros((H,W,3));s[560:1240]=b;m=np.asarray(R('mind1').crop((200,840,900,1420)).resize((1120,928),Image.LANCZOS),float)
    cv=s.copy();X=-6;Y=1010;q=m[:, -X:-X+W];k=np.clip(q.max(2)/60,0,1);k=cv2.GaussianBlur(cv2.dilate((k>.25).astype(np.uint8),np.ones((9,9),np.uint8)).astype(float),(0,0),2)[...,None];h=min(q.shape[0],H-Y);cv[Y:Y+h]=cv[Y:Y+h]*(1-k[:h])+q[:h]*k[:h]
    cv=Image.fromarray(cv.clip(0,255).astype(np.uint8)).convert('RGBA');title(cv,L,'sj' if g=='ja' else 'se',(WHT,WHT),z=132,z1=132,y=430,edge=(0,0,0),ew=.02);tag(cv,1);return cv
@cover(ko=('주말에 뭐 했냐면','우주 산책'),en=('My weekend?','A walk in space'),ja=('週末は','宇宙をお散歩'),es=('¿Mi fin de semana?','Un paseo espacial'),it=('Il mio weekend?','A spasso nello spazio'))
def voyage(L,g):
    cv=R('voy').convert('RGBA');title(cv,L,'sj' if g=='ja' else 'se',(WHT,YEL),z=136,z1=(80 if g=='it' else 112),y=444,edge=(4,8,40),ew=.05,glow=1);return cv
@cover(ko=('안 웃는 새 발견','하트 투하!'),en=('Unsmiling bird spotted','Drop the hearts!'),ja=('笑ってない鳥、発見','ハート投下！'),es=('Pájaro serio a la vista','¡Lancen los corazones!'))
def carpet(L,g):
    cv=full(R('carpet'),1080,1080,0);title(cv,L,g,(WHT,YEL),edge=(20,44,84));return cv
@cover(ko=('거기 딱','있어 봐'),en=('Stay','right there'),ja=('そこ','動かないでね'),es=('No te muevas','de ahí'))
def throw(L,g):
    cv=flat('#FF9FB0','#FFC2CC',1100,500);put(cv,white(R('throw'),(120,1040,1900,3180)),760,540,bot=1610);title2(cv,L,g,(214,38,62));tag(cv,0);return cv
@cover(ko=('말로 하긴','쑥스러워서'),en=('Too shy','to say it'),ja=('言うのは','照れくさくて'),es=('Me da vergüenza','decirlo'))
def heart(L,g):
    cv=flat('#8FD3F4','#BDE6FA',1130,500);put(cv,white(R('heart'),(100,1100,2060,2500)),950,540,cy=1140);title2(cv,L,g,(214,38,62));tag(cv,0);return cv
@cover(ko=('KKADAK',))
def kkadak(L,g):
    """케이팝 앨범 티저 느낌: 네 마리 단체 대형 + 보라·분홍 무대 조명 + 크롬 로고"""
    yy,xx=np.mgrid[:H,:W].astype(float);c=lambda h:np.array(hx(h),float)
    y=(yy/H)[...,None];bg=c('#12062E')*(1-y)+c('#4A1470')*y;d=np.hypot((xx-540)/620,(yy-1080)/640)[...,None];bg+=c('#FF4FB4')*.62*np.exp(-d**2*1.5)
    for x0,x1,w,h,k in((120,330,150,'#6FE9FF',.34),(960,750,150,'#6FE9FF',.34),(400,170,120,'#FF7AD9',.26),(680,910,120,'#FF7AD9',.26)):   # 위에서 내려오는 무대 빛줄기
        u=yy/1500;cx=x0+(x1-x0)*u;q=np.exp(-((xx-cx)/(26+w*u))**2)*np.clip(1-u*.75,0,1);bg+=c(h)*(k*q)[...,None]
    f8=np.asarray(R('kp84'));z=np.zeros((H,W),np.uint8);z[1596:1646,24:330]=255;f=cv2.inpaint(f8,z,5,cv2.INPAINT_TELEA).astype(float)
    lum=f.max(2);near=lambda q,t:np.abs(f-np.array(q)).max(2)<t;body=(near((236,161,156),22)|near((254,249,216),22)).astype(np.uint8);body[1500:]=0
    bk=(lum<30).astype(np.uint8);bk[1512:]=0;n,l,st,_=cv2.connectedComponentsWithStats(bk,4);sd=np.unique(l[(cv2.dilate(body,np.ones((7,7),np.uint8))>0)&(bk>0)]);ok=[k for k in sd if k and st[k,0]>2 and st[k,1]>2 and st[k,2]<1000 and st[k,3]<1000 or k and st[k,4]<60000]
    b=((body>0)|np.isin(l,ok)).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));n2,l2,s2,_=cv2.connectedComponentsWithStats(1-b,4);b[np.isin(l2,[k for k in range(1,n2) if s2[k,4]<1500])]=1;b=cv2.dilate(b,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));e=np.zeros((H,W),bool);e[1384:1430,352:396]=True;g_=cv2.GaussianBlur(np.where((e|(b>0))[...,None],0,f),(0,0),14)/np.maximum(cv2.GaussianBlur((~(e|(b>0))).astype(float),(0,0),14),1e-3)[...,None];f[e&(b==0)]=g_[e&(b==0)];m=cv2.GaussianBlur(b.astype(float),(0,0),1.1)[...,None];print([tuple(st[k]) for k in ok if st[k,4]>400])
    o=(bg+f*1.15*(1-.0*m))*(1-m)+f*m;cv=Image.fromarray(o.clip(0,255).astype(np.uint8)).convert('RGBA')
    d=ImageDraw.Draw(cv);r=np.random.default_rng(8)
    def spark(x,y,s,a=255):
        t=Image.new('RGBA',(W,H));e=ImageDraw.Draw(t);k=s*.09;e.polygon([(x,y-s),(x+k,y-k),(x+s*.7,y),(x+k,y+k),(x,y+s),(x-k,y+k),(x-s*.7,y),(x-k,y-k)],fill=(255,255,255,a));cv.alpha_composite(t.filter(ImageFilter.GaussianBlur(9)));cv.alpha_composite(t)
    for x,y_,s_ in((108,770,44),(960,840,58),(880,690,26),(200,930,24),(90,1230,28),(1000,1240,24)):spark(x,y_,s_)
    K=2;F=ImageFont.truetype('f/Unbounded.ttf',188*K);F.set_variation_by_axes([900])
    while F.getlength('KKADAK')>930*K:F=ImageFont.truetype('f/Unbounded.ttf',F.size-2);F.set_variation_by_axes([900])
    M=Image.new('L',(W*K,H*K));ImageDraw.Draw(M).text((540*K,462*K),'KKADAK',font=F,fill=255,anchor='mm');M=M.transform(M.size,Image.AFFINE,(1,.10,-.10*462*K,0,1,0),Image.BICUBIC);O=Image.new('L',M.size);ImageDraw.Draw(O).text((540*K,462*K),'KKADAK',font=F,fill=255,anchor='mm',stroke_width=9*K);O=O.transform(O.size,Image.AFFINE,(1,.10,-.10*462*K,0,1,0),Image.BICUBIC)
    M=M.resize((W,H),Image.LANCZOS);O=O.resize((W,H),Image.LANCZOS);bb=M.getbbox();t=np.clip((yy-bb[1])/(bb[3]-bb[1]),0,1);S_=[(0,'#FFFFFF'),(.30,'#C9F4FF'),(.47,'#7FB6FF'),(.52,'#5B2BB8'),(.60,'#FF6FD0'),(.82,'#FFD0F1'),(1,'#FFFFFF')]
    G=np.dstack([np.interp(t,[p for p,_ in S_],[hx(h)[k] for _,h in S_]) for k in range(3)])
    gl=np.asarray(O.filter(ImageFilter.GaussianBlur(26)),float)[...,None]/255;a=np.asarray(cv.convert('RGB'),float);a=a+c('#FF4FC8')*gl*.9;om=np.asarray(O,float)[...,None]/255;a=a*(1-om)+c('#1B0838')*om;mm=np.asarray(M,float)[...,None]/255;a=a*(1-mm)+G*mm
    rim=np.clip(mm-np.asarray(ImageChops.offset(M,0,4),float)[...,None]/255,0,1);a=a*(1-rim)+255*rim;cv=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA');spark(bb[2]-34,bb[1]+8,62);spark(bb[0]+30,bb[3]-6,38)
    e=ImageDraw.Draw(cv);q=ImageFont.truetype('f/Unbounded.ttf',34);q.set_variation_by_axes([700]);T='BAEPBAEP';w=sum(q.getlength(z)+16 for z in T)-16;x=540-w/2
    for z in T:e.text((x,342),z,font=q,fill=(255,255,255,255),anchor='lm');x+=q.getlength(z)+16
    tag(cv,1);print('kkadak',bb);return cv
def title2(cv,L,g,c2,z=172):                                                 # 밝은 바탕: 첫 줄은 먹색, 둘째 줄은 강조색. 흰 테두리로 떼어 놓는다
    return title(cv,L,g,(INK,c2),edge=WHT,ew=.11,z=z)
# ── 인스타 전용(한국어) ──
def pic(cv,L,im,w,bot=1590,cx=540,c2=(214,38,62),dark=0,**k):
    put(cv,im,w,cx,bot=bot);title(cv,L,'ko',(WHT,YEL),**k) if dark else title2(cv,L,'ko',c2);tag(cv,dark);return cv
@cover(ko=('반올림하지','마세요'))
def flock(L,g):return pic(flat('#FF8A7A','#FFB3A7',1150,490),L,white(R('fk7'),(0,380,1080,1300)),1000,bot=1560,c2=(190,24,44))
def pxpic(im,crop,w,k=1):q=im.crop(crop);return q.resize((w,round(q.height*w/q.width)),Image.NEAREST if k else Image.LANCZOS).convert('RGBA')
@cover(ko=('산타랠리가 3년째','안 온 이유'))
def santa(L,g):
    a=R('santa');b=a.crop((0,455,1080,1190));cv=Image.new('RGBA',(W,H),a.getpixel((30,440)));bg=np.asarray(a)[20:40,20:60].reshape(-1,3);cv=night('#151A3C','#1B2148',90,5);q=b.resize((1220,830),Image.NEAREST).crop((40,0,1120,830));cv.paste(q,(0,740));s=np.asarray(q)[-6:-1].mean((0,1)).astype(int)
    ImageDraw.Draw(cv).rectangle((0,1570,W,H),fill=tuple(s));title(cv,L,'px',(WHT,YEL),z=150,z1=112,edge=(12,14,40),ew=.12);tag(cv,1);return cv
@cover(ko=('여기 부친 소원은','꼭 이루어진대요'))
def wish(L,g):
    cv=R('wish').resize((1080,1922),Image.LANCZOS).crop((0,0,W,H)).convert('RGBA');title(cv,L,'ko',(WHT,(255,240,170)),z=138,z1=118,y=430,edge=(58,44,122),ew=.15);tag(cv,0);return cv
@cover(ko=('이 세상은','가짜일까?'))
def sim(L,g):return pic(night('#070B2A','#1B2A66',200,9),L,trim(Image.open('a/tools/sim_doc/parts/scope.png').convert('RGBA')),900,dark=1,edge=(8,10,40))
@cover(ko=('while not','christmas:'))
def xmas(L,g):
    cv=full(R('xmas').crop((0,150,1080,1290)),1180,540,560);title(cv,L,'en',(WHT,(255,200,110)),z=170,z1=140,y=420,edge=(4,5,12),ew=.05);tag(cv,1);return cv
@cover(ko=('MBTI 16개','사전에서 찾아봄'))
def mbti_dict(L,g):return pic(flat('#FFE27A','#FFF0B5',1130,480),L,png('mbti_dict/intj.png'),900,c2=(205,72,20))
@cover(ko=('월급이 통장을','스쳐 가는 15초'))
def wolgup(L,g):
    cv=full(R('wol').crop((0,470,1080,1300)),1080,540,690);title(cv,L,'ko',(WHT,YEL),edge=(8,14,18),ew=.08);tag(cv,1);return cv
@cover(ko=('문무 보다가','군가 만든 뱁새'))
def bulgul(L,g):
    a=Image.open('r/bulgul.png').convert('RGB');q=a.resize((1080,874),Image.NEAREST);cv=Image.new('RGBA',(W,H),tuple(np.asarray(q)[2].mean(0).astype(int))+(255,));cv.paste(q,(0,720));ImageDraw.Draw(cv).rectangle((0,1594,W,H),fill=tuple(np.median(np.asarray(q)[-12:],(0,1)).astype(int)));title(cv,L,'px',(WHT,YEL),z=130,z1=120,edge=(14,10,34),ew=.12);tag(cv,1);return cv
def rpg(L,n):
    cv=flat('#3B6FE0' if n==1 else '#7A4CC8');q=R(f'rpg{n}').crop((0,250,1080,1290)).resize((960,924),Image.LANCZOS).convert('RGBA');ImageDraw.Draw(cv).rectangle((52,666,1028,1598),fill=INK);cv.paste(q,(60,670));title(cv,L,'px',(WHT,YEL),z=128,z1=112,edge=(18,18,40),ew=.12);tag(cv,1);return cv
@cover(ko=('내 MBTI의','직장 직업은? 1편'))
def rpg1(L,g):return rpg(L,1)
@cover(ko=('내 MBTI의','직장 직업은? 2편'))
def rpg2(L,g):return rpg(L,2)
@cover(ko=('퇴근 5분 전','팀장님과 눈 마주침'))
def kkul(L,g):
    cv=flat('#F2F2F2');q=R('kkul').crop((0,30,1080,760)).resize((1080,730),Image.NEAREST);cv.paste(q,(0,790));title(cv,L,'px',(WHT,(255,96,96)),z=120,z1=130,edge=(20,20,24),ew=.13);tag(cv,0);return cv
@cover(ko=('신라 진골들','회의하는 법'))
def jingol(L,g):
    cv=flat('#3F8F6B','#66B08C',1130,490);a=png('jingol/r_stand.png');b=png('jingol/r_fan.png');c=png('jingol/r_peek.png');put(cv,b,430,215,bot=1430);put(cv,c,430,880,bot=1430);put(cv,a,620,545,bot=1590);title(cv,L,'ko',edge=(18,58,42));tag(cv,1);return cv
@cover(ko=('겨울 아침 이불 중독','몇 레벨이야?'))
def blanket(L,g):return pic(flat('#9FC1F2','#C6DBFA',1130,490),L,png('blanket/b00.png'),820,c2=(36,72,178))
@cover(ko=('사극 보다가','장군 된 뱁새'))
def yeon(L,g):return pic(night('#141A3E','#41305E',60,2),L,png('yeon/z00.png'),900,cx=560,dark=1,edge=(12,14,40))
@cover(ko=('퇴근길에','최애 노래 나올 때'))
def bob(L,g):return pic(flat('#7ED9B6','#ADEBD2',1140,490),L,png('bob/earphones.png'),900,cx=570,c2=(12,112,84))
@cover(ko=('오늘 버틴 나에게','주는 상장'))
def award(L,g):return pic(flat('#FFD257','#FFE699',1130,490),L,png('award/a08.png'),940,c2=(196,84,0))
@cover(ko=('월급날부터','다음 월급날까지'))
def payday(L,g):return pic(flat('#A5DC86','#CCEFB7',1130,490),L,png('payday/p04.png'),930,c2=(28,116,44))
@cover(ko=('MBTI별 절대','안 어울리는 직업'))
def mbti(L,g):return pic(flat('#F7A6C4','#FBCBDD',1130,490),L,png('mbti/m15.png'),720,cx=570,c2=(190,24,84))
@cover(ko=('일요일 밤','vs 금요일 퇴근'))
def monfri(L,g):
    cv=flat('#4A4188');ImageDraw.Draw(cv).rectangle((540,0,W,H),fill=hx('#FFC85A'))
    m=R('sun');f=R('fri')
    def cut(im,box):                                                        # 바탕(세로 색 변화)을 지우고 몸만 떼기
        q=np.array(im.crop(box)).astype(int);bg=(q[:,:3].mean(1,keepdims=True)+q[:,-3:].mean(1,keepdims=True))/2;d=np.abs(q-bg).max(2);k=(d>26).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(k,8);i=1+int(st[1:,4].argmax());k=(l==i).astype(np.uint8);z=np.zeros((k.shape[0]+2,k.shape[1]+2),np.uint8);p=cv2.copyMakeBorder(k,1,1,1,1,cv2.BORDER_CONSTANT,value=0);z=np.zeros((p.shape[0]+2,p.shape[1]+2),np.uint8);cv2.floodFill(p,z,(0,0),2);k=(p[1:-1,1:-1]!=2).astype(float);k=cv2.GaussianBlur(k,(0,0),.8);return trim(Image.fromarray(np.dstack([q,k*255]).clip(0,255).astype(np.uint8)))
    put(cv,cut(m,(60,880,1000,1520)),500,268,bot=1500);put(cv,cut(f,(60,560,1000,1330)),500,812,bot=1480);title(cv,L,'ko',(WHT,YEL),z=140,z1=140);tag(cv,1);return cv
def main():
    N=sys.argv[1:] or list(C);ok=[]
    for n in N:
        f,T=C[n]
        for g,L in T.items():
            cv=f(L,g).convert('RGB');cv.save(f'out/{n}_{g}.jpg',quality=94,subsampling=0);ok.append((n,g))
    return ok
def sheet(K,fn,cols=8,crop=True):
    w,h=230,307 if crop else 409;S=Image.new('RGB',(cols*(w+8),(len(K)+cols-1)//cols*(h+8)),'white')
    for i,(n,g) in enumerate(K):
        im=Image.open(f'out/{n}_{g}.jpg');im=im.crop((0,240,1080,1680)) if crop else im;S.paste(im.resize((w,h),Image.LANCZOS),(i%cols*(w+8),i//cols*(h+8)))
    S.save(fn,quality=92)
if __name__=='__main__':sheet(main(),'sheet.jpg')
