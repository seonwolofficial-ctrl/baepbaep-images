import json;from tb import *
import lay
A={l:np.load(f'back_{l}_gray.npy',mmap_mode='r') for l in('es','en')};N=5382
D=np.zeros((N,2,54,540),np.float32)
J=[(k,i) for k in range(21) for i in(0,1) if L3['es'][k][i]];OUT={}
def eff(l,k,i,dy):
    b=lay_bk(L3[l][k],l)[i];P=np.zeros((420,1080),np.float32)
    for sh in(1,0):
        m,bl=gl(b[0],b[1],l,bool(sh));y0=round(b[2]+b[1]*.34+dy)-bl-140;a0,a1=max(0,y0),min(420,y0+len(m));P[a0:a1]+=m[a0-y0:a1-y0]*(190 if not sh else -70)
    return cv2.resize(P,(540,210),interpolation=cv2.INTER_AREA)
R=[]
for k,i in J:
    r=slice(34+56*i,90+56*i);T=[(eff('es',k,i,dy)-eff('en',k,i,dy))[r] for dy in(0,4,8,12)];n=[float((t*t).sum()) for t in T];v=np.zeros(N)
    for f in range(N):
        g=A['es'][f][r].astype(np.float32)-A['en'][f][r]
        if np.abs(g).max()<12:continue
        c=[float((g*t).sum()) for t in T];q=int(np.argmax([x/np.sqrt(m) for x,m in zip(c,n)]));nc=c[q]/np.sqrt(n[q])/np.sqrt((g*g).sum()+1)
        if nc>.6:v[f]=c[q]/n[q]
    mx=np.percentile(v[v>0],80) if (v>0).any() else 0;on=v>.5*mx;e=np.flatnonzero(np.diff(np.r_[0,on,0].astype(int)));seg=[(int(p),int(q)) for p,q in zip(e[::2],e[1::2]) if q-p>12];fr=lambda x:float(x-1+(.5*mx-v[x-1])/(v[x]-v[x-1])) if 0<x<N else float(x)
    R.append([(fr(p)/60,fr(q)/60) for p,q in seg]);print(k,i,L3['es'][k][i],round(float(mx),2),[(round(a,3),round(b,3)) for a,b in R[-1]])
json.dump([J,R],open('bk_t.json','w'))
