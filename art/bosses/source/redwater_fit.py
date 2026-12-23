"""Moves a boss along all four Redwater roads and measures the nearest solid thing. blender -b -P redwater_fit.py -- shark-rider Swim [height]   Writes nothing."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
import anim; from mathutils.bvhtree import BVHTree
NAME, CLIP = ARGS[:2]; LIFT = float(ARGS[2]) if len(ARGS) > 2 else 0
bpy.ops.wm.open_mainfile(filepath=ROOT + '/%s.blend' % NAME); arm = next(o for o in D.objects if o.type == 'ARMATURE'); obs = [o for o in D.objects if o.type == 'MESH' and o.name.endswith('LOD1') and '0' in o.name.split('_')[1]]; n = int(next(t for t in arm.animation_data.nla_tracks if t.name == CLIP).strips[0].frame_end); cloud = []
for o in obs: o.hide_set(False); o.hide_viewport = False
for f in range(1, n, 4):
    anim.use(arm, CLIP, f); dg = bpy.context.evaluated_depsgraph_get()
    for o in obs: e = o.evaluated_get(dg); c = coords(e); m = np.array(e.matrix_world); c = c @ m[:3, :3].T + m[:3, 3]; cloud.append(c[np.linalg.norm(c, axis=1) < 60])
P = np.concatenate(cloud); P = P[P[:, 2] > .1]; P = np.unique(np.round(P / .35), axis=0) * .35; print('CLOUD', len(P), 'size', np.ptp(P, 0).round(1), 'from', P.min(0).round(1), 'to', P.max(0).round(1))
bpy.ops.wm.open_mainfile(filepath=ART + '/map-redwater/map-redwater.blend', load_ui=False); dg = bpy.context.evaluated_depsgraph_get(); G = max((o for o in D.objects if o.type == 'MESH' and 'ackdrop' not in o.name), key=lambda o: len(o.data.polygons)); print('GROUND', G.name)
def tree(L):
    v, f = [], []
    for o in L: e = o.evaluated_get(dg); k = len(v); v += [e.matrix_world @ q.co for q in e.data.vertices]; f += [tuple(i + k for i in p.vertices) for p in e.data.polygons]
    return BVHTree.FromPolygons(v, f)
def is_solid(o): return any(k in o.name for k in ('Mining house', 'Roof wedge', 'Roof bridge', 'Tailings', 'Rock arch', 'Mine roof', 'Race post', 'Arch', 'LOCK')) or ('ank' in o.name and 'Attack' not in o.name)
S_ = [o for o in D.objects if o.type == 'MESH' and o is not G and is_solid(o)]; squares = [o for o in D.objects if o.name.startswith('TowerSquare_')]; print('SOLIDS', len(S_), 'SQUARES', len(squares)); solid_, ground = tree(S_), tree([G]); T = [(o.name, o.matrix_world.translation.copy()) for o in squares]
def height(x, y): h = ground.ray_cast(V((x, y, 90)), -Z)[0]; return h.z if h else 0
for k in range(1, 5):
    s = D.objects['SurferPath_0%d' % k].data.splines[0].points; M0 = D.objects['SurferPath_0%d' % k].matrix_world; q = [M0 @ p.co.to_3d() for p in s]; best = (99,); sq = (99,); dig = (0,); last = None
    for i in range(4, len(q) - 4):
        p = q[i]
        if last and (p - last).length < 2 or i > len(q) - 6: continue
        last = p; d = q[min(i + 5, len(q) - 1)] - q[max(i - 5, 0)]; d.z = 0; a = math.atan2(d.y, d.x) + pi / 2; z0 = height(p.x, p.y); d.normalize(); pitch = math.atan2(height(*(p + d * 4).xy) - height(*(p - d * 4).xy), 8); R = np.array(Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(-pitch, 3, 'X')); W = P @ R.T + np.array((p.x, p.y, z0 + LIFT))
        near = solid_.find_nearest(V((p.x, p.y, z0 + 3)), 40)
        if near[0] and near[3] < 24:
            for w in W[::2]:
                h = solid_.find_nearest(V(w), min(best[0], 20))
                if h[0] and h[3] < best[0]: best = (h[3], i, tuple(round(float(v), 1) for v in w))
        for w in W[:: max(1, len(W) // 60)]:
            g = height(w[0], w[1]) - w[2]
            if g > dig[0]: dig = (round(g, 2), i)
        t = min(((c.xy - p.xy).length, n_) for n_, c in T); sq = min(sq, (round(t[0], 1), t[1]))
    e = q[-1]; print('ROAD', k, 'nearest solid %.1f m' % best[0], best[1:], '| deepest into rising ground', dig, '| nearest square centre', sq, flush=True)
