"""Puts the start arch, the finish, the spillway and the last plain spots (track) into a copy of the race, in place of the plain shapes with the same names.

  python place.py copy.blend                 race-canyon.blend itself stays as it is
  python place.py canyon.blend copy.blend    starts from a race that has the canyon's pieces already (canyon/source/place.py)

Places follow source/route.py. If the route changes, run it again."""
import bpy,os,sys
from math import pi
HERE=os.path.dirname(os.path.abspath(__file__));RACE=os.path.dirname(HERE);sys.dont_write_bytecode=True;sys.path.insert(0,os.path.join(RACE,'source'))
from route import cross,line,jumps,L
from mathutils import Vector as V
WHERE={'start-arch':4.,'finish':L+1.5,'spillway':jumps[3][0]}           # stations along the road
WATER=('River • spillway','Spillway • curtain 2')                       # these two belong to collection 03, the rest to 07
GONE={'Spillway • falls 2':'Spillway • curtain 2','Leak • curtain 1':'Leak • falls 1'}   # plain water under another name than the finished one
def swap():
 """track.blend: a piece with the name of a plain one takes its place everywhere it stands, and keeps its origin, turn and settings. New ones are in the race's own coordinates. The simple shapes of the big rocks, _Solid, go to the rocks in 04."""
 with bpy.data.libraries.load(os.path.join(HERE,'track','track.blend')) as (a,b):b.objects=list(a.objects)
 names=list(a.objects)
 for n,o in zip(names,b.objects):
  new=o.data;old=[m for m in bpy.data.meshes if m is not new and m.name==n]
  if old:
   for q in [q for q in bpy.data.objects if q is not o and q.data==old[0]]:q.data=new
   bpy.data.objects.remove(o);bpy.data.meshes.remove(old[0]);new.name=n
  else:next(c for c in bpy.context.scene.collection.children if c.name[:2]==('04' if n.endswith('_Solid') else '08')).objects.link(o);o.name=new.name=n
  assert new.name==n and new.users,n
 return names
def place():
 O=bpy.data.objects;out=[]
 for file,p in WHERE.items():
  with bpy.data.libraries.load(os.path.join(HERE,file,file+'.blend')) as (a,b):b.objects=list(a.objects)
  names=[n for n in a.objects]
  for n,o in zip(names,b.objects):
   for old in [q for q in O if q is not o and q.name==n]:                # the plain one goes, with its mesh, so that the new mesh gets exactly the same name
    me=old.data;bpy.data.objects.remove(old);bpy.data.meshes.remove(me)
   o.name=n;o.data.name=n;assert o.name==o.data.name==n;coll='03' if n in WATER else '07';next(c for c in bpy.context.scene.collection.children if c.name[:2]==coll).objects.link(o)
   o.location=V([float(k) for k in cross(p,0)]);o.rotation_euler=(0,0,float(line(p)[2])-pi/2);out.append(o)
 swap()
 for plain,done in GONE.items():
  if done in bpy.data.meshes and plain in bpy.data.meshes:bpy.data.meshes.remove(bpy.data.meshes[plain])   # takes its object along
 for m in list(bpy.data.materials):                                     # each file brings its own copy of a paint: one of each is enough
  base,_,n=m.name.rpartition('.')
  if n.isdigit():
   if base in bpy.data.materials:m.user_remap(bpy.data.materials[base]);bpy.data.materials.remove(m)
   else:m.name=base
 return out
if __name__=='__main__':
 source=os.path.abspath(sys.argv[1]) if len(sys.argv)>2 else os.path.join(RACE,'race-canyon.blend');target=os.path.abspath(sys.argv[-1]);assert os.path.basename(target)!='race-canyon.blend';bpy.ops.wm.open_mainfile(filepath=source);place();bpy.context.view_layer.update()
 for o in bpy.data.objects:
  if o.name in ('Race derby • START','Race derby • FINISH') or 'illway' in o.name:print(o.name,[round(c,2) for c in o.location],[round(c,1) for c in o.dimensions])
 bpy.ops.wm.save_as_mainfile(filepath=target,copy=True)
