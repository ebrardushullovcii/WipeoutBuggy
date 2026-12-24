"""The ground of Lost Luggage International as one height per square metre.

  python source/land.py        writes work/map.npz, work/map.json and data/map_zones.csv"""
from design import *
import json
from scipy.ndimage import gaussian_filter, map_coordinates
import drivable

Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1].astype(float)
R = np.hypot(X, Y)


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def dist(q): return cKDTree(q).query(np.stack((X, Y), -1))[0]


def height(x, y):
    a, b = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return map_coordinates(Z, [b.ravel() - Y0, a.ravel() - X0], order=1, mode='nearest').reshape(a.shape)


def oval(a, b): return (np.hypot(X / a, Y / b) - 1) * min(a, b)


D = dist(np.vstack(paths)); W = runway; K = abs(Y - W['y']) - W['half']
regions = [g.outside(X, Y) for g in groups] + [np.maximum(abs(X - x) - 4, abs(Y - y) - 4) for r, x, y, t, n in sites if not n]
pad = np.minimum.reduce(regions); pinned = pad <= 1.45

# ---- Long hills with sharp crests. The crests turn over the map, so some come at you whichever way you drive
wind = [(-250, 150, 60, 42), (-90, 90, 20, 41), (90, 100, -35, 42), (250, 130, 75, 41), (290, -30, 105, 42), (200, -200, 40, 41), (20, -230, 95, 42), (-160, -210, -30, 41), (-290, -60, 70, 42), (-120, 40, -20, 40), (120, 20, 50, 40), (-60, -80, 10, 40), (130, -80, -55, 40), (-200, 20, 25, 41), (0, 240, 80, 42)]
Z = 9.5 + 2.4 * np.sin(X / 33 + .8 * np.sin(Y / 55)) * np.cos(Y / 38) + 1.8 * np.sin((X - 1.4 * Y) / 50)
roll = np.zeros_like(Z); w = np.zeros_like(Z)
for i, (x, y, deg, L) in enumerate(wind):
    u, v = local(X, Y, x, y, deg); p = (u + 6 * np.sin(v * .05 + i)) / L + .31 * i
    k = np.exp(-np.hypot(X - x, Y - y) / 20.) + 1e-30; roll += k * (1 - abs(np.sin(pi * p))) * (.8 + .2 * np.sin(v * 2 * pi / 70 + i * 1.7)); w += k
CREST = 9.
Z += CREST * (roll / w - .36)
# ---- The plaza, and a bank round the playground that sends you back
Z += ease(50, 20, R) * (TANK - Z)
# ---- The runway: level from side to side, over its humps
Z += ease(24, 0, K) * (W['z'] - Z)
for x in W['humps']: Z += W['h'] * ease(W['long'], 0, abs(X - x)) * ease(20, 0, K)
Z += 6 * ease(0, 40, oval(*OVAL))
# ---- Roads: even from side to side, still up and down along the way
for q in paths: d, k = cKDTree(q).query(np.stack((X, Y), -1)); z = np.clip(gaussian_filter(height(*q.T), 36), 3, None); Z += ease(26, 9, d) * (z[k] - Z)
Z += ease(48, 18, R) * (TANK - Z); Z += ease(20, 8, np.maximum(abs(X), abs(Y) - 52)) * (TANK - Z)

# ---- One jump on every belt, so it's worth riding them
for q in map(hump, range(len(belts))): u, v = local(X, Y, *q); Z += HUMP[0] * ease(HUMP[1], 0, abs(u)) * ease(11, 7, abs(v))


def level(x, y, deg, l, w, z=None, fade=14):
    """Even ground, l metres along a direction and w across."""
    global Z
    u, v = local(X, Y, x, y, deg); d = np.hypot(np.maximum(0, abs(u) - l / 2), np.maximum(0, abs(v) - w / 2)); z = float(height(x, y)) if z is None else z; Z += ease(fade, 0, d) * (z - Z); return z


def lane(x, y):
    """Where the engine test drops you: level along the flight, so you can brake before the bank at the edge."""
    global Z
    l, w, z = LANE; u, v = local(X, Y, x, y, degrees(atan2(y - engine[1], x - engine[0]))); Z += ease(16, 0, abs(v) - w / 2) * ease(-17, -7, u) * ease(l + 26, l, u) * (z - Z)


def grow(add, k=1.6):
    """The higher of the ground and something on it, with a rounded foot, so long cars don't scrape there."""
    global Z
    a = np.where(pinned, -99, add); Z = np.maximum(Z, a) + np.maximum(k - abs(Z - a), 0) ** 2 / (4 * k)


# ---- Tower ground, and the apron where Flight 9 stops
levels = [float(np.median(Z[e <= 1])) for e in regions]
for e, h in zip(regions, levels): Z += ease(13, 1, e) * (h - Z)
level(*flight9[:3], flight9[3] + 6, flight9[4] + 6, W['z'], 16)
Z = gaussian_filter(Z, .8)
# ---- Big jumps
hands_off = ease(3, -3, D - 9)                             # nothing grows onto a road
tops = {}
for n, (x, y, deg, l, w, h) in [('pier %d' % i, q) for i, q in enumerate(piers, 1)] + [('case %d' % i, q) for i, q in enumerate(cases, 1)]:
    z = 8. if n[0] == 'p' else level(x, y, deg, l, w, max(6., float(height(x, y)) - 1), 26)
    if n[0] == 'p': level(x, y, deg, l + 10, w + 34, z, 18)
    tops[n] = z + h
for n, (x, y, deg, l, w, h) in [('pier %d' % i, q) for i, q in enumerate(piers, 1)] + [('case %d' % i, q) for i, q in enumerate(cases, 1)]:
    grow(tops[n] - h + roof(*local(X, Y, x, y, deg), l, w, h) - 6 * hands_off, 4.5)
for i, (x, y, deg) in enumerate(planes, 1): z = level(x, y, deg, 34, 34, max(5.5, float(height(x, y)) - 1), 22); grow(z + plane(*local(X, Y, x, y, deg), *PLANE) - 5 * hands_off); tops['plane %d' % i] = z + PLANE[2]
x, y, deg, h = stairs; u, v = local(X, Y, x, y, deg); m = .45; z = level(x - 34 * cos(radians(deg)), y - 34 * sin(radians(deg)), deg, 44, 24, None, 14); lip = z + h
run = np.where(u <= 0, lip + m * u, lip - .55 * u); Z = np.where(pinned, Z, np.maximum(Z, run - .5 * np.maximum(0, abs(v) - 11))); tops['stairs'] = lip
# ---- Even ground under what stands upright, and where things land
for x, y, t in halls: level(x, y, t, HALL[0] + 4, HALL[1] + 7, None, 14)
x, y, _ = race_out; level(x, y, 0, 8, 29); x, y, _ = race_in; level(x, y, 0, 16, 20); level(*engine, 0, 22, 16); lane(*catch); level(*tower, 0, 12, 12, None, 10); level(*board, 6, 32, None, 10)
for x, y in buttons: level(x, y, 0, 8, 8, None, 8)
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
for a, b in (engine, catch, *buttons): fixed |= np.hypot(X - a, Y - b) < 5
Z, moved = drivable.make(Z, X[0], Y[:, 0], fixed, walls, steep=.66, deep=-99.)


def xyz(q): q = np.asarray(q); return np.c_[q, height(*q.T)]


def length(q): return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())


def on(label, a, b): return (label, a, b, float(height(a, b)) + .82)


def flight(v, l):
    """Height of a car that left the boarding stairs at v km/h, l metres after the lip."""
    x, y, deg, *_ = stairs; c, s = cos(radians(deg)), sin(radians(deg)); m = (float(height(x - c, y - s)) - float(height(x - 5 * c, y - 5 * s))) / 4; return float(height(x, y)) + l * m - 4.905 * (1 + m * m) * (l / (v / 3.6)) ** 2


c, s = cos(radians(stairs[2])), sin(radians(stairs[2]))
loot = [on('Gate 1', *piers[0][:2]), on('Gate 2', *piers[1][:2]), on('Gate 3', *piers[2][:2]), on('Oversize baggage', *cases[1][:2]), ('Boarding', stairs[0] + 26 * c, stairs[1] + 26 * s, flight(84, 26) + .82), on('East plane', *planes[0][:2]), on('West plane', *planes[1][:2]),
        on('South plane', *planes[2][:2]), on('Runway hump', 98, -132), on('Nothing to declare', *catch), on('Lost property', 206, -148), on('Fragile', *cases[3][:2])]
over = Z.copy(); u, v = local(X, Y, *flight9[:3]); over = np.maximum(Z, W['z'] + plane(u, v, *flight9[3:]))         # the ground once Flight 9 has stopped
plan = dict(extent=(X0, X1, Y0, Y1), names=names, roads=[xyz(q).tolist() for q in paths], groups=[dict(name=q.name, kind=q.kind, x=q.x, y=q.y, deg=q.deg, corners=q.corners(), h=levels[i]) for i, q in enumerate(groups)], sites=sites,
            halls=[(*q, float(height(*q[:2]))) for q in halls], belts=[dict(name=n, road=r + 1, line=xyz(strip(i)).tolist(), button=(*buttons[i], float(height(*buttons[i])))) for i, (n, r, *_) in enumerate(belts)], wide=WIDE, speed=SPEED, press=BUTTON,
            runway=runway, flight9=(*flight9, W['z']), queue=QUEUE, piers=[(*q, tops['pier %d' % (i + 1)]) for i, q in enumerate(piers)], cases=[(*q, tops['case %d' % (i + 1)]) for i, q in enumerate(cases)], planes=[(*q, tops['plane %d' % (i + 1)]) for i, q in enumerate(planes)], stairs=(*stairs, tops['stairs']),
            kickers=humps, tower=(*tower, float(height(*tower))), board=(*board, float(height(*board[:2]))), engine=(*engine, float(height(*engine))), catch=(*catch, float(height(*catch))), flight=FLIGHT, race_out=(*race_out, float(height(*race_out[:2]))), race_in=(*race_in, float(height(*race_in[:2]))), resets=resets, loot=loot, tank=TANK)


def tables():
    """What moves on this map, for the game: belts, their buttons, the runway and where Flight 9 stops."""
    rows = ['Map,Kind,Name,X,Y,ToX,ToY,Width,Road,FromM,ToM']; f = plan['flight9']; W = plan['runway']
    for n, r, a, b, *_ in belts: rows.append('Airport,Belt,%s,,,,,%g,%d,%g,%g' % (n, WIDE, r + 1, a, b))
    for b in plan['belts']: rows.append('Airport,BeltButton,%s,%.1f,%.1f,,,%g,,,' % (b['name'], *b['button'][:2], 2 * BUTTON))
    rows += ['Airport,Runway,Runway,262,%g,-262,%g,%g,,,' % (W['y'], W['y'], 2 * W['half']), 'Airport,PlaneStop,Flight 9,%g,%g,,,,,,' % tuple(f[:2])]
    (HERE.parent / 'data/map_zones.csv').write_text('\n'.join(rows) + '\n', newline='\n')


if __name__ == '__main__':
    Path('work').mkdir(exist_ok=True); Path('data').mkdir(exist_ok=True); vx, vy, who = on_belt(X, Y)
    np.savez('work/map.npz', z=Z.astype('f4'), with_plane=over.astype('f4'), d_road=D.astype('f4'), belt=who.astype('i1'), pad=pad.astype('f4')); Path('work/map.json').write_text(json.dumps(plan)); tables()
    s = np.degrees(np.arctan(np.hypot(*np.gradient(Z))))
    print('heights %.1f to %.1f, steepest %.1f degrees, made drivable: %.0f m2 changed by up to %.1f m' % (Z.min(), Z.max(), s.max(), (abs(moved) > .05).sum(), abs(moved).max()))
    for q, n in zip(plan['roads'], names): q = np.array(q); print('  %-8s %.1f m, steepest over 4 m %.1f%%' % (n, length(q), 100 * np.max(abs(q[8:, 2] - q[:-8, 2]) / np.linalg.norm(q[8:, :2] - q[:-8, :2], axis=1))))
    for j, i in zip(*np.nonzero(s > 38)): print('    steep %.0f at %d, %d' % (s[j, i], X[0, i], Y[j, 0]))
    tree = cKDTree(np.vstack(paths)); P = np.array([q[1:3] for q in sites]); near = tree.query(P)[0]; print('  tower squares to the nearest road: %s' % near.round().astype(int).tolist())
    big = [('pier', *q[:2], q[3], q[4], q[2], 18) for q in piers] + [('suitcase', *q[:2], q[3], q[4], q[2], 14) for q in cases] + [('plane', *q[:2], 34, 34, q[2], 6) for q in planes] + [('stairs', stairs[0], stairs[1] - 14, 30, 24, 90, 12), ('Flight 9', *flight9[:2], 60, 62, 0, 4), ('hall', *halls[0][:2], 26, 22, halls[0][2], 6)]
    room = lambda p: [('road', tree.query(p)[0] - 11), ('runway', abs(p[1] - W['y']) - W['half'] - 7)] + [('kicker', hypot(a - p[0], b - p[1]) - 18) for a, b in kickers] + [('button', hypot(a - p[0], b - p[1]) - 9) for a, b in buttons] + [(n, float(np.hypot(max(0, abs(u) - l / 2), max(0, abs(v) - w / 2))) - gap) for n, x, y, l, w, deg, gap in big for u, v in [local(p[0], p[1], x, y, deg)]]
    for i, p in enumerate(P):
        for n, d in room(p):
            if d < 0: print('    square %d at %.0f, %.0f is %.0f m too close to a %s' % (i + 1, *p, -d, n))
        for j in range(i):
            if hypot(*(P[j] - p)) < 24 and not (sites[i][4] and sites[i][4] == sites[j][4]): print('    squares %d and %d are only %.0f m apart' % (i + 1, j + 1, hypot(*(P[j] - p))))
    for what, spots, r in (('kicker', kickers, 12), ('button', buttons, 3), ('landing', [catch, tower, board[:2]], 6)):
        for p in spots:
            for n, d in room(p):
                if n not in ('kicker', 'button', 'runway') and d + (4 if n == 'road' else 0) < (r if n != 'road' or what == 'kicker' else 0) and not (what == 'button' and n == 'road'): print('    %s at %.0f, %.0f is %.0f m from a %s' % (what, *p, d, n))
