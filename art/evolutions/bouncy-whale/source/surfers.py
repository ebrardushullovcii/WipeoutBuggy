"""What the belly of a sleeping whale does to a surfer: a loop on the shared 20-bone skeleton, so all six looks can play it.

python surfers.py          -> surfer-boing.blend and .glb. The surfer in the file is only there to look at.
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


def boing(f):
    """The best day of his life: a star jump in mid-air, knees up in between. Root in the middle of the body."""
    a = tau * (f - 1) / 24; o = .5 - .5 * cos(a); w = sin(2 * a); c = 1 - o
    pose(arm, (-6 + 14 * c, 5 * w, 8 * sin(a)), (0, 0, -.80), (-6 + 14 * c, 0, 0), (-8 + 12 * c, 0, 0), (-14 + 10 * c, 6 * w, 0),
         ua=((-.80, -.20, .62 * o - .25 * c), (.80, -.20, .62 * o - .25 * c)), fa=((-.62, -.25 - .5 * c, .85), (.62, -.25 - .5 * c, .85)),
         th=((-.62 * o - .22 * c, -.05 - .85 * c, -.80 * o - .35 * c), (.62 * o + .22 * c, -.05 - .85 * c, -.80 * o - .35 * c)), ca=((-.50 * o - .1 * c, .10 + .5 * c, -.95), (.50 * o + .1 * c, .10 + .5 * c, -.95)), foot=((20, 0, -10), (20, 0, 10)))


clip(arm, 'Surfer_Boing', 25, boing, 1)
rest(arm)
for a in bpy.data.actions: a.use_fake_user = True
S.world = S.world or bpy.data.worlds.new('World')
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); kip.select_set(True)
for t in arm.animation_data.nla_tracks: t.mute = False
bpy.ops.export_scene.gltf(filepath=ROOT + '/surfer-boing.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
tidy['tidy_save'](ROOT + '/surfer-boing.blend')
print('OUT saved surfer-boing')
