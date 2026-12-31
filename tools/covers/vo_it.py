"""우주 산책 스페인어판: 이미 올린 영어·일본어·한국어판에서 글자 없는 배경을 되살리고 스페인어를 얹는다"""
import subprocess,re,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;P='/home/claude/it/r/posts/reels/';src=dict(en=P+'intl/intl_voyage_en.mp4',ja=P+'intl/intl_voyage_ja.mp4',ko=P+'reel_voyage_v2.mp4',es=P+'intl/intl_voyage_es.mp4')
s=open('../r/tools/voyage/intl_v.py').read();exec("T_="+re.search(r"T_=(\{.*?),\n 'ko'",s,re.S)[1]+'}')
KO=eval(re.search(r'^LINES=(\[.*?\])\s*$',open('../r/tools/voyage/voyage5.py').read(),re.S|re.M)[1]);T_['ko']=[x for _,_,x in KO];T0=-20.;T_['es']=['Esta es la Tierra.','Más allá de la Luna,','más allá de Júpiter,','mucho más lejos, pasando Saturno,','cruzando nuestra inmensa galaxia.','Con lo grande que es el universo,','¿qué es lo que tanto nos preocupa?','Llegué todavía más lejos,','pero nada como estar bajo mi manta.'];T_['it']=['Questa è la Terra.','Oltre la Luna,','oltre Giove,','molto più in là, oltre Saturno,','attraverso la nostra immensa galassia.','L’universo è così grande,','e noi, di cosa ci preoccupiamo?','Sono andato ancora più lontano,','ma il posto migliore era sotto le coperte.'];print(KO)
cl=lambda v:max(0.,min(1.,v));Y=262;A,B=Y-50,Y+50
def tm(l,x):
    q=Image.new('L',(W,100));ImageDraw.Draw(q).text((540,50),x,font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-DemiLight.ttc',42,index=1 if l=='ko' else 0),fill=255,anchor='mm');return np.array(q)
M={l:[tm(l,x) for x in T_[l]] for l in T_}
for x in T_['it']:print(x,Image.fromarray(tm('it',x)).getbbox())
D={l:[cv2.dilate(m,np.ones((7,7),np.uint8))>8 for m in M[l]] for l in src}
rd={l:subprocess.Popen(['ffmpeg','-v','error','-i',f,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE) for l,f in src.items()}
o=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-i',src['en'],'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','17','-maxrate','14M','-bufsize','28M','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','intl_voyage_it.mp4'],stdin=subprocess.PIPE)
i=0;worst=0
while len(b:=rd['en'].stdout.read(W*H*3))==W*H*3:
    f={'en':np.frombuffer(b,np.uint8).reshape(H,W,3)}
    for l in('ja','ko','es'):f[l]=np.frombuffer(rd[l].stdout.read(W*H*3),np.uint8).reshape(H,W,3)
    t=i/60+T0;im=f['en']
    for j,(a,z,_) in enumerate(KO):
        k=cl((t-a)/.35)*cl((z-t)/.45)
        if a-.05<=t<=z+.05:
            im=im.copy();q=f['en'][A:B].copy();bad=D['en'][j].copy()
            for l in('ja','ko','es'):u=bad&~D[l][j];q[u]=f[l][A:B][u];bad&=D[l][j]
            if bad.any():worst=max(worst,int(bad.sum()));q=cv2.inpaint(q,bad.astype(np.uint8),4,cv2.INPAINT_TELEA)
            m=M['it'][j][...,None]/255.*k;im[A:B]=np.round(q*(1-m)+np.array((222,227,236))*m)
    o.stdin.write(im.tobytes());i+=1
o.stdin.close();assert o.wait()==0;print(i,'frames, inpaint max',worst)
