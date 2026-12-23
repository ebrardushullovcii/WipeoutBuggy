"""Writes what the small surprises add to the animals: the derby's golden ball, its chest and its twelve numbers, and the beaver's checklist and whistle. Blender's part of Import-Wildlife.ps1, next to the animals' own export.py.

  blender -b --factory-startup -P export_wildlife.py -- <art folder> <output folder>
"""
import bpy, os, sys

art, out = sys.argv[sys.argv.index('--') + 1:][:2]
FILES = {'tumbleweed-derby': 'small-surprises/tumbleweed-derby/tumbleweed-derby', 'beaver-inspector': 'small-surprises/safety-inspection/beaver-inspector'}
os.makedirs(out, exist_ok=True)
for name, path in FILES.items():
    if not os.path.exists(os.path.join(art, path + '.blend')): print('WILDLIFE missing', name); continue
    bpy.ops.wm.open_mainfile(filepath=os.path.join(art, path + '.blend'), load_ui=False)
    for c in bpy.data.collections: c.hide_viewport = False
    bpy.context.view_layer.update(); n = 0
    for o in bpy.context.view_layer.objects:
        o.hide_viewport = False; o.hide_set(False); pick = o.type == 'ARMATURE' or (o.type == 'MESH' and '_LOD' in o.name); o.select_set(pick); n += pick
        if o.type == 'MESH': o.data.color_attributes.active_color_index = o.data.color_attributes.render_color_index = o.data.color_attributes.find('Dye')
    bpy.context.scene.frame_set(1)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    print('WILDLIFE', name, n, 'objects', os.path.getsize(os.path.join(out, name + '.glb')) // 1024, 'KB', flush=True)
