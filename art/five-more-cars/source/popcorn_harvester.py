"""Popcorn Harvester: a combine that carries a giant bucket of popcorn, because that's what comes out when you harvest too fast."""
from base import *
NAME, TITLE = 'PopcornHarvester', 'POPCORN HARVESTER'
C = V((.299, -.22, .28))
F_, R_ = (.93, -.82, .56), (.84, 1.32, .38)
REEL, HEAP = V((0, -1.86, .74)), V((0, .98, 1.60))
PIVOT = dict(Reel=REEL, Popcorn=HEAP)
B0, B1, BY, Z0, Z1 = .50, .70, .98, .86, 1.72           # the bucket: half width below and above, its middle, its heights


def paints():
    paint('red', 'd8232f', .32, wear=.3, wear_col='ffd9c0'); paint('white', 'fff6e4', .4, wear=.1); paint('corn', 'fff1c4', .75, wear=0, grain=.9, ao=.9); paint('butter', 'ffc62b', .6, wear=0, ao=.8); paint('yellow', 'ffb81c', .35, wear=.35, wear_col='fff0b8')
    paint('dark', '2c2a33', .6); paint('rubber', '26242b', .8, wear=0); paint('steel', 'c6ccd4', .3, .85); paint('seat', '7a4a2a', .6); paint('dial', 'fff5d8', .4); paint('lamp', 'fff4bf', .15, wear=0, ao=.1); paint('tail', 'ff4a22', .25, wear=0, ao=.1); paint('green', '4fa33a', .6); paint('ink', '1c1420', .4, wear=0); paint('wood', 'b5793c', .6)
    for s in (-1, 1): decal('white', 'pop', (s * .62, BY, 1.30), Y * s, V((s * .22, 0, 1)), .74, .74, .5)
    decal('white', 'pop', (0, BY + .62, 1.30), -X, V((0, .22, 1)), .74, .74, .5); decal('yellow', 'fresh', (0, -2.20, .36), X, V((0, .25, 1)), 1.7, .17, .8)


def kernel(p, r, rnd):
    """One popped kernel: a few bumps around a middle."""
    out = [ell(p, r * .62)]
    for i in range(5): a = tau * i / 5 + rnd.random(); e = rnd.uniform(-.5, 1); out.append(ell((p[0] + cos(a) * r * .62, p[1] + sin(a) * r * .62, p[2] + e * r * .5), r * rnd.uniform(.42, .60)))
    return [('+', f, .012) for f in out]


def reel():
    b = Mesh(); W = 1.06; n = 5; r = .37
    b.tube([(-W, *REEL.yz), (W, *REEL.yz)], .055, m('steel'), 10)
    for i in range(n):
        a = tau * i / n; d = V((0, cos(a), sin(a))); q = REEL + d * r; b.tube([q - X * W, q + X * W], .030, m('red'), 8)
        for x in (-W * .97, -W / 3, W / 3, W * .97): b.tube([REEL + X * x, q + X * x], .024, m('yellow'), 6)
        for k in range(12): x = -W * .92 + W * 1.84 * k / 11; b.tube([q + X * x, q + X * x + d * .05 + V((0, 0, -.0)), q + X * x + d * .12 + V((0, -sin(a), cos(a))) * .03], [.012, .012, .005], m('steel'), 5)
    for x in (-W * .97, -W / 3, W / 3, W * .97): b.tube([REEL + X * x + V((0, cos(tau * i / n), sin(tau * i / n))) * r * .62 for i in range(n)], .018, m('yellow'), 6, closed=True)
    return b.build('reel')


def parts():
    paints(); c = C + PILOT; O = {}; rnd = random.Random(5); g = Mesh()
    hull = [('+', rbox((0, .30, .80), (.56, 1.36, .24), .12), 0), ('+', rbox((0, -.42, 1.02), (.60, .62, .22), .12), .08), ('+', cyl((0, 1.50, .74), 0, .24, .50, .08), .08), ('-', rbox((c.x, c.y - .14, 1.32), (.30, .48, .56), .07), .03), ('-', rbox((c.x, c.y - .46, 1.02), (.24, .24, .30), .06), .03)]
    b = solid('hull', hull, 6500, m('red'), .030)
    # ---- the bucket: stripes are real strips, so their edges stay sharp
    n = 7; Rw = []
    def rim(t, h, z):
        """Point on the square with round corners, t from 0 to 1 around."""
        k = .16; a = tau * t; q = 6; x = math.copysign(abs(cos(a)) ** (2 / q), cos(a)); y = math.copysign(abs(sin(a)) ** (2 / q), sin(a)); return V((x * h, BY + y * h, z))
    N = 4 * n * 2; H = [Z0, 1.0, 1.2, 1.4, 1.6, Z1]; h = lambda z: B0 + (B1 - B0) * (z - Z0) / (Z1 - Z0)
    ts = [math.atan2(math.copysign(abs(w[1]) ** 3, w[1]), math.copysign(abs(w[0]) ** 3, w[0])) / tau for w in [(1, -1 + 2 * i / (2 * n)) for i in range(2 * n)] + [(1 - 2 * i / (2 * n), 1) for i in range(2 * n)] + [(-1, 1 - 2 * i / (2 * n)) for i in range(2 * n)] + [(-1 + 2 * i / (2 * n), -1) for i in range(2 * n)]]
    for i in range(N):
        a, e = ts[i], ts[(i + 1) % N]; k = 'white' if (i // 2 + (i // (2 * n))) % 2 else 'red'
        for z0, z1 in zip(H, H[1:]):
            v = len(g.v); g.v += [rim(a, h(z0), z0), rim(e, h(z0), z0), rim(e, h(z1), z1), rim(a, h(z1), z1), rim(a, h(z0) - .03, z0), rim(e, h(z0) - .03, z0), rim(e, h(z1) - .03, z1), rim(a, h(z1) - .03, z1)]; g.face((v, v + 1, v + 2, v + 3), m(k)); g.face((v + 7, v + 6, v + 5, v + 4), m('white'))
    top = [rim(t, B1 + .005, Z1) for t in ts]; g.tube(top, .036, m('white'), 8, closed=True); g.tube([rim(t, B0 + .01, Z0 + .01) for t in ts], .034, m('yellow'), 8, closed=True)
    # round signs, so POP can be read from the back and from both sides
    for s, d in ((1, X), (-1, -X), (0, Y)): q = V((0, BY, 1.30)) + d * (h(1.30) + .012); a = (d + Z * -.23).normalized(); g.lathe(q - a * .02, a, [(0, .315), (.03, .315), (.045, .295)], m('yellow'), 30); g.lathe(q + a * .026, a, [(0, .285), (.004, .285)], m('white'), 30)
    # ---- the header: tray, side plates with yellow noses, and the knife
    rows = [[(x, REEL.y + .47 * cos(a), .74 + .47 * sin(a)) for x in np.linspace(-1.16, 1.16, 9)] for a in np.linspace(radians(200), radians(345), 11)]; g.sheet(rows, m('red'), -.035, m('dark'))
    for s in (-1, 1):
        prof = [(REEL.y + .50 * cos(a), .74 + .50 * sin(a)) for a in np.linspace(radians(-60), radians(140), 14)] + [(-2.40, .74), (-2.72, .30), (-2.30, .18), (-1.75, .18)]; v = len(g.v); L = len(prof)
        for x in (1.16, 1.215): g.v += [V((s * x, *p)) for p in prof]
        g.face([v + i for i in range(L)][::-s], m('yellow')); g.face([v + L + i for i in range(L)][::s], m('yellow'))
        for i in range(L): j = (i + 1) % L; g.face([v + i, v + j, v + L + j, v + L + i][::s], m('yellow'), True)
        g.lathe((s * 1.21, REEL.y, REEL.z), X * s, [(0, .13), (.03, .13), (.045, .10)], m('steel'), 16); g.bolt((s * 1.255, REEL.y, REEL.z), X * s, .04, m('dark'))
    for k in range(9): x = -1.0 + .25 * k; g.lathe((x, -2.24, .285), V((0, -1, -.16)), [(0, .050), (.12, .040), (.30, 0)], m('yellow'), 8, False)
    g.box((0, -2.215, .36), (1.15, .030, .095), m('yellow'), .02, (-.25, 0, 0)); g.box((0, -1.35, .66), (.36, .26, .16), m('dark'), .05, (.25, 0, 0))
    # ears of corn that got stuck
    for x, a in ((-.62, .5), (.70, -.35)):
        p = V((x, -2.30, .44)); d = V((sin(a), -.75, .55)).normalized(); g.tube([p + d * t for t in (0, .06, .20, .30, .36)], [.045, .062, .058, .040, .012], m('butter'), 10); g.tube([p - d * .10, p, p + d * .11], [.02, .066, .045], m('green'), 8)
    # ---- axles, ladder, lamps, exhaust
    g.tube([(-.86, F_[1], F_[2]), (.86, F_[1], F_[2])], .085, m('dark'), 10); g.tube([(-.76, R_[1], R_[2]), (.76, R_[1], R_[2])], .065, m('dark'), 10); g.box((0, R_[1], .52), (.14, .14, .16), m('dark'), .03)
    for s in (-1, 1):
        g.lathe((s * .47, -1.02, 1.13), -Y, [(-.06, .11), (.05, .125), (.065, .10)], m('steel'), 18); g.lathe((s * .47, -1.085, 1.13), -Y, [(0, .098), (.03, .078), (.04, 0)], m('lamp'), 16, False); g.lathe((s * .42, 1.72, .76), Y, [(-.04, .075), (.03, .075), (.05, .05)], m('tail'), 14)
        # fenders over the big wheels
        g.sheet([[(x, F_[1] + .68 * cos(a), F_[2] + .68 * sin(a)) for x in ((.60, 1.13) if s > 0 else (-1.13, -.60))] for a in np.linspace(radians(35), radians(150), 10)][::1], m('red'), .04, m('yellow'))
    e = curve([(-.50, .30, 1.0), (-.60, .30, 1.2), (-.60, .32, 1.75), (-.60, .36, 1.90), (-.60, .48, 1.98)], 4); g.tube(e, .055, m('steel'), 12); g.tube(e[3:9], .072, m('dark'), 12); g.lathe(e[-1], V(e[-1]) - V(e[-2]), [(0, .040), (.004, .040)], m('ink'), 10)
    # the chute that should fill a trailer
    e = curve([(.52, .72, 1.05), (.78, .70, 1.25), (.86, .62, 1.62), (.98, .50, 1.80), (1.12, .36, 1.74)], 4); g.tube(e, [.10] * 13 + [.11, .12, .13, .14][:len(e) - 13], m('yellow'), 14); g.tube(e[5:7], .125, m('steel'), 14); g.lathe(e[-1], V(e[-1]) - V(e[-2]), [(0, .11), (.004, .11)], m('ink'), 12)
    for k in range(3): g.box((.70, .20, .52 + .20 * k), (.12, .14, .016), m('dark'), .008)
    pc = kernel((1.15, .33, 1.70), .10, rnd) + kernel((1.13, .40, 1.61), .07, rnd)
    for x, y, z in ((-.35, -1.90, .33), (.15, -1.75, .31), (.44, -2.0, .34), (-.05, -.98, 1.25), (.40, .16, 1.10)): pc += kernel((x, y, z), .085, rnd)
    loose = solid('loose', pc, 2600, m('corn'), .014); loose.data.materials.append(m('butter'))
    for p in loose.data.polygons: p.material_index = int(sin(p.center.x * 41) + sin(p.center.y * 37) + sin(p.center.z * 43) > 1.35)
    O['Body'] = [b, g.build('gear'), loose] + driver_place(C, 'seat', 'dark', 'dark', 'steel', dial='dial')
    # ---- the heap
    P_ = [('+', ell((0, BY, 1.60), (.60, .60, .20)), 0)]
    for i in range(95):
        a, q = i * 2.39996, sqrt((i + .5) / 95); r = q * .62; P_ += kernel((cos(a) * r, BY + sin(a) * r, 1.72 + .24 * (1 - q * q) + rnd.uniform(-.015, .03)), rnd.uniform(.080, .108), rnd)
    hp = solid('heap', P_, 11000, m('corn'), .017); hp.data.materials.append(m('butter'))
    for p in hp.data.polygons: p.material_index = int(sin(p.center.x * 23 + 1) + sin(p.center.y * 27) + sin(p.center.z * 31 + p.center.x * 9) > 1.45)
    O['Popcorn'] = [hp]; O['Reel'] = [reel()]
    f = Mesh(); tire(f, F_[2], .20, 'rubber', 'rubber', 'yellow', 'red', 13, .062); f.lathe((0, 0, 0), X, [(.05, .19), (.17, .15), (.20, .10)], m('red'), 18)
    for i in range(6): a = tau * i / 6; f.bolt((.172, cos(a) * .20, sin(a) * .20 * 1), X, .024, m('steel')); a += .5; f.tube([(.06, cos(a) * .12, sin(a) * .12), (.10, cos(a) * .32, sin(a) * .32)], .035, m('yellow'), 6)
    q = Mesh(); tire(q, R_[2], .15, 'rubber', 'rubber', 'yellow', 'red', 11, .042); q.lathe((0, 0, 0), X, [(.02, .16), (.12, .10), (.14, .06)], m('red'), 16)
    O['Big'] = [f.build('big')]; O['Small'] = [q.build('small')]
    done(); return {k: join(k, v) for k, v in O.items()}


def place(A):
    F, R = A.pop('Big'), A.pop('Small'); O = dict(A); O.update(wheels(F, R, F_, R_)); return O


def pose(O, reel=0, pop=0): O['Reel'].rotation_euler = (radians(reel), 0, 0); O['Popcorn'].location = HEAP + Z * pop
