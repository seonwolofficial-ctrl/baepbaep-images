"""어두운 판타지 RPG 오프닝(직접 작곡). 라단조 i - VI - iv - V, 7.6초의 「꽝」에서 i로 떨어진다. 악기: FluidR3 GM(MIT)"""
import mido,subprocess
from mido import MidiFile,MidiTrack,Message,MetaMessage
BAR=1.9;T=480;BPM=4*60/BAR;m=MidiFile(ticks_per_beat=T);tr0=MidiTrack();m.tracks.append(tr0);tr0.append(MetaMessage('set_tempo',tempo=int(60e6/BPM)))
E={}
def note(ch,b,n,l,v):E.setdefault(ch,[]).extend([(int(b*T),1,n,v),(int((b+l)*T)-6,0,n,0)])
PROG={0:48,1:43,2:60,3:61,4:52,5:47,6:56,7:14,8:46}                            # 현악 콘트라베이스 호른 금관 합창 팀파니 트럼펫 종 하프
PAN={0:50,1:74,2:40,3:80,4:64,5:64,6:88,7:30,8:96};VOL={0:92,1:104,2:112,3:88,4:92,5:122,6:84,7:92,8:70}
CH=[('D',38,(50,57,62,65)),('Bb',34,(50,58,62,65)),('Gm',31,(50,55,62,67)),('A',33,(49,57,61,64))]   # 낮은음, 화음
for i,(_,bass,ch) in enumerate(CH):
    b=i*4;dyn=[0,8,14,22][i]
    for k in range(8):                                                         # 저음 현악이 말발굽처럼 몰아간다
        for h in((0,.5) if k%2==0 else (0,.25,.5) if 0 else (0,)):pass
    pat=[(0,.75),(.75,.25),(1,.5),(1.5,.5),(2,.75),(2.75,.25),(3,.5),(3.5,.5)]
    for q,l in pat:note(1,b+q,bass+12 if q in(1.5,3.5) else bass,l,84+dyn+(12 if q in(0,2) else 0));note(0,b+q,bass+12,l,66+dyn)
    for n in ch:note(0,b,n+12,3.95,58+dyn);note(4,b,n+(12 if i>1 else 0),3.95,62+dyn)
    for q in((0,2) if i<3 else (0,1,2,2.5,3,3.25,3.5,3.75)):note(5,b+q,38 if i in(0,2) else 34+(7 if i==1 else 11),.9 if i<3 else .3,96+dyn+(int(q*4) if i==3 else 0))
    note(7,b,74 if i%2==0 else 69,3.5,74+dyn)
    for k in range(8):note(8,b+k*.5,ch[(0,1,2,3,2,3,2,1)[k]]+12,.6,50+dyn)
# 호른 가락: 낮게 부르고(1~2마디) 금관이 받아 올린다(3~4마디)
MEL=[(0,62,1.5),(1.5,64,.5),(2,65,1),(3,69,1),(4,70,1.5),(5.5,69,.5),(6,65,1),(7,62,1),(8,67,1.5),(9.5,69,.5),(10,70,1),(11,74,1),(12,73,1),(13,76,1),(14,73,.5),(14.5,76,.5),(15,81,.95)]
for q,n,l in MEL:
    note(2,q,n-(0 if n<76 else 12),l,96+int(q));
    if q>=8:note(3,q,n,l,88+int(q));note(6,q,n,l,74+int(q)*2)
for n in(26,38,50,57,62,65,69,74):note(0,16,n+(0),1.6,110)                      # 「꽝」 자리의 한 방
for n in(38,45,50,57,62):note(3,16,n,1.1,118);note(2,16,n,1.1,118)
note(1,16,26,1.8,124);note(5,16,38,1.8,127);note(5,16,26+12,1.8,127);note(7,16,62,3,110)
for n in(50,57,62,65):note(4,16,n+12,1.8,100)
# 타악: 행군 북
def dr(b,n,v):note(9,b,n,.1,v)
for i in range(4):
    for q in range(4):dr(i*4+q,36,88+i*6 if q%2==0 else 62)
    if i:
        for q in(1,1.5,1.75,3,3.25,3.5,3.75):dr(i*4+q,38,44+i*9)
    dr(i*4,49 if i in(0,2) else 57,60+i*10)
for k in range(8):dr(15+k*.125,38,70+k*7)
dr(16,49,127);dr(16,36,127);dr(16,57,120);dr(16,35,127)
for ch in sorted(E):
    t=MidiTrack();m.tracks.append(t)
    if ch!=9:t.append(Message('program_change',channel=ch,program=PROG[ch]));t.append(Message('control_change',channel=ch,control=10,value=PAN[ch]));t.append(Message('control_change',channel=ch,control=7,value=VOL[ch]))
    t.append(Message('control_change',channel=ch,control=91,value=70));p=0
    for a,k,n,v in sorted(E[ch],key=lambda q:(q[0],q[1])):t.append(Message('note_on' if k else 'note_off',channel=ch,note=n,velocity=min(127,v),time=a-p));p=a
m.save('opening.mid')
subprocess.run('fluidsynth -ni -g 0.55 -R 1 -C 0 -o synth.reverb.room-size=0.72 -o synth.reverb.level=0.5 -F opening.wav -r 44100 /usr/share/sounds/sf2/FluidR3_GM.sf2 opening.mid'.split(),check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
