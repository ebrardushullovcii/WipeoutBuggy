"""Do parts run through each other? python check.py [clip ...]    Tests everything that moves against everything of the other one, in every clip."""
from build import *
from mathutils.bvhtree import BVHTree

M = model(); P = M['P']; mesh = {n: ([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for n, o in P.items() if o.data and not solid(n) and n not in ROAD and '_FX_' not in n}
trees = {n: BVHTree.FromPolygons(*mesh[n]) for n in mesh}


def owner(n):
    """who a part hangs on: Gurgle, Max or nobody"""
    while n:
        if n in ('GU_Body', 'MV_Legs'): return n
        n = P[n].parent.name if P[n].parent else None
    return 'spa'


OWN = {n: owner(n) for n in mesh}; ON = {}
# meant to touch: he sits in the tub, his hand is on the knob, the slices lie on his eyes, the cord is plugged in
FINE = {('GU_Body', 'GF_Water'), ('GU_Body', 'GF_Tub'), ('GF_Cord', 'GF_Jack'), ('GF_Cord', 'GF_Headphones'), ('MV_Hand_L_Open', 'GF_Knob'), ('MV_Legs', 'GF_Plinth'), ('GF_Flames', 'GF_Candles'), ('GF_Duck_1', 'GF_Water'), ('GF_Duck_2', 'GF_Water'), ('GU_Body', 'GF_Ground'), ('GU_Bowl', 'GF_Water'), ('GU_Cistern', 'GF_Water')}
MINE = [('GF_Headphones', n) for n in mesh if n.startswith('GU_') and not n.startswith(('GU_Lid', 'GU_Mono'))] + [('GF_Coconut', n) for n in mesh if OWN[n] == 'GU_Body' and not n.startswith(('GU_Hand_R', 'GF_Coco'))] + [('GF_Towel', n) for n in ('GU_Crown', 'GU_Brow_L', 'GU_Brow_R', 'GF_Headphones')] + [(a, b) for a in ('MV_Hand_R_Point', 'MV_Hand_R_Open', 'MV_Hand_R_Thumb', 'MV_Forearm_R', 'MV_Forearm_L', 'MV_Hand_L_Open', 'MV_Hand_L_Thumb') for b in ('MV_Torso', 'MV_Head', 'MV_Robe', 'MV_Skirt', 'MV_Belt', 'MV_Cone')]
moving = lambda n: OWN[n] != 'spa' or n.startswith(('GF_Dipper', 'GF_Cord', 'GF_Duck')); PAIRS = [(a, b) for i, a in enumerate(mesh) for b in list(mesh)[i + 1:] if OWN[a] != OWN[b] and (moving(a) or moving(b)) and (a, b) not in FINE and (b, a) not in FINE] + MINE
seen = {}
for c in [a for a in sys.argv[1:] if a in clips.CLIPS] or clips.CLIPS:
    T = clips.CLIPS[c][0]; n = max(3, round(T * 5))
    for k in range(n + 1):
        t = T * k / n; loc = clips.pose(c, t); W = {a: clips.world(a, loc) for a in mesh}; box_ = {}
        for a in mesh: p = [W[a] @ V(q) for q in P[a].bound_box]; box_[a] = [(min(q[i] for q in p), max(q[i] for q in p)) for i in range(3)]
        moved = {}
        for a, b in PAIRS:
            if W[a].to_scale().x < .01 or W[b].to_scale().x < .01 or any(box_[a][i][1] < box_[b][i][0] or box_[b][i][1] < box_[a][i][0] for i in range(3)): continue
            for q in (a, b):
                if q not in moved: moved[q] = BVHTree.FromPolygons([W[q] @ v for v in mesh[q][0]], mesh[q][1])
            h = len(moved[a].overlap(moved[b]))
            if h > seen.get((a, b, c), (0,))[0]: seen[a, b, c] = (h, round(t, 2))
for k, v in sorted(seen.items(), key=lambda q: (q[0][0], q[0][1], -q[1][0])): print('TOUCH', *k, *v)
a = [P[n].matrix_world @ v for n in mesh for v in mesh[n][0]]; print('OUT size x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % tuple(f(p[i] for p in a) for i in range(3) for f in (min, max)))
g = [p for p in a if p.z < 3]; print('OUT below 3 m x %.1f..%.1f y %.1f..%.1f' % tuple(f(p[i] for p in g) for i in range(2) for f in (min, max)))
