"""Gull Heist: a nest of surfboards, sunglasses and one tuba. A ramp from every side, 17 m across on the ground. python nest.py [picture size]"""
from pack import *
FOOT, RIM, EDGE = 8.5, 3.5, 10.7; SLOPE = 1.5875 / (FOOT - RIM)      # 17.6 degrees. Past its foot the ramp goes on into the ground as far as EDGE, for places where the ground is lower


def height(r):
    """The only solid shape: a straight ramp, a round edge and a dip in the middle."""
    if r >= FOOT: return (FOOT - r) * SLOPE
    ramp = (FOOT - r) * SLOPE; dip = .98 + .60 * .5 * (1 - cos(pi * min(1, r / RIM))); k = .10; h = max(k - abs(ramp - dip), 0) / k; return min(ramp, dip) - h * h * k / 4
def at(r, a, up=0): return V((r * cos(a), r * sin(a), height(r) + up))
def lie(p, along, up=0):
    """A turn that puts something flat on the ramp at p, pointing along."""
    r = p.xy.length; e = .05; s = (height(r + e) - height(max(0, r - e))) / (2 * e if r > e else r + e); out = V((p.x, p.y, 0)).normalized() if r > .01 else X; n = V((-out.x * s, -out.y * s, 1)).normalized(); y = (V(along) - n * V(along).dot(n)).normalized(); return Matrix((y.cross(n), y, n)).transposed()
def mound(n, rs, wob=0., mat=None):
    r_ = random.Random(3); mats = [label('nest', 'hay', (0, 0, 1), X, Y, 21.6, 21.6, 4) if wob else M('straw')]; m = kit.Mesh(); rings = []
    for r in rs: rings.append([len(m.v) + i for i in range(n)]); m.v += [at(r, tau * i / n, wob * r_.uniform(-1, 1) * (0 < r < FOOT)) for i in range(n)]
    m.v.append(at(0, 0)); c = len(m.v) - 1
    for a, b in zip(rings, rings[1:]): [m.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), r_.choice(mats)) for i in range(n)]
    [m.face((rings[-1][i], rings[-1][(i + 1) % n], c), mat or M('straw')) for i in range(n)]; return m, rings[0]
RS = (EDGE, 8.5, 7.6, 6.6, 5.6, 4.7, 4.0, 3.7, 3.45, 3.2, 2.8, 2.2, 1.5, .8)


def twigs(seed, n, lo, hi, pile=0.):
    """Branches that lie around the nest, bent the way it's bent."""
    r = random.Random(seed); m = kit.Mesh()
    for i in range(n):
        q = r.uniform(lo, hi); a = r.uniform(0, tau); L = r.uniform(1.3, 2.7) / q * r.choice((-1, 1)); d = r.uniform(-.75, .75) * (.5 if pile else 1); up = pile * r.random(); w = r.uniform(.05, .095); P = [at(max(.2, q + d * t + .10 * sin(t * 7 + i)), a + L * t, .02 + up + .10 * (abs(t - .5) > .45) + .02 * sin(t * 9)) for t in np.linspace(0, 1, 5)]; m.tube(P, [(w * .6), w, w, w * .85, w * .3], M(r.choice(('twig', 'twig', 'twigd', 'hay', 'wood'))), 4)
        if i % 3 == 0: e = at(max(.2, q + d * .6), a + L * .6, .03 + up); o = V((r.uniform(-1, 1), r.uniform(-1, 1), .8)).normalized(); m.tube([e, e + o * .22, e + o * .42 + Z * .04], [w * .6, w * .45, .008], M('twig'), 4)
    return m
def fringe():
    """Ends that stick out all around, so the foot isn't a circle."""
    r = random.Random(8); m = kit.Mesh()
    for i in range(64): a = tau * (i + r.random()) / 64; b = a + r.uniform(-.10, .10); w = r.uniform(.05, .11); m.tube([at(7.3, a, .02), at(8.1, (a + b) / 2, .05), at(8.5, b) + V((cos(b), sin(b), 0)) * r.uniform(.05, .75) + Z * r.uniform(.03, .14)], [w * .8, w, w * .3], M(r.choice(('hay', 'straw', 'twig', 'wood'))), 4)
    return m
BOARDS = (('orange', 'white', 'teal'), ('teal', 'yellow', 'navy'), ('red', 'white', 'yellow'), ('yellow', 'navy', 'orange'), ('pink', 'white', 'red'), ('green', 'yellow', 'white'), ('white', 'red', 'navy'), ('navy', 'orange', 'white'))
def board(p, R_, L, W, k, fin=True, bite=False):
    a, b, c = BOARDS[k % len(BOARDS)]; m = kit.Mesh(); f = lambda x, y, z: V(p) + R_ @ V((x, y, z)); prof = [(-1, .12), (-.93, .42), (-.7, .78), (-.3, 1), (.15, .98), (.55, .78), (.82, .47), (.96, .20), (1, .04)]; rock = lambda t: .10 * L * max(0, abs(t) - .35) ** 2
    m.loft([(f(0, t * L / 2, rock(t)), R_ @ X * W / 2 * w, R_ @ Z * .055 * min(1, w * 2.2 + .2)) for t, w in prof], M(a), 10, k=.8)
    for x, w_, col in ((0, .15, b), (.27, .055, c), (-.27, .055, c)): m.sheet([[f((x + s * w_ / 2) * W * K(t, *[(q, u) for q, u in prof], soft=False), t * L / 2, rock(t) + .061) for s in (-1, 1)] for t in np.linspace(-.90, .90, 7)], M(col), .012)
    m.sheet([[f(s * W / 2 * .97 * K(t, *prof, soft=False), t * L / 2, rock(t) + .064) for s in (-1, 0, 1)] for t in (.50, .60, .70)], M(b), .012)
    if fin: [m.sheet([[f(x, -.40 * L, -.04), f(x * 1.15, -.44 * L, -.30)], [f(x, -.30 * L, -.04), f(x * 1.15, -.38 * L, -.28)]], M(c), .03) for x in (-.12, 0, .12)]
    return m
def shades(p, R_, k, a, b):
    m = kit.Mesh(); f = lambda x, y, z: V(p) + R_ @ V((x, y, z)) * k
    for s in (-1, 1):
        m.tube([f(s * .30 + .24 * cos(t) * (1 + .12 * (cos(t) * s > 0)), .02 * abs(cos(t)), .19 * sin(t) + .02 * s * cos(t)) for t in np.linspace(0, tau, 13)[:-1]], .036 * k, M(a), 6, closed=True); m.loft([(f(s * .30, .012 + q, 0), R_ @ X * .235 * k, R_ @ Z * .175 * k) for q in (-.012, .012)], M(b), 14); m.tube([f(s * .57, .01, .10), f(s * .60, .32, .10), f(s * .56, .62, .02)], (.022 * k, .032 * k), M(a), 5)
    m.tube([f(-.08, .0, .07), f(0, -.02, .11), f(.08, .0, .07)], .030 * k, M(a), 6); return m
def tuba():
    """Nobody knows whose. It still plays one note when the wind is right."""
    m = kit.Mesh(); B, D = M('brass'), M('brassd'); P = curve([(.30, 0, 1.35), (.30, 0, .75), (.26, 0, .32), (0, 0, .12), (-.27, 0, .30), (-.34, 0, .80), (-.30, 0, 1.28), (-.08, 0, 1.46), (.10, 0, 1.28), (.12, -.10, .80), (.05, -.14, .50), (-.12, -.14, .46), (-.18, -.14, .75), (-.18, -.16, 1.35), (-.30, -.34, 1.62), (-.42, -.50, 1.64)], 4); n = len(P); m.tube(P, [K(i / n, (0, .175), (.25, .15), (.55, .085), (1, .040), soft=False) for i in range(n)], B, 9)
    m.lathe((.30, 0, 1.30), Z, [(0, .17), (.35, .20), (.70, .27), (.95, .40), (1.10, .58), (1.18, .72), (1.20, .74), (1.17, .70), (1.02, .44), (.75, .24), (.40, .15)], B, 24, cap=False); m.lathe((.30, 0, 1.30), Z, [(.60, .19), (.61, .02)], M('ink'), 14, cap=False); m.lathe((-.42, -.50, 1.64), V((-.6, -.8, .05)), [(-.02, .04), (.08, .05), (.14, .10), (.16, .09)], D, 10)
    for x in (-.10, .02, .14): m.lathe((x, -.24, .62), Z, [(0, .055), (.50, .055)], D, 9); m.lathe((x, -.24, 1.12), Z, [(0, .022), (.10, .022), (.11, .05), (.14, .05)], M('white'), 8)
    for z in (.35, .95): m.tube([(-.32, -.02, z), (.28, -.02, z)], .030, D, 6)
    m.lathe((.30, 0, 1.32), Z, [(-.04, .20), (.03, .215), (.08, .20)], D, 16); return m
def egg(p, k, col):
    m = kit.Mesh(); p = V(p); m.loft([(p + Z * k * (z + .5), X * k * r, Y * k * r) for z, r in ((-.52, .02), (-.46, .20), (-.28, .36), (0, .43), (.25, .37), (.45, .22), (.56, .04))], M('cream'), 14)
    r = random.Random(int(p.x * 10)); [m.ball(p + V((cos(a) * .40 * k, sin(a) * .40 * k, (.5 + r.uniform(-.2, .15)) * k)), (.06 * k, .06 * k, .06 * k), M('brick'), 6, 4) for a in [r.uniform(0, tau) for _ in range(5)]]
    q = shades(p + V((0, -.42 * k, .62 * k)), rx(6), .62 * k, col, 'ink'); return [m, q]


def parts():
    P = {}; piv = {}
    m, _ = mound(40, RS, .035); P['mound'] = [built(m)], (0, 0, 0)
    for i, (n, lo, hi) in enumerate(((46, 6.2, 8.0), (44, 4.4, 6.2), (56, 3.2, 4.2), (26, .9, 2.8))): P['twigs_%d' % (i + 1)] = [built(twigs(11 + i, n, lo, hi, .30 * (i == 2)))] + ([built(fringe())] if i == 0 else []), (0, 0, 0)
    r = random.Random(21); k = 0
    for i in range(9):      # flat on the ramp
        a = tau * (i + .35 * r.uniform(-1, 1)) / 9; q = 6.0 + .55 * (i % 2) + r.uniform(-.2, .2); p = at(q, a, .05); out = V((cos(a), sin(a), 0)); al = rz(r.choice((-1, 1)) * r.uniform(28, 75)) @ out; k += 1; P['board_%02d' % k] = [built(board(p, lie(p, al), r.uniform(3.2, 3.9), r.uniform(.84, .98), i, False))], tuple(p)
    for i in range(9):      # and stuck into the rim, pointing out like the ends of a crown
        a = tau * (i + .5 + .25 * r.uniform(-1, 1)) / 9; p = at(3.75, a, -.10); out = V((cos(a), sin(a), 0)); lean = r.uniform(30, 48); y = (out * cos(radians(lean)) + Z * sin(radians(lean))).normalized(); y = (y + V((-sin(a), cos(a), 0)) * r.uniform(-.5, .5)).normalized(); x = y.cross(Z).normalized(); R_ = Matrix((x, y, x.cross(y))).transposed(); L = r.uniform(2.8, 3.5); k += 1; P['board_%02d' % k] = [built(board(p + y * L * .30, R_, L, r.uniform(.76, .90), i * 3 + 2, i % 2 == 0))], tuple(p)
    for i, (q, a, s, c, g) in enumerate(((2.9, 200, 1.5, 'red', 'ink'), (5.2, 262, 1.7, 'navy', 'teal'), (7.0, 300, 1.4, 'yellow', 'ink'), (4.6, 338, 1.5, 'white', 'red'), (6.6, 230, 1.3, 'pink', 'navy'), (5.6, 60, 1.6, 'teal', 'ink'), (6.8, 130, 1.5, 'orange', 'navy'), (2.4, 95, 1.3, 'green', 'ink'))):
        a = radians(a); p = at(q, a, .20 * s); P['shades_%d' % (i + 1)] = [built(shades(p, rz(degrees(a) + 90 + r.uniform(-30, 30)) @ rx(-24), s, c, g))], tuple(p)
    p = at(1.9, radians(48), -.25); t = built(tuba(), 'tuba'); t.data.transform(Matrix.Translation(p) @ (rz(28) @ ry(16) @ rx(-10)).to_4x4() @ Matrix.Scale(1.45, 4)); P['tuba'] = [t], tuple(p)
    for i, (x, y, s, c) in enumerate(((-.95, -.55, .95, 'red'), (.10, -1.05, 1.1, 'navy'), (-.35, .45, .85, 'yellow'))): P['egg_%d' % (i + 1)] = [built(o) for o in egg((x, y, height(hypot(x, y)) - .06), s, c)], (x, y, height(hypot(x, y)))
    return P


def moves(P):
    names = list(P); piv = {n: V(p) for n, (_, p) in P.items()}; r = random.Random(4); ph = {n: r.uniform(0, tau) for n in names}; spin = {n: V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.6, .6))).normalized() for n in names}; pw = {n: r.uniform(.8, 1.2) for n in names}
    def sway(i):
        a = tau * i / 90; q = {'mound': dict(s=(1, 1, 1 + .004 * sin(a)))}
        for n in names:
            if n.startswith('board') and int(n[-2:]) > 9: q[n] = dict(r=(2.6 * sin(a + ph[n]), 2.2 * sin(2 * a + ph[n]), 1.6 * sin(a + ph[n])))
            elif n.startswith('shades'): q[n] = dict(r=(0, 0, 2 * sin(a + ph[n])))
            elif n.startswith('egg'): q[n] = dict(r=(3 * sin(2 * a + ph[n]), 4 * sin(a + ph[n]), 0))
        q['tuba'] = dict(r=(1.6 * sin(a), 2.0 * sin(2 * a), 0)); return q
    s0 = sway(0)
    def burst(i):      # a squash, then everything flies out on frame 5. The mound is flat by frame 50, the last things vanish by frame 75
        q = {}; t = max(0, (i - 4) / 30); sq = K(i, (0, 0), (4, 1), (9, -.4), (14, 0)); gone = K(i, (12, 0), (49, 1)); q['mound'] = dict(s=(1 + .02 * sq, 1 + .02 * sq, max(.01, (1 - .12 * sq) * (1 - gone))), t=(0, 0, -.12 * K(i, (40, 0), (50, 1))))
        for n in names:
            if n == 'mound': continue
            if n.startswith('twigs'): j = int(n[-1]); u = K(i, (4 + 2 * (4 - j), 0), (34, 1), soft=False); e = 1 - (1 - u) ** 2; q[n] = dict(s=((1 + .55 * e) * (1 if i < 60 else K(i, (60, 1), (74, .001))),) * 2 + (max(.05, 1 - .75 * u) * (1 if i < 60 else K(i, (60, 1), (74, .001))),), t=(0, 0, 1.5 * sin(pi * min(1, u)) * (1 - .2 * j) + .3 * sq * (i < 5)), r=(0, 0, 26 * e * (-1) ** j)); continue
            p = piv[n]; o = V((p.x, p.y, 0)); o = o.normalized() if o.length > .3 else V((.4, -.9, 0)); vz = (10.5 if n == 'tuba' else 8.2 if n.startswith('egg') else 8.6) * pw[n]; vo = (2.2 if n == 'tuba' else 3.4) * pw[n]; z = vz * t - .5 * 13 * t * t; T_ = (vz + (vz * vz + 2 * 13 * p.z) ** .5) / 13; land = min(t, T_); z = max(z, -p.z + .12) if t > .2 else z; b = max(0, t - T_); hop = .5 * abs(sin(b * 7)) * exp(-b * 3.2) if b else 0; ang = (430 if n.startswith('shades') else 250) * pw[n] * land; shrink = K(i, (62, 1), (74, .001)); ax = spin[n]; base = Euler([radians(a) for a in s0.get(n, {}).get('r', (0, 0, 0))]).to_quaternion(); q[n] = dict(t=tuple(o * vo * (land + .25 * min(b, .6)) + Z * (z + hop) - (Z * .10 * sq if i <= 4 else V((0, 0, 0)))), r=Quaternion(ax, radians(ang)) @ base, s=shrink)
        return q
    return [('Nest_Sway', 90, sway, True), ('Nest_Burst', 75, burst, False)]


if __name__ == '__main__':
    px = next((int(a) for a in sys.argv[1:] if a.isdigit()), 2048); start(); P = parts(); m, ring = mound(32, RS, 0); m.v.append(V((0, 0, -1.3))); k = len(m.v) - 1; n = 32; low = [len(m.v) + i for i in range(n)]; m.v += [V((m.v[i].x, m.v[i].y, -1.3)) for i in ring]; [m.face((low[i], low[(i + 1) % n], ring[(i + 1) % n], ring[i]), M('straw')) for i in range(n)]; [m.face((low[(i + 1) % n], low[i], k), M('straw')) for i in range(n)]
    worst = max(degrees(atan2(abs(height(r + .01) - height(r)), .01)) for r in np.arange(0, EDGE, .01)); print('RESULT steepest', round(worst, 1), 'degrees, top', round(max(height(r) for r in np.arange(0, 8.5, .01)), 2), 'm, middle', round(height(0), 2))
    pack('gull-heist', [Piece('Nest', P, moves(P), (6500, 2000), [m], keep=('mound', 'tuba'))], px)
