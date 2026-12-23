from mathutils.bvhtree import BVHTree
from collections import defaultdict
cars={}
for nm in [i.name for i in bpy.data.collections['HERO BUGGY'].objects if i.type=='MESH']:
 obj=bpy.data.objects[nm]
 vs=[obj.matrix_world@v.co for v in obj.data.vertices]
 cars[nm]=(BVHTree.FromPolygons(vs,[p.vertices[:] for p in obj.data.polygons]),obj)
rig.animation_data.action=looping;hit=defaultdict(list)
for frame_id in range(1,50,int(os.getenv('STRIDE','4'))):
 sc.frame_set(frame_id)
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 evs=[v.co.copy() for v in ev.data.vertices]
 t=BVHTree.FromPolygons(evs,faces)
 for nm,(col,obj) in cars.items():
  for i,j in t.overlap(col):
   va=faces[i][0];tag=tags[va];c=obj.data.materials[obj.data.polygons[j].material_index].name[:2]
   a=(evs[va]*1000);b=weights[va]
   if type(b)!=str:b=next(iter(b))
   hit[(nm,c,tag,b)].append((frame_id,*map(round,a)))
for k,v in sorted(hit.items()):
 print('HIT',k,len(v),[(min(x),max(x)) for x in zip(*v)])
# Check intersections between assembly groups at the ends of the motion
for a in (stand,looping):
 rig.animation_data.action=a;sc.frame_set(1)
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());vs=[v.co.copy() for v in ev.data.vertices]
 groups={}
 for face in faces:
  i=face[0];key=weights[i];key=key if type(key)==str else next(iter(key));key=tags[i]+' '+key
  groups.setdefault(key,[]).append(face)
 t=BVHTree.FromPolygons(vs,faces)
 neigh={k:set() for k in groups}
 def get(i):
  v=faces[i][0];key=weights[v];return tags[v]+' '+(key if type(key)==str else next(iter(key)))
 for i,j in t.overlap(t):
  k,l=get(i),get(j)
  if k!=l:neigh[k].add(l);neigh[l].add(k)
 print(a.name)
 for k,v in neigh.items():
  if k.endswith('.L') or k.startswith(('Chest','Collar','Hip')):print(k, sorted(v))
