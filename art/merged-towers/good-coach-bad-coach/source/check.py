"""Do parts run through each other? python check.py [clip ...]    Tests everything that moves against every other piece of the giant, in every clip."""
from build import *
from mathutils.bvhtree import BVHTree

M = model(); P = M['P']; mesh = {n: ([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for n, o in P.items() if o.data and not solid(n) and n not in ROAD and '_FX_' not in n}
trees = {n: BVHTree.FromPolygons(*mesh[n]) for n in mesh}


def owner(n):
    """which piece of the giant a part hangs on"""
    while n:
        if n in OWNERS: return n
        n = P[n].parent.name if P[n].parent else None
    return 'ground'


OWNERS = ('KK_Leg_L', 'KK_Leg_R', 'KK_Tail', 'KK_Hips', 'GB_Torso', 'KK_Head', 'MV_Head', 'KK_UpArm_R', 'MV_UpArm_L', 'KK_Kid', 'GB_Band', 'KK_Card', 'MV_Card'); JOINED = {('KK_Hips', 'GB_Torso'), ('KK_Hips', 'KK_Leg_L'), ('KK_Hips', 'KK_Leg_R'), ('KK_Hips', 'KK_Tail'), ('GB_Torso', 'KK_Head'), ('GB_Torso', 'MV_Head'), ('GB_Torso', 'KK_UpArm_R'), ('GB_Torso', 'MV_UpArm_L'), ('KK_Head', 'GB_Band'), ('MV_Head', 'GB_Band'), ('KK_UpArm_R', 'KK_Card'), ('MV_UpArm_L', 'MV_Card')}
OWN = {n: owner(n) for n in mesh}; pair = lambda a, b: (OWN[a], OWN[b]) in JOINED or (OWN[b], OWN[a]) in JOINED
# joined pieces touch where they are joined. Of those only what lies further out is tested
FAR = [n for n in mesh if n.startswith(('KK_Hand', 'KK_Forearm', 'MV_Hand', 'MV_Forearm', 'KK_Jaw', 'MV_Cone', 'GB_Whistle'))]
PAIRS = [(a, b) for i, a in enumerate(mesh) for b in list(mesh)[i + 1:] if OWN[a] != OWN[b] and (not pair(a, b) or a in FAR or b in FAR) and 'Card' not in OWN[a] + OWN[b] and not {OWN[a], OWN[b]} <= {'ground', 'KK_Leg_L', 'KK_Leg_R', 'KK_Tail', 'KK_Hips'}]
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
