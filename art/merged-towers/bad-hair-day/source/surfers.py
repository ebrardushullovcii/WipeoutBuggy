"""What Bad Hair Day does to the surfers: two clips on the skeleton of the crowd, hair that stands on end for each of the six looks, and the sparks between them.

python surfers.py                          -> surfer-charged.blend and .glb. Kip is only there to look at.
python surfers.py look Charged:5 Cling:9   -> work/surfers.png, those frames. LOOK=coco shows somebody else, CLUMP=1 the whole clump
"""
import json
import os
import random
import sys
from math import atan2, cos, pi, radians, sin, tau

import bpy
from mathutils import Matrix, Quaternion, Vector as V
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')
LOOK = os.getenv('LOOK', 'kip')
# root and body of everybody's hair. The tips are nearly white, because that is where the sparks jump off
HAIR = dict(kip=('c9851f', 'f0b63c'), june=('a7b0bd', 'dfe5ec'), finn=('b8431a', 'ee7426'), coco=('241a22', '4a3440'), bo=('17131a', '3a2f38'), luna=('d9648f', 'f79ab8'))
HEAD = V((0, -.09, 1.62))
# the clump: where five of them stand around the middle, back to back. Direction, distance, height, lean outwards, roll. Metres and degrees
CLUMP = [(0, .40, .10, 8, 0), (74, .42, .42, 16, -10), (143, .40, .18, 10, 8), (214, .43, .55, 20, 12), (287, .41, .28, 12, -8)]

# pose(), clip() and the other helpers of the clips that the weapons use
poses = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}
args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses)
sys.argv = args
pose = poses['pose']

bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/crowd/surfer-crowd.blend', load_ui=False)
scene = bpy.context.scene
arm = bpy.data.objects['surfer-crowd']
people = {n: bpy.data.objects['surfer-%s_LOD0' % n] for n in LOOKS}
for o in people.values(): o.hide_viewport = o.hide_render = False

# the first moment of Run, so Charged starts where the running stops
for t in arm.animation_data.nla_tracks: t.mute = True
arm.animation_data.action = bpy.data.actions['Run']
arm.animation_data.action_slot = arm.animation_data.action.slots[0]
scene.frame_set(1)
bpy.context.view_layer.update()
RUN = {p.name: p.matrix_basis.copy() for p in arm.pose.bones}
arm.animation_data_clear()
for p in arm.pose.bones: p.matrix_basis.identity()
bpy.context.view_layer.update()
for o in list(bpy.data.objects):
    if o is not arm and o not in people.values(): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
scene.render.fps = 30


# ---------------------------------------------------------------- the hair

def materials():
    """One small picture with a stripe for each look: root at the bottom, tip at the top."""
    size = 64
    i = bpy.data.images.new('SurferFrizz', size * len(LOOKS), size)
    rgb = lambda c: [int(c[k:k + 2], 16) / 255 for k in (0, 2, 4)]
    px = []
    for y in range(size):
        t = y / (size - 1)
        for n in LOOKS:
            a, b = map(rgb, HAIR[n])
            tip = [q * .35 + w * .65 for q, w in zip(b, (.93, .86, 1))]
            c = [p + (q - p) * min(1, t / .45) for p, q in zip(a, b)] if t < .72 else [p + (q - p) * (t - .72) / .28 for p, q in zip(b, tip)]
            for x in range(size):
                s = 1 + .07 * sin(x * 1.1) + .05 * sin(x * 2.7 + 1)
                px += [min(1, v * s) for v in c] + [1]
    i.pixels = px
    i.filepath_raw = '//source/maps/SurferFrizz.png'
    i.file_format = 'PNG'
    i.pack()
    out = []
    for name in ('M_SurferFrizz', 'M_SurferZap'):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Roughness'].default_value = .5
        if name.endswith('Zap'):
            p.inputs['Base Color'].default_value = p.inputs['Emission Color'].default_value = (1, .62, .04, 1)
            p.inputs['Emission Strength'].default_value = 1.6
        else:
            t = m.node_tree.nodes.new('ShaderNodeTexImage')
            t.image = i
            m.node_tree.links.new(t.outputs[0], p.inputs['Base Color'])
        out.append(m)
    return out


FRIZZ, ZAP = materials()


def axes(d):
    w = V(d).normalized()
    u = (V((0, 0, 1)) if abs(w.z) < .9 else V((1, 0, 0))).cross(w).normalized()
    return u, w.cross(u), w


def spike(vs, fs, uvs, a, d, length, r, column, n=4, k=4, bend=0.):
    u, v, w = axes(d)
    base = len(vs)
    for j in range(k):
        t = j / (k - 1)
        q = (.8, 1, .55, .03)[j] if k == 4 else 1 - t
        c = a + w * length * t + u * bend * sin(pi * t * 1.3)
        vs.extend([c + (u * cos(tau * i / n) + v * sin(tau * i / n)) * r * q for i in range(n)])
    for j in range(k - 1):
        for i in range(n):
            fs.append((base + j * n + i, base + j * n + (i + 1) % n, base + (j + 1) * n + (i + 1) % n, base + (j + 1) * n + i))
            x = lambda q: (column + .08 + .84 * abs(q / n * 2 - 1)) / len(LOOKS)
            uvs.extend([(x(i), .01 + .98 * j / (k - 1)), (x(i + 1), .01 + .98 * j / (k - 1)), (x(i + 1), .01 + .98 * (j + 1) / (k - 1)), (x(i), .01 + .98 * (j + 1) / (k - 1))])


def frizz(look):
    """Hair that stands on end, grown on this look's own hairstyle. It leaves the face free. Bo's comes out from under his hat."""
    o = people[look]
    head = o.vertex_groups['head'].index
    on_head = [any(g.group == head and g.weight > .5 for g in v.groups) for v in o.data.vertices]
    tree = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons if all(on_head[i] for i in p.vertices)])
    rnd = random.Random(LOOKS.index(look) + 3)
    vs, fs, uvs = [], [], []
    many = 46
    for k in range(many):
        az = 360 * k * .381966 % 360
        el = 88 - 100 * ((k + .5) / many) ** .75
        if look == 'bo': el = -14 + 30 * ((k * .618) % 1)
        front = min(az, 360 - az)
        if front < (74 if look != 'bo' else 50) and el < (34 if look != 'bo' else 99): continue                                        # the face
        if look == 'june' and el < 24 and front < 95: continue
        a, e = radians(az), radians(el)
        d = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))
        hit = tree.ray_cast(HEAD + d * 1.2, -d)[0]
        if hit is None: continue
        long = rnd.uniform(.30, .44) * (1.12 if el > 40 or look == 'bo' else 1)
        spike(vs, fs, uvs, hit - d * .06, (d + V([rnd.uniform(-.14, .14) for _ in range(3)])).normalized(), long + .06, rnd.uniform(.058, .078), LOOKS.index(look), bend=rnd.uniform(-.035, .035))
    m = bpy.data.meshes.new('SurferFrizz_' + look)
    m.from_pydata(vs, [], fs)
    m.materials.append(FRIZZ)
    m.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for q in uvs for c in q])
    m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    f = bpy.data.objects.new(m.name, m)
    scene.collection.objects.link(f)
    f.vertex_groups.new(name='head').add(range(len(vs)), 1, 'REPLACE')
    f.parent = arm
    f.modifiers.new('surfer-crowd', 'ARMATURE').object = arm
    return f


def sparks(name, seed):
    """Lightning that runs around the clump, from head to head and down to the flip-flops. Two of them, to switch between."""
    rnd = random.Random(seed)
    vs, fs, uvs = [], [], []

    def jump(a, b, r):
        n = 6
        u, v, w = axes(b - a)
        pts = [a] + [a.lerp(b, t / n) + (u * rnd.uniform(-1, 1) + v * rnd.uniform(-1, 1)) * .16 for t in range(1, n)] + [b]
        base = len(vs)
        for j, p in enumerate(pts): vs.extend([p + (u * cos(tau * i / 3) + v * sin(tau * i / 3)) * r * (1 if 0 < j < n else .2) for i in range(3)])
        for j in range(n):
            for i in range(3): fs.append((base + j * 3 + i, base + j * 3 + (i + 1) % 3, base + (j + 1) * 3 + (i + 1) % 3, base + (j + 1) * 3 + i))
    ring = lambda k, r, z: V((sin(radians(CLUMP[k % 5][0] + 36 * (seed % 2))) * r, -cos(radians(CLUMP[k % 5][0] + 36 * (seed % 2))) * r, z + CLUMP[k % 5][2]))
    for k in range(5):
        jump(ring(k, rnd.uniform(.9, 1.15), rnd.uniform(1.7, 2.1)), ring(k + 1, rnd.uniform(.9, 1.15), rnd.uniform(1.5, 2.0)), .032)
        jump(ring(k, rnd.uniform(.9, 1.2), rnd.uniform(1.0, 1.5)), ring(k + 2 - seed % 2, rnd.uniform(1.0, 1.3), rnd.uniform(.1, .7)), .026)
    for k in range(3): jump(ring(k * 2, .5, 2.0), ring(k * 2, .9, 2.0) + V((rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), rnd.uniform(.5, .9))), .028)
    m = bpy.data.meshes.new(name)
    m.from_pydata(vs, [], fs)
    m.materials.append(ZAP)
    m.uv_layers.new(name='UVMap')
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- the clips

def board(size, at=(0, 0, 0), turn=(0, 0, 0)):
    p = arm.pose.bones['board']
    m = p.bone.matrix_local.to_3x3()
    p.rotation_mode = 'QUATERNION'
    p.location = m.transposed() @ V(at)
    p.rotation_quaternion = (m.transposed() @ poses['E3'](*turn) @ m).to_quaternion()
    p.scale = (size,) * 3


def now():
    return {p.name: p.matrix_basis.copy() for p in arm.pose.bones}


def between(a, b, t):
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    for p in arm.pose.bones:
        (l0, q0, s0), (l1, q1, s1) = a[p.name].decompose(), b[p.name].decompose()
        p.location, p.rotation_quaternion, p.scale = l0.lerp(l1, t), q0.slerp(q1, t), s0.lerp(s1, t)


CLING = 24


def cling(f):
    """Stuck to everybody's back, off the ground, as stiff as a starfish. Three times per loop somebody gets zapped, and then all of them do."""
    w = tau * (f - 1) / CLING
    zap = max(0, cos(3 * w)) ** 4                                       # 1 on frames 1, 9 and 17
    j = (1 if int(f) % 2 else -1) * .5        # the buzz between two frames
    b = zap * j
    out = .16 * zap
    pose(arm, (4 * b, 3 * b, 3 * sin(w)), (.012 * b, 0, .28 + .035 * sin(w) + .05 * zap), (-6 - 5 * zap, 2 * b, 0), (-9 - 6 * zap, -3 * b, 4 * b), (-8 - 14 * zap, 8 * b, 5 * sin(w + 1)),
         ua=((-.86, -.30, .10 + out + .10 * sin(w)), (.86, -.30, .16 + out - .10 * sin(w))), fa=((-.70, -.42, .42 + out * 1.6 + .10 * b), (.70, -.42, .46 + out * 1.6 - .10 * b)),
         th=((-.50 - out, -.26, -.82), (.50 + out, -.30, -.80)), ca=((-.44 - out, -.02 + .1 * b, -.88), (.44 + out, .02 - .1 * b, -.88)), foot=((28 + 16 * zap, 0, -14), (28 + 16 * zap, 0, 14)))
    board(.001)


CHARGED = 15


def charged(f):
    """Out of the run and off the ground: first the toes, then everything. Ends where Cling starts."""
    if f <= 5:
        b = 1 if int(f) % 2 else -1
        pose(arm, (-8 + 3 * b, 3 * b, 0), (0, .04, .19), (-6, 0, 3 * b), (-12, 0, 4 * b), (-18 + 5 * b, 6 * b, 0),
             ua=((-.72, -.10, .72), (.72, -.10, .72)), fa=((-.34, -.16, .95), (.34, -.16, .95)), th=((-.16, -.10, -1), (.16, -.10, -1)), ca=((-.06, .02, -1), (.06, .02, -1)), foot=((48, 0, -6), (48, 0, 6)))
        board(1, (.10, 0, .12), (0, 10 + 4 * b, 0))
        p = now()
        between(RUN, p, (f - 1) / 3)
    else:
        charged(5)
        p = now()
        cling(1)
        between(p, now(), (f - 5) / (CHARGED - 5))


CLIPS = {'Surfer_Charged': (CHARGED, charged), 'Surfer_Cling': (CLING + 1, cling)}
HAIRDOS = {n: frizz(n) for n in LOOKS}
ZAPS = [sparks('SurferZap_A', 4), sparks('SurferZap_B', 7)]


def slot(k):
    """Where number k of the clump goes, seen from the middle on the ground."""
    az, r, z, lean, roll = CLUMP[k]
    a = radians(az)
    return Matrix.Translation((sin(a) * r, -cos(a) * r, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(radians(lean), 4, 'X') @ Matrix.Rotation(radians(roll), 4, 'Y')


if len(sys.argv) > 1 and sys.argv[1] == 'look':
    from PIL import Image
    s = scene
    clump = os.getenv('CLUMP')
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    l = bpy.data.lights.new('L', 'SUN'); l.energy = 3.5; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = (.8, 0, -.5)
    g = bpy.data.meshes.new('g'); g.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new('g', g))
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 60
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 10; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 400, 440; s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'
    jobs = [(n, int(q)) for a in sys.argv[2:] for n, q in [a.split(':')]]
    az = radians(float(os.getenv('AZ', '-24'))); mid = V((0, 0, 1.45)); c.location = mid + V((sin(az), -cos(az), .10)) * (9 if clump else 6.4); c.rotation_euler = (mid - c.location).to_track_quat('-Z', 'Y').to_euler()
    for n in LOOKS: people[n].hide_render = HAIRDOS[n].hide_render = bool(clump) or n != LOOK
    for z in ZAPS: z.hide_render = not clump or z is ZAPS[1]
    sheet = Image.new('RGB', (400 * min(5, len(jobs)), 440 * ((len(jobs) + 4) // 5)))
    for k, (n, f) in enumerate(jobs):
        CLIPS['Surfer_' + n][1](f)
        bpy.context.view_layer.update()
        extra = []
        if clump:
            dg = bpy.context.evaluated_depsgraph_get()
            for q in range(5):
                for o in (people[LOOKS[q]], HAIRDOS[LOOKS[q]]):
                    e = bpy.data.objects.new('e', bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)); s.collection.objects.link(e); e.matrix_world = slot(q); extra.append(e)
        s.render.filepath = HOME + '/work/s_.png'; bpy.ops.render.render(write_still=True)
        for e in extra: bpy.data.objects.remove(e)
        sheet.paste(Image.open(s.render.filepath).convert('RGB'), (k % 5 * 400, k // 5 * 440))
    sheet.save(HOME + '/work/surfers%s.png' % ('-clump' if clump else ''))
    raise SystemExit

for name, (frames, fn) in CLIPS.items():
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks: t.mute = True
    poses['clip'](arm, name, frames, fn, 1)
poses['rest'](arm)
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_Cling'
for a in bpy.data.actions: a.use_fake_user = True
json.dump({'what': 'Five surfers stuck back to back. place in metres from the middle of the clump on the ground, turn as x, y, z, w. Blender axes: Z up, a surfer faces -Y',
           'slots': [dict(zip(('place', 'turn'), ([round(x, 3) for x in slot(k).translation], [round(slot(k).to_quaternion()[i], 4) for i in (1, 2, 3, 0)]))) for k in range(5)]},
          open(HOME + '/clump.json', 'w'), indent=1)
kip = people['kip']
for n, o in people.items():
    if n != 'kip': bpy.data.objects.remove(o, do_unlink=True)
for i in bpy.data.images:                       # he is only there to look at, so a small copy of the crowd's picture will do
    if i.size[0] > 1024:
        i.scale(1024, 1024)
        i.pack()
kip.name = kip.data.name = 'Kip'
arm.hide_viewport = False
bpy.ops.object.select_all(action='DESELECT')
everything = [arm, kip] + list(HAIRDOS.values()) + ZAPS
for o in everything: o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-charged.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
for n, o in HAIRDOS.items(): o.hide_render = o.hide_viewport = n != 'kip'
for o in ZAPS: o.hide_render = o.hide_viewport = True
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-charged.blend')
print('OUT saved surfer-charged', {n: len(o.data.polygons) * 2 for n, o in HAIRDOS.items()}, [len(o.data.polygons) * 2 for o in ZAPS])
