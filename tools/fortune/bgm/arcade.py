"""오락실 기판풍 다크 판타지 오프닝(직접 작곡). 158박, 5마디 = 7.6초에 「꽝」. 레(D) 저음을 계속 깔고 위의 화음만 바꾼다. 악기 FluidR3 GM(MIT), 기판처럼 해상도와 고음을 깎는다"""
import subprocess,wave,numpy as np
from mido import MidiFile,MidiTrack,Message,MetaMessage
from scipy.signal import butter,sosfilt,resample_poly
T=480;BT=7.6/20;m=MidiFile(ticks_per_beat=T);t0=MidiTrack();m.tracks.append(t0);t0.append(MetaMessage('set_tempo',tempo=int(BT*1e6)))
E={}
def N(ch,b,n,l,v):E.setdefault(ch,[]).extend([(int(b*T),1,n,int(min(127,v))),(int((b+l)*T)-8,0,n,0)])
#      0 신스베이스 1 신스현 2 신스금관 3 뜯는소리 4 합창 5 팀파니 6 타격화음 7 종
PROG={0:38,1:50,2:62,3:46,4:52,5:47,6:55,7:14};VOL={0:118,1:84,2:104,3:80,4:78,5:112,6:92,7:84};PAN={0:64,1:44,2:78,3:100,4:58,5:64,6:64,7:28}
CH=[(50,55,57,60),(50,53,57,64),(50,58,62,65),(50,55,60,64),(50,52,57,61)]                    # D 위의 화음: 레솔라도 / 레파라미 / 시b/레 / 도/레 / 라/레
for i,c in enumerate(CH):
    b=i*4
    for q,o,v in((0,0,122),(.75,0,92),(1.5,12,104),(2,0,116),(2.75,0,90),(3,12,100),(3.5,0,98)):N(0,b+q,38+o,.32,v)      # 저음 비트
    for n in c:N(1,b,n+12,3.9,78);N(4,b,n+12,3.9,64+5*i)
    ar=[c[0]+12,c[1]+12,c[2]+12,c[3]+12,c[2]+12,c[3]+12,c[1]+24,c[3]+12]
    for k in range(16):N(3,b+k*.25,ar[k%8]+(12 if k>=8 and i>1 else 0),.24,(84 if k%4==0 else 62)+3*i)
    if i in(0,2,4):[N(6,b,n,.5,104) for n in(38,50,57)]
    N(5,b,38,.9,112);N(5,b+2.5,38,.4,90);N(5,b+3.5,33 if i%2 else 45,.4,96)
MEL=[(2,69,.75),(2.75,72,.25),(3,74,1.75),(5,76,.5),(5.5,74,.5),(6,69,1.5),(8,70,.75),(8.75,69,.25),(9,67,.5),(9.5,65,.5),(10,67,1.75),(12,72,.75),(12.75,74,.25),(13,76,1),(14,79,1.75),(16,76,.5),(16.5,77,.5),(17,76,.5),(17.5,73,.5),(18,76,1),(19,81,.9)]
for q,n,l in MEL:N(2,q,n-12,l,104+q);N(2,q,n,l,86+q)
def D(b,n,v):N(9,b,n,.1,v)
for i in range(5):
    b=i*4
    for q in(0,.75,2,2.5):D(b+q,36,120 if q in(0,2) else 96)
    for q in(1,3):D(b+q,40,118);D(b+q,38,96)
    if i<4:D(b+3.75,38,72)
    for k in range(8):D(b+k*.5,42 if k%4 else 46,70 if k%2 else 86)
    for q,n in((1.5,45),(1.75,43),(3.5,41)):D(b+q,n,92)
D(0,49,116);D(8,57,104)
for k,n in enumerate((50,50,48,48,45,45,43,41)):D(18+k*.25,n,100+k*3)
for n in(26,38,50,57,62):N(6,20,n,1.6,124);N(1,20,n+12,2.2,104)
N(0,20,26,2.2,127);N(5,20,38,2,127);N(5,20,26,2,127);N(7,20,62,4,104);[N(4,20,n,2.4,104) for n in(62,69,74)];D(20,49,127);D(20,57,122);D(20,36,127);D(20,35,127);D(20,41,120)
for ch in sorted(E):
    t=MidiTrack();m.tracks.append(t);t.append(Message('program_change',channel=ch,program=16 if ch==9 else PROG[ch]))
    if ch!=9:t.append(Message('control_change',channel=ch,control=10,value=PAN[ch]));t.append(Message('control_change',channel=ch,control=7,value=VOL[ch]))
    else:t.append(Message('control_change',channel=9,control=7,value=124))
    t.append(Message('control_change',channel=ch,control=91,value=22));p=0
    for a,k,n,v in sorted(E[ch],key=lambda q:(q[0],q[1])):t.append(Message('note_on' if k else 'note_off',channel=ch,note=n,velocity=v,time=a-p));p=a
m.save('arcade.mid')
subprocess.run('fluidsynth -ni -g 0.42 -R 1 -C 0 -o synth.reverb.room-size=0.35 -o synth.reverb.level=0.25 -F raw.wav -r 44100 /usr/share/sounds/sf2/FluidR3_GM.sf2 arcade.mid'.split(),check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
w=wave.open('raw.wav');x=np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2)[:44100*12]/32768
# 기판 느낌: 24kHz·12비트로 낮췄다 되돌리고, 눌러서 단단하게, 짧은 메아리로 넓게
y=resample_poly(x,80,147,axis=0);y=np.tanh(y/np.abs(y).max()*2.4);y=np.round(y*2047)/2047;y=resample_poly(y,147,80,axis=0);y=sosfilt(butter(4,9500,fs=44100,output='sos'),y,axis=0)
d=int(.19*44100);e=np.zeros_like(y);e[d:]=y[:-d,::-1]*.20;e[2*d:]+=y[:-2*d]*.08;y=y+e;y*=.95/np.abs(y).max()
with wave.open('opening.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes((y*32767).astype('<i2').tobytes())
a=y[:int(7.6*44100)].mean(1);S=np.abs(np.fft.rfft(a))**2;f=np.fft.rfftfreq(len(a),1/44100);B=[10*np.log10(S[(f>=p)&(f<q)].sum()) for p,q in((30,120),(120,300),(300,1200),(1200,4000),(4000,12000))];print('높이별 세기(중음 기준)',[round(v-B[2],1) for v in B]);h=np.array([np.sqrt((y[int(k*441):int(k*441)+441]**2).mean()) for k in range(700,900)]);print('꽝',7+np.argmax(np.diff(h))*.01)
