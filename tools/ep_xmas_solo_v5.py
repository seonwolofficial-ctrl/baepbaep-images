"""v5: cafe there/back on one page, 9 o'clock gets its own page with both selves. 20 pages."""
from ep_xmas_solo_v4 import *
import ep_xmas_solo as E1, ep_xmas_solo_v3 as E3, ep_xmas_solo_v4 as E4
_c=E1.cutout
def cut(path,size=None): return close_beak(path) if path[-6:-4] in('06','15','17') and 'emo_' in path else _c(path,size)
E1.cutout=cut
def at(fn,n):
    r=Page.save; Page.save=lambda s,k,light=True: r(s,n,light)
    try: fn()
    finally: Page.save=r
def t8():
    p=page('#FFF0D6',None,'바람이나 쐴 겸 카페에 갔는데\n운명은 없고 커피만 사서 돌아왔다')
    def f(c):
        c.rectangle(0,745,W,H-745); c.set_source_rgba(*rgb('#E6DCCB')); c.fill(); c.move_to(0,745); c.line_to(W,745); fs(c)
        for y,col in ((210,'#C8506A'),(768,'#5E6678')): rr(c,40,y,150,62,31); fs(c,col,None)
        c.save(); c.translate(40,722); c.scale(.67,.67); c.translate(-30,-1145)
        c.rectangle(50,600,430,545); fs(c,'#F6DDBB'); c.rectangle(290,790,145,355); fs(c,'#8A5A3A'); c.arc(312,975,9,0,7); fs(c,'#FFD65A',INK,4)
        c.rectangle(95,800,155,170); fs(c,'#CFE7F5'); c.move_to(172,800); c.line_to(172,970); fs(c,None,INK,5)
        for i in range(6):
            x=30+i*78.5; c.move_to(x,660); c.line_to(x+78.5,660); c.line_to(x+78.5,730); c.arc(x+39.25,730,39.25,0,math.pi); c.close_path(); fs(c,'#E4636B' if i%2==0 else '#FFFFFF',INK,6)
        rr(c,130,520,270,100,18); fs(c,'#FFFFFF'); c.restore()
        c.save(); c.translate(770,1225); c.scale(.72,.72); c.translate(-820,-1185)
        c.move_to(700,850); c.line_to(940,850); c.line_to(912,1185); c.line_to(728,1185); c.close_path(); fs(c,'#FFFFFF')
        c.move_to(709,950); c.line_to(931,950); c.line_to(920,1085); c.line_to(720,1085); c.close_path(); fs(c,'#C99A6B')
        rr(c,680,806,280,48,16); fs(c,'#8A5A3A'); rr(c,712,772,216,38,14); fs(c,'#8A5A3A')
        for x in (765,820,875): c.move_to(x,745); c.curve_to(x-18,722,x+18,706,x,680); fs(c,None,'#B79C78',8)
        c.restore()
    p.draw(f); p.text('갈 때',115,242,J(42),'#FFFFFF'); p.text('올 때',115,800,J(42),'#FFFFFF'); p.text('카페',197,341,J(41))
    p.bubble('혹시 몰라,\n운명은.',500,212,460,165,(730,420),58); me(p,'e11',520,682,.5,tx=690,ty=712)
    p.bubble('...맛은 있네.',250,790,420,110,(400,925),54); me(p,'front',200,1235,.5,tx=350,ty=1262); p.save(8)
def t16():
    p=page('#D9DDE6','#C3C9D6','그러는 사이 보내기로 한\n8시 40분이 지나가고 있었다')
    for i,(t,s,col) in enumerate((('8:46','46분임...','#FFFFFF'),('8:51','51분.','#FFE3B0'),('8:55','9시 넘으면 절대 안 돼?','#F7B0A8'))):
        y=225+i*165
        p.draw(lambda c:(rr(c,60,y,290,135,26),fs(c,col))); p.text(t,205,y+70,J(88))
        p.draw(lambda c:(rr(c,410,y+12,620,111,36),fs(c,'#FFFFFF'),c.move_to(414,y+48),c.line_to(372,y+67),c.line_to(414,y+86),c.set_source_rgba(1,1,1,1),c.fill(),c.move_to(410,y+48),c.line_to(372,y+67),c.line_to(410,y+86),fs(c)))
        p.text(s,720,y+68,J(56))
    duo(p); p.save(16)
def t17():
    p=page('#CBD0DD','#B4BBCB','그리고 결국\n9시가 넘어 버렸다')
    p.draw(lambda c:(rr(c,330,212,420,180,30),fs(c,'#2E2E38'))); p.text('밤',540,242,J(34),'#FFFFFF'); p.text('9:01',540,320,J(122),'#FF6B6B')
    p.put(bird('shock',True),16,FEET,K); p.put(bird('shock'),574,FEET,K); p.tag('INTJ',245,1245); p.tag('INTP',803,1245)
    p.bubble('안 되겠어!\n9시 넘으면 실례래!',40,404,650,200,(200,690),66); p.bubble('그럼 내일 보내자!',470,622,570,112,(850,764),60); p.save(17)
if __name__=='__main__':
    p1(); E3.r2(); s3(); s4(); s5(); s6(); s7(); t8()
    for fn,n in ((s10,9),(s11,10),(s12,11),(s13,12),(s14,13),(s15,14)): 
        r=Page.save; Page.save=lambda s,k,light=True: r(s,n,light)
        if fn is s12: E3.r10()
        else: fn()
        Page.save=r
    E3.r15(); t16(); t17(); s18(); E3.r19(); E3.r20()
    s=Image.new('RGB',(2700,2700),'white')
    for i in range(20): s.paste(Image.open(f'{OUT}/{i+1:02d}.jpg').resize((540,675),Image.LANCZOS),((i%5)*540,(i//5)*675))
    s.resize((2000,2000),Image.LANCZOS).save('/tmp/all.jpg',quality=92)
    s=Image.new('RGB',(2700,675))
    for j,i in enumerate((3,5,8,16,17)): s.paste(Image.open(f'{OUT}/{i:02d}.jpg').resize((540,675),Image.LANCZOS),(j*540,0))
    s.save('/tmp/f.jpg',quality=93)
