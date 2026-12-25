"""Pieces of a cruise ship, for UNSINKABLE 7 and for the race Abandon Ship. Import it inside Blender.

Everything is painted with vertex colours, like the coast, so no piece brings a picture of its own.
A piece is drawn into a Batch in its own place, and look() puts it on the map. look() never makes anything solid: what stops the car stays
the plain shape from parts.py.

    import ship_kit as k
    b = k.Batch(); k.lifeboat_hanging(b); k.look('My boat', b, k.enamel, collection, (x, y, z), turn)"""
import random as ran
from functools import lru_cache
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector as V
HERE = Path(__file__).resolve().parent; ART = HERE / '..' / '..'
data = bpy.data; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); kit = {}
def _part(start, end): t = (ART / 'map-coast' / 'source' / 'make.py').read_text(encoding='utf8'); i = t.index(start); return t[i:t.index(end, i)]
exec(_part('@lru_cache', 'soil=shader')); exec(_part('def obj', 'def blend('))      # the coast's enamel, batches and materials, so the import treats all maps alike
Plain = Batch
class Batch(Plain):
    """Unreal draws only the front of a face. Closed shapes are turned right side out, thin sheets get a back of their own."""
    def __init__(q, sheet='both'): Plain.__init__(q); q.sheet = sheet
    def add(q, v, f, c, sm=False):
        v = [V(p) for p in v]; f = [tuple(k) for k in f]; e = {}
        for k in f:
            for a, b in zip(k, k[1:] + k[:1]): e[(a, b)] = e.get((a, b), 0) + 1
        if len(f) > 3 and all(e.get((b, a)) == n == 1 for (a, b), n in e.items()):
            vol = sum(v[k[0]].dot(v[k[i]].cross(v[k[i + 1]])) for k in f for i in range(1, len(k) - 1)); f = [k[::-1] for k in f] if vol < 0 else f
        elif q.sheet == 'both':
            n = len(v); c = [dye(x) for x in c] if isinstance(c, list) else [dye(c)] * n; v = v + v; c = c + c; f = f + [tuple(i + n for i in k[::-1]) for k in f]
        Plain.add(q, v, f, c, sm)

white, cream, navy, teal, aqua, coral, gold, wood, dark, pink, orange = 'fdf8ec', 'fff1d6', '1f3a5f', '0f8f9f', '3fd5d3', 'ff5a3c', 'ffc52e', 'd59c5b', '9a6236', 'ff8fae', 'ff7a1f'
flags = [coral, gold, aqua, white, '3f7fd0', pink]
enamel = steel = cloth = lamp = puff = ground_paint = None
def materials():
    """Few on purpose: every one is another draw call on every piece that wears it."""
    global enamel, cloth, lamp, puff, ground_paint
    enamel = shader('Ship enamel', 0, .34); cloth = shader('Ship cloth', 0, .7, .10); lamp = shader('Signal lamp', 0, .3, 2.6); puff = shader('Trade clouds', 0, .8, .5)
    ground_paint = shader('Ground_Dirt.paint', 0, .55)                  # paint on the deck: it gets the deck's own material in the game, so the gaps between the planks run through it
def look(name, b, mat, c, pos=(0, 0, 0), ang=0., scale=1.):
    if not b.f: return None
    o = b.save(name, mat, c); o.location = pos; o.rotation_euler.z = ang; o.scale = (scale,) * 3; o['solid'] = 0; return o
def again(o, name, c, pos, ang=0., scale=1.):
    """The same piece once more. It shares its mesh, so the game draws all of them in one go."""
    q = data.objects.new(name, o.data); c.objects.link(q); q.location = pos; q.rotation_euler.z = ang; q.scale = (scale,) * 3; q['solid'] = 0; return q
mix = lambda a, b, t: rgb(a) * (1 - t) + rgb(b) * t
def turned(a): return Matrix.Rotation(a, 3, 'Z')

# ================================================================ letters in the game's own font, as flat triangles
FONT = ART / 'screens' / 'fonts' / 'BowlbyOne-Regular.ttf'
@lru_cache(None)
def letters(text, size=1., fine=2):
    """(points, triangles): the text in the plane, its middle at 0, 0. size is the height of a capital letter."""
    c = data.curves.new('letters', 'FONT'); c.font = data.fonts.load(str(FONT), check_existing=True); c.body = text; c.align_x = 'CENTER'; c.resolution_u = fine; c.fill_mode = 'FRONT'; c.space_character = 1.04
    o = data.objects.new('letters', c); m = o.to_mesh(); m.calc_loop_triangles(); p = np.array([v.co[:2] for v in m.vertices]).reshape(-1, 2); t = np.array([q.vertices[:] for q in m.loop_triangles]).reshape(-1, 3); o.to_mesh_clear(); data.objects.remove(o); data.curves.remove(c)
    cap = capital(); p = p * (size / cap); p[:, 1] -= size / 2; a, b, c_ = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]; e, f = b - a, c_ - a; up = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0] < 0; t[up] = t[up][:, ::-1]; return p, t
@lru_cache(None)
def capital():
    c = data.curves.new('H', 'FONT'); c.font = data.fonts.load(str(FONT), check_existing=True); c.body = 'H'; o = data.objects.new('H', c); m = o.to_mesh(); h = max(v.co.y for v in m.vertices); o.to_mesh_clear(); data.objects.remove(o); data.curves.remove(c); return h
def width(text, size): p, _ = letters(text, size); return float(np.ptp(p[:, 0]))
def words(b, text, place, size, colour, most=None, step=None):
    """place(u, w) puts a point u to the right and w up, in metres. step cuts the letters, for walls that bend."""
    if most and (w := width(text, size)) > most: size *= most / w
    p, t = letters(text, size); old = b.sheet; b.sheet = 'keep'
    for tri in t:
        for q in (split([tuple(p[i]) for i in tri], 0, step) if step else [[tuple(p[i]) for i in tri]]): b.add([V(place(*z)) for z in q], [tuple(range(len(q)))], colour)
    b.sheet = old; return size
def split(poly, axis, step, value=None):
    """A flat polygon cut at every multiple of step. axis: 0 x, 1 y, 2 x minus y (the diagonal of the ground's squares)."""
    value = value or (lambda q: q[0] - q[1] if axis == 2 else q[axis]); s = [value(q) for q in poly]; out = []; k = floor(min(s) / step + 1e-6)
    while poly:
        limit = (k + 1) * step; s = [value(q) for q in poly]
        if max(s) <= limit + 1e-7: out.append(poly); break
        low, high = [], []
        for (p, a), (q, b) in zip(zip(poly, s), zip(poly[1:] + poly[:1], s[1:] + s[:1])):
            (low if a <= limit else high).append(p)
            if a == limit: high.append(p)
            if (a - limit) * (b - limit) < 0: f = (limit - a) / (b - a); c = (p[0] + f * (q[0] - p[0]), p[1] + f * (q[1] - p[1])); low.append(c); high.append(c)
        if len(low) > 2: out.append(low)
        poly = high; k += 1
    return out

# ================================================================ paint that lies on the deck
class Paint:
    """Flat paint a few centimetres above the ground. It follows the ground's own triangles exactly, so a wave in the deck never swallows it,
    and it follows them again after the ground has changed. kind: what it's painted on, see paint.py."""
    def __init__(q, heights, x0, y0, lift=.035): q.H = np.asarray(heights, float); q.x0 = x0; q.y0 = y0; q.lift = lift; q.v = []; q.f = []; q.c = []; q.k = []
    def ht(q, x, y):
        j, i = q.H.shape; u = min(max(x - q.x0, 0), i - 1 - 1e-6); v = min(max(y - q.y0, 0), j - 1 - 1e-6); i, j = int(u), int(v); a, b = u - i, v - j; H = q.H
        return float(H[j, i] + a * (H[j, i + 1] - H[j, i]) + b * (H[j + 1, i + 1] - H[j, i + 1]) if a >= b else H[j, i] + b * (H[j + 1, i] - H[j, i]) + a * (H[j + 1, i + 1] - H[j + 1, i]))
    def flat(q, poly):
        """Whether the ground below it is one plane, so it needs no cuts."""
        x = [p[0] for p in poly]; y = [p[1] for p in poly]; i0, i1 = floor(min(x) - q.x0), ceil(max(x) - q.x0) + 1; j0, j1 = floor(min(y) - q.y0), ceil(max(y) - q.y0) + 1
        if (i1 - i0) * (j1 - j0) > 9000: return False
        h = q.H[max(j0, 0):j1, max(i0, 0):i1]; return h.size > 0 and np.ptp(h) < .012
    def poly(q, points, colour, layer=0, kind=1 / 3, flip=True):
        """A convex polygon."""
        points = [tuple(map(float, p[:2])) for p in points]
        if flip and sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(points, points[1:] + points[:1])) < 0: points = points[::-1]
        parts = [points]
        if not q.flat(points):
            for axis in (0, 1, 2): parts = [r for p in parts for r in split(p, axis, 1.)]
        c = dye(colour)
        for p in parts:
            if len(p) < 3: continue
            n = len(q.v); q.v += [(x, y, q.ht(x, y) + q.lift * (1 + layer * .6)) for x, y in p]; q.f.append(tuple(range(n, n + len(p)))); q.c += [c] * len(p); q.k += [kind] * len(p)
    def line(q, points, w, colour, layer=0, kind=1 / 3, dash=None, side=0.):
        """A stripe along points, w wide. dash: (on, off) in metres. side moves it to the left."""
        P = np.asarray(points, float)[:, :2]; T = np.gradient(P, axis=0); T /= np.maximum(1e-9, np.linalg.norm(T, axis=1))[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P = P + N * side
        for i in range(len(P) - 1):
            if dash and (s[i] + s[i + 1]) / 2 % sum(dash) > dash[0]: continue
            q.poly([P[i] - N[i] * w / 2, P[i + 1] - N[i + 1] * w / 2, P[i + 1] + N[i + 1] * w / 2, P[i] + N[i] * w / 2], colour, layer, kind)
    def ring(q, x, y, r0, r1, colour, layer=0, kind=1 / 3, n=48, a0=0., a1=tau, b=1.):
        """colour can be a list: it goes round. b squeezes it into an oval."""
        for i in range(n):
            t, u = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; p = lambda r, a: (x + r * cos(a), y + r * b * sin(a))
            q.poly([p(r0, t), p(r1, t), p(r1, u), p(r0, u)] if r0 > 0 else [(x, y), p(r1, t), p(r1, u)], colour[i % len(colour)] if isinstance(colour, list) else colour, layer, kind)
    def box(q, x, y, w, l, turn, colour, layer=0, kind=1 / 3):
        c, s = cos(turn), sin(turn); q.poly([(x + a * w / 2 * c - b * l / 2 * s, y + a * w / 2 * s + b * l / 2 * c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], colour, layer, kind)
    def words(q, text, x, y, turn, size, colour, layer=1, most=None, kind=1 / 3):
        """turn: the way the words run."""
        if most and (w := width(text, size)) > most: size *= most / w
        p, t = letters(text, size, 1); c, s = cos(turn), sin(turn); p = np.c_[x + p[:, 0] * c - p[:, 1] * s, y + p[:, 0] * s + p[:, 1] * c]
        for tri in t: q.poly(p[tri], colour, layer, kind)
        return size
    def save(q, name, c, mat=None):
        me = data.meshes.new(name); me.from_pydata(q.v, [], q.f); me.materials.append(mat or ground_paint); a = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); t = np.ones((len(q.v), 4), 'f'); t[:, :3] = np.array(q.c); t[:, 3] = q.k; a.data.foreach_set('color', t.ravel()); me.update()
        o = data.objects.new(name, me); c.objects.link(o); o['solid'] = 0; return o

# ================================================================ pieces. Each is drawn round its own 0, 0, 0
def ring_rows(r, z, n, c=(0, 0), a0=0.): return [V((c[0] + r * cos(a0 + tau * i / n), c[1] + r * sin(a0 + tau * i / n), z)) for i in range(n)]
def lathe(b, prof, n, colours, at=(0, 0, 0), smooth=True):
    """A turned shape: prof is (radius, height) from the bottom up. colours: one for every band, or a list of colours that go round."""
    x, y, z = at
    for i, ((r, h), (q, g)) in enumerate(zip(prof, prof[1:])):
        c = colours[i % len(colours)] if isinstance(colours, list) else colours
        for j in range(n):
            t, u = tau * j / n, tau * (j + 1) / n; p = lambda r_, a, h_: V((x + r_ * cos(a), y + r_ * sin(a), z + h_)); k = c[j % len(c)] if isinstance(c, tuple) else c
            f = [p(r, t, h), p(r, u, h), p(q, u, g), p(q, t, g)] if r > 1e-6 and q > 1e-6 else [p(r, t, h), p(r, u, h), p(q, t, g)] if r > 1e-6 else [p(r, t, h), p(q, u, g), p(q, t, g)]; Plain.add(b, f, [tuple(range(len(f)))], k, smooth)
def life_ring(b, p, right, up, r=.8, thick=.2):
    """Red and white, flat on a wall. right and up span the wall."""
    p, right, up = V(p), V(right).normalized(), V(up).normalized(); out = right.cross(up); n = 20
    for i in range(n):
        t, u = tau * i / n, tau * (i + 1) / n; c = coral if (i // 2) % 5 < 2 else white
        rows = [[p + (right * cos(a) + up * sin(a)) * (r + thick * cos(q)) + out * thick * (.9 + sin(q)) for a in (t, u)] for q in np.linspace(-.6, pi + .6, 6)]; old = b.sheet; b.sheet = 'keep'; b.rows(rows[::-1], c, True); b.sheet = old
def porthole(b, p, right, r=1.1, glass='17394f', frame=gold, shine=True):
    """A round window on an upright wall."""
    p, right = V(p), V(right).normalized(); up = Z; out = right.cross(up); n = 18; at = lambda q, a, o: p + (right * cos(a) + up * sin(a)) * q + out * o; old = b.sheet; b.sheet = 'keep'
    for (q0, o0), (q1, o1), c in (((r + .28, 0), (r + .24, .16), frame), ((r + .24, .16), (r, .16), frame), ((r, .16), (r - .06, .05), dark)):
        for i in range(n): t, u = tau * i / n, tau * (i + 1) / n; b.add([at(q0, t, o0), at(q0, u, o0), at(q1, u, o1), at(q1, t, o1)], [(0, 1, 2, 3)], c, True)
    b.add([at(r - .06, tau * i / n, .05) for i in range(n)], [tuple(range(n))], glass)
    if shine: b.add([at(q * r, a, .07) for q, a in ((.78, 1.9), (.78, 2.7), (.5, 2.7), (.5, 1.9))], [(0, 1, 2, 3)], 'bfeaf2')
    b.sheet = old
def pennants(b, a, c, sag, size=1.3, gap=2.4, rope=.05, first=0):
    """Signal flags on a rope between two points."""
    a, c = V(a), V(c); L = (c - a).length; n = max(2, int(L / gap)); at = lambda t: a.lerp(c, t) - Z * sag * 4 * t * (1 - t)
    for i in range(n):
        p, q = at(i / n), at((i + 1) / n); d_ = (q - p).normalized(); s = V((-d_.y, d_.x, 0)).normalized() * rope; Plain.add(b, [p - s - Z * rope, p + s - Z * rope, q + s - Z * rope, q - s - Z * rope, p + Z * rope, q + Z * rope], [(0, 1, 2, 3), (1, 4, 5, 2), (4, 0, 3, 5)], white)
        m = p.lerp(q, .5); w = d_ * size * .5; col = flags[(i + first) % len(flags)]; tip = m - Z * size * 1.25 + V((0, 0, 0))
        b.add([m - w, m + w, tip], [(0, 1, 2)], col)
def cabin(b, stripe=coral, seed=0):
    """A stack of staterooms, 12 x 12 m, its flat roof at 0. Same outside shape as the solid house, eave included. Its legs reach 13 m down."""
    r = ran.Random(seed); h = 6.
    for i in range(20): b.box((-5.7 + .6 * i, 0, -.09), (.57, 11.98, .22), mix('d59c5b', 'e9ba7c', r.random()), 0, .02)
    for x, w in ((-5.75, .5), (5.75, .5)): Plain.add(b, [V((x - w / 2, -6, .035)), V((x + w / 2, -6, .035)), V((x + w / 2, 6, .035)), V((x - w / 2, 6, .035))], [(0, 1, 2, 3)], white)
    for y in (-3.6, 0, 3.6): Plain.add(b, [V(p + (.036,)) for p in ((0, y + 1.5), (-2.6, y - .4), (-2.6, y - 1.5), (0, y + .4))], [(0, 1, 2, 3)], stripe); Plain.add(b, [V(p + (.036,)) for p in ((0, y + 1.5), (0, y + .4), (2.6, y - 1.5), (2.6, y - .4))], [(0, 1, 2, 3)], stripe)
    for side in range(4):
        m = turned(side * pi / 2); T = lambda u, o, z: m @ V((u, -h - o, z)); o = 1.17
        for i in range(12):
            u, v = -h + i, -h + i + 1; a, c = (-h - o if i == 0 else u), (h + o if i == 11 else v); col = rgb(stripe if i % 2 else white)
            for q, k in (((T(a, o, -.70), T(c, o, -.70), T(v, 0, .03), T(u, 0, .03)), 1.), ((T(a, o, -1.03), T(c, o, -1.03), T(c, o, -.70), T(a, o, -.70)), .95), ((T(u, 0, -1.28), T(v, 0, -1.28), T(c, o, -1.03), T(a, o, -1.03)), .55)): Plain.add(b, list(q), [(0, 1, 2, 3)], col * k)
        for f in range(4):                                              # four storeys of balconies, 2.9 m each
            z = -1.3 - 2.9 * f; g = z - 2.9
            Plain.add(b, [T(-h, .03, g), T(h, .03, g), T(h, .03, z), T(-h, .03, z)], [(0, 1, 2, 3)], mix('fdf8ec', 'e6eef0', f / 3)); b.box(T(0, .28, g), (12.5, .62, .24), white, m, .04)
            for j, u in enumerate((-3.95, 0, 3.95)):
                b.box(T(u, .05, g + 1.3), (2.9, .1, 2.3), navy if r.random() < .5 else '2b6f86', m, .02); b.box(T(u, .1, g + 1.3), (.12, .1, 2.3), white, m, .01)
                if (q := r.random()) < .45: b.box(T(u + (.75 if q < .22 else -.75), .12, g + 1.35), (1.2, .06, 2.2), r.choice(['ffd9a8', 'fbb7a4', 'c9ecec']), m, .01)       # a drawn curtain
                b.box(T(u, .56, g + .98), (3.5, .07, .1), teal, m, .01); b.box(T(u, .54, g + .55), (3.5, .03, .7), 'bfe9ea', m, .005)
                if r.random() < .5: w = r.uniform(.8, 1.3); b.box(T(u + r.uniform(-.9, .9), .62, g + .62), (w, .05, .8), r.choice(flags), m, .01)                                # a towel over the railing
            for u in (-1.98, 1.98, -5.9, 5.9): b.box(T(u, .28, g + 1.45), (.16, .56, 2.9), white, m, .02)
def lounger(b, colour=aqua):
    for y in (-.33, .33): b.box((0, y, .33), (2., .07, .09), white, 0, .02)
    for x in (-.85, .75):
        for y in (-.33, .33): b.box((x, y, .16), (.08, .07, .32), white, 0, .01)
    for i in range(7): b.box((-.83 + i * .21 + .05, 0, .42), (.21, .72, .1), colour if i % 2 else white, 0, .02)
    m = Matrix.Rotation(-.75, 3, 'Y')
    for i in range(4): b.box(V((.66, 0, .42)) + m @ V((.1 + i * .21, 0, .02)), (.21, .72, .1), colour if i % 2 == 0 else white, m, .02)
    b.box(V((.66, 0, .42)) + m @ V((.68, 0, .12)), (.3, .5, .13), gold, m, .05)
def parasol(b, colour=coral, h=3.):
    b.pole((0, 0, 0), (0, 0, .22), .55, white, .5, 14); b.pole((0, 0, .2), (0, 0, h), .055, white, n=8); n = 12; p = lambda r, z, i: V((r * cos(tau * i / n), r * sin(tau * i / n), z))
    for i in range(n):
        c = rgb(colour if i % 2 else white)
        b.add([p(0, h + .1, i), p(1.05, h - .16, i), p(1.05, h - .16, i + 1)], [(0, 1, 2)], c); b.add([p(1.05, h - .16, i), p(2., h - .62, i), p(2., h - .62, i + 1), p(1.05, h - .16, i + 1)], [(0, 1, 2, 3)], c); q = tau * (i + .5) / n; b.add([p(2., h - .62, i), V((2. * cos(q), 2. * sin(q), h - .92)), p(2., h - .62, i + 1)], [(0, 1, 2)], c * .92)
    b.ball((0, 0, h + .14), .09, gold, 7, 4)
def blown_palm(b):
    """An inflatable palm tree. The only plant this company waters."""
    x = 0.; z = .16; b.rows([ring_rows(r, h, 16) for r, h in ((.5, 0), (.72, .14), (.66, .34), (.3, .42))], coral, True, True, True)
    for i in range(7): b.ball((x + .05 * i * i * .35, 0, .55 + i * .43), (.36 - .012 * i, .36 - .012 * i, .29), ['f2b35c', 'e39a45'][i % 2], 12, 6)
    t = V((.05 * 36 * .35 + .05, 0, 3.45))
    for i in range(6):
        a = tau * i / 6 + .3; d_ = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)); rows = []
        for u, w in ((0, .1), (.25, .3), (.55, .36), (.8, .26), (1., .05)): c = t + d_ * 1.75 * u + Z * (.62 * u - 1.35 * u * u + .1); rows.append([c + s * w * cos(q) + Z * w * .45 * sin(q) for q in [tau * j / 8 for j in range(8)]])
        b.rows(rows, ['37b34a', '2d9c4b'][i % 2], True, True, True)
    for i in range(3): a = tau * i / 3; b.ball(t + V((.28 * cos(a), .28 * sin(a), -.18)), .2, 'a5623a', 9, 5)
    b.pole(t + V((-.1, -.33, -1.2)), t + V((-.1, -.5, -1.2)), .06, white, .05, 8)
def strawberry(b, r=1.1):
    n = 16; prof = [(0, .02), (.42, .18), (.78, .55), (.98, 1.05), (.92, 1.42), (.6, 1.66), (0, 1.72)]; lathe(b, [(q * r, h * r) for q, h in prof], n, ['e8283a', 'ee3344', 'f23f4b', 'ee3344', 'e8283a', 'd9233a'])
    for j, (q, h) in enumerate(((.62, .38), (.93, .82), (1.0, 1.2), (.82, 1.5))):
        for i in range(8): a = tau * (i + .5 * (j % 2)) / 8; b.ball((q * r * cos(a), q * r * sin(a), h * r), (.06 * r, .06 * r, .09 * r), 'ffe08a', 5, 3)
    for i in range(7): a = tau * i / 7; d_ = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)); c = V((0, 0, 1.72 * r)); b.add([c, c + d_ * .42 * r + s * .17 * r + Z * .02, c + d_ * .85 * r - Z * .1 * r, c + d_ * .42 * r - s * .17 * r + Z * .02], [(0, 1, 2, 3)], '4caf3d')
    b.pole((0, 0, 1.7 * r), (.12 * r, 0, 2.05 * r), .07 * r, '3a8f35', n=6)
def wet_sign(b, lines):
    """A folding sign, 1.6 m tall. The two panels meet at the top and stand apart at the foot."""
    for s in (-1, 1):
        m = Matrix.Rotation(s * .21, 3, 'X'); o = V((0, s * .36, .0))
        P = lambda u, w, e=0.: o + m @ V((-s * u, s * (.05 + e), w))
        b.box(o + m @ V((0, 0, .8)), (1.15, .08, 1.6), gold, m, .03); b.box(o + m @ V((0, s * .045, .8)), (.98, .02, 1.4), 'ffd95c', m, .01)
        for i, t in enumerate(lines): words(b, t, lambda u, w: P(u, 1.22 - i * .34 + w, .012), .25, navy, .92)
def champagne_tower(b):
    b.pole((0, 0, 0), (0, 0, .95), 1.5, white, 1.5, 18, False); b.pole((0, 0, .93), (0, 0, 1.), 1.65, pink, 1.65, 18, False); z = 1.
    for n, r in ((9, 1.12), (6, .72), (3, .32), (1, 0)):
        for i in range(n): a = tau * i / n + z; x, y = r * cos(a), r * sin(a); lathe(b, [(.16, 0), (.03, .04), (.03, .3), (.2, .46), (.23, .66), (.15, .64), (0, .6)], 8, [white, white, 'cdeff2', 'ffe08a', 'ffe9ad', 'ffd45c'], (x, y, z))
        z += .66
def buffet(b, seed=0):
    r = ran.Random(seed); b.box((0, 0, .48), (4.4, 1.5, .9), white, 0, .05); b.box((0, 0, .95), (4.7, 1.8, .09), cream, 0, .03)
    for s in (-1, 1):
        for i in range(9): x = -2.12 + i * .53; b.add([V((x - .265, s * .91, .93)), V((x + .265, s * .91, .93)), V((x, s * .93, .55))], [(0, 1, 2)], coral if i % 2 else gold)
    lathe(b, [(.62, 0), (.6, .3), (.45, .62), (.2, .74), (0, .72)], 12, ['ff5a7a', 'ff6f8c', 'ff8fa6', 'ffb3c2'], (-1.5, 0, 1.)); b.ball((-1.5, 0, 1.78), .1, 'e8283a', 7, 4)       # jelly
    lathe(b, [(.6, 0), (.6, .16), (.5, .2), (.5, .4), (.36, .44), (.36, .62), (0, .62)], 14, ['fff4e0', pink, 'fff4e0', pink, 'fff4e0', pink], (0, .1, 1.))
    for i in range(7): a = tau * i / 7; b.ball((1.5 + .4 * cos(a), .35 * sin(a), 1.14), .19, r.choice(['ffc52e', '7ac74f', 'ff7a1f', 'e8283a']), 8, 5)
    b.pole((1.5, 0, 1.1), (1.5, 0, 1.55), .2, 'e0a53a', .24, 9)
    for i in range(6): a = tau * i / 6; b.add([V((1.5, 0, 1.5)), V((1.5 + .1 * cos(a + .5), .1 * sin(a + .5), 1.62)), V((1.5 + .34 * cos(a), .34 * sin(a), 2.05))], [(0, 1, 2)], '3f9a3a')
def duck_boat(b, hull=gold):
    """A pedal boat that looks like a duck. 5 m long, it looks along +X."""
    sec = [(-2.6, .5, .55), (-2.2, 1.05, .1), (-1., 1.45, -.15), (.6, 1.4, -.15), (1.7, 1.0, -.05), (2.3, .35, .25)]; n = 9
    b.rows([[V((x, w * sin(t), lo + (1.05 - lo) * (1 - cos(t)) if abs(t) <= pi / 2 else 0)) for t in np.linspace(-pi / 2, pi / 2, n)] for x, w, lo in sec], hull, True)
    b.box((-.3, 0, .85), (4., 2.3, .12), white, 0, .04)
    for y in (-.55, .55): b.box((-.5, y, 1.15), (.8, .8, .5), coral, 0, .1); b.box((-.95, y, 1.6), (.2, .8, .9), coral, 0, .08)
    b.pole((1.6, 0, .8), (1.75, 0, 2.2), .55, hull, .42, 12); b.ball((1.85, 0, 2.55), (.8, .72, .72), hull, 14, 8); b.ball((2.62, 0, 2.45), (.42, .4, .15), orange, 10, 5); b.ball((-2.5, 0, 1.15), (.5, .35, .4), hull, 8, 5)
    for s in (-1, 1): b.ball((2.32, s * .42, 2.75), .17, white, 8, 5); b.ball((2.44, s * .47, 2.77), .09, '1a2433', 7, 4); b.ball((-.5, s * 1.4, .75), (1.2, .22, .45), 'ffd65c', 9, 5)
def boat_hanging(b, name='', number='1', long=11.):
    """A covered lifeboat between two cranes, along X. The cranes stand at y = 0 and lean out to +Y, the boat hangs at y = 4, its keel at 1.5."""
    L = long / 2; sec = [(-L, .3, 1.3), (-L * .9, 1., .7), (-L * .55, 1.55, .15), (0, 1.75, 0), (L * .55, 1.55, .15), (L * .9, .95, .75), (L, .2, 1.45)]; n = 9
    b.rows([[V((x, 4 + w * sin(t), 1.5 + lo + (2.0 - lo) * (1 - cos(t)))) for t in np.linspace(-pi / 2, pi / 2, n)] for x, w, lo in sec], orange, True)
    b.rows([[V((x, 4 + w * 1.05 * cos(t), 3.45 + max(.0, 1.5 - .06 * abs(x) * 2) * min(1, w) * sin(t))) for t in np.linspace(0, pi, n)] for x, w, lo in sec], white, True)
    for x in np.linspace(-L * .8, L * .8, 9):
        w = np.interp(x, [q[0] for q in sec], [q[1] for q in sec]); 
        for s in (-1, 1): b.ball((x, 4 + s * (w + .06), 3.35), (.5, .12, .16), coral if s else white, 7, 4)
    if name: words(b, name, lambda u, w: (-u, 4 + 1.72 + .10 - .10 * (u / L) ** 2 * 6, 2.78 + w), .62, white, L * 1.1)
    for x in (-L * .62, L * .62):
        b.box((x, 0, 1.2), (.5, .7, 2.4), navy, 0, .06); pts = [V((x, 0, 2.2)), V((x, .1, 4.6)), V((x, .9, 5.9)), V((x, 2.4, 6.5)), V((x, 4., 6.4))]
        for p, q in zip(pts, pts[1:]): b.pole(p, q, .2, white, .17, 8)
        b.pole((x, 4, 6.4), (x, 4, 4.4), .05, navy, n=5); b.ball((x, 4, 4.6), .16, gold, 7, 4)
def wreck(b, number, tilt=.5, seed=1, bow=True):
    """An older UNSINKABLE, standing in the sea on its nose or its tail. About 90 m of it look out."""
    m = Matrix.Rotation(tilt, 3, 'X') @ Matrix.Rotation(-radians(62), 3, 'Y'); P = lambda x, y, z: m @ V((x, y, z)); r = ran.Random(seed); n = 24
    out = lambda x: 19 * (1 - max(0, (x - 40) / 52) ** 2.2) ** .5 if x < 92 else .4
    xs = [-60, -30, 0, 20, 40, 52, 64, 74, 82, 88, 91.5]
    for lo, hi, k0, k1, c in ((-15, -5, .55, .8, 'b5412f'), (-5, -3, .8, .84, white), (-3, 9, .84, 1., mix('fdf8ec', 'd9c7a8', .5)), (9, 11, 1., 1.02, teal)):
        for s in (-1, 1): b.rows([[P(x + (z + 15) * .28 * max(0, (x - 30) / 60), s * out(x) * k, z) for z, k in ((lo, k0), (hi, k1))] for x in xs], c, False)
    b.rows([[P(x + 7.3 * max(0, (x - 30) / 60), s * out(x) * 1.02, 11) for s in (-1, 1)] for x in xs], 'b9874f', False); b.rows([[P(x, s * out(x) * .55, -15) for s in (-1, 1)] for x in xs], '8f3524', False)
    for i, (x0, x1, w, z) in enumerate(((-50, 52, 13, 11), (-50, 41, 11, 17), (-50, 30, 9, 23))):
        b.box(P((x0 + x1) / 2, 0, z + 3), (x1 - x0, 2 * w, 6), mix('fdf8ec', 'dccbb0', .3 + .2 * i), m, .3)
        for x in range(int(x0) + 4, int(x1) - 1, 5): b.box(P(x, 0, z + 3.4), (2.6, 2 * w + .3, 2.2), navy, m, .1)
    b.pole(P(10, 0, 28), P(7, 0, 46), 6., coral, 5.6, 18); b.pole(P(7.6, 0, 42.5), P(6.8, 0, 47), 6., navy, 5.9, 18); words(b, number, lambda u, w: P(8.6 + w * -.17 + u, -6.0, 35 + w), 7, white)
    for x in (60, 70): b.box(P(x, 0, 11.8), (7, 9, 1.6), teal, m, .1)
    b.pole(P(78, 0, 11), P(78, 0, 27), .45, white, .25, 8); b.box(P(78, 0, 20), (.3, 6, .3), white, m, .02)
    for s in (-1, 1): words(b, 'UNSINKABLE ' + number, lambda u, w: P((22 - s * u * -1 if s < 0 else 22 - u), s * (out(22 + u * (1 if s < 0 else -1)) * .93 + .5), 3 + w), 6.5, navy, 66, 3.)
def cloud(b, seed):
    r = ran.Random(seed)
    for j in range(6): b.ball((j * 13 - 33 + r.uniform(-4, 4), r.uniform(-8, 8), r.uniform(0, 5)), (r.uniform(13, 21), r.uniform(10, 15), r.uniform(6, 11) * (1 - .12 * abs(j - 2.5))), 'ffffff' if j % 2 else 'fff6ea', 12, 6)
