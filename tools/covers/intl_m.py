"""「이 맛에 산다」 외국어 화면판. 발행본(초안 4) 위의 한국어 글자만 지우고 새 글자를 얹는다. python3 intl_m.py en|ja"""
import subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;LG=sys.argv[1];SRC='/home/claude/v/mind_ko.mp4'
T={'it':(('Ma io, per cosa vivo?',68),('Ecco per cosa vivo.',80)),'es':(('¿Para qué vivo?',68),('Para esto vivo.',80)),'en':(('What am I living for?',68),('This is what I live for.',80)),'ja':(('なんのために生きてるんだろう',62),('このために生きてる',84))}[LG]
CJ='/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc';cl=lambda v:max(0.,min(1.,v))
def tag(s,z,w):q=Image.new('L',(W,200));f=ImageFont.truetype(CJ%w,z,index=0);assert f.getlength(s)<960,f.getlength(s);print(s,round(f.getlength(s)));ImageDraw.Draw(q).text((540,100),s,font=f,fill=255,anchor='mm');return np.array(q,np.float32)[...,None]/255
A,B=tag(*T[0],'Regular'),tag(*T[1],'Medium')
r=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-i',SRC,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',f'mind_{LG}.mp4'],stdin=subprocess.PIPE)
i=0
while len(b:=r.stdout.read(W*H*3))==W*H*3:
    t=i/60;im=np.frombuffer(b,np.uint8).reshape(H,W,3)
    for a,z,x0,x1,M,ink,fi,fo in((3.0,5.9,395,685,A,(255,255,255),.45,.45),(17.25,19.85,315,768,B,(38,28,26),.09,.25)):
        if a-.03<=t<=z+.03:
            im=im.copy();s=im[415:515].astype(np.float32);l=s[:,x0-12:x0].mean(1,keepdims=True);q=s[:,x1:x1+12].mean(1,keepdims=True);u=np.linspace(0,1,x1-x0)[None,:,None];im[415:515,x0:x1]=np.round(l*(1-u)+q*u)
            k=cl((t-a)/fi)*cl((z-t)/fo);v=im[360:560].astype(np.float32);im[360:560]=np.round(v*(1-M*k)+np.array(ink,np.float32)*M*k)
    p.stdin.write(im.tobytes());i+=1
p.stdin.close();assert p.wait()==0;print(i,'frames')
