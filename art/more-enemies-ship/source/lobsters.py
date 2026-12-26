# The tower breaker's dinner. breaker.py pastes this into the desert's breaker.py in place of its apron, mitts and egg, so B, V, place(), around(), carried() and the rest come from there.
# He is from room service, and the restaurant's two lobsters jumped onto his fists. He never asked them. They love it.


def bib(g, lod):
    """The paper bib that comes with lobster."""
    g.part = 'bib'; nu = (12, 0, 3, 2)[lod]; rows = {0: [(1.82, .40), (1.75, .50), (1.66, .58), (1.55, .63), (1.44, .64), (1.33, .60), (1.25, .48)], 2: [(1.80, .42), (1.54, .62), (1.26, .52)], 3: [(1.80, .46), (1.26, .58)]}[lod]; z0, z1 = rows[-1][0], rows[0][0]
    def sheet(off, mat, flip):
        ids = []
        for z, w in rows: q = [around(w * (2 * j / nu - 1), z, off) for j in range(nu + 1)]; ids.append([g.vert(p, carried(p)) for p in q])
        for i in range(len(rows) - 1):
            for j in range(nu):
                c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; c = c[::-1] if flip else c; a = [(.5 + rows[e][1] / .64 * (k / nu - .5), (rows[e][0] - z0) / (z1 - z0)) for e, k in c]; g.face([ids[e][k] for e, k in c], mat, a, a)
    sheet(.040 if not lod else .045, 'bib', False)
    if lod: return
    L = [(0, j) for j in range(nu + 1)] + [(i, nu) for i in range(1, len(rows))] + [(len(rows) - 1, j) for j in range(nu - 1, -1, -1)] + [(i, 0) for i in range(len(rows) - 2, 0, -1)]; P = [around(rows[i][1] * (2 * j / nu - 1), rows[i][0], .036) for i, j in L]; g.tube(P, .022, 'claw', 5, closed=True, axis=Y, w=[carried(p) for p in P])
    for s in (1, -1): Q = [around(s * t, z, .03) for t, z in ((.40, 1.82), (.50, 1.93), (.62, 2.0))]; g.tube(Q + [V((s * .33, -.10, 2.075))], .020, 'claw', 5, axis=X, w=[carried(p) for p in Q] + [{'chest': .5, 'neck': .5}], cap=0)


def lobsters(g, lod):
    """One for each fist, head first."""
    for s, t in ((1, '.L'), (-1, '.R')):
        g.part = 'lobsters'; h, e = B['hand' + t]; g.bone = 'hand' + t; d = V((0, -.218, -.121)).normalized(); up = X.cross(d); up = up if up.z > 0 else -up; q = lambda a, x, y=0: h + d * a + X * (s * x) + up * y
        rows = [(-.05, .13, .12), (.02, .205, .185), (.14, .250, .220), (.28, .245, .210), (.40, .195, .165), (.48, .115, .095), (.515, .03, .03)]
        if lod: rows = [rows[i] for i in ((0, 2, 4, 6) if lod == 2 else (2, 5))]
        def art(p, a, f, c=h): v = V(p) - c; return (min(1, max(0, .5 + s * v.x / .52)), 1 - min(1, max(0, (v.dot(d) + .05) / .57)) if v.dot(up) > -.05 else .02)
        g.loft([(q(a, 0), X * x, up * y) for a, x, y in rows], 'shell', (18, 0, 6, 4)[lod], cap=2, art=art)
        for x in (1, -1):      # claws up, like a boxer who won
            c = q(.52, x * .235, .085)
            if lod == 3: g.tube([q(.36, x * .20, .06), q(.70, x * .26, .09)], [.125, .025], 'claw', 3, cap=0); continue
            if lod == 2: g.tube([q(.34, x * .17, .04), q(.50, x * .25, .09), q(.70, x * .24, .10)], [.05, .125, .02], 'claw', 4, cap=2); continue
            g.tube([q(.30, x * .19, .03), q(.38, x * .275, .05), q(.44, x * .265, .08)], [.050, .046, .055], 'shell', 7, cap=0, art=lambda p, a, f: (.5, .3))
            g.tube([q(.42, x * .26, .08), q(.50, x * .275, .09), q(.58, x * .275, .10), q(.66, x * .235, .10), q(.71, x * .175, .10)], [(.055, .055), (.110, .080), (.105, .075), (.055, .045), (.008, .008)], 'claw', 9, axis=X, cap=2)
            g.tube([q(.48, x * .20, .10), q(.56, x * .150, .11), q(.635, x * .145, .11)], [(.050, .050), (.042, .040), (.006, .006)], 'claw', 6, axis=X, cap=2)
            # eyes on stalks, squeezed shut with joy on one and wide open on the other
            k = q(.36, x * .085, .165); o = q(.385, x * .105, .285); g.tube([k, o], [.030, .024], 'shell', 6, cap=0, art=lambda p, a, f: (.5, .3)); g.ball(o + up * .025, .062, 'white', 10, 7); f_ = (d * .75 + up * .35).normalized()
            if s > 0: g.ball(o + up * .025 + f_ * .042, .036, 'ink', 8, 5); g.ball(o + up * .050 + f_ * .068 + X * .012, .012, 'white', 5, 3)
            else: g.tube([o + up * .012 + X * -.040 + f_ * .058, o + up * .052 + f_ * .070, o + up * .012 + X * .040 + f_ * .058], .012, 'ink', 5, sub=2, cap=3)
            g.ball(q(.425, x * .105, .110), (.034, .024, .024), 'pink', 6, 4)
            g.tube([q(.45, x * .045, .09), q(.55, x * .06, .26), q(.56, x * .13, .43), q(.50, x * .22, .53)], [.016, .013, .010, .004], 'claw', 5, sub=2, cap=0)
            for i in range(3): a = .06 + .09 * i; g.tube([q(a, x * .21, -.08), q(a - .01, x * .315, -.10), q(a + .02, x * .335, -.20)], [.024, .020, .006], 'claw', 5, cap=0)
        if lod: continue
        g.tube([q(.455, -.075, .078), q(.492, -.035, .050), q(.500, .0, .042), q(.492, .035, .050), q(.455, .075, .078)], .013, 'ink', 5, sub=1, cap=3)      # the smile
        g.part = 'lobster tails'      # curled round the outside of his arm
        T = [q(-.01, .10, .10), q(-.09, .22, .17), q(-.09, .345, .20), q(.0, .43, .19), q(.09, .435, .16)]; g.tube(T, [(.13, .10), (.125, .088), (.105, .075), (.085, .055), (.07, .030)], 'shell', 10, sub=2, axis=up, cap=0, art=lambda p, a, f: (.5 + .4 * cos(tau * a), 1 - ((V(p) - h).length * 14 % 1) * .10))
        for k, w_ in ((-.8, .8), (0, 1), (.8, .8)): e_ = T[-1]; v = (d * cos(k) + up * sin(k)).normalized(); g.tube([e_, e_ + v * .08, e_ + v * .155 * w_], [(.03, .016), (.060, .018), (.030, .010)], 'claw', 6, axis=v.cross(X), cap=2)
