"""The Mirage: a lake 36 m across, three palms and a beach bar that gives away everything. None of it is there. python mirage.py [dive | ground] [picture size]     The crowd's dive is in here too: `dive` makes only that."""
from crowd import *
from math import copysign
import json
GROUND = os.path.join(HERE, 'redwater-ground.json'); PLACE = (-186, -104)      # its front, -Y, looks along +X there, towards the garage
def measure():
    """Writes down the ground of Redwater around that place, 1 m apart and a bit smoothed. Only needed again when the map's ground changes: python mirage.py ground"""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ART_, 'map-redwater', 'redwater-look.blend')); g = bpy.data.objects['Redwater • ground']; I = g.matrix_world.inverted(); n = 23
    z = np.array([[(g.matrix_world @ g.ray_cast(I @ V((PLACE[0] - y, PLACE[1] + x, 90)), V((0, 0, -1)))[1]).z for x in range(-n, n + 1)] for y in range(-n, n + 1)]); json.dump(dict(place=PLACE, turned=90, centre=round(float(z[n, n]), 3), half=n, heights=(z - z[n, n]).round(3).tolist()), open(GROUND, 'w')); print('RESULT ground from %.2f to %.2f m, middle %.2f' % (z.min(), z.max(), z[n, n]))
if 'ground' in sys.argv: measure(); sys.exit()
_g = json.load(open(GROUND)); _h = np.array(_g['heights']); _n = _g['half']
def low(x, y):
    """The ground there, in the lake's own directions, 0 in its middle."""
    a, b = min(max(x + _n, 0), 2 * _n - .001), min(max(y + _n, 0), 2 * _n - .001); i, j = int(a), int(b); u, v = a - i, b - j; return float((_h[j, i] * (1 - u) + _h[j, i + 1] * u) * (1 - v) + (_h[j + 1, i] * (1 - u) + _h[j + 1, i + 1] * u) * v)


def shore(a, r): return r * (1 - .045 * sin(3 * a + .6) - .03 * sin(5 * a + 2) - .035 * (1 + sin(2 * a)) / 2)
def pond():
    """Lies on the ground like a cloth, so the car drives on top of it. Level water would be cut in two by the road."""
    m = kit.Mesh(); n = 48; R_ = []; rs = ((18, -.12, 'cream'), (17.3, .07, 'cream'), (16.7, .10, 'white'), (16.1, .10, 'lakel'), (14.7, .10, 'lakel'), (13.4, .10, 'lake'), (11.7, .10, 'lake'), (10, .10, 'lake'), (8.4, .10, 'laked'), (6.4, .10, 'laked'), (4.3, .10, 'laked'), (2.1, .10, 'laked'))
    for i, (r, up, c) in enumerate(rs):
        R_.append([len(m.v) + k for k in range(n)]); P = [(shore(a, r) * cos(a), shore(a, r) * sin(a)) for a in np.arange(n) * tau / n]; m.v += [V((x, y, low(x, y) + up)) for x, y in P]
        if i: [m.face((R_[-2][k], R_[-2][(k + 1) % n], R_[-1][(k + 1) % n], R_[-1][k]), M(rs[i - 1][2])) for k in range(n)]
    m.v.append(V((0, 0, .10))); [m.face((R_[-1][i], R_[-1][(i + 1) % n], len(m.v) - 1), M('laked')) for i in range(n)]
    gap = [q.z - low(q.x, q.y) for f in m.f for q in [sum((m.v[k] for k in f), V((0, 0, 0))) / len(f)] if hypot(q.x, q.y) < 15.5]; print('RESULT water above the ground from %.2f to %.2f m' % (min(gap), max(gap))); return m
def glints(seed):
    r = random.Random(seed); m = kit.Mesh()
    for i in range(9):
        q = r.uniform(3, 14.5); a = r.uniform(0, tau); w = r.uniform(.5, 1.3); c = V((q * cos(a), q * sin(a), 0)); m.sheet([[p + Z * (low(p.x, p.y) + .15) for t in np.linspace(-1, 1, 7) for p in [c + V((t * w, y + .16 * sin(t * 6.3) + .10 * cos(t * 3), 0))]] for y in (-.07, .07)], M('white'), .012)
    return m


def palm(p, h, lean, seed, nuts=3):
    """Trunk and crown apart, so the crown can nod."""
    r = random.Random(seed); m = kit.Mesh(); p = V(p); p.z = low(p.x, p.y); L = V((*lean, 0)); f = lambda t: p + Z * h * t + L * t * t; rows = 13
    for i in range(rows): a, b = f(i / rows), f((i + 1) / rows); w = .34 - .15 * (i / rows) + (.12 if i == 0 else 0); ax = (b - a).normalized(); m.lathe(a, ax, [(0, w * .84), (.72 * (b - a).length, w * 1.10), ((b - a).length * 1.02, w * .80)], M('trunk'), 9)
    m.ball(p - Z * .05, (.75, .75, .16), M('sand'), 14, 6); top = f(1); c = kit.Mesh(); c.ball(top + Z * .05, (.30, .30, .26), M('leafd'), 10, 6)
    for i in range(9):
        a = tau * i / 9 + r.uniform(-.15, .15); up = .75 if i % 2 else .35; R_ = 2.9 + r.uniform(-.2, .5); o = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)); P = [top + o * R_ * t + Z * (up * sin(t * 2.2) - 1.55 * t ** 2.4) for t in np.linspace(.02, 1, 8)]; W = [.10, .38, .52, .56, .52, .42, .26, .02]
        rows_ = [[q - s * w - Z * (.45 * w + (.10 if j % 2 else 0)), q - s * w * .5 - Z * .10 * w, q + Z * .03, q + s * w * .5 - Z * .10 * w, q + s * w - Z * (.45 * w + (.10 if j % 2 else 0))] for j, (q, w) in enumerate(zip(P, W))]; c.sheet(rows_, M('leaf' if i % 3 else 'leafd'), .035); c.tube([q + Z * .03 for q in P[:7]], [.045, .042, .038, .034, .028, .02, .01], M('salad'), 4)
    for i in range(nuts): a = tau * i / nuts + 1; c.ball(top + V((.27 * cos(a), .27 * sin(a), -.20)), (.17, .17, .19), M('coco'), 9, 6)
    return m, c, p, top


BAR = max(low(x, 13.4 + y) for x in (-2.6, 0, 2.6) for y in (-1.4, 1.4)) - .06
def bar():
    """Front to -Y, on the far shore. Nobody works here."""
    m = kit.Mesh(); m.loft([(V((0, .2, z)), X * 3.9 * k, Y * 2.7 * k) for z, k in ((-.8, 1.3), (.10, 1.0), (.14, .9))], M('sand'), 22, k=.7); W, D = 2.6, 1.35
    for x in (-W, W):
        for y in (-D, D + .3): m.tube([(x, y, 0), (x * 1.02, y, 1.7), (x, y, 3.3)], [.13, .11, .10], M('trunk'), 8); [m.lathe((x * (1.01 if q else 1), y, z), Z, [(0, .135), (.12, .135)], M('hay'), 8) for q, z in ((1, 1.9), (0, 3.0))]
    for i in range(12): x = -2.42 + i * .44; m.box((x, -D - .02, .62), (.20, .05, .56), M(('wood', 'woodd', 'wood', 'straw')[i % 4]), .03)
    m.box((0, -D - .05, 1.24), (2.85, .36, .07), M('wood'), .04); m.box((0, D + .28, 1.7), (2.4, .05, .10), M('woodd'), .02); m.box((0, D + .18, 1.62), (2.4, .20, .04), M('wood'), .02); m.box((0, D + .18, 2.25), (2.4, .20, .04), M('wood'), .02)
    r = random.Random(4)
    for z in (1.66, 2.29):
        for i in range(10): x = -2.1 + i * .465 + r.uniform(-.05, .05); c = r.choice(('red', 'yellow', 'teal', 'green', 'orange', 'pink')); h = r.uniform(.26, .40); m.lathe((x, D + .18, z), Z, [(0, .09), (h * .55, .09), (h * .75, .035), (h, .035)], M(c), 8)
    for x, c in ((-1.9, 'orange'), (-.75, 'pink'), (.55, 'salad')):      # full glasses on the counter
        p = V((x, -D - .10, 1.31)); m.lathe(p, Z, [(0, .13), (.03, .13), (.05, .03), (.18, .03), (.30, .17), (.50, .21), (.50, .16), (.46, .0)], M(c), 12); m.tube([p + V((.05, 0, .42)), p + V((.13, -.02, .74)), p + V((.26, -.04, .80))], .022, M('white'), 6); m.lathe(p + V((-.12, -.04, .64)), V((-.3, -.1, 1)), [(0, .21), (.11, .01)], M('red'), 8); m.tube([p + V((-.05, 0, .40)), p + V((-.13, -.04, .74))], .012, M('wood'), 4)
    p = V((1.75, -D - .10, 1.31)); m.ball(p + Z * .20, (.24, .24, .22), M('coco'), 12, 8); m.lathe(p + Z * .36, Z, [(0, .15), (.02, .15), (.02, .0)], M('cream'), 10); m.tube([p + Z * .3, p + V((.10, 0, .70))], .022, M('red'), 6)
    for x in (-1.75, -.6, .6, 1.75): m.lathe((x, -D - .95, .10), Z, [(0, .24), (.04, .24), (.06, .05), (.66, .05)], M('steel'), 9); m.lathe((x, -D - .95, .76), Z, [(0, .24), (.05, .27), (.10, .25), (.12, .0)], M(('red', 'yellow', 'teal', 'orange')[int(x * 2 + 4) % 4]), 12)
    # the thatch: three skirts
    for k, (z, wx, wy, dz) in enumerate(((3.10, 3.55, 2.45, .80), (3.62, 2.75, 1.85, .75), (4.14, 1.85, 1.20, .85))):
        n = 40; rows = [[V((copysign(abs(cos(a)) ** .6, cos(a)) * wx * t, .15 + copysign(abs(sin(a)) ** .6, sin(a)) * wy * t, z + dz * (1 - t) / .62 - (.16 * (i % 2) if t == 1 else 0))) for i, a in enumerate(np.arange(n + 1) * tau / n)] for t in (1, .72, .38)]; m.sheet(rows, M('hay' if k % 2 else 'straw'), .07)
    m.lathe((0, .15, 4.70), Z, [(0, 1.05), (.32, .74), (.55, .42), (.78, .17), (.88, .0)], M('hay'), 14)
    s = kit.Mesh(); c = V((0, -2.62, 3.72)); w, h = 2.45, .735; R_ = rx(-7); s.box(c, (w, .07, h), label('free', 'teal', V((0, 13.4, BAR)) + c + R_ @ V((0, -.07, 0)), X, R_ @ Z, 2 * w, 2 * h, .12), .06, R_)
    for i in range(15): a = i / 14; [s.ball(c + R_ @ V((-w + 2 * w * a, -.05, q * (h + .06))), (.075, .075, .075), M('glowy' if i % 2 else 'white'), 7, 5) for q in (-1, 1)]
    return m, s
def duck(p):
    """Somebody left it here in 1974, or never."""
    m = kit.Mesh(); p = V(p); p.z = low(p.x, p.y) + .06; m.tube([p + V((1.0 * cos(a), 1.0 * sin(a), .22)) for a in np.linspace(0, tau, 19)[:-1]], .32, M('yellow'), 10, closed=True); n = p + V((0, -.98, .3)); m.tube([n, n + V((0, -.10, .45)), n + V((0, -.02, .85))], [.24, .19, .18], M('yellow'), 10); q = n + V((0, -.08, 1.10)); m.ball(q, (.32, .34, .30), M('yellow'), 14, 9); m.ball(q + V((0, -.36, -.06)), (.17, .20, .075), M('orange'), 10, 6)
    for s in (-1, 1): m.ball(q + V((s * .15, -.25, .10)), (.075, .06, .095), M('white'), 8, 6); m.ball(q + V((s * .155, -.30, .10)), (.040, .03, .055), M('ink'), 7, 5)
    m.ball(p + V((0, 1.22, .55)), (.20, .30, .22), M('yellow'), 9, 6); return m
def chair(p, turn_):
    """A deck chair with a parasol: the whole holiday."""
    m = kit.Mesh(); p = V(p); p.z = low(p.x, p.y); R_ = rz(turn_); f = lambda x, y, z: p + R_ @ V((x, y, z))
    for s in (-1, 1): m.tube([f(s * .42, -.75, .02), f(s * .42, .75, 1.25)], .045, M('wood'), 6); m.tube([f(s * .42, .70, .02), f(s * .42, -.60, .62)], .045, M('wood'), 6)
    for i in range(5): x0 = -.38 + i * .152; m.sheet([[f(x, *q) for x in (x0, x0 + .152)] for q in ((-.62, .60), (-.30, .36), (.05, .42), (.40, .80), (.74, 1.23))], M('red' if i % 2 == 0 else 'white'), .03)
    m.tube([f(1.0, .5, 0), f(1.0, .5, 2.9)], .05, M('white'), 7)
    for i in range(10): a, b = tau * i / 10, tau * (i + 1) / 10; m.sheet([[f(1.0 + r * cos(t), .5 + r * sin(t), z) for t in (a, (a + b) / 2, b)] for r, z in ((1.65, 2.42), (1.1, 2.75), (.04, 2.98))], M('teal' if i % 2 else 'white'), .03)
    m.ball(f(1.0, .5, 3.02), (.08, .08, .10), M('yellow'), 7, 5); return m


def parts():
    P = {'lake': ([built(pond())], (0, 0, 0))}
    for i in range(3): P['glints_%d' % (i + 1)] = [built(glints(50 + i))], (0, 0, 0)
    for i, (p, h, l) in enumerate((((-8.6, 13.0, 0), 7.4, (1.5, -.7)), ((7.4, 14.0, 0), 8.6, (-1.0, -1.3)), ((-15.2, -3.5, 0), 6.6, (-1.6, .6)))): t, c, a, top = palm(p, h, l, 60 + i); P['trunk_%d' % (i + 1)] = [built(t)], tuple(a); P['crown_%d' % (i + 1)] = [built(c)], tuple(top)
    m, s = bar(); B = V((0, 13.4, BAR)); o, q = built(m), built(s)
    P['bar'], P['sign'] = ([o], tuple(B)), ([q], tuple(B + V((0, -2.6, 3.7)))); P['duck'] = [built(duck((5.2, -4.4, 0)))], (5.2, -4.4, low(5.2, -4.4) + .1); P['chair'] = [built(chair((13.4, 5.2, 0), 62))], (13.4, 5.2, low(13.4, 5.2)); P['_move'] = ([o, q], B); return P
def moves(P):
    pv = {n: V(p) for n, (_, p) in P.items()}; TOP = {'crown_%d' % i: 'trunk_%d' % i for i in (1, 2, 3)}; TOP['sign'] = 'bar'
    def stand(n, sz, sw, dx=0., extra=None):
        """Stretched and pushed sideways like hot air does. What sits on top moves along."""
        b = TOP.get(n); h = pv[n].z - pv[b].z if b else 0; q = dict(t=(dx * (1.0 if not b else 1.6), 0, h * (sz - 1)), s=(sw, sw, sz)); q.update(extra or {}); return q
    up = [n for n in pv if n not in ('lake', 'duck') and not n.startswith('glints')]; ph = {n: i * 1.7 for i, n in enumerate(n for n in up if n not in TOP)}; ph.update({c: ph[t] for c, t in TOP.items()})
    def hover(i):
        a = tau * i / 120; q = {'lake': dict(s=(1 + .006 * sin(a), 1 + .006 * cos(a), 1))}
        for n in up: q[n] = stand(n, 1 + .035 * sin(2 * a + ph[n]) + .018 * sin(5 * a + ph[n]), 1 - .018 * sin(2 * a + ph[n]), .09 * sin(3 * a + ph[n]) + .035 * sin(7 * a), dict(r=(2.6 * sin(2 * a + ph[n]), 2.6 * sin(a + ph[n]), 3 * sin(a + ph[n]))) if n.startswith('crown') else dict(r=(1.5 * sin(2 * a), 0, 0)) if n == 'sign' else None)
        for k in range(3): b = a + tau * k / 3; q['glints_%d' % (k + 1)] = dict(t=(.7 * sin(b), .35 * cos(b), 0), s=(1, 1, 1), r=(0, 0, 1.5 * sin(b)))
        q['duck'] = dict(t=(.5 * sin(a), .35 * cos(a), .05 * sin(4 * a)), r=(3 * sin(3 * a), 3 * cos(2 * a), 14 * sin(a))); return q
    h0 = hover(0)
    def mix(q, sz, sw, dx, lake):
        o = {}
        for n in pv:
            b = h0.get(n, {}); s = b.get('s', (1, 1, 1)); s = s if isinstance(s, tuple) else (s,) * 3
            if n in up: base = stand(n, s[2] * sz, 1); o[n] = dict(b, t=(b.get('t', (0, 0, 0))[0] + dx * (1.6 if n in TOP else 1), 0, base['t'][2]), s=(s[0] * sw, s[1] * sw, s[2] * sz))
            elif n == 'lake' or n.startswith('glints'): o[n] = dict(b, s=(s[0] * lake, s[1] * lake, s[2]), t=tuple(V(b.get('t', (0, 0, 0))) * lake))
            else: o[n] = dict(b, t=tuple(V(b['t']) + V((-pv[n].x, -pv[n].y, 0)) * (1 - min(1, lake))), s=(sw * sz ** .5, sw * sz ** .5, sz))
        return o
    def come(i): t = K(i, (8, 0), (40, 1), soft=False); w = exp(-3.2 * t) * (1 - t); return mix(0, max(.004, (1 - w * cos(17 * t)) if t > 0 else .004), 1 + .35 * w * sin(17 * t + 1.2) * (t > 0) if t else .3, .7 * w * sin(23 * t), max(.002, K(i, (0, 0), (18, 1.04), (26, .99), (34, 1))))
    def go(i):       # shivers, a last stretch, and then it's a line in the air and nothing at all
        sh = K(i, (0, 0), (6, 1), (16, 1.6)); z = K(i, (0, 1), (8, .86), (17, 1.5), (27, .004)); w = K(i, (0, 1), (8, 1.06), (17, .72), (24, .30), (28, .002)); return mix(0, z, w, .16 * sh * sin(i * 2.1), K(i, (0, 1), (12, 1.03), (29, .002)))
    return [('Mirage_Idle', 120, hover, True), ('Mirage_Appear', 44, come, False), ('Mirage_Vanish', 30, go, False)]


def heap():
    """The sand around somebody's neck. The middle is his."""
    m = kit.Mesh(); n = 18; r = random.Random(2); w = [r.uniform(.88, 1.12) for _ in range(n)]
    def row(q, z, k=1): return [V((q * (1 + (w[i % n] - 1) * k) * cos(tau * i / n), q * (1 + (w[i % n] - 1) * k) * sin(tau * i / n), z * (1 + (w[(i * 5) % n] - 1) * k))) for i in range(n)]
    R_ = [row(.92, -.02), row(.72, .10), row(.52, .20), row(.38, .17, .4), row(.30, .02, 0)]; b = len(m.v)
    for q in R_: m.v += q
    [m.face((b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i), M('sand')) for j in range(4) for i in range(n)]
    for i in range(9): a = r.uniform(0, tau); q = r.uniform(.85, 1.25); m.ball((q * cos(a), q * sin(a), .02), (.07, .07, .05), M('sand'), 6, 4)
    return m


def clips(arm):
    HIP = where(arm, 'pelvis').z; still = idle(arm); D = .60 - HIP      # head in up to the shoulders
    def stuck(i, wild=1., push=0.):
        a = tau * i / 40; s, c = sin, cos; k = wild; pose(arm, (180 + 5 * s(2 * a) * k, 5 * s(a) * k, 7 * s(a) * k), (0, 0, D + .02 * s(4 * a) * k + push), (4 * s(2 * a), 0, 6 * s(a + 1)), (0, 0, 0), (0, 0, 0), ua=((-.85, -.30, -.42 + .10 * s(4 * a)), (.85, -.30, -.42 + .10 * s(4 * a))), fa=((-.42, -.25, .86), (.42, -.25, .86)),
            th=((-.26, -.10 - .62 * s(4 * a) * k, -1), (.26, -.10 + .62 * s(4 * a) * k, -1)), ca=((-.10, .55 - .62 * s(4 * a - 1.1) * k, -.8), (.10, .55 + .62 * s(4 * a - 1.1) * k, -.8)), foot=((-22 + 26 * s(4 * a - 1.6), 0, 0), (-22 - 26 * s(4 * a - 1.6), 0, 0))); return snapshot(arm)
    S0 = stuck(0)
    def fly(b, z, y, reach_, tuck): pose(arm, (b, 0, 0), (0, y, z), (0, 0, 0), (-6, 0, 0), (-20 * (1 - tuck), 0, 0), ua=((-.35, -reach_, .95), (.35, -reach_, .95)), fa=((.10, -reach_ * .8, 1), (-.10, -reach_ * .8, 1)), th=((-.14, -.75 * tuck, -1), (.14, -.75 * tuck, -1)), ca=((-.10, .75 * tuck + .15, -1), (.10, .75 * tuck + .15, -1)), foot=((35, 0, 0), (35, 0, 0))); return snapshot(arm)
    pose(arm, (22, 0, 0), (0, .10, -.20), (10, 0, 0), (8, 0, 0), (-34, 0, 0), ua=((-.40, .85, -.35), (.40, .85, -.35)), fa=((-.30, .80, -.05), (.30, .80, -.05)), th=((-.24, -.75, -.6), (.24, -.75, -.6)), ca=((-.12, .55, -.8), (.12, .55, -.8)), foot=((-22, 0, 0), (-22, 0, 0))); ground(arm); duck_ = snapshot(arm)
    def dive(i):      # crouch by 6, off the ground at 9, head in the sand on frame 23
        if i <= 6: return mixed(still, duck_, K(i, (0, 0), (6, 1)))
        if i <= 9: return mixed(duck_, fly(20, .10, 0, .1, 0), (i - 6) / 3)
        if i <= 22: t = (i - 9) / 13; b = 20 + 160 * K(t, (0, 0), (1, 1)); z = .10 + 3.15 * t - (3.15 + .10 - D) * t * t; f = fly(b, z, .10 * sin(pi * t), .1, .9 * sin(pi * t)); return f if t < .8 else mixed(f, S0, .35 * (t - .8) / .2)
        t = (i - 22) / 10; e = exp(-3 * t) * cos(9 * t) * (1 - t); g = mixed(fly(180, D, 0, .1, 0), S0, .35 + .65 * K(t, (0, 0), (.6, 1))); p = g['pelvis']; g['pelvis'] = (p[0] + arm.pose.bones['pelvis'].bone.matrix_local.to_3x3().transposed() @ V((0, 0, -.10 * e * (t > 0))), p[1], p[2]); return g
    def sit_(i): w = 26 * sin(i * 1.55) * K(i, (22, 0), (25, 1), (33, 1), (37, 0)); pose(arm, (-10, 0, 0), (0, .05, -.4), (6, 0, 0), (6, 0, 0), (10, 0, w), ua=((-.55, .55, -.65), (.55, .55, -.65)), fa=((-.25, .20, -1), (.25, .20, -1)), th=((-.40, -.95, -.05), (.40, -.95, -.05)), ca=((-.12, -.75, -.55), (.12, -.75, -.55)), foot=((-38, 0, -8), (-38, 0, 8))); ground(arm); return snapshot(arm)
    seat_ = sit_(0); SZ = arm.pose.bones['pelvis'].head.z - HIP
    def out(i):       # pushes twice, plop on frame 13, over he goes, lands on his behind on 23, shakes the sand out of his hair and gets up
        if i <= 12: return mixed(S0, stuck(i * 1.0, 1.25, .05 * max(0, sin(i * 1.05))), min(1, i / 3)) if i < 9 else mixed(stuck(i, 1.25), stuck(8, 0, .10), (i - 8) / 4)
        if i <= 22: t = (i - 12) / 10; z0 = D + .10; z = z0 + 2.9 * t - (2.9 + z0 - SZ) * t * t; f = fly(180 + 170 * K(t, (0, 0), (1, 1), soft=False), z, .05 * t, .3, .8 * sin(pi * t)); return mixed(stuck(8, 0, .10), f, min(1, t * 4)) if t < .25 else mixed(f, seat_, K(t, (.55, 0), (1, 1)))
        if i <= 38: b = max(0, 1 - (i - 22) / 4); g = sit_(i); return g
        if i <= 46: return mixed(sit_(38), duck_, K(i, (38, 0), (46, 1)))
        return mixed(duck_, still, K(i, (46, 0), (54, 1)))
    clip(arm, 'Mirage_Dive', 32, dive); clip(arm, 'Mirage_Stuck', 40, stuck, True); clip(arm, 'Mirage_Out', 54, out)


def look(m):
    """Seven eighths there."""
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b and m.name.lower().find('heap') < 0: b.inputs['Alpha'].default_value = .86; m.surface_render_method = 'BLENDED'


if __name__ == '__main__':
    px = next((int(a) for a in sys.argv[1:] if a.isdigit()), 2048)
    if 'dive' not in sys.argv: start(); P = parts(); os_, B = P.pop('_move'); [o.data.transform(Matrix.Translation(B)) for o in os_]; pack('mirage', [Piece('Mirage', P, moves(P), (6500, 2600), keep=('lake',), whole=('lake',))], px, look=look)
    start(); arm = surfer_rig(); clips(arm); done(arm); pack('mirage/mirage-dive', [Piece('DiveHeap', {'all': (built(heap()), (0, 0, 0))}, (), (180, 80))], min(px, 512))
