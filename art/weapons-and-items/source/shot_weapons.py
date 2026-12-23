# renders/weapons.png: all six weapons at once. The car heads for the camera (-Y). VIEW=mounts shows the bolted-on parts.
import os;D=os.path.dirname(os.path.abspath(__file__));exec(open(D+'/weapons.py').read())
VIEW=os.getenv('VIEW','weapons');begin();W=build_weapons(False);exec(open(D+'/stage.py').read())
O=bpy.data.objects;setup()
fetch_car();fetch_surfers();plant(620,keep=lambda x,y:y>5 or abs(x)>9)
g0=Hh(0,0);buggy(0,0,0,.02);S.frame_set(5)
for n,p in CAR_SPOTS.items():
 if n.startswith('WaveTap'):continue
 O[n].location=V(p)+Z*(g0+.02)
O['PersonalWave'].location.z=g0+.01
O['Mortar_Turntable'].rotation_euler.z=radians(140);O['DuckDispenser'].rotation_euler.z=radians(180) if VIEW=='mounts' else 0;O['ChumBucket'].rotation_euler.z=pi
if VIEW=='mounts':O['ChumBucket'].rotation_euler.z=pi
HIDE=['Shark_Mesh','Shark_Ripple','BeachBall_Ball','Coconut_Bomb','Coconut_Halves','Coconut_Target','Duck','Boomerang']
def still(n,M,clipname=None,f=1):
 o=O[n];return frozen(o,M,f,clipname)
def base(n):return O[n].data
def shark(x,y,yaw,clipname,f,s=1.0,z=0):
 r=O['Shark'];still('Shark_Mesh',I4) if False else None
 for t in r.animation_data.nla_tracks:t.mute=t.name!=clipname
 S.frame_set(f);me=bpy.data.meshes.new_from_object(O['Shark_Mesh'].evaluated_get(bpy.context.evaluated_depsgraph_get()));M=T((x,y,Hh(x,y)+z),(0,0,yaw),s);inst(me,M);inst(base('Shark_Ripple'),T((x,y,Hh(x,y)+.02),(0,0,yaw),s))
b=spray()
def boom(p,s,seed=1):
 q=random.Random(seed);p=V(p);b.mat='glow'
 b.prism(star(1.0*s,.55,9,.2),.10*s,'glowgold','orange',.03*s,aim(p,CAMDIR));b.mat='paint'
 for i in range(24):
  d=V([q.gauss(0,1) for _ in range(3)]).normalized();d.z=abs(d.z)*.8;r=q.uniform(.14,.34)*s;b.ball(p-V(CAMDIR)*.25*s+d*s*q.uniform(.7,1.15),r,('cream','orange','yellow','white')[i%4],9,6)
 for i in range(16):
  d=V([q.gauss(0,1) for _ in range(3)]).normalized();d.z=abs(d.z);a=p+d*s*1.1;b.tube([a,a+d*s*q.uniform(.4,.9)],[.05*s,0],('yellow','coral')[i%2],5)
def pop(x,y,z,cx,cy,k,s=1):
 # a surfer knocked flying away from (cx, cy)
 rot=(ran.uniform(20,120),ran.uniform(-60,60),ran.uniform(0,360));inst(RIDERS[4],T((x,y,z+Hh(x,y)),rot,s));inst(DECK,T((x+.5,y+.3,z+.9+Hh(x,y)),(rot[1],rot[0],rot[2]),1.1))
CAMP=V((-4.6,-11.2,6.1));CAMT=V((.45,.9,1.15));CAMDIR=(CAMP-CAMT).normalized()
if VIEW=='weapons':
 spot=lambda tag,i:O['RideSpot_%s%d'%(tag,i)].matrix_world.translation
 bpy.context.view_layer.update()
 for tag,i,pose,yaw,by in(('L',2,1,-20,-24),('L',3,3,-40,-38),('R',2,2,25,24),('R',3,0,30,40)):
  p=spot(tag,i);sd=1 if p.x>0 else -1;rider(T((p.x,p.y-.1,p.z),(13,sd*9,180-by*-1)),pose,180+yaw)
 for s in(-1,1):p=V((s*1.99,.02,1.16+g0));b.tube([p,p-Z*.22+X*s*.03,p-Z*.5+X*s*.10],[.10,.10,.14],'aqua',9);b.tube([p-Y*.07,p-Z*.3-Y*.10,p-Z*.55-Y*.12],[.05,.05,.07],'foam',6)
 # sharks: one mid bite, one cruising, one fin behind the car
 shark(-5.1,-1.6,28,'Shark_Bite',11,1.12);pop(-5.9,-4.0,1.7,-5,-1,1);drops(b,(-5,-1.8,.5),(.6,.6,.4),26)
 shark(3.5,-5.0,-30,'Shark_Swim',8,1.12);shark(-7.6,2.8,60,'Shark_Swim',15,1.05)
 # beach ball that has already eaten a few hits
 inst(base('BeachBall_Ball'),T((5.9,.2,1.75+g0),(6,-10,-34),2.7));inst(base('BeachBall_Ball'),T(tuple(V(CAR_SPOTS['BeachBlaster'])+Z*(g0+.84)),(-12,0,-20),.60))
 pop(7.6,-2.0,2.1,5,0,1);pop(4.3,2.6,3.5,5,0,1);b.mat='glow'
 for i in range(6):t=tau*i/6+.3;c=V((5.9,.2,1.75+g0));u=CAMDIR.cross(Z).normalized();v=u.cross(CAMDIR);d=u*cos(t)+v*sin(t);b.tube([c+d*1.5,c+d*1.95],[.07,.0],'glowgold',5)
 b.mat='paint'
 # coconuts lobbed at the thick of the crowd
 q0=V((.93,1.02,1.9+g0));q1=V((6.6,8.6,.5+Hh(6.6,8.6)))
 arcp=lambda t:q0.lerp(q1,t)+Z*(4*2.5*t*(1-t))
 b.tube([arcp(t) for t in(.08,.18,.28,.38,.46)],[0,.05,.08,.10,.12],'cream',7,sm=2)
 inst(base('Coconut_Bomb'),Matrix.Translation(arcp(.52))@T(r=(10,-14,-22),s=2.3))
 inst(base('Coconut_Target'),T((6.6,8.6,.06+Hh(6.6,8.6)),(0,0,20),1.9));boom(q1+Z*.9,1.45,5)
 q2=V((-2.6,8.6,5.3));arc2=lambda t:q0.lerp(q2,t)+Z*(2.0*4*t*(1-t));b.tube([arc2(t) for t in(.10,.3,.5,.7,.88)],[0,.05,.08,.11,.13],'cream',7,sm=2);inst(base('Coconut_Bomb'),Matrix.Translation(q2)@T(r=(-14,16,-20),s=2.3));pop(4.6,8.2,3.2,2,8,1);pop(8.9,8.0,3.2,2,8,1)
 # ducks in step, the first one gone off
 for i,(x,y,w) in enumerate(((-1.5,-4.3,8),(-2.7,-4.75,14),(-.35,-4.75,-4),(-1.6,-5.55,6),(.75,-4.35,-8))):
  a=sin(i*2.1);inst(base('Duck'),T((x,y,Hh(x,y)+.08*abs(a)),(0,12*a,w-14),1.22))
 boom((-6.6,-5.0,.7+g0),.62,8) if False else None
 # boomerang on its way round
 c=V((-1.2,3.2,2.9+g0));path=[V((-1.4+4.6*cos(t),3.0+2.7*sin(t),2.75+g0+.25*sin(t))) for t in [radians(a) for a in range(75,172,8)]]
 for off,cl in((0,'yellow'),(.17,'coral'),(-.17,'cream')):b.tube([p+Z*off for p in path],[.0]+[.012+.055*i/len(path) for i in range(1,len(path))],cl,6,sm=2)
 inst(base('Boomerang'),Matrix.Translation(path[-1]+V((-.15,-.55,0)))@aim((0,0,0),(CAMP-path[-1]).normalized()+Z*.45,Z)@T(r=(0,0,14),s=1.45));pop(-6.4,4.6,2.3,-5,3,1)
 # crowd, thinned where the weapons play
 rq=random.Random(5);pl=[(0,0,3.9),(-5.1,-1.8,2.3),(3.5,-5.0,2.0),(5.9,.2,2.2),(-1.7,-5.2,2.3),(6.6,8.6,1.7),(-7.6,2.8,1.9)]
 for i in range(2600):
  x,y=rq.uniform(-24,24),rq.uniform(-6,42);big=rq.random()<.07;m=1.35 if big else .74
  if len(pl)>175:break
  if abs(x)>9+.35*max(0,y) or any(hypot(x-a,y-c)<m+d for a,c,d in pl) or (V((x,y))-V((CAMP.x,CAMP.y))).length<7.8:continue
  pl.append((x,y,m));actor(x,y,degrees(atan2(-x,y))+rq.uniform(-16,16),big,s=rq.uniform(.95,1.07))
 puddle(b,0,.3,1.5,2.2,4,.025);b.make('Effects');camera(CAMP+Z*g0,CAMT+Z*g0,24.5)
else:
 for o in [O['Wave_L'],O['Wave_R']]:o.hide_render=True
 h=O['Catcher_Glove'];S.frame_set(1);bpy.context.view_layer.update();inst(base('Boomerang'),h.matrix_world@T((0,.045,.50),(90,0,0),.62));inst(base('BeachBall_Ball'),T(tuple(V(CAR_SPOTS['BeachBlaster'])+Z*(g0+.84)),(0,0,0),.60))
 camera((-3.4,5.4,4.1+g0),(0,.35,1.55+g0),40) if os.getenv('SIDE')!='front' else camera((-3.6,-5.4,3.2+g0),(0,.1,1.6+g0),40)
for n in HIDE:O[n].hide_render=True
output(VIEW)
