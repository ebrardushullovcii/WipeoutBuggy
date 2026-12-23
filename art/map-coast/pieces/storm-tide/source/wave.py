"""The big wave that sixteen surfers ride onto the island, and the popcorn the Big Cheese drops.

It travels to -Y at 12 m/s. 0 is on the calm sea, under the crest. The front is a ramp for a car, without any overhang, and the back is a soft hill."""
from cheese import corn
from kit import *

WIDE, HIGH, FRONT, BACK = 36., 4.5, 6.2, 14.5
SHARE = {0: 1., 1: .42, 2: .15, 3: .06}; LOOP = 48; BREAK = 40
DEEP, SEA, LIGHT, GLOW, FOAM_ = '0b6f86', '17a7b0', '4fdccb', 'b4fff0', 'ffffff'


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


HOOKS = [(2, 5, 1), (2, 4, 1), (1, 3, 1), (0, 3, 1)]


def tall(x):
    """How high the crest is along the wave: level where cars and surfers are, soft at both ends."""
    e = min(1, max(0, (WIDE / 2 - abs(x)) / 9.5)); return HIGH * ease(e) * (1 + .035 * sin(x * .9 + 1) + .03 * sin(x * 2.1))


def crest_y(x): return .45 * sin(x * .42 + .6) + 2.6 * (abs(x) / (WIDE / 2)) ** 3        # the ends hang back a little


def height(x, u):
    """u from -1, the foot in front, over 0, the crest, to 1, the end of the back."""
    a = abs(u); return tall(x) * ((1 - a) ** 1.12 * .82 + .18 * (cos(pi * a) + 1) / 2 if u < 0 else (cos(pi * a ** .86) + 1) / 2)


def reach(x, u): return (u * FRONT if u < 0 else u * BACK) * (.30 + .70 * math.sqrt(max(0, 1 - (abs(x) / (WIDE / 2)) ** 5)))      # round ends, like a hill
def place(x, u): return V((x, crest_y(x) + reach(x, u), height(x, u)))


def water(lod):
    n = (30, 18, 10, 6)[lod]; X_ = [-WIDE / 2 + WIDE * i / n for i in range(n + 1)]; U = ([-1.06, -1, -.86, -.7, -.53, -.36, -.2, -.08, .04, .18, .36, .56, .78, 1, 1.05], [-1.05, -.94, -.68, -.4, -.15, .08, .35, .7, 1, 1.05], [-1.05, -.6, -.2, .1, .5, 1.05], [-1.05, 0, 1.05])[lod]
    deep = lambda x, u: V((x, crest_y(x) + reach(x, u), -.9)) if abs(u) > 1.01 else place(x, u); s = loft([[deep(x, u) for u in U] for x in X_], False, False); s.f = s.f if s.normals()[:, 2].mean() > 0 else s.f[:, ::-1]; C = []
    for x in X_:
        for u in U: t = height(x, max(-1, min(1, u))) / HIGH; w = .06 * sin(x * 1.7 + u * 9); C.append(mix(mix(mix(DEEP, SEA, t * 2.2), LIGHT, (t - .35 + w) / .4), GLOW, (t - .74 + w) / .3) if u < 0 else mix(mix(DEEP, SEA, t * 1.6), LIGHT, (t - .5 + w) / .7))
    s.c = np.array(C); return s


# white tongues of foam that hang from the crest: middle, half width, how far down, how they lean. The first ones are in front
TONGUES = [(-13.4, .8, .55, .5), (-10.9, 1.1, .92, -.6), (-8.0, .7, .62, .4), (-5.6, 1.0, .80, .9), (-2.9, .7, .98, -.5), (-.3, 1.1, .60, .4), (2.6, .8, .90, .8), (5.0, .7, .55, -.4), (7.6, 1.1, .96, .5), (10.4, .8, .66, -.7), (12.9, .7, .8, .5)]
BEHIND = [(-12, 1.2, .5, .8), (-7.5, .9, .75, -.7), (-3, 1.3, .55, .6), (1.8, .9, .8, .9), (6, 1.2, .5, -.8), (10.8, 1., .7, .6)]
def tongues(lod):
    s = Shape(); m = (8, 5, 3)[lod]
    for side, T in ((-1, TONGUES), (1, BEHIND)):
        for i, (x, w, far, lean) in enumerate(T):
            rows = []
            for k in range(m + 1): t = k / m; u = side * far * t; q = w * float(np.interp(t, (0, .2, .45, .65, .84, .95, 1), (1.05, .80, .50, .42, .46, .30, .05))); mid = x + lean * t * t * 1.6 + .22 * sin(t * 7 + i); rows.append([place(mid + d * q, u) + V((0, -.02, h)) for d, h in ((-1, .02), (0, .13), (1, .02))])
            g = loft(rows, False, False); g.f = g.f if g.normals()[:, 2].mean() > 0 else g.f[:, ::-1]; g.c = mix(FOAM_, 'c9fff4', np.repeat(np.linspace(0, 1, m + 1), 3) * .8); s.add(g)
    return s


# ---------------------------------------------------------------- foam that tumbles over the crest
COLS, SLOTS = 9, 2
def column(c): return (c - (COLS - 1) / 2) * 3.45
def lane(c, u):
    """Where a clump is on its way: up behind the crest, over it, and down the front. Its size too."""
    x = column(c); h = tall(x) / HIGH; v = -.30 * u + .17 * (1 - u); p = place(x, v) + V((0, 0, .18 * h)); return p, -34 + 60 * u, max(.02, (.35 + .65 * h) * min(1, sin(pi * min(1, u * .94 + .06)) ** .55 * 1.05))
def phase(c, k): return (k + (0, .37, .19)[c % 3]) / SLOTS


SEATS = [('seat_%02d' % (i + 1), (-14 + 28 * (i % 8 + .5) / 8 + (.9 if i > 7 else -.9), -.36 if i < 8 else -.66)) for i in range(16)]      # eight high on the wave, eight lower and between them
def slope(x, u): a, b = place(x, u - .04), place(x, u + .04); return math.atan2(b.z - a.z, b.y - a.y)


def wave_rig():
    B = {'root': ((0, 0, 0), None), 'water': ((0, 0, 0), 'root'), 'edge': ((0, -FRONT, 0), 'root')}
    for c in range(COLS):
        for k in range(SLOTS): B['foam_%d_%d' % (c + 1, k + 1)] = (lane(c, phase(c, k))[0], 'root')
    for n, (x, u) in SEATS: B[n] = (place(x, u), 'root')
    for i in range(3): B['spray_%d' % (i + 1)] = (place((i - 1) * 10, 0) + V((0, 0, .6)), 'root')
    return skeleton('StormWave_Rig', B)


def fringe(lod):
    """Foam along the foot of the ramp. It is flat, so a car doesn't feel it."""
    r = random.Random(8); s = Shape(); n = (44, 26, 12)[lod]
    for i in range(n): x = -WIDE / 2 + 1.5 + (WIDE - 3) * (i + .5) / n; q = r.uniform(.5, .95) * (44 / n) ** .5; s.add(ball(place(x, -1) + V((r.uniform(-.2, .2), r.uniform(-.7, .3), .02)), (q * 1.2, q, q * .42), 2 if lod == 0 else 1))
    return froth_paint(sculpt(s, .12 if lod == 0 else .18, (700, 300, 120)[lod], 1, 1 if lod == 0 else 0), .8)


def storm_wave(lod=0):
    p = Piece('Storm Wave'); f, w = foam_mat(), water_mat(); p.add(water(lod), w, 'water'); lod < 3 and p.add(tongues(lod), f, 'water'); r = random.Random(3)
    if lod < 3: p.add(fringe(lod), f, 'edge')
    heaps = [clump(700 + s, 1.12, int(230 * SHARE[lod]) + (12 if lod < 3 else 0), HOOKS[lod], 2.1, 1.05) for s in range(5)] if lod < 3 else [ball((0, 0, 0), (2.3, 1., .8), 0).paint(FOAM_)] * 5
    for c in range(COLS):
        for k in range(SLOTS):
            q = heaps[(k * 2 + c * 3) % 5].copy()
            if c % 2: q.move(Matrix.Diagonal((-1, 1, 1, 1)))
            at, a, _ = lane(c, phase(c, k)); p.add(q.move(Matrix.Translation(at) @ Matrix.Rotation(radians(a), 4, 'X')), f, 'foam_%d_%d' % (c + 1, k + 1))
    if lod < 2:
        for i in range(3):
            s = Shape()
            for _ in range((8, 5)[lod]): q = r.uniform(.12, .3); s.add(ball(place((i - 1) * 10, 0) + V((r.uniform(-4.5, 4.5), r.uniform(-.8, .5), r.uniform(.3, 1.1))), q, 1 if lod == 0 else 0))
            p.add(s.paint('f2fffc'), f, 'spray_%d' % (i + 1))
    return p


def solid():
    """What cars drive on: the same hill without any foam."""
    U = [-1.0, -.8, -.6, -.4, -.2, 0, .12, .3, .5, .75, 1.]; s = loft([[place(x, u) for u in U] for x in np.linspace(-WIDE / 2, WIDE / 2, 13)], False, False); s.f = s.f if s.normals()[:, 2].mean() > 0 else s.f[:, ::-1]; return Piece('Storm Wave Solid').add(s.paint('ff4fd8'), water_mat())


def run(f, fade=1., more=None):
    t = f / LOOP; out = {}
    for c in range(COLS):
        for k in range(SLOTS):
            u0 = phase(c, k); p0, a0, _ = lane(c, u0 % 1); p, a, s = lane(c, (u0 + t) % 1); p0 = lane(c, u0)[0]; out['foam_%d_%d' % (c + 1, k + 1)] = (p - p0, Quaternion(X, radians(a - lane(c, u0)[1])), s)
    for i, (n, (x, u)) in enumerate(SEATS): a = tau * (t * (1 if i % 2 else 2) + i * .37); out[n] = (V((.25 * sin(a + 1), .18 * cos(a), .16 * sin(a))), Quaternion(X, slope(x, u) * .55 + .08 * sin(a + .8)) @ Quaternion(Y, .11 * sin(a + 2)), 1.)
    for i in range(3): q = (t * 2 + i / 3) % 1; out['spray_%d' % (i + 1)] = (V((0, -4.2 * q, 3.2 * q - 6.0 * q * q)), Quaternion(X, q), max(.03, sin(pi * q) ** .6))
    b = tau * t; out['edge'] = (V((0, .35 * sin(b), 0)), Quaternion(), (1, 1 + .12 * sin(b + 1), 1)); return out


def crash(f):
    """The wave trips over the beach: it rears up, falls on its face and runs out as foam. The surfers fly at frame 9."""
    t = f / BREAK; out = run(min(f, 14)); up = 1 + .16 * sin(pi * min(1, f / 9)) if f < 9 else 1; fall = ease((f - 7) / 15); gone = ease((f - 22) / 17)
    out['water'] = (V((0, -5.5 * fall, -.6 * gone)), Quaternion(), (1, 1 + .35 * fall, max(.02, up * (1 - .93 * fall) * (1 - gone)))); out['edge'] = (V((0, -9.5 * fall, -.1 * gone)), Quaternion(), (1, 1 + 1.6 * fall, max(.03, 1 - gone)))
    for c in range(COLS):
        for k in range(SLOTS):
            n = 'foam_%d_%d' % (c + 1, k + 1); o, q, s = out[n]; u = (phase(c, k) + min(f, 14) / LOOP) % 1; p = lane(c, u)[0]; j = (c * 5 + k * 3) % 7 / 7; go = max(0, min(1, (f - 6 - 2 * j) / 16)); land = V((1.2 * sin(c * 2 + k), -9.5 - 6.5 * j - p.y, .35 - p.z)); hop = (2.6 + 2.4 * j) * 4 * go * (1 - go)
            out[n] = (o + land * go + V((0, -1.5 * gone, hop + (up - 1) * p.z)), Quaternion(X, radians(150 * go * (1 if k % 2 else 1.6))) @ q, max(.02, max(s, .75 * ease((f - 5) / 6)) * (1 + .55 * sin(pi * go)) * (1 - gone) ** .8))
    for i, (n, (x, u)) in enumerate(SEATS): o, q, s = out[n]; j = (i * 5) % 7 / 7; g = max(0, f - 8); out[n] = (o + V((sin(i * 2.4) * .06 * g, -.42 * g, min(6.5, (.62 + .2 * j) * g) - .0125 * g * g * (1.6 + .5 * j))) if g else o + V((0, 0, (up - 1) * place(x, u).z)), Quaternion(X, -.24 * g * (1 if i % 3 else -.8)) @ q, 1.)
    for i in range(3 if f > 8 else 0): g = (f - 8) / 26; out['spray_%d' % (i + 1)] = (V((0, -13 * g, 13 * g - 17 * g * g)), Quaternion(X, 2 * g), max(.02, 1.9 * sin(pi * min(1, g)) ** .5) if 0 < g < 1 else .02)
    return out


def wave_clips(rig): clip(rig, 'Wave_Run', LOOP, run, True); clip(rig, 'Wave_Break', BREAK, crash, False)


def popcorn(i, lod=0): return Piece('Giant Popcorn %d' % i).add(corn((41, 57, 63)[i - 1], .98, (620, 260, 90, 30)[lod]), toy_mat())
