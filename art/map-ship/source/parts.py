"""Everything solid that stands on the ship, as plain gray points and faces. No Blender needed, so the test car can drive it too.
python source/parts.py writes work/collision.npz, the solid triangles of the map in the format of the coast's solids.py."""
import importlib.util, json, sys
import numpy as np, numba
from math import *
from pathlib import Path
HERE = Path(__file__).resolve().parent; WORK = HERE / '..' / 'work'
spec = importlib.util.spec_from_file_location('redwater', HERE / '..' / '..' / 'map-redwater' / 'source' / 'pieces.py'); rw = importlib.util.module_from_spec(spec); spec.loader.exec_module(rw)
Shape, matrix, triangles, box_at = rw.Shape, rw.matrix, rw.triangles, rw.box_at
import design as d
light, mid, dark, ink = 'dcdad5', 'b9b6b0', '8f8c87', '5f5d5a'                 # four plain grays
def gray(data, a=mid, b=light):
    """The same shape without its colours: every second face a little lighter, so slopes stay readable."""
    v, f, c = data; names = sorted(set(c)); return v, f, [a if names.index(k) % 2 else b for k in c]
def cabin():
    """The 12 x 12 m flat-roofed house of the other maps, on legs long enough for the slope it stands on."""
    v, f, c = rw.house('b75735', 'c8452c'); v = v.copy(); v[v[:, 2] < -8.9, 2] = -13.; return gray((v, f, c))
def kicker():
    """Redwater's cone, with a rim that goes 1.6 m further down. The one on a wave's edge hangs over the deck on one side, and cars drove into it there."""
    v, f, c = rw.cone(); v = np.asarray(v); f = [tuple(q) for q in f]; r = np.hypot(v[:, 0], v[:, 1]); low = r > 13.4; s = Shape(); n = 36
    rim = np.unique(np.round(v[low], 4), axis=0); rim = rim[np.argsort(np.arctan2(rim[:, 1], rim[:, 0]))]; assert len(rim) == n
    for i in range(n): p, q = rim[i], rim[(i + 1) % n]; s.face([tuple(p - [0, 0, 1.6]), tuple(q - [0, 0, 1.6]), tuple(q), tuple(p)], dark)
    a, b, e = s.data(); return gray((np.vstack([v, a]), f + [tuple(k + len(v) for k in q) for q in b], list(c) + list(e)))
def rings(levels, n, colours, pt):
    """A closed hill from rings: levels are (size, height) from the foot up, the last one is the flat top."""
    s = Shape()
    for j, ((r, z), (q, h)) in enumerate(zip(levels, levels[1:])):
        for i in range(n): s.face([pt(r, z, i), pt(r, z, i + 1), pt(q, h, i + 1), pt(q, h, i)], colours[(i // 3 + j) % 2])
    r, z = levels[-1]; s.face([pt(r, z, i) for i in range(n)], colours[0]); return s.data()
def lifeboat():
    """Upside down, 30 x 16 m at the deck and 3.3 m high. Every side is a ramp."""
    n = 36; return rings([(1.05, -.8), (1., -.02), (.9, .4), (.78, 1.), (.65, 1.75), (.52, 2.45), (.4, 2.95), (.26, 3.25), (.12, 3.3)], n, (light, mid), lambda r, z, i: (15 * r * cos(tau * i / n), 8 * r * sin(tau * i / n), z))
def drum(x, y, z0, r, z1, n=20, a=mid, b=light, taper=1.):
    s = Shape(); p = lambda i, z, k=1.: (x + k * r * cos(tau * i / n), y + k * r * sin(tau * i / n), z)
    for i in range(n): s.face([p(i, z0), p(i + 1, z0), p(i + 1, z1, taper), p(i, z1, taper)], a if i % 2 else b)
    s.face([p(i, z1, taper) for i in range(n)], b); s.face([p(-i, z0) for i in range(n)], a); return s.data()
def slide(plan):
    """The water slide from where it leaves the ground, and the solid block below its foot, so nothing can drive in where the car wouldn't fit."""
    s = Shape(); fx, fy = d.funnel[:2]; base = plan['slide']['base']; first = d.SLIDE_FOOT / d.SLIDE_UP; last = d.SLIDE_RISE / d.SLIDE_UP; end = radians(d.SLIDE_END); w = d.SLIDE_W / 2
    def station(m):
        """Middle, outward direction, height and banking after m metres."""
        a = end - max(0, last - m) / d.SLIDE_R; out = np.array([cos(a), sin(a)]); mid_ = np.array([fx, fy]) + d.SLIDE_R * out + max(0, m - last) * np.array([-out[1], out[0]])
        return mid_, out, base + d.SLIDE_UP * m, .12 * min(1, max(0, (last - m) / 14))
    def row(m, lift=.05):
        p, o, z, k = station(m); q = lambda u, h: (*(p + o * u), z + k * u + h + lift)
        return [q(-w - .8, .55), q(-w, 0), q(0, 0), q(w, 0), q(w + 1.1, .9), q(w + 1.1, -.5), q(w, -1.2), q(-w, -1.2), q(-w - .8, -.6)]
    ms = np.r_[np.arange(first - 2, last, 2.2), last, last + d.SLIDE_OUT / 2, last + d.SLIDE_OUT]; rows = [row(m) for m in ms]
    for i, (p, q) in enumerate(zip(rows, rows[1:])):
        for j in range(9): k = (j + 1) % 9; s.face([p[k], p[j], q[j], q[k]][::-1], [dark, light if i % 2 else mid, light if i % 2 else mid, dark, dark, mid, mid, mid, dark][j])
    for q in ((0, 1, 7, 8), (1, 2, 3, 6, 7), (3, 4, 5, 6)): s.face([rows[0][k] for k in q], dark); s.face([rows[-1][k] for k in q[::-1]], dark)      # in three parts, so nothing closes the way between the rims
    block = Shape(); ms = np.linspace(first - 1.5, first + 10.5, 7)            # the block
    def leg(m): p, o, z, k = station(m); return [(*(p + o * u), h) for u, h in ((-w - .7, base - 2), (w + 1., base - 2), (w + 1., z + k * w - .6), (-w - .7, z - k * w - .7))]
    rows = [leg(m) for m in ms]
    for p, q in zip(rows, rows[1:]):
        for j in range(4): k = (j + 1) % 4; block.face([p[j], p[k], q[k], q[j]][::-1], dark)
    block.face(rows[0], dark); block.face(rows[-1][::-1], dark)               # these look outwards: the game's walls only stop cars from the side they look to
    def ledge(m, low=None):
        """Between the slide's inner rim and the funnel. It comes out of the ramp's foot and then runs level with the rim."""
        p, o, z, k = station(m); up = z - k * (w + .8) + np.interp(m, (8, 20), (-.5, .58)); inner = d.funnel[2] - .3 - d.SLIDE_R
        return [(*(p + o * u), h) for u, h in ((inner, low if low is not None else up - 1.6), (-w - .75, low if low is not None else up - 1.6), (-w - .75, up), (inner, up + .4))]
    for rows in ([ledge(m, base - 2) for m in np.linspace(8, first + 10.5, 11)], [ledge(m) for m in np.linspace(first + 10.5, last, 18)]):      # the slot there was 1.7 m wide, and cars got stuck in it
        for p, q in zip(rows, rows[1:]):
            for j in range(4): k = (j + 1) % 4; block.face([p[j], p[k], q[k], q[j]][::-1], dark)
        block.face(rows[0], dark); block.face(rows[-1][::-1], dark)
    return s.data(), block.data()
def hull(step=3.):
    """The ship's side: a rail 3.2 m wide all round the net and the gangways, and a wall from there into the sea."""
    import contourpy
    from scipy.ndimage import gaussian_filter1d, map_coordinates
    m = np.load(WORK / 'map.npz'); Z = m['z'].astype(float); gx, gy = np.arange(d.X0, d.X1 + 1.), np.arange(d.Y0, d.Y1 + 1.); X, Y = np.meshgrid(gx, gy); F = m['d'].astype(float) - d.NET
    for x, side in d.gangways:
        a = d.gang_edge(x); F = np.minimum(F, np.maximum(abs(X - x) - d.GANG_W / 2, np.maximum(a - 8 - side * Y, side * Y - d.gang_y(x, -3.))))
    line = max(contourpy.contour_generator(gx, gy, F).lines(0.), key=len); s = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]; t = np.arange(0, s[-1], step); P = np.c_[np.interp(t, s, line[:, 0]), np.interp(t, s, line[:, 1])]
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; area = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); N = np.c_[T[:, 1], -T[:, 0]] * np.sign(area)
    ship = m['ship']; q = P - N * 1.; z = map_coordinates(Z, [q[:, 1] - d.Y0, q[:, 0] - d.X0], order=1); a, b = P - N * .6, P + N * 2.6; S = Shape(); n = len(P)
    for i in range(n):
        j = (i + 1) % n; inn = [(*a[i], z[i] + .03), (*a[j], z[j] + .03)]; out = [(*b[i], z[i] + .03), (*b[j], z[j] + .03)]; low = [(*b[i], d.FLOOR - 1), (*b[j], d.FLOOR - 1)]
        if area < 0: inn, out, low = inn[::-1], out[::-1], low[::-1]
        S.face([out[0], out[1], inn[1], inn[0]], dark); S.face([low[0], low[1], out[1], out[0]], light if (i // 6) % 2 else mid)
    return S.data()
def rail(step=2.):
    """The bumper round the deck, from gap to gap. Its ends slope down, so there's no post to hit."""
    from scipy.ndimage import map_coordinates
    Z = np.load(WORK / 'map.npz')['z'].astype(float); L = d.outline(.5); n = len(L); T = np.roll(L, -4, 0) - np.roll(L, 4, 0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[T[:, 1], -T[:, 0]]; N *= np.sign((N * L).sum(1).mean())
    free = np.min([np.hypot(L[:, 0] - x, L[:, 1] - y) - half for x, y, half in d.gaps(L)], axis=0); first = int(np.argmin(free)); k = np.r_[np.arange(first, first + n, int(step * 2)), first + n] % n; S = Shape()
    z = lambda i, a: float(map_coordinates(Z, [[L[i, 1] + a * N[i, 1] - d.Y0], [L[i, 0] + a * N[i, 0] - d.X0]], order=1)[0])
    def cut(i):
        h = d.RAIL * min(1, max(0, free[i]) / d.RAIL_END); a, b, c, e = d.RAIL_AT; g = z(i, a); q = [(a, g - .25), (a, g + .02), (b, g + h), (c, g + h), (e, z(i, e) - .05), (e, z(i, e) - .5)]; return [(*(L[i] + u * N[i]), v) for u, v in q]
    parts = 0
    for m, (i, j) in enumerate(zip(k, k[1:])):
        if free[i] <= 0 or free[j] <= 0: continue
        p, q = cut(i), cut(j); parts += 1
        for a in range(5): S.face([p[a], p[a + 1], q[a + 1], q[a]], [dark, mid, light, dark if (m // 3) % 2 else mid, dark][a])
        for r, near in ((p, k[m - 1]), (q[::-1], k[(m + 2) % len(k)])):
            if free[near] <= 0: S.face(r, dark)
    v, f, c = S.data(); w = np.asarray(v)[triangles(f)]; area = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])
    return (v, f, c) if area[:, 2].sum() > 0 else (v, [q[::-1] for q in f], c)
def bottle(plan):
    """The champagne bottle, lying behind the spot that fires you."""
    x, y, r, z = plan['bottle']; tx, ty = plan['catch']; a = atan2(ty - y, tx - x); s = Shape(); prof = [(-6.5, 1.6), (-10, 1.9), (-13, 4.), (-27, 4.2)]; n = 12
    pt = lambda u, q, i: (x + u * cos(a) - q * cos(tau * i / n) * sin(a), y + u * sin(a) + q * cos(tau * i / n) * cos(a), z + 3.6 + q * sin(tau * i / n))
    for (u, q), (v, w) in zip(prof, prof[1:]):
        for i in range(n): s.face([pt(u, q, i), pt(v, w, i), pt(v, w, i + 1), pt(u, q, i + 1)], mid if i % 2 else light)
    s.face([pt(*prof[0], i) for i in range(n)], ink); s.face([pt(*prof[-1], i) for i in range(n)][::-1], dark); return s.data()
def ice(size):
    """The Ice Cube. Two of its sides are worn down to 25 degrees. It moves, so it isn't in the collision file."""
    s = Shape(); a = size / 2; h = size * .55; run = h / tan(radians(25)); low = [(-a - run * .5, -a), (a + run * .5, -a), (a + run * .5, a), (-a - run * .5, a)]; top = [(-a + run * .5, -a), (a - run * .5, -a), (a - run * .5, a), (-a + run * .5, a)]
    for i in range(4): j = (i + 1) % 4; s.face([(*low[i], 0), (*low[j], 0), (*top[j], h), (*top[i], h)], light if i % 2 else mid)
    s.face([(*q, h) for q in top], light); s.face([(*q, 0) for q in low[::-1]], dark); return s.data()
def lay(plan):
    """Shapes by name, and where they stand: (name, x, y, z, turn, up or None)."""
    shapes = {'Cabin house': cabin(), 'Kicker': kicker(), 'Lifeboat': lifeboat()}; put = [('Cabin house', x, y, z, radians(a), None) for x, y, z, a in plan['cabins']]
    for key, n in (('cones', 'Kicker'), ('boats', 'Lifeboat')):
        for x, y, z, a, b in plan[key]: u = np.array([-a, -b, 1.]); put.append((n, x, y, z, 0. if n == 'Lifeboat' else .3 * x, tuple(u / np.linalg.norm(u))))
    return shapes, put
def fixed(plan):
    """Solid pieces there's only one of: (name, points, faces, colours) in world space."""
    slide_, block = slide(plan); x, y, r, h = plan['funnel']; g = d.DECK + .8; gx, gy = plan['gate']; z = plan['slide']['base']
    out = [('Ship side', *hull()), ('Ship rail', *rail()), ('Funnel', *drum(x, y, z - 3, r, h, 24)), ('Water slide', *slide_), ('Slide foot', *block), ('Champagne bottle', *bottle(plan))]
    for k in (-1, 1): out.append(('Garage wall', *box_at(k * 8, 0, 5, 28, 0, g - 3, g + 9, dark))); out.append(('Race post', *box_at(gx, gy + k * 15, 3, 3, 0, 14, 34, dark)))
    return out + [('Garage frame', *box_at(0, 0, 21, 28, 0, g + 9, g + 11, dark)), ('Tank base', *drum(0, 0, g + 11, 11.8, g + 29)), ('Arch gate', *box_at(gx, gy, 3, 33, 0, 34, 35.4, dark)), ('LOCK rising barrier', *box_at(gx, gy, 1, 27, 0, 31.4, 33.9, light))]
def solids(plan):
    """Everything a car can hit, in world space."""
    shapes, put = lay(plan); return [(n, shapes[n][0] @ matrix(t, up).T + [x, y, z], *shapes[n][1:]) for n, x, y, z, t, up in put] + fixed(plan)
def save(plan, file=WORK / 'collision.npz'):
    T = []; I = []; names = []
    for n, v, f, c in solids(plan): t = np.asarray(v)[triangles(f)]; T.append(t.astype('f4')); I.append(np.full(len(t), len(names), 'i4')); names.append(n)
    np.savez(file, tri=np.vstack(T), id=np.concatenate(I), names=np.array(names), gx=np.arange(d.X0, d.X1 + 1.), gy=np.arange(d.Y0, d.Y1 + 1.), H=np.load(WORK / 'map.npz')['z'], water=.02); return names, sum(map(len, T))
if __name__ == '__main__': names, n = save(json.loads((WORK / 'map.json').read_text())); print('solid pieces', len(names), 'triangles', n)
