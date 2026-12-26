# The tower breaker's moon gear. breaker.py pastes this into the desert's breaker.py, together with the dam's sign(), so B, V, place(), around(), carried() and the rest come from there.
# Somebody told him that the moon is made of cheese. He checked, then he picked two pieces that fit his hands.
OUT = .09      # how far the middle of a rock sits outside of the hand
HOLES = [((.2, -.9, .5), .55, .16), ((-.8, -.3, .6), .48, .15), ((.9, .1, .35), .50, .16), ((-.3, .5, .85), .42, .13), ((.5, .7, -.4), .5, .15), ((-.7, .5, -.4), .46, .15), ((.1, -.4, -.95), .5, .14), ((-.5, -.9, -.2), .36, .12), ((.65, -.65, -.3), .34, .11)]


def rocks(g, lod):
    """Two pieces of moon. They stick out to the outside, because his hands go to his head in half of the clips. He has had a bite of one."""
    for s, t in ((1, '.L'), (-1, '.R')):
        g.part = 'rocks'; h, e = B['hand' + t]; g.bone = 'hand' + t; d = (V((0, -.218, -.121))).normalized(); up = X.cross(d); up = up if up.z > 0 else -up; c = h + d * .275 + X * s * OUT; R = Matrix((X * s, d, up)).transposed(); size = V((.335, .315, .285)); n, l = {0: (24, 13), 2: (6, 4), 3: (4, 3)}[lod]
        def lump(p, i=0):
            q = R.transposed() @ (V(p) - c); u = V((q.x / size.x, q.y / size.y, q.z / size.z)); k = u.length
            if k < 1e-6: return V(p)
            u /= k; f = 1 + .055 * sin(3.1 * u.x + 2 * u.y + s) + .05 * sin(4.3 * u.z - 2.2 * u.x) + .035 * sin(5 * u.y + 3 * u.z)
            if not lod:
                for w, r, deep in HOLES: a = u.angle(V(w)); f -= deep * (1 - ease(a / (r * .62))) if a < r * .62 else 0; f += .022 * max(0, 1 - abs(a / (r * .72) - 1) * 5)
                if s < 0:
                    for w in ((.75, .75, .25), (.95, .35, .30), (.42, 1.0, .22)): a = u.angle(V(w)); f -= .30 * max(0, 1 - (a / .42) ** 2)      # teeth
            return c + R @ V((u.x * size.x, u.y * size.y, u.z * size.z)) * f
        g.ball(c, tuple(size), 'rock', n, l, R, fn=lump)
        if lod: continue
        for w, r, deep in HOLES[:7]: u = V(w).normalized(); p = lump(c + R @ V((u.x * size.x, u.y * size.y, u.z * size.z))); o = (R @ V((u.x / size.x, u.y / size.y, u.z / size.z))).normalized(); a = o.cross(X if abs(o.x) < .8 else Y).normalized(); g.ball(p, (r * .125, r * .125, .010), 'hole', 9, 4, Matrix((a, o.cross(a), o)).transposed())
        g.part = 'cuffs'; ring = [tau * i / 14 for i in range(14)]
        for a, r in ((-.055, .150), (-.015, .165)): g.tube([h + d * a + X * r * cos(i) + up * r * .92 * sin(i) for i in ring], .030, 'cord' if a < -.03 else 'fluff', 6, closed=True, axis=d)


def boots(g, lod):
    """Moon boots, from the ski holiday."""
    for s, t in ((1, '.L'), (-1, '.R')):
        g.part = 'boots'; g.bone = 'foot' + t; a = V((s * .505, .035, 0)); f = V((s * .20, -.98, 0)).normalized(); r = V((-f.y, f.x, 0)); q = lambda x, y, z: a + r * x + f * y + Z * z; n = (18, 0, 6, 4)[lod]
        rows = [(0, .215, .335, .235, 'sole'), (.050, .230, .355, .24, 'sole'), (.056, .215, .335, .235, 'fluff'), (.13, .238, .345, .210, 'cord'), (.20, .215, .300, .165, 'fluff'), (.27, .200, .235, .090, 'fluff'), (.33, .175, .185, .035, 'fluff'), (.345, .11, .12, .02, 'fluff')]
        if lod: rows = [rows[i] for i in ((0, 1, 3, 6) if lod == 2 else (0, 3, 6))]
        g.loft([(q(0, y, z), r * w, f * l) for z, w, l, y, _ in rows], [k[4] for k in rows[:-1]], n, k=.88, cap=2 if lod else 3)
        if lod: continue
        for z, w, k in ((.335, .205, 'fluff'), (.40, .195, 'cord')): g.tube([q(w * cos(i), .035 + (w + .01) * sin(i), z) for i in [tau * j / 16 for j in range(16)]], .048, k, 7, closed=True, axis=Z)
        for x in (1, -1): g.tube([q(x * .07, .42, .215), q(x * -.03, .33, .262), q(x * .07, .24, .30)], [(.020, .012)] * 3, 'ink', 5, axis=Y)      # laces


def grater(g, lod, hair):
    """A helmet that is also a tool. It sits a bit askew, because it wasn't made for hair like his."""
    g.part = 'grater'; g.bone = 'head'; M0 = g.M; g.M = at((.03, -.12, 2.62), rot(-9, 9, 14)); rows = [(-.02, .315, .275), (0, .325, .285), (.46, .215, .185), (.485, .20, .17)]; n = 12 if not lod else 4
    ringed = lambda p, j, f: (j, min(1, max(0, p_z(p) / .47))); p_z = lambda p: p[2]
    rows = rows if not lod else [rows[0], rows[3]]; g.loft([((0, 0, z), X * a, Y * b) for z, a, b in rows], 'grater', n, k=.38 if not lod else 1, cap=2, vs=[0, .02, .97, 1] if not lod else [0, 1])
    if not lod:
        g.tube([(.33 * cos(q) * (1 if abs(cos(q)) > .7 else 1), .29 * sin(q), .0) for q in [tau * i / 20 for i in range(20)]], (.022, .030), 'cord', 5, closed=True, axis=Z)
        g.tube([(-.135, 0, .47), (-.13, 0, .60), (-.06, 0, .665), (.06, 0, .665), (.13, 0, .60), (.135, 0, .47)], (.030, .042), 'cord', 8, axis=Y, sub=2, cap=0)
        for x, y, z, k in ((.30, -.10, .19, 0), (.27, .08, .30, 1), (-.27, -.12, .24, 0), (.10, -.265, .14, 1)): g.tube([(x, y, z), (x * 1.12, y * 1.15, z - .02), (x * 1.18, y * 1.2, z - .09)], [.022, .024, .008], 'inner', 5)      # shavings
    elif lod == 2: g.loft([((0, 0, z), X * .13, Y * .04) for z in (.48, .66)], 'cord', 4, cap=2)
    g.M = M0
