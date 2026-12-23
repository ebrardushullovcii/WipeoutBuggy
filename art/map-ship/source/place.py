"""Finds room for the tower squares on the deck and writes them down in squares.py, so later changes of the ground don't move them.
Same kinds, groups and numbers as on the other maps: 35 squares in 10 groups and 11 singles, plus 8 more round the tank.
It draws lots until every road follows the rule of the dam: 6 squares within 20 m, 8 within 30 m and 3 in its last third."""
import design as d
d.spots, d.pads, d.extra, d.groups, d.sites = [], [[], [], [], [], []], [], [], []          # start from nothing
import land; from land import *
from layout import Group
trees = [cKDTree(q) for q in paths]; last = [cKDTree(q[len(q) * 2 // 3:]) for q in paths]
round_ = lambda x, y, r: np.hypot(X - x, Y - y) - r
busy = np.minimum.reduce([-D - 7, round_(0, 0, 33), round_(fx, fy, 44), round_(*catch, 16), round_(*bottle[:2], 24), round_(*helipad[:2], 34), np.where(X < -216, -5., 99.)]
    + [round_(x, y, 19) for x, y in cones] + [box(x, y, 30, 16) - 7 for x, y in boats] + [box(x, y, w, l) - 16 for x, y, w, l, h in sundecks]
    + [box(*cake[0][:4]) - 17, oval(*pool[:4]) - 9, oval(*dry_pool[:4]) - 13, box(high_dive[0], high_dive[1] - 14, 40, 60), box(-135, 3, 60, 22)])       # the last one is where the slide lands
room = np.argwhere((busy > 4.5) & (abs(Y) < 139) & (X > -212) & (X < 272))[:, ::-1] + (X0, Y0)          # only try where something can stand
class Full(Exception): pass
def draw(seed):
    rng = np.random.default_rng(seed); got = []
    def spot(): return room[rng.integers(len(room))] + rng.uniform(-.5, .5, 2)
    def reach(q, r, gap=24.):
        """Metres to its road if a square can stand here, or None."""
        if at(busy, *q) < 5.5 or any(hypot(q[0] - a, q[1] - b) < gap for a, b in got) or any(hypot(q[0] - p[0, 0], q[1] - p[0, 1]) < 62 for p in paths): return None
        far = [float(t.query(q)[0]) for t in trees]; return None if min(far) < 14.8 else far[r - 1] if r else min(far)
    def group(name, kind, routes):
        best = None; mixed = len(set(routes)) > 1
        for _ in range(4000):
            x, y = spot(); g = Group(name, kind, x, y, float(rng.integers(360)), routes); q = [(a, b) for a, b, _ in g.squares()]; f = []
            for a, r in zip(q, routes):
                v = reach(a, r)
                if v is None or (r and v > (44 if mixed else 33)): break
                f.append(v)
            if len(f) < len(q) or (not routes[0] and not 44 < hypot(x, y) < 95): continue
            score = sum(max(0, v - 19) + 15 * (v > 29.8) for v, r in zip(f, routes) if r) + 1.2 * float(np.ptp(Z[g.outside(X[::2, ::2], Y[::2, ::2]).repeat(2, 0).repeat(2, 1)[:Z.shape[0], :Z.shape[1]] < 0])) - 1.2 * sum(bool(r) and last[r - 1].query(a)[0] < 30 for a, r in zip(q, routes))
            if best is None or score < best[0]: best = (score, (round(x), round(y), g.deg), q)
        if not best: raise Full(name)
        got.extend(best[2]); return best[1]
    def single(r, low=0, high=999, gap=24., spread=False):
        best = None
        for _ in range(2500):
            x, y = spot(); far = hypot(x, y); v = reach((x, y), r, gap) if low < far < high else None
            if v is None or (r and v > 26): continue
            j, i = int(y - Y0), int(x - X0); score = 2 * max(0, v - 19) + 1.5 * float(np.ptp(Z[j - 5:j + 6, i - 5:i + 6])) + (.03 * far if not r else 0) - (3 if r and last[r - 1].query((x, y))[0] < 30 else 0)
            if spread: score = -min([hypot(x - a, y - b) for a, b in got] + [30])
            if best is None or score < best[0]: best = (score, (round(x), round(y)))
        if not best: raise Full(r)
        got.append(best[1]); return best[1]
    found = {k[0]: group(*k) for k in sorted(kinds, key=lambda k: -len(k[2]))}
    ring = [single(0, 38, 88, 18.6, True) for _ in range(8)]
    pads = [[single(r, *(() if r else (40, 110))) for _ in range(n)] for r, n in enumerate((3, 1, 3, 2, 2))]
    return [found[k[0]] for k in kinds], pads, ring, np.array(got)
for seed in range(1, 40):
    try: spots, pads, extra, got = draw(seed)
    except Full as e: print('draw', seed, 'no room for', e); continue
    near_ = [t.query(got)[0] for t in trees]; count = [((f < 20).sum(), (f < 30).sum(), (t.query(got)[0] < 30).sum()) for f, t in zip(near_, last)]
    print('draw', seed, 'squares within 20 m, within 30 m and in the last third, per road:', *('%d/%d/%d' % c for c in count))
    if all(a >= 6 and b >= 8 and c >= 3 for a, b, c in count): break
else: sys.exit('no draw follows the rule')
(HERE / 'squares.py').write_text('"""Written by place.py. Groups: middle and turn. Single squares by route, 0 is the ring round the tank. Extra: the eight for surfers who leave the roads."""\nspots = %r\npads = %r\nextra = %r\n' % (spots, pads, extra)); print(open(HERE / 'squares.py').read())
