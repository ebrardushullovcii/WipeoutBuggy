"""The ground of Moon Beach as one height per square metre.

  python source/land.py        writes work/map.npz and work/map.json"""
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


def local(x, y, deg):
    """Metres along a direction and to the left of it, from a point."""
    c, s = cos(radians(deg)), sin(radians(deg)); return (X - x) * c + (Y - y) * s, (Y - y) * c - (X - x) * s


def oval(a, b): return (np.hypot(X / a, Y / b) - 1) * min(a, b)


D = dist(np.vstack(paths)); regions = [g.outside(X, Y) for g in groups] + [np.maximum(abs(X - x) - 4, abs(Y - y) - 4) for r, x, y, t, n in sites if not n]
pad = np.minimum.reduce(regions); pinned = pad <= 1.45

# ---- Long, low waves. Longer than on the other maps, because cars fly 2.5 times as far
wind = [(-240, 150, 60, 66), (-20, 190, 15, 62), (170, 200, -35, 64), (250, 110, 75, 62), (250, -60, 105, 66), (150, -190, 35, 64), (-10, -230, 95, 66), (-180, -190, -35, 64), (-270, -40, 70, 66), (0, 90, -20, 60), (0, -90, 55, 62)]
DUNE = 8.5        # no ground is lower than 5 m, because the game's export turns low ground into beach
Z = 16. + 1.8 * np.sin(X / 39 + .8 * np.sin(Y / 60)) * np.cos(Y / 44)
roll = np.zeros_like(Z); w = np.zeros_like(Z)
for i, (x, y, deg, L) in enumerate(wind):
    u, v = local(x, y, deg); p = (u + 7 * np.sin(v * .04 + i)) / L + .31 * i
    k = np.exp(-np.hypot(X - x, Y - y) / 24.) + 1e-30; roll += k * (1 - abs(np.sin(pi * p))) * (.8 + .2 * np.sin(v * 2 * pi / 90 + i * 1.7)); w += k
Z += DUNE * (roll / w - .36)
# ---- The nose. Its tip is flat enough for the tank and the way through under it
Z += ease(92, 26, R) * (TANK - Z)
# ---- The last bank, right under the dust cloud. Behind it the moon falls away, because it's round
E = oval(*OVAL); Z += 5 * ease(-26, 2, E); Z -= .011 * np.clip(E - 4, 0, 40) ** 2 + .5 * np.clip(E - 44, 0, None)


def crater(x, y, r, wall=WALL):
    """A bowl with a flat floor. The wall gets steeper all the way up to the rim, so whoever drives out flies. Outside it runs out softly."""
    global Z
    d = np.hypot(X - x, Y - y); floor, turn = .28 * r, min(10., .36 * r); depth = wall * (r - floor - turn / 2); lip = .24 * depth; out = 1.05 * r if r < 30 else .7 * r
    base = Z[(d > r) & (d < r + out * .5)].mean() if r < 30 else gaussian_filter(Z, 10)[int(y - Y0), int(x - X0)]
    s = np.clip(d - floor, 0, None); rise = np.where(s < turn, wall * s * s / (2 * turn), wall * (s - turn / 2)); Z = np.where(d <= r, base + lip - depth + rise, Z)
    k = ease(r + out, r, d); ring = d > r; Z = np.where(ring, Z + k * (base - Z) + lip * np.clip(1 - (d - r) / (out * .85), 0, 1) ** 1.5, Z)
    return x, y, r, float(base + lip - depth), float(depth)


bowls = [crater(*q) for q in eyes + holes]
# ---- The grin, a half-pipe with raised lips. The teeth stand in it
gx, gy, gr, g0, g1 = GRIN; flat, side, deep = MOUTH; t = np.arctan2(Y - gy, X - gx); a0, a1 = radians(g0), radians(g1); tc = np.clip(t, a0, a1); tc = np.where((t > radians(90)) | ((t > a1) & (X < gx)), a0, tc)
K = np.hypot(X - gx - gr * np.cos(tc), Y - gy - gr * np.sin(tc)); grin = np.array([(gx + gr * cos(q), gy + gr * sin(q)) for q in np.linspace(a0, a1, 380)])
Z += ease(flat + side + 14, flat + side - 4, K) * (gaussian_filter(Z, 9) - Z); full = Z.copy()
Z += ease(side + flat, flat, K) * -deep + 1.1 * np.exp(-((K - flat - side - 1) / 4.) ** 2)
top, tall, slope = TOOTH
for q in teeth: along = np.abs((t - radians(q)) * gr); lift = np.where(K < 60, np.clip(tall - slope * np.clip(along - top / 2, 0, None), 0, None), 0); Z = np.where(K < flat + side + 8, np.maximum(Z, np.minimum(full - deep + lift, np.maximum(full, Z))), Z)
# ---- Roads: even from side to side, still up and down along the way. Not wide enough to fill the craters beside them
for q in paths:
    d, k = cKDTree(q).query(np.stack((X, Y), -1)); z = np.clip(gaussian_filter(height(*q.T), 44), 7, None); Z += ease(24, 7, d) * (z[k] - Z)
Z += ease(44, 20, R) * (TANK - Z)


def level(x, y, deg, l, w, z=None, fade=14):
    """Even ground, l metres along a direction and w across."""
    global Z
    u, v = local(x, y, deg); d = np.hypot(np.maximum(0, abs(u) - l / 2), np.maximum(0, abs(v) - w / 2)); z = float(height(x, y)) if z is None else z; Z += ease(fade, 0, d) * (z - Z); return z


# ---- Tower ground
levels = [float(np.median(Z[e <= 1])) for e in regions]
for e, h in zip(regions, levels): Z += ease(14, 1, e) * (h - Z)
Z = gaussian_filter(Z, .8)
# ---- Eyebrows and the ski jump
tops = {}; h, m = BROW
for i, q in enumerate(brows):
    d, k = cKDTree(q).query(np.stack((X, Y), -1)); z = gaussian_filter(height(*q.T), 40); Z = np.where(pinned, Z, np.maximum(Z, z[k] + h - m * np.sqrt(d * d + 2.) + m * 1.4)); tops['brow %d' % (i + 1)] = float(z[len(q) // 2] + h)
x, y, deg, h = ramp; u, v = local(x, y, deg); m = .45; z = level(x + 34, y, deg, 44, 24, None, 14); lip = z + h
run = np.where(u <= 0, lip + m * u, lip - .55 * u); Z = np.where(pinned, Z, np.maximum(Z, run - .5 * np.maximum(0, abs(v) - 11))); tops['ramp'] = lip
# ---- Even ground under what stands upright, and where things land
x, y, t_ = race_in; level(x, y, t_, 18, 28); level(*burp, 0, 16, 16); level(*lever, 0, 8, 8, None, 10); level(*jumper, 0, 6, 6, None, 9)
for x, y, t_ in gates: level(x, y, t_, 5, 27, None, 9)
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
fixed |= np.hypot(X - burp[0], Y - burp[1]) < 7
before = Z.copy(); Z, moved = drivable.make(Z, X[0], Y[:, 0], fixed, walls, steep=.6, deep=-99.)


def xyz(q): q = np.asarray(q); return np.c_[q, height(*q.T)]


def length(q): return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())


def on(label, a, b): return (label, a, b, float(height(a, b)) + .82)


def flight(v, l):
    """Height of a car that left the ski jump at v km/h, l metres after the lip."""
    x, y, *_ = ramp; m = (float(height(x + 1, y)) - float(height(x + 5, y))) / 4; return float(height(x, y)) + l * m - 4.905 * GRAVITY * (1 + m * m) * (l / (v / 3.6)) ** 2


loot = [on('Left eye', *eyes[0][:2]), on('Right eye', *eyes[1][:2]), on('Left eyebrow', *brows[0][len(brows[0]) // 2]), on('Right eyebrow', *brows[1][len(brows[1]) // 2]), ('Long jump', ramp[0] - 40, ramp[1], flight(80, 40) + .82), on('Middle tooth', gx + gr * cos(radians(teeth[1])), gy + gr * sin(radians(teeth[1]))),
        on('Left corner of the mouth', *grin[20]), on('Right corner of the mouth', *grin[-20]), on('Foot of the lever', lever[0], lever[1] - 12), on('Left temple', -212, 130), on('Right temple', 206, 134), on('Dark side', 214, -94)]
plan = dict(extent=(X0, X1, Y0, Y1), names=names, roads=[xyz(q).tolist() for q in paths], grin=xyz(grin).tolist(), brows=[xyz(q[::4]).tolist() for q in brows], bowls=bowls, teeth=[(*[gx + gr * cos(radians(q)), gy + gr * sin(radians(q))], q + 90) for q in teeth],
            groups=[dict(name=q.name, kind=q.kind, x=q.x, y=q.y, deg=q.deg, corners=q.corners(), h=levels[i]) for i, q in enumerate(groups)], sites=sites, ramp=(*ramp, tops['ramp']), tops=tops, kickers=humps, gates=[(*q, float(height(*q[:2]))) for q in gates],
            lever=(*lever, float(height(*lever))), burp=(*burp, float(height(*burp))), catch=(*catch, float(height(*catch))), flight=FLIGHT, jumper=(*jumper, float(height(*jumper))), race_in=(*race_in, float(height(*race_in[:2]))), sea=(*sea, float(height(*sea[:2]))),
            resets=resets, loot=loot, tank=TANK, gravity=GRAVITY, flip_air=FLIP_AIR, cloud=CLOUD, why=WHY, oval=OVAL, chests=chests, across=ACROSS)

if __name__ == '__main__':
    Path('work').mkdir(exist_ok=True); np.savez('work/map.npz', z=Z.astype('f4'), d_road=D.astype('f4'), d_grin=K.astype('f4'), pad=pad.astype('f4')); Path('work/map.json').write_text(json.dumps(plan))
    s = np.degrees(np.arctan(np.hypot(*np.gradient(Z)))); inside = oval(*OVAL) < 0
    print('heights %.1f to %.1f, steepest %.1f degrees, made drivable: %.0f m2 changed by up to %.1f m, step at the tank %.2f' % (Z.min(), Z.max(), s.max(), (abs(moved) > .05).sum(), abs(moved).max(), abs(Z[R < 12] - TANK).max()))
    for q, n in zip(plan['roads'], names): q = np.array(q); print('  %-13s %.1f m, steepest over 4 m %.1f%%' % (n, length(q), 100 * np.max(abs(q[8:, 2] - q[:-8, 2]) / np.linalg.norm(q[8:, :2] - q[:-8, :2], axis=1))))
    for x, y, r, z, deep_ in bowls: print('  crater %4d,%4d  %2d m to the rim, %.1f m deep, steepest inside %.0f degrees' % (x, y, r, deep_, s[np.hypot(X - x, Y - y) < r].max()))
    tree = cKDTree(np.vstack(paths)); P = np.array([q[1:3] for q in sites]); near = tree.query(P)[0]; print('  tower squares to the nearest road: %s' % near.round().astype(int).tolist())
    things = [('kicker', a, b, 18) for a, b in kickers] + [('crater', a, b, r + 9) for a, b, r in eyes + holes] + [('lever', *lever, 12), ('burp hole', *burp, 20)] + [('brow', *k, 21) for q in brows for k in q[::20]] + [('grin', *k, 27) for k in grin[::8]] + [('arch', a, b, 24) for a, b, _ in gates]
    for i, p in enumerate(P):
        if near[i] < 11: print('    square %d at %.0f, %.0f is %.0f m too close to a road' % (i + 1, *p, 11 - near[i]))
        for n in {n for n, *_ in things}:
            d = min(hypot(a - p[0], b - p[1]) - r for m_, a, b, r in things if m_ == n)
            if d < 0: print('    square %d at %.0f, %.0f is %.0f m too close to a %s' % (i + 1, *p, -d, n))
        for j in range(i):
            if hypot(*(P[j] - p)) < 24 and not (sites[i][4] and sites[i][4] == sites[j][4]): print('    squares %d and %d are only %.0f m apart' % (i + 1, j + 1, hypot(*(P[j] - p))))
    for i, (a, b) in enumerate(kickers):
        for n, x, y, r in things[len(kickers):]:
            if n not in ('grin', 'brow') and hypot(a - x, b - y) < r + 3 or n in ('grin', 'brow') and hypot(a - x, b - y) < r + 6: print('    kicker %d at %d, %d is close to a %s: %.0f m' % (i + 1, a, b, n, hypot(a - x, b - y))); break
        if tree.query((a, b))[0] < 18: print('    kicker %d at %d, %d stands on a road' % (i + 1, a, b))
