# The tower breaker's farm gear. breaker.py pastes this into the desert's breaker.py in place of its apron, mitts and egg, so B, V, around(), carried() and the rest come from there.
# He grew the two biggest pumpkins in the county and nobody gave him a prize. His dungarees had two straps this morning.


def dungarees(g, lod):
    """The bib, the strap that is left and the one that isn't. Trousers and shirt are in the picture."""
    g.part = 'bib'; nu, zs, wide = {0: (10, [1.76, 1.66, 1.56, 1.46, 1.36, 1.26, 1.17], .60), 2: (3, [1.76, 1.46, 1.17], .60), 3: (2, [1.76, 1.17], .60)}[lod]; w = lambda z: wide * (1 + .18 * (zs[0] - z) / (zs[0] - zs[-1]))
    P = [[around(w(z) * (2 * j / nu - 1), z, .034 if not lod else .05) for j in range(nu + 1)] for z in zs]
    if not lod:
        for _ in range(3): P = [[p if j in (0, nu) else p + V((0, min(0, ((q[j - 1] + q[j + 1]) / 2 - p).y), 0)) * .6 for j, p in enumerate(q)] for q in P]
    W = [[carried(p) for p in q] for q in P]; ids = [[g.vert(p, k) for p, k in zip(q, r)] for q, r in zip(P, W)]; n = len(zs)
    for i in range(n - 1):
        for j in range(nu): c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; a = [(k / nu, 1 - (zs[0] - zs[e]) / (zs[0] - zs[-1])) for e, k in c]; g.face([ids[e][k] for e, k in c], 'bib', a, a)
    if not lod: L = [(i, 0) for i in range(n - 1, 0, -1)] + [(0, j) for j in range(nu + 1)] + [(i, nu) for i in range(1, n)]; g.tube([P[i][j] for i, j in L], .020, 'strap', 6, axis=Y, w=[W[i][j] for i, j in L])
    g.part = 'strap'; s = 1      # over his left shoulder and across his back, where the picture goes on
    Q = [around(s * t, z, .036) for t, z in ((.40, 1.70), (.44, 1.82), (.52, 1.93), (.64, 2.0))] + [V((s * .36, -.06, 2.10)), around(pi - s * .60, 2.02, .036), around(pi - s * .52, 1.90, .036)]; k = [carried(p) for p in Q]; Q, k = (Q, k) if not lod else (Q[::2], k[::2])
    if lod < 3: g.tube(Q, [(.052, .016)] * len(Q) if not lod else [(.06, .03)] * len(Q), 'strap', 8 if not lod else 4, axis=X, w=k, cap=3)
    if lod: return
    for t in (.42, -.42): c = around(t, 1.70, .062); g.ball(c, (.040, .026, .040), 'brass', 10, 6, w=[carried(c)] * 7)
    R = [around(-.42, 1.70, .070), around(-.50, 1.66, .090), around(-.60, 1.56, .10), around(-.62, 1.43, .11), around(-.55, 1.33, .12)]; g.tube(R, [(.045, .014)] * 5, 'strap', 8, axis=X, w=[carried(p) for p in R], cap=3)
    c = R[-1] - Z * .03; g.tube([c + V((.034 * cos(t), 0, .034 * sin(t))) for t in [tau * i / 10 for i in range(10)]], .009, 'brass', 5, closed=True, axis=Y, w=[carried(R[-1])] * 10)      # its buckle still hangs there
    g.part = 'straw'      # he chews on it
    for i, (t, z) in enumerate(((.30, 1.79), (.22, 1.80), (.36, 1.785))): c = around(t, z - .06, .055); g.tube([c, c + V((.02 * (i - 1), -.03, .10)), c + V((.06 * (i - 1), -.05, .19 + .03 * i))], [.011, .010, .003], 'straw', 4, w=[carried(c)] * 3)


def pumpkins(g, lod):
    """One on each hand, carved. The face looks where he looks, and the flat end is what the tower gets."""
    for s, t in ((1, '.L'), (-1, '.R')):
        g.part = 'pumpkins'; h, e = B['hand' + t]; g.bone = 'hand' + t; d = V((0, -.218, -.121)).normalized(); side = X; up = side.cross(d); up = up if up.z > 0 else -up; o = h + side * s * .06; q = lambda a, x=0, y=0: o + d * a + side * x + up * y
        rows = [(.000, .165), (-.015, .215), (.030, .300), (.110, .368), (.210, .398), (.310, .392), (.410, .345), (.490, .255), (.535, .140), (.520, .050), (.505, 0)]
        if lod: rows = [rows[i] for i in ((1, 3, 5, 7, 8) if lod == 2 else (1, 4, 8))]
        n = (40, 0, 8, 4)[lod]
        def ribs(p, i): p = V(p); r = p - (o + d * (p - o).dot(d)); a = atan2(r.dot(side), r.dot(-d.cross(side))) if r.length > 1e-4 else 0; return p - r * (.11 * max(0, cos(a * 10)) ** 6 if not lod else 0)
        g.loft([(q(a), side * r, up * r) for a, r in rows], 'pumpkin', n, k=1, cap=2 if lod else 0, fn=ribs, art=lambda p, u, f: (.5 + (V(p) - o).dot(side) / .82, .5 + (V(p) - o).dot(up) / .82))
        if lod: continue
        g.loft([(q(a), side * r, up * r) for a, r in ((-.010, .205), (.060, .175), (.060, .02))], 'inside', 20, cap=0)
        for i in range(5):      # vine round the wrist, with leaves
            x = tau * i / 5 + .3; c = q(-.030, .215 * cos(x), .215 * sin(x)); r = (side * cos(x) + up * sin(x)); u = d.cross(r); g.loft([(c, u * .02, d * .010), (c + r * .07 - d * .015, u * .085, d * .012), (c + r * .15 + d * .02, u * .060, d * .010), (c + r * .21 + d * .06, u * .004, d * .003)], 'vine', 6, cap=3)
        g.tube([q(-.035, .20 * cos(x), .20 * sin(x)) for x in [tau * i / 16 for i in range(16)]], .030, 'stem', 6, closed=True, axis=d)
        c = q(.10, 0, .345); g.tube([c, c + up * .10 - d * .02, c + up * .17 - d * .07 + side * s * .03], [.055, .042, .050], 'stem', 7, axis=side)
