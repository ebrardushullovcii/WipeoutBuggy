# Plants. Trees only beyond the fence, where the game has already turned the car round, so nothing new stops anybody. Everything inside the fence is low and soft. Runs inside look.py.
P_ = {}
for f in ('Blossom', 'Poplar', 'Azalea', 'Meadow', 'Tulip'):
    with db.libraries.load(str(Path('plants', f + '.blend').resolve())) as (a, b): b.meshes = sorted(m for m in a.meshes if m.endswith('_LOD0') and m not in db.meshes)
    P_[f] = sorted((m for m in db.meshes if m.name.startswith(f + '_') and m.name.endswith('_LOD0')), key=lambda m: m.name)
GREEN = s.collection.children.get('07 plants') or col['07']; pr = np.random.default_rng(31); count = {}


def plant(kind, x, y, size, i=None, z=None):
    k = P_[kind]; o = put('%s %d' % (kind, count.get(kind, 0)), k[int(pr.integers(len(k))) if i is None else i % len(k)], (x, y, ht(x, y) if z is None else z), pr.uniform(0, 360), PROPS, size); del o['solid']; count[kind] = count.get(kind, 0) + 1


step = 9.; N_ = lambda x, y: sin(x * .021 + 2) * cos(y * .024 - 1) + .6 * sin(x * .047 - y * .039)
for x in np.arange(X0 - 330, X1 + 331, step):                                                # woods and groves on the hills all round, thinner close to the fence
    for y in np.arange(Y0 - 330, Y1 + 331, step):
        a, b = x + pr.uniform(-4, 4), y + pr.uniform(-4, 4); e = max(X0 - a, a - X1, Y0 - b, b - Y1); m = N_(a, b)
        if e < 11 or e > 250 or m < .42 - .1 * (e < 60) or pr.uniform() > (.62 if e < 130 else .34) or any(hypot(a - p, b - q) < r for p, q, r in stand) or (b > Y1 and abs(a) < 118 and e < 74): continue
        plant('Blossom' if pr.uniform() < .68 + .2 * sin(a * .03) else 'Poplar', a, b, pr.uniform(1.05, 1.75), z=far(a, b) - .1)
soft = lambda x, y, r=.5: abs(x) < X1 - 4 and abs(y) < Y1 - 4 and free(x, y, r, 10.5)
from_paint = lambda x, y: C[(int(y) - Y0) * Z.shape[1] + int(x) - X0]                        # the ground's own colours say where grass grows
grassy = lambda x, y: (lambda c: c[1] > c[0] * 1.02 and c[1] > c[2] * 1.12)(from_paint(x, y))
for _ in range(300):                                                                         # flowers in drifts, one colour each
    x, y = pr.uniform(-318, 318), pr.uniform(-268, 268); i = int(pr.integers(6))
    if not soft(x, y): continue
    for k in range(int(pr.integers(5, 12))):
        a, b = x + pr.normal(0, 3.4), y + pr.normal(0, 3.4)
        if soft(a, b) and grassy(a, b): plant('Tulip', a, b, pr.uniform(1.5, 2.3), i)
for _ in range(150):                                                                         # low bushes in threes on the open grass
    x, y = pr.uniform(-310, 310), pr.uniform(-262, 262); i = int(pr.integers(3))
    if soft(x, y, 3) and grassy(x, y): [plant('Azalea', x + r_ * cos(t_), y + r_ * sin(t_), pr.uniform(.8, 1.5), i) for r_, t_ in ((0, 0), (2.1, pr.uniform(0, 6)), (2.6, pr.uniform(0, 6))) if grassy(x + r_ * cos(t_), y + r_ * sin(t_))]
for _ in range(3400):                                                                        # tufts, thickest on the bank
    x, y = pr.uniform(-334, 334), pr.uniform(-284, 284)
    if soft(x, y) and grassy(x, y) and N_(x * 2.3, y * 2.3) > pr.uniform(-1.1, .5): plant('Meadow', x, y, pr.uniform(1., 2.))
for x, y, t, z in plan['halls']:                                                             # tidy beds round the halls, the terminal and the tower
    g_ = frame(x, y, t); [plant('Azalea', *g_(u, v), pr.uniform(.8, 1.1), k) for k, (u, v) in enumerate([(u, e * 17.6) for u in (-13, -8, -3, 2, 7, 12) for e in (-1, 1)]) if np.min(np.hypot(line[:, 0] - g_(u, v)[0], line[:, 1] - g_(u, v)[1])) > 11]
for q in plan['piers']:
    g_ = frame(*q[:3]); [plant('Azalea', *g_(u, e * (q[4] / 2 + 19.5)), pr.uniform(.8, 1.15), k + (e > 0)) for k, u in enumerate(np.arange(-q[3] / 2, q[3] / 2 + 1, 5.5)) for e in (-1, 1) if all(max(abs(design.local(*g_(u, e * (q[4] / 2 + 19.5)), *o_[:3])[0]) - o_[3] / 2, abs(design.local(*g_(u, e * (q[4] / 2 + 19.5)), *o_[:3])[1]) - o_[4] / 2) > 15 for o_ in plan['piers'] if o_ != q)]
for o in [o for o in db.objects if o.get('look') and o.name.startswith(('Way sign', 'Poster'))]: [plant('Azalea' if k % 3 == 0 else 'Tulip', o.location.x + 1.9 * cos(k * 1.3) * (1 + k % 2), o.location.y + 1.9 * sin(k * 1.3) * (1 + k % 2), .75 if k % 3 == 0 else 1.6, len(o.name)) for k in range(5)]
print('PLANTS', count)
