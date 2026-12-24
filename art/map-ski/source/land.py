"""The ground of the ski valley as one height per square metre, and where the snow can slide.

  python source/land.py        writes work/map.npz, work/map.json and data/slopes.json"""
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


def bowl(x, y):
    """The valley without anything in it. It never gets steeper than 14 degrees, so everything else has room to be steep."""
    r = np.hypot(x, np.asarray(y) * 1.14); return FLOOR + RIM * (np.clip(r - 74, 0, 262) / 240) ** 1.25


D = dist(np.vstack(paths)); K = dist(ring)
regions = [g.outside(X, Y) for g in groups] + [np.maximum(abs(X - x) - 4, abs(Y - y) - 4) for r, x, y, t, n in sites if not n]
pad = np.minimum.reduce(regions); pinned = pad <= 1.45
B = bowl(X, Y); tilt = np.hypot(*np.gradient(B)); r = np.hypot(X, Y * 1.14); a = np.arctan2(Y, X)
chutes = [local(*polar(deg, lip), deg + 180) for n, deg, lip, *_ in slopes]             # along the slope from its lip towards the tank, and across it
clear = np.maximum.reduce([ease(SLOPE_W / 2 + 9, SLOPE_W / 2 - 1, abs(v)) * ease(-70, -45, u) * ease(lip - q[6] + 24, lip - q[6] + 4, u) for (u, v), (_, _, lip, *_), q in zip(chutes, slopes, slopes)])

# ---- Snow waves: rings round the valley that wander in and out, so you cross them in every direction. Near the rim the valley itself is steeper, so they get lower
long = 41.; crest = np.clip((.70 - tilt) * long / pi, 3., 7.6) * ease(24, 70, R) * ease(330, 296, r)
wave = 1 - abs(np.sin(pi * (r / long + .42 * np.sin(3 * a + .6) + .2 * np.sin(5 * a + 2 + r / 60) + .1))); wave *= .78 + .22 * np.sin(a * 11 + r / 30)
Z = B + 1.5 * np.sin(X / 24 + 1) * np.cos(Y / 27) * ease(30, 60, R)
Z += crest * (wave - .3) * (1 - .75 * clear)
for x, y, p, q in MOGULS: d = np.hypot((X - x) / p, (Y - y) / q); k = ease(1.25, .75, d); Z += k * (B - Z) + k * 1.5 * np.sin(2 * pi * (X - x) / 25) * np.sin(2 * pi * (Y - y) / 25)
x, y, p, q = rink; d = (np.hypot((X - x) / p, (Y - y) / q) - 1) * min(p, q); Z += ease(26, 1, d) * (FLOOR + .6 - Z)                     # the rink lies a little deeper than the snow
hotel = np.min([np.hypot(X - x, Y - y) for x, y in igloos], 0); Z += ease(IGLOO[0] + 16, IGLOO[0] + 2, hotel) * (B - Z)
Z = np.maximum(Z, 4.2)                                      # the game's import takes light ground under 3.4 m for slow sand
Z += ease(64, 20, R) * (TANK - Z); Z += 6 * ease(0, 40, oval(*OVAL))                                                                    # the tank's hill, and a bank round the playground
# ---- The way of the head is a shallow groove, the roads are even from side to side. Both still go up and down
for q, half, fade, keep, deep in [(ring, 8, 10, 9, 1.)] + [(p, 7, 13, 17, 0.) for p in paths]:
    d, k = cKDTree(q).query(np.stack((X, Y), -1)); z = gaussian_filter(height(*q.T), keep * 2, mode='wrap' if q is ring else 'nearest'); Z += ease(half + fade, half, d) * (z[k] - Z) - deep * ease(half + 5, 2, d)
Z += ease(56, 20, R) * (TANK - Z); Z += ease(20, 8, np.maximum(abs(X), abs(Y) - 56)) * (TANK - Z)


def level(x, y, deg, l, w, z=None, fade=14):
    """Even ground, l metres along a direction and w across."""
    global Z
    u, v = local(x, y, deg); d = np.hypot(np.maximum(0, abs(u) - l / 2), np.maximum(0, abs(v) - w / 2)); z = float(height(x, y)) if z is None else z; Z += ease(fade, 0, d) * (z - Z); return z


# ---- Tower ground
levels = [float(np.median(Z[e <= 1])) for e in regions]
for e, h in zip(regions, levels): Z += ease(13, 1, e) * (h - Z)
Z = gaussian_filter(Z, .8)

# ---- The six slopes: a smooth lane between the waves, a lip at the top that throws you onto it, and a shallow bed so you can see it from far away
UP, DOWN = .20, .58                                         # how the lip rises on the side of the rim, and how it falls on the side of the tank
tops = []
for (u, v), (n, deg, lip, h, a0, a1, foot) in zip(chutes, slopes):
    end = lip - foot; Z -= 1.3 * ease(SLOPE_W / 2 + 5, SLOPE_W / 2 - 5, abs(v)) * ease(12, 30, u) * ease(end + 2, end - 14, u)
    x, y = polar(deg, lip); top = float(bowl(x, y)) + h; tops.append(top); side = .5 * np.maximum(0, abs(v) - SLOPE_W / 2 + (12 if h > 8 else 3))
    if h > 8:                                               # the ski jump: up from the rim, down a run of 45 m, and off
        s = -u; run = np.interp(s, [-60, 0, 11, 19, 27, JUMP_TOP - 6, JUMP_TOP, JUMP_TOP + 8, JUMP_TOP + 60], [top - DOWN * 60, top, top - 2.3, top - 2.6, top - 1., top + 8.6, top + 9.6, top + 9.6, top + 9.6 - 24])
        ridge = gaussian_filter(run, 1.5) - side
    else: ridge = np.where(u <= 0, top + UP * u, top - DOWN * u) - side
    Z = np.maximum(Z, np.where(pinned, -99, ridge)); Z = Z + ease(9, 3, abs(u + 13.)) * ease(SLOPE_W / 2, SLOPE_W / 2 - 6, abs(v)) * (h < 8) * (gaussian_filter(Z, 3) - Z)
# ---- Igloos and kickers. Each one stands on its own bit of even, tilted ground
prof = np.array([(12, -.02), (10.9, .2), (9.8, .5), (8.7, .88), (7.6, 1.33), (6.5, 1.84), (5.6, 2.24), (4.2, 2.28), (0, 2.28)])[::-1].T


def fit(a, b, r0, most):
    """Even but tilted ground under a bump."""
    global Z
    q = np.hypot(X - a, Y - b); m = q < r0; P = np.c_[X[m] - a, Y[m] - b, np.ones(m.sum())]; c = np.linalg.lstsq(P, Z[m], rcond=None)[0]; k = np.hypot(*c[:2]); c[:2] *= min(1, most / max(k, 1e-9))
    Z += ease(r0 + 9, r0 - .5, q) * np.where(pinned, 0, ease(1.5, 6, pad)) * (c[0] * (X - a) + c[1] * (Y - b) + c[2] - Z); return q


for x, y in igloos: q = fit(x, y, IGLOO[0], .12); Z += np.where(pinned, 0, IGLOO[1] * np.clip(1 - (q / IGLOO[0]) ** 2, 0, 1) ** 1.25)
for x, y in kickers: q = fit(x, y, KICKER[0], .16); Z += np.where(pinned, 0, np.interp(q, *prof) * (q < 12))
# ---- Even ground under what stands upright, and where things land
x, y, t = race_out; level(x, y, t, 10, 30, None, 12); x, y, t = race_in; level(x, y, t, 14, 20, None, 20); level(*cannon, 0, 14, 14); level(*lost_ski, 0, 18, 18, None, 16)
stations = []
for q in roads: t = degrees(atan2(q[1][1] - q[0][1], q[1][0] - q[0][0])); x, y = q[0][0] - 9 * cos(radians(t)), q[0][1] - 9 * sin(radians(t)); stations.append((x, y, t)); level(x, y, t, STATION[1] + 4, STATION[0] + 6, None, 12)
# ---- Above the snowman: snow that he keeps back, 5 m wide and flat towards him. Its middle is the highest, so a car that slid down against him rolls off to either side instead of being held by the slope
x, y, r, _ = snowman; u, v = X - x, Y - y; far = np.hypot(u, v); a = abs(np.degrees(np.arctan2(u, v))); side = np.where(u > 0, height(*(np.array([x, y]) + polar(-5, r + 2))), height(*(np.array([x, y]) + polar(185, r + 2)))); top = float(height(x, y + r)) - 1.9
drift = np.where(far < 9, Z, np.minimum(np.where(far < r + 5, 999, Z), top - (top - side) * a / 95 + .6 * np.maximum(far - r - 5, 0))); near = ease(115, 90, a); Z += near * (drift - Z); near = ease(40, 30, far) * (near > 0)
for e, h in zip(regions, levels): Z[e <= 1.45] = h
# ---- Everything a car can reach is drivable, the rule for all maps
walls = np.zeros(Z.shape, bool); fixed = pinned.copy()
for a_, b_ in (cannon, lost_ski): fixed |= np.hypot(X - a_, Y - b_) < 7
Z, moved = drivable.make(Z, X[0], Y[:, 0], fixed, walls, steep=.62, deep=-99.)
Z += near * (gaussian_filter(Z, .9) - Z)

# ---- Chairlifts: a mast every 85 m or less, never on a road, the ring or a slope
ropes = []
for p, q in lifts:
    p, q = np.array(p), np.array(q); L = np.hypot(*(q - p)); n = ceil(L / 85); s = [0.]
    for k in range(1, n):
        want = L * k / n; best = min(np.arange(-26, 26.1, 1.), key=lambda e: abs(e) + 200 * (cKDTree(ring).query(p + (q - p) * (want + e) / L)[0] < 17) + 200 * (min(cKDTree(c).query(p + (q - p) * (want + e) / L)[0] for c in paths) < 12)); s.append(want + best)
    m = [p + (q - p) * k / L for k in s + [L]]; ropes.append([(float(x), float(y), float(height(x, y)) + LIFT[0]) for x, y in m])


def xyz(q): q = np.asarray(q); return np.c_[q, height(*q.T)]


def length(q): return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())


def on(label, a, b): return (label, a, b, float(height(a, b)) + .82)


def flight(k, v, l):
    """Height of a car that left a slope's lip at v km/h, l metres after the lip."""
    _, deg, lip, *_ = slopes[k]; p, q = polar(deg, lip), polar(deg, lip + 4); m = (float(height(*p)) - float(height(*q))) / 4; return float(height(*p)) + l * m - 4.905 * (1 + m * m) * (l / (v / 3.6)) ** 2


air = polar(57.5, slopes[2][2] - 24)
loot = [on('Room 3', *igloos[2]), on('Room 7', *igloos[7]), on('Room 9', *igloos[8]), on('Penalty spot', rink[0], rink[1]), ('Long jump', *air, flight(2, 68, 24) + .82), on('West lip', *polar(162.5, 231)), on('East lip', *polar(16.4, 247)),
        on('South lip', *polar(-107, 215)), on('Moguls', 12, -178), on('Under the snowman', -46, 226), on('Lost ski', *lost_ski), on('Far corner', -244, 108)]
plan = dict(extent=(X0, X1, Y0, Y1), names=names, roads=[xyz(q).tolist() for q in paths], ring=xyz(ring[::4]).tolist(), groups=[dict(name=q.name, kind=q.kind, x=q.x, y=q.y, deg=q.deg, corners=q.corners(), h=levels[i]) for i, q in enumerate(groups)], sites=sites,
            slopes=[dict(name=n, deg=deg, lip=lip, x=polar(deg, lip)[0], y=polar(deg, lip)[1], top=float(height(*polar(deg, lip))), snow=(a0, a1), foot=lip - foot, wide=SLOPE_W, line=xyz([polar(deg, k) for k in np.arange(lip, foot - .1, -2.)]).tolist()) for (n, deg, lip, h, a0, a1, foot) in slopes],
            igloos=[(*q, float(height(*q))) for q in igloos], kickers=[(*q, float(height(*q))) for q in kickers], rink=rink, ropes=ropes, stations=[(*q, float(height(*q[:2]))) for q in stations], snowman=(*snowman, float(height(*snowman[:2]))),
            cannon=(*cannon, float(height(*cannon))), catch=(*catch, float(height(*catch))), flight=FLIGHT, race_out=(*race_out, float(height(*race_out[:2]))), race_in=(*race_in, float(height(*race_in[:2]))), resets=resets, loot=loot, tank=TANK)

if __name__ == '__main__':
    Path('work').mkdir(exist_ok=True); Path('data').mkdir(exist_ok=True)
    np.savez('work/map.npz', z=Z.astype('f4'), d_road=D.astype('f4'), d_ring=K.astype('f4'), pad=pad.astype('f4')); Path('work/map.json').write_text(json.dumps(plan))
    s = np.degrees(np.arctan(np.hypot(*np.gradient(Z)))); inside = oval(*OVAL) < 0
    print('heights %.1f to %.1f, in the playground %.1f to %.1f, steepest %.1f degrees, made drivable: %.0f m2 changed by up to %.1f m' % (Z.min(), Z.max(), Z[inside].min(), Z[inside].max(), s.max(), (abs(moved) > .05).sum(), abs(moved).max()))
    print('playground: middle slope %.0f degrees, over 30 degrees on %.1f%%' % (np.median(s[inside]), 100 * (s[inside] > 30).mean()))
    for q, n in zip(plan['roads'], names): q = np.array(q); print('  %-26s %.1f m, steepest over 4 m %.1f%%, from %.0f to %.0f m high' % (n, length(q), 100 * np.max(abs(q[8:, 2] - q[:-8, 2]) / np.linalg.norm(q[8:, :2] - q[:-8, :2], axis=1)), q[0, 2], q[-1, 2]))
    for q in plan['slopes']: print('  %-26s lip at %.0f, %.0f, %.0f m high, runs %.0f m and falls %.0f m' % (q['name'], q['x'], q['y'], q['top'], q['foot'], q['top'] - q['line'][-1][2]))
    P = np.array([q[1:3] for q in sites]); lines = [('road', np.vstack(paths), 15)] + [('way of the head', ring, 13)] + [('lift', np.vstack([np.linspace(*q, 200) for q in lifts]), 8)]; bad = 0
    for i, p in enumerate(P):
        near = [(n, np.hypot(*(q - p).T).min() - m) for n, q, m in lines] + [('kicker', hypot(a - p[0], b - p[1]) - 18) for a, b in kickers] + [('igloo', hypot(a - p[0], b - p[1]) - 19) for a, b in igloos] + [('mast', hypot(q[0] - p[0], q[1] - p[1]) - 9) for l in ropes for q in l]
        for (n, deg, lip, h, a0, a1, foot) in slopes: c, s_ = cos(radians(deg)), sin(radians(deg)); u, v = p @ [c, s_], abs(p @ [-s_, c]); near.append((n, max(v - SLOPE_W / 2 - 7, foot - 7 - u, u - lip - 30)))
        for n, d in near:
            if d < 0: bad += 1; print('    square %d at %.0f, %.0f is %.0f m too close to: %s' % (i + 1, *p, -d, n))
        for j in range(i):
            if hypot(*(P[j] - p)) < 24 and not (sites[i][4] and sites[i][4] == sites[j][4]): bad += 1; print('    squares %d and %d are only %.0f m apart' % (i + 1, j + 1, hypot(*(P[j] - p))))
    for n, q in [('kicker', k) for k in kickers] + [('igloo', k) for k in igloos]:
        w = 12 if n == 'kicker' else 13.5
        for m, l, e in lines[:2]:
            d = np.hypot(*(l - q).T).min() - w - 7
            if d < 0: print('    %s at %d, %d is %.0f m too close to: %s' % (n, *q, -d, m))
        for (m, deg, lip, h, a0, a1, foot) in slopes:
            c, s_ = cos(radians(deg)), sin(radians(deg)); u, v = np.dot(q, [c, s_]), abs(np.dot(q, [-s_, c])); d = max(v - SLOPE_W / 2 - w, foot - w - u, u - lip - 30 - w)
            if d < 0: print('    %s at %d, %d is %.0f m too close to: %s' % (n, *q, -d, m))
    for q, n in zip(paths, names):
        for (m, deg, lip, h, a0, a1, foot) in slopes:
            c, s_ = cos(radians(deg)), sin(radians(deg)); u, v = q @ [c, s_], abs(q @ [-s_, c]); d = ((v < SLOPE_W / 2) & (u > foot) & (u < lip)).sum() / 2
            if d: print('  %-26s %.0f m of it lie on the %s' % (n, d, m))
    Path('data/slopes.json').write_text(json.dumps([dict(name=q['name'], lip=[round(q['x'], 2), round(q['y'], 2), round(q['top'], 2)], towards=round((q['deg'] + 180) % 360, 1), width_m=q['wide'], loaded_from_m=q['snow'][0], loaded_to_m=q['snow'][1], stops_after_m=q['foot']) for q in plan['slopes']], indent=1) + '\n')
    # The same places as a table for the game: crack and foot of each slope, the ice, and the circle that stays closest to the groove of the head and 10 m clear of everything
    rows = [f"Ski,Slope,{q['name']},{q['x'] - q['snow'][0] * cos(radians(q['deg'])):.1f},{q['y'] - q['snow'][0] * sin(radians(q['deg'])):.1f},{q['x'] - q['foot'] * cos(radians(q['deg'])):.1f},{q['y'] - q['foot'] * sin(radians(q['deg'])):.1f},{q['wide']:g},,," for q in plan['slopes']]
    x, y, a, d = rink; rows += [f'Ski,Ice,Rink,{x - a:g},{y:g},{x + a:g},{y:g},{2 * d:g},,,', f'Ski,SnowHead,Snowman,{snowman[0]:g},{snowman[1]:g},,,,,,', 'Ski,SnowRing,Way of the head,{:g},{:g},,,{:g},,,'.format(*head_circle)]
    Path('data/map_zones.csv').write_text('Map,Kind,Name,X,Y,ToX,ToY,Width,Road,FromM,ToM\n' + '\n'.join(rows) + '\n')
