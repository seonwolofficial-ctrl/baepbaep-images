"""크리스마스에 솔로일 확률 높은 MBTI: 8-page carousel. No new AI art: official poses + code props."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as C, numpy as np
from PIL import Image, ImageDraw, ImageFont
from cutout import cutout
ROOT=os.path.join(os.path.dirname(__file__),'..'); OUT=sys.argv[1] if len(sys.argv)>1 else 'out'
FD='/home/claude/fonts/'; W,H=1080,1350; INK='#1b1a1a'
J=lambda s:ImageFont.truetype(FD+'Jua-Regular.ttf',s)
G=lambda s:ImageFont.truetype(FD+'Gaegu-Bold.ttf',s)
A=ROOT+'/assets/'
P={'front':A+'base_v1.png','r':A+'turnaround/dir_front34_right.png','l':A+'turnaround/dir_front34_left.png','shock':A+'emotes/emo_06.png','back':A+'turnaround/dir_back.png'}
def rgb(h,a=1): h=h.lstrip('#'); return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))+(a,)
def layer(w=W,h=H): s=C.ImageSurface(C.FORMAT_ARGB32,w,h); return s,C.Context(s)
def pil(s):
    a=np.ndarray((s.get_height(),s.get_width(),4),np.uint8,bytes(s.get_data())).copy()
    al=a[...,3:].astype(np.float32); a[...,:3]=np.where(al>0,np.minimum(255,a[...,:3]*255.0/np.maximum(al,1)),0)
    return Image.fromarray(a[...,[2,1,0,3]],'RGBA')
def rr(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2)
    c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def fs(c,fill=None,line=INK,lw=7):
    if fill: c.set_source_rgba(*rgb(fill)); c.fill_preserve()
    if line: c.set_source_rgba(*rgb(line)); c.set_line_width(lw); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke()
    c.new_path()
# eye centres (cutout px) and lens radii; the far lens is narrower in the 3/4 view
EYE={'front':((181,226,54,54),(350,226,54,54)),'r':((460,236,50,52),(589,225,40,50)),'shock':((259,294,65,65),(426,294,65,65))}
def bird(name,glasses=False):
    b=cutout(P[name])
    if glasses:
        s,c=layer(*b.size); (x1,y1,a1,b1),(x2,y2,a2,b2)=EYE[name]
        for x,y,a,bb in EYE[name]:
            c.save(); c.translate(x,y); c.scale(a,bb); c.arc(0,0,1,0,7); c.restore()
            c.set_source_rgba(*rgb(INK)); c.set_line_width(11); c.stroke()
            c.set_source_rgba(1,1,1,.85); c.set_line_width(7); c.set_line_cap(C.LINE_CAP_ROUND)
            c.save(); c.translate(x,y); c.scale(a*.68,bb*.68); c.arc(0,0,1,3.5,4.2); c.restore(); c.stroke()
        c.set_source_rgba(*rgb(INK)); c.set_line_width(11)
        c.move_to(x1+a1,y1-8); c.curve_to(x1+a1+8,y1-24,x2-a2-8,y2-24,x2-a2,y2-8); c.stroke()
        b.alpha_composite(pil(s))
    return b
class Page:
    def __init__(s,bg): s.im=Image.new('RGBA',(W,H),bg); s.boxes=[]
    def draw(s,fn): f,c=layer(); fn(c); s.im.alpha_composite(pil(f))
    def put(s,b,x,feet,k):
        b=b.resize((round(b.width*k),round(b.height*k)),Image.LANCZOS)
        full=Image.new('RGBA',(W,H)); full.paste(b,(round(x),round(feet-b.height))); s.im.alpha_composite(full)
    def text(s,t,cx,cy,font,fill=INK,anchor='mm',gap=1.2,stroke=0,sf=None):
        d=ImageDraw.Draw(s.im); L=t.split('\n'); lh=font.size*gap
        for i,l in enumerate(L):
            p=(cx,cy+(i-(len(L)-1)/2)*lh); d.text(p,l,font=font,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=sf)
            bb=d.textbbox(p,l,font=font,anchor=anchor,stroke_width=stroke); s.boxes.append((l,[round(v) for v in bb]))
            assert bb[0]>=24 and bb[2]<=W-24 and bb[1]>=24 and bb[3]<=H-24,(l,bb)
    def bubble(s,t,x,y,w,h,tip,size=60,fill='#FFFFFF',side=False,tip2=None):
        def f(c):
            rr(c,x,y,w,h,44); fs(c,fill)
            for t in (tip,tip2):
                if not t: continue
                if side: A_,B_,t=(x,y+h*.62),(x,y+h*.62+44),(x-62,y+h*.62+40)
                else:
                    bx=min(max(t[0],x+70),x+w-70); A_,B_=(bx-24,y+h),(bx+24,y+h); t=(bx+max(-25,min(25,t[0]-bx)),min(t[1],y+h+72))
                ox,oy=(5,0) if side else (0,-5)
                c.move_to(A_[0]+ox,A_[1]+oy); c.line_to(*A_); c.line_to(*t); c.line_to(*B_); c.line_to(B_[0]+ox,B_[1]+oy); c.close_path(); c.set_source_rgba(*rgb(fill)); c.fill()
                c.move_to(*A_); c.line_to(*t); c.line_to(*B_); fs(c,None)
        s.draw(f); s.text(t,x+w/2,y+h/2,J(size))
        for l,b in s.boxes[-len(t.split('\n')):]: assert b[0]>=x+22 and b[2]<=x+w-22 and b[1]>=y+14 and b[3]<=y+h-10,(l,b)
    def tag(s,t,cx,cy):
        col={'INTJ':'#5B4B9A','INTP':'#1E7F78'}[t]
        s.draw(lambda c:(rr(c,cx-72,cy-27,144,54,27),fs(c,col,None))); s.text(t,cx,cy+1,J(38),'#FFFFFF')
    def save(s,n,light=True):
        ink=(40,38,35,130) if light else (255,255,255,170)
        l=Image.new('RGBA',(W,H)); ImageDraw.Draw(l).text((32,1318),'@baepbaep_official',font=G(32),fill=ink,anchor='ls')
        s.im.alpha_composite(l); s.im.convert('RGB').save(f'{OUT}/{n:02d}.jpg',quality=95,subsampling=0)
        print(n,s.boxes)
def floor(c,col,y=1120): c.set_source_rgba(*rgb(col)); c.rectangle(0,y,W,H-y); c.fill()
def phone(c,x,y,w,h):
    rr(c,x,y,w,h,42); fs(c,'#33333B'); rr(c,x+16,y+16,w-32,h-32,28); fs(c,'#F6F8FC',None)
    c.save(); rr(c,x+16,y+16,w-32,h-32,28); c.clip(); c.rectangle(x,y,w,100); c.set_source_rgba(*rgb('#F7C6CF')); c.fill(); c.restore()
K=.66; JL,PR=22,W-22-round(669*.66); FEET=1205
def pair(p,jn='r',pn='l',feet=FEET):
    p.put(bird(jn,True),JL if jn=='r' else 20,feet,K); p.put(bird(pn),PR if pn=='l' else 570,feet,K)
def p1():
    p=Page('#2C4470')
    def f(c):
        import random; r=random.Random(4)
        for _ in range(110):
            x,y,q=r.uniform(0,W),r.uniform(0,900),r.uniform(3,8)
            if 60<y<560 and 60<x<1020: continue
            c.arc(x,y,q,0,7); c.set_source_rgba(1,1,1,.7); c.fill()
        c.move_to(0,850); c.curve_to(300,790,700,800,W,860); c.line_to(W,H); c.line_to(0,H); c.close_path(); fs(c,'#F4F8FD',None)
        cx=770; c.rectangle(cx-32,1010,64,90); fs(c,'#8A5A3A')
        for top,bot,hw in ((790,1020,235),(690,900,190),(600,770,140)):
            c.move_to(cx,top); c.curve_to(cx+hw*.4,bot-90,cx+hw*.7,bot-40,cx+hw,bot); c.curve_to(cx+hw*.4,bot+28,cx-hw*.4,bot+28,cx-hw,bot); c.curve_to(cx-hw*.7,bot-40,cx-hw*.4,bot-90,cx,top); fs(c,'#3F8F63')
        for i,(x,y) in enumerate([(-60,740),(45,725),(-105,865),(0,845),(110,870),(-150,985),(-45,960),(65,985),(165,985)]):
            c.arc(cx+x,y,17,0,7); fs(c,['#F2C14E','#E4636B','#FFFFFF'][i%3],INK,5)
        for i in range(10):
            a=-math.pi/2+i*math.pi/5; q=48 if i%2==0 else 21; (c.move_to if i==0 else c.line_to)(cx+q*math.cos(a),592+q*math.sin(a))
        c.close_path(); fs(c,'#FFD65A')
    p.draw(f); p.put(bird('back'),130,1265,.7)
    p.text('크리스마스에',W/2,125,J(104),'#FFFFFF'); p.text('솔로일 확률 높은',W/2,250,J(118),'#FFFFFF'); p.text('MBTI',W/2,395,J(160),'#FFD65A')
    p.text('※',88,520,ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',38),'#FFFFFF'); p.text('작가 조사, 표본 1명',118,522,J(44),'#FFFFFF',anchor='lm'); p.save(1)
def p2():
    p=Page('#DDEBFA'); p.draw(lambda c:floor(c,'#C6D9EE'))
    def f(c):
        phone(c,690,520,320,620); rr(c,720,1035,176,70,35); fs(c,'#FFFFFF','#B9C0CC',4); rr(c,908,1035,72,70,24); fs(c,'#E4636B',None)
        c.move_to(932,1054); c.line_to(962,1070); c.line_to(932,1086); c.close_path(); fs(c,'#FFFFFF',None)
        c.move_to(744,1052); c.line_to(744,1088); fs(c,None,'#5B4B9A',5)
    p.draw(f); p.text('좋아하는 사람',850,588,J(38)); p.text('아직 대화가\n없어요',850,800,G(44),'#8A93A3')
    p.put(bird('front',True),70,FEET,.8); p.tag('INTJ',270,1245)
    p.bubble('좋아하는 사람에게\n카톡 한 통.\n10분이면 끝나.',70,80,700,330,(300,640),72); p.save(2)
def p3():
    p=Page('#E4F3EA'); p.draw(lambda c:floor(c,'#CDE6D6'))
    def f(c):
        rr(c,90,70,900,400,30); fs(c,'#FFFFFF'); c.save(); rr(c,94,74,892,392,27); c.clip(); c.rectangle(90,70,900,96); c.set_source_rgba(*rgb('#F7C6CF')); c.fill(); c.restore()
        c.move_to(90,166); c.line_to(990,166); fs(c)
        for i,q in enumerate(['#E4636B','#F2C14E','#3F8F63']): c.arc(905-0+i*28-28,118,9,0,7); fs(c,q,None)
    p.draw(f); p.text('문구_최종_진짜최종_14',130,120,J(50),anchor='lm')
    p.text('안녕하세요',150,252,J(68),'#9AA1AD',anchor='lm'); p.text('안녕하세요!',150,372,J(68),anchor='lm')
    def g(c):
        b=p.boxes[-2][1]; c.move_to(b[0]-8,254); c.line_to(b[2]+8,254); fs(c,None,'#E4636B',8)
        b=p.boxes[-1][1]; c.move_to(b[2]+20,336); c.line_to(b[2]+20,408); fs(c,None,'#5B4B9A',7)
    p.draw(g); p.put(bird('front',True),50,FEET,K); p.put(bird('l'),690,FEET,K)
    p.tag('INTJ',215,1245); p.tag('INTP',860,1245)
    p.bubble("근데 '안녕하세요'랑 '안녕하세요!'는\n느낌이 다르지 않아?",50,520,980,210,(850,800),56); p.save(3)
def p4():
    p=Page('#F6EBD8'); p.draw(lambda c:floor(c,'#E6D3B3',1150))
    T=['네','넵!','오 ㅋㅋ','ㅎㅎ','누구세요?','지금 바빠요','이모티콘 하나','갑자기 전화','답장이 내일 옴']
    for i,t in enumerate(T):
        cx=200+(i%3)*340; cy=165+(i//3)*225; hot=i==3
        def f(c):
            c.save(); c.translate(cx,cy); c.rotate([-.03,.02,-.015,.0,-.02,.03,.02,-.025,.015][i]); rr(c,-150,-95,300,190,8); fs(c,'#FFF1A8' if hot else '#FFFFFF',INK,6)
            c.rectangle(-42,-112,84,30); c.set_source_rgba(*rgb('#F3A9A9',.9)); c.fill(); c.restore()
        p.draw(f); p.text(f'답지 {i+1}번',cx,cy-42,J(38),'#E4636B' if hot else '#8A7A66'); p.text(t,cx,cy+32,J(58 if len(t)<6 else 46))
    p.put(bird('r',True),40,FEET,K); p.tag('INTJ',300,1245)
    p.bubble("답장이 'ㅎㅎ'면\n4번 답지로.",560,790,470,220,(500,1000),62,side=True); p.save(4)
def p5():
    p=Page('#FBE3DC'); p.draw(lambda c:floor(c,'#F1CFC4'))
    def f(c):
        rr(c,130,60,820,390,26); fs(c,'#FFFFFF'); c.move_to(200,110); c.line_to(200,385); c.line_to(880,385); fs(c)
        for i,h in enumerate([60,120,95,170,140,215,65]): c.rectangle(240+i*88,382-h,54,h); fs(c,'#E4636B' if i==6 else '#A9C9EC',INK,5)
        pts=[(267,300),(355,240),(443,262),(531,185),(619,215),(707,140),(795,292)]
        c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; fs(c,None,'#5B4B9A',8)
        c.save(); c.translate(540,1205); c.scale(.76,.76); c.translate(-540,-1203); x,y=462,985; rr(c,x,y,156,218,18); fs(c,'#4A4F5C'); rr(c,x+16,y+16,124,58,8); fs(c,'#D6EFC7',None)
        for a in range(3):
            for b in range(3): rr(c,x+18+b*43,y+90+a*39,34,28,7); fs(c,'#F2C14E' if b==2 else '#FFFFFF',None)
        c.restore()
    p.draw(f); p.text('25%',540,1074,J(32)); pair(p); p.tag('INTJ',300,1245); p.tag('INTP',780,1245)
    p.bubble('성공 확률 25%.',500,468,530,130,(850,815),64); p.bubble('소수점까지 다시.',50,614,560,130,(205,800),64); p.save(5)
def p6():
    p=Page('#6A5890')
    def f(c):
        for x in (160,920):
            g=C.RadialGradient(x,1090,10,x,1090,620); g.add_color_stop_rgba(0,1,.84,.5,.6); g.add_color_stop_rgba(1,1,.84,.5,0); c.set_source(g); c.paint()
    p.draw(f); pair(p,feet=1040); p.tag('INTJ',300,1070); p.tag('INTP',780,1070)
    def g(c):
        rr(c,60,1108,960,160,40); fs(c,'#8E3F5E')
        for i in range(3):
            x=540+(i-1)*150; c.save(); c.translate(x,1190); c.scale(.78,.78); c.rotate((i-1)*.07); rr(c,-52,-82,104,164,12); fs(c,'#FFF6DC',INK,6); rr(c,-40,-70,80,140,8); fs(c,None,'#C9A14A',4)
            if i==0: c.arc(0,0,24,0,7); c.set_source_rgba(*rgb('#F2C14E')); c.fill(); [ (c.move_to(30*math.cos(a*.785),30*math.sin(a*.785)),c.line_to(36*math.cos(a*.785),36*math.sin(a*.785))) for a in range(8)]; fs(c,None,'#F2C14E',5)
            if i==1: c.move_to(0,28); c.curve_to(-52,-8,-22,-42,0,-14); c.curve_to(22,-42,52,-8,0,28); fs(c,'#E4636B',None)
            if i==2: c.arc(0,0,28,.6,5.7); c.curve_to(2,-14,2,14,23,16); fs(c,'#8FA8DD',None)
            c.restore()
        for x in (160,920):
            rr(c,x-24,1110,48,100,8); fs(c,'#FFF6E8',INK,6); c.move_to(x,1050); c.curve_to(x+32,1086,x+16,1102,x,1102); c.curve_to(x-16,1102,x-32,1086,x,1050); fs(c,'#FFC84A',INK,5)
    p.draw(g); p.bubble('우리 논리형\n아니었어?',480,80,550,230,(840,640),76); p.bubble('...데이터가 부족해서.',50,390,680,150,(250,640),66); p.save(6,False)
def p7():
    p=Page('#D9DDE6'); p.draw(lambda c:floor(c,'#C3C9D6'))
    def f(c):
        rr(c,90,70,330,220,30); fs(c,'#FFFFFF'); rr(c,610,50,380,260,30); fs(c,'#2E2E38')
        c.move_to(455,180); c.line_to(570,180); c.move_to(535,145); c.line_to(572,180); c.line_to(535,215); fs(c,None,INK,12)
    p.draw(f); p.text('밤',255,112,J(38),'#8A93A3'); p.text('8:55',255,200,J(116),'#8A93A3'); p.text('밤',800,100,J(42),'#FFFFFF'); p.text('9:01',800,205,J(146),'#FF6B6B')
    p.put(bird('shock',True),16,FEET,K); p.put(bird('shock'),574,FEET,K); p.tag('INTJ',245,1245); p.tag('INTP',803,1245)
    p.bubble('9시 넘으면 실례래.',50,360,640,140,(245,740),68); p.bubble('그럼 내일.',640,540,390,140,(850,745),68); p.save(7)
def p8():
    p=Page('#FFE9A8')
    def f(c):
        import random; r=random.Random(9)
        for i in range(46):
            x,y=r.uniform(10,W-10),r.uniform(20,1000); c.save(); c.translate(x,y); c.rotate(r.uniform(0,3)); c.rectangle(-11,-6,22,12); fs(c,['#E4636B','#7FB2E5','#6FBF8B','#FFFFFF'][i%4],None); c.restore()
        rr(c,110,56,860,316,34); fs(c,'#FFFFFF')
        c.rectangle(50,1035,980,240); fs(c,'#F2C14E'); c.rectangle(30,1010,1020,48); fs(c,'#FFD97A')
    p.draw(f); p.text('문구 14개, 답지 9개',540,135,J(68)); p.text('전송 0건',540,270,J(130),'#E0454F')
    p.put(bird('front',True),70,1024,K); p.put(bird('front'),570,1024,K)
    p.text('공동 1위',500,1152,J(88)); p.tag('INTJ',232,1150); p.tag('INTP',732+30,1150)
    p.bubble('내일은 진짜 보낸다.\n ',150,392,780,196,(265,622),66,tip2=(765,622))
    p.text('(어제도 그랬음)',540,540,G(54),'#6B6459'); p.save(8)
if __name__=='__main__':
    for q in (p1,p2,p3,p4,p5,p6,p7,p8): q()
    s=Image.new('RGB',(2160,1350))
    for i in range(8): s.paste(Image.open(f'{OUT}/{i+1:02d}.jpg').resize((540,675),Image.LANCZOS),((i%4)*540,(i//4)*675))
    s.save(OUT+'/sheet.jpg',quality=92)
