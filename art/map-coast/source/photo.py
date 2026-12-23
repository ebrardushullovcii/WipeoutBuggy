import bpy,os,sys,random as ran
from mathutils import Vector as V,Matrix
from functools import lru_cache
sys.path.insert(0,os.path.abspath('source'))
from roundland import *
s=bpy.context.scene;data=bpy.data
actor=next(c for c in s.collection.children if c.name.startswith('08'))
def part(file,start,end):
 t=open('source/'+file+'.py',encoding='utf8').read();return t[t.index(start):t.index(end,t.index(start))]
exec(part('make','ran.seed(867)','def coll'))
exec(part('make','def obj','def mesh'))
views=os.environ.get('VIEWS','overview').split()
import seats
seat={n:(n,a,b,radians(q)) for n,a,b,q,_ in seats.spots}
if 'BEFORE' in os.environ:     # the old map has no seat cameras
 exec(part('daylight','def view(','view('+"'tank'"));cams=next(c for c in s.collection.children if c.name[:2]=='10')
 for n,p0,t0,lens in seats.views(height):view(n,p0,t0,lens)
if any(name in views for name in [*seat,'tank','loot','gate','defense','build-group']):
 exec(part('finish','def loadasset','for o in loadasset'))
 exec(part('finish',"with bpy.data.libraries.load(os.path.abspath('../hero",'car1=chase'))
 for name,a,b,ang in [('tank',31.5,60,pi/2-.024),('loot',131,-19.2,-pi/2),('gate',176.6,144,.07),('defense',58.6,64,-1.75),('build-group',-83.5,132.5,.2),*seat.values()]:
  if name in views:chase(a,b,ang,name+' • car')
if 'defense' in views or 'build-group' in views:exec(open('source/siege.py',encoding='utf8').read())
if os.getenv('GPU'):
 p=bpy.context.preferences.addons['cycles'].preferences;
 for kind in ('OPTIX','CUDA','METAL'):
  try:p.compute_device_type=kind;p.get_devices()
  except TypeError:continue
  if any(d.type==kind for d in p.devices):break
 for d in p.devices:d.use=d.type==kind
s.cycles.device='GPU' if os.getenv('GPU') else 'CPU';s.cycles.max_bounces=3
s.cycles.samples=int(os.getenv('SPP','2'));s.render.resolution_percentage=int(os.getenv('PCT','36'))
s.cycles.use_adaptive_sampling=False
for name in views:
 s.camera=data.objects[name]
 for o in actor.objects:o.hide_render=not o.name.startswith(name+' •')
 far=name in ('overview','plan')
 for o in data.objects:
  if o.name.startswith('Cumulus'):o.hide_render=far
 s.world.mist_settings.start=640 if far else 22
 s.world.mist_settings.depth=2000 if far else 374
 s.render.filepath=os.path.abspath(os.getenv('OUT','work')+'/'+name+'.png')
 bpy.ops.render.render(write_still=True)
