"""What two coaches at once do to a surfer: two clips on the shared 20-bone skeleton, so all six looks can play them.

python surfers.py          -> surfer-coach.blend and .glb. The surfer in the file is only there to look at.
Surfer_WhichWay, 48 frames, loop: runs on the spot, looks left, looks right, and points both ways. For the half second between the order and the run.
Surfer_Bonk, 40 frames, once: runs into somebody on frame 6, stands there with his arms spread, wobbles, and falls over backwards. Root between the feet, -Y is where he was running.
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


def steps(x, *keys):
    """soft steps between (frame, value), values may be tuples"""
    if x <= keys[0][0]: return keys[0][1]
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if x <= b: k = (x - a) / (b - a); k = k * k * (3 - 2 * k); return tuple(p * (1 - k) + q * k for p, q in zip(u, v)) if isinstance(u, tuple) else u * (1 - k) + v * k
    return keys[-1][1]


def which(f):
    a = tau * (f - 1) / 48; s = sin(a); u = tanh(2.6 * s); c = sin(4 * a); r, l = max(0, c), max(0, -c); left, right = max(0, u), max(0, -u); m = lambda p, q, k: tuple(x * (1 - k) + y * k for x, y in zip(p, q))
    pose(arm, (4, -3 * u, 16 * u), (.03 * u, 0, -.05 + .05 * abs(c)), (4, 0, 8 * u), (2, 0, 12 * u), (0, 5 * u, 34 * u),
         ua=(m((-.55, -.35, -.72), (-.98, -.12, .16), right), m((.55, -.35, -.72), (.98, -.12, .16), left)), fa=(m((.10, -.75, .60), (-1, -.05, .10), right), m((-.10, -.75, .60), (1, -.05, .10), left)),
         th=((-.16, -.62 * r - .05, -.95 + .3 * r), (.16, -.62 * l - .05, -.95 + .3 * l)), ca=((-.03, .55 * r + .05, -1), (.03, .55 * l + .05, -1)), foot=((18 * r, 0, -8), (18 * l, 0, 8)))


def bonk(f):
    """run, crash, a moment to think about it, and down"""
    w = steps(f, (6, 0), (9, 1), (20, .7), (24, 0)) * sin((f - 6) * 1.05); lie = steps(f, (21, 0), (33, 1)); hit = steps(f, (4, 0), (6, 1), (9, .25), (20, 0)); p = lambda *k: steps(f, *k)
    pose(arm, (p((1, -12), (5, -14), (7, 20), (11, 10), (21, 14), (31, -96), (34, -82), (37, -88)), 5 * w, 8 * w), (0, p((6, 0), (8, .20), (21, .26), (33, .55)), p((1, 0), (6, -.03), (21, -.03), (33, -.66), (35, -.60), (37, -.65))),
         (-8 * hit, 0, 4 * w), (-12 * hit, 0, 6 * w), (p((1, 4), (6, -26), (10, 16), (21, 10), (33, 14)), 10 * w, 12 * w),
         ua=(p((1, (-.45, -.55, -.7)), (7, (-.96, .1, .28)), (21, (-.92, .0, .05)), (33, (-.98, .12, .22))), p((1, (.45, .55, -.7)), (7, (.96, .1, .28)), (21, (.92, .0, .05)), (33, (.98, .12, .22)))),
         fa=(p((1, (-.05, -.8, .5)), (7, (-.85, -.2, .65)), (21, (-.85, -.25, -.35)), (33, (-.95, .15, .35))), p((1, (.05, -.5, .7)), (7, (.85, -.2, .65)), (21, (.85, -.25, -.35)), (33, (.95, .15, .35)))),
         th=(p((1, (-.16, -.75, -.6)), (7, (-.30, -.1, -.95)), (21, (-.34, -.12, -.94)), (31, (-.40, -.42, -.85)), (37, (-.46, -.05, -.95))), p((1, (.16, .45, -.85)), (7, (.30, .05, -.95)), (21, (.34, -.08, -.94)), (31, (.40, -.52, -.80)), (37, (.46, -.10, -.95)))),
         ca=(p((1, (-.04, .3, -.95)), (7, (-.10, .1, -1)), (21, (-.02, .28, -.95)), (37, (-.20, .05, -1))), p((1, (.04, .85, -.5)), (7, (.10, .2, -1)), (21, (.02, .32, -.95)), (37, (.20, .05, -1)))), foot=((0, 0, -14), (0, 0, 14)))


clip(arm, 'Surfer_WhichWay', 49, which, 1)
clip(arm, 'Surfer_Bonk', 40, bonk, 1); rest(arm)
for a in bpy.data.actions: a.use_fake_user = True
S.world = S.world or bpy.data.worlds.new('World'); bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); kip.select_set(True); arm.animation_data.nla_tracks[0].mute = False
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-coach.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}; exec(open(SUPER + '/tidy.py', encoding='utf8').read(), tidy); tidy['tidy_save'](HOME + '/surfer-coach.blend'); print('OUT saved surfer-coach')
