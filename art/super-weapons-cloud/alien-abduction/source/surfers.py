"""What the mothership does to a surfer: he swims for his life, straight up. One clip on the shared 20-bone skeleton, so all six looks can play it.

python surfers.py          -> surfer-abducted.blend and .glb. The surfer in the file is only there to look at.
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


def abducted(f):
    """Front crawl, two strokes per loop, legs first towards the nozzle. Root in the middle of the body, -Y away from the whirlpool."""
    w = tau * (f - 1) / 24
    stroke = lambda s, p: (s * (.42 + .22 * sin(p)), -.95 * sin(p), .95 * cos(p))
    reach = lambda s, p: (s * (.16 + .10 * sin(p)), -.95 * sin(p + .55), .95 * cos(p + .55))
    a, b_ = -w, -w + pi; k = .42 * sin(4 * w)
    pose(arm, (52 + 5 * sin(2 * w), 13 * sin(w), 6 * sin(w)), (0, .05, -.78 + .03 * sin(2 * w)), (-8, 9 * sin(w), 0), (-10, 11 * sin(w), 0), (-34 + 5 * sin(2 * w), -14 * sin(w), 12 * sin(w)),
         ua=(stroke(-1, a), stroke(1, b_)), fa=(reach(-1, a), reach(1, b_)), th=((-.20, .10 + k, -.96), (.20, .10 - k, -.96)), ca=((-.16, .34 + .5 * k, -.92), (.16, .34 - .5 * k, -.92)), foot=((38, 0, -8), (38, 0, 8)))


clip(arm, 'Surfer_Abducted', 25, abducted, 1)
rest(arm)
for a in bpy.data.actions: a.use_fake_user = True
S.world = S.world or bpy.data.worlds.new('World')
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); kip.select_set(True)
arm.animation_data.nla_tracks[0].mute = False
bpy.ops.export_scene.gltf(filepath=ROOT + '/surfer-abducted.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
tidy['tidy_save'](ROOT + '/surfer-abducted.blend')
print('OUT saved surfer-abducted')
