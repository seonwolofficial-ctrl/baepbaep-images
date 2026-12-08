import math, numpy as np
from PIL import Image, ImageDraw
BODY=np.array([232,161,157]); CREAM=np.array([254,249,216])
LF, LB = 44, 24          # 앞발가락 / 뒷발가락 길이
K, DROP = 0.65, 14       # 깊이 압축, 발끝이 땅으로 내려가는 정도
SPREAD = 38              # 앞발가락 벌어진 각도
def toes(f):
    fx,fz=f; n=math.hypot(fx,fz); fx,fz=fx/n,fz/n
    out=[]
    for ang,L in [(-SPREAD,LF),(0,LF),(SPREAD,LF),(180,LB)]:
        a=math.radians(ang); gx=fx*math.cos(a)-fz*math.sin(a); gz=fx*math.sin(a)+fz*math.cos(a)
        out.append((gx*L, gz*L*K + DROP*L/LF, gz))
    return out
def fix(src, out, feet, boxes):
    im=Image.open(src).convert('RGB'); a=np.array(im).astype(int)
    for (x0,x1) in boxes:                     # 몸 외곽선 아래는 전부 흰색으로
        lps={}
        for x in range(x0,x1):
            col=a[600:795,x]
            body=(np.abs(col-BODY).sum(1)<70)|(np.abs(col-CREAM).sum(1)<40)
            body[105:]=False
            idx=np.where(body)[0]
            if len(idx): lps[x]=idx.max()
        xs=sorted(lps)
        for x in range(x0,x1):
            lp=lps[x] if x in lps else lps[min(xs,key=lambda v:abs(v-x))]
            col=a[600:795,x]; y=lp+1; n=0
            while y<195 and col[y].min()>=200 and n<4: y+=1; n+=1   # 경계의 옅은 픽셀 건너뛰기
            n=0
            while y<195 and col[y].min()<200 and n<26: y+=1; n+=1   # 외곽선 끝(최대 26px)까지
            a[600+y:795,x]=255
    im=Image.fromarray(a.astype(np.uint8))
    S=4; m=Image.new('L',(im.width*S,im.height*S),0); d=ImageDraw.Draw(m)
    def stroke(p,q,w):
        d.line([(p[0]*S,p[1]*S),(q[0]*S,q[1]*S)],fill=255,width=int(w*S)); r=w*S/2
        for (x,y) in (p,q): d.ellipse([x*S-r,y*S-r,x*S+r,y*S+r],fill=255)
    arr=np.array(Image.fromarray(a.astype(np.uint8)))
    for (lx,ay,f) in feet:
        col=arr[600:790,lx].astype(int)
        body=(np.abs(col-BODY).sum(1)<70)|(np.abs(col-CREAM).sum(1)<40)
        body[105:]=False
        top=600+np.where(body)[0].max()+8
        for dx,dy,gz in toes(f):
            stroke((lx,ay),(lx+dx,ay+dy),11)
        stroke((lx,top),(lx,ay),13)
    m=m.resize(im.size,Image.LANCZOS); im.paste((0,0,0),(0,0),m); im.save(out)
