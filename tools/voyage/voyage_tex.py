"""행성·은하·우주 거미줄 재료를 만들어 tex/에 저장한다. 해안선은 Natural Earth(퍼블릭 도메인, npm world-atlas), 나머지는 전부 계산"""
import json,ctypes as T,numpy as np,cv2,os
from PIL import Image,ImageDraw
L=T.CDLL('./voyage_c.so');P=lambda a:a.ctypes.data_as(T.c_void_p);os.makedirs('tex',exist_ok=True)
def land(w,h):
    J=json.load(open('atlas/package/land-50m.json'));s,t=J['transform']['scale'],J['transform']['translate'];A=[]
    for a in J['arcs']:c=np.cumsum(np.array(a),0);A.append(c*s+t)
    im=Image.new('L',(w,h));d=ImageDraw.Draw(im);G=J['objects']['land'];G=G['geometries'] if 'geometries' in G else [G]
    for g in G:
        for poly in g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]:
            for n,r in enumerate(poly):
                q=np.vstack([A[i] if i>=0 else A[~i][::-1] for i in r]);
                x=np.degrees(np.unwrap(np.radians(q[:,0])));y=q[:,1]
                if abs(x[-1]-x[0])>180:x=np.r_[x,x[-1],x[0]];y=np.r_[y,-90,-90]          # 남극: 극까지 채운다
                for o in(-360,0,360):
                    if x.max()+o>-180 and x.min()+o<180:d.polygon([((a+o+180)/360*w,(90-b)/180*h) for a,b in zip(x,y)],fill=0 if n else 255)
    return np.array(im)
w,h=8192,4096;m=land(w,h);co=cv2.GaussianBlur(m,(0,0),34);co=cv2.addWeighted(co,.75,cv2.GaussianBlur(m,(0,0),9),.45,0);m=cv2.GaussianBlur(m,(0,0),1.1)
DRY=((10,23,26,9,1.),(30,24,12,8,.9),(46,24,11,8,1.),(60,32,12,6,.8),(72,27,7,6,.6),(84,40,12,5,.9),(104,42,13,5,.8),(134,-25,15,8,1.),(21,-24,9,7,.85),(-112,33,9,8,.75),(-70,-22,4,9,.8),(-68,-44,5,7,.6),(48,8,6,6,.7),(65,44,14,5,.7))      # 실제 사막 자리(경도, 위도, 폭, 높이, 세기)
gx,gy=np.meshgrid(np.linspace(-180,180,1024),np.linspace(90,-90,512));dr=np.zeros((512,1024),np.float32)
for a,b,u,v,k in DRY:dr=np.maximum(dr,k*np.exp(-((gx-a)/u)**4-((gy-b)/v)**4))
dr=cv2.resize((np.clip(dr,0,1)*255).astype(np.uint8),(w,h),interpolation=cv2.INTER_CUBIC);o=np.empty((h,w,4),np.uint8);L.tex_earth(P(o),w,h,P(m),P(co),P(dr));np.save('tex/earth.npy',o)
c=np.empty((2048,4096),np.uint8);L.tex_cloud(P(c),4096,2048);np.save('tex/cloud.npy',c)
for n,(a,b) in dict(moon=(4096,2048),jup=(4096,2048),sat=(2048,1024)).items():
    o=np.empty((b,a,4),np.uint8);getattr(L,'tex_'+n)(P(o),a,b);np.save(f'tex/{n}.npy',o)
def gal(N,n,arms,pitch,seed,bar):
    g=np.zeros((N,N,3),np.float32);L.galaxy(P(g),N,n,arms,T.c_float(pitch),T.c_uint32(seed),T.c_float(bar));k=N/2200
    s=cv2.GaussianBlur(g,(0,0),.8);d=g*.45+s*.9+cv2.GaussianBlur(g,(0,0),5*k)*1.5+cv2.GaussianBlur(g,(0,0),22*k)*1.5;L.dust(P(d),N,arms,T.c_float(pitch),T.c_uint32(seed));d+=cv2.GaussianBlur(g,(0,0),70*k)*.5
    return d
def grade(d,p,k,sat):
    """은하 색: 가운데는 따뜻한 금빛, 팔은 맑은 파랑"""
    v=1-np.exp(-(d/np.percentile(d.max(2),p))**.92*k);m=v.mean(2,keepdims=True);return np.clip(m+(v-m)*sat,0,1)
def warp(d,N,a,seed):
    """팔이 자로 그은 듯 고르지 않게 결을 비튼다"""
    R=np.random.default_rng(seed);f=lambda q:cv2.resize(R.normal(size=(q,q)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC);u=[a*N*(f(7)*.55+f(15)*.30+f(34)*.14) for _ in range(2)];y,x=np.mgrid[0:N,0:N].astype(np.float32);r=np.clip(np.hypot(x-N/2,y-N/2)/(N*.12),0,1)
    return cv2.remap(d,x+u[0]*r,y+u[1]*r,cv2.INTER_LINEAR)
N=2200;A=gal(N,7000000,2,.30,77,.7);B=gal(N,9000000,4,.30,91,.4);g=warp(A*1.25+B*.62,N,.020,5);v=grade(g,97.2,1.35,2.0)
R=np.random.default_rng(6);lum=v[...,2]*.6+v[...,0]*.2;st=np.zeros_like(v)                       # 낱별과 분홍 성운
for n,sz,col,b0 in((60000,.62,(.86,.93,1),.34),(5000,.95,(.80,.90,1),.8),(900,1.5,(.75,.88,1),1.1),(420,3.2,(1,.36,.58),.62)):
    ly=np.zeros((N,N),np.float32);c=0
    while c<n:
        x,y=R.integers(2,N-2,(2,n*3));q=R.random(n*3)<lum[y,x]**1.3*(np.hypot(x-N/2,y-N/2)>N*.05)*.8;x,y=x[q][:n-c],y[q][:n-c];ly[y,x]+=R.random(len(x))**2+.15;c+=len(x)
    st+=(cv2.GaussianBlur(ly,(0,0),sz)*sz*sz*6.28*b0)[...,None]*np.array(col,np.float32)
yy,xx=np.mgrid[0:N,0:N];r=np.hypot(xx-N/2,yy-N/2)/(N*.47);v=1-(1-v)*(1-np.clip(st,0,.95));v*=(1-np.clip((r-.72)/.28,0,1)**1.5)[...,None]
np.save('tex/galaxy.npy',(np.clip(v,0,1)*255).astype(np.uint8))
S=[]
for i,(a,p,b) in enumerate(((2,.30,.4),(3,.34,.1),(2,.42,.9),(4,.30,.0),(2,.22,.2))):
    q=gal(512,900000,a,p,500+i*37,b);S.append((grade(warp(q,512,.018,i),96.5,1.4,1.9)*255).astype(np.uint8))
np.save('tex/small.npy',np.array(S))
# 우주 거미줄: 고르게 놓은 점을 무작위 밀도의 중력만큼 옮긴다(젤도비치 근사)
def web(N,seed,amp):
    R=np.random.default_rng(seed);k=np.fft.fftfreq(N)*N;kx,ky=np.meshgrid(k,k);k2=kx**2+ky**2;k2[0,0]=1;pw=k2**.10*np.exp(-k2/(2*30**2));pw[0,0]=0
    F=np.fft.fft2(R.normal(size=(N,N)))*pw;dx=np.fft.ifft2(1j*kx/k2*F).real;dy=np.fft.ifft2(1j*ky/k2*F).real;s=amp*N/90/dx.std();yy,xx=np.mgrid[0:N,0:N]
    X=((xx+R.random((N,N))+dx*s)%N);Y=((yy+R.random((N,N))+dy*s)%N);H,_,_=np.histogram2d(Y.ravel(),X.ravel(),bins=N,range=((0,N),(0,N)));return H.astype(np.float32)
D=sum(cv2.GaussianBlur(np.roll(web(2048,s,a),(s*311)%2048,1),(0,0),b)*w_ for s,a,b,w_ in((3,1.10,1.1,1.),(8,.95,2.0,.45)))
v=np.clip(np.log1p(D*.8)/np.log1p(np.percentile(D,99.93)*.8),0,1.15);g=cv2.GaussianBlur(np.clip(v-.45,0,1),(0,0),14)
c=np.stack([18*v**1.4+92*v**3+150*np.clip(v-.72,0,1)**1.5*3+60*g,34*v**1.3+96*v**2.6+140*np.clip(v-.72,0,1)**1.5*3+70*g,96*v**1.15+130*v**2.2+90*g],2);np.save('tex/web.npy',np.clip(c*np.clip((v-.18)/.3,0,1)[...,None],0,255).astype(np.uint8))
