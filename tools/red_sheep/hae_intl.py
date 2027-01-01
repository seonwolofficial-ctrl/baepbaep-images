"""「붉은 양의 해」 외국어판(유튜브용). 그림과 소리는 한국어판 그대로, 글자만 바꾼다.
python3 hae_intl.py sheet | pre en 0 900 f.mp4 | post 1800 2500 이름앞부분 (네 언어를 한 번에)"""
import sys,subprocess,hae as A,hwangeum as HG,numpy as np
from PIL import Image,ImageDraw
W,H=A.W,A.H;LG='en';CC={}
T={'en':dict(t=[('Only 2027’s','*luckiest* people','can see this'),('Huh?',),('You can see it?',),('Happy New Year!',),('That’s not much *sheep*',),('Year of the','Red *Sheep*'),('May *ewe* get','all the luck you want'),('Gathering *luck*',),('Got it?',),('Want more?',)],
 l=[('Like','Love ×2'),('Comment','Wishes ×3'),('Save','Luck ×77'),('Subscribe','Riches ×100')],x='Tap them all'),
'ja':dict(t=[('2027年','*福*が来る人にしか','見えないごあいさつです'),('あれ？',),('見えてます？',),('あけましておめでとうございます',),('*ひつじ*、ちょっと足りないな',),('赤い*ひつじ*の年',),('今年の福、','*メェ*いっぱい受け取ってね'),('*福*、チャージ中',),('届きました？',),('もっと欲しい？',)],
 l=[('高評価','愛 2倍'),('コメント','願い 3倍'),('保存','幸運 77倍'),('登録','金運 100倍')],x='ぜんぶ押すと'),
'es':dict(t=[('Este saludo solo lo ve','quien tendrá *suerte*','en 2027'),('¿Eh?',),('¿Lo ves?',),('¡Feliz Año Nuevo!',),('Poca *lana*, ¿no?',),('El año de la','*Oveja* Roja'),('Que este año','te sobre la *lana*'),('Juntando *suerte*',),('¿Te llegó?',),('¿Quieres más?',)],
 l=[('Dale like','Amor ×2'),('Comenta','Deseos ×3'),('Guarda','Suerte ×77'),('Suscríbete','Lana ×100')],x='Dale a todo'),
'it':dict(t=[('Questo saluto lo vede','solo chi avrà *fortuna*','nel 2027'),('Eh?',),('Lo vedi?',),('Buon anno!',),('Un po’ piccola,','questa *pecora*'),('L’anno della','*Pecora* Rossa'),('Che quest’anno ti vada','tutto *beee*ne'),('Raccolgo *fortuna*',),('Ti è arrivata?',),('Ne vuoi ancora?',)],
 l=[('Mi piace','Amore ×2'),('Commenta','Desideri ×3'),('Salva','Fortuna ×77'),('Iscriviti','Soldi ×100')],x='Premili tutti')}
KO=A.TX_
def F(z,b='SemiBold'):return A.ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSerifCJK-{b}.ttc',z,index=0 if LG=='ja' else 1)
def memo(f):
    def g(*a):
        k=(f.__name__,LG)+a
        if k not in CC:CC[k]=f(*a)
        return CC[k]
    return g
def fit(ss,z,b,w):
    while max(F(z,b).getlength(s.replace('*','')) for s in ss)>w:z-=1
    return z
@memo
def tx(i):
    _,_,_,z,y=KO[i];L=T[LG]['t'][i];z=fit(L,z,'SemiBold',930 if i<8 else 540);f=F(z);im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);n0=len(KO[i][2])
    y-=(len(L)-n0)*z*.66
    for s in L:
        x=540-f.getlength(s.replace('*',''))/2
        for k,r in enumerate(s.split('*')):d.text((x,y),r,font=f,fill=(A.WR if k%2 else A.INK)+(255,),anchor='ls' if 0 else 'lm');x+=f.getlength(r)
        y+=z*1.50
    a=np.array(im)[...,[2,1,0,3]].astype(int);a[...,:3]=a[...,:3]*a[...,3:]//255;a=bytearray(a.astype(np.uint8).tobytes());return A.C.ImageSurface(A.C.FORMAT_ARGB32,W,H,data=a,stride=W*4),a
@memo
def label(i):
    L=T[LG]['l'];ja=LG=='ja';s,q=L[i];o=[];w,m=(q,'') if ja else q.rsplit(' ',1)
    def put(*Q):
        im=Image.new('L',(300,150));d=ImageDraw.Draw(im)
        for s_,f,y_ in Q:d.text((150,y_),s_,font=f,fill=255,anchor='mm')
        return np.array(im).astype(np.float32)/255
    if ja:return [put((s,F(40,'Bold'),34)),put((q,F(48,'Black'),92))]
    z1,z2=fit([k[0] for k in L],38,'Bold',236),fit([k[1].rsplit(' ',1)[0] for k in L],46,'Black',220)
    return [put((s,F(z1,'Bold'),20)),put((w,F(z2,'Black'),64),(m,A.F_(50,'Black'),114))]
@memo
def x2():
    s=T[LG]['x'];z=fit([s],104,'Black',500);o=[]
    for s,f,x,y in((s,F(z,'Black'),278,152),('×2',A.F_(236,'Black'),690,140)):im=Image.new('L',(900,300));ImageDraw.Draw(im).text((x,y),s,font=f,fill=255,anchor='mm');o.append(np.array(im).astype(np.float32)/255)
    return o
@memo
def cap(i):
    s=tx(i)[0];a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,W,4)[...,3].astype(np.float32)/255;import cv2;return a,np.clip(cv2.GaussianBlur(a,(0,0),9)*1.5,0,1)
A.tx=tx;HG.label,HG.x2,HG.cap=label,x2,cap
# 마지막 장면: 무거운 그림은 한 번만 그리고 글자를 언어마다 얹는다
import inspect
src=inspect.getsource(HG.frame);a,b=src.split("    for i,(a_,b_,*_) in enumerate(A.TX_):");a=a.replace('def frame(t):','def base(t):')+"    return F\n";b="def fin(F,t):\n    for i,(a_,b_,*_) in enumerate(A.TX_):"+b
b=b.replace("labels(F,t);times2(F,G,t)","labels(F,t);times2(F,None,t)")
exec(a+b,HG.__dict__)
SW=(A.CE+A.LO)/2;N=3201;CUT=int(np.ceil((SW+A.HK)*60))
def enc(fn):return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-threads','1','-c:v','libx264','-crf','18','-maxrate','20M','-bufsize','30M','-preset','veryfast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',fn],stdin=subprocess.PIPE)
def pre(l,a,b,fn):
    global LG;LG=l;p=enc(fn)
    for i in range(a,b):p.stdin.write(A.raw(i/60-A.HK).tobytes())
    p.stdin.close();assert p.wait()==0
def post(a,b,pf):
    global LG;P={l:enc(f'{pf}_{l}.mp4') for l in T}
    for i in range(a,b):
        t=i/60-A.HK;F0=HG.base(t)
        for l in T:LG=l;P[l].stdin.write(HG.fin(F0.copy(),t).tobytes())
    for p in P.values():p.stdin.close();assert p.wait()==0
def sheet():
    global LG;Ts=[1.2,4.6,5.9,9.,11.6,19.5,26.,31.5];Te=[A.T5+.8+A.HK,A.T6+.7+A.HK,A.CT_[3]+.7+A.HK,A.X2+.7+A.HK];B=[HG.base(x-A.HK) for x in Te]
    for l in T:
        LG=l;Z=Image.new('RGB',(6*366,2*650),'gray')
        for j,h in enumerate(Ts+Te):
            r=A.raw(h-A.HK) if j<8 else HG.fin(B[j-8].copy(),h-A.HK);Z.paste(Image.fromarray(r[...,2::-1]).resize((360,640),Image.LANCZOS),(j%6*366,j//6*650))
        Z.save(f's_{l}.png')
if __name__=='__main__':
    m=sys.argv[1]
    if m=='cut':print(CUT,N)
    if m=='sheet':sheet()
    if m=='pre':pre(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
    if m=='post':post(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
