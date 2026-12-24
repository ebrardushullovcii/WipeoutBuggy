"""Does anything stick into the road, the shortcuts, or the space a car and its camera need above them?
python source/clearance.py   after land.py and solids.py"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; WORK = HERE.parent / 'work'; sys.path[:0] = [str(HERE)]
from route import *
import rooms
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import cKDTree

bad = 0; q = np.load(WORK / 'land.npz'); land = RegularGridInterpolator((q['y'], q['x']), q['z'])
def tell(what, d, where, limit):
    global bad
    k = int(np.argmax(d)); wrong = d[k] > limit; bad += bool(wrong); print('%-46s at most %+.2f m, at %.0f m%s' % (what, d[k], where[k], '   <-- PROBLEM' if wrong else ''))
a = np.arange(-50, L + 18, .5)
for p, *_, gap in jumps: a = a[(a <= p - KICK) | (a >= p + gap + .5)]
inside = a <= J[3]; upper = a <= rooms.SPLIT
for part, own in ((rooms.layers[0], inside & upper), (rooms.layers[1], inside & ~upper)):
    for v in (-1, -.5, 0, .5, 1): s = a[own]; x, y, h = cross(s, v * (shoulder(s) + .9)); f = part.height(x, y); planks = np.min([c[2] for c in part.lanes(x, y)[3]] or [np.full(len(s), 9.)], 0) < -.9; tell('floor above the road, %+.1f of its width' % v, np.where(planks, -1, f[0] - h), s, .05)
for v in (-1, -.5, 0, .5, 1): s = a[~inside]; x, y, h = cross(s, v * (shoulder(s) + .9)); tell('beach above the road, %+.1f of its width' % v, land(np.c_[y, x]) - h, s, .05)
for i, name in enumerate(cut_names):
    l = np.arange(0, cutlen(i), .5)
    for v in (-1, 0, 1): x, y, h = short(i, l, v * shortcut_width(i, l)); tell('floor above %s, %+.0f' % (name, v), rooms.layers[0].height(x, y)[0] - h, l, .05)

# Everything else, solid or not, in the space from 0.35 m to 8.5 m above the road, up to a metre inside the flat part
def lanes():
    for tag, p0, p1 in (('upper decks', -40, rooms.SPLIT), ('car deck and beach', rooms.SPLIT, L + 38)): s = np.arange(p0, p1, .4); x, y, t = line(s); yield tag, x, y, t, shoulder(s) - 1, lambda j, u, s=s: surface(s[j], u)
    for i, name in enumerate(cut_names): l = np.arange(0, cutlen(i), .4); x, y, _ = short(i, l); yield name, x, y, np.full(len(l), float(line(cuts[i][0])[2])), shortcut_width(i, l) - .3, lambda j, u, i=i, l=l: deck(i, l[j], u)
rng = np.random.default_rng(1)
for file in ('collision', 'seen'):
    w = np.load(WORK / (file + '.npz')); names = w['names']; own = np.array([n.startswith('Track') or n.endswith('floor') or '_floor_' in n for n in names]); k = ~own[w['id']]; T = w['tri'][k]; n = 40; r = np.sqrt(rng.random((len(T), n))); s = rng.random((len(T), n)); P = ((1 - r)[..., None] * T[:, None, 0] + (r * (1 - s))[..., None] * T[:, None, 1] + (r * s)[..., None] * T[:, None, 2]).reshape(-1, 3); who = np.repeat(w['id'][k], n)
    for tag, x, y, t, wide, height in lanes():
        d, j = cKDTree(np.c_[x, y]).query(P[:, :2], distance_upper_bound=26, workers=4); ok = np.isfinite(d); p, o, j = P[ok], who[ok], j[ok]; u = (p[:, 0] - x[j]) * np.sin(t[j]) - (p[:, 1] - y[j]) * np.cos(t[j]); h = p[:, 2] - height(j, np.clip(u, -wide[j], wide[j])); hit = (abs(u) < wide[j]) & (h > .35) & (h < 8.5)
        found = {str(names[n]): round(float(h[hit & (o == n)].min()), 1) for n in set(o[hit])}; bad += len(found); print('%s in the way on %s:' % (file, tag), found or 'nothing')
print('FAILED' if bad else 'clear'); sys.exit(bool(bad))
