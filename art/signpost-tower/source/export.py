"""Makes the GLB files from the finished .blend, nothing else needed: python export.py [tower lod1 lod2 collision pieces]   -> ../signpost-*.glb

The pieces file holds all six loose pieces with their lighter versions.
"""
import json
import os
import sys

import bpy

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = json.load(open(HOME + '/parts.json'))
SETS = dict(tower=list(J['parts']), lod1=[n + '_LOD1' for n in J['parts']], lod2=[n + '_LOD2' for n in J['parts']], collision=list(J['collision']), pieces=[n + t for t in ('', '_LOD1', '_LOD2') for n in J['pieces']])
bpy.ops.wm.open_mainfile(filepath=HOME + '/signpost-tower.blend', load_ui=False)
for c in bpy.data.collections: c.hide_viewport = c.hide_render = False
for o in bpy.data.objects: o.hide_viewport = False
for k in sys.argv[1:] or SETS:
    bpy.ops.object.select_all(action='DESELECT')
    for n in SETS[k]: bpy.data.objects[n].select_set(True)
    bpy.context.view_layer.objects.active = bpy.data.objects[SETS[k][0]]
    bpy.ops.export_scene.gltf(filepath='%s/signpost-%s.glb' % (HOME, k), use_selection=True, export_yup=True, export_animations=False, export_materials='NONE' if k == 'collision' else 'EXPORT')
    print('OUT signpost-%s.glb' % k, len(SETS[k]), 'parts', flush=True)
