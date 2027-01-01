"""뱁뱁이 공식 목소리(bird_voice.py의 V['뱁뱁이']·chirp·say와 같은 값). 소리만 떼어 옴"""
import numpy as np
from scipy.signal import lfilter
SR=44100;CH='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';JU='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
VOW=dict(zip(JU,(.06,.05,.05,.05,0,.03,0,.03,-.07,0,0,0,-.07,-.10,-.04,0,0,-.09,-.05,.04,.10)))
P0=dict(base=1380.,rate=.92,con=1.,up=1.)
def chirp(L,f0,f1,v):
    u=np.arange(int(L*SR))/SR;q=u/L;vr=19 if L<.2 else 9;f=f0+(f1-f0)*np.sin(np.pi*q*.8)+.007*f0*np.sin(2*np.pi*vr*u);w=2*np.pi*np.cumsum(f)/SR
    n=np.random.default_rng(int(f0*7+L*1e4)).normal(size=len(u));e=np.minimum(1,u/min(.030,L*.45))**1.5*np.minimum(1,(L-u)/(.45*L))**1.4
    return (np.sin(w)+.10*np.sin(2*w)+.05*np.convolve(n,np.ones(9)/9,'same'))*e*v
def say(o,t,text,rate=.92,con=1.,uk=1.,pause=1.,hush=.34,base=1380.):
    """음절마다 (시작, 길이)를 돌려준다"""
    ask=text.endswith('?');bang=text.endswith('!');text=text.rstrip('?!');ph=text.rstrip(',').split(', ');last=len(ph)-1;S=[]
    for pi,P in enumerate(ph):
        words=P.rstrip('.').split();N=sum(map(len,words));k=0
        for w in words:
            for ci,c in enumerate(w):
                x=ord(c)-0xAC00;cho,ju,jo=CH[x//588],JU[x//28%21],x%28;q=k/max(1,N-1);end=N-1-k
                m=1.0-.09*q+(.0 if ci==0 else .07 if ci==1 else .03)+VOW[ju]*.6+(.025 if cho in 'ㄲㄸㅃㅆㅉㅊㅋㅌㅍㅎ' else 0);L=.135;g=.035;up=.10;v=.72 if ci else .86
                if jo:L*=.88;g+=.012
                if pi==last and end<3:m=(.74,.84,.93)[end]+VOW[ju]*.2;up=(-.12,-.03,.03)[end];L=(.30,.145,.14)[end];v=(.46,.58,.66)[end]
                elif pi<last and end==0:m+=.02;up=.11;L=.24;g=0;v=.62
                if ask and pi==last and end<3:m=(1.10,.93,.90)[end]+VOW[ju]*.2;up=(.17,.02,.04)[end];L=(.36,.16,.15)[end];v=(.46,.56,.64)[end]
                if bang and pi==last and end<3:m=(1.14,1.10,1.0)[end]+VOW[ju]*.2;up=(.14,.08,.06)[end];L=(.20,.13,.13)[end];v=(.88,.82,.80)[end]
                m=1+(m-1)*con;L/=rate;s=chirp(L,base*m,base*m*(1+up*uk),v);i=int(t*SR);o[i:i+len(s)]+=s;S.append((t,L));t+=L+g/rate;k+=1
            t+=.045/rate
        t+=hush*pause/rate
    return S
lp=lambda x,f:lfilter([1-np.exp(-2*np.pi*f/SR)],[1,-np.exp(-2*np.pi*f/SR)],x)
def line(text,**k):
    o=np.zeros(9*SR);S=say(o,.01,text,**k);o=lp(lp(o,3600),5200);return o[:int((S[-1][0]+S[-1][1]+.05)*SR)],S
import os
LN=[(f"이 {os.environ.get('ASTRO_WORD','릴스는')}, 이천이십칠 년, 대박 날 사람에게만 보입니다.",dict(rate=1.32,con=.7,pause=.35)),('어?',dict(rate=1.0)),('보여요?',dict(rate=1.)),('당신이네!',dict(rate=1.05,con=1.3)),('돈 들어옵니다.',dict(rate=1.05)),
('좋은 사람도, 들어옵니다.',dict(rate=1.15,con=1.15,pause=.4,base=1440.)),('복이 너무 들어와서, 문이 안 닫힙니다!',dict(rate=1.25,con=1.35,pause=.4,base=1510.)),('복채는,',dict(rate=.95)),('잘되는 걸로 받을게요.',dict(rate=1.0))]
VO=[line(a,**k) for a,k in LN]
if __name__=='__main__':
    for (a,_),(o,S) in zip(LN,VO):print(round(len(o)/SR,2),a)
