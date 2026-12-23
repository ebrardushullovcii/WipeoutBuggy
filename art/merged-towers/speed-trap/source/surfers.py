"""What the Speed Trap does to a surfer: two clips on the skeleton of the crowd, so all six looks can play them.

python surfers.py               -> surfer-guilty.blend and .glb. The surfer in the file is only there to look at.
python surfers.py look 1 5 9    -> work/surfers.png, those frames of both clips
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

# the first moment of Run, so Caught starts where the running stops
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

FOOT_L, FOOT_R = ([v.index for v in kip.data.vertices if any(kip.vertex_groups[g.group].name == n and g.weight > .5 for g in v.groups)] for n in ('foot.L', 'foot.R'))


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


GUILTY = 96


def guilty(f):
    """Who, me? Running? He hides a two metre surfboard behind his back, studies the sand and draws a circle in it with his toes."""
    w = tau * (f - 1) / GUILTY
    peek = hold(f, 40, 46, 58, 64)                      # looks up: is he still writing?
    away = hold(f, 68, 74, 88, 94)                      # looks away and whistles
    toe = w * 3
    x, y = .055 * sin(toe), .075 * cos(toe)
    sway = 3.5 * sin(w)
    shrug = bump(f, 42, 62)
    lift = .10
    for _ in range(4):                                  # one foot carries him, the toes of the other one just touch the sand
        pose(arm, (3, sway * .5, 4), (.045, .02, 0), (6 - 3 * peek, sway * .4, 0), (10 - 9 * peek - 5 * away, 0, 3 * sin(w)),
             (17 - 26 * peek - 24 * away, 7 - 6 * peek + 7 * away, 16 - 20 * peek - 44 * away),
             ua=((-.42, .46, -.72 + .10 * shrug), (.42, .50, -.72 + .10 * shrug)), fa=((.66, .26, -.40), (-.66, .44, -.40)),
             th=((-.20 + x, -.34 + y - lift, -.92), (.15, .02, -1)), ca=((-.10 + x, -.06 + y + 1.5 * lift, -1), (.05, .05, -1)),
             foot=((24, 0, -20), (0, 0, 16)))
        stand(FOOT_L)
        lift -= (lowest(FOOT_R) - .006) * 2.2
    board((-.61 + .02 * sin(w), .76, .10), (-4, 4 + 3 * sin(w), 0))


def frozen(f):
    """The flash. Heels in the sand, everything else keeps going."""
    b = sin(f * 2.1) * max(0, 1 - (f - 3) / 8)
    pose(arm, (-17 + 3 * b, 0, 0), (0, .10, -.05), (-4 + 3 * b, 0, 0), (-9, 0, 5 * b), (-12 + 5 * b, 0, 4 * b),
         ua=((-.95, -.20, .38 + .1 * b), (.95, -.20, .30 - .1 * b)), fa=((-.45, -.30, .95), (.45, -.30, .95)),
         th=((-.24, -.70, -.78), (.24, -.52, -.88)), ca=((-.06, -.22, -.98), (.06, -.12, -1)), foot=((-26, 0, -8), (-20, 0, 8)))
    board((.30, -.10, .20 + .05 * b), (-16, 14 + 4 * b, 0))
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
    """Out of the run, frozen by the flash, and the board disappears behind his back. Ends where Guilty starts."""
    if f <= 4:
        frozen(4)
        p = now()
        between(RUN, p, (f - 1) / 3)
    elif f <= 12:
        frozen(f)
    else:
        frozen(12)
        p = now()
        guilty(1)
        between(p, now(), (f - 12) / 9)
        if f < 21: stand()


CLIPS = {'Surfer_Caught': (21, caught), 'Surfer_Guilty': (GUILTY + 1, guilty)}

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
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_Guilty'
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
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-guilty.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-guilty.blend')
print('OUT saved surfer-guilty')
