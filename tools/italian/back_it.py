import sys,json,subprocess,functools,math;from el import *;from crops import frames;from tb import L3,lay_bk
from scipy.interpolate import PchipInterpolator
W,H=1080,1920;V='/home/claude/v/back_%s.mp4';N=5382;AL=('en','es','ja');R0,R1=150,500;OS=89.7
J,T=json.load(open('bk_t.json'));Q={}
for (k,i),t in zip(J,T):Q[k,i]=(t[0][0]-.18,(t[-1][1]+.12) if k<20 else 999)
INK=np.array((255,250,242),np.float32);SHC=np.array((26,16,44),np.float32)
def al(k,i,t):
    a,b=Q[k,i]
    return Kf(t,a,a+.36)*(1-Kf(t,b-.24,b)) if a<=t<b else 0
@functools.lru_cache(400)
def line(l,s,z,sh):
    f=fnt(z,l);w,h=int(f.getlength(s))+180,int(z*1.5)+130;im=Image.new('L',(w,h));ImageDraw.Draw(im).text((w/2,h/2+z*.34),s,font=f,fill=255,anchor='ms')
    if sh:a=np.asarray(im.filter(ImageFilter.GaussianBlur(17)),np.float32)/255*1.25+np.asarray(im.filter(ImageFilter.GaussianBlur(5)),np.float32)/255*.45;return np.round(np.clip(a,0,.72)*255)/255,w,h
    return np.asarray(im,np.float32)/255,w,h
def layers(l,t):
    """(세기, 색) 그림자와 글자를 차례로. R0~R1"""
    o=[]
    for k in range(21):
        if not any(al(k,i,t)>0 for i in(0,1) if (k,i) in Q):continue
        B=lay_bk(L3[l][k],l)
        for (s,z,y),i in zip(B,(0,1) if len(B)==2 else (1,)):
            a=al(k,i,t) if (k,i) in Q else 0
            if a<=0:continue
            yy=(262+112*i)+12*(1-Kf(t,Q[k,i][0],Q[k,i][0]+.55))
            for sh in(1,0):m,w,h=line(l,s,z,sh);o.append((cv2.warpAffine(m,np.float32([[1,0,540-w/2],[0,1,yy-h/2-R0]]),(W,R1-R0))*a,SHC if sh else INK))
    return o
def TC(l,t):
    T=np.ones((R1-R0,W),np.float32);C=np.zeros((R1-R0,W,3),np.float32)
    for m,c in layers(l,t):C=C*(1-m[...,None])+c*m[...,None];T*=1-m
    return T,C
def plate(F,t,ls=AL):
    n=0;d=0
    for l in ls:
        T,C=TC(l,t);b=(F[l][R0:R1].astype(np.float32)-C)/np.maximum(T,.02)[...,None];w=(np.maximum(T-.12,0)**3+1e-9)[...,None];n=n+b*w;d=d+w
    P=n/d;bad=d[...,0]<2e-3
    if bad.any():P=cv2.inpaint(np.clip(P,0,255).astype(np.uint8),cv2.dilate(bad.astype(np.uint8),np.ones((3,3),np.uint8)),3,cv2.INPAINT_TELEA).astype(np.float32)
    return P
# ── 말풍선: 연기 시각에서 자리를 계산한다 ──
_q=np.cumsum(np.array([(0,0),(1.5,1.5),(2.48,3.45),(2.6,3.65),(2.04,3.05),(6.13,8.1),(4.95,4.95),(2.9,3.5),(9.2,8.95),(1.35,1.4),(3.2,5.6)]),0);_t=np.linspace(0,33,6601);_o=PchipInterpolator(_q[:,0],_q[:,1])(_t);WO=lambda T:float(np.interp(T,_o,_t))
NAG=(8.95,10.30,11.60,12.90);SHRUG=14.30;E0=14.75;POPC=22.25;BX=640;BG=1040;CX,CY,CZ=540,828,.93
B3=dict(en=('It’s for your own good','Don’t end up with my regrets','Text me when you get home','Take your time, no rush','Day one. For real.','…ok, tomorrow'),it=('Lo dico per il tuo bene','Non avere i miei rimpianti','Scrivimi quando arrivi','Fai con calma, senza fretta','Da oggi faccio sul serio','…anzi, da domani'))
def K(t,*Q_):
    if t<=Q_[0][0]:return Q_[0][1]
    for (a,u),(b,v) in zip(Q_,Q_[1:]):
        if t<b:return u+(v-u)*sm((t-a)/(b-a))
    return Q_[-1][1]
def wt(t):
    G=((E0,0),(E0+3.5,3.5),(E0+3.88,.2),(E0+5.2,3.5),(E0+5.45,.2),(E0+6.15,3.5),(E0+6.35,.2),(E0+6.75,3.5))
    if t<=G[0][0]:return 0,False
    for (a,u),(b,v) in zip(G,G[1:]):
        if t<b:return u+(v-u)*(t-a)/(b-a),v<u
    return 3.5,False
def bubs(t):
    """[(번호,x,y,크기,기울기)] 그리는 차례대로"""
    o=[]
    if t<SHRUG+.7:
        n=sum(1-math.exp(-max(0,t-a-.34)*18)*math.cos(max(0,t-a-.34)*26) for a in NAG if t>a+.34);sq=1-.066*n*K(t,(SHRUG,1),(SHRUG+.12,0));top=BG-557*.40*sq-10
        for i,q in enumerate(NAG):
            d=t-q
            if d<0:continue
            ty=top-44-i*76;u=min(1,d/.34);x=345+(BX+14-345)*sm(u);y=790+(ty-790)*u*u-150*math.sin(math.pi*u)*(1-.3*u) if u<1 else ty;r=(-3,2,-2,3)[i];z=.2+.8*sm(min(1,u*1.6));e=t-SHRUG
            if e>0:
                if 1-sm(min(1,e/.62))<.01:continue
                y-=150*e+26*i*e;x+=(34*math.sin(e*4+i)+(-1)**i*60)*e;r+=(-1)**i*14*e
            o.append((i,x,y,z,r))
    if t>=E0 and t<POPC+.34:
        w,rew=wt(t)
        for i,a,b,x,y in((4,.34,1.66,BX+20,690),(5,2.86,9,335+62,752)):
            if a<w<b and not rew:o.append((i,x,y,min(1.,K(w,(a,.3),(a+.10,1.08),(a+.18,1))),0))
    return o
@functools.lru_cache(None)
def word(s,mx,fs):
    z=fit(s,fs,mx);f=fnt(z);im=Image.new('L',(1000,200));ImageDraw.Draw(im).text((500,100),s,font=f,fill=255,anchor='mm');return np.asarray(im,np.float32)/255,f.getlength(s)
def bw(i):return word(B3['en'][i],440 if i<4 else 390,36 if i<4 else 42)
def bi(i):w=bw(i)[1];return word(B3['it'][i],min(w+6,440 if i<4 else 390),36 if i<4 else 42)
X0,Y0,X1,Y1=180,440,920,860
def cov(i,x,y,z,r,c,shape=False):
    k=CZ*z;a=math.radians(r);cx,cy=CX+CZ*(x-CX),CY+CZ*(y-CY);M=np.array([[k*math.cos(a),-k*math.sin(a),cx-X0],[k*math.sin(a),k*math.cos(a),cy-Y0]])
    return cv2.warpAffine(c,M@np.array([[1,0,-500],[0,1,-101 if not shape else -100],[0,0,1.]]),(X1-X0,Y1-Y0),flags=cv2.INTER_AREA if k<.6 else cv2.INTER_LINEAR)
@functools.lru_cache(None)
def body(i):
    w=bw(i)[1]+16+44;im=Image.new('L',(1000,200));ImageDraw.Draw(im).rounded_rectangle((500-w/2-3,63-3,500+w/2+3,137+3),34,fill=255);return np.asarray(im,np.float32)/255
def bubble(o,T):
    t=WO(T)
    if not(NAG[0]<t<SHRUG+.7 or E0<t<POPC+.34):return
    fast=any(q<t<q+.34 for q in NAG) or SHRUG<t<SHRUG+.45;S=[t+(j-3)/7/60*.5 for j in range(7)] if fast else [t];A={};Bt={}
    for s in S:
        L=bubs(s);hide=np.zeros((Y1-Y0,X1-X0),np.float32)
        for i,x,y,z,r in reversed(L):
            for D,f in((A,bw),(Bt,bi)):D[i]=D.get(i,0)+cov(i,x,y,z,r,f(i)[0])*(1-hide)/len(S)
            hide=np.maximum(hide,cov(i,x,y,z,r,body(i),True))
    if not A:return
    q=o[Y0:Y1,X0:X1].astype(np.float32);we=sum(A.values());m=cv2.dilate((we>.015).astype(np.uint8),np.ones((5,5),np.uint8));P=cv2.inpaint(o[Y0:Y1,X0:X1].copy(),m,4,cv2.INPAINT_TELEA).astype(np.float32);P=np.where(m[...,None]>0,cv2.GaussianBlur(P,(0,0),1.5),P);u=P.copy()
    for i in A:
        e=A[i];k=e>.25*max(.05,e.max())
        if k.sum()<20:continue
        g=(P-q)[k]/np.maximum(P[k],1);c=np.clip((g*e[k][:,None]).sum(0)/(e[k]**2).sum(),0,1);u*=1-Bt[i][...,None]*c                # 먹의 진하기는 원래 글자에서 잰다
    o[Y0:Y1,X0:X1]=np.clip(u+.5,0,255).astype(np.uint8)
def canon2(s,z,zes):
    f=fnt(z);im=Image.new('L',(1000,150));cap=lambda q:-fnt(q).getbbox('H',anchor='ls')[1];ImageDraw.Draw(im).text((500,100-cap(zes)/2+cap(z)/2),s,font=f,fill=255,anchor='ms');return np.asarray(im,np.float32)/255
def plates():
    o=[]
    for es,it,f0,a,b in(('PASADO','PASSATO',3050,2715,3216),('PASADO','PASSATO',5000,4760,5122),('HOY','OGGI',5250,5120,5382)):
        e=E(es,it,(560,815,830,930),1,f0,a,b);e.bh=True;ze,zi=fit(es,62,136),fit(it,62,136);e.I=canon2(it,round(90*zi/ze),90);e.free=(a==2715);o.append(e)
    return o
@functools.lru_cache(4)
def EZ(k):z=np.load(f'bel_{k}.npz');return z['O'],z['M']
PL=plates()
def one(F,i):
    t=i/60;o=F['en'].copy()
    if layers('en',t):
        P=plate(F,t)
        for m,c in layers('it',t):P=P*(1-m[...,None])+c*m[...,None]
        o[R0:R1]=np.clip(P+np.random.default_rng(i).uniform(0,1,P.shape[:2])[...,None],0,255).astype(np.uint8)
    bubble(o,t)
    for k,e in enumerate(PL):
        if e.a<=i<e.b:z=EZ(k);x0,y0,x1,y1=e.box;o[y0:y1,x0:x1]=np.where(z[1][i-e.a][...,None],z[0][i-e.a],F['es'][y0:y1,x0:x1])
    return o
if __name__=='__main__':
    m=sys.argv[1]
    if m=='rec':
        for i in map(int,sys.argv[2:]):
            F={l:frames(V%l,i)[0] for l in AL};P=plate(F,i/60,('en','ja'))
            for m_,c in layers('es',i/60):P=P*(1-m_[...,None])+c*m_[...,None]
            d=np.abs(P-F['es'][R0:R1]).max(2);print(i,'영·일로 되살린 바탕에 스페인어를 그려 원본과 비교: 평균',round(float(d.mean()),2),'99%',round(float(np.percentile(d,99)),1),'99.9%',round(float(np.percentile(d,99.9)),1))
    if m=='test':
        T_=[int(v) for v in sys.argv[3:]];S=Image.new('RGB',(min(8,len(T_))*324,-(-len(T_)//8)*580))
        for n,i in enumerate(T_):F={l:frames(V%l,i)[0] for l in AL};S.paste(Image.fromarray(one(F,i)).resize((320,569),Image.LANCZOS),(n%8*324,n//8*580))
        S.save(sys.argv[2])
    if m=='el':
        import skip_it
        for k,e in enumerate(PL):
            x0,y0,x1,y1=e.box;w,h=x1-x0,y1-y0;n=e.b-e.a;C={}
            for l in LS:
                r=subprocess.run(['ffmpeg','-v','error','-ss',f'{(e.a-.5)/60:.5f}','-i',V%l,'-frames:v',str(n),'-vf',f'format=rgb24,crop={w}:{h}:{x0}:{y0}','-fps_mode','passthrough','-f','rawvideo','-'],capture_output=True).stdout;C[l]=np.frombuffer(r,np.uint8).reshape(n,h,w,3)
            class G:
                def __init__(s,a):s.a=a
                def __getitem__(s,k):return s.a
                def __setitem__(s,k,v):s.a[:]=v
            fr=lambda i:{l:G(C[l][i-e.a]) for l in LS};e.init(fr(e.f0));O=C['es'].copy()
            for R in(range(e.f0,e.b),range(e.f0-1,e.a-1,-1)):
                e.cur=None;e.sq=None
                for i in R:e.apply(fr(i),G(O[i-e.a]),i)
            np.savez_compressed(f'bel_{k}.npz',O=O,M=(O!=C['es']).any(3));print([q for q in sorted(e.log) if q[1]<.85][:40],flush=True)
    if m=='part':
        a,b,fn=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];rd={l:subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',f'{max(0,a-.5)/60:.5f}','-i',V%l,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE) for l in AL}
        o=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-an','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
        for i in range(a,b):o.stdin.write(one({l:np.frombuffer(p.stdout.read(W*H*3),np.uint8).reshape(H,W,3) for l,p in rd.items()},i).tobytes())
        o.stdin.close();assert o.wait()==0;[p.kill() for p in rd.values()]
