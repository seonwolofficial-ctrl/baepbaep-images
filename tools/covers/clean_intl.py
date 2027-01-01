"""외국어판 + 4K. python3 clean_intl.py 편(heart|throw|carpet) 언어(en|ja) [video|초 목록]. 그림과 소리는 한국어판 그대로, 화면 글자만 바꾼다
좌표는 1080×1920 그대로 쓰고 cairo의 device scale로 2160×3840에 그린다. 소리는 이미 만든 mp4에서 그대로 가져온다"""
import sys
_a=sys.argv;sys.argv=['x']
from clean_fly import *
import clean_fly as FL,importlib
ED,LG=_a[1],_a[2];K=2;MOD=importlib.import_module({'heart':'clean_heart','throw':'clean_throw','carpet':'clean_carpet'}[ED])
SRC={'heart':'뱁뱁이_하트비행_연인판2.mp4','throw':'뱁뱁이_하트던지기.mp4','carpet':'뱁뱁이_하트융단폭격.mp4'}[ED]
INK,GRY,WHT=(20,20,20),(120,120,120),(255,255,255)
T={'heart':{'it':dict(M1=[(345,'Mi vergogno a dirlo',80,INK)],M2=[(315,'Mi piaci tanto così',98,INK),(414,'(mi si staccavano quasi le ali)',46,GRY)]),
            'es':dict(M1=[(345,'Me da vergüenza decirlo',80,INK)],M2=[(315,'Te quiero así de mucho',98,INK),(414,'(casi se me caen las alas)',46,GRY)]),
            'en':dict(M1=[(345,'Too shy to say it',80,INK)],M2=[(315,'I like you this much',98,INK),(414,'(my wings almost fell off)',46,GRY)]),
            'ja':dict(M1=[(345,'言うのは照れくさくて',80,INK)],M2=[(315,'こんなに好き',104,INK),(414,'(羽が取れるかと思った)',46,GRY)])},
   'throw':{'it':dict(M1=[(330,'Non muoverti da lì',92,INK)],M2=[(330,'Sto caricando l’amore',92,INK)],M4=[(315,'Ti è arrivato?',104,INK),(414,'(non si accettano resi)',48,GRY)]),
            'es':dict(M1=[(330,'No te muevas de ahí',92,INK)],M2=[(330,'Cargando mi amor',92,INK)],M4=[(315,'¿Te llegó?',104,INK),(414,'(no se aceptan devoluciones)',48,GRY)]),
            'en':dict(M1=[(330,'Stay right there',92,INK)],M2=[(330,'Charging up my love',92,INK)],M4=[(315,'Got it?',104,INK),(414,'(no returns)',48,GRY)]),
            'ja':dict(M1=[(330,'そこ動かないでね',92,INK)],M2=[(330,'気持ちチャージ中',92,INK)],M4=[(315,'届いた?',104,INK),(414,'(返品不可)',48,GRY)])},
   'carpet':{'it':dict(M1W=[(330,'Musone avvistato',84,WHT)],M2=[(330,'Sganciate i cuori!',104,INK)],M3=[(330,'Ancora niente sorriso?',96,INK)]),
             'es':dict(M1W=[(330,'Pájaro serio detectado',84,WHT)],M2=[(330,'¡Lancen los corazones!',104,INK)],M3=[(330,'¿Sigues sin sonreír?',96,INK)]),
             'en':dict(M1W=[(330,'Unsmiling bird spotted',84,WHT)],M2=[(330,'Drop the hearts!',104,INK)],M3=[(330,'Still not smiling?',96,INK)]),
             'ja':dict(M1W=[(330,'笑ってない鳥、発見',88,WHT)],M2=[(330,'ハート投下!',108,INK)],M3=[(330,'これでも笑わない?',96,INK)])}}[ED][LG]
_K=[];_IS=C.ImageSurface
def surf(im):
    a=np.array(im).astype(np.uint16);b=np.dstack([a[...,2-j]*a[...,3]//255 for j in range(3)]+[a[...,3]]).astype(np.uint8);d=bytearray(b.tobytes());_K.append(d);s=_IS.create_for_data(d,C.FORMAT_ARGB32,W*K,H*K);s.set_device_scale(K,K);return s
def text(L):
    q=Image.new('RGBA',(W*K,H*K));d=ImageDraw.Draw(q)
    for y,s,z,col_ in L:
        f=lambda z:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',round(z*K),index=0)
        while f(z).getlength(s)>980*K:z-=1
        d.text((540*K,y*K),s,font=f(z),fill=col_+(255,),anchor='mm',stroke_width=0 if col_==WHT else round(z*.09*K),stroke_fill=(255,255,255,255))
    return surf(q)
for k,v in T.items():assert hasattr(MOD,k);setattr(MOD,k,text(v))
def stamp(col_):q=Image.new('RGBA',(W*K,H*K));ImageDraw.Draw(q).text((40*K,1612*K),'@baepbaep_official',font=gaegu(32*K),fill=col_);return surf(q)
MOD.ST=stamp((165,165,165,255))
if ED=='carpet':MOD.STW=stamp((255,255,255,235))
class IS:                                                                  # draw()가 만드는 도화지만 2배로
    create_for_data=staticmethod(_IS.create_for_data)
    def __new__(cls,f,w,h):s=_IS(f,w*K,h*K);s.set_device_scale(K,K);return s
C.ImageSurface=IS
if ED=='throw':
    import cv2
    _M=[]
    def refract(s,t):
        k=sum(t>=v+.035 for v in MOD.CRK)-1
        if k<0:return
        if not _M:
            up=lambda a:np.repeat(np.repeat(a,K,0),K,1);yy,xx=np.mgrid[:H*K,:W*K];y1,x1=np.mgrid[:H,:W]
            for idx,lt in MOD._shards():_M.append(((xx+up(idx%W-x1)*K).clip(0,W*K-1).astype(np.float32),(yy+up(idx//W-y1)*K).clip(0,H*K-1).astype(np.float32),up(lt[...,0]).astype(np.uint8 if lt.max()<256 else np.uint16)))
        s.flush();B=np.frombuffer(s.get_data(),np.uint8).reshape(H*K,W*K,4);mx,my,lt=_M[k];O=cv2.remap(B.copy(),mx,my,cv2.INTER_NEAREST);q=lt<256
        if q.any():O[q]=(O[q].astype(np.uint16)*lt[q][:,None]>>8).astype(np.uint8)
        B[:]=O;s.mark_dirty()
    MOD.refract=refract
draw=MOD.draw_h if ED=='heart' else MOD.draw;SEC=MOD.SEC
def frame(t):
    if ED=='throw' and (w:=.55/60*cl((MOD.TL-t)/.12))>0:
        A=np.zeros((H*K,W*K,4),np.uint16);n=16
        for j in range(n):
            s=draw(max(0,t+w*((j+.5)/n-.5)));A+=np.frombuffer(s.get_data(),np.uint8).reshape(H*K,W*K,4)
        return ((A+n//2)//n).astype(np.uint8).tobytes()
    s=draw(t);return bytes(s.get_data())
if len(_a)>3 and _a[3]=='video':
    fn=f'intl_{ED}_{LG}.mp4';p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W*K}x{H*K}','-r','60','-i','-','-i',SRC,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','17','-maxrate','60M','-bufsize','90M','-pix_fmt','yuv420p','-c:a','copy','-shortest','-movflags','+faststart',fn],stdin=subprocess.PIPE)
    for i in range(round(SEC*60)):p.stdin.write(frame(i/60))
    p.stdin.close();assert p.wait()==0
else:
    import time
    L=[float(v) for v in _a[3:]];S=Image.new('RGB',(len(L)*304,534),'gray')
    for i,t in enumerate(L):a=time.time();b=frame(t);print(t,round(time.time()-a,2));S.paste(Image.fromarray(np.frombuffer(b,np.uint8).reshape(H*K,W*K,4)[...,2::-1]).resize((300,534),Image.LANCZOS),(i*304,0))
    S.save(f'in_{ED}_{LG}.png')
