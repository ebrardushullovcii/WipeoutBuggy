"""Makes the GLB files from the finished .blend files, nothing else needed. From art/hermit-crab-tower:
blender -b hermit-crab-tower.blend --factory-startup --python-exit-code 1 -P source/export.py            all of them
blender -b hermit-crab-tower.blend --factory-startup --python-exit-code 1 -P source/export.py -- lod1    only tower, lod1, lod2 or collision
blender -b flatmates.blend --factory-startup --python-exit-code 1 -P source/export.py                    the flatmates with their clips"""
import json
import os
import sys

import bpy

D = os.path.dirname(bpy.data.filepath)
O = bpy.data.objects
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def show(l):
    l.hide_viewport = l.exclude = False
    for c in l.children: show(c)


for c in bpy.data.collections: c.hide_viewport = c.hide_render = False
show(bpy.context.view_layer.layer_collection)
for o in O:
    o.hide_viewport = False
    o.hide_set(False)
if 'Flatmate' in O:
    for t in O['Flatmate'].animation_data.nla_tracks: t.mute = False
    bpy.ops.export_scene.gltf(filepath=D + '/flatmates.glb', export_yup=True, export_animation_mode='ACTIONS')
    print('OUT flatmates.glb')
else:
    J = json.load(open(D + '/parts.json'))
    names = list(J['parts'])
    SETS = {'tower': ('', names), 'lod1': ('-lod1', [n + '_LOD1' for n in names]), 'lod2': ('-lod2', [n + '_LOD2' for n in names]), 'collision': ('-collision', list(J['collision']))}
    for k in arg or SETS:
        ext, obs = SETS[k]
        bpy.ops.object.select_all(action='DESELECT')
        for n in obs: O[n].select_set(True)
        bpy.context.view_layer.objects.active = O[obs[0]]
        if k == 'collision':                                     # without the parts they hang on, each shape stands where it belongs on the tower
            for n in obs:
                m = O[n].matrix_world.copy()
                O[n].parent = None
                O[n].matrix_world = m
        bpy.ops.export_scene.gltf(filepath=D + '/hermit-crab-tower%s.glb' % ext, use_selection=True, export_yup=True, export_animations=False, export_materials='NONE' if k == 'collision' else 'EXPORT')
        print('OUT hermit-crab-tower%s.glb' % ext, len(obs), 'objects')
