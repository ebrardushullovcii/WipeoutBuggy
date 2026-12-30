"""The corn of a stretched Short Cut, without Blender: python stretch_corn.py <race_ShortCut folder as built> <old corn .bin.gz> <new .bin.gz> <metres> [--route art/race-corn/source/route.py]
art/race-corn/source/land.py made the old file: 1 for every patch of 3 x 3 m with corn. This uses the same rules on the stretched line.
The middle of the loop stays empty beyond 46 m from a road, so the bigger loop doesn't need far more plants. --full fills it."""
import argparse, gzip, json, math, os, struct, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.environ.get('STRETCH', os.path.dirname(os.path.abspath(__file__)))); import stretch_race as SR

ap = argparse.ArgumentParser(); ap.add_argument('source'); ap.add_argument('old'); ap.add_argument('new'); ap.add_argument('metres', type=float); ap.add_argument('--route', required=True); ap.add_argument('--own'); ap.add_argument('--full', action='store_true', help='corn in the whole middle of the loop, as in the original'); o = ap.parse_args()
crests, hop = [], None
if o.route: sys.path.insert(0, os.path.dirname(os.path.abspath(o.route))); import route; crests = route.crests
L = json.load(open(os.path.join(o.source, 'layout.json'), encoding='utf8')); own = json.load(open(o.own, encoding='utf8')) if o.own else {}
plan = SR.Plan(L, o.metres, crests, own.get('still', ()), own, None)
b = gzip.open(o.old).read(); _, kind, nx, ny, cell, cx, cy = struct.unpack('<4s6i', b[:28]); old = np.frombuffer(b, 'u1', nx * ny, 28).reshape(ny, nx); size = cell / 100; cx, cy = cx / 100, cy / 100
REACH, EDGE, HALF_CUT = 46., 2.4, 34.                     # the rules of stand() in land.py: how far from a road corn stands, how close to the kerb, and how far beside a shortcut
r = L['route']; st = r['first'] + r['step'] * np.arange(len(r['half'])); road = plan.lines[0]; s = plan.s; kerb = np.interp(s, st, r['half'])
at = np.concatenate([l.to for l in plan.lines]); lo, hi = at.min(0) - REACH - 6, at.max(0) + REACH + 6; x0, y0 = size * np.floor(lo / size); mx, my = np.ceil((hi - [x0, y0]) / size).astype(int)
X, Y = np.meshgrid(x0 + (np.arange(mx) + .5) * size, y0 + (np.arange(my) + .5) * size); q = np.c_[X.ravel(), Y.ravel()]
def beside(to, q):                                        # sample of the nearest place on a line, metres past it, metres to its right, distance
    w = np.gradient(to, axis=0); w /= np.linalg.norm(w, axis=1)[:, None]; d, j = cKDTree(to).query(q); v = q - to[j]; return j, (v * w[j]).sum(1), w[j, 1] * v[:, 0] - w[j, 0] * v[:, 1], d
near = cKDTree(road.to).query(q, k=40); free = (near[0] > kerb[near[1]] + EDGE).all(1)      # every road that comes by counts, not only the nearest one
corn = free & (near[0][:, 0] < REACH)
if o.full:
    from PIL import Image, ImageDraw
    one = (s >= plan.lap_from) & (s < plan.lap_from + plan.lap); im = Image.new('1', (mx, my)); ImageDraw.Draw(im).polygon([((a - x0) / size, (b - y0) / size) for a, b in road.to[one]], fill=1); corn |= free & np.array(im).ravel()
for k, l in enumerate(plan.lines[1:3]):
    j, along, right, d = beside(l.to, q); inner = (j > 0) & (j < len(l.to) - 1); corn |= free & inner & (abs(right) < HALF_CUT)
    if k == 1: middle = (l.s[j] - l.s[-1] / 2) * l.factor[0]; corn &= ~(inner & (np.maximum(abs(middle) / (15. * l.factor[0]), (abs(right) - 9) / 13) < .83))      # the sunken barn's roof
def places(p):                                            # metres past an old station, along the way the road goes there, and to the right
    m = np.array([np.interp(p, s, road.to[:, i]) for i in (0, 1)]); w = np.array([np.interp(p, s, road.way[:, i]) for i in (0, 1)]); w /= np.linalg.norm(w); v = q - m; return v @ w, v @ [w[1], -w[0]]
for (lip, *_, gap), (*_, run) in zip(route.jumps, route.fall):
    if plan.first_time(lip) < lip: continue
    l, u = places(lip); end = float(plan.at(lip + run) - plan.at(lip)); wide = float(plan.at(lip + gap) - plan.at(lip)); corn &= ~((l > -30 * SR.JUMP) & (l < wide + 6) & (abs(u) < 32)); corn &= ~((l > 0) & (l < end + 8) & (abs(u) < 25))
j, along, right, d = beside(road.to, q); corn &= road.p[j, 0] > -34      # west of the start it's the corn field map's own ground
corn = corn.reshape(my, mx).astype('u1')
open(o.new, 'wb').write(gzip.compress(struct.pack('<4s6i', b'WBCN', kind, mx, my, cell, round(x0 * 100), round(y0 * 100)) + corn.tobytes(), 9, mtime=0))
def flat(plan, C, ox, oy, new):                           # how much of each shortcut's middle carries corn
    out = []
    for l in plan.lines[1:3]: p = (l.to if new else l.p)[::2]; i, k = ((p - [ox, oy]) / size).astype(int).T; out.append(round(float(C[k, i].mean()), 2))
    return out
print(f'corn patches {int(old.sum())} -> {int(corn.sum())}, grid {nx} x {ny} -> {mx} x {my}, share of corn along the two shortcuts {flat(plan, old, cx, cy, False)} -> {flat(plan, corn, x0, y0, True)}')
mid, half, hit = road.to, kerb, 0
way = np.gradient(mid, axis=0); way /= np.linalg.norm(way, axis=1)[:, None]
for u in (-.95, -.5, 0, .5, .95):
    p = mid + np.c_[way[:, 1], -way[:, 0]] * (half * u)[:, None]; i, k = ((p - [x0, y0]) / size).astype(int).T; g = (i >= 0) & (i < mx) & (k >= 0) & (k < my); hit += int((corn[k[g], i[g]] > 0).sum())
print('places on the road with corn on them:', hit)
from PIL import Image
Image.fromarray(np.where(corn[::-1] > 0, 200, 40).astype('u1')).resize((mx * 3, my * 3), 0).save(os.path.splitext(o.new)[0] + '.png')
