"""What the water hands do to a surfer: two loops on the shared 20-bone skeleton, so all six looks can play them.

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


def dizzy(f):
    """Sits on the ground with his legs apart, one hand behind him. The head goes round and round, and the body follows a little later."""
    a = tau * (f - 1) / 48; c, s = cos(a), sin(a); u, v = cos(a - .7), sin(a - .7)
    pose(arm, (-6 + 5 * u, 6 * v, 5 * v), (0, .10, -.60), (6 + 5 * u, 7 * v, 0), (8 + 6 * u, 9 * v, 0), (6 + 15 * c, 17 * s, 9 * s),
         ua=((-.62, .20 + .10 * v, -.74), (.60, -.30, -.55 + .10 * u)), fa=((-.30, .10, -.95), (.10, -.80, .20 + .35 * v)),
         th=((-.42, -.92, .02), (.42, -.92, .02)), ca=((-.30, -.90, -.24), (.30, -.90, -.24)), foot=((-62 + 6 * s, 0, -16), (-62 - 6 * s, 0, 16)))


def grabbed(f):
    """In the fist of the wave: arms out over the thumb, legs kicking below. Root in the middle of the body."""
    w = tau * (f - 1) / 24; k = sin(3 * w); s = sin(w)
    pose(arm, (8 * s, 5 * k, 6 * s), (0, 0, -.80), (6, 6 * k, 0), (6, 6 * k, 0), (-20 + 6 * k, 9 * s, 14 * s),
         ua=((-.90, -.35, .25 + .45 * k), (.90, -.35, .25 - .45 * k)), fa=((-.55, -.55, .75 + .3 * k), (.55, -.55, .75 - .3 * k)),
         th=((-.14, -.30 - .35 * k, -.95), (.14, -.30 + .35 * k, -.95)), ca=((-.05, .45 - .30 * k, -.85), (.05, .45 + .30 * k, -.85)), foot=((24, 0, 0), (24, 0, 0)))


clip(arm, 'Surfer_Dizzy', 49, dizzy, 1)
clip(arm, 'Surfer_Grabbed', 25, grabbed, 1)
rest(arm)
for a in bpy.data.actions: a.use_fake_user = True
S.world = S.world or bpy.data.worlds.new('World')
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); kip.select_set(True)
for t in arm.animation_data.nla_tracks: t.mute = False
bpy.ops.export_scene.gltf(filepath=ROOT + '/surfer-dizzy.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
tidy['tidy_save'](ROOT + '/surfer-dizzy.blend')
print('OUT saved surfer-dizzy')
