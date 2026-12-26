# The tower breaker's gear at the airport. breaker.py pastes this into the desert's breaker.py in place of its apron, mitts and egg, so B, V, around(), carried() and the rest come from there.
# He is a baggage handler. The two suitcases on his fists say FRAGILE, and he has always read that as a wish.


def sign(g, lod):
    """A luggage label on a cord round his neck. It is as big as his chest."""
    g.part = 'sign'; nu, zs = {0: (10, [1.70, 1.60, 1.50, 1.40, 1.30, 1.22]), 2: (2, [1.70, 1.46, 1.22]), 3: (2, [1.70, 1.22])}[lod]; wide = .74; R = []
    for z in zs: R.append([around(wide * (2 * j / nu - 1), z, 0) for j in range(nu + 1)])
    lean = lambda z: (zs[0] - z) / (zs[0] - zs[-1]); top, low = min(p.y for p in R[0]), min(p.y for p in R[-1])      # stiff card: straight up and down, only a little bent round his chest
    P = [[V((p.x, min((top * (1 - lean(z)) + low * lean(z)) - .035 + .10 * (2 * j / nu - 1) ** 2, p.y - .045), z)) for j, p in enumerate(r)] for z, r in zip(zs, R)]; W = [[carried(p) for p in r] for r in P]
    def sheet(off, mat, flip):
        ids = [[g.vert(p + V((0, off, 0)), w) for p, w in zip(r, q)] for r, q in zip(P, W)]; n = len(zs)
        for i in range(n - 1):
            for j in range(nu): c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; c = c[::-1] if flip else c; a = [(k / nu, 1 - lean(zs[e])) for e, k in c] if mat == 'sign' else [(.5, .5)] * 4; g.face([ids[e][k] for e, k in c], mat, a, a)
        return ids
    F = sheet(0, 'sign', False)
    if lod: return
    sheet(.03, 'fluff', True); L = [(0, j) for j in range(nu + 1)] + [(i, nu) for i in range(1, len(zs))] + [(len(zs) - 1, j) for j in range(nu - 1, -1, -1)] + [(i, 0) for i in range(len(zs) - 2, 0, -1)]; g.tube([P[i][j] + V((0, .015, 0)) for i, j in L], .024, 'fluff', 6, closed=True, axis=Y, w=[W[i][j] for i, j in L])
    g.part = 'sign cord'
    for s in (1, -1): a = P[0][nu if s > 0 else 0]; Q = [a + V((-s * .05, -.0, 0))] + [around(s * t, z, .03) for t, z in ((.42, 1.82), (.50, 1.93), (.62, 2.0))] + [V((s * .33, -.10, 2.075))]; g.tube(Q, .020, 'cord', 6, axis=X, w=[W[0][nu if s > 0 else 0]] + [carried(p) for p in Q[1:4]] + [{'chest': .5, 'neck': .5}], cap=0)


def cases(g, lod):
    """A suitcase on each fist, sideways, so the end that hits says FRAGILE. They stick out to the outside, because his hands go to his head in half of the clips."""
    for s, t in ((1, '.L'), (-1, '.R')):
        g.part = 'cases'; h, e = B['hand' + t]; g.bone = 'hand' + t; d = V((0, -.218, -.121)).normalized(); side = X; up = side.cross(d); up = up if up.z > 0 else -up; q = lambda a, x=0, y=0: h + d * a + side * (x + s * .07 * min(1, max(0, a) / .08)) + up * y
        rows = [(.02, .27, .185), (.045, .315, .225), (.53, .315, .225), (.56, .285, .195)] if lod < 3 else [(.03, .30, .21), (.55, .30, .21)]
        g.loft([(q(a), side * x, up * y) for a, x, y in rows], 'case', (16, 0, 4, 4)[lod], k=.35 if not lod else 1, cap=3, **({} if not lod else dict(fn=lambda p, i: q((p - h).dot(d)) + (p - q((p - h).dot(d))) * 1.25)))
        if lod < 3: R = Matrix((side, -d, up)).transposed(); g.plate([(-.25, -.125), (.25, -.125), (.25, .125), (-.25, .125)], .02, 'end', R, q(.562), inset=.97)
        if lod: continue
        g.part = 'case things'
        for a in (.14, .43): g.tube([q(a, .330 * x, .240 * y) for x, y in ((1, .75), (.85, 1), (-.85, 1), (-1, .75), (-1, -.75), (-.85, -1), (.85, -1), (1, -.75))], (.034, .010), 'leather', 5, closed=True, axis=d)
        for x in (1, -1):
            for y in (1, -1): g.ball(q(.525, x * .285, y * .195), (.052, .052, .052), 'metal', 7, 5); g.ball(q(.055, x * .285, y * .195), (.048, .048, .048), 'metal', 6, 4)
        g.tube([q(.18, 0, .225), q(.19, 0, .29), q(.38, 0, .29), q(.39, 0, .225)], (.045, .020), 'leather', 7, axis=X, cap=0, sub=2)      # the handle, on top, where nobody holds it
        for a in (.14, .43): g.plate([(-.035, -.035), (.035, -.035), (.035, .035), (-.035, .035)], .03, 'metal', Matrix((side, -up, d)).transposed(), q(a, .15, .245))


def cans(g, lod, hair):
    """Ear protectors, because of the planes. The band goes over his hair."""
    g.part = 'cans'; g.bone = 'head'; c = V((0, -.17, 2.46)); n = 13 if not lod else 5 if lod == 2 else 0
    if lod == 3: return
    def far(d, y=0): h = hair.ray_cast(c + V((0, y, 0)) + d * 1.6, -d)[0]; return (h - c - V((0, y, 0))).length if h else .40
    side = {}
    for s in (1, -1):
        r = max(far(V((s, 0, dz)).normalized(), dy) for dz in (-.25, 0, .2) for dy in (-.10, 0, .10)) - .02; o = c + V((s * r, 0, -.05)); side[s] = o
        g.lathe(o, V((s, 0, 0)), [(-.05, .155), (.02, .165), (.05, .135)] if not lod else [(-.03, .15), (.10, .13)], 'pad' if not lod else 'cup', 16 if not lod else 5, cap=2 if not lod else 2)
        if not lod: g.lathe(o, V((s, 0, 0)), [(.045, .150), (.13, .140), (.165, .100), (.172, 0)], 'cup', 16, cap=0)
    if not n: return
    P = [c + V((side[1].x * 1.02, 0, .08))]
    for i in range(1, n): a = pi * i / n; d = V((cos(a), 0, sin(a))); P.append(c + d * (max(far((d + V((dx, 0, 0))).normalized(), dy) for dx in (-.12, 0, .12) for dy in (-.05, 0, .05)) + .035))
    P.append(c + V((side[-1].x * 1.02, 0, .08))); g.tube(P, (.050, .022) if not lod else (.06, .03), 'metal' if not lod else 'cup', 6 if not lod else 3, axis=Y, cap=0)
