"""v3: the author's real day, 20 pages. '나' uses approved expressions, INTJ/INTP argue in the head. No new AI art."""
from ep_xmas_solo_v2 import *
for n in (10,11,14,18,21,24): P[f'e{n}']=A+f'emotes/emo_{n:02d}.png'
S=.74
def me(p,name,x,feet=FEET,k=S,tx=None,ty=1245):
    b=bird(name); p.put(b,x,feet,k); tx=tx or x+b.width*k*.42
    p.draw(lambda c:(rr(c,tx-50,ty-27,100,54,27),fs(c,'#C8506A',None))); p.text('나',tx,ty+1,J(38),'#FFFFFF')
def duo(p): p.put(bird('r',True),JL,FEET,K); p.put(bird('l'),PR,FEET,K); names(p)
def ai(c,x,y,w,h,col):
    c.move_to(x+w/2,y); c.line_to(x+w/2,y-26); fs(c,None,INK,6); c.arc(x+w/2,y-32,11,0,7); fs(c,'#FFD65A',INK,5)
    rr(c,x,y,w,h,30); fs(c,col); 
    for q in (.33,.67): c.arc(x+w*q,y+h*.42,9,0,7); fs(c,INK,None)
    c.move_to(x+w*.4,y+h*.68); c.line_to(x+w*.6,y+h*.68); fs(c,None,INK,6)
def r2():
    p=page('#FCE4EA','#F3CDD7','크리스마스가 사흘 앞으로 다가오니\n생각나는 사람이 있었다')
    p.bubble('인사 카톡 한 통만\n보내 볼까...?',210,270,660,240,(500,700),76); me(p,'e21',290,k=.8); p.save(2)
def r3():
    q3(); 
def r4():
    p=page('#DDEBFA','#C6D9EE','계획 담당 INTJ는 상황을 보고서로 써서\nAI 셋한테 물어봤다')
    def f(c):
        rr(c,60,250,330,420,14); fs(c,'#FFFFFF')
        for i in range(7):
            y=352+i*42; c.arc(98,y,7,0,7); fs(c,'#5B4B9A',None); c.move_to(122,y); c.line_to([340,300,350,280,330,310,250][i],y); fs(c,None,'#C3CAD6',10)
        for i,col in enumerate(('#CDE6D6','#F7DDB5','#E3D7F3')): ai(c,480,302+i*150,130,84,col)
    p.draw(f); p.text('상황 보고서',225,300,J(46))
    for i in range(3):
        y=290+i*150
        p.draw(lambda c:(rr(c,680,y+6,330,88,30),fs(c,'#FFFFFF'),c.move_to(682,y+34),c.line_to(642,y+52),c.line_to(682,y+68),c.set_source_rgba(1,1,1,1),c.fill(),c.move_to(680,y+34),c.line_to(642,y+52),c.line_to(680,y+68),fs(c)))
        p.text('보내세요.',845,y+50,J(54))
    p.put(bird('front',True),60,FEET,.7); p.tag('INTJ',235,1245)
    p.bubble('셋 다 보내라네.\n그럼 보내면 되겠다.',530,850,510,210,(500,1000),52,side=True); p.save(4)
def r5():
    p=page('#E4F3EA','#CDE6D6','그런데 의심 담당 INTP가\n고개를 저었다')
    duo(p); p.bubble('많이 친한 사이도 아닌데\n그렇게 살갑게 말 걸어도 돼?',150,225,890,220,(850,600),64)
    p.bubble('내가 받는 쪽이면\n싫을 것 같은데...',420,535,620,210,(850,802),62); p.save(5)
def r6():
    p=page('#DADDE6','#C3C9D6','그 말을 듣고 나니\n일이 하나도 손에 안 잡혔다')
    def f(c):
        rr(c,620,820,330,225,16); fs(c,'#4A4F5C'); rr(c,640,840,290,185,6); fs(c,'#F6F8FC',None)
        c.move_to(560,1100); c.line_to(1010,1100); c.line_to(950,1045); c.line_to(620,1045); c.close_path(); fs(c,'#B9C0CC')
        c.move_to(670,880); c.line_to(670,915); fs(c,None,'#5B4B9A',6)
    p.draw(f); p.bubble('고통스럽다...',150,400,560,170,(330,800),84); me(p,'e10',40,1190,.8,tx=320); p.save(6)
def r7():
    p=page('#FFF0D6','#EBD3A8','바람이나 쐴 겸 카페에 가기로 했다\n모자를 쓸지 말지 한참 고민하고')
    def f(c):
        c.rectangle(50,600,430,545); fs(c,'#F6DDBB'); c.rectangle(290,790,145,355); fs(c,'#8A5A3A'); c.arc(412,975,9,0,7); fs(c,'#FFD65A',INK,4)
        c.rectangle(95,800,155,170); fs(c,'#CFE7F5'); c.move_to(172,800); c.line_to(172,970); fs(c,None,INK,5)
        for i in range(6):
            x=30+i*78.5; c.move_to(x,660); c.line_to(x+78.5,660); c.line_to(x+78.5,730); c.arc(x+39.25,730,39.25,0,math.pi); c.close_path(); fs(c,'#E4636B' if i%2==0 else '#FFFFFF',INK,6)
        rr(c,130,520,270,100,18); fs(c,'#FFFFFF')
    p.draw(f); p.text('카페',265,571,J(60)); p.bubble('혹시 몰라,\n운명은.',520,290,480,250,(790,760),84); me(p,'e11',560,k=.72); p.save(7)
def r8():
    p=page('#E4F3EA','#CDE6D6','다녀와서도 생각은 그대로였다\nAI가 화제를 돌려도 소용없었다')
    p.draw(lambda c:(ai(c,70,850,270,215,'#CDE6D6'),c.rectangle(185,1065,40,50),fs(c,'#B9C0CC'),rr(c,120,1115,170,34,12),fs(c,'#B9C0CC')))
    p.bubble('이제 다른 얘기를\n해 볼까요?',50,240,600,220,(205,800),64); p.bubble('아니야.\n나는 이게 중요해.',440,482,600,205,(790,732),66); me(p,'e14',590,k=.78,tx=790); p.save(8)
def candle(p):
    def g(c):
        rr(c,60,1108,960,160,40); fs(c,'#8E3F5E')
        for i in range(3):
            c.save(); c.translate(540+(i-1)*150,1190); c.scale(.78,.78); c.rotate((i-1)*.07); rr(c,-52,-82,104,164,12); fs(c,'#5B4B9A',INK,6); rr(c,-38,-68,76,136,8); fs(c,None,'#F2C14E',5)
            for j in range(10):
                a=-math.pi/2+j*math.pi/5; q=24 if j%2==0 else 10; (c.move_to if j==0 else c.line_to)(q*math.cos(a),q*math.sin(a))
            c.close_path(); fs(c,'#F2C14E',None); c.restore()
        for x in (160,920):
            rr(c,x-24,1110,48,100,8); fs(c,'#FFF6E8',INK,6); c.move_to(x,1050); c.curve_to(x+32,1086,x+16,1102,x,1102); c.curve_to(x-16,1102,x-32,1086,x,1050); fs(c,'#FFC84A',INK,5)
    p.draw(g)
def glow(p):
    def f(c):
        c.rectangle(0,190,W,H); c.clip()
        for x in (160,920):
            g=C.RadialGradient(x,1090,10,x,1090,620); g.add_color_stop_rgba(0,1,.84,.5,.6); g.add_color_stop_rgba(1,1,.84,.5,0); c.set_source(g); c.paint()
    p.draw(f)
def r9():
    p=page('#6A5890',None,'AI로도 답이 안 나오자\n이번엔 타로를 펼쳤다'); glow(p); pair(p,feet=1040); names(p,1070); candle(p)
    p.bubble('AI의 힘, 우주의 힘을\n총동원해서 예측해 줘!',40,215,740,220,(205,560),66); p.bubble('우리 논리형 아니었어?',400,480,640,120,(850,625),56); p.save(9,False)
def r10():
    p=page('#6A5890',None,'그런데 타로가\n너무 정확했다'); glow(p)
    for x,t,s in ((60,'첫 번째 타로','혼자 추측하며\n매달리지\n마세요'),(560,'두 번째 타로','매력은 있는데\n망설이는 게\n문제예요')):
        p.draw(lambda c:(rr(c,x,240,460,440,28),fs(c,'#FFF6DC'),rr(c,x+20,260,420,400,18),fs(c,None,'#C9A14A',5)))
        p.text(t,x+230,325,J(46),'#8E3F5E'); p.text(s,x+230,505,J(60),gap=1.3)
    me(p,'soul',330,1225,.62,tx=500,ty=1262); p.save(10,False)
def r11():
    p=page('#FFE9A8','#F5D583','마지막으로 사주를 봤더니\n이성운이 바로 오늘이라고 했다')
    p.bubble('오늘이 이성 찬스구나!',130,300,820,170,(520,600),76); me(p,'e24',240,1215,.8,tx=535); p.save(11)
def r12():
    p=page('#DDEBFA','#C6D9EE','용기를 얻고 저녁 7시,\n드디어 문구를 쓰기 시작했다')
    duo(p); p.bubble("'ㅎㅎ'는 붙여야 하나?",40,240,690,150,(205,500),66); p.bubble('이거 거의\n고백 아니야?',560,450,480,220,(850,760),68); p.save(12)
def r13():
    p=page('#DDEBFA','#C6D9EE','썼다 지웠다를 반복하다가\n처음 쓴 문구로 돌아왔다')
    def f(c):
        rr(c,120,222,840,330,28); fs(c,'#FFFFFF'); c.rectangle(124,455,832,78); c.set_source_rgba(*rgb('#FFF1A8')); c.fill()
    p.draw(f)
    for i,(t,y) in enumerate((('안녕하세요 ㅎㅎ',270),('안녕하세요',342),('안녕하세요!',414),('안녕하세요 ㅎㅎ',494))):
        p.text(t,180,y,J(52),INK if i==3 else '#9AA1AD',anchor='lm'); b=p.boxes[-1][1]
        if i<3: p.draw(lambda c:(c.move_to(b[0]-8,y),c.line_to(b[2]+8,y),fs(c,None,'#E4636B',7)))
        else: p.text('(처음이랑 같음)',900,y,J(40),'#8A7A46',anchor='rm')
    duo(p); p.bubble('이렇게 보내면\n500% 좋아하는 거잖아.',400,575,640,185,(850,815),54); p.save(13)
def r14():
    p=page('#F6EBD8','#E6D3B3','문구를 정하고 나니 답장이 무서워서\n답장별로 할 말을 미리 써 봤다')
    T=['좋아요','왜요?','나중에요','부담스러워요','읽씹']
    for i,t in enumerate(T):
        cx,cy=((200+i*340,325) if i<3 else (370+(i-3)*340,535)); hot=i==3
        def f(c):
            c.save(); c.translate(cx,cy); c.rotate([-.02,.015,-.01,.01,-.015][i]); rr(c,-155,-88,310,176,8); fs(c,'#FFF1A8' if hot else '#FFFFFF',INK,6)
            c.rectangle(-40,-104,80,28); c.set_source_rgba(*rgb('#F3A9A9',.9)); c.fill(); c.restore()
        p.draw(f); p.text(f'예상 답장 {i+1}번',cx,cy-40,J(36),'#E4636B' if hot else '#8A7A66'); p.text(t,cx,cy+28,J(48 if i==3 else 60))
    duo(p); p.bubble('왠지 4번일 것 같은데.',420,655,620,115,(850,812),58); p.save(14)
def r15():
    p=page('#F6EBD8','#E6D3B3','심지어 잘됐을 때 걱정까지\n미리 했다')
    duo(p); p.bubble('약속 잡히면 그날까지\n계속 연락해야 하나?',40,230,740,220,(205,560),68); p.bubble('아직 첫 카톡도\n안 보냈는데?',480,520,560,215,(850,810),68); p.save(15)
def r16():
    p=page('#D9DDE6','#C3C9D6','그러는 사이 보내기로 한\n8시 40분이 지나가고 있었다')
    for i,(t,s) in enumerate((('8:46','46분임...'),('8:51','51분.'),('8:55','9시 넘으면 절대 안 돼?'))):
        y=225+i*165
        p.draw(lambda c:(rr(c,60,y,290,135,26),fs(c,['#FFFFFF','#FFE3B0','#F7B0A8'][i]))); p.text(t,205,y+70,J(88))
        p.draw(lambda c:(rr(c,410,y+12,620,111,36),fs(c,'#FFFFFF'),c.move_to(412,y+48),c.line_to(372,y+67),c.line_to(412,y+86),c.set_source_rgba(1,1,1,1),c.fill(),c.move_to(410,y+48),c.line_to(372,y+67),c.line_to(410,y+86),fs(c)))
        p.text(s,720,y+68,J(56))
    me(p,'shock',300,k=.66,tx=520); p.save(16)
def r17():
    p=page('#D9DDE6','#C3C9D6','그리고\n9시가 넘었다')
    p.draw(lambda c:(rr(c,330,215,420,190,30),fs(c,'#2E2E38'))); p.text('밤',540,247,J(36),'#FFFFFF'); p.text('9:01',540,328,J(126),'#FF6B6B')
    duo(p); p.bubble('안 되겠어.\n9시 넘으면 실례래.',40,440,620,200,(205,740),62); p.bubble('그럼 내일 보내자.',500,665,540,110,(850,815),58); p.save(17)
def r18():
    p=page('#E3E6EC','#CBD0DA','그렇게 하루가 끝났다')
    p.draw(lambda c:(rr(c,110,222,860,440,34),fs(c,'#FFFFFF'),c.move_to(170,500),c.line_to(910,500),fs(c,None,'#D5D9E2',5)))
    for t,v,y in (('물어본 AI','3개',282),('펼친 타로','2번',362),('미리 쓴 답장','5개',442)): p.text(t,180,y,J(58),anchor='lm'); p.text(v,900,y,J(58),anchor='rm')
    p.text('보낸 카톡',180,585,J(78),'#E0454F',anchor='lm'); p.text('0개',900,585,J(112),'#E0454F',anchor='rm')
    me(p,'soul',310,k=.65,tx=510); p.save(18)
def r19():
    p=Page('#FFE9A8')
    def f(c):
        import random; r=random.Random(9)
        for i in range(46):
            x,y=r.uniform(10,W-10),r.uniform(20,1000); c.save(); c.translate(x,y); c.rotate(r.uniform(0,3)); c.rectangle(-11,-6,22,12); fs(c,['#E4636B','#7FB2E5','#6FBF8B','#FFFFFF'][i%4],None); c.restore()
        rr(c,70,50,940,300,34); fs(c,'#FFFFFF'); c.rectangle(50,1035,980,240); fs(c,'#F2C14E'); c.rectangle(30,1010,1020,48); fs(c,'#FFD97A')
    p.draw(f); p.text('크리스마스에 솔로일 확률 높은 MBTI',540,118,J(50)); p.text('INTJ, INTP',540,245,J(130),'#E0454F')
    p.put(bird('front',True),70,1024,K); p.put(bird('front'),570,1024,K); p.text('공동 1위',500,1152,J(88)); p.tag('INTJ',232,1150); p.tag('INTP',762,1150)
    p.bubble('...이걸로 1등을 하네.',470,420,560,130,(765,622),54); p.save(19)
def r20():
    p=Page('#2C4470'); r1=p1.__globals__
    night(p); p.put(bird('back'),130,1265,.7)
    p.text('그래도 이렇게 떨린 건',W/2,120,J(76),'#FFFFFF'); p.text('그만큼 진심이라서겠지',W/2,225,J(76),'#FFFFFF')
    p.bubble('내일은 진짜 보낸다.',60,520,500,130,(310,790),50)
    p.text('※',596,1290,ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',36),'#5C6B85'); p.text('표본 1명은 작가입니다',624,1292,J(40),'#5C6B85',anchor='lm'); p.save(20)
def night(p):
    # same scene as the cover: re-run p1's drawing without its text and bird
    keep=[]; real=Page.draw
    class Stop(Exception): pass
    def grab(s,fn): keep.append(fn); raise Stop
    Page.draw=grab
    try: p1()
    except Stop: pass
    Page.draw=real; p.draw(keep[0])
if __name__=='__main__':
    for q in (p1,r2,r3,r4,r5,r6,r7,r8,r9,r10,r11,r12,r13,r14,r15,r16,r17,r18,r19,r20): q()
    for k in range(3):
        s=Image.new('RGB',(2160,1350),'white')
        for j,i in enumerate(range(k*8+1,min(21,k*8+9))): s.paste(Image.open(f'{OUT}/{i:02d}.jpg').resize((540,675),Image.LANCZOS),((j%4)*540,(j//4)*675))
        s.save(f'/tmp/w{k}.jpg',quality=92)
