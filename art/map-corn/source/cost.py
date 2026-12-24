"""How much corn is drawn at once?   python source/cost.py drives.csv ...

Looks through the owner's camera (8.4 m behind the car, 4.7 m up, 90 degrees wide, 16:9) from 3,000 moments of simulated rounds, the csv files that corn.py uses, and counts the patches in view.
Nothing behind hills or other corn is left out, so the game draws less than this."""
import design, json, sys
from math import *
import numpy as np
from scipy.ndimage import map_coordinates
NEAR, FAR = 35., 110.                                       # whole plants up to here, fat spikes up to there. A square of 16 x 16 patches that's farther away than that is drawn as blocks
TRIS = dict(whole=360, middle=72, far=12)                    # as build.py prints them
land = np.load('work/map.npz'); Z, CORN = land['z'].astype(float), land['corn']; plan = json.load(open('work/map.json')); X0, _, Y0, _ = plan['extent']; P = plan['corn']['patch']
j, i = np.nonzero(CORN); x, y = X0 + (i + .5) * P, Y0 + (j + .5) * P; corner = np.c_[X0 + (i // 16) * 16 * P, Y0 + (j // 16) * 16 * P]; ht = lambda a, b: map_coordinates(Z, [np.atleast_1d(b) - Y0, np.atleast_1d(a) - X0], order=1, mode='nearest'); z = ht(x, y) + .7
q = np.vstack([np.loadtxt(f, delimiter=',') for f in sys.argv[1:]]); step = np.diff(q[:, 2:4], axis=0); ok = np.flatnonzero((q[1:, 0] == q[:-1, 0]) & (np.hypot(*step.T) > 1.5)); ok = np.random.default_rng(1).choice(ok, 3000, replace=False); out = []
for k in ok:
    a, b = q[k, 2:4]; c, s = step[k] / hypot(*step[k]); ex, ey = a - 8.4 * c, b - 8.4 * s; ez = max(ht(a, b)[0] + 4.7, ht(ex, ey)[0] + 1.6); u = (x - ex) * c + (y - ey) * s; v = (y - ey) * c - (x - ex) * s; d = np.hypot(x - ex, y - ey); w = z - ez + .12 * u
    block = np.hypot(np.maximum(0, np.maximum(corner[:, 0] - ex, ex - corner[:, 0] - 16 * P)), np.maximum(0, np.maximum(corner[:, 1] - ey, ey - corner[:, 1] - 16 * P))) > FAR; seen = (abs(v) < u + 3) & (abs(w) < u * 9 / 16 + 3) & (u > -2); out.append([(seen & (d < NEAR)).sum(), (seen & (d >= NEAR) & ~block).sum(), (seen & (d >= NEAR) & block).sum()])
n = np.array(out); t = n @ [TRIS['whole'], TRIS['middle'], TRIS['far']]; every = len(x) * TRIS['whole']; show = lambda m, v: print('  %-46s usually %7s   at most %8s' % (m, format(int(np.median(v)), ','), format(int(v.max()), ',')))
print('Corn patches on the map: %s. Every plant of every patch: %.1f million triangles' % (format(len(x), ','), every / 1e6)); show('patches in view', n.sum(1))
for k, m in enumerate(('whole plants, up to %.0f m' % NEAR, 'fat spikes, up to %.0f m and a bit' % FAR, 'blocks behind that')): show('  ' + m, n[:, k])
show('triangles, all of them whole plants', n.sum(1) * TRIS['whole']); show('triangles, simpler with distance', t); show('single plants in view, 18 per patch, up to %.0f m' % NEAR, n[:, 0] * 18)
