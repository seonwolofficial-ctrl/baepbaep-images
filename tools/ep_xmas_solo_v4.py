"""v4: adds the backstory, a breaking-point page, reply->answer table; closed beaks everywhere. 20 pages, no new AI art."""
from ep_xmas_solo_v3 import *
import ep_xmas_solo as E1, ep_xmas_solo_v2 as E2, ep_xmas_solo_v3 as E3
from closed_beak import close_beak
_b=E1.bird
FIX={'shock':6,'soul':17,'cry':15}
def bird(name,glasses=False):
    if name in FIX and not glasses: return close_beak(A+f'emotes/emo_{FIX[name]:02d}.png')
    return _b(name,glasses)
E2.bird=E3.bird=bird
MONO=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',s)
def say(p,t,x,y,w,h,mine=False,size=46):
    p.draw(lambda c:(rr(c,x,y,w,h,28),fs(c,'#FFE3EA' if mine else '#FFFFFF',INK,5))); p.text(t,x+w/2,y+h/2+1,J(size))
def s3():
    p=page('#FCE4EA',None,'예전에 알고 지내던 사람이다\n사실은 나도 연락을 기다렸다')
    def f(c):
        c.rectangle(0,745,W,H-745); c.set_source_rgba(*rgb('#DADDE6')); c.fill(); c.move_to(0,745); c.line_to(W,745); fs(c)
        for y,col in ((215,'#C8506A'),(772,'#5E6678')): rr(c,40,y,190,62,31); fs(c,col,None)
    p.draw(f); p.text('n년 전',135,247,J(42),'#FFFFFF'); p.text('n개월 전',135,804,J(42),'#FFFFFF')
    say(p,'우리 언제 만나요!',270,225,470,84); say(p,'네, 좋아요!',700,335,330,84,True)
    p.text('먼저 만나자고 해 줬는데\n대답만 하고\n연락을 못 했다',735,570,J(56)); me(p,'front',30,668,.52,tx=175,ty=700)
    say(p,'잘 지내시죠?',700,785,330,84,True); say(p,'네, 잘 지내세요~',270,895,440,84)
    p.text('용기 내서 안부를 보냈는데\n두 마디 만에 끝났다',735,1090,J(56)); me(p,'e10',24,1215,.52,tx=190); p.save(3)
def s4(): 
    keep=Page.save; Page.save=lambda s,n,light=True: keep(s,4,light); q3(); Page.save=keep
def s5():
    p=page('#DDEBFA','#C6D9EE','계획 담당 INTJ는 이 사정을 다 적어서\nAI 셋한테 물어봤다')
    R=['n년 전 알던 사람','먼저 만나자고 해 줌','내가 연락을 안 함','n개월 전 안부 주고받음']
    def f(c):
        rr(c,40,232,520,520,14); fs(c,'#FFFFFF')
        for i in range(4): c.arc(82,372+i*68,8,0,7); fs(c,'#5B4B9A',None)
        c.rectangle(44,640,512,82); c.set_source_rgba(*rgb('#FFF1A8')); c.fill()
        for i,col in enumerate(('#CDE6D6','#F7DDB5','#E3D7F3')): ai(c,610,300+i*165,120,84,col)
    p.draw(f); p.text('상황 보고서',300,290,J(52))
    for i,t in enumerate(R): p.text(t,108,373+i*68,J(44),anchor='lm')
    p.text('지금 카톡 보내도 될까요?',300,682,J(42))
    for i in range(3):
        y=292+i*165; p.draw(lambda c:(rr(c,785,y+6,258,88,30),fs(c,'#FFFFFF'),c.move_to(790,y+34),c.line_to(748,y+52),c.line_to(790,y+68),c.set_source_rgba(1,1,1,1),c.fill(),c.move_to(785,y+34),c.line_to(748,y+52),c.line_to(785,y+68),fs(c)))
        p.text('보내세요.',914,y+50,J(50))
    p.put(bird('front',True),60,FEET,.64); p.tag('INTJ',222,1245)
    p.bubble('셋 다 보내라네.\n그럼 보내면 되겠다.',530,870,510,205,(500,1000),52,side=True); p.save(5)
def s6():
    p=page('#E4F3EA','#CDE6D6','그런데 의심 담당 INTP가\n고개를 저었다')
    duo(p); p.bubble('그렇게 끝난 사이인데\n갑자기 살갑게 말 걸어도 돼?',150,225,890,220,(850,600),64)
    p.bubble('내가 받는 쪽이면\n싫을 것 같은데...',420,535,620,210,(850,802),62); p.save(6)
def s7():
    p=page('#DADDE6','#C3C9D6','그 말을 듣고 나니\n일이 하나도 손에 안 잡혔다')
    def f(c):
        rr(c,300,420,740,500,22); fs(c,'#4A4F5C'); rr(c,324,444,692,452,10); fs(c,'#22242C',None); c.rectangle(324,452,692,48); c.set_source_rgba(*rgb('#353945')); c.fill()
        for i,q in enumerate(['#E4636B','#F2C14E','#6FBF8B']): c.arc(352+i*30,476,8,0,7); fs(c,q,None)
        c.move_to(230,985); c.line_to(1060,985); c.line_to(1040,920); c.line_to(300,920); c.close_path(); fs(c,'#B9C0CC')
    p.draw(f); p.text('Claude Code',670,476,MONO(26),'#C9CEDA')
    for i,(t,col) in enumerate((('> 오늘 할 일 시작하자','#FFFFFF'),('● 네. 무엇부터 할까요?','#9FD8B4'),('> 크리스마스 카톡','#FFFFFF'),('● 그건 코드가 아닌데요','#9FD8B4'),('> 그분 지금 뭐 할까','#FFFFFF'),('● ...','#9FD8B4'))): p.text(t,352,540+i*61,MONO(35),col,anchor='lm')
    p.bubble('고통스럽다...',60,225,540,150,(330,800),76); me(p,'e10',30,1205,.8,tx=310); p.save(7)
def s8():
    r=Page.save; Page.save=lambda s,n,light=True: r(s,8,light); E3.r7(); Page.save=r
def s9():
    p=page('#FFF0D6','#EBD3A8','그런데 운명은 없었고\n커피만 사서 돌아왔다')
    def cup(c):
        c.move_to(700,850); c.line_to(940,850); c.line_to(912,1185); c.line_to(728,1185); c.close_path(); fs(c,'#FFFFFF')
        c.move_to(709,950); c.line_to(931,950); c.line_to(920,1085); c.line_to(720,1085); c.close_path(); fs(c,'#C99A6B')
        rr(c,680,806,280,48,16); fs(c,'#8A5A3A'); rr(c,712,772,216,38,14); fs(c,'#8A5A3A')
        for x in (765,820,875): c.move_to(x,735); c.curve_to(x-22,705,x+22,685,x,650); fs(c,None,'#C9B08A',8)
    p.draw(cup); p.bubble('...맛은 있네.',90,390,600,170,(330,700),80); me(p,'front',60,k=.8); p.save(9)
def s10():
    p=page('#5A3E56','#4A3148','AI가 다른 얘기를 꺼내도 소용없었다\n멘탈이 한계에 왔다',)
    def f(c):
        for i in range(26):
            a=i*math.pi/13; c.move_to(540,960); c.line_to(540+1300*math.cos(a),960+1300*math.sin(a)); c.line_to(540+1300*math.cos(a+.09),960+1300*math.sin(a+.09)); c.close_path()
        c.save(); c.clip(); c.rectangle(0,190,W,H); c.set_source_rgba(1,.45,.5,.17); c.fill(); c.restore()
        g=C.RadialGradient(520,970,60,520,970,420); g.add_color_stop_rgba(0,1,.93,.9,.95); g.add_color_stop_rgba(.7,1,.85,.85,.6); g.add_color_stop_rgba(1,1,.8,.8,0); c.set_source(g); c.arc(520,970,420,0,7); c.fill()
        rr(c,300,222,560,92,24); fs(c,'#FFFFFF'); rr(c,862,250,20,36,6); fs(c,INK,None); rr(c,316,238,26,60,8); fs(c,'#E0454F',None)
    p.draw(f); p.text('멘탈',210,269,J(58),'#FFFFFF'); p.text('2%',600,270,J(62),'#E0454F')
    p.bubble('다른 얘기 해 볼까요?',40,345,560,115,(120,480),50); 
    p.bubble('아니야!\n나는 이게 중요하다고!',330,478,710,200,(560,728),66); me(p,'cry',250,1215,.72,tx=505,ty=1250); p.save(10,False)
def s11():
    p=page('#6A5890',None,'지푸라기라도 잡는 심정으로\n타로까지 펼쳤다'); glow(p); pair(p,feet=1040); names(p,1070); candle(p)
    p.bubble('AI의 힘, 우주의 힘을\n총동원해서 예측해 줘!',40,215,740,220,(205,560),66); p.bubble('우리 논리형 아니었어?',400,480,640,120,(850,625),56); p.save(11,False)
def s12():
    r=Page.save; Page.save=lambda s,n,light=True: r(s,12,light); E3.r10(); Page.save=r
def s13():
    p=page('#FFE9A8','#F5D583','그래도 불안해서 사주까지 봤더니\n오늘 이성운이 들어왔다고 했다')
    p.draw(lambda c:(rr(c,130,222,820,190,26),fs(c,'#FFFDF4','#C9A14A',5)))
    p.text('이성운이 뭐냐면 (나도 처음 알았다)',540,268,J(40),'#8A6A1E'); p.text('연애로 이어질 사람과\n가까워지기 좋은 운이라고 한다',540,346,J(46),gap=1.15)
    p.bubble('그럼 오늘이 찬스구나!',150,460,780,140,(520,680),70); me(p,'e24',240,1215,.8,tx=535); p.save(13)
def s14():
    p=page('#DDEBFA','#C6D9EE','용기를 얻고 저녁 7시, 문구를 썼는데\n돌고 돌아 처음 문구로 돌아왔다')
    p.draw(lambda c:(rr(c,120,216,840,312,28),fs(c,'#FFFFFF'),c.rectangle(124,440,832,72),c.set_source_rgba(*rgb('#FFF1A8')),c.fill()))
    for i,(t,y) in enumerate((('안녕하세요 ㅎㅎ',258),('안녕하세요',326),('안녕하세요!',394),('안녕하세요 ㅎㅎ',477))):
        p.text(t,180,y,J(50),INK if i==3 else '#9AA1AD',anchor='lm'); b=p.boxes[-1][1]
        if i<3: p.draw(lambda c:(c.move_to(b[0]-8,y),c.line_to(b[2]+8,y),fs(c,None,'#E4636B',7)))
        else: p.text('(처음이랑 같음)',900,y,J(38),'#8A7A46',anchor='rm')
    duo(p); p.bubble("'ㅎㅎ'는 붙여야 하나?",40,548,480,105,(205,730),44); p.bubble('이러면 500%\n좋아한다는 거잖아.',540,590,500,170,(850,812),50); p.save(14)
def s15():
    p=page('#F6EBD8','#E6D3B3','이번엔 답장이 무서워져서\n이렇게 오면 이렇게 대답하기로 했다')
    R=[('좋아요','그럼 시간 맞춰 봐요!'),('왜요?','안부가 궁금해서요'),('나중에요','네, 편할 때 말해 주세요'),('부담스러워요','앗... 네, 죄송해요'),('읽씹','없던 일로 한다')]
    def f(c):
        rr(c,40,212,1000,508,22); fs(c,'#FFFFFF'); c.save(); rr(c,43,215,994,502,20); c.clip(); c.rectangle(40,212,1000,70); c.set_source_rgba(*rgb('#F3D9A8')); c.fill(); c.rectangle(40,282+3*87,1000,87); c.set_source_rgba(*rgb('#FFF1A8')); c.fill(); c.restore()
        for i in range(5):
            y=282+i*87; c.move_to(43,y); c.line_to(1037,y); fs(c,None,INK if i==0 else '#D9CDB8',5 if i==0 else 3); 
            c.move_to(392,y+44); c.line_to(452,y+44); c.move_to(434,y+28); c.line_to(452,y+44); c.line_to(434,y+60); fs(c,None,'#C8506A',7)
        rr(c,40,212,1000,508,22); fs(c)
    p.draw(f); p.text('이렇게 오면',215,248,J(40)); p.text('이렇게 대답',750,248,J(40))
    for i,(a,b) in enumerate(R): p.text(a,215,326+i*87,J(50)); p.text(b,755,326+i*87,J(48))
    pair_small(p); p.bubble("왠지 '부담스러워요'일 것 같은데.",330,738,710,92,(870,900),46); p.save(15)
def pair_small(p):
    k=.56; p.put(bird('r',True),60,FEET,k); p.put(bird('l'),W-60-round(669*k),FEET,k); names(p,1245,296,784)
def s16():
    r=Page.save; Page.save=lambda s,n,light=True: r(s,16,light); E3.r15(); Page.save=r
def s17():
    p=page('#D9DDE6','#C3C9D6','그러는 사이 보내기로 한 8시 40분이 지나고\n결국 9시도 넘었다')
    R=(('8:46','46분임...','#FFFFFF'),('8:51','51분.','#FFE3B0'),('8:55','9시 넘으면 절대 안 돼?','#F7B0A8'),('9:01','안 되겠어. 내일 보내자.','#2E2E38'))
    for i,(t,s,col) in enumerate(R):
        y=212+i*133
        p.draw(lambda c:(rr(c,60,y,280,113,24),fs(c,col))); p.text(t,200,y+58,J(78),'#FF6B6B' if i==3 else INK)
        p.draw(lambda c:(rr(c,400,y+6,630,101,34),fs(c,'#FFFFFF'),c.move_to(404,y+38),c.line_to(362,y+57),c.line_to(404,y+76),c.set_source_rgba(1,1,1,1),c.fill(),c.move_to(400,y+38),c.line_to(362,y+57),c.line_to(400,y+76),fs(c)))
        p.text(s,715,y+58,J(54))
    me(p,'shock',300,k=.64,tx=512); p.save(17)
def s18():
    p=page('#E3E6EC','#CBD0DA','그렇게 하루가 끝났다')
    p.draw(lambda c:(rr(c,110,222,860,440,34),fs(c,'#FFFFFF'),c.move_to(170,500),c.line_to(910,500),fs(c,None,'#D5D9E2',5)))
    for t,v,y in (('물어본 AI','3개',282),('펼친 타로','2번',362),('미리 정한 대답','5개',442)): p.text(t,180,y,J(58),anchor='lm'); p.text(v,900,y,J(58),anchor='rm')
    p.text('보낸 카톡',180,585,J(78),'#E0454F',anchor='lm'); p.text('0개',900,585,J(112),'#E0454F',anchor='rm')
    me(p,'soul',310,k=.65,tx=510); p.save(18)
if __name__=='__main__':
    for q in (p1,E3.r2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12,s13,s14,s15,s16,s17,s18,E3.r19,E3.r20): q()
    for k in range(3):
        n=min(8,20-k*8); s=Image.new('RGB',(2160,1350 if n>4 else 675),'white')
        for j in range(n): s.paste(Image.open(f'{OUT}/{k*8+j+1:02d}.jpg').resize((540,675),Image.LANCZOS),((j%4)*540,(j//4)*675))
        s.save(f'/tmp/x{k}.jpg',quality=92)
