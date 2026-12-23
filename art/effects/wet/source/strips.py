"""What each strip shows: shapes for every frame. Run make.py to draw them.

Frame functions get the variant and the time t from 0 to 1. `once` strips end empty, `loop` strips meet their own start.
Sizes are meters. The same numbers land in data/strips.csv, so the game and the pictures never disagree."""
import numpy as np
import blobs as B
from blobs import ball, rod, cube

PI2 = 2 * np.pi
V = lambda *a: np.array(a, float)


def seed(*k): return np.random.default_rng(list(k))
def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return float(t * t * (3 - 2 * t))
def fly(p, v, s, g=9.8): return p + v * s + V(0, 0, -.5 * g * s * s)
def spin(p, a, b):
    c, s = np.cos(a), np.sin(a); x, y, z = p; x, z = c * x + s * z, -s * x + c * z
    c, s = np.cos(b), np.sin(b); y, z = c * y + s * z, -s * y + c * z
    return V(x, y, z)


def finger(S, p, v, s, r, lag=(0, .22, .42, .62, .82, 1.), g=9.8, soft=.05, white=0., tip=1.25, rough=0., curl=1.7, apart=0.):
    """Water thrown from p: the front is as fast as v, the rest slower, so it stretches, leans out and then falls.
    apart: 0 is one piece, at 1 it has broken up into drops."""
    P = []
    for q in lag: w = v * (.12 + .88 * q); w[:2] = v[:2] * (.25 + .75 * q ** curl); P.append(fly(p, w, s, g))
    n = len(P) - 1; R = [r * (1.35 - .8 * i / n) for i in range(n + 1)]; R[-1] = r * .62 * tip
    for i in range(n):
        w = white + .3 * (i / n) ** 2
        if apart < .5: S.append(rod(P[i], R[i] * (1 - apart * .9 * (i % 2)), P[i + 1], R[i + 1] * (1 - apart * .9 * ((i + 1) % 2)), soft, w, rough))
        elif i % 2 == 0: S.append(ball(P[i], R[i] * .95, soft * .6, w, rough))
    if apart >= .5: S.append(ball(P[-1], R[-1], soft * .6, white + .3, rough))
    return P[-1]


# ---------------------------------------------------------------- water

def splash(k, t):
    """0: a crown. 1: a tall column with a skirt."""
    R = seed(1, k); S = []; T = .025 + .80 * t; gone = 1 - ease(.6, 1, t); apart = ease(.40, .95, t) * 1.15
    n = (12, 9)[k]
    for i in range(n * 2):
        big = i % 2 == 0
        a = (i + R.uniform(-.3, .3)) / n / 2 * PI2; out = V(np.cos(a), np.sin(a), 0)
        up = (R.uniform(4.2, 5.5) if big else R.uniform(2.7, 3.6)) * (1, .68)[k]
        v = out * R.uniform(1.5, 2.1) * (1, .95)[k] + V(0, 0, up)
        r = (.15 if big else .165) * gone ** .6 * (1 - .30 * t)
        finger(S, out * .40, v, T, r, white=R.choice([0., .1, .2]), soft=.06, apart=float(np.clip(apart + R.uniform(-.3, .3), 0, 1)) if t > .36 else 0.)
        if big:   # a white streak on the outside, and drops that fly ahead
            if t < .55: finger(S, out * .47, v * V(1.02, 1.02, .93), T, r * .42, white=.95, soft=.02, tip=.6)
            for d in range(2):
                q = fly(out * .40, v * (1.06 + .11 * d) + V(*R.normal(0, .22, 2), R.uniform(.05, .5)), T)
                if t > .13 + .1 * d: S.append(ball(q, R.uniform(.05, .1) * (1 - ease(.65, 1, t)), .03, .2))
    if k:
        for i in range(6):
            a = i / 6 * PI2; v = V(np.cos(a) * .5, np.sin(a) * .5, R.uniform(4.6, 6.3))
            finger(S, V(np.cos(a), np.sin(a), 0) * .13, v, T, .2 * gone ** .6, white=(0, .1, 0, .2, 0, .1)[i], soft=.09, apart=float(np.clip(apart + (i - 2.5) * .1, 0, 1)) if t > .36 else 0.)
            if t < .6: finger(S, V(np.cos(a + .5), np.sin(a + .5), 0) * .27, v * .93, T, .05, white=.95, soft=.02, tip=.6)
            q = fly(V(0, 0, 0), v * (1.04 + .02 * i) + V(*R.normal(0, .3, 2), 0), T)
            if t > .15: S.append(ball(q, R.uniform(.07, .12) * gone, .03, .3))
    # A foamy ring stays on the ground for a moment.
    for i in range(20):
        a = (i + R.uniform(-.3, .3)) / 20 * PI2; rr = .52 + 1.05 * ease(0, .9, t) + R.uniform(-.06, .06)
        S.append(ball(V(np.cos(a) * rr, np.sin(a) * rr, 0), R.uniform(.09, .19) * ease(0, .12, t) * (1 - ease(.5, .97, t)), .05, .85, .7))
    return S


def spray(k, t):
    """Never stops. 0: thrown to the right by a wheel. 1: up and towards you, behind a car that surfs."""
    R = seed(2, k); S = []; n = (120, 130)[k]
    for i in range(n):
        age = (t + i / n + R.uniform(0, .5 / n)) % 1.; T = age * .78; size = R.random()
        if k == 0: e = R.beta(2, 1.6); v = V(5.2 - 2.0 * e, R.uniform(-.8, .8), 1.3 + 4.4 * e) * R.uniform(.72, 1.05); p0 = V(R.uniform(-.1, .12), R.uniform(-.15, .15), .0)
        else: a = np.clip(R.normal(0, .2), -.4, .4); v = V(np.sin(a) * 4.6, R.uniform(-1.4, .2), np.cos(a) * R.uniform(3.6, 6.7)); p0 = V(R.uniform(-.34, .34), R.uniform(-.1, .1), 0)
        r = (.034 + .085 * size ** 3) * ease(-.02, .12, age) * (1 - ease(.5, 1, age)) ** .8 * (1.1 - .3 * age)
        long = .05 + .07 * R.random()
        S.append(rod(fly(p0, v, max(T - long, 0)), r * .5, fly(p0, v, T), r * 1.15, .045, R.choice([0., .15, .9], p=[.45, .25, .3])))
    for i in range(9):   # the thick foot
        a = t * PI2 + i * 2.4; x = i * .075 if k == 0 else (i - 4) * .085
        S.append(ball(V(x + .04 * np.sin(a), -.05, .05 + .05 * np.sin(a * 2 + i)), .13, .07, (.8, .1, .7, .1, .8, .1, .6, .1, .8)[i], .4))
    return S


def drops(k, t):
    S = []; a = t * PI2
    if k == 0:   # one round drop that wobbles
        w = .035 * np.sin(a); u = .035 * np.cos(a)
        for x, z in ((w, 0), (-w, 0), (0, u), (0, -u), (0, 0)): S.append(ball(V(x, 0, z), .125, .04))
    if k == 1:   # one that flies upwards, tail below
        for i in range(26): q = i / 25; S.append(ball(V(.02 * np.sin(a - 4 * q) * q, 0, .1 - .31 * q), .004 + .088 * (1 - q) ** .8, .006))
    if k == 2:   # two that hang together
        q = spin(V(.085, 0, 0), a, 0)
        S += [ball(-q * 1.05, .088, .035), ball(q * 1.2, .062 + .008 * np.sin(2 * a), .035), rod(-q, .034, q, .034, .03)]
    if k == 3:   # a handful
        R = seed(3)
        for i in range(8):
            p = R.uniform(-.155, .155, 3); p[1] = 0; b = R.uniform(0, PI2); S.append(ball(p + .018 * V(np.cos(a + b), 0, np.sin(a + b)), R.uniform(.022, .062), .02, .9 * (i % 3 == 0)))
    return S


def jet(k, t):
    """A piece of water jet. It repeats along its length and moves one whole length while the strip plays once."""
    R = seed(4); S = []; L = 4.; n = 11
    for i in range(n):
        ph, b = R.uniform(0, PI2, 2); u = (i - (n - 1) / 2) / ((n - 1) / 2); x0 = u * .27; m = 1 + i % 2; white = i % 3 == 1
        deep = -.16 * np.sqrt(1 - .8 * u * u) - (.115 if white else 0)
        at = lambda q: V(x0 + .03 * np.sin(PI2 * m * (q - t) + ph), deep, q * L)
        rad = lambda q: (.04 if white else .085) * (1 + .45 * np.sin(PI2 * (2 * q - 2 * t) + b))
        for q in (np.arange(-2, 17) + R.random()) / 16: S.append(rod(at(q), rad(q), at(q + .0625), rad(q + .0625), .002 if white else .012, .95 if white else 0.))
    for i in range(20):
        q = (R.random() + t) % 1; side = R.choice([-1, 1]) * R.uniform(.33, .44); r = R.uniform(.022, .05); w = .9 * (i % 3 == 0)
        for o in (-1, 0, 1): S.append(rod(V(side, 0, (q + o) * L - .09), r * .4, V(side * 1.02, 0, (q + o) * L + .07), r, .03, w))
    return S


# ---------------------------------------------------------------- flat on the ground, seen from above

def ring(k, t):
    R = seed(5); S = []
    for j, (late, wide, fat) in enumerate(((0, 1.62, .13), (.22, 1.05, .085))):
        u = (t - late) / (1 - late)
        if u <= 0: continue
        rr = wide * (.16 + .84 * u ** .6); n = 80; left = 1 - ease(.35, 1, u)
        c = R.uniform(0, PI2, 3)
        for i in range(n):
            a, b = i / n * PI2, (i + 1) / n * PI2
            f = lambda a: rr * (1 + .035 * np.sin(5 * a + c[0]) + .025 * np.sin(8 * a + c[1]))
            # It thins out and breaks into arcs.
            g = lambda a: fat * (1.1 - .35 * u) * np.clip(left * 1.5 - .5 * (.5 + .5 * np.sin(6 * a + c[2])) * ease(.2, .8, u) - .12 * ease(.3, 1, u), 0, 1)
            S.append(rod(V(np.cos(a) * f(a), np.sin(a) * f(a), 0), g(a), V(np.cos(b) * f(b), np.sin(b) * f(b), 0), g(b), .03, .42 + .4 * np.sin(7 * a + c[1]) * np.sin(2 * a + c[0]), .2))
    return S


def puddle(k, t):
    """Lands, lies there (frame 7 is the one to hold), then dries up from the edge."""
    R = seed(6, k); S = []; out = ease(-.1, .42, t) ** .8; dry = ease(.5, .94, t); a = 0.
    while a < PI2 - .25:
        l = R.uniform(.72, 1.3); q = V(np.cos(a), np.sin(a), 0); w = R.uniform(.15, .27); e = l * out * (1 - .5 * dry)
        S.append(rod(q * .35 * out, .42 * out * (1 - dry) ** .7, q * e, w * out * (1 - dry) ** .7, .07))
        if R.random() < .6: S.append(ball(q * (l + w + R.uniform(.12, .3)) * out + V(*R.normal(0, .05, 2), 0), R.uniform(.05, .11) * out * (1 - ease(.5, .9, t)), .02))
        a += R.uniform(.38, .75)
    for i in range(6): S.append(ball(V(*(R.normal(0, .35, 2) * out), .05), .55 * out * (1 - dry) ** .6, .12))
    return S


def lace(k, t):
    """A patch of foam on the water. Holes open until only crumbs are left."""
    R = seed(7); S = []; P = []
    while len(P) < 95:
        p = R.uniform(-1.4, 1.4, 2)
        if np.hypot(*p) < 1.38 + .16 * np.sin(3 * np.arctan2(p[1], p[0])) and all(np.hypot(*(p - q)) > .19 for q in P): P.append(p)
    holes = R.uniform(-1.1, 1.1, (9, 2)); wide = R.uniform(.3, .55, 9)
    for i, p in enumerate(P):
        far = min((np.hypot(*(p - q)) - w * ease(-.15, .7, t)) for q, w in zip(holes, wide))
        d = R.uniform(.35, 1); a = R.uniform(0, PI2)
        r = R.uniform(.15, .21) * ease(-.05, .12, t) * np.clip(.25 + far * 5, 0, 1) * (1 - ease(d - .3, d, t)) * (1 - .2 * t)
        q = p * (.78 + .3 * ease(0, .5, t)) + .03 * V(np.cos(a + 4 * t), np.sin(a + 4 * t))[:2]
        S.append(ball(V(*q, 0), r, .03, .5 + .45 * (i % 4 != 0), .9))
    return S


# ---------------------------------------------------------------- slush

def lump(S, p, r, turn, R, white=.25, ice=True):
    """Shaved ice: a ball of crumbs, with a cube or two frozen in."""
    S.append(ball(p, r * .8, r * .12, white * .4, .25))
    for i in range(9):
        z = 1 - 2 * (i + .5) / 9; a = i * 2.4; q = V(np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z)
        S.append(ball(p + spin(q, turn, turn * .6) * r * .72, r * R.uniform(.3, .46), r * .07, white + R.uniform(-.25, .45), .25))
    if ice: S.append(cube(p + spin(V(.55, -.5, .45), turn, turn * .6) * r * 1.15, r * .5, (turn, turn * .7, .4), r * .03, .35, 0))


def slush(k, t):
    """0: hits the ground and flies apart. 1: a fat, slow heap that slumps."""
    R = seed(8, k); S = []; T = .03 + .8 * t; end = 1 - ease(.68, 1, t)
    n = (15, 11)[k]
    for i in range(n):
        a = (i + R.uniform(-.3, .3)) / n * PI2 + .2; out = V(np.cos(a), np.sin(a), 0)
        v = out * R.uniform(1.0, 2.0) + V(0, 0, R.uniform(3.0, 4.7) if k == 0 else R.uniform(1.9, 3.1)); r = R.uniform(.13, .19) * end ** .6
        finger(S, out * .3, v * .82, T, r * .95, lag=(0, .35, .7, 1), soft=.035, white=R.choice([.0, .2, .9]), tip=1.1, rough=.25, apart=.49 * ease(.4, .8, t))
        q = fly(out * .3, v * 1.03, T)
        lump(S, q, r * 1.02, T * R.uniform(4, 9) + i, R, ice=i % 2 == 0)
    for i in range(9):
        out = V(*R.normal(0, .5, 2), 0); q = fly(out * .4, out * 2.4 + V(0, 0, R.uniform(3.4, 5.4)), T); f = T * R.uniform(5, 11)
        S.append(cube(q, R.uniform(.07, .115) * end ** .5 * ease(0, .1, t), (f, f * .7, i), .008, .4))
    heap = ease(0, .22, t) * end ** .7
    for i in range(26):
        a = i * 2.4; rr = np.sqrt(i / 26) * (.75 + .55 * ease(0, .8, t)); z = (.42, .62)[k] * (1 - (i / 26) ** 1.2) * (1 - .6 * ease(.2, .9, t))
        S.append(ball(V(np.cos(a) * rr, np.sin(a) * rr, z * heap), R.uniform(.17, .25) * heap, .022, R.choice([0, .2, .65], p=[.45, .3, .25]), .3))
    return S


def slush_bits(k, t):
    R = seed(9, k); S = []; a = t * PI2
    if k < 2: lump(S, V(0, 0, 0), (.15, .12)[k], a, R, ice=k == 0)
    if k == 1: lump(S, spin(V(.16, 0, .02), a, 0), .06, -a, R, ice=False)
    if k == 2: S.append(cube(V(0, 0, 0), .15, (a, .5, a), .012, .3)); S.append(cube(V(.03, .03, .02), .11, (a, .9, a + .6), .012, .5))
    if k == 3:
        for i in range(7):
            p = R.uniform(-.16, .16, 3); b = R.uniform(0, PI2); p = p + .015 * V(np.cos(a + b), 0, np.sin(a + b))
            S.append(cube(p, R.uniform(.035, .06), (a + b, b, a), .006, .35) if i % 2 else ball(p, R.uniform(.03, .055), .015, .6, .3))
    return S


# ---------------------------------------------------------------- foam and bubbles

def foam_heap(S, p, r, R, white=.62, n=7, turn=0.):
    S.append(ball(p, r, r * .1, white, 1))
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.4 + turn; q = V(np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z)
        S.append(ball(p + q * r * .74, r * R.uniform(.42, .62), r * .08, white + R.uniform(-.1, .2), 1))


def foam_pop(k, t):
    """0: a burst in all directions. 1: a heap that swells up and sinks."""
    R = seed(10, k); S = []; end = 1 - ease(.5, 1, t)
    for i in range((17, 15)[k]):
        a = i * 2.4; q = V(np.cos(a), np.sin(a), 0); f = np.sqrt((i + .5) / 17); d = R.uniform(.72, 1.)
        r = R.uniform(.19, .31) * ease(-.12, .25, t) * (1 - ease(d - .45, d, t)) ** .8
        if k == 0:
            go = 1 - np.exp(-3.6 * t); p = q * f * 1.25 * go + V(0, 0, .22 + (1.55 * (1 - f * .75) * R.uniform(.6, 1.15)) * go - .5 * t * t)
        else:
            p = q * f * (.55 + .4 * ease(0, .7, t)) + V(0, 0, .12 + 1.0 * (1 - f ** 1.5) * ease(-.1, .35, t) * (1 - .75 * ease(.4, 1, t)))
        foam_heap(S, p, r, R)
        if k == 0 and i % 2: S.append(ball(p + q * .3 * go + V(0, 0, .25 * go), .055 * (1 - ease(.3, .8, t)), .02, .8, .6))
    return S


def surf(k, t):
    """A rolling front of foam. Left and right edge fit together, and it never stops."""
    R = seed(11); S = []; W = 8.
    def put(x, make):
        for o in (-W, 0, W):
            if -1.3 < x + o < W + 1.3: make(x + o - W / 2)
    for i in range(20):   # the body behind, water below and foam on top
        x = i / 20 * W; h = 1.05 + .22 * np.sin(i * 1.9); u = PI2 * t + i * 2.1
        put(x, lambda x: S.append(ball(V(x, .55, h + .05 * np.sin(u)), .52, .06, .9, 1)))
        put(x, lambda x: S.append(ball(V(x, -.42, .08 + .04 * np.sin(u + 2)), .42, .08, .1, .3)))
        put(x, lambda x: S.append(ball(V(x, .1, .42 + .05 * np.sin(u + 1)), .5, .09, .2 if i % 3 else .6, .5)))
    for i in range(44):
        x = (i + R.uniform(-.4, .4)) / 44 * W; ph = R.random(); s = R.uniform(.75, 1.15); a = PI2 * ((t + ph) % 1)
        # Up the back, over the top and down in front.
        lift = .5 + .5 * np.cos(a); y, z = -.75 * np.sin(a) - .1, .28 + 1.55 * s * lift ** .9; r = s * (.24 + .17 * lift); c = R.uniform(.62, .95)
        put(x, lambda x: foam_heap(S, V(x, y, z), r, seed(12, i), c, 5, a))
    for i in range(30):
        x = i / 30 * W; u = (t + R.random()) % 1; h = R.uniform(.5, 1.1); r = R.uniform(.05, .11) * np.sin(np.pi * u) ** .5
        put(x, lambda x: S.append(ball(V(x, -.9 - .4 * u, 1.5 + 4 * h * u * (1 - u) - 1.2 * u), r, .02, .9, .7)))
        low = R.uniform(.12, .24) * (1 + .15 * np.sin(PI2 * t + i)); put(x, lambda x: S.append(ball(V(x, -.85 - .12 * np.sin(i * 1.7), .02), low, .05, .9, .9)))
    return S


def bubble_cell(w, h, meters, items):
    """Soap bubbles are nearly empty, so they are painted: a rim, a window of light, and colors that slide around."""
    n = w * B.SS; y, x = np.mgrid[0:n, 0:n]; m = meters / n; x = (x + .5) * m - meters / 2; y = meters / 2 - (y + .5) * m
    L, G, F, A = (np.zeros((n, n)) for _ in range(4)); sm = B._smooth; px = m
    for it in items:
        cx, cy, r, sx, sy, a, fade, hole = it
        u, v = (x - cx) / sx / r, (y - cy) / sy / r; d = np.hypot(u, v); e = 1.5 * px / r; q = np.arctan2(v, u)
        inside = 1 - sm(1 - e, 1 + e, d)
        if hole is not None: inside = inside * sm(hole[2] - .06, hole[2] + .06, np.hypot(u - hole[0], v - hole[1]) + .05 * np.sin(7 * q))
        rim = sm(.72, .97, d); line = sm(.86, .93, d)
        win = (1 - sm(.0, .03, np.abs(d - .68) - .085)) * sm(np.cos(.62), np.cos(.45), np.cos(q - 2.25))
        dot = 1 - sm(.07, .11, np.hypot(u - .50, v + .48)); low = (1 - sm(0, .03, np.abs(d - .78) - .04)) * sm(np.cos(.75), np.cos(.5), np.cos(q + .85))
        g = np.clip(win + dot + .75 * low + .35 * line * sm(-.25, .5, v), 0, 1)
        al = inside * np.clip(.10 + .45 * rim + .42 * line + g, 0, 1) * fade
        li = .45 + .4 * v * rim + .25 * rim; fi = .5 + .5 * np.sin(3 * q + 5 * d + a) * sm(.2, .8, d)
        k = al + A * (1 - al); kk = np.maximum(k, 1e-6)
        for M, new in ((L, li), (G, g), (F, fi)): M[:] = (new * al + M * A * (1 - al)) / kk
        A[:] = k
    o = np.stack([L * A, G * A, F * A, A], -1).reshape(h, B.SS, w, B.SS, 4).mean((1, 3)); o[..., :3] /= np.maximum(o[..., 3:], 1e-4)
    return np.clip(o, 0, 1).astype(np.float32)


def bubble(k, t):
    a = t * PI2; w = .055 * np.sin(a)
    if k == 0: return [(0, 0, .43, 1 + w, 1 - w, a, 1, None)]
    c = [(-.15, -.06, .25), (.19, .1, .17), (.12, -.24, .13), (-.05, .29, .11), (.35, -.12, .075)]
    return [(x + .012 * np.cos(a + i), y + .016 * np.sin(a + 1.7 * i), r, 1 + .05 * np.sin(a + i * 2), 1 - .05 * np.sin(a + i * 2), a + i, 1, None) for i, (x, y, r) in enumerate(c)]


def bubble_pop(k, t):
    """The skin tears open from one side. 0: only drops are left. 1: it leaves a ring of light."""
    f = t * 8; h = max(0, f - .6) * .55
    skin = [(0, 0, .40 * (1 + .05 * min(f, 2)), 1, 1, 0, 1, (-.7, .6, h) if h > 0 else None)] if h < 1.9 else []
    S = []; R = seed(13, k); u = np.clip((f - .8) / 6.4, 0, 1)
    if u > 0:
        for i in range(16):
            a = i / 16 * PI2 + R.uniform(-.15, .15); d = V(np.cos(a), 0, np.sin(a)); go = .39 + (.24 if k == 0 else .16) * (1 - (1 - u) ** 2) * R.uniform(.3, 1.); l = .07 * (1 - u)
            S.append(rod(d * (go - l) + V(0, 0, -.1 * u * u), .014 * (1 - u) ** .7, d * go + V(0, 0, -.1 * u * u), R.uniform(.03, .056) * (1 - u) ** .5 * ease(0, .1, u), .01, .8 * (i % 2)))
        if k == 1:
            for i in range(28):
                a, b = i / 28 * PI2, (i + 1) / 28 * PI2; r = .4 + .13 * u; w = .026 * (1 - u) ** .8
                S.append(rod(V(np.cos(a) * r, 0, np.sin(a) * r), w, V(np.cos(b) * r, 0, np.sin(b) * r), w, .01, .9))
    return skin, S


# ---------------------------------------------------------------- mud and sand

def mud(k, t):
    """0: kicked to the right by a wheel. 1: thrown up, for a car that lands or digs in."""
    R = seed(14, k); S = []; T = .03 + .72 * t; end = 1 - ease(.6, 1, t)
    for i in range((22, 24)[k]):
        if k == 0: v = V(R.uniform(1.6, 4.6), R.uniform(-.7, .7), R.uniform(1.6, 4.2)); p = V(R.uniform(-.1, .2), 0, 0)
        else: a = i / 24 * PI2; p = V(np.cos(a), np.sin(a), 0) * .35; v = p * R.uniform(3, 5.4) + V(0, 0, R.uniform(2.6, 4.7))
        late = R.uniform(0, .10) * (1 - k); s = T - late
        if s <= 0: continue
        r = R.uniform(.075, .15) * end ** .6
        if i % 3 == 0: finger(S, p, v, s, r * .85, lag=(0, .25, .5, .75, 1), soft=.045, tip=1.35, rough=.35, apart=ease(.35, .7, t))
        else:
            q = fly(p, v, s); f = s * R.uniform(6, 14)
            for j in range(4): S.append(ball(q + spin(V(*R.normal(0, .55, 3)), f, f * .5) * r, r * R.uniform(.45, .85), .03, .0, .5))
    for i in range(12):
        x = i / 12 * 1.0 if k == 0 else np.cos(i * 2.4) * .6; S.append(ball(V(x * ease(-.1, .4, t), (0 if k == 0 else np.sin(i * 2.4) * .5), 0), R.uniform(.05, .13) * ease(-.1, .1, t) * (1 - ease(.2, .65, t)), .05, 0, .4))
    return S


def cloud_cell(w, h, meters, foot, puffs, grains=None, middle=0.):
    """Soft, lit puffs over each other, from back to front: x, z, radius, how solid, softness. Then hard grains on top."""
    n, q = w * 2, h * 2; m = meters / n; y, x = np.mgrid[0:q, 0:n]; x = middle + (x + .5) * m - meters / 2; z = h / w * meters * (1 - foot) - (y + .5) * m
    L, G, D, A = (np.zeros((q, n)) for _ in range(4))
    for cx, cz, r, solid, soft, white in puffs:
        if r < m or solid <= .003: continue
        u, v = (x - cx) / r, (z - cz) / r; d = np.hypot(u, v); up = np.sqrt(np.clip(1 - d * d, 0, 1))
        al = (1 - B._smooth(1 - soft, 1, d)) * solid
        k = .5 + .5 * (-.42 * u + .6 * v + .5 * up); li = .16 + .52 * B._smooth(.2, .62, k) + .3 * B._smooth(.62, .98, k)
        o = al + A * (1 - al); oo = np.maximum(o, 1e-6)
        for M, new in ((L, li), (G, white * li), (D, up)): M[:] = (new * al + M * A * (1 - al)) / oo
        A[:] = o
    o = np.stack([L * A, G * A, D * A, A], -1).reshape(h, 2, w, 2, 4).mean((1, 3)); o[..., :3] /= np.maximum(o[..., 3:], 1e-4)
    if grains is not None:
        g = B.draw(grains, w, h, meters, foot, 14., middle); a = g[..., 3:]; al = a + o[..., 3:] * (1 - a)
        o[..., :3] = (g[..., :3] * a + o[..., :3] * o[..., 3:] * (1 - a)) / np.maximum(al, 1e-4); o[..., 3:] = al
    return np.clip(o, 0, 1).astype(np.float32)


def lumpy(P, cx, cz, r, solid, R, white, n=6, soft=.55):
    P.append((cx, cz, r, solid * .8, .75, white))
    for i in range(n): a = R.uniform(0, PI2); P.append((cx + np.cos(a) * r * .55, cz + np.sin(a) * r * .5, r * R.uniform(.38, .62), solid * .75, soft, white))


def sand(k, t):
    R = seed(15, k); P = []; S = []; T = .03 + .75 * t
    for i in range(13):
        d = R.uniform(.55, 1); go = 1 - np.exp(-3 * t); late = i / 13 * .25
        if k == 0: x, z = (.2 + 2.6 * R.uniform(.1, 1) * go), .12 + R.uniform(.1, 1.0) * go
        else: a = R.uniform(-1, 1); x, z = a * 1.35 * go, .12 + (1.15 - abs(a) * .8) * R.uniform(.4, 1) * go
        lumpy(P, x, z, R.uniform(.2, .34) * (.5 + 1.1 * go), .8 * ease(-.05 + late, .1 + late, t) * (1 - ease(d - .5, d, t)), R, .15)
    for i in range(46):
        if k == 0: v = V(R.uniform(1.4, 5.0), R.uniform(-.6, .6), R.uniform(1.5, 4.4)); p = V(0, 0, 0)
        else: a = R.uniform(0, PI2); p = V(np.cos(a), np.sin(a), 0) * .3; v = p * R.uniform(2, 6) + V(0, 0, R.uniform(2.4, 5))
        q = fly(p, v, T)
        if q[2] > 0: S.append(ball(q, R.uniform(.018, .042) * (1 - ease(.6, 1, t)), .008, .1, .8))
    return P, S


def mist(k, t):
    """0: a cloud of spray that rises and thins out. 1: a hiss to the right, out of a hole."""
    R = seed(16, k); P = []; S = []
    for i in range((15, 20)[k]):
        go = 1 - np.exp(-2.6 * t)
        if k == 0: a = R.uniform(-1, 1); d = R.uniform(.6, 1); P_ = (a * (.3 + .72 * go), .3 + (2.1 - abs(a) * 1.2) * R.uniform(.05, 1) * go, R.uniform(.3, .46) * (.55 + .8 * go)); s = ease(-.12, .16, t) * (1 - ease(d - .55, d, t))
        else:
            u = t * 1.5 - i / 20 * .55
            if u <= 0: continue
            u = min(u, 1.); f = 1 - (1 - u) ** 2; P_ = (.1 + 2.75 * f * R.uniform(.55, 1), .95 + R.uniform(-.42, .42) * f + .12 * f, .09 + .42 * f * R.uniform(.7, 1.1)); s = (1 - ease(.3, 1, u))
        lumpy(P, *P_, .55 * s, R, .75, 5, .8)
    for i in range(26):
        if k == 0: v = V(R.uniform(-1.4, 1.4), 0, R.uniform(1.5, 4.6)); q = fly(V(0, 0, .1), v, .03 + .75 * t); f = 1 - ease(.5, 1, t)
        else:
            u = np.clip(t * 1.7 - R.uniform(0, .6), 0, 1); q = V(.1 + 2.8 * u, 0, .95 + R.uniform(-.55, .55) * u - .5 * u * u); f = np.sin(np.pi * u) ** .5
        if q[2] > 0: S.append(ball(q, R.uniform(.014, .034) * f, .008, .7, .3))
    return P, S


# name: draw, looks, frames, columns x rows, cell, fps, loop, meters wide, foot (ground line, share of the height), side (where x = 0 is), pitch, kind
def row(fn, looks, frames, cols, rows, cell, fps, loop, meters, foot, middle=0., pitch=14., kind='blobs', blend='Masked', **k):
    return dict(fn=fn, looks=looks, frames=frames, cols=cols, rows=rows, cell=cell, fps=fps, loop=loop, meters=meters, foot=foot, middle=middle, pitch=pitch, kind=kind, blend=blend, **k)


STRIPS = {
    'Water_Splash':  row(splash, 2, 16, 8, 4, (256, 256), 20, False, 4.0, .17, tall=1.5),
    'Water_Spray':   row(spray, 2, 16, 8, 4, (256, 256), 24, True, 3.4, .10, middle=(1.38, 0.), tall=1.4),
    'Water_Drops':   row(drops, 4, 8, 8, 4, (128, 128), 16, True, .5, .5, pitch=0., tall=9., floor=-9.),
    'Water_Jet':     row(jet, 1, 8, 8, 1, (128, 512), 16, True, 1.0, 0., pitch=0., tall=99., floor=-9.),
    'Water_Ring':    row(ring, 1, 16, 4, 4, (256, 256), 20, False, 3.8, .5, pitch=90., tall=9., floor=-9.),
    'Water_Mist':    row(mist, 2, 16, 8, 4, (256, 256), 16, False, 3.6, .09, middle=(0., 1.55), kind='cloud', blend='Translucent'),
    'Puddle':        row(puddle, 2, 16, 8, 4, (256, 256), 20, False, 3.8, .5, pitch=90., tall=9., floor=-9., flat=2.2),
    'Slush_Splat':   row(slush, 2, 16, 8, 4, (256, 256), 20, False, 3.8, .17, tall=1.4),
    'Slush_Bits':    row(slush_bits, 4, 8, 8, 4, (128, 128), 12, True, .5, .5, pitch=10., tall=9., floor=-9.),
    'Foam_Pop':      row(foam_pop, 2, 16, 8, 4, (256, 256), 20, False, 3.6, .14, tall=1.8),
    'Foam_Front':    row(surf, 1, 16, 4, 4, (512, 256), 16, True, 8.0, .13, tall=2.6),
    'Foam_Patch':    row(lace, 1, 16, 4, 4, (256, 256), 8, False, 3.6, .5, pitch=90., tall=9., floor=-9.),
    'Bubble':        row(bubble, 2, 8, 8, 2, (128, 128), 10, True, 1.0, .5, kind='bubble', blend='Translucent'),
    'Bubble_Pop':    row(bubble_pop, 2, 8, 8, 2, (128, 128), 20, False, 1.4, .5, kind='pop', blend='Translucent'),
    'Mud_Kick':      row(mud, 2, 16, 8, 4, (256, 256), 22, False, 3.4, .12, middle=(1.34, 0.), tall=1.4),
    'Sand_Kick':     row(sand, 2, 16, 8, 4, (256, 256), 20, False, 3.2, .10, middle=(1.4, 0.), kind='cloud', blend='Translucent'),
}


def cell(name, look, f, scale=1.):
    s = STRIPS[name]; w, h = (max(8, int(v * scale)) for v in s['cell']); mid = s['middle']; mid = mid[look] if isinstance(mid, tuple) else mid
    t = f / s['frames'] if s['loop'] else (f + .5) / s['frames']; o = s['fn'](look, t); z = s['meters']
    if s['kind'] == 'bubble': return bubble_cell(w, h, z, o)
    if s['kind'] == 'cloud': return cloud_cell(w, h, z, s['foot'], o[0], o[1], mid)
    if s['kind'] == 'pop':
        a = bubble_cell(w, h, z, o[0]) if o[0] else np.zeros((h, w, 4), np.float32); b = B.draw(o[1], w, h, z, .5, 0., 0., 9., floor=-9.)
        k = b[..., 3:] + a[..., 3:] * (1 - b[..., 3:]); return np.concatenate([(b[..., :3] * b[..., 3:] + a[..., :3] * a[..., 3:] * (1 - b[..., 3:])) / np.maximum(k, 1e-4), k], -1)
    return B.draw(o, w, h, z, s['foot'], s['pitch'], mid, s['tall'], floor=s.get('floor', 0.), flat=s.get('flat', 1.))
