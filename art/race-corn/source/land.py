"""The field as one height map, and where corn stands. python source/land.py writes work/land.npz and data/corn-cells.bin.gz.
West of the start it's the corn field map's own ground, so the race really leaves from there."""
import sys, gzip, struct; sys.path.insert(0, 'source')
from pathlib import Path
from matplotlib.path import Path as MplPath
from route import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
STEP = 1.5; X0_, X1_, Y0_, Y1_ = -186., 519., -171., 354.
FIELD = (-62. - 286., 0. - 6., 0.)                         # add this to the corn field map's coordinates to get race coordinates. Its gate stands 62 m behind the start line
PATCH = 3                                                  # same patches as on that map
CORN_REACH = 46.                                           # how far from a road corn still stands


def roads(step=.5):
    a = np.concatenate([np.arange(p, q, step) for p, q in once]); return (a, *line(a))


def places(p, xx, yy):
    """Metres past station p along its heading, and to the right."""
    x, y, t = line(p); return (xx - x) * cos(t) + (yy - y) * sin(t), (xx - x) * sin(t) - (yy - y) * cos(t)


def on_cut(i, xx, yy): return places(cuts[i][0], xx, yy)


LIPS = [(i, p) for i, p in enumerate(J) if not again(p)]  # every jump once


def build():
    yy, xx = np.mgrid[Y0_:Y1_ + .1:STEP, X0_:X1_ + .1:STEP]; pts = np.stack([xx, yy], -1)
    a, x, y, t = roads(); D, ii = cKDTree(np.c_[x, y]).query(pts, workers=4); S = a[ii]; U = (xx - x[ii]) * np.sin(t[ii]) - (yy - y[ii]) * np.cos(t[ii])
    rng = np.random.default_rng(1974)
    def noise(m): n = rng.normal(0, .62, (int((Y1_ - Y0_) / m) + 3, int((X1_ - X0_) / m) + 3)); return zoom(n, (yy.shape[0] / n.shape[0], yy.shape[1] / n.shape[1]))[:yy.shape[0], :yy.shape[1]]
    M, N = noise(62), noise(30); e = D - shoulder(S)
    z = gaussian_filter(grade(S), 17) + ease(4, 60, e) * (2.6 * M + .9 * N + 1.2)
    # ---- The corn field map
    b = gzip.open('../map-corn/data/ground-corn.bin.gz').read(); _, nx, ny, cell, gx, gy, *_ = struct.unpack('<8i', b[4:36]); H = np.frombuffer(b, '<i2', nx * ny, 32).reshape(ny, nx) / 100.
    old = map_coordinates(gaussian_filter(H, 1.), [yy - FIELD[1] - gy / 100, xx - FIELD[0] - gx / 100], order=1, mode='nearest') + FIELD[2]; z += ease(-18, -70, xx) * ease(175, 120, abs(yy)) * (old - z)
    # ---- Shortcuts lie on the field
    for i in (0, 1):
        l, u = on_cut(i, xx, yy); d = cutlen(i); w = shortcut_width(i, np.clip(l, 0, d)); f = ease(-4, 6, l) * ease(d + 4, d - 6, l) * ease(w + 20, w - .4, abs(u)); z += f * (field_way(i, np.clip(l, 0, d)) - z)
        z -= .1 * ease(w - .6, w - 1.6, abs(u)) * ease(-1, 3, l) * ease(d + 1, d - 3, l)
        if i: z += roof(l, u)
    # ---- The road and its shoulders. The ground stays just below the road's own surface and meets it at the edge
    keep = np.where(yy < 120, ease(-46, -30, xx), 1.); near = []
    for part in (a < FORK, a >= FORK):                     # first the way in and the lap, then the way out, which gives way to the lap
        d_, k = cKDTree(np.c_[x[part], y[part]]).query(pts, workers=4); s_, u_ = a[part][k], (xx - x[part][k]) * np.sin(t[part][k]) - (yy - y[part][k]) * np.cos(t[part][k]); e_ = d_ - shoulder(s_)
        z += keep * ease(19, 2, e_) * (1 - (ease(9, 0, near[0]) if near else 0)) * (surface(s_, np.clip(u_, -40, 40)) - z); near.append(e_)
    # ---- Jumps: the kick is a hill, then a ditch with sides you can drive up
    for i, p in LIPS:
        _, g, m, h_, gap = jumps[i]; run = fall[i][3]; l, u = places(p, xx, yy); lip = float(ramp_z(i, p, 0)); land = float(grade(p + gap)); bed = land - 1.5
        up = ramp_z(i, p + np.clip(l, -26, 0), np.clip(u, -30, 30))
        z += ease(-30, -20, l) * (l <= 0) * ease(44, 27.5, abs(u)) * (up - z)
        face = np.maximum(up - np.maximum(l, 0) * .66, bed); rise = np.where(l > gap - 5.5, bed + (land - .1 - bed) * ease(gap - 5.5, gap, l), bed); prof = np.maximum(face, rise)
        z += (l > 0) * (l < gap) * ease(60, 27.5, abs(u)) * (prof - z)
    z -= keep * .1 * ease(1.9, .4, e) * (S > -50)
    for i, p in LIPS:                                      # nothing pokes through the wood
        l, u = places(p, xx, yy); z = np.where((l > -21) & (l < .8) & (abs(u) < 27.6), np.minimum(z, ramp_z(i, p + np.minimum(l, 0), u) - .1), z)
    return dict(x=xx, y=yy, z=z, S=S, D=D, U=U, e=e)


def stand(q):
    """Which patches carry corn. Corn starts right behind the kerb, and leaves out jumps, landings, the barn's roof and what belongs to the corn field map."""
    x0, y0 = PATCH * ceil(X0_ / PATCH), PATCH * ceil(Y0_ / PATCH); nx, ny = int((X1_ - x0) // PATCH), int((Y1_ - y0) // PATCH); cx, cy = np.meshgrid(x0 + (np.arange(nx) + .5) * PATCH, y0 + (np.arange(ny) + .5) * PATCH)
    a, x, y, t = roads(1.); D, ii = cKDTree(np.c_[x, y]).query(np.stack([cx, cy], -1), workers=4); S = a[ii]; reach = CORN_REACH * np.ones(D.shape)
    xl, yl, _ = line(np.arange(LAP0, LAP0 + LAP, 3.)); inside = MplPath(np.c_[xl, yl]).contains_points(np.c_[cx.ravel(), cy.ravel()]).reshape(cx.shape)
    corn = ((D < reach) | inside) & (D > racing(S) + 2.4) & (cx > -34)
    for i in (0, 1): l, u = on_cut(i, cx, cy); inner = (l > 0) & (l < cutlen(i)); corn |= inner & (abs(u) < 34) & (D > racing(S) + 2.4)
    for i in (1,): l, u = on_cut(i, cx, cy); corn &= roof(l, u) < .5
    for i, p in LIPS: l, u = places(p, cx, cy); corn &= ~((l > -30) & (l < jumps[i][4] + 6) & (abs(u) < 32)); corn &= ~((l > 0) & (l < fall[i][3] + 8) & (abs(u) < 25))
    return x0, y0, corn


if __name__ == '__main__':
    Path('work').mkdir(exist_ok=True); Path('data').mkdir(exist_ok=True); q = build(); x0, y0, corn = stand(q); ny, nx = corn.shape
    np.savez('work/land.npz', **{k: v.astype('f4') for k, v in q.items()}, corn=corn, corn0=np.array([x0, y0]))
    b = struct.pack('<4s6i', b'WBCN', 1, nx, ny, PATCH * 100, x0 * 100, y0 * 100) + corn.astype('u1').tobytes(); Path('data/corn-cells.bin.gz').write_bytes(gzip.compress(b, 9, mtime=0))
    z = q['z']; gy, gx = np.gradient(z, STEP); s = np.degrees(np.arctan(np.hypot(gx, gy))); j, i = np.unravel_index(s.argmax(), s.shape); mine = q['x'] > -20
    print('grid', z.shape, 'heights %.1f to %.1f' % (z.min(), z.max()), '| steepest %.1f degrees at %.0f, %.0f station %.0f, over 36: %d of %d points east of the start' % (s.max(), q['x'][j, i], q['y'][j, i], q['S'][j, i], (s[mine] > 36).sum(), mine.sum()), '| corn patches', corn.sum())
    from PIL import Image
    c = np.array([.62, .68, .57]) * np.ones((*z.shape, 3)); c[q['D'] < racing(q['S'])] = (.78, .67, .53); c[s > 36] = (1, 0, 0); k = corn[np.clip(((q['y'] - y0) // PATCH).astype(int), 0, ny - 1), np.clip(((q['x'] - x0) // PATCH).astype(int), 0, nx - 1)]; c[k & (s <= 36)] = (.79, .72, .47)
    n = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); sh = np.clip((gx * .5 - gy * .5 + .7) * n, 0, 1) * .9 + .3; Image.fromarray((np.clip(c * sh[..., None], 0, 1)[::-1] * 255).astype('u1')).resize((z.shape[1] * 2, z.shape[0] * 2)).save('work/land.png')
