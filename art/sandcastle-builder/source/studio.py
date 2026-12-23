# Large pictures on a plain background: studio.py <name> [percent] [samples]   -> ../work/studio-<name>.png. icon makes the sticker for finish_icon.py
import os;exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py'),encoding='utf8').read(),'base','exec'))
NAME=ARGS[0];PCT=int(ARGS[1]) if len(ARGS)>1 else 50;SPP=int(ARGS[2]) if len(ARGS)>2 else 16;D=bpy.data;S=begin();S.render.fps=30
SAND=dict(coast=(.60,.44,.28,1),desert=(.55,.25,.11,1),dam=(.34,.40,.24,1),blue=(.40,.50,.60,1))
def take(file,meshes,clip_,f,rig):
 with D.libraries.load(ROOT+'/%s.blend'%file) as (a,b):b.objects=[n for n in a.objects if n in meshes or n==rig];b.actions=[n for n in a.actions if n==clip_]
 c=D.collections.new('take');S.collection.children.link(c);o=[x for x in b.objects if x];[c.objects.link(x) for x in o];arm=next(x for x in o if x.type=='ARMATURE');act=b.actions[0];arm.animation_data_create();arm.animation_data.action=act;arm.animation_data.action_slot=act.slots[0];S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();ms=[]
 for x in o:
  if x.type=='MESH':x.hide_render=False;x.hide_viewport=False;x.hide_set(False);ms.append(D.meshes.new_from_object(x.evaluated_get(g),depsgraph=g))
 D.batch_remove(o);D.collections.remove(c);return ms
OUT_=[]
def put(ms,M):
 for m in ms:o=D.objects.new('x',m);S.collection.objects.link(o);o.matrix_world=M;OUT_.append(o)
def him(p,clip_,f,x=0,y=0,a=0,s=1.1,d=0):put(take('builder-'+p,['builder_LOD%d'%d],clip_,f,'surfer-crowd'),T((x,y,0),(0,0,a),s))
def hotel(p,clip_,f,st='open',x=0,y=0,a=0,d=0):put(take('hotel-'+p,['hotel_%s_LOD%d'%(k,d) for k in st.split('+')],clip_,f,'hotel'),T((x,y,0),(0,0,a)))
HIS=(1.13,-3.45,180)
# name: place, what stands there, from the side, from above, looked at, width in metres, height : width
V_={
 'builder':('blue',lambda:(him('coast','Build_Proud',24,-2.2,0,14),him('coast','Build_Run',5,.35,0,-22),him('coast','Build_Dig',20,2.15,.2,-40)),0,7,(0,0,1.45),7.3,.60),
 'face':('blue',lambda:him('coast','Build_Proud',24,0,0,0),20,4,(0,-.1,1.72),2.05,1.0),
 'back':('blue',lambda:him('coast','Build_Run',5,0,0,0),158,8,(.05,0,1.65),3.9,1.0),
 'hotel':('blue',lambda:(hotel('coast','Hotel_Flag',57),him('coast','Build_Proud',57,*HIS)),28,12,(.1,-.6,1.95),8.2,.75),
 'door':('blue',lambda:hotel('coast','Hotel_Open',9),14,12,(.1,-2.2,1.05),3.9,.75),
 'sign':('blue',lambda:hotel('coast','Hotel_Open',9),18,8,(.25,-1.0,3.2),4.6,.75),
 'desert':('desert',lambda:(hotel('desert','Hotel_Open',9),him('desert','Build_Proud',24,3.75,-3.1,20)),24,9,(.75,-.6,1.95),9.0,.70),
 'dam':('dam',lambda:(hotel('dam','Hotel_Open',9),him('dam','Build_Proud',24,3.75,-3.1,20)),24,9,(.75,-.6,1.95),9.0,.70),
 'desert-him':('desert',lambda:him('desert','Build_Proud',24,0,0,0),18,5,(.22,0,1.42),3.5,1.0),
 'dam-him':('dam',lambda:him('dam','Build_Proud',24,0,0,0),18,5,(.22,0,1.42),3.5,1.0),
 'stages':('blue',lambda:(hotel('coast','Hotel_Open',1,'heap',-10.8,0,24),hotel('coast','Hotel_Open',1,'half',-3.6,0,24),hotel('coast','Hotel_Open',1,'open',3.6,0,24),hotel('coast','Hotel_Open',1,'rubble',10.8,0,24)),0,16,(0,0,1.7),29,.24),
 'break':('blue',lambda:[hotel('coast','Hotel_Break_Left',f,'open+rubble',x,0,0) for f,x in((5,-13.0),(12,-4.0),(20,5.0))],0,12,(-.5,0,2.3),33,.24),
 'moves':('blue',lambda:[him('coast',c,f,x,0,a) for c,f,x,a in(('Build_Dig',20,-9.0,-40),('Build_Proud',57,-5.9,70),('Build_Attack',14,-3.4,38),('Build_Attack',19,-.7,62),('Build_Cry',52,2.0,20),('Build_Down',28,4.4,10),('Build_Down',45,6.7,0),('Build_Down',78,9.3,40))],0,8,(.6,0,1.5),24,.2),
}
if NAME=='icon':
 # him in front of his hotel, no floor
 hotel('coast','Hotel_Open',9,x=-1.3,y=2.8,a=-6);him('coast','Build_Proud',24,.95,-3.4,8,2.55);az,el,look,wide,tall,pl=0,5,(0,0,2.9),9.2,1,'coast'
else:pl,make_,az,el,look,wide,tall=V_[NAME];make_()
bpy.context.view_layer.update();look=V(look);v=V((sin(radians(az))*cos(radians(el)),-cos(radians(az))*cos(radians(el)),sin(radians(el))))
c=D.cameras.new('c');o=D.objects.new('c',c);S.collection.objects.link(o);S.camera=o;c.lens=70;c.clip_end=2000;o.location=look+v*wide/36*70;o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
def soft(a,e,energy,colour,w):
 q=V((sin(radians(a))*cos(radians(e)),-cos(radians(a))*cos(radians(e)),sin(radians(e))));l=D.lights.new('L','AREA');k=max(wide,3)*(1 if tall>.4 else .5)*1.3;l.shape='DISK';l.size=k*w;l.energy=energy*k*k;l.color=colour;x=D.objects.new('L',l);S.collection.objects.link(x);x.location=look+q*k*2.2;x.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler()
if tall>.4:soft(az-42,40,38,(1,.95,.87),1.0);soft(az+58,16,13,(.80,.90,1),1.4);soft(az+172,46,34,(1,1,1),.9)
else:
 l=D.lights.new('L','SUN');l.energy=3.6;l.angle=.12;l.color=(1,.95,.87);x=D.objects.new('L',l);S.collection.objects.link(x);x.rotation_euler=(radians(48),0,radians(-38))
S.world=D.worlds.new('w');S.world.use_nodes=True;w=S.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.80,.88,1,1);w.inputs[1].default_value=.55 if tall>.4 else .75
if NAME!='icon':
 n=24;R_=60.;prof=[(-R_*2,0)]+[(R_+30*sin(t),30-30*cos(t)) for t in [pi/2*k/n for k in range(n+1)]]+[(R_+30,260)];g=D.meshes.new('floor');g.from_pydata([(x,y,z) for y,z in prof for x in(-400,400)],[],[(2*k,2*k+1,2*k+3,2*k+2) for k in range(len(prof)-1)]);g.polygons.foreach_set('use_smooth',[True]*len(g.polygons));f=D.objects.new('floor',g);S.collection.objects.link(f);f.rotation_euler.z=radians(az);f.location.z=-.004
 m=D.materials.new('floor');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs[0].default_value=SAND[pl];p.inputs['Roughness'].default_value=.95;g.materials.append(m)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SPP;S.cycles.use_denoising=True;S.cycles.max_bounces=5;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.32
X_=1600 if tall>.4 else 2400;S.render.resolution_x=X_;S.render.resolution_y=int(X_*tall);S.render.resolution_percentage=PCT;S.render.image_settings.file_format='PNG'
if NAME=='icon':S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';S.render.resolution_x=S.render.resolution_y=1000
S.render.filepath=ROOT+'/work/'+('icon_sandcastle-builder' if NAME=='icon' else 'studio-'+NAME)+'.png';bpy.ops.render.render(write_still=True)
