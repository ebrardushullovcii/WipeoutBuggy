"""The twins' own clips, 30 fps. Each function gives the pose of the left one, the right one and how the edge of the shirt moves on top of that. Needs rig.py.
Turns are in degrees: first number nods forward, second leans towards +X, third turns towards +X. So the left one looks away with a plus, the right one with a minus."""
A2 = lambda r, l: (r, l)            # right limb, left limb


def nudge(D, at=(0, 0, 0), r=(0, 0, 0), about=(0, 0, 0)): M = Matrix.Translation(V(at) + V(about)) @ E3(*r).to_4x4() @ Matrix.Translation(-V(about)); return {n: M @ m for n, m in D.items()}
def bend(D, n, r):
    """Turn one bone, and what hangs on it, around its own joint."""
    h = D[n] @ BONES[n]['h']; M = Matrix.Translation(h) @ E3(*r).to_4x4() @ Matrix.Translation(-h); down = {n}
    for q in ORDER:
        if BONES[q]['up'] in down: down.add(q)
    return {q: M @ m if q in down else m for q, m in D.items()}


def tilt(D, n, axis, a):
    """Turn one bone, and what hangs on it, around any line through its joint."""
    h = D[n] @ BONES[n]['h']; M = Matrix.Translation(h) @ Matrix.Rotation(radians(a), 4, axis) @ Matrix.Translation(-h); down = {n}
    for q in ORDER:
        if BONES[q]['up'] in down: down.add(q)
    return {q: M @ m if q in down else m for q, m in D.items()}


def blend(A, B, t):
    """From one pose to another, bone by bone."""
    if t <= 0: return A
    if t >= 1: return B
    a, b = basis(A), basis(B); D = {}
    for n in ORDER:
        p, q, _ = a[n]; r, s, _ = b[n]; s = -s if q.dot(s) < 0 else s; m = BONES[n]['M']; P = D[BONES[n]['up']] if BONES[n]['up'] else I4; D[n] = P @ m @ Matrix.Translation(p.lerp(r, t)) @ q.slerp(s, t).to_matrix().to_4x4() @ m.inverted()
    return D


def keyed(t, *K):
    def mx(a, b, u): return tuple(mx(x, y, u) for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * u
    if t <= K[0][0]: return K[0][1]
    for (a, p), (b, q) in zip(K, K[1:]):
        if t <= b: u = smoothstep(a, b, t); return {k: mx(p[k], q[k], u) for k in p}
    return K[-1][1]


def at_frame(name, f):
    """A crowd clip at any moment, also between two frames. It has to be a loop."""
    C = crowd_clip(name); n = len(C) - 1; f = (f - 1) % n; i = int(f); return C[i] if f - i < 1e-4 else blend(C[i], C[(i + 1) % n], f - i)


def tight(D, top=34, k=.30):
    """A shirt for two is a tight skirt: no knee comes up high. Lower knees also keep the cloth from folding up. The feet stay as high as they were, up to a hand above the ground."""
    side = D['pelvis'].to_3x3() @ V((1, 0, 0)); side.z = 0; side.normalize(); fwd = Z.cross(side); fwd = -fwd if fwd.dot(D['pelvis'].to_3x3() @ V((0, -1, 0))) < 0 else fwd; turn = lambda D, n, a: tilt(D, n, side, a)
    for s in 'LR':
        th, ca = BONES['thigh.' + s], BONES['calf.' + s]; v = D['thigh.' + s] @ th['t'] - D['thigh.' + s] @ th['h']; a = degrees(atan2(v.dot(fwd), -v.z)); over = a - top
        if over <= 0: continue
        foot, sole = BONES['foot.' + s], D['foot.' + s]; high = min((D['calf.' + s] @ ca['t']).z, .20); ups = [tilt(D, 'thigh.' + s, side, q) for q in (over * (1 - k), -over * (1 - k))]; D = min(ups, key=lambda d: (d['thigh.' + s] @ th['t']).dot(fwd)) if a <= 90 else min(ups, key=lambda d: (d['thigh.' + s] @ th['t']).z)
        back = [d for q in range(0, 100, 3) for d in [tilt(D, 'calf.' + s, side, q)] if (d['calf.' + s] @ ca['t']).z >= high]; away = [d for q in range(0, 100, 3) for d in [tilt(D, 'calf.' + s, side, -q)] if (d['calf.' + s] @ ca['t']).z >= high]
        both = [d[0] for d in (back, away) if d]; D = min(both, key=lambda d: (d['calf.' + s] @ ca['t']).dot(fwd)) if both else D
        D['foot.' + s] = Matrix.Translation(D['foot.' + s] @ foot['h'] - sole @ foot['h']) @ sole       # the sole stays as flat as it was
    return D


BOARD_ARM = dict(ua=(.50, -.30, -.80), fa=(.18, -.92, .20))
STAND = dict(body=(0, 0, 0), at=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), ua=A2((-.45, -.05, -.88), BOARD_ARM['ua']), fa=A2((-.20, -.45, -.85), BOARD_ARM['fa']), th=A2((-.20, -.08, -.97), (.20, -.08, -.97)), ca=A2((-.06, .10, -.99), (.06, .10, -.99)), foot=((0, 0, -14), (0, 0, 14)))
def S_(**k): return dict(STAND, **k)
TIP = {1: 1, -1: -1}


# ------------------------------------------------------------------ running
def run(f):
    """Out of step, of course. Once per round their shoulders bump, and both think it was the other one."""
    a = tau * (f - 1) / 18; hit = max(0, cos(a - .6)) ** 3; back = max(0, cos(a - .6 - 1.5)) ** 2
    L = tight(at_frame('Run', f)); R = tight(at_frame('Run', f + 9))
    L = nudge(L, (-.055 * hit + .035 * back, 0, 0), (0, -5.5 * hit + 4 * back, 0)); R = nudge(R, (.055 * hit - .035 * back, 0, 0), (0, 5.5 * hit - 4 * back, 0))
    L = bend(L, 'head', (0, -5 * hit, 20 - 7 * hit)); R = bend(R, 'head', (2, 5 * hit, -20 + 7 * hit)); return L, R, {'hand.': (0, .05 * sin(2 * a), .012 * cos(2 * a)), 'forearm.': (0, -.02 * hit, .015 * hit), 'upperarm.': (0, 0, .03 * hit - .02 * back)}


def small_hit(start):
    def fn(f):
        L, R, p = run(f - 1 + start); t = f - 1; d = ease([(0, 0), (2, 1), (5, -.45), (7, .2), (9, 0)], t); e = ease([(0, 0), (3, 1), (6, -.4), (9, 0)], t)
        L = bend(bend(L, 'spine', (-15 * d, 6 * d, 0)), 'head', (-16 * e, 8 * d, 0)); R = bend(bend(R, 'spine', (-15 * e, -6 * e, 0)), 'head', (-16 * d, -8 * d, 0)); return L, R, {**p, 'forearm.': (0, .09 * d, 0), 'hand.': V(p['hand.']) + V((0, -.10 * e, .03 * d))}
    return fn


# ------------------------------------------------------------------ fighting
def fight(f):
    """They stand and push each other, and the shirt goes along every time."""
    a = tau * (f - 1) / 48; s = sin(a); s = copysign(abs(s) ** .7, s); j = sin(9 * a) * abs(s) ** 2; l, r = max(0, s), max(0, -s)      # l: the short one pushes, r: the tall one does
    L = pose(**S_(body=(3, 13 * s - 1, 6 - 26 * r), at=(.05 + .10 * s - .06 * abs(s), 0, 0), chest=(8 * r - 6 * l, 0, -10 * r), head=(6 * r - 10 * l, -10 * s, -28 * r + 26 * l - 4), ua=A2((-.4, 0, -.9), (.55 + .25 * l, -.35, -.75 + .5 * l)), fa=A2((-.2, -.4, -.9), (.25, -.90, .20 + .3 * l)),
             th=A2((-.26 - .10 * s, -.10, -.95), (.30 - .10 * s, -.05 - .35 * l, -.94)), ca=A2((-.05, .12, -.99), (.05, .10 + .65 * l, -.99)), foot=((0, 0, -14), (18 * l, 0, 14))))
    R = pose(**S_(body=(3, 13 * s + 1, -6 + 26 * l), at=(-.05 + .10 * s + .06 * abs(s), 0, 0), chest=(8 * l - 6 * r, 0, 10 * l), head=(6 * l - 10 * r, -10 * s, 28 * l - 26 * r + 4), ua=A2((-.62 + .30 * l, -.62 * l - .2, -.35 - .2 * r), (.4, 0, -.9)), fa=A2((.30 * l - .25, -.85, .45 + .1 * j), (.2, -.4, -.9)), hand=((50 * l + 6 * j, 0, 0), (0, 0, 0)),
             th=A2((-.30 - .10 * s, -.05 - .35 * r, -.94), (.26 - .10 * s, -.10, -.95)), ca=A2((-.05, .10 + .65 * r, -.99), (.05, .12, -.99)), foot=((18 * r, 0, -14), (0, 0, 14))))
    L = hold_board(L, r=(4 * j, 12 * s, 0)); return L, R, {'upperarm.': (0, 0, .03 * abs(s) + .01 * j), 'forearm.': (.02 * j, -.05 * abs(s), 0), 'hand.': (-.05 * s, -.04 * abs(s), .02 * abs(s))}


def attack(f):
    """Both hit on frame 21. Then each of them says it was the other one."""
    t = f - 1; C = crowd_clip('Attack'); u = smoothstep(26, 34, t); e = smoothstep(52, 60, t); j = sin((t - 34) * .95) * smoothstep(34, 38, t) * (1 - e)
    blame = hold_board(pose(**S_(body=(2, 7, -22), at=(.07, 0, 0), chest=(4 + 3 * j, 0, -14), head=(8 + 5 * j, 6, -40), ua=A2((-.4, 0, -.9), (.62, -.25, -.70)), fa=A2((-.2, -.4, -.9), (.30, -.92, .20 + .12 * j)))), r=(5 * j, 6, 0)); end = hold_board(pose(**S_(head=(0, 0, 16))))
    L = blend(blend(C[min(t, 45)], blame, u), end, e)
    up = S_(body=(-9, 0, -10), chest=(-12, 0, -16), head=(8, 0, 8), ua=A2((-.62, .52, .30), (.4, 0, -.9)), fa=A2((-.30, .10, .95), (.2, -.4, -.9)), hand=((20, 0, 0), (0, 0, 0)), th=A2((-.22, .10, -.97), (.22, -.35, -.93))); hit = S_(body=(20, 0, 16), at=(0, -.16, 0), chest=(20, 0, 22), head=(-22, 0, -20), ua=A2((-.30, -.93, -.15), (.4, 0, -.9)), fa=A2((-.02, -1, -.10), (.2, -.4, -.9)), hand=((60, 0, 0), (0, 0, 0)), th=A2((-.22, .32, -.92), (.22, -.45, -.88)))
    you = S_(body=(2, -5, 24), at=(-.07, 0, 0), chest=(4 - 3 * j, 0, 16), head=(0 - 5 * j, -6, 44), ua=A2((.10, -.86, -.34 + .08 * j), (.4, 0, -.9)), fa=A2((.70, -.70, .08 + .16 * j), (.2, -.4, -.9)), hand=((60, 0, -10), (0, 0, 0)), th=A2((-.24, -.08, -.97), (.24, -.08, -.97)))
    S0 = S_(head=(0, 0, -16), hand=((0, 0, 0), (0, 0, 0)))
    R = pose(**keyed(t, (0, S0), (12, up), (15, up), (20, hit), (25, hit), (34, you), (52, you), (60, S0))); k = ease([(0, 0), (12, .5), (20, -1), (27, .1), (34, 0)], t); return L, R, {'forearm.': (.01 * j, .06 * k, 0), 'hand.': (.02 * j, .10 * k, .03 * abs(k)), 'upperarm.': (0, 0, .015 * abs(j))}


# ------------------------------------------------------------------ one of them is beaten
def limp(s, a=0, k=1.0):
    """Hangs in the shirt like laundry. s: 1 is the left one. He slides along on his toes."""
    w = sin(a); q = cos(a - .5)
    arm = lambda x: (x * .35, -.10 + .10 * w, -.93); D = pose(**S_(body=(26 + 3 * q, -s * 13 + 3 * w, s * 14), at=(0, 0, 0), spine=(6, 0, 0), chest=(16 + 3 * q, -s * 3, 0), head=(26 + 7 * q, s * 16 + 9 * w, s * 14), ua=A2(arm(-1), arm(1)), fa=A2((-.12, -.30 + .15 * w, -.95), (.12, -.30 + .15 * w, -.95)),
        th=A2((-.12, .02 - .06 * w, -.95), (.12, .02 + .06 * w, -.95)), ca=A2((-.06, .80, -.62), (.06, .74, -.68)), foot=((62, 0, -8 - 6 * w), (62, 0, 8 - 6 * w)))); return nudge(D, (-s * .10, .13, 0))


def drag(down):
    """down: 1 the left one is beaten, -1 the right one. The other one runs at 60 per cent and is not happy about it."""
    def fn(f):
        a = tau * (f - 1) / 30; s = -down; run_ = tight(at_frame('Run', 1 + (f - 1) * 18 / 30)); q = sin(2 * a)
        T_ = nudge(run_, (s * .03, -.06, 0), (13 + 2 * q, s * 11, 0)); T_ = nudge(T_, (0, 0, -lowest(T_) + .025 * max(0, q))); T_ = bend(T_, 'head', (-14, -s * 6, -s * (10 + 10 * sin(a))))
        B_ = limp(down, a); L, R = (B_, T_) if down > 0 else (T_, B_)
        if down > 0: L = hold_board(L, (.05, .10, -.02), (-72 + 4 * q, 8, 12))
        return L, R, {'upperarm.': (down * -.04, -.02, .02 + .02 * q), 'forearm.': (0, .03, .01 * q), 'hand.': (0, .10 + .03 * q, .02)}
    return fn


def wake(down):
    """Shake, shake, slap. down: 1 the left one is woken by the right one's hand, -1 the right one by the board."""
    s = -down
    def fn(f):
        t = f - 1; sh = sin((t - 6) * 1.05) * smoothstep(5, 9, t) * (1 - smoothstep(27, 31, t)); hit = 37; up = smoothstep(hit + 3, hit + 9, t); fl = max(0, sin(pi * min(1, max(0, (t - hit - 3) / 10)))); whip = ease([(0, 0), (hit - 1, 0), (hit + 1, 1), (hit + 5, .2), (60, 0)], t); e = smoothstep(52, 60, t)
        # the one who helps: turns to the other one, shakes the shirt, takes aim, and
        look = S_(body=(6, down * 6, down * 42), at=(down * .10, .05, 0), chest=(6, 0, down * 16), head=(4, 0, down * 18), hand=((0, 0, 0), (0, 0, 0)))
        if s < 0:      # the short one: with his hand
            sk = dict(look, ua=A2((.20, -.85, .10 + .25 * sh), (.4, 0, -.9)), fa=A2((.45, -.80, .20 + .35 * sh), (.2, -.4, -.9)), body=(6 + 9 * sh, down * 6, down * 42)); aim_ = dict(look, ua=A2((-.86, .10, .35), (.4, 0, -.9)), fa=A2((-.72, -.35, .60), (.2, -.4, -.9)), body=(0, down * -4, down * 20)); slap = dict(look, ua=A2((.35, -.92, .20), (.4, 0, -.9)), fa=A2((.85, -.40, .28), (.2, -.4, -.9)), body=(8, down * 12, down * 62), at=(down * .16, 0, 0))
        else:          # the tall one: with the board
            sk = dict(look, ua=A2((-.4, 0, -.9), (-.05, -.85, -.35 + .2 * sh)), fa=A2((-.2, -.4, -.9), (-.30, -.90, .10 + .3 * sh)), body=(6 + 9 * sh, down * 6, down * 42)); aim_ = dict(look, ua=A2((-.4, 0, -.9), (.70, -.05, .62)), fa=A2((-.2, -.4, -.9), (.25, -.35, .90)), body=(-4, down * -4, down * 16)); slap = dict(look, ua=A2((-.4, 0, -.9), (-.10, -.95, .10)), fa=A2((-.2, -.4, -.9), (-.45, -.85, -.10)), body=(12, down * 8, down * 46), at=(down * .12, 0, 0))
        S0 = S_(head=(0, 0, s * 16), hand=((0, 0, 0), (0, 0, 0))); H = pose(**keyed(t, (0, dict(S0, body=(10, s * 8, 0))), (6, sk), (28, sk), (33, aim_), (35, aim_), (hit, slap), (hit + 4, slap), (50, S0), (60, S0)))
        # the one who sleeps, and then doesn't
        W = limp(down, sh * 1.2 + 1.2); W = bend(bend(W, 'chest', (13 * sh, 0, 0)), 'head', (-26 * sh, -down * 14 * sh - s * 34 * whip * (-1 if down < 0 else -1) * down * down, 40 * whip * down)); awake = pose(**S_(body=(-4, 0, 0), chest=(-10 * fl, 0, 0), head=(-10 * fl, 0, down * 16 * (1 - fl)), ua=A2((-.62, -.1, -.6 + 1.2 * fl), (.62, -.1, -.6 + 1.0 * fl)) if fl > 0 and t < 52 else STAND['ua'], fa=A2((-.45, -.35, -.5 + 1.4 * fl), (.35, -.65, -.3 + 1.2 * fl)) if fl > 0 and t < 52 else STAND['fa'], hand=((0, 0, 0), (0, 0, 0))))
        W = blend(W, nudge(awake, (0, 0, .16 * fl)), up)
        L, R = (W, H) if down > 0 else (H, W)
        if down > 0: L = hold_board(L, V((.05, .10, -.02)) * (1 - up), V((-72, 8, 12)) * (1 - up) + V((0, 0, 0)))
        else:
            b = keyed(t, (0, dict(r=(0, 0, 0))), (28, dict(r=(0, 0, 0))), (33, dict(r=(-34, 24, 0))), (35, dict(r=(-34, 24, 0))), (hit, dict(r=(58, -58, 0))), (hit + 4, dict(r=(58, -58, 0))), (50, dict(r=(0, 0, 0))))['r']; L = hold_board(L, r=b)
        return L, R, {'upperarm.': (0, -.05 * sh, .03 * sh + .08 * fl), 'forearm.': (.03 * sh, -.05 * sh, .06 * fl), 'hand.': (-.04 * sh, .05 * sh, .10 * fl)}
    return fn


def down(f):
    """The end: both fall on their seats, look at each other for a while, and then hug. The shirt has worked."""
    t = f - 1; jol = ease([(0, 0), (19, 0), (21, 1), (24, -.4), (27, 0)], t); b = sin((t - 66) * .30) * smoothstep(66, 72, t)
    def side(s):
        o = -s; d = 0 if s > 0 else 1.5; T0 = S_(head=(0, 0, s * 16), hand=((0, 0, 0), (0, 0, 0)))
        out = lambda r, l: A2(r, l)
        stagger = dict(T0, body=(-16, s * 7, 0), chest=(-10, 0, 0), head=(-14, 0, 0), ua=A2((-.80, -.2, .45), (.80, -.2, .45)), fa=A2((-.60, -.3, .7), (.60, -.3, .7)), th=A2((-.22, -.40, -.88), (.22, -.25, -.95)), ca=A2((-.05, .20, -.97), (.05, .35, -.93)))
        sit = dict(T0, body=(-14, 0, 0), at=(0, .22, 0), chest=(16, 0, 0), head=(4, 0, 0), ua=A2((-.66, .30, -.50), (.66, .30, -.50)), fa=A2((-.55, -.10, -.62), (.55, -.10, -.62)), th=A2((-.30, -.94, .06), (.30, -.94, .06)), ca=A2((-.12, -.96, -.22), (.12, -.96, -.22)), foot=((-62, 0, -18), (-62, 0, 18)))
        dizzy = dict(sit, body=(-8, 0, 0), chest=(12, s * 3, 0), head=(16, s * 8, 0)); look = dict(sit, body=(-6, 0, o * 8), chest=(8, 0, o * 10), head=(2, 0, o * 52)); soft = dict(look, chest=(10, o * 4, o * 12), head=(8, s * 9, o * 56))
        arm = ((o * .10, -.88, -.42), (o * .86, -.46, .16)); hug = dict(soft, body=(-4, o * 7, o * 14), at=(o * (.0 if s < 0 else -.03), .20, 0), chest=(6, o * 2 + 2 * b, o * 10), head=(6, o * 8 + 3 * b, o * 2), ua=A2(arm[0], (.4, 0, -.9)) if s < 0 else A2((-.4, 0, -.9), arm[0]), fa=A2(arm[1], (.2, -.4, -.9)) if s < 0 else A2((-.2, -.4, -.9), arm[1]))
        q = keyed(t, (0, T0), (6 + d, stagger), (11 + d, stagger), (20, sit), (30, dizzy), (38, dizzy), (45 + 2 * d, look), (56, look), (62, soft), (72, hug), (90, hug)); D = pose(**q, drop=False); return ground(D, .09 * max(0, jol))
    L, R = side(1), side(-1); g = GRIP_; k = smoothstep(9, 22, t); L0 = hold_board(L); lie = Matrix.Translation(V((.86, .25, .10)) + V((0, 0, .32 * sin(pi * min(1, k)) + .05 * max(0, jol)))) @ E3(-82 * k, 0, 24 * k).to_4x4() @ Matrix.Translation(-V((.634, -.271, 1.0))); L = dict(L0); L['board'] = L0['board'] if k <= 0 else mix_m(L0['board'], lie, k)
    h = smoothstep(62, 72, t); seat = smoothstep(12, 20, t); return L, R, {'hand.': (0, -.34 * seat, .10 * seat + .02 * jol), 'forearm.': (0, -.14 * seat - .05 * h, .04 * h), 'upperarm.': (0, -.02 * h, .02 * jol + .05 * h)}


def mix_m(A, B, t): p, q = A.decompose()[:2]; r, s = B.decompose()[:2]; s = -s if q.dot(s) < 0 else s; return Matrix.Translation(p.lerp(r, t)) @ q.slerp(s, t).to_matrix().to_4x4()


OWN = {'Twin_Run': (19, run, True), 'Twin_Hit_A': (10, small_hit(1), False), 'Twin_Hit_B': (10, small_hit(10), False), 'Twin_Fight': (49, fight, True), 'Twin_Attack': (61, attack, False), 'Twin_DragLeft': (31, drag(1), True), 'Twin_DragRight': (31, drag(-1), True), 'Twin_WakeLeft': (61, wake(1), False), 'Twin_WakeRight': (61, wake(-1), False), 'Twin_Down': (91, down, False)}
def make_own(only=None):
    for n, (k, fn, loop) in OWN.items():
        if only and n not in only: continue
        L, R = [], []
        for f in range(1, k + 1): a, b, p = fn(1 if loop and f == k else f); a, b = shared(a, b, p); L.append(a); R.append(b)
        write(n + '_L', L); write(n + '_R', R)
