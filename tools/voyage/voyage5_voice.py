"""새소리 내레이션. 음색은 하트 릴스 끝의 「삐욕」(clean_heart.py sound의 마지막 줄)을 그대로 쓰고, 음절마다 한 번씩 우리말 다큐 억양으로 이어 붙인다.
가까이에서 조곤조곤(사용자 2026-12-26: 울림이 심하니 좀 더 조곤조곤하게). 말마디는 낮게 시작해 올라갔다 천천히 내려오고, 쉼표 앞은 살짝 올리며 끌고, 「-습니다」는 또박또박 내려오며 끝을 길게 뺀다"""
import numpy as np,wave,sys
from scipy.signal import lfilter
SR=44100;SEC=84.;CH='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';JU='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
VOW=dict(zip(JU,(.06,.05,.05,.05,0,.03,0,.03,-.07,0,0,0,-.07,-.10,-.04,0,0,-.09,-.05,.04,.10)))      # 입 모양에 따른 음 높이
LINES=[(.75,.92,'여기는, 지구입니다.'),(16.95,.92,'달을 지나,'),(26.95,.92,'목성을 지나,'),(30.5,.86,'한참을 더 가서, 토성을 지나,'),(61.0,.90,'커다란 우리 은하를 건너,'),(64.4,.82,'우주는 이렇게 넓은데,'),(67.2,.78,'우리는 무슨 고민을 하며 사는 걸까요?'),(72.6,.86,'더 멀리까지 가 봤는데,'),(79.95,.90,'이불 속이, 제일 좋았습니다.')]      # 84초 판의 시각. 끝에서 3.6~11.6초(태양 자리)를 잘라 76초로 만든다
BASE=1380.                                                                 # 「삐욕」은 2100~3150Hz. 밤에 듣는 다큐라 낮춘다
def chirp(L,f0,f1,v,soft=.7):
    """「삐욕」과 같은 식: 올라갔다 내려오는 휘파람 + 떨림 + 옅은 배음"""
    u=np.arange(int(L*SR))/SR;q=u/L;f=f0+(f1-f0)*np.sin(np.pi*q*.8)+.007*f0*np.sin(2*np.pi*(19 if L<.2 else 9)*u);p=2*np.pi*np.cumsum(f)/SR
    n=np.random.default_rng(int(f0*7+L*1e4)).normal(size=len(u));e=np.minimum(1,u/.030)**1.5*np.minimum(1,(L-u)/(.45*L))**1.4      # 떨림은 3분의 1로, 첫소리는 부드럽게 열고 끝은 스르르 닫는다
    return (np.sin(p)+.10*np.sin(2*p)+.05*np.convolve(n,np.ones(9)/9,'same'))*e*v
def say(o,t,rate,text):
    n0=t;ask=text.endswith('?');text=text.rstrip('?');cont=text.endswith(',');ph=text.rstrip(',').split(', ');last=len(ph)-1+(9 if cont else 0)      # 쉼표로 끝나는 말은 내리지 않고 이어 간다
    for pi,P in enumerate(ph):
        words=P.rstrip('.').split();N=sum(len(w) for w in words);k=0
        for wi,w in enumerate(words):
            for ci,c in enumerate(w):
                x=ord(c)-0xAC00;cho,ju,jo=CH[x//588],JU[x//28%21],x%28;q=k/max(1,N-1);end=N-1-k
                m=1.0-.09*q+(.0 if ci==0 else .07 if ci==1 else .03)+VOW[ju]*.6+(.025 if cho in 'ㄲㄸㅃㅆㅉㅊㅋㅌㅍㅎ' else 0);L=.135;g=.035;up=.10;v=.72 if ci else .86
                if jo:L*=.88;g+=.012
                if pi==last and end<3:m=(.74,.84,.93)[end]+VOW[ju]*.2;up=(-.12,-.03,.03)[end];L=(.30,.145,.14)[end];v=(.46,.58,.66)[end]
                elif pi<last and end==0:m+=.02;up=.11;L=.24;g=0;v=.62
                if ask and pi==last and end<3:m=(1.10,.93,.90)[end]+VOW[ju]*.2;up=(.17,.02,.04)[end];L=(.36,.16,.15)[end];v=(.46,.56,.64)[end]      # 혼잣말로 묻듯 끝을 살며시 올린다
                L/=rate;s=chirp(L,BASE*m,BASE*m*(1+up),v,1.0 if L>.24 else .7);i=int(t*SR);o[i:i+len(s)]+=s;t+=L+g/rate;k+=1
            t+=.045/rate
        t+=.34/rate
    return n0,t
lp=lambda x,f:lfilter([1-np.exp(-2*np.pi*f/SR)],[1,-np.exp(-2*np.pi*f/SR)],x)
from scipy.signal import fftconvolve,butter,sosfilt
def build(fn):
    """행성마다 다른 소리. 모두 천천히 피었다 사라진다(때리는 소리 없음). 울림은 바탕에만 넣고 새소리는 가까이 둔다"""
    n=int(SEC*SR);tt=np.arange(n)/SR;A=np.zeros(n);T=[]
    for t,r,x in LINES:T.append((*say(A,t,r,x),x))
    v=lp(lp(A,3600),5200);g=np.random.default_rng(3);S=np.zeros((2,n))
    def env(a,b,i,o):e=np.clip((tt-a)/i,0,1)*np.clip((b-tt)/o,0,1);return e*e*(3-2*e)
    def seg(a,b):return slice(max(0,int(a*SR)),min(n,int(b*SR)))
    def tone(a,b,i,o,f,k,pan=0.,am=.15,rate=.13,h=(1,.12),det=.0014,gl=None):
        """f: 음 높이(gl이 있으면 a→b 동안 미끄러짐). 살짝 어긋난 두 소리를 왼쪽·오른쪽에 나눠 넣어 넓게 퍼진다"""
        q=seg(a,b);t=tt[q];e=env(a,b,i,o)[q];ph=g.uniform(0,6.28,4);F=np.full(len(t),float(f)) if gl is None else np.interp(t,*zip(*gl));P=2*np.pi*np.cumsum(F)/SR;m=1-am+am*np.sin(2*np.pi*rate*t+ph[0])
        for c,s_ in((0,-1),(1,1)):
            w=sum(x*np.sin((j+1)*P*(1+s_*det)+ph[1+c]) for j,x in enumerate(h) if x);S[c,q]+=w*e*m*k*(1+(pan if c else -pan))
    def air(a,b,i,o,f0,f1,k,wob=.1):
        q=seg(a,b);t=tt[q];e=env(a,b,i,o)[q]
        for c in(0,1):w=sosfilt(butter(2,(f0,f1),'band',fs=SR,output='sos'),g.normal(size=len(t)));S[c,q]+=w*e*k*(.7+.3*np.sin(2*np.pi*wob*t+c*1.7+g.uniform(0,6)))
    ch=lambda a,b,i,o,C,k,**z:[tone(a,b,i,o,f,k*w,pan=.35*(-1)**j,rate=.08+.023*j,**z) for j,(f,w) in enumerate(C)]
    VO=(1,.55,.62,.30,.10,.05,.03);HO=(1,0,.30,0,.10,0,.04)                       # 합창 같은 배음, 속이 빈 배음
    # 지구: 따뜻하고 고요하게
    ch(-1,14.0,1.2,2.6,((110,1),(164.8,.7),(220,.5),(277.2,.36)),.9)
    # 달: 낮은 소리 없이 유리잔을 문지르듯 맑고 텅 빈
    ch(12.4,22.2,2.4,2.6,((220,.7),(329.6,.62),(493.9,.42),(659.3,.34),(987.8,.17),(1318.5,.09)),1.35,am=.55,det=.0007,h=(1,.03))
    # 화성: 메마른 바람과 반음 어긋난 낯선 화음
    ch(20.6,28.0,2.0,2.6,((73.4,1.),(110,.8),(155.6,.42),(220,.36),(311.1,.20)),1.0,am=.3,h=HO);air(20.8,27.6,2.0,2.2,260,620,1.25,.19);air(21.4,27.2,2.0,2.0,1100,1900,.36,.31)
    # 목성: 배 속까지 내려가는 저음과 거대한 합창
    for f,k in((36.7,1.3),(55,1.1),(73.4,1.)):tone(25.4,32.6,2.4,2.8,f,k,am=.3,rate=.21,det=.005,h=(1,.4,.15))
    ch(25.8,32.4,2.4,2.8,((146.8,.62),(220,.50),(293.7,.36),(349.2,.27),(440,.18)),.95,h=VO,det=.003,am=.25);air(25.6,32,2.2,2.4,30,120,6.0,.15)
    # 빈 우주: 거의 아무것도 없다
    tone(30.4,36.2,2.2,2.4,55,.65,det=.002);tone(31.0,36.0,2.4,2.2,1174.7,.045,am=.6,h=(1,))
    # 토성: 고리의 얼음 알갱이처럼 높은 배음이 번갈아 반짝인다
    ch(33.0,40.6,1.8,2.6,((98,.9),(146.8,.75),(246.9,.5),(293.7,.42),(370,.28)),.95)
    for j,f in enumerate((1174.7,1480,987.8,1760,1318.5,1975.5,1480,1174.7,1661.2)):tone(33.6+.62*j,35.6+.62*j+.5,.95,1.25,f,.115,pan=.7*(-1)**j,am=.2,rate=.7,h=(1,.05),det=.0009)
    # 천왕성: 옆으로 누운 행성. 화음 전체가 천천히 기울며 미끄러진다
    for j,(f,q,k) in enumerate(((92.5,98,.9),(138.6,146.8,.75),(207.7,220,.5),(311.1,293.7,.34),(466.2,440,.20))):tone(38.2,44.4,2.0,2.2,f,k,pan=.4*(-1)**j,h=HO,am=.2,rate=.15+.03*j,gl=((38.2,f),(39.6,f),(42.6,q),(45,q)))
    # 해왕성: 깊은 바다. 고래처럼 길게 우는 소리 하나
    for f,k in((49,1.2),(73.4,1.),(98,.7),(146.8,.5),(196,.32)):tone(40.8,46.6,2.2,2.4,f,k,am=.3,rate=.17,det=.003,h=(1,.3,.08))
    tone(41.6,46.4,1.3,2.2,330,.30,h=(1,.10,.04),am=.1,rate=2.1,gl=((41.6,293.7),(42.6,349.2),(43.6,330),(45.0,246.9),(46.4,220)));air(40.8,46,2,2.2,90,300,2.0,.12)
    # 돌아본 태양계: 음 셋만 남긴다
    ch(44.0,52.6,2.6,3.0,((110,.72),(164.8,.55),(246.9,.40),(554.4,.13)),.85,am=.25);tone(45.4,51.8,2.6,2.8,1108.7,.062,am=.5,h=(1,))
    # 별이 태어나는 구름 → 별이 잠드는 고리 → 거대한 은하
    ch(50.6,57.4,2.2,2.4,((82.4,1.),(123.5,.7),(207.7,.52),(246.9,.40),(329.6,.30),(415.3,.20),(622.3,.10)),1.,h=(1,.30,.18,.06),det=.0022)
    ch(56.2,61.6,2.0,2.0,((69.3,1.),(138.6,.7),(207.7,.5),(277.2,.42),(329.6,.32),(493.9,.14)),1.,h=(1,.2,.05),am=.3);air(57.6,61.0,2.2,1.2,200,900,1.5,.2)
    ch(60.2,70.4,2.8,3.0,((55,1.35),(110,.95),(164.8,.72),(220,.55),(277.2,.44),(440,.26),(554.4,.18),(830.6,.08)),.84,h=(1,.38,.24,.08),det=.0028,am=.22);air(60.4,69,2.8,2.6,35,140,5.0,.12)
    # 우주 끝의 독백: 말이 들리게 비워 둔, 풀리지 않는 화음
    ch(68.8,79.0,2.8,2.0,((73.4,.72),(110,.60),(185,.44),(277.2,.30),(415.3,.16),(554.4,.10)),1.55,am=.35,det=.0012);tone(70.0,78.4,3.0,2.2,1661.2,.034,am=.6,h=(1,))
    # 이불: 처음의 화음으로 돌아온다
    ch(79.1,85.4,1.6,1.4,((110,1),(164.8,.7),(220,.5),(277.2,.36)),1.25)
    U=lambda d:np.arange(int(d*SR))/SR;fx=np.zeros(n)
    def add(t,x,k):i=int(t*SR);x=x[:n-i];fx[i:i+len(x)]+=x*k
    puff=lambda d,f,p=1:lp(g.normal(size=len(U(d))),f)*np.sin(np.pi*U(d)/d)**p
    x=U(.12);add(1.97,np.sin(2*np.pi*(300*x+1500*x*x))*np.sin(np.pi*x/.12)**1.1,.16);add(1.95,puff(.5,900),.7)
    for t in(2.12,2.28,2.44,2.66,2.95,19.81,20.0,20.23,36.87,37.11,37.37,78.5,78.68,78.86,79.04):add(t,puff(.085,1100),.42)
    for t in(3.8,4.8,5.8,6.8,7.8,8.8,9.8,10.8,12.6,13.5,14.4,15.3,16.2,21.2,22.1,23,25.9,26.8,27.7,28.6,29.5,30.5,31.4,32.3,33.1,38.4,39.3,40.2,41.1,42.0,42.9,44.0,45,46,47,48,49,50,51,52.4,53.4,54.4,55.4,56.4,61.2,62,62.8,63.6,67.4,68.2,69.2):add(t,puff(.42,420,1.6),.55)
    for t,k in((17.70,1),(19.45,.8)):x=U(.32);add(t,np.sin(2*np.pi*(120*x-90*x*x))*np.exp(-x*13)*np.minimum(1,x/.004),.55*k);add(t,lp(g.normal(size=len(x)),420)*np.exp(-x*16),.55*k)
    x=U(.9);add(17.99,np.sin(2*np.pi*(240*x+95*x*x))*np.sin(np.pi*x/.9)**2,.07)
    x=U(2.85);w=lp(g.normal(size=len(x)),5200)-lp(g.normal(size=len(x)),1500);add(34.0,w*np.sin(np.pi*x/2.85)**.7*(.35+.65*x/2.85),.10)
    add(23.2,puff(3.6,210,1.4),1.3);add(27.2,puff(3.8,170,1.3),2.2);add(40.2,puff(2.6,240,1.4),1.0);add(42.2,puff(2.6,260,1.4),1.0);add(50.6,puff(3.2,300,1.4),1.1);add(58.6,puff(2.0,700,1.6),.9);add(60.2,puff(4.5,150,1.4),2.0)
    add(78.35,puff(1.0,1500,1.5),.45);x=U(.3);add(79.35,np.sin(2*np.pi*(150*x-170*x*x))*np.exp(-x*15),.6);add(79.35,lp(g.normal(size=len(x)),650)*np.exp(-x*15),.9)
    x=U(.55);add(79.86,(lp(g.normal(size=len(x)),1500)-lp(g.normal(size=len(x)),350))*(.5-.5*np.cos(2*np.pi*x/.275))*.6,.5)
    m=int(4.2*SR);q=np.arange(m)/SR;W=[]                                        # 바탕에만 넣는 넓은 울림
    for c in(0,1):
        ir=lp(g.normal(size=m),3800)*np.exp(-q*1.55)*np.minimum(1,q/.03);ir/=np.sqrt((ir**2).sum());W.append(S[c]*.72+fftconvolve(S[c],ir)[:n]*.62)
    S=np.array(W);dk=np.ones(n)
    for a,b,_ in T:dk=np.minimum(dk,1-.60*np.clip((tt-a+.5)/.5,0,1)*np.clip((b+.5-tt)/.5,0,1))
    bed=S*dk*.0165+fx*(.4+.6*dk)*.24;o=v*.150+bed;c0,c1,fd=int(3.6*SR),int(11.6*SR),int(.8*SR);k=np.linspace(0,1,fd);o=np.concatenate([o[:,:c0],o[:,c0:c0+fd]*np.sqrt(1-k)+o[:,c1:c1+fd]*np.sqrt(k),o[:,c1+fd:]],1);o=np.tanh(o*1.15);o*=.62/np.abs(o).max();f_=int(.03*SR);o[:,:f_]*=np.linspace(0,1,f_);o[:,-f_:]*=np.linspace(1,0,f_)
    with wave.open(fn,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o.T*32767).astype('<i2').tobytes())
    return T,v,bed/.150,o
if __name__=='__main__':
    T,A,B,O=build('voyage5.wav');rm=lambda q,a,b:20*np.log10(np.sqrt((q[...,int(a*SR):int(b*SR)]**2).mean())+1e-9)
    for a,b,x in T:print(f'{a:5.2f}~{b:5.2f}  말-바탕 {rm(A,a,b)-rm(B[0],a,b):5.1f}dB  {x}')
    for nm,a,b in(('지구',0,3),('달',6,9),('화성',14.5,17),('목성',19.5,22),('토성',26.5,29.5),('천왕성',31.5,34),('해왕성',35,37),('돌아봄',39,42),('구름',44.5,48),('은하',53,56),('독백',56.5,63),('멀리',64,70),('이불',72,75.5)):print(f'{nm:4s} {rm(O,a,b):6.1f}dB',end='  ')
    print(O.shape[1]/SR)
