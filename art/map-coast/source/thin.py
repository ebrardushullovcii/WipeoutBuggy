"""Final foliage pruning on the saved assembly. Keep the linked kit unchanged."""
import bpy,os,sys
sys.path.insert(0,os.path.abspath('source'))
from roundland import *
s=bpy.context.scene
for col in list(s.collection.children):
 if col.name[:2] not in ['03','04','07']:continue
 for o in list(col.objects):
  a,v,h=o.location
  if not o.name.startswith(('Port flag','Course stake','Coconut','Tuff','Sail')):continue
  prune=False
  if o.name.startswith(('Coconut','Tuff')):
   for u,w,r in [(79,-46,2),(-97,243,4),(94,28,3.8),(181,114,3.1),(76,-24,2.6)]:
    if hypot(a-u,v-w)<r:prune=True
  if at(pad,a,v)<15 or (o.name.startswith('Coconut') and at(D,a,v)<16):
   co=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',co.ravel())
   mat=np.array(o.matrix_world);u,w,z0=(co@mat[:3,:3].T+mat[:3,3]).T
   for _,ax,ay,h0 in plots:
    if hypot(a-ax,v-ay)>24:continue
    if np.any((abs(u-ax)<7.65)&(abs(w-ay)<7.65)&(z0>h0+.36)&(z0<h0+26)):prune=True
   if o.name.startswith('Coconut') and at(D,a,v)<16:
    for route in lines:
     for ax,ay,h0 in route[np.hypot(route[:,0]-a,route[:,1]-v)<17][::2]:
      if np.any((np.hypot(u-ax,w-ay)<5.25)&(z0>h0+.21)&(z0<h0+3.35)):prune=True;break
  if prune:
   print('cleared',o.name,tuple(o.location));bpy.data.objects.remove(o,do_unlink=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('map-coast.blend'),compress=True)
