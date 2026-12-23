# Large pictures on a plain background, from the finished files: studio.py <view> [px] [samples] -> work/studio-<view>.png     icon -> work/icon_lullaby-singer.png
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());D=bpy.data;NAME=ARGS[0];PX=int(ARGS[1]) if len(ARGS)>1 else 1600;SPP=int(ARGS[2]) if len(ARGS)>2 else 48
C_,D_,A_='lullaby-coast','lullaby-desert','lullaby-dam';L0='surfer-lullaby_LOD0'
# view: pieces (file, mesh, clip, frame, x, y, turned), azimuth, height, middle (None: of everything), size of the view in metres (None: everything), width : height
VIEWS={
 'singer':([(C_,L0,'Sing_Song',8,0,0,0)],16,3,None,None,.8),
 'face':([(C_,L0,'Sing_Song',12,0,0,0)],14,2,(.02,-.1,1.56),1.62,1.25),
 'back':([(C_,L0,'Sing_Song',1,0,0,0)],178,5,(0,0,1.10),1.75,1.25),
 'moon':([(C_,L0,'Sing_Song',18,0,0,0)],8,-3,(0,-.14,3.02),2.35,1.25),
 'heart':([(C_,L0,'Sing_High',50,0,0,0)],22,3,None,None,.8),
 'looks':([(C_,L0,'Sing_Song',8,-2.0,0,14),(D_,L0,'Sing_Song',22,0,0,8),(A_,L0,'Sing_Song',38,2.0,0,0)],0,3,None,None,1.45),
 'desert':([(D_,L0,'Sing_Song',10,-1.0,0,18),(D_,L0,'Sing_Song',40,1.0,0,182)],0,4,(0,0,1.15),3.7,1.5),
 'dam':([(A_,L0,'Sing_Song',10,-1.0,0,18),(A_,L0,'Sing_Song',40,1.0,0,182)],0,4,(0,0,1.15),3.7,1.5),
 'ending':([(C_,L0,'Sing_Down',74,0,0,0)],-62,24,None,None,1.5),
 'moves':([(C_,L0,'Sing_Run',5,-7.2,0,-28),(C_,L0,'Sing_Song',16,-4.8,0,16),(C_,L0,'Sing_High',50,-2.4,0,16),(C_,L0,'Sing_Bow',30,0,0,-34),(C_,L0,'Sing_Attack',21,2.5,0,-40),(C_,L0,'Sing_Down',11,6.0,0,-34),(C_,L0,'Sing_Down',74,8.6,0,62)],0,6,None,None,3.6),
 'versions':([(C_,'surfer-lullaby_LOD%d'%i,'Sing_Song',8,i*2.0,0,14) for i in range(4)],0,3,None,None,1.9),
 'nightcap':([('sleep','nightcap_LOD0','Cap_Sleep',20,0,0,0)],-24,8,None,None,1.25),
 'zzz':([('sleep','zzz_LOD0','Zzz_Loop',18,0,0,0)],22,4,None,None,.8),
 'icon':([(C_,L0,'Sing_Song',12,0,0,0)],20,4,None,None,1),
}
IT,AZ,EL,TARGET,VIEW,ASPECT=VIEWS[NAME];AZ_=AZ
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.fps=30;out=[]
for file,mesh,clip_,f,x,y,r in IT:
 rig_={'nightcap_LOD0':'nightcap','zzz_LOD0':'zzz'}.get(mesh,'surfer-crowd')
 with D.libraries.load(ROOT+'/%s.blend'%file) as (a,b):b.objects=[mesh,rig_];b.actions=[clip_]
 o,g=b.objects;[S.collection.objects.link(q) for q in(o,g)];o.hide_render=False;g.animation_data_create();g.animation_data.action=b.actions[0];g.animation_data.action_slot=b.actions[0].slots[0];S.frame_set(f);bpy.context.view_layer.update();m=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.transform(T((x,y,0),(0,0,-r)));out.append(m);D.batch_remove([o,g])
collection('show')
for m in out:COL.objects.link(D.objects.new('v',m))
P=[v.co.copy() for m in out for v in m.vertices];a,e=radians(AZ),radians(EL);v=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));q=(-v).to_track_quat('-Z','Y').to_matrix();R_,U_=q@X,q@Y
def fit():
 h=[p.dot(R_) for p in P];w=[p.dot(U_) for p in P];mid=sum(P,V((0,0,0)))/len(P);return mid+R_*((min(h)+max(h))/2-mid.dot(R_))+U_*((min(w)+max(w))/2-mid.dot(U_)),max(max(h)-min(h),(max(w)-min(w))*ASPECT)
t,big=fit();t=V(TARGET) if TARGET else t;view=VIEW or big*1.10;S.world=D.worlds.new('w');S.world.use_nodes=True;w=S.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.80,.88,1,1);w.inputs[1].default_value=.55
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SPP;S.cycles.use_denoising=True;S.cycles.max_bounces=6;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.32
if NAME!='icon':
 # floor and wall in one sweep, so there is no horizon
 k=max(.12,big/9);n=24;prof=[(-60,0)]+[(9+8*sin(pi/2*i/n),8-8*cos(pi/2*i/n)) for i in range(n+1)]+[(17,90)];g=D.meshes.new('floor');g.from_pydata([(x*k,y*k,z*k) for y,z in prof for x in(-150,150)],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]);g.polygons.foreach_set('use_smooth',[True]*len(g.polygons));o=D.objects.new('floor',g);COL.objects.link(o);o.rotation_euler.z=a;o.location.z=min(0,min(p.z for p in P))-.002
 m=D.materials.new('floor');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(.27,.38,.50,1);b.inputs['Roughness'].default_value=.95;g.materials.append(m)
def soft(az,el,energy,colour,width):
 z=max(view,big*.6)*1.3;a_,e_=radians(az),radians(el);d=V((sin(a_)*cos(e_),-cos(a_)*cos(e_),sin(e_)));l=D.lights.new('L','AREA');l.shape='DISK';l.size=z*width;l.energy=energy*z*z;l.color=colour;o=D.objects.new('L',l);COL.objects.link(o);o.location=t+d*z*2.2;o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
soft(AZ-42,40,38,(1,.95,.87),1.0);soft(AZ+58,16,13,(.80,.90,1),1.4);soft(AZ+172,46,34,(1,1,1),.9)
c=D.cameras.new('c');cam=D.objects.new('c',c);COL.objects.link(cam);S.camera=cam;c.lens=85;c.clip_start=.01;c.clip_end=3000;cam.location=t+v*view*85/36;cam.rotation_euler=q.to_euler();S.render.resolution_x=PX if ASPECT>=1 else round(PX*ASPECT);S.render.resolution_y=round(PX/ASPECT) if ASPECT>=1 else PX
if ASPECT<1:c.sensor_fit='HORIZONTAL'
if NAME=='icon':S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA'
S.render.filepath=WORK+('/icon_lullaby-singer.png' if NAME=='icon' else '/studio-%s.png'%NAME);bpy.ops.render.render(write_still=True);print('RESULT',NAME)
