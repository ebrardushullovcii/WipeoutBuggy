"""Read physical placements & gameplay markers from a saved track, without rebuilding it."""
from pathlib import Path
import sys, bpy, json
from mathutils import Vector as V
import numpy as np
sys.path.insert(0,str(Path('source').resolve()))
from route import line, cuts, cutlen, L
mode=sys.argv[-1]
file=Path('work/before/race-coast.blend' if mode=='before' else 'race-coast.blend')
bpy.ops.wm.open_mainfile(filepath=str(file.resolve()))
s=bpy.context.scene
s.frame_set(1)
snapshot={'collections':[c.name for c in s.collection.children],'markers':{},'spans':{},'solids':[],'decks':{},'counts':{}}
for col in s.collection.children:
 group=col.name[:2]
 for o in col.objects:
  if group=='10':
   snapshot['markers'][o.name]=[list(o.location),list(o.rotation_euler),dict(o.items())]
  if group=='09':
   snapshot['spans'][o.name]=[list(o.location),list(o.rotation_euler)]
  if o.type!='MESH':continue
  n=o.data.name
  k=n.split(' ')[0].split('_')[0]
  snapshot['counts'][k]=snapshot['counts'].get(k,0)+1
  if group=='02' and ('boardwalk' in n or 'Kick ' in n or 'Runout ' in n or 'Salt road' in n):
   p=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',p)
   snapshot['decks'][n]=list(o.dimensions)
   np.save('work/'+mode+'-'+n.split(' •')[0]+('.'+n.split(' • ')[1] if n.startswith('Salt road') else '')+'.npy',p.reshape(-1,3))
  if group not in ('04','05','07'):continue
  if n.startswith(('Wax','Myrtle','Agave','Saguaro','Prickly','Heliconia','Rescue','Quay','Parasol')):continue
  def solid(x,y,r,lo,hi,kind):
   snapshot['solids'].append([round(v,4) for v in (x,y,r,lo,hi)]+[kind])
  x,y,z=o.location
  if n.startswith(('Coconut','Palm')):
   solid(x,y,.51*o.scale.x,z,z+4*o.scale.z,'trunk')
  elif n.startswith(('Duck derby','Breakaway','Needle','Flume')):
   # Get uprights directly from the scene, including bridge piles at both verges.
   coords=np.array([tuple(v.co) for v in o.data.vertices])
   if n.startswith(('Needle','Flume')):
    i=int(n.startswith('Flume'))
    a=cuts[i][0];dx,dy,th=line(a)
    pts=coords[coords[:,2]<-1 if not i else coords[:,2]<8]
    if not len(pts):continue
    from math import cos,sin
    along=(pts[:,0]-dx)*cos(th)+(pts[:,1]-dy)*sin(th)
    for d in np.linspace(0,cutlen(i),27):
     near=pts[abs(along-d)<.4]
     for side in [-1,1]:
      sub=near[((near[:,0]-dx)*sin(th)-(near[:,1]-dy)*cos(th))*side>0]
      if len(sub):
       u,v,_=sub.mean(axis=0);solid(u,v,.284,-30,float(coords[:,2].max()),'pile')
   else:
    low=coords[coords[:,2]<1.8]
    for sign in [-1,1]:
     for fore in ([-1,1] if n.startswith('Breakaway') else [0]):
      pts=low[(low[:,0]*sign>0)&(low[:,1]*fore>=0)]
      u,v=pts[:,:2].mean(axis=0);p=o.matrix_world@V((u,v,0))
      solid(p.x,p.y,.75,z-5,z+6,'support')
  elif n.startswith(('Boathouse','Sunbreak Light','Redwater','Tuff','Ironstone','Reef runner')):
   # Circumscribed XY proxy, bounded vertically. Distant decor only matters if it can reach the car.
   corners=np.array([tuple(o.matrix_world@V(c)) for c in o.bound_box])
   lo=corners.min(axis=0);hi=corners.max(axis=0)
   cen=(hi+lo)/2
   if group=='04':
    radius=.5*max(o.dimensions.x,o.dimensions.y)
   else:radius=np.linalg.norm(o.dimensions[:2])*.5
   solid(*cen[:2],radius,lo[2],hi[2],k)
Path('work/'+mode+'.json').write_text(json.dumps(snapshot,indent=1,ensure_ascii=False))
print(mode,len(snapshot['markers']),len(snapshot['solids']),snapshot['counts'])
