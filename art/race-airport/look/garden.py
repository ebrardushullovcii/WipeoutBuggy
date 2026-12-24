# Trees, bushes, flowers and firs. Trees grow only where the road's shoulder has ended, and none of them stops a car. Runs inside dress.py.
P_ = {}; pr = np.random.default_rng(31); count = {}
for f in ('Blossom', 'Poplar', 'Azalea', 'Meadow', 'Tulip'):
    with db.libraries.load(str(ART / 'map-airport/plants' / (f + '.blend'))) as (a, b): b.meshes = sorted(m for m in a.meshes if m.endswith('_LOD0'))
    P_[f] = sorted(b.meshes, key=lambda m: m.name)
fir = ski.firs(); P_['Snowfir'] = [m for m in fir if m.name.startswith('Snowfir')]; P_['Youngfir'] = [m for m in fir if m.name.startswith('Youngfir')]


def plant(kind, x, y, size, i=None, z=None):
    k = P_[kind]; put('%s %d' % (kind, count.get(kind, 0)), k[int(pr.integers(len(k))) if i is None else i % len(k)], at(x, y, ht(x, y) if z is None else z) @ rot('Z', pr.uniform(0, 360)), '08', size); count[kind] = count.get(kind, 0) + 1


inside = lambda x, y, m=0.: X0 + m < x < X1 - m and Y0 + m < y < Y1 - m; N_ = lambda x, y: sin(x * .021 + 2) * cos(y * .024 - 1) + .6 * sin(x * .047 - y * .039); from_paint = lambda x, y: tint(x, y); grassy = lambda x, y: (lambda c: c[1] > c[0] * 1.02 and c[1] > c[2] * 1.12)(from_paint(x, y)); white = lambda x, y: from_paint(x, y)[2] > .8 if inside(x, y, 2) else x > 1240 + 60 * N_(x, y)
for x in np.arange(X0 - 120, X1 + 150, 11.):                                                 # woods in clumps, thick close to the road's edge so speed can be felt, thin behind
    for y in np.arange(Y0 - 130, Y1 + 131, 11.):
        a, b = x + pr.uniform(-5, 5), y + pr.uniform(-5, 5); d = beside(a, b); m = N_(a, b)
        if d < 7 or not free(a, b, 5.): continue
        near = d < 45; chance = (.5 if m > .1 else .10) if near else (.30 if m > .35 and d < 170 else .02)
        if pr.uniform() > chance: continue
        z = None if inside(a, b, 1) else far(a, b) - .1
        if white(a, b): plant('Snowfir' if pr.uniform() < .75 else 'Youngfir', a, b, pr.uniform(1.1, 1.9), z=z)
        elif a > 1230 or a > 1090 and pr.uniform() < .6: plant('Youngfir', a, b, pr.uniform(1.1, 1.7), z=z)
        else: plant('Blossom' if pr.uniform() < .66 + .25 * sin(a * .013) else 'Poplar', a, b, pr.uniform(1.0, 1.7), z=z)
soft = lambda x, y, r=.5: inside(x, y, 3) and free(x, y, r)
for _ in range(620):                                                                         # flowers in drifts, one colour each, close to the road
    a = pr.uniform(60, COLD + 10); e_ = 1 if pr.uniform() < .5 else -1; q = place(a, e_ * (float(R.shoulder(a)) + pr.uniform(1.5, 20))).translation; i = int(pr.integers(6))
    if soft(q.x, q.y) and grassy(q.x, q.y):
        for k in range(int(pr.integers(3, 6))):
            u, v = q.x + pr.normal(0, 2.4), q.y + pr.normal(0, 2.4)
            if soft(u, v) and grassy(u, v): plant('Tulip', u, v, pr.uniform(1.6, 2.5), i)
for _ in range(330):                                                                         # low bushes in threes
    a = pr.uniform(70, COLD + 10); e_ = 1 if pr.uniform() < .5 else -1; q = place(a, e_ * (float(R.shoulder(a)) + pr.uniform(3, 22))).translation; i = int(pr.integers(3))
    if soft(q.x, q.y, 2.5) and grassy(q.x, q.y): [plant('Azalea', q.x + r1 * cos(t1), q.y + r1 * sin(t1), pr.uniform(.9, 1.7), i) for r1, t1 in ((0, 0), (2.2, pr.uniform(0, 6)), (2.7, pr.uniform(0, 6))) if soft(q.x + r1 * cos(t1), q.y + r1 * sin(t1)) and grassy(q.x + r1 * cos(t1), q.y + r1 * sin(t1))]
for _ in range(2600):                                                                        # tufts of grass
    a = pr.uniform(60, COLD + 40); e_ = 1 if pr.uniform() < .5 else -1; q = place(a, e_ * (float(R.shoulder(a)) + pr.exponential(9.))).translation
    if soft(q.x, q.y, 0.) and grassy(q.x, q.y): plant('Meadow', q.x, q.y, pr.uniform(1.1, 2.2))
print('PLANTS', count)
