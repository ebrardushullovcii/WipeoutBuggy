# The tower breaker's bedtime gear. breaker.py pastes this into the desert's breaker.py in place of its apron, mitts and egg, so B, V, place(), around(), carried() and the rest come from there.
# He was asleep in the drowned town when somebody pulled the plug. Now he wears pyjamas and bunny slippers, and he hits towers with the pillows.


def sign(g, lod):
    """The sign from his bedroom door, on a cord round his neck."""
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


OUT = .09      # how far the middle of a pillow sits outside of the hand
def pillows(g, lod):
    """They stick out to the outside, because his hands go to his head in half of the clips. Read from the front, left to right: NIGHT NIGHT."""
    for s, t in ((1, '.L'), (-1, '.R')):
        g.part = 'pillows'; h, e = B['hand' + t]; g.bone = 'hand' + t; d = (V((0, -.218, -.121))).normalized(); side = X; up = side.cross(d); up = up if up.z > 0 else -up; q = lambda a, x, y=0: h + d * a + side * (x + s * OUT * min(1, max(0, a - .03) / .14)) + up * y
        rows = [(.015, .15, .13), (.050, .22, .145), (.09, .300, .115), (.15, .325, .180), (.24, .318, .225), (.34, .314, .235), (.44, .318, .210), (.51, .320, .140), (.555, .318, .060), (.570, .298, .018)]
        if lod: rows = [rows[i] for i in ((0, 2, 5, 9) if lod == 2 else (0, 4, 8))]
        def art(p, a, f, c=h): v = V(p) - c; return ((.25 if v.dot(up) > -.001 and not .25 < f < .75 else .75) + .235 * (v.x - s * OUT) / .35, 1 - min(1, max(0, v.dot(d) / .585)))
        g.loft([(q(a, 0), side * x, up * y) for a, x, y in rows], 'pillow', (24, 0, 6, 4)[lod], k=.92, cap=2, art=art)
        if lod: continue
        P = [q(a, sx * x, 0) for sx, L in ((1, rows[2:]), (-1, rows[:1:-1])) for a, x, y in L]; g.tube(P, .016, 'cord', 6, axis=up, cap=3)      # piping all around
        g.part = 'pillow cords'; ring = [tau * i / 14 for i in range(14)]
        for a in (-.005, .035): g.tube([q(a, .165 * cos(i), .150 * sin(i)) for i in ring], .026, 'cord', 6, closed=True, axis=d)
        for x in (1, -1): c = q(.015, 0, .165); g.tube([c, c + side * x * .09 + up * .07 - d * .02, c + side * x * .19 + up * .06 - d * .03, c + side * x * .17 - up * .0 - d * .02, c], [.016, .020, .022, .020, .016], 'cord', 6, sub=2, axis=d, cap=0)


def slippers(g, lod):
    """Two bunnies. They look where he walks."""
    for s, t in ((1, '.L'), (-1, '.R')):
        g.part = 'slippers'; g.bone = 'foot' + t; a = V((s * .505, .035, 0)); f = V((s * .20, -.98, 0)).normalized(); r = V((-f.y, f.x, 0)); q = lambda x, y, z: a + r * x + f * y + Z * z; n = (18, 0, 6, 4)[lod]
        rows = [(0, .20, .335, .265, 'sole'), (.035, .215, .355, .27, 'bunny'), (.12, .240, .410, .240, 'bunny'), (.20, .222, .370, .200, 'bunny'), (.255, .182, .275, .110, 'bunny'), (.292, .150, .185, .05, 'bunny'), (.298, .10, .12, .02, 'bunny')]
        if lod: rows = [rows[i] for i in ((0, 2, 4, 5) if lod == 2 else (0, 2, 5))]
        g.loft([(q(0, y, z), r * w, f * l) for z, w, l, y, _ in rows], [k[4] for k in rows[:-1]], n, k=.92, cap=2 if lod else 3, fn=lambda p, i: V(p) + Z * (.075 * max(0, ((V(p) - a).dot(f) - .26) / .36) ** 2 if i < 3 else 0))
        for x in (1, -1):
            e = [q(x * .080, .39, .23), q(x * .115, .425, .36), q(x * .175, .43, .47), q(x * .240, .41, .54)]
            if lod: lod == 2 and g.tube([e[0], e[2], e[3]], [(.06, .03), (.07, .03), (.02, .02)], 'bunny', 3, axis=r, cap=2); continue
            g.tube(e, [(.052, .030), (.072, .034), (.066, .030), (.018, .014)], 'bunny', 8, axis=r, cap=2, sub=2); g.tube([p + f * .037 for p in e[:3]] + [e[3] + f * .028 - Z * .03], [(.020, .012), (.040, .016), (.036, .014), (.008, .006)], 'inner', 6, axis=r, cap=2, sub=2)
            c = q(x * .095, .535, .215); g.ball(c, (.040, .036, .050), 'ink', 9, 6); g.ball(c + f * .030 + r * .012 + Z * .020, (.012, .010, .014), 'fluff', 6, 4); g.ball(q(x * .058, .610, .138), (.068, .050, .052), 'inner', 9, 6)
        if lod: continue
        g.ball(q(0, .645, .188), (.038, .028, .026), 'cord', 8, 5); [g.ball(q(x * .021, .650, .096), (.019, .012, .030), 'fluff', 6, 4) for x in (1, -1)]
        g.tube([q(.150 * cos(i), .045 + .165 * sin(i), .300 + .012 * (k % 2)) for k, i in enumerate([tau * j / 16 for j in range(16)])], [(.052, .046) if k % 2 else (.040, .040) for k in range(16)], 'fluff', 7, closed=True, axis=Z); g.ball(q(0, -.195, .15), .075, 'fluff', 9, 6)


def nightcap(g, lod, hair):
    """Pulled over the back of his hair. The quiff in front stays out, because it took him an hour."""
    g.part = 'nightcap'; g.bone = 'head'; c = V((0, -.20, 2.40)); ax = V((0, .50, 1)).normalized(); u = X; v = ax.cross(u); n, fr = {0: (24, (0, .22, .45, .68, .86, 1)), 2: (6, (0, .55, 1)), 3: (4, (0, 1))}[lod]
    def ray(a, t): return (ax * cos(a) + (u * cos(t) + v * sin(t)) * sin(a)).normalized()
    def far(a, t): d = ray(a, t); h = hair.ray_cast(c + d * 1.6, -d)[0]; return (h - c).length if h else .42
    wide = lambda t: radians(76 - 14 * max(0, -(v * sin(t)).normalized().y if abs(sin(t)) > .01 else 0) * abs(sin(t)))
    D = [[max(far(wide(tau * i / n) * f + da, tau * i / n + dt) for da in ((-.10, 0, .10) if f else (0, .1)) for dt in (-.13, 0, .13)) for i in range(n)] for f in fr]; top = max(D[0])
    for _ in range(2 if not lod else 0): D = [D[0]] + [[max(D[r][i] - .004, (D[r][i - 1] + D[r][(i + 1) % n] + D[r - 1][i] + D[min(r + 1, len(fr) - 1)][i]) / 4) for i in range(n)] for r in range(1, len(fr))]
    out = .030 if not lod else .045; P = [[c + ray(wide(tau * i / n) * f, tau * i / n) * (D[r][i] + out) for i in range(n)] for r, f in enumerate(fr) if f]; ids = [[g.vert(p) for p in q] for q in P]; tip = g.vert(c + ax * (top + out + .02))
    def fc(f, a): no = (g.v[f[1]] - g.v[f[0]]).cross(g.v[f[2]] - g.v[f[0]]); o = sum((g.v[i] for i in f), V()) / len(f) - c; k = list(range(len(f))); k = k if no.dot(o) > 0 else k[::-1]; g.face([f[i] for i in k], 'cap', [(0, 0)] * len(f), [a[i] for i in k])
    m_ = len(ids); at_ = lambda r: 1 - .55 * (r + 1) / m_
    for i in range(n):
        j = (i + 1) % n; fc([tip, ids[0][i], ids[0][j]], [((i + .5) / n, 1), (i / n, at_(0)), ((i + 1) / n, at_(0))])
        for r in range(m_ - 1): fc([ids[r][i], ids[r + 1][i], ids[r + 1][j], ids[r][j]], [(i / n, at_(r)), (i / n, at_(r + 1)), ((i + 1) / n, at_(r + 1)), ((i + 1) / n, at_(r))])
    o = c + ax * (top - .06); T = [o, o + V((-.01, .03, .19)), o + V((.03, .13, .29)), o + V((.16, .29, .23)), o + V((.33, .38, .05)), o + V((.43, .36, -.13))]; R = [.25, .205, .160, .120, .085, .05]
    if lod == 3: g.loft([(T[1], X * .2, Y * .2), (T[5], X * .08, Y * .08)], 'cap', 4, cap=0); return
    g.tube(T if not lod else [T[0], T[2], T[4]], R if not lod else [R[0], R[2], .07], 'cap', 14 if not lod else 5, sub=2 if not lod else 0, axis=V((.6, -.8, 0)), cap=0); g.ball(T[-1] - Z * .07 if not lod else T[-1], .135, 'cord', 12 if not lod else 4, 8 if not lod else 3, fn=(lambda p, i: V(p) + (V(p) - (T[-1] - Z * .07)) * (.10 if round(atan2(p[1] - T[-1].y, p[0] - T[-1].x) / tau * 12 + i) % 2 else -.04)) if not lod else None)
    if not lod: g.tube([p + (p - c).normalized() * .012 for p in P[-1]], [(.050, .044) if i % 2 else (.040, .040) for i in range(n)], 'fluff', 8, closed=True, axis=ax)
