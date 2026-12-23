"""Writes all GLBs from the finished .blend files, nothing else needed: blender -b --factory-startup -P export.py   (or python export.py)"""
import os
import sys

import bpy

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def write(name, objects, clips=False, materials='EXPORT'):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS',
                              export_force_sampling=True, export_extras=True, export_image_format='AUTO', export_materials=materials)


def load(name):
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, name), load_ui=False)
    for c in bpy.data.collections: c.hide_viewport = False
    for o in bpy.data.objects:
        o.hide_viewport = False
        if o.type == 'ARMATURE' or not o.parent and o.type == 'MESH': o.location = (0, 0, 0)
        if o.type == 'ARMATURE':
            for t in o.animation_data.nla_tracks: t.mute = False
    return bpy.data.objects


O = load('urchin-tower')
for tag in ('', '_LOD1', '_LOD2'): write('urchin-tower' + tag.lower().replace('_', '-'), [o for o in O if '_Col_' not in o.name and (o.name.endswith(tag) if tag else '_LOD' not in o.name)])
write('urchin-tower-collision', [o for o in O if '_Col_' in o.name], materials='NONE')
O = load('urchins')
for k, tag in enumerate(('', '_LOD1', '_LOD2')):
    end = tag.lower().replace('_', '-')
    write('urchin-small' + end, [O[n] for n in ('Urchin', 'Urchin_Small' + tag, 'Urchin_Yellow' + tag)], not k)
    write('urchin-sister' + end, [O['UrchinSister'], O['Urchin_Sister' + tag]], not k)
    write('urchin-beanbag' + end, [O['Urchin_Beanbag' + tag], O['Urchin_Beanbag_Popped' + tag]])
write('urchin-seatbelt', [O['Urchin_SeatBelt']])
O = load('surfer-hop')
write('surfer-hop', list(O), True)
print('OUT saved all GLBs')
