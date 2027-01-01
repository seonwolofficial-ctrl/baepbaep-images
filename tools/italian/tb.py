import numpy as np,json,re
from lay import *
import tim
s=open('/home/claude/m/l3.txt').read();L3=eval(s)
def lay_bk(L,l):
    z=min(fit(x,78 if l!='ja' else 72,930,l) for x in L if x);return [(x,z,262+112*i) for i,x in enumerate(L)]
if __name__=='__main__':
    L=[(k,x,z,round(c+z*.34)) for k,b in enumerate(L3['es']) for x,z,c in lay_bk(b,'es') if x]
    A=tim.series('back',L,5382);R=[]
    for j,(k,s_,z,y) in enumerate(L):
        v=A[j];mx=np.percentile(v[v>0],85) if (v>0).any() else 0;on=v>.5*mx;e=np.flatnonzero(np.diff(np.r_[0,on,0].astype(int)));seg=[(int(p),int(q)) for p,q in zip(e[::2],e[1::2]) if q-p>8]
        fr=lambda i:float(i-1+(.5*mx-v[i-1])/(v[i]-v[i-1])) if 0<i<len(v) else float(i)
        R.append([(fr(p)/60,fr(q)/60) for p,q in seg]);print(k,s_,z,round(float(mx)),[(round(a,3),round(b,3)) for a,b in R[-1]])
    json.dump(R,open('bk_t.json','w'))
