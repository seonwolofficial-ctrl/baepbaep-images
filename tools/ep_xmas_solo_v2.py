"""v2: 13 pages, a narration line on every page so the story reads without guessing. No new AI art."""
from ep_xmas_solo import *
import ep_xmas_solo as E
P['soul']=A+'emotes/emo_17.png'
N=13
def page(bg,fl,nar,light=True):
    p=Page(bg)
    if fl: p.draw(lambda c:floor(c,fl))
    def f(c):
        c.rectangle(0,0,W,186); c.set_source_rgba(1,1,1,1); c.fill(); c.move_to(0,186); c.line_to(W,186); fs(c)
    p.draw(f); p.text(nar,W/2,94,J(56),gap=1.28); return p
def names(p,y=1245,a=300,b=780): p.tag('INTJ',a,y); p.tag('INTP',b,y)
def ph(p,msg=None):
    def f(c):
        phone(c,690,520,320,620); rr(c,720,1035,176,70,35); fs(c,'#FFFFFF','#B9C0CC',4); rr(c,908,1035,72,70,24); fs(c,'#E4636B',None)
        c.move_to(932,1054); c.line_to(962,1070); c.line_to(932,1086); c.close_path(); fs(c,'#FFFFFF',None)
        if not msg: c.move_to(744,1052); c.line_to(744,1088); fs(c,None,'#5B4B9A',5)
    p.draw(f); p.text('좋아하는 사람',850,588,J(38)); p.text('아직 대화가\n없어요',850,800,J(40),'#8A93A3')
    if msg: p.text(msg,808,1071,J(32))
def q2():
    p=page('#DDEBFA','#C6D9EE','크리스마스 전에 좋아하는 사람한테\n카톡 한 통 보내기로 했다'); ph(p)
    p.put(bird('front'),70,FEET,.8); p.bubble('뭐라고 보내지?',70,270,560,150,(300,600),70); p.save(2)
def q3():
    p=page('#EFE6F7',None,'보낼까 말까 고민하자\n머릿속에서 두 자아가 회의를 시작했다')
    def f(c):
        L=[(190,400,130),(330,320,120),(520,300,125),(720,310,125),(890,400,130),(915,600,125),(820,745,120),(620,780,115),(420,780,115),(230,740,120),(150,580,120)]
        for w,col in ((7,INK),(-1,'#FFFFFF')):
            for x,y,r in L: c.arc(x,y+42,r+w,0,7); c.set_source_rgba(*rgb(col)); c.fill()
        c.rectangle(170,382,740,440); c.set_source_rgba(1,1,1,1); c.fill()
        for x,y,r in ((452,972,20),(428,1010,12)): c.arc(x,y,r,0,7); fs(c,'#FFFFFF')
    p.draw(f); k=.5
    p.put(bird('r',True),130,668,k); p.put(bird('l'),W-130-335,668,k)
    names(p,714,330,750); p.text('계획 세우는 나',330,784,J(48)); p.text('의심 많은 나',750,784,J(48))
    p.put(bird('front'),180,1280,.5); p.text('나',610,1160,J(60)); 
    p.draw(lambda c:(c.move_to(575,1160),c.line_to(530,1160),c.move_to(546,1144),c.line_to(530,1160),c.line_to(546,1176),fs(c,None,INK,7))); p.save(3)
def q4():
    p=page('#DDEBFA','#C6D9EE','먼저 계획 담당 INTJ가\n자신 있게 나섰다'); ph(p,'안녕하세요')
    p.put(bird('front',True),70,FEET,.8); p.tag('INTJ',270,1245)
    p.bubble('인사 쓰고 보내면 끝.\n10분이면 돼.',60,235,760,230,(300,640),72); p.save(4)
def q5():
    p=page('#E4F3EA','#CDE6D6','그런데 의심 담당 INTP가\n끼어들었다')
    p.put(bird('r',True),JL,FEET,K); p.put(bird('l'),PR,FEET,K); names(p)
    p.bubble("'안녕하세요'는 너무 딱딱하고\n'안녕하세요!'는 너무\n신나 보이지 않아?",130,225,910,310,(850,640),68)
    p.bubble('...그러네. 고치자.',50,610,560,130,(205,800),62); p.save(5)
def q6():
    p=page('#E4F3EA','#CDE6D6','10분이면 된다더니\n2시간째 인사말만 고치는 중')
    T=['인사말','인사말_수정','인사말_최종','인사말_진짜최종','인사말_진짜최종_14']
    def f(c):
        rr(c,120,222,840,455,28); fs(c,'#FFFFFF')
        c.rectangle(124,582,832,78); c.set_source_rgba(*rgb('#FFF1A8')); c.fill()
        for i in range(5):
            y=262+i*(75 if i<4 else 0)+(359 if i==4 else 0); y=[270,345,420,495,621][i]
            rr(c,170,y-24,38,48,6); fs(c,'#DCE8F7',INK,4)
        for i in range(3): c.arc(189,540+i*14,4,0,7); c.set_source_rgba(*rgb('#9AA1AD')); c.fill()
    p.draw(f)
    for t,y in zip(T,[270,345,420,495,621]): p.text(t,240,y,J(48),INK if t[-1]=='4' else '#8A93A3',anchor='lm')
    p.put(bird('r',True),JL,FEET,K); p.put(bird('l'),PR,FEET,K); names(p)
    p.bubble('좋아, 14번째로 확정!',50,692,640,96,(205,808),54); p.save(6)
def q7():
    p=page('#F6EBD8','#E6D3B3','인사말을 정하고 나니\n이번엔 답장이 걱정됐다')
    p.put(bird('r',True),JL,FEET,K); p.put(bird('l'),PR,FEET,K); names(p)
    p.bubble("답장이 'ㅎㅎ'로만 오면\n뭐라고 하지?",300,225,740,230,(850,640),68)
    p.bubble('올 만한 답장마다\n할 말을 미리 써 두자.',50,520,700,220,(205,815),64); p.save(7)
def q8():
    p=page('#F6EBD8','#E6D3B3','그래서 예상 답장 9개를 뽑아\n할 말을 전부 준비했다')
    T=['네','넵!','오 ㅋㅋ','ㅎㅎ','누구세요?','지금 바빠요','이모티콘만 옴','전화가 옴','내일 답장 옴']
    for i,t in enumerate(T):
        cx=200+(i%3)*340; cy=310+(i//3)*190; hot=i==3
        def f(c):
            c.save(); c.translate(cx,cy); c.rotate([-.02,.015,-.01,0,-.015,.02,.015,-.02,.01][i]); rr(c,-152,-80,304,160,8); fs(c,'#FFF1A8' if hot else '#FFFFFF',INK,6)
            c.rectangle(-40,-96,80,26); c.set_source_rgba(*rgb('#F3A9A9',.9)); c.fill(); c.restore()
        p.draw(f); p.text(f'예상 답장 {i+1}',cx,cy-36,J(34),'#E4636B' if hot else '#8A7A66'); p.text(t,cx,cy+28,J(54 if len(t)<6 else 44))
    p.put(bird('r',True),40,FEET,K); p.tag('INTJ',320,1245)
    p.bubble("'ㅎㅎ'가 오면\n준비한 4번을 보내.",562,830,488,220,(500,1000),52,side=True); p.save(8)
def q9():
    p=page('#FBE3DC','#F1CFC4','보내기 전에\n성공 확률도 계산해 봤다')
    def f(c):
        rr(c,265,222,550,215,26); fs(c,'#FFFFFF')
        rr(c,310,352,460,46,23); fs(c,'#F1E9E6',INK,5); c.save(); rr(c,310,352,460,46,23); c.clip(); c.rectangle(310,352,115,46); c.set_source_rgba(*rgb('#E4636B')); c.fill(); c.restore(); rr(c,310,352,460,46,23); fs(c,None,INK,5)
    p.draw(f); p.text('성공 확률 25%',540,288,J(64),'#E0454F')
    pair(p); names(p)
    p.bubble('네 번 중 세 번은 망해.',420,470,620,125,(850,760),56); p.bubble('그럴 리 없어. 다시 계산해.',40,625,680,125,(205,800),54); p.save(9)
def q10():
    p=page('#6A5890',None,'계산이 마음에 안 들어서\n결국 타로까지 봤다')
    def f(c):
        c.rectangle(0,190,W,H); c.clip()
        for x in (160,920):
            g=C.RadialGradient(x,1090,10,x,1090,620); g.add_color_stop_rgba(0,1,.84,.5,.6); g.add_color_stop_rgba(1,1,.84,.5,0); c.set_source(g); c.paint()
    p.draw(f); pair(p,feet=1040); names(p,1070)
    def g(c):
        rr(c,60,1108,960,160,40); fs(c,'#8E3F5E')
        for i in range(3):
            c.save(); c.translate(540+(i-1)*150,1190); c.scale(.78,.78); c.rotate((i-1)*.07); rr(c,-52,-82,104,164,12); fs(c,'#FFF6DC',INK,6); rr(c,-40,-70,80,140,8); fs(c,None,'#C9A14A',4)
            if i==0:
                c.arc(0,0,24,0,7); c.set_source_rgba(*rgb('#F2C14E')); c.fill()
                for a in range(8): c.move_to(30*math.cos(a*.785),30*math.sin(a*.785)); c.line_to(36*math.cos(a*.785),36*math.sin(a*.785))
                fs(c,None,'#F2C14E',5)
            if i==1: c.move_to(0,28); c.curve_to(-52,-8,-22,-42,0,-14); c.curve_to(22,-42,52,-8,0,28); fs(c,'#E4636B',None)
            if i==2: c.arc(0,0,28,.6,5.7); c.curve_to(2,-14,2,14,23,16); fs(c,'#8FA8DD',None)
            c.restore()
        for x in (160,920):
            rr(c,x-24,1110,48,100,8); fs(c,'#FFF6E8',INK,6); c.move_to(x,1050); c.curve_to(x+32,1086,x+16,1102,x,1102); c.curve_to(x-16,1102,x-32,1086,x,1050); fs(c,'#FFC84A',INK,5)
    p.draw(g); p.bubble('우리 논리적인 사람\n아니었어?',400,215,640,200,(850,600),66); p.bubble('...데이터가 부족해서.',40,440,640,120,(205,625),60); p.save(10,False)
def q11():
    p=page('#D9DDE6','#C3C9D6','드디어 보내려고 했는데\n어느새 밤 9시가 넘었다')
    def f(c):
        rr(c,330,215,420,190,30); fs(c,'#2E2E38')
    p.draw(f); p.text('밤',540,247,J(36),'#FFFFFF'); p.text('9:01',540,328,J(126),'#FF6B6B')
    p.put(bird('shock',True),16,FEET,K); p.put(bird('shock'),574,FEET,K); p.tag('INTJ',245,1245); p.tag('INTP',803,1245)
    p.bubble('이 시간에 보내면 실례야.',40,430,690,120,(200,740),60); p.bubble('그럼 내일 보내자.',500,585,540,120,(850,760),60); p.save(11)
def q12():
    p=page('#E3E6EC','#CBD0DA','그렇게 오늘 하루가 끝났다')
    p.draw(lambda c:(rr(c,110,235,860,420,34),fs(c,'#FFFFFF'),c.move_to(170,470),c.line_to(910,470),fs(c,None,'#D5D9E2',5)))
    for t,v,y in (('고친 인사말','14개',305),('준비한 답장','9개',400)): p.text(t,180,y,J(62),anchor='lm'); p.text(v,900,y,J(62),anchor='rm')
    p.text('보낸 카톡',180,565,J(80),'#E0454F',anchor='lm'); p.text('0개',900,565,J(120),'#E0454F',anchor='rm')
    p.put(bird('soul'),300,1245,.7); p.save(12)
def q13():
    p=Page('#FFE9A8')
    def f(c):
        import random; r=random.Random(9)
        for i in range(46):
            x,y=r.uniform(10,W-10),r.uniform(20,1000); c.save(); c.translate(x,y); c.rotate(r.uniform(0,3)); c.rectangle(-11,-6,22,12); fs(c,['#E4636B','#7FB2E5','#6FBF8B','#FFFFFF'][i%4],None); c.restore()
        rr(c,70,50,940,300,34); fs(c,'#FFFFFF')
        c.rectangle(50,1035,980,240); fs(c,'#F2C14E'); c.rectangle(30,1010,1020,48); fs(c,'#FFD97A')
    p.draw(f); p.text('크리스마스에 솔로일 확률 높은 MBTI',540,118,J(50)); p.text('INTJ, INTP',540,245,J(130),'#E0454F')
    p.put(bird('front',True),70,1024,K); p.put(bird('front'),570,1024,K)
    p.text('공동 1위',500,1152,J(88)); p.tag('INTJ',232,1150); p.tag('INTP',762,1150)
    p.bubble('내일은 진짜 보낸다.\n ',150,385,780,200,(265,622),68,tip2=(765,622)); p.text('(어제도 그랬음)',540,538,J(46),'#6B6459'); p.save(13)
if __name__=='__main__':
    for q in (p1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13): q()
    for k,(a,b) in enumerate(((1,7),(7,14))):
        s=Image.new('RGB',(1620,1350) if k==0 else (2160,1350),'white')
        for j,i in enumerate(range(a,b)):
            c=3 if k==0 else 4; s.paste(Image.open(f'{OUT}/{i:02d}.jpg').resize((540,675),Image.LANCZOS),((j%c)*540,(j//c)*675))
        s.save(f'/tmp/v{k}.jpg',quality=92)
