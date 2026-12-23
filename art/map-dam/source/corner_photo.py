"""Pictures of the finished corner. blender -b work/corner.blend -P source/corner_photo.py   VIEWS, PCT, SPP, OUT, GPU=1"""
import bpy,os
from math import *
from mathutils import Matrix,Vector as V
from pathlib import Path
s=bpy.context.scene;want=os.environ.get('VIEWS','').split() or sorted(o.name for o in s.objects if o.type=='CAMERA' and o.get('corner'));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ground=s.objects['Dam • ground']
ht=lambda x,y:ground.ray_cast(V((x,y,90)),V((0,0,-1)))[1].z
with bpy.data.libraries.load(str(Path('../hero-buggy/buggy.blend').resolve())) as (a,b):b.collections=['HERO BUGGY']
car=bpy.data.objects.new('car',None);s.collection.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=bpy.data.collections['HERO BUGGY']
with bpy.data.libraries.load(str(Path('../water-tank/water-tank.blend').resolve())) as (a,b):b.objects=[n for n in a.objects if n.startswith('HT_') and '0' in n.split('_')[1] and 'Blink' not in n]
for o in b.objects:                                                     # the real tank instead of the plain one, healthy
 if o.type=='MESH' and not o.name.startswith('HT_S0123_UCX'):s.collection.objects.link(o)
root=bpy.data.objects.new('tank here',None);s.collection.objects.link(root);root.location=(0,0,26)
for o in b.objects:
 if o.parent is None:o.parent=root
for o in s.objects:
 if o.name.startswith(('Garage','Tank ')) and o.type=='MESH':o.hide_render=True
if os.getenv('GPU'):
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
 for d in p.devices:d.use=d.type=='METAL'
 s.cycles.device='GPU'
s.cycles.samples=int(os.getenv('SPP','24'));s.render.resolution_percentage=int(os.getenv('PCT','100'));s.cycles.max_bounces=5;s.view_settings.exposure=float(os.getenv('EXP',s.view_settings.exposure))
for n in want:
 s.camera=s.objects[n];q=s.camera.get('car');car.hide_render=q is None
 if q is not None:
  a,b,t=q;h=[ht(a+cos(t)*u-sin(t)*w,b+sin(t)*u+cos(t)*w) for u in (1.05,-1.05) for w in (-1,1)];car.location=(a,b,sum(h)/4);car.rotation_euler=(Matrix.Rotation(t+pi/2,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/4.2),3,'X')@Matrix.Rotation(-atan((h[1]+h[3]-h[0]-h[2])/4),3,'Y')).to_euler()
 s.render.filepath=str(Path(os.getenv('OUT','work/corner'),n+'.png').resolve());bpy.ops.render.render(write_still=True)
