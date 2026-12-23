"""Writes one GLB per skeleton from the finished .blend files, a few seconds in all. They aren't in Git.

python export.py                    guilty-<enemy>.glb, carry-off-muscle.glb, carry-off-crowd-carrier.glb, wrestling-<boss>.glb
                                    and one per skeleton for snow-globe, car-wash and free-samples
                                    and two things to wear, with their finished mesh and picture: car-wash-SurferFoam.glb and free-samples-SurferTongue.glb
python export.py car-wash           only that file
blender -b --factory-startup --python-exit-code 1 -P export.py -- car-wash          the same with Blender itself
"""
import os
import sys

import bpy

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ('guilty', 'carry-off', 'wrestling', 'snow-globe', 'car-wash', 'free-samples')


TOWERS = os.path.join(os.path.dirname(HOME), 'merged-towers')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:] if os.path.basename(sys.argv[0]) == 'export.py' else []


def bring(file, name):
    """One object from a merged tower's file, free of everything it hangs on there."""
    with bpy.data.libraries.load('%s/%s.blend' % (TOWERS, file)) as (_, new): new.objects = [name]
    o = new.objects[0]; bpy.context.scene.collection.objects.link(o)
    o.parent = None; o.matrix_world.identity(); o.modifiers.clear(); o.animation_data_clear(); o.hide_viewport = False
    return o


def foam():
    """The foam hat around its own origin, which is what the numbers in moves.json count from."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o = bring('car-wash/surfer-scrubbed', 'SurferFoam'); o.vertex_groups.clear(); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=HOME + '/car-wash-SurferFoam.glb', use_selection=True, export_animations=False, export_skins=False)
    print('OUT car-wash-SurferFoam.glb')


def export(f, who):
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, f))
    for a in list(bpy.data.actions):
        if a.name.startswith(who + '_'): a.name = a.name[len(who) + 1:]
        else: bpy.data.actions.remove(a)
    bpy.ops.object.select_all(action='DESELECT')
    rig = bpy.data.objects[who]
    if who == 'SurferTongue':                       # the preview has one colour only, and nobody else brings a tongue into the game
        for o in [o for o in bpy.data.objects if o.name.startswith(who + '-preview')]: bpy.data.objects.remove(o)
        o = bring('free-samples/surfer-lick', 'SurferTongue_Mesh'); o.name = who + '-preview'; o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig
    for o in [rig] + [o for o in bpy.data.objects if o.name.startswith(who + '-preview')]: o.select_set(True)
    rig.location = (0, 0, 0)
    bpy.context.view_layer.objects.active = rig
    path = '%s/%s-%s.glb' % (HOME, f, who)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_animations=True, export_skins=True, export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True,
                              export_rest_position_armature=True, export_optimize_animation_size=False, export_anim_slide_to_zero=True, export_anim_single_armature=True)
    print('OUT', os.path.basename(path), sorted(a.name for a in bpy.data.actions), round(os.path.getsize(path) / 1e6, 2), 'MB')


if __name__ == '__main__':
    for f in ARGS or FILES:
        if f == 'car-wash': foam()
        bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, f))
        for who in [o.name for o in bpy.data.objects if o.type == 'ARMATURE']: export(f, who)
