import sys,json,subprocess;from el import *;from crops import frames
W,H=1080,1920;V='/home/claude/v/skip_%s.mp4';N=8216;AL=('es','en','ja','ko')
L=[(k,i,*r) for k in range(32) for i,r in enumerate(lay_sk(k,'es'))];LI=[(k,i,*r) for k in range(32) for i,r in enumerate(lay_sk(k,'it'))];T=json.load(open('sk_t.json'))
Q=[max(t,key=lambda q:q[1]-q[0]) for t in T];Q=[(a-.18,b+.12) for a,b in Q]                # 줄이 뜨기 시작, 다 사라진 때
INK=np.array((255,250,242),np.float32);SHC=np.array((26,16,44),np.float32);R0,R1=130,580
def al(j,t):
    a,b=Q[j];return Kf(t,a,a+.36)*(1-Kf(t,b-.24,b))
def put(P,j,t,LL=LI,lang='it'):
    """자막 한 줄을 그림자와 함께. P: R0~R1 float"""
    a=al(j,t)
    if a<=0:return
    k,i,s,z,y=LL[j];dy=12*(1-Kf(t,Q[j][0],Q[j][0]+.55))
    for sh in(1,0):
        m,b=gl(s,z,lang,bool(sh));y0=y+dy-b-R0;f=y0-int(np.floor(y0));y0=int(np.floor(y0));q=m if f<.02 else cv2.warpAffine(m,np.float32([[1,0,0],[0,1,f]]),(m.shape[1],m.shape[0]));c0=max(0,-y0);c1=min(len(q),R1-R0-y0);r=P[y0+c0:y0+c1];w=(q[c0:c1]*a)[...,None];r[:]=r*(1-w)+(SHC if sh else INK)*w
def plate(F):
    A=np.stack([F[l][R0:R1] for l in AL]).astype(np.int16);D=(A.max(0)-A.min(0)).max(2);b=(cv2.blur((D>9).astype(np.float32),(5,5))>.24).astype(np.uint8);P=A[0].astype(np.float32)
    if b.sum()<40:return P,False
    m=cv2.dilate(b,np.ones((61,81),np.uint8));g=1-m.astype(np.float32);sz=(270,(R1-R0)//4);p4=cv2.resize(P*g[...,None],sz,interpolation=cv2.INTER_AREA);g4=cv2.resize(g,sz,interpolation=cv2.INTER_AREA);o=np.zeros_like(p4);w=np.zeros_like(g4)
    for s,k in((6,1.),(16,.05),(45,.002)):o+=k*cv2.GaussianBlur(p4,(0,0),s);w+=k*cv2.GaussianBlur(g4,(0,0),s)
    S=cv2.resize(o/np.maximum(w,1e-6)[...,None],(W,R1-R0),interpolation=cv2.INTER_CUBIC);f=cv2.GaussianBlur(m.astype(np.float32),(0,0),9);f=np.clip(f*2-.0,0,1)[...,None]*1.0;f=np.where(cv2.dilate(b,np.ones((41,61),np.uint8))[...,None]>0,1,f);return P*(1-f)+S*f,True
EL=skip_elems()
def prep():
    for e in EL:e.init({l:frames(V%l,e.f0)[0] for l in LS},[.862,.861,737.5,1202.9] if 'años' in e.es else None)
def one(F,i,lang='it'):
    t=i/60;o=F['es'].copy();act=any(a-.05<t<b+.05 for a,b in Q);P,c=plate(F)
    if c or act:
        for j in range(len(L)):put(P,j,t,LI if lang=='it' else L,lang)
        o[R0:R1]=np.clip(P+np.random.default_rng(i).uniform(0,1,P.shape[:2])[...,None],0,255).astype(np.uint8)
    for k,e in enumerate(EL):
        if e.a<=i<e.b:
            z=EZ(k);m=z[1][i-e.a];x0,y0,x1,y1=e.box;o[y0:y1,x0:x1][m]=z[0][i-e.a][m]
    return o
@functools.lru_cache(4)
def EZ(k):z=np.load(f'el_{k}.npz');return z['O'],z['M']
if __name__=='__main__':
    m=sys.argv[1]
    if m=='test':
        T_=[int(v) for v in sys.argv[3:]];S=Image.new('RGB',(len(T_)*364,1290))
        for n,i in enumerate(T_):
            F={l:frames(V%l,i)[0] for l in AL};S.paste(Image.fromarray(F['es']).resize((360,640)),(n*364,0));S.paste(Image.fromarray(one(F,i)).resize((360,640),Image.LANCZOS),(n*364,645))
        S.save(sys.argv[2])
    if m=='rec':
        for i in map(int,sys.argv[2:]):
            F={l:frames(V%l,i)[0] for l in AL};P,_=plate(F);[put(P,j,i/60,L,'es') for j in range(len(L))];d=np.abs(P-F['es'][R0:R1]).max(2);print(i,'스페인어 다시 그린 것과 차이: 평균',round(float(d.mean()),2),'99.9%',round(float(np.percentile(d,99.9)),1),'최대',round(float(d.max()),1))
    if m=='el':                                                                # 그림 속 글자: 원소마다 f0에서 앞뒤로 따라간다 → el_k.npz
        for k in map(int,sys.argv[2:]):
            e=EL[k];x0,y0,x1,y1=e.box;w,h=x1-x0,y1-y0;n=e.b-e.a;box=e.box;C={}
            for l in LS:
                r=subprocess.run(['ffmpeg','-v','error']+(['-ss',f'{(e.a-.5)/60:.5f}'] if e.a else [])+['-i',V%l,'-frames:v',str(n),'-vf',f'format=rgb24,crop={w}:{h}:{x0}:{y0}','-fps_mode','passthrough','-f','rawvideo','-'],capture_output=True).stdout;C[l]=np.frombuffer(r,np.uint8).reshape(n,h,w,3)
            class G:                                                           # 잘라 둔 그림을 전체 화면처럼 읽는다
                def __init__(s,a):s.a=a
                def __getitem__(s,k):return s.a
            fr=lambda i:{l:G(C[l][i-e.a]) for l in LS}
            e.init(fr(e.f0),[.862,.861,737.5,1202.9] if 'años' in e.es else None);O=C['es'].copy();M=np.zeros((n,h,w),bool)
            class OUT:
                def __init__(s,a):s.a=a
                def __getitem__(s,k):return s.a
                def __setitem__(s,k,v):s.a[:]=v
            for R in(range(e.f0,e.b),range(min(e.f0,e.b)-1,e.a-1,-1)):
                e.cur=None;e.sq=None;e.c=1.;e.top=1085.
                for i in R:o=OUT(O[i-e.a]);e.apply(fr(i),o,i)
            M=(O!=C['es']).any(3);np.savez_compressed(f'el_{k}.npz',O=O,M=M);json.dump(sorted(e.log),open(f'el_{k}.json','w'));print(e.es,n,'추적 낮은 장',[q for q in sorted(e.log) if q[1]<.8][:60],flush=True)
    if m=='part':
        a,b,fn=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];rd={l:subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',f'{max(0,a-.5)/60:.5f}','-i',V%l,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE) for l in AL}
        o=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-an','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
        for i in range(a,b):o.stdin.write(one({l:np.frombuffer(p.stdout.read(W*H*3),np.uint8).reshape(H,W,3) for l,p in rd.items()},i).tobytes())
        o.stdin.close();assert o.wait()==0;[p.kill() for p in rd.values()]
