"""복주머니(69 문서 8판). 비단 두루주머니: 주름 잡힌 목, 크림색 안감, 금실 테두리 속 福, 꼬아 만든 끈, 나비매듭, 금방울과 술. 선은 뱁뱁이와 같은 먹선 하나"""
import math,functools,numpy as np,cairocffi as C
from PIL import Image,ImageDraw,ImageFont
INK=(0,0,0);SI,SL,SD,SDD=(74,170,160),(128,205,194),(48,134,128),(33,106,104);GO,GL,GD=(250,196,78),(255,229,150),(206,138,42);CR,RE,RD=(255,246,224),(220,66,60),(172,40,46)
q=lambda c,k,a=1:c.set_source_rgba(*[v/255 for v in k],a)
def cr(P,closed=True,n=10):
    P=np.array(P,float);m=len(P);o=[]
    for i in range(m if closed else m-1):
        a,b,d,e=[P[(i+k)%m] if closed else P[min(max(i+k,0),m-1)] for k in(-1,0,1,2)]
        for j in range(n):t=j/n;o.append(.5*(2*b+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3))
    return o if closed else o+[P[-1]]
def path(c,P,closed=True):c.new_path();[c.line_to(*p) for p in P];closed and c.close_path()
def st(c,f,w):q(c,f);c.fill_preserve();q(c,INK);c.set_line_width(w);c.stroke()
@functools.lru_cache(None)
def glyph(z=720):
    im=Image.new('L',(z,z));f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc',round(z*.86),index=1);ImageDraw.Draw(im).text((z/2,z/2),'福',font=f,fill=255,anchor='mm');b=im.getbbox();im=im.crop(b);z2=Image.new('L',(z,z));z2.paste(im,((z-im.width)//2,(z-im.height)//2));a=np.array(z2);s=C.ImageSurface.format_stride_for_width(C.FORMAT_A8,z);B=np.zeros((z,s),np.uint8);B[:,:z]=a;d=bytearray(B.tobytes());return C.ImageSurface(C.FORMAT_A8,z,z,data=d,stride=s),d,z
def fu(c,x,y,h,k,a=1):
    s,_,z=glyph();c.save();c.translate(x,y);c.scale(h/z,h/z);q(c,k,a);c.mask_surface(s,-z/2,-z/2);c.restore()
BODY=cr([(0,-.74),(.30,-.72),(.66,-.50),(.95,-.08),(1.0,.34),(.80,.74),(.42,.93),(0,.97),(-.42,.93),(-.80,.74),(-1.0,.34),(-.95,-.08),(-.66,-.50),(-.30,-.72)])
def cord(c,P,r,w):
    """꼬아 만든 금실 끈: 먹선 → 금 → 빗금 꼬임"""
    path(c,P,False);q(c,INK);c.set_line_width(2*r+2*w);c.stroke_preserve();q(c,GO);c.set_line_width(2*r);c.stroke()
    P=np.array(P);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=int(d[-1]/(r*1.25))
    for i in range(1,n):
        s=d[-1]*i/n;x,y=np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1]);x2,y2=np.interp(s+.01,d,P[:,0]),np.interp(s+.01,d,P[:,1]);a=math.atan2(y2-y,x2-x);c.save();c.translate(x,y);c.rotate(a);c.move_to(-r*.55,r*.80);c.curve_to(-r*.1,r*.3,r*.1,-r*.3,r*.55,-r*.80);q(c,GD);c.set_line_width(r*.34);c.stroke();c.restore()
def tassel(c,x,y,deg,w,k=1):
    """금방울 + 붉은 술"""
    c.save();c.translate(x,y);c.rotate(math.radians(deg));c.scale(k,k);P=cr([(-.085,.15),(.085,.15),(.13,.34),(.155,.60),(.06,.575),(0,.62),(-.06,.575),(-.155,.60),(-.13,.34)]);path(c,P);st(c,RE,w)
    for i in(-.075,-.025,.03,.08):c.move_to(i*.75,.22);c.curve_to(i*.95,.34,i*1.15,.44,i*1.3,.54);q(c,RD);c.set_line_width(w*.55);c.stroke()
    path(c,cr([(-.075,.10),(.075,.10),(.095,.19),(0,.21),(-.095,.19)]));st(c,GO,w*.85);c.arc(0,.045,.085,0,7);st(c,GO,w*.9);c.arc(-.028,.02,.026,0,7);q(c,(255,255,255),.95);c.fill();c.restore()
def medal(c,y,w,glow=0):
    """꽃잎 모양 금테 속 福"""
    c.save();c.translate(0,y)
    path(c,[((.515+.030*abs(math.cos(6*a)))*math.cos(a),(.515+.030*abs(math.cos(6*a)))*math.sin(a)) for a in np.linspace(0,2*math.pi,360)]);st(c,GO,w*.85);c.arc(0,0,.455,0,7);q(c,GD);c.set_line_width(w*.6);c.stroke_preserve();q(c,CR);c.fill()
    for i in range(24):a=2*math.pi*i/24;c.arc(.418*math.cos(a),.418*math.sin(a),.0125,0,7);q(c,GO);c.fill()
    fu(c,.012,.014,.66,(150,30,38),.28);fu(c,0,0,.66,RE)
    c.restore()
def scroll(c,x,y,z,f,w):
    """금실로 놓은 구름"""
    c.save();c.translate(x,y);c.scale(z*f,z)
    for g,lw in((SDD,.15),(GO,.085)):
        c.new_path();c.move_to(-.95,.30);c.line_to(.70,.30);c.curve_to(1.10,.30,1.10,-.22,.72,-.22);c.curve_to(.44,-.22,.42,.10,.66,.12);c.new_sub_path();c.move_to(.48,-.22);c.curve_to(.44,-.74,-.22,-.78,-.28,-.30);c.curve_to(-.30,-.02,.08,0,.08,-.24);c.new_sub_path();c.move_to(-.30,-.24);c.curve_to(-.62,-.40,-.98,-.10,-.76,.12);q(c,g,1 if g==GO else .45);c.set_line_width(lw);c.stroke()
    c.restore()
def _pouch(c,w,sw=0,medal_on=True):
    # 뒤쪽 안감이 보이는 입
    M=cr([(-.27,-.74),(-.40,-.92),(-.56,-1.10),(-.50,-1.22),(-.34,-1.17),(-.20,-1.29),(-.04,-1.19),(.10,-1.31),(.24,-1.19),(.40,-1.26),(.54,-1.14),(.44,-.94),(.27,-.74)]);path(c,M);st(c,SI,w)
    c.save();path(c,M);c.clip()
    L=cr([(-.60,-1.16),(-.34,-1.085),(-.20,-1.20),(-.04,-1.105),(.10,-1.22),(.24,-1.105),(.40,-1.17),(.60,-1.10),(.6,-1.5),(-.6,-1.5)]);path(c,L);q(c,CR);c.fill();path(c,L[:78],False);q(c,GO);c.set_line_width(w*1.5);c.stroke()
    for x0,x1 in((-.20,-.40),(-.12,-.20),(-.03,-.03),(.07,.12),(.14,.26),(.21,.42)):c.move_to(x0*.9,-.74);c.curve_to(x0,-.86,x1*.9,-.94,x1,-1.07);q(c,SD);c.set_line_width(w*.95);c.stroke()
    c.restore();path(c,M);q(c,INK);c.set_line_width(w);c.stroke()
    path(c,BODY);q(c,SI);c.fill();c.save();path(c,BODY);c.clip()                           # 비단: 그늘과 빛 면
    c.save();c.translate(-.10,-.07);path(c,[(x*.94,y*.93) for x,y in BODY]);c.restore();c.rectangle(-2,-2,4,4);c.set_fill_rule(C.FILL_RULE_EVEN_ODD);q(c,SD);c.fill();c.set_fill_rule(C.FILL_RULE_WINDING)
    for s,a,b,d in((-1,.24,.52,.86),(-1,.13,.33,.58),(1,.13,.33,.58),(1,.24,.52,.86)):         # 목에서 퍼지는 주름
        path(c,cr([(s*a*.72,-.74),(s*b*.86,-.52),(s*d*.95,-.20),(s*b*1.02,-.44),(s*a,-.70)]));q(c,SD);c.fill()
    path(c,cr([(-.84,.02),(-.72,-.24),(-.52,-.44),(-.60,-.24),(-.72,.02),(-.78,.22)]));q(c,SL);c.fill();c.arc(-.755,.36,.042,0,7);c.fill()
    for x,y,z,f in((-.60,.76,.20,1),(.62,.74,.20,-1),(-.02,.90,.13,1)):scroll(c,x,y,z,f,w)
    c.restore();path(c,BODY);q(c,INK);c.set_line_width(w);c.stroke()
    if medal_on:medal(c,.16,w)
    for s in(-1,1):                                                                     # 어깨로 늘어진 끈과 술
        e=(s*.80+sw*.10,-.24);P=cr([(s*.10,-.76),(s*.42,-.90),(s*.74,-.78),(s*.86,-.52),e],False);cord(c,P,.034,w*.8);tassel(c,e[0],e[1],-s*5-sw*16,w*.85,.92)
    P=cr([(-.30,-.70),(0,-.645),(.30,-.70)],False);Q=cr([(-.30,-.79),(0,-.735),(.30,-.79)],False);cord(c,Q,.040,w*.8);cord(c,P,.040,w*.8)
    for s in(-1,1):path(c,cr([(0,-.70),(s*.11,-.84),(s*.25,-.84),(s*.27,-.70),(s*.15,-.63)]));q(c,INK);c.set_line_width(.064+w*1.6);c.stroke_preserve();q(c,GO);c.set_line_width(.064);c.stroke_preserve();q(c,GL);c.set_line_width(.018);c.stroke()
    path(c,cr([(0,-.80),(.095,-.70),(0,-.60),(-.095,-.70)]));st(c,GO,w*.85);c.arc(0,-.70,.040,0,7);st(c,RE,w*.6)
def pouch(c,x,y,r,deg=0,sx=1,sy=1,lw=9,sw=0):
    c.save();c.translate(x,y);c.rotate(math.radians(deg));c.scale(r*sx,r*sy);c.set_line_join(1);c.set_line_cap(1);_pouch(c,lw/r,sw);c.restore()
if __name__=='__main__':
    s=C.ImageSurface(C.FORMAT_RGB24,1300,1000);c=C.Context(s);c.set_source_rgb(1,.98,.95);c.paint();pouch(c,470,560,390,7,lw=12.5);pouch(c,1080,300,120,0,lw=7,sw=.5);pouch(c,1080,620,45,0,lw=5.5);s.write_to_png('j.png')
