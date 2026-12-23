"""Writes one GLB per skeleton from the finished .blend files, a few seconds in all. They aren't in Git.

python export.py                    guilty-<enemy>.glb, carry-off-muscle.glb, carry-off-crowd-carrier.glb, wrestling-<boss>.glb
                                    and one per skeleton for snow-globe, car-wash and free-samples, and free-samples-SurferTongue.glb
python export.py car-wash           only that file
"""
import os
import sys

import bpy

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ('guilty', 'carry-off', 'wrestling', 'snow-globe', 'car-wash', 'free-samples')


def export(f, who):
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, f))
    for a in list(bpy.data.actions):
        if a.name.startswith(who + '_'): a.name = a.name[len(who) + 1:]
        else: bpy.data.actions.remove(a)
    bpy.ops.object.select_all(action='DESELECT')
    rig = bpy.data.objects[who]
    for o in [rig] + [o for o in bpy.data.objects if o.name.startswith(who + '-preview')]: o.select_set(True)
    rig.location = (0, 0, 0)
    bpy.context.view_layer.objects.active = rig
    path = '%s/%s-%s.glb' % (HOME, f, who)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_animations=True, export_skins=True, export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True,
                              export_rest_position_armature=True, export_optimize_animation_size=False, export_anim_slide_to_zero=True, export_anim_single_armature=True)
    print('OUT', os.path.basename(path), sorted(a.name for a in bpy.data.actions), round(os.path.getsize(path) / 1e6, 2), 'MB')


if __name__ == '__main__':
    for f in sys.argv[1:] or FILES:
        bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, f))
        for who in [o.name for o in bpy.data.objects if o.type == 'ARMATURE']: export(f, who)
