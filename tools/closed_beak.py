"""Replace an open/divided beak on an approved expression with the closed beak of base v1."""
import numpy as np
from PIL import Image
from scipy import ndimage as N
from cutout import cutout
import os
A=os.path.join(os.path.dirname(__file__),'..','assets')+'/'
def brown(a): r,g,b=[a[...,i].astype(int) for i in range(3)]; return (r-b>45)&(r<150)&(g<105)&(a[...,3]>200)
def beak_box(im,near=None):
    a=np.array(im); m=brown(a); l,n=N.label(N.binary_dilation(m,iterations=5)); z=N.sum(m,l,range(1,n+1)); k=int(np.argmax(z))+1
    y,x=np.where((l==k)&m); return x.min(),y.min(),x.max(),y.max()
def beak_patch():
    b=cutout(A+'base_v1.png'); x0,y0,x1,y1=beak_box(b); a=np.array(b); s=a[y0-26:y1+27,x0-26:x1+27].copy()
    r,g,bb=[s[...,i].astype(int) for i in range(3)]; pink=(r>175)
    dark=~pink; l,n=N.label(dark); z=N.sum(dark,l,range(1,n+1)); keep=N.binary_fill_holes(l==int(np.argmax(z))+1)
    s[...,3]=(N.gaussian_filter(keep.astype(float),.7)*255).astype(np.uint8); return Image.fromarray(s,'RGBA')
# outer beak outline on each cut-out
BOX={6:(305,301,377,372),15:(297,172,387,279),17:(218,461,292,519)}
def close_beak(path):
    im=cutout(path); x0,y0,x1,y1=BOX[int(path[-6:-4])]; a=np.array(im); p=9
    non=(a[...,0].astype(int)<190)&(a[...,3]>200); l,_=N.label(non[y0-p:y1+p,x0-p:x1+p])
    k=np.bincount(l[p+8:-p-8,p+12:-p-12].ravel())[1:].argmax()+1; old=N.binary_fill_holes(N.binary_dilation(l==k,iterations=3))&~((l>0)&(l!=k))
    sub=a[y0-p:y1+p,x0-p:x1+p]; ring=N.binary_dilation(old,iterations=4)&~N.binary_dilation(l>0,iterations=3); sub[old]=list(np.median(sub[ring][:,:3],0).astype(int))+[255]
    out=Image.fromarray(a,'RGBA'); b=beak_patch(); out.alpha_composite(b,(int((x0+x1)/2-b.width/2),int((y0+y1)/2-b.height/2))); return out
if __name__=='__main__':
    S=Image.new('RGB',(1800,900),'#DDEBFA')
    for i,n in enumerate((6,15,17)):
        o=cutout(A+f'emotes/emo_{n:02d}.png'); c=close_beak(A+f'emotes/emo_{n:02d}.png'); x0,y0,x1,y1=beak_box(o); print(n,o.size,(x0,y0,x1,y1))
        for j,q in enumerate((o,c)):
            t=Image.new('RGBA',q.size,'#DDEBFA'); t.alpha_composite(q); cx,cy=(x0+x1)//2,(y0+y1)//2
            t=t.crop((cx-190,cy-150,cx+190,cy+130)).resize((590,435)).convert('RGB'); S.paste(t,(i*600,j*450))
    S.save('/tmp/b.png')
