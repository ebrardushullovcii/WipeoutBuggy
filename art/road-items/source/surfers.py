"""What the handbag does to a surfer: he has it, and he is not letting go. One clip on the shared 20-bone skeleton, so all looks can play it.

python surfers.py          -> surfer-tug.blend and .glb. The surfer in the file is only there to look at.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
poses = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}
args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses)
sys.argv = args
pose = poses['pose']
bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/surfer.blend', load_ui=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
arm.animation_data_clear()
kip = next(o for o in bpy.data.objects if o.name.startswith('Kip'))
for o in list(bpy.data.objects):
    if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
ROOT = os.path.join(ART, 'super-weapons')      # new_mouth() looks for the surfers next to this folder
new_mouth()
ROOT = HOME
S = bpy.context.scene
S.render.fps = 30
COL = S.collection


def tug(f):
    """Heels in the sand, both hands on the bag, leaning back with all he has. Two pulls per loop, like the bag. He faces it (-Y)."""
    a = tau * (f - 1) / 24
    k = .5 + .5 * sin(2 * a); w = sin(a)
    lean = -20 - 13 * k
    pose(arm, (lean, 5 * w, 4 * w), (.03 * w, .20 + .16 * k, -.13 - .07 * k), (-4, 0, 4 * w), (6 - 6 * k, 0, 5 * w), (16 + 10 * k, 12 * w, 8 * w),
         ua=((-.30, -.93, .06 - .10 * k), (.30, -.93, .06 - .10 * k)), fa=((.14, -.95, .20 + .12 * (1 - k)), (-.14, -.95, .20 + .12 * (1 - k))),
         th=((-.30, -.72 + .10 * k, -.70), (.30, -.50 - .10 * k, -.82)), ca=((-.10, -.30 - .05 * k, -.95), (.10, -.10 - .12 * k, -.98)), foot=((-lean * .3 - 14 * k, 0, -14), (-lean * .3 - 8 * k, 0, 14)))


clip(arm, 'Surfer_Tug', 25, tug, 1)
rest(arm)
for a in bpy.data.actions: a.use_fake_user = True
S.world = S.world or bpy.data.worlds.new('World')
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); kip.select_set(True)
arm.animation_data.nla_tracks[0].mute = False
bpy.ops.export_scene.gltf(filepath=ROOT + '/surfer-tug.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
S.frame_start, S.frame_end = 1, 24
if os.getenv('FEET'):                          # how far the lowest point is above or below the ground
    for f in range(1, 25, 3):
        S.frame_set(f); e = kip.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = [e.matrix_world @ v.co for v in e.to_mesh().vertices]
        print('OUT', f, 'lowest %.3f' % min(p.z for p in q), 'furthest forward', [round(x, 2) for x in min(q, key=lambda p: p.y)])
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
tidy['tidy_save'](ROOT + '/surfer-tug.blend')
print('OUT saved surfer-tug')
