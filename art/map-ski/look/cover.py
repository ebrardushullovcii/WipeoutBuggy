"""Does the snow poke through something that lies on it, like the ice, the igloos or the tower squares?  python look/cover.py, from art/map-ski. The idea is from art/map-corn/look/cover.py."""
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=str(Path(__file__).resolve().parent.parent / 'ski-look.blend')); s = bpy.context.scene; bpy.context.view_layer.update()
g = next(o for o in s.objects if o.name.endswith('ground')).data; P = np.empty(len(g.vertices) * 3, 'f'); g.vertices.foreach_get('co', P); P = P.reshape(-1, 3); E = np.empty(len(g.edges) * 2, 'i'); g.edges.foreach_get('vertices', E)
Q = np.vstack([P, P[E.reshape(-1, 2)].mean(1)]); bad = {}
for o in s.objects:
    if o.type != 'MESH' or o.name.endswith(('ground', ' Solid')) or not o.visible_get() or not o.data.polygons or o.data is g: continue
    a = np.array([o.matrix_world @ V(p.co) for p in o.data.vertices]); lo, hi = a.min(0), a.max(0)
    if max(hi[:2] - lo[:2]) < 2.5 or max(hi[:2] - lo[:2]) > 200: continue
    near = Q[(Q[:, 0] > lo[0]) & (Q[:, 0] < hi[0]) & (Q[:, 1] > lo[1]) & (Q[:, 1] < hi[1])]; tree = BVHTree.FromPolygons([V(p) for p in a], [tuple(p.vertices) for p in o.data.polygons]); under = over = 0; worst = 0.
    for p in near:
        hit = tree.ray_cast(V(p) + V((0, 0, 1.2)), V((0, 0, -1)), 1.6)[0]        # only what lies within reach of the snow
        if hit is None: continue
        d = hit.z - p[2]; over += 1; under += d < .004; worst = min(worst, d)
    if under > .02 * over: k = o.data.name; n = bad.setdefault(k, [0, 0, 0, 0.]); n[0] += 1; n[1] += under; n[2] += over; n[3] = min(n[3], worst)
for k, (n, u, over, w) in sorted(bad.items(), key=lambda q: q[1][3]): print('%-34s %3d of them, %4d of %5d places, up to %.0f cm' % (k, n, u, over, -100 * w))
print('Kinds the snow pokes through:', len(bad))
