"""What Wacky Walter does to a surfer: two clips on the skeleton of the crowd, so all six looks can play them.

python surfers.py               -> surfer-wacky.blend and .glb. The surfer in the file is only there to look at.
python surfers.py look Look:7 Copycat:30    -> work/surfers.png, those frames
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

# the first moment of Run, so Surfer_Look starts where the running stops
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


DANCE = 96


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def wave(f, n=1, late=0.):
    return sin(tau * n * (f - 1) / DANCE - late)


def copycat(f):
    """He is a tube man now. Arms up, no bones, and once in every round all the air goes out of him."""
    fold = hold(f, 54, 61, 65, 70)
    whip = hold(f, 65, 71, 72, 84)
    beat = .5 + .5 * wave(f, 4, pi / 2)
    s = lambda late=0.: wave(f, 2, late)
    arms = []
    for k, lead in ((-1, 0), (1, 2.2)):
        up, out = wave(f, 2, lead), wave(f, 4, lead + .8)
        a = V((k * (.62 - .30 * up), -.10 + .28 * out, .86 + .12 * up)).normalized()
        b = V((k * (.10 - .85 * wave(f, 2, lead + 1.0)), -.12 + .30 * wave(f, 4, lead + 1.6), .92)).normalized()
        a = a.lerp(V((k * .42, -.66, -.52)), fold)                          # they hang when he folds
        b = b.lerp(V((k * .12, -.24, -1)), fold)
        a = a.lerp(V((k * .30, .05, 1)), whip)
        b = b.lerp(V((k * .16, .10, 1)), whip)
        arms.append((a, b))
    ua, fa = zip(*arms)
    calm = 1 - fold
    pose(arm, (22 * fold - 5 * whip, 8 * s() * calm, 7 * s(.5) * calm), (.05 * s() * calm, .10 * fold, 0),
         (4 + 26 * fold - 5 * whip, 11 * s(.7) * calm, 0), (4 + 34 * fold - 10 * whip, 16 * s(1.3) * calm, 10 * s(1.0) * calm),
         (-10 + 24 * fold - 10 * whip, 14 * s(2.1) * calm, 10 * s(1.6) * calm), ua=ua, fa=fa,
         th=((-.26 - .10 * s(), -.16 - .20 * beat - .34 * fold, -.95), (.26 - .10 * s(), -.16 - .20 * beat - .34 * fold, -.95)),
         ca=((-.05, .12 + .26 * beat + .40 * fold, -1), (.05, .12 + .26 * beat + .40 * fold, -1)), foot=((0, 0, -18), (0, 0, 18)))
    board(*BOARD)
    stand()


BOARD = (.42, .34, .04), (-10, 14, 20)                                      # planted in the sand next to him


def stare(f):
    """What is THAT? Heels in the sand, head all the way back. It is very tall."""
    b = sin(f * 1.7) * max(0, 1 - (f - 5) / 8)
    pose(arm, (-9 + 4 * b, 0, 0), (0, .06, 0), (-6 + 4 * b, 0, 0), (-10 + 3 * b, 0, 3 * b), (-34 + 5 * b, 0, 4 * b),
         ua=((-.72, -.24, -.60 + .15 * b), (.72, -.24, -.60 - .15 * b)), fa=((-.52, -.70, .16), (.52, -.70, .16)),
         th=((-.24, -.44, -.90), (.24, -.16, -.97)), ca=((-.06, .02, -1), (.06, .10, -1)), foot=((-6, 0, -10), (0, 0, 14)))
    board((.38, .22, .10), (-12, 9 + 5 * b, 16))
    stand()


def now():
    return {p.name: p.matrix_basis.copy() for p in arm.pose.bones}


def between(a, b, t):
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    for p in arm.pose.bones:
        (l0, q0, s0), (l1, q1, s1) = a[p.name].decompose(), b[p.name].decompose()
        p.location, p.rotation_quaternion, p.scale = l0.lerp(l1, t), q0.slerp(q1, t), s0.lerp(s1, t)


def look(f):
    """Out of the run, a long look up, and his arms start to rise. Ends where Copycat starts."""
    if f <= 6:
        stare(6)
        between(RUN, now(), (f - 1) / 5)
    elif f <= 13:
        stare(f)
    else:
        stare(13)
        p = now()
        copycat(1)
        between(p, now(), (f - 13) / 8)
        if f < 21: stand()


CLIPS = {'Surfer_Look': (21, look), 'Surfer_Copycat': (DANCE + 1, copycat)}

if len(sys.argv) > 1 and sys.argv[1] == 'look':
    from PIL import Image
    s = scene
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    l = bpy.data.lights.new('L', 'SUN'); l.energy = 3.5; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = (.8, 0, -.5)
    g = bpy.data.meshes.new('g'); g.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new('g', g))
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 52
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
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_Copycat'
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
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-wacky.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-wacky.blend')
print('OUT saved surfer-wacky')
