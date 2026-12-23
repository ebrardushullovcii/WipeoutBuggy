"""Shared by the checks of all pieces here: does anything show the back of a face, which the game would leave out?"""
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree


def backs(o, rays=12000):
    """Looks at the mesh from everywhere. Returns the share of backs in percent, and the bones with the most of them. Materials without culling are drawn from both sides and don't count."""
    m = o.data; F = [p.vertices[:] for p in m.polygons]; both = {i for i, k in enumerate(m.materials) if not k.use_backface_culling}; tree = BVHTree.FromPolygons([v.co for v in m.vertices], F); A = np.array([v.co[:] for v in m.vertices]); G = {g.index: g.name for g in o.vertex_groups}; part = [G[max(v.groups, key=lambda g: g.weight).group] for v in m.vertices]; r = np.random.default_rng(3); far = np.ptp(A, 0).max() * 2; S = {}
    for _ in range(rays):
        d = r.normal(size=3); d /= np.linalg.norm(d); h = tree.ray_cast(V(A[r.integers(len(A))] + r.normal(size=3) * .15 + d * far), V(-d))
        if h[0]: q = S.setdefault(part[F[h[2]][0]], [0, 0]); q[0] += 1; q[1] += m.polygons[h[2]].material_index not in both and h[1].dot(V(-d)) > .05
    return 100 * sum(q[1] for q in S.values()) / sum(q[0] for q in S.values()), {k: '%d of %d' % (b, n) for k, (n, b) in S.items() if b > .04 * n + 3}
