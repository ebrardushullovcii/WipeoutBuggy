"""The foam: the roll that tumbles along at the foot of the wave, the crest that breaks, the carpet left behind, and the foam that fills the screen."""
from kit import *

WIDE = 24.; COLS = 3; LOOP = 72           # one tile is 24 m wide; a clump goes round once in 72 frames
LOD = {0: 1., 1: .45, 2: .17, 3: .055}    # share of the triangles


def clump(seed, size, faces, claws=(6, 7, 2), wide=5.2, reach=1.):
    """A heap of whipped foam, about 2 x wide across. It moves towards -Y, so its claws reach that way and bend down."""
    r = random.Random(seed); s = Shape(); n = 5; core = []
    for i in range(n):
        x = (i / (n - 1) * 2 - 1) * wide * .8 + r.uniform(-.4, .4); q = size * r.uniform(.62, .92) * (1 - .18 * abs(i / (n - 1) * 2 - 1)); p = V((x, r.uniform(-.35, .35) * size * .5, r.uniform(-.2, .2) * size)); core.append((p, q)); s.add(ball(p, (q * 1.15, q, q * .9), 3))
    for p, q in core:
        for k in range(6):
            a, e = r.uniform(0, tau), r.uniform(-.5, 1.35); d = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); w = q * r.uniform(.32, .6); s.add(ball(p + d * q * .95, w, 2))
            if k % 2: a += r.uniform(-.6, .6); s.add(ball(p + d * q * .95 + V((cos(a), sin(a), .5)) * w * .8, w * r.uniform(.4, .55), 2))
    q = sculpt(s, size * .055, max(40, faces), 1, 2 if faces > 60 else 0); hooks = Shape()
    for k in range(claws[0]):                   # clean hooks of very different lengths, in loose groups
        x = ((k + .5) / claws[0] * 2 - 1) * wide * .9 + r.uniform(-.9, .9); L = size * reach * r.choice((.5, .65, .85, 1.1, 1.45)) * r.uniform(.9, 1.1); b = V((x, -.42 * size, r.uniform(.15, .4) * size)); sx = r.uniform(-.45, .45); g = L * r.uniform(.25, .3)
        path = smooth([b, b + V((sx * .3, -.36, .22)) * L, b + V((sx * .8, -.80, .20)) * L, b + V((sx, -1.10, -.10)) * L, b + V((sx * 1.05, -1.12, -.46)) * L, b + V((sx, -.94, -.66)) * L], claws[2]); u = np.linspace(0, 1, len(path)); hooks.add(tube(path, list(g * (1.2 - 1.17 * u ** 1.15)), claws[1], up=X))
    froth_paint(q, size * .9, [hooks], size); a = np.clip(shade(hooks, size * .9, [q]) * 1.35, 0, 1); hooks.c = mix(mix(FOAM_DEEP, FOAM_LOW, a / .3), FOAM, (a - .25) / .4); return q.add(hooks)


# how many hooks on a clump, their sides, and rings between the points of their path
HOOKS = [(5, 5, 2), (4, 4, 1), (3, 3, 1), (0, 3, 1)]; SHARE = (1., .2, .6, 0, .8, .4, 1., 0, .6)      # wild clumps and plain ones in turn, so it never looks like a row of teeth
def hooks_of(lod, s): n, sides, k = HOOKS[lod]; return round(n * SHARE[s % 9]), sides, k


class Track:
    """A closed path in the Y-Z plane that foam clumps follow, with their size on the way. Points: (y, z, size, share of the time, turn in degrees if it isn't simply the way they go)."""
    def __init__(t, pts, closed=True):
        P = smooth([p[:3] for p in pts], 16, closed); w = np.array([p[3] for p in pts], float); w = w if closed else w[:-1]; u = np.concatenate([[0], np.cumsum(np.repeat(w / 16, 16))]); P = np.vstack([P, P[:1]]) if closed else P; t.u = u / u[-1]; t.P = P; t.closed = closed
        d = np.gradient(np.vstack([P[-3:-1], P, P[1:3]]) if closed else P, axis=0); d = d[2:-2] if closed else d; a = np.unwrap(np.arctan2(-d[:, 1], -d[:, 0])); t.a = a
        if len(pts[0]) > 4: g = [q[4] for q in pts] + ([pts[0][4] + 360] if closed else []); t.a = np.radians(np.interp(np.linspace(0, len(g) - 1, len(P)), range(len(g)), g))
        elif closed: k = round((a[-1] - a[0]) / tau); t.a = a + (np.linspace(0, 1, len(a)) * (k * tau - (a[-1] - a[0])))
    def __call__(t, u):
        u = u % 1; y, z, s = (float(np.interp(u, t.u, t.P[:, k])) for k in range(3)); return V((0, y, z)), float(np.interp(u, t.u, t.a)), max(.02, s)


# up the back, over the lip, a quick fall in front of the hollow face, a boil at the foot, and small again through the inside
ROLL = Track([(9.4, .2, .3, .7, -40), (7.2, 2.3, .62, .9, -45), (4.2, 4.9, .84, 1, -42), (.9, 6.9, .98, 1, -28), (-2.7, 7.5, 1.04, 1, -14), (-5.6, 6.5, .94, .75, 4), (-7.3, 4.0, .46, .38, 85), (-8.2, 1.1, .86, 1.2, 250), (-6.9, -.7, .72, .8, 285), (-3.5, -1.2, .3, .35, 300), (4, -1.0, .26, .4, 312)])
SLOTS = 9
CREST = Track([(9.6, 27.2, .1, .8, -45), (5.5, 30.6, .8, 1, -38), (0., 33.4, 1., 1, -26), (-6.4, 34.4, 1.05, 1, -14), (-12.4, 32.6, 1.08, 1, 0), (-16.4, 28.4, 1.02, .9, 14), (-17.9, 23.8, .84, .85, 26), (-18.4, 19.2, .48, .8, 40), (-18.7, 14.8, .02, .8, 55)], False)
CREST_SLOTS = 8; LIP = V((0, -15.0, 27.5))                     # the lip of the map's wave when it is 32 m high, measured from its foot-to-crest profile


def column_x(c): return (c - 1) * WIDE / COLS
def phase(c, k, slots): return (k + (0, .37, .71)[c]) / slots
def spin(a): return Quaternion(X, a)


def rig_of(name, track, slots, extra=()):
    bones = {'root': ((0, 0, 0), None)}
    for c in range(COLS):
        for k in range(slots): p, _, _ = track(phase(c, k, slots)); bones['foam_%d_%d' % (c + 1, k + 1)] = (V((column_x(c), 0, 0)) + p, 'root')
    for n, p in extra: bones[n] = (p, 'root')
    return skeleton(name, bones)


def tumble(track, slots, more=None):
    rest = {(c, k): track(phase(c, k, slots)) for c in range(COLS) for k in range(slots)}
    def pose(f):
        t = f / LOOP; out = {}
        for (c, k), (p0, a0, _) in rest.items():
            u = phase(c, k, slots) + t; p, a, s = track(u); sway = .35 * sin(tau * u + c * 2.1 + k); out['foam_%d_%d' % (c + 1, k + 1)] = (p - p0 + X * sway, spin(a - a0), s)
        if more: more(t, out)
        return out
    return pose


def drip_edge(x): return 1.5 * abs(sin(pi * x / 8.)) ** .7 + .8 * sin(tau * x / WIDE)      # repeats every 24 m, so tiles meet


def strip(profile, xs, colour, sway=None):
    """A sheet of water across the tile. profile(x) -> points (y, z). Both sides get the same outline, so tiles meet. sway(y, z) bends all columns alike."""
    rows = [[V((x + (sway(y, z) if sway else 0), y, z)) for y, z in profile(x)] for x in xs]; s = loft(rows, False, False); s.c = np.array([colour(x, *q) for x in xs for q in profile(x)]); n = s.normals()
    if n[:, 2].mean() < 0: s.f = s.f[:, ::-1]
    return s


# white ribbons of water up the hollow face: where they start on a tile, how wide, how far up they reach
RIBBONS = [(.7, .5, .9), (2.6, 1.1, .62), (5.3, .35, 1.), (7.0, .8, .75), (9.6, 1.3, .55), (12.2, .4, .95), (14.0, .9, .7), (16.6, .35, .9), (18.2, 1.2, .6), (21.0, .6, 1.)]
FACE = [(-8.6, -5), (-8.9, -1.6), (-8.0, .3), (-5.2, 1.0), (-2.9, 2.3), (-1.9, 4.0), (-2.2, 5.7), (-3.7, 6.8), (-5.4, 6.7), (-6.0, 6.1), (-5.7, 7.0), (-3.6, 8.0), (-.4, 7.9), (3.2, 6.2), (6.6, 3.6), (10., 1.5), (13.4, .4), (15.6, -1.4), (16, -5)]


def core(detail):
    """The rolling water under the foam: a hollow face that glows where it is thin, and a long back."""
    base = smooth(FACE, (3, 2, 1, 1)[detail]); up = np.r_[0, np.cumsum(np.linalg.norm(np.diff(base, axis=0), axis=1))]; lip = up[int(np.argmin(base[:, 0] * .5 - base[:, 1] + 100 * (base[:, 1] < 5.9)))]; xs = [-WIDE / 2]
    if detail < 2:
        for a, w, _ in RIBBONS: xs += [a - 12, a - 12 + .12, a + w - 12.12, a + w - 12] if detail == 0 else [a - 12, a + w - 12]
        if detail == 0: xs += [2.3 + 2.2 - 12, 11.6 - 12, 15.8 - 12, 20.2 - 12, 23. - 12]
    else: xs += [-6, 0, 6] if detail == 2 else [0]
    xs = np.array(sorted(set(xs + [WIDE / 2]))); near = {tuple(q): u for q, u in zip(np.round(base, 5), up)}
    def prof(x): e = sin(tau * x / WIDE * 2 + .8); return [(y + (.30 * e if z > .3 else 0), z + (.22 * sin(tau * x / WIDE + y * .5) if z > .3 else 0)) for y, z in base]
    U = np.tile(up, len(xs)); it = iter(range(len(U)))
    def col(x, y, z):
        u = U[next(it)]; face = u < lip; t = np.clip(u / lip, 0, 1) if face else 1 - np.clip((u - lip) / (up[-1] - lip - 4), 0, 1)
        c = mix(mix('066a75', '12a594', t * 1.9), '7ff5d2', (t - .52) / .42) if face else mix('1a9d95', '58e2c4', t)
        for a, w, h in RIBBONS:
            if a - 12 + .05 < x < a + w - 12.05: q = (ease((h - t) / .12) if t > .12 else ease(t / .12)) if face else ease((t - (1 - h) - .1) / .2); c = mix(c, 'e6fff8', .85 * q)
        return c
    return strip(prof, xs, col, lambda y, z: .9 * sin(y * .33 + .4) + .12 * z)


def tongue(detail):
    """The thin water that runs ahead over the ground. Its edge goes deep, so bumps in the ground don't open a gap."""
    def prof(x): f = -12.2 - drip_edge(x); return [(f + .15, -3.), (f - .1, -.4), (f + .15, .22), (f + .9, .44), (f * .5 - 4.6, .6), (-8.2, .9)]
    return strip(prof, np.linspace(-WIDE / 2, WIDE / 2, (36, 20, 8)[detail] + 1), lambda x, y, z: mix(mix('2fc9b4', 'a5efe0', (-y - 9.5) / 3.5), 'f2fffb', max(0, sin(tau * x / 4.8 + y * .9)) ** 5 * .9))


def fringe(seed, faces, big=1.):
    """Small foam that runs along the edge of the tongue."""
    r = random.Random(seed); out = []
    for part in range(6):
        s = Shape(); x0 = -WIDE / 2 + part * WIDE / 6
        for i in range(8):
            x = x0 + (i + .5) * WIDE / 48; q = r.uniform(.42, .85) * big; y = -12.2 - drip_edge(x); s.add(ball((x, y + r.uniform(-.1, .35), q * .28), (q * 1.1, q, q * .85), 2))
            if i % 2: q *= .55; s.add(ball((x + r.uniform(-.4, .4), y - r.uniform(.5, 1.0), .12), (q, q, q * .8), 2))
            if i % 3 == 0: q = r.uniform(.3, .6); s.add(ball((x, y + r.uniform(1.4, 3.2), .5), (q * 1.5, q, q * .7), 2))
        out.append(froth_paint(sculpt(s, .1, max(24, faces // 6), 1, 1 if faces > 300 else 0), .8))
    return Shape().add(*out)


def drops(seed, n, spread, faces):
    r = random.Random(seed); s = Shape(); m = 2 if faces > 40 else 0
    for i in range(n): q = r.uniform(.16, .42); s.add(ball(V((r.uniform(-1, 1) * spread, r.uniform(-1.3, .9), r.uniform(-.5, 1.2))), (q, q * 1.1, q), m))
    s.paint('f2fffc'); return s


def pick(heaps, c, s):
    """Every column has the same heaps in another order, the middle one mirrored."""
    q = heaps[(s + 3 * c) % len(heaps)].copy(); return q.move(Matrix.Diagonal((-1, 1, 1, 1))) if c == 1 else q


RIDES = [('ride_1', V((-7.2, -2.0, 9.3))), ('ride_2', V((.6, -2.6, 9.2))), ('ride_3', V((7.6, -1.8, 9.4)))]; SPRAY = [('spray_%d' % (c + 1), V((column_x(c), -5.2, 7.4))) for c in range(COLS)]


def roll_more(t, out):
    for i, (n, _) in enumerate(RIDES): a = tau * (t * 2 + i / 3.); out[n] = (V((.35 * sin(a * .5 if 0 else a + 1), .55 * cos(a), .55 * sin(a))), Quaternion(X, .16 * sin(a + .9)) @ Quaternion(Y, .13 * sin(a + 2.2 + i)), 1.)
    for i, (n, _) in enumerate(SPRAY):       # drops hop off the top and fall ahead
        q = (t * 3 + i / 3.) % 1; h = q * 1.0; out[n] = (V((0, -7.0 * h, 6.4 * h - 10.5 * h * h)), Quaternion(X, h * 1.4), .05 + .95 * sin(pi * min(1, h * 1.05)) ** .6 if 0 < h < .95 else .05)


def roll_rig(): return rig_of('FoamRoll_Rig', ROLL, SLOTS, RIDES + SPRAY)


def roll(variant, lod=0):
    k = LOD[lod]; p = Piece('Foam Roll %d' % variant); f, w = foam_mat(), water_mat(); heaps = [clump(variant * 1000 + s, 2.3, int(440 * k), hooks_of(lod, s), 5.2, 1.15) for s in range(SLOTS)]
    p.add(core(lod), w)
    if lod < 3: p.add(tongue(lod), w)
    if lod < 3: p.add(fringe(variant * 31, int(1500 * k)), f)
    for c in range(COLS):
        for s in range(SLOTS):
            q = pick(heaps, c, s); u = phase(c, s, SLOTS); at, a, _ = ROLL(u); q.move(Matrix.Translation(V((column_x(c), 0, 0)) + at) @ Matrix.Rotation(a, 4, 'X')); p.add(q, f, 'foam_%d_%d' % (c + 1, s + 1))
        if lod < 2: q = drops(variant * 7 + c, (7, 5)[lod], 3.6, (80, 20)[lod]); q.move(SPRAY[c][1]); p.add(q, f, 'spray_%d' % (c + 1))
    return p


def crest_rig(): return rig_of('FoamCrest_Rig', CREST, CREST_SLOTS)


def crest(variant, lod=0):
    k = LOD[lod]; p = Piece('Foam Crest %d' % variant); f = foam_mat(); heaps = [clump(variant * 5000 + s, 2.9, int(560 * k), hooks_of(lod, s), 5.2, 1.3) for s in range(CREST_SLOTS)]
    for c in range(COLS):
        for s in range(CREST_SLOTS):
            q = pick(heaps, c, s); at, a, _ = CREST(phase(c, s, CREST_SLOTS)); q.move(Matrix.Translation(V((column_x(c), 0, 0)) + at) @ Matrix.Rotation(a, 4, 'X')); p.add(q, f, 'foam_%d_%d' % (c + 1, s + 1))
    return p


# ---------------------------------------------------------------- the carpet of foam that stays on the water behind the roll
def lace(kind, lod=0):
    """Webs of bubbles on a tile of 24 x 24 m that repeats both ways. The edges lie on the water, the middle is puffed up."""
    N = (44, 28, 17, 9)[lod]; r = np.random.default_rng(5); G = 7; cell = WIDE / G; seed = (np.stack(np.meshgrid(np.arange(G), np.arange(G), indexing='ij'), -1).reshape(-1, 2) + r.uniform(.08, .92, (G * G, 2))) * cell; weight = r.uniform(-.9, .9, G * G); iso = dict(Thick=1.55, Thin=.9)[kind]
    g = np.linspace(0, WIDE, N + 1); P = np.stack(np.meshgrid(g, g, indexing='ij'), -1).reshape(-1, 2); w = P + .7 * np.c_[np.sin(tau * P[:, 1] / WIDE * 2), np.sin(tau * P[:, 0] / WIDE * 3 + 1)]; d = (w[:, None] - seed[None] + WIDE * 1.5) % WIDE - WIDE / 2; D = np.sort(np.hypot(*np.moveaxis(d, -1, 0)) + weight, 1); F = iso - (D[:, 1] - D[:, 0]) + (.35 if kind == 'Thick' else .16) * np.sin(tau * P[:, 0] / WIDE * 2 + 1) * np.sin(tau * P[:, 1] / WIDE)
    v = []; f = []; known = {}; h = dict(Thick=.42, Thin=.2)[kind]
    def point(i):
        if ('p', i) not in known: known['p', i] = len(v); q = min(1, F[i] / iso); v.append((P[i][0], P[i][1], h * (1 - (1 - q) ** 2) + .03))
        return known['p', i]
    def edge(i, j):
        k = ('e', min(i, j), max(i, j))
        if k not in known: t = F[i] / (F[i] - F[j]); known[k] = len(v); q = P[i] + (P[j] - P[i]) * t; v.append((q[0], q[1], 0.))
        return known[k]
    for a in range(N):
        for b in range(N):
            i = a * (N + 1) + b; quad = (i, i + N + 1, i + N + 2, i + 1)
            for tri in ((quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])) if (a + b) % 2 else ((quad[0], quad[1], quad[3]), (quad[1], quad[2], quad[3])):
                out = []
                for q in range(3):
                    i0, i1 = tri[q], tri[(q + 1) % 3]
                    if F[i0] > 0: out.append(point(i0))
                    if (F[i0] > 0) != (F[i1] > 0): out.append(edge(i0, i1))
                f += [(out[0], out[k], out[k + 1]) for k in range(1, len(out) - 1)]
    s = Shape(np.array(v) - (WIDE / 2, WIDE / 2, 0), f); s.c = mix('8fdcd4', FOAM, s.v[:, 2] / h * 1.5); return s


def trail(kind, lod=0): return Piece('Foam Trail ' + kind).add(lace(kind, lod), foam_mat())


# ---------------------------------------------------------------- foam that crashes over the camera, to hide the cut
CURTAIN = dict(cols=7, rows=4, last=48, full=(10, 28)); HALF = (9.2, 4.6)
def curtain_place(c, k): return V(((c - 3 + (.5 if k % 2 else 0) - .25) * 2.75, 3.9 + .5 * ((c + k) % 2), (k - 1.5) * 2.5))
def curtain_rig(): return skeleton('FoamCurtain_Rig', {'root': ((0, 0, 0), None), 'sheet': ((0, 5.6, 0), 'root'), **{'foam_%d_%d' % (c + 1, k + 1): (curtain_place(c, k), 'root') for c in range(7) for k in range(4)}})


def curtain():
    p = Piece('Foam Curtain'); r = random.Random(4); X_ = np.linspace(-1, 1, 41) * (HALF[0] + 1.6); Z_ = np.linspace(-1, 1, 25) * (HALF[1] + 1.4); B = [(r.uniform(-11, 11), r.uniform(-6, 6), r.uniform(1., 2.2)) for _ in range(90)]
    deep = lambda x, z: max((max(0, q * q - (x - a) ** 2 - (z - b) ** 2) ** .5 for a, b, q in B), default=0)
    s = loft([[V((x, 6.3 - .75 * deep(x, z), z)) for z in Z_] for x in X_], False, False); s.f = s.f if s.normals()[:, 1].mean() < 0 else s.f[:, ::-1]; p.add(froth_paint(s, 1.6), foam_mat(), 'sheet')
    for c in range(7):
        for k in range(4): q = clump(9000 + c * 10 + k, 1.45, 300, (3, 7, 2), 1.75, 1.2); q.move(Matrix.Translation(curtain_place(c, k)) @ Matrix.Rotation(radians(38), 4, 'X') @ Matrix.Rotation(r.uniform(-.5, .5), 4, 'Y')); p.add(q, foam_mat(), 'foam_%d_%d' % (c + 1, k + 1))
    return p


def curtain_pose(f):
    a, b = CURTAIN['full']; f += 1; out = {}
    def fall(f, lag):
        """Above the picture, crashing in, holding, running off below."""
        u = (f - lag - 1) / (a - 2); w = (f - b - 1 - lag) / (CURTAIN['last'] - b - 7)
        return 12.5 * (1 - min(1, max(0, u))) ** 1.6 - .035 * max(0, min(f, b) - a) - 13.5 * min(1, max(0, w)) ** 1.7
    out['sheet'] = (V((0, 0, fall(f, 1.))), Quaternion(), 1.)
    for c in range(7):
        for k in range(4):
            lag = -1.2 + ((c * 3 + k * 2) % 5) * .45; z = fall(f, lag if f < 20 else lag * 2.4); t = tau * (c * .37 + k * .21); out['foam_%d_%d' % (c + 1, k + 1)] = (V((.25 * sin(f * .22 + t), -.12 * abs(z) * 0, z)), Quaternion(X, .02 * z + .12 * sin(f * .2 + t)) @ Quaternion(Y, .1 * sin(f * .17 + t)), 1 + .06 * sin(f * .3 + t))
    return out
