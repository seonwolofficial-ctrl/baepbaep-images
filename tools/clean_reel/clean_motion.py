"""깔끔 미니멀 릴스 동작 부품. 기준 v1을 부위별로 나눠 움직인다. 사용법은 31 문서 9번
python3 clean_motion.py → 동작 9종 모음 영상(motions.mp4)"""
from clean_kit import *
import re
PINK,CREAM,BEAK=(236,161,156),(254,249,216),(100,52,24)
BODY="M255 476C255 469 253 451 255.6 437C258 423 263 405 269 390C276 375 285 360 294 348C304 335 316 324 328 313C340 303 352 293 366 285C379 278 393 271 408 266C422 261 438 258 452 255C466 253 477 252 490 251C503 250 514 250 528 252C542 253 560 256 574 261C589 266 604 273 617 281C631 289 644 298 656 309C668 320 680 332 689 345C699 359 707 374 712 389C718 404 720 422 723 433C725 444 726 447 726 453C726 459 721 459 721 470C721 481 728 504 728 520C728 536 725 555 723 568C721 580 719 586 715 595C711 604 707 611 700 620C692 629 682 641 670 650C657 659 642 666 625 672C608 678 591 683 570 687C549 690 526 693 500 693C474 693 438 689 415 685C392 681 376 676 360 669C344 662 330 652 318 643C306 634 298 623 290 613C282 602 277 592 272 580C267 568 265 553 262 540C259 527 257 508 256 502Z"
BELLY="M329 590C329 578 334 567 343 556C352 545 366 532 382 522C398 512 419 502 440 497C460 491 484 489 505 489C526 489 546 491 565 496C584 501 606 511 620 520C634 529 643 541 650 552C657 563 660 576 660 588C660 600 658 613 652 624C646 635 636 647 622 656C608 665 590 673 570 678C550 683 523 686 500 687C477 687 452 685 430 681C408 676 385 669 370 660C355 651 347 640 340 628C333 616 328 602 329 590Z"
TAIL="M712 608C720 607 744 606 760 604C776 602 794 599 810 598C826 597 842 596 855 597C867 598 877 601 885 604C893 607 903 613 905 617C907 621 905 623 899 626C893 629 874 632 869 633C871 635 880 640 884 643C888 646 892 650 893 653C893 656 894 659 887 661C880 662 864 662 850 662C835 661 818 660 800 658C782 656 759 654 740 652C721 650 693 645 684 644"
WL="M255 476C252 479 242 488 237 497C232 506 227 518 225 528C222 538 221 548 222 558C223 567 226 579 231 585C236 591 243 594 250 593C257 592 267 583 271 581"
WR1="M721 470C724 474 736 484 742 492C748 500 753 511 757 520C760 529 763 539 763 546C763 553 761 559 758 563C755 566 750 567 746 567C742 566 736 563 732 560C728 557 722 551 720 549"
WR2="M720 549C721 552 725 560 724 566C723 572 720 580 716 584C712 588 707 591 700 588C693 585 682 576 676 568C670 560 666 549 664 540C661 531 661 518 661 514"
LEG={-1:"M416.5 688L417 725M417 725L364 738M424 727L385 754M430 731L417 757",1:"M570.5 688L570 725M572 725L619 731M566 727L601 750M560 735L577 761"}
def path(c,d,cont=False):
    for op,arg in re.findall(r'([MLCZ])([^MLCZ]*)',d):
        v=[float(x) for x in arg.split()]
        if op=='M': (c.line_to if cont else c.move_to)(*v);cont=False
        elif op=='L':c.line_to(*v)
        elif op=='C':c.curve_to(*v)
        else:c.close_path()
def paint(c,fill=None,line=True,w=13.5):
    if fill:c.set_source_rgb(*[v/255 for v in fill]);(c.fill_preserve if line else c.fill)()
    if line:c.set_source_rgb(0,0,0);c.set_line_width(w);c.stroke()
def draw(c,x,y,scale=.53,sq=1,rot=0,up=0,eye=0,face=0,lid=1,wl=0,wr=0,stepL=0,stepR=0,wide=None,tail=0):
    """(x,y)=두 발 사이 바닥. sq=몸 높이(1보다 작으면 납작), rot=기울기(도), up=뛰어오른 높이(px)
    eye=눈동자만 옆으로, face=얼굴 전체를 옆으로, lid=눈 뜬 정도(0이면 감음), wl·wr=날개 든 각도, stepL·R=발 든 높이"""
    if abs(rot)>20:up+=abs(math.sin(math.radians(rot)))*240*scale   # 쓰러져도 바닥에 닿게
    c.save();c.translate(x,y-up);c.rotate(math.radians(rot));c.scale(scale,scale);c.translate(-493,-757)
    for k,d in((-1,stepL),(1,stepR)):
        c.save();c.translate(0,-d);path(c,LEG[k]);paint(c);c.restore()
    c.translate(493,693+(1-sq)*20);c.scale(wide or sq**-.6,sq);c.translate(-493,-693)
    c.save();c.translate(700,626);c.rotate(math.radians(tail));c.translate(-700,-626);path(c,TAIL);paint(c,PINK);c.restore()
    def wing(side,ang):
        px,py=(268,500) if side<0 else (700,500)
        o=min(ang,60)/60*34;c.save();c.translate(px+side*o,py);c.rotate(math.radians(ang if side<0 else -ang));c.translate(-px,-py)
        if side<0:path(c,WL)
        else:path(c,WR1);path(c,WR2,True)
        if ang>12:c.close_path()
        paint(c,PINK);c.restore()
    if wl>12:wing(-1,wl)
    if wr>12:wing(1,wr)
    path(c,BODY);paint(c,PINK)
    c.save();path(c,BODY);c.clip();c.translate(face*.45,0);path(c,BELLY);paint(c,CREAM,False);c.restore()
    path(c,BODY);paint(c)
    for s,a in((-1,wl),(1,wr)):
        if a<=12:
            if s<0:c.move_to(258,492);c.line_to(264,540);c.set_source_rgb(*[v/255 for v in PINK]);c.set_line_width(15);c.stroke()
            wing(s,a)
    if wl<=12:c.move_to(256,502);c.curve_to(257,508,259,527,262,540);c.curve_to(265,553,267,568,272,580);paint(c)
    c.translate(face,0)
    for ex,ey in((397.5,401.5),(565.5,403)):
        c.save();c.translate(ex+eye,ey);c.scale(17.5 if lid>.3 else 21,max(20*lid,5));c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(0,0,0);c.fill()
    path(c,"M443 447L475 428.5L508 444.5C496 456 485 461 473 461.5C462 460 453 454 443 447Z");paint(c,BEAK)
    c.translate(-face*.7,0);path(c,"M493 251C496 224 508 197 536 182");paint(c);path(c,"M503 247C519 228 536 214 555 206.5");paint(c,w=11)
    c.restore()
def key(t,*K):
    """key(t,(시각,값),…): 사이를 부드럽게 이음. 같은 값을 두 번 쓰면 그동안 멈춘다"""
    if t<=K[0][0]:return K[0][1]
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<b:
            k=(t-a)/(b-a);return u+(v-u)*k*k*(3-2*k)
    return K[-1][1]
def pop(t,at,amp=.10):
    """말할 때 몸이 한 번 툭 튀는 정도"""
    d=t-at;return 1 if d<0 or d>.5 else 1+amp*math.sin(d*2*math.pi/.25)*(1-d/.5)
def waddle(t,a,b,x0,x1,steps):
    """a~b초에 x0→x1로 뒤뚱뒤뚱. 돌려주는 값은 (x, draw에 넣을 값)"""
    if t<=a:return x0,{}
    if t>=b:return x1,{}
    k=(t-a)/(b-a)*steps;i=int(k);f=k-i;s=1 if i%2 else -1;h=math.sin(f*math.pi)
    return x0+(x1-x0)*(i+f)/steps,dict(rot=7*s*h,**{'stepL' if s>0 else 'stepR':26*h})
def jump(t,a,h,air=.5):
    """웅크림 → 뜀 → 납작 착지. a = 웅크리기 시작"""
    d=t-a
    if d<0 or d>.3+air+.35:return {}
    if d<.3:return dict(sq=key(d,(0,1),(.2,.74),(.3,.74)))
    d-=.3
    if d<air:k=d/air;return dict(up=h*4*k*(1-k),sq=1.08,wl=70,wr=70)
    d-=air;return dict(sq=key(d,(0,.7),(.09,.7),(.2,1.07),(.35,1)))
STEP=12   # 초당 그림 수. 일부러 뚝뚝 끊어야 하찮다
def hold(t):return int(t*STEP+1e-6)/STEP

def demo():
    G=360,520;s,c=new();T=4
    def m1(t):return dict(eye=key(t,(.8,0),(.95,32),(2.8,32),(2.95,0)))
    def m2(t):return dict(face=key(t,(0,-85),(1.6,-85),(1.8,0),(3.5,0),(3.8,-85)))
    def m3(t):return dict(lid=key(t,(1,1),(1.5,.0),(2.1,.0),(2.7,1)))
    def m4(t):return waddle(t,.2,3.4,-50,50,8)
    def m5(t):return jump(t,.8,120)
    def m6(t):q=key(t,(.6,1),(2.0,.42),(3.5,.42),(3.7,1));return dict(sq=q,wide=1+(1-q)*.62,lid=key(t,(.6,1),(2,.35),(3.5,.35),(3.6,1)))
    def m7(t):return dict(wr=key(t,(.7,0),(1.6,105),(3.1,105),(3.4,0)))
    def m8(t):return key(t,(1,0),(2.6,350),(3.9,350)),{}
    def m9(t):return dict(rot=key(t,(1,0),(1.12,5),(1.3,5),(1.6,-90),(4,-90)),sq=1)
    M=[('곁눈질',m1),('한 박자 늦게 돌아보기',m2),('느린 눈 깜빡',m3),('뒤뚱뒤뚱',m4),('폴짝',m5),('납작',m6),('날개만 슥',m7),('가만히 퇴장',m8),('뻣뻣하게 쓰러짐',m9)]
    bg=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(bg);d.text((540,110),'뱁뱁이 동작 시험',font=F(54,'Bold'),fill=(20,20,20),anchor='mm')
    for i,(n,_) in enumerate(M):d.text((G[0]*(i%3)+180,205+G[1]*(i//3)+470),f'{i+1}. {n}',font=F(32),fill=(60,60,60),anchor='mm')
    def frame(t):
        t=hold(t%T);s,c=new()
        for i,(n,f) in enumerate(M):
            r=f(t);dx,p=r if isinstance(r,tuple) else (0,r);X,Y=G[0]*(i%3),205+G[1]*(i//3)
            c.save();c.rectangle(X+4,Y,G[0]-8,430);c.clip();draw(c,X+164+dx+(58 if i==8 else 0),Y+400,scale=.385,**p);c.restore()
        im=bg.copy();a=pil(s);im.paste(a,(0,0),a);return im
    return frame,T*2
def film(frame,sec,out,fps=STEP):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-r',str(max(30,fps)),'-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(round(sec*fps)):p.stdin.write(frame(i/fps).tobytes())
    p.stdin.close();assert p.wait()==0
def stills(frame,T,out,w=300):
    S=Image.new('RGB',((w+8)*len(T),w*16//9),'gray')
    for i,t in enumerate(T):S.paste(frame(t).resize((w,w*16//9),Image.LANCZOS),((w+8)*i,0))
    S.save(out)
if __name__=='__main__':
    f,s=demo();stills(f,(0,1.25,1.7,2.4,3.0),'m.png',380)
    if 'video' in sys.argv:film(f,s,'motions.mp4')
