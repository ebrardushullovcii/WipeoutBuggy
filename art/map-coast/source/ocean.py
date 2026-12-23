import bpy,os
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
d=bpy.data
me=d.objects['Reef • tide'].data
for v in me.vertices:
 if max(abs(v.co.x),abs(v.co.y))>=107.4:v.co.z=0
 if abs(v.co.x)>107.9:v.co.x*=10
 if abs(v.co.y)>107.9:v.co.y*=10
me.update()
d.objects.remove(d.objects['Pelagic'],do_unlink=True)
for o in list(d.objects):
 if o.name.startswith('Cumulus'):
  p=sum((V(c) for c in o.bound_box),V())/8
  uv=world_to_camera_view(s,s.camera,p)
  if -.15<uv.x<1.15 and -.18<uv.y<1.18 and uv.z>0:print('fringe',o.name,uv);o.location.z+=60
s.name='Sunbreak Cay'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('map-coast.blend'),compress=True)
