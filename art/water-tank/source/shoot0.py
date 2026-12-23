# quick turntable previews on a neutral ground
import os,sys
exec(open(os.path.dirname(os.path.abspath(__file__))+'/build.py').read())
def sky():
 w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.72,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
 l=bpy.data.lights.new('sun','SUN');l.energy=4.2;l.angle=.03;l.color=(1,.88,.72);o=bpy.data.objects.new('sun',l);S.collection.objects.link(o);o.rotation_euler=(radians(48),0,radians(-38))
 me=bpy.data.meshes.new('g');me.from_pydata([(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[],[(0,1,2,3)]);m=bpy.data.materials.new('g');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.28,.42,.12,1);me.materials.append(m);S.collection.objects.link(bpy.data.objects.new('g',me))
sky()
c=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',c);S.collection.objects.link(cam);S.camera=cam
pr=bpy.context.preferences.addons['cycles'].preferences if 'cycles' in bpy.context.preferences.addons else None
S.render.engine='CYCLES'
pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices()
for d in pr.devices:d.use=d.type=='METAL'
S.cycles.device='GPU';S.cycles.samples=int(os.getenv('SPP','12'));S.cycles.use_denoising=True;S.cycles.max_bounces=5;S.cycles.transparent_max_bounces=12
S.render.resolution_x=1600;S.render.resolution_y=1000;S.render.resolution_percentage=int(os.getenv('PCT','50'))
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
V0={'front':((-14,-62,7),(0,0,13),38),'q':((34,-52,13),(0,0,12.5),36),'side':((62,-4,12),(0,0,12.5),36),'back':((-30,55,12),(0,0,12.5),36),'top':((12,-34,62),(0,-1,8),36),'mouth':((-3,-31,3.4),(0,-8,5),30),'hi':((-20,-46,40),(-2,-3,23),52),'gl':((16,-38,17),(0,-3,21),45),'wv':((-9,-26,33),(-3,-3,24),42),'wv2':((14,-30,30),(-2,-3,23.5),42),'face':((-4,-40,13),(0,-8,16.5),50),'in':((0,-9,3),(0,6,3),20)}
for it in os.getenv('VIEWS','front:0').split(','):
 n,k=it.split(':');show(int(k),float(os.getenv('DOORS','1')));l,t,f=V0[n];cam.location=l;cam.rotation_euler=(V(t)-V(l)).to_track_quat('-Z','Y').to_euler();c.lens=f
 S.render.filepath=D+f'/work/p_{n}{k}.png';bpy.ops.render.render(write_still=True)
