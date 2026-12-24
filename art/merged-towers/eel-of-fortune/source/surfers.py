"""What the Eel of Fortune does to a surfer who is wet: one clip on the skeleton of the crowd, so all six looks can play it.

python surfers.py               -> surfer-jackpot.blend and .glb. The surfer in the file is only there to look at.
python surfers.py look Jackpot:8 Jackpot:40   -> work/surfers.png, those frames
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

# the first moment of Run, so Jackpot starts where the running stops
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


# right limb first. The current makes a star of him
STAR = P((-4, 0, 0), (0, 0, .34), (-7, 0, 0), (-10, 0, 0), (-20, 0, 0), ((-.80, -.10, .52), (.80, -.10, .52)), ((-.66, -.08, .74), (.66, -.08, .74)),
         ((-.56, -.10, -.82), (.56, -.10, -.82)), ((-.52, .02, -.85), (.52, .02, -.85)), ((34, 0, -12), (34, 0, 12)))
STIFF = P((0, 0, 0), (0, 0, 0), (0, 0, 0), (-3, 0, 0), (-8, 0, 0), ((-.94, -.08, .10), (.94, -.08, .10)), ((-.92, -.12, .24), (.92, -.12, .24)),
          ((-.30, -.05, -.95), (.30, -.05, -.95)), ((-.10, .06, -1), (.10, .06, -1)))
LIMP = P((8, 0, 0), (0, 0, 0), (10, 0, 0), (14, 0, 0), (12, 0, 0), ((-.44, -.24, -.86), (.44, -.24, -.86)), ((-.20, -.44, -.88), (.20, -.44, -.88)),
         ((-.26, -.22, -.94), (.26, -.22, -.94)), ((-.10, .24, -.97), (.10, .24, -.97)))
WON = P((-6, 0, 0), (0, 0, 0), (-6, 0, 0), (-10, 0, 0), (-18, 0, 0), ((-.56, -.16, .81), (.56, -.16, .81)), ((-.12, -.14, .98), (.12, -.14, .98)))
PRIZE = (3, STAR), (18, STAR), (22, STIFF), (27, STIFF), (34, LIMP), (44, LIMP), (50, WON), (61, WON)
BUZZ, DROPS, FRAMES = 18, 24, 61                       # the last frame of the shock, when his board comes down, and the whole clip


def won(f):
    """He is wet, so he gets the main prize. A star in the air until frame 18, stiff, dizzy like the eel, and then it dawns on him: he has won!"""
    p = {k: list(v) for k, v in between_keys(PRIZE, f).items()}
    b = (1 if int(f) % 2 else -1) * (1 - smooth((f - BUZZ) / 7))      # the buzz between two frames
    beat = abs(sin((f - 3) / 5 * pi)) * (f <= BUZZ)                 # three hard ones
    p['body'] = (p['body'][0] - 4 * beat, 3 * b, 4 * b)
    p['chest'] = (p['chest'][0] - 6 * beat, 4 * b, -5 * b)
    p['head'] = (p['head'][0] - 6 * beat, 7 * b, 6 * b)
    for k in ('ua', 'fa', 'th', 'ca'): p[k] = [(x + .05 * b, y, z + .07 * b * s + (.16 * beat if k in ('ua', 'fa') else 0)) for (x, y, z), s in zip(p[k], (1, -1))]
    dizzy = smooth((f - 27) / 6) * (1 - smooth((f - 45) / 6))        # his head goes round, and the rest of him follows
    a = (f - 27) / 16 * tau
    p['head'] = (p['head'][0] + 20 * dizzy * cos(a), p['head'][1] + 20 * dizzy * sin(a), p['head'][2])
    p['body'] = (p['body'][0] + 6 * dizzy * cos(a - .8), p['body'][1] + 8 * dizzy * sin(a - .8), p['body'][2])
    pose(arm, **p)
    t = (f - 2) / 5
    up, down = smooth(t), smooth((f - DROPS + 5) / 5) if f < DROPS else 1
    board((.55 * down - .50 * up * (1 - down), .10, 1.55 * up * (1 - down) + .03 * b * up), (7 * b * up, 90 * up * (1 - down), 6 * b * up))      # it hangs over his head for as long as he does
    if f <= BUZZ:
        q = arm.pose.bones['pelvis']
        low = lowest(BODY)
        q.location += q.bone.matrix_local.to_3x3().transposed() @ V((0, 0, .30 + .05 * beat - low))
    else:
        fall = .30 * (1 - min(1, (f - BUZZ) / 4) ** 2)
        hop = .22 * abs(sin((f - 50) / 5.5 * pi)) if 50 <= f <= 61 else 0
        stand()
        q = arm.pose.bones['pelvis']
        q.location += q.bone.matrix_local.to_3x3().transposed() @ V((0, 0, fall + hop))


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


def jackpot(f):
    """Out of the run and into the air within two frames."""
    if f <= 3:
        won(3)
        between(RUN, now(), (f - 1) / 2)
    else: won(f)


CLIPS = {'Surfer_Jackpot': (FRAMES, jackpot)}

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
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_Jackpot'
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
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-jackpot.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-jackpot.blend')
print('OUT saved surfer-jackpot')
