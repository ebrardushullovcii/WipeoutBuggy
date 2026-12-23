"""Final pictures on the beach set of the other towers.   sh run.sh "whistler hero" shots.py hero|path-patrol|path-rescue|moves|crew|guard-moves   env: PCT SPP OUT"""
W=__import__('sys').argv[-1]
exec(compile(open('build.py').read(),'build.py','exec'))
import tiers;src_=open('look.py').read();exec(src_[src_.index('def put('):src_.index('def hide_all')]);ART=os.path.abspath('../..')
with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as (src,dst):dst.scenes=src.scenes
s=dst.scenes[0];bpy.context.window.scene=s;B=bpy.data.objects;car=bpy.data.collections['HERO BUGGY'];root=B.new('Car',None);s.collection.objects.link(root)
for o in car.objects:
 if not o.parent:o.parent=root
stage=B['Shoreline • turntable'];stage.rotation_euler.z=0
for n in('Beach','Waves','Palms','Islets','Sand grains'):B[n].hide_render=True
s.world.node_tree.nodes['Background'].inputs[1].default_value=.52;s.view_settings.exposure=-.42
p=bpy.context.preferences.addons['cycles'].preferences;kind='METAL' if sys.platform=='darwin' else 'OPTIX';p.compute_device_type=kind;p.get_devices()
for d in p.devices:d.use=d.type==kind
s.cycles.device='GPU';s.cycles.samples=int(os.getenv('SPP','24'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5;s.cycles.sample_clamp_indirect=4
s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=int(os.getenv('PCT','50'));s.render.image_settings.file_format='PNG'
rand=random.uniform;random.seed(43)
def raw(name,verts,faces,mat,smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(bpy.data.materials[mat]);me.polygons.foreach_set('use_smooth',[smooth]*len(faces));o=B.new(name,me);s.collection.objects.link(o);o.parent=stage;return o
def ribbon(name,rows,mat):raw(name,[p for q in rows for p in q],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(rows)-1)],mat)
def cyl(name,a,b,r,m,r2=None,n=10):
 a,b=V(a),V(b);u,v,d=frame(b-a);raw(name,[p+q*(u*cos(t*tau/n)+v*sin(t*tau/n)) for p,q in((a,r),(b,r2 or r)) for t in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[list(range(n))[::-1],list(range(n,2*n))],m)
def beach(y0,W_=52,chips=450,area=(17,-14,9),far=33):
 sh=lambda x:y0+.61*sin(x*.577)+.37*sin(x*1.12)
 ribbon('Strand',[((x,-110,-.012),(x,sh(x),-.012)) for x in range(-W_,W_+1)],'Dune • mica');ribbon('Wash',[((x,sh(x),-.015),(x,sh(x)+1.96,-.041)) for x in range(-W_,W_+1)],'Foreshore')
 for i in range(210):x=rand(-W_*.65,W_*.65);y=rand(y0+2.3,far+y0-8);l=rand(.46,3.98);ribbon('Foam',[((x+l*j/12,y+.12*sin(j*.68),-.019),(x+l*j/12,y+.12*sin(j*.68)+.094*sin(j*pi/12),-.019)) for j in range(13)],'Suds')
 for i in range(chips):x=rand(-area[0],area[0]);y=rand(area[1],area[2]);r=rand(.011,.09);cyl('Chip',(x,y,-.039),(x+.45*r,y,.39*r),r,random.choice(['Stone 0','Stone 3','Stone 4']),r*.61,5)
def palm(x,y,h,lean):
 pt=lambda t:V((x+lean*t**1.59,y+.49*sin(t*4.1),h*t-.155))
 for i in range(15):cyl('Trunk',pt(i/15),pt((i+1)/15),.049*h*(1-i*.034),'Palm bark' if i%3 else 'Palm rings',.044*h*(1-i*.034))
 for j in range(15):
  th=2.399*j;d=polar(th);v=V((d.y,-d.x,0));l=h*rand(.44,.763);b=1.01-j*.068;q=[]
  for k in range(15):t=k/14;w=.118*l*sin(pi*t)**.71*(.36 if random.random()<.21 else 1);c=pt(1)+l*(d*t+Z*t*(b-.78*t));q+=[c+w*v,c+Z*w*.64,c-w*v]
  raw('Palm',q,[(k*3+i,k*3+i+1,k*3+i+4,k*3+i+3) for k in range(14) for i in(0,1)],'Frond '+str(random.randrange(4)),True)
def rocks(x,y=6.5,n=9):
 for j in range(n):a=x+rand(-2.7,2.7);q=y+rand(-1.5,1.5);cyl('Rock',(a,q,-.3),(a+.4,q,rand(.33,1.28)),rand(.8,1.46),'Stone '+str(random.randrange(4)),rand(.4,.8))
def lights(sun,a,b):
 for n,(h,e,z) in(('Surf bounce',a),('Edge',b)):o=B[n];o.location=h;o.data.energy=e;o.data.size=z;o.rotation_euler=(Z*8-V(h)).to_track_quat('-Z','Y').to_euler()
 B['Sun'].rotation_euler=sun
def backdrop(y=76,z=39.55,sc=(6,1,5),cy=61,cz=13,cs=(3,1,3.35)):B['Backdrop'].location.y=y;B['Backdrop'].location.z=z;B['Backdrop'].scale=sc;B['Sky • clouds'].location=(0,cy,cz);B['Sky • clouds'].scale=cs;B['Tidal flat'].scale=(12,12,1)
def shoot(name,loc,tgt,lens,follow=True,fstop=6,near=1.2):
 cam=s.camera;loc=V(loc);tgt=V(tgt);cam.location=loc;cam.rotation_euler=(tgt-loc).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=500;cam.data.dof.use_dof=bool(fstop);cam.data.dof.focus_distance=(tgt-loc).length-near
 if fstop:cam.data.dof.aperture_fstop=fstop
 if follow:stage.rotation_euler.z=atan2(loc.x,-loc.y)
 s.render.filepath=os.path.join(os.path.abspath(os.getenv('OUT','work')),name+'.png');bpy.ops.render.render(write_still=True);print('OUT',name)
def words(t,p,size,mat):
 c=bpy.data.curves.new('Text','FONT');c.body=t;c.font=FONT;c.size=size;c.extrude=.024*size;c.bevel_depth=.005*size;c.align_x='CENTER';o=B.new('Text',c);s.collection.objects.link(o);o.location=p;o.rotation_euler=(radians(80),0,0);c.materials.append(mat)
def plain(n,c):m=bpy.data.materials.new(n);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,);return m
for o in P.values():o.hide_render=True
def guy(kind,x,y,turn,clip=None,t=0,z=0,cap=False,flt=None):
 start();posed(kind,O,0,clip=clip,t=t,cap=cap,flt=(kind=='guard') if flt is None else flt,fine=1.);o=done('Guy',O);P.pop('Guy');bpy.context.scene.collection.objects.unlink(o) if o.name in bpy.context.scene.collection.objects else None
 if o.name not in s.collection.objects:s.collection.objects.link(o)
 o.location=(x,y,z);o.rotation_euler.z=radians(turn);return o
font=lambda:bpy.data.fonts.load(next(f for f in('/System/Library/Fonts/Supplemental/Arial Black.ttf','C:/Windows/Fonts/ariblk.ttf') if os.path.exists(f)))
def wide():beach(30,95,500,(40,-24,8),60);backdrop(130,60,(10,1,8),110,24,(6,1,5));lights((.70,-.34,.5),((-18,-30,30),14000,16),((12,18,30),12000,14))
if W=='hero':
 beach(10.5);lights((.768,-.295,.612),((-8,-10,16),2700,9),((3,8,19),4000,8));backdrop();palm(-15.5,7.5,10.6,2.4);palm(16.8,8,8.6,-1.6);rocks(-15.5,8);rocks(16.8,8)
 m=put(0,0,O,-7);moves.apply(m,'idle',0);m['LP_Head'].rotation_quaternion=moves.rot(9,0,-20);root.location=(-10.0,-6.2,0);root.rotation_euler.z=radians(26)
 guy('guard',-5.2,-13.4,-12,'Run',20);guy('guard',-2.6,-13.8,-24,'Stand',5);guy('muscle',5.6,-10.8,-30,'Flex',10)
 shoot(W,(-13.4,-30.0,3.1),(-.6,-.4,7.5),33.5)
if W.startswith('path'):
 S=W=='path-patrol';gap=19.5;wide();FONT=font();navy_=plain('Navy','203648');red_=plain('Coral','d8342a')
 N=['Double shift','Tough swim caps','Muscle Beach','Belly flop','Beach closed','The Big Hunk'] if S else ['First aid kit','Taxi!','Pit stop','Life jackets','Rescue helicopter','Nobody Gets Left Behind']
 for i in range(6):
  x=(i-2.5)*gap;m=put(i+1 if S else 0,0 if S else i+1,V((x,0,0)),-x*.28);moves.apply(m,*(('flex',.35) if S and i==5 else ('lift',0.) if S and i>1 else ('idle',(i*.5)%3)))
  words(str(i+1),(x*.835,-24.5,.25),2.5,red_ if i in(2,5) else navy_);words(N[i],(x*.80,-30.5,.25),1.28 if len(N[i])<20 else 1.02,red_ if i in(2,5) else navy_)
 car.hide_render=True;s.render.resolution_x=2000;s.render.resolution_y=800
 for x,y,h,l in((-66,22,14,3),(66,23,13,-3)):palm(x,y,h,l)
 shoot(W,(0,-160,27),(0,0,9.2),48.5,False,0)
if W=='moves':
 L=[(0,0,'whistle',.62,'Whistle'),(0,0,'point',.34,'No running!'),(0,0,'throw_ring',.22,'Throw'),(3,0,'lift',.45,'Lift'),(0,3,'pit_stop',.45,'Pit stop'),(0,0,'knocked_out',1.,'Knocked out')];gap=18.5;wide();FONT=font();navy_=plain('Navy','203648');car.hide_render=True
 for i,(a,b,mv,t,txt) in enumerate(L):x=(i-2.5)*gap;put(a,b,V((x,0,0)),-x*.28+(166 if mv=='pit_stop' else 0),(mv,t));words(txt,(x*.82,-26.5,.25),1.5,navy_)
 s.render.resolution_x=2000;s.render.resolution_y=700;shoot(W,(0,-155,26),(0,0,8.0),50,False,0)
if W=='crew':
 beach(9.5,chips=260,area=(12,-5,7));lights((.768,-.295,.612),((-8,-10,12),2200,9),((3,8,14),3000,8));backdrop();palm(-11.5,7,9.6,2.0);rocks(-11.5,7.5)
 with bpy.data.libraries.load(ART+'/surfers/surfer.blend') as (q,b):b.objects=q.objects
 for o in b.objects:s.collection.objects.link(o)
 s.frame_set(1);r=B.new('r',None);s.collection.objects.link(r)
 for o in b.objects:
  if not o.parent:o.parent=r
 r.location=(-3.3,-.3,0);r.rotation_euler.z=radians(10)
 guy('guard',-1.5,0,-2,'Stand',30);guy('guard',.35,.5,-10,'Stand',70,cap=True);guy('muscle',3.0,.4,-14,'Flex',9);guy('hunk',8.9,5.6,-22,'Stand',5);car.hide_render=True;shoot(W,(-2.0,-13.5,2.1),(2.0,0,2.35),40,True,4,.6)
if W=='guard-moves':
 L=[('Run',17,'Slow motion',62),('RunLook',38,'Anybody watching?',30),('Arrive',10,'Belly flop',50),('Block',5,'Nobody gets past',20),('Repair',9,'Repair',45),('Hold',4,'On your roof',40),('GoHome',4,'Time to go home',55)];gap=3.5;beach(12,30,300,(16,-6,8));lights((.768,-.295,.612),((-8,-10,12),2400,9),((3,8,14),3000,8));backdrop();FONT=font();navy_=plain('Navy','203648');car.hide_render=True
 for i,(c,t,txt,a) in enumerate(L):x=(i-3)*gap;guy('guard',x,0,a,c,t);words(txt,(x*.94,-1.9,.04),.30,navy_)
 s.render.resolution_x=2000;s.render.resolution_y=420;shoot(W,(0,-30,5.4),(.25,0,1.12),44,False,0)
if W=='carrying':
 LOOKS={};s.render.resolution_x=2000;s.render.resolution_y=900
 def dude(who,look,M,at):
  k=(who,look)
  if k not in LOOKS:
   f,a=CREW_[who];n='surfer-'+look+'_LOD0' if who=='surfer' else 'tower-breaker_LOD0'
   with bpy.data.libraries.load(D+'/../surfers/'+f+'.blend') as (x,y):y.objects=[n]
   o=y.objects[0];g={q.index:q.name for q in o.vertex_groups};LOOKS[k]=(o,[v.co.copy() for v in o.data.vertices],[[(g[q.group],q.weight) for q in v.groups if q.weight>.004] for v in o.data.vertices])
  o,vs,ws=LOOKS[k];me=o.data.copy();me.vertices.foreach_set('co',[c for p,w in zip(vs,ws) for c in sum(((M[b]@p)*q for b,q in w),V((0,0,0)))]);me.update();q=B.new('Surfer',me);s.collection.objects.link(q);q.matrix_world=at
 at=lambda x,y,t:Matrix.Translation((x,y,0))@Matrix.Rotation(radians(t),4,'Z')
 beach(13,60,260,(20,-6,9));lights((.768,-.295,.612),((-9,-11,14),3000,10),((4,8,16),3600,9));backdrop();car.hide_render=True
 def pair(kind,who,look,g,c,t,x,y,turn,flt=None):guy(kind,x,y,turn,g,t,flt=False);dude(who,look,surfer_move(kind,who,c,t),at(x,y,turn))
 pair('guard','surfer','coco','Grab','Grabbed',15,-8.6,-.2,38);pair('guard','surfer','kip','CarryRun','Carried',34,-5.3,-.4,44);pair('muscle','breaker','','CarryRun','Carried',36,-1.7,.2,40)
 guy('guard',1.7,-.5,30,'Toss',84,flt=False);q=.52;a_=at(1.7,-.5,40);dude('surfer','june',surfer_move('guard','surfer','Flying',15),a_@T3(V(release('guard','surfer'))+V((0,-7.5*q,6.2*q-4.9*q*q))))
 h_=at(10.2,4.6,20);guy('hunk',10.2,4.6,20,'ArmfulRun',36)
 for i,l in enumerate('kip coco finn luna bo june kip'.split()):dude('surfer',l,armful_move('surfer',i,'Armful',36),h_)
 shoot(W,(-1.0,-26,3.0),(.75,0,3.0),40,False,0)
if W=='riders':
 beach(9.5,chips=200,area=(12,-5,7));lights((.768,-.295,.612),((-8,-10,12),2200,9),((3,8,14),3000,8));backdrop();root.location=(0,0,0);root.rotation_euler.z=0
 for x,f in((-.64,5),(.64,20)):guy('guard',x,.40,9 if x>0 else -9,'Hold',f,2.10)
 shoot(W,(-5.4,-8.2,3.0),(0,.1,1.75),42,True,0)
print('OUT done')
