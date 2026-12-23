"""What the whirlpool does to a surfer: two clips on the shared 20-bone skeleton, so all six looks can play them.

python surfers.py          -> surfer-flow.blend and .glb. The surfer in the file is only there to look at.
Surfer_Drift, 96 frames, loop: lies back in a rubber ring, one hand behind the head, the other trailing in the water. Root in the middle of the ring, -Y ahead.
Surfer_DriftDown, 48 frames, once: goes down the hole feet first and waves goodbye. The hand is the last thing to go, thumb-height. Same root, he sinks inside the clip.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); ART = os.path.normpath(HOME + '/../..'); SUPER = ART + '/super-weapons/source'; sys.dont_write_bytecode = True
poses = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}
args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses)
globals().update({k: v for k, v in poses.items() if not k.startswith('__')}); sys.argv = args
kit = {'__file__': SUPER + '/kit.py', '__name__': 'kit'}; exec(open(SUPER + '/kit.py', encoding='utf8').read(), kit)
rig = open(SUPER + '/pinball.py', encoding='utf8').read(); exec(rig[rig.index('def P(az,el'):rig.index('STRIPE=((')], kit); clip, rest = kit['clip'], kit['rest']

bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/surfer.blend', load_ui=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); arm.animation_data_clear()
kip = next(o for o in bpy.data.objects if o.name.startswith('Kip'))
for o in list(bpy.data.objects):
    if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
kit['ROOT'] = ART + '/super-weapons'; kit['new_mouth']()                 # looks for the surfers next to this folder
S = bpy.context.scene; S.render.fps = 30


def drift(f):
    a = tau * (f - 1) / 96; w = sin(2 * a); q = sin(a)
    pose(arm, (-46 + 3 * w, 3 * q, 0), (0, .14, -.62 + .03 * w), (10, 0, 2 * q), (10, 0, 3 * q), (20 + 4 * w, 7 * q, 5 * sin(a + 1)),
         ua=((-.80, .30, .55 + .04 * w), (.90, .10 + .10 * q, -.05)), fa=((.62, .42, .66), (.80, -.30 + .30 * q, -.42)),
         th=((-.30, -.93, .22 + .04 * w), (.26, -.93, .26 - .04 * w)), ca=((.20, -.95, -.16), (.06, -.98, .02 + .06 * w)), foot=((-50 + 6 * w, 0, -10), (-50 - 6 * w, 0, 14)))


def down(f):
    t = (f - 1) / 47; e = t * t * (3 - 2 * t); w = sin(tau * f / 12); up = min(1, t * 4); up = up * up * (3 - 2 * up); m = lambda x, y: tuple(p * (1 - up) + q * up for p, q in zip(x, y)); s_ = max(0, (t - .22) / .78) ** 1.35
    pose(arm, (-46 * (1 - up), 0, 0), m((0, .14, -.62), (0, 0, -.62)), m((10, 0, 0), (0, 0, 0)), m((10, 0, 0), (0, 0, 0)), m((20, 0, 0), (-10, 8 * w, 0)),
         ua=(m((-.80, .30, .55), (-.30, -.10, .96)), m((.90, .10, -.05), (.75, -.30, .10))), fa=(m((.62, .42, .66), (-.05 + .34 * w, -.05, 1)), m((.80, -.30, -.42), (.55, -.60, .50))),
         th=(m((-.30, -.93, .22), (-.12, -.10, -1)), m((.26, -.93, .26), (.12, -.10, -1))), ca=(m((.20, -.95, -.16), (-.08, .10, -1)), m((.06, -.98, .02), (.08, .10, -1))), foot=(m((-50, 0, -10), (24, 0, -6)), m((-50, 0, 14), (24, 0, 6))))
    p = arm.pose.bones['pelvis']; p.location = p.location + p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, -3.1 * s_))


clip(arm, 'Surfer_Drift', 97, drift, 1)
clip(arm, 'Surfer_DriftDown', 48, down, 1); rest(arm)
for a in bpy.data.actions: a.use_fake_user = True
S.world = S.world or bpy.data.worlds.new('World'); bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); kip.select_set(True); arm.animation_data.nla_tracks[0].mute = False
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-flow.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}; exec(open(SUPER + '/tidy.py', encoding='utf8').read(), tidy); tidy['tidy_save'](HOME + '/surfer-flow.blend'); print('OUT saved surfer-flow')
