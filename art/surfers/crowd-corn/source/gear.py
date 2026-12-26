"""What the six found on the farm and now wear and ride. Head space and helpers come from ../../crowd/source/people.py. d: 0 near, 2 and 3 are the far versions."""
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


# ---------------------------------------------------------------- one thing from the farm per person
def kip(s, d):      # stepped on a rake. It's still there
    q = frame(p(-.10, .10, 1.20), rot(-6, -14)); m = (8, 4, 4)[max(0, d - 1)]
    s.tube([q(-.185, 0, .115), q(.185, 0, .115)], .017 if d == 0 else .022, 'metal', m, axis=Z)
    for i in range(7 if d == 0 else 4 if d == 2 else 0):
        x = (i / (6 if d == 0 else 3) - .5) * .35; s.tube([q(x, 0, .115), q(x, -.012, .03), q(x, -.05, -.045)] if d == 0 else [q(x, 0, .115), q(x, -.03, -.03)], [.013, .012, .005] if d == 0 else .014, 'metal', 6 if d == 0 else 3)
    s.tube([q(0, .004, .10), q(0, .004, .50)] if d else [q(0, .004, .10), q(0, .004, .13), q(0, .004, .19), q(0, .004, .195), q(0, .004, .48)], [.022] * 2 if d else [.028, .028, .025, .019, .020], 'strap', m)
    if d == 0:      # where it broke off
        for x, y, z in ((.010, 0, .055), (-.008, .006, .035), (0, -.010, .045)): s.tube([q(x, y + .004, .47), q(x * 1.3, y * 1.3 + .004, .48 + z)], [.010, .001], 'strap', 5)
    if d < 3:       # and that's what it did
        c = p(.40, -.86, .90); s.ball(c, (.050, .046, .050), 'band', 12 if d == 0 else 6, 8 if d == 0 else 4)
        if d == 0: k = frame(c, rot(-8, 0, 24)); [s.tube([k(-.040, -.032, e * .040), k(0, -.050, 0), k(.040, -.032, -e * .040)], [(.012, .004)] * 3, 'trim', 6, axis=Z, sub=2) for e in (1, -1)]
NEST = lambda: (p(.02, .22, 1.50), rot(7, 9))
def coco(s, d):     # somebody lives here now
    o, T = NEST(); q = frame(o, T); n = (22, 9, 6)[max(0, d - 1)]
    pr = [(-.045, .15), (-.050, .235), (-.015, .272), (.040, .285), (.085, .262), (.090, .225), (.050, .180), (.040, 0)] if d == 0 else [(-.045, .22), (.030, .285), (.090, .24), (.055, 0)] if d == 2 else [(-.04, .25), (.09, .25), (.06, 0)]
    rings(s, q, pr, 'hat', n, vs=[0, .1, .3, .55, .8, .95, 1, 1] if d == 0 else [0, .5, .9, 1] if d == 2 else [0, .9, 1])
    if d == 0:
        random.seed(8)
        for i in range(26):     # nobody ever built a tidy nest
            t = random.uniform(0, tau); z = random.uniform(-.02, .085); e = random.uniform(.16, .34); r = .278; a, b, c = [(cos(t + g * e) * r * k, sin(t + g * e) * r * k, z + g * h) for g, k, h in ((-1, 1.05, .02), (0, 1.04, 0), (1, random.uniform(1.06, 1.26), random.uniform(-.03, .05)))]; s.tube([q(*a), q(*b), q(*c)], [.003, .0085, .003], 'fin', 4)
        for x, y in ((.165, -.120), (-.170, -.095)): s.ball(q(x, y, .085), (.048, .048, .062), 'white', 10, 8)
    m = (14, 7, 5)[max(0, d - 1)]; l = (9, 5, 4)[max(0, d - 1)]
    s.ball(q(0, .02, .150), (.128, .165, .118), 'trim2', m, l)
    s.tube([q(0, -.095, .19), q(0, -.125, .30), q(0, -.130, .355)], [.075, .058, .048] if d == 0 else [.075, .058, .050], 'trim2', m) if d < 3 else s.ball(q(0, -.12, .29), (.06, .06, .10), 'trim2', 5, 4)
    if d < 3: s.ball(q(0, -.130, .355), .060, 'trim2', m, l); s.tube([q(0, .13, .20), q(0, .215, .29), q(0, .235, .35)], [(.085, .05), (.075, .035), (.02, .01)], 'strap', 8 if d == 0 else 4, axis=X)
    s.tube([q(0, -.170, .345), q(0, -.245, .325)], [(.026, .024), (.003, .003)], 'band', 8 if d == 0 else 4)
    if d == 0:
        for y, z, r in ((-.165, .415, .022), (-.130, .432, .028), (-.092, .418, .023)): s.ball(q(0, y, z), (.013, r, r * 1.15), 'flower', 8, 6)
        for g in (1, -1):
            s.ball(q(g * .014, -.188, .300), (.013, .012, .024), 'flower', 7, 5); s.ball(q(g * .044, -.165, .372), (.017, .017, .020), 'white', 9, 6); s.ball(q(g * .050, -.179, .370), .009, 'dark', 7, 5); s.tube([q(g * .020, -.190, .392), q(g * .062, -.165, .402)], [.007, .005], 'strap', 5)
            s.tube([q(g * .112, -.05, .19), q(g * .140, .05, .16), q(g * .120, .15, .17)], [(.055, .018), (.062, .018), (.012, .006)], 'strap', 8, axis=Z, sub=1)
    elif d == 2: s.ball(q(0, -.13, .425), (.016, .055, .035), 'flower', 5, 4)
def cocohair(s, d):
    if d: return people.HAIR['coco'](s, d)
    o, T = NEST(); T = T.transposed(); inside = lambda v: (lambda l: l.z > -.01 and hypot(l.x, l.y) < .285)(T @ (v - o)); visible(s, people.HAIR['coco'], inside)
def finn(s, d):     # they're not reading his thoughts, thank you
    n = (22, 9, 6)[max(0, d - 1)]; tip = lambda q: V((q.x, q.y, q.z - .11 * (q.y - CY)))      # higher in front, so his brows stay free
    rows = [(.83, 1.42, 1.50, .06), (.862, 1.46, 1.54, .06), (.90, 1.24, 1.29, .07), (1.05, 1.20, 1.25, .10), (1.25, 1.04, 1.08, .15), (1.45, .84, .87, .20), (1.65, .62, .63, .24), (1.85, .38, .38, .27), (2.00, .19, .19, .30), (2.08, 0, 0, .33)]
    if d == 2: rows = [rows[i] for i in (1, 2, 4, 6, 8, 9)]
    if d == 3: rows = [rows[i] for i in (1, 3, 9)]
    rr = random.Random(5); W = [[1 + rr.uniform(-.055, .055) for _ in range(64)] for _ in rows]
    def crumple(q, i):
        if d: return tip(q)
        c = p(0, rows[i][3], rows[i][0]); t = atan2(q.y - c.y, q.x - c.x) % tau; k = W[i][int(round(t / tau * n)) % n]; return tip(V((c.x + (q.x - c.x) * k, c.y + (q.y - c.y) * k, q.z + (k - 1) * (.35 if i < 2 else .15))))
    s.loft([(p(0, y, v), X * A * a, Y * A * b) for v, a, b, y in rows], 'hat', n, vs=[min(1, max(0, (v - .83) / 1.25)) for v, *_ in rows], fn=crumple)
    if d < 3:       # better reception
        t0 = tip(p(0, .32, 2.02)); k = [t0, t0 + V((.03, .01, .06)), t0 + V((-.025, .02, .11)), t0 + V((.02, .02, .16)), t0 + V((0, .02, .205))]; s.tube(k if d == 0 else k[::4], .009 if d == 0 else .014, 'metal', 6 if d == 0 else 3, sub=1 if d == 0 else 0); s.ball(k[-1], .036, 'flower', 12 if d == 0 else 5, 8 if d == 0 else 3)
def pressed(v):      # the elastic pulls his hair in
    k = 1 - .11 * min(1, max(0, ((v.z - CZ) / H - .56) / .2)); return V((v.x * k, CY + (v.y - CY) * k, v.z)) if v.y > CY - .6 * A else v
def finnhair(s, d):     # his hair without the top knot and its band, which are squashed under the foil
    if d: n = (9, 5)[d - 2]; s.loft([(p(0, .1, .74), X * A * 1.07, Y * A * 1.02), (p(0, .12, 1.0), X * A * 1.03, Y * A * .96)], 'hair', n, cap=2); s.loft([(p(0, -.74, .09), X * A * .72, Y * A * .24), (p(0, -.86, -.14), X * A * .16, Y * A * .1)], 'hair', (7, 4)[d - 2]); return
    visible(s, people.HAIR['finn'], lambda v: v.z > CZ + H * .93 - .11 * (v.y - CY), pressed)
    for g in (1, -1): s.tube([p(g * 1.02, -.16, .90), p(g * 1.05, -.19, .76), p(g * 1.0, -.24, .55)], [(A * .16, A * .07), (A * .14, A * .07), (A * .07, A * .05)], 'hair', 7, axis=Y, sub=1)      # sideburns down to the beard
def luna(s, d):     # went as lunch
    n = (28, 10, 6)[max(0, d - 1)]; tip = lambda q: V((q.x, q.y, q.z - .15 * (q.y - CY)))
    rows = [(.80, 1.24, 1.26, .08), (.835, 1.33, 1.35, .08), (.93, 1.34, 1.36, .09), (1.06, 1.31, 1.33, .12), (1.19, 1.25, 1.27, .15), (1.32, 1.16, 1.18, .18), (1.45, 1.04, 1.06, .21), (1.58, .89, .91, .24), (1.71, .70, .72, .27), (1.83, .46, .48, .29), (1.92, .18, .18, .31), (1.93, 0, 0, .31)]
    if d == 2: rows = [rows[i] for i in (0, 2, 5, 8, 11)]
    if d == 3: rows = [rows[i] for i in (0, 5, 11)]
    def cob(q, i):
        if d or i in (0, 10, 11): return tip(q)
        c = p(0, rows[i][3], rows[i][0]); t = atan2((q.y - c.y) / rows[i][2], (q.x - c.x) / rows[i][1]); k = 1 + .035 * cos(t * 14 + pi * (i % 2)); return tip(V((c.x + (q.x - c.x) * k, c.y + (q.y - c.y) * k, q.z)))
    s.loft([(p(0, y, v), X * A * a, Y * A * b) for v, a, b, y in rows], 'hat', n, vs=[min(1, max(0, (v - .80) / 1.13)) for v, *_ in rows], fn=cob)
    if d < 3:       # the husk, folded down behind and at the sides, and round her neck
        for t, l in (((-2.05, .30), (2.05, .30), (2.62, .36), (-2.62, .36), (3.14, .40)) if d == 0 else ((-2.2, .33), (2.2, .33), (3.14, .38))):
            f = lambda r, v: p(sin(t) * r, .10 - cos(t) * r, v); u = V((cos(t), sin(t), 0)); s.tube([f(1.30, .74), f(1.44, 1.0), f(1.56, 1.24), f(1.78, 1.24 + l)], [(.070, .014), (.105, .014), (.082, .012), (.006, .004)], 'trim', 8 if d == 0 else 4, axis=u, sub=1 if d == 0 else 0)
        for i in range(8 if d == 0 else 5): t = tau * i / (8 if d == 0 else 5); u, w = sin(t), -cos(t); s.tube([(u * .115, -.058 + w * .115, 1.262), (u * .185, -.056 + w * .165, 1.225), (u * .250, -.052 + w * .220, 1.120)], [(.050, .012), (.068, .012), (.004, .003)], 'trim', 6 if d == 0 else 4, axis=V((cos(t), sin(t), 0)), sub=1 if d == 0 else 0, w=['chest'] * (5 if d == 0 else 3))
def lunahair(s, d): visible(s, people.HAIR['luna'], lambda v: v.z > CZ + H * .90 - .15 * (v.y - CY)) if d == 0 else people.HAIR['luna'](s, d)
def bo(s, d):       # took the job, isn't sure about it
    q = frame(p(0, .1, .86), rot(-11)); n = (26, 10, 6)[max(0, d - 1)]; k = A
    pr = [(-.06, 1.20), (-.10, 1.75), (-.06, 1.80), (-.01, 1.72), (.02, 1.20), (.10, 1.15), (.34, 1.11), (.80, .86), (1.15, .66), (1.42, .40), (1.52, 0)]
    if d == 2: pr = [pr[i] for i in (1, 4, 7, 9, 10)]
    if d == 3: pr = [(-.08, 1.74), (.15, 1.10), (1.5, 0)]
    def bent(v, i): z = (V(v) - q(0, 0, 0)).dot(q(0, 0, 1) - q(0, 0, 0)) / k; wav = .05 * sin(3 * atan2(v[1] - q(0, 0, 0).y, v[0])) * k if hypot(v[0], v[1] - q(0, 0, 0).y) > 1.3 * k else 0; e = max(0, z - .5); return V(v) + V((.17 * e * e * k * 1.6, .10 * e * k, wav))
    rings(s, q, [(z * k, r * k) for z, r in pr], 'hat', n, .95, vs=[min(1, max(0, (z + .10) / 1.6)) if r < 1.3 or z > .1 else .02 for z, r in pr], fn=bent)
    if d == 0:
        random.seed(6)
        for i in range(22):     # what he's filled with
            t = -2.5 + 5.0 * i / 21; u, w = sin(t), cos(t); r = random.uniform(1.18, 1.34); v = random.uniform(.36, .52); s.tube([p(u * .98, .1 + w * .95, .74), p(u * 1.16, .1 + w * 1.12, .62), p(u * r, .1 + w * r, v)], [(.020, .007), (.017, .006), (.004, .003)], 'trim2', 5, axis=V((w, -u, 0)))
        for i in range(12): t = tau * i / 12 + .2; u, w = sin(t), -cos(t); s.tube([(u * .110, -.058 + w * .110, 1.262), (u * .185, -.056 + w * .165, 1.245), (u * .235, -.052 + w * .21, 1.195 - .03 * (i % 3))], [(.016, .006), (.016, .006), (.004, .003)], 'trim2', 5, axis=V((cos(t), sin(t), 0)), w=['chest'] * 3)
    if d < 3:
        w = frame(V((0, -.378, 1.458)), rot(-6)); s.tube([w(0, .050, 0), w(0, -.03, .004), w(0, -.115, .016), w(0, -.150, .024)] if d == 0 else [w(0, .05, 0), w(0, -.15, .02)], [.046, .040, .020, .004] if d == 0 else [.046, .006], 'flower', 10 if d == 0 else 4)      # a carrot, also borrowed
        c = bent(q(-.12 * k, -.55 * k, .95 * k), 0); g = frame(c + V((-.02, -.02, .02)), rot(0, 0, 24)); m = 12 if d == 0 else 6      # and nobody is scared of him
        s.ball(g(0, .02, .070), (.062, .092, .064), 'fin', m, 7 if d == 0 else 4); s.ball(g(0, -.062, .138), .050, 'fin', m, 7 if d == 0 else 4); s.tube([g(0, -.100, .136), g(0, -.170, .122)], [.019, .002], 'metal', 7 if d == 0 else 3); s.tube([g(0, .09, .07), g(0, .185, .075)], [(.042, .018), (.034, .008)], 'fin', 6 if d == 0 else 4, axis=X)
        if d == 0:
            for e in (1, -1): s.ball(g(e * .028, -.094, .155), (.016, .014, .018), 'white', 8, 5); s.ball(g(e * .031, -.107, .154), .008, 'dark', 6, 4); s.tube([g(e * .025, 0, .02), g(e * .025, -.004, -.03)], .007, 'metal', 5); s.tube([g(e * .058, -.03, .085), g(e * .070, .05, .065), g(e * .045, .125, .070)], [(.030, .010), (.038, .010), (.008, .004)], 'fin', 6, axis=Z)
def bohair(s, d):   # his curls from ../../crowd/source/people.py, without the old hat
    if d == 0:
        cap(s, 'root', 1.04, .9, .6, 16, 7); random.seed(4)
        for i in range(15): t = -2.35 + 4.7 * i / 14; u, w = sin(t), cos(t); s.ball(p(u * .96, .1 + w * .9, .56 - .12 * (i % 2) - .06 * w), A * (.2 if i % 2 else .23), 'hair', 8, 5)
        for x in (-.5, -.2): s.tube([p(x, -.8, .86), p(x + .12, -.93, .8), p(x + .02, -.96, .74)], [A * .1, A * .11, A * .01], 'hair', 6)
    elif d == 2: s.loft([(p(0, .22, .34), X * A * .95, Y * A * .9), (p(0, .2, .62), X * A * 1.12, Y * A * 1.0)], 'hair', 8, cap=1)
PAIL = lambda: (p(0, .14, .97), rot(-7, 6))
def june(s, d):     # milked it for all it's worth
    o, T = PAIL(); q = frame(o, T); n = (28, 10, 6)[max(0, d - 1)]
    pr = [(-.012, .335), (-.020, .368), (0, .378), (.018, .366), (.024, .350), (.16, .322), (.168, .334), (.186, .332), (.194, .315), (.365, .272), (.385, .276), (.392, .262), (.375, .25), (.372, 0)] if d == 0 else [(-.01, .372), (.17, .325), (.385, .272), (.375, 0)] if d == 2 else [(-.01, .372), (.385, .272), (.38, 0)]
    rings(s, q, pr, 'hat', n, .97, vs=[min(1, max(0, (z + .02) / .41)) for z, r in pr])
    if d < 3:       # the handle, thrown over to one side
        k = [q(.362 * cos(t), -.10 * sin(t) - .02, .06 + .50 * sin(t)) for t in (pi * i / (12 if d == 0 else 4) for i in range(13 if d == 0 else 5))]; s.tube(k, .011 if d == 0 else .016, 'metal', 7 if d == 0 else 4)
        if d == 0: s.tube([k[5].lerp(k[4], .2), k[6], k[7].lerp(k[8], .2)], .024, 'strap', 9, sub=2); [s.ball(q(g * .366, -.02, .06), (.020, .036, .036), 'metal', 9, 6) for g in (1, -1)]
    if d == 0:      # there was a bit left in it
        for t, l, r in ((-1.02, .20, .030), (-.72, .10, .024), (.88, .26, .032), (1.16, .13, .026), (2.3, .22, .034), (2.75, .12, .028), (-2.4, .16, .030)):
            c = lambda e, z: q(sin(t) * e, -cos(t) * e * .97, z); s.tube([c(.352, .005), c(.366, -.035), c(.350, -.045 - l * .5), c(.348, -.045 - l)], [r * 1.3, r, r * .72, r * 1.1], 'white', 8, sub=1); s.ball(c(.348, -.045 - l), r * 1.14, 'white', 8, 6)
def junehair(s, d):
    if d == 0: o, T = PAIL(); T = T.transposed(); return visible(s, people.HAIR['june'], lambda v: (T @ (v - o)).z > .004, lambda v: V((v.x * .97, v.y, v.z)))
    r = [(.77, 1.06, .1, .97), (.95, 1.2, .1, 1.1), (1.1, 1.0, .16, .95)][: 3 if d == 2 else 2]; s.loft([(p(0, y, v), X * A * x, Y * A * e) for v, x, y, e in r], 'hair', (9, 5)[d - 2], cap=2)
GEAR = dict(kip=kip, coco=coco, finn=finn, luna=luna, bo=bo, june=june)
HAIR = dict(people.HAIR, coco=cocohair, finn=finnhair, luna=lunahair, bo=bohair, june=junehair)


# ---------------------------------------------------------------- "boards": as long as the surfboards and as wide where the hand holds them, so every grip and clip still fits
OUT = {     # height along the board, half width. Wider than .25 brushes his leg while running, or the hat
    'kip': [(-.90, .190), (-.892, .214), (-.86, .230), (-.62, .238), (-.38, .245), (-.12, .248), (.12, .248), (.38, .248), (.62, .248), (.80, .248), (.888, .246), (.918, .228), (.927, .200)],        # FOR SALE
    'finn': [(-.90, .045), (-.875, .095), (-.79, .150), (-.62, .200), (-.38, .238), (-.12, .252), (.12, .252), (.38, .238), (.60, .205), (.77, .155), (.875, .095), (.910, .055), (.927, .02)],      # a satellite dish
    'luna': [(-.90, .210), (-.894, .224), (-.87, .230), (-.62, .237), (-.38, .243), (-.12, .246), (.12, .246), (.38, .246), (.62, .246), (.80, .246), (.897, .244), (.921, .238), (.927, .222)],    # a barn door
    'bo': [(-.90, .150), (-.885, .205), (-.85, .232), (-.62, .236), (-.38, .242), (-.12, .246), (.12, .246), (.38, .244), (.62, .240), (.76, .232), (.85, .180), (.905, .095), (.927, .03)]}       # a church pew
people.OUTLINE.update(OUT)
THICK = dict(kip=.018, coco=.022, finn=.026, luna=.022, bo=.026, june=.018)
PLAIN = dict(kip='trim', finn='sole', luna='rail', bo='rail')      # one colour behind
FAR = dict(kip=[('strap', [(-.042, -.66), (.042, -.66), (.042, .84), (-.042, .84)])], luna=[('trim2', [(-.20, z), (.20, z), (.20, z + .11), (-.20, z + .11)]) for z in (-.66, .54)], bo=[('sole', [(-.20, z), (.20, z), (.20, z + .10), (-.20, z + .10)]) for z in (-.55, .40)], finn=[('metal', [(-.05, -.08), (.05, -.08), (.05, .08), (-.05, .08)])])
def bars(s, look, d):       # the ladder and the gate, which you can look through. (x, z) to (x, z), half width, half depth
    pt = lambda x, y, z: BC + BR @ V((x, y, z)); near = d == 0
    if look == 'coco':
        side = [((g * .216, -.90), (g * .216, .927)) for g in (1, -1)]; step = [(-.216, -.72 + 1.48 * i / 6, .216) for i in range(7)] if d < 3 else [(-.216, z, .216) for z in (-.6, 0, .6)]
        for a, b in side: s.tube([pt(a[0], 0, a[1]), pt(b[0], 0, b[1])], [(.030, .024)] * 2, 'rail', 8 if near else 4, axis=BR @ X, k=.35 if near else 1)
        for a, z, b in step: s.tube([pt(a, 0, z), pt(b, 0, z)], .021 if near else .026, 'trim', 8 if near else 4, axis=BR @ Z)
        if near:
            for g in (1, -1):
                for z in (-.90, .915): s.tube([pt(g * .216, 0, z - .016), pt(g * .216, 0, z + .016)], [(.037, .031)] * 2, 'sole', 8, axis=BR @ X, k=.35)
                for a, z, b in step: s.ball(pt(g * .216, -.026, z), .010, 'metal', 6, 4)
            s.ball(pt(.216, -.005, .33), (.034, .028, .05), 'white', 9, 6)      # the hen was here
    else:
        t = [((-.222, -.89), (-.222, .915)), ((.222, -.89), (.222, .915))]; u = [((-.222, z), (.222, z)) for z in ((-.87, 0, .895) if d < 3 else (-.87, .895))]; v = [((x, -.87), (x, .895)) for x in ((-.074, .074) if d < 3 else (0,))]
        for (a, b), r in [(q, .028) for q in t] + [(q, .028) for q in u] + [(q, .017) for q in v] + [(q, .017) for q in (((-.205, -.85), (.205, -.02)), ((-.205, .02), (.205, .875)))][:2 if d < 3 else 1]: s.tube([pt(a[0], 0, a[1]), pt(b[0], 0, b[1])], [(r, .017)] * 2, 'rail', 8 if near else 4, axis=BR @ (X if a[0] == b[0] else Z), k=.35 if near else 1)
        s.tube([pt(-.205, -.024, .50), pt(.205, -.024, .50)], [(.085, .006)] * 2, 'trim', 6 if near else 4, axis=BR @ Z, k=.2 if near else 1)
        if near:
            for z in (-.55, .62): s.tube([pt(-.26, 0, z), pt(-.17, 0, z)], [(.034, .026)] * 2, 'metal', 8, axis=BR @ Z, k=.35)      # its hinges came along
            for x in (-.12, .0, .12): s.ball(pt(x, -.031, .50), (.030, .004, .030), 'flower', 8, 4)
def board(s, look, d):
    s.bone = 'board'; s.part = 'board'
    if look in ('coco', 'june'): bars(s, look, d); s.bone = 'head'; return
    O = OUT[look]; h = THICK[look]; pt = lambda x, y, z: BC + BR @ V((x, y, z)); flat = lambda q: (min(1, max(0, .5 + q[0] / .57)), min(1, max(0, (q[1] + .905) / 1.84)))
    box = lambda key, x0, x1, y0, y1, z0, z1, r=.006: s.loft([(pt((x0 + x1) / 2, (y0 + y1) / 2, z), BR @ X * ((x1 - x0) / 2 - e), BR @ Y * max(.002, (y1 - y0) / 2 - e)) for z, e in ((z0, r), (z0 + r, 0), (z1 - r, 0), (z1, r))], key, 8, k=.32)
    if d == 0:
        def tex(q, u): l = BR.transposed() @ (q - BC); x = min(1, max(0, .5 + l.x / .57)); return (x if .25 < u < .75 else 1 - x, min(1, max(0, (l.z + .905) / 1.84)))
        n = len(s.f); s.loft([(V((0, 0, z)), X * w, Y * h) for z, w in O], 'deck', 16, k=.42, uv=tex, fn=lambda q, i: pt(*q))
        for i in range(n, len(s.f)):      # one colour behind, so nothing is written in mirror writing there
            if sum((BR.transposed() @ (V(s.v[v]) - BC)).y for v in s.f[i]) / len(s.f[i]) > h * .3: s.key[i] = PLAIN[look]; s.uv[i] = [(.5, .5)] * len(s.f[i])
        for g in (1, -1): s.tube([pt(g * w, 0, z) for z, w in O], [.006] + [(.0095, h * .92)] * 11 + [.006], 'rail', 6, axis=BR @ X)
        if look == 'kip':       # the post came along, as far as it broke off
            box('strap', -.040, .040, h - .004, h + .050, -.66, .84); s.tube([pt(x, h + .023, z) for x, z in ((0, -.62), (.004, -.70), (-.012, -.775))], [(.040, .026), (.026, .020), (.003, .003)], 'strap', 6, axis=BR @ X)
            for z in (-.80, .86):
                for x in (-.200, .200): s.ball(pt(x, -h, z), (.014, .008, .014), 'metal', 8, 4)
        if look == 'finn':      # arms and the thing in the middle that hears everything
            c = pt(0, -h - .105, .02)
            for x, z in ((-.17, -.42), (.17, -.42), (0, .62)): s.tube([pt(x, -h + .004, z), pt(x * .55, -h - .066, z * .55), c], .0085, 'metal', 6)
            s.tube([pt(0, -h - .070, .02), pt(0, -h - .130, .02)], [.036, .030], 'flower', 12, axis=BR @ X); s.ball(pt(0, -h - .130, .02), (.028, .016, .028), 'fin', 10, 5, BR)
            box('metal', -.055, .055, h - .004, h + .034, -.10, .10); s.tube([pt(0, h + .020, -.08), pt(0, h + .030, -.34)], .022, 'metal', 8)
        if look == 'luna':      # planks across, a brace and the latch
            for g in (1, -1):       # the front has the white X, too
                k = (-h - .010, -h + .004) if g > 0 else (h - .004, h + .014); y = sum(k) / 2; t = (k[1] - k[0]) / 2
                for z in (-.815, 0, .845): box('trim2', -.236, .236, k[0], k[1], z - .045, z + .045, .003)
                for a, b in (((-.200, -.77), (.200, -.045)), ((.200, -.77), (-.200, -.045)), ((-.200, .045), (.200, .80)), ((.200, .045), (-.200, .80))): s.tube([pt(a[0], y * .97, a[1]), pt(b[0], y * .97, b[1])], [(.034, t * .9)] * 2, 'trim2', 6, axis=BR @ X, k=.3)
            box('metal', .120, .225, -h - .024, -h - .006, -.022, .022, .004)
        if look == 'bo':        # the seat, folded in, with a hymn book that nobody took back
            box('sole', -.205, .205, h - .004, h + .030, -.74, .66, .010); [box('rail', -.18, .18, h + .024, h + .048, z - .03, z + .03) for z in (-.55, .45)]
            box('trim', -.105, .105, -h - .030, -h - .002, -.70, -.43, .006); box('trim2', -.098, .110, -h - .025, -h - .006, -.692, -.438, .003); box('metal', -.012, .012, -h - .034, -h - .026, -.66, -.48, .002); box('metal', -.050, .050, -h - .034, -h - .026, -.560, -.536, .002)
    else:
        q = [O[i] for i in ((0, 2, 4, 6, 8, 10, 12) if d < 3 else (0, 3, 6, 9, 12))]; rows = []; t = max(h, .024)
        for z, w in q: rows.append([s.vert(pt(x, y, z)) for x, y in ((-w, -t), (w, -t), (w, t), (-w, t))])
        for i, (lo, hi) in enumerate(zip(rows, rows[1:])):
            for j in range(4): k = (j + 1) % 4; c = [flat((g * q[e][1], q[e][0])) for e, g in ((i, -1), (i, 1), (i + 1, 1), (i + 1, -1))]; s.face((lo[j], lo[k], hi[k], hi[j]), 'rail' if j % 2 else PLAIN[look] if j else 'deck', c)
        for key, P in FAR.get(look, ()): s.face([s.vert(pt(x, t + .006, z)) for x, z in P][::-1], key, [(.5, .5)] * 4)
        s.face(rows[0][::-1], 'rail', [(.5, .5)] * 4); s.face(rows[-1], 'rail', [(.5, .5)] * 4)
    s.bone = 'head'
