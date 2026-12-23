"""What the Snow Globe does to a surfer: two clips on the skeleton of the crowd, so all six looks can play them.

python surfers.py        -> surfer-shaken.blend and .glb. The surfer in the file is only there to look at.
Surfer_Shaken, 24 frames, loops: head over heels in the big globe. Root in the middle of the body, because he hangs on a rider bone.
Surfer_Trapped, 60 frames, loops: stuck in a globe of his own, hands on the glass. Root on the ground, he already stands on its floor.
"""
import os
import sys
from math import cos, pi, sin, tau

import bpy
from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
sys.dont_write_bytecode = True
poses = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}
args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses)
sys.argv = args
pose = poses['pose']

bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/crowd/surfer-crowd.blend', load_ui=False)
scene = bpy.context.scene
arm = bpy.data.objects['surfer-crowd']
kip = bpy.data.objects['surfer-kip_LOD0']
kip.hide_viewport = kip.hide_render = False
arm.animation_data_clear()
for o in list(bpy.data.objects):
    if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
scene.render.fps = 30
FEET = [v.index for v in kip.data.vertices if any(kip.vertex_groups[g.group].name.startswith('foot') and g.weight > .5 for g in v.groups)]


def no_board():
    """There is no room for a surfboard."""
    arm.pose.bones['board'].scale = (.001,) * 3


def stand(z):
    bpy.context.view_layer.update()
    e = kip.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    low = min(m.vertices[i].co.z for i in FEET)
    e.to_mesh_clear()
    p = arm.pose.bones['pelvis']
    p.location += p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, z - low))


def shaken(f):
    a = tau * (f - 1) / 24
    c, s = cos(a), sin(a)
    pose(arm, (-20 + 16 * s, 14 * c, 10 * s), (0, 0, -.80), (10 * c, 6 * s, 0), (12 * c, 8 * s, 6 * c), (-20 + 14 * s, 14 * c, 10 * s),
         ua=((-.78, -.50 * c, .55 + .45 * s), (.78, .50 * c, .55 - .45 * s)), fa=((-.52, -.62 * cos(a - .8), .70 + .5 * sin(a - .8)), (.52, .62 * cos(a - .8), .70 - .5 * sin(a - .8))),
         th=((-.42, -.60 * s - .15, -.72), (.42, .60 * s - .15, -.72)), ca=((-.28, .52 - .48 * sin(a - .9), -.72), (.28, .52 + .48 * sin(a - .9), -.72)), foot=((26, 0, -10), (26, 0, 10)))
    no_board()


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def trapped(f):
    """Nose to the glass. Left, right, a knock, and then two hops, because maybe it tips over."""
    t = (f - 1) / 60
    a = tau * t
    look = 26 * (smooth((t - .02) / .10) - 2 * smooth((t - .22) / .12) + smooth((t - .42) / .10))
    knock = max(0, sin(tau * 5 * (t - .10))) ** 3 * smooth((t - .10) / .05) * (1 - smooth((t - .48) / .05))
    hop = sum(max(0, 1 - ((t - m) / .07) ** 2) for m in (.68, .85))
    duck = sum(max(0, 1 - ((t - m) / .05) ** 2) for m in (.57, .765, .945))
    pose(arm, (9 + 3 * duck, 2.5 * sin(a), 0), (.02 * sin(a), .20, 0), (6 + 6 * duck, 2 * sin(a), look * .15), (2, 0, look * .25), (-14 - 6 * hop, 5 * sin(a), look),
         ua=((-.62, -.70, .12 + .06 * hop), (.62, -.70, .12 + .06 * hop)), fa=((-.02, -.58 + .20 * knock, .82), (.10, -.60, .80)),
         th=((-.22, -.16 - .55 * duck, -1), (.22, -.16 - .55 * duck, -1)), ca=((-.04, .12 + .52 * duck, -1), (.04, .12 + .52 * duck, -1)), foot=((22 * min(1, hop), 0, -12), (22 * min(1, hop), 0, 12)))
    stand(.45 + .13 * hop)
    no_board()


CLIPS = {'Surfer_Shaken': (25, shaken), 'Surfer_Trapped': (61, trapped)}
for name, (frames, fn) in CLIPS.items():
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks: t.mute = True
    poses['clip'](arm, name, frames, fn, 1)
poses['rest'](arm)
for a in bpy.data.actions: a.use_fake_user = True
for i in bpy.data.images:                       # he is only there to look at, so a small copy of the crowd's picture will do
    if i.size[0] > 1024:
        i.scale(1024, 1024)
        i.pack()
bpy.ops.object.select_all(action='DESELECT')
kip.name = kip.data.name = 'Kip'
arm.hide_viewport = False
arm.select_set(True)
kip.select_set(True)
bpy.context.view_layer.objects.active = arm
for t in arm.animation_data.nla_tracks: t.mute = False
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-shaken.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_Trapped'
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-shaken.blend')
print('OUT saved surfer-shaken')
