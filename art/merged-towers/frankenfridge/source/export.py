"""Makes the GLB files from the finished .blend: python export.py [tower] [lod1] [lod2] [collision]. They stay out of Git."""
import json
import os
import sys

import bpy

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = json.load(open(HOME + '/parts.json')); parts = list(J['parts'])
SETS = {'tower': parts, 'lod1': [n + '_LOD1' for n in parts], 'lod2': [n + '_LOD2' for n in parts], 'collision': ['FF_Base'] + list(J['collision'])}
for k in [a for a in sys.argv[1:] if a in SETS] or SETS:
    bpy.ops.wm.open_mainfile(filepath=HOME + '/frankenfridge.blend'); O = bpy.data.objects
    for c in bpy.data.collections: c.hide_viewport = c.hide_render = False
    for o in O: o.hide_viewport = o.hide_render = False
    bpy.context.view_layer.update(); missing = [n for n in SETS[k] if n not in O]; assert not missing, missing
    for o in O: o.select_set(o.name in SETS[k])
    name = 'frankenfridge' + ('' if k == 'tower' else '-' + k) + '.glb'
    bpy.ops.export_scene.gltf(filepath=HOME + '/' + name, use_selection=True, export_yup=True, export_materials='NONE' if k == 'collision' else 'EXPORT', export_animations=k == 'tower', export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_anim_slide_to_zero=True, export_optimize_animation_size=True)
    print('OUT', name, len(SETS[k]), 'parts', round(os.path.getsize(HOME + '/' + name) / 1e6, 1), 'MB')
