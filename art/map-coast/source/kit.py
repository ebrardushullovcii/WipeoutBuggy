import os,bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
p=os.path.abspath('kit.blend')
s=bpy.context.scene;s.name='Sunbreak • nursery'
with bpy.data.libraries.load(p) as (a,b):b.collections=a.collections
kc=b.collections[0];s.collection.children.link(kc)
for o in kc.objects:
 o.name=o.data.name
 o.asset_mark()
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.clip_end=1200;sp.overlay.show_overlays=False
   sp.region_3d.view_distance=310;sp.region_3d.view_location=(96,120,2)
   from mathutils import Euler
   sp.region_3d.view_rotation=Euler((.75,0,.16)).to_quaternion()
   sp.shading.color_type="VERTEX";sp.shading.show_cavity=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/nursery.blend'),compress=True)
