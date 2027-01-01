"""새 액정 금(하트 던지기의 금과 다른 방식). 큼직한 유리판으로 갈라지고, 금이 간 모양 그대로 조각이 떨어진다.
0) 박히고 정적 1) 금 한 줄이 멈칫멈칫 기어감 2) 나머지가 한꺼번에 3) 판마다 시간차로 와르르"""
import math,heapq,numpy as np
from scipy.spatial import Voronoi
W,H=1080,1920;CC=(585,985);HIT_,C1,C2,FALL=26.59,27.08,27.86,28.12
g=np.random.default_rng(29);S=[]
while len(S)<64:
    r=60+1250*g.uniform()**.8;a=g.uniform(0,2*math.pi);p=(CC[0]+r*math.cos(a)*.72,CC[1]+r*math.sin(a))
    if -60<p[0]<W+60 and -60<p[1]<H+60 and all(math.hypot(p[0]-q[0],p[1]-q[1])>70+r*.075 for q in S):S.append(p)
V=Voronoi(np.array(S+[(-4000,-4000),(5000,-4000),(5000,6000),(-4000,6000),(540,-3500),(540,5500),(-3500,960),(4600,960)]));P=V.vertices
E=[(a,b) for a,b in V.ridge_vertices if a>=0 and b>=0]
def _clip(q):
    for ax,lim,s in((0,-30,1),(0,W+30,-1),(1,-30,1),(1,H+30,-1)):
        o=[]
        for i in range(len(q)):
            a,b=q[i-1],q[i];u,v=s*(a[ax]-lim),s*(b[ax]-lim)
            if (u>=0)!=(v>=0):o.append(a+(b-a)*u/(u-v))
            if v>=0:o.append(b)
        q=o
        if len(q)<3:return None
    return np.array(q)
PL=[]
for i in range(len(S)):
    R=V.regions[V.point_region[i]]
    if -1 in R or len(R)<3:continue
    q=_clip([P[k] for k in R])
    if q is None:continue
    m=q.mean(0);d=math.hypot(*(m-CC));PL.append((m,q-m,FALL+.22*(d/1200)+g.uniform(0,.12),g.uniform(-1,1),g.uniform(0,.13),g.uniform(-1,1)))
N={}
for a,b in E:
    w=math.hypot(*(P[a]-P[b]));N.setdefault(a,[]).append((b,w));N.setdefault(b,[]).append((a,w))
def _dij(s,wob=0):
    D={s:0};pr={};Q=[(0,s)]
    while Q:
        d,u=heapq.heappop(Q)
        if d>D[u]:continue
        for v,w in N[u]:
            e=d+w*(1+wob*((u*7+v*13)%10)/10)
            if e<D.get(v,1e9):D[v]=e;pr[v]=u;heapq.heappush(Q,(e,v))
    return D,pr
s0=min(N,key=lambda k:math.hypot(*(P[k]-CC)));D,_=_dij(s0);_,pr=_dij(s0,.9)
def _path(x,y):
    k=min((k for k in N if k in pr),key=lambda k:math.hypot(P[k][0]-x,P[k][1]-y));o=[k]
    while k!=s0:k=pr[k];o.append(k)
    return [P[k] for k in o[::-1]]
MAIN=(_path(60,60),_path(1040,1840));ON={frozenset(map(tuple,e)) for M in MAIN for e in zip(M,M[1:])}
def _go(M):return np.r_[0,np.cumsum([math.hypot(*(b-a)) for a,b in zip(M,M[1:])])]
def creep(t):
    """금 한 줄이 가는 정도(0~1). 쩌적, 멈칫, 쩌저적, 멈칫, 쩍"""
    x=(t-C1)/(C2-C1);return float(np.interp(x,(0,.12,.34,.50,.66,.90,1),(0,.24,.27,.58,.61,1,1)))
def draw(c,t):
    if t<HIT_:return
    L=[]
    k=creep(t)
    if t<C1:k=0
    for M in MAIN:
        s=_go(M);z=k*s[-1]
        for a,b,u,v in zip(M,M[1:],s,s[1:]):
            if z>u:L.append((a,a+(b-a)*min(1,(z-u)/(v-u)),8.5))
    if t>=C2:
        for q in PL:                                                      # 판마다 빛이 다르게 비침
            [c.line_to(*(q[0]+p)) for p in q[1]];c.close_path();c.set_source_rgba(1,1,1,q[4]);c.fill()
        for a,b in E:
            if frozenset((tuple(P[a]),tuple(P[b]))) in ON:continue
            a,b=(a,b) if D[a]<D[b] else (b,a);w=math.hypot(*(P[b]-P[a]));z=(t-C2)*11000-D[a]
            if z>0:L.append((P[a],P[a]+(P[b]-P[a])*min(1,z/w),6 if w>90 else 5))
    for dx,rgb,f in((0,(1,1,1),2.3),(0,(.06,.06,.08),1)):
        for a,b,w in L:c.move_to(a[0]+dx,a[1]+dx);c.line_to(b[0]+dx,b[1]+dx);c.set_line_width(w*f);c.set_source_rgb(*rgb);c.stroke()
def fall(c,t):
    """금이 간 판이 그대로 떨어진다"""
    for m,q,t0,w,al,sx in PL:
        e=t-t0
        if e>1.3:continue
        if e<0:x,b,f,k=m,0,1,1
        else:x=m+np.array([sx*150*e+(m[0]-CC[0])*.5*e,-150*e+2500*e*e]);b=w*2.6*e;f=1-.6*abs(math.sin(e*4.5*w));k=1+.16*e
        if x[1]>H+500:continue
        co,si=math.cos(b),math.sin(b);[c.line_to(x[0]+k*(p[0]*co-p[1]*si)*f,x[1]+k*(p[0]*si+p[1]*co)) for p in q];c.close_path();c.set_source_rgba(.96,.99,1,al+.16*min(1,max(0,e)/.25));c.fill_preserve();c.set_source_rgb(1,1,1);c.set_line_width(12);c.stroke_preserve();c.set_source_rgb(.06,.06,.08);c.set_line_width(5.5);c.stroke()
