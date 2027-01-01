import sys;sys.path.insert(0,'/home/claude/m');sys.argv=['x','']
src=open('/home/claude/c/tools/covers/cov.py').read().split("C={}\n")[0].replace("'se':'/usr","'it':'f/Baloo2.ttf','se':'/usr").replace("if kind=='es':kind='en'","if kind in('es','it'):kind='en'").replace("kind in('en','es')","kind in('en','es','it')");exec(src)
t2=lambda cv,L,g,c2,z=172:title(cv,L,g,(INK,c2),edge=WHT,ew=.11,z=z)
A=lambda n,l='es':Image.open(f'/home/claude/c/assets/covers/{n}_{l}.jpg').convert('RGB')
def base(n,bg,y=640,lo=0):
    """글자 자리(y 위)를 바탕으로 되돌린다: 네 언어 커버 중 바탕과 같은 것을 쓰고, 모두 글자면 바탕"""
    c=np.stack([np.asarray(A(n,l),np.int16) for l in('es','en','ja','ko')]);b=np.asarray(bg.convert('RGB'),np.int16);d=np.abs(c-b).max(3);k=d.argmin(0);o=np.take_along_axis(c,k[None,...,None],0)[0].copy()
    D=(c.max(0)-c.min(0)).max(2);m=cv2.dilate((D>14).astype(np.uint8),np.ones((7,7),np.uint8))>0;m|=cv2.dilate((d.min(0)>18).astype(np.uint8),np.ones((7,7),np.uint8))>0;m[y:]=False;m[:240]=False;print(n,'바탕과 차이(글자 밖)',round(float(np.abs(c[0]-b).max(2)[:y][~m[:y]].mean()),2));o[m]=b[m];return Image.fromarray(o.astype(np.uint8)).convert('RGBA')
O='/home/claude/out/cover_';sv=lambda cv,n:cv.convert('RGB').save(O+n+'_it.jpg',quality=94,subsampling=0)
n_=night('#0E1540','#26357E');gl=Image.new('L',(W,H));ImageDraw.Draw(gl).ellipse((120,640,960,1640),fill=170);n_.alpha_composite(Image.merge('RGBA',[Image.new('L',(W,H),v) for v in(255,206,110)]+[gl.filter(ImageFilter.GaussianBlur(110))]))
cv=base('astro',n_,642);title(cv,('Lo vede solo chi','farà il botto nel 2027'),'it',(WHT,YEL),edge=(12,16,52));sv(cv,'astro')
cv=base('mind',Image.new('RGB',(W,H)),560);title(cv,('Ma io,','per cosa vivo?'),'se',(WHT,WHT),z=132,z1=132,y=430,edge=(0,0,0),ew=.02);sv(cv,'mind')
a=np.asarray(A('carpet')).astype(float);r=np.median(a[:,4:60],1)[:,None];cv=base('carpet',Image.fromarray(np.repeat(r,W,1).round().astype(np.uint8)),640);title(cv,('Musone avvistato','Sganciate i cuori!'),'it',(WHT,YEL),edge=(20,44,84));sv(cv,'carpet')
cv=base('throw',flat('#FF9FB0','#FFC2CC',1100,500),640);t2(cv,('Non muoverti','da lì'),'it',(214,38,62));sv(cv,'throw')
cv=base('heart',flat('#8FD3F4','#BDE6FA',1130,500),640);t2(cv,('Mi vergogno','a dirlo'),'it',(214,38,62));sv(cv,'heart')
# 이미 돌아온 과거: 하늘은 영상에서 되살린다
os.chdir('/home/claude/m');import back_it as B;from el import E,LS
def clean(i):F={l:B.frames(B.V%l,i)[0] for l in B.AL};q=F['en'].astype(np.float32);q[B.R0:B.R1]=B.plate(F,i/60);return q
q,n=clean(round(48.2*60)),clean(round(52.6*60));y=np.arange(1920)[:,None,None];z=np.clip((y-900)/120,0,1);z=z*z*(3-2*z);w=(q*(1-z)+n*z).clip(0,255).astype(np.uint8);im=np.concatenate([np.asarray(Image.fromarray(w[:440]).resize((1080,504),3)),w[440:-64]])
Y=lambda l:np.asarray(Image.open(f'/home/claude/c/assets/youtube/covers/already_back_{l}.jpg').convert('RGB'))
F={l:Y(l).copy() for l in LS};e=E('PASADO','PASSATO',(622,888,792,985),1,0,0,1);ze,zi=B.fit('PASADO',62,136),B.fit('PASSATO',62,136);e.I=B.canon2('PASSATO',round(90*zi/ze),90);e.init(F);e.bh=True;e.apply(F,F['es'],0);o=F['es'].astype(float)
m=np.clip((700-np.arange(1920))/40,0,1)[:,None,None];print('하늘 이음 차이',np.abs(im[660:700].astype(float)-o[660:700]).mean());o=im*m+o*(1-m);im=Image.fromarray(o.round().astype(np.uint8)).convert('RGBA')
FB='/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc'
def lines(im,L,ys,mx,s,col,sh,anc='ms',bl=(26,7)):
    while max(ImageFont.truetype(FB,s,index=1).getlength(k) for k in L)>mx:s-=1
    f=ImageFont.truetype(FB,s,index=1);m=Image.new('L',im.size);d=ImageDraw.Draw(m);[d.text((540,yc),k,font=f,fill=255,anchor=anc) for k,yc in zip(L,ys)]
    a=np.asarray(m.filter(ImageFilter.GaussianBlur(bl[0])),float)/255*1.5+np.asarray(m.filter(ImageFilter.GaussianBlur(bl[1])),float)/255*.8;im.alpha_composite(Image.merge('RGBA',[Image.new('L',im.size,v) for v in sh]+[Image.fromarray((np.clip(a,0,.8)*255).astype(np.uint8))]));im.paste(col,(0,0),m);print(L,s,m.getbbox())
lines(im,('Se potessi tornare','indietro di un giorno'),(368,498),900,118,(255,250,238),(10,8,40));sv(im,'already_back')
# 건너뛴 장
K=np.stack([np.asarray(Image.open(f'/home/claude/c/assets/youtube/covers/skipped_chapter_{l}.jpg').convert('RGB')) for l in('es','en','ja','ko')]).astype(np.int16);D=(K.max(0)-K.min(0)).max(2);m=cv2.dilate((D>10).astype(np.uint8),np.ones((61,61),np.uint8));m[1000:]=0;g=1-m.astype(np.float32);P=K[0].astype(np.float32);w=c=0
for s,k in((14,1),(60,.01),(160,.0005)):w=w+k*cv2.GaussianBlur(P*g[...,None],(0,0),s);c=c+k*cv2.GaussianBlur(g,(0,0),s)
S=w/np.maximum(c,1e-7)[...,None]+np.random.default_rng(1).normal(0,.8,(H,W,1));f=cv2.GaussianBlur(m.astype(np.float32),(0,0),8)[...,None];im=Image.fromarray((P*(1-f)+S*f).clip(0,255).astype(np.uint8)).convert('RGBA')
e=K[0];t=(e[300:850].min(2)>200);ys=np.flatnonzero(t.any(1))+300;print('스페인어 글자 세로',ys.min(),ys.max(),'색',np.median(e[300:850][t],0))
lines(im,('Ho saltato','un capitolo','della mia vita'),(448,617,786),900,138,(255,248,232),(10,6,20));sv(im,'skipped_chapter')
L=['astro','mind','carpet','throw','heart','already_back','skipped_chapter'];S=Image.new('RGB',(7*364,640))
for i,n in enumerate(L):S.paste(Image.open(O+n+'_it.jpg').resize((360,640),Image.LANCZOS),(i*364,0))
S.save('/home/claude/m/cv.png')
