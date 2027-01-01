import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import numpy as np
def rd(fn):
    import OpenEXR;p=OpenEXR.File(fn).parts[0].channels;k=list(p);a=p[k[0]].pixels if len(k)==1 else np.stack([p[q].pixels for q in('R','G','B','A')],-1);return a.astype(np.float32)
def tone(x,e=1.):
    """필름처럼: 밝은 곳은 부드럽게 눌리고 색은 남는다"""
    x=np.maximum(x*e,0);l=x.max(-1,keepdims=True);m=1-np.exp(-l*1.15);y=x/np.maximum(l,1e-6)*m;w=np.clip((l-1.6)/7,0,1)**.8;y=y*(1-w)+w;y=np.clip(y,0,1)**(1/2.2);y=y*.45+.55*y*y*(3-2*y);g=y.mean(-1,keepdims=True);return np.clip(g+(y-g)*1.22,0,1).astype(np.float32)
