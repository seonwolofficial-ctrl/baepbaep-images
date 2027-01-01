import subprocess,sys,numpy as np
n=sys.argv[1];F=int(sys.argv[2]);a=np.lib.format.open_memmap(f'{n}_en_gray.npy','w+',np.uint8,(F,210,540))
p=subprocess.Popen(['ffmpeg','-v','error','-i',f'/home/claude/v/{n}_en.mp4','-vf','crop=1080:420:0:140,scale=540:210:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
for i in range(F):a[i]=np.frombuffer(p.stdout.read(210*540),np.uint8).reshape(210,540)
