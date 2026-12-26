"""가까이서 볼 큰 은하(4400). voyage_tex.py의 은하를 두 배 크기로 다시 계산한다"""
"""행성·은하·우주 거미줄 재료를 만들어 tex/에 저장한다. 해안선은 Natural Earth(퍼블릭 도메인, npm world-atlas), 나머지는 전부 계산"""
import json,ctypes as T,numpy as np,cv2,os
from PIL import Image,ImageDraw
L=T.CDLL('./voyage_c.so');P=lambda a:a.ctypes.data_as(T.c_void_p);os.makedirs('tex',exist_ok=True)
def gal(N,n,arms,pitch,seed,bar):
    g=np.zeros((N,N,3),np.float32);L.galaxy(P(g),N,n,arms,T.c_float(pitch),T.c_uint32(seed),T.c_float(bar));k=N/2200
    s=cv2.GaussianBlur(g,(0,0),1.5);d=g*.45+s*.9+cv2.GaussianBlur(g,(0,0),5*k)*1.5+cv2.GaussianBlur(g,(0,0),22*k)*1.5;L.dust(P(d),N,arms,T.c_float(pitch),T.c_uint32(seed));d+=cv2.GaussianBlur(g,(0,0),70*k)*.5
    return d
def grade(d,p,k,sat):
    """은하 색: 가운데는 따뜻한 금빛, 팔은 맑은 파랑"""
    v=1-np.exp(-(d/np.percentile(d.max(2),p))**.92*k);m=v.mean(2,keepdims=True);return np.clip(m+(v-m)*sat,0,1)
def warp(d,N,a,seed):
    """팔이 자로 그은 듯 고르지 않게 결을 비튼다"""
    R=np.random.default_rng(seed);f=lambda q:cv2.resize(R.normal(size=(q,q)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC);u=[a*N*(f(7)*.55+f(15)*.30+f(34)*.14) for _ in range(2)];y,x=np.mgrid[0:N,0:N].astype(np.float32);r=np.clip(np.hypot(x-N/2,y-N/2)/(N*.12),0,1)
    return cv2.remap(d,x+u[0]*r,y+u[1]*r,cv2.INTER_LINEAR)
N=4400;A=gal(N,34000000,2,.30,77,.7);B=gal(N,40000000,4,.30,91,.4);g=warp(A*1.25+B*.62,N,.020,5);v=grade(g,97.2,1.35,2.0)
R=np.random.default_rng(6);lum=v[...,2]*.6+v[...,0]*.2;st=np.zeros_like(v)                       # 낱별과 분홍 성운
for n,sz,col,b0 in((260000,.75,(.86,.93,1),.34),(16000,1.15,(.80,.90,1),.8),(1500,2.2,(.75,.88,1),1.1),(900,5.0,(1,.36,.58),.62)):
    ly=np.zeros((N,N),np.float32);c=0
    while c<n:
        x,y=R.integers(2,N-2,(2,n*3));q=R.random(n*3)<lum[y,x]**1.3*(np.hypot(x-N/2,y-N/2)>N*.05)*.8;x,y=x[q][:n-c],y[q][:n-c];ly[y,x]+=R.random(len(x))**2+.15;c+=len(x)
    st+=(cv2.GaussianBlur(ly,(0,0),sz)*sz*sz*6.28*b0)[...,None]*np.array(col,np.float32)
yy,xx=np.mgrid[0:N,0:N];r=np.hypot(xx-N/2,yy-N/2)/(N*.47);v=1-(1-v)*(1-np.clip(st,0,.95));v*=(1-np.clip((r-.72)/.28,0,1)**1.5)[...,None]
np.save('tex/galaxy4.npy',(np.clip(v,0,1)*255).astype(np.uint8))
