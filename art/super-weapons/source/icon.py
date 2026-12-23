# Transparent render for an icon: icon.py pinball|tsunami. finish_icon.py adds the seal and the outlines
import os,sys;D_=os.path.dirname(os.path.abspath(__file__));exec(open(D_+'/kit.py').read())
SET=sys.argv[-1];D=bpy.data;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.fps=30
with D.libraries.load(ROOT+'/%s.blend'%SET) as (x,y):y.objects=[n for n in x.objects if n not in('Key','Rim')]
for o in y.objects:S.collection.objects.link(o);o.hide_render=True
O={o.name.split('.')[0]:o for o in y.objects}
def still(mesh,clip,f,M):
 o=O[mesh];a=o.find_armature()
 for t in a.animation_data.nla_tracks:t.mute=t.name!=clip
 S.frame_set(f);bpy.context.view_layer.update();me=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));r=a
 while r.parent:r=r.parent
 me.transform(r.matrix_world.inverted()@o.matrix_world);n=D.objects.new(mesh+' icon',me);S.collection.objects.link(n);n.matrix_world=M;return n
if SET=='pinball':obs=[still('Boing_Mesh','Boing_Bounce',4,T(r=(2,-4,12)))];az,el=0,6
else:exec(open(D_+'/icon_%s.py'%SET.replace('-','_')+'').read())
def sun(r,e,c,a):l=D.lights.new('L','SUN');l.energy=e;l.color=c;l.angle=a;o=D.objects.new('L',l);S.collection.objects.link(o);o.rotation_euler=[radians(x) for x in r]
sun((46,0,-34),4.0,(1,.94,.84),.25);sun((58,0,55),1.3,(.75,.88,1),.6);sun((-62,0,20),3.2,(.8,.95,1),.3)
S.world=D.worlds.new('w');S.world.use_nodes=True;q=S.world.node_tree.nodes['Background'];q.inputs[0].default_value=(.72,.85,1,1);q.inputs[1].default_value=.75
S.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX';p.get_devices()
for d in p.devices:d.use=d.type!='CPU'
S.cycles.device='GPU';S.cycles.samples=32;S.cycles.use_denoising=True;S.cycles.max_bounces=5;S.render.film_transparent=True;S.render.resolution_x=S.render.resolution_y=768;S.render.image_settings.color_mode='RGBA';S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.22
v=V((sin(radians(az))*cos(radians(el)),-cos(radians(az))*cos(radians(el)),sin(radians(el))));c=D.cameras.new('i');cam=D.objects.new('i',c);S.collection.objects.link(cam);S.camera=cam;c.lens=85;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();R3=cam.rotation_euler.to_matrix().transposed()
L=[R3@(o.matrix_world@w.co) for o in obs for w in o.data.vertices];mid=V([(min(a[k] for a in L)+max(a[k] for a in L))/2 for k in range(3)]);h=max(max(a[k] for a in L)-min(a[k] for a in L) for k in(0,1));dist=h/2/(18/85)*1.16+(max(a.z for a in L)-mid.z);cam.location=R3.transposed()@mid+v*dist;c.clip_end=500
S.render.filepath=ROOT+'/work/icon-%s.png'%SET;render_retry();print('OUT icon')
