"""Pictures from the saved cameras, with the buggy at every driver's seat. VIEWS, PCT, SPP, OUT and GPU=1 are optional."""
import bpy,os,json
from math import *
from mathutils import Matrix,Vector as V
from pathlib import Path
s=bpy.context.scene;ground=s.objects['Redwater • ground'];dg=bpy.context.evaluated_depsgraph_get()
def ht(x,y):
 best=s.ray_cast(dg,V((x,y,60)),V((0,0,-1)));return best[1].z
seats={n:(a,b,radians(q)) for n,a,b,q,_ in json.loads(s['seats'])}
want=os.environ.get('VIEWS','').split() or sorted(o.name for o in s.objects if o.type=='CAMERA')
places={n:[ht(a+cos(q)*t-sin(q)*w,b+sin(q)*t+cos(q)*w) for t in (1.05,-1.05) for w in (-1,1)] for n,(a,b,q) in seats.items() if n in want}
with bpy.data.libraries.load(str(Path('../hero-buggy/buggy.blend').resolve())) as (a,b):b.collections=['HERO BUGGY']
cars={}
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
s.cycles.samples=int(os.getenv('SPP','12'));s.render.resolution_percentage=int(os.getenv('PCT','100'))
for n in want:
 s.camera=s.objects[n];s.render.resolution_x,s.render.resolution_y=(1722,1290) if n=='plan' else (1600,900)
 for k,c in cars.items():c.hide_render=k!=n
 s.render.filepath=str(Path(os.getenv('OUT','renders'),n+'.png').resolve());bpy.ops.render.render(write_still=True)
