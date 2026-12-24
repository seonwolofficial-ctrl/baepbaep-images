"""산타모자 회전 확인 영상: 천천히 한 바퀴 → 빠르게 좌우 → 휙 한 바퀴"""
import sys;sys.argv=['x']
from clean_flock import *
from clean_turn import bird16
K=PchipInterpolator((0,.4,4.4,4.9,5.2,5.7,6.0,6.5,6.8,7.3,7.6,8.1,8.9,10),(0,0,360,360,298,298,422,422,298,298,360,360,720,720))
Yw=lambda t:float(K(min(t,9.99)));HS=hat_chain(Yw,10)
p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr0 -s 1080x1080 -r 60 -i - -c:v libx264 -crf 16 -pix_fmt yuv420p -an -movflags +faststart 뱁뱁이_모자회전.mp4'.split(),stdin=subprocess.PIPE)
for i in range(600):
    t=i/60;s=C.ImageSurface(C.FORMAT_RGB24,1080,1080);c=C.Context(s);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(1,1,1);c.paint()
    y_=(Yw(t)+180)%360-180;a,l=HS(t);v=(Yw(t+.01)-Yw(t-.01))/.02
    bird16(c,540,900,y_,scale=1.05,santa=(a,l),tw=cl(abs(y_)/11),lift=False,hair=0);p.stdin.write(bytes(s.get_data()))
p.stdin.close();assert p.wait()==0
