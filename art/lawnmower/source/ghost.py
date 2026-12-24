"""The lawnmower's ghost: a bed sheet with a neat stripe mown through it, front to back. Cloth, skeleton, clips and checks are those of last-weapons and more-ghost-cars, which are only read.

python ghost.py drape          drops the cloth on the mower, about a minute
python ghost.py build          lawnmower-ghost.blend and three .glb files
python ghost.py verify         the checks of more-ghost-cars
python ghost.py studio [front|back|stripe|moves|levels] [px]        pictures in work"""
import os, sys
WHERE = os.path.dirname(os.path.abspath(__file__)); MORE = os.path.join(os.path.dirname(os.path.dirname(WHERE)), 'more-ghost-cars', 'source'); STEP = sys.argv[1]; sys.argv = sys.argv[:1] + sys.argv[2:]
text = lambda n: open(os.path.join(MORE, n + '.py'), encoding='utf8').read()
START = "exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec'))"
exec(compile(text('start'), 'start.py', 'exec'))
exec(compile(open(LAST + '/source/cars.py', encoding='utf8').read(), 'cars.py', 'exec'))
CARS = {'mower': dict(file='lawnmower/lawnmower.blend', coll='LAWNMOWER', skip=(), limit=400, grow=.05, mesh=.07, ky=.72, kx=.62)}
CAR = 'Lawnmower'; HALF = .135


def run(name, *swaps):
    """One of the scripts of more-ghost-cars, with this car in it."""
    s = text(name); at = s.index(START); end = s.index('\n', at); line = s[at:end].replace(START, ''); s = s[:at] + line.lstrip('; ') + s[end:]
    for a, b in ((" exec(compile(open(HERE + '/cars.py', encoding='utf8').read(), 'cars.py', 'exec'))", ''), ("exec(compile(open(HERE + '/cars.py', encoding='utf8').read(), 'cars.py', 'exec'))", ''), ('more-ghost-cars', 'lawnmower-ghost')) + swaps: s = s.replace(a, b)
    exec(compile(s, name + '.py', 'exec'), globals())


def stripe(c, b):
    """Cuts the sheet open along the middle, hem to hem. What was cut out lies a little lower and shows the mower's green, in two lanes. The edges stay a bit frayed."""
    o = bpy.data.objects['GhostSheet_' + CAR]; bm = bmesh.new(); bm.from_mesh(o.data)
    for x in (-HALF, 0, HALF): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    bm.normal_update(); inside = lambda f: abs(f.calc_center_median().x) < HALF; cut = [f for f in bm.faces if inside(f)]; ids = {}; v0, f0 = len(b.v), len(b.f)
    rim = [e for e in bm.edges if len(e.link_faces) == 2 and inside(e.link_faces[0]) != inside(e.link_faces[1])]; ran = random.Random(6); lines = []
    for e in rim:
        p, q = (v.co.copy() for v in e.verts); n = (e.verts[0].normal + e.verts[1].normal).normalized(); lines.append((p, q, n, 1 if p.x > 0 else -1))
    for f in cut:
        u = f.calc_center_median(); shade = .55 if u.x > 0 else .14; out = []
        for v in f.verts:
            if v not in ids: ids[v] = b.vt(v.co - v.normal * .035)
            out.append(ids[v])
        b.fc(out, 'lime', [(.5, shade)] * len(out))
    b.close(v0, f0, Z) if 0 else None
    for p, q, n, s in lines:                            # the cut edge of the cloth, and threads along it
        k = [b.vt(p + n * .004), b.vt(q + n * .004), b.vt(q - n * .036), b.vt(p - n * .036)]; m = (q - p).cross(n); b.fc(k if m.x * s < 0 else k[::-1], 'ghostdk', [(.5, .6)] * 4)
        if ran.random() < .62:
            a = p.lerp(q, ran.random()); d = (q - p).normalized() * .016; t = a + V((-s * ran.uniform(.02, .06), 0, 0)) + n * ran.uniform(.012, .05) + d * ran.uniform(-1.5, 1.5); i = [b.vt(a - d + n * .003), b.vt(a + d + n * .003), b.vt(t), b.vt(a - n * .012)]
            for f in ((0, 1, 2), (1, 0, 2), (0, 2, 3), (2, 1, 3)): b.fc([i[k_] for k_ in f], 'ghost', [(.5, .9)] * 3)
    bmesh.ops.delete(bm, geom=cut, context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))


def ghosts():
    exec(compile(text('ghosts'), 'ghosts.py', 'exec'), globals()); GC3.clear(); GC3['mower'] = dict(eye=(.44, 1.10, .23, .30), hem=.58, tag=(-.47, 1.08, .54), puff=.45); NAMES['mower'] = CAR; OWN['mower'] = ('GhostStripe_', stripe); INSPECT.clear(); INSPECT['Ghost_' + CAR] = (0, 0, 0)


if STEP == 'drape': ARGS = ['mower']; run('drape', ("exec(compile(open(HERE+'/cars.py',encoding='utf8').read(),'cars.py','exec'));", ''))
if STEP == 'build':
    a = "exec(compile(open(HERE + '/ghosts.py', encoding='utf8').read(), 'ghosts.py', 'exec'))"; assert a in text('package')
    run('package', (a, 'ghosts()'), ('roots = build()', "roots = build(['mower'])"), ("('GhostPaws', 'GhostStains', 'GhostPrice')", "('GhostStripe',)"))
if STEP == 'verify': run('verify', (text('verify').split('\n')[5], "CARS_ = {CAR: ('mower', 38, .08)}"), ('len(meshes) == 36', 'len(meshes) == 12'))
if STEP == 'studio':
    v = "VIEWS.clear(); T_ = CAR; VIEWS.update({'front': ((one(T_),), 32, 17, (0, .1, 1.05), 5.0, 1.25), 'back': ((one(T_, f=14),), 150, 20, (0, .1, 1.05), 5.0, 1.25), 'stripe': ((one(T_),), 14, 34, (0, -.4, 1.35), 2.9, 1.25), 'moves': ((one(T_, 'Ghost_Appear', 7, x=-6), one(T_, 'Ghost_Drift', 9, x=-2), one(T_, 'Ghost_Boo', 6, x=2), one(T_, 'Ghost_Vanish', 12, x=6)), 20, 13, (0, 0, 1.2), 16.4, 3.2), 'levels': (tuple(one(T_, l=l, x=x) for l, x in (('', -4), ('_LOD1', 0), ('_LOD2', 4))), 18, 26, (0, 0, .9), 12, 2.4)})\n"
    run('studio', ("KEY = {'TowTruck': 'tow', 'IceCreamTruck': 'icecream', 'ShoppingCart': 'cart'}", "KEY = {CAR: 'mower'}"), ('T_, I_, S_ = KEY', 'T_ = I_ = S_ = CAR'), ('\n\ndef light(', '\n' + v + '\n\ndef light('))
