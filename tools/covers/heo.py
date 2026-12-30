"""「2026년 주요 업적」(허언증 릴스). python3 heo.py [video] → heo.mp4 / 없이 돌리면 검수 그림. heo_bird.py, Gaegu Bold 글꼴 필요"""
from heo_bird import *
import sys,subprocess,wave,os
from PIL import Image
W,H=1080,1920;S=.55;GY=1520;SEC=17.6;SR=44100;BX,GX=380,745
TITLE='2026년 주요 업적'
#      줄, 나타남, 다 나오는 데 걸리는 시간, O 치는 때
IT=[('복싱 대회 입상',-1,.1,.70),('직접 만든 앱 10만 다운로드',1.20,.60,2.05),('5개 국어 마스터',2.60,.45,3.30),('자산 50억 달성',3.90,.50,4.70),('연예인급 재벌 3세 고백 거절',5.95,.85,7.10),('노벨상 수상 거절',7.75,.55,8.60),('AI 셋이 덤볐는데 암산으로 이김',9.30,1.0,10.65),('허언증 치료',11.40,.45,99)]
OD=.32;SHADE=5.22;FS=58;Y0,DY,CXB=408,81,906
Z=[1.05,1.10,1.15,1.25,1.34,1.44,1.56]                                     # O를 칠 때마다 부푸는 크기
NEARO,GRAB,X1,X2,PFF=12.10,12.78,13.30,13.58,14.55;PFE=PFF+1.05
RED=(.87,.22,.18)
# 언어판: HEO_LANG=en|ja. 움직임과 소리는 한국어판과 같고 화면 글자만 바뀐다. 영어판은 O 대신 체크 표시
LANG=os.environ.get('HEO_LANG','ko');FONT={'ja':'Yusei Magic'}.get(LANG,'Gaegu');OUT='heo.mp4' if LANG=='ko' else f'heo_{LANG}.mp4'
LB=[x[0] for x in IT]
if LANG=='en':TITLE='My 2026 Achievements';LB=['Won a boxing medal','Made an app with 100K downloads','Fluent in 5 languages','Net worth: $5 million','Rejected a gorgeous billionaire heir','Rejected the Nobel Prize','Beat 3 AIs with mental math','Stopped lying']
if LANG=='es':TITLE='Mis logros de 2026';LB=['Gané una medalla de boxeo','Hice una app con 100 mil descargas','Hablo 5 idiomas con fluidez','Patrimonio: 5 millones de dólares','Rechacé a un galán multimillonario','Rechacé el Premio Nobel','Les gané a 3 IA en cálculo mental','Dejé de mentir']
if LANG=='ja':TITLE='2026年の主な実績';LB=['ボクシング大会で入賞','自作アプリ10万ダウンロード','5か国語をマスター','総資産5億円達成','芸能人級の財閥3世の告白を辞退','ノーベル賞を辞退','AI3台に挑まれ暗算で勝利','虚言癖を克服']
sm=lambda k:k*k*(3-2*k)
def key(t,*K):
    if t<=K[0][0]:return K[0][1]
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<b:return u+(v-u)*sm((t-a)/(b-a))
    return K[-1][1]
def snap(t,*K):
    v=K[0][1]
    for at,to in K[1:]:
        if t<at:break
        d=t-at;v=to if d>.35 else to+(v-to)*math.exp(-d*22)*math.cos(d*18)
    return v
def soft(t,*K):
    """고갯짓: 0.16초에 부드럽게 휙"""
    v=K[0][1]
    for at,to in K[1:]:
        if t<at:break
        v=v+(to-v)*sm(cl((t-at)/.17))
    return v
def blink(t,*A):return min([1]+[key(t,(a,1),(a+.05,.04),(a+.08,.04),(a+.14,1)) for a in A])
def hop(t,a,d,h):k=(t-a)/d;return 4*h*k*(1-k) if 0<k<1 else 0
def symof(v):q=cl(1-abs(v)/10);return q*q*(3-2*q)
def by(i):return Y0+DY*i
# ── 펜 끝이 지나는 길 ───
def opt(i,k):
    if LANG in('en','es'):
        q=1.35*k-.35;j=(i%3-1)*1.5
        return (CXB-27+19*k/.26,by(i)-1+j+21*k/.26) if k<.26 else (CXB-8+36*(k-.26)/.74,by(i)+20+j-48*(k-.26)/.74)
    a=math.radians(-105+392*k);r=1+.05*math.sin(k*5+i*1.7);return CXB+27*r*math.cos(a),by(i)+25*r*math.sin(a)-2*k
XS=[((-25,-25),(25,25)),((25,-26),(-26,24))]
def xpt(j,k):(a,b),(p,q)=XS[j];return CXB+a+(p-a)*k,by(7)+b+(q-b)*k
PATH=[(-1,opt(0,0))]
def pen(t):
    for i,(_,a,d,o) in enumerate(IT[:7]):
        if o<=t<o+OD:return opt(i,sm((t-o)/OD))
    for j,a in enumerate((X1,X2)):
        if a<=t<a+.13:return xpt(j,(t-a)/.13)
    K=[(-1,(CXB+70,by(0)+30)),(IT[0][3]-.22,(CXB+70,by(0)+30)),(IT[0][3],opt(0,0))]
    for i in range(7):
        o=IT[i][3]+OD;n=IT[i+1];K+=[(o,opt(i,1)),(o+.16,(CXB+66,by(i)+22)),(max(n[1],o+.17),(CXB+66,by(i)+22)),(max(n[1],o+.17)+.22,(CXB+66,by(i+1)+18))]
        if i<6:K+=[(n[3]-.16,(CXB+66,by(i+1)+18)),(n[3],opt(i+1,0))]
    hx,hy=opt(7,0);K+=[(NEARO-.25,(CXB+66,by(7)+18)),(NEARO,(hx+14,hy-16)),(GRAB,(hx+14,hy-16)),(GRAB+.14,(CXB+96,by(7)-34)),(X1-.12,(CXB+60,by(7)-62)),(X1,xpt(0,0)),(X1+.13,xpt(0,1)),(X2,xpt(1,0)),(X2+.13,xpt(1,1)),(X2+.35,(CXB+72,by(7)+34)),(99,(CXB+72,by(7)+34))]
    return key(t,*[(a,p[0]) for a,p in K]),key(t,*[(a,p[1]) for a,p in K])
# ── 새 둘 ───
def zoom(t):
    v=1
    for i,z in enumerate(Z):
        a=IT[i][3]+OD+.02;d=t-a
        if d>0:v+=(z-v)*(1-math.exp(-d*13)*math.cos(d*21))
    if t>PFF:
        k=(t-PFF)/(PFE-PFF);v=v+(.95-v)*(1-(1-k)**1.7) if k<1 else 1-.05*math.exp(-(t-PFE)*7)*math.cos((t-PFE)*13)
    return v
def reach(p,x,st,tx,ty):
    """펜 쪽을 향하는 날개 각도"""
    sx,sy=world(x,GY,p,st,S,208,498);sg=-1 if p['yaw']<0 else 1;return cl(math.degrees(math.atan2(ty-sy,(tx-sx)*sg))+38,-34,24)
def boy(t):
    p=dict(yaw=24,sq=1+.012*math.sin(t*4.6),x=BX,rot=0,zoom=zoom(t))
    L=[(0,10)];Q=[(0,-14)]
    for i,(_,a,d,o) in enumerate(IT[:7]):
        if i:L.append((max(a-.02,IT[i-1][3]+OD+.3),12));Q.append((max(a-.02,IT[i-1][3]+OD+.3),-15))
        L.append((o+OD+.03,-22));Q.append((o+OD+.03,-4-3.0*i))              # O를 치고 이쪽을 보며 턱을 든다. 뒤로 갈수록 더
    L+=[(IT[7][1],12),(GRAB+.10,16),(X2+.30,-22)];Q+=[(IT[7][1],-14),(GRAB+.10,-6),(X2+.30,-8),(PFE+.05,2)]
    if True:i=max(j for j,q in enumerate(L) if q[0]<=t);L=L[:i+1]
    p['look']=soft(t,*L);p['pitch']=soft(t,*[q for q in Q if q[0]<=t])
    lean=soft(t,*([(0,0)]+[(o+OD+.03,-1.0*i) for i,(_,_,_,o) in enumerate(IT[:7])]+[(IT[7][1],0)]));p['rot']=lean
    for i,(s_,a,d,o) in enumerate(IT):                                       # 말하는 박자
        a=max(a,.05);n=len(s_.replace(' ',''));m=max(2,n//2);dd=.45 if i==0 else d
        for j in range(m):p['sq']*=1-.018*math.exp(-((t-a-dd*j/m)/.045)**2)
        if i<7:p['sq']*=1-.05*math.exp(-((t-o-OD+.03)/.05)**2)                # 부풀기 직전 살짝 웅크림
    e=t-SHADE;p['pitch']+=22*key(e,(-.16,0),(-.02,1),(.05,1),(.24,0))         # 까딱
    p['sq']*=1-.035*math.exp(-((e-.02)/.05)**2);p['shade']=0 if e<-.02 else 1-math.exp(-(e+.02)*26)*math.cos((e+.02)*30)*1.0
    p['lid']=blink(t,1.05,3.0,16.35,16.62)
    ho=key(t,(GRAB,1),(GRAB+.55,1),(GRAB+.80,0));p['opB']=ho
    if PFF<t<PFE+.1:
        k=cl(1-(t-PFF)/(PFE-PFF));f=(t-PFF);p['rot']+=4.2*k**.5*math.sin(f*2*math.pi*7.5);p['x']+=6*k**.5*math.sin(f*2*math.pi*9);p['sq']*=1+.045*k**.5*math.sin(f*2*math.pi*11)
    p['crook']=1.0*key(t,(PFE-.35,0),(PFE-.12,1.18),(PFE+.05,.95),(PFE+.16,1))
    tx,ty=pen(min(t,GRAB));p['degB']=reach(p,p['x'],None,tx,ty);p['sym']=symof(p['yaw']+p['look']);return p
STEP=[(7.10+OD+.05,22),(8.60+OD+.05,24),(10.65+OD+.05,30)]                    # 밀려나는 때
def girl(t):
    p=dict(yaw=-26,sq=1+.010*math.sin(t*4.2+1),x=GX,rot=0,eyes='shut')
    for a,d in STEP:p['x']+=d*key(t,(a,0),(a+.20,1));p['up']=p.get('up',0)+hop(t,a,.20,20);p['sq']*=1-.07*math.exp(-((t-a-.24)/.05)**2)
    # 새침 → 4번에서 한쪽 눈 → 5·6·7번마다 점점 오래 쳐다봄 → 8번에서 두 눈
    p['look']=soft(t,(0,34),(4.95,14),(5.75,38),(7.50,6),(8.35,34),(9.00,4),(9.75,30),(11.05,0),(11.75,30),(12.20,4),(13.0,40),(13.95,2),(PFE+.25,38))
    p['pitch']=soft(t,(0,-12),(4.95,-4),(5.75,-14),(7.50,-4),(8.35,-14),(9.00,-4),(9.75,-14),(11.05,-4),(11.75,-10),(12.20,-6),(13.0,-14),(13.95,-2),(PFE+.25,-15))
    o=any(a<t<b for a,b in((7.56,8.32),(9.06,9.72),(11.08,PFE+.27)))
    if o:p['eyes']=None;p['lid']=blink(t,11.75,12.34)
    elif 5.02<t<5.75:p['eyes']='peek';p['peek']=1
    p['opB']=key(t,(GRAB-.16,0),(GRAB-.02,1),(99,1))
    for a in(X1,X2):p['sq']*=1-.06*math.exp(-((t-a-.10)/.05)**2);p['rot']-=0;p['up']=p.get('up',0)+hop(t,a-.08,.18,12)
    p['up']=p.get('up',0)+hop(t,GRAB-.14,.22,34)
    if t<GRAB:
        q=boy(GRAB);tx,ty=world(q['x'],GY,q,None,S,*wpt(1,q['degB'],122,-88))
    else:tx,ty=pen(t)
    p['degB']=reach(p,p['x'],GIRL,tx,ty);p['sym']=symof(p['yaw']+p['look']);return p
def springs(fn,x0,n=int(SEC*240)+8):
    P=[];st=[0]*4;O=[]
    for i in range(n):q=fn(i/240);P.append(((q['x']-x0),-q.get('up',0)+(1-q['sq'])*120+q['pitch']*.5-90*q.get('zoom',1),q['yaw']+q['look']*.6))
    for i in range(n):
        a,b=P[max(0,i-1)],P[i];vx,vy,w_=[(b[j]-a[j])*240 for j in range(3)];f=1 if b[2]>=0 else -1;vx=vx if abs(vx)>90 else vx*.2
        goal=(cl(vy*.022,-22,22),cl(f*vx*.05+w_*.05*f+vy*.012,-38,38))
        for k,(w,z) in enumerate(((19,.32),(25,.26))):st[k*2+1]+=(w*w*(goal[k]-st[k*2])-2*z*w*st[k*2+1])/240;st[k*2]+=st[k*2+1]/240
        O.append((st[0],st[2]))
    return lambda t:dict(zip(('sway','hair'),O[round(t*240)]))
SB,SG=springs(boy,BX),springs(girl,GX)
import unicodedata
BASE=lambda w:''.join(q for q in unicodedata.normalize('NFD',w) if q!='\u0301')
def text(c,s,x,y,z,anchor=0,k=(.08,.08,.08),font=None):
    """개구체는 빈칸이 넓어서 글자 크기의 0.24배로 좁힌다"""
    c.select_font_face(font or FONT,C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_NORMAL if (font or FONT)=='Yusei Magic' else C.FONT_WEIGHT_BOLD);c.set_font_size(z);R_=s.split(' ');W_=[BASE(w) for w in R_];A=[c.text_extents(w)[4] for w in W_];g=.24*z;x-=(sum(A)+g*(len(A)-1))*anchor;c.set_source_rgb(*k)
    for w,a,r in zip(W_,A,R_):
        c.move_to(x,y);c.show_text(w)
        for i,h in enumerate(r):
            if h!=BASE(h):                                                 # 개구체 글꼴에 없는 악센트는 손글씨 획으로 직접 긋는다
                e=c.text_extents(w[:i])[4];xb,yb,ww,hh=c.text_extents(w[i])[:4];m=x+e+xb+ww/2;t=y+yb;c.new_path();c.move_to(m+.09*z,t-.21*z);c.line_to(m-.03*z,t-.07*z);c.set_line_width(z*.075);c.stroke()
        x+=a+g
    c.new_path();return x-g
def wid(s,z):
    c=C.Context(C.ImageSurface(C.FORMAT_RGB24,8,8));return text(c,s,0,0,z)
TZ=118;FS=FS if LANG=='ko' else 60
if LANG!='ko':
    while wid(TITLE,TZ)>930:TZ-=1
    while max(wid(x,FS) for x in LB)>684:FS-=1
def ink(c,P):
    c.new_path()
    for q in P:c.line_to(*q)
    c.set_source_rgb(*RED);c.set_line_width(9.5);c.stroke()
def draw(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint()
    text(c,TITLE,W/2,306,TZ,.5)
    for i,(_,a,d,o) in enumerate(IT):
        if t<a:continue
        s_=LB[i]
        n=len(s_) if a<0 else min(len(s_),1+int((t-a)/d*len(s_)));y=by(i)+21;text(c,f'{i+1}.',84,y,FS);text(c,s_[:n],142,y,FS)
        if n==len(s_):text(c,'(',CXB-50,by(i)+19,65,.5,font='Gaegu');text(c,')',CXB+50,by(i)+19,65,.5,font='Gaegu')
        if t>o:k=sm(cl((t-o)/OD));ink(c,[opt(i,k*j/40) for j in range(41)])
    for j,a in enumerate((X1,X2)):
        if t>a:ink(c,[xpt(j,0),xpt(j,cl((t-a)/.13))])
    text(c,'@baepbaep_official',40,1625,32,0,(.65,.65,.65),'Gaegu')
    b=boy(t);b.update(SB(t));g=girl(t);g.update(SG(t))
    # 지시봉: 쥔 자리에서 펜 끝까지. 안테나처럼 세 마디가 늘고 준다
    hb=world(b['x'],GY,b,None,S,*wpt(1,b['degB'],118,-84));hg=world(g['x'],GY,g,GIRL,S,*wpt(1,g['degB'],118,-84));k=key(t,(GRAB,0),(GRAB+.13,1));gx,gy=hb[0]+(hg[0]-hb[0])*k,hb[1]+(hg[1]-hb[1])*k;tx,ty=pen(t)
    d=math.hypot(tx-gx,ty-gy);ux,uy=(tx-gx)/d,(ty-gy)/d;P=lambda q:(gx+ux*q,gy+uy*q);m=d-30
    c.set_source_rgb(0,0,0)
    for a,z,w in((-34,m*.34,17),(m*.34,m*.68,12.5),(m*.68,m,8.5)):c.move_to(*P(a));c.line_to(*P(z));c.set_line_width(w);c.stroke()
    c.move_to(*P(m-6));c.line_to(*P(d-9));c.set_line_width(21);c.stroke();c.move_to(*P(m-6));c.line_to(*P(d-9));c.set_source_rgb(*RED);c.set_line_width(9.5);c.stroke()
    bird(c,g['x'],GY,g,GIRL,S);bird(c,b['x'],GY,b,None,S);return s
def arr(t):s=draw(t);s.flush();return np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)[...,2::-1]
def sheet(T,fn,cols=6,box=(0,180,1080,1660),w=320):
    h=w*(box[3]-box[1])//(box[2]-box[0]);Q=Image.new('RGB',(cols*(w+4),-(-len(T)//cols)*(h+4)),'gray')
    for i,t in enumerate(T):Q.paste(Image.fromarray(arr(t)).crop(box).resize((w,h),Image.LANCZOS),(i%cols*(w+4),i//cols*(h+4)))
    Q.save(fn)
def sound(fn):
    """전부 직접 합성: 새소리 말, 펜 긋기, 부풀기, 선글라스 착, 푸슈슉"""
    from scipy.signal import lfilter
    n=int(SEC*SR);o=np.zeros(n);rg=np.random.default_rng(4);T_=lambda d:np.arange(int(d*SR))/SR
    def add(t,x,v):i=int(t*SR);e=min(n,i+len(x));o[i:e]+=x[:e-i]*v
    def lp(x,f):q=1-math.exp(-2*math.pi*f/SR);return lfilter([q],[1,-(1-q)],x)
    ns=lambda d:rg.normal(size=int(d*SR))
    def chirp(d,f0,f1,f2):u=T_(d);k=u/d;f=np.where(k<.4,f0+(f1-f0)*k/.4,f1+(f2-f1)*(k-.4)/.6);ph=2*np.pi*np.cumsum(f)/SR;return (np.sin(ph)+.18*np.sin(2*ph))*np.sin(np.pi*k)**.7
    band=lambda x,a,b:lp(x,b)-lp(x,a)
    for i,(s_,a,d,_) in enumerate(IT):                                       # 자랑할수록 음이 조금씩 높아진다
        a=max(a,.05);d=.45 if i==0 else d;m=max(3,round(len(s_.replace(' ',''))*.75));B=1330+45*i
        for j in range(m):
            f=B*(1+.09*math.sin(j*2.1+i)+.05*(j==1));L=d/m*.92
            if j==m-1:f*=1.10;L*=1.6
            add(a+d*j/m,chirp(max(.07,L),f*.92,f,f*(.86 if j<m-1 else 1.12)),.13)
    for i,(_,_,_,a) in enumerate(IT[:7]):
        u=T_(OD);add(a,band(ns(OD),1500,5200)*(.5+.5*np.sin(2*np.pi*2.2*u/OD-1.2))*np.sin(np.pi*u/OD)**.5,.42)                                    # 슥
        L=.20+.02*i;u=T_(L);add(a+OD+.02,np.sin(2*np.pi*np.cumsum(190+35*i+(330+30*i)*(u/L)**1.5)/SR)*np.sin(np.pi*u/L)**.8,.10+.014*i);add(a+OD+.02,band(ns(L),300,1500)*np.sin(np.pi*u/L),.25)      # 뿍
    u=T_(.05);add(SHADE,np.sin(2*np.pi*1150*u)*np.exp(-u*95),.30);add(SHADE,band(ns(.05),1800,7000)*np.exp(-u*90),.55)                               # 착
    u=T_(.18);add(GRAB-.06,band(ns(.18),700,3500)*np.sin(np.pi*u/.18)**2,.75);u=T_(.06);add(GRAB+.02,np.sin(2*np.pi*620*u)*np.exp(-u*60),.28)      # 휙, 탁
    for a in(X1,X2):u=T_(.15);add(a-.01,band(ns(.15),1300,5600)*np.sin(np.pi*u/.15)**.4,.95);u=T_(.12);add(a+.11,np.sin(2*np.pi*(150*u-250*u*u))*np.exp(-u*30),.42)
    L=PFE-PFF;u=T_(L);k=u/L;am=.55+.45*np.sin(2*np.pi*np.cumsum(38-20*k)/SR);x=band(ns(L),700,4200)*am*(1-k)**.55*np.minimum(1,u/.02);add(PFF,x,.85)
    add(PFF,np.sin(2*np.pi*np.cumsum(560-400*k**.8)/SR)*am*(1-k)**.7*np.minimum(1,u/.02),.16);add(PFE+.02,chirp(.10,700,620,430),.10)                # 푸슈슉 … 뽁
    o+=lp(ns(SEC)[:n] if len(ns(SEC))>=n else np.zeros(n),500)*.010                                                                                 # 옅은 방 공기
    o=np.tanh(o*1.1);o*=.6/np.abs(o).max()
    with wave.open(fn,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
def part(a):
    i0,i1,fn=a;p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for i in range(i0,i1):s=draw(i/60);s.flush();p.stdin.write(bytes(s.get_data()))
    p.stdin.close();assert p.wait()==0
if __name__=='__main__' and 'video' in sys.argv:
    from multiprocessing import Pool
    N_=round(SEC*60);m=N_//2;sound('_h.wav')
    with Pool(2) as P_:P_.map(part,[(0,m,f'_h0{LANG}.mp4'),(m,N_,f'_h1{LANG}.mp4')],1)
    open('_h.txt','w').write(f"file '_h0{LANG}.mp4'\nfile '_h1{LANG}.mp4'\n");subprocess.run('ffmpeg -y -loglevel error -f concat -i _h.txt -i _h.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart '+OUT,shell=True,check=True)
elif __name__=='__main__' and 'zoom' not in sys.argv:sheet([0,1.1,3.7,5.0,5.3,6.6,7.8,9.05,10.75,11.15,12.3,12.8,13.0,13.4,14.2,14.9,15.3,16.8],f'heo_{LANG}.png')
if 'zoom' in sys.argv:sheet([.2,5.6,10.95,11.9,12.72,13.0,13.9,15.2,17],'z.png',3,(0,900,1080,1660),640);sheet([11.2],'t.png',1,(0,180,1080,1050),1080)
