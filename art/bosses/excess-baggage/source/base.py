"""Shared set-up for Excess Baggage. Sculpting, paint and baking come from the other bosses (../../source/kit.py, tools.py), nothing there is changed."""
import sys, os, glob, time, random, math
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); BOSS = os.path.join(os.path.dirname(ROOT), 'source'); ART = os.path.dirname(os.path.dirname(ROOT)); WORK = os.path.join(ROOT, 'work'); os.makedirs(WORK, exist_ok=True)
for p in sys.path + [os.path.dirname(os.path.dirname(os.path.dirname(bpy.__file__)))]:      # Blender as a Python module keeps openvdb in a folder of its own
    for q in glob.glob(os.path.join(p, 'bpy', '5.*', 'python', 'lib', 'python*', 'site-packages')): q not in sys.path and sys.path.append(q)
sys.path.insert(0, BOSS)
import kit, tools
from kit import *
from tools import put, coords, st, caster, sheet, world_clip, about, rig, export, D
import anim
from anim import Track, ease, over, bump, rot
sys.path.insert(0, HERE); kit.MAPS = os.path.join(HERE, 'maps'); ROOT = os.path.dirname(HERE); WORK = os.path.join(ROOT, 'work')
FINE = float(os.getenv('FINE', '1'))      # below 1 is a quick, coarse build
SHARED = os.path.join(BOSS, 'maps')       # iris and dizzy eyes of the first two bosses


def img(cls, name):
    if name not in cls.images or cls.images[name].name not in D.images:
        p = os.path.join(HERE, 'maps', name + '.png'); cls.images[name] = D.images.load(p if os.path.exists(p) else os.path.join(SHARED, name + '.png'))
    return cls.images[name]
Paint.img = classmethod(img)


def device(s, samples):
    s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.render.threads_mode = 'AUTO'
    if os.getenv('DEV', 'CPU') == 'GPU': GPU(s, samples)
    else: s.cycles.device = 'CPU'
GPU = kit.gpu; kit.gpu = device
PINK = 'ff3d8b'      # the weak spot, and nothing else


def soft(name, prims, tris, mat, h=.06, w=None, inside=None, depth=.06, **k):
    """solid() with weights. inside: a field. Faces deeper than depth inside it can never be seen and go away."""
    o = solid(name, prims, int(tris * (1 if FINE >= 1 else .6)), mat, h / FINE, **k)
    if inside is not None: cull(o, inside, depth)
    if w is not None: put(o, w)
    return o


def cull(o, field, depth=.06):
    c = coords(o); dead = field((c[:, 0], c[:, 1], c[:, 2])) < -depth; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    n = np.empty(len(o.data.loops) * 3, F); o.data.corner_normals.foreach_get('vector', n); keep = [i for f in o.data.polygons if not all(dead[v] for v in f.vertices) for i in f.loop_indices]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(dead[v.index] for v in f.verts)], context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update(); o.data.normals_split_custom_set(n.reshape(-1, 3)[keep]); return o


def done(m, name, w, **props):
    """Mesh collector to object, with weights and notes: twin (x, y, xy: copies made after baking), lod (last level that keeps it), texel."""
    o = m.build(name) if isinstance(m, Mesh) else m; put(o, w)
    for k, v in props.items(): o[k] = v
    return o


def expand(obs):
    """Mirror copies. After baking, so both sides share their patch of the picture."""
    out = list(obs)
    for o in obs:
        t = o.get('twin'); T_ = Matrix([list(o['tilted'])[i:i + 4] for i in (0, 4, 8, 12)]).transposed() if 'tilted' in o else Matrix()
        if not t: continue
        for S_ in {'x': ((-1, 1),), 'y': ((1, -1),), 'xy': ((-1, 1), (1, -1), (-1, -1))}[t]:
            me = o.data.copy(); c = o.copy(); c.data = me; o.users_collection[0].objects.link(c); c.name = '%s_%s' % (o.name, S_); n = np.empty(len(me.loops) * 3, F); me.corner_normals.foreach_get('vector', n); n = n.reshape(-1, 3)
            M = Matrix.Diagonal((*S_, 1, 1)); me.transform(T_ @ M @ T_.inverted() @ o.matrix_world); N3 = np.array((T_ @ M @ T_.inverted()).to_3x3()); c.matrix_world = Matrix(); turn = S_[0] * S_[1] < 0
            n = n @ N3.T
            if turn:
                order = [i for p in me.polygons for i in [p.loop_start] + list(range(p.loop_start + p.loop_total - 1, p.loop_start, -1))]; me.flip_normals(); n = n[order]
            me.normals_split_custom_set(n)
            if S_[0] < 0:
                for g in c.vertex_groups:
                    if g.name.endswith('_L'): g.name = g.name[:-2] + '_~'
                for g in c.vertex_groups:
                    if g.name.endswith('_R'): g.name = g.name[:-2] + '_L'
                for g in c.vertex_groups:
                    if g.name.endswith('_~'): g.name = g.name[:-2] + '_R'
            out.append(c)
    return out


# ------------------------------------------------------------------ details that all three share
def path_at(pts, step, closed=False):
    """Points every step metres along a line, with directions."""
    P = [V(p) for p in pts] + ([V(pts[0])] if closed else []); L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    n = max(1, round(L[-1] / step)); out = []; i = 0
    for k in range(n if closed else n + 1):
        d = L[-1] * k / n
        while i < len(P) - 2 and L[i + 1] < d: i += 1
        t = (d - L[i]) / max(1e-6, L[i + 1] - L[i]); out.append((P[i].lerp(P[i + 1], t), (P[i + 1] - P[i]).normalized()))
    return out


def stitches(m, pts, on, nrm, mt, step=.34, l=.2, r=.035, closed=False):
    """Chunky thread pressed onto a surface. on(p, n) finds the surface, nrm(p) is the direction out of it."""
    for p, d in path_at(pts, step, closed):
        n = V(nrm(p)); q = on(p, n)
        if q is None: continue
        q = q + n * .012
        d = (d - n * d.dot(n)).normalized(); s = d.cross(n); a, b = q - d * l / 2, q + d * l / 2; m.loft([(a, s * r * .6, n * r * .5), (a.lerp(b, .5) + n * r * .5, s * r * 1.25, n * r * 1.2), (b, s * r * .6, n * r * .5)], mt, 4)


def nail(m, p, n, r, mt): n = V(n).normalized(); m.lathe(V(p) - n * r * .3, n, [(0, r), (r * .6, r * .86), (r * 1.02, 0)], mt, 7, cap=False)


def patch(name, image, c, right, up, w, h, on, bone, mt='fffaf0', shape='rect', lift=.03, n=10, texel=2.6, rough=.5, r=.12, **k):
    """A sticker that follows the surface it is stuck on. shape: rect, disc or oct."""
    right, up = V(right).normalized(), V(up).normalized(); nr = right.cross(up).normalized(); c = V(c); m = Mesh(); P = Paint('EB ' + name, mt, rough, wear=0, grain=.12, ao=.25).decal(image, projector(name, c, right, up, w, h, 5), .02).finish()
    side = 40 if shape == 'disc' else 32; ring = []
    for i in range(side):
        if shape == 'disc': u, v = cos(tau * i / side), sin(tau * i / side)
        elif shape == 'oct': a = tau * i / side; e = (a - pi / 8) % (pi / 4) - pi / 8; q = cos(pi / 8) / cos(e); u, v = q * cos(a), q * sin(a)
        else:
            a = tau * (i + .5) / side; q = 1 / max(abs(cos(a)), abs(sin(a))); u, v = q * cos(a), q * sin(a); k_ = 1 - r * max(0, abs(u) + abs(v) - (2 - 2 * r)) / (2 * r); u *= k_; v *= k_
        ring.append((u * .5, v * .5))
    rows = []
    for t in (0, .3, .6, .85, 1):
        rows.append([])
        for u, v in (ring if t else [(0, 0)]):
            p = c + right * u * w * t + up * v * h * t; q = on(p, nr, lift); m.v.append(q if q is not None else p + nr * lift); rows[-1].append(len(m.v) - 1)
    rows.append([]); [(m.v.append(m.v[i] - nr * (lift + .03)), rows[-1].append(len(m.v) - 1)) for i in rows[-2]]
    for i in range(side):
        j = (i + 1) % side; m.face((rows[0][0], rows[1][i], rows[1][j]), P)
        for a, b in zip(rows[1:], rows[2:]): m.face((a[i], b[i], b[j], a[j]), P)
    return done(m, name, bone, texel=texel, **k)


def eyeball(name, c, r, bone, iris=.62, look=(0, 0), **k):
    """A full ball: iris in front, a dizzy spiral on the back. The clips turn it round when somebody sees stars."""
    c = V(c); e = Paint('EB ' + name, 'fffaf0', .14, wear=0, grain=.05, ao=.25); R = rot(look[0], 0, look[1]); q = R @ V((0, -1, 0)); e.decal('iris', projector(name + 'i', c + q * r, R @ X, R @ Z, r * 2 * iris, r * 2 * iris, r * 1.2), .05); e.decal('dizzy', projector(name + 'd', c + Y * r, -X, Z, r * 1.62, r * 1.62, r * 1.5), .05)
    m = Mesh(); m.ball(c, r, e.finish(), 24, 13); o = done(m, name, bone, texel=2.2, **k); return o


def hood(name, e, r, drop, slant, bone, skin, rim, seg=20, **k):
    """Upper eyelid: half a shell over the eye. drop tips its front edge down from level (degrees up are negative), slant lowers the inner end."""
    e = V(e); T_ = rot(0, slant, 0) @ rot(drop); ax = T_ @ Z; m = Mesh(); q = r * 1.075; prof = [(cos(a) * q, sin(a) * q) for a in np.linspace(.15, pi / 2, 7)] + [(-r * .1, q * 1.03), (-r * .06, q * .95)]; m.lathe(e, ax, prof, skin, seg, cap=False)
    m.tube([e + T_ @ V((cos(a) * q * 1.02, sin(a) * q * 1.02, .015)) for a in np.linspace(pi, tau, 13)], [r * (.05 + .045 * sin(a)) for a in np.linspace(0, pi, 13)], rim, 6); return done(m, name, bone, **k)


def lock(name, c, R, w, h, bone, P, k=1, **q):
    """A brass lock as an eyebrow: plate, hasp and keyhole. w and h are half sizes."""
    t = .17 * k; o = solid(name, [('+', rbox((0, 0, 0), (w, t, h * .72), t * .8), 0), ('+', cyl((-w * .84, 0, 0), 1, h * .92, t, t * .7), .06 * k), ('+', cyl((w * .84, 0, 0), 1, h * .92, t, t * .7), .06 * k), ('+', rbox((0, -t * .7, h * .1), (w * .44, t * 1.1, h * 1.15), t * .8), .05 * k)], 620, P['gold'], .05 * k); put(o, bone); M4 = R.to_4x4(); M4.translation = V(c); o.data.transform(M4)
    m = Mesh(); f = R @ V((0, -1, 0)); y = -t * 1.85; at = lambda x, z, d=0: V(c) + R @ V((x, y - d, z)); m.lathe(at(0, h * .12), f, [(-.02, h * .5), (t * .2, h * .5), (t * .25, h * .32)], P['steel'], 12); m.lathe(at(0, h * .2, t * .24), f, [(0, h * .2), (.012 * k, h * .2)], P['dark'], 9); m.box(at(0, -h * .1, t * .24), (h * .1, .014 * k, h * .28), P['dark'], .01, R)
    [nail(m, V(c) + R @ V((x, -t, 0)), f, h * .26, P['steel']) for x in (-w * .84, w * .84)]; o2 = done(m, name + 'Key', bone); [o2.__setitem__(a, b) for a, b in q.items()]; [o.__setitem__(a, b) for a, b in q.items()]; return [o, o2]


def quilt(P0, U, Vv, N, nu, nv, cells, puff, mt, name, bone, fn=None, m=None):
    """Padded lining: diamonds with a button at every crossing."""
    P0, U, Vv, N = V(P0), V(U), V(Vv), V(N).normalized(); g = []; L = U.length / cells
    for j in range(nv + 1):
        g.append([])
        for i in range(nu + 1):
            a, b = i / nu, j / nv; x, y = a * U.length / L, b * Vv.length / L; h = puff * (abs(sin(pi * (x + y) / 1)) * abs(sin(pi * (x - y) / 1))) ** .45; e = min(a, 1 - a, b, 1 - b); h -= puff * 1.2 * max(0, 1 - e * 14); g[-1].append(P0 + U * a + Vv * b + N * h + (V(fn(a, b)) if fn else V()))
    m = m or Mesh(); k = len(m.v); m.v += [p for r in g for p in r]
    flip = (g[0][1] - g[0][0]).cross(g[1][0] - g[0][0]).dot(N) < 0
    for j in range(nv):
        for i in range(nu): q = (k + j * (nu + 1) + i, k + j * (nu + 1) + i + 1, k + (j + 1) * (nu + 1) + i + 1, k + (j + 1) * (nu + 1) + i); m.face(q[::-1] if flip else q, mt)
    return done(m, name, bone) if name else m


def sock(m, pts, r, body, cuff, heel, flat=.6, axis=None, n=10):
    """A sock along a line that bends at the heel. pts from the cuff to the toe."""
    q = curve(pts, 4); L = len(q); rs = [r * (1.12 if i == 0 else 1 if i < L - 4 else (1, .95, .75, .35)[i - L + 4]) for i in range(L)]; m.tube(q, [(a, a * flat) for a in rs], body, n, axis)
    d = (V(q[1]) - V(q[0])).normalized(); m.tube([V(q[0]) - d * r * .1, V(q[0]) + d * r * .55], [(r * 1.22, r * 1.22 * flat)] * 2, cuff, n, axis); m.tube([q[-4], q[-3], q[-2], q[-1]], [(a, a * flat) for a in (r * 1.03, r * 1.0, r * .82, r * .4)], heel, n, axis)


def plaster(m, P, c, n, ang, l, w, on, lift=.05, k=1):
    """A sticking plaster that follows the surface. l and w are half sizes, k makes its thickness and holes smaller."""
    n = V(n); u = n.cross(Z).normalized() if abs(n.z) < .9 else X; v = u.cross(n); q = radians(ang); d, s = u * cos(q) + v * sin(q), v * cos(q) - u * sin(q); rows = []
    for t in np.linspace(-1, 1, 9): p = V(c) + d * l * t; p = on(p, n, lift) or p; rows.append((p, s * w * (.45 if abs(t) > .99 else .85 if abs(t) > .74 else 1), n * .06 * k))
    m.loft(rows, P['plaster'], 8, k=.5); p = on(c, n, lift + .05 * k) or V(c); m.box(p, (l * .3, .05 * k, w * .8), P['pad'], .03 * k, Matrix((d, n, s)).transposed())
    for a_ in (-.72, -.5, .5, .72):
        for b_ in (-.4, .4): h = on(V(c) + d * l * a_ + s * w * b_, n, lift + .05 * k); h and m.ball(h, .055 * k, P['bind'] if 'bind' in P else P['orange'], 6, 4)


def nice(k):
    """Colours that more than one of them wears."""
    P = {}
    def add(n, *a, **q): P[n] = Paint('EB ' + n, *a, **q).finish()
    add('gold', 'ffb01e', .22, .62, wear=.45, wear_col='fff0b0', grain=.45, ao=.75); add('navy', '1a3357', .5, wear=.6, wear_col='7f9cbd', grain=.5, ao=.6); add('thread', 'ffe3ac', .7, wear=0, grain=.3, ao=.2); add('pink', PINK, .5, wear=0, grain=.25, ao=.9); add('cream', 'fff0d2', .5, wear=.25, wear_col='c9a878', grain=.35)
    add('dark', '3a1226', .75, wear=0, grain=.3, ao=.6); add('ivory', 'fff6e0', .25, wear=0, grain=.35, ao=.6); add('steel', 'c3ccd2', .25, .85, wear=.4); add('red', 'ee3a22', .45, wear=.3, grain=.4); add('teal', '12aeb0', .5, wear=.25, grain=.4); add('orange', 'ff7a22', .5, wear=.2, grain=.4); add('white', 'fffaf0', .65, wear=0, grain=.25, ao=.7); add('rubber', '232b3a', .8, wear=.6, wear_col='6d6f78'); add('plaster', 'f4c08c', .7, wear=.15, grain=.4); add('pad', 'fff3dc', .8, wear=0, grain=.3)
    for n, s in (('sock_red', 1.0), ('sock_navy', 1.0), ('hearts', 1.5), ('floral', 2.4), ('tie', 1.3)): P[n] = Paint('EB ' + n, 'ffffff', .8, wear=0, grain=.25, ao=.7, image=n, image_scale=s).finish()
    P['tape'] = Paint('EB tape', 'aeb9bf', .4, wear=.3, grain=.5).finish(); return P
