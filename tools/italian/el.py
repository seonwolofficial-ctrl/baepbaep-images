import sys;sys.path.insert(0,'/home/claude/v')
from lay import *
from scipy.optimize import minimize
LS=('es','en','ja')
def canon(s,z=90,h=150):
    """넓이 1000, 기준점 (500,100)=글자 가운데·기준선"""
    im=Image.new('L',(1000,h));ImageDraw.Draw(im).text((500,100),s,font=fnt(z),fill=255,anchor='ms');return np.asarray(im,np.float32)/255
def inkmap(F,box,dark,ks=15,zone=None,thr=22):
    """F: {lang: frame}. 글자 없는 바탕과 스페인어 글자 세기"""
    x0,y0,x1,y1=box;A=np.stack([F[l][y0:y1,x0:x1] for l in LS]).astype(np.float32);g=A.mean(3)
    k=(g.argmax(0) if dark else g.argmin(0));P=np.take_along_axis(A,k[None,...,None],0)[0]
    pg=P.mean(2);u=pg.round().clip(0,255).astype(np.uint8);md=cv2.medianBlur(u,ks).astype(np.float32);bad=(pg<md-thr) if dark else (pg>md+thr)
    bad&=(ks>15);bad&=cv2.dilate(((A.mean(3).max(0)-A.mean(3).min(0))>12).astype(np.uint8),np.ones((9,25),np.uint8))>0
    if bad.any():P=cv2.inpaint(P.round().clip(0,255).astype(np.uint8),cv2.dilate(bad.astype(np.uint8),np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA).astype(np.float32)
    return P,A[0],bad
class E:
    def __init__(s,es,it,box,dark,f0,a,b,ks=15,thr=22,rot=False,hom=False,z=90):
        s.es,s.it,s.box,s.dark,s.f0,s.a,s.b,s.rot,s.hom=es,it,box,dark,f0,a,b,rot,hom;s.ks=ks;s.thr=thr;s.zone=None;s.C,s.I=canon(es,z),canon(it.strip('@'),round(z*.84) if '@' in it else z);s.p=None;s.prev=None;s.M0=None;s.log=[];s.free=False;s.fill=not hom;s.flip=10**9;s.c=1.;s.top=1085.;s.sta=-1;s.cur=None;s.sq=None
    def warp(s,c,M):
        x0,y0,x1,y1=s.box;T=np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])@M;k=4;S=np.diag([k,k,1.])@T     # 4배로 그려 줄인다
        q=cv2.warpPerspective(c,S,((x1-x0)*k,(y1-y0)*k),flags=cv2.INTER_AREA);return cv2.resize(q,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    def mat(s,p):
        sx,sy,tx,ty=p[:4];r=p[4] if len(p)>4 else 0;sh=p[5] if len(p)>5 else 0
        return np.array([[sx*np.cos(r),-sy*np.sin(r)+sh*sy,tx],[sx*np.sin(r),sy*np.cos(r),ty],[0,0,1]])@np.array([[1,0,-500],[0,1,-100],[0,0,1.]])
    def raw(s,F):
        if getattr(s,'bh',False) and s.M0 is not None:             # 문패: 스페인어 그림 하나만으로. 어두운 획 = 닫힘 - 원본
            x0,y0,x1,y1=s.box;q=F['es'][y0:y1,x0:x1];P=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((19,19),np.uint8)).astype(np.float32);q=q.astype(np.float32);d=(P-q).mean(2);w_=cv2.dilate((s.warp(s.C,s.cur if s.cur is not None else s.M0)>.02).astype(np.uint8),np.ones((1,1),np.uint8));ys,xs=np.where(w_);z_=np.zeros(d.shape,bool)
            if len(ys):z_[max(0,ys.min()-9):ys.max()+10,max(0,xs.min()-(26 if s.free else 7)):xs.max()+8]=True
            return P,q,np.where(z_,d,0),d<0
        P,q,bad=inkmap(F,s.box,s.dark,s.ks,s.zone,s.thr);d=(P-q).mean(2)*(1 if s.dark else -1);return P,q,d,bad
    def score(s,M,d):
        w=s.warp(s.C,M)
        if w.sum()<8:return 0
        ys,xs=np.where(w>.05);b=slice(max(0,ys.min()-3),ys.max()+4),slice(max(0,xs.min()-3),xs.max()+4);a,c=w[b],d[b];a=a-a.mean();c=c-c.mean();return float((a*c).sum()/np.sqrt((a*a).sum()*(c*c).sum()+1e-6))
    def init(s,F,p0=None):
        P,q,d,bad=s.raw(F);m=d>.5*np.percentile(d,99.5);ys,xs=np.where(m);x0,x1,y0,y1=np.percentile(xs,.3),np.percentile(xs,99.7),np.percentile(ys,.3),np.percentile(ys,99.7);cy,cx=np.where(s.C>.5)
        sx=(x1-x0+1)/(cx.max()-cx.min()+1);sy=(y1-y0+1)/(cy.max()-cy.min()+1);tx=s.box[0]+(x0+x1+1)/2-sx*((cx.max()+cx.min())/2-500);ty=s.box[1]+(y0+y1+1)/2-sy*((cy.max()+cy.min())/2-100)
        p=[sx,sy,tx,ty]+([.1,0.] if s.rot else []);best=None
        if p0 is not None:p=p0
        for r0 in((-.1,.0,.1,.2) if s.rot else (0,)):
            pp=list(p)
            if s.rot:pp[4]=r0
            n=len(p);sim=np.array([pp]+[[v+(e if i==j else 0) for j,v in enumerate(pp)] for i,e in enumerate([.03*sx,.05*sy,2,2,.05,.05][:n])])
            r=minimize(lambda v:-s.score(s.mat(v),d),pp,method='Nelder-Mead',options=dict(initial_simplex=sim,maxiter=400,xatol=1e-4,fatol=1e-5))
            if best is None or r.fun<best.fun:best=r
        s.p0=best.x;M=s.mat(best.x);sc=-best.fun
        if s.hom:
            D=np.array([[.5*sx,0],[0,.5*sy]]);x0_=list((M/M[2,2]).ravel()[:8]);st=[.02*sx,.05*sx,2,.01,.04*sy,2,1e-5,1e-4]
            f=lambda v:-s.score(np.append(v,1).reshape(3,3),d)
            v=np.array(x0_)
            for _ in range(4):r=minimize(f,v,method='Nelder-Mead',options=dict(initial_simplex=np.array([v]+[v+np.eye(8)[i]*st[i] for i in range(8)]),maxiter=900,xatol=1e-7,fatol=1e-6));v=r.x
            M=np.append(v,1).reshape(3,3);sc=-r.fun
        s.M0=s.M=M;s.sc0=sc;s.p=s.p0.copy()
        if getattr(s,'bh',False):P,q,d,_=s.raw(F);s.sc0=sc=s.score(M,d)
        w=s.warp(s.C,M);k=w>.9
        if k.sum()<12:k=w>.7
        s.r=np.median(q[k]/np.maximum(P[k],1),0) if s.dark else None;s.ink=None if s.dark else np.median(q[k],0);s.pl=np.median(P[k],0);print(s.es,'→',s.it,'점수',round(sc,3),'p',np.round(s.p0,3),'먹',s.r if s.dark else s.ink,flush=True)
    def track(s,d):
        """지금 프레임의 위치: 카메라가 천천히 움직이면 밀고 키워서 따라가고, 접히는 중이면 세로 비율을 찾는다"""
        ref=s.cur if s.cur is not None else s.M0;a=s.score(ref,d)
        if a>s.sc0-.006:s.cur=ref;return ref,a
        bx=(s.box[0]+s.box[2])/2;by=s.M0[1,2] if 0 else (s.box[1]+s.box[3])/2
        def sim(M,v):k=1+v[2]*.01;return np.array([[k,0,bx*(1-k)+v[0]],[0,k,by*(1-k)+v[1]],[0,0,1]])@M
        def opt(M,st):
            r=minimize(lambda v:-s.score(sim(M,v),d),np.zeros(3),method='Nelder-Mead',options=dict(initial_simplex=np.array([[0,0,0]]+[list(q) for q in np.eye(3)*st]),maxiter=70,xatol=.02,fatol=2e-4));return -r.fun,sim(M,r.x)
        c=[opt(ref,(.8,.8,.5))]
        if c[0][0]<s.sc0-.05:c.append(opt(s.M0,(3,2,1)))
        sc,M=max(c,key=lambda q:q[0])
        if sc>s.sc0-.12 or s.hom:
            if sc>.45:s.cur=M
            return s.cur if s.cur is not None else s.M0,sc
        if getattr(s,'free',False):                                            # 문이 열리며 가로로 좁아진다
            B=ref;q0=np.array([B[0,0],B[1,1],B[0,2]+B[0,0]*500+B[0,1]*100,B[1,2]+B[1,1]*100+B[1,0]*500]);mk=lambda v:s.mat(np.array(v));best=(sc,M)
            for g in((-.06,0,-4,1),(-.12,.01,-10,2),(-.2,.02,-18,3)):
                v0=q0*1;v0[0]*=1+g[0];v0[1]*=1+g[1];v0[2]+=g[2];v0[3]+=g[3];r=minimize(lambda v:-s.score(mk(v),d) if v[0]>.02 else 1,v0,method='Nelder-Mead',options=dict(initial_simplex=np.array([v0]+[v0+np.eye(4)[j]*[.03,.015,5,2][j] for j in range(4)]),maxiter=260,xatol=1e-3,fatol=1e-4))
                if -r.fun>best[0]:best=(-r.fun,mk(r.x))
            if best[0]>.5:s.cur=best[1]
            return best[1],best[0]
        if s.rot:G=[s.sq if s.sq is not None else ref]
        # 접히는 중: 글자가 있는 줄의 위아래로 세로 비율을 어림잡고 다듬는다
        m=d>.45*np.percentile(d,99.7);ys,xs=np.where(m);cy,_=np.where(s.C>.5);y0,y1=np.percentile(ys,1),np.percentile(ys,99);sy=max(.01,(y1-y0+1)/(cy.max()-cy.min()+1));ty=s.box[1]+(y0+y1+1)/2-sy*((cy.max()+cy.min())/2-100);B=s.cur if s.cur is not None else s.M0;best=(sc,M)
        for v0 in([(sy,ty)] if s.sq is None else [(sy,ty),s.sq]):
            def mk(v):q=s.p0.copy();q[0]=s.p0[0];q[1]=v[0];q[2]=s.p0[2]+v[2];q[3]=v[1];return s.mat(q)
            v0=np.array([*v0[:2],0.]);r=minimize(lambda v:-s.score(mk(v),d) if .01<v[0]<1.4*s.p0[1] else 1,v0,method='Nelder-Mead',options=dict(initial_simplex=np.array([v0,v0+[-.2*v0[0],0,0],v0+[0,3,0],v0+[0,0,1.5]]),maxiter=160,xatol=1e-3,fatol=1e-4))
            if -r.fun>best[0]:best=(-r.fun,mk(r.x));s.sq=tuple(r.x[:2])
        return best[1],best[0]
    def turn(s,d):
        """달력 장이 위쪽을 축으로 넘어간다: 비율 c 하나로 높이와 자리가 정해진다"""
        mk=lambda v:s.mat(np.array([s.p0[0],s.p0[1]*v[0],s.p0[2],v[1]+(s.p0[3]-v[1])*v[0]]));best=(-1,None)
        for c0 in(s.c,s.c-.08,s.c-.16,s.c-.26):
            if c0<.03:continue
            r=minimize(lambda v:-s.score(mk(v),d) if .03<v[0]<=s.c+.005 and 1000<v[1]<1140 else 1,np.array([c0,s.top]),method='Nelder-Mead',options=dict(initial_simplex=np.array([[c0,s.top],[c0-.05,s.top],[c0,s.top+12]]),maxiter=90,xatol=1e-3,fatol=1e-4))
            if -r.fun>best[0]+.01:best=(-r.fun,r.x)
        if best[0]>.55:s.c,s.top=best[1]
        return mk(best[1]) if best[1] is not None else s.M0,best[0]
    def apply(s,F,out,i,fixed=False):
        """out(스페인어 바탕)의 글자를 이탈리아어로"""
        P,q,d,bad=s.raw(F)
        if np.percentile(d,99.9)<9:return 0
        M,sc=s.turn(d) if i>=s.flip else (s.M0,1) if i<s.sta else s.track(d)
        if sc<.5 and getattr(s,'bh',False):return sc
        if sc<.5:
            k=cv2.dilate((np.abs(d)>6).astype(np.uint8),np.ones((3,3),np.uint8))>0;x0,y0,x1,y1=s.box;out[y0:y1,x0:x1][k]=P[k].astype(np.uint8);s.log.append((i,round(sc,3)));return sc
        we,wi=s.warp(s.C,M),s.warp(s.I,M);x0,y0,x1,y1=s.box
        if getattr(s,'bh',False) or s.fill:
            mk=cv2.dilate((we>.02).astype(np.uint8),np.ones((5,5),np.uint8));P=cv2.inpaint(q.astype(np.uint8),mk,3,cv2.INPAINT_TELEA).astype(np.float32);d=(P-q).mean(2)*(1 if s.dark else -1)
        full=(P*(1-s.r)).mean(2) if s.dark else np.maximum((s.ink*(P.mean()/max(1,s.pl.mean()))-P).mean(2) if 0 else (s.ink-P).mean(2),6)
        v=np.clip(d/np.maximum(full,4),0,1.1);sg=max(1.6,min(6,abs(M[1,1])*18));num=cv2.GaussianBlur(v*we*we,(0,0),sg);den=cv2.GaussianBlur(we**3,(0,0),sg);V=np.where(den>.012,num/np.maximum(den,1e-4),np.nan)
        if np.isnan(V).any():
            g=cv2.GaussianBlur(v*we*we,(0,0),sg*6)/np.maximum(cv2.GaussianBlur(we**3,(0,0),sg*6),1e-4);V=np.where(np.isnan(V),g,V)
        V=np.clip(V,0,1);a=(wi*V)[...,None]
        # 스페인어 글자가 있던 곳만 바탕으로 되돌린다
        er=cv2.dilate((we>.02).astype(np.uint8),np.ones((5,5),np.uint8))>0;B=out[y0:y1,x0:x1].astype(np.float32);B[er]=P[er];
        o=B*(1-a)+(B*s.r if s.dark else s.ink)*a;out[y0:y1,x0:x1]=np.clip(o+.5,0,255).astype(np.uint8);s.log.append((i,round(sc,3)));return sc
def skip_elems():
    L=[E('Cap. 1  Correr','Cap. 1  Correre',(40,1496,420,1540),1,200,0,345,hom=True,ks=31,thr=7),
     E('Cap. 2  Exámenes','Cap. 2  Esami',(30,1490,460,1540),1,500,325,680,hom=True,ks=31,thr=7),
     E('Cap. 4  Amor','Cap. 4  Amore',(40,1496,420,1540),1,1300,1015,2335,hom=True,ks=31,thr=7),
     E('ESCUELA','SCUOLA',(500,1080,580,1260),0,200,0,345),
     E('EXAMEN','ESAME',(440,780,640,1230),1,500,338,662),
     E('NOS VEMOS AQUÍ','CI VEDIAMO QUI',(510,870,735,1230),0,3500,3088,3882),
     E('NOS VEMOS AQUÍ','CI VEDIAMO QUI',(280,1060,390,1230),0,4000,3880,4566),
     E('Llamando…','Chiamata…',(425,1450,530,1580),0,2450,2314,2584,rot=True),
     E('1 año','1 anno@',(585,1040,880,1300),1,4000,3884,4098,ks=75),
     E('2 años','2 anni',(585,1040,880,1300),1,4120,4093,4163,ks=75),
     E('3 años','3 anni',(585,1040,880,1300),1,4180,4158,4202,ks=75),
     E('4 años','4 anni',(585,1040,880,1300),1,4216,4197,4240,ks=75),
     E('5 años','5 anni',(585,1040,880,1300),1,4400,4235,4570,ks=75)]
    for k,fl,st in((8,4086,-1),(9,4153,4098),(10,4193,4165),(11,4231,4203),(12,10**9,4241)):L[k].flip=fl;L[k].sta=st;L[k].b=fl+14 if fl<10**8 else L[k].b
    return L
