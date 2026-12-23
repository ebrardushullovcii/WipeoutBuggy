"""Stills. blender -b -P shots.py -- lineup|van|giant|damage|wipeout [percent] [samples] [out folder]
Reads the sibling art folders, never writes to them."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import anim
a = sys.argv[sys.argv.index('--') + 1:]; NAME = a[0]; PCT = int(a[1]) if len(a) > 1 else 50; SPP = int(a[2]) if len(a) > 2 else 24; OUT = os.path.join(ROOT, a[3] if len(a) > 3 else 'work')
D = bpy.data; T0 = time.time(); COAST = NAME in ('van', 'giant'); rnd = random.Random(7); rand = rnd.uniform
bpy.ops.wm.open_mainfile(filepath=ART + ('/map-coast/map-coast.blend' if COAST else '/hero-buggy/buggy.blend'), load_ui=False)
S = bpy.context.scene
act = D.collections.new('Bosses'); S.collection.children.link(act)


def empty(loc, ang=0, sc=1, pitch=0, roll=0):
    e = D.objects.new('E', None); act.objects.link(e); e.location = loc; e.scale = (sc,) * 3
    e.rotation_euler = (Matrix.Rotation(ang, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y')).to_euler(); return e


_src = {}
def source(path, tag):
    if tag not in _src:
        with D.libraries.load(os.path.join(ART, path)) as (x, y): y.objects = x.objects
        c = D.collections.new('src ' + tag); S.collection.children.link(c); obs = [o for o in y.objects if o]
        for o in obs: c.objects.link(o); o.hide_viewport = False; o.hide_set(False)
        _src[tag] = obs
    return _src[tag]


def snap(obs):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in obs:
        ev = o.evaluated_get(dg); me = D.meshes.new_from_object(ev, depsgraph=dg); me.transform(ev.matrix_world); out.append(me)
    return out


def put(meshes, e):
    out = []
    for m in meshes: o = D.objects.new(m.name, m); act.objects.link(o); o.parent = e; out.append(o)
    return out


def boss(which, clip, frame, state, loc, ang, **k):
    pre, f = {'van': ('SV', 'surf-van'), 'giant': ('BG', 'board-giant')}[which]; obs = source('bosses/%s.blend' % f, which)
    arm = next(o for o in obs if o.type == 'ARMATURE'); arm.animation_data.action = None; anim.use(arm, clip, frame + 1)
    e = empty(loc, ang, **k); e['obs'] = 1
    put(snap([o for o in obs if o.type == 'MESH' and str(state) in o.name.split('_')[1]]), e); return e


_pose = {}
def surfer(loc, ang, big=False, f=1, pitch=0, roll=0, sc=1, board=True):
    k = (big, f)
    if k not in _pose:
        obs = source('surfers/%s.blend' % ('tower-breaker' if big else 'surfer'), 'big' if big else 'kid'); S.frame_set(f); _pose[k] = snap([o for o in obs if o.type == 'MESH'])
    m = _pose[k]; return put(m if board else [q for q in m if 'Riptide' not in q.name], empty(loc, ang, sc, pitch, roll))


_car = []
def buggy(loc, ang, pitch=0, roll=0):
    if not _car:
        c = D.collections.get('HERO BUGGY')
        if not c:
            with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (x, y): y.collections = ['HERO BUGGY']
            c = y.collections[0]
        with D.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if 'Seated' in n]
        tmp = D.collections.new('nana'); S.collection.children.link(tmp)
        for o in y.objects: tmp.objects.link(o)
        r = next(o for o in y.objects if o.type == 'ARMATURE'); r.animation_data.use_nla = False; r.animation_data.action = y.actions[0]; r.animation_data.action_slot = y.actions[0].slots[0]
        ms = snap([o for o in y.objects if o.type == 'MESH']); [D.objects.remove(o, do_unlink=True) for o in list(y.objects)]
        for m in ms: c.objects.link(D.objects.new('Nana seated', m))
        c.hide_render = False; _car.append(c)
        for q in S.collection.children:
            if c.name in q.children: q.children.unlink(c)
        if c.name in S.collection.children: S.collection.children.unlink(c)
    e = empty(loc, ang, 1, pitch, roll); e.instance_type = 'COLLECTION'; e.instance_collection = _car[0]; return e


def cannon(loc, ang, tilt=0, yaw=0):
    with D.libraries.load(ART + '/water-cannon/water-cannon.blend') as (x, y): y.objects = [n for n in x.objects if n.startswith(('01 •', '02 •', '03 •'))]
    for o in y.objects:
        act.objects.link(o)
        if not o.parent: o.location = loc; o.rotation_euler.z = ang
        if o.name.startswith('03 • Riptide'): o.rotation_euler.x = radians(tilt)
    return y.objects


def mat(name, c, rough=.3, em=0, alpha=1, trans=0):
    m = D.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = rgb(c); p.inputs['Roughness'].default_value = rough
    if em: p.inputs['Emission Color'].default_value = rgb(c); p.inputs['Emission Strength'].default_value = em
    if trans: p.inputs['Subsurface Weight'].default_value = 0
    m.use_backface_culling = False; return m


W = [mat('w%d' % i, c, .12, .12) for i, c in enumerate(('3fb8f0', '7fdcff', '1f93e6', 'c9f3ff', 'ffffff', '5fd0d8'))]
FOAM = mat('foam', 'f6fcff', .4, .12); STAR = mat('star', 'ffc526', .3, .5); DUST = mat('dust', 'e8c79a', .95)


def show(mesh, name):
    o = mesh.build(name); [c.objects.unlink(o) for c in list(o.users_collection)]; act.objects.link(o); return o


def splash(c, R, H, n=60, dirs=(0, tau), w=.22, drops=70, R1=1.5):
    """Crown of water: overlapping jagged sheets leaning outwards, with drops off the tips."""
    m = Mesh(); c = V(c); full = abs(dirs[1] - dirs[0] - tau) < .01
    for layer, (k0, kh, off) in enumerate(((1, .62, 0), (.88, 1, .5), (.78, .8, .2))):
        t = dirs[0] + off * .1
        while t < dirs[1]:
            a = rand(.2, .36) * 8 / R[0]; h = H * kh * rand(.55, 1.1) * (1 if full else .45 + .55 * sin(pi * (t - dirs[0]) / (dirs[1] - dirs[0]))); mt = W[(0, 1, 3, 0, 5, 4)[rnd.randrange(6)]]; lean = rand(.8, 1.2); rows = []
            for q in np.linspace(0, 1, 8):
                g = t + .06 * sin(3 * q + t * 5); rr = k0 * (1 + (R1 - 1) * lean * q ** 1.5 * .62); d = V((cos(g) * R[0], sin(g) * R[1], 0)); p = c + d * rr + Z * h * (sin(q * pi * .58) / sin(pi * .58)); tn = V((-sin(g) * R[0], cos(g) * R[1], 0)); wd = a * .72 * (1 - .72 * q ** 1.6) * (1 if q < 1 else .7)
                rows.append((p, tn * wd, d.normalized() * (.16 * (1 - q) + .03)))
            m.loft(rows, mt, 10)
            tip = rows[-1][0]
            wd = a * R[0] * .3
            for z_ in range(6): m.ball(tip + (V((-sin(g), cos(g), 0)) * rand(-1, 1) * wd) + V((0, 0, rand(-.35, .35))), wd * rand(.3, .55), FOAM if z_ % 2 else W[3], 8, 5)
            for z_ in range(2): m.ball(tip + V((rand(-.5, .5), rand(-.5, .5), rand(.1, 1.4))) + (tip - c).normalized() * rand(0, 1.2), w * rand(.35, .95), W[rnd.randrange(3, 6)], 8, 5)
            t += a * rand(.75, 1.15)
    for i in range(drops):
        t = rand(*dirs); p = c + V((cos(t) * R[0], sin(t) * R[1], 0)) * rand(.95, 1.7) + Z * H * rand(.1, 1.25); r = w * rand(.2, .8); m.ball(p, (r, r, r * 1.2), W[rnd.randrange(3, 6)], 8, 5)
    return show(m, 'splash')


def puddle(c, rx, ry, hgt=None, seed=1):
    m = Mesh(); r = random.Random(seed); ph = [r.uniform(0, tau) for _ in range(4)]
    for z, k, mt in ((.02, 1.05, FOAM), (.04, 1, W[1]), (.055, .82, W[0])):
        ring = []
        for i in range(56):
            t = tau * i / 56; q = k * (1 + .1 * sin(3 * t + ph[0]) + .07 * sin(5 * t + ph[1]) + .04 * sin(9 * t + ph[2])); p = V((c[0] + cos(t) * rx * q, c[1] + sin(t) * ry * q, c[2]))
            if hgt: p.z = hgt(p.x, p.y)
            m.v.append(p + Z * z); ring.append(len(m.v) - 1)
        m.v.append(V((c[0], c[1], (hgt(c[0], c[1]) if hgt else c[2]) + z))); o = len(m.v) - 1
        for i in range(56): m.face((o, ring[i], ring[(i + 1) % 56]), mt)
    return show(m, 'puddle')


def froth(c, R, n, r0=.35):
    m = Mesh()
    for i in range(n): t = rand(0, tau); k = rand(.5, 1) ** .5; r = r0 * rand(.4, 1.3); m.ball((c[0] + cos(t) * R[0] * k, c[1] + sin(t) * R[1] * k, c[2] + r * .4), (r, r, r * .8), FOAM, 9, 6)
    return show(m, 'froth')


def stars(c, R, n=5, r=.5):
    m = Mesh()
    for i in range(n):
        t = tau * i / n + .4; p = V(c) + V((cos(t) * R, sin(t) * R, .3 * sin(2 * t))); u, v = V((cos(.3 + t * .2), -sin(.3 * 0) * .3, 0)).normalized(), Z; w = u.cross(v); ring = []
        for sgn in (-1, 1):
            ring.append([])
            for j in range(10): e = tau * j / 10 + .2 * i; q = r * (1 if j % 2 == 0 else .47); m.v.append(p + u * cos(e) * q + v * sin(e) * q + w * sgn * r * .13); ring[-1].append(len(m.v) - 1)
            m.v.append(p + w * sgn * r * .32); ring[-1].append(len(m.v) - 1)
        for j in range(10): k = (j + 1) % 10; m.face((ring[0][j], ring[0][k], ring[1][k], ring[1][j]), STAR, True); m.face((ring[0][10], ring[0][k], ring[0][j]), STAR, True); m.face((ring[1][10], ring[1][j], ring[1][k]), STAR, True)
    return show(m, 'stars')


def puffs(pts, r):
    m = Mesh()
    for p in pts:
        for i in range(5): q = r * rand(.35, .9); m.ball(V(p) + V((rand(-1, 1), rand(-1, 1), rand(0, .7))) * r, (q, q, q * .85), DUST, 9, 6)
    return show(m, 'dust')


def shoot(loc, tgt, lens, exposure=None, size=(1600, 1000), tag=''):
    for obs in _src.values(): D.batch_remove([o for o in obs if o.name in D.objects])
    D.orphans_purge(do_recursive=True)
    for c in list(S.collection.children):
        if c.name.startswith('src '): c.hide_render = True; bpy.context.view_layer.layer_collection.children[c.name].exclude = True
    c = D.objects.new('Shot', D.cameras.new('Shot')); S.collection.objects.link(c); c.location = loc; c.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 1600; c.data.clip_start = .1; S.camera = c
    if exposure is not None: S.view_settings.exposure = exposure
    gpu(S, SPP); S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 4; S.cycles.use_adaptive_sampling = True; S.render.use_persistent_data = False
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = *size, PCT; S.render.image_settings.file_format = 'PNG'; S.render.filepath = os.path.join(OUT, NAME + tag + '.png')
    print('READY', round(time.time() - T0, 1), flush=True); bpy.ops.render.render(write_still=True); print('SHOT', NAME + tag, round(time.time() - T0, 1), flush=True)


def burst(c, n, R, k=70, w=.2):
    """Water hitting a wall: strands fan out in the wall's plane and curl back."""
    m = Mesh(); c = V(c); n = V(n).normalized(); u = n.cross(Z).normalized(); v = u.cross(n)
    for i in range(k):
        t = rand(0, tau); d = u * cos(t) + v * sin(t); r = R * rand(.45, 1.1); b = rand(.25, .8) * R
        q = [c + d * r * e + n * b * e ** 2 - Z * (1.6 * e ** 2.4) for e in np.linspace(0, 1, 9)]; m.tube(q, [w * rand(.8, 1.2) * (1.5 - 1.3 * e) for e in np.linspace(0, 1, 9)], W[rnd.randrange(6)], 7)
        for _ in range(2): m.ball(q[-1] + V((rand(-.8, .8), rand(-.8, .8), rand(-.8, .8))), w * rand(.4, 1.1), W[rnd.randrange(3, 6)], 7, 4)
    return show(m, 'burst')


def jet(pos, side, T=1., n=20):
    m = Mesh(); up = Z
    for i in range(n):
        ph = tau * i / n; rr = .3 if i % 3 == 0 else .72
        m.tube([pos(t) + (side * cos(t * 3.6 + ph) + up * sin(t * 3.6 + ph)) * (rr + .12 * t) for t in np.linspace(0, T, 20)], .3 if i % 3 else .42, W[(0, 1, 2, 3, 0, 5)[i % 6]], 7)
    for i in range(70): t = rand(.05, T); a_ = rand(0, tau); p = pos(t) + (side * cos(a_) + up * sin(a_)) * rand(.9, 1.5); m.ball(p, rand(.05, .2), W[rnd.randrange(3, 6)], 7, 4)
    return show(m, 'jet')


def prune(c, r):
    """Drop undergrowth far from the shot. The map file itself is never saved."""
    gone = [o for k in D.collections if k.name.startswith('05 |') for o in k.objects if (o.location.xy - V(c).xy).length > r]; D.batch_remove(gone); print('PRUNED', len(gone), flush=True)


# ------------------------------------------------------------------ places
if COAST:
    G = D.objects['Sunbreak • ground']
    def height(x, y):
        ok, p, n, i = G.ray_cast(V((x, y, 90)), V((0, 0, -1))); return p.z if ok else 0
    def on(x, y, dz=0): return V((x, y, height(x, y) + dz))
    def line(k):
        q = D.objects['SurferPath_0%d' % k].data.splines[0].points; return [p.co.to_3d() for p in q]
    def at(k, i, side=0):
        q = line(k); p = q[i]; d = (q[min(i + 4, len(q) - 1)] - q[max(i - 4, 0)]); d.z = 0; d.normalize(); n = V((d.y, -d.x, 0)); p = p + n * side; return on(p.x, p.y), math.atan2(d.y, d.x), d, n   # n points right of travel
    def grade(p, d, w): return math.atan2(height(*(p + d * w).xy) - height(*(p - d * w).xy), 2 * w)
    face_ = lambda ang: ang + pi / 2     # our models look along -Y
else:
    B = D.objects; stage = B['Shoreline • turntable']; stage.rotation_euler.z = 0
    for n in ('Beach', 'Waves', 'Palms', 'Islets', 'Sand grains'): B[n].hide_render = True
    B['Backdrop'].location.y = 86; B['Backdrop'].location.z = 39.55; B['Backdrop'].scale = (7, 1, 5); B['Sky • clouds'].location = (0, 68, 17); B['Sky • clouds'].scale = (3.6, 1, 3.6); B['Tidal flat'].scale = (7, 7, 1)
    S.world.node_tree.nodes['Background'].inputs[1].default_value = .55
    for l, h, e, size in (('Surf bounce', (-7, -14, 15), 3000, 10), ('Edge', (4, 12, 19), 4200, 8)):
        o = B[l]; o.location = h; o.data.energy = e; o.data.size = size; o.rotation_euler = (Z * 6 - V(h)).to_track_quat('-Z', 'Y').to_euler()
    B['Sun'].rotation_euler = (.8, -.3, .55)
    random.seed(41); frame = lambda d: (lambda w: (w.cross(Y if abs(w.y) < .9 else X).normalized(), w.cross(w.cross(Y if abs(w.y) < .9 else X).normalized()), w))(d.normalized())
    s = S; polar = lambda t: V((cos(t), sin(t), 0)); action = False
    t = open(ART + '/water-cannon-upgrades/source/shoot.py', encoding='utf8').read(); r_ = rand; rand = random.uniform
    exec(t[t.index('def raw('):t.index('def stage_beach')].replace("m.node_tree.nodes.get(\"Principled BSDF\")", "m.node_tree.nodes.get('Principled BSDF')")); exec(open(ART + '/water-cannon-upgrades/source/coast.py', encoding='utf8').read())
    SH = 17 if NAME != 'wipeout' else 19
    shore = lambda x: SH + .61 * sin(x * .577) + .37 * sin(x * 1.12)
    ribbon('Strand', [((x, -95, -.012), (x, shore(x), -.012)) for x in range(-70, 71)], sand, stage); ribbon('Wash', [((x, shore(x), -.015), (x, shore(x) + 1.96, -.041)) for x in range(-70, 71)], wet, stage)
    for i in range(210):
        x = rand(-44, 44); y = rand(SH + 3, SH + 20); l = rand(.46, 3.98); ribbon('Foam', [((x + l * j / 12, y + .12 * sin(j * .68), -.019), (x + l * j / 12, y + .12 * sin(j * .68) + .094 * sin(j * pi / 12), -.019)) for j in range(13)], 'Suds', stage)
    for i in range(420):
        x = rand(-22, 22); y = rand(-16, 12); r = rand(.02, .11); cylinder('Chip', (x, y, -.039), (x + .45 * r, y, .39 * r), r, random.choice(['Stone 0', 'Stone 3', 'Stone 4']), r * .61, 5, stage)
    for x, y, h, l in {'lineup': ((-23, 12, 13, -2), (-17.5, 15, 10, 1.4), (24, 12, 12.5, 2), (20, 15.5, 9.5, -1.3)), 'damage': ((-31, 17, 15, -2), (30, 17, 14, 2)), 'wipeout': ((-25, 16, 14, -2), (-20, 18, 11, 1.5), (25, 16, 13, 2))}[NAME]: palm(x, y, h, l)
    rand = r_

exec(open(os.path.join(ROOT, 'source', 'scenes.py')).read())
