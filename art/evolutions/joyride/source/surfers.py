"""What the net does to a surfer. Two clips on the shared 20-bone skeleton, so all six looks can play them: python surfers.py -> surfer-netted.blend and .glb

Surfer_Netted: rolled up in the net, wriggling, one hand looking for the way out. Root in the middle of the body, so he can lie any way round.
Surfer_NetRide: arms over the ring, waving, best day of his life. Root where the ring runs under his arms. The surfer in the file is only there to look at.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); WEAPON = 'joyride'
exec(open(HERE + '/kit.py', encoding='utf8').read())
poses = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}
args, sys.argv = sys.argv, ['x']
code = open(poses['__file__'], encoding='utf8').read()
exec(code, poses)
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


def netted(f):
    w = tau * (f - 1) / 24; s, c = sin(w), cos(w)
    pose(arm, (4 * s, 7 * sin(w + 1), 6 * c), (.02 * s, .12, -.56 + .03 * sin(2 * w)), (20 + 4 * s, 0, 5 * s), (16, 4 * s, 8 * c), (-26 + 6 * sin(2 * w), 7 * s, 14 * sin(w + .5)),
         ua=((-.62, -.70 + .10 * s, .12 + .16 * c), (.70, -.52, .52 + .14 * s)), fa=((.10, -.70, .66 + .20 * s), (.34 + .22 * s, -.50, .88)),
         th=((-.42, -.88, .10 + .12 * s), (.46, -.86, -.10 - .12 * s)), ca=((-.10 - .1 * s, -.12 + .30 * c, -.95), (.16, -.42 - .26 * c, -.88)), foot=((10 + 12 * c, 0, -14), (-14 * c, 0, 14)))


def riding(f):
    w = tau * (f - 1) / 24; s, c = sin(w), cos(w)
    pose(arm, (-6 + 3 * s, 4 * c, 5 * s), (0, .10, -1.24 + .02 * sin(2 * w)), (-3, 0, 3 * s), (6, 3 * s, 4 * s), (-4 + 5 * sin(2 * w), 9 * s, 10 * c),
         ua=((-.72, -.60, .20), (.62, -.10, .80 + .06 * s)), fa=((.30, -.92, -.20), (.12 + .55 * sin(2 * w), -.12, .96)),
         th=((-.24, -.25 + .35 * s, -.94), (.24, -.25 - .35 * s, -.94)), ca=((-.10, .30 + .35 * sin(w - .8), -.92), (.10, .30 - .35 * sin(w - .8), -.92)), foot=((25, 0, -8), (25, 0, 8)))


for name, fn in (('Surfer_NetRide', riding), ('Surfer_Netted', netted)):
    clip(arm, name, 25, fn, 1)
    for t in arm.animation_data.nla_tracks: t.mute = True        # or it would creep into the first frame of the next clip
    rest(arm)
for a in bpy.data.actions: a.use_fake_user = True
S.world = S.world or bpy.data.worlds.new('World')
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); kip.select_set(True)
for t in arm.animation_data.nla_tracks: t.mute = False
bpy.ops.export_scene.gltf(filepath=ROOT + '/surfer-netted.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_Netted'
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
tidy['tidy_save'](ROOT + '/surfer-netted.blend')
print('OUT saved surfer-netted')
