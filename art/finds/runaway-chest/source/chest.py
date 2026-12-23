"""The runaway chest: the normal loot box with two bare, hairy legs, what falls out of it, and the sand it digs itself into. Metres, Z up, front is -Y.

The box itself is the finished one from ../../../weapons-and-items, with its own paint, so nobody can tell the two apart while it sits.
moves.py has the clips, package.py puts everything together."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); FINDS = os.path.dirname(HOME)
sys.path[:0] = [HERE, os.path.join(FINDS, 'source')]; sys.dont_write_bytecode = True
import bpy
sys.path.append(os.path.join(sys.prefix, 'lib', 'python%d.%d' % sys.version_info[:2], 'site-packages', 'bpy', '5.3', 'python', 'lib', 'python3.13', 'site-packages'))      # openvdb, when Blender runs as a Python module
from base import *
import kit
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = kit.ROOT = os.path.dirname(HERE); kit.MAPS = os.path.join(HERE, 'maps')
COL.update(leg=('#f3b489', .55, 0, dict(wear=0, grain=.35, ao=.35, attr=True)), hair=('#4b2a18', .8, 0, dict(wear=0, ao=.2)), wool=('#fbf7ee', .9, 0, dict(wear=0, grain=.3, bump=.2, bump_scale=30)), plaster=('#ffc83a', .7, 0, dict(wear=0, grain=.4)), pad=('#fff4dc', .8, 0, dict(wear=0)), nail=('#ffd9c4', .3, 0, dict(wear=0)),
           heap=('#e8c48c', .95, 0, dict(wear=0, grain=.8, bump=.3, bump_scale=9)), bristle=('#f4feff', .7, 0, dict(wear=0)))

HIP, KNEE, ANKLE, SOLE = .04, -.54, -1.12, -1.24; LX = .34          # one leg in its rest pose, straight down under the box
BONES = {'body': ((0, 0, .05), None), 'lid': ((0, .46, .72), 'body'), 'shades': ((0, -.62, 1.08), 'lid'), 'brows': ((0, -.60, 1.36), 'lid'), 'eye.L': ((.29, -.36, 1.10), 'lid'), 'eye.R': ((-.29, -.36, 1.10), 'lid'),
         'tongue1': ((0, -.12, .70), 'body'), 'tongue2': ((0, -.50, .74), 'tongue1')}
for s, n in ((1, 'L'), (-1, 'R')): BONES.update({'thigh.' + n: ((s * LX, .02, HIP), 'body'), 'shin.' + n: ((s * LX, 0, KNEE), 'thigh.' + n), 'foot.' + n: ((s * LX, .03, ANKLE), 'shin.' + n)})
assert len(BONES) == 14


def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def leg_weights(co, n):
    """Soft at the knee and the ankle, so the leg bends like a leg."""
    y, z = co[:, 1], co[:, 2]; thigh = ease(KNEE - .10, KNEE + .10, z); foot = np.maximum(ease(-1.04, -1.14, z), np.where(z < -1.05, ease(-.03, -.09, y), 0)); shin = np.clip(1 - thigh - foot, 0, 1)
    return {'thigh.' + n: thigh, 'shin.' + n: shin, 'foot.' + n: foot}
def one(bone): return lambda co: {bone: np.ones(len(co))}


def skin(s, sock):
    x = s * LX; P = [('+', cone((x, .02, HIP + .02), (x, .0, -.50), .150, .108), 0), ('+', ell((x, -.02, KNEE), (.112, .110, .115)), .05), ('+', ell((x, -.095, KNEE + .01), (.070, .045, .072)), .03),
        ('+', cone((x, .0, -.58), (x, .03, -1.09), .096, .056), .04), ('+', ell((x, .058, -.75), (.098, .100, .18)), .06)]
    toes = []
    if sock: P += [('-', rbox((x, 0, -1.20), (.4, .6, .28), .01), 0)]; toes = [(x - s * .070, -.350, -1.183, .049, .078, .046)]
    else:
        P += [('+', ell((x + .054, .03, -1.105), (.030, .034, .032)), .03), ('+', ell((x - .054, .03, -1.10), (.030, .034, .032)), .03), ('+', ell((x, .080, -1.160), (.076, .085, .080)), .05), ('+', cone((x, .02, -1.11), (x, -.20, -1.175), .076, .066), .05), ('+', ell((x, -.21, -1.185), (.118, .105, .056)), .05)]
        toes = [(x - s * .072, -.345, -1.186, .050, .078, .047), (x + s * .008, -.348, -1.198, .034, .060, .036), (x + s * .050, -.328, -1.200, .031, .054, .034), (x + s * .086, -.300, -1.201, .029, .050, .032), (x + s * .116, -.265, -1.202, .026, .044, .030)]
        P += [('+', ell(t[:3], t[3:]), .014) for t in toes] + [('-', rbox((x, 0, SOLE - .2), (.5, .8, .2), .01), 0)]
    o = solid('skin', P, 760 if not sock else 420, M('leg'), .0115, .05); obs = [o]
    if sock: obs.append(solid('toe', [('+', ell(toes[0][:3], toes[0][3:]), 0), ('+', cone((x - s * .06, -.22, -1.18), toes[0][:3], .035, .042), .02)], 90, M('leg'), .008, .03))
    for o in obs: redden(o, x, toes)
    return obs, toes
def redden(o, x, toes):
    """Sunburn on the knees, a little pink on toes, heels and calves."""
    me = o.data; co = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); c = np.ones((len(co), 4), F)
    def add(at, r, col, k): d = np.linalg.norm((co - np.array(at)) / np.array(r), axis=1); w = (1 - ease(.45, 1, d))[:, None] * k; c[:, :3] = c[:, :3] * (1 - w) + np.array(col) * w
    add((x, -.10, KNEE), (.16, .15, .17), (.98, .30, .25), .95); add((x, .1, -1.19), (.10, .10, .07), (1, .62, .55), .7)
    for t in toes: add((t[0], t[1] - .03, t[2]), (t[3] * 1.4, t[4], t[5] * 1.5), (1, .60, .52), .7)
    a = me.color_attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.ravel())


def hairs(s, sock, body, toes):
    """Thick, few and all pointing down, so they still read as hair from the driver's seat."""
    from mathutils.bvhtree import BVHTree
    me = body.data; tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); rng = random.Random(5 + sock); m = kit.Mesh(); x = s * LX; rows = [(-.10 - .066 * i, 3 if i < 3 else 5) for i in range(5)] + ([(-.675, 5), (-.735, 4)] if sock else [(-.675 - .066 * i, 5) for i in range(5)])
    for i, (z, n) in enumerate(rows):
        for j in range(n):
            a = tau * (j + .5 * (i % 2) + rng.uniform(-.25, .25)) / n; d = V((sin(a), -cos(a), 0)); zz = z + rng.uniform(-.022, .022); hit, nor, _, _ = tree.ray_cast(V((x, .02, zz)) + d * .5, -d)
            if hit is None or (not sock and -.92 < zz < -.66 and d.y < -.55): continue      # room for the plaster
            L = rng.uniform(.075, .115); side = nor.cross(Z) * rng.uniform(-.35, .35); p = hit - nor * .006; q = p + (nor * .62 - Z * .78 + side).normalized() * L * .5; e = q + (nor * .12 - Z + side * 1.6).normalized() * L * .62
            m.tube([p, q, e], [.0105, .0085, 0], M('hair'), 3, cap=False)
    t = toes[0]      # and three on the big toe
    for i in (-1, 0, 1): p = V((t[0] + i * .016, t[1] + .035, t[2] + t[5] * .92)); m.tube([p, p + V((i * .012, .006, .042)), p + V((i * .03, -.022, .066))], [.008, .006, 0], M('hair'), 3, cap=False)
    return m.build('hair')


def dressed(s, sock, toes):
    """Nails on both. On one the plaster and the bracelet, on the other a sock that has given up."""
    x = s * LX; m = kit.Mesh(); obs = []
    for t in toes: m.ball((t[0], t[1] - t[4] * .60, t[2] + t[5] * .52), (t[3] * .66, t[4] * .42, t[5] * .38), M('nail'), 7, 4, rx(24))
    if sock:
        P = [('+', cone((x, .012, -.90), (x, .03, -1.10), .098, .078), 0), ('+', ell((x, .080, -1.155), (.094, .102, .090)), .05), ('+', cone((x, .02, -1.11), (x, -.20, -1.172), .092, .078), .05), ('+', ell((x, -.215, -1.178), (.134, .125, .070)), .05), ('+', ell((x + s * .035, -.300, -1.185), (.100, .080, .058)), .05)]
        P += [('+', cyl((x, .018, z), 2, r, .012, .012), .012) for z, r in ((-.955, .108), (-1.005, .104))] + [('-', rbox((x, 0, SOLE - .2), (.5, .8, .2), .01), 0)]
        obs.append(solid('sock', P, 430, M('wool'), .0115, .05)); c = V((x, .012, -.885))
        for i, (z, r, col) in enumerate(((0, .115, 'red'), (.030, .117, 'teal'), (.060, .114, 'wool'))): m.lathe(c + Z * z + V((.004 * (-1) ** i, 0, 0)), Z, [(-.004, r - .020), (.002, r), (.026, r), (.031, r - .020)], M(col), 13, cap=False)
        t = toes[0]; m.tube([(t[0] + .054 * cos(a), t[1] + .040, t[2] + .050 * sin(a)) for a in np.linspace(0, tau, 10)[:-1]], .012, M('wool'), 4, closed=True)      # the hole
    else:
        for a in (38, -38):      # two strips across the shin and a pad
            d = V((cos(radians(a)), 0, sin(radians(a)))); rows = []
            for k in np.linspace(-1, 1, 7):
                q = k * .135; u = q * d.x / .095; z = -.80 + q * d.z; r = .106 + (.005 if a > 0 else 0) - (.006 if abs(k) == 1 else 0) - .10 * max(0, -.80 - z); side = V((-d.z * cos(u), -d.z * sin(u), d.x)) * .036; p = V((x + r * sin(u), .015 - r * cos(u), z)); rows.append([p - side, p + side])
            m.sheet(rows, M('plaster'), .010)
        m.ball((x, -.098, -.80), (.042, .016, .040), M('pad'), 8, 4, None, .7)
        c = V((x, .028, -1.005)); n = 11; T_ = rx(-10)
        for i in range(n):
            a = tau * i / n; p = c + T_ @ V((.074 * cos(a), .074 * sin(a), 0)); m.ball(p, .0245, M(('teal', 'cream', 'orange')[i % 3]), 6, 3)
        side = V((s, -.35, .12)).normalized(); p = c + V((s * .094, -.030, -.050)); m.lathe(p, side, [(-.007, .034), (.007, .034)], M('gold'), 10); m.lathe(p, side, [(.006, .021), (.011, .018)], M('goldd'), 8)
    return obs + [m.build('dressed')]


def legs():
    """[(object, weights)] for both legs, not yet baked."""
    out = []
    for s, n, sock in ((1, 'L', False), (-1, 'R', True)):
        w = lambda co, n=n: leg_weights(co, n); sk, toes = skin(s, sock); h = hairs(s, sock, sk[0], toes); h['hair'] = 1
        for o in sk + [h] + dressed(s, sock, toes): o.name = o.data.name = o.name.split('.')[0] + '_' + n; out.append((o, w))
    return out


# ---------------------------------------------------------------- what falls out
COINS = 12
def spill():
    """{part: (object, where it lies when it's built)}. Every part is built around the origin and becomes one bone."""
    out = {}
    for i in range(COINS):
        m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(-.020, .115), (-.012, .128), (.012, .128), (.020, .115)], M('gold'), 12)
        for k in (-1, 1): m.lathe((0, 0, 0), Z * k, [(.0195, .088), (.026, .080)], M('goldd'), 10)
        out['Coin_%02d' % (i + 1)] = m.build('coin')
    m = kit.Mesh(); m.tube(curve([(0, .30, .06), (0, .12, .06), (.0, -.05, .055), (.05, -.13, .05), (.16, -.17, .05), (.27, -.17, .045), (.31, -.165, .045)], 2), [(a, b) for a, b in zip(np.interp(np.arange(13), [0, 6, 8, 10, 11, 12], [.080, .088, .092, .080, .060, .020]), np.interp(np.arange(13), [0, 6, 8, 10, 11, 12], [.050, .052, .050, .044, .034, .010]))], M('wool'), 10, Z)
    for y, c in ((.27, 'teal'), (.215, 'red')): m.tube([(0, y + .018, .06), (0, y - .018, .06)], (.087, .058), M(c), 12, Z)
    out['Sock'] = m.build('sock')
    m = kit.Mesh(); m.tube(curve([(0, .32, .03), (0, .1, .035), (0, -.08, .03), (0, -.18, .035)], 3), [.026, .030, .034, .036, .034, .028, .020, .018, .020, .022], M('teal'), 8); m.box((0, -.25, .038), (.036, .085, .020), M('teal'), .012); [m.box((0, y, .085), (.030, .017, .036), M('bristle'), .004) for y in (-.31, -.27, -.23, -.19)]
    out['Toothbrush'] = m.build('brush')
    lab = label('sunscreen', 'orange', (0, -.09, .19), X, Z, .20, .20, .2); m = kit.Mesh(); m.loft([((0, 0, z), (w, 0, 0), (0, d, 0)) for z, w, d in ((.0, .095, .055), (.012, .112, .068), (.28, .112, .068), (.315, .085, .055), (.330, .045, .040))], lab, 20, k=.62); m.lathe((0, 0, .325), Z, [(0, .042), (.055, .040), (.062, .030)], M('white'), 14); out['Sunscreen'] = m.build('bottle')
    W, D = .36, .2625; lab = label('escape', 'cream', (0, 0, .02), X, Y, 2 * W, 2 * D, .2); m = kit.Mesh(); fold = lambda u, v: .022 * (abs((u * 2) % 2 - 1) - .5) + .018 * (abs((v * 1.5) % 2 - 1) - .5) + .05 * max(0, u - .8) + .05 * max(0, -u - .75); nx, ny = 9, 7
    m.sheet([[V((W * u, D * v, .035 + fold(u, v))) for u in np.linspace(-1, 1, nx)] for v in np.linspace(-1, 1, ny)], lab, .006); out['EscapePlan'] = m.build('plan')
    lab = label('shorts', 'teal', (0, 0, .1), X, Y, .62, .46, .4); m = kit.Mesh()
    m.loft([((0, .20 - .075 * i, .055), (w, 0, 0), (0, 0, h)) for i, (w, h) in enumerate(((.205, .048), (.225, .055), (.245, .058), (.262, .055)))], lab, 18, k=.75)
    for s in (-1, 1): m.loft([(((.128 + .012 * i) * s, -.02 - .06 * i, .055), (w, -.012 * s, 0), (0, 0, h)) for i, (w, h) in enumerate(((.132, .052), (.132, .056), (.138, .060), (.146, .056)))], lab, 16, k=.8)
    m.tube([(.21 * cos(a), .205, .055 + .052 * sin(a)) for a in np.linspace(0, tau, 17)[:-1]], .014, M('white'), 6, closed=True); out['Shorts'] = m.build('shorts')
    return out


# ---------------------------------------------------------------- the sand
CLODS = 9
def sand():
    """{part: object}: a heap with a dent in the middle, and clods that fly while it digs."""
    rng = random.Random(8); out = {}; rows = []; prof = [(1.42, -.12), (1.33, .02), (1.14, .14), (.93, .27), (.74, .31), (.55, .22), (.36, .12), (.20, .07)]; n = 26; wob = [1 + .07 * sin(3 * tau * j / n + 1) + .04 * sin(5 * tau * j / n) for j in range(n)]
    for i, (r, z) in enumerate(prof): rows.append([V((r * sin(tau * j / n) * (1 + (wob[j] - 1) * min(1, r)), -r * cos(tau * j / n) * (1 + (wob[j] - 1) * min(1, r)), z * (1 + (rng.uniform(-.22, .22) if .1 < z else 0)))) for j in range(n)])
    m = kit.Mesh(); idx = [[len(m.v) + i * n + j for j in range(n)] for i in range(len(rows))]; m.v += [p for r in rows for p in r]
    for a, b in zip(idx, idx[1:]):
        for j in range(n): m.face((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]), M('heap'))
    m.v.append(V((0, 0, .06))); [m.face((idx[-1][j], idx[-1][(j + 1) % n], len(m.v) - 1), M('heap')) for j in range(n)]; out['Heap'] = m.build('heap')
    for i in range(CLODS): r = rng.uniform(.10, .17); m = kit.Mesh(); m.ball((0, 0, 0), (r, r * .85, r * .8), M('heap'), 7, 5); m.v = [V(p) * rng.uniform(.82, 1.1) for p in m.v]; out['Clod_%d' % (i + 1)] = m.build('clod')
    return out
