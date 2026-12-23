"""What the wind of Dizzy Board does to a surfer. One clip on the shared 20-bone skeleton, so all six looks can play them.

python surfers.py          -> surfer-dizzy.blend and .glb. The surfer in the file is only there to look at.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
import sys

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


def blown(f):
    """Bent double by the wind and carried off bottom first. Arms and legs trail behind. Root in the middle of the body, he flies towards +Y."""
    a = tau * (f - 1) / 16; s, c = sin(a), cos(a); w = sin(2 * a)
    pose(arm, (34 + 7 * s, 10 * c, 6 * s), (0, .10, -.72 + .04 * w), (20 + 4 * w, 0, 5 * s), (14, 0, 6 * s), (-46 + 7 * w, 9 * s, 10 * c),
         ua=((-.52 - .10 * w, -.90, .10 + .22 * s), (.52 - .10 * w, -.90, .10 - .22 * s)), fa=((-.40 + .12 * w, -.96, .16 + .34 * sin(a - .7)), (.40 + .12 * w, -.96, .16 - .34 * sin(a - .7))),
         th=((-.26, -.96, -.10 - .20 * s), (.26, -.96, -.10 + .20 * s)), ca=((-.20, -.94, .06 - .32 * sin(a - .8)), (.20, -.94, .06 + .32 * sin(a - .8))), foot=((-26, 0, -14), (-26, 0, 14)))


CLIPS = {'Surfer_BlownAway': (17, blown)}
for name, (n, fn) in CLIPS.items():
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks: t.mute = True       # or an earlier clip leaks into the first frame
    S.frame_set(1)
    clip(arm, name, n, fn, 1)
rest(arm)
for a in bpy.data.actions: a.use_fake_user = True
S.world = S.world or bpy.data.worlds.new('World')
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); kip.select_set(True)
for t in arm.animation_data.nla_tracks: t.mute = False
bpy.ops.export_scene.gltf(filepath=ROOT + '/surfer-dizzy.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
for t in arm.animation_data.nla_tracks[1:]: t.mute = True
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
tidy['tidy_save'](ROOT + '/surfer-dizzy.blend')
print('OUT saved surfer-dizzy')
