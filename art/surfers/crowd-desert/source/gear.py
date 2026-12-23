"""What the six wear and ride in the desert. Head space and helpers come from ../../crowd/source/people.py. d: 0 near, 2 and 3 are the far versions."""
import layout
from people import *
import people


def goggles(s, d, v, x=1.06, y=1.07, front=-1.09, h=.15, wide=.80, frame='fin', cy=.113):
    """Sand goggles pushed up on the forehead: strap, a frame with a notch for the nose, one curved lens. h is half the height."""
    if d < 3: oval(s, v, x, y, .10 if d == 0 else .12, 'band', cy, 22 if d == 0 else 8)
    def at(t, r, out=0): u, w = pw(cos(t), .62) * r, pw(sin(t), .72) * r; w = w if w > 0 else w * (1 - .5 * max(0, 1 - abs(u) * 3.2)); return p(u * wide, front + .32 * u * u + .28 * w * h * H / A - out, v + w * h)
    if d == 0:
        n = 20; T = [tau * i / n for i in range(n)]; s.tube([at(t, 1) for t in T + T[:2]], (A * .062, A * .11), frame, 6, axis=Y, cap=0); G = [([s.vert(at(t, r, o)) for t in T], r) for r, o in ((.97, .02), (.6, .085))]; c = s.vert(at(0, 0, .11))
        C = lambda i, r: (.5 + .5 * r * pw(cos(T[i % n]), .62), .5 + .5 * r * pw(sin(T[i % n]), .72))
        for i in range(n): k = (i + 1) % n; a, b = G[0][0], G[1][0]; s.face((a[i], a[k], b[k], b[i]), 'lens', [C(i, .97), C(k, .97), C(k, .6), C(i, .6)]); s.face((b[i], b[k], c), 'lens', [C(i, .6), C(k, .6), (.5, .5)])
    else: P = [p(t * wide, front + .32 * t * t, v) for t in ((-1, -.45, .45, 1) if d == 2 else (-1, 1))]; s.tube(P, [(H * h, A * .14)] * len(P), 'lens', 6 if d == 2 else 4, axis=Z)
def bandana(s, d):
    """Square of cloth against the sand, tied behind the neck. Pulled down, so the mouth stays free."""
    c = lambda z, y=0: V((0, y, z)); n = (18, 7, 4)[max(0, d - 1)]
    if d < 3: s.loft([(c(z, y), X * r, Y * q) for z, r, q, y in ((1.205, .118, .118, -.05), (1.232, .142, .136, -.058), (1.268, .136, .132, -.064), (1.285, .112, .112, -.064))], 'cloth', n, w=['chest'] * 4)
    q = [((0, -.182, 1.236), .118), ((0, -.206, 1.165), .078), ((0, -.226, 1.085), .008)]; s.tube([a for a, _ in q], [(w, .012) for _, w in q], 'cloth', 8 if d == 0 else 4, axis=X, w=['chest'] * 3)
    if d == 0:
        s.ball((0, .092, 1.245), (.03, .024, .026), 'cloth', 8, 5, w=['chest'] * 6)
        for g in (1, -1): s.tube([(g * .01, .095, 1.24), (g * .045, .118, 1.205), (g * .07, .12, 1.15)], [(.022, .008), (.026, .008), (.006, .004)], 'cloth', 6, axis=X, w=['chest'] * 3)


# ---------------------------------------------------------------- one idea per person
def kip(s, d):      # heard "sea of dunes"
    n = (30, 9, 6)[max(0, d - 1)]; R = []
    for i in range(n + 1): t = tau * i / n; u, w = cos(t), sin(t); x = pw(u, .72) * .98; R.append(p(x, -1.13 + .36 * x * x, .60 + pw(w, .8) * (.235 if w > 0 else .205 - .05 * max(0, 1 - abs(u) * 2.2))))
    s.tube(R, (A * .085, A * .15), 'trim', 8 if d == 0 else 4, axis=Y)
    if d == 0: s.tube([q - V((0, .028, 0)) for q in R], (A * .05, A * .04), 'trim2', 6, axis=Y)
    if d < 3:
        for g in (1, -1): s.tube([p(g * .96, -.78, .60), p(g * 1.09, -.25, .61), p(g * 1.10, .35, .62), p(g * .82, .90, .62), p(0, 1.16, .62)], [(H * .05, .012)] * 5, 'trim', 6 if d == 0 else 4, axis=Z, sub=2 if d == 0 else 0)
    q = [p(1.10, -.66, .40), p(1.22, -.42, .44), p(1.25, -.24, .72), p(1.24, -.14, 1.15), p(1.20, -.10, 1.62)]; s.tube(q if d < 3 else [q[1], q[4]], A * (.115 if d < 3 else .14), 'strap', (12, 6, 4)[max(0, d - 1)], sub=3 if d == 0 else 0)
    if d < 3: s.tube([p(1.205, -.105, 1.50), p(1.198, -.10, 1.66)], A * .15, 'flower', 12 if d == 0 else 6)
    if d == 0: s.ball(p(1.17, -.30, .62), (.018, .03, .03), 'trim2', 8, 5)
def coco(s, d):     # her curls need a bigger hat than anyone sells
    if d < 3: goggles(s, d, .965, 1.10, 1.10, -1.10, .145, .76, 'trim2')
    T = rot(8, 13, 0); o = p(.10, .30, 1.70); q = lambda z: o + T @ V((0, 0, z)); R = lambda r: (T @ X * A * r, T @ Y * A * r)
    prof = [(-.012, .60), (-.022, .92), (.008, .96), (.012, .58), (.085, .50), (.128, .40), (.14, 0)] if d == 0 else [(-.015, .94), (.02, .56), (.13, .42), (.14, 0)]
    s.loft([(q(z), *R(r)) for z, r in prof], 'hat', (22, 8, 5)[max(0, d - 1)], cap=1, vs=[1 - max(0, min(1, (r / .96 if z < .05 else .45 * r / .5))) for z, r in prof])
    if d == 0:
        s.loft([(q(z), *R(r)) for z, r in ((.014, .595), (.018, .615), (.052, .575), (.056, .55))], 'trim', 20)
        for g in (1, -1): s.tube([q(-.01) + T @ V((g * A * .56, 0, 0)), q(-.12) + T @ V((g * A * .80, -.03, 0)), q(-.21) + T @ V((g * A * .86, -.05, 0))], A * .025, 'trim', 5)
    bandana(s, d)
def finn(s, d):     # was sunburned yesterday. Never again
    goggles(s, d, .985, 1.17, 1.13, -1.19, .15, .80)
    if d == 0:      # half a bottle still sits on his nose and ears
        s.tube([p(-.16, -1.30, .485), p(0, -1.37, .50), p(.16, -1.30, .485)], [(.012, .012), (.026, .018), (.012, .012)], 'white', 8, axis=Z, sub=2)
        for x, y, v, r in ((.52, -.98, .47, .03), (-.55, -.965, .455, .034), (-.47, -.985, .50, .022)): s.ball(p(x, y, v), (r, .012, r * .62), 'white', 8, 5)
def luna(s, d):     # heard "boarding" and packed for snow
    n = (26, 9, 6)[max(0, d - 1)]; rows = [(.90, 1.17, .08, 1.11), (.92, 1.27, .08, 1.20), (1.00, 1.27, .08, 1.20), (1.02, 1.19, .09, 1.13), (1.17, 1.07, .10, 1.02), (1.30, .78, .11, .75), (1.385, .30, .12, .29)]
    if d: rows = [rows[i] for i in ((1, 2, 4, 6) if d == 2 else (1, 4, 6))]
    s.loft([(p(0, y, v), X * A * x, Y * A * w) for v, x, y, w in rows], 'hat', n, vs=[1 - (v - .90) / .49 for v, *_ in rows])
    c = p(0, .12, 1.50)
    if d == 0: s.ball(c, A * .27, 'white', 10, 6); [s.ball(c + k * A * .24, A * .13, 'white', 6, 4) for k in sphere(16)]
    else: s.ball(c, A * .34, 'white', *((6, 4), (4, 3))[d - 2])
    if d < 3: goggles(s, d, 1.02, 1.30, 1.23, -1.27, .15, .80, cy=.08)
    cc = lambda z, y=0: V((0, y, z)); m = (20, 7, 4)[max(0, d - 1)]      # knitted scarf, one end hangs in front
    s.loft([(cc(z, y), X * r, Y * q) for z, r, q, y in ((1.185, .125, .125, -.05), (1.20, .165, .155, -.055), (1.255, .17, .16, -.062), (1.285, .135, .13, -.064))], 'cloth', m, w=['chest'] * 4)
    s.tube([(-.07, -.205, 1.235), (-.085, -.225, 1.12), (-.08, -.215, .96)], [(.045, .02), (.05, .016), (.052, .014)], 'cloth', 8 if d == 0 else 4, axis=X, w=['chest', 'chest', {'chest': .5, 'spine': .5}])
def bo(s, d):       # the same hat, now with a neck flap, as desert hikers wear
    n = (15, 7, 4)[max(0, d - 1)]; rows = [(.90, 1.10, 1.05), (.66, 1.27, 1.24), (.40, 1.30, 1.32), (.12, 1.34, 1.42)]; rows = rows if d == 0 else [rows[0], rows[1], rows[3]] if d == 2 else [rows[0], rows[3]]; G = []
    for side in (0, 1):     # a curtain around the back, a finger thick so it has two sides
        R_ = []
        for v, x, y in rows:
            q = []
            for i in range(n):
                t = -1.98 + 3.96 * i / (n - 1); f = 1 + (.035 * cos(i * 2.6) if d == 0 and v < .5 else 0) - .05 * side; q.append(s.vert(p(sin(t) * x * f, .08 + cos(t) * y * f, v)))
            R_.append(q)
        G.append(R_)
    m = len(rows); C = lambda i, j: (i / (n - 1), .02 + .96 * (1 - j / (m - 1)))
    for j in range(m - 1):
        for i in range(n - 1):
            o = (G[0][j][i], G[0][j + 1][i], G[0][j + 1][i + 1], G[0][j][i + 1]); s.face(o, 'cloth', [C(i, j), C(i, j + 1), C(i + 1, j + 1), C(i + 1, j)]); o = (G[1][j][i], G[1][j][i + 1], G[1][j + 1][i + 1], G[1][j + 1][i]); s.face(o, 'cloth', [C(i, j), C(i + 1, j), C(i + 1, j + 1), C(i, j + 1)])
    for i in range(n - 1): s.face((G[0][-1][i], G[1][-1][i], G[1][-1][i + 1], G[0][-1][i + 1]), 'trim2', [(.5, .5)] * 4)
    for j in range(m - 1): s.face((G[0][j][0], G[1][j][0], G[1][j + 1][0], G[0][j + 1][0]), 'trim2', [(.5, .5)] * 4); s.face((G[0][j][-1], G[0][j + 1][-1], G[1][j + 1][-1], G[1][j][-1]), 'trim2', [(.5, .5)] * 4)
def june(s, d):     # soft ice cream needs shade, or it melts
    goggles(s, d, .975, 1.20, 1.15, -1.18, .145, .76)
    T = rot(-10, 16, 0); b = p(.10, .16, 1.52); q = lambda z: b + T @ V((0, 0, z)); n = (16, 8, 5)[max(0, d - 1)]
    if d < 3: s.tube([q(0), q(.33)], .0085, 'trim2', 6 if d == 0 else 4)
    s.loft([(q(z), T @ X * r, T @ Y * r) for z, r in (((.20, .205), (.212, .213), (.268, .125), (.315, .012)) if d == 0 else ((.20, .21), (.315, .012)))], 'cloth', n, vs=(0, .04, .5, 1) if d == 0 else (0, 1)); d == 0 and s.ball(q(.332), .016, 'flower', 8, 5)
    bandana(s, d)
GEAR = dict(kip=kip, coco=coco, finn=finn, luna=luna, bo=bo, june=june)


# ---------------------------------------------------------------- sandboards: as long and as thick as the surfboards, so every grip and clip still fits
OUT = {     # height along the board, half width. Round and turned up at both ends, no fins
    'kip': [(-.90, .06), (-.885, .13), (-.82, .215), (-.66, .272), (-.38, .272), (-.12, .266), (.12, .266), (.38, .272), (.66, .272), (.82, .215), (.885, .13), (.915, .07), (.927, .01)],
    'coco': [(-.9, .10), (-.885, .165), (-.80, .235), (-.62, .272), (-.38, .272), (-.12, .268), (.12, .268), (.38, .272), (.62, .272), (.80, .235), (.885, .165), (.915, .10), (.927, .02)],
    'finn': [(-.9, .15), (-.89, .19), (-.80, .245), (-.62, .27), (-.38, .268), (-.12, .262), (.12, .262), (.38, .268), (.62, .27), (.78, .21), (.88, .12), (.915, .06), (.927, .01)],
    'luna': [(-.9, .05), (-.885, .12), (-.82, .20), (-.66, .262), (-.38, .258), (-.12, .25), (.12, .25), (.38, .258), (.66, .262), (.82, .20), (.885, .12), (.915, .06), (.927, .01)],
    'bo': [(-.9, .16), (-.885, .205), (-.80, .25), (-.62, .27), (-.38, .27), (-.12, .268), (.12, .268), (.38, .27), (.62, .27), (.80, .25), (.885, .205), (.915, .175), (.927, .15)],
    'june': [(-.9, .20), (-.89, .225), (-.80, .245), (-.60, .25), (-.38, .25), (-.12, .25), (.12, .25), (.30, .245), (.50, .215), (.68, .165), (.82, .105), (.91, .05), (.927, .01)]}   # the ironing board
people.OUTLINE.update(OUT)
def board(s, look, d):
    s.bone = 'board'; s.part = 'board'; O = OUT[look]; iron = look == 'june'; pt = lambda x, y, z: BC + BR @ V((x, y, z)); y0 = lambda z: 0 if iron else -.115 * max(0, (abs(z) - .52) / .4) ** 2
    if d == 0:
        def tex(q, u): l = BR.transposed() @ (q - BC); x = min(1, max(0, .5 + l.x / .57)); return (x if .25 < u < .75 else 1 - x, min(1, max(0, (l.z + .905) / 1.84)))
        s.loft([(V((0, y0(z), z)), X * w, Y * (.030 if iron else .026 - .008 * (abs(z) / .93) ** 2)) for z, w in O], 'deck', 16, k=.667, uv=tex, fn=lambda q, i: pt(*q))
        for g in (1, -1): s.tube([pt(g * w, y0(z), z) for z, w in O], [.004] + [.010] * 11 + [.003], 'rail', 6)
        if iron:    # its folded legs
            for a, b in (((-.13, .52), (.13, -.62)), ((.13, .52), (-.13, -.62))): s.tube([pt(a[0], .046, a[1]), pt(b[0], .046, b[1])], .0105, 'metal', 6)
            for z, w in ((-.62, .19), (.52, .16)): s.tube([pt(-w, .046, z), pt(w, .046, z)], .012, 'fin', 7)
        else:
            for z, tilt in ((-.33, .16), (.33, -.16)):      # two bindings
                s.tube([pt(x, y, z + tilt * x) for x, y in ((-.125, -.020), (-.115, -.060), (-.055, -.088), (.055, -.088), (.115, -.060), (.125, -.020))], [(.036, .009)] * 6, 'fin', 7, axis=BR @ Z, sub=1)
                s.ball(pt(.118, -.052, z + tilt * .118), (.018, .016, .026), 'metal', 7, 4)
    else:
        q = [O[i] for i in ((0, 2, 4, 6, 8, 10, 12) if d < 3 else (0, 3, 6, 9, 12))]; rows = []
        for z, w in q: rows.append([s.vert(pt(x, y + y0(z), z)) for x, y in ((-w, -.024), (w, -.024), (w, .024), (-w, .024))])
        for i, (lo, hi) in enumerate(zip(rows, rows[1:])):
            for j in range(4): k = (j + 1) % 4; c = [(.5 + g * q[e][1] / .57, (q[e][0] + .905) / 1.84) for e, g in ((i, -1), (i, 1), (i + 1, 1), (i + 1, -1))]; c = [(1 - a, b) for a, b in c] if j == 2 else c; s.face((lo[j], lo[k], hi[k], hi[j]), 'rail' if j % 2 else 'deck', c)
        s.face(rows[0][::-1], 'rail', [(.5, .5)] * 4); s.face(rows[-1], 'rail', [(.5, .5)] * 4)
    s.bone = 'head'
