"""The whirlpool. The water is made of rings, one bone each. In one loop every ring turns, shrinks and sinks to exactly where the ring
ten places further in began, so the water really runs into the drain, for ever, without a texture that moves.

s counts the way in: 0 is far out on the lake, 12 is below the drain, and the water needs one loop for each step. All heights are seen from the lake."""
import os
import random
from math import *

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, '..', '..', 'dam-burst', 'source')
exec(compile(open(KIT + '/kit.py', encoding='utf8').read(), 'kit.py', 'exec'))
LOOK.update({'Whirl water': (.17, .08, 0), 'Whirl foam': (.55, .10, 0), 'Whirl paint': (.36, 0, 0), 'Whirl hole': (1., 0, 0)})

_plain = material


def material(name):
    m = _plain(name); b = m.node_tree.nodes['Principled BSDF']
    if name == 'Whirl hole': b.inputs['Specular IOR Level'].default_value = 0
    if name == 'Whirl water': b.inputs['Specular IOR Level'].default_value = .28
    return m


ORIGIN = V((188, 238, 26.5))                 # the middle of the Plughole, at the height of the lake in the last ride
LOOP, EMPTY, TOYS = 70, 420, 630             # frames. Six loops empty the lake, nine carry the toys once round and down
ARMS, STEP, CELLS = 7, 10, 18                 # waves that turn round the drain, rings for each step of s, stripes between two waves


# ---- the shape
def table(values, blur=.55):
    x = np.linspace(0, len(values) - 1, (len(values) - 1) * 100 + 1); y = np.interp(x, range(len(values)), values); k = int(blur * 50)
    for _ in range(2): p = np.concatenate([2 * y[0] - y[k:0:-1], y, 2 * y[-1] - y[-2:-k - 2:-1]]); y = np.convolve(p, np.ones(2 * k + 1) / (2 * k + 1), 'valid')
    return lambda s: float(np.interp(s, x, y))


radius = table([66, 56, 47, 39.5, 33, 27.3, 22.2, 17.6, 13.4, 9.8, 6.8, 4.4, 2.6, 1.4])
level = table([-.75, -.68, -.38, .45, 1.9, 2.9, 2.5, 1.1, -.9, -3., -4.5, -5.2, -6.6, -8.])          # the middle between waves and gaps
swell = table([.30, .42, .72, 1.3, 2.1, 2.55, 1.9, 1.05, .7, .5, .4, .3, .25, .25])               # the waves go over the pink rim, the gaps leave it bare
turned = table(list(np.cumsum([0, .42, .55, .75, 1.0, 1.35, 1.6, 1.8, 2.0, 2.2, 2.4, 2.5, 2.5, 2.5])), .8)
OVER, DOWN = 5.4, 9.0                        # where the lake turns into the funnel, and the funnel into the black throat


def wave(x): x += .55 * sin(x); return 1.35 * ((1 + cos(x)) / 2) ** 1.6 - .35


def way_in(r):
    a, b = 0., 13.
    for _ in range(30): m = (a + b) / 2; a, b = (m, b) if radius(m) > r else (a, m)
    return a


def height(x, y, u):
    """Height of the water at a place, u loops after the start."""
    s = way_in(hypot(x, y)); phi = -atan2(y, x) - turned(s); return level(s) + swell(s) * wave(ARMS * phi + tau * (s - u))


def ridge(s): return -(-tau / ARMS * s + turned(s))                  # where the first wave stands at the start


# ---- the end: the lake is gone. Frame 1 is the start of the loop
def emptying(s, f):
    """Radius, height of the middle, size of the waves of a ring while the lake runs out. The water level starts to fall one second in."""
    r, z, a = radius(s), level(s), swell(s); t = (f - 1) / FPS
    if t <= 0: return r, z, a
    lake = -24.5 * max(0, t - 1) / 14; far = smooth(27, 48, r); z += max(lake, -7.2) * far * smooth(1, 2.2, t)
    pull = smooth(4.5, 9.2, t)                # the last of it climbs the hill and goes over the rim
    if r > 24: r = r + (24 + (r - 24) * .04 - r) * pull; z += (1.6 - z) * pull * smooth(24, 27, radius(s))
    a *= 1 - .75 * smooth(5, 9.5, t); low = smooth(8.2, 12.6, t); z += (-7.4 - .1 * s - z) * low; r *= 1 - .55 * low
    return r, z, a


# ---- the water
ZONES = {'lake': (0, OVER + .25), 'funnel': (OVER - 1.25, DOWN + .25), 'throat': (DOWN - 1.25, 11.5)}
PAINT = {  # colour, width, and how much of a dash it is: 0 runs through, 1 comes and goes
    'lake': [(JADE, 1.3, 0), (FOAM, .7, 1), ('0b7f80', 1.2, 0), (MINT, .8, 1), (JADE, 1.2, 0), (FOAM, .5, 1), ('087276', 1.4, 0), (PALE, .6, 1), (JADE, 1.3, 0), ('0b7f80', 1., 0), (FOAM, .8, 1), (MINT, .9, .5), (JADE, 1.2, 0), (PALE, .5, 1), ('087276', 1.3, 0), (FOAM, .6, 1), (JADE, 1.2, 0), (MINT, .6, 1)],
    'funnel': [('077078', 1.2, 0), (FOAM, .7, 1), (DEEP, 1.3, 0), (JADE, .9, .4), ('044f5d', 1.3, 0), (MINT, .6, 1), (DEEP, 1.2, 0), (FOAM, .6, 1), ('044f5d', 1.2, 0), (JADE, 1., .4), (DEEP, 1.2, 0), (PALE, .6, 1), ('077078', 1.1, 0), (MINT, .5, 1), (DEEP, 1.2, 0), (FOAM, .5, 1), ('044f5d', 1.2, 0), (JADE, .9, .4)],
    'throat': [('033947', 1.2, 0), (JADE, .5, 1), ('021f2b', 1.4, 0), ('044f5d', .9, .4), ('01141d', 1.4, 0), (MINT, .3, 1), ('033947', 1.1, 0), ('021f2b', 1.3, 0), (PALE, .3, 1), ('01141d', 1.4, 0), ('044f5d', .9, .4), ('021f2b', 1.2, 0), (JADE, .4, 1), ('033947', 1.1, 0), ('01141d', 1.4, 0), (MINT, .3, 1), ('021f2b', 1.3, 0), ('044f5d', .8, .4)]}


def dive(zone, s): return 3.2 * (max(0, s - (DOWN if zone == 'funnel' else OVER)) * (zone != 'throat') + max(0, (OVER if zone == 'funnel' else DOWN) - s) * (zone != 'lake'))


def ring_name(zone, i): return '%s_%02d' % (zone, i + 1)


def ring_bones(rig, clip):
    for zone, (a, b) in ZONES.items():
        for i in range(int((b - a) * STEP + 1e-6) + 1):
            s = a + i / STEP; r0, z0, w0 = radius(s), level(s) - dive(zone, s), swell(s)
            def move(f, s=s, zone=zone, r0=r0, w0=w0):
                u = (f - 1) / LOOP; q = s + (u if clip == 'loop' else u % 1)
                r, z, w = (radius(q), level(q), swell(q)) if clip == 'loop' else emptying(q, f); return V((0, 0, z - dive(zone, q))), Matrix.Rotation(turned(s) - turned(q), 3, 'Z'), (r / r0, r / r0, w / w0)
            rig.bone(ring_name(zone, i), (0, 0, z0), None, move)


def water(b):
    """Three nets. A line of points runs along the current, so the stripes stay smooth, and the stripes swell and end like brush strokes."""
    b.mat = 'Whirl water'; jump = (1, 2, 3)[LEVEL]; merge = (1, 2, 3)[LEVEL]; cells = CELLS // merge
    for z, (zone, (a, bb)) in enumerate(ZONES.items()):
        n = int((bb - a) * STEP + 1e-6) + 1; r = random.Random(40 + z); phase = [r.random() for _ in range(ARMS * CELLS)]; size = [r.uniform(.75, 1.3) for _ in range(ARMS * CELLS)]; beat = [r.choice((1, 1, 2)) for _ in range(ARMS * CELLS)]; paint = PAINT[zone] if merge == 1 else [max(PAINT[zone][i:i + merge], key=lambda p, n=i // merge: p[2] * (-1) ** n) for i in range(0, CELLS, merge)]
        index = list(range(0, n, jump)); index += [n - 1] * (index[-1] != n - 1); rows = []; weights = []
        for i in index:
            s = a + i / STEP; edge = []; g = cells // 3; row = []
            for q in range(ARMS * 3):             # every group of stripes keeps its place, so they swell without pushing the others around
                w = [size[k] * paint[k % cells][1] * (1 - paint[k % cells][2] * (.90 - 1.7 * ((1 + cos(tau * (beat[k] * s + phase[k]))) / 2) ** 2)) for k in range(q * g, (q + 1) * g)]; edge += [tau * (q + sum(w[:k]) / sum(w)) / (ARMS * 3) for k in range(g)]
            for phi in edge: q = -(phi + turned(s)); row.append(V((radius(s) * cos(q), radius(s) * sin(q), level(s) - dive(zone, s) + swell(s) * wave(ARMS * phi + tau * s))))
            rows.append(row); weights += [ring_name(zone, i)] * len(row)
        m = len(rows[0]); f = []; c = []
        for i in range(len(rows) - 1):
            for k in range(m): f.append((i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k)); c.append(paint[k % cells][0])
        b.add([p for q in rows for p in q], [q[::-1] for q in f] if up_side(rows) else f, c, True, [{w: 1.} for w in weights], False)


def up_side(rows): p, q, r = rows[0][0], rows[0][1], rows[1][0]; return (q - p).cross(r - p).z < 0


def foam(b):
    """Lumps that swim along. A lump and the one a step further in have the same shape, only smaller, so the loop closes."""
    b.mat = 'Whirl foam'; r = random.Random(9)
    for zone, count, big, lump in (('lake', 21, 1.05, 4), ('funnel', 15, .95, 4), ('throat', 7, .8, 2)):
        a, bb = ZONES[zone]; n = int((bb - a) * STEP + 1e-6) + 1
        for j in range(count // (1 + LEVEL)):
            first = r.randrange(STEP); phi = tau * (j + r.random()) / (count // (1 + LEVEL)); x = ARMS * phi + tau * (a + first / STEP); parts = [(r.uniform(-1.5, 1.5) * i / lump, r.uniform(-.5, .5), r.uniform(.35, 1.) * (1 - .1 * i)) for i in range(lump)]
            for i in range(first, n, STEP):
                s = a + i / STEP; k = radius(s) / 40 * big; q = -(phi + turned(s))
                if zone == 'lake' and s < 1.2: continue        # below the lake anyway
                t = V((sin(q), -cos(q), 0)); o = V((cos(q), sin(q), 0)); base = V((radius(s) * cos(q), radius(s) * sin(q), level(s) - dive(zone, s) + swell(s) * wave(x))); b.bone = ring_name(zone, i); h = swell(s) / (1.7 if zone == 'lake' else 1.1)
                for x_, y_, z_ in parts[:lump - LEVEL]: b.ball(base + t * x_ * k * 2.3 + o * y_ * k * 2.2, (z_ * k * 1.5, z_ * k * 1.5, z_ * .62 * h), None, *((9, 6) if zone == 'lake' else (7, 4)), Matrix.Rotation(q, 3, 'Z'))
    b.bone = 'root'


def crests(b, rig, clip):
    """Seven breaking waves on top of the rim, all alike. One bone turns them by one place in every loop."""
    def move(f):
        u = (f - 1) / LOOP; t = (f - 1) / FPS; k = 1. if clip == 'loop' else 1 - smooth(4.8, 8.4, t); return (V((0, 0, -2.5 * (1 - k))), Matrix.Rotation(-tau / ARMS * (u if clip == 'loop' else u % 1), 3, 'Z'), (1 - .12 * (1 - k), 1 - .12 * (1 - k), max(.001, k)))
    rig.bone('crests', (0, 0, 0), None, move); b.bone = 'crests'; n = along(20); lo, hi = 3.2, 5.8
    out = [(-1.05, -.42), (-.62, -.02), (-.24, .42), (.10, .80), (.52, 1.02), (.98, 1.0), (1.34, .74), (1.46, .40)]; back = [(1.26, .44), (1.10, .66), (.82, .78), (.52, .66), (.32, .36), (.26, -.02), (.30, -.42)]; prof = out + back
    tint = [DEEP, JADE, MINT, JADE, PALE, MINT, FOAM, FOAM, PALE, MINT, JADE, DEEP, '044f5d', '044f5d', DEEP]
    for arm in range(ARMS):
        rows = []; edge = []; r = random.Random(5); face = Matrix.Rotation(tau * arm / ARMS, 3, 'Z')
        for i in range(n + 1):
            v = i / n; s = lo + (hi - lo) * v; q = ridge(s) + tau * arm / ARMS; at = lambda s_: V((radius(s_) * cos(ridge(s_) + tau * arm / ARMS), radius(s_) * sin(ridge(s_) + tau * arm / ARMS), 0)); t = (at(s + .05) - at(s - .05)).normalized(); fwd = t.cross(Z)
            if fwd.dot(V((sin(q), -cos(q), 0))) < 0: fwd = -fwd
            h = 3.4 * max(.02, sin(pi * v ** .85)) ** .75 * (1 + .10 * sin(9 * v)); p = at(s) + Z * (level(s) + swell(s) * .93); curl = .35 + .65 * sin(pi * v)
            rows.append([p + fwd * (x * h * (curl if x > .1 else 1) + .2) + Z * (y * h) for x, y in prof]); edge.append((p + fwd * (1.40 * h * curl + .2) + Z * h * .42, h, fwd))
        b.mat = 'Whirl water'; b.grid(rows, lambda i, j: tint[j], True, True, True)
        b.mat = 'Whirl foam'; some = [e for e in edge if e[1] > .55]; b.tube([p + Z * h * .06 for p, h, _ in some], [h * r.uniform(.11, .19) for _, h, _ in some], FOAM, 7, True, .8, round_ends=True)
        for i, (p, h, fwd) in enumerate(edge):
            if h < .9 or (LEVEL and i % 2): continue
            for _ in range(1 if LEVEL else r.choice((1, 1, 2))): b.ball(p + fwd * h * r.uniform(-.02, .12) + Z * h * r.uniform(-.02, .16), h * r.uniform(.12, .25), None, 8, 5, face)
            if r.random() < .6 and LEVEL < 2:                 # claws of foam that reach down
                k = h * r.uniform(.25, .75); w = h * r.uniform(.08, .15); b.tube([p, p + fwd * k * .38 - Z * k * .45, p + fwd * k * .30 - Z * k * 1.05], [w, w * .8, w * .25], FOAM, 6, round_ends=True)
            if r.random() < .5: b.ball(p + fwd * h * r.uniform(.35, 1.) + Z * h * r.uniform(-.3, .8), h * r.uniform(.04, .10), None, 7, 4, face)
    b.bone = 'root'


def collar(b, rig, clip, name, s, count, places, seed):
    """A ring of foam that hides where two kinds of water meet. It turns by whole places, so it loops."""
    z = level(s); r = random.Random(seed); lumps = [[(r.uniform(-.6, .6), r.uniform(-.13, .13), r.uniform(.35, 1.15)) for _ in range(3)] for _ in range(places)]
    def move(f):
        u = (f - 1) / LOOP; t = (f - 1) / FPS; q, y, _ = (radius(s), z, 0) if clip == 'loop' else emptying(s, f); k = q / radius(s) * (1 if clip == 'loop' else max(.001, 1 - smooth(11.2, 12.8, t))); return (V((0, 0, y)), Matrix.Rotation(-tau * places / count * (u if clip == 'loop' else u % 1), 3, 'Z'), (k, k, k))
    rig.bone(name, (0, 0, z), None, move); b.bone = name; b.mat = 'Whirl foam'
    for i in range(count):
        for a, o, k in lumps[i % places][:3 - LEVEL]: q = tau * (i + a) / count; d = radius(s) * (1 + o); k *= radius(s) * 3.4 / count; b.ball((d * cos(q), d * sin(q), z + .1), (k, k, k * .5), None, 7, 4, Matrix.Rotation(q, 3, 'Z'))
    b.bone = 'root'


def hole(b, rig, clip):
    """Black, so the drain looks bottomless. And the last thing that comes out of it: a burp."""
    b.mat = 'Whirl hole'; n = 28; rig.bone('hole', (0, 0, -5.12), None, None if clip == 'loop' else lambda f: (V((0, 0, -5.12 - 1.6 * smooth(12.2, 13.2, (f - 1) / FPS))), Matrix.Identity(3), (1, 1, 1)))
    b.bone = 'hole'; q = [V((d * cos(tau * j / n), d * sin(tau * j / n), -5.12 - (4.6 - d) * .02)) for d in (4.7, 3.4) for j in range(n)] + [V((0, 0, -5.16))]
    b.add(q, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [(n + j, n + (j + 1) % n, 2 * n) for j in range(n)], ['01090e'] * n + ['000204'] * n, True, None, False)
    def rise(f):
        t = (f - 1) / FPS; k = keys([(12.5, .001), (13.25, 1), (13.5, 1.18), (13.56, .001)], t) if clip != 'loop' else .001; return (V((0, 0, -5.6 + 3.4 * smooth(12.5, 13.5, t) if clip != 'loop' else -7)), Matrix.Identity(3), (k * (1 + .08 * sin(t * 21)), k * (1 + .08 * sin(t * 21)), k * (1 - .08 * sin(t * 21))))
    rig.bone('burp', (0, 0, -7), None, rise); b.bone = 'burp'; b.mat = 'Whirl water'; b.ball((0, 0, -7), 2.5, 'a9e8ea', 18, 11); b.ball((-.9, -1.5, -5.5), (.5, .4, .5), 'ffffff', 8, 5)
    b.mat = 'Whirl foam'; r = random.Random(3)
    for i in range(12):
        d = V((cos(tau * i / 12 + .2), sin(tau * i / 12 + .2), r.uniform(.8, 1.7))) * r.uniform(5, 7)
        def drop(f, d=d): t = (f - 1) / FPS - 13.5; return (V((0, 0, -7)), Matrix.Identity(3), .001) if clip == 'loop' or t <= 0 else (V((d.x * t, d.y * t, -2.2 + d.z * t - 14 * t * t)), Matrix.Identity(3), max(.001, 1 - 1.4 * max(0, t - .25)))
        rig.bone('spit_%02d' % (i + 1), (0, 0, -7), None, drop); b.bone = 'spit_%02d' % (i + 1); b.ball((0, 0, -7), r.uniform(.25, .5), None, 8, 5)
    b.bone = 'root'


def whirl(col, arm=None):
    """With a skeleton given, only the mesh is built: that is how the lighter versions share it."""
    rigs = {}; b = None
    for clip in ('loop', 'empty'):
        rig = Rig(); b = Mesh(); ring_bones(rig, clip); water(b); foam(b); crests(b, rig, clip); collar(b, rig, clip, 'collar', DOWN, 45, 9, 11); collar(b, rig, clip, 'lip', 10.85, 24, 6, 12); hole(b, rig, clip); rigs[clip] = rig
        if arm: break
    if arm: return b.make('PlugholeWhirl_LOD%d' % LEVEL, arm, col)
    first = rigs['loop']; arm = first.build('PlugholeWhirl_Rig', col); o = b.make('PlugholeWhirl_Mesh', arm, col); first.clip('Whirl_Loop', LOOP + 1); rigs['empty'].o = arm; rigs['empty'].clip('Whirl_Empty', EMPTY + 1); return arm, o
