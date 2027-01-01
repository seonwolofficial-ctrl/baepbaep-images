"""「하트 던지기」(clean_throw.py 6판)의 기 모으기 → 두 손 던지기를 값 그대로 쓴다. 물건만 복주머니로 바꾼다. 시각은 원본 시각 + OF"""
import sys,os,math
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'throw_src'))
_d=os.getcwd();import clean_throw as CT
import jumeoni as J,astro as AS
OF=20.50;GY=1426;CT.GY=GY;cl,sm=CT.cl,CT.sm
TU,HP,TW,TC,TB,TR,THIT=[x+OF for x in(CT.TU,CT.HP,CT.TW,CT.TC,CT.TB,CT.TR,CT.THIT)];STEP=[x+OF for x in CT.STEP];A0,A1=TU-.06,OF+9.62
def size(s):
    g=CT.grow(s);return 36*g/CT.RS[0] if g<CT.RS[0] else 36+(g-CT.RS[0])*(206-36)/(CT.RS[-1]-CT.RS[0])
def held(s):
    """원본 held()와 같은 식. 아래 끝 높이만 복주머니에 맞춤"""
    r=size(s);k=cl(CT.grow(s)/385);e=s-CT.HP;wob=(2+5*math.sin(5*e))*(1-k)+CT.heavy(s)*(3.*math.sin(s*6.3-.8)+math.sin(s*66));b=-5*abs(math.sin(e*4))*cl(e/.4)*(1-k)
    d=wob+8-15*k;a=math.radians(d);L=.97*r;x,y=CT.tip(s);y-=14+34*k+5*math.sin(s*2.6);P=(x-20*k+L*math.sin(a),y+b-L*math.cos(a),d);g=min(1,CT.push(s))
    if s>CT.TW:
        u=cl((s-CT.TW)/(CT.TC-CT.TW));m=sm(u);q=CT.pose(s);x,y=CT.scr(s,0,246,q);y-=34+5*math.sin(s*2.6);d2=wob*.3+q[0].get('rot',0)*.3;a=math.radians(d2);P2=(x+L*math.sin(a),y-L*math.cos(a),d2);P=tuple(p+(z-p)*m for p,z in zip(P,P2));P=(P[0],P[1]-80*u*(1-u),P[2])
    return P[0],P[1],r,P[2],1+.05*g,1-.03*g
def pouch(c,t):
    s=t-OF;x,y,r,d,sx,sy=held(s);sw=.8*math.sin(s*5.2)*(1-.6*cl(r/200))+CT.push(s)*.5;J.pouch(c,x,y,r,d,sx,sy,min(9,3.2+r*.03),sw)
def gi(c,t):
    """원본 ki(): 사방에서 빨려 들어오는 기. 사랑(하트), 성공(별), 행운(네잎클로버)이 모여 복이 된다"""
    s=t-OF
    if s<CT.HP+.1 or s>CT.STEP[4]+.5:return
    x,_=CT.tip(s);cy=held(s)[1]
    for i,(a,b,an,R,z,dg) in enumerate(CT.PT):
        if a<s<b and a>CT.HP+.1:
            u=(s-a)/(b-a);q=R*(1-u**2.1);A=an+1.1*u;k=min(1,u/.2)*(1-.55*u);X,Y=x+q*math.cos(A),cy+q*math.sin(A)*.9
            if Y<GY-20 and k*z>.2:c.save();c.translate(X,Y);c.scale(z*k*.62,z*k*.62);AS.item(c,1+i%3,0,0,54,math.radians(dg+60*u),1);c.restore()
def bird(c,t):
    s=t-OF;p,sp,_=CT.pose(s);CT.pose_draw(c,p,0,0,CT.zoom(s),sp)
def draw(c,t):
    """복주머니를 놓기 전까지. 두 손으로 받칠 때는 복주머니가 머리 뒤"""
    s=t-OF;b=s>=(CT.TW+CT.TC)/2
    if t<TR:
        if t>HP+.02 and b:pouch(c,t)
        bird(c,t);gi(c,t)
        if t>HP+.02 and not b:pouch(c,t)
    else:bird(c,t)
