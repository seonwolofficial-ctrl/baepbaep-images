"""진짜 같은 금은보화(69 문서 8판). Blender(bpy) + Cycles. python3 bomul3d.py build | test | pile | sky 이름 | coin
build: 보물을 물리 계산으로 쏟아 쌓아 r3/pile.blend에 저장. pile: 빛마다 따로 뽑아(r3/L*.exr) 영상에서 빛이 훑고 지나가게 섞는다"""
import bpy,bmesh,math,sys,random,os
from mathutils import Vector,Matrix
R='/home/claude/w/r3/';D=bpy.data;FONT='/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.render.threads_mode='AUTO';return s
def mat(n,**k):
    m=D.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    for a,v in k.items():
        a={'col':'Base Color','met':'Metallic','ro':'Roughness','tr':'Transmission Weight','ior':'IOR','coat':'Coat Weight','cr':'Coat Roughness','ss':'Subsurface Weight','sr':'Subsurface Radius','tf':'Thin Film Thickness','ti':'Thin Film IOR','em':'Emission Color','es':'Emission Strength'}[a];b.inputs[a].default_value=(*v,1) if a in('Base Color','Emission Color') else v
    return m
def bump(m,sc,st,ro=None):
    """아주 작은 흠집과 결. 너무 매끈하면 가짜 같다"""
    t=m.node_tree;N=t.nodes.new;n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=6;c=N('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],n.inputs['Vector']);b=N('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=.02;t.links.new(n.outputs['Fac'],b.inputs['Height']);p=t.nodes['Principled BSDF'];t.links.new(b.outputs['Normal'],p.inputs['Normal'])
    if ro:r=N('ShaderNodeMapRange');r.inputs['To Min'].default_value,r.inputs['To Max'].default_value=ro;t.links.new(n.outputs['Fac'],r.inputs['Value']);t.links.new(r.outputs['Result'],p.inputs['Roughness'])
    return m
def mats():
    g=bump(mat('gold',col=(1.,.68,.25),met=1,ro=.16),9,.10,(.07,.27));o=bump(mat('gold2',col=(.98,.58,.17),met=1,ro=.2),7,.12,(.10,.34));s=bump(mat('silver',col=(.93,.94,.96),met=1,ro=.14),8,.08,(.06,.25))
    G=lambda n,c,i:mat(n,col=c,tr=1.,ro=0.,ior=i)
    return dict(gold=g,gold2=o,silver=s,ruby=G('ruby',(.95,.03,.07),1.77),emer=G('emer',(.03,.80,.30),1.6),sapp=G('sapp',(.01,.06,.95),1.77),diam=G('diam',(1,1,1),2.3),topaz=G('topaz',(1.,.55,.05),1.7),ameth=G('ameth',(.55,.12,.90),1.6),
        pearl=mat('pearl',col=(.95,.87,.82),ro=.16,coat=1.,cr=.04,tf=420.,ti=1.35,ss=.25,sr=(.3,.2,.15)),jade=mat('jade',col=(.16,.55,.36),ro=.14,coat=1.,cr=.05,ss=.6,sr=(.15,.4,.25)))
def mesh(n,V,F,m,smooth=False):
    a=D.meshes.new(n);a.from_pydata(V,[],F);a.update();b=bmesh.new();b.from_mesh(a);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(a);b.free();a.materials.append(m)
    if smooth:a.shade_smooth()
    return a
def hull(n,V,m):
    b=bmesh.new();[b.verts.new(v) for v in V];r=bmesh.ops.convex_hull(b,input=b.verts);bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');bmesh.ops.dissolve_limit(b,angle_limit=.02,verts=b.verts,edges=b.edges);a=D.meshes.new(n);b.to_mesh(a);b.free();a.materials.append(m);return a
def curve(loops,ex,bv,z=0,res=3):
    c=D.curves.new('c','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ex;c.bevel_depth=bv;c.bevel_resolution=res
    for L in loops:
        s=c.splines.new('POLY');s.points.add(len(L)-1);s.use_cyclic_u=True
        for p,q in zip(s.points,L):p.co=(*q,0,1)
    return tomesh(c,z)
def tomesh(c,z=0,rot=0,at=(0,0)):
    o=D.objects.new('t',c);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();a=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));D.objects.remove(o);a.transform(Matrix.Translation((*at,z))@Matrix.Rotation(rot,4,'Z'));return a
def text(t,size,ex,bv,z=0,at=(0,0)):
    c=D.curves.new('t','FONT');c.body=t;c.font=D.fonts.load(FONT,check_existing=True);c.size=size;c.extrude=ex;c.bevel_depth=bv;c.align_x='CENTER';c.align_y='CENTER';a=tomesh(c);xs=[v.co.x for v in a.vertices];ys=[v.co.y for v in a.vertices];a.transform(Matrix.Translation((at[0]-(max(xs)+min(xs))/2,at[1]-(max(ys)+min(ys))/2,z)));return a
def join(n,L,ms):
    b=bmesh.new();k=0
    for a,i in L:
        s=len(b.faces);b.from_mesh(a);b.faces.ensure_lookup_table()
        for f in b.faces[s:]:f.material_index=i
    a=D.meshes.new(n);b.to_mesh(a);b.free();[a.materials.append(m) for m in ms];a.shade_smooth()
    try:a.set_sharp_from_angle(angle=math.radians(38))
    except Exception:pass
    return a
circ=lambda r,n=72:[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n)]
sqr=lambda s:[(-s,-s),(-s,s),(s,s),(s,-s)]
def coin(M,m='gold'):
    """엽전: 도드라진 테두리, 네모 구멍, 앞뒤에 福壽康寧"""
    L=[(curve([circ(.96),sqr(.25)],.055,.012),0),(curve([circ(1.),circ(.85)[::-1]],.085,.028),0),(curve([sqr(.34)[::-1],sqr(.25)],.082,.014),0)]
    for t,at in(('福',(0,.595)),('壽',(0,-.595)),('康',(.595,0)),('寧',(-.595,0))):
        a=text(t,.80,.038,.008,.055,at);L.append((a,0));b=a.copy();b.transform(Matrix.Rotation(math.pi,4,'Y'));L.append((b,0))
    return join('coin_'+m,L,[M[m]])
def bar(M,m='gold'):
    """금괴: 모서리가 둥글고 윗면에 福"""
    V=[(x*(1.5 if z<0 else 1.28),y*(.72 if z<0 else .54),z*.34) for z in(-1,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];a=mesh('b',V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M[m]);b=bmesh.new();b.from_mesh(a);bmesh.ops.bevel(b,geom=b.edges[:],offset=.07,segments=4,profile=.5,affect='EDGES');b.to_mesh(a);b.free()
    fr=curve([[(-1.12,-.40),(1.12,-.40),(1.12,.40),(-1.12,.40)],[(-1.05,-.33),(-1.05,.33),(1.05,.33),(1.05,-.33)]],.01,.008,.345);return join('bar_'+m,[(a,0),(fr,0),(text('福',.62,.02,.008,.35),0),(text('純金' if m=='gold' else '純銀',.26,.015,.005,.35,(.72,0)),0),(text('2027',.24,.015,.005,.35,(-.72,0)),0)],[M[m]])
def brill(m,n=8,tb=.56,cr=.34,pv=.78):
    """라운드 브릴리언트 커팅"""
    P=lambda r,z,k,o=0:[(r*math.cos(2*math.pi*(i+o)/k),r*math.sin(2*math.pi*(i+o)/k),z) for i in range(k)];return hull('br_'+m.name,P(tb,cr,n)+P(.82,cr*.58,n,.5)+P(1,.03,2*n)+P(1,-.03,2*n)+P(.52,-pv*.58,n,.5)+[(0,0,-pv)],m)
def emc(m):
    """에메랄드 커팅: 계단처럼 깎은 네모"""
    V=[]
    for a,b,z in((.62,.36,.36),(.84,.56,.24),(1.,.72,.04),(1.,.72,-.04),(.74,.46,-.36),(.40,.14,-.60)):
        k=.24*b/.72+.05;V+=[(sx*(a-kx),sy*(b-ky),z) for sx in(-1,1) for sy in(-1,1) for kx,ky in((k,0),(0,k))]
    return hull('em_'+m.name,V,m)
def sph(n,m,r=1,seg=40):
    b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=seg//2,radius=r);a=D.meshes.new(n);b.to_mesh(a);b.free();a.materials.append(m);a.shade_smooth();return a
def torus(n,m,R_,r,sq=1.,k=56,l=20):
    V=[((R_+r*math.cos(b))*math.cos(a),(R_+r*math.cos(b))*math.sin(a),r*sq*math.sin(b)) for a in[2*math.pi*i/k for i in range(k)] for b in[2*math.pi*j/l for j in range(l)]];return mesh(n,V,[(i*l+j,(i+1)%k*l+j,(i+1)%k*l+(j+1)%l,i*l+(j+1)%l) for i in range(k) for j in range(l)],m,True)
def cup(M):
    """금잔"""
    P=[(.02,-1.),(.62,-1.),(.64,-.94),(.50,-.88),(.16,-.78),(.12,-.45),(.20,-.38),(.12,-.30),(.14,-.18),(.45,-.02),(.70,.28),(.78,.68),(.80,.98),(.74,.98),(.70,.66),(.62,.32),(.38,.06),(.02,-.02)];k=64;V=[(r*math.cos(2*math.pi*i/k),r*math.sin(2*math.pi*i/k),z) for r,z in P for i in range(k)];a=mesh('cup',V,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(P)-1) for i in range(k)],M['gold'],True);L=[(a,0)]
    for i in range(8):
        t=2*math.pi*i/8;g=brill(M['ruby' if i%2 else 'emer']);g.transform(Matrix.Translation((.77*math.cos(t),.77*math.sin(t),.60))@Matrix.Rotation(t,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Scale(.13,4));L.append((g,1+i%2))
    return join('cup',L,[M['gold'],M['emer'],M['ruby']])
def put(a,loc,rot=(0,0,0),s=1):o=D.objects.new(a.name,a);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.scale=(s,)*3;return o
def H(x,y):
    """보물이 걸터앉을 계단 모양 산"""
    h=5.6*min(1,max(0,1.14-math.hypot(x/9.2,(y-1.2)/9.6)));k=.50;f=h/k;n=math.floor(f);return k*(n+min(1,max(0,(f-n-.55)/.45)))+.12*math.sin(x*2.3)*math.sin(y*2.1)
def cam(s,w=1080,h=1920):
    c=D.cameras.new('c');o=D.objects.new('c',c);s.collection.objects.link(o);o.location=(0,-24.,9.2);t=Vector((0,1.,7.0));o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler();c.lens_unit='FOV';c.sensor_fit='HORIZONTAL';c.angle=math.radians(30);c.dof.use_dof=True;c.dof.focus_distance=(Vector((0,-3.5,4.))-o.location).length;c.dof.aperture_fstop=1.;s.camera=o;s.render.resolution_x,s.render.resolution_y=w,h;s.render.resolution_percentage=100;s.render.film_transparent=True;return o
LT=dict(key=((-9,-8,17),(7,7),1500,(1,.90,.74)),rim=((3,13,12),(16,3),1500,(1,.80,.50)),s0=((-15,-7,8),(1.3,9),650,(1,.96,.88)),s1=((-6,-15,13),(1.3,9),650,(1,.97,.90)),s2=((6,-15,13),(1.3,9),650,(1,.97,.90)),s3=((15,-7,8),(1.3,9),650,(1,.96,.88)))
def lights(s,only=None,env=.35,tgt=(0,-2,3.5),k=1):
    for n,(p,sz,e,c) in LT.items():
        if only and n not in only:continue
        l=D.lights.new(n,'AREA');l.shape='RECTANGLE';l.size,l.size_y=sz[0]*k,sz[1]*k;l.energy=e*k*k;l.color=c;o=D.objects.new(n,l);s.collection.objects.link(o);o.location=Vector(p)*k+Vector(tgt)*(1-k);o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler()
    w=D.worlds.new('w');s.world=w;w.use_nodes=True;t=w.node_tree;N=t.nodes.new;c=N('ShaderNodeTexCoord');x=N('ShaderNodeSeparateXYZ');r=N('ShaderNodeValToRGB');t.links.new(c.outputs['Generated'],x.inputs[0]);m=N('ShaderNodeMapRange');m.inputs['From Min'].default_value=-1;t.links.new(x.outputs['Z'],m.inputs[0]);t.links.new(m.outputs[0],r.inputs[0]);E=r.color_ramp.elements;E[0].position=.35;E[0].color=(.07,.045,.035,1);E[1].position=1.;E[1].color=(1.,.95,.88,1);q=E.new(.55);q.color=(.50,.38,.28,1);b=t.nodes['Background'];t.links.new(r.outputs[0],b.inputs[0]);b.inputs[1].default_value=env
def quality(s,spp,b=10):
    y=s.cycles;y.samples=spp;y.use_adaptive_sampling=True;y.adaptive_threshold=.02;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.max_bounces=b;y.transmission_bounces=b;y.glossy_bounces=5;y.diffuse_bounces=2;y.caustics_reflective=False;y.caustics_refractive=False;y.sample_clamp_indirect=12;s.render.use_persistent_data=True;s.view_settings.view_transform='Raw';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16'
def build():
    s=reset();M=mats();random.seed(27);u=random.uniform
    K=dict(coin=coin(M),coin2=coin(M,'gold2'),scoin=coin(M,'silver'),bar=bar(M),sbar=bar(M,'silver'),ruby=brill(M['ruby']),sapp=brill(M['sapp']),diam=brill(M['diam']),ameth=brill(M['ameth']),emer=emc(M['emer']),rubye=emc(M['ruby']),topaz=emc(M['topaz']),pearl=sph('pearl',M['pearl'],.42),jade=torus('jade',M['jade'],.62,.24,.9),ring=torus('ring',M['gold'],.5,.10,2.),cup=cup(M))
    def cyl(r,h,n=14):return hull('p',[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n) for z in(-h,h)],M['gold'])
    PX={k:(cyl(1.02,.11) if 'coin' in k else cyl(.86,.22) if k=='jade' else cyl(.6,.2) if k=='ring' else cyl(.80,1.) if k=='cup' else hull('p',[(x*(1.5 if z<0 else 1.28),y*(.72 if z<0 else .54),z*.35) for z in(-1,1) for x in(-1,1) for y in(-1,1)],M['gold']) if 'bar' in k else hull('p',[v.co[:] for v in sph('q',M['gold'],.42,10).vertices],M['gold']) if k=='pearl' else a) for k,a in K.items()};KD={}
    n=110;V=[((i/n-.5)*36,(j/n-.5)*40-4,H((i/n-.5)*36,(j/n-.5)*40-4)) for j in range(n+1) for i in range(n+1)];g=D.objects.new('ground',mesh('ground',V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],M['gold2'],True));s.collection.objects.link(g)
    bpy.ops.rigidbody.world_add();w=s.rigidbody_world;w.collection=D.collections.new('rb');w.point_cache.frame_end=400;w.substeps_per_frame=5;w.solver_iterations=10
    def rb(o,ty,sh,ms=1,fr=.95):
        w.collection.objects.link(o);r=o.rigid_body;r.type=ty;r.collision_shape=sh;r.mass=ms;r.friction=fr;r.restitution=.05;r.use_margin=True;r.collision_margin=.005;r.linear_damping=.35;r.angular_damping=.5
    rb(g,'PASSIVE','MESH')
    top=put(K['bar'],(0,1.0,H(0,1.)+.62),(0,0,math.radians(5)),1.25);top.name='TOP';rb(top,'PASSIVE','CONVEX_HULL')
    W=[('coin',340,1,1.12),('coin2',150,1,1.1),('scoin',70,1,1.05),('bar',34,1,1.15),('sbar',16,1,1.1),('ruby',34,.8,1.45),('sapp',24,.75,1.35),('diam',44,.65,1.3),('ameth',16,.7,1.2),('emer',30,.9,1.5),('rubye',14,.9,1.3),('topaz',14,.8,1.2),('pearl',70,.9,1.4),('jade',16,1,1.2),('ring',18,1,1.1),('cup',5,1.25,1.5)];L=[(k,u(a,b)) for k,c,a,b in W for _ in range(c)];random.shuffle(L);L.sort(key=lambda q:random.random()+(.30 if q[0] in('ruby','sapp','diam','ameth','emer','rubye','topaz','pearl') else 0))
    for i,(k,z) in enumerate(L):
        while 1:
            x,y=(u(-10,10),u(-10.5,7)) if i%5<2 else (random.gauss(0,3.0),random.gauss(-.8,2.8))
            if abs(x)<5.0+.34*(y+25)*.5 and (abs(x)>1.9 or abs(y-1)>1.05):break
        o=put(PX[k],(x,y,H(x,y)+.5+(i/len(L))*11+u(0,.5)),(u(-.45,.45),u(-.45,.45),u(0,6.3)),z);KD[o.name]=K[k];rb(o,'ACTIVE','CONVEX_HULL',{'bar':4,'sbar':4,'cup':3}.get(k,1))
    for f in range(1,181):
        s.frame_set(f)
        if f%15==0:print('sim',f,flush=True)
    dg=bpy.context.evaluated_depsgraph_get();Mx={o.name:o.evaluated_get(dg).matrix_world.copy() for o in w.collection.objects}
    bpy.ops.rigidbody.world_remove();s.frame_set(1)
    for o in s.collection.objects:
        if o.name in Mx:o.matrix_world=Mx[o.name]
        if o.name in KD:o.data=KD[o.name]
    for o in list(s.collection.objects):                                       # 뱁뱁이가 설 금괴 위는 비운다
        p=o.location
        if o.name not in('TOP','ground') and abs(p.x)<2.1 and abs(p.y-1)<1.6 and p.z>top.location.z+.25 or o.name not in('TOP','ground') and (p.z>7.4 or abs(p.x)<2.0 and -2.<p.y<1. and p.z>top.location.z-.55):D.objects.remove(o)
    yy=-10.5;rw=0                                                              # 맨바닥이 안 보이게 동전을 기와처럼 깐다
    while yy<6.5:
        xx=-10+(rw%2)*.55
        while xx<10:
            x,y=xx+u(-.22,.22),yy+u(-.2,.2);e=.5;nn=Vector((H(x-e,y)-H(x+e,y),H(x,y-e)-H(x,y+e),2*e)).normalized()
            if abs(x)>1.5 or y<.3 or y>2.:
                d=(nn+Vector((u(-.35,.35),u(-.55,.05),0))).normalized();o=put(K[random.choice(('coin','coin','coin2','coin','scoin'))] ,(x,y,H(x,y)+.16+u(0,.14)),(0,0,0),u(.9,1.1));o.rotation_euler=(d.to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(u(0,6.3),3,'Z')).to_euler()
            xx+=1.12
        yy+=.95;rw+=1
    co=cam(s);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();hw=math.tan(math.radians(15));hh=hw*1920/1080;n_=0      # 큰 보석은 화면 자리를 정해 표면에 박는다
    for k,X,Y,z in(('ruby',232,1290,1.45),('diam',560,1235,1.15),('emer',872,1260,1.35),('sapp',726,1400,1.30),('emer',120,1480,1.55),('diam',395,1545,1.50),('ruby',905,1560,1.50),('ameth',610,1640,1.15),('sapp',225,1700,1.45),('diam',820,1775,1.45),('ruby',500,1840,1.45),('pearl',330,1385,1.25),('pearl',470,1395,1.05),('pearl',1000,1420,1.25),('topaz',660,1530,1.0),('diam',90,1235,.80),('ruby',755,1130,.70),('emer',330,1150,.70),('sapp',985,1175,.80),('pearl',690,1745,1.35),('pearl',60,1630,1.3),('diam',1010,1680,1.0)):
        v=co.matrix_world.to_3x3()@Vector(((X/540-1)*hw,(1-Y/960)*hh,-1)).normalized();h,p,nn,_,ob,_=s.ray_cast(dg,co.location,v)
        if not h:continue
        d=(nn*.35+Vector((u(-.35,.35),-.62,.60))).normalized();o=put(K[k],p+d*.16*z-v*.06,(0,0,0),z*(.9 if k=='pearl' else .70));o.rotation_euler=(d.to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(u(0,6.3),3,'Z')).to_euler();n_+=1
    D.objects.remove(co);print('hero',n_);bpy.ops.wm.save_as_mainfile(filepath=R+'pile.blend',compress=True);print('objects',len(s.collection.objects))
def openp(only=None,env=.35,pct=100,spp=128):
    bpy.ops.wm.open_mainfile(filepath=R+'pile.blend');s=bpy.context.scene;s.render.engine='CYCLES';cam(s);lights(s,only,env);quality(s,spp);s.render.resolution_percentage=pct;return s
# ── 하늘: 하트(루비), 네잎클로버(에메랄드), 별(옐로 다이아). 다이아를 두른 브로치 ──
def hrt(n=48):
    o=[]
    for i in range(n):t=2*math.pi*i/n;o.append((16*math.sin(t)**3/16.5,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16.5+.12))
    return o
def strr(k=5):
    P=[((1.12 if i%2==0 else .56)*math.sin(math.pi*i/5),(1.12 if i%2==0 else .56)*math.cos(math.pi*i/5)) for i in range(10)];o=[]
    for i in range(10):
        a,b,d=P[i-1],P[i],P[(i+1)%10];r=.20
        L=lambda p,q,u:(p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u);e,f=L(b,a,r),L(b,d,r);o+=[L(L(e,b,w),L(b,f,w),w) for w in[q/k for q in range(k+1)]]+[L(f,L(d,b,r),.5)]
    return o
def loft(n,O,m,z=1.):
    """테두리 모양 그대로 깎은 보석"""
    N=len(O);sc=lambda k,o=0:[((O[i][0]*(1-o)+O[(i+1)%N][0]*o)*k,(O[i][1]*(1-o)+O[(i+1)%N][1]*o)*k) for i in range(N)];A=[(*p,.34*z) for p in sc(.55)];B=[(*p,.22*z) for p in sc(.80,.5)];G=[(*p,.03) for p in sc(1)];G2=[(*p,-.03) for p in sc(1)];E=[(*p,-.30*z) for p in sc(.55,.5)];V=A+B+G+G2+E+[(0,0,.34*z),(0,0,-.55*z)];F=[]
    for i in range(N):
        j=(i+1)%N;a,b,g,h,e=0,N,2*N,3*N,4*N
        F+=[(5*N,a+i,a+j),(a+i,b+i,a+j),(b+i,b+j,a+j),(b+i,g+i,g+j),(b+i,g+j,b+j),(g+i,h+i,h+j,g+j),(h+i,e+i,h+j),(h+j,e+i,e+j),(e+i,5*N+1,e+j)]
    return mesh(n,V,F,m)
def off(O,d):
    N=len(O);o=[]
    for i in range(N):
        a,b=O[i-1],O[(i+1)%N];x,y=b[0]-a[0],b[1]-a[1];l=math.hypot(x,y) or 1;o.append((O[i][0]-y/l*d,O[i][1]+x/l*d))
    return o
def halo(O,M,n,r,d0=.03,d1=.20,ex=.07):
    """금 테두리에 촘촘히 박은 다이아"""
    area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(O,O[1:]+O[:1]));O=O if area<0 else O[::-1];I,Q,Z=off(O,d0),off(O,d1),off(O,(d0+d1)/2);L=[(curve([Q,I[::-1]],ex,.02),2),(curve([off(O,d1+.055),off(O,d1+.005)[::-1]],ex+.03,.018),0),(curve([off(O,d0+.0),off(O,d0-.035)[::-1]],ex+.03,.012),0),(curve([off(O,.02)],.01,.0,-.60),2)];P=Z+Z[:1];D_=[0]
    for a,b in zip(P,P[1:]):D_.append(D_[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    n=round(D_[-1]/(2.12*r));g=brill(M['diam'])
    for i in range(n):
        s=D_[-1]*i/n;k=max(j for j in range(len(D_)-1) if D_[j]<=s);u=(s-D_[k])/(D_[k+1]-D_[k]);q=g.copy();q.transform(Matrix.Translation((P[k][0]*(1-u)+P[k+1][0]*u,P[k][1]*(1-u)+P[k+1][1]*u,ex+.02+r*.62))@Matrix.Scale(r,4));L.append((q,1))
    b=join('halo',L,[M['gold'],M['diam'],M['silver']]);return b
def jewel(n,M):
    e=D.objects.new('E',None);bpy.context.scene.collection.objects.link(e);A=lambda a,l=(0,0,0),r=(0,0,0),s=1:setattr(put(a,l,r,s),'parent',e)
    if n=='heart':O=hrt();A(loft('h',O,M['ruby']));A(halo(O,M,0,.072))
    if n=='talk':                                                              # 말풍선 보석(댓글): 사파이어
        O=[]
        for i in range(56):
            a=2*math.pi*i/56;c_,s_=math.cos(a),math.sin(a);r=1/((abs(c_)/1.08)**3+(abs(s_)/.84)**3)**(1/3);d=(a-math.radians(232)+math.pi)%(2*math.pi)-math.pi;r+=.36*max(0,1-abs(d)/.30);O.append((r*c_,r*s_+.10))
        A(loft('t',O,M['sapp']));A(halo(O,M,0,.070,.03,.19))
        for q in(-.42,0,.42):A(sph('dot%d'%(q*10),M['pearl'],.115),(q,.10,.33))
    if n=='star':O=strr();A(loft('s',O,M['topaz']));A(halo(O,M,0,.066,.03,.18))
    if n=='clover':
        O=[(x,y_+.86) for x,y_ in hrt(40)];g=loft('c',hrt(40),M['emer']);h=halo(hrt(40),M,0,.085,.03,.21)
        for i in range(4):
            a=math.pi/4+i*math.pi/2
            for b in(g,h):A(b,(-.64*math.sin(a),.64*math.cos(a)+.12,0),(0,0,a),.56)
        A(brill(M['diam']),(0,.12,.16),(0,0,0),.15);c=D.curves.new('st','CURVE');c.dimensions='3D';c.bevel_depth=.062;c.bevel_resolution=5;q=c.splines.new('BEZIER');q.bezier_points.add(1)
        for p,co,h1,h2,r in zip(q.bezier_points,((0,.05,-.10),(.34,-1.22,0)),((0,.3,-.1),(.10,-.95,0)),((.02,-.45,-.1),(.5,-1.4,0)),(.8,1.5)):p.co,p.handle_left,p.handle_right,p.radius=co,h1,h2,r
        a=tomesh(c);a.materials.append(M['gold']);a.shade_smooth();A(a);A(sph('kn',M['gold'],.10),(.34,-1.22,0))
    if n in('coin','scoin'):A(coin(M,'gold' if n=='coin' else 'silver'))
    if n in('ruby','sapp','diam'):A(brill(M[n]))
    if n=='emer':A(emc(M['emer']))
    return e
def sprite(n,px,fr,spp,spin):
    s=reset();M=mats();e=jewel(n,M);c=D.cameras.new('c');o=D.objects.new('c',c);s.collection.objects.link(o);o.location=(0,0,9);c.angle=math.radians(18 if spin else 20.5);s.camera=o;s.render.resolution_x=s.render.resolution_y=px;s.render.film_transparent=True
    for p,sz,en,cl in(((-5,5,6),(3,3),420,(1,.95,.86)),((5,2,5),(.8,5),300,(1,.97,.92)),((0,-5,5),(6,.8),200,(1,.85,.65)),((-1.5,1,10),(.9,.9),160,(1,1,1)),((3.5,4.5,7),(1,1),200,(1,1,1)),((-6,-1,2),(1,5),260,(.85,.92,1))):
        l=D.lights.new('l','AREA');l.shape='RECTANGLE';l.size,l.size_y=sz;l.energy=en;l.color=cl;q=D.objects.new('l',l);s.collection.objects.link(q);q.location=p;q.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
    w=D.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.60,.45,1);w.node_tree.nodes['Background'].inputs[1].default_value=.45;quality(s,spp,12)
    for i in range(fr):
        fn=f'{R}{n}_{i:02d}.exr'
        if os.path.exists(fn):continue
        e.rotation_euler=(Matrix.Rotation(math.radians(24),4,'Z')@Matrix.Rotation(math.pi*i/fr*(1 if 'coin' in n else 2)+.05,4,'X')).to_euler() if spin else (math.radians(-7),math.radians(-30+60*i/max(1,fr-1)),0)
        s.render.filepath=fn;bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='build':build()
    if m=='test':s=openp(None,.35,45,48);s.render.filepath=R+'test.exr';bpy.ops.render.render(write_still=True);from bpy_extras.object_utils import world_to_camera_view as wc;o=D.objects['TOP'];print('TOP',[tuple(round(q,3) for q in wc(s,s.camera,o.matrix_world@Vector(v))) for v in((-1.28,-.54,.34),(1.28,-.54,.34),(0,0,.34))])

    if m=='pile':
        for n,L,env in(('base',('key','rim'),.35),('s1',('s1',),0),('s2',('s2',),0),('s0',('s0',),0),('s3',('s3',),0)):
            if os.path.exists(R+f'L_{n}.exr'):continue
            s=openp(L,env,100,int(sys.argv[2]));s.render.filepath=R+f'L_{n}.exr';bpy.ops.render.render(write_still=True);print('done',n,flush=True)
    if m=='sprite':sprite(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),len(sys.argv)>6)
