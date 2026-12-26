"""새소리 내레이션. 음색은 하트 릴스 끝의 「삐욕」(clean_heart.py sound의 마지막 줄)을 그대로 쓰고, 음절마다 한 번씩 우리말 다큐 억양으로 이어 붙인다.
말마디는 낮게 시작해 올라갔다 천천히 내려오고, 쉼표 앞은 살짝 올리며 끌고, 「-습니다」는 또박또박 내려오며 끝을 길게 뺀다"""
import numpy as np,wave,sys
from scipy.signal import lfilter
SR=44100;SEC=36.;CH='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';JU='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
VOW=dict(zip(JU,(.06,.05,.05,.05,0,.03,0,.03,-.07,0,0,0,-.07,-.10,-.04,0,0,-.09,-.05,.04,.10)))      # 입 모양에 따른 음 높이
LINES=[(.8,1,'여기, 작은 행성이 하나 있습니다.',0),(5.0,1,'4초에 한 번, 부풀었다 가라앉습니다.',0),(9.6,1,'지적 생명체는, 아직 발견되지 않았습니다.',0),
       (14.2,1,'이제, 우주의 끝으로 떠나 보겠습니다.',0),(24.2,.92,'우주의 끝을 본 사람은, 아직 없습니다.',1),(29.8,.78,'다들, 그 전에 잠들었습니다.',2)]
BASE=1500.                                                                 # 「삐욕」은 2100~3150Hz. 밤에 듣는 다큐라 낮춘다
def chirp(L,f0,f1,v,soft=.7):
    """「삐욕」과 같은 식: 올라갔다 내려오는 휘파람 + 떨림 + 옅은 배음"""
    u=np.arange(int(L*SR))/SR;q=u/L;f=f0+(f1-f0)*np.sin(np.pi*q*.8)+.024*f0*np.sin(2*np.pi*(26 if L<.2 else 13)*u);p=2*np.pi*np.cumsum(f)/SR
    return (np.sin(p)+.2*np.sin(2*p))*np.sin(np.pi*q)**soft*v
def say(o,t,rate,text):
    text=text.replace('4','사');n0=t;ph=text.split(', ');last=len(ph)-1
    for pi,P in enumerate(ph):
        words=P.rstrip('.').split();N=sum(len(w) for w in words);k=0
        for wi,w in enumerate(words):
            for ci,c in enumerate(w):
                x=ord(c)-0xAC00;cho,ju,jo=CH[x//588],JU[x//28%21],x%28;q=k/max(1,N-1);end=N-1-k
                m=1.0-.13*q+(.0 if ci==0 else .11 if ci==1 else .05)+VOW[ju]+(.05 if cho in 'ㄲㄸㅃㅆㅉㅊㅋㅌㅍㅎ' else 0);L=.135;g=.035;up=.16;v=.8 if ci else 1
                if jo:L*=.88;g+=.012
                if pi==last and end<3:m=(.62,.76,.90)[end]+VOW[ju]*.3;up=(-.20,-.05,.05)[end];L=(.36,.14,.13)[end];v=(.62,.7,.8)[end]
                elif pi<last and end==0:m+=.04;up=.20;L=.27;g=0
                L/=rate;s=chirp(L,BASE*m,BASE*m*(1+up),v,1.0 if L>.24 else .7);i=int(t*SR);o[i:i+len(s)]+=s;t+=L+g/rate;k+=1
            t+=.045/rate
        t+=.34/rate
    return n0,t
lp=lambda x,f:lfilter([1-np.exp(-2*np.pi*f/SR)],[1,-np.exp(-2*np.pi*f/SR)],x)
def build(fn):
    n=int(SEC*SR);A=np.zeros(n);B=np.zeros(n);T=[]
    for t,r,x,mu in LINES:T.append((*say(B if mu else A,t,r,x),x.replace('4초','4초')))
    k=int(29*SR);B[:k]=(lp(lp(B,900),1300)*1.9)[:k]                          # 폰이 얼굴에 깔리면 베개에 묻힌 소리. 꿈속에서는 다시 맑지만 멀리서
    B[k:]=lp(B,2600)[k:]*.85
    v=A+B;tt=np.arange(n)/SR;R=np.zeros(n)
    for d,g in((.031,.16),(.067,.12),(.113,.08),(.19,.05),(.29,.03)):k=int(d*SR);R[k:]+=v[:-k]*g
    v=lp(v,5200)+lp(R,2400)
    g=np.random.default_rng(3);nz=g.normal(size=n);u=(tt%4)/4
    s=lambda k:k*k*(3-2*k);inh=np.sin(np.pi*np.clip(u/.38,0,1))**1.5;exh=np.sin(np.pi*np.clip((u-.38)/.47,0,1))**1.3      # 화면의 숨(4초)과 같은 박자
    br=(lp(nz,1500)-lp(nz,500))*inh*.55+lp(lp(nz,520),800)*exh;br*=np.interp(tt,(0,8,15,22.5,24,SEC),(.30,.40,.25,.25,.85,.85))
    dr=sum(a*np.sin(2*np.pi*f*tt+j) for j,(f,a) in enumerate(((55,1),(55.13,.8),(82.5,.45),(110.1,.3),(164.9,.10))))*np.interp(tt,(0,1.5,23,24,34,35.4,SEC),(.5,1,1,.6,.7,.2,.5))
    pad=sum(a*np.sin(2*np.pi*f*(1+q)*tt+j) for j,(f,a) in enumerate(((220,1),(277.2,.6),(329.6,.7),(440,.35),(659.3,.12))) for q in(-.0016,.0014))*np.interp(tt,(28.7,31.5,34,35.2),(0,1,.9,0))      # 꿈: 아주 옅은 화음
    fx=np.zeros(n);U=lambda d:np.arange(int(d*SR))/SR
    def add(t,x,k):i=int(t*SR);fx[i:i+len(x)]+=x*k
    x=U(.09);add(9.36,np.sin(2*np.pi*(300*x+1500*x*x))*np.sin(np.pi*x/.09)**1.2,.16)                    # 머리털 쏙
    x=U(1.5);add(12.95,(lp(g.normal(size=len(x)),900)-lp(g.normal(size=len(x)),200))*np.sin(np.pi*x/1.5)**2,.55)      # 이불 부스럭
    add(18.36,chirp(.10,1900,2350,.16),1);add(20.86,chirp(.09,2050,2650,.20),1);add(20.97,chirp(.13,2300,2100,.13),1)      # 화들짝 「삐?」
    x=U(.22);add(23.15,np.sin(2*np.pi*(170*x-250*x*x))*np.exp(-x*20),.75);add(23.15,lp(g.normal(size=len(x)),700)*np.exp(-x*26),.6)      # 콩(푹신하게)
    for t_ in(30.80,31.17,31.67):x=U(.10);add(t_+.08,lp(g.normal(size=len(x)),1100)*np.exp(-x*34),.5)      # 냠
    o=v*.17+br*.50+dr*.020+pad*.010+fx*.30;o*=.55/np.abs(o).max()
    f_=int(.02*SR);o[:f_]*=np.linspace(0,1,f_);o[-f_:]*=np.linspace(1,0,f_)
    with wave.open(fn,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
    return T,A,B
if __name__=='__main__':
    T,A,B=build('sleep.wav')
    for a,b,x in T:print(f'{a:5.2f}~{b:5.2f}  {x}')
