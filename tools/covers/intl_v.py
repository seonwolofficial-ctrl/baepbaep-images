"""「우주 산책」 외국어 화면판. 그림은 voyage5.py 그대로, 화면 문구만 바꾼다. python3 intl_v.py video a b | test"""
import sys,os
_a=sys.argv;sys.argv=['x']
import voyage5 as VY
from voyage5 import *
from PIL import Image,ImageDraw,ImageFont
KO=list(VY.LINES);VY.LINES=[]
T_={'es':['Esta es la Tierra.','Más allá de la Luna,','más allá de Júpiter,','mucho más lejos, pasando Saturno,','cruzando nuestra inmensa galaxia.','Con lo grande que es el universo,','¿qué es lo que tanto nos preocupa?','Llegué todavía más lejos,','pero nada como estar bajo mi manta.'],
 'en':['This is Earth.','Past the Moon,','past Jupiter,','much farther on, past Saturn,','across our own vast galaxy.','The universe is this big,','so what are we all worrying about?','I went even farther than that,','but my blanket was still the best place.'],
 'ja':['ここは、地球です。','月をこえて、','木星をこえて、','もっとずっと先へ、土星をこえて、','大きな私たちの銀河をわたって。','宇宙はこんなに広いのに、','私たちは何に悩んでいるんだろう？','もっと遠くまで行ってみたけど、','布団の中が、いちばんでした。'],
 'ko':[x for _,_,x in KO]}
IDX={'es':0,'en':0,'ja':0,'ko':1};_M={}
def tm(lg,s):
    if (lg,s) not in _M:
        q=Image.new('L',(W,100));f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-DemiLight.ttc',42,index=IDX[lg]);ImageDraw.Draw(q).text((540,50),s,font=f,fill=255,anchor='mm');_M[lg,s]=np.array(q)
    return _M[lg,s]
def put(o,t,lg):
    for (a,z,_),x in zip(KO,T_[lg]):
        k=cl((t-a)/.35)*cl((z-t)/.45)
        if k>0:lay2(o,tm(lg,x),262,(222,227,236),k)
    return o
def enc(fn):return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-threads','1',fn],stdin=subprocess.PIPE)
def seg(a):
    i0,i1,n=a
    if os.path.exists(f'p_es_{n}.mp4'):return
    P={g:enc(f'tmp_{g}_{n}.mp4') for g in('es',)}
    for i in range(i0,i1):
        t=i/60+T0;o=VY.frame(t)
        for g in P:P[g].stdin.write(put(o.copy(),t,g).tobytes())
    for g in P:P[g].stdin.close();assert P[g].wait()==0
    for g in P:os.rename(f'tmp_{g}_{n}.mp4',f'p_{g}_{n}.mp4')
if _a[1]=='video':
    from multiprocessing import Pool
    N=round(SEC*60);E=np.linspace(0,N,39).astype(int)
    with Pool(2) as q:
        for _ in q.imap_unordered(seg,[(a,b,i) for i,(a,b) in enumerate(zip(E,E[1:]))]):pass
    print('DONE')
else:
    import time
    for u in map(float,_a[2:]):
        a=time.time();o=put(VY.frame(u+T0),u+T0,'ko');b=time.time()-a
        q=subprocess.run(['ffmpeg','-v','error','-ss',str(u),'-i','/home/claude/s/posts/reels/reel_voyage_v2.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout;r=np.frombuffer(q,np.uint8).reshape(H,W,3)
        print(u,round(b,2),'s diff',round(float(np.abs(o.astype(int)-r).mean()),2))
