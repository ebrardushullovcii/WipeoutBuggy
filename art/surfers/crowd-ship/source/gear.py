"""What the six took from the cruise ship and now wear and ride. Head space and helpers come from ../../crowd/source/people.py. d: 0 near, 2 and 3 are the far versions."""
import layout
from people import *
import people
from math import atan2, hypot


def frame(o, T): return lambda x, y, z: o + T @ V((x, y, z))
def rings(s, q, prof, key, n, y=1, vs=None, cap=1, fn=None, w=None):
    """Turned shape around the up axis of the frame q. prof: (height, radius)."""
    c = q(0, 0, 0); s.loft([(q(0, 0, z), (q(1, 0, 0) - c) * r, (q(0, 1, 0) - c) * r * y) for z, r in prof], key, n, cap=cap, vs=vs, fn=fn, w=w and [w] * len(prof))
def visible(s, hair, hidden, move=lambda v: v):
    """Near version of somebody's hair, without the faces that nobody sees under the new hat."""
    q = Shape(); q.part = s.part; hair(q, 0); gone = [hidden(V(v)) for v in q.v]; ids = {}
    for f, u, k in zip(q.f, q.uv, q.key):
        if all(gone[v] for v in f): continue
        for v in f:
            if v not in ids: ids[v] = s.vert(move(V(q.v[v])), q.w[v])
        s.face([ids[v] for v in f], k, u)
def on(s, bone, f): old = s.bone; s.bone = bone; f(); s.bone = old
def band(s, bone, at, r, key, d, h=.017, tilt=(0, 0), y=1):
    """A wristband round an arm, a leg or a neck."""
    if d < 3: rings(s, frame(V(at), rot(*tilt)), [(-h, r), (-h, r * 1.09), (h, r * 1.09), (h, r)] if d == 0 else [(-h, r * 1.1), (h, r * 1.1)], key, 14 if d == 0 else 5, y, cap=0 if d == 0 else 3, w={bone: 1})


# ---------------------------------------------------------------- one thing from the ship per person
def sides(s, first, blend=.05):      # what hangs from the hips follows both legs
    for i in range(first, len(s.v)):
        x, y, z = s.v[i]; k = min(1, max(0, (.80 - z) / .16)) * .85; l = min(1, max(0, .5 + x / blend / 2)); s.w[i] = {b: a for b, a in (('pelvis', 1 - k), ('thigh.L', k * l), ('thigh.R', k * (1 - l))) if a > 0}
def kip(s, d):      # the life vest goes on over the legs, doesn't it?
    m = (16, 7, 5)[max(0, d - 1)]
    s.loft([(V((0, y, z)), X * r, Y * q) for z, r, q, y in (((.700, .196, .158, 0), (.712, .222, .186, 0), (.765, .230, .194, 0), (.790, .212, .176, 0), (.803, .214, .178, 0), (.850, .222, .186, -.004), (.888, .205, .168, -.006), (.890, .180, .142, -.006)) if d == 0 else ((.70, .222, .186, 0), (.88, .212, .172, -.005)))], 'cloth', m, k=.75, w=['pelvis'] * (8 if d == 0 else 2), vs=[0, .1, .4, .5, .55, .8, 1, 1] if d == 0 else [0, 1])
    for g, t in ((1, '.L'), (-1, '.R')):
        a, b = V((g * .102, 0, .73)), V((g * .156, -.074, .413)); u = (b - a).normalized(); th = {'thigh' + t: 1}; P = lambda k: a.lerp(b, k)
        R_ = ((.02, .118), (.08, .140), (.27, .146), (.36, .128), (.40, .130), (.60, .146), (.74, .134), (.755, .108)) if d == 0 else ((.0, .136), (.74, .136)); f = X - u * u.dot(X); f.normalize(); r = u.cross(f)
        s.loft([(P(k), f * q, r * q) for k, q in R_], 'cloth', (14, 6, 4)[max(0, d - 1)], w=[th] * len(R_), vs=[1, .9, .6, .5, .45, .2, 0, 0] if d == 0 else [1, 0], cap=3)
        if d == 0: s.loft([(P(k), f * q, r * q) for k, q in ((.335, .126), (.337, .137), (.425, .137), (.427, .126))], 'trim', 14, w=[th] * 4, cap=0)
    if d == 0:
        s.loft([(V((0, 0, z)), X * r, Y * q) for z, r, q in ((.778, .20, .17), (.779, .224, .188), (.815, .224, .188), (.816, .20, .17))], 'trim', 18, w=['pelvis'] * 4, cap=0, k=.8)
        s.loft([(V((0, -.196, z)), X * r, Y * .013) for z, r in ((.770, .030), (.775, .036), (.818, .036), (.823, .030))], 'fin', 8, k=.4, w=['pelvis'] * 4)
        for g in (1, -1): s.tube([(g * .10, -.190, .865), (g * .108, -.206, .895), (g * .10, -.186, .925), (g * .085, -.150, .915)], [(.018, .006)] * 4, 'trim', 6, axis=X, w=['pelvis'] * 4)      # the shoulder straps have nothing to do
        s.tube([(.165, -.150, .79), (.176, -.166, .74), (.172, -.160, .70)], .004, 'fin', 4, w=['pelvis'] * 3); s.ball((.172, -.162, .685), (.013, .013, .024), 'flower', 8, 5, w=['pelvis'] * 6)      # the whistle
    # and the sign from his door still hangs over his ear
    if d < 3:
        q = frame(p(1.10, -.02, .30), rot(4, 6, -64)); F = [(-.050, -.115), (.050, -.115), (.050, .075), (-.050, .075)]; n = len(F)
        a = [[s.vert(q(x, y, z)) for x, z in F] for y in (-.005, .005)]; s.face(a[0], 'hat', [(.5 + x / .1 * .98, (z + .115) / .19) for x, z in F]); s.face(a[1][::-1], 'hat', [(.5 - x / .1 * .98, (z + .115) / .19) for x, z in F][::-1])
        [s.face((a[0][i], a[1][i], a[1][(i + 1) % n], a[0][(i + 1) % n]), 'trim', [(.5, .5)] * 4) for i in range(n)]
        if d == 0: k = [q(.040 * cos(t), 0, .100 + .042 * sin(t)) for t in (tau * i / 12 for i in range(12))]; s.tube(k + k[:2], (.010, .005), 'flower', 5, axis=Y, cap=0)
def coco(s, d):     # straight from the spa, the turban as big as her hair
    n = (26, 10, 6)[max(0, d - 1)]; q = frame(p(0, .16, .86), rot(-14, 3)); k = A
    pr = [(-.10, 1.10), (-.16, 1.22), (-.06, 1.33), (.10, 1.36), (.26, 1.30), (.36, 1.24), (.50, 1.36), (.75, 1.40), (1.02, 1.24), (1.24, .92), (1.36, .52), (1.40, 0)]
    if d == 2: pr = [pr[i] for i in (1, 3, 5, 7, 9, 11)]
    if d == 3: pr = [(-.14, 1.26), (.7, 1.40), (1.38, 0)]
    twist = lambda v, i: v
    if d == 0:
        def twist(v, i):       # the folds wind round
            l = v - q(0, 0, 0); t = atan2(l.y, l.x); r = hypot(l.x, l.y); z = pr[i][0]; f = 1 + .035 * sin(5 * t + z * 5.5) * min(1, r / A); return q(0, 0, 0) + V((l.x * f, l.y * f, l.z))
    rings(s, q, [(z * k, r * k) for z, r in pr], 'hat', n, 1.0, vs=[min(1, max(0, (z + .16) / 1.56)) for z, r in pr], fn=twist)
    if d < 3:       # the end is tucked in at the front, in a fat roll
        s.tube([q(k * x, k * y, k * z) for x, y, z in ((-.95, -.98, .12), (-.35, -1.36, .34), (.30, -1.30, .72), (.62, -.86, 1.12), (.40, -.30, 1.42))], [(k * a, k * b) for a, b in ((.10, .10), (.26, .20), (.32, .24), (.28, .22), (.08, .08))], 'trim2', 9 if d == 0 else 4, sub=3 if d == 0 else 0)
    if d == 0:      # two slices of cucumber had to make way for the driving
        for x, y, v, a in ((-.40, -1.06, .955, 8), (.42, -1.03, .950, -9)):
            c = p(x, y, v); T = rot(-64, 0, x * 40); s.loft([(c + T @ Z * z, T @ X * r, T @ Y * r) for z, r in ((-.010, .046), (-.006, .052), (.006, .052), (.009, .047))], ['flower', 'flower', 'flower'], 14, cap=1); s.loft([(c + T @ Z * z, T @ X * r, T @ Y * r) for z, r in ((.0085, .047), (.0105, .040), (.011, 0))], 'band', 14, cap=0)
def cocohair(s, d):     # only a few curls escaped
    if d == 0:
        for x, y, v, r in ((1.02, -.20, .60, .16), (1.10, .05, .52, .20), (1.06, .38, .45, .21), (.80, .72, .40, .22), (.40, .92, .36, .22), (0, .98, .35, .22)):
            for g in ((1, -1) if x else (1,)): s.ball(p(g * x, y, v), A * r, 'hair', 7, 5, rot(x * 40, y * 70, 0))
        cap(s, 'root', 1.04, .9, .6, 16, 7)
    elif d == 2: s.loft([(p(0, .24, .30), X * A * .9, Y * A * .85), (p(0, .2, .66), X * A * 1.12, Y * A * 1.0)], 'hair', 8, cap=1)
WRIST = (('forearm', .70, .056), ('forearm', .84, .053), ('forearm', .56, .060))
def limb(name, t):      # where the bones of an arm or a leg start and end
    A_, B_, C_ = (V(q) for q in people.JOINT[t]); return (A_, B_) if name == 'upperarm' else (B_, C_)
def finn(s, d):     # everything is included, so he took one for every limb. And one for his head
    if d == 3: return
    for g, t in ((1, '.L'), (-1, '.R')):
        for name, u, r, key in (('forearm', .80, .053, 'trim'), ('forearm', .62, .060, 'flower'), ('upperarm', .62, .081, 'fin')):
            a, b = limb(name, t); w = (b - a).normalized(); e = X - w * w.dot(X); e.normalize(); f = w.cross(e); c = a.lerp(b, u); h = .017; R_ = ((-h, r), (-h, r * 1.10), (h, r * 1.10), (h, r)) if d == 0 else ((-h, r * 1.12), (h, r * 1.12))
            s.loft([(c + w * z, e * k, f * k) for z, k in R_], key, 14 if d == 0 else 5, w=[{name + t: 1}] * len(R_), cap=0 if d == 0 else 3)
            if d == 0 and name == 'forearm': s.tube([c + e * g * r, c + e * g * (r + .035) - w * .004, c + e * g * (r + .055) + w * .014], [(.004, .014)] * 3, key, 5, axis=f, w=[{name + t: 1}] * 3)      # the end that nobody cuts off
        a, b = V((g * .156, -.074, .413)), V((g * .20, .02, .12)); w = (b - a).normalized(); e = X - w * w.dot(X); e.normalize(); f = w.cross(e)
        for u, r, key in ((.80, .064, 'trim'), (.64, .073, 'flower')):
            c = a.lerp(b, u) + V((0, .01, 0)); s.loft([(c + w * z, e * k, f * k) for z, k in (((-.017, r), (-.017, r * 1.10), (.017, r * 1.10), (.017, r)) if d == 0 else ((-.017, r * 1.12), (.017, r * 1.12)))], key, 14 if d == 0 else 5, w=[{'calf' + t: 1}] * (4 if d == 0 else 2), cap=0 if d == 0 else 3)
    oval(s, .87, 1.10, 1.10, .075, 'trim', .10, 24 if d == 0 else 7)
    if d == 0: s.tube([p(-1.06, .20, .87), p(-1.32, .16, .90), p(-1.48, .12, .99)], [(.005, .020), (.005, .020), (.005, .018)], 'trim', 6, axis=Y)
    # napkin round his neck, and one shrimp for later
    m = (20, 7)[d > 0]; s.loft([(V((0, y, z)), X * r, Y * q) for z, r, q, y in ((1.190, .135, .125, -.048), (1.205, .160, .146, -.052), (1.245, .162, .148, -.058), (1.268, .130, .122, -.062))], 'trim2', m, w=['chest'] * 4)
    N = [(-.125, 1.215, -.196), (.125, 1.215, -.196), (.085, 1.08, -.222), (0, .955, -.212), (-.085, 1.08, -.222)]; F = [s.vert((x, y, z), 'chest') for x, z, y in N]; B = [s.vert((x, y + .012, z), 'chest') for x, z, y in N]; c = [(.5 + x / .26, (z - .955) / .26) for x, z, y in N]
    s.face(F, 'cloth', c); s.face(B[::-1], 'cloth', c[::-1]); [s.face((F[i], F[(i + 1) % 5], B[(i + 1) % 5], B[i]), 'trim2', [(.5, .5)] * 4) for i in range(5)]
    if d == 0:
        q = frame(p(1.12, -.10, .60), rot(0, 10, 20)); s.tube([q(0, .075 * cos(t), .075 * sin(t)) for t in (radians(a) for a in range(-60, 200, 32))], [.006, .016, .021, .024, .025, .024, .021, .014, .005][:9], 'band', 8)
def finnhair(s, d): people.HAIR['finn'](s, d)
def luna(s, d):     # breakfast in bed, but the bed was in the way
    n = (22, 8, 6)[max(0, d - 1)]; i0 = len(s.v)
    rows = ((.555, .236, .196, .004), (.560, .250, .208, .004), (.66, .240, .198, .002), (.76, .222, .176, 0), (.83, .194, .156, 0), (.86, .188, .150, -.002)) if d == 0 else ((.56, .248, .206, .004), (.86, .194, .156, -.002))
    s.loft([(V((0, y, z)), X * r, Y * q) for z, r, q, y in rows], 'cloth', n, w=['pelvis'] * len(rows), cap=3 if d else 2); sides(s, i0)
    s.loft([(V((0, 0, z)), X * r, Y * q) for z, r, q in (((.826, .18, .145), (.828, .206, .168), (.868, .206, .168), (.870, .18, .145)) if d == 0 else ((.825, .206, .168), (.872, .206, .168)))], 'trim', n, w=[{'pelvis': .5, 'spine': .5}] * (4 if d == 0 else 2), cap=0 if d == 0 else 3)
    if d < 3:
        m = 8 if d == 0 else 4      # a fat collar down the front, and wide sleeves
        for g in (1, -1): s.tube([(g * .03, .105, 1.262), (g * .118, .035, 1.268), (g * .130, -.105, 1.235), (g * .092, -.196, 1.10), (g * .040, -.196, .96), (g * .004, -.172, .87)], [(.030, .022), (.036, .026), (.040, .026), (.042, .022), (.036, .018), (.020, .012)], 'trim2', m, sub=1 if d == 0 else 0)
        c = len(s.v)
        for i in range(c - (2 * (6 if d else 11) * m), c):
            z = s.v[i][2]; k = min(1, max(0, (z - .87) / .2)); s.w[i] = {b: a for b, a in (('chest', k), ('spine', 1 - k)) if a > 0}
        for t in ('.L', '.R'):
            a, b = limb('upperarm', t); w = (b - a).normalized(); e = X - w * w.dot(X); e.normalize(); f = w.cross(e); R_ = ((.22, .088), (.45, .100), (.93, .118), (.99, .118), (1.0, .096)) if d == 0 else ((.25, .096), (1.0, .118)); s.loft([(a.lerp(b, u), e * r, f * r) for u, r in R_], ['cloth', 'cloth', 'trim2', 'trim2'] if d == 0 else 'cloth', 14 if d == 0 else 5, w=[{'upperarm' + t: 1}] * len(R_), vs=[1, .8, .3, .2, .2] if d == 0 else None)
    if d == 0:
        for g in (1, -1): s.tube([(g * .012, -.170, .85), (g * .05, -.190, .80), (g * .055, -.206, .72)], [(.012, .008), (.015, .008), (.016, .007)], 'trim', 6, w=['pelvis'] * 3)
        s.ball((0, -.176, .848), (.026, .018, .024), 'trim', 8, 5, w=['pelvis'] * 6)
    # the sleep mask has seen the morning and gone up again
    if d < 3:
        q = frame(p(0, -.90, 1.09), rot(-34)); E_ = lambda t: ((.150 * cos(t)) * (1 + .10 * cos(2 * t)), .062 * sin(t) * (1 - .32 * cos(t * 2 + pi)) - (.016 if abs(cos(t)) < .3 and sin(t) < 0 else 0) * -1); K = 20 if d == 0 else 8; bend = lambda x: .55 * x * x / .15
        rows = [[s.vert(q(E_(tau * i / K)[0] * f, y + bend(E_(tau * i / K)[0]), E_(tau * i / K)[1] * f)) for i in range(K)] for f, y in ((1, .02), (1.02, 0), (.93, -.014))]; uv = [(.5 + E_(tau * i / K)[0] / .34, .5 + E_(tau * i / K)[1] / .16) for i in range(K)]
        for u, w in zip(rows, rows[1:]): [s.face((u[i], u[(i + 1) % K], w[(i + 1) % K], w[i]), 'trim', [(.5, .5)] * 4) for i in range(K)]
        s.face(rows[2], 'hat', uv)
        oval(s, 1.02, 1.17, 1.13, .035, 'trim', .06, 20 if d == 0 else 6)
def bo(s, d):       # another hat somebody else needs right now
    q = frame(p(0, .10, .86), rot(-8, -5)); n = (32, 10, 6)[max(0, d - 1)]; k = A
    pr = [(-.13, 1.10), (-.16, 1.19), (-.02, 1.205), (.34, 1.215), (.44, 1.17), (.52, 1.24), (.74, 1.52), (1.00, 1.66), (1.26, 1.60), (1.46, 1.34), (1.56, .92), (1.55, .45), (1.52, 0)]
    if d == 2: pr = [pr[i] for i in (1, 4, 7, 9, 12)]
    if d == 3: pr = [(-.15, 1.2), (.42, 1.2), (1.02, 1.66), (1.52, .9)]
    amp = (0, 0, 0, 0, .012, .030, .045, .045, .045, .05, .04, 0, 0)
    def pleat(v, i):
        if d: return v
        c = q(0, 0, 0); l = rot(-8, -5).transposed() @ (v - c); t = atan2(l.y, l.x); f = 1 + amp[i] * cos(t * 11); return q(l.x * f, l.y * f, l.z - (.05 * k * (1 + cos(t - .8)) if 5 < i < 11 else 0))
    rings(s, q, [(z * k, r * k) for z, r in pr], 'hat', n * 2 if d == 0 else n, .98, vs=[min(1, max(0, (z + .16) / 1.72)) for z, r in pr], fn=pleat, cap=3 if d == 3 else 1)
    if d < 3:       # the neckerchief
        m = 18 if d == 0 else 7; s.loft([(V((0, y, z)), X * r, Y * k) for z, r, k, y in ((1.205, .140, .130, -.048), (1.218, .166, .150, -.052), (1.248, .160, .146, -.058), (1.272, .126, .120, -.063))], 'cloth', m, w=['chest'] * 4)
        if d == 0:
            s.ball((0, -.214, 1.212), (.030, .022, .026), 'flower', 9, 6, w=['chest'] * 7)
            for g in (1, -1): s.tube([(g * .008, -.212, 1.206), (g * .045, -.226, 1.165), (g * .070, -.220, 1.115)], [(.014, .010), (.030, .009), (.006, .004)], 'flower', 6, axis=X, w=['chest'] * 3)
def bohair(s, d):   # his curls from ../../crowd/source/people.py, without the old hat
    if d == 0:
        cap(s, 'root', 1.04, .9, .6, 16, 7); random.seed(4)
        for i in range(15): t = -2.35 + 4.7 * i / 14; u, w = sin(t), cos(t); s.ball(p(u * .96, .1 + w * .9, .56 - .12 * (i % 2) - .06 * w), A * (.2 if i % 2 else .23), 'hair', 8, 5)
        for x in (-.5, -.2): s.tube([p(x, -.8, .86), p(x + .12, -.93, .8), p(x + .02, -.96, .74)], [A * .1, A * .11, A * .01], 'hair', 6)
    elif d == 2: s.loft([(p(0, .22, .34), X * A * .95, Y * A * .9), (p(0, .2, .62), X * A * 1.12, Y * A * 1.0)], 'hair', 8, cap=1)
SHADE = (.20, .99); LAMP = lambda: frame(p(0, SHADE[0], SHADE[1]), rot(-7, 6))
def june(s, d):     # the light in the ballroom was better anyway
    q = LAMP(); n = (36, 10, 6)[max(0, d - 1)]; k = A
    pr = [(-.02, 1.60), (-.05, 1.74), (.05, 1.76), (.12, 1.68), (.45, 1.46), (.86, 1.27), (.92, 1.30), (.96, 1.20), (1.22, .98), (1.50, .82), (1.56, .84), (1.60, .74), (1.60, 0)]
    if d == 2: pr = [pr[i] for i in (1, 5, 9, 12)]
    if d == 3: pr = [(-.03, 1.74), (1.58, .82), (1.58, 0)]
    c = q(0, 0, 0); T = rot(-7, 6); vs = [min(1, max(0, (z + .05) / 1.65)) if r else 1 for z, r in pr]
    def scallop(v, i):
        if d or pr[i][1] < .8: return v
        l = T.transposed() @ (v - c); t = atan2(l.y, l.x); f = 1 + .018 * cos(t * 12); return q(l.x * f, l.y * f, l.z)
    rings(s, q, [(z * k, r * k) for z, r in pr], 'hat', n * 2 if d == 0 else n, 1, vs=vs, fn=scallop)
    if d == 0:
        for m, r, z, l in ((18, 1.70, -.03, .075), (14, 1.25, .88, .045)):      # crystals all round
            for i in range(m): t = tau * (i + .5) / m; x, y = cos(t) * r * k, sin(t) * r * k; s.tube([q(x, y, z * k), q(x, y, z * k - .012), q(x, y, z * k - .012 - l * .55), q(x, y, z * k - .012 - l)], [.004, .005, .0135, .001], 'cloth', 5, cap=0)
        rings(s, q, [(1.58 * k, .10 * k), (1.66 * k, .22 * k), (1.74 * k, .12 * k), (1.80 * k, .05 * k)], 'metal', 12); s.ball(q(0, 0, 1.90 * k), .034, 'metal', 10, 7)
        for i in range(17):      # pearls
            t = tau * i / 17; s.ball((.142 * sin(t), -.058 - .138 * cos(t), 1.225 - .028 * cos(t)), .0165, 'trim2', 7, 5, w=['chest'] * 6)
    elif d == 2: s.loft([(V((0, y, z)), X * r, Y * k) for z, r, k, y in ((1.195, .152, .142, -.055), (1.235, .145, .138, -.06))], 'trim2', 7, w=['chest'] * 2)
def junehair(s, d):
    if d: return people.HAIR['june'](s, d) if d == 2 else None
    o, T = p(0, *SHADE), rot(-7, 6).transposed(); visible(s, people.HAIR['june'], lambda v: (lambda l: l.z > .02 and hypot(l.x, l.y) < A * 1.66)(T @ (v - o)))
GEAR = dict(kip=kip, coco=coco, finn=finn, luna=luna, bo=bo, june=june)
HAIR = dict(people.HAIR, coco=cocohair, finn=finnhair, bo=bohair, june=junehair)


# ---------------------------------------------------------------- "boards": as long as the surfboards and as wide where the hand holds them, so every grip and clip still fits
OUT = {     # height along the board, half width. Wider than .25 brushes his leg while running, or the hat
    'kip': [(-.90, .200), (-.892, .216), (-.86, .230), (-.62, .238), (-.38, .245), (-.12, .248), (.12, .248), (.38, .248), (.62, .246), (.80, .240), (.885, .215), (.915, .180), (.927, .140)],        # a cabin door
    'coco': [(-.90, .170), (-.890, .200), (-.86, .222), (-.62, .238), (-.38, .245), (-.12, .248), (.12, .248), (.38, .248), (.62, .246), (.80, .236), (.880, .205), (.912, .165), (.927, .120)],     # a massage table
    'finn': [(-.90, .222), (-.894, .230), (-.87, .234), (-.62, .238), (-.38, .245), (-.12, .248), (.12, .248), (.38, .248), (.62, .248), (.80, .248), (.897, .245), (.921, .240), (.927, .230)],     # a buffet table
    'luna': [(-.90, .07), (-.885, .11), (-.82, .165), (-.64, .218), (-.38, .244), (-.12, .254), (.10, .254), (.32, .248), (.56, .226), (.74, .186), (.85, .140), (.905, .085), (.927, .035)],         # a silver tray
    'bo': [(-.90, .215), (-.892, .228), (-.86, .236), (-.62, .242), (-.38, .246), (-.12, .248), (.12, .248), (.38, .248), (.62, .248), (.80, .246), (.887, .240), (.918, .228), (.927, .210)],         # a baking tray
    'june': [(-.90, .236), (-.892, .245), (-.86, .248), (-.62, .246), (-.38, .244), (-.12, .240), (.12, .226), (.38, .208), (.62, .188), (.80, .172), (.885, .162), (.915, .154), (.927, .140)]}  # a xylophone
people.OUTLINE.update(OUT)
THICK = dict(kip=.022, coco=.032, finn=.020, luna=.013, bo=.012, june=.020)
PLAIN = dict(kip='rail', coco='rail', finn='rail', luna='rail', bo='rail', june='rail')      # one colour behind
BARS = [(-.775 + .1175 * i, .236 - .0062 * i) for i in range(14)]
FAR = dict(coco=[('strap', [(-.16, -.62), (-.11, -.62), (-.11, .62), (-.16, .62)]), ('strap', [(.11, -.62), (.16, -.62), (.16, .62), (.11, .62)])], finn=[('sole', [(-.15, -.7), (-.10, -.7), (.15, .7), (.10, .7)]), ('sole', [(.10, -.7), (.15, -.7), (-.10, .7), (-.15, .7)])], kip=[('trim', [(-.20, -.12), (.20, -.12), (.20, .0), (-.20, .0)])])
def board(s, look, d):
    s.bone = 'board'; s.part = 'board'; O = OUT[look]; h = THICK[look]; pt = lambda x, y, z: BC + BR @ V((x, y, z)); flat = lambda q: (min(1, max(0, .5 + q[0] / .57)), min(1, max(0, (q[1] + .905) / 1.84)))
    box = lambda key, x0, x1, y0, y1, z0, z1, r=.006: s.loft([(pt((x0 + x1) / 2, (y0 + y1) / 2, z), BR @ X * ((x1 - x0) / 2 - e), BR @ Y * max(.002, (y1 - y0) / 2 - e)) for z, e in ((z0, r), (z0 + r, 0), (z1 - r, 0), (z1, r))], key, 8, k=.32)
    ring = lambda key, x, y, z, r, w, n=22: (lambda k: s.tube(k + k[:2], w, key, 6, axis=BR @ Y, cap=0))([pt(x + r * cos(t), y, z + r * sin(t)) for t in (tau * i / n for i in range(n))])
    lump = lambda key, x, z, r, n=8, l=5, y=0: s.ball(pt(x, -h - y, z), r, key, n, l, BR)
    dome = lambda key, x, z, r, tall, n=16: s.loft([(pt(x, -h - tall * a, z), BR @ X * r * b, BR @ Z * r * b) for a, b in ((-.1, 1), (.35, .96), (.72, .72), (.94, .36), (1, 0))], key, n, cap=1)
    if d == 0:
        def tex(q, u): l = BR.transposed() @ (q - BC); return min(1, max(0, .5 + l.x / .57)), min(1, max(0, (l.z + .905) / 1.84))
        n = len(s.f); s.loft([(V((0, 0, z)), X * w, Y * h) for z, w in O], 'deck', 16, k=.42, uv=tex, fn=lambda q, i: pt(*q))
        for i in range(n, len(s.f)):      # so that no front picture shines through the back
            if sum((BR.transposed() @ (V(s.v[v]) - BC)).y for v in s.f[i]) / len(s.f[i]) > h * .3: s.key[i] = PLAIN[look]; s.uv[i] = [(.5, .5)] * len(s.f[i])
        for g in (1, -1): s.tube([pt(g * w, 0, z) for z, w in O], [.006] + [(.0095 if look != 'bo' else .012, h * (.92 if look not in ('luna', 'bo') else 1.9))] * 11 + [.006], 'rail' if look != 'finn' else 'strap', 6, axis=BR @ X)
        if look == 'kip':
            ring('metal', 0, -h - .002, .53, .150, (.022, .016), 24); ring('metal', 0, h + .002, .53, .150, (.022, .012), 20)
            for i in range(8): t = tau * i / 8 + .2; lump('metal', .150 * cos(t), .53 + .150 * sin(t), (.011, .012, .011), 6, 4, .012)
            s.tube([pt(-.175, -h, -.06), pt(-.175, -h - .040, -.06), pt(-.100, -h - .044, -.06)], [.013, .013, .010], 'metal', 7, sub=1); s.ball(pt(-.175, -h - .002, -.06), (.030, .008, .042), 'metal', 9, 5, BR)
            box('trim', -.200, .200, h - .004, h + .003, -.12, 0, .002)      # what's written behind is none of our business
            for z in (-.62, .72): box('metal', .205, .262, -h - .008, h + .008, z - .055, z + .055, .004)
        if look == 'coco':
            ring('trim', 0, -h - .004, .665, .108, (.036, .020), 22); box('flower', -.150, .150, -h - .045, -h + .004, -.70, -.52, .014); box('trim2', -.152, .152, -h - .047, -h + .004, -.635, -.605, .004)      # face hole, and the folded towel
            for g in (1, -1): s.tube([pt(g * .135, h + .020, -.62), pt(g * .135, h + .020, .62)], .016, 'strap', 6)
            for z in (-.62, 0, .62): s.tube([pt(-.135, h + .020, z), pt(.135, h + .020, z)], .013, 'strap', 6)
        if look == 'finn':      # dinner is served
            dome('trim2', -.105, .60, .115, .022, 18); s.tube([pt(-.105, -h - .035, .52), pt(-.105, -h - .046, .60), pt(-.105, -h - .035, .69)], [(.026, .018), (.042, .030), (.022, .016)], 'trim', 9, sub=2, axis=BR @ X)      # lobster
            for g in (1, -1): s.tube([pt(-.105 + g * .03, -h - .038, .66), pt(-.105 + g * .062, -h - .040, .685), pt(-.105 + g * .055, -h - .040, .725)], [.010, .020, .006], 'trim', 6, axis=BR @ X)
            for z, w in ((.10, .098), (.128, .078), (.155, .055)): s.loft([(pt(.125, -h - y, .13), BR @ X * r, BR @ Z * r) for y, r in ((0, w), (.03, w * 1.02), (.04, w * .8))] if z == .10 else [(pt(.125, -h - (z - .10) * 1.3 - y, .13), BR @ X * r, BR @ Z * r) for y, r in ((0, w), (.03, w * 1.02), (.04, w * .8))], 'flower' if z != .128 else 'trim2', 14)      # a three-storey pudding
            lump('trim', .125, .13, .018, 7, 5, .118)
            dome('fin', -.11, -.32, .110, .050, 14); [lump(k, -.11 + x, -.32 + z, .024, 7, 4, .040) for x, z, k in ((.05, .03, 'trim'), (-.04, .05, 'flower'), (-.02, -.05, 'trim'), (.03, -.04, 'band'))]      # salad
            for i, (x, z) in enumerate(((.10, -.58), (.17, -.55), (.12, -.66), (.18, -.63))): lump('strap' if i % 2 else 'band', x, z, (.036, .026, .036), 9, 5, .008)
            s.tube([pt(.15, -h, .48), pt(.15, -h - .075, .48)], [.034, .044], 'metal', 10)
            for g in (1, -1): s.tube([pt(-g * .13, h + .012, -.70), pt(g * .13, h + .012, .70)], [(.022, .012)] * 2, 'sole', 6, axis=BR @ X)
        if look == 'luna':      # nobody knows what's under it
            dome('metal', .0, .26, .195, .135, 24); s.tube([pt(0, -h - .130, .26), pt(0, -h - .165, .26)], [.012, .010], 'metal', 7); s.ball(pt(0, -h - .172, .26), .020, 'metal', 8, 5)
            box('trim2', -.13, .02, -h - .020, -h + .002, -.44, -.28, .006); box('flower', -.13, .02, -h - .026, -h - .018, -.44, -.28, .003); box('trim2', -.13, .02, -h - .046, -h - .024, -.44, -.28, .006); s.tube([pt(-.055, -h - .04, -.36), pt(-.055, -h - .115, -.36)], .004, 'fin', 5); s.ball(pt(-.055, -h - .115, -.36), .015, 'band', 7, 5)      # club sandwich
            s.loft([(pt(.125, -h - y, -.20), BR @ X * r, BR @ Z * r) for y, r in ((0, .032), (.05, .046), (.052, .038), (.030, .034))], 'trim2', 14, cap=2); ring('trim2', .180, -h - .028, -.20, .022, .007, 10)
            for g in (1, -1): k = [pt(x, 0, g * .845 + z) for x, z in ((-.10, 0), (-.085, g * .075), (.085, g * .075), (.10, 0))]
        if look == 'bo':        # one is missing, and he isn't saying anything
            for j in range(5):
                for i in range(3):
                    if (i, j) == (1, 2): continue
                    x, z = -.150 + .150 * i, -.66 + .325 * j; T = .5 * ((i + j) % 3 - 1); R_ = lambda a, b: (x + a * cos(T) - b * sin(T), z + a * sin(T) + b * cos(T))
                    P = [R_(a, b) for a, b in ((-.062, -.040), (-.040, .020), (0, .040), (.040, .020), (.062, -.040))]; s.tube([pt(a, -h - .018, b) for a, b in P], [(.010, .010), (.034, .026), (.045, .034), (.034, .026), (.010, .010)], 'strap', 7, sub=1, axis=BR @ X)
        if look == 'june':
            for i, (z, w) in enumerate(BARS): n = len(s.f); s.loft([(pt(0, -h - y, z), BR @ X * (w + e), BR @ Z * (.048 + e)) for y, e in ((0, 0), (.022, 0), (.028, -.006))], 'deck', 8, k=.35, cap=2); [s.uv.__setitem__(f, [flat(((BR.transposed() @ (V(s.v[v]) - BC)).x * .9, z)) for v in s.f[f]]) for f in range(n, len(s.f))]
            for g in (1, -1):
                for z in (BARS[0][0], BARS[-1][0]): w = BARS[0][1] if z < 0 else BARS[-1][1]; lump('metal', g * (w - .035), z, .012, 7, 4, .028)
                s.tube([pt(g * .05, -h - .040, -.42 + g * .05), pt(-g * .10, -h - .046, .30 + g * .05)], .009, 'strap', 6); s.ball(pt(-g * .10, -h - .050, .33 + g * .05), .032, 'flower' if g > 0 else 'trim', 10, 6)      # both beaters came along
            for z in (-.6, 0, .55): box('strap', -.16, .16, h - .004, h + .024, z - .03, z + .03)
    else:
        q = [O[i] for i in ((0, 2, 4, 6, 8, 10, 12) if d < 3 else (0, 3, 6, 9, 12))]; rows = []; t = max(h, .024)
        for z, w in q: rows.append([s.vert(pt(x, y, z)) for x, y in ((-w, -t), (w, -t), (w, t), (-w, t))])
        for i, (lo, hi) in enumerate(zip(rows, rows[1:])):
            for j in range(4): k = (j + 1) % 4; c = [flat((g * q[e][1], q[e][0])) for e, g in ((i, -1), (i, 1), (i + 1, 1), (i + 1, -1))]; s.face((lo[j], lo[k], hi[k], hi[j]), 'rail' if j else 'deck', c)
        for key, P in FAR.get(look, ()): s.face([s.vert(pt(x, t + .006, z)) for x, z in P][::-1], key, [(.5, .5)] * 4)
        s.face(rows[0][::-1], 'rail', [(.5, .5)] * 4); s.face(rows[-1], 'rail', [(.5, .5)] * 4)
        if d == 2:
            if look == 'luna': dome('metal', 0, .26, .195, .12, 7)
            if look == 'finn': dome('fin', -.11, -.32, .110, .05, 6); dome('flower', .125, .13, .10, .11, 6)
    s.bone = 'head'
