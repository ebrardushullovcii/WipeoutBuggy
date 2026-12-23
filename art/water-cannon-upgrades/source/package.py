from pathlib import Path
root=Path(D)
name='water-cannon-upgrades'
# Pure data entry points for native and runtime use. Muzzles are in the tilt frame.
muzzles={'03':(0,5.854,0),'F1':(0,6.665,0),'FP':(0,9.305,0),'P1':(0,9.42,0),
 'F35':(1.634,5.61,.183),'F6_SeaKing':(1.634,6.58,.183),'PR':(1.634,8.69,.183),
 'P35':(0,9.242,.306),'P6_SolarLance':(0,10.24,.306),'FR_':(0,10.005,.306),'FR6':(0,10.945,.306)}
groups={}
for title in ['01 • Stock','02 • Flood','03 • Pressure','04 • Cross-path']:
 c=bpy.data.collections.new(title);s.collection.children.link(c)
 groups[title[:2]]=c
for o in list(s.objects):
 tag=o.name.split(' ')[0].split('_')[0]
 o['module']=tag
 group='01' if tag in ['01','02','03','RT'] else '04' if tag in ['PR','FR','FR6','FP'] else '02' if tag[0]=='F' else '03'
 for c in list(o.users_collection):c.objects.unlink(o)
 groups[group].objects.link(o)
 for key,(x,y,z) in muzzles.items():
  if o.name.startswith(key):
   o['outlet_1']=[float(x),-float(y),float(z)]
   if x:o['outlet_2']=[-float(x),-float(y),float(z)]
 if o==gun:
  o['Elevation']='Stock barrel. Rotate RT_Tilt_X to aim the installed parts together.'
 if o.name in ['P6_Core','P6_Rotor']:o['Spin']='Local Y'
 if o.name=='P6_Gimbal':o['Spin']='Local X'
 if o.type=='MESH':
  o.data.validate(verbose=False)
  for poly in o.data.polygons:
   assert poly.material_index<len(o.data.materials)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=base
bpy.ops.export_scene.gltf(filepath=str(root/(name+'.glb')),export_yup=True,export_extras=True,export_materials='EXPORT')
selector=bpy.data.texts.new('show_tier.py')
selector.write("""# Edit these two numbers and use Run Script. A zero means no upgrades on that path.
FLOOD = 6
PRESSURE = 0

import bpy
"""+Path('tiers.py').read_text()+"""
parts(FLOOD,PRESSURE)
for ob in bpy.context.scene.objects:
    if 'module' not in ob: continue
    ob.hide_viewport=ob.hide_render=not visible(ob,FLOOD,PRESSURE)
bpy.context.view_layer.update()
""")
for o in s.objects:
 o.hide_viewport=o.hide_render=not visible(o,0,0)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='TEXT_EDITOR':area.spaces.active.text=selector
  if area.type=='VIEW_3D':
   view=area.spaces.active
   view.overlay.show_overlays=False;view.shading.type='SOLID';view.shading.color_type='TEXTURE'
   view.shading.show_cavity=True;view.shading.cavity_type='WORLD'
   rv=view.region_3d;rv.view_distance=36;rv.view_location=Z*10.4;rv.view_rotation=V((13,25,-6)).to_track_quat('-Z','Y')
bpy.ops.wm.save_as_mainfile(filepath=str(root/(name+'.blend')),compress=True)
