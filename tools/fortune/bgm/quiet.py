"""조용한 도입부: 가락·드럼 없음. 낮은 현악이 레를 길게 끌고, 먼 북이 가끔, 7.6초 「꽝」에 낮은 북 한 번. FluidR3 GM(MIT)"""
import subprocess
from mido import MidiFile,MidiTrack,Message,MetaMessage
T=480;m=MidiFile(ticks_per_beat=T);t0=MidiTrack();m.tracks.append(t0);t0.append(MetaMessage('set_tempo',tempo=1000000))   # 1박 = 1초
E={}
def N(ch,b,n,l,v):E.setdefault(ch,[]).extend([(int(b*T),1,n,v),(int((b+l)*T)-4,0,n,0)])
for n,v in((26,70),(38,66),(45,48)):N(0,0,n,9.4,v)                             # 더블베이스 레·라
for n,v in((50,44),(57,38)):N(1,0,n,9.4,v)                                     # 느린 현악
N(1,3.8,53,5.4,36)                                                             # 중간에 파를 얹어 어두운 단조로
for b,v in((0,58),(1.9,44),(3.8,50),(5.7,46)):N(2,b,38,1.6,v)                   # 먼 북
N(2,7.6,26,2,84);N(2,7.6,38,2,78)
for ch,p,vol in((0,43,96),(1,49,84),(2,47,92)):
    t=MidiTrack();m.tracks.append(t);t+=[Message('program_change',channel=ch,program=p),Message('control_change',channel=ch,control=7,value=vol),Message('control_change',channel=ch,control=91,value=90)];q=0
    for a,k,n,v in sorted(E[ch],key=lambda z:(z[0],z[1])):t.append(Message('note_on' if k else 'note_off',channel=ch,note=n,velocity=v,time=a-q));q=a
m.save('quiet.mid')
subprocess.run('fluidsynth -ni -g 0.8 -R 1 -C 0 -o synth.reverb.room-size=0.8 -o synth.reverb.level=0.6 -F opening.wav -r 44100 /usr/share/sounds/sf2/FluidR3_GM.sf2 quiet.mid'.split(),check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
