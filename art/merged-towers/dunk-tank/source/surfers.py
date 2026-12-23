"""What the Dunk Tank does to a surfer: two clips on the skeleton of the crowd, so all six looks can play them.

python surfers.py               -> surfer-dunk.blend and .glb. The surfer in the file is only there to look at.
python surfers.py look BallThrow:1 Dunked:60    -> work/surfers.png, those frames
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

# the first moment of Run, so Dunked starts where the running stops
for t in arm.animation_data.nla_tracks: t.mute = True
arm.animation_data.action = bpy.data.actions['Run']
arm.animation_data.action_slot = arm.animation_data.action.slots[0]
scene.frame_set(1)
bpy.context.view_layer.update()
RUN = {p.name: p.matrix_basis.copy() for p in arm.pose.bones}
arm.animation_data_clear()
for o in list(bpy.data.objects):
    if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
scene.render.fps = 30
BODY = [v.index for v in kip.data.vertices if not any(kip.vertex_groups[g.group].name == 'board' and g.weight > .5 for g in v.groups)]

PLANK = sorted(set(range(len(kip.data.vertices))) - set(BODY))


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


def bump(f, a, b):
    """0 outside a..b, 1 in the middle."""
    return 0 if f <= a or f >= b else sin(pi * (f - a) / (b - a)) ** 2


def hold(f, a, b, c, d):
    s = lambda t: max(0, min(1, t)) ** 2 * (3 - 2 * max(0, min(1, t)))
    return s((f - a) / (b - a)) * (1 - s((f - c) / (d - c)))


KEYS = ('body', 'at', 'spine', 'chest', 'head', 'ua', 'fa', 'th', 'ca', 'foot')


def mixed(p, q, t):
    if isinstance(p[0], (int, float)): return tuple(x + (y - x) * t for x, y in zip(p, q))
    return tuple(mixed(x, y, t) for x, y in zip(p, q))


def between_keys(keys, f):
    """keys: (frame, pose). A pose is a dict with the arguments of pose()."""
    if f <= keys[0][0]: return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if f <= b:
            t = (f - a) / (b - a)
            t = t * t * (3 - 2 * t)
            return {k: mixed(p[k], q[k], t) for k in KEYS}
    return keys[-1][1]


def P(body=(0, 0, 0), at=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), ua=None, fa=None, th=((-.24, -.08, -.96), (.24, -.08, -.96)), ca=((-.06, .10, -1), (.06, .10, -1)), foot=((0, 0, -14), (0, 0, 14))):
    return dict(body=body, at=at, spine=spine, chest=chest, head=head, ua=ua, fa=fa, th=th, ca=ca, foot=foot)


# right limb first. He looks at the target, up to the front
READY = P((0, 0, -14), head=(-14, 0, 10), ua=((-.62, -.40, -.66), (.55, -.45, -.68)), fa=((.42, -.80, .30), (-.42, -.80, .30)))
WIND = P((-6, 0, -62), (0, .06, -.02), (-6, 0, -8), (-8, 0, -14), (-12, 0, 58), ((-.62, .30, .62), (.70, -.60, .12)), ((-.20, .52, .80), (.42, -.86, .22)),
         ((-.20, .02, -.98), (.20, -.92, .06)), ((-.08, .10, -1), (.06, -.10, -.95)), ((0, 0, -10), (-10, 0, 8)))
LET_GO = P((10, 0, 14), (0, -.10, -.10), (8, 0, 10), (10, 0, 14), (-18, 0, -20), ((-.52, -.52, .70), (.72, .20, -.45)), ((-.10, -.80, .62), (.30, .10, -.80)),
           ((-.26, .52, -.82), (.26, -.66, -.72)), ((-.10, .50, -.82), (.10, .16, -1)), ((36, 0, -10), (0, 0, 10)))
AFTER = P((30, 0, 34), (0, -.16, -.16), (14, 0, 12), (12, 0, 16), (-40, 0, -34), ((.18, -.80, -.58), (.72, .42, -.30)), ((.52, -.42, -.74), (.52, .50, -.10)),
          ((-.22, .70, -.62), (.28, -.70, -.68)), ((-.08, .74, -.50), (.10, .16, -1)), ((50, 0, -8), (0, 0, 10)))
CHEER = P((-6, 0, 0), (0, 0, 0), (-4, 0, 0), (-6, 0, 0), (-16, 0, 0), ((-.52, -.12, .84), (.52, -.12, .84)), ((-.16, -.10, .98), (.16, -.10, .98)))
THROW = (1, READY), (8, READY), (16, WIND), (19, WIND), (23, LET_GO), (28, AFTER), (33, AFTER), (40, CHEER), (52, CHEER), (61, READY)


def throw(f):
    """Three balls for a dollar. The ball leaves his right hand on frame 23. Then he celebrates, too early."""
    p = dict(between_keys(THROW, f))
    if 36 < f < 56:
        j = sin((f - 36) / 20 * pi) * sin((f - 36) * .9)
        p['head'] = (p['head'][0], p['head'][1] + 9 * j, p['head'][2])
        p['chest'] = (p['chest'][0], p['chest'][1] + 5 * j, p['chest'][2])
    pose(arm, **p)
    board((.42, .34, .10), (-10, 12, 24))
    stand()
    hop = max(0, sin((f - 40) / 12 * tau)) * .16 if 40 <= f <= 52 else 0
    q = arm.pose.bones['pelvis']
    q.location += q.bone.matrix_local.to_3x3().transposed() @ V((0, 0, hop))


SPLAT = P((-34, 0, 6), (0, .30, .12), (-8, 0, 0), (-10, 0, 0), (-26, 0, 0), ((-.80, -.52, .40), (.80, -.52, .40)), ((-.50, -.70, .55), (.50, -.70, .55)),
          ((-.34, -.80, -.30), (.34, -.80, -.42)), ((-.22, -.80, -.30), (.22, -.80, -.42)), ((-30, 0, -10), (-30, 0, 10)))
ROLL = P((-62, 0, -10), (0, .95, .10), (6, 0, 0), (4, 0, 0), (14, 0, 0), ((-.85, -.10, .50), (.85, -.10, .50)), ((-.60, -.50, .70), (.60, -.50, .70)),
         ((-.40, -.62, .50), (.40, -.70, .30)), ((-.26, -.80, .20), (.26, -.80, .10)), ((-50, 0, -10), (-50, 0, 10)))
SIT = P((-10, 0, 0), (0, 1.30, 0), (10, 0, 0), (10, 0, 0), (4, 0, 0), ((-.86, .30, -.34), (.86, .30, -.34)), ((-.50, .16, -.72), (.50, .16, -.72)),
        ((-.42, -.90, .02), (.42, -.90, .02)), ((-.16, -.98, -.10), (.16, -.98, -.10)), ((-62, 0, -18), (-62, 0, 18)))
SHAKE = {**SIT, 'spine': (18, 0, 0), 'chest': (16, 0, 0), 'head': (18, 0, 0)}
SULK = {**SIT, 'ua': ((-.44, -.62, -.62), (.44, -.62, -.62)), 'fa': ((.66, -.52, .30), (-.66, -.52, .14)), 'head': (-10, 0, 0)}
DUNKED = (4, SPLAT), (9, SPLAT), (14, ROLL), (21, SIT), (27, SHAKE), (42, SHAKE), (50, SULK), (61, SULK)


def soaked(f):
    p = dict(between_keys(DUNKED, f))
    w = hold(f, 25, 29, 38, 44)                                         # like a wet dog
    p['head'] = (p['head'][0], p['head'][1] + 8 * w * sin(f * 1.7), p['head'][2] + 42 * w * sin(f * 1.7 + .5))
    p['chest'] = (p['chest'][0], p['chest'][1], p['chest'][2] + 14 * w * sin(f * 1.7 - .4))
    if f > 48: p['head'] = (p['head'][0], p['head'][1] + 7 * hold(f, 48, 53, 90, 99), p['head'][2])
    pose(arm, **p)
    t = smooth((f - 3) / 19)
    board((.25 * t, 1.55 * t, 1.9 * 4 * t * (1 - t) * .8 + .02), (-88 * t, 360 * t * (t < 1), 14 * t))       # it lands behind him
    if f >= 12:
        stand()
        if t >= 1:                                                      # flat on the sand
            low, p = lowest(PLANK), arm.pose.bones['board']
            p.location += p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, .02 - low))
    elif f > 1:
        low = lowest(BODY)
        q = arm.pose.bones['pelvis']
        q.location += q.bone.matrix_local.to_3x3().transposed() @ V((0, 0, .55 * sin(pi * min(1, (f - 1) / 12)) - low))


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def now():
    return {p.name: p.matrix_basis.copy() for p in arm.pose.bones}


def between(a, b, t):
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    for p in arm.pose.bones:
        (l0, q0, s0), (l1, q1, s1) = a[p.name].decompose(), b[p.name].decompose()
        p.location, p.rotation_quaternion, p.scale = l0.lerp(l1, t), q0.slerp(q1, t), s0.lerp(s1, t)


def dunked(f):
    """The wave picks him up in the middle of a step and sits him down 1.3 m further back. Hold the last frame until he may get up."""
    if f <= 4:
        soaked(4)
        between(RUN, now(), (f - 1) / 3)
    else: soaked(f)


CLIPS = {'Surfer_BallThrow': (61, throw), 'Surfer_Dunked': (61, dunked)}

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
    az = radians(float(os.getenv('AZ', '-24'))); c.location = V((0, 0, 1.15)) + V((sin(az), -cos(az), .12)) * 5.6; c.rotation_euler = (V((0, 0, 1.1)) - c.location).to_track_quat('-Z', 'Y').to_euler()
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
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_BallThrow'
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
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-dunk.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-dunk.blend')
print('OUT saved surfer-dunk')
