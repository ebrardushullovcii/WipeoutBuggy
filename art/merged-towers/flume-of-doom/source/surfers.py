"""What the slide does to a surfer: two clips on the shared 20-bone skeleton, so all six looks can play them.

python surfers.py          -> surfer-flume.blend and .glb. The surfer in the file is only there to look at.
Surfer_FlumeRide, 24 frames: sits in a swimming ring, hands up, having the time of his life. Root in the middle of the ring, -Y ahead.
Surfer_FlumeOut, 24 frames: out of the megaphone, one somersault per loop, arms and legs like a starfish. Root in the middle of the body.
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


def riding(f):
    a = tau * (f - 1) / 24; w = sin(2 * a)
    pose(arm, (-26 + 4 * sin(2 * a + 1), 5 * sin(a), 4 * sin(a)), (0, .10, -.86 + .025 * w), (12, 0, 4 * sin(a)), (10, 0, 5 * sin(a)), (4 + 5 * w, 7 * sin(a + .5), 12 * sin(a)),
         ua=((-.62, -.12 + .10 * w, .80), (.62, -.12 - .10 * w, .80)), fa=((-.40 + .30 * sin(4 * a), -.18, .92), (.40 + .30 * sin(4 * a), -.18, .92)),
         th=((-.36, -.92, .16 + .12 * w), (.36, -.92, .16 - .12 * w)), ca=((-.30, -.90, -.10 + .30 * w), (.30, -.90, -.10 - .30 * w)), foot=((-62 - 14 * w, 0, -14), (-62 + 14 * w, 0, 14)))


def out(f):
    t = (f - 1) / 24; a = tau * t; c = cos(3 * a)
    pose(arm, (-360 * t, 10 * sin(a), 12 * sin(a)), (0, 0, -.80), (-8, 0, 6 * c), (-10, 0, 8 * c), (-20, 8 * c, 0),
         ua=((-.86, -.22 * c, .52 + .18 * c), (.86, .22 * c, .52 - .18 * c)), fa=((-.70, -.34 * c, .66 + .3 * c), (.70, .34 * c, .66 - .3 * c)),
         th=((-.60, -.18 * c, -.80), (.60, .18 * c, -.80)), ca=((-.52, .24 - .24 * c, -.82), (.52, .24 + .24 * c, -.82)), foot=((24, 0, -14), (24, 0, 14)))




clip(arm, 'Surfer_FlumeRide', 25, riding, 1)
clip(arm, 'Surfer_FlumeOut', 25, out, 1); rest(arm)
for a in bpy.data.actions: a.use_fake_user = True
S.world = S.world or bpy.data.worlds.new('World'); bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); kip.select_set(True); arm.animation_data.nla_tracks[0].mute = False
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-flume.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}; exec(open(SUPER + '/tidy.py', encoding='utf8').read(), tidy); tidy['tidy_save'](HOME + '/surfer-flume.blend'); print('OUT saved surfer-flume')
