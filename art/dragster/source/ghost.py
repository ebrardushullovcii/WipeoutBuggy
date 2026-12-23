"""The dragster's ghost. The sheet is too short, so the engine sticks out through a hole, and it has its own pair of eyes. Same skeleton, clips, timing and cloth as the other ghosts: cloth, rig and clips come from last-weapons and more-ghost-cars, which are only read.
ghost.py drape     drops the sheet on ../work/draft.blend or ../dragster.blend       -> work/drape_dragster.blend
ghost.py build     eyes, tag, engine, lighter versions                                -> ../dragster-ghost.blend and .glb files
ghost.py verify    compares it with Ghost_Buggy and drives the real wheels under it
ghost.py picture name azimuth height target_y target_z size clip frame [px] [samples] -> work/ghost-<name>.png"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); MORE = os.path.join(os.path.dirname(os.path.dirname(ME)), 'more-ghost-cars', 'source'); what = sys.argv[1]; ASKED = sys.argv[2:]; sys.dont_write_bytecode = True
read = lambda p: open(p, encoding='utf8').read()
sys.argv = ['x', 'dragster']; exec(compile(read(MORE + '/start.py').replace('os.path.abspath(__file__)', repr(MORE + '/start.py')), 'start.py', 'exec')); HOME = os.path.dirname(ME); WORK = HOME + '/work'; HERE = MORE
CAR_FILE = 'dragster/dragster.blend' if os.path.exists(HOME + '/dragster.blend') else 'dragster/work/draft.blend'
D_ = dict(file=CAR_FILE, coll='DRAGSTER', skip=('Rack', 'Engine', 'Blower', 'SunHat', 'Umbrella'), limit=400, grow=.05, mesh=.062, kx=.74, ky=.46)


def swap(t, *pairs):
    for a, b in pairs: assert a in t, a; t = t.replace(a, b)
    return t


if what == 'drape':
    t = swap(read(MORE + '/drape.py'), ("exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec'))\n", ''), ('exec(compile(script', "script = swap(script, (\"CAR=ARGS[0]\", \"CARS['dragster']=D_;CAR='dragster'\"), (\"T_=BVHTree\", \"stand(P,F);T_=BVHTree\"), (\"z=[v.co.z for v in out\", \"room(out);z=[v.co.z for v in out\"));exec(compile(script"))

    def stand(P, F):
        """Low stand-ins, so the cloth lies flat around the engine instead of on it, and a little point at the back where the umbrella is."""
        def box(x, y0, y1, z0, z1): k = len(P); P.extend(V((a, b, c)) for a in (-x, x) for b in (y0, y1) for c in (z0, z1)); F.extend([[k + i for i in f] for f in ((0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (1, 5, 7), (1, 7, 3), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6))])
        box(.56, .1, 1.45, .3, 1.06); box(.14, 1.5, 2.95, .8, 1.35)

    def room(me):
        """Wheels at the top of their travel must not come through: lifts the cloth above them, and its neighbours along with it."""
        old = [v.co.copy() for v in me.vertices]; near = [[] for _ in old]; move = [V((0, 0, 0)) for _ in old]
        for e in me.edges: a_, b_ = e.vertices; near[a_].append(b_); near[b_].append(a_)
        for turn_ in range(9):
            if turn_: move = [(move[i] + sum((move[k] for k in n), V((0, 0, 0)))) / (len(n) + 1) for i, n in enumerate(near)]
            for i, p in enumerate(old):
                for x, y, z, r, w in ((1.0, 1.55, .85, .85, .335), (.80, -2.55, .38, .38, .07)):
                    q = p + move[i]; dy, dz = q.y - y, q.z - z - .10; d = (dy * dy + dz * dz) ** .5; out = abs(q.x) - x - w - .04
                    if dz > 0 and d < r + .09 and -2 * w - .08 < out < 0:
                        if -out < r + .09 - d: move[i].x += -out * (1 if q.x > 0 else -1)
                        else: k = (r + .09) / d; move[i] += V((0, dy * (k - 1), dz * (k - 1)))
        for v, p, m in zip(me.vertices, old, move): v.co = p + m
    exec(compile(t, 'drape.py', 'exec')); sys.exit()

exec(compile(read(MORE + '/ghosts.py'), 'ghosts.py', 'exec'))
GC3.clear(); GC3['dragster'] = dict(eye=(.29, 1.10, .165, .23), hem=.56, tag=(0, 1.02, .70), puff=1.0, stiff=.06); GC = GC3; NAMES['dragster'] = 'Dragster'; INSPECT = {}
ENGINE_EYE = [(s * .175, .02, 1.93) for s in (-1, 1)]


def engine(c, b):
    """The engine wears no sheet, because there was none left. So it stands there in its own colours and looks caught."""
    b.box((.60, .84, .42), 'ink', .05, T((0, .74, 1.12)), 2)
    b.loft([((0, y, 1.38), X * r * .27, Z * r * .25) for y, r in ((.30, .9), (.32, 1), (1.12, 1), (1.14, .9))], 'steel', 18, k=.75)
    for i in range(6): y = .38 + i * .13; b.loft([((0, y + d, 1.38), X * .27 * r, Z * .25 * r) for d, r in ((0, 1), (.005, 1.09), (.04, 1.09), (.045, 1))], 'chrome', 18, k=.75, cap=False)
    # the scoop: lower jaw, open mouth, upper jaw
    rows = lambda z0, k, g: [((0, y, z0), X * w * g, Z * h * k * g) for y, w, h in ((.05, .30, .20), (.10, .33, .21), (.40, .32, .20), (.80, .27, .18), (1.05, .20, .13))]
    b.loft(rows(1.74, .62, 1), 'pink', 18, k=.62); b.on(T((0, 1.0, 1.86), (-9, 0, 0)) @ T((0, -1.0, -1.86))); b.loft(rows(1.97, .92, 1.0), 'pink', 18, k=.62)
    for s, (x, y, z) in zip((-1, 1), ENGINE_EYE):
        k = 1 if s < 0 else 1.14; b.disc((x, y - .015, z + .03), (s * .12, -1, .05), (.112 * k, .138 * k), 'xblack', 20, bulge=.012); b.mat = 'glow'; b.disc((x * .96, y - .034, z + .015), (s * .12, -1, .05), (.056 * k, .066 * k), 'glow', 14, bulge=.006); b.mat = 'paint'; b.disc((x * .96 - .02, y - .046, z + .045), (s * .12, -1, .05), (.016, .019), 'white', 8, bulge=.002)
    b.M = b.stack.pop()
    b.disc((0, .035, 1.845), (0, -1, .02), (.24, .062), 'xblack', 20, bulge=.01)
    for s in (-1, 1):                                # eight pipes, with a last breath of smoke
        for i in range(4):
            y = .30 + i * .27; h = 1.80 + .12 * i; b.tube([(s * .40, y, .98), (s * .535, y, 1.02), (s * .560, y + .015, 1.25), (s * .590, y + .045, h - .22), (s * .640, y + .085, h)], [.062, .062, .062, .066, .092], 'chrome', 10, sm=2, ends=False); b.ball((s * .640, y + .085, h - .012), (.070, .070, .012), 'xblack', 10, 4)
    # a torn hem around the hole
    n = 40; v0, f0 = len(b.v), len(b.f); R = []
    for i in range(n):
        t = tau * i / n; x = .60 * copysign(abs(cos(t)) ** .55, cos(t)); y = .72 + .66 * copysign(abs(sin(t)) ** .55, sin(t)); r = 1 + (.10 if i % 2 else 0); h, m, k, d = c.tree.ray_cast(V((x * 1.10, .72 + (y - .72) * 1.10, 3)), -Z); z = (h.z if h else 1.06); up = .13 + (.07 if i % 2 else 0) + .02 * sin(5 * t); R.append((b.vt((x * 1.16, .72 + (y - .72) * 1.16, z + .012)), b.vt((x * 1.03, .72 + (y - .72) * 1.03, z + .06)), b.vt((x * (.985 if i % 2 else 1.0), .72 + (y - .72) * .99, z + up))))
    for i in range(n):
        p, q = R[i], R[(i + 1) % n]; b.fc([p[0], q[0], q[1], p[1]], 'ghost', [(.5, .72)] * 4); b.fc([p[1], q[1], q[2], p[2]], 'ghost', [(.5, .72)] * 4)
    b.close(v0, f0, Z)


OWN['dragster'] = ('GhostEngine_', engine); FILE = HOME + '/dragster-ghost'
if what == 'build':
    t = read(MORE + '/package.py'); t = t[t.index("NAME = 'more-ghost-cars'"):]; t = swap(t, ("NAME = 'more-ghost-cars'", "NAME = 'dragster-ghost'"), ("'GhostPrice')", "'GhostPrice', 'GhostEngine')"), ('((1, .40), (2, .20)) if own', '((1, .42), (2, .20)) if own')); exec(compile(read(LAST + '/source/lighter.py'), 'lighter.py', 'exec')); HERE = MORE; build.__defaults__ = (('dragster',),); exec(compile(t, 'package.py', 'exec'))
if what == 'verify':
    t = read(MORE + '/verify.py'); t = t[t.index('from mathutils.bvhtree'):]; exec(compile(read(MORE + '/cars.py'), 'cars.py', 'exec')); CARS['dragster'] = D_
    t = swap(t, (t[t.index("CARS_ = "):t.index("\n", t.index("CARS_ = "))], "CARS_ = {'Dragster': ('dragster', 25, .10)}"), ("FILE = HOME + '/more-ghost-cars'", "FILE = HOME + '/dragster-ghost'"), ('len(meshes) == 36', 'len(meshes) == 12')); exec(compile(t, 'verify.py', 'exec'))
if what == 'picture':
    name, az, el, ty, tz, view, clip_, f = ASKED[:8]; exec(compile(read(MORE + '/cars.py'), 'cars.py', 'exec')); CARS['dragster'] = D_; t = read(MORE + '/studio.py'); t = t[t.index('WANT ='):]; os.environ['SPP'] = ASKED[9] if len(ASKED) > 9 else '16'
    a, b = t.index('T_, I_, S_ = KEY'), t.index('def light('); t = t[:a] + "one = lambda car, clip_='Ghost_Drift', f=1, sheet='White', l='', x=0, y=0, a=0: (car, clip_, f, sheet, l, x, y, a)\nVIEWS = {name: ((one('Dragster', clip_, int(f)),), float(az), float(el), (0, float(ty), float(tz)), float(view), 1.5)}\n\n\n" + t[b:]
    t = swap(t, ("KEY = {'TowTruck': 'tow', 'IceCreamTruck': 'icecream', 'ShoppingCart': 'cart'}", "KEY = {'Dragster': 'dragster'}"), ("'/more-ghost-cars.blend'", "'/dragster-ghost.blend'"), ("'/studio-%s.png'", "'/ghost-%s.png'")); ARGS = [ASKED[8] if len(ASKED) > 8 else '900']; exec(compile(t, 'studio.py', 'exec'))
