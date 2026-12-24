"""The race's colours: field, road and lanes. Only colours. Heights stay the layout's, and the grip comes from the layer called Kind."""
import numpy as np
from math import *
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


rgb = lambda c: np.array(list(bytes.fromhex(c))) / 255.
_N = {}


def noise(size, seed, x, y):
    """Soft spots about `size` metres wide, the same at a place whoever asks. Repeats every 768 m."""
    if (size, seed) not in _N: n = gaussian_filter(np.random.default_rng(seed).normal(size=(512, 512)), size / 1.5, mode='wrap'); _N[size, seed] = n / n.std()
    return map_coordinates(_N[size, seed], [np.asarray(y) / 1.5, np.asarray(x) / 1.5], order=1, mode='grid-wrap')


def dyer(out):
    def dye(c, w=1.): out[:] += np.clip(np.asarray(w, float), 0, 1)[..., None] * (rgb(c) - out)
    return dye


def ground(q, cells, where):
    """One colour per point of the height map. Farm in the east and south, the airport's lawn in the north-west."""
    X, Y, Z, D, S, e = (q[k].astype(float) for k in ('x', 'y', 'z', 'D', 'S', 'e')); x0, y0, P = where; A, B, C, F = (noise(s, i, X, Y) for i, s in enumerate((18, 6, 2.6, 1.2))); fine = .55 * C + .45 * F
    gy, gx = np.gradient(gaussian_filter(Z, 1.), 1.5); slope = np.hypot(gx, gy); shade = ease(-.05, .35, gy * .75 + gx * .2); low = gaussian_filter(Z, 6); hollow, crest = ease(.2, 1.8, low - Z), ease(.2, 1.6, Z - low)
    i, j = ((X - x0) // P).astype(int), ((Y - y0) // P).astype(int); ok = (i >= 0) & (j >= 0) & (i < cells.shape[1]) & (j < cells.shape[0]); corn = gaussian_filter(np.where(ok, cells[np.clip(j, 0, cells.shape[0] - 1), np.clip(i, 0, cells.shape[1] - 1)], 0).astype(float), .8)
    out = np.zeros((*Z.shape, 3)); dye = dyer(out)
    dye('6fa84a'); dye('a9bf4f', .8 * ease(0, 1.2, crest + .4 * A + .25 * fine)); dye('d8c65c', .45 * ease(.8, 1.7, crest + .5 * B + .2 * fine)); dye('3c8a5c', .8 * ease(.15, .8, .7 * shade + .5 * hollow + .18 * A + .1 * C)); dye('246b5c', .5 * ease(.6, 1.2, shade + .6 * hollow + .15 * fine)); dye('a875b8', .5 * ease(1.25, 2., .8 * C + .7 * B + .3 * A) * ease(.6, .2, slope))
    # ---- Fields beyond the corn: strips of stubble, lavender and pumpkins, each with its furrows
    k = np.floor((X + 9 * np.sin(Y * .021)) / 58).astype(int); m = np.floor((Y + 7 * np.sin(X * .025)) / 74).astype(int); pick = (k * 7 + m * 13) % 5; rows = .5 + .5 * np.sin(np.where((k + m) % 2, X, Y) * 1.5); open_ = ease(50, 60, D + 3 * B) * (1 - corn) * ease(-20, 6, X)
    for n, (a, b) in enumerate((('e6c25a', 'c99a3e'), ('9a78d0', '6f9a50'), ('8cbb4e', '5f9a48'), ('e6c25a', 'd4a848'))): w = open_ * (pick == n) * .85; dye(a, w); dye(b, w * .75 * ease(.35, .75, rows + .12 * C))
    # ---- The corn field map's own hills behind the start: harvested already
    old = ease(-26, -46, X) * ease(165, 135, abs(Y)); dye('d2ac4c', .8 * old * ease(.9, -.4, A + .4 * B)); dye('9c7a34', .5 * old * ease(.4, .9, np.sin(X * 1.45 + .6 * C)))
    # ---- Soil between the plants. A bit of green, so the gaps don't look like holes
    dye('6d5230', corn); dye('57682f', .55 * corn * ease(-.6, 1., B + .6 * C)); dye('8a6a35', .4 * corn * ease(.3, 1.4, A + .5 * fine))
    # ---- The road's shoulder: trodden earth, then dry grass
    dye('c9b25c', .75 * ease(9, 3, e + 1.3 * C) * (1 - .8 * corn)); dye('b27446', ease(3.2, .4, e + 1. * C + .4 * F) * (1 - .6 * corn)); dye('9a6a42', .8 * ease(.35, .9, slope + .1 * C) * ease(30, 14, e) * (1 - corn))
    # ---- The airport: a mown lawn in stripes, and asphalt where the last landing is
    air = ease(52, 30, X + 5 * B) * ease(168, 190, Y + 4 * A) * (1 - corn); dye('74b57c', air); dye('8fc98c', .8 * air * ease(-.25, .25, np.sin(Y * .42))); dye('5aa277', .5 * air * ease(.5, 1.5, A + .4 * fine)); run = air * ease(8, -10, X); dye('6a6f86', run * ease(4.5, 1.2, e + .5 * C)); dye('b9a07c', .6 * run * ease(6, 4, e + .6 * C) * ease(2.5, 4, e + .6 * C))
    out *= (1 + .04 * fine)[..., None]; return np.clip(out, 0, 1)


def paint(me, col):
    """One colour per corner of each face."""
    a = me.color_attributes['Dye']; me.color_attributes.remove(a); a = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='CORNER'); c = np.ones((len(me.loops), 4), 'f'); c[:, :3] = np.clip(col, 0, 1) ** 2.2; a.data.foreach_set('color', c.ravel()); me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0


def corners(me):
    """Points and faces as arrays: x, y, z of every point, the points of every corner, and the face of every corner."""
    co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); v = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', v); n = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_total', n); return co.reshape(-1, 3).astype(float), v, np.repeat(np.arange(len(n)), n), n


def road(o, R):
    """Packed earth with ruts and red and cream kerbs on the farm. From the last jump on it's a runway."""
    me = o.data; co, v, face, n = corners(me); M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]; a0 = float(me.name.split('•')[1].split('.')[0]); st = np.arange(max(a0 - 62, -60), a0 + 1200, .5) if a0 else np.arange(-60, 1200, .5); sx, sy, t = R.line(st)
    i = cKDTree(np.c_[sx, sy]).query(co[:, :2])[1]; a = st[i] + (co[:, 0] - sx[i]) * np.cos(t[i]) + (co[:, 1] - sy[i]) * np.sin(t[i]); u = (co[:, 0] - sx[i]) * np.sin(t[i]) - (co[:, 1] - sy[i]) * np.cos(t[i])
    air = a.mean() > R.JUMP_AT[2]; x, y = co[:, 0], co[:, 1]; A, B, C, F = (noise(s, 20 + k, x, y) for k, s in enumerate((18, 6, 2.6, 1.2))); fine = .55 * C + .45 * F; out = np.zeros((len(co), 3)); dye = dyer(out); w = R.racing(a)
    if air: dye('454d6b'); dye('566083', .6 * ease(0, 1.4, B + .4 * fine)); dye('363d58', .55 * ease(.2, 1.5, -A + .3 * fine)); [dye('2b3049', .75 * ease(.75, .3, abs(abs(u - s) - 1.1) + .12 * C) * ease(-.6, .5, A + k)) for k, s in ((0., -2.2), (.3, 3.4))]
    else:
        dye('dca066'); dye('efc08a', .75 * ease(.1, 1.4, B + .4 * fine)); dye('c4844f', .7 * ease(.2, 1.6, -A + .4 * fine)); dye('a86c44', .5 * ease(5.5, 9.5, abs(u) + 1.2 * C))
        for s, k in ((-3.4, 0.), (3.4, .4), (.2, -.2)): dye('a5673f', .75 * ease(.95, .35, abs(abs(u - s - .8 * np.sin(a * .035 + s)) - 1.35) + .15 * C) * ease(-.9, .6, B + k))
        for p, _ in R.crests: dye('f0832b', .8 * ease(2.6, 1.6, abs(a - p + .35 * abs(u) - 1.4)))
    col = out[v] * (1 + .035 * fine[v])[:, None]; mid = lambda q: (np.bincount(face, q[v]) / n)[face]; am, um, wm = mid(a), abs(mid(u)), mid(w)
    # No kerb where another road joins, or where a lane leads into the corn
    SA = np.concatenate([np.arange(p, q, 1.) for p, q in R.once]); X, Y, _ = R.line(SA); xm, ym = mid(x), mid(y); hit = cKDTree(np.c_[X, Y]).query(np.c_[xm, ym], k=40)[1]
    joins = ((abs(SA[hit] - am[:, None]) > 60) & (np.hypot(X[hit] - xm[:, None], Y[hit] - ym[:, None]) < R.racing(SA[hit]) + 1.2)).any(1)
    for i in (0, 1): x0, y0, t0 = R.line(R.cuts[i][0]); d = R.cutlen(i); l = (xm - x0) * cos(t0) + (ym - y0) * sin(t0); v_ = (xm - x0) * sin(t0) - (ym - y0) * cos(t0); joins |= (l > 6) & (l < d + 2) & (abs(v_) < R.shortcut_width(i, np.clip(l, 0, d)) + .6)
    k = np.floor(am / 3.).astype(int) % 2; on = ~joins & (um > wm - 1.03) & (um < wm + .06); c = np.where(k[:, None] == 0, rgb('ef6a4c' if air else 'd8402f'), rgb('f4f1e6' if air else 'fff0cf')); col[on] = c[on]
    side = ~joins & (um > wm + .06); q = np.zeros((len(co), 3)); d2 = dyer(q); d2('8c93a5' if air else 'b27446'); d2('c9b25c', .7 * ease(.4, 1.5, B + .5 * C)) if not air else d2('7d8298', .6 * ease(0, 1.4, B)); col[side] = q[v][side]
    if air:                                                                  # a runway's own marks: stripes where you land, dashes down the middle, a number
        q = am - R.JUMP_AT[2] - R.jumps[-1][4]; white = ((q > 5) & (q < 27) & (um < wm - 2) & (np.floor(um / 1.35).astype(int) % 2 == 1)) | ((um < .62) & (q > 34) & (np.floor(am / 6).astype(int) % 2 == 0)); col[white] = rgb('f4f1e6')
    paint(me, col)


def lane(o, R, i):
    """Bare field under the corn of a shortcut: soil with straw. The barn's planks lie on top of the second one."""
    me = o.data; co, v, face, n = corners(me); x, y = co[:, 0], co[:, 1]; B, C, F = (noise(s, 40 + k, x, y) for k, s in enumerate((6, 2.6, 1.2))); x0, y0, t = R.line(R.cuts[i][0]); l = (x - x0) * cos(t) + (y - y0) * sin(t); u = (x - x0) * sin(t) - (y - y0) * cos(t); d = R.cutlen(i); out = np.zeros((len(co), 3)); dye = dyer(out)
    dye('a98246'); dye('d9b75a', .8 * ease(-.3, 1., np.sin(u * 2.3 + .5 * B) + .4 * C)); dye('6d5230', .45 * ease(.2, 1.4, -B + .5 * F)); mouth = ease(34, 14, np.minimum(l, d - l)); dye('f0d27c', .75 * mouth); dye('c98f4e', .5 * mouth * ease(.4, .9, np.sin(l * 1.1) + .3 * C))
    SA = np.concatenate([np.arange(p, q, 1.) for p, q in R.once]); X, Y, _ = R.line(SA); far, k = cKDTree(np.c_[X, Y]).query(np.c_[x, y]); dye('d8a06a', ease(6.5, 1.5, far - R.racing(SA[k]) + .6 * B)); paint(me, out[v] * (1 + .04 * C[v])[:, None])
