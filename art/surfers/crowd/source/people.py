"""The five new surfers: hair, hats, faces, swimwear and boards on the approved surfer's body and skeleton.
Head space p(x, y, v): x to their left, -y forward, both in half head widths; v 0 at the chin, 1 at the crown."""
from shapes import *
import random
A, CY, CZ, H = .277, -.095, 1.235, .535
def p(x, y, v): return V((A * x, CY + A * y, CZ + H * v))
def r3(x, y, v): return (A * x, A * y, A * v)
def oval(s, v, x, y, h, key, cy=.113, n=24):
    """Band around the head."""
    c = p(0, cy, v); s.loft([(c + Z * h * q, X * A * x * k, Y * A * y * k) for q, k in ((-.5, .97), (-.35, 1), (.35, 1), (.5, .97))], key, n)
def cap(s, key='root', x=1.045, y=.9, z=.745, n=18, l=9): s.ball(p(0, .092, .71), r3(x, y, z), key, n, l)
def lumps(pts, amp, size):
    def f(c):
        def g(q, i): d = (q - c); u = d.normalized(); return c + d * (1 + amp * max(max(0, 1 - ((u - k).length / size) ** 2) for k in pts))
        return g
    return f
def sphere(n): return [V((cos(i * 2.39996) * sqrt(1 - (1 - 2 * (i + .5) / n) ** 2), sin(i * 2.39996) * sqrt(1 - (1 - 2 * (i + .5) / n) ** 2), 1 - 2 * (i + .5) / n)) for i in range(n)]


def brows(s, L, R, r=1):
    for sg, q in ((1, L), (-1, R)): s.tube([p(sg * x, y, v) for x, y, v in zip((.075, .21, .42, .59, .775), (-.95, -.97, -.925, -.8, -.632), q)], [A * k * r for k in (.03, .07, .072, .048, .008)], 'brow', 8, axis=Z)
def lashes(s):
    for g in (1, -1): s.tube([p(g * .66, -.72, .63), p(g * .74, -.70, .665), p(g * .80, -.66, .72)], [A * .03, A * .028, A * .004], 'lash', 5)


# ---------------------------------------------------------------- hair. d: 0 near, 2 and 3 are the far versions
def coco(s, d):
    c = p(-.07, .32, .96); R = r3(1.25, 1.16, 1.24)
    if d == 0:
        cap(s); oval(s, .80, 1.06, 1.07, .085, 'band'); T = rot(-16); s.ball(c, tuple(.9 * q for q in R), 'root', 14, 8, T)
        for i, k in enumerate(sphere(74)):      # springy curls all over, open around the face
            q = c + T @ V((k.x * R[0] * .87, k.y * R[1] * .87, k.z * R[2] * .87)); y = (q.y - CY) / A; v = (q.z - CZ) / H
            if y < -.3 and v < .93 or v < .43: continue
            if y < -.8: q.y = CY - .8 * A
            s.ball(q, A * (.27 + .05 * sin(i * 2.3)), 'hair', 7, 5, rot(i * 40, i * 70, 0))
        fl = p(.83, -.72, .86)
        for i in range(5): t = i * tau / 5; s.ball(fl + V((.6, -.75, 0)).normalized() * .02 + (V((.75, .6, 0)).normalized() * cos(t) + Z * sin(t)) * .042, (.03, .03, .03), 'flower', 7, 5)
        s.ball(fl + V((.6, -.75, 0)).normalized() * .045, .024, 'trim2', 7, 5)
    else: n, l = ((11, 6), (6, 4))[d - 2]; s.ball(c, tuple(1.08 * q for q in R), 'hair', n, l, rot(-16)); d == 2 and s.loft([(p(0, .1, v), X * A * 1.08, Y * A * 1.08) for v in (.74, .88)], 'band', 8, cap=0)
def finn(s, d):
    b = p(0, .42, 1.34)
    if d == 0:
        cap(s, 'root', 1.04)
        for i in range(-4, 5):
            u = i * .235; s.tube([p(u * .9, -.80 + .36 * u * u, .93 - .16 * u * u), p(u * 1.02, -.6 + .38 * u * u, 1.07 - .16 * u * u), p(u * .95, -.05 + .1 * u * u, 1.2 - .13 * u * u), p(u * .4, .32, 1.27)], [A * k * (1 - .12 * abs(u)) for k in (.09, .17, .19, .1)], 'hair', 8, axis=X, sub=2)
        for i in range(-3, 4): u = i * .3; s.tube([p(u, .75 - .3 * u * u, .42), p(u * 1.05, .98 - .38 * u * u, .7), p(u * .7, .8 - .2 * u * u, 1.05), p(u * .3, .5, 1.27)], [A * k for k in (.06, .2, .2, .1)], 'hair', 7, axis=X, sub=1)
        s.loft([(b + V((0, .01, -.045)) + Z * q, X * A * .3, Y * A * .3) for q in (-.018, .018)], 'band', 12); s.ball(b + Z * .035, r3(.46, .44, .4), 'hair', 14, 8, rot(12)); s.tube([b + V((0, 0, .11)), b + V((.05, .03, .15)), b + V((.1, .02, .15))], [.035, .028, .003], 'hair', 6)
        # jaw beard, far away from the mouth, with a swept point
        for sg in (1, -1): s.tube([p(sg * .99, -.2, .62), p(sg * 1.0, -.36, .36), p(sg * .86, -.55, .14), p(sg * .56, -.74, .02)], [A * k for k in (.05, .11, .15, .18)], 'hair', 8, sub=2)
        for i in range(-2, 3): u = i * .22; s.tube([p(u, -.78 + .3 * u * u, .045), p(u * .95, -.88 + .3 * u * u, -.02), p(u * .62, -.92, -.09 + .1 * abs(u)), p(u * .3, -.89, -.16 + .2 * abs(u))], [A * k for k in (.1, .18, .14, .01)], 'hair', 8, axis=X, sub=1)
    else:
        n = (9, 5)[d - 2]; s.loft([(p(0, .1, .74), X * A * 1.07, Y * A * 1.02), (p(0, .12, 1.0), X * A * 1.03, Y * A * .96), (p(0, .3, 1.26), X * A * .5, Y * A * .5)], 'hair', n, cap=2); s.ball(b + Z * .03, r3(.5, .5, .46), 'hair', *((7, 5), (4, 3))[d - 2])
        s.loft([(p(0, -.74, .09), X * A * .72, Y * A * .24), (p(0, -.86, -.14), X * A * .16, Y * A * .1)], 'hair', (7, 4)[d - 2])
def luna(s, d):
    if d == 0:
        cap(s, 'root', 1.06, .93)
        for i in range(-7, 8):
            t = i * .285; u, w = sin(t), cos(t); f = abs(t) > 1.6; s.tube([p(u * .55, .12 + w * .5, 1.1), p(u * 1.08, .1 + w * .98, .84), p(u * 1.17, .08 + w * 1.08, .56), p(u * 1.12, .06 + w * 1.07, .34), p(u * 1.16, .06 + w * 1.17, .22)], [(A * k, A * h) for k, h in ((.2, .1), (.27, .13), (.28, .14), (.25, .13), (.02, .02))], 'hair', 8, axis=V((w, -u, 0)), sub=2)
        for x0, x1, v in ((-.1, -.86, .73), (-.02, -.52, .755), (.06, -.17, .79), (.14, .2, .8), (.2, .55, .765), (.24, .88, .73)): s.tube([p(x0, -.1, 1.14), p((x0 + x1) / 2, -.62, 1.05), p(x1 * .97, -.93 + .33 * x1 * x1, .9), p(x1, -.99 + .36 * x1 * x1, v)], [(A * k, A * h) for k, h in ((.12, .08), (.24, .12), (.25, .1), (.1, .03))], 'hair', 8, axis=X, sub=2)
        s.ball(p(0, .1, 1.02), r3(.72, .7, .34), 'hair', 14, 6)
    else:
        n = (12, 6)[d - 2]; back = lambda q, i: V((q.x, max(q.y, p(0, -.52, 0).y), q.z)) if i < 2 else q
        s.loft([(p(0, .1, .18), X * A * 1.26, Y * A * 1.2), (p(0, .08, .38), X * A * 1.2, Y * A * 1.12), (p(0, 0, .76), X * A * 1.2, Y * A * 1.12), (p(0, .05, 1.0), X * A * .98, Y * A * .92), (p(0, .1, 1.15), X * A * .45, Y * A * .45)][0 if d == 2 else 0:], 'hair', n, cap=2, fn=back)
def bo(s, d):
    R = rot(-13); o = p(0, .1, .86); q = lambda x, y, z: o + R @ V((A * x, A * y, A * z)); prof = [(-.12, 1.29, .98), (-.18, 1.35, 1.0), (-.1, 1.28, .93), (.1, 1.1, .64), (.3, 1.06, .56), (.92, .97, .36), (1.1, .8, .24), (1.13, 0, 0)]
    if d == 3: prof = [prof[1], prof[3], prof[5], (1.12, 0, 0)]
    if d == 2: prof = [prof[1], prof[3], prof[4], prof[5], prof[7]]
    s.loft([(q(0, 0, z), R @ X * A * r, R @ Y * A * r * .95) for z, r, y in prof], 'hat', (24, 10, 6)[(0, 0, 1, 2)[d]], cap=1, vs=[1 - y for z, r, y in prof])
    if d == 0:
        cap(s, 'root', 1.04, .9, .6); random.seed(4)
        for i in range(15): t = -2.35 + 4.7 * i / 14; u, w = sin(t), cos(t); s.ball(p(u * .96, .1 + w * .9, .56 - .12 * (i % 2) - .06 * w), A * (.2 if i % 2 else .23), 'hair', 8, 5)
        for x in (-.5, -.2): s.tube([p(x, -.8, .86), p(x + .12, -.93, .8), p(x + .02, -.96, .74)], [A * .1, A * .11, A * .01], 'hair', 6)
    elif d == 2: s.loft([(p(0, .22, .34), X * A * .95, Y * A * .9), (p(0, .2, .62), X * A * 1.12, Y * A * 1.0)], 'hair', 8, cap=1)
def june(s, d):
    rows = [(.77, 1.06, .1, .97), (.86, 1.2, .1, 1.08), (.98, 1.2, .14, 1.1), (1.1, 1.08, .2, 1.03), (1.22, 1.0, .24, .97), (1.34, .86, .28, .84), (1.45, .7, .3, .7), (1.55, .48, .28, .48), (1.62, .2, .22, .2)]
    if d == 0:
        cap(s, 'root', 1.05); s.loft([(p(0, y, v), X * A * x * .84, Y * A * dd * .84) for v, x, y, dd in rows], 'root', 14); N = 64; turns = 4.2; h = []
        for i in range(N + 1):      # whipped up in one long swirl
            q = i / N; v = .9 + .66 * q ** .92; x, y, dd = [float(sum((1 - f) * a + f * b for a, b in [(rows[j][m], rows[j + 1][m])])) for m in (1, 2, 3) for j in [min(7, max(0, next((j for j in range(8) if rows[j + 1][0] >= v), 7)))] for f in [(v - rows[j][0]) / (rows[j + 1][0] - rows[j][0])]]
            a = q * turns * tau + .6; r = .235 - .06 * q; h.append((p(sin(a) * (x - .14), y - cos(a) * (dd - .14), v), A * (r * (.4 if i == 0 else 1 if i < N - 1 else .5))))
        h.append((h[-1][0] + V((.03, -.02, .05)), .004)); s.tube([q[0] for q in h], [q[1] for q in h], 'hair', 9, axis=Z)
        oval(s, .815, 1.13, 1.12, .05, 'band')
        for g in (1, -1): s.tube([p(g * .8, -.52, .84), p(g * 1.06, -.42, .66), p(g * 1.02, -.5, .48), p(g * .9, -.62, .44)], [A * k for k in (.14, .17, .12, .01)], 'hair', 7, sub=2); s.ball(p(g * 1.06, -.12, .31), .017, 'white', 7, 5)
        s.tube([p(-.55, -.72, .85), p(-.15, -.99, .92), p(.35, -.96, .93), p(.75, -.68, .84)], [(A * .06, A * .1), (A * .16, A * .13), (A * .16, A * .13), (A * .03, A * .05)], 'hair', 8, axis=Z, sub=2)
        for i in range(-3, 4): u = i * .27; s.tube([p(u * .8, .7 - .2 * u * u, .33), p(u * 1.05, 1.0 - .35 * u * u, .5), p(u * 1.1, 1.05 - .35 * u * u, .84)], [A * .04, A * .19, A * .16], 'hair', 7, axis=X, sub=1)
    else:
        k = rows if d == 2 else None; r = [rows[i] for i in ((0, 1, 3, 5, 7, 8) if d == 2 else (0, 2, 6, 8))]; s.loft([(p(0, y, v), X * A * x, Y * A * dd) for v, x, y, dd in r], 'hair', (9, 5)[d - 2], cap=2)
        if d == 2: s.loft([(p(0, .1, v), X * A * 1.17, Y * A * 1.13) for v in (.77, .86)], 'band', 8, cap=0)
HAIR = dict(coco=coco, finn=finn, luna=luna, bo=bo, june=june)
BROW = dict(coco=((.70, .755, .785, .775, .72), (.70, .755, .785, .775, .72), .85), finn=((.72, .775, .80, .79, .735), (.665, .70, .72, .715, .69), 1.35), luna=((.665, .70, .73, .735, .71), (.70, .76, .79, .775, .73), .75), bo=((.69, .735, .755, .74, .69), (.69, .735, .755, .74, .69), 1.15), june=((.715, .77, .795, .775, .72), (.70, .75, .775, .76, .71), .8))


# ---------------------------------------------------------------- swimwear trims
def span(s, a, b, rows, key, n, w, vs=None, cap=3): a, b = V(a), V(b); s.tube([a.lerp(b, t) for t, r in rows], [r for t, r in rows], key, n, w=w, vs=vs, cap=cap)
JOINT = {t: [V(q) for q in v] for t, v in {'.R': [(-.196, -.048, 1.16), (-.366, -.125, .887), (-.469, -.351, 1.126)], '.L': [(.196, -.048, 1.16), (.316, .037, .861), (.361, -.247, .932)]}.items()}
def swimwear(s, look):
    for g, t in ((1, '.L'), (-1, '.R')):
        a, b = V((g * .102, 0, .73)), V((g * .156, -.074, .413)); th = 'thigh' + t; mix = lambda k: {'pelvis': 1 - k, th: k}
        if look in ('coco', 'june', 'luna'):      # short, close legs instead of board shorts
            end = .56 if look == 'luna' else .4; span(s, a, b, [(-.198, .083), (.0, .104), (end * .6, .107), (end, .105), (end + .012, .094)], 'bottom', 12, [mix(.23), mix(.5), mix(.9), th, th], [1, .8, .3, .02, 0])
            if look != 'june': span(s, a, b, [(end - .045, .101), (end - .04, .108), (end + .005, .107), (end + .01, .1)], 'trim2' if look == 'coco' else 'trim', 12, [th] * 4)
        A_, B_, C_ = JOINT[t]; up = 'upperarm' + t
        if look in ('luna', 'bo'): span(s, A_, B_, [(.6, .076), (.605, .087), (.70, .083), (.705, .07)], 'trim' if look == 'luna' else 'trim2', 10, [up] * 4)
    c = lambda z, y=0: V((0, y, z))
    if look in ('luna', 'bo'): s.loft([(c(z, y), X * r, Y * q) for z, r, q, y in ((1.235, .125, .115, -.055), (1.262, .125, .122, -.062), (1.275, .112, .112, -.064))], 'trim', 14, w=['chest'] * 3)
    if look in ('finn', 'bo'): s.loft([(c(z), X * r, Y * q) for z, r, q in ((.77, .183, .146), (.78, .189, .151), (.824, .189, .151), (.835, .182, .146))], 'trim2' if look == 'finn' else 'flower', 16, w=['pelvis'] * 4)
    if look == 'finn':
        for g in (1, -1): s.tube([(g * x, y, z) for x, y, z in ((0, -.154, .801), (.04, -.17, .825), (.05, -.176, .805), (.004, -.173, .8), (.024, -.178, .745))], .0075, 'trim2', 5, w=['pelvis'] * 5)
    if look == 'june': s.loft([(c(z), X * r, Y * q) for z, r, q in ((.80, .182, .146), (.806, .19, .152), (.838, .184, .148), (.846, .175, .14))], 'flower', 16, w=['pelvis'] * 4)
    if look == 'coco': s.ball((0, -.215, 1.09), (.024, .012, .024), 'flower', 8, 5, w=['chest'] * 6)


# ---------------------------------------------------------------- boards: same length, grip and tilt as the approved one
BC, BR = V((.634, -.271, 1.074)), Matrix.Rotation(.178, 3, 'Y')
OUTLINE = {
    'coco': [(-.9, .10), (-.885, .155), (-.80, .215), (-.6, .258), (-.35, .275), (-.1, .28), (.12, .28), (.38, .272), (.6, .252), (.77, .195), (.87, .13), (.915, .07), (.927, .01)],
    'finn': [(-.9, .14), (-.885, .155), (-.76, .178), (-.56, .228), (-.35, .265), (-.1, .285), (.12, .29), (.34, .278), (.54, .24), (.71, .178), (.83, .11), (.91, .04), (.927, .01)],
    'luna': [(-.9, .012), (-.885, .035), (-.78, .098), (-.6, .165), (-.36, .225), (-.12, .255), (.08, .255), (.3, .225), (.5, .175), (.67, .118), (.81, .06), (.905, .02), (.927, .006)],
    'bo': [(-.9, .14), (-.885, .165), (-.76, .2), (-.56, .242), (-.35, .268), (-.1, .275), (.12, .275), (.36, .262), (.58, .238), (.76, .208), (.88, .185), (.915, .155), (.927, .125)],
    'june': [(-.9, .06), (-.875, .11), (-.74, .205), (-.56, .245), (-.35, .268), (-.1, .28), (.1, .28), (.32, .262), (.51, .232), (.68, .185), (.82, .125), (.91, .055), (.927, .01)]}
def board(s, look, d):
    s.bone = 'board'; s.part = 'board'; O = OUTLINE[look]; thick = 1; pt = lambda x, y, z: BC + BR @ V((x, y, z)); y0 = lambda z: .061 * (abs(z) / .93) ** 3
    def notch(q):       # fish tail
        if look != 'finn' or q[2] > -.7: return q
        k = (-.7 - q[2]) / .2; return V((q[0], q[1], q[2] + .17 * k * max(0, 1 - abs(q[0]) / .15)))
    if d == 0:
        def tex(q, u): l = BR.transposed() @ (q - BC); x = min(1, max(0, .5 + l.x / .57)); return (x if .25 < u < .75 else 1 - x, min(1, max(0, (l.z + .905) / 1.84)))
        local = [(V((0, y0(z), z)), X * w, Y * (.041 - .021 * (abs(z) / .93) ** 2) * thick) for z, w in O]
        s.loft(local, 'deck', 16, k=.667, uv=tex, fn=lambda q, i: pt(*notch(q)))
        for g in (1, -1): s.tube([pt(*notch(V((g * w, y0(z), z)))) for z, w in O], [.004] + [.0105 * thick] * 11 + [.003], 'rail', 6)
        for x in {'finn': (-.13, .13), 'coco': (0,), 'luna': (-.05, .05), 'bo': (-.12, 0, .12), 'june': (-.08, 0, .08)}[look]:
            z, k = (-.70 if look == 'luna' else -.735) + abs(x) * .6, 1.5 if look == 'coco' else 1; s.tube([pt(x, .035, z), pt(x, .09 * k, z - .01), pt(x, .175 * k, z - .042), pt(x, .199 * k, z - .083)], [(.093 * k, .014), (.077 * k, .013), (.038 * k, .01), (.006, .003)], 'fin', 7, axis=BR @ Z)
    else:
        q = [O[i] for i in ((0, 2, 4, 6, 8, 10, 12) if d == 2 else (0, 3, 6, 9, 12))]; rows = []
        for z, w in q: rows.append([s.vert(pt(*notch(V((x, y + y0(z), z))))) for x, y in ((-w, -.035 * thick), (w, -.035 * thick), (w, .035 * thick), (-w, .035 * thick))])
        for i, (lo, hi) in enumerate(zip(rows, rows[1:])):
            for j in range(4): k = (j + 1) % 4; c = [(.5 + g * q[e][1] / .57, (q[e][0] + .905) / 1.84) for e, g in ((i, -1), (i, 1), (i + 1, 1), (i + 1, -1))]; c = [(1 - a, b) for a, b in c] if j == 2 else c; s.face((lo[j], lo[k], hi[k], hi[j]), 'rail' if j % 2 else 'deck', c)
        s.face(rows[0][::-1], 'rail', [(.5, .5)] * 4); s.face(rows[-1], 'rail', [(.5, .5)] * 4)
    s.bone = 'head'
