"""Astra's buggy plus character parts. Car faces -Y. Run: blender -b ../astra-buggy/buggy.blend --python merge.py -- views=hero spp=24 pct=50"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'claude-buggy'))
import numpy as np
import lib
from lib import *
cos, sin, pi = math.cos, math.sin, math.pi
opt = dict(a.split('=') for a in sys.argv[sys.argv.index('--') + 1:])
random.seed(2)
car = next(c for c in bpy.data.collections if c.name.startswith('SUNSKIPPER'))
lib.COL = car
by = {m.name[:2]: m for m in bpy.data.materials if m.name[:2].isdigit()}
for k, n in dict(rubber='01', bar='03', steel='04', dark='05', chrome='06', ink='07', gold='08', yellow='09', red='10', white='11', blue='12', belt='14', paint='15').items():
    MATS[k] = by[n]
SCALE = {'14': .28, '13': .24}


def uv(o):
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    L = me.uv_layers[0].data
    M = o.matrix_world
    P = [M @ v.co for v in me.vertices]
    for f in me.polygons:
        k = me.materials[f.material_index].name[:2]
        n = M.to_3x3() @ f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in f.loop_indices:
            p = P[me.loops[li].vertex_index]
            if k == '15':
                q = ((p.x + p.y) * .65, min(.99, (p.z - .629) * 1.23) if p.z > .705 else .093 + (p.z - .705) * .289)
            elif k == 'Bo':
                q = (.5 + (p.x - BC.x) / .60, .5 + (p.y - BC.y) / 2.0)
            else:
                s = SCALE.get(k, .5)
                q = [(p.y, p.z), (p.x, p.z), (p.x, p.y)][ax]
                q = (q[0] / s, q[1] / s)
            L[li].uv = q


def group(name, fn, origin=None):
    old = set(car.objects)
    fn()
    o = join([x for x in car.objects if x not in old], name, origin)
    bpy.context.view_layer.update()
    uv(o)
    return o


# ---- take the old straight grille and nose guard off the front clip
clip = bpy.data.objects['Front clip']
bm = bmesh.new()
bm.from_mesh(clip.data)
seen, kill, skin = set(), [], []
for f in bm.faces:
    if f in seen:
        continue
    st, part, vs = [f], [], set()
    seen.add(f)
    while st:
        g = st.pop()
        part.append(g)
        for v in g.verts:
            vs.add(v)
            for h in v.link_faces:
                if h not in seen:
                    seen.add(h)
                    st.append(h)
    lo = [min(v.co[i] for v in vs) for i in range(3)]
    hi = [max(v.co[i] for v in vs) for i in range(3)]
    if hi[1] < -1.6 and lo[2] > .49 and hi[2] < .80 and lo[0] > -.60 and hi[0] < .60:
        kill += part
    elif clip.data.materials[f.material_index].name[:2] in ('15', '16') and hi[0] - lo[0] > .9:
        skin += part
sk = bmesh.new()
mp = {}
for f in skin:
    sk.faces.new([mp.setdefault(v, None) or mp.__setitem__(v, sk.verts.new(v.co)) or mp[v] for v in f.verts])
SK = BVHTree.FromBMesh(sk)
print('removed faces', len(kill), 'skin', len(skin))
bmesh.ops.delete(bm, geom=kill, context='FACES')
bm.to_mesh(clip.data)

TOP = lambda x, y: SK.ray_cast(V((x, y, 3)), V((0, 0, -1)))


def nose(x, z, off=0.0):
    h = SK.ray_cast(V((x, -3, z)), V((0, 1, 0)))
    return h[0] + (h[1] * .5 + V((0, -.5, 0))).normalized() * off


def grille():
    HW = .375
    up = lambda x: .668 + .066 * (abs(x) / HW) ** 2
    lo = lambda x: .550 + .176 * (abs(x) / HW) ** 2.1
    N = 20
    xs = [-HW + 2 * HW * i / N for i in range(N + 1)]
    vs = [nose(x, lo(x) + (up(x) - lo(x)) * k / 4, .004) for x in xs for k in range(5)]
    mesh('Grille mouth', vs, [(i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5) for i in range(N) for k in range(4)], 'ink')
    ring = [nose(x, up(x), .010) for x in xs] + [nose(x, lo(x), .010) for x in reversed(xs[1:-1])]
    tube('Grille surround', ring, .0165, 'chrome', cyclic=True, smooth=False)
    for k, w in ((.27, .84), (.5, .88), (.73, .92)):
        tube('Grille slat', [nose(x * w, lo(x * w) + (up(x * w) - lo(x * w)) * k, .012) for x in xs[::2]], .0085, 'steel', smooth=False)
    for x in (-.19, -.065, .065, .19):
        a, b = nose(x, lo(x) + .006, .014), nose(x, up(x) - .006, .014)
        strap('Grille divider', [a, b], .014, .010, 'steel', (0, -1, 0))


def lids():
    for j in (-1, 1):
        p, a = V((j * .493, -1.601, .953)), V((.122 * j, -1, .097)).normalized()
        side = a.cross(V((0, 0, 1))).normalized()
        upv = side.cross(a).normalized()
        roll = Matrix.Rotation(-j * math.radians(13), 3, a)       # inner corner sits lower: relaxed and cocky
        side, upv = roll @ side, roll @ upv
        R = .199
        rows = []
        for i in range(5):
            el = math.radians(27 + 60 * i / 4)
            rows.append([p + a * (.018 + .098 * cos(el) * cos(az)) + side * R * cos(el) * sin(az) + upv * R * sin(el) for az in [math.radians(-104 + 208 * k / 10) for k in range(11)]])
        loft('Headlight lid', rows, 'paint', 1, mir=False, thick=.009, cap1=True)
        tube('Lid trim', rows[0], .0075, 'chrome', smooth=False)
        for k in ((1,) if j > 0 else (9,)):               # outer corner only
            q = rows[1][k]
            bolt(q + (q - p).normalized() * .001, (q - p).normalized(), .0095)


def duck_material():
    m = MATS['yellow'].copy()
    m.name = 'Duck | Bath yellow'
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (1.0, .66, .012, 1)
    p.inputs['Metallic'].default_value = 0
    MATS['duck'] = m


def duck():
    cyl('Duck base', (0, 0, -.012), (0, 0, .020), .060, 'chrome', .049)
    D = lambda n, c, r, m, rot=(0, 0, 0), seg=30: ell('Duck ' + n, (c[0], c[1], .016 + c[2]), r, m, rot, seg)
    D('body', (-.005, 0, .052), (.084, .062, .052), 'duck', seg=36)
    D('tail', (-.080, 0, .087), (.032, .028, .018), 'duck', (0, .7, 0))
    D('head', (.044, 0, .134), (.049, .047, .047), 'duck', seg=36)
    D('beak top', (.095, 0, .126), (.028, .029, .009), 'red', (0, -.12, 0))
    D('beak bottom', (.090, 0, .115), (.021, .022, .007), 'red', (0, .14, 0))
    for s in (1, -1):
        D('wing', (-.018, s * .057, .062), (.046, .013, .029), 'duck', (0, .25, s * .12))
        D('eye', (.0735, s * .027, .149), (.0105, .0105, .0135), 'ink', seg=22)
        D('glint', (.0825, s * .026, .154), (.0032, .0032, .0032), 'white', seg=22)


BC = V((0, .475, 2.115))


def board_material():
    H, W = 1536, 460
    yy, xx = np.mgrid[0:H, 0:W]
    y, x = (yy / H - .5) * 2.0, (xx / W - .5) * .60           # metres; nose is -y
    rng = np.random.default_rng(5)

    def noise2(n, m):
        g = rng.random((n + 1, m + 1))
        fy, fx = yy / H * n, xx / W * m
        i, k = np.minimum(fy.astype(int), n - 1), np.minimum(fx.astype(int), m - 1)
        u, v = fy - i, fx - k
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        return (g[i, k] * (1 - v) + g[i, k + 1] * v) * (1 - u) + (g[i + 1, k] * (1 - v) + g[i + 1, k + 1] * v) * u
    srgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    img = np.ones((H, W, 3)) * srgb('fbeccb')
    q = y - np.abs(x) * .75
    for a, b, c in ((-1.3, -.62, '12a79f'), (-.60, -.575, 'fbeccb'), (-.575, -.47, 'ef4a1c'), (-.45, -.37, 'ff9d14'), (-.35, -.30, 'ffc94a'),
                    (.38, .43, 'ffc94a'), (.45, .53, 'ff9d14'), (.55, .655, 'ef4a1c'), (.68, 1.4, '12a79f')):
        img[(q > a) & (q < b)] = srgb(c)
    img[np.abs(x) < .0045] = srgb('7a3f1c')
    wear = .5 * noise2(12, 4) + .3 * noise2(48, 16) + .2 * noise2(190, 60)
    img *= (.90 + .16 * wear)[..., None]
    rub = np.clip((wear - .60) * 7, 0, 1) * .55                      # sanded and waxed patches
    img = img * (1 - rub[..., None]) + srgb('d9c49a') * rub[..., None]
    for _ in range(70):                                              # scratches
        cy, cx, L, s = rng.random() * H, rng.random() * W, rng.integers(20, 150), rng.normal() * .35
        t = np.arange(L)
        r, c = (cy + t).astype(int), (cx + t * s).astype(int)
        ok = (r < H) & (c >= 0) & (c < W)
        img[r[ok], c[ok]] = img[r[ok], c[ok]] * .55 + .32
    im = bpy.data.images.new('board.png', W, H)
    im.pixels.foreach_set(np.dstack([np.clip(img, 0, 1), np.ones((H, W))]).astype(np.float32).ravel())
    im.file_format = 'PNG'
    im.pack()
    m = bpy.data.materials.new('Board | Sunset stripes')
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    t = m.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = im
    m.node_tree.links.new(t.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value, p.inputs['Coat Weight'].default_value = .30, .55
    MATS['board'] = m


def board():
    L, n = .97, 18
    vs, fs = [], []
    k = 12
    for i in range(n + 1):
        t = -cos(pi * i / n)                                    # points bunch up at nose and tail
        w = .272 * max(0, 1 - abs(t) ** 2.5) ** .60 * (1 + .10 * -t) + (.012 if t < 0 else .055 * max(0, t) ** 4 + .012)
        rock = .125 * max(0, -t) ** 2.7 + .040 * max(0, t) ** 2.4
        th = .036 * (1 - abs(t) ** 5) + .009
        for a in [TAU * (j + .5) / k for j in range(k)]:
            c, s = cos(a), sin(a)
            vs.append(BC + V((w * math.copysign(abs(c) ** .62, c), t * L, rock + th * math.copysign(abs(s) ** .9, s))))
    for i in range(n):
        fs += [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for j in range(k)]
    fs += [tuple(range(k)), tuple(n * k + j for j in range(k))]
    subd(mesh('Board', vs, fs, 'board'), 1)
    for x, y, s in ((0, .70, 1.0), (.135, .58, .72), (-.135, .58, .72)):
        pr = [(0, 0), (.15, 0), (.142, .05), (.150, .10), (.178, .152), (.13, .142), (.070, .095), (.025, .045)]
        m = len(pr)
        v = [BC + V((x + xx, y + py * s, .034 + .02 * (y > .6) + pz * s)) for xx in (-.006, .006) for py, pz in pr]
        bevel(mesh('Fin', v, [tuple(range(m)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], 'red'), .004, 2, 40)


def rack():
    for s in (1, -1):
        tube('Rack rail', [(s * .30, .00, 1.95), (s * .30, .01, 2.026), (s * .30, 1.05, 2.026), (s * .634, 1.0, 1.42)], .021, 'bar', fillet=.085)
        a, b = V((s * .6235, .82, 1.549)), V((s * .648, 1.243, 1.225))
        c = a.lerp(b, (1.0 - .82) / (1.243 - .82))
        d = (b - a).normalized()
        cyl('Rack clamp', c - d * .032, c + d * .032, .055, 'steel')
        bolt(c + V((s * .054, 0, 0)), (s, 0, 0), .012)
        cyl('Rack foot', (s * .30, .0, 1.945), (s * .30, .0, 1.975), .036, 'steel')
    for y in (.10, .575, 1.0):
        tube('Rack bar', [(-.335, y, 2.030), (.335, y, 2.030)], .019, 'bar', smooth=False)
        for s in (1, -1):
            cyl('Rack bar cap', (s * .33, y, 2.030), (s * .352, y, 2.030), .025, 'gold')
        cyl('Board pad', (-.20, y, 2.045), (.20, y, 2.045), .031, 'rubber', bv=.010)


def straps(B):
    for y in (.16, .94):
        pts = [V((.302, y, 2.022))]
        for i in range(11):
            x = .262 - .524 * i / 10
            h = B.ray_cast(V((x, y, 3)), V((0, 0, -1)))
            if h[0]:
                pts.append(h[0] + V((0, 0, .006)))
        pts.append(V((-.302, y, 2.022)))
        strap('Board strap', pts, .046, .006, 'belt', lambda p: (p.x * 1.8, 0, 1))
        box('Cam buckle', pts[3] + V((0, 0, .010)), (.055, .058, .016), 'steel', (0, .06, 0), .005, 2)


def cooler():
    c = V((.212, 1.00, 1.565))          # behind the empty seat, so the driver shows from behind
    for x in (-.14, .14):
        for y in (-.10, .11):
            cyl('Tray foot', c + V((x, y, -.27)), c + V((x, y, -.14)), .018, 'dark')
    box('Tray', c + V((0, 0, -.148)), (.42, .37, .022), 'dark', bv=.008, seg=2)
    box('Cooler', c, (.375, .33, .265), 'blue', bv=.035, seg=3, taper=(1.05, 1.06))
    box('Cooler lid', c + V((0, 0, .168)), (.415, .375, .078), 'white', bv=.028, seg=3)
    box('Lid panel', c + V((0, 0, .207)), (.29, .25, .010), 'white', bv=.008, seg=2)
    for x in (-.115, .115):
        y = lambda p: (0, p.y - c.y, (p.z - c.z) * 1.1)
        strap('Cooler strap', [c + V((x, .172, -.145)), c + V((x, .182, .12)), c + V((x, .196, .15)), c + V((x, .196, .195)), c + V((x, .165, .216)), c + V((x, -.165, .216)), c + V((x, -.196, .195)), c + V((x, -.196, .15)), c + V((x, -.182, .12)), c + V((x, -.172, -.145))], .036, .006, 'belt', y)
        box('Cooler buckle', c + V((x, .194, .055)), (.050, .014, .046), 'steel', bv=.005, seg=2)
    fc = bpy.data.curves.new('ICE', 'FONT')
    fc.body, fc.size, fc.extrude, fc.offset, fc.resolution_u, fc.align_x, fc.align_y = 'ICE', .165, .005, .007, 2, 'CENTER', 'CENTER'
    fc.materials.append(MATS['white'])
    for s in (1, -1):
        o = bpy.data.objects.new('ICE', fc)
        car.objects.link(o)
        o.matrix_world = Matrix.Translation(c + V((s * .1945, 0, -.012))) @ Matrix(((0, 0, s, 0), (s, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        tube('Cooler handle', [c + V((s * .194, -.09, .092)), c + V((s * .222, -.075, .112)), c + V((s * .222, .075, .112)), c + V((s * .194, .09, .092))], .010, 'bar')
    # life ring on the back: alternating bands
    R, rr = .128, .040
    p, ax = c + V((0, .232, .030)), V((0, 1, .06)).normalized()
    q = frame((0, 0, 0), ax).to_3x3()
    n, m = 48, 14
    vs = [p + q @ V(((R + rr * cos(TAU * k / m)) * cos(TAU * i / n), (R + rr * cos(TAU * k / m)) * sin(TAU * i / n), rr * .9 * sin(TAU * k / m))) for i in range(n) for k in range(m)]
    o = mesh('Life ring', vs, [(i * m + k, ((i + 1) % n) * m + k, ((i + 1) % n) * m + (k + 1) % m, i * m + (k + 1) % m) for i in range(n) for k in range(m)], 'white')
    o.data.materials.append(MATS['red'])
    for f in o.data.polygons:
        i = min(o.data.loops[l].vertex_index // m for l in f.loop_indices)
        i = 47 if 0 in [o.data.loops[l].vertex_index // m for l in f.loop_indices] and 47 in [o.data.loops[l].vertex_index // m for l in f.loop_indices] else i
        f.material_index = 1 if ((i + 3) // 6) % 2 else 0
    pts = []
    for i in range(40):
        a = TAU * i / 40
        rad = R + rr + .003 + .014 * abs(sin(2 * a))
        pts.append(p + q @ V((rad * cos(a), rad * sin(a), .008)))
    tube('Life ring rope', pts, .0062, 'white', cyclic=True, smooth=False)


group('Grille and lids', lambda: (grille(), lids()))
duck_material()
h = TOP(0, -1.50)
d = group('Hood duck', duck)
d.matrix_world = Matrix.Translation(h[0]) @ Matrix.Rotation(math.radians(9), 4, 'X') @ Matrix.Rotation(-pi / 2, 4, 'Z') @ Matrix.Scale(1.2, 4)
board_material()
b = group('Surfboard', board, (0, .475, 2.115))
bpy.context.view_layer.update()
t = BVHTree.FromPolygons([b.matrix_world @ v.co for v in b.data.vertices], [f.vertices[:] for f in b.data.polygons if b.data.materials[f.material_index].name.startswith('Board')])
group('Roof rack', lambda: (rack(), straps(t)))
group('Cooler and life ring', cooler)

# lift the flag clear of the surfboard
fl = bpy.data.objects['Beach pennant']
for v in fl.data.vertices:
    z = (fl.matrix_world @ v.co).z
    k = max(0, min(1, (z - 1.36) / .66))
    v.co.z += .36 * k
fl.data.update()

tri = {}
for o in car.objects:
    if o.type == 'MESH':
        o.data.calc_loop_triangles()
        tri[o.name] = len(o.data.loop_triangles)
print('TRIS', sum(tri.values()), {k: v for k, v in tri.items() if k in ('Grille and lids', 'Hood duck', 'Surfboard', 'Roof rack', 'Cooler and life ring', 'Front clip')})

# ---- pictures, using Astra's beach and lights
sc = bpy.context.scene
if 'driver' in opt:                                 # preview only: seat a driver, never saved into the car file
    assert 'save' not in opt
    with bpy.data.libraries.load(os.path.join(HERE, '..', 'drivers', opt['driver'], opt['driver'] + '.blend')) as (src, dst):
        dst.objects, dst.actions = src.objects, src.actions
    for o in dst.objects:
        if o and o.type in ('MESH', 'ARMATURE'):
            sc.collection.objects.link(o)
            if o.type == 'ARMATURE':
                o.location, o.rotation_euler = (0, 0, 0), (0, 0, 0)
                o.animation_data.action = next(a for a in dst.actions if a.name.startswith('Nitro_Drive'))
    sc.frame_set(9)
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'METAL'
p.get_devices()
for x in p.devices:
    x.use = x.type == 'METAL'
sc.cycles.device = 'GPU'
sc.cycles.samples = int(opt.get('spp', 24))
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 1000, int(opt.get('pct', 50))
VIEWS = dict(hero=((4.7, -7.3, 2.55), (0, -.02, 1.24), 59, 4), rear=((-4.6, 7.1, 2.9), (0, .05, 1.26), 59, 4), side=((8.6, 0, 1.9), (0, 0, 1.24), 60, 4),
             face=((1.55, -4.6, 1.62), (.02, -1.3, .90), 62, 5.6), chase=((0, 7.6, 3.5), (0, -.8, 1.05), 40, 8))
stage = bpy.data.objects['Shoreline • turntable']
for v in [v for v in opt.get('views', 'hero').split(',') if v]:
    loc, tgt, lens, f = VIEWS[v]
    cam = bpy.data.objects.get('view ' + v) or bpy.data.objects.new('view ' + v, bpy.data.cameras.new('view ' + v))
    sc.collection.objects.link(cam)
    cam.location, cam.data.lens = loc, lens
    cam.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.dof.use_dof, cam.data.dof.aperture_fstop = True, f
    cam.data.dof.focus_distance = (V(tgt) - V(loc)).length - (.9 if v != 'face' else .35)
    stage.rotation_euler.z = math.atan2(loc[0], -loc[1])
    sc.camera = cam
    sc.render.filepath = os.path.join(HERE, opt.get('out', 'preview'), v + '.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', v)
if 'save' in opt:
    car.name = 'HERO BUGGY'
    for o in bpy.data.objects:
        if o.type == 'CAMERA' and not o.name.startswith('view '):
            bpy.data.objects.remove(o)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'buggy.blend'), compress=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in car.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'buggy.glb'), use_selection=True)
