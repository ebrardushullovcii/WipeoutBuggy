"""What the six bought, found or stole at the airport and now wear and ride. Head space and helpers come from ../../crowd/source/people.py. d: 0 near, 2 and 3 are the far versions."""
import layout
from people import *
import people
from math import atan2, hypot


def plate(s, pts, at, key, half, uv=None, edge=None):
    """A flat cut-out: outline pts as (across, up), at(across, depth, up) places it, half is half the thickness."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0: pts = pts[::-1]
    n = len(pts); uv = uv or (lambda a, b: (.5, .5)); F, B = [[s.vert(at(a, g * half, b)) for a, b in pts] for g in (-1, 1)]; C = [uv(*q) for q in pts]; e = edge or key
    s.face(F, key, C); s.face(B[::-1], key, C[::-1])
    for i in range(n): k = (i + 1) % n; s.face((F[i], B[i], B[k], F[k]), e, [(.5, .5)] * 4)
def frame(o, T): return lambda x, y, z: o + T @ V((x, y, z))
def rings(s, q, prof, key, n, y=1, vs=None, cap=1, fn=None):
    """Turned shape around the up axis of the frame q. prof: (height, radius)."""
    c = q(0, 0, 0); s.loft([(q(0, 0, z), (q(1, 0, 0) - c) * r, (q(0, 1, 0) - c) * r * y) for z, r in prof], key, n, cap=cap, vs=vs, fn=fn)


def visible(s, hair, hidden, move=lambda v: v):
    """Near version of somebody's hair, without the faces that nobody sees under the new hat."""
    q = Shape(); q.part = s.part; hair(q, 0); gone = [hidden(V(v)) for v in q.v]; ids = {}
    for f, u, k in zip(q.f, q.uv, q.key):
        if all(gone[v] for v in f): continue
        for v in f:
            if v not in ids: ids[v] = s.vert(move(V(q.v[v])), q.w[v])
        s.face([ids[v] for v in f], k, u)


# ---------------------------------------------------------------- one idea for the flight per person
def trunk(z):      # who carries a ring around the body at this height
    k = min(1, max(0, (z - .80) / .12)); m = min(1, max(0, (z - .98) / .12)); return {'pelvis': 1 - k, 'spine': k * (1 - m), 'chest': k * m}
def visor(s, q, r, ry, out, key, n, z0=0, drop=.045, wide=1.2, thick=.012):
    """A peak: a crescent in front that points a little down."""
    top, low = [], []
    for i in range(n + 1):
        t = (i / n - .5) * 2 * wide; o = out * max(0, cos(t / wide * pi / 2)) ** .7; row = [q(sin(t) * (r + o * k), -cos(t) * (ry + o * k), z0 - drop * (o * k / out) ** 1.5) for k in (0, .55, 1)]; U = (q(0, 0, 1) - q(0, 0, 0)) * thick
        top.append([s.vert(v) for v in row]); low.append([s.vert(v - U) for v in row])
    c = [(.5, .5)] * 4
    for i in range(n):
        for k in (0, 1): s.face((top[i][k], top[i][k + 1], top[i + 1][k + 1], top[i + 1][k]), key, c); s.face((low[i][k + 1], low[i][k], low[i + 1][k], low[i + 1][k + 1]), key, c)
        s.face((top[i][2], low[i][2], low[i + 1][2], top[i + 1][2]), key, c); s.face((low[i][0], top[i][0], top[i + 1][0], low[i + 1][0]), key, c)
    s.face((top[0][0], low[0][0], low[0][1], top[0][1]), key, c); s.face((top[0][1], low[0][1], low[0][2], top[0][2]), key, c); s.face((low[n][0], top[n][0], top[n][1], low[n][1]), key, c); s.face((low[n][1], top[n][1], top[n][2], low[n][2]), key, c)


def kip(s, d):      # safety first: the neck pillow is a helmet now
    q = frame(p(0, .05, 1.0), rot(-9, 3)); m = (15, 7, 5)[max(0, d - 1)]; R = .325; P = [q(sin(t) * R, -cos(t) * R, .012 * cos(t * 3)) for t in (-2.42 + 4.84 * i / (m - 1) for i in range(m))]
    fat = [(.092, .100) if 0 < i < m - 1 else (.060, .066) for i in range(m)]; e = [(P[0] * 1.35 - P[1] * .35, (.012, .012)), (P[-1] * 1.35 - P[-2] * .35, (.012, .012))]
    s.tube([e[0][0]] + P + [e[1][0]], [e[0][1]] + fat + [e[1][1]], 'cloth', (12, 6, 4)[max(0, d - 1)], axis=Z)
    if d == 0:      # a press stud on each end, and the label nobody cuts off
        for g, a in ((1, P[0]), (-1, P[-1])): s.ball(a + V((0, .068, 0)), (.020, .012, .020), 'metal', 9, 5)
        o = q(-R - .085, .10, -.02); s.tube([o, o + V((-.012, .004, -.052)), o + V((-.004, .010, -.105))], [(.034, .004)] * 3, 'trim', 6, axis=Y)
def coco(s, d):     # the tray came along through the X-ray
    q = frame(p(.0, .22, 1.47), rot(8, 9)); pr = [(-.012, .255, .185), (.0, .285, .215), (.085, .318, .248), (.092, .338, .268), (.102, .338, .268), (.102, .306, .236), (.022, .272, .202), (.022, 0, 0)]
    if d == 2: pr = [pr[i] for i in (0, 3, 5, 6, 7)]
    if d == 3: pr = [pr[i] for i in (0, 4, 7)]; pr[2] = (.09, 0, 0)
    c = q(0, 0, 0); ux, uy = q(1, 0, 0) - c, q(0, 1, 0) - c; s.loft([(q(0, 0, z), ux * a, uy * b) for z, a, b in pr], 'hat', (28, 12, 8)[max(0, d - 1)], k=.42, vs=[0, .15, .7, .84, .88, .90, .95, 1] if d == 0 else None)
    if d == 0:
        for g in (1, -1): s.tube([q(g * .335, -.075, .086), q(g * .372, -.05, .082), q(g * .372, .05, .082), q(g * .335, .075, .086)], .013, 'fin', 7, sub=2)
    if d < 3:       # an alarm clock that ticks, a duck, and a bottle that is too big
        n = 14 if d == 0 else 6; k = frame(q(.135, -.045, .128), rot(4, 9, -10)); s.tube([k(0, .042, 0), k(0, -.042, 0)], .088, 'flower', n, axis=X); s.tube([k(0, -.040, 0), k(0, -.047, 0)], .072, 'lens', n, axis=X)
        if d == 0:
            for g in (1, -1): s.ball(k(g * .056, 0, .088), (.040, .040, .032), 'metal', 9, 5); s.tube([k(g * .055, 0, -.07), k(g * .078, 0, -.105)], .012, 'metal', 6)
            s.tube([k(-.012, 0, .105), k(.012, 0, .105)], .014, 'fin', 6); s.tube([k(0, -.052, 0), k(0, -.052, .046)], .006, 'fin', 5); s.tube([k(0, -.052, 0), k(.036, -.052, .012)], .006, 'fin', 5)
        b = frame(q(-.10, -.055, .085), rot(0, 0, 24)); s.ball(b(0, .015, 0), (.066, .088, .056), 'band', *((11, 7) if d == 0 else (6, 4))); s.ball(b(0, -.050, .072), .046, 'band', *((10, 7) if d == 0 else (5, 4)))
        if d == 0:
            s.ball(b(0, -.100, .066), (.024, .028, .010), 'rail', 8, 5); [s.ball(b(g * .026, -.086, .086), .008, 'dark', 6, 4) for g in (1, -1)]
            s.tube([q(-.03, .10, .03), q(-.03, .10, .19), q(-.03, .10, .225), q(-.03, .10, .245)], [.050, .050, .022, .022], 'trim2', 11); s.tube([q(-.03, .10, .240), q(-.03, .10, .275)], .028, 'strap', 9)
def cocohair(s, d):
    if d: return people.HAIR['coco'](s, d)
    o, T = p(.0, .22, 1.47), rot(8, 9).transposed(); visible(s, people.HAIR['coco'], lambda v: (lambda l: l.z > .002 and abs(l.x) < .315 and abs(l.y) < .245)(T @ (v - o)))
JACKETS = ['trim', 'cloth', 'flower', 'strap', 'metal', 'fin', 'band']
def finn(s, d):     # eleven jackets and three hats: everything he wears is free
    n = (22, 8, 5)[max(0, d - 1)]; z = [.775, .845, .915, .985, .1055 * 10, 1.120, 1.180, 1.232]; r = [.248, .262, .266, .262, .250, .230, .196]
    for i in range(7) if d == 0 else range(0, 7, 2) if d == 2 else (0, 3):      # each hem looks out from under the next
        a, b = (z[i], z[i + 1]) if d == 0 else (z[i], z[min(7, i + 2)]) if d == 2 else (z[i], z[min(7, i + 4)]); w = r[i]
        rows = [(a - .006, w * .90), (a + .010, w), (b - .012, w * .985), (b + .008, w * .88)] if d == 0 else [(a, w), (b, w * .93)]
        s.loft([(V((0, -.018 - .035 * max(0, k - 1.0) / .2, k)), X * e, Y * e * .84) for k, e in rows], JACKETS[i], n, w=[trunk(k) for k, e in rows])
    for g, t in ((1, '.L'), (-1, '.R')):      # sleeves over sleeves
        A_, B_, C_ = JOINT[t]; up, fo = 'upperarm' + t, 'forearm' + t; m = (12, 6, 4)[max(0, d - 1)]
        for a, b, rad, key in ((-.02, .36, .118, 'cloth'), (.30, .62, .108, 'flower'), (.56, .86, .099, 'trim')) if d == 0 else ((-.02, .86, .108, 'cloth'),): span(s, A_, B_, [(a, rad * .8), (a + .04, rad), (b - .03, rad * 1.02), (b, rad * .82)] if d == 0 else [(a, rad), (b, rad)], key, m, [up] * (4 if d == 0 else 2))
        if d == 0: span(s, B_, C_, [(.06, .062), (.10, .080), (.30, .082), (.34, .064)], 'strap', 11, [fo] * 4)
    for i, (y, e, key) in enumerate(((1.225, .168, 'flower'), (1.252, .150, 'strap'), (1.276, .134, 'trim')) if d == 0 else ((1.235, .160, 'trim'),) if d == 2 else ()): s.loft([(V((0, -.055, y + k)), X * e * j, Y * e * .9 * j) for k, j in ((-.018, .93), (-.008, 1.04), (.012, 1.04), (.022, .9))], key, 18 if d == 0 else 7, w=['chest'] * 4)
    if d == 0:
        for i, x in enumerate((-.115, -.04, .045, .12)): s.ball((x, -.242 + .5 * x * x, .81 + .07 * i), (.014, .010, .014), 'white', 7, 4, w=[trunk(.81 + .07 * i)] * 5)      # buttons that gave up
    tip = lambda v: V((v.x, v.y, v.z - .10 * (v.y - CY)))      # higher in front, so his brows stay free
    rows = [(.86, 1.16, 1.21, .07), (.88, 1.24, 1.28, .07), (.985, 1.24, 1.27, .08), (1.0, 1.17, 1.21, .09), (1.12, 1.15, 1.19, .11), (1.28, .98, 1.02, .15), (1.38, .66, .68, .17), (1.41, 0, 0, .17)]
    if d: rows = [rows[i] for i in ((1, 3, 5, 7) if d == 2 else (1, 5, 7))]
    s.loft([(p(0, y, v), X * A * a, Y * A * b) for v, a, b, y in rows], 'hat', (28, 9, 6)[max(0, d - 1)], vs=[min(1, max(0, (v - .86) / .55)) for v, *_ in rows], fn=lambda q, i: tip(q))
    q = frame(p(.03, .16, 1.335), rot(-7, 5)); rings(s, q, [(0, .20), (-.008, .315), (.004, .325), (.016, .305), (.020, .185), (.095, .165), (.125, .120), (.130, 0)] if d == 0 else [(0, .32), (.02, .19), (.12, .12)], 'metal', (26, 9, 6)[max(0, d - 1)])
    if d == 0: rings(s, q, [(.022, .188), (.028, .194), (.056, .186), (.060, .176)], 'flower', 22)
    if d < 3: k = frame(q(.01, 0, .118), rot(4, -9)); rings(s, k, [(0, .10), (-.004, .118), (.008, .120), (.012, .086), (.070, .082), (.092, .058), (.096, 0)] if d == 0 else [(0, .115), (.09, .06)], 'fin', 18 if d == 0 else 6)
def pressed(v):      # the elastic pulls his hair in
    k = 1 - .11 * min(1, max(0, ((v.z - CZ) / H - .56) / .2)); return V((v.x * k, CY + (v.y - CY) * k, v.z)) if v.y > CY - .6 * A else v
def finnhair(s, d):     # his hair without the top knot and its band, which are squashed under the cap
    if d: n = (9, 5)[d - 2]; s.loft([(p(0, .1, .74), X * A * 1.07, Y * A * 1.02), (p(0, .12, 1.0), X * A * 1.03, Y * A * .96)], 'hair', n, cap=2); s.loft([(p(0, -.74, .09), X * A * .72, Y * A * .24), (p(0, -.86, -.14), X * A * .16, Y * A * .1)], 'hair', (7, 4)[d - 2]); return
    visible(s, people.HAIR['finn'], lambda v: v.z > CZ + H * .93 - .11 * (v.y - CY), pressed)
    for g in (1, -1): s.tube([p(g * 1.02, -.16, .90), p(g * 1.05, -.19, .76), p(g * 1.0, -.24, .55)], [(A * .16, A * .07), (A * .14, A * .07), (A * .07, A * .05)], 'hair', 7, axis=Y, sub=1)      # sideburns down to the beard


def luna(s, d):     # five euros for the wrapping, and then she stood too close to the machine
    n = (24, 8, 5)[max(0, d - 1)]; rows = [(.755, .196), (.768, .214), (.83, .216), (.842, .208), (.856, .220), (.93, .215), (.945, .206), (.957, .214), (1.04, .207), (1.055, .198), (1.068, .205), (1.15, .196), (1.165, .188), (1.178, .194), (1.225, .180), (1.238, .158)]
    if d: rows = [rows[i] for i in ((1, 5, 10, 14) if d == 2 else (1, 14))]
    slant = lambda q, i: V((q.x, q.y, q.z + (.022 * sin(q.x * 9 + i * .5) if d == 0 and 0 < i < 15 else 0)))
    s.loft([(V((0, -.012 - .04 * max(0, z - 1.0) / .2, z)), X * r, Y * r * .82) for z, r in rows], 'cloth', n, w=[trunk(z) for z, r in rows], vs=[(z - .755) / .483 for z, r in rows], fn=slant)
    def loop(o, T, a, b, wide, key='cloth', at=.06):      # flat film once around
        q = frame(o, T); c = q(0, 0, 0); s.loft([(q(0, 0, z), (q(1, 0, 0) - c) * a * k, (q(0, 1, 0) - c) * b * k) for z, k in ((-wide, .975), (-wide * .7, 1.01), (wide * .7, 1.01), (wide, .975))], key, (28, 9, 6)[max(0, d - 1)], vs=[at, at + .02, at + .10, at + .12])
    loop(p(0, .06, .985), rot(-9, 7), A * 1.215, A * 1.20, .040); d < 3 and loop(p(0, .09, 1.075), rot(-4, -8), A * 1.10, A * 1.08, .038, at=.80); loop(p(0, .11, 1.16), rot(-2, 5), A * .92, A * .92, .036, at=.86)
    if d == 0:      # once under the chin, and the loose end that always sticks to your fingers
        P = [p(sin(t) * 1.255, .02 + .10 * cos(t), .575 + .70 * cos(t)) for t in (tau * i / 26 for i in range(26))]; s.tube(P + P[:2], [(.052, .010)] * 28, 'cloth', 6, axis=Y, cap=0)
        s.tube([p(.35, .05, 1.26), p(.62, .02, 1.44), p(.98, .10, 1.46), p(1.22, .06, 1.62), p(1.44, .14, 1.56)], [(.046, .007), (.050, .007), (.046, .007), (.050, .007), (.030, .004)], 'cloth', 6, axis=Y, sub=2)
def lunahair(s, d): people.HAIR['luna'](s, d)
def bo(s, d):       # he has a cap, so he is the pilot
    q = frame(p(0, .10, .90), rot(-11)); n = (30, 10, 6)[max(0, d - 1)]; k = A; up = lambda v, i: v
    pr = [(-.10, 1.17), (-.06, 1.23), (.30, 1.25), (.36, 1.24), (.52, 1.36), (.70, 1.47), (.80, 1.49), (.88, 1.42), (.93, .95), (.95, 0)]; vs = [0, .03, .34, .40, .50, .60, .67, .72, .85, 1]
    if d: pr, vs = ([x[i] for i in ((0, 3, 6, 9) if d == 2 else (0, 5, 9))] for x in (pr, vs))
    c = q(0, 0, 0); ux, uy, uz = q(1, 0, 0) - c, q(0, 1, 0) - c, q(0, 0, 1) - c
    def lift(v, i): l = (v - c).dot(uy) / k; z = pr[i][0]; return v - uz * k * .20 * l * max(0, z - .36) / .6      # the top stands up in front
    s.loft([(q(0, 0, z * k), ux * r * k, uy * r * k * .97) for z, r in pr], 'hat', n, vs=vs, fn=lift)
    if d < 3: visor(s, q, 1.18 * k, 1.15 * k, .150, 'fin', 14 if d == 0 else 5, z0=-.005, drop=.060, wide=1.18)
    if d == 0:
        for z in (.02, .27): rings(s, q, [((z - .035) * k, 1.24 * k), (z * k, 1.285 * k), ((z + .035) * k, 1.24 * k)], 'metal', 26, .97, cap=0)
        e = frame(q(0, -1.33 * k, .43 * k), rot(-20)); s.ball(e(0, 0, 0), (.050, .018, .050), 'metal', 14, 7); s.ball(e(0, -.012, 0), (.034, .014, .034), 'flower', 12, 6)
        for g in (1, -1): [s.ball(e(g * (.082 - .010 * j), .010, .026 - .026 * j), (.052 - .010 * j, .010, .013), 'metal', 8, 5, rot(0, g * -14)) for j in range(3)]
    if d < 3:       # the moustache is also only borrowed
        for g in (1, -1): s.tube([p(g * .02, -1.085, .355), p(g * .20, -1.08, .335), p(g * .40, -.985, .325), p(g * .52, -.90, .375)], [(.022, .017), (.030, .020), (.020, .015), (.004, .004)], 'dark', 8 if d == 0 else 4, axis=Z, sub=2 if d == 0 else 0)
def bohair(s, d):   # his curls from ../../crowd/source/people.py, without the old hat
    if d == 0:
        cap(s, 'root', 1.04, .9, .6, 16, 7); random.seed(4)
        for i in range(15): t = -2.35 + 4.7 * i / 14; u, w = sin(t), cos(t); s.ball(p(u * .96, .1 + w * .9, .56 - .12 * (i % 2) - .06 * w), A * (.2 if i % 2 else .23), 'hair', 8, 5)
        for x in (-.5, -.2): s.tube([p(x, -.8, .86), p(x + .12, -.93, .8), p(x + .02, -.96, .74)], [A * .1, A * .11, A * .01], 'hair', 6)
    elif d == 2: s.loft([(p(0, .22, .34), X * A * .95, Y * A * .9), (p(0, .2, .62), X * A * 1.12, Y * A * 1.0)], 'hair', 8, cap=1)
def june(s, d):     # not to be disturbed until the surf is up
    n = (12, 6, 4)[max(0, d - 1)]; m = (15, 7, 5)[max(0, d - 1)]; q = frame(p(0, .02, .60), rot(6)); P = [q(cos(t) * A * 1.30, 0, sin(t) * H * 1.13) for t in (pi * i / (m - 1) for i in range(m))]
    s.tube(P, [(.036, .017)] * m, 'fin', 8 if d == 0 else 4, axis=Y)
    for g in (1, -1):
        c = q(g * A * 1.22, 0, -.035); s.tube([c + V((g * x, 0, 0)) for x in ((-.020, .012, .020, .062, .076) if d == 0 else (-.02, .07))], [.088, .092, .105, .105, .080] if d == 0 else [.10, .10], ['cloth', 'cloth', 'trim', 'trim'] if d == 0 else 'trim', 18 if d == 0 else 6, axis=Y)
        if d == 0: s.ball(c + V((g * .072, 0, 0)), (.020, .050, .050), 'metal', 12, 6)
    # the mask is pushed up, so that she sees where she is surfing
    o = p(0, .08, 1.0); s.loft([(o + Z * z, X * A * a, Y * A * b) for z, a, b in ((-.030, 1.21, 1.13), (-.024, 1.24, 1.16), (.024, 1.24, 1.16), (.030, 1.21, 1.13))], 'dark', (26, 9, 6)[max(0, d - 1)], cap=0 if d == 0 else 3)
    if d < 3:
        for g in (1, -1): s.ball(p(g * .40, -1.08, .99), (.108, .040, .076), 'lens', *((18, 9) if d == 0 else (7, 4)), rot(-8, g * -7, g * 17))
        s.tube([p(-.2, -1.16, .985), p(.2, -1.16, .985)], .026, 'trim', 8 if d == 0 else 4)
GEAR = dict(kip=kip, coco=coco, finn=finn, luna=luna, bo=bo, june=june)
HAIR = dict(people.HAIR, coco=cocohair, finn=finnhair, luna=lunahair, bo=bohair)


# ---------------------------------------------------------------- "boards": as long as the surfboards and as wide where the hand holds them, so every grip and clip still fits
slab = lambda w, top=.927, a=.035: [(-.90, w - a), (-.892, w - a * .4), (-.86, w - .006), (-.62, w), (-.38, w), (-.12, w), (.12, w), (.38, w), (.62, w), (top - .10, w), (top - .035, w - .006), (top - .008, w - a * .4), (top, w - a)]
OUT = {     # height along the board, half width. Wider than .25 brushes the leg while running, or the hat
    'kip': slab(.246, .885, .045),      # a suitcase
    'coco': slab(.244),                 # the belt out of the X-ray machine
    'finn': [(-.90, .150), (-.892, .175), (-.86, .195), (-.62, .222), (-.38, .238), (-.12, .246), (.12, .246), (.38, .232), (.58, .200), (.74, .150), (.86, .090), (.912, .045), (.927, .012)],       # an ironing board
    'luna': slab(.240, .60),            # a baggage trolley, the handle comes on top
    'bo': [(-.90, .222), (-.892, .234), (-.86, .243), (-.62, .248), (-.38, .247), (-.12, .245), (.12, .240), (.38, .230), (.62, .216), (.78, .203), (.87, .185), (.912, .150), (.927, .09)],          # a wing
    'june': slab(.240)}                 # a row of three seats
people.OUTLINE.update(OUT)
THICK = dict(kip=.040, coco=.026, finn=.020, luna=.020, bo=.024, june=.022)
def behind(look, z): return z
PLAIN = dict(coco='fin', finn='trim2', luna='fin', june='rail')      # one colour behind, from far away
SEAT = [(-.885, -.700), (-.690, -.330)]      # the seat and the back of the first one, the others follow 60 cm further up
FAR = dict(kip=[('strap', [(x - .012, -.80), (x + .012, -.80), (x + .012, .78), (x - .012, .78)]) for x in (-.15, 0, .15)], june=[])
def board(s, look, d):
    s.bone = 'board'; s.part = 'board'; O = OUT[look]; h = THICK[look]; pt = lambda x, y, z: BC + BR @ V((x, y, z)); flat = lambda q: (min(1, max(0, .5 + q[0] / .57)), min(1, max(0, (q[1] + .905) / 1.84)))
    box = lambda key, x0, x1, y0, y1, z0, z1, r=.006: s.loft([(pt((x0 + x1) / 2, (y0 + y1) / 2, z), BR @ X * ((x1 - x0) / 2 - e), BR @ Y * max(.002, (y1 - y0) / 2 - e)) for z, e in ((z0, r), (z0 + r, 0), (z1 - r, 0), (z1, r))], key, 8, k=.32)
    if d == 0:
        def tex(q, u): l = BR.transposed() @ (q - BC); x = min(1, max(0, .5 + l.x / .57)); front = .25 < u < .75; return (x if front else 1 - x, min(1, max(0, ((l.z if front else behind(look, l.z)) + .905) / 1.84)))
        n = len(s.f); s.loft([(V((0, 0, z)), X * w, Y * h) for z, w in O], 'deck', 16, k=.42, uv=tex, fn=lambda q, i: pt(*q))
        if look in PLAIN:      # so that no front picture shines through the back panel in the version with 4,000 triangles
            for i in range(n, len(s.f)):
                if sum((BR.transposed() @ (V(s.v[v]) - BC)).y for v in s.f[i]) / len(s.f[i]) > h * .3: s.key[i] = PLAIN[look]; s.uv[i] = [(.5, .5)] * len(s.f[i])
        for g in (1, -1): s.tube([pt(g * w, 0, z) for z, w in O], [.006] + [(.0095, h * .92)] * 11 + [.006], 'rail', 6, axis=BR @ X)
        rod = lambda pts, r, key, n=8, **k: s.tube([pt(*v) for v in pts], r, key, n, **k)
        if look == 'kip':       # ribs, a handle, four wheels
            for x in (-.165, -.055, .055, .165): box('strap', x - .016, x + .016, h - .004, h + .012, -.80, .78, .005)
            for z in (-.42, .36): box('rail', -.252, .252, -h - .008, h + .008, z - .020, z + .020, .006)
            rod([(-.10, 0, .87), (-.10, 0, .915), (-.07, 0, .932), (.07, 0, .932), (.10, 0, .915), (.10, 0, .87)], .015, 'fin', 8, sub=1)
            for x in (-.18, .18):
                rod([(x, 0, -.87), (x, 0, -.905)], .020, 'metal', 7); rod([(x - .022, 0, -.915), (x + .022, 0, -.915)], .030, 'fin', 11)
        if look == 'coco':      # rollers and the two yellow rails
            for g in (1, -1): box('rail', g * .236 - .014, g * .236 + .014, -h - .012, h + .012, -.86, .88, .006)
            for z in [-.885 + .118 * i for i in range(16)]: rod([(-.222, h + .002, z), (.222, h + .002, z)], .016, 'metal', 6)
            for z in (-.888, .912): rod([(-.236, 0, z), (.236, 0, z)], h + .010, 'metal', 10)
        if look == 'finn':      # the legs, folded away at last
            for g in (1, -1): rod([(g * .15, h + .014, -.72), (g * .05, h + .014, 0), (-g * .11, h + .014, .60)], .012, 'fin', 7); rod([(-g * .11 - .06, h + .014, g * .60), (-g * .11 + .06, h + .014, g * .60)], .013, 'fin', 7)
            box('fin', -.13, .13, h - .004, h + .016, -.03, .03, .004)
        if look == 'luna':      # the frame, the handle that has to be pressed, the wheels
            rod([(-.205, h, .54), (-.205, h, .80), (-.17, h, .905), (.17, h, .905), (.205, h, .80), (.205, h, .54)], .017, 'metal', 8, sub=1); rod([(-.15, h, .905), (.15, h, .905)], .029, 'flower', 11)
            rod([(-.20, h, .70), (.20, h, .70)], .013, 'metal', 7); box('trim2', -.13, .13, h - .012, h + .004, .725, .855, .004)
            for g in (1, -1): rod([(g * .238, 0, -.88), (g * .238, 0, .58)], .016, 'metal', 7)
            for x, z in ((-.17, -.80), (.17, -.80), (-.17, .42), (.17, .42)): rod([(x - .020, h + .026, z), (x + .020, h + .026, z)], .040, 'fin', 12)
        if look == 'bo':        # what holds the flaps, a light at the tip, and a bit of plane that came along
            for x, z in ((-.10, -.42), (-.10, .06), (-.09, .50)): s.ball(pt(x, h + .008, z), (.110, .018, .028), 'trim2', 10, 6, BR)
            s.ball(pt(.10, 0, .905), (.030, .030, .028), 'flower', 10, 6); [s.tube([pt(x, 0, -.88), pt(x + .02, .01, -.925)], [.012, .004], k, 6) for x, k in ((-.12, 'flower'), (-.03, 'metal'), (.07, 'band'))]
        if look == 'june':      # three places, all of them hers
            for i in range(3):
                z = .60 * i; box('trim', -.205, .205, -h - .018, -h + .006, -.880 + z, -.705 + z, .010); box('trim', -.205, .205, -h - .022, -h + .006, -.690 + z, -.330 + z, .012); box('white', -.150, .150, -h - .028, -h + .002, -.425 + z, -.338 + z, .006)
                box('fin', -.028, .028, -h - .026, -h + .002, -.735 + z, -.665 + z, .004)      # the buckle
            for g in (1, -1): box('rail', g * .228 - .014, g * .228 + .014, -h - .016, h + .010, -.88, .90, .006)
            for z in (-.60, 0, .60): box('metal', -.19, .19, h - .004, h + .018, z - .028, z + .028, .005)
    else:
        q = [O[i] for i in ((0, 2, 4, 6, 8, 10, 12) if d < 3 else (0, 3, 6, 9, 12))]; rows = []; t = max(h, .024)
        for z, w in q: rows.append([s.vert(pt(x, y, z)) for x, y in ((-w, -t), (w, -t), (w, t), (-w, t))])
        for i, (lo, hi) in enumerate(zip(rows, rows[1:])):
            for j in range(4): k = (j + 1) % 4; c = [flat((g * q[e][1], q[e][0])) for e, g in ((i, -1), (i, 1), (i + 1, 1), (i + 1, -1))]; c = [(1 - q_[0], flat((0, z if z > .6 else behind(look, z)))[1]) for q_, z in zip(c, (q[i][0], q[i][0], q[i + 1][0], q[i + 1][0]))] if j == 2 else c; s.face((lo[j], lo[k], hi[k], hi[j]), 'rail' if j % 2 else PLAIN.get(look, 'deck') if j else 'deck', c)
        if look == 'luna': s.tube([pt(-.2, h, .55), pt(-.19, h, .90), pt(.19, h, .90), pt(.2, h, .55)], .022, 'flower', 4 if d == 2 else 3)
        for key, P in FAR.get(look, ()): s.face([s.vert(pt(x, t + .006, z)) for x, z in P][::-1], key, [(.5, .5)] * 4)
        s.face(rows[0][::-1], 'rail', [(.5, .5)] * 4); s.face(rows[-1], 'rail', [(.5, .5)] * 4)
    s.bone = 'head'
