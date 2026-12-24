"""Does the trick work on this ground? Belts carry whoever stands on them, and a button turns one around.

  python source/belts.py        after shapes.py and ground.py. Takes two to three minutes

Surfers walk by the game's own rule (Crowd.cpp and CrowdWalk.cpp): they come out of a hall, a quarter stays on the road, the others leave it
after 3 to 50% of the way, go to one of 16 gates round the tank and then to the tank. Four questions:
  1  how many surfers ever ride a belt, and how much sooner do they arrive
  2  what does one press of a button do to a crowd, with different rules
  3  what does a belt do to a car: along it, against it, across it
  4  does a belt ever hold somebody forever"""
import design, gzip, json, re, struct, types
from concurrent.futures import ProcessPoolExecutor
from math import *
from pathlib import Path
import numpy as np, grid, roam
plan = json.load(open('work/map.json')); PACE, REACH, DT = 4., 36., .1
X0, X1, Y0, Y1 = plan['extent']; roads = [np.array(q)[:, :2] for q in plan['roads']]; along = [np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))] for q in roads]
SITES = np.array([k[1:3] for k in plan['sites']])
RULES = {'as planned: only whoever stands on it': False, 'nobody gets off a belt that runs their way': True}
BACK = {'they walk on against it, 5 m/s, 10 s': (PACE, 5., 10.), 'they sit down, 5 m/s, 10 s': (0., 5., 10.), 'they sit down, 9 m/s, 10 s': (0., 9., 10.)}


def ways():
    """Metres to the tank and to each of the 16 gates, from everywhere."""
    b = gzip.decompress(Path('data/ground-airport.bin.gz').read_bytes()); _, _, nx, ny, _, x0, y0, _ = struct.unpack('<4s7i', b[:32]); H = np.frombuffer(b, '<i2', nx * ny, 32).reshape(ny, nx) / 100.; shut = np.frombuffer(b, 'u1', nx * ny, 32 + 2 * nx * ny).reshape(ny, nx) > 0
    y, x = np.mgrid[0:ny, 0:nx] + .5; x += x0 / 100; y += y0 / 100; no = np.zeros((4, ny, nx), bool); wet = np.zeros((ny, nx), bool); G = [(80 * cos(tau * k / 16), 80 * sin(tau * k / 16)) for k in range(16)]
    D = np.array([grid.walk(H, shut, wet, np.hypot(x - a, y - b_) < r, no) for a, b_, r in [(0, 0, 12.)] + [(*g, 1.5) for g in G]]); D[~np.isfinite(D)] = 999
    np.savez('work/ways.npz', D=D.astype('f4'), G=G)


class Crowd:
    """People from one hall. starts: when each comes out."""
    lets_go = True
    def __init__(s, road, starts, stay, belts=True, seed=1):
        w = np.load('work/ways.npz'); s.D, s.G = w['D'], w['G']; s.road, s.t0, s.n = road, np.array(starts, float), len(starts); g = s.g = np.random.default_rng(seed); q, L = roads[road], along[road][-1]; s.at = np.zeros(s.n); s.off = g.uniform(-3.5, 3.5, s.n); s.free = np.zeros(s.n, bool); s.leave = np.full(s.n, 1e9); s.gate = np.full(s.n, -1)
        for k in range(0, s.n, 8):                          # eight share a plan
            if g.random() < .75: l = L * g.uniform(.03, .5); s.leave[k:k + 8] = l + g.uniform(-4, 4, len(s.leave[k:k + 8])); s.gate[k:k + 8] = s.pick(l)
        s.belts = [(i, *design.belts[i][2:4]) for i in range(len(design.belts)) if design.belts[i][1] == road] if belts else []
        if stay:
            for i, a, b in s.belts: m = (s.leave > a) & (s.leave < b); s.leave[m] = b
        s.x, s.y = q[0, 0] + 0 * s.at, q[0, 1] + 0 * s.at; s.rode = np.zeros(s.n); s.done = np.full(s.n, np.nan); s.T = 0.; s.tick = 0; s.back = {}; s.vx, s.vy, s.who = design.on_belt(*np.meshgrid(np.arange(X0, X1 + 1.), np.arange(Y0, Y1 + 1.))) if belts else (0, 0, np.full((Y1 - Y0 + 1, X1 - X0 + 1), -1)); s.near = np.zeros((s.n, len(plan['sites'])))

    def far(s, k, x, y): return s.D[k, np.clip((y - Y0).astype(int), 0, Y1 - Y0 - 1), np.clip((x - X0).astype(int), 0, X1 - X0 - 1)]

    def pick(s, l):
        q = roads[s.road][np.searchsorted(along[s.road], l)]; one = lambda k, p: float(s.far(np.array(k), np.array(p[0]), np.array(p[1]))); direct = one(0, q); mine = atan2(q[1], q[0]); c = []
        for k, p in enumerate(s.G, 1): turn = abs(degrees((atan2(p[1], p[0]) - mine + pi) % tau - pi)); c.append(0. if one(k, q) + one(0, p) > 1.7 * direct + 40 else 1 - .6 * turn / 180)
        return s.g.choice(16, p=np.array(c) / sum(c)) if sum(c) else -1

    def step(s):
        """A tenth of a second for everybody."""
        s.T += DT; live = (s.t0 <= s.T) & np.isnan(s.done); q, S = roads[s.road], along[s.road]; road = live & ~s.free; walk = np.full(s.n, PACE); push = np.zeros(s.n)
        for i, a, b in s.belts:
            m = road & (s.at >= a) & (s.at <= b); push[m] = design.SPEED
            if i in s.back: walk[m] = s.back[i][0]; push[m] = -s.back[i][1]
            s.rode[m] += abs(push[m]) * DT
        s.at = np.where(road, np.maximum(s.at + (walk + push) * DT, 0), s.at); m = road; k = np.interp(s.at[m], S, np.arange(len(q))); j = np.clip(k.astype(int), 0, len(q) - 2); d = q[j + 1] - q[j]; d /= np.linalg.norm(d, axis=1)[:, None]; p = q[j] + (k - j)[:, None] * (q[j + 1] - q[j]); s.x[m] = p[:, 0] - d[:, 1] * s.off[m]; s.y[m] = p[:, 1] + d[:, 0] * s.off[m]
        s.free |= road & (s.at >= s.leave); f = live & s.free; x, y = s.x[f], s.y[f]; g = s.gate[f].copy(); g[(g >= 0) & (s.far(g + 1, x, y) < 14)] = -1; s.gate[f] = g; k = g + 1; h = 2.5; way = np.stack([s.far(k, x - h, y) - s.far(k, x + h, y), s.far(k, x, y - h) - s.far(k, x, y + h)], 1); big = np.abs(way).max(1) > 30                 # beside something solid: to the lowest square around them, like Escape() in the game
        if big.any(): a = np.arange(16) * tau / 16; e = np.stack([np.cos(a), np.sin(a)], 1); low = np.array([s.far(k[big], x[big] + 1.6 * u, y[big] + 1.6 * v) for u, v in e]).argmin(0); way[big] = e[low]
        way /= np.linalg.norm(way, axis=1)[:, None] + 1e-9; plain = way
        a = radians(30) * np.sin(s.T * .45 + np.nonzero(f)[0] * 1.7) * (np.hypot(x, y) > 37) * ~big; c, z = np.cos(a), np.sin(a); way = np.stack([way[:, 0] * c - way[:, 1] * z, way[:, 0] * z + way[:, 1] * c], 1); v = way * PACE; on = s.who[np.clip((y - Y0).round().astype(int), 0, Y1 - Y0), np.clip((x - X0).round().astype(int), 0, X1 - X0)]
        for i in set(on[on >= 0].tolist()):
            m = on == i; j_, i_ = (y[m] - Y0).round().astype(int), (x[m] - X0).round().astype(int); b = np.stack([s.vx[j_, i_], s.vy[j_, i_]], 1); v[m] = v[m] + b if i not in s.back else v[m] * s.back[i][0] / PACE - b * s.back[i][1] / design.SPEED; r = np.nonzero(f)[0][m]; s.rode[r] += design.SPEED * DT
            if s.lets_go and i not in s.back: s.gate[r[(plain[m] * b).sum(1) < -.5 * design.SPEED]] = -1          # nobody gets anywhere against a belt, so they give up on that gate and go straight to the tank
        s.x[f] += v[:, 0] * DT; s.y[f] += v[:, 1] * DT; s.done[live & (np.hypot(s.x, s.y) < 17.2)] = s.T
        s.tick += 1
        if s.tick % 5 == 0: s.near += (np.hypot(s.x[:, None] - SITES[:, 0], s.y[:, None] - SITES[:, 1]) < REACH) * live[:, None] * DT * 5

    def on(s, i): a, b = design.belts[i][2:4]; return (s.t0 <= s.T) & np.isnan(s.done) & (np.where(s.free, s.who[(s.y - Y0).round().astype(int), (s.x - X0).round().astype(int)] == i, (s.at >= a) & (s.at <= b)))


def ride(job):
    road, stay, belts = job; c = Crowd(road, np.linspace(0, 60, 400), stay, belts)
    while np.isnan(c.done).any() and c.T < 260: c.step()
    return (c.rode > 5).mean(), c.rode.mean(), np.nanmean(c.done - c.t0), np.isnan(c.done).sum()


def held(job):
    """A belt that runs toward the tank can hold whoever wants to a gate on the other side. How many never arrive?"""
    road, seed, Crowd.lets_go = job; c = Crowd(road, np.sort(np.random.default_rng(seed).uniform(0, 60, 240)), False, True, 1000 + seed)
    while np.isnan(c.done).any() and c.T < 240: c.step()
    Crowd.lets_go = True; return np.isnan(c.done).sum()


def press(job):
    """64 people come out within 16 seconds. The button is pressed once, when most of them are on the belt."""
    belt, stay, rule, seed = job; road = design.belts[belt][1]; best = None; start = np.sort(np.random.default_rng(seed).uniform(0, 16, 64)); c = Crowd(road, start, stay, True, seed); count = []
    while np.isnan(c.done).any() and c.T < 200: c.step(); count.append(c.on(belt).sum())
    base, seen = c.done, c.near; when = (int(np.argmax(count)) + 1) * DT; c = Crowd(road, start, stay, True, seed); caught = moved = 0
    while np.isnan(c.done).any() and c.T < 300:
        if abs(c.T - when) < DT / 2: caught = c.on(belt); before = np.hypot(c.x, c.y); c.back = {belt: BACK[rule][:2]}
        if c.back and c.T > when + BACK[rule][2]: moved = (np.hypot(c.x, c.y) - before)[caught]; c.back = {}
        c.step()
    gain = (c.near - seen).sum(0); return caught.mean(), np.mean(moved), np.nanmean(c.done - base), gain.max(), seen.sum(0)[gain.argmax()]


def on_wheels(scale=1.):
    """The coast's test car on ground that moves. Its tyres need about a third of a second to take on the belt's speed, and it keeps that speed in the air."""
    X, Y = np.meshgrid(np.arange(X0, X1 + 1.), np.arange(Y0, Y1 + 1.)); vx, vy, _ = design.on_belt(X, Y); text = (design.HERE.parents[1] / 'map-coast/source/roam.py').read_text(encoding='utf8').replace('cache=True', '')
    swap = [('dt=1/60.;c,s', 'bx=0.;by=0.;dt=1/60.;c,s'), ('  x+=c*v*dt;y+=s*v*dt;dist', '  if not air:\n   jj=min(max(int(y-lo[1]+.5),0),BX.shape[0]-1);ii=min(max(int(x-lo[0]+.5),0),BX.shape[1]-1);bx+=(BX[jj,ii]-bx)*dt/.35;by+=(BY[jj,ii]-by)*dt/.35\n  x+=(c*v+bx)*dt;y+=(s*v+by)*dt;dist'), ('vz+=(v*slope-vz)*.45', 'vz+=((v+bx*c+by*s)*slope-vz)*.45')]
    for a, b in swap: assert text.count(a) == 1, a; text = text.replace(a, b)
    car = types.ModuleType('car'); car.BX, car.BY = vx * scale, vy * scale; exec(compile(text, 'roam on belts', 'exec'), car.__dict__); return car


def wheels(scale):
    car = on_wheels(scale); w = car.load('work/collision.npz'); A = car.args(w); out = {}
    for v in (16.7, 26.4):
        for i in range(len(design.belts)):
            q = design.strip(i)[::14]; hx, hy, hd = design.hump(i)
            for d, k, turn in (('with it', q, 0.), ('against it', q[::-1], pi)):
                a = atan2(*(k[1] - k[0])[::-1]); t = np.full((2400, 4), np.nan); r = car.drive(*A, *k[0], a, v, 40, t, k[1:].copy(), 13., -1., w['soft'], w['water']); a = radians(hd) + turn; j = car.drive(*A, hx - 22 * cos(a), hy - 22 * sin(a), a, v, 3.5, t, np.zeros((0, 2)), 13., -1., w['soft'], w['water']); out[d, i, v] = (r[8] / 60 if r[0] == 4 else np.nan, j[7], j[0])
            q = design.strip(i); k = len(q) // 2; n = q[k + 1] - q[k]; n /= np.linalg.norm(n); a = atan2(n[0], -n[1]); p = q[k] - 11 * np.array([cos(a), sin(a)]); t = np.full((90, 4), np.nan); car.drive(*A, *p, a, v, 22 / v, t, np.zeros((0, 2)), 13., -1., w['soft'], w['water']); t = t[~np.isnan(t[:, 0])]; out['across', i, v] = (float(np.dot(t[-1, :2] - p, n)), 0, 0)
    g = np.random.default_rng(5); S = np.c_[g.uniform(-300, 300, 16000), g.uniform(-250, 250, 16000), g.uniform(0, tau, 16000)]; S = S[(np.hypot(S[:, 0] / 300, S[:, 1] / 250) < 1)]; S = S[car.clear(*A, S)][:4000]
    for v in (16.7, 21.): r = car.batch(*A, S, v, 25, w['soft'], w['water']); out['stopped', v] = 100 * (r[:, 0] == 2).mean()
    return out


if __name__ == '__main__':
    ways()
    with ProcessPoolExecutor(4) as pool:
        cars = [pool.submit(wheels, k) for k in (0., 1., -1.)]; print('1  WHO RIDES, 400 surfers from each hall')
        for name, stay in RULES.items():
            for r, a, b in zip(range(4), pool.map(ride, [(r, stay, True) for r in range(4)]), pool.map(ride, [(r, stay, False) for r in range(4)])): print('   %-44s Hall %s: %3.0f%% ride, %3.0f m on average. On foot for %.0f s, without belts %.0f s%s' % (name, 'ABCD'[r], 100 * a[0], a[1], a[2], b[2], '' if not a[3] + b[3] else ', %d and %d never arrive' % (a[3], b[3])))
        print('2  ONE PRESS, 64 surfers within 16 s, six crowds for each belt')
        for rule in BACK:                                   # by the first rule. The second one hardly changes these numbers
            for what, own in (('arrivals', range(4)), ('transfer', (4, 5))): q = np.array(list(pool.map(press, [(i, False, rule, k) for i in own for k in range(6)]))); print('   %-38s %s: catches %2.0f%%, takes them %2.0f m farther from the tank, everybody arrives %4.1f s later. Best tower square: %+4.0f surfer-seconds in reach, from %.0f' % (rule, what, *(q.mean(0) * [100, 1, 1, 1, 1])))
        off, on, back = [f.result() for f in cars]; print('3  A CAR ON THE BELTS')
        for v in (16.7, 26.4):
            m = lambda o, d, k: np.nanmedian([o[d, i, v][k] for i in range(len(design.belts))]); print('   %.0f km/h: along a whole belt %.1f s with it, %.1f s standing still, %.1f s against it. Off its hump you fly %.0f, %.0f and %.0f m. Straight across, it carries you %.1f m to the side' % (v * 3.6, m(on, 'with it', 0), m(off, 'with it', 0), m(on, 'against it', 0), m(on, 'with it', 1), m(off, 'with it', 1), m(on, 'against it', 1), abs(m(on, 'across', 0) - m(off, 'across', 0))))
            bad = [(d, i) for o in (on, back) for d in ('with it', 'against it') for i in range(len(design.belts)) if o[d, i, v][2] == 2]; print('   stopped after the jump:', bad or 'never')
        print('   random drives that get stopped at 60 and 76 km/h: belts off %.1f and %.1f%%, on %.1f and %.1f%%, all backward %.1f and %.1f%%' % tuple(o['stopped', v] for o in (off, on, back) for v in (16.7, 21.)))
        for lets in (False, True): print('4  HELD BY A BELT, 9,600 surfers: %4d never arrive %s' % (sum(pool.map(held, [(r, k, lets) for r in range(4) for k in range(10)])), 'when they give up on a gate they could only reach against a belt' if lets else 'by the game\'s own rule'))
