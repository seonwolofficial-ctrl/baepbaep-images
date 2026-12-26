"""새소리 내레이션. 음색은 하트 릴스 끝의 「삐욕」(clean_heart.py sound의 마지막 줄)을 그대로 쓰고, 음절마다 한 번씩 우리말 다큐 억양으로 이어 붙인다.
가까이에서 조곤조곤(사용자 2026-12-26: 울림이 심하니 좀 더 조곤조곤하게). 말마디는 낮게 시작해 올라갔다 천천히 내려오고, 쉼표 앞은 살짝 올리며 끌고, 「-습니다」는 또박또박 내려오며 끝을 길게 뺀다"""
import numpy as np,wave,sys
from scipy.signal import lfilter
SR=44100;SEC=36.;CH='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';JU='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
VOW=dict(zip(JU,(.06,.05,.05,.05,0,.03,0,.03,-.07,0,0,0,-.07,-.10,-.04,0,0,-.09,-.05,.04,.10)))      # 입 모양에 따른 음 높이
LINES=[(.75,.92,'여기는, 지구입니다.'),(6.5,.92,'달을 지나,'),(11.6,.92,'목성과 토성을 지나,'),(20.1,.90,'우리 은하를 지나,'),(25.7,.88,'더 멀리까지 가 봤는데,'),(31.95,.90,'이불 속이, 제일 좋았습니다.')]
BASE=1380.                                                                 # 「삐욕」은 2100~3150Hz. 밤에 듣는 다큐라 낮춘다
def chirp(L,f0,f1,v,soft=.7):
    """「삐욕」과 같은 식: 올라갔다 내려오는 휘파람 + 떨림 + 옅은 배음"""
    u=np.arange(int(L*SR))/SR;q=u/L;f=f0+(f1-f0)*np.sin(np.pi*q*.8)+.007*f0*np.sin(2*np.pi*(19 if L<.2 else 9)*u);p=2*np.pi*np.cumsum(f)/SR
    n=np.random.default_rng(int(f0*7+L*1e4)).normal(size=len(u));e=np.minimum(1,u/.030)**1.5*np.minimum(1,(L-u)/(.45*L))**1.4      # 떨림은 3분의 1로, 첫소리는 부드럽게 열고 끝은 스르르 닫는다
    return (np.sin(p)+.10*np.sin(2*p)+.05*np.convolve(n,np.ones(9)/9,'same'))*e*v
def say(o,t,rate,text):
    n0=t;cont=text.endswith(',');ph=text.rstrip(',').split(', ');last=len(ph)-1+(9 if cont else 0)      # 쉼표로 끝나는 말은 내리지 않고 이어 간다
    for pi,P in enumerate(ph):
        words=P.rstrip('.').split();N=sum(len(w) for w in words);k=0
        for wi,w in enumerate(words):
            for ci,c in enumerate(w):
                x=ord(c)-0xAC00;cho,ju,jo=CH[x//588],JU[x//28%21],x%28;q=k/max(1,N-1);end=N-1-k
                m=1.0-.09*q+(.0 if ci==0 else .07 if ci==1 else .03)+VOW[ju]*.6+(.025 if cho in 'ㄲㄸㅃㅆㅉㅊㅋㅌㅍㅎ' else 0);L=.135;g=.035;up=.10;v=.72 if ci else .86
                if jo:L*=.88;g+=.012
                if pi==last and end<3:m=(.74,.84,.93)[end]+VOW[ju]*.2;up=(-.12,-.03,.03)[end];L=(.30,.145,.14)[end];v=(.46,.58,.66)[end]
                elif pi<last and end==0:m+=.02;up=.11;L=.24;g=0;v=.62
                L/=rate;s=chirp(L,BASE*m,BASE*m*(1+up),v,1.0 if L>.24 else .7);i=int(t*SR);o[i:i+len(s)]+=s;t+=L+g/rate;k+=1
            t+=.045/rate
        t+=.34/rate
    return n0,t
lp=lambda x,f:lfilter([1-np.exp(-2*np.pi*f/SR)],[1,-np.exp(-2*np.pi*f/SR)],x)
def build(fn):
    n=int(SEC*SR);A=np.zeros(n);T=[]
    for t,r,x in LINES:T.append((*say(A,t,r,x),x))
    v=lp(lp(A,3600),5200)                                                  # 메아리 없음. 가까이에서 작게 말하는 소리
    tt=np.arange(n)/SR;g=np.random.default_rng(3);nz=g.normal(size=n);U=lambda d:np.arange(int(d*SR))/SR;fx=np.zeros(n);env=lambda *K:np.interp(tt,[k[0] for k in K],[k[1] for k in K])
    def add(t,x,k):i=int(t*SR);x=x[:n-i];fx[i:i+len(x)]+=x*k
    pad=np.zeros(n)                                                       # 멀어질수록 넓어지는 화음(장면마다 하나)
    for a,b,C in((-1,6.6,(110,164.8,220,277.2)),(6.0,11.4,(98,146.8,220,293.7)),(10.8,15.6,(87.3,130.8,196,261.6)),(15.0,20.2,(98,146.8,246.9,293.7)),(19.4,25.6,(82.4,123.5,207.7,311.1,415.3)),(24.8,31.0,(73.4,110,185,277.2,370,554.4)),(31.1,37,(110,164.8,220,277.2))):
        e=np.clip((tt-a)/1.6,0,1)*np.clip((b-tt)/1.3,0,1)
        for j,f in enumerate(C):
            for q in(-.0015,.0013):pad+=e*(1,.7,.55,.42,.26,.13)[j]*(np.sin(2*np.pi*f*(1+q)*tt+j)+.12*np.sin(4*np.pi*f*(1+q)*tt))
    pad*=.85+.15*np.sin(2*np.pi*tt/7);wind=lp(lp(nz,240),300)*env((0,.3),(6,.7),(20,1),(29,1.2),(30.6,.8),(31.4,.15),(36,.3))
    puff=lambda d,f,p=1:lp(g.normal(size=len(U(d))),f)*np.sin(np.pi*U(d)/d)**p
    x=U(.12);add(1.97,np.sin(2*np.pi*(300*x+1500*x*x))*np.sin(np.pi*x/.12)**1.1,.16);add(1.95,puff(.5,900),.7)      # 쏙
    for t in(2.12,2.28,2.44,2.62,2.85,9.56,9.75,9.98,18.42,18.66,18.92,30.5,30.68,30.86,31.04):add(t,puff(.085,1100),.42)      # 파닥
    for t in(3.6,4.5,5.4,6.2,10.7,11.7,12.7,13.7,14.6,20.0,24.4,25.2):add(t,puff(.42,420,1.6),.62)      # 느린 날갯짓
    for t,k in((7.45,1),(9.20,.8)):x=U(.32);add(t,np.sin(2*np.pi*(120*x-90*x*x))*np.exp(-x*13),.55*k);add(t,lp(g.normal(size=len(x)),420)*np.exp(-x*16),.55*k)      # 달에 폭신
    x=U(.9);add(7.74,np.sin(2*np.pi*(240*x+95*x*x))*np.sin(np.pi*x/.9)**2,.07)                  # 느리게 붕
    x=U(2.85);w=lp(g.normal(size=len(x)),5200)-lp(g.normal(size=len(x)),1500);add(15.55,w*np.sin(np.pi*x/2.85)**.7*(.35+.65*x/2.85),.16)      # 고리 위 사르르
    add(12.0,puff(3.2,170,1.3),2.2);add(19.2,puff(2.2,380,1.5),1.2)                                # 목성이 지나감, 은하 밖으로
    add(30.35,puff(1.0,1500,1.5),.45);x=U(.3);add(31.35,np.sin(2*np.pi*(150*x-170*x*x))*np.exp(-x*15),.6);add(31.35,lp(g.normal(size=len(x)),650)*np.exp(-x*15),.9)      # 이불에 폭
    x=U(.55);add(31.86,(lp(g.normal(size=len(x)),1500)-lp(g.normal(size=len(x)),350))*(.5-.5*np.cos(2*np.pi*x/.275))*.6,.5)      # 부비적
    dk=np.ones(n)                                                          # 말할 때는 바탕을 살짝 낮춘다
    for a,b,_ in T:dk=np.minimum(dk,1-.42*np.clip((tt-a+.35)/.35,0,1)*np.clip((b+.35-tt)/.35,0,1))
    pad*=dk;wind*=dk;fx*=.4+.6*dk
    o=v*.150+pad*.0125+wind*.16+fx*.26;o=np.tanh(o*1.2);o*=.60/np.abs(o).max();f_=int(.03*SR);o[:f_]*=np.linspace(0,1,f_);o[-f_:]*=np.linspace(1,0,f_)
    with wave.open(fn,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
    return T,v,(pad*.0125+wind*.16+fx*.26)/.150
if __name__=='__main__':
    T,A,B=build('voyage.wav')
    r=lambda q,a,b:np.sqrt((q[int(a*SR):int(b*SR)]**2).mean());print('말소리 - 바탕(dB)',[round(20*np.log10(r(A,a,b)/r(B,a,b)),1) for a,b,_ in T])
    for a,b,x in T:print(f'{a:5.2f}~{b:5.2f}  {x}')
