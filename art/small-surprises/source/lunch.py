"""Lunch Break: the factory horn with a paper bag over it, a sandwich with and without a bite, and four clips for the crowd. python lunch.py [picture size]"""
from crowd import *


# ---------------------------------------------------------------- the horn, 7 m
def horn():
    m = kit.Mesh(); n = 14; m.box((0, 0, .16), (.62, .62, .16), M('stone'), .06); m.lathe((0, 0, .30), Z, [(0, .34), (.05, .36), (.12, .20)], M('navy'), 16)
    for i in range(9): m.lathe((0, 0, .40 + i * .60), Z, [(0, .125), (.60, .125)], M('yellow' if i % 2 else 'navy'), n, cap=False)
    m.lathe((0, 0, 5.78), Z, [(0, .125), (.03, .20), (.12, .20), (.16, .12), (.34, .12)], M('navy'), n); m.box((0, -.17, 2.55), (.92, .05, .665), label('menu', 'plastic', (0, -.225, 2.55), X, Z, 1.80, 1.30, .08), .03); [m.box((x, -.10, 2.55), (.05, .06, .55), M('navy'), .02) for x in (-.06, .06)]
    [m.bolt((x, -.22, z), (0, -1, 0), .035, M('chrome')) for x in (-.80, .80) for z in (2.02, 3.08)]
    for a in range(4): d = rz(90 * a + 45) @ X; m.tube([V((0, 0, .95)) + d * .10, V((0, 0, .28)) + d * .50], .045, M('navy'), 6)
    m.tube([(0, .13, .5), (0, .16, 1.8), (.10, .14, 3.5), (0, .15, 5.7)], .030, M('black'), 5)      # its cable
    # the horn itself turns up a little. Its bell has a mouth like a fish
    h = kit.Mesh(); d = rx(-14) @ V((0, -1, 0)); c = V((0, .25, 6.28)); h.lathe(c, d, [(-.72, .08), (-.70, .30), (-.62, .34), (-.24, .34), (-.16, .28), (-.10, .20), (.10, .22), (.40, .30), (.70, .43), (.95, .60), (1.16, .82), (1.28, .97), (1.33, 1.0), (1.35, .95), (1.20, .76), (.98, .52), (.75, .36)], M('red'), 28, cap=False); h.lathe(c, d, [(.88, .44), (.89, .02)], M('ink'), 18, cap=False); h.lathe(c, d, [(-.54, .355), (-.46, .355)], M('gold'), 18)
    for s in (-1, 1): h.box((s * .19, .25, 6.12), (.04, .16, .24), M('navy'), .02)
    return m, h
def bag():
    """A big brown bag pulled over the bell, with a rubber band. Somebody wanted to eat in peace."""
    m = kit.Mesh(); d = rx(-14) @ V((0, -1, 0)); u = V((1, 0, 0)); v = d.cross(u); c = V((0, .25, 6.28)); r = random.Random(4); rows = []; n = 28
    for i, (a, w) in enumerate(((.80, .74), (.92, .68), (.99, .665), (1.06, .74), (1.16, .92), (1.30, 1.06), (1.52, 1.10), (1.84, 1.08), (2.12, 1.02), (2.20, .94))): rows.append((a, w, .055 * (i not in (2,)) * (1.6 if i < 2 else 1)))
    idx = []; lab = label('horn', 'paper', c + d * 2.24, u, v, 1.62, 1.62, .16)
    for i, (a, w, k) in enumerate(rows):
        e = .62 if i > 4 else .9; ring = []
        for j in range(n): t = tau * (j + .5) / n; x, y = copysign_(cos(t), e), copysign_(sin(t), e); g = 1 + k * sin(7 * t + i * 1.3) + r.uniform(-.018, .018); m.v.append(c + d * (a + .05 * sin(5 * t) * (i == 0)) + u * x * w * g + v * y * w * g * .92); ring.append(len(m.v) - 1)
        idx.append(ring)
    for i, (a, b) in enumerate(zip(idx, idx[1:])): [m.face((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]), M('paper')) for j in range(n)]
    m.v.append(c + d * 2.17); [m.face((idx[-1][j], idx[-1][(j + 1) % n], len(m.v) - 1), lab) for j in range(n)]
    q = sum(((m.v[m.f[0][1]] - m.v[m.f[0][0]]).cross(m.v[m.f[0][2]] - m.v[m.f[0][0]]),), V((0, 0, 0)))
    if q.dot(m.v[m.f[0][0]] - (c + d * rows[0][0])) < 0: m.f = [f[::-1] for f in m.f]
    m.tube([c + d * .99 + (u * cos(a) + v * sin(a) * .95) * .69 for a in np.linspace(0, tau, 21)[:-1]], .035, M('red'), 7, closed=True); return m
def copysign_(x, e): return (1 if x >= 0 else -1) * abs(x) ** e


def flap(i):
    a = tau * i / 60; return {'bag': dict(s=(1 + .012 * sin(a), 1, 1 + .012 * sin(a + 1)), r=(1.2 * sin(a), 0, 1.6 * sin(2 * a))), 'horn': {}}
def blow(i):
    """Three blasts, on frames 13, 37 and 61. The bag blows up like a balloon and hangs on."""
    q = {}; k = sum(K(i, (t - 3, 0), (t, 1), (t + 13, .8), (t + 20, 0)) for t in (12, 36, 60)); pre = K(i, (0, 0), (8, 1), (12, 0)); j = .018 * k * sin(i * 2.6); q['horn'] = dict(s=(1 + .10 * k - .06 * pre, 1 + .05 * k + .05 * pre, 1 + .10 * k - .06 * pre), t=(j, 0, -j * .5), r=(-3 * k + 4 * pre, 0, 40 * j))
    q['bag'] = dict(s=(1 + .30 * k - .10 * pre, 1 + .16 * k - .12 * pre, 1 + .30 * k - .10 * pre), t=(j * 1.5, -.06 * k, 0), r=(-4 * k + 3 * pre, 160 * j, 90 * j)); f = flap(0); z = K(i, (0, 0), (4, 1), (84, 1), (90, 0)); return {n: dict(s=tuple(1 + (a - 1) * z for a in q[n]['s']), t=tuple(a * z for a in q[n]['t']), r=tuple(a * z + b * (1 - z) for a, b in zip(q[n]['r'], f[n].get('r', (0, 0, 0))))) for n in q}


# ---------------------------------------------------------------- the sandwich, in the right fist of the resting body
AT = V((-.455, -.455, 1.385)); SIDE = .47
def sandwich(bite):
    """A triangle with everything. One corner points at his mouth."""
    m = kit.Mesh(); H = SIDE * .866
    def tri(k, z, t, mat, wave=0, seed=0, n=8):
        r = random.Random(seed); P = [V((0, H * .62, 0)), V((-SIDE / 2, -H * .38, 0)), V((SIDE / 2, -H * .38, 0))]; ring = []
        for a in range(3):
            p, q = P[a] * k, P[(a + 1) % 3] * k
            for i in range(n):
                u = (i + .5) / n; e = p.lerp(q, .06 + .88 * u)
                if bite:
                    for bx, by, br in ((0, H * .60, .155), (-.10, H * .40, .085), (.10, H * .43, .085)):
                        d = V((e.x - bx, e.y - by, 0))
                        if d.length < br: e = V((bx, by, 0)) + d.normalized() * br if d.length > 1e-4 else e
                ring.append(e * (1 + wave * r.uniform(-1, 1)))
        lo, hi = [], []
        for e in ring: w = wave * .09 * r.uniform(-1, 1); m.v += [AT + e + Z * (z - t + w), AT + e + Z * (z + t + w)]; lo.append(len(m.v) - 2); hi.append(len(m.v) - 1)
        L = len(ring); m.v += [AT + Z * (z - t) - Y * .06, AT + Z * (z + t) - Y * .06]; a, b = len(m.v) - 2, len(m.v) - 1
        for i in range(L): j = (i + 1) % L; m.face((lo[j], lo[i], hi[i], hi[j]), mat, True); m.face((lo[i], lo[j], a), mat); m.face((hi[j], hi[i], b), mat)
    tri(1.0, -.085, .024, M('bread')); tri(1.03, -.088, .015, M('crust')); tri(1.12, -.050, .010, M('salad'), .10, 1); tri(1.0, -.025, .014, M('tomato'), .02, 2); tri(1.05, .000, .010, M('cheese'), .04, 3); tri(1.02, .026, .015, M('ham'), .06, 4); tri(1.14, .050, .010, M('salad'), .10, 5); tri(1.0, .085, .024, M('bread')); tri(1.03, .088, .015, M('crust'))
    m.tube([AT + V((.02, -.07, .08)), AT + V((.02, -.07, .24))], .010, M('wood'), 5); m.ball(AT + V((.02, -.07, .235)), .036, M('green'), 8, 5); m.ball(AT + V((.02, -.105, .235)), .014, M('red'), 6, 3)
    # the paper he unwrapped, around the back half
    r = random.Random(9); rows = []
    for k, z in ((.50, -.128), (1.02, -.122), (1.12, -.06), (1.16, -.01)): rows.append([AT + V((x * k * SIDE * .54, (-H * .40 + y) * k, z + r.uniform(-.02, .02))) for x, y in ((-.84, .16), (-1.0, .02), (-.5, -.02), (0, .02), (.5, -.02), (1.0, .02), (.84, .16))])
    m.sheet(rows, M('white'), .008); return m


# ---------------------------------------------------------------- the clips
HAND0, MOUTH = V((-.469, -.351, 1.126)), V((0, -.40, 1.40)); TIP = AT + V((0, SIDE * .866 * .55, 0)) - HAND0
def seat(arm, near, chew=0, look=(0, 0), both=0, kick=0, lean=0, drop=0, legs=1, off=(0, 0, 0)):
    """Sitting on the sand. near: 1 has the sandwich in his mouth, 0 on his lap. drop lifts him off the ground."""
    b = (-6 + lean, 0, 0); pose(arm, b, (0, .12, -.52), (4, 0, 0), (6 + 4 * near, 0, 2 * chew), (4 - 10 * near + 5 * chew + look[0], 0, look[1] * (1 - near)), th=((-.52, -.86, .10 + .10 * kick), (.52, -.86, .10 - .10 * kick)), ca=((.20, -.84, -.44 + .55 * max(0, kick)), (-.20, -.84, -.44 + .55 * max(0, -kick))), foot=((-22 + 14 * kick, 0, -16), (-22 - 14 * kick, 0, 16)))
    up = ground(arm, .015 + drop); mouth = arm.pose.bones['head'].matrix @ arm.pose.bones['head'].bone.matrix_local.inverted() @ MOUTH; lap = V((-.20, -.50, .74 + up * 0)); lap.z = where(arm, 'chest').z + .02; wrist = lap.lerp(mouth - TIP + V((0, -.02, 0)), near) + V(off); reach(arm, 'R', wrist, (-1, .2, -.6)); turn_hand(arm, 'R', (6 * chew + 10 * (1 - near), 0, -14 * (1 - near)))
    knee = where(arm, 'calf.L') + V((-.02, -.02, .13)); other = wrist + V((.36, .05, .02)); reach(arm, 'L', knee.lerp(other, both), (1, .3, -.5)); turn_hand(arm, 'L', (lerp_(60, 10, both), lerp_(0, -20, both), lerp_(0, 40, both))); return snapshot(arm)
def lerp_(a, b, t): return a + (b - a) * t
def clips(arm):
    stand = idle(arm)
    def chew(i):      # bites on frame 11, then chews with full cheeks and looks around
        near = K(i, (0, .25), (9, 1), (15, 1), (26, 0), (48, 0), (60, .25)); tug = 1.0 * (K(i, (10, 0), (12, 1), (15, 0))); c = sin(tau * i / 7.5) * K(i, (16, 0), (22, 1), (50, 1), (60, 0)); return seat(arm, near, .75 * c + 1.4 * tug, (K(i, (18, 0), (28, -4), (50, 0)), K(i, (18, 0), (27, 26), (37, 26), (46, -22), (52, -22), (60, 0))), kick=.25 * sin(tau * i / 30))
    def fast(i):      # both hands, no breathing, feet drumming. Someone hit him, so now it's a race
        a = tau * i / 6; return seat(arm, .93 + .07 * sin(a), 1.3 * sin(a), both=1, kick=.9 * sin(tau * i / 8), lean=4 + 2 * sin(a))
    c0 = chew(0)
    def sit(i):       # hop, thump on frame 13, reaches behind him, and there it is on frame 21
        if i <= 4: pose(arm, (6, 0, 0), (0, 0, 0)); return mixed(stand, crouch(arm), K(i, (0, 0), (4, 1)))
        if i < 13:
            air = K(i, (4, 0), (8, 1), (13, 0), soft=True); a = seat(arm, 0, kick=0, drop=.26 * air + K(i, (4, .45), (13, 0))); return mixed(crouch(arm), a, K(i, (4, 0), (10, 1)))
        z = i - 13; b = .07 * abs(sin(z * .62)) * exp(-z * .22); back = K(i, (13, 0), (19, 1), (21, 1), (29, 0)); s = seat(arm, K(i, (24, 0), (36, .25)), .8 * sin(z * 1.1) * exp(-z * .15), (K(i, (13, 6), (22, 0)), K(i, (13, 0), (19, -30), (23, -30), (31, 0))), kick=.5 * sin(z * .9) * exp(-z * .12), drop=b, off=(-.16 * back, .62 * back, -.05 * back)); return s if i < 36 else c0
    def getup(i):     # the rest goes in at once, by frame 9, then he hops up
        if i <= 14: return mixed(c0, seat(arm, K(i, (0, .25), (6, 1), (9, 1), (13, .3)), 1.2 * sin(i * 1.6) * (i > 6), both=K(i, (0, 0), (5, 1), (10, 1), (14, .4)), lean=K(i, (8, 0), (14, 10))), K(i, (0, 0), (3, 1)))
        if i <= 20: return mixed(seat(arm, .3, 0, both=.4, lean=10), crouch(arm), K(i, (14, 0), (20, 1)))
        hop = crouch(arm) if i <= 22 else None; k = K(i, (22, 0), (28, 1)); s = mixed(crouch(arm), stand, k); s['pelvis'] = (s['pelvis'][0] + arm.pose.bones['pelvis'].bone.matrix_local.to_3x3().transposed() @ V((0, 0, .16 * sin(pi * min(1, max(0, (i - 22) / 9))))), *s['pelvis'][1:]); return s if i < 34 else stand
    clip(arm, 'Lunch_Sit', 36, sit); clip(arm, 'Lunch_Chew', 60, chew, True); clip(arm, 'Lunch_ChewFast', 24, fast, True); clip(arm, 'Lunch_GetUp', 34, getup)
_cr = {}
def crouch(arm):
    if 'c' not in _cr: pose(arm, (14, 0, 0), (0, .10, -.24), (10, 0, 0), (6, 0, 0), (-18, 0, 0), ua=((-.55, .55, -.62), (.55, .55, -.62)), fa=((-.35, -.1, -.92), (.35, -.1, -.92))); step(arm, 'R', (-.20, .02, .117), (-.4, -1, .1), (0, 0, -12)); step(arm, 'L', (.20, .02, .117), (.4, -1, .1), (0, 0, 12)); _cr['c'] = snapshot(arm)
    return _cr['c']


if __name__ == '__main__':
    px = next((int(a) for a in sys.argv[1:] if a.isdigit()), 2048); start(); arm = surfer_rig(); clips(arm); done(arm); post, h = horn()
    pack('lunch-break', [Piece('LunchHorn', {'post': (built(post), (0, 0, 0)), 'horn': (built(h), (0, .25, 6.10)), 'bag': (built(bag()), tuple(V((0, .25, 6.28)) + rx(-14) @ V((0, -.99, 0))))}, [('Horn_Idle', 60, flap, True), ('Horn_Blow', 90, blow, False)], (1500, 480), [block((0, 0, 1.5), (.35, .35, 1.5))]),
                         Piece('Sandwich', {'hand.R': (built(sandwich(0)), (0, 0, 0))}, (), (420, 130), rig=arm), Piece('SandwichBite', {'hand.R': (built(sandwich(1)), (0, 0, 0))}, (), (420, 130), rig=arm)], px)
