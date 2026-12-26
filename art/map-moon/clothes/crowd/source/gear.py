"""What the six took for space equipment. Head space and helpers come from ../../../../surfers/crowd/source/people.py and the dam crowd's gear.py. d: 0 near, 2 and 3 are the far versions."""
import layout
from people import *
import people
from math import atan2, hypot
D = layout.dam('gear'); plate, frame, rings, visible = D.plate, D.frame, D.rings, D.visible
NEAR = lambda d, a, b, c: (a, b, c)[max(0, d - 1)]


def hood(v, tip=0, y=.1): """A helmet's own space: up is forward through its opening, so x is to their left and y points down."""; return frame(p(0, y, v), rot(90 - tip))


# ---------------------------------------------------------------- one thing from the kitchen, the bathroom or the hairdresser's per person
def kip(s, d):      # the goldfish came along. It was there first
    q = hood(.66, 6, .12); R = 1.52 * A; n = NEAR(d, 28, 10, 7); ball = lambda z: sqrt(max(0, R * R - z * z)); m = .50 * A
    zs = [-R * .90, -R * .72, -R * .40, 0, m * .55, m] if d == 0 else [-R * .88, -R * .30, m]
    pr = [(zs[0], 0)] + [(z, ball(z)) for z in zs] + ([(m + .012, ball(m) + .016), (m + .030, ball(m) + .006), (m + .024, ball(m) - .020)] if d == 0 else [])
    top = m; rings(s, q, pr, 'hat', n, vs=[min(.83, max(0, (z + R * .9) / (top + R * .9) * .83)) for z, r in pr[:len(zs) + 1]] + [.87] * (len(pr) - len(zs) - 1), cap=0)
    inside = [(m + (.024 if d == 0 else 0), ball(m) - (.020 if d == 0 else .001)), (-.35 * A, 1.36 * A)] + ([(-.7 * A, 1.0 * A)] if d == 0 else []); rings(s, q, inside, 'cloth', n, cap=0)
    if d == 0: k = [q(cos(t) * ball(m), sin(t) * ball(m), m + .016) for t in (tau * i / 28 for i in range(28))]; s.tube(k + k[:2], .021, 'strap', 7, cap=0)
    f = p(.62, -.34, 1.36); T = rot(0, -24, 22); g = lambda x, y, z: f + T @ V((x, y, z)); r = NEAR(d, (12, 7), (6, 4), (4, 3))      # he looks over the edge
    s.ball(f, (.064, .092, .070), 'flower', *r, R=T); s.tube([g(0, .075, 0), g(0, .13, .012), g(0, .175, .03)], [(.022, .030), (.012, .045), (.006, .062)], 'blush', NEAR(d, 7, 4, 3), axis=T @ X)
    if d < 3:
        for e in (1, -1): s.ball(g(e * .044, -.050, .026), (.026, .026, .032), 'white', *((9, 6) if d == 0 else (5, 3)), R=T)
    if d == 0:
        for e in (1, -1): s.ball(g(e * .056, -.068, .028), (.013, .013, .020), 'dark', 7, 5, R=T); s.tube([g(e * .055, .0, -.02), g(e * .095, .03, -.035)], [(.012, .026), (.004, .034)], 'blush', 6, axis=T @ Y)
        s.tube([g(0, -.02, .062), g(0, .02, .098), g(0, .07, .066)], [(.008, .012), (.007, .020), (.004, .008)], 'blush', 6, axis=T @ X)
def coco(s, d):     # the biggest pot she had. It gets three stations
    q = frame(p(.02, .22, 1.50), rot(9, 9)); n = NEAR(d, 26, 9, 6)
    pr = [(-.020, .262), (-.018, .286), (.004, .290), (.012, .272), (.09, .272), (.185, .268), (.208, .250), (.214, 0)] if d == 0 else [(-.018, .284), (.20, .262), (.212, 0)]
    rings(s, q, pr, 'hat', n, vs=[1 - min(1, max(0, (z + .02) / .234)) * (1 if r else 1) for z, r in pr])
    if d < 3:
        for g in (1, -1): s.tube([q(g * .265, -.060, .10), q(g * .325, -.050, .105), q(g * .325, .050, .105), q(g * .265, .060, .10)], .016 if d == 0 else .020, 'rail', 8 if d == 0 else 4, axis=Z, sub=2 if d == 0 else 0)
    for g, up, out in ((1, .30, .150), (-1, .25, .175)):
        a, b = q(g * .012, 0, .222), q(g * out, .01, .222 + up)
        if d == 0: s.tube([a, a.lerp(b, .5), a.lerp(b, .51), b], [.0095, .0095, .0062, .0062], 'metal', 6)
        else: s.tube([a, b], .011, 'metal', NEAR(d, 6, 4, 3))
        s.ball(b, .026 if d == 0 else .032, 'flower', *NEAR(d, (9, 6), (5, 3), (4, 3)))
    if d == 0: rings(s, q, [(.208, .052), (.226, .050), (.238, .030), (.240, 0)], 'fin', 12, cap=0)
def cocohair(s, d):
    if d: return people.HAIR['coco'](s, d)
    o, T = p(.02, .22, 1.50), rot(9, 9).transposed(); visible(s, people.HAIR['coco'], lambda v: (lambda l: l.z > 0 and hypot(l.x, l.y) < .258)(T @ (v - o)))
def finn(s, d):     # under the hood at the hairdresser's when they said there'd be a rocket
    q = frame(p(0, .16, .80), rot(-14)); n = NEAR(d, 28, 10, 6); H_ = .47
    pr = [(-.060, 1.26 * A), (-.066, 1.40 * A), (-.040, 1.45 * A), (.000, 1.42 * A), (.10, 1.38 * A), (.22, 1.24 * A), (.32, .98 * A), (.39, .62 * A), (.42, .30 * A), (.425, 0)] if d == 0 else [(-.06, 1.42 * A), (.10, 1.36 * A), (.28, 1.10 * A), (.42, 0)] if d == 2 else [(-.06, 1.42 * A), (.26, 1.12 * A), (.42, 0)]
    rings(s, q, pr, 'hat', n, vs=[1 - min(1, max(0, (z + .066) / .491)) for z, r in pr], cap=1)
    s.ball(q(0, 0, .435), (.062, .062, .040), 'trim2', *NEAR(d, (14, 7), (6, 3), (4, 2)), R=rot(-14))
    if d < 3:       # the hose goes round to the back
        P = [q(0, .02, .455), q(0, .13, .50), q(0, .30, .42), q(0, .42, .24), q(.02, .44, .06)]; s.tube(P if d == 0 else P[::2], .036 if d == 0 else .042, 'band', 10 if d == 0 else 4, axis=X, sub=3 if d == 0 else 0)
        if d == 0:
            for i in range(1, 12): t = i / 12 * 4; k = min(3, int(t)); a, b = P[k], P[k + 1]
            c = curve([tuple(v) for v in P], 4); [s.tube([V(c[i]).lerp(V(c[i + 1]), .2), V(c[i]).lerp(V(c[i + 1]), .6)], .0405, 'trim2', 10, axis=X) for i in range(1, 15, 2)]
            for x, key in ((-.045, 'flower'), (0, 'trim2'), (.045, 'band')): s.ball(q(x, -1.44 * A, .012), (.015, .010, .015), key, 8, 5)
finnhair = D.HAIR['finn']
def luna(s, d):     # if it keeps a sandwich fresh, it keeps her fresh
    q = frame(p(0, .10, .80), rot(-7, 5)); n = NEAR(d, 22, 9, 6); random.seed(7); J = [[random.uniform(-1, 1) for _ in range(40)] for _ in range(14)]
    pr = [(-.035, 1.23), (-.045, 1.38), (.010, 1.36), (.030, 1.25), (.12, 1.20), (.21, 1.02), (.30, .78), (.40, .50), (.50, .28), (.60, .12), (.665, .02), (.67, 0)] if d == 0 else [(-.04, 1.36), (.12, 1.20), (.30, .78), (.66, 0)] if d == 2 else [(-.04, 1.36), (.24, .96), (.66, 0)]
    c = q(0, 0, 0)
    def crumple(v, i):
        if d or i in (0, len(pr) - 1): return v
        j = int(round((atan2((v - c).x, -(v - c).y) / tau) * n)) % n; k = .028 * J[i][j]; o = V(((v - c).x, (v - c).y, 0)); lean = V((.05, .06, 0)) * max(0, (pr[i][0] - .30) / .37) ** 1.6 * 2.2; return v + (o.normalized() * k if o.length > 1e-4 else V((0, 0, 0))) + Z * J[i][j + 5] * .008 + lean
    rings(s, q, [(z, r * A) for z, r in pr], 'hat', n, .97, vs=[1 - min(1, max(0, (z + .045) / .715)) for z, r in pr], fn=crumple)
    if d == 0:      # two ears from what was left on the roll
        for g in (1, -1): s.tube([q(g * 1.18 * A, -.01, .13), q(g * 1.46 * A, -.01, .20), q(g * 1.60 * A, -.005, .32)], [(.050, .018), (.040, .014), (.004, .004)], 'trim', 6, axis=Y, sub=1)
def lunahair(s, d):
    if d: return people.HAIR['luna'](s, d)
    o, T = p(0, .10, .80), rot(-7, 5).transposed(); visible(s, people.HAIR['luna'], lambda v: (T @ (v - o)).z > -.055)      # all that's above the brim
def bo(s, d):       # airtight, with a window that opens
    q = hood(.62, 3, .10); n = NEAR(d, 28, 10, 7); a = lambda *r: [(z * A, k * A) for z, k in r]; w = 1.42
    pr = a((-1.12, 0), (-1.12, .92), (-1.02, 1.14), (-.62, 1.30), (.18, 1.34), (.22, w), (.30, w + .06), (.50, w + .06), (.60, w - .02), (.61, 1.24)) if d == 0 else a((-1.1, 0), (-1.08, 1.06), (.18, 1.34), (.55, w + .05))
    rings(s, q, pr, 'hat', n, vs=[0, .10, .18, .32, .83, .87, .90, .94, .98, 1] if d == 0 else [0, .15, .83, 1], cap=0)
    rings(s, q, a((.61, 1.24), (.50, 1.12), (.10, 1.12), (-.5, 1.12)) if d == 0 else a((.55, w + .05), (.50, 1.12), (-.4, 1.12)), 'cloth', n, cap=0)
    if d == 0:
        k = [q(cos(t) * 1.27 * A, sin(t) * 1.27 * A, .60 * A) for t in (tau * i / 28 for i in range(28))]; s.tube(k + k[:2], .017, 'band', 7, cap=0)
        for t in (150, 210): c = q(cos(radians(t)) * 1.50 * A, sin(radians(t)) * 1.50 * A, .40 * A); s.ball(c, (.026, .034, .034), 'band', 8, 5)
        s.tube([q(1.46 * A, -.055, .42 * A), q(1.60 * A, -.05, .50 * A), q(1.60 * A, .05, .50 * A), q(1.46 * A, .055, .42 * A)], .014, 'trim', 7, axis=Y, sub=2)
        for x, key in ((-.10, 'trim'), (0, 'flower'), (.10, 'trim')): s.ball(q(x, -1.40 * A, .47 * A), (.022, .022, .016), key, 9, 5)
    if d < 3:       # somebody's sock got stuck
        s.tube([q(.50 * A, -1.22 * A, .58 * A), q(.60 * A, -1.40 * A, .78 * A), q(.86 * A, -1.32 * A, .92 * A), q(1.02 * A, -1.02 * A, .86 * A)], [(.030, .024), (.044, .030), (.046, .030), (.034, .024)], 'flower', 9 if d == 0 else 4, axis=X, sub=2 if d == 0 else 0)
        if d == 0: s.ball(q(1.03 * A, -.99 * A, .86 * A), (.036, .036, .030), 'trim2', 8, 5)
def bohair(s, d):   # only the curls in front fit through the door
    if d == 0:
        cap(s, 'root', 1.04, .9, .6, 16, 7)
        for x in (-.55, -.25, .05, .35, .62): s.tube([p(x, -.72, .93), p(x + .10, -.93 + .2 * x * x, .86), p(x + .02, -.98 + .25 * x * x, .77)], [A * .13, A * .14, A * .01], 'hair', 7)
    elif d == 2: s.loft([(p(0, -.1, .80), X * A * 1.0, Y * A * .9), (p(0, -.1, .98), X * A * .8, Y * A * .8)], 'hair', 7, cap=1)
def june(s, d):     # she has nothing against space, as long as she stays in the shade
    q = frame(p(0, .16, .97), rot(-9, 6)); n = NEAR(d, 32, 11, 7); c = q(0, 0, 0); up = q(0, 0, 1) - c
    pr = [(-.008, 1.10), (-.052, 1.82), (-.050, 1.94), (-.030, 1.95), (.020, 1.30), (.045, 1.05), (.13, 1.0), (.21, .90), (.262, .66), (.275, 0)] if d == 0 else [(-.045, 1.92), (.03, 1.12), (.20, .92), (.27, 0)] if d == 2 else [(-.045, 1.92), (.05, 1.05), (.26, .5)]
    def wavy(v, i):
        if d or i not in (1, 2, 3): return v
        t = atan2((v - c).y, (v - c).x); return v + up * (.030 * sin(3 * t + .8) + .012 * sin(7 * t))
    rings(s, q, [(z, r * A) for z, r in pr], 'hat', n, .96, vs=[.60, .92, 1, .97, .55, .42, .32, .2, .1, 0] if d == 0 else [1, .45, .2, 0] if d == 2 else [1, .4, .1], fn=wavy)
    if d < 3: rings(s, q, [(.030, 1.075 * A), (.034, 1.115 * A), (.098, 1.075 * A), (.102, 1.03 * A)] if d == 0 else [(.03, 1.13 * A), (.10, 1.07 * A)], 'fin', n, .96, cap=0)
    f = q(.70 * A, -.82 * A, .075)      # the flower on the band
    if d == 0:
        e = (f - q(0, 0, .075)).normalized(); r = e.cross(up).normalized()
        for i in range(6): t = tau * i / 6; s.ball(f + e * .018 + (r * cos(t) + up * sin(t)) * .046, .030, 'flower', 7, 5)
        s.ball(f + e * .042, .024, 'metal', 8, 5)
    elif d == 2: s.ball(f, .07, 'flower', 5, 3)
def junehair(s, d):      # without the tower of cream, which is under the hat
    if d: n = (9, 5)[d - 2]; s.loft([(p(0, .1, .74), X * A * 1.10, Y * A * 1.02), (p(0, .12, 1.05), X * A * 1.05, Y * A * .98)], 'hair', n, cap=2); return
    o, T = p(0, .16, .97), rot(-9, 6).transposed(); cap(s, 'hair', 1.04, .91, .70); visible(s, people.HAIR['june'], lambda v: (T @ (v - o)).z > -.030)
GEAR = dict(kip=kip, coco=coco, finn=finn, luna=luna, bo=bo, june=june)
HAIR = dict(people.HAIR, coco=cocohair, finn=finnhair, luna=lunahair, bo=bohair, june=junehair)


# ---------------------------------------------------------------- "boards": as long as the surfboards and as wide where the hand holds them, so every grip and clip still fits
BOX = lambda a, b, c: [(-.90, a), (-.892, b), (-.86, c), (-.62, .240), (-.38, .245), (-.12, .248), (.12, .248), (.38, .248), (.62, .248), (.80, .248), (.888, .246), (.918, .230), (.927, .205)]
OUT = dict(kip=BOX(.205, .224, .234), coco=BOX(.200, .222, .234), bo=BOX(.205, .224, .234), june=BOX(.222, .230, .236),
           finn=BOX(.222, .230, .236), luna=[(-.90, .165), (-.888, .200), (-.85, .224), (-.62, .238), (-.38, .245), (-.12, .248), (.12, .248), (.38, .248), (.62, .248), (.80, .246), (.885, .232), (.915, .205), (.927, .165)])
people.OUTLINE.update(OUT)
THICK = dict(kip=.016, coco=.034, finn=.010, luna=.030, bo=.014, june=.018)
PLAIN = dict(kip='rail', coco='rail', bo='rail', luna='rail')
FAR = dict(kip=[('fin', [(-.20, z), (.20, z), (.20, z + .07), (-.20, z + .07)]) for z in (-.55, .48)], coco=[('fin', [(-.15, -.5), (.15, -.5), (.15, .4), (-.15, .4)])],
           luna=[('fin', [(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)]) for x, z, r in ((-.10, .5, .09), (.10, -.1, .10), (-.06, -.6, .08))], bo=[('metal', [(-.215, z), (.215, z), (.215, z + .36), (-.215, z + .36)]) for z in (-.86, -.41, .05, .50)])
STIFF = {'june': lambda z, x: .020 * sin(z * 7 + 1) + .012 * sin(x * 16), 'finn': lambda z, x: .022 * sin(z * 6.2 + .5 + x * 3)}      # frozen in the middle of a flap
def board(s, look, d):
    s.bone = 'board'; s.part = 'board'; O = OUT[look]; h = THICK[look]; bend = STIFF.get(look, lambda z, x: 0); quiet = lambda z: 0 if abs(z) < .10 else min(1, (abs(z) - .10) / .2)      # flat where the hand holds it
    pt = lambda x, y, z: BC + BR @ V((x, y + bend(z, x) * quiet(z), z)); flat = lambda q: (min(1, max(0, .5 + q[0] / .57)), min(1, max(0, (q[1] + .905) / 1.84)))
    box = lambda key, x0, x1, y0, y1, z0, z1, r=.006: s.loft([(pt((x0 + x1) / 2, (y0 + y1) / 2, z), BR @ X * ((x1 - x0) / 2 - e), BR @ Y * max(.002, (y1 - y0) / 2 - e)) for z, e in ((z0, r), (z0 + r, 0), (z1 - r, 0), (z1, r))], key, 8, k=.32)
    if d == 0:
        fine = O if look not in STIFF else [q for (a, w), (b, v) in zip(O, O[1:]) for q in ([(a, w), ((a + b) / 2, (w + v) / 2)] if b - a > .1 else [(a, w)])] + [O[-1]]
        def tex(q, u): l = BR.transposed() @ (q - BC); x = min(1, max(0, .5 + l.x / .57)); return (x if .25 < u < .75 else 1 - x, min(1, max(0, (l.z + .905) / 1.84)))
        n = len(s.f); s.loft([(V((0, 0, z)), X * w, Y * h) for z, w in fine], 'deck', 16, k=.42, uv=tex, fn=lambda q, i: pt(*q))
        if look in PLAIN:
            for i in range(n, len(s.f)):
                if sum((BR.transposed() @ (V(s.v[v]) - BC)).y for v in s.f[i]) / len(s.f[i]) > h * .3: s.key[i] = PLAIN[look]; s.uv[i] = [(.5, .5)] * len(s.f[i])
        for g in (1, -1): s.tube([pt(g * w, 0, z) for z, w in fine], [.006] + [(.0095, max(.0095, h * .92))] * (len(fine) - 2) + [.006], 'rail', 6, axis=BR @ X)
        if look == 'kip':       # what held it on the roof, and its cable
            for z in (-.52, .52): box('fin', -.215, .215, h - .004, h + .034, z - .030, z + .030)
            s.tube([pt(.02, h + .010, -.30), pt(.03, h + .040, -.36), pt(-.03, h + .030, -.62), pt(.05, h + .030, -.80), pt(.02, h + .020, -.97)], .011, 'flower', 6, sub=3)
            for x, z in ((-.21, -.86), (.21, -.86), (-.21, .89), (.21, .89)): s.ball(pt(x, -h, z), (.014, .008, .014), 'metal', 7, 4)
        if look == 'coco':      # handle, knobs and the hinges it came off
            for x in (-.19, .19): box('metal', x - .017, x + .017, -h - .062, -h + .004, .515, .555, .004)
            s.tube([pt(-.215, -h - .062, .535), pt(.215, -h - .062, .535)], .019, 'metal', 9, axis=BR @ Z)
            for x in (-.165, -.055, .055, .165): z = .80; s.tube([pt(x, -h + .004, z), pt(x, -h - .030, z)], [.040, .034], 'fin', 12, axis=BR @ X)
            for g in (-1, 1): box('fin', g * .15 - .035, g * .15 + .035, h - .004, h + .024, -.90, -.80, .004)
            for i in range(5): box('fin', -.15, .15, h - .004, h + .005, -.40 + i * .14, -.36 + i * .14, .002)
        if look == 'finn':      # the pole, and the wire along the top
            s.tube([pt(-.252, 0, -.93), pt(-.256, 0, 0), pt(-.252, 0, .955)], .0155, 'metal', 8, axis=BR @ X); s.ball(pt(-.252, 0, .975), .028, 'flower', 10, 6); s.tube([pt(-.24, 0, .925), pt(.24, 0, .925)], .012, 'metal', 7, axis=BR @ Z)
        if look == 'luna':      # holes, and the corner of its wrapper
            for x, z, r in ((-.10, .60, .070), (.12, .36, .095), (-.13, .12, .060), (-.08, -.34, .105), (.15, -.52, .062), (-.12, -.70, .055)):
                k = [pt(x + r * cos(t), -h, z + r * sin(t)) for t in (tau * i / 16 for i in range(16))]; s.tube(k + k[:2], (.011, .007), 'rail', 5, axis=BR @ Y, cap=0)
                c = [s.vert(pt(x + r * .9 * cos(t), h + .002, z + r * .9 * sin(t))) for t in (tau * i / 16 for i in range(16))]; s.face(c[::-1], 'fin', [(.5, .5)] * 16)
            W = [[pt(x, y, z) for x, y, z in row] for row in (((-.262, -h - .010, -.905), (.262, -h - .010, -.905)), ((-.266, -h - .012, -.70), (.266, -h - .012, -.58)), ((-.24, -h - .050, -.60), (.29, -h - .062, -.47)))]
            for a, b in zip(W, W[1:]): i = [s.vert(v) for v in (a[0], a[1], b[1], b[0])]; j = [s.vert(v + BR @ V((0, .004, 0))) for v in (a[0], a[1], b[1], b[0])]; s.face(i, 'band', [(.5, .5)] * 4); s.face(j[::-1], 'flower', [(.5, .5)] * 4)
        if look == 'bo':        # the frame, the folding joints and an aerial that lost its job
            for z in (-.452, 0, .452): box('band', -.250, .250, -h - .006, h + .012, z - .021, z + .012, .003)
            for z in (-.452, 0, .452): s.tube([pt(-.262, h, z), pt(-.225, h, z)], .024, 'fin', 8, axis=BR @ Z); s.tube([pt(.225, h, z), pt(.262, h, z)], .024, 'fin', 8, axis=BR @ Z)
            for x in (-.12, .12): box('fin', x - .010, x + .010, h - .003, h + .014, -.86, .88, .003)
        if look == 'june':      # icicles along the lower edge
            for x, l in ((-.19, .10), (-.12, .055), (-.05, .12), (.03, .07), (.10, .10), (.18, .06)): s.tube([pt(x, 0, -.885), pt(x, 0, -.90 - l * .5), pt(x + .004, 0, -.90 - l)], [(.026, .020), (.015, .012), (.002, .002)], 'rail', 6, axis=BR @ X)
    else:
        q = [O[i] for i in ((0, 2, 4, 6, 8, 10, 12) if d < 3 else (0, 3, 6, 9, 12))]; rows = []; t = max(h, .024)
        for z, w in q: rows.append([s.vert(pt(x, y, z)) for x, y in ((-w, -t), (w, -t), (w, t), (-w, t))])
        for i, (lo, hi) in enumerate(zip(rows, rows[1:])):
            for j in range(4): k = (j + 1) % 4; c = [flat((g * q[e][1], q[e][0])) for e, g in ((i, -1), (i, 1), (i + 1, 1), (i + 1, -1))]; c = [(1 - a, b) for a, b in c] if j == 2 else c; s.face((lo[j], lo[k], hi[k], hi[j]), 'rail' if j % 2 else PLAIN.get(look, 'deck') if j else 'deck', c)
        for key, P in FAR.get(look, ()): s.face([s.vert(pt(x, t + .006, z)) for x, z in P][::-1], key, [(.5, .5)] * 4)
        if look == 'coco' and d == 2: s.tube([pt(-.21, -t - .03, .535), pt(.21, -t - .03, .535)], .022, 'metal', 4)
        s.face(rows[0][::-1], 'rail', [(.5, .5)] * 4); s.face(rows[-1], 'rail', [(.5, .5)] * 4)
    s.bone = 'head'
