"""What the Slushie Machine does to a surfer: two clips on the skeleton of the crowd, so all six looks can play them.

python surfers.py               -> surfer-slush.blend and .glb. The surfer in the file is only there to look at.
python surfers.py look SlushStuck:1 SlushStuck:60    -> work/surfers.png, those frames, with a heap of slush around him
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

# the first moment of Run, so SlushCaught starts where the running stops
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


STUCK = 120
# right arm, left arm: upper arm and forearm
PUSH = ((-.62, -.30, -.60), (.62, -.30, -.60)), ((-.52, -.80, -.10), (.52, -.80, -.10))         # both hands on the slush
SCOOP = ((-.30, -.62, -.66), (.70, -.20, -.50)), ((.20, -.92, -.42), (.70, -.62, -.05))
TASTE = ((-.36, -.84, -.16), (.70, -.20, -.50)), ((.60, -.36, .72), (.70, -.62, -.05))
FREEZE = ((-.88, -.24, .16), (.88, -.24, .16)), ((.52, -.20, .86), (-.52, -.20, .86))
ORDER = (1, PUSH), (44, PUSH), (52, SCOOP), (60, TASTE), (74, TASTE), (80, FREEZE), (104, FREEZE), (114, PUSH), (121, PUSH)


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def arms(f):
    for (a, p), (b, q) in zip(ORDER, ORDER[1:]):
        if f <= b:
            t = smooth((f - a) / (b - a))
            return [[V(x).normalized().lerp(V(y).normalized(), t) for x, y in zip(m, n)] for m, n in zip(p, q)]


def stuck(f):
    """Up to the waist in slush. He pulls, it doesn't let go. Then he tastes it, and gets a brain freeze of his own."""
    w = tau * (f - 1) / STUCK
    pull = hold(f, 2, 10, 34, 44)
    twist = pull * sin(tau * (f - 2) / 14)                                  # left, right, left
    up = pull * sin(tau * (f - 2) / 7) ** 2
    look = hold(f, 40, 47, 54, 60)                                          # what is this anyway?
    taste = hold(f, 54, 60, 72, 77)
    cold = hold(f, 74, 79, 102, 112)
    buzz = cold * sin(f * 2.4)
    chew = taste * sin((f - 60) * 1.3)
    ua, fa = arms(f)
    pose(arm, (3 * up - 2 * cold, 2.5 * twist, 9 * twist), (.03 * twist, .02 * cold, 0), (5 * pull - 3 * cold, 5 * twist, 6 * twist), (8 * pull + 10 * look - 10 * cold, 4 * twist + 2 * buzz, 8 * twist),
         (-10 * pull + 16 * look - 6 * taste + 3 * chew - 16 * cold + 2 * sin(w), 6 * twist + 7 * buzz + 6 * taste, -8 * twist + 5 * buzz),
         ua=ua, fa=fa, th=((-.30, -.10, -.95), (.30, .06, -.95)), ca=((-.10, .10, -1), (.10, .10, -1)), foot=((0, 0, -16), (0, 0, 16)))
    board(*BOARD(w))
    stand()


BOARD = lambda w: ((.36, .28, .10), (-9 + 1.5 * sin(w), 13 + 2 * sin(w + 1), 24))        # stuck next to him


def hit(f):
    """It comes from the front. Arms up, and everything above the waist keeps going."""
    b = sin(f * 1.6) * max(0, 1 - (f - 4) / 9)
    pose(arm, (13 + 7 * b, 0, 4 * b), (0, -.03, 0), (10 + 8 * b, 0, 0), (12 + 8 * b, 0, 6 * b), (-24 - 8 * b, 0, 5 * b),
         ua=((-.86, -.34, .50 + .15 * b), (.86, -.34, .42 - .15 * b)), fa=((-.40, -.42, .85), (.40, -.42, .85)),
         th=((-.30, -.10, -.95), (.30, .06, -.95)), ca=((-.10, .10, -1), (.10, .10, -1)), foot=((0, 0, -16), (0, 0, 16)))
    board((.34, .22, .16 + .05 * b), (-14, 8 + 5 * b, 16))
    stand()


def now():
    return {p.name: p.matrix_basis.copy() for p in arm.pose.bones}


def between(a, b, t):
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    for p in arm.pose.bones:
        (l0, q0, s0), (l1, q1, s1) = a[p.name].decompose(), b[p.name].decompose()
        p.location, p.rotation_quaternion, p.scale = l0.lerp(l1, t), q0.slerp(q1, t), s0.lerp(s1, t)


def caught(f):
    """Out of the run and into the slush. Ends where SlushStuck starts."""
    if f <= 5:
        hit(5)
        between(RUN, now(), (f - 1) / 4)
    elif f <= 13:
        hit(f)
    else:
        hit(13)
        p = now()
        stuck(1)
        between(p, now(), (f - 13) / 8)
        if f < 21: stand()


CLIPS = {'Surfer_SlushCaught': (21, caught), 'Surfer_SlushStuck': (STUCK + 1, stuck)}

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
    with bpy.data.libraries.load(HOME + '/slushie-machine.blend') as (have, want): want.objects = ['SlushCollar']
    if os.getenv('BARE') is None: s.collection.objects.link(want.objects[0])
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
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_SlushStuck'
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
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-slush.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-slush.blend')
print('OUT saved surfer-slush')
