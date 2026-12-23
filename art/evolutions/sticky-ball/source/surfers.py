"""What Sticky Ball does to a surfer. Clips on the shared 20-bone skeleton, so all six looks can play them.

python surfers.py          -> surfer-sticky.blend and .glb. The surfer in the file is only there to look at.
All three stuck clips use the same root: on the skin of the ball, +Z away from it. So the game picks a place first and any clip after that.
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


def feet(f):
    """Up to the ankles in gum. Sways like a palm tree and waves with both arms."""
    a = tau * (f - 1) / 30; s, c = sin(a), cos(a); w = sin(3 * a)
    pose(arm, (5 * c, 13 * s, 7 * s), (.10 * s, 0, -.07 - .04 * abs(s)), (4 * c, 9 * s, 0), (-6, 10 * s, 6 * s), (-14 + 4 * c, -14 * s, 8 * s),
         ua=((-.62, -.10, .78 + .12 * w), (.62, -.10, .78 - .12 * w)), fa=((-.30 + .55 * w, -.14, .95), (.30 + .55 * w, -.14, .95)), hand=((0, 22 * w, 0), (0, 22 * w, 0)),
         th=((-.24 - .16 * s, -.12, -.95), (.24 - .16 * s, -.12, -.95)), ca=((-.05 - .16 * s, .14, -.97), (.05 - .16 * s, .14, -.97)), foot=((0, 0, -16), (0, 0, 16)))


def back(f):
    """Glued on by his back, like a starfish. Arms and legs still work."""
    a = tau * (f - 1) / 30; s, c = sin(a), cos(a); w = sin(2 * a)
    pose(arm, (-90, 0, 0), (0, .69, -.43), (-8, 0, 4 * s), (-6, 0, 6 * s), (24 + 5 * c, 12 * s, 12 * s),
         ua=((-.88, -.30 - .12 * w, .38 + .20 * s), (.88, -.30 + .12 * w, .38 - .20 * s)), fa=((-.55 + .25 * w, -.72, .52 + .30 * w), (.55 + .25 * w, -.72, .52 - .30 * w)),
         th=((-.62, -.46 - .30 * w, -.70), (.62, -.46 + .30 * w, -.70)), ca=((-.42, -.08 - .42 * sin(2 * a - .7), -.88), (.42, -.08 + .42 * sin(2 * a - .7), -.88)), foot=((-16, 0, -22), (-16, 0, 22)))


def head(f):
    """Went in head first. What's left is a pair of legs that kicks, and two hands that push."""
    a = tau * (f - 1) / 20; s, c = sin(a), cos(a)
    pose(arm, (180 + 6 * sin(2 * a), 7 * s, 0), (0, 0, .02 + .03 * sin(2 * a)), (0, 5 * s, 0), (0, 0, 0), (0, 0, 0),
         ua=((-.96, .06, .14), (.96, .06, .14)), fa=((-.52, -.12, .80 + .08 * s), (.52, -.12, .80 - .08 * s)),
         th=((-.30, -.62 * s, -.78), (.30, .62 * s, -.78)), ca=((-.12, .30 - .62 * sin(a - .9), -.80), (.12, .30 + .62 * sin(a - .9), -.80)), foot=((22 + 14 * s, 0, -8), (22 - 14 * s, 0, 8)))


CLIPS = {'Surfer_StuckFeet': (31, feet), 'Surfer_StuckBack': (31, back), 'Surfer_StuckHead': (21, head)}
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
bpy.ops.export_scene.gltf(filepath=ROOT + '/surfer-sticky.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
for t in arm.animation_data.nla_tracks[1:]: t.mute = True
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
tidy['tidy_save'](ROOT + '/surfer-sticky.blend')
print('OUT saved surfer-sticky')
