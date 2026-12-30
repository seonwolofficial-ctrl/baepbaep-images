"""다크 점성술사 운세 릴스의 소리. 백지에서 새로 짬(2026-12-30). 규칙: 한 순간에 주인공은 하나, 나머지는 비운다. 음악·웃음·징·심장 소리 없음
시각은 모두 영상 기준 초. python3 dark_sound.py -> dark_sound.wav"""
import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
import voice as V
SR=44100;END=35.85;n=int(END*SR);R=np.random.default_rng(2027)
OPEN,WHIP,ZERO,SWAP,SHOP,CLOSE=6.35,7.15,27.15,28.20,28.45,35.35;BANG=5.60
tm=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,fs=SR,output='sos'),x)
dry=np.zeros((n,2));stone=np.zeros((n,2));wood=np.zeros((n,2))                   # 울림 없는 자리, 돌방, 나무 가게
def put(t,x,v,pan=0.,room=stone,wet=.25):
    i=int(t*SR);k=min(len(x),n-i)
    if k<=0:return
    s=np.stack([x[:k]*np.cos((pan+1)*np.pi/4),x[:k]*np.sin((pan+1)*np.pi/4)],1)*v*1.414;dry[i:i+k]+=s;room[i:i+k]+=s*wet
unit=lambda x:x/max(1e-9,np.abs(x).max())
def modes(P,d):u=tm(d);return unit(sum(a*np.sin(2*np.pi*f*u+i)*np.exp(-u*k) for i,(f,a,k) in enumerate(P)))*np.minimum(1,u/.0006)
def drum():
    u=tm(1.1);f=46+34*np.exp(-u*22);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u*9)*np.minimum(1,u/.004);return unit(x+.16*lp(R.normal(size=len(u)),420)*np.exp(-u*26))
def cloth(d,lo,hi,peak,flap):
    """천: 빠르기에 따라 밝아지는 바람 소리 + 펄럭임"""
    u=tm(d);x=u/d;e=np.where(x<peak,(x/peak)**1.7,((1-x)/(1-peak))**1.9);a=R.normal(size=len(u));y=bp(a,lo,lo*3)*(1-.5*e)+bp(a,lo*3,hi)*e*.8;g=lp(np.abs(R.normal(size=len(u))),flap)*1.25;g/=g.mean();return unit(y*e*(.45+.55*g))
def snap():u=tm(.09);return unit(bp(R.normal(size=len(u)),700,5200)*np.exp(-u*70)*np.minimum(1,u/.0008))
def tick(low):
    """회중시계: 톱니가 걸리는 짧은 금속 두 번 + 껍데기 울림"""
    s=.80 if low else 1;u=tm(.12);a=modes([(2350*s,1,230),(3720*s,.7,300),(5480*s,.4,420),(610*s,.55,85)],.12);b=np.zeros_like(a);k=int(.011*SR);b[k:]=a[:-k]*.38;return unit(a+b+.12*bp(R.normal(size=len(u)),2500,8000)*np.exp(-u*600))
def puff():u=tm(.55);x=u/.55;return unit(bp(R.normal(size=len(u)),260,1900)*np.minimum(1,x/.12)*(1-x)**2.2)
def fire(a,b):
    """촛불: 아주 낮은 바람 + 드문 탁탁"""
    m=int((b-a)*SR);x=lp(R.normal(size=m),260)*.55;x*=1+.35*lp(R.normal(size=m),3)/.02*.02;t=0
    while t<b-a-.1:
        t+=R.exponential(.34);i=int(t*SR);d=tm(R.uniform(.004,.016))
        if i+len(d)<m:f=R.uniform(1300,5200);x[i:i+len(d)]+=np.sin(2*np.pi*f*d)*np.exp(-d*R.uniform(300,800))*R.uniform(.05,.34)
    e=np.minimum(1,np.arange(m)/SR/.5)*np.minimum(1,(m-np.arange(m))/SR/.12);return x*e
def bell():
    """가게 문 종: 추가 두 번 부딪고 여리게 한 번 더"""
    y=np.zeros(int(1.9*SR))
    for t,v in((0,1),(.135,.62),(.31,.34)):h=modes([(2093,1,4.2),(2093*1.503,.42,6),(2093*2.02,.55,7.5),(2093*2.74,.25,11),(2093*3.9,.12,17)],1.5);i=int(t*SR);y[i:i+len(h)]+=h[:len(y)-i]*v
    return unit(y)
THUD=[(168,1,42),(292,.6,60),(470,.35,85)]                                      # 나무 판에 놓이는 소리 위에 물건마다 다른 소리를 살짝
ITEM=([(2650,.30,38),(4180,.16,55)],[(900,.10,150)],[(740,.30,22),(1390,.22,30)],[(1870,.26,18),(3320,.18,24),(5040,.08,34)],[(1560,.28,14),(2790,.20,18),(4210,.10,26)])
say=lambda s,**k:V.line(s,con=.55,base=1000.,**k)[0]
# ── 1. 글이 올라갈 때: 뱁뱁이 목소리, 뒤에는 촛불만 ──
for t,s,k in((1.36,'구슬은 단 이십초.',dict(rate=.95)),(2.95,'처음 멈춘 것이 진짜.',dict(rate=1.03)),(4.48,'멈추지 못하면.',dict(rate=1.15))):put(t,say(s,**k),.33,0,stone,.16)
put(BANG,say('꽝.',rate=.6),.38,0,stone,.22);put(BANG,drum(),.30,0,stone,.16)
bed=fire(0,ZERO);g=np.interp(np.arange(len(bed))/SR,(0,BANG-.02,BANG+.10,OPEN-.10,OPEN+.4,WHIP+.4,ZERO),(1,1,.08,.08,.35,.80,.80));put(0,bed*g,.060,0,stone,.10)
# ── 0. 맛보기: 구슬이 도는 짧은 똑딱 셋, 커튼이 확 닫힘 ──
for i,t in enumerate((.06,.38,.70)):put(t,tick(i%2),.15,.28,stone,.16)
put(.96,cloth(.44,240,3800,.40,16),.32,0,stone,.18)
# ── 2. 커튼, 천 ──
put(OPEN-.04,cloth(.62,240,3800,.22,16),.30,0,stone,.22)
put(WHIP-.05,cloth(.60,380,6500,.30,24),.42,.12,stone,.22);put(WHIP+.17,snap(),.20,.35,stone,.25)
# ── 3. 구슬 20초: 시계만. 마지막 5초는 두 배로 ──
T=[WHIP+1+i for i in range(14)]+[ZERO-5+.5*i for i in range(10)]
from talk_lines import made
TK=[(t,x) for t,x,_ in made()]                                                  # 뱁뱁이가 세 번 재촉한다. 말하는 동안 시계는 물러난다
for (t,x),v in zip(TK,(.25,.24,.29)):put(t,x,v,-.05,stone,.16)
for i,t in enumerate(T):f=max(0,t-(ZERO-5))/5;q=.45 if any(b-.05<t<b+len(x)/SR for b,x in TK) else 1;put(t,tick(i%2),(.135+.085*f)*q,.28,stone,.16)
# ── 4. 시간 끝: 뚝. 촛불이 훅 ──
put(ZERO+.03,puff(),.15,0,stone,.25)
# ── 5. 가게 ──
put(SWAP-.03,cloth(.30,260,3600,.55,18),.24,0,dry*0,0) if 0 else put(SWAP-.03,cloth(.30,260,3600,.55,18),.24,0,wood,.12);put(SHOP+.04,cloth(.42,260,4200,.25,18),.24,0,wood,.12)
put(SHOP+.20,bell(),.115,.42,wood,.20)
for i,p in enumerate((-.55,0,.55,-.35,.35)):put(SHOP+.50+.09*i,modes(THUD+ITEM[i],.45),.20+.02*(i>2),p*.7,wood,.18)
put(SHOP+2.95,say('쉿, 그대에게만 파는 것이오.',rate=1.05,pause=.8),.32,-.18,wood,.14)
put(CLOSE-.02,cloth(.46,240,3400,.45,16),.22,0,wood,.12)
def ir(d,k,lo,hi):u=tm(d);x=R.normal(size=(len(u),2))*(np.exp(-u*k)*np.minimum(1,u/.004))[:,None];x=np.stack([bp(x[:,c],lo,hi) for c in(0,1)],1);return x/np.sqrt((x**2).sum(0))
def rev(x,h):return np.stack([fftconvolve(x[:,c],h[:,c])[:n] for c in(0,1)],1)
y=dry+rev(stone,ir(1.5,4.2,180,4200))+rev(wood,ir(.45,13,250,5200))
air=np.stack([lp(R.normal(size=n),500),lp(R.normal(size=n),500)],1);y+=air*.0045                     # 방 공기: 완전한 무음은 만들지 않는다
y=np.tanh(y*1.15)/1.15;y*=.60/np.abs(y).max();q=int(.03*SR);y[-q:]*=np.linspace(1,.3,q)[:,None]
with wave.open('dark_sound.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes())
m=y.mean(1);rm=lambda a,b:round(float(np.sqrt((m[int(a*SR):int(b*SR)]**2).mean())),4);pk=lambda a,b:round(float(np.abs(m[int(a*SR):int(b*SR)]).max()),3)
for nm,a,b in(('말',.4,2.6),('꽝',7.6,7.9),('꽝 뒤 정적',8.1,8.33),('커튼',8.4,9.0),('천',9.2,9.7),('시계 사이',12.4,12.9),('시계',12.2,12.3),('마지막 시계',28.6,28.8),('끝난 뒤',29.7,30.1),('종',30.7,31.0),('물건',31,31.5),('가게 빈 곳',32.3,33.2),('쉿',33.45,35.2)):a,b=(a-2.05,b-2.05) if a>3 else (a,b);print(nm,'크기',rm(a,b),'최고',pk(a,b))
