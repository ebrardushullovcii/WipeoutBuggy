"""Everything that exists only because these two coach together. Runs inside build.py with the coaches' own kit. Metres. X- is her side, X+ is his."""
from mathutils.bvhtree import BVHTree

B, H = towers.BIG, towers.HIS_HEAD; TORSO = P['GB_Torso']; hull_of = lambda o: BVHTree.FromPolygons([v.co + V(o['pivot']) for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
skin = hull_of(TORSO); front = lambda x, z, d=1: skin.ray_cast(V((x, -14 * d, z)), Y * d)[0]


def lay(i0, d=1, off=0.):
    """bends flat letters onto the jacket. d = -1: onto the back"""
    for i in range(i0, len(G.vs)): p = G.vs[i]; q = front(p.x, p.z, d); G.vs[i] = V((p.x, (q.y if q else p.y) + p.y - off * d, p.z))


def letters(text, x, z, size, m, d=1, wide=None):
    i0 = len(G.vs); w = words(text, size, .16, m); k = min(1, wide / w) if wide else 1
    for i in range(i0, len(G.vs)): p = G.vs[i]; G.vs[i] = V((x + p.x * k * d, p.y * d, z + p.z * k))
    lay(i0, d)


# ---------------------------------------------------------------- one jacket for two: the zip, and what is written on it
zip_ = [front(0, z) for z in [14.4 + .40 * j for j in range(8)]]; zip_ = [p for p in zip_ if p]; pipe([p + F * .02 for p in zip_], .17, 'navy', 8, flat=.6)
for a, b in zip(zip_, zip_[1:]):
    for q in (.2, .5, .8): box(a.lerp(b, q) + F * .12, (.24, .08, .07), 'steel', .015)
pipe([front(0, z, -1) + Y * .02 for z in [12.8 + .45 * j for j in range(10)] if front(0, z, -1)], .10, 'navy', 7)
letters('BAD', -3.0, 15.75, 1.25, 'cream', wide=2.3); letters('GOOD', 3.1, 15.75, 1.25, 'cream', wide=2.5)
letters('GOOD', 2.45, 16.35, 1.35, 'cream', -1, 3.6); letters('COACH', 2.45, 15.15, 1.1, 'orange', -1, 3.0); letters('BAD', -2.45, 16.35, 1.35, 'cream', -1, 3.3); letters('COACH', -2.45, 15.15, 1.1, 'orange', -1, 3.0)
done('GB_Print', V(TORSO['pivot']), 'GB_Torso')
# one whistle on two strings
W = V((0, -2.75, 17.85))
for s, x, z in ((1, 3.35, 17.45), (-1, -3.25, 18.4)): pipe(catmull([V((x - s * .9, -1.15, z)), V((x * .42, -2.3, (z + 17.9) / 2 - .05)), W + Z * .30], 5), .075, 'orange', 7)
i0 = len(G.vs); lat(V((-.32, 0, 0)), X, [(0, .46), (.08, .55), (.56, .55), (.64, .46)], 'red', 20); box(V((0, -.50, .30)), (.46, .95, .38), 'red', .05); box(V((0, -.30, .50)), (.30, .22, .04), 'rub', .01); ring(V((0, .1, .62)), X, .14, .045, 'steel', 12, 5); moved(Matrix.Translation(W - Z * .35), i0); done('GB_Whistle', W + Z * .3, 'GB_Torso')

# ---------------------------------------------------------------- the arms. Hers and his are the same arm in another sleeve
ARM = 1.28; SHOULDER = V((5.02, .12, 16.1)); POSE, SETS_ = {}, {}
for pre, s, hand_at, pole, shapes, alias, sleeve in (('KK_', -1, (-6.75, -2.9, 12.75), (-12.5, 1.5, 13.5), ('fist', 'point', 'open'), dict(handwood='fur', white='cream', gold='orange'), 'limecloth'), ('MV_', 1, (8.7, -4.3, 15.6), (9.5, 2.0, 9.5), ('thumb', 'point', 'fist'), {}, 'bluecloth')):
    k = towers.kit(my_tiles, P, alias); k.MATS[:] = MATS; k.start(); f = towers.figure(k); S = mx(SHOULDER, s); f['G'].XF = Matrix.Translation(S) @ Matrix.Scale(ARM, 4) @ Matrix.Translation(-S); small = lambda p: S + (V(p) - S) / ARM
    f['arm'](pre, s, S, small(hand_at), small(pole), sleeve, 'orange', palm=(-s * .3, -.4, -1), shapes=shapes, parent='GB_Torso'); f['G'].XF = None
    a, e, h, p = f['POSE'][pre + ('L' if s > 0 else 'R')]; POSE[pre] = (a, a + (e - a) * ARM, a + (h - a) * ARM, V(pole)); SETS_[pre] = shapes
UP, LOW = f['UP'] * ARM, f['LOW'] * ARM

# ---------------------------------------------------------------- one sweatband around both heads
HER, HIS = V((towers.HER_NECK.x * B, .31, 0)), V((towers.HIS_NECK.x, -.09, 0)); BZ, BT = 23.75, 1.30; R1 = 2.09; R2, D2 = 3.12, 2.10
pts = [HER + polar(tau * i / 60, R1) for i in range(60)] + [HIS + V((sx * (R2 - .75), sy * (D2 - .75), 0)) + polar(tau * i / 40, .75) for sx in (1, -1) for sy in (1, -1) for i in range(40)]
def around_both(q):
    """convex outline, anticlockwise"""
    q = sorted({(round(p.x, 4), round(p.y, 4)) for p in q}); cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); out = []
    for seq in (q, q[::-1]):
        h = []
        for p in seq:
            while len(h) > 1 and cross(h[-2], h[-1], p) <= 0: h.pop()
            h.append(p)
        out += h[:-1]
    return [V((*p, 0)) for p in out]
line_ = around_both(pts); L_ = [0]
for a, b in zip(line_, line_[1:] + line_[:1]): L_.append(L_[-1] + (b - a).length)
NB = 84; path = []
for i in range(NB):
    t = L_[-1] * i / NB; j = max(k for k in range(len(line_)) if L_[k] <= t); path.append(line_[j].lerp(line_[(j + 1) % len(line_)], (t - L_[j]) / (L_[j + 1] - L_[j] or 1)))
for _ in range(4): path = [path[i - 1] * .25 + path[i] * .5 + path[(i + 1) % NB] * .25 for i in range(NB)]
out_ = [(path[(i + 1) % NB] - path[i - 1]).normalized().cross(Z) for i in range(NB)]; prof = [(-.44, -.10), (-.50, .10), (-.44, .30), (-.29, .36), (-.26, .30), (.26, .30), (.29, .36), (.44, .30), (.50, .10), (.44, -.10)]
join([[p + o * w + Z * (BZ + h * BT) for p, o in zip(path, out_)] for h, w in prof], 'towel', NB, True, False, True, colors=lambda i, j: ('lime' if path[i].x < 0 else 'blue') if j == 4 else 'towel', rep=8)
i0 = len(G.vs); w = words('TEAM', 1.05, .16, 'navy'); face_y = lambda x: min(p.y - .30 for p in path if abs(p.x - x) < .6)
for i in range(i0, len(G.vs)): p = G.vs[i]; G.vs[i] = V((p.x * .78 + .15, p.y + face_y(p.x), BZ + p.z * .74))
for n, d in (('KK_Brow_R', -.35), ('KK_Brow_L', -.80), ('MV_Brow_R', -.70), ('MV_Brow_L', -.46)): P[n].location += V((0, d, -.12 if n[:2] == 'MV' else 0))      # all four brows go over the band, also when the heads turn
BAND = V(((HER.x + HIS.x) / 2, 0, BZ)); done('GB_Band', BAND, 'GB_Torso'); band_at = (V((HER.x, 0, BZ)), V((HIS.x, 0, BZ)))

# ---------------------------------------------------------------- score cards, one set of five for each of them. Her own numbers
CARDS = (6, 7, 8, 9, 10); CARD = 3.1; UP_ = 1.0; SHOW = {'KK_': 6, 'MV_': 10}; kk = ki; kk['P'].update(P)
for pre, s, m_ in (('KK_', -1, 'limecloth'), ('MV_', 1, 'bluecloth')):
    c = V((s * 8.6, -3.0, 20.4)); rod(c - Z * .75, c + Z * 1.1, .14, 'wood', 10); box(c + Z * (UP_ + CARD / 2), (CARD + .28, .20, CARD + .28), 'navy', .05); done(pre + 'Card', c, 'GB_Torso')['shown'] = False
    for v in CARDS:
        for d in (F, Y): kk['sticker'](c + Z * (UP_ + CARD / 2) + d * .115, d, CARD, CARD, kk['digits'], sub=kk['CELL'](v))
        kk['P'][pre + 'Card'] = P[pre + 'Card']; P[pre + 'Card_%02d' % v] = kk['done'](pre + 'Card_%02d' % v, c, pre + 'Card'); P[pre + 'Card_%02d' % v]['shown'] = v == SHOW[pre]

# ---------------------------------------------------------------- the kid does the sums on a board that flips over
K0 = V(P['KK_Kid']['pivot']); BD = V((0, -5.53, 12.52)); [rod(BD + X * q * 1.9, BD + X * q * 2.35, .13, 'wood', 10) for q in (-1, 1)]; box(BD, (3.95, .22, 2.30), 'navy', .05)
sticker(BD + F * .125, F, 3.85, 2.18, 'again'); sticker(BD + Y * .125, Y, 3.85, 2.18, 'sixteen', up=-Z)
for x in (-2.35, 2.35): ball(BD + X * x, .22, 'orange', 10, 7)
done('GB_Board', BD, 'KK_Kid')
T0 = V((2.05, -5.55, 12.9)); rod(T0 - Z * .5, T0 + V((.35, -.1, 3.1)), .09, 'wood', 8); rows = []
for j in range(9):
    t = j / 8; rows.append([T0 + V((.35 * (1 - q * .45) + 2.1 * t, -.10 + .22 * sin(t * 7 + q) * t, 3.05 - 1.75 * q - .35 * t * t + .06 * sin(t * 9))) for q in (0, .25, .5, .75, 1)])
grid(rows, 'towel'); grid([[p + Y * .05 for p in r] for r in rows], 'towel', flip=True); done('GB_Towel', T0, 'KK_Kid')['shown'] = False

# ---------------------------------------------------------------- what stands around: the plan, and what coaching like this leads to
def turned(at, a, i0=0): moved(Matrix.Translation(at) @ Matrix.Rotation(radians(a), 4, 'Z'), i0)
PL = V((-11.6, -3.3, 0)); wb, hb = 5.6, 3.15; zb = 3.35
for s in (1, -1): rod((s * 2.35, .25, .12), (s * 2.35, .25, 5.3), .15, 'wood', 10); box((s * 2.35, .25, .12), (.45, 2.3, .24), 'wood', .04); [ball((s * 2.35, .25 + q, .02), (.13, .22, .22), 'rub', 10, 6) for q in (.95, -.95)]
box((0, 0, zb), (wb + .4, .22, hb + .4), 'wood', .06); sticker(V((0, -.13, zb)), F, wb, hb, 'plan'); sticker(V((0, .13, zb)), Y, wb, hb, 'chalkboard'); box((0, -.28, zb - hb / 2 - .16), (wb * .8, .5, .10), 'wood', .03)
for i, m_ in enumerate(('lime', 'blue', 'yellow')): rod((-1.2 + i * .6, -.36, zb - hb / 2 - .04), (-.85 + i * .6, -.32, zb - hb / 2 - .04), .07, m_, 8)
turned(PL, 10); done('GB_Plan', PL, 'GB_Base')
BN = V((13.0, -4.2, 0)); box((0, 0, 1.55), (5.2, 1.7, .22), 'wood', .05)
for s in (1, -1): box((s * 2.1, 0, .72), (.24, 1.5, 1.45), 'navy', .04)
for s, m_, sign in ((-1, 'lime', 'tears'), (1, 'blue', 'happy')):
    c = V((s * 1.28, .05, 1.66)); lat(c, Z, [(0, .92), (.08, 1.0), (1.75, 1.06), (1.85, 1.10), (2.02, 1.10)], m_, 26); lat(c + Z * 2.0, Z, [(0, 1.14), (.22, 1.14), (.34, 1.02), (.38, .5)], 'white', 26); ring(c + Z * 2.42, X, .30, .07, 'white', 14, 6)
    box(c + V((0, -1.06, 1.12)), (1.75, .12, 1.02), 'navy', .03); sticker(c + V((0, -1.13, 1.12)), F, 1.66, .935, sign)
    rod(c + V((0, -.9, .32)), c + V((0, -1.38, .32)), .11, 'white', 10); rod(c + V((0, -1.30, .42)), c + V((0, -1.30, .12)), .09, 'white', 9); box(c + V((0, -1.30, .50)), (.12, .30, .08), 'red', .02)
    lat(V((s * 1.28, -1.25, 0)), Z, [(.02, .95), (.05, .9), (.06, .05)], 'water', 18)                     # there is always a puddle
    ball(c + V((0, -1.30, -.25)), (.10, .10, .15), 'water', 9, 7)
for j in range(5): lat(V((0, -.25, 1.68 + .13 * j)), Z, [(0, .16), (.30, .21), (.30, .19)], 'white', 12, False)
turned(BN, -12); done('GB_Bench', BN, 'GB_Base')
for x, y, a in ((-8.95, -5.6, 0), (-14.4, -5.3, 20), (9.7, -6.0, 40), (15.6, -6.1, 10)):
    i0 = len(G.vs); box((0, 0, .06), (1.2, 1.2, .12), 'orange', .03, radius=.15); lat(V((0, 0, .1)), Z, [(0, .45), (.42, .34), (.42, .345), (.78, .25), (.78, .24), (1.25, .10), (1.30, .02)], 'orange', 16, colors=lambda i, j: 'white' if j == 2 else 'orange'); turned(V((x, y, 0)), a, i0)
done('GB_Cones', V((0, -5.5, 0)), 'GB_Base')

# ---------------------------------------------------------------- for the road: two orders, and what they lead to
def arrow(name, s, m_, text):
    """s: the way it points. The middle of the crowd is the origin"""
    x0, x1, x2 = 1.9, 4.6, 10.4; q = [(x0, 0), (x1, -2.6), (x1, -1.45), (x2, -1.45), (x2, 1.45), (x1, 1.45), (x1, 2.6)]; q = [(-s * x, y) for x, y in q]; q = q if s < 0 else q[::-1]; grow = lambda k: [(x + (-s) * k * (1 if x * -s > 6.5 else -1.35 if abs(x) < 3 else 0), y + k * copysign(1, y) * (abs(y) > .1)) for x, y in q]
    slab(V((0, 0, .10)), X, Y, Z, grow(.28), .20, 'cream', .03); slab(V((0, 0, .26)), X, Y, Z, q, .22, m_, .04); i0 = len(G.vs); w = words(text, 1.7, .14, 'navy', printed=True)
    for i in range(i0, len(G.vs)): p = G.vs[i]; G.vs[i] = V((-s * 6.75 + p.x * min(1, 5.2 / w), p.z, .40 - p.y))
    done(name, O, None)
arrow('GB_Arrow_Left', -1, 'lime', 'LEFT!'); arrow('GB_Arrow_Right', 1, 'blue', 'RIGHT!')
burst = lambda R, r, n, wob=.14: [((R if i % 2 == 0 else r) * (1 + wob * sin(i * 2.7)) * 1.35 * sin(pi * i / n), (R if i % 2 == 0 else r) * (1 + wob * sin(i * 2.7)) * cos(pi * i / n)) for i in range(2 * n)][::-1]; c = V((0, 0, 4.4))
slab(c + Y * .22, X, Z, F, burst(3.3, 2.15, 11), .20, 'coral', .03)
for back in (False, True):                                   # the road goes past on both sides, so everybody can read it
    slab(c + Y * (.44 if back else 0), X, Z, F, burst(2.85, 1.85, 11), .24, 'yellow', .03); i0 = len(G.vs); words('BONK!', 1.75, .34, 'coral'); words('BONK!', 1.75, .20, 'white'); n_ = (len(G.vs) - i0) // 2
    for i in range(i0, len(G.vs)): p = G.vs[i]; G.vs[i] = c + Matrix.Rotation(radians(-6), 3, 'Y') @ V((p.x + (.10 if i < i0 + n_ else 0), p.y - (.18 if i < i0 + n_ else .36), p.z - (.10 if i < i0 + n_ else 0)))
    if back: moved(Matrix.Translation(c + Y * .22) @ Matrix.Rotation(pi, 4, 'Z') @ Matrix.Translation(-c - Y * .22), i0)
for s in (1, -1):
    for y, h in ((0, 5.9), (0, 3.2)): q = V((s * 5.2, .1, h)); slab(q, X, Z, F, starpoly(.62, .28), .22, 'lime' if s > 0 else 'blue', .04)
done('GB_Bonk', V((0, 0, 4.4)), None)

# ---------------------------------------------------------------- collision, all convex
def block(name, sides, z0, z1, top=None):
    """an upright block. sides: its corners from above, anticlockwise. top: other corners at the top"""
    i = len(G.vs); n = len(sides); G.vs.extend([V((x, y, z)) for z, q in ((z0, sides), (z1, top or sides)) for x, y in q]); face([i + k for k in range(n)][::-1], 'steel', smooth=False); face([i + n + k for k in range(n)], 'steel', smooth=False)
    for k in range(n): q = (k + 1) % n; face([i + k, i + q, i + n + q, i + n + k], 'steel', [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    done('GB_Col_' + name, O, 'GB_Base')['collision'] = 'convex'


rect_ = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; spin = lambda c, a, q: [(c.x + x * cos(radians(a)) - y * sin(radians(a)), c.y + x * sin(radians(a)) + y * cos(radians(a))) for x, y in q]
block('Body', rect_(-3.0, 3.0, -3.8, 2.4), 10.8, 17.6, rect_(-6.2, 6.2, -2.4, 2.0)); block('Heads', rect_(-6.0, 7.2, -3.2, 2.6), 17.6, 25.6); block('Plan', spin(PL, 10, rect_(-3, 3, -.5, .6)), 0, 5.2); block('Bench', spin(BN, -12, rect_(-2.6, 2.6, -1.4, 1.2)), 0, 4.2)
