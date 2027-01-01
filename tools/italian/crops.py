import subprocess,sys,numpy as np
from PIL import Image,ImageDraw
def frames(f,a,n=1,step=1):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,(a-.5)/60):.5f}','-i',f,'-frames:v',str((n-1)*step+1),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,1920,1080,3)[::step]
def sheet(spec,fn,cols,z=1):
    ims=[]
    for f,a,n,s,b in spec:
        for j,q in enumerate(frames(f,a,n,s)):
            im=Image.fromarray(q).crop(b);im=im.resize((int(im.width*z),int(im.height*z)));ImageDraw.Draw(im).text((3,3),str(a+j*s),fill=(255,0,0));ims.append(im)
    w,h=ims[0].size;S=Image.new('RGB',(cols*(w+4),-(-len(ims)//cols)*(h+4)))
    for i,im in enumerate(ims):S.paste(im,(i%cols*(w+4),i//cols*(h+4)))
    S.save(fn);print(S.size)
