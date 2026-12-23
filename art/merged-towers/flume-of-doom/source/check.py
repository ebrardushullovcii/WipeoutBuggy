"""Do parts run through each other? python check.py    Tests the new parts against both characters in every clip, and the room under the slide."""
from build import *
import clips
import path
from mathutils.bvhtree import BVHTree

M = model(); P = M['P']; mesh = {}
for n, o in P.items():
    if o.data and not solid(n) and n not in HIDDEN: mesh[n] = ([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
tree = lambda n, m: BVHTree.FromPolygons([m @ v for v in mesh[n][0]], mesh[n][1])
STILL = [n for n in mesh if n in ('FD_Slide', 'FD_Elbow', 'FD_Posts', 'FD_Ruler', 'FD_Sign', 'FD_Glove', 'FD_Queue', 'FD_Megaphone', 'FD_Tongue')]; still = {n: tree(n, P[n].matrix_world) for n in STILL}
MOVING = [n for n in mesh if n not in STILL]; seen = {}
# meant to touch: the elbow comes out of his back, the tongue out of his mouth
FINE = {('GU_Bowl', 'FD_Elbow'), ('GU_Yoke', 'FD_Elbow'), ('GU_Cistern', 'FD_Elbow'), ('GU_Water', 'FD_Tongue'), ('GU_Water', 'FD_Elbow'), ('GU_Seat', 'FD_Tongue'), ('GU_Bowl', 'FD_Tongue'), ('GU_Ground', 'FD_Queue'), ('GU_Body', 'FD_Elbow'),
        # with a carpet for a tongue, his teeth, his monocle and his napkin come to rest on it
        ('GU_Lid', 'FD_Tongue'), ('GU_Monocle', 'FD_Tongue'), ('GU_Paper', 'FD_Tongue')}
for c, (T, *_) in clips.CLIPS.items():
    n = max(2, round(T * 6)); last = {}
    for k in range(n + 1):
        t = T * k / n; loc = clips.pose(c, t); w = {}
        for a in MOVING:
            m = clips.world(a, loc); key = tuple(round(x, 4) for r in m for x in r)
            if last.get(a) == key or (a, key) in w: continue
            last[a] = key; tr = tree(a, m)
            for b, tb in still.items():
                h = len(tr.overlap(tb))
                if h > seen.get((a, b, c), (0,))[0] and (a, b) not in FINE: seen[a, b, c] = (h, round(t, 2))
for k, v in sorted(seen.items(), key=lambda q: -q[1][0]): print('TOUCH', *k, *v)
S = still['FD_Slide']
for y in (6.9, 5., 0., -6.9): print('OUT room above the ground behind and in front of the ramp, y', y, [round((S.ray_cast(V((x, y, 1.)), V((0, 0, 1)))[3] or 99) + 1, 1) for x in (5.5, 7., 9., 11., 12.5)])
low = high = None; r = 0; a = [P[n].matrix_world @ v for n in mesh for v in mesh[n][0]]
print('OUT size x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % tuple(f(p[i] for p in a) for i in range(3) for f in (min, max))); g = [p for p in a if p.z < 3]
print('OUT below 3 m x %.1f..%.1f y %.1f..%.1f' % tuple(f(p[i] for p in g) for i in range(2) for f in (min, max))); g = [p for p in a if p.x < 3 and p.z < 3]; print('OUT without Kicker y %.1f..%.1f' % (min(p.y for p in g), max(p.y for p in g)))
