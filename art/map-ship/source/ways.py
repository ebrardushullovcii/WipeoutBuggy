"""Does every way on the ship work with a new, slow car? 60 km/h, 75 with boost, and 76 and 95 for a better one.
python source/ways.py roads|places|loot|safe|sizes|net|lean   Independent parts; run them side by side."""
import sys, json; import numpy as np, numba
from math import *
from pathlib import Path
HERE = Path(__file__).resolve().parent; WORK = HERE / '..' / 'work'; sys.path[:0] = [str(HERE)]
import lean, design as d; roam = lean.roam
part = sys.argv[1]; w = roam.load(str(WORK / 'collision.npz')); w['water'] = -50. if part != 'net' else w['water']; A = roam.args(w); p = json.loads((WORK / 'map.json').read_text()); G = w['G']; lo = w['lo']; Q = np.zeros((0, 4)); NEW = (16.7, 20.8); UP = (21., 26.4); bad = 0
M = np.load(WORK / 'map.npz'); D = M['d'].astype(float); ht = lambda x, y: float(roam.ground(G, lo, x, y)); past = lambda x, y: float(D[int(round(y - d.Y0)), int(round(x - d.X0))])
WHY = ['ran out of time', 'sea', 'STOPPED', 'reached the edge', 'arrived']
def why(r): return WHY[int(r[0])] + (' by ' + (w['names'][int(r[6])] if r[6] >= 0 else 'steep ground') + ' at %.0f, %.0f' % (r[4], r[5]) if r[0] == 2 else '') + ' after %.0f m' % r[1]
def go(path, v, first=-1., limit=90, power=9., above=-99., trace=False, tilt=np.zeros(5), t0=0.):
    q = np.array(path, float)[:, :2]; t = np.full((int(limit * 60), 4), np.nan) if trace else Q
    r = roam.drive(*A, q[0, 0], q[0, 1], atan2(q[1, 1] - q[0, 1], q[1, 0] - q[0, 0]), v, limit, t, q[1:].copy(), power, first, w['soft'], w['water'], .45, above, tilt, t0); return (r, t[~np.isnan(t[:, 0])]) if trace else r
def free(x, y, deg, v, limit=6., first=-1., power=13., above=-99., tilt=np.zeros(5), t0=0.):
    t = np.full((int(limit * 60), 4), np.nan); r = roam.drive(*A, x, y, radians(deg), v, limit, t, np.zeros((0, 2)), power, first, w['soft'], w['water'], .45, above, tilt, t0); return r, t[~np.isnan(t[:, 0])]
def thin(q, gap=7.):
    o = [q[0]]
    for k in q:
        if hypot(k[0] - o[-1][0], k[1] - o[-1][1]) > gap: o.append(k)
    return [k[:2] for k in o]
def tell(good, label, text=''): global bad; bad += not good; print('  ok ' if good else ' BAD ', label, text)
def need(label, r, ok=(4,)): tell(r[0] in ok, label, why(r))
def fair(x, y): return past(x, y) < -3 and bool(roam.clear(*A, np.array([[x, y, 0.]]))[0])
def sides(x, y, far, step=30): return [a for a in range(0, 360, step) if fair(x + far * cos(radians(a)), y + far * sin(radians(a)))]
def up(label, x, y, far, share=.7, step=30):
    """Straight at a place from all sides, slowly: from how many does a new car get to its middle?"""
    k = sides(x, y, far, step); n = sum(go([(x + far * cos(radians(a)), y + far * sin(radians(a))), (x, y)], NEW[0], 8., 30)[0] == 4 for a in k); tell(n >= share * len(k), label, 'a new car gets there from %d of %d open sides' % (n, len(k)))
if part == 'roads':
    for n, q, (gx, s) in zip(p['names'], p['roads'], d.gangways):
        q = [k for k in thin(q) if hypot(k[0], k[1]) > 17]; low = (gx, s * d.gang_y(gx, -1.))
        for label, k in (('in', q), ('out', q[::-1])):
            for v in NEW: need('%s, %s, %d km/h' % (n, label, round(v * 3.6)), go(k, v, 0.))
        need('%s, up out of the sea from 1 m under water' % n, go([low] + q[1:5], NEW[0], 3.))
    need('Garage, through and out', go([(0, -50), (0, -20), (0, 20), (0, 50)], NEW[0], 0.)); need('Garage, the other way', go([(0, 50), (0, 20), (0, -20), (0, -50)], NEW[0], 0.))
    for s in (1, -1): need('In from the race, %s' % ('port' if s > 0 else 'starboard'), go([(-292, 0), (-270, 0), (-240, s * 4), (-216, s * 30 if s < 0 else s * 62), (-150, s * 82 if s > 0 else -44), (-120, 88 if s > 0 else -14)], NEW[0], 0.))
    need('To the race over the bow', go([(205, 0), (225, 22), (262, 26), (284, 6), (300, 0)], NEW[0], 0.))
    line = d.outline(8.); C = np.array([[x, y] for x, y in line]); T = np.roll(C, -1, 0) - np.roll(C, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[T[:, 1], -T[:, 0]]; N *= np.sign(np.sum(N * C, 1).mean()); net = C + 12.5 * N      # the middle of the net
    for label, k in (('one way', net), ('the other way', net[::-1])): need('A lap in the net, %s' % label, go(np.vstack([k, k[:3]]), NEW[0], 0., 200))
    T = np.load(WORK / 'collision.npz'); keep = np.array([not str(n).startswith('Ship side') for n in T['names']])[T['id']]; mids = T['tri'][keep][:, :, :2].mean(1)
    for n, q in zip(p['names'], p['roads']):
        q = np.array(q); f = [float(np.hypot(*(mids - k[:2]).T).min()) for k in q[::6] if hypot(*k[:2]) > 34]; side = []
        for a, b in zip(q[:-8:4], q[8::4]):
            if hypot(*a[:2]) < 34 or past(*a[:2]) > -8: continue
            u = (b - a)[:2] / np.hypot(*(b - a)[:2]); h = [ht(a[0] - u[1] * k, a[1] + u[0] * k) for k in np.linspace(-9.5, 9.5, 9)]; side.append(max(h) - min(h))
        tell(min(f) > 8.5 and max(side) < 2.6, '%s is wide enough for a boss (19 m):' % n, 'nearest solid piece %.1f m from its middle, side to side %.1f m at worst, %.1f in the middle' % (min(f), max(side), np.median(side)))
if part == 'places':
    up('the Wedding Cake', 126, 0, 58); up('the helipad', 246, 0, 44); up('the pool', -92, 58, 48); up('the dry pool', -92, -62, 44)
    for x, y in p['cones'] and [q[:2] for q in p['cones']]:
        k = sides(x, y, 34, 20); r = [free(x + 34 * cos(radians(a)), y + 34 * sin(radians(a)), a + 180, NEW[1], 4.)[0] for a in k]; n = sum(q[9] > 0 for q in r); tell(n >= .6 * len(k), 'kicker at %d, %d' % (x, y), 'throws you from %d of %d sides, %d stop' % (n, len(k), sum(q[0] == 2 for q in r)))
    for x, y in [q[:2] for q in p['boats']]:
        k = sides(x, y, 38, 20); r = [free(x + 38 * cos(radians(a)), y + 38 * sin(radians(a)), a + 180, NEW[1], 4.)[0] for a in k]; n = sum(q[9] > 0 for q in r); tell(n >= .6 * len(k), 'lifeboat at %d, %d' % (x, y), 'throws you from %d of %d sides, %d stop' % (n, len(k), sum(q[0] == 2 for q in r)))
    # The water slide: onto its foot, round the funnel and off its end towards the tank
    fx, fy = d.funnel[:2]; end = radians(d.SLIDE_END); last = d.SLIDE_RISE / d.SLIDE_UP; st = lambda m: (fx + d.SLIDE_R * cos(end - (last - m) / d.SLIDE_R), fy + d.SLIDE_R * sin(end - (last - m) / d.SLIDE_R)) if m <= last else (fx + d.SLIDE_R * cos(end) - sin(end) * (m - last), fy + d.SLIDE_R * sin(end) + cos(end) * (m - last))
    a, b = np.array(st(0.)), np.array(st(3.)); u = (a - b) / np.hypot(*(a - b)); run = [tuple(a + u * k) for k in (34, 22, 10)]
    for v in NEW + UP:
        r, t = go(run + [st(m) for m in np.arange(0, last + d.SLIDE_OUT + 1, 6.)] + [(-60, 0)], v, trace=True); top = t[np.argmax(t[:, 2])]; far = t[t[:, 0] > st(last + d.SLIDE_OUT)[0]]; land = next((q for q in far if q[2] < ht(q[0], q[1]) + .3), far[-1] if len(far) else t[-1])
        tell(top[2] > d.DECK + d.SLIDE_RISE - 1 and r[0] != 2, 'water slide, %d km/h' % round(v * 3.6), '%.0f m up, lands %.0f m past its end, %s' % (top[2] - d.DECK, land[0] - st(last + d.SLIDE_OUT)[0], why(r)))
    for v in NEW + UP:                                                  # over the dry pool from its ramp
        r, t = free(-92, -138, 90, v, 5.); f = t[(t[:, 1] > -90) & (t[:, 1] < -40)]; over = (f[:, 2] - [ht(x, y) for x, y in f[:, :2]]).max(); tell(r[0] != 2, 'high dive, %d km/h' % round(v * 3.6), 'at most %.1f m above the dry pool, longest jump %.0f m' % (over, r[7]))
    C = p['cabins']; row = C[:4]
    for s, row in ((1, C[:4]), (-1, C[4:])):                            # roof to roof along the row, downhill, starting from the middle
        for v in NEW + UP:
            x, y, z, a = row[0]; path = [(q[0], q[1]) for q in row]; r, t = go(path, v, -1., 12., above=z, trace=True); hit = [t[np.hypot(t[:, 0] - q[0], t[:, 1] - q[1]) < 6.5][:, 2] for q in row]; n = sum(len(h) > 0 and h.max() > q[2] - .5 for h, q in zip(hit, row)); tell(n >= 3 and r[0] != 2, 'cabin roofs, %s, %d km/h' % ('port' if s > 0 else 'starboard', round(v * 3.6)), '%d of 4 roofs, %s' % (n, why(r)))
    n = k = 0
    for x, y, z, a in C:                                                # from the stern deck up over a roof and down on the other side
        for v in NEW:
            c, s = cos(radians(a)), sin(radians(a)); r, t = free(x - 34 * c, y - 34 * s, a, v, 5.); m = t[np.hypot(t[:, 0] - x, t[:, 1] - y) < 6]; k += 1; n += len(m) > 0 and m[:, 2].max() > z - .5 and r[0] != 2
    tell(n >= .7 * k, 'from the stern deck over the cabins', '%d of %d' % (n, k))
    x, y, r, f = p['bottle']; tx, ty = p['catch']; T = p['flight_seconds']; u = ((tx - x) / T, (ty - y) / T, (ht(tx, ty) - f) / T + 9.81 * T / 2); hit = None
    for s in np.arange(.4, T - .05, .02):
        a = np.array([x + u[0] * s, y + u[1] * s, f + u[2] * s - 4.905 * s * s]); q = roam.ray(w['T'], w['start'], w['items'], w['m'], lo, a, np.array([1., 0, 0]), 3.)
        if q[1] >= 0 or a[2] < ht(a[0], a[1]) + .5: hit = (round(float(s), 2), a.round(1).tolist()); break
    tell(hit is None or hit[0] > T - .5, 'the bottle\'s flight', 'clear, %.0f m far and %.0f m high' % (hypot(tx - x, ty - y), u[2] ** 2 / 19.62) if hit is None or hit[0] > T - .5 else 'HITS %s' % (hit,)); up('into the bottle\'s trigger', x, y, 30, .5)
if part == 'loot':
    few = 0
    for name, x, y, z in p['loot']:
        ok = []
        for v in (13.,) + NEW + UP:
            done = False
            for a in np.arange(0, 360, 15):
                for back in (25, 45, 75):
                    sx, sy = x - back * cos(radians(a)), y - back * sin(radians(a))
                    if abs(sx) > 390 or abs(sy) > 230 or past(sx, sy) > d.NET - 6 or not roam.clear(*A, np.array([[sx, sy, 0.]]))[0]: continue
                    r, t = free(sx, sy, a, v, 7.); done = bool(((np.hypot(t[:, 0] - x, t[:, 1] - y) < 2.6) & (abs(t[:, 2] + .82 - z) < 2.2)).any())
                    if done: break
                if done: break
            if done: ok.append(round(v * 3.6))
        few += bool(ok) and ok[0] <= 75; tell(bool(ok), 'chest: ' + name, ok or 'NOT REACHED')
    print('     a new car reaches %d of %d' % (few, len(p['loot'])))
if part == 'safe':
    g = np.random.default_rng(3)
    for name, lo_, hi, count in (('on deck', -999, -4, 1500), ('in the net', 2, 21, 500)):
        n = k = 0; where = []
        while n < count:
            x, y = g.uniform(-330, 336), g.uniform(-172, 172)
            if not lo_ < past(x, y) < hi or not roam.clear(*A, np.array([[x, y, 0.]]))[0]: continue
            n += 1; ok = any(free(x, y, a, NEW[0], 9., 0., 9.)[0][1] > 40 for a in [g.uniform(0, 360)]); r = 0 if ok else free(x, y, g.uniform(0, 360), NEW[0], 9., 0., 9.)[0]      # a driver tries another direction when the first one ends at a wall
            if not ok and r[1] < 40: k += 1; where.append((round(x), round(y)))
        tell(k <= .02 * n, 'starting from rest %s' % name, '%d of %d don\'t get 40 m far in two tries %s' % (k, n, where[:6]))
    n = k = 0; where = []; line = d.outline(6.)
    for x, y in line:                                                   # out of the net, straight back up to the deck
        l = hypot(x - np.clip(x, -200, 170), y); ux, uy = (x - np.clip(x, -200, 170)) / l, y / l; sx, sy = x + ux * 12, y + uy * 12
        if not roam.clear(*A, np.array([[sx, sy, 0.]]))[0]: continue
        n += 1; r = go([(sx, sy), (x - ux * 14, y - uy * 14)], NEW[0], 0., 15); k += r[0] != 4
        if r[0] != 4: where.append((round(x), round(y)))
    tell(k <= .02 * n, 'from the bottom of the net back onto the deck, from rest', '%d of %d fail %s' % (k, n, where[:6]))
    h = [(i, round(q[0]), round(q[1])) for i, q in enumerate(p['resets'], 1) if not roam.clear(*A, np.array([[q[0], q[1], 0.]]))[0] or min(max(abs(q[0] - s[1]), abs(q[1] - s[2])) for s in p['sites']) < 7]; tell(not h, 'reset points with room', h or '%d of %d' % (len(p['resets']), len(p['resets'])))
    print('     tower squares near every road: within 20 m, within 30 m, of those in the last third')
    for n, q in zip(p['names'], p['roads']):
        q = np.array(q)[:, :2]; near = [(float(np.hypot(*(q - [x, y]).T).min()), float(np.hypot(*(q[len(q) * 2 // 3:] - [x, y]).T).min())) for _, x, y, _, _ in p['sites']]; got = (sum(a <= 20 for a, b in near), sum(a <= 30 for a, b in near), sum(b <= 30 for a, b in near)); tell(got[0] >= 6 and got[1] >= 8 and got[2] >= 3, n, got)
    # Room for a tower anywhere: an 8 m square with less than 1.5 m between its lowest and highest point, 3 m clear of anything solid
    from scipy.ndimage import maximum_filter, minimum_filter
    Z = M['z'].astype(float); flat = maximum_filter(Z, 9) - minimum_filter(Z, 9) < 1.5; Y, X = np.mgrid[d.Y0:d.Y1 + 1, d.X0:d.X1 + 1].astype(float); deck = D < -4; T = np.load(WORK / 'collision.npz'); keep = np.array([not str(n).startswith(('Ship side', 'Arch', 'LOCK')) for n in T['names']])[T['id']]
    solid = np.zeros(Z.shape, bool); tri = T['tri'][keep]; q = (tri[:, None] * np.array([(a / 6, b / 6, 1 - a / 6 - b / 6) for a in range(7) for b in range(7 - a)])[None, :, :, None]).sum(2).reshape(-1, 3); solid[np.clip(np.round(q[:, 1] - d.Y0).astype(int), 0, Z.shape[0] - 1), np.clip(np.round(q[:, 0] - d.X0).astype(int), 0, Z.shape[1] - 1)] = True
    ok = flat & ~maximum_filter(solid, 13); near = deck & (np.hypot(X, Y) < 150); print('     tower room: %.0f%% of the deck, %.0f%% within 150 m of the tank' % (100 * ok[deck].mean(), 100 * ok[near].mean()))
if part == 'sizes':
    from scipy.ndimage import distance_transform_edt, label
    f = np.load(WORK / 'collision.npz'); T = f['tri'].astype(float); I = f['id']; names = [str(n) for n in f['names']]; s = .25; nx, ny = int((d.X1 - d.X0) / s) + 1, int((d.Y1 - d.Y0) / s) + 1; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    pts = []; own = []; flat = []
    for t, i, n in zip(T, I, N):
        k = max(1, int(ceil(max(np.linalg.norm(t[a] - t[b]) for a, b in ((0, 1), (1, 2), (2, 0))) / .22))); a, b = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); m = a + b <= k; a, b = a[m] / k, b[m] / k; q = t[0] + a[:, None] * (t[1] - t[0]) + b[:, None] * (t[2] - t[0]); pts.append(q); own.append(np.full(len(q), i)); flat.append(np.full(len(q), n[2]))
    P, own, flat = np.vstack(pts), np.concatenate(own), np.concatenate(flat); from scipy.ndimage import map_coordinates
    h = P[:, 2] - map_coordinates(M['z'].astype(float), [P[:, 1] - d.Y0, P[:, 0] - d.X0], order=1, mode='nearest'); i, j = np.round((P[:, 0] - d.X0) / s).astype(int), np.round((P[:, 1] - d.Y0) / s).astype(int); board = map_coordinates(D, [P[:, 1] - d.Y0, P[:, 0] - d.X0], order=1, mode='nearest') < d.NET - 1.5
    # Low ceilings: the underside of something above ground a car can stand on
    # Gaps: can the widest and longest car get everywhere? Walls count between 0.5 and 4 m above the ground
    wall = np.zeros((ny, nx), bool); m = (h > .5) & (h < 4.05) & (abs(flat) < .64); wall[np.clip(j[m], 0, ny - 1), np.clip(i[m], 0, nx - 1)] = True; Y, X = np.mgrid[0:ny, 0:nx]; big = map_coordinates(D, [Y.ravel()[::1] * s, X.ravel()[::1] * s], order=1).reshape(ny, nx) < d.NET - 2; far = distance_transform_edt(~wall) * s; open_ = big & ~wall
    for car, r in (('buggy', 1.2), ('tow truck', 1.65), ('monster truck', 1.85), ('ice cream truck', 1.9), ('a car 5 m wide', 2.5), ('a boss 10 m wide', 5.)):
        L, n = label(open_ & (far > r)); size = np.bincount(L.ravel())[1:] * s * s; main = size.max(); lost = [(round(v), *(np.argwhere(L == k + 1).mean(0)[::-1] * s + (d.X0, d.Y0)).round().astype(int).tolist()) for k, v in enumerate(size) if v != main and v > 4]; print('     %-17s gets to %.1f%% of the open deck in one piece%s' % (car, 100 * main / size.sum(), ', shut off: m2, x, y %s' % lost[:6] if lost else ''))
        if r == 1.2:                                                    # low ceilings a car can really get under: the monster truck with weapons is 4.05 m high
            inb = np.clip(j, 0, ny - 1), np.clip(i, 0, nx - 1); under = (flat < -.3) & (h > .5) & (h < 4.1) & board & (L[inb] == size.argmax() + 1); found = {}
            m_ = radians(1) * d.SLIDE_R * ((np.degrees(np.arctan2(P[:, 1] - d.funnel[1], P[:, 0] - d.funnel[0])) - d.SLIDE_END) % 360 - 360) + d.SLIDE_RISE / d.SLIDE_UP; m0 = d.SLIDE_FOOT / d.SLIDE_UP          # metres along the slide
            under &= ~((m_ > m0 - 2.2) & (m_ < m0 + 10.5) & (abs(np.hypot(P[:, 0] - d.funnel[0], P[:, 1] - d.funnel[1]) - d.SLIDE_R) < d.SLIDE_W / 2 + 1.1))          # inside the solid block below the slide's foot
            for q, o, v in zip(P[under], own[under], h[under]): found.setdefault(names[o], []).append((v, q[0], q[1]))
            for n_, q in found.items(): print('     low ceiling: %s, %.1f m2, lowest %.1f m at %.0f, %.0f' % (n_, len(set((round(a * 2), round(b * 2)) for _, a, b in q)) / 4, *min(q)))
            tell(not found, 'headroom of 4.1 m everywhere a car gets')
        if r < 2.: inner = [q for q in lost if not any(hypot(q[1] - x, q[2] - y) < 9 for x, y, *_ in d.cabins) and hypot(q[1] - d.funnel[0], q[2] - d.funnel[1]) > d.funnel[2] and hypot(q[1] - d.bottle[0], q[2] - d.bottle[1]) > 28 and abs(hypot(q[1], q[2])) > 14]; tell(not inner, '%s: no place it can\'t leave' % car, inner)
    g = [ht(0, y) for y in np.arange(-14, 15, 1.)]; print('     garage: 11.0 m wide, %.1f m high at the lowest' % (d.DECK + .8 + 9 - max(g)))
    # Holes: the deck, net and gangways are one closed surface, and the hull's rail closes its rim
    ship = M['ship']; Z = M['z'].astype(float); mid = D < d.NET - 1; Yg, Xg = np.mgrid[d.Y0:d.Y1 + 1, d.X0:d.X1 + 1]; mid &= np.hypot(Xg - d.funnel[0], Yg - d.funnel[1]) > d.funnel[2] + 1
    for x, y, z, a in d.cabins: mid &= np.hypot(Xg - x, Yg - y) > 9.5
    tell(np.isfinite(Z).all() and Z[mid].min() > 0, 'no hole in the ground', 'lowest ground on board %.1f m above the sea' % Z[mid].min())
    st = max(abs(np.diff(Z, axis=k))[(mid[1:] & mid[:-1]) if k == 0 else (mid[:, 1:] & mid[:, :-1])].max() for k in (0, 1)); tell(st < 1.3, 'no crack in the ground', 'biggest step between two points 1 m apart %.2f m' % st)
    worst = 0; miss = []; hull = [names.index('Ship side')]; line = d.outline(1.)
    for x, y in line:
        l = hypot(x - np.clip(x, -200, 160), y); u = np.array([(x - np.clip(x, -200, 160)) / l, y / l]); q = np.array([x, y]); z = None; e = d.NET / max(.2, 1)
        for k in np.arange(16, 40, .25):
            r = q + u * k; D1 = map_coordinates(D, [[r[1] - d.Y0], [r[0] - d.X0]], order=1)[0]
            if any(abs(r[0] - a) < d.GANG_W / 2 + 4 for a, sgn in d.gangways): break
            if D1 > d.NET + 2: break
            f_ = roam.floor_at(w['T'], w['N'], w['start'], w['items'], w['m'], lo, G, r[0], r[1], z if z is not None else ht(*r) + .3)[0]
            if z is not None and z - f_ > .8: miss.append((round(r[0]), round(r[1]))); break
            z = f_
    tell(not miss, 'the rim is closed all the way round', miss[:8] or 'checked every metre')
if part == 'net':
    from roll import starts; S = starts(w, 1500); line = d.outline(2.)
    for v in NEW + UP:
        stay = caught = over = 0; land = []
        for x, y, a in S:
            r, t = free(x, y, degrees(a), v, 25.); j, i = np.round(t[:, 1] - d.Y0).astype(int), np.round(t[:, 0] - d.X0).astype(int); e = D[j, i]; low = t[:, 2] - np.array(M['z'][j, i])
            if e.max() < 3: stay += 1; continue
            if ((e > 3) & (e < 22) & (low < 2.5)).any(): caught += 1
            else: over += 1
        n = len(S); print('     %d km/h without steering for 25 s: %.0f%% stay on deck or stop, %.0f%% touch the net first, %.0f%% fly right over it' % (round(v * 3.6), 100 * stay / n, 100 * caught / n, 100 * over / n)); 
        if v == NEW[0]: tell(over < .1 * n, 'the net catches a new car')
    n = k = 0; spots = []
    for x, y in d.outline(4.):                                          # the throw back: 40 m towards the middle, 9 m up
        l = hypot(x - np.clip(x, -200, 170), y); ux, uy = (x - np.clip(x, -200, 170)) / l, y / l; a = np.array([x + 12 * ux, y + 12 * uy]); b = a - 40 * np.array([ux, uy]); n += 1; ok = roam.clear(*A, np.array([[*b, 0.]]))[0]; za, zb = ht(*a), ht(*b); peak = max(za, zb) + 9; tu, td = sqrt(2 * (peak - za) / 9.81), sqrt(2 * (peak - zb) / 9.81)
        for s in np.linspace(.05, .97, 60): t = s * (tu + td); q = np.array([*(a + (b - a) * s), za + 9.81 * tu * t - 4.905 * t * t + .8]); ok = ok and roam.ray(w['T'], w['start'], w['items'], w['m'], lo, q, np.array([-ux, -uy, 0.]), 1.5)[1] < 0 and q[2] > ht(q[0], q[1])
        ok = ok or any(hypot(b[0] - q[0], b[1] - q[1]) < 17 for q in p['boats']); k += not ok          # a lifeboat is a ramp, so landing on it is fine
        if not ok: spots.append((round(x), round(y)))
    tell(k < .1 * n, 'the net\'s throw, 40 m back and 9 m up', 'lands freely from %d of %d places around the ship. Not from: %s' % (n - k, n, spots[::3][:12]))
if part == 'lean':
    how = lean.CYCLE.copy(); peak = how[2] + how[3] / 2; big = how.copy(); big[0] = radians(lean.LEAN['event_degrees']); full = how[2]                       # the moment it is over completely
    for n, q in zip(p['names'], p['roads']):
        q = [k for k in thin(q) if hypot(k[0], k[1]) > 17]
        for label, h in (('6 degrees', how), ('12 degrees', big)): r = [go(k, NEW[0], 0., tilt=h, t0=t) for k in (q, q[::-1]) for t in (0., 8., 45., 53.)]; tell(all(a[0] == 4 for a in r), '%s while the ship leans %s' % (n, label), '%d of %d drives arrive' % (sum(a[0] == 4 for a in r), len(r)))
    g = np.random.default_rng(8); W = {}
    for v in (NEW[0], UP[1]):
        for label, h in (('6', how), ('12', big)):
            off = []; air = []
            for _ in range(1500):
                x, y = g.uniform(-190, 190), g.uniform(-60, 60); a = 0. if g.random() < .5 else 180.
                if not fair(x, y): continue
                r0, t0 = free(x, y, a, v, 3.); r1, t1 = free(x, y, a, v, 3., tilt=h, t0=full)
                if r0[0] == 0 and r1[0] == 0 and r0[3] == r1[3] == 0: off.append(abs(t1[-1][1] - t0[-1][1]))
            print('     %d km/h along the ship, no steering, leaning %s degrees: %.1f m to the side after 3 s in the middle, 9 in 10 below %.1f m (%d drives)' % (round(v * 3.6), label, np.median(off), np.percentile(off, 90), len(off)))
    # The Ice Cube, 12 degrees, for as long as a wave takes, starting on either side of its trough
    from scipy.ndimage import uniform_filter
    H = uniform_filter(M['z'].astype(float), 13); S = np.array([q[1:3] for q in p['sites']]); R = np.vstack([np.array(q)[:, :2] for q in p['roads']]); K = np.array([q[:2] for q in p['cones'] + p['boats']]); x, y, size, rub = d.ICE
    q = np.vstack([lean.slide(H, d.X0, d.Y0, [(x + k, y)], lean.LEAN['event_degrees'], t0=t, limit=180., drag=rub, air=.05)[:, 0] for k in (-4, 0, 4) for t in (0., 45.)]); f = lambda P: min(float(np.hypot(*(P - k).T).min()) for k in q); far = max(past(a, b) for a, b in q)
    tell(f(S) > 25 and far < -10 and f(K) > 14, 'the Ice Cube slides', 'from y %.0f to y %.0f between x %.0f and %.0f. Closest to a tower square %.0f m, a road %.0f m, a ramp %.0f m, the edge %.0f m, the tank %.0f m' % (q[:, 1].min(), q[:, 1].max(), q[:, 0].min(), q[:, 0].max(), f(S), f(R), f(K), -far, np.hypot(*q.T).min()))
print(part, 'PROBLEMS', bad)
