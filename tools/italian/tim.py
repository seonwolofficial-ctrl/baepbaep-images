import sys;from lay import *
import json
def series(n,lines,F,l='es'):
    """lines: [(block,s,z,y)] → al(t)"""
    a=np.load(f'{n}_es_gray.npy',mmap_mode='r');out=np.zeros((len(lines),F),np.float32);T=[]
    for b,s,z,y in lines:
        M,bl=gl(s,z,l);V=[]
        for dy in(0,3,6,9,12):
            q=np.zeros((420,1080),np.float32);y0=round(y+dy)-bl-140;a0,a1=max(0,y0),min(420,y0+M.shape[0]);q[a0:a1]=M[a0-y0:a1-y0];V.append(cv2.resize(q,(540,210),interpolation=cv2.INTER_AREA))
        r0=max(0,(y-z-140)//2);r1=min(210,(y+z//2+14-140)//2);T.append((r0,r1,[v[r0:r1]-v[r0:r1].mean() for v in V],[float(((v[r0:r1]-v[r0:r1].mean())**2).sum()) for v in V]))
    for i in range(F):
        f=a[i].astype(np.float32)
        for j,(r0,r1,V,N) in enumerate(T):
            g=f[r0:r1];g=g-g.mean();gn=np.sqrt((g*g).sum())+1e-3;c=[float((g*v).sum()) for v in V];k=int(np.argmax([x/np.sqrt(m) for x,m in zip(c,N)]))
            if c[k]/np.sqrt(N[k])/gn>.80:out[j,i]=c[k]/N[k]
    return out
if __name__=='__main__':
    L=[(k,*r) for k in range(32) for r in lay_sk(k,'es')];A=series('skip',L,8216);np.save('sk_al.npy',A);R=[];pos=0
    for j,(k,s,z,y) in enumerate(L):
        v=A[j].copy();mx=np.percentile(v[v>0],90) if (v>0).any() else 0;on=v>.5*mx;on[:0 if j==0 else 0]=False
        e=np.flatnonzero(np.diff(np.r_[0,on,0].astype(int)));seg=[(int(p),int(q)) for p,q in zip(e[::2],e[1::2]) if q-p>8]
        fr=lambda i:float(i-1+(.5*mx-v[i-1])/(v[i]-v[i-1])) if 0<i<len(v) else float(i)
        print(k,repr(s),z,round(float(mx)),[(round(fr(p)/60,3),round(fr(q)/60,3)) for p,q in seg]);R.append([(fr(p)/60,fr(q)/60) for p,q in seg])
    json.dump(R,open('sk_t.json','w'))
