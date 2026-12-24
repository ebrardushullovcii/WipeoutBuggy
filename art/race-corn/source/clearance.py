"""Does the ground or a post stick into the road, the shortcuts or the space above them? python source/clearance.py
Needs work/land.npz and work/collision-race.npz (land.py, build.py, solids.py)."""
import sys; sys.path[:0] = ['source']
from route import *
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
q = np.load('work/land.npz'); z, x0, y0 = q['z'], q['x'][0, 0], q['y'][0, 0]; bad = 0
def ground(x, y): return map_coordinates(z, [(y - y0) / 1.5, (x - x0) / 1.5], order=1)


def over(tag, x, y, h, where, v):
    global bad
    d = ground(x, y) - h; k = int(d.argmax()); bad += d[k] > .03
    if d[k] > -.03: print('%s, %+.1f of its width: ground at most %+.2f m above it, at %.0f m' % (tag, v, d[k], where[k]))


a = np.concatenate([np.arange(-50, LAP0 + LAP, .25), np.arange(FORK, L + 18, .25)])
for p, *_, gap in jumps: a = a[(a <= p - KICK) | (a >= p + gap)]
for v in np.linspace(-1, 1, 21):
    x, y, h = cross(a, v * width(a)); over('road', x, y, h, a, v)
    for i in (0, 1): l = np.arange(0, cutlen(i), .25); over(PLACES[i], *short(i, l, .9 * v * shortcut_width(i, l)), l, .9 * v)            # its outermost edge dips under the field on purpose
# Solid shapes in the space a car needs: 0.35 to 3.5 m above the road, a metre inside the kerb
w = np.load('work/collision-race.npz'); names = w['names']; road = np.array([n.startswith(('Packed', 'Kick')) or 'boardwalk' in n for n in names]); k = ~road[w['id']]; T = w['tri'][k]; rng = np.random.default_rng(1); r = np.sqrt(rng.random((len(T), 16))); s = rng.random((len(T), 16))
pts = ((1 - r)[..., None] * T[:, None, 0] + (r * (1 - s))[..., None] * T[:, None, 1] + (r * s)[..., None] * T[:, None, 2]).reshape(-1, 3); who = np.repeat(w['id'][k], 16)


def check(tag, x, y, t, wide, height):
    global bad
    d, j = cKDTree(np.c_[x, y]).query(pts[:, :2], distance_upper_bound=20, workers=4); ok = np.isfinite(d); p, o, j = pts[ok], who[ok], j[ok]; u = (p[:, 0] - x[j]) * np.sin(t[j]) - (p[:, 1] - y[j]) * np.cos(t[j]); h = height(j, np.clip(u, -wide[j], wide[j])); hit = (abs(u) < wide[j] - 1) & (p[:, 2] > h + .35) & (p[:, 2] < h + 3.5)
    found = {str(names[n]) for n in set(o[hit])}; bad += len(found); print(tag, '• solid things in the way:', found or 'none')


for tag, p0, p1 in (('start and lap', -40, LAP0 + LAP), ('way out', FORK, L + 38)): l = np.arange(p0, p1, .4); x, y, t = line(l); check(tag, x, y, t, racing(l), lambda j, u: surface(l[j], u))
for i in (0, 1): l = np.arange(0, cutlen(i), .4); x, y, _ = short(i, l); check(PLACES[i], x, y, np.full(len(l), float(line(cuts[i][0])[2])), shortcut_width(i, l) + 0 * l, lambda j, u: deck(i, l[j], u))
# Where two roads share the ground, a ledge between their surfaces would trip a wheel
for tag, (a0, a1), (b0, b1) in (('the way out leaves the lap', (LAP0 + SPLIT, LAP0 + SPLIT + 72), (FORK, FORK + 90)), ('the lap closes', (LAP0 + LAP - 72, LAP0 + LAP), (40, LAP0))):
    b = np.arange(b0, b1, .25); bx, by, bt = line(b); a = np.arange(a0, a1, .5); most = 0
    for u in np.linspace(-15, 15, 31): x, y, h = cross(a, u); d, k = cKDTree(np.c_[bx, by]).query(np.c_[x, y]); v = (x - bx[k]) * np.sin(bt[k]) - (y - by[k]) * np.cos(bt[k]); most = max(most, np.where((abs(v) < shoulder(b[k]) + 2) & (k > 0) & (k < len(b) - 1), abs(h - surface(b[k], v)), 0).max())
    bad += most > .2; print('where', tag, '• the two surfaces differ by at most %.2f m' % most)
print('FAILED' if bad else 'clear')
