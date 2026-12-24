"""Faces that lie exactly in one another flicker in the game. This finds them and moves the smaller piece out by a few millimetres.

    python unstick.py      only counts what is left after the repair

save.py calls unstick(P) before it saves."""
import os
import sys
from collections import defaultdict

import numpy as np

STEP, NEAR = .009, .003
W = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (8, 8, 1), (8, 1, 8), (1, 8, 8)], float)
W /= W.sum(1)[:, None]


def pieces(me):
    """The number of the connected piece of every vertex."""
    e = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get('vertices', e)
    e = e.reshape(-1, 2)
    r = np.arange(len(me.vertices))
    while True:
        a, b = r[e[:, 0]], r[e[:, 1]]
        lo = np.minimum(a, b)
        n = r.copy()
        np.minimum.at(n, e[:, 0], lo)
        np.minimum.at(n, e[:, 1], lo)
        np.minimum.at(n, a, lo)
        np.minimum.at(n, b, lo)
        n = n[n]
        if (n == r).all(): return r
        r = n


class Scene:
    def __init__(self, parts, together):
        self.names = [n for n, o in parts.items() if o.type == 'MESH' and len(o.data.polygons) and o.data.users == 1]
        self.o = [parts[n] for n in self.names]
        self.ok = np.array([[together(a, b) for b in self.names] for a in self.names])
        self.v, self.t, self.p, self.isl, self.off = [], [], [], [], []
        base = 0
        for k, o in enumerate(self.o):
            me = o.data
            me.calc_loop_triangles()
            v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v)
            m = np.array(o.matrix_world)
            t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', t)
            self.v.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]); self.t.append(t.reshape(-1, 3) + base)
            self.p.append(np.full(len(me.loop_triangles), k)); self.isl.append(pieces(me) + base); self.off.append(base)
            base += len(me.vertices)
        self.v, self.t, self.p, self.isl = (np.concatenate(q) for q in (self.v, self.t, self.p, self.isl))
        self.of = defaultdict(list)
        for i, k in enumerate(self.isl): self.of[k].append(i)

    def conflicts(self):
        A = self.v[self.t]
        N = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
        area = np.linalg.norm(N, axis=1) / 2
        N = N / np.maximum(1e-12, 2 * area)[:, None]
        d = (N * A[:, 0]).sum(1)
        lo, hi = A.min(1), A.max(1)
        tri_i = self.isl[self.t[:, 0]]
        size = np.bincount(tri_i, area, len(self.v))
        groups = defaultdict(list)
        for i in np.nonzero(area > 2e-4)[0]:
            k = tuple(np.round(N[i] * 40).astype(int))
            q = int(np.floor(d[i] / .02))
            for e in (0, 1): groups[(*k, q + e)].append(i)
        out = {}
        for g in groups.values():
            if len(g) < 2: continue
            g = np.array(g)
            for i in g:
                j = g[(tri_i[g] != tri_i[i]) & (np.abs(d[g] - d[i]) < NEAR) & self.ok[self.p[g], self.p[i]]]
                if not len(j): continue
                j = j[((lo[j] < hi[i] + .001) & (hi[j] > lo[i] - .001)).all(1) & ((N[j] * N[i]).sum(1) > .9995)]
                if not len(j): continue
                q, T = W @ A[i], A[j]
                inside = np.ones((len(j), len(q)), bool)
                for a in range(3):
                    e, f = T[:, a], T[:, (a + 1) % 3]
                    inside &= np.cross((f - e)[:, None], q[None] - e[:, None]) @ N[i] > 1e-5
                for k in np.nonzero(inside.any(1))[0]:
                    a, b = i, j[k]
                    x, y = tri_i[a], tri_i[b]
                    key = (x, y) if (self.p[a], -size[x], x) < (self.p[b], -size[y], y) else (y, x)     # the first one stays
                    out[(*key, *np.round(N[i], 2), round(d[i], 2))] = (N[i], d[i], area[i], q[np.nonzero(inside[k])[0][0]], self.names[self.p[a]], self.names[self.p[b]])
        return out

    def push(self, found):
        done = set()
        for (stays, goes, *plane), (n, d, *_) in found.items():
            if (goes, *plane) in done: continue
            done.add((goes, *plane))
            i = np.array(self.of[goes])
            i = i[np.abs(self.v[i] @ n - d) < NEAR]
            self.v[i] += n * STEP

    def write(self):
        for o, b in zip(self.o, self.off):
            m = np.linalg.inv(np.array(o.matrix_world))
            v = self.v[b:b + len(o.data.vertices)] @ m[:3, :3].T + m[:3, 3]
            o.data.vertices.foreach_set('co', v.ravel())
            o.data.update()


def unstick(parts, together, rounds=6):
    s = Scene(parts, together)
    for r in range(rounds):
        found = s.conflicts()
        print('OUT round %d: %d places, %.1f m2' % (r, len(found), sum(q[2] for q in found.values())))
        if not found or r == rounds - 1: break
        s.push(found)
    s.write()
    return found


if __name__ == '__main__':
    import bpy
    HERE = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, HERE)
    sys.dont_write_bytecode = True
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from build import P
    import tiers
    for n, d, a, p, x, y in unstick(P, tiers.together).values(): print('OUT left %-12s %-12s %.3f m2 at %.2f %.2f %.2f' % (x, y, a, *p))
