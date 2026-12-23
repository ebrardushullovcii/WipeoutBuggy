"""What the pretty light does to a surfer: three clips on the skeleton of the crowd, so all six looks can play them.

python surfers.py               -> surfer-light.blend and .glb. The surfer in the file is only there to look at.
python surfers.py look LightWalk:1 LightZap:20    -> work/surfers.png, those frames
"""
import os
import sys
from math import cos, pi, radians, sin, tau

import bpy
from mathutils import Matrix, Quaternion, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
LOOK = os.getenv('LOOK', 'kip')

# pose(), clip() and the other helpers of the clips that the weapons use
poses = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}
args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses)
sys.argv = args
pose = poses['pose']

bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/crowd/surfer-crowd.blend', load_ui=False)
scene = bpy.context.scene
arm = bpy.data.objects['surfer-crowd']
kip = bpy.data.objects['surfer-%s_LOD0' % LOOK]
kip.hide_viewport = kip.hide_render = False

for t in arm.animation_data.nla_tracks: t.mute = True
arm.animation_data_clear()
for o in list(bpy.data.objects):
    if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
scene.render.fps = 30
BODY = [v.index for v in kip.data.vertices if not any(kip.vertex_groups[g.group].name == 'board' and g.weight > .5 for g in v.groups)]

def board(at=(0, 0, 0), turn=(0, 0, 0)):
    """Moves the surfboard: a shift from its place beside him and a turn about its middle."""
    p = arm.pose.bones['board']
    m = p.bone.matrix_local.to_3x3()
    p.rotation_mode = 'QUATERNION'
    p.location = m.transposed() @ V(at)
    p.rotation_quaternion = (m.transposed() @ poses['E3'](*turn) @ m).to_quaternion()


def lowest(points):
    bpy.context.view_layer.update()
    e = kip.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    low = min(m.vertices[i].co.z for i in points)
    e.to_mesh_clear()
    return low


def stand(points=BODY):
    """Puts his feet, not his board, on the sand."""
    low = lowest(points)
    p = arm.pose.bones['pelvis']
    p.location += p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, -low))


def smooth(a, b, t):
    t = max(0, min(1, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


WALK, FLY, ZAP = 24, 12, 60


def walk(f):
    """Ooh. Arms out, chin up, one foot after the other, and he has forgotten his board. Two steps."""
    a = tau * (f - 1) / WALK
    s, c = sin(a), cos(a)
    lift_r, lift_l = max(0, c), max(0, -c)                              # the foot in the air is the one that swings forward
    pose(arm, (3, 5 * s, 6 * s), (.03 * s, 0, 0), (-3, 4 * s, 0), (-6, 5 * sin(a + .4), 4 * s), (-14 + 3 * sin(2 * a), 9 * sin(a + .8), -6 * s),
         ua=((-.34, -.92, .10 + .08 * s), (.34, -.92, .10 - .08 * s)), fa=((-.06, -.98, .16 + .10 * sin(a + .6)), (.06, -.98, .16 - .10 * sin(a + .6))),
         th=((-.16, -.62 * s - .22 * lift_r, -.92), (.16, .62 * s - .22 * lift_l, -.92)), ca=((-.03, -.50 * s + .10 + .66 * lift_r, -.95), (.03, .50 * s + .10 + .66 * lift_l, -.95)),
         foot=((20 * lift_r - 8 * s, 0, -8), (20 * lift_l + 8 * s, 0, 8)))
    board((.20, .46, .02), (0, 6 + 3 * s, 8))
    stand()


def fly(f):
    """Close enough to believe that he has wings. The root is the middle of his body."""
    a = tau * (f - 1) / FLY
    s, d = sin(a), cos(a)
    pose(arm, (24 + 4 * d, 5 * sin(a), 0), (0, 0, -.80 - .07 * d), (-6, 0, 0), (-10 + 4 * s, 0, 0), (-30 + 4 * d, 6 * s, 0),
         ua=((-.90, -.06, .10 + .72 * s), (.90, -.06, .10 + .72 * s)), fa=((-.88, -.10, .08 + .80 * sin(a - .8)), (.88, -.10, .08 + .80 * sin(a - .8))),
         th=((-.22, .30 + .18 * sin(a), -.92), (.22, .30 - .18 * sin(a), -.92)), ca=((-.10, .52 + .22 * sin(a - .9), -.80), (.10, .52 - .22 * sin(a - .9), -.80)), foot=((34, 0, 0), (34, 0, 0)))
    board((.16, .34, -.72 - .07 * d), (24, 8, 6))


def star(f, big=1.):
    k = 1 if int(f) % 2 else -1
    pose(arm, (-3 * big, 5 * k, 7 * k), (.03 * k, 0, 0), (-5, 3 * k, 0), (-6, -4 * k, 0), (-12 + 5 * k, 8 * k, 6 * k),
         ua=((-.86, -.10, .50 + .12 * k), (.86, -.10, .50 - .12 * k)), fa=((-.70, -.14, .74 - .14 * k), (.70, -.14, .74 + .14 * k)),
         th=((-.56, -.08, -.82), (.56, -.08, -.82)), ca=((-.50, .02 + .05 * k, -.86), (.50, .02 - .05 * k, -.86)), foot=((-16, 0, -20), (-16, 0, 20)))
    board((.40, .20, .22), (0, 24 + 4 * k, 0))


def stiff(t):
    """He tips over backwards, still a star. t 0 to 1."""
    pose(arm, (-78 * t, 0, 4 * t), (0, 0, 0), (-3, 0, 0), (-4, 0, 0), (-6 + 14 * t, 0, 8 * t),
         ua=((-.86, -.10 - .3 * t, .50 - .2 * t), (.86, -.10 - .3 * t, .50 - .2 * t)), fa=((-.70, -.14 - .6 * t, .74 - .5 * t), (.70, -.14 - .6 * t, .74 - .5 * t)),
         th=((-.56, -.08 - .45 * t, -.82 + .25 * t), (.56, -.08 - .45 * t, -.82 + .25 * t)), ca=((-.50 + .3 * t, .02 - .5 * t, -.86 + .2 * t), (.50 - .3 * t, .02 - .5 * t, -.86 + .2 * t)), foot=((-16, 0, -20), (-16, 0, 20)))
    board((.55, .10, .20 * (1 - t) - .62 * t), (0, 24 + 62 * t, 0))


def lie(f):
    """On his back in the sand. One last twitch in every finger and toe."""
    k = max(0, 1 - (f - 42) / 15)
    b = sin(f * 2.1) * k
    stiff(1 - .06 * sin(pi * min(1, (f - 41) / 5)) * (f < 46))
    for n, s in (('forearm.R', 1), ('forearm.L', -1), ('calf.R', -1), ('calf.L', 1)):
        p = arm.pose.bones[n]
        p.rotation_quaternion = p.rotation_quaternion @ Quaternion((1, 0, 0), .35 * b * s)


def zap(f):
    if f <= 28:
        star(f, 1)
        stand()
        if f < 26: arm.pose.bones['pelvis'].location += arm.pose.bones['pelvis'].bone.matrix_local.to_3x3().transposed() @ V((0, 0, .16 + .05 * (int(f) % 3)))       # it lifts him off his flip-flops
    elif f <= 41:
        stiff(((f - 28) / 13) ** 2)
        stand()
    else:
        lie(f)
        stand()


CLIPS = {'Surfer_LightWalk': (WALK + 1, walk), 'Surfer_LightFly': (FLY + 1, fly), 'Surfer_LightZap': (ZAP + 1, zap)}

if len(sys.argv) > 1 and sys.argv[1] == 'look':
    from PIL import Image
    s = scene
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    l = bpy.data.lights.new('L', 'SUN'); l.energy = 3.5; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = (.8, 0, -.5)
    g = bpy.data.meshes.new('g'); g.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new('g', g))
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 60
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 10; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 330, 420; s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'
    az = radians(float(os.getenv('AZ', '-38'))); c.location = V((0, 0, 1.15)) + V((sin(az), -cos(az), .12)) * 5.6; c.rotation_euler = (V((0, 0, 1.1)) - c.location).to_track_quat('-Z', 'Y').to_euler()
    jobs = [(n, int(q)) for a in sys.argv[2:] for n, q in [a.split(':')]]
    sheet = Image.new('RGB', (330 * min(6, len(jobs)), 420 * ((len(jobs) + 5) // 6)))
    for k, (n, f) in enumerate(jobs):
        CLIPS['Surfer_' + n][1](f)
        s.render.filepath = HOME + '/work/s_.png'; bpy.ops.render.render(write_still=True)
        sheet.paste(Image.open(s.render.filepath).convert('RGB'), (k % 6 * 330, k // 6 * 420))
    sheet.save(HOME + '/work/surfers.png')
    raise SystemExit

for name, (frames, fn) in CLIPS.items():
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks: t.mute = True
    poses['clip'](arm, name, frames, fn, 1)
poses['rest'](arm)
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_LightWalk'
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
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-light.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-light.blend')
print('OUT saved surfer-light')
