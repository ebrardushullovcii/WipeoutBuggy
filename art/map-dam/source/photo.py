"""Pictures from the saved cameras, each with the lake of its stage and the buggy in the driver's seats. VIEWS, PCT, SPP, OUT and GPU=1 are optional."""
import bpy,os,json
from math import *
from mathutils import Matrix,Vector as V
from pathlib import Path
s=bpy.context.scene;seats={n:(a,b,radians(q)) for n,a,b,q,*_ in json.loads(s['seats'])};stage=json.loads(s['stage'])
want=os.environ.get('VIEWS','').split() or sorted(o.name for o in s.objects if o.type=='CAMERA')
lakes={k:s.objects['Lake preview %d'%k] for k in range(1,5)};waves={k:s.objects['Ultimate wave %d'%k] for k in range(1,6)}
for o in lakes.values():o.hide_viewport=True                             # so the car stands on the ground, not on the lake
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ht=lambda x,y:s.ray_cast(dg,V((x,y,90)),V((0,0,-1)))[1].z
places={n:[ht(a+cos(q)*t-sin(q)*w,b+sin(q)*t+cos(q)*w) for t in (1.05,-1.05) for w in (-1,1)] for n,(a,b,q) in seats.items() if n in want};cars={}
if places:
 with bpy.data.libraries.load(str(Path('../hero-buggy/buggy.blend').resolve())) as (a,b):b.collections=['HERO BUGGY']
for n,h in places.items():
 a,b,q=seats[n];c=bpy.data.objects.new('car '+n,None);s.collection.objects.link(c);c.instance_type='COLLECTION';c.instance_collection=bpy.data.collections['HERO BUGGY'];c.location=(a,b,sum(h)/4)
 c.rotation_euler=(Matrix.Rotation(q+pi/2,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/4.2),3,'X')@Matrix.Rotation(-atan((h[1]+h[3]-h[0]-h[2])/4),3,'Y')).to_euler();cars[n]=c
if os.getenv('GPU'):
 p=bpy.context.preferences.addons['cycles'].preferences
 for kind in ('OPTIX','CUDA','METAL'):
  try:p.compute_device_type=kind;p.get_devices()
  except TypeError:continue
  if any(d.type==kind for d in p.devices):break
 for d in p.devices:d.use=d.type==kind
 s.cycles.device='GPU'
s.cycles.samples=int(os.getenv('SPP','16'));s.render.resolution_percentage=int(os.getenv('PCT','100'))
for n in want:
 s.camera=s.objects[n]
 for k,c in cars.items():c.hide_render=k!=n
 for group in (lakes,waves):
  for k,o in group.items():o.hide_viewport=False;o.hide_render=k!=stage[n]
 for o in s.objects:
  if o.name.startswith('King stand-in'):o.hide_render=stage[n]!=5
 s.render.filepath=str(Path(os.getenv('OUT','work/photos'),n+'.png').resolve());bpy.ops.render.render(write_still=True)
