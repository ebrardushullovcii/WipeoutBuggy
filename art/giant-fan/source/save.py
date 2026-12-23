"""Build everything, write giant-fan.blend and giant-fan.glb. blender -b --factory-startup -P save.py"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import build,lib,json
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.unit_settings.system='METRIC';up=build.upgrades
AX={'GF_Yaw':'Z, continuous turn','GF_Tilt':'X, -8 (up) to +12 (down) degrees','GF_ScarfTail':'Z/X, small flutter','GF_T6_Carousel':'Z, continuous spin','GF_H6_Hurricane':'Z, slow spin','GF_H6_Debris':'Z, spin, a little faster than the storm','GF_H3_BeachBall':'free tumble and bob','GF_H3_FloatBoard':'free tumble and bob','GF_T4_Blower_L':'X, spin','GF_T4_Blower_R':'X, spin'}
for n,o in lib.PARTS.items():
    if 'Rotor' in n or 'Pinwheel' in n:AX[n]='Y, continuous spin'
    if 'Tornado' in n or 'Updraft' in n:AX[n]='local Z, continuous spin'
    if n in AX:o['Moves']=AX[n]
    tiers=[k for k,(a,b) in up.TIERS.items() if n[3:] in a.split()];o['Tier']=tiers[0] if tiers else 'Base'
for name,test in(('Gusto base',lambda n:n[3:] in up.CORE),('Hurricane path',lambda n:n.startswith('GF_H')),('Tailwind path',lambda n:n.startswith('GF_T') and n[4].isdigit())):
    c=bpy.data.collections.new(name);s.collection.children.link(c)
    for n,o in lib.PARTS.items():
        if test(n):c.objects.link(o);s.collection.objects.unlink(o)
assert not s.collection.objects,[o.name for o in s.collection.objects]
T={n:len(o.data.loop_triangles) for n,o in lib.PARTS.items()}
json.dump({'tiers':{k:{'show':['GF_'+x for x in a.split()],'hide':['GF_'+x for x in b.split()]} for k,(a,b) in up.TIERS.items()},'core':['GF_'+x for x in up.CORE],'yaw_z':round(build.YZ,3),'yaw_z_tailwind2':round(build.YZ+up.RISE,3),'moves':AX,'triangles':T},open(lib.OUT+'/parts.json','w'),indent=1)
for m in lib.MATS:m.use_backface_culling=True
for o in lib.PARTS.values():o.hide_viewport=o.hide_render=False
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=lib.OUT+'/giant-fan.glb',export_yup=True,export_extras=True,export_animations=False)
build.show('base');bpy.context.view_layer.objects.active=lib.PARTS['GF_Base']
bpy.ops.wm.save_as_mainfile(filepath=lib.OUT+'/giant-fan.blend',compress=True)
print('SAVED',len(lib.PARTS),sum(T.values()))
