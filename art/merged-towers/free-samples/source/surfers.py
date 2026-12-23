"""What Free Samples does to a surfer: three clips on the skeleton of the crowd, so all six looks can play them, and a tongue that stretches along.

python surfers.py               -> surfer-lick.blend and .glb. The surfer in the file is only there to look at.
python surfers.py look LickStuck:1 LickStuck:60    -> work/surfers.png, those frames, with a sample in front of him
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

# the first moment of Run, so LickFree ends where the running starts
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


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def mix(keys, f):
    """keys: (frame, value), eased in between. Values are numbers or nested tuples of numbers."""
    def blend(p, q, t): return p + (q - p) * t if isinstance(p, (int, float)) else tuple(blend(x, y, t) for x, y in zip(p, q))
    if f <= keys[0][0]: return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if f <= b: return blend(p, q, smooth((f - a) / (b - a)))
    return keys[-1][1]


ICE = V((0, -1.05, 1.30))               # where the tongue touches, seen from the middle of his feet
MOUTH = V((0, -.352, 1.375))            # his mouth at rest
LICK, STUCK, FREE = 30, 120, 26
CONE = V((0, -1.93, 0))                 # the middle of a sample he licks
PELVIS = arm.data.bones['pelvis']
state = dict(tip=ICE.copy(), loose=0.)

# right arm, left arm: upper arm and forearm
BACK = ((-.55, .55, -.62), (.55, .55, -.62)), ((-.40, -.30, -.80), (.40, -.30, -.80))              # hands behind him, very polite
WIDE = ((-.95, .10, .05), (.95, .10, .05)), ((-.70, -.45, .50), (.70, -.45, .50))
PULL = ((-.55, -.75, -.10), (.55, -.75, -.10)), ((.35, -.85, .28), (-.35, -.85, .28))              # both hands on his own tongue
PUSH = ((-.55, -.80, -.05), (.55, -.80, -.05)), ((-.05, -1, .10), (.05, -1, .10))                  # both hands on the ice
LEGS = ((-.26, -.12, -.95), (.26, .10, -.95)), ((-.08, .16, -1), (.08, .16, -1))
BRACE = ((-.34, -.62, -.72), (.34, -.62, -.72)), ((-.10, -.10, -1), (.10, -.10, -1))               # heels in the sand
SCRAMBLE = ((-.22, .10, -.95), (.22, -.55, -.80)), ((-.05, .55, -.85), (.05, .30, -.95))


def stance(lean, at, head, arms, legs, twist=0., foot=0.):
    pose(arm, (lean, 0, twist), (0, at, 0), (lean * .15, 0, twist * .4), (lean * .1, 0, twist * .3), head, ua=arms[0], fa=arms[1], th=legs[0], ca=legs[1], foot=((foot, 0, -14), (foot, 0, 14)))


def lick(f):
    """The good part. Slowly up, and once more."""
    w = tau * (f - 1) / LICK
    up = .5 - .5 * cos(w)
    stance(20 + 2 * sin(w), -.20, (-14 - 16 * up, 0, 4 * sin(w)), BACK, LEGS, 2 * sin(w))
    board(*BOARD(w))
    stand()
    state.update(tip=ICE + V((0, .015 * sin(w), -.02 + .17 * up)), loose=0.)


def stuck(f):
    """It doesn't let go. He leans back with all his weight, it snaps him into the ice, he pushes with both hands."""
    w = tau * (f - 1) / STUCK
    heave = smooth((f - 12) / 6) * (1 - smooth((f - 57) / 4))
    beat = heave * sin(tau * (f - 14) / 14)
    lean = mix([(1, 20), (8, 13), (20, -19), (56, -24), (62, 25), (67, 20), (106, 15), (121, 20)], f) - 4 * beat
    at = mix([(1, -.20), (8, -.12), (20, .16), (56, .22), (62, -.24), (106, -.13), (121, -.20)], f)
    push = smooth((f - 66) / 8) * (1 - smooth((f - 104) / 12))
    run = push * sin(tau * (f - 70) / 9)                                    # his feet go, he doesn't
    shake = 9 * push * sin(tau * (f - 70) / 12) + 5 * beat
    head = mix([(1, (-14, 0, 0)), (8, (-4, 0, 0)), (20, (10, 0, 0)), (56, (14, 0, 0)), (62, (-22, 0, 0)), (70, (-6, 0, 0)), (106, (2, 0, 0)), (121, (-14, 0, 0))], f)
    arms = mix([(1, BACK), (10, WIDE), (20, PULL), (56, PULL), (61, WIDE), (70, PUSH), (106, PUSH), (121, BACK)], f)
    legs = mix([(1, LEGS), (10, LEGS), (20, BRACE), (57, BRACE), (63, LEGS), (121, LEGS)], f)
    if push > .01:
        a, b = SCRAMBLE, tuple(tuple(V((-q.x, q.y, q.z)) for q in map(V, p[::-1])) for p in SCRAMBLE)
        t = .5 + .5 * run
        legs = tuple(tuple(tuple(V(x) * (1 - push) + (V(y) * t + V(z) * (1 - t)) * push) for x, y, z in zip(p, q, r)) for p, q, r in zip(legs, a, b))
    stance(lean, at, (head[0], shake * .5, shake), arms, legs, 3 * beat, -20 * heave)
    board(*BOARD(w))
    stand()
    state.update(tip=ICE - V((0, 0, .02)), loose=0.)


BOARD = lambda w: ((.42, .34, .10), (-9 + 1.5 * sin(w), 13 + 2 * sin(w + 1), 24))        # stuck in the sand next to him


def now():
    return {p.name: p.matrix_basis.copy() for p in arm.pose.bones}


def between(a, b, t):
    t = smooth(t)
    for p in arm.pose.bones:
        (l0, q0, s0), (l1, q1, s1) = a[p.name].decompose(), b[p.name].decompose()
        p.location, p.rotation_quaternion, p.scale = l0.lerp(l1, t), q0.slerp(q1, t), s0.lerp(s1, t)


def free(f):
    """It lets go while he's pulling. The tongue comes home first. Ends on the first frame of Run."""
    stuck(50)
    a = now()
    stance(-30, .42, (24, 0, 0), WIDE, BRACE, 0, -24)
    board(*BOARD(0))
    stand()
    b = now()
    if f <= 8: between(a, b, (f - 1) / 7)
    else: between(b, RUN, (f - 11) / (FREE - 11))
    if 1 < f < FREE - 3: stand()
    state.update(tip=ICE - V((0, 0, .02)), loose=min(1, max(0, (f - 1) / 6)))


CLIPS = {'Surfer_Lick': (LICK + 1, lick), 'Surfer_LickStuck': (STUCK + 1, stuck), 'Surfer_LickFree': (FREE, free)}


# ---------------------------------------------------------------- the tongue: a mesh of its own on three bones, because it has to stretch

def make_tongue():
    with bpy.data.libraries.load(HOME + '/free-samples.blend') as (there, here): here.materials = ['M_Free_Paint']
    sys.path.insert(0, HERE)
    from tiles import GRID, NAMES
    vs, fs, uv, who = [], [], [], []

    def tube(rows, tile, bone, closed=True):
        i0, n, t = len(vs), len(rows[0]), NAMES.index(tile)
        vs.extend(sum(rows, []))
        who.extend([bone] * (len(rows) * n))
        quads = [[i0 + j * n + i, i0 + j * n + (i + 1) % n, i0 + (j + 1) * n + (i + 1) % n, i0 + (j + 1) * n + i] for j in range(len(rows) - 1) for i in range(n)]
        for q in quads + ([list(range(i0, i0 + n))[::-1], list(range(len(vs) - n, len(vs)))] if closed else []):
            fs.append(q)
            uv.extend([((t % GRID + .2 + .6 * (k % n) / n) / GRID, (GRID - 1 - t // GRID + .2 + .6 * (k // n) / max(1, len(rows))) / GRID) for k in [v - i0 for v in q]])
    n = 12
    oval_ = lambda y, a, b, z=0: [V((a * cos(tau * i / n), y, z - b * sin(tau * i / n))) for i in range(n)]
    tube([oval_(.05, .118, .082), oval_(-.002, .118, .082), oval_(-.010, .100, .066)], 'choco', 'mouth')
    # one metre long along -Y. The bone gives it the right length
    tube([oval_(-t, *q) for t, q in ((0, (.095, .055)), (.10, (.110, .062)), (.35, (.105, .058)), (.65, (.100, .056)), (.90, (.115, .062)), (1.0, (.125, .066)))], 'tongue', 'tongue')
    tube([oval_(y, a, b) for y, a, b in ((.10, .07, .045), (.06, .14, .10), (.015, .175, .14), (-.015, .18, .145), (-.05, .14, .11))], 'tongue', 'tip')
    data = bpy.data.armatures.new('SurferTongue')
    rig = bpy.data.objects.new('SurferTongue', data)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for name, at in (('tongue_root', V((0, 0, 0))), ('mouth', MOUTH), ('tongue', MOUTH), ('tip', ICE)):
        b = data.edit_bones.new(name)
        b.head, b.tail = at, at + V((0, .2, 0))
        if name != 'tongue_root': b.parent = data.edit_bones['tongue_root']
    bpy.ops.object.mode_set(mode='OBJECT')
    at = dict(mouth=MOUTH, tongue=MOUTH, tip=ICE)
    me = bpy.data.meshes.new('SurferTongue_Mesh')
    me.from_pydata([v + at[w] for v, w in zip(vs, who)], [], fs)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for q in uv for c in q])
    me.materials.append(here.materials[0])
    me.shade_smooth()
    o = bpy.data.objects.new('SurferTongue_Mesh', me)
    scene.collection.objects.link(o)
    for w in ('mouth', 'tongue', 'tip'): o.vertex_groups.new(name=w).add([i for i, q in enumerate(who) if q == w], 1, 'REPLACE')
    o.parent = rig
    o.modifiers.new('Armature', 'ARMATURE').object = rig
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    return rig


def follow():
    """Puts the tongue between his mouth and the ice, for the pose he's in now."""
    bpy.context.view_layer.update()
    p = arm.pose.bones['head']
    m = p.matrix @ p.bone.matrix_local.inverted()
    mouth = m @ MOUTH
    tip = state['tip'].lerp(mouth + m.to_3x3() @ V((0, -.10, -.03)), state['loose'])
    way = tip - mouth
    long = max(.05, way.length)
    thin = max(.72, min(1.12, (.55 / long) ** .35))
    b = rig_.pose.bones
    b['mouth'].location, b['mouth'].rotation_quaternion = mouth - MOUTH, m.to_quaternion()
    b['tongue'].location, b['tongue'].rotation_quaternion, b['tongue'].scale = mouth - MOUTH, V((0, -1, 0)).rotation_difference(way), (thin, long, thin)
    b['tip'].location = tip - ICE
    b['tip'].rotation_quaternion = Quaternion().slerp(m.to_quaternion(), state['loose'])
    b['tip'].scale = (V((1, 1, 1)) * (1 - .45 * state['loose'])) if state['loose'] else (1, 1, 1)


rig_ = make_tongue()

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
    az = radians(float(os.getenv('AZ', '-24'))); c.location = V((0, -.7, 1.15)) + V((sin(az), -cos(az), .12)) * 7.2; c.rotation_euler = (V((0, -.7, 1.1)) - c.location).to_track_quat('-Z', 'Y').to_euler()
    with bpy.data.libraries.load(HOME + '/free-samples.blend') as (have, want): want.objects = ['SampleCone', 'SampleIce']
    for q in want.objects: s.collection.objects.link(q); q.location = CONE
    jobs = [(n, int(q)) for a in sys.argv[2:] for n, q in [a.split(':')]]
    sheet = Image.new('RGB', (330 * min(6, len(jobs)), 420 * ((len(jobs) + 5) // 6)))
    for k, (n, f) in enumerate(jobs):
        CLIPS['Surfer_' + n][1](f)
        follow()
        s.render.filepath = HOME + '/work/s_.png'; bpy.ops.render.render(write_still=True)
        sheet.paste(Image.open(s.render.filepath).convert('RGB'), (k % 6 * 330, k // 6 * 420))
    sheet.save(HOME + '/work/surfers.png')
    raise SystemExit

rig_.animation_data_create()
for name, (frames, fn) in CLIPS.items():
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks: t.mute = True
    poses['clip'](arm, name, frames, fn, 1)
    # the same frames for the tongue
    for t in arm.animation_data.nla_tracks: t.mute = True
    action = bpy.data.actions.new(name.replace('Surfer', 'Tongue'))
    rig_.animation_data.action = action
    for f in range(1, frames + 1):
        fn(f)
        follow()
        for p in rig_.pose.bones:
            if p.name == 'tongue_root': continue
            for channel in ('location', 'rotation_quaternion', 'scale'): p.keyframe_insert(channel, frame=f, group=p.name)
    track = rig_.animation_data.nla_tracks.new()
    track.name = action.name
    track.strips.new(action.name, 1, action).name = action.name
    track.mute = name != 'Surfer_LickStuck'
    rig_.animation_data.action = None
poses['rest'](arm)
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_LickStuck'
for a in bpy.data.actions: a.use_fake_user = True
for i in bpy.data.images:                       # he is only there to look at, so a small copy of the crowd's picture will do
    if i.size[0] > 1024:
        i.scale(1024, 1024)
        i.pack()
bpy.ops.object.select_all(action='DESELECT')
kip.name = kip.data.name = 'Kip'
arm.hide_viewport = False
tongue_ = bpy.data.objects['SurferTongue_Mesh']
for o in (rig_, tongue_): o.select_set(True)
arm.select_set(True)
kip.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-lick.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-lick.blend')
print('OUT saved surfer-lick')
