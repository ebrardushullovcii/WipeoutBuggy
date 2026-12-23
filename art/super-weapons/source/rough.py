# Rough shapes of Ghost army, Storm grid and Slip and slide, only to judge the jokes. Writes work/rough.blend, never exported
ATLAS='Super2'
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/pinball.py',encoding='utf8').read())
begin();collection('ROUGH')
rnd=random.Random(3)
def words(name,txt,size,front,back):
 c=bpy.data.curves.new(name,'FONT');c.body=txt;c.size=size;c.extrude=.12*size;c.bevel_depth=.02*size;c.align_x='CENTER';o=bpy.data.objects.new(name,c);COL.objects.link(o);bpy.context.view_layer.update()
 me=bpy.data.meshes.new_from_object(o);me.transform(Matrix.Rotation(pi/2,4,'X'));bpy.data.objects.remove(o)
 b=B();f0=len(b.f)
 i0=len(b.v)
 for v in me.vertices:b.vt(v.co)
 for p in me.polygons:b.fc([i0+i for i in p.vertices],front if p.normal.y<-.5 else back)
 b.close(0,f0);return b.make(name)
# ---- ghost army: a haunted pram, the baby tower inside sits under his blankie
b=B()
with b.at((0,0,0)):
 for s in(-1,1):
  for y,r in((-1.05,.55),(1.05,.72)):
   M=aim((s*1.02,y,r),(s,0,0));b.lathe([(r-.13,-.07),(r,-.07),(r,.07),(r-.13,.07),(r-.13,-.07)],'rubber',22,M,cap=False)
   for k in range(5):
    a=2*pi*k/5;b.tube([M@V((0,0,0)),M@V(((r-.1)*cos(a),(r-.1)*sin(a),0))],.035,'gold',5)
   b.ball((s*1.02,y,r),(.14,.14,.14),'gold',10,6)
 b.loft([((0,0,z),X*w,Y*l) for w,l,z in((.35,.7,.72),(.80,1.25,.95),(.98,1.52,1.45),(1.0,1.56,1.80),(1.06,1.62,1.88),(1.0,1.55,1.92))],'navy',24)
 b.tube([(-.75,1.5,1.7),(-.75,2.3,2.7),(.75,2.3,2.7),(.75,1.5,1.7)],.07,'gold',8,sm=2)
 # half open hood at the back
 for k in range(5):
  a=radians(18+k*18);b.tube([(1.02*cos(t),1.0+1.0*sin(t)*cos(a)*.55,1.85+1.9*sin(t)*sin(a)) for t in [pi*j/12 for j in range(13)]],.07,'gold' if k%2 else 'maroon',6)
b.make('GhostPram')
# the blankie: a dome with a wavy hem that is too short
b=B();n=48;R_=[]
for z,r in((5.25,.05),(5.20,.45),(4.95,.90),(4.45,1.15),(3.8,1.28),(3.3,1.42),(3.0,1.60)):
 k=max(0,(4.1-z)/1.1);R_.append([(r*(1+.13*k*sin(9*a))*cos(a),r*1.05*(1+.13*k*sin(9*a))*sin(a)-.12,z+.10*k*sin(5*a+1)) for a in [2*pi*i/n for i in range(n)]])
ids=[[b.vt(p) for p in r] for r in R_]
for i in range(len(R_)-1):
 for j in range(n):b.fc([ids[i][j],ids[i+1][j],ids[i+1][(j+1)%n],ids[i][(j+1)%n]],'white')
b.fc(ids[0],'white');b.close(0,0,Z)
for s in(-1,1):b.ball((s*.46,-1.20,4.35),(.32,.12,.42),'ink',16,8,rot=(-8,0,s*20));b.ball((s*.45,-1.31,4.30),(.14,.06,.16),'glowgold',12,6)
b.ball((0,-1.40,3.62),(.32,.10,.26),'ink',16,8);b.lathe([(.36,-.05),(.40,0),(.36,.05)],'coral',18,aim((0,-1.52,3.62),(0,-1,0)));b.ring((0,-1.68,3.55),.20,.06,'yellow',16,6,M=FRONT((0,-1.68,3.55)))
b.make('Blankie')
b=B();b.lathe([(.55,-.08),(.62,0),(.55,.08)],'coral',20,aim((0,0,0),(0,-1,0)));b.ball((0,.35,0),(.26,.36,.26),'yellow',14,8);b.ring((0,-.3,0),.32,.09,'yellow',18,6,M=FRONT((0,-.3,0)));b.make('Pacifier')
words('Word_Boo','BOO',2.6,'white','navy');words('Word_Hoo','HOO!',3.6,'yellow','navy')
# ---- storm grid: the cat as a thundercloud, on the jump
b=B()
def cloud(c,r,n,sw,flat=.8):
 b.ball(c,(r,r,r*flat),sw,16,9)
 for i in range(n):
  a=2*pi*i/n+rnd.random();e=rnd.uniform(-.5,.9);q=V((cos(a)*cos(e),sin(a)*cos(e),sin(e)*flat))*r*.78;k=r*rnd.uniform(.38,.55);b.ball(V(c)+q,(k,k,k*.85),sw,12,7)
cloud((0,2.0,4.2),1.7,9,'whale');cloud((0,.2,4.5),1.5,8,'whale');cloud((0,-2.2,5.0),1.75,0,'whale')
for i in range(9):
 a=pi*i/8;b.ball((1.75*cos(a),-1.6,5.0+1.55*sin(a)),(.62,.62,.62),'whale',12,7)
for s in(-1,1):
 b.loft([((s*1.05,-2.1,6.1),X*.62,Y*.34),((s*1.25,-2.05,6.8),X*.38,Y*.22),((s*1.4,-2.0,7.4),X*.06,Y*.05)],'whaledk',10)
 b.eye((s*.72,-3.70,5.35),.60,(s*.15,-1,-.05),look=(-s*.45,-.75),rim='ink')
 b.tube([(s*.9,-1.5,4.0),(s*1.0,-3.2,3.6),(s*.9,-4.6,2.6),(s*.75,-5.4,1.5)],[.62,.55,.5,.62],'whale',12,sm=3);b.ball((s*.75,-5.6,1.2),(.72,.82,.55),'white',14,8)
 b.tube([(s*.9,3.0,3.8),(s*1.1,4.3,2.6),(s*1.0,5.4,1.9)],[.72,.55,.42],'whale',12,sm=3);b.ball((s*1.0,5.7,1.75),(.55,.7,.42),'white',12,7)
 for k in range(3):b.tube([(s*.7,-3.75,4.65-.12*k),(s*2.3,-3.9,4.9-.42*k)],[.05,.02],'glowwhite',5)
b.ball((0,-3.95,4.85),(.20,.14,.14),'hotpink',10,6);b.ball((0,-3.72,4.35),(.62,.35,.32),'mouthdk',14,7)
for s in(-1,1):b.loft([((s*.36,-4.0,4.48),X*.09,Y*.07),((s*.36,-4.03,4.12),X*.01,Y*.01)],'white',8)
zz=[(0,3.6,4.8),(0,4.8,6.4),(0,4.5,6.9),(0,5.9,8.4),(0,5.5,8.8),(0,6.6,10.6)];b.tube(zz,[.5,.42,.38,.32,.26,.03],'glowgold',4)
b.make('StormCat')
b=B();b.ball((0,0,0),(1.5,1.5,1.5),'glowteal',22,12)
for k in range(9):
 M=T((0,0,0),(rnd.uniform(0,180),rnd.uniform(0,180),rnd.uniform(0,180)));b.tube([M@V((1.53*cos(2*pi*i/20),1.53*sin(2*pi*i/20),.5*sin(k))) for i in range(20)],.13,'glowwhite' if k%2 else 'aqua',6,closed=True)
b.make('WoolBall')
for j in range(3):
 b=B();P_=[(0,0,0)]+[(rnd.uniform(-.38,.38),-1*i*1.0,rnd.uniform(-.38,.38)) for i in range(1,8)]+[(0,-8,0)]
 b.tube(P_,.17,'glowwhite',6);b.tube([(x*-1.5,y,z*-1.5) for x,y,z in P_],.10,'glowteal',5);b.make('WoolBolt_%d'%j)
b=B();b.lathe([(0,.0),(2.2,.0),(2.2,.12),(0,.12)],'glowred',32);b.lathe([(2.6,.02),(3.1,.02),(3.1,.10),(2.6,.10)],'glowcor',36,cap=False);b.make('RedDot')
b=B();b.tube([(0,0,0),(0,-1,0)],.10,'glowred',8);b.make('Beam')
b=B();b.lathe([(.0,-.9),(.16,-.9),(.18,.55),(.24,.6),(.24,.85),(.15,.9),(0,.9)],'chrome',16,aim((0,0,0),(0,-1,0)));b.ball((0,-.92,0),(.13,.08,.13),'glowred',10,6);b.ball((0,.25,.18),(.07,.07,.05),'hotpink',8,5);b.make('LaserPointer')
# ---- slip and slide: a bob run of frozen sunscreen, coffins as bobsleighs, a judges' desk
b=B();W_=[(-5.6,1.15),(-5.75,1.5),(-5.35,1.72),(-5.0,1.35),(-4.75,.75),(-4.1,.28),(-2.5,.10),(0,.06),(2.5,.10),(4.1,.28),(4.75,.75),(5.0,1.35),(5.35,1.72),(5.75,1.5),(5.6,1.15)]
t_=[[b.vt((x,-1+2*i/2,z)) for x,z in W_] for i in range(3)]
for i in range(2):
 for j in range(len(W_)-1):b.fc([t_[i][j],t_[i][j+1],t_[i+1][j+1],t_[i+1][j]],'suds' if 4<=j<=9 else 'white')
o_=[[b.vt((s*x,-1+2*i/2,z)) for x,z in((5.75,1.5),(5.75,-.6))] for s in(-1,1) for i in range(3)]
for g in(0,3):
 for i in range(2):b.fc([o_[g+i][0],o_[g+i][1],o_[g+i+1][1],o_[g+i+1][0]][::1 if g else -1],'white')
b.close(0,0,Z);b.make('IceRun')
b=B();OL=[(0,-2.3),(.62,-2.2),(1.05,-1.0),(.72,2.0),(0,2.1),(-.72,2.0),(-1.05,-1.0),(-.62,-2.2)]
b.prism(OL,.75,'maroon',bev=.06,M=T((0,0,.72)))
b.prism([(x*.84,y*.88) for x,y in OL],.06,'coral',M=T((0,0,1.12)))
for s in(-1,1):
 b.tube([(s*.7,2.0,.12),(s*.7,-1.8,.12),(s*.7,-2.5,.35),(s*.62,-2.75,.85)],.08,'chrome',8,sm=2)
 for y in(-1.2,1.2):b.tube([(s*.7,y,.12),(s*.6,y,.5)],.07,'gold',6)
b.lathe([(.30,-.04),(.36,0),(.30,.04)],'gold',16,aim((0,-2.45,.95),(0,-1,.1)));b.make('CoffinBob')
b=B();b.box((1.9,.5,.62),'navy',.05,T((0,-.15,.31)));b.box((2.05,.66,.08),'white',.03,T((0,-.15,.66)))
for s,c in((-1,'yellow'),(1,'yellow')):b.box((.42,.05,.52),c,.02,T((s*.5,-.46,1.0),(8,0,s*-7)));b.tube([(s*.5,-.44,.6),(s*.5,-.44,.8)],.035,'wood',6)
b.make('JudgeDesk')
words('Card_13','13',.42,'ink','ink');words('Card_10','10',.42,'ink','ink')
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/work/rough.blend',compress=True);print('OUT rough saved',[o.name for o in COL.objects])
