"""The ground of Crop Circle County as one height per square metre, and where the corn stands.

  python source/land.py        writes work/map.npz, work/map.json and data/corn-cells.bin.gz"""
from design import *
import gzip, json, struct
from scipy.ndimage import gaussian_filter, map_coordinates
import drivable

Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1].astype(float)
R = np.hypot(X, Y)


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def dist(q): return cKDTree(q).query(np.stack((X, Y), -1))[0]


def height(x, y):
    a, b = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return map_coordinates(Z, [b.ravel() - Y0, a.ravel() - X0], order=1, mode='nearest').reshape(a.shape)


def local(x, y, deg):
    """Metres along a direction and to the left of it, from a point."""
    c, s = cos(radians(deg)), sin(radians(deg)); return (X - x) * c + (Y - y) * s, (Y - y) * c - (X - x) * s


def oval(a, b): return (np.hypot(X / a, Y / b) - 1) * min(a, b)


D = dist(np.vstack(paths)); K = dist(ditch); H = [dist(q) for q in harvest]
regions = [g.outside(X, Y) for g in groups] + [np.maximum(abs(X - x) - 4, abs(Y - y) - 4) for r, x, y, t, n in sites if not n]
pad = np.minimum.reduce(regions); pinned = pad <= 1.45

# ---- Long hills with sharp crests. The crests turn over the map, so some come at you whichever way you drive
wind = [(-250, 150, 60, 42), (-90, 190, 20, 41), (90, 210, -35, 42), (250, 130, 75, 41), (290, -30, 105, 42), (200, -190, 40, 41), (20, -230, 95, 42), (-160, -200, -30, 41), (-290, -80, 70, 42), (-120, 90, -20, 40), (110, 60, 50, 40), (-30, -70, 10, 40), (130, -60, -55, 40), (-190, 20, 25, 41)]
Z = 9.5 + 2.4 * np.sin(X / 31 + .8 * np.sin(Y / 60)) * np.cos(Y / 36) + 1.8 * np.sin((X + 1.6 * Y) / 52)
roll = np.zeros_like(Z); w = np.zeros_like(Z)
for i, (x, y, deg, L) in enumerate(wind):
    u, v = local(x, y, deg); p = (u + 6 * np.sin(v * .05 + i)) / L + .31 * i
    k = np.exp(-np.hypot(X - x, Y - y) / 20.) + 1e-30; roll += k * (1 - abs(np.sin(pi * p))) * (.8 + .2 * np.sin(v * 2 * pi / 70 + i * 1.7)); w += k
CREST = 9.
Z += CREST * (roll / w - .36)
# ---- The plaza, and a bank round the playground that sends you back
Z += ease(50, 20, R) * (TANK - Z); Z += 6 * ease(0, 40, oval(*OVAL))
# ---- The ditch: a half-pipe with raised lips, so jumping across is easy
flat, side, deep = DITCH; Z += ease(34, 16, K) * (gaussian_filter(Z, 9) - Z)
Z += ease(side + flat, flat, K) * -deep + 1.3 * np.exp(-((K - flat - side - 1) / 4.) ** 2)
# ---- Roads and the two lanes of the Harvest: even from side to side, still up and down along the way
for q, half, fade, keep in [(p, 7, 17, 22) for p in paths] + [(h, 12, 12, 7) for h in harvest]:
    d, k = cKDTree(q).query(np.stack((X, Y), -1)); z = np.clip(gaussian_filter(height(*q.T), keep * 2), 3, None); Z += ease(half + fade, half, d) * (z[k] - Z)
Z += ease(48, 18, R) * (TANK - Z); Z += ease(20, 8, np.maximum(abs(X), abs(Y) - 56)) * (TANK - Z)


def level(x, y, deg, l, w, z=None, fade=14):
    """Even ground, l metres along a direction and w across."""
    global Z
    u, v = local(x, y, deg); d = np.hypot(np.maximum(0, abs(u) - l / 2), np.maximum(0, abs(v) - w / 2)); z = float(height(x, y)) if z is None else z; Z += ease(fade, 0, d) * (z - Z); return z


# ---- Tower ground
levels = [float(np.median(Z[e <= 1])) for e in regions]
for e, h in zip(regions, levels): Z += ease(13, 1, e) * (h - Z)
Z = gaussian_filter(Z, .8)
# ---- Big jumps
tops = {}
for i, (x, y, deg, l, h) in enumerate(barns):
    z = level(x, y, deg, l + 10, 22, max(5.5, float(height(x, y)) - 1), 20); u, v = local(x, y, deg); d = np.hypot(np.maximum(0, abs(u) - l / 2), v); roof = z + h - BARN * d
    Z = np.maximum(Z, np.where(pinned, -99, roof - 4 * ease(3, -3, D - 7))); tops['barn %d' % (i + 1)] = z + h
g = greenhouses; z = level(g['x'], g['y'], g['deg'], g['gap'] * g['n'] + 4, g['long'] + 8, None, 20); u, v = local(g['x'], g['y'], g['deg']); half = g['gap'] * g['n'] / 2
hump = np.where(abs(u) < half, np.cos(pi * (u + half + g['gap'] / 2) / g['gap']) ** 2, 0) * ease(g['long'] / 2 + 9, g['long'] / 2, abs(v)); Z = np.where(pinned, Z, np.maximum(Z, z + g['h'] * hump)); tops['greenhouses'] = z + g['h']
x, y, deg, h = ramp; u, v = local(x, y, deg); m = .45; z = level(x - 34, y, deg, 44, 24, None, 14); lip = z + h
run = np.where(u <= 0, lip + m * u, lip - .55 * u)
Z = np.where(pinned, Z, np.maximum(Z, run - .5 * np.maximum(0, abs(v) - 11))); tops['ramp'] = lip
# ---- Even ground under what stands upright, and where things land
x, y, _ = race_out; gate_z = level(x, y, 0, 8, 29); x, y, _ = race_in; level(x, y, 0, 16, 20); level(*silo, 0, 14, 14); level(*catch, 0, 16, 16); level(*scarecrow, 0, 5, 5, None, 9)
for x, y, t in gates: level(x, y, t, 5, 27, None, 9)
for x, y, r in circles: Z += ease(r + 14, r - 6, np.hypot(X - x, Y - y)) * (gaussian_filter(Z, 8) - Z)
for e, h in zip(regions, levels): Z[e <= 1.45] = h


def fit(a, b, r0=13):
    """Even but tilted ground under a kicker."""
    global Z
    r = np.hypot(X - a, Y - b); m = r < r0; P = np.c_[X[m] - a, Y[m] - b, np.ones(m.sum())]; q = np.linalg.lstsq(P, Z[m], rcond=None)[0]; k = np.hypot(*q[:2]); q[:2] *= min(1, .2 / max(k, 1e-9))
    Z += ease(22, 12.5, r) * np.where(pinned, 0, ease(1.5, 6, pad)) * (q[0] * (X - a) + q[1] * (Y - b) + q[2] - Z); return (a, b, float(q[2]), float(q[0]), float(q[1]))


humps = [fit(*q) for q in kickers]
# ---- Everything a car can reach is drivable, the rule for all maps
walls = np.zeros(Z.shape, bool); fixed = pinned.copy()
for a, b in kickers: fixed |= np.hypot(X - a, Y - b) < 12.6
for a, b in (silo, catch): fixed |= np.hypot(X - a, Y - b) < 7
before = Z.copy(); Z, moved = drivable.make(Z, X[0], Y[:, 0], fixed, walls, steep=.66, deep=-99.)

# ---- Where corn stands. One cell is a patch of 3 x 3 m
nx, ny = (X1 - X0) // PATCH, (Y1 - Y0) // PATCH; cx, cy = X0 + (np.arange(nx) + .5) * PATCH, Y0 + (np.arange(ny) + .5) * PATCH; CX, CY = np.meshgrid(cx, cy); C = np.stack((CX, CY), -1)
at = lambda q, r: cKDTree(q).query(C)[0] < r
bare = np.hypot(CX, CY) < CLEARING; bare |= np.hypot(CX / (OVAL[0] + 8), CY / (OVAL[1] + 6)) > 1; bare |= at(ditch, flat + side - 2)
for x, y, r in circles: d = np.hypot(CX - x, CY - y); bare |= (abs(d - r) < 3.2) | (d < r * .42)
for x, y, deg, l, h in barns: a = radians(deg); u = (CX - x) * cos(a) + (CY - y) * sin(a); v = (CY - y) * cos(a) - (CX - x) * sin(a); bare |= np.hypot(np.maximum(0, abs(u) - l / 2), v) < h / BARN - 1
a = radians(g['deg']); u = (CX - g['x']) * cos(a) + (CY - g['y']) * sin(a); v = (CY - g['y']) * cos(a) - (CX - g['x']) * sin(a); bare |= (abs(u) < half + 2) & (abs(v) < g['long'] / 2 + 6)
x, y, deg, h = ramp; bare |= (CX > x - 40) & (CX < x + 20) & (abs(CY - y) < 13)
for a, b in kickers: bare |= np.hypot(CX - a, CY - b) < 13
for q in sites: bare |= np.hypot(CX - q[1], CY - q[2]) < 7
for (x, y, *_), r in [(silo, 14), (catch, 10), (scarecrow, 6), (race_out, 16), (race_in, 14)] + [(q, 13) for q in gates]: bare |= np.hypot(CX - x, CY - y) < r
corn = ~bare


def xyz(q): q = np.asarray(q); return np.c_[q, height(*q.T)]


def length(q): return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())


def on(label, a, b): return (label, a, b, float(height(a, b)) + .82)


def flight(v, l):
    """Height of a car that left the big ramp at v km/h, l metres after the lip."""
    x, y, *_ = ramp; m = (float(height(x - 1, y)) - float(height(x - 5, y))) / 4; return float(height(x, y)) + l * m - 4.905 * (1 + m * m) * (l / (v / 3.6)) ** 2


a = radians(g['deg']); third = (g['x'] + g['gap'] / 2 * cos(a), g['y'] + g['gap'] / 2 * sin(a))
loot = [on('West barn', *barns[0][:2]), on('Tank barn', *barns[1][:2]), on('South barn', *barns[2][:2]), on('Third greenhouse', *third), ('Long jump', ramp[0] + 26, ramp[1], flight(84, 26) + .82), on('Not this one', *circles[0][:2]), on('Bull\'s eye', *catch),
        on('Aliens were here', *circles[2][:2]), on('West ditch', -255, -74), on('East ditch', 250, -100), on('Scarecrow', scarecrow[0], scarecrow[1] - 9), on('Far corner', 240, 116)]
plan = dict(extent=(X0, X1, Y0, Y1), names=names, roads=[xyz(q).tolist() for q in paths], ditch=xyz(ditch[::4]).tolist(), harvest=[xyz(q[::4]).tolist() for q in harvest], groups=[dict(name=q.name, kind=q.kind, x=q.x, y=q.y, deg=q.deg, corners=q.corners(), h=levels[i]) for i, q in enumerate(groups)],
            sites=sites, barns=[(*q, tops['barn %d' % (i + 1)]) for i, q in enumerate(barns)], greenhouses=dict(g, top=tops['greenhouses']), ramp=(*ramp, tops['ramp']), kickers=humps, gates=[(*q, float(height(*q[:2]))) for q in gates], scarecrow=(*scarecrow, float(height(*scarecrow))),
            silo=(*silo, float(height(*silo))), catch=(*catch, float(height(*catch))), flight=FLIGHT, bow=(*bow, float(height(*bow[:2]))), race_out=(*race_out, float(height(*race_out[:2]))), race_in=(*race_in, float(height(*race_in[:2]))), circles=circles, resets=resets, loot=loot, corn=dict(height=CORN, patch=PATCH, nx=nx, ny=ny), tank=TANK)

if __name__ == '__main__':
    Path('work').mkdir(exist_ok=True); Path('data').mkdir(exist_ok=True); Zf = Z.astype('f4')
    np.savez('work/map.npz', z=Zf, corn=corn, d_road=D.astype('f4'), d_ditch=K.astype('f4'), pad=pad.astype('f4')); Path('work/map.json').write_text(json.dumps(plan))
    b = struct.pack('<4s6i', b'WBCN', 1, nx, ny, PATCH * 100, X0 * 100, Y0 * 100) + corn.astype('u1').tobytes(); Path('data/corn-cells.bin.gz').write_bytes(gzip.compress(b, 9, mtime=0))
    s = np.degrees(np.arctan(np.hypot(*np.gradient(Z)))); inside = oval(*OVAL) < 0
    print('heights %.1f to %.1f, steepest %.1f degrees, made drivable: %.0f m2 changed by up to %.1f m' % (Z.min(), Z.max(), s.max(), (abs(moved) > .05).sum(), abs(moved).max()))
    print('corn: %d patches, %.0f%% of the playground' % (corn.sum(), 100 * corn.sum() * PATCH ** 2 / inside.sum()))
    for q, n in zip(plan['roads'], names): q = np.array(q); print('  %-13s %.1f m, steepest over 4 m %.1f%%' % (n, length(q), 100 * np.max(abs(q[8:, 2] - q[:-8, 2]) / np.linalg.norm(q[8:, :2] - q[:-8, :2], axis=1))))
    tree = cKDTree(np.vstack(paths)); P = np.array([q[1:3] for q in sites]); near = tree.query(P)[0]; print('  tower squares to the nearest road: %s' % near.round().astype(int).tolist())
    for i, p in enumerate(P):
        for name, d in [('road', near[i] - 11)] + [('harvest lane', min(np.hypot(*(h - p).T).min() for h in harvest) - 18), ('ditch', np.hypot(*(ditch - p).T).min() - 22)] + [('kicker', np.hypot(a - p[0], b - p[1]) - 18) for a, b in kickers] + [('barn', np.hypot(q[0] - p[0], q[1] - p[1]) - 26) for q in barns]:
            if d < 0: print('    square %d at %.0f, %.0f is %.0f m too close to a %s' % (i + 1, *p, -d, name))
        for j in range(i):
            if hypot(*(P[j] - p)) < 24 and not (sites[i][4] and sites[i][4] == sites[j][4]): print('    squares %d and %d are only %.0f m apart' % (i + 1, j + 1, hypot(*(P[j] - p))))
