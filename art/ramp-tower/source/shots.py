"""Final pictures on the beach set of the other towers.   sh run.sh "kicker hero" shots.py hero|path-stunt|path-kick|moves   env: PCT SPP OUT"""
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
 c=bpy.data.curves.new('Text','FONT');c.body=t;c.font=FONT;c.size=size;c.extrude=.06;c.bevel_depth=.012;c.align_x='CENTER';o=B.new('Text',c);s.collection.objects.link(o);o.location=p;o.rotation_euler=(radians(80),0,0);c.materials.append(mat)
def plain(n,c):m=bpy.data.materials.new(n);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,);return m
for o in P.values():o.hide_render=True
if W=='hero':
 beach(10.5);lights((.768,-.295,.612),((-8,-10,16),2700,9),((3,8,19),4000,8));backdrop();palm(-15.5,7.5,10.6,2.4);palm(16.5,8,8.6,-1.6);rocks(-15.5,8);rocks(16.5,8)
 m=put(0,0,O,0);m['KK_Head'].rotation_quaternion=moves.rot(*map(float,os.getenv('HEAD','17,0,-30').split(',')));m['KK_Jaw'].rotation_quaternion=moves.rot(float(os.getenv('JAW','10')));root.location=(-9.6,-7.2,0);root.rotation_euler.z=radians(24);shoot(W,(-13.8,-29.5,2.9),(-.75,-.4,7.85),33)
if W.startswith('path'):
 S=W=='path-stunt';gap=17.5;beach(30,95,500,(40,-24,8),60);backdrop(130,60,(10,1,8),110,24,(6,1,5));lights((.70,-.34,.5),((-18,-30,30),14000,16),((12,18,30),12000,14))
 FONT=bpy.data.fonts.load(next(f for f in('/System/Library/Fonts/Supplemental/Arial Black.ttf','C:/Windows/Fonts/ariblk.ttf') if os.path.exists(f)));navy_=plain('Navy','203648');red_=plain('Coral','f04b26')
 N=['Springy ramp','Score cards','Ring of fire','Ooooh!','Stunt team','Perfect Ten'] if S else ['Better aim','Heavy coconuts','Bowling kick','One-two','Heavy bowling','Golden Boot']
 for i in range(6):
  x=(i-2.5)*gap;m=put(i+1 if S else 0,0 if S else i+1,V((x,0,0)),-x*.30);moves.apply(m,'idle',(i*.5)%3);words(str(i+1),(x*.835,-24.5,.25),2.5,red_ if i in(2,5) else navy_);words(N[i],(x*.80,-30.5,.25),1.35,red_ if i in(2,5) else navy_)
 root.location=(-2.6*gap-8.5,-7,0);root.rotation_euler.z=radians(24);s.render.resolution_x=2000;s.render.resolution_y=860
 for x,y,h,l in((-60,22,14,3),(60,23,13,-3)):palm(x,y,h,l)
 shoot(W,(0 if S else 2.2,-148,26),(0 if S else 2.2,0,9.6 if S else 7.4),50 if S else 48.5,False,0)
if W=='moves':
 L=[(0,0,'shoot',.45,'Reload'),(0,0,'score',.7,'Score'),(0,0,'cover_eyes',1.1,'Bad landing'),(0,3,'kick',.36,'Kick'),(0,4,'one_two',.62,'One-two'),(0,0,'knocked_out',1.,'Knocked out')];gap=17.5
 beach(30,95,500,(40,-24,8),60);backdrop(130,60,(10,1,8),110,24,(6,1,5));lights((.70,-.34,.5),((-18,-30,30),14000,16),((12,18,30),12000,14));navy_=plain('Navy','203648')
 FONT=bpy.data.fonts.load(next(f for f in('/System/Library/Fonts/Supplemental/Arial Black.ttf','C:/Windows/Fonts/ariblk.ttf') if os.path.exists(f)));car.hide_render=True
 for i,(a,b,mv,t,txt) in enumerate(L):x=(i-2.5)*gap;m=put(a,b,V((x,0,0)),-x*.30,(mv,t),6 if mv=='score' else None);words(txt,(x*.82,-26.5,.25),1.5,navy_)
 s.render.resolution_x=2000;s.render.resolution_y=700;shoot(W,(0,-148,26),(0,0,6.6),50,False,0)
