"""Makes the GLB files from the finished .blend: python export.py [tower] [road] [lod1] [lod2] [collision]. They stay out of Git.
With Blender itself, from the folder above: blender -b --factory-startup --python-exit-code 1 -P source/export.py -- tower"""
import json
import os
import sys

import bpy

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = json.load(open(HOME + '/parts.json')); parts = [n for n, p in J['parts'].items() if not p.get('own_root')]; road = [n for n in J['parts'] if n not in parts]
SETS = {'tower': parts, 'road': road + [n + t for n in road for t in ('_LOD1', '_LOD2')], 'lod1': [n + '_LOD1' for n in parts], 'lod2': [n + '_LOD2' for n in parts], 'collision': ['GB_Base'] + list(J['collision'])}
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
for k in [a for a in args if a in SETS] or SETS:
    bpy.ops.wm.open_mainfile(filepath=HOME + '/good-coach-bad-coach.blend'); O = bpy.data.objects
    for c in bpy.data.collections: c.hide_viewport = c.hide_render = False
    for o in O: o.hide_viewport = o.hide_render = False
    bpy.context.view_layer.update(); missing = [n for n in SETS[k] if n not in O]; assert not missing, missing
    for o in O: o.select_set(o.name in SETS[k])
    name = 'good-coach-bad-coach' + ('' if k == 'tower' else '-' + k) + '.glb'
    bpy.ops.export_scene.gltf(filepath=HOME + '/' + name, use_selection=True, export_yup=True, export_materials='NONE' if k == 'collision' else 'EXPORT', export_animations=k in ('tower', 'road'), export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_anim_slide_to_zero=True, export_optimize_animation_size=True)
    print('OUT', name, len(SETS[k]), 'parts', round(os.path.getsize(HOME + '/' + name) / 1e6, 1), 'MB')
