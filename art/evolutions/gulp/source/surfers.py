"""What the flamingo does to a surfer: two clips on the shared skeleton of 20 bones. python surfers.py -> surfer-gulped.blend and .glb"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); ART = os.path.dirname(os.path.dirname(HOME)); sys.dont_write_bytecode = True
sys.argv = ['surfers.py']; __file__ = os.path.join(ART, 'more-weapons', 'source', 'surfers.py')
exec(open(__file__, encoding='utf8').read())        # pose() and the surfer with the corrected mouth


def gulped(arm, f):
    # head first into the beak. Only the legs still have an opinion. The root is his middle, and up is down the throat
    a = tau * (f - 1) / 12; s_, c = sin(a), cos(a)
    pose(arm, (4 * s_, 5 * c, 0), (0, 0, -.90), (0, 0, 6 * s_), (0, 0, 6 * s_), (0, 0, 0), ua=((-.20, -.10, .96), (.20, -.10, .96)), fa=((-.04, -.10, 1), (.04, -.10, 1)),
         th=((-.30 - .10 * c, -.62 * s_, -.80), (.30 - .10 * c, .62 * s_, -.80)), ca=((-.20, .50 - .55 * sin(a - .8), -.80), (.20, .50 + .55 * sin(a - .8), -.80)), foot=((30, 0, 0), (30, 0, 0)))


def burped(arm, f):
    # out again, on his back, everything flapping. One full turn in a loop
    a = tau * (f - 1) / 24; s_ = sin(2 * a)
    pose(arm, (-70 + 8 * sin(a), 0, 0), (0, .05, -.86), (-14 + 5 * s_, 0, 7 * sin(a)), (-12, 0, 8 * sin(a)), (-22 + 6 * s_, 0, 10 * sin(a + 1)), ua=((-.86, .16 * s_, .42 + .22 * s_), (.86, -.16 * s_, .42 + .22 * s_)), fa=((-.66, -.30, .62 + .40 * sin(2 * a - .8)), (.66, -.30, .62 + .40 * sin(2 * a - .8))),
         th=((-.62, -.30 + .22 * s_, -.70), (.62, -.30 - .22 * s_, -.70)), ca=((-.42, -.10 + .34 * sin(2 * a - .8), -.86), (.42, -.10 - .34 * sin(2 * a - .8), -.86)), foot=((26, 0, 0), (26, 0, 0)))


CLIPS = {'Surfer_Burped': (25, burped, 1), 'Surfer_Gulped': (13, gulped, 1)}
arm = library()
for n, (k, fn, st) in CLIPS.items():
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks: t.mute = True
    bpy.context.scene.frame_set(1); clip(arm, n, k, lambda f: fn(arm, f), st)
for p in arm.pose.bones: p.matrix_basis = I4.copy()
for a in bpy.data.actions: a.use_fake_user = True
play('Surfer_Burped'); bpy.context.scene.render.fps = 24; bpy.context.scene.frame_end = 25
TD = {'__name__': 'tidy', '__file__': 'x'}; exec(open(os.path.join(ART, 'super-weapons', 'source', 'tidy.py'), encoding='utf8').read(), TD)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); TD['tidy_save'](HOME + '/surfer-gulped.blend')
for t in arm.animation_data.nla_tracks: t.mute = False
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE') and (o == arm or o.parent == arm): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-gulped.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='JPEG')
print('OUT saved surfer-gulped')
