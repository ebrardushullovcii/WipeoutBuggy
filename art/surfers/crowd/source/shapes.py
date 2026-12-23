"""Small lofting kit. Every face has a paint key and a 0-1 picture coordinate: u runs around a piece with 0.5 at the front, v along it."""
import math
from math import sin, cos, pi, tau, radians, sqrt
from mathutils import Vector as V, Matrix, Euler
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); I3 = Matrix.Identity(3)
def rot(x=0, y=0, z=0): return Euler((radians(x), radians(y), radians(z))).to_matrix()
def pw(a, e): return math.copysign(abs(a) ** e, a)


def curve(pts, n):
    P = [tuple(map(float, p)) for p in pts]; L = len(P); out = []
    for i in range(L - 1):
        a, b, c, d = [P[min(max(j, 0), L - 1)] for j in (i - 1, i, i + 1, i + 2)]
        for q in range(n): t = q / n; out.append(tuple(.5 * (2 * B + (C - A) * t + (2 * A - 5 * B + 4 * C - D) * t * t + (3 * B - A - 3 * C + D) * t ** 3) for A, B, C, D in zip(a, b, c, d)))
    return out + [P[-1]]


class Shape:
    def __init__(s): s.v, s.w, s.f, s.uv, s.key, s.part, s.parts = [], [], [], [], [], '', []; s.bone = 'head'
    def vert(s, p, w=None): w = w or s.bone; s.v.append(tuple(p)); s.w.append(w if isinstance(w, dict) else {w: 1}); return len(s.v) - 1
    def face(s, ids, key, uv): s.f.append(tuple(ids)); s.key.append(key); s.uv.append([tuple(c) for c in uv]); s.parts.append(s.part)

    def loft(s, rows, key, n=12, cap=3, k=1, w=None, vs=None, uv=None, fn=None):
        """rows of (centre, half width vector, half depth vector). key may be one per span."""
        L0 = len(s.f); R = []; vs = vs or [i / (len(rows) - 1) for i in range(len(rows))]
        for i, (c, u, v) in enumerate(rows):
            c, u, v = V(c), V(u), V(v); q = [c] if u.length < 1e-5 else [c + u * pw(sin(tau * j / n - pi), k) - v * pw(cos(tau * j / n - pi), k) for j in range(n)]
            if fn: q = [V(fn(p, i)) for p in q]
            R.append(([s.vert(p, w[i] if w else None) for p in q], q))
        for i in range(len(R) - 1):
            m = key[i] if isinstance(key, list) else key
            for j in range(n):
                q = []
                for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)):
                    ids, pos = R[a]; e = b % len(ids)
                    if ids[e] in [x[0] for x in q]: continue
                    q.append((ids[e], uv(pos[e], (j + .5) / n) if uv else ((j + .5) / n if len(ids) == 1 else b / n, vs[a])))
                if len(q) > 2: s.face([x[0] for x in q], m, [x[1] for x in q])
        for e, bit in ((0, 1), (-1, 2)):
            ids, pos = R[e]
            if len(ids) > 1 and cap & bit: m = key[e] if isinstance(key, list) else key; o = list(range(n))[::1 if e else -1]; s.face([ids[j] for j in o], m, [uv(pos[j], j / n) if uv else (j / n, vs[e]) for j in o])
        o = V(s.v[R[0][0][0]]); vol = 0
        for q in s.f[L0:]:
            for i in range(1, len(q) - 1): vol += (V(s.v[q[0]]) - o).dot((V(s.v[q[i]]) - o).cross(V(s.v[q[i + 1]]) - o))
        if vol < 0: s.f[L0:] = [q[::-1] for q in s.f[L0:]]; s.uv[L0:] = [q[::-1] for q in s.uv[L0:]]
        return s

    def ball(s, c, r, key, n=10, l=6, R=I3, **k):
        r = (r,) * 3 if isinstance(r, (int, float)) else r; a, b, h = [R.col[i] * q for i, q in enumerate(r)]; rows = []
        for i in range(l + 1): t = pi * i / l - pi / 2; q = 0 if i in (0, l) else cos(t); rows.append((V(c) + h * sin(t), a * q, b * q))
        return s.loft(rows, key, n, **k)

    def tube(s, pts, r, key, n=8, axis=None, sub=0, **k):
        r = [r] * len(pts) if isinstance(r, (int, float, tuple)) else r; r = [q if isinstance(q, tuple) else (q, q) for q in r]
        if sub: q = curve([(*p, *a) for p, a in zip(pts, r)], sub); pts, r = [a[:3] for a in q], [(max(a[3], .0005), max(a[4], .0005)) for a in q]
        P = [V(p) for p in pts]; rows = []; u = None
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            if u is None: u = V(axis) if axis is not None else (X if abs(d.x) < .8 else Y)
            v = d.cross(u).normalized(); u = v.cross(d).normalized(); rows.append((p, u * r[i][0], v * r[i][1]))
        return s.loft(rows, key, n, **k)

    def tris(s): return sum(len(f) - 2 for f in s.f)
