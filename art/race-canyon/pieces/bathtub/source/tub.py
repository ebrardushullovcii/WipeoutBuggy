"""The bathtub, everything that comes out of the pipe with it, and its two clips.

python look.py <frame:azimuth:height[:zoom:x:y:z]> ...    small check pictures"""
from base import *

def _pipe():
    """The last straight piece of the water main, seen from its mouth, out of the race's own route."""
    k = dict(sys.modules); sys.path.insert(0, os.path.join(RACE, 'source')); import route as R; sys.path.pop(0); p = R.J[2]
    w = lambda s, u, z: V([float(q) for q in R.cross(s, u)[:2]] + [z]); leak = float(R.grade(p)) + 6.5; t = float(R.line(p)[2]); d = V((cos(t), sin(t), 0)); q = w(p - 3, -30, leak); g = w(1708, -40, 0)
    far = V((g.x, g.y, leak + 4)); mouth = q + d * 3.4; M = Matrix.Translation(mouth) @ Matrix.Rotation(atan2(d.x, -d.y), 4, 'Z'); I = M.inverted(); return M, I @ q, I @ far, float(R.grade(p + 16)) - 7.2 - mouth.z
PLACE, ELBOW, FAR, RIVER = _pipe(); assert abs(RIVER - WATER) < .02, RIVER


GEYSER = 17.5                                           # how high the water goes, in metres above the river
DUCK = V((-.86, .95, 1.30)) * SIZE


def oval(x, y, n): return [(x * cos(tau * i / n), y * sin(tau * i / n)) for i in range(n)]
def bowl(b, rows, n, cols, M):
    """Rings of the tub's outline. rows: (how wide, height)."""
    P = [(.95 * k * cos(tau * i / n), 1.75 * k * sin(tau * i / n), z) for k, z in rows for i in range(n)]; F, C = [], []
    for r in range(len(rows) - 1):
        for i in range(n): j = (i + 1) % n; F.append([r * n + i, r * n + j, r * n + n + j, r * n + n + i]); C.append(cols[r])
    b.add(P, F, C, True, M, .004)
def spike(b, p, d, r, col, n=7):
    """A finger of water: thin where it leaves, and a fat round drop at the end."""
    p, d = V(p), V(d); u = d.normalized() * r; b.tube([p - d * .08, p + d * .1, p + d * .45, p + d * .72, p + d - u * .75, p + d, p + d + u * .55, p + d + u * .85], [r * q for q in (.6, .85, .58, .46, .72, .86, .58, .12)], n + 1, col, None, True, True)


def tub(b):
    S = scale(SIZE); n = 40; b.bone = 'tub'; b.m = RUBBER; wet = lambda p: mix('cfe6e8', 'ffffff', clamp((p.z / SIZE - .1) / .8))
    rows = [(.52, .22), (.66, .26), (.80, .46), (.92, .80), (.985, 1.10), (1.03, 1.17), (1.09, 1.19), (1.115, 1.235), (1.09, 1.28), (1.03, 1.29), (.95, 1.26), (.90, 1.10), (.84, .80), (.80, .74)]
    bowl(b, rows, n, [wet] * 5 + ['ffffff'] * 5 + ['e9f0ef'] * 3, S); k = rows[0]; b.add([(.95 * k[0] * x, 1.75 * k[0] * y, k[1]) for x, y in oval(1, 1, n)], [list(range(n))[::-1]], 'cfe6e8', False, S)
    for x in (-1, 1):                                    # brass paws, like the tub's at the start, only you can see them now
        for y in (-1, 1):
            K = S @ at(x * .56, y * 1.12, .30) @ rot('Z', degrees(atan2(y * 1.2, x))); b.tube([K @ V(p) for p in ((-.08, 0, .14), (.10, 0, .10), (.17, 0, -.06), (.24, 0, -.22))], [q * SIZE for q in (.12, .14, .10, .10)], 9, BRASS)
            for t in (-1, 0, 1): b.ball(K @ V((.33, t * .085, -.25)), [q * SIZE for q in (.09, .055, .06)], BRASS2, 8, 5)
    # what's in it: warm water, foam, and room for one
    b.add([S @ V((.95 * .82 * x, 1.75 * .82 * y, .79)) for x, y in oval(1, 1, n)], [list(range(n))], SEA, True); b.bone = 'suds'; b.even = True; r = brush.Random(7)
    for i in range(46):
        a = r.uniform(0, tau); q = sqrt(r.uniform(.08, 1)); x, y = .66 * q * cos(a), 1.32 * q * sin(a)
        if abs(x) < .36 and -1.05 < y < .30: continue
        s = r.uniform(.12, .25); b.ball(S @ V((x, y, .82 + .1 * s + .10 * (1 - q))), [s * SIZE, s * SIZE, s * .85 * SIZE], mix(SUDS, ('bfe6ef', 'f6d9ea', 'dff5ea')[i % 3], r.uniform(.05, .7)), 10, 6)
    for x, y, z, s in ((.98, .5, 1.10, .20), (1.04, .22, .96, .16), (-1.0, .75, 1.08, .21), (-1.02, .98, .92, .15), (-.98, -.9, 1.12, .17)): b.ball(S @ V((x, y, z)), s * SIZE, mix(SUDS, 'cfe9f7', .3), 10, 6)
    b.bone = 'tub'; b.even = False
    # H2O? asks the tap at the start. The end of the tub that you see while you drive behind it knows the answer
    put = lambda u, v, d: (lambda a, k: S @ V(((.95 * k + d) * sin(a), (1.75 * k + d) * cos(a), v)))(-u / 1.02, .80 + .19 * clamp((v - .46) / .64) ** .8)
    b.m = PAINT; b.letters('H2O!', .50, 'd9361f', lambda x, y, z: put(x, .84 + y, .03 + z), .035, space=1.04, res=2, fit=None); b.m = RUBBER
    # taps and the shower at his feet, that is, at the back
    K = S @ at(0, 1.66, 1.28); b.tube([K @ V(p) for p in ((0, .02, -.05), (0, .04, .24), (0, -.08, .36), (0, -.26, .34), (0, -.32, .22))], .075 * SIZE, 9, BRASS)
    for x, c in ((-.27, RED), (.27, '2f86d8')):
        T = K @ at(x, .03, 0); b.lathe([(.075, -.04), (.07, .14), (.11, .18), (.09, .27)], 10, [BRASS, BRASS, c], T)
        for a in (20, 110): b.tube([T @ rot('Z', a) @ V((-.16, 0, .21)), T @ rot('Z', a) @ V((.16, 0, .21))], .038 * SIZE, 6, 'ffe9c0')
    # a curtain rail on one post. The curtain hangs on it, rolled up
    b.tube([S @ V(p) for p in ((.50, 1.66, 1.2), (.50, 1.72, 2.1), (.46, 1.62, 2.72), (.30, 1.20, 3.0), (.08, .5, 3.08), (0, 0, 3.08))], .055 * SIZE, 8, BRASS); b.ball(S @ V((0, 0, 3.08)), .11 * SIZE, BRASS2, 10, 7)
    b.bone = 'bundle'; b.m = PAINT; stripe = lambda p: CORAL if int(floor(atan2(p.x - .36 * SIZE, p.y - 1.42 * SIZE) * 7 / tau + 7)) % 2 else CREAM
    b.lathe([(.05, 1.42), (.24, 1.5), (.21, 1.9), (.10, 2.1), (.18, 2.3), (.20, 2.7), (.08, 2.92)], 14, stripe, S @ at(.36, 1.40)); b.m = RUBBER; b.torus(.115, .035, BRASS2, S @ at(.36, 1.40, 2.1), 14, 6)
    b.bone = 'duck'; b.d = -1 if b.level else 0; m, k_ = ((16, 10), (12, 8), (9, 6), (7, 5))[b.level]; d = V((-.86, .95, 1.30)); f = S @ Matrix.Translation(d) @ rot('Z', 150)               # the duck stands on the rim and has seen all of this coming
    b.ball(f @ V((0, .05, .17)), [q * SIZE for q in (.19, .24, .17)], 'ffd23c', m, k_, None); b.ball(f @ V((0, -.10, .43)), .165 * SIZE, 'ffd23c', m, k_); b.ball(f @ V((0, -.27, .40)), .085 * SIZE, ORANGE, 10, 6)
    for k in (-1, 1) if b.level < 3 else (): b.ball(f @ V((k * .075, -.225, .475)), .046 * SIZE, WHITE, 10, 6); b.ball(f @ V((k * .078, -.262, .475)), .026 * SIZE, INK, 8, 5); b.ball(f @ V((k * .18, .07, .20)), .085 * SIZE, 'ffbf1a', 10, 6)
    b.d = 0


def chute(b):
    """The shower curtain as a parachute. It holds for one second. Origin of its bone: the ball on the rail."""
    b.bone = 'chute'; b.m = PAINT; b.d = -1 if b.level else 0; o = V((0, 0, 3.08)) * SIZE; g = (6, 4, 2, 1)[b.level]; R, H, z0, n = 3.1, 1.75, 1.75, 8 * g; gore = lambda i: (i // g) % 2     # built coarser for the lighter versions, so the stripes stay straight
    def p(i, t):
        a = tau * i / n; f = (i % g) / g; puff = 1 + .07 * sin(pi * f) * sin(pi * min(t, 1) * .8 + .3); r = R * sin(pi / 2 * min(t, 1)) ** .9 * puff; z = z0 + H * cos(pi / 2 * min(t, 1))
        if t > 1: z -= (t - 1) * (1.0 + .26 * sin(pi * f)); r *= 1 + .02 * (t - 1)
        return o + V((r * cos(a), r * sin(a), z))
    T = ([.02, .2, .4, .58, .74, .88, 1., 1.45, 2.], [.02, .25, .5, .75, 1., 2.], [.02, .35, .7, 1., 2.], [.02, .55, 1., 2.])[b.level]; m = len(T); C = lambda j, i, inside: mix((CREAM, CORAL)[gore(i)] if T[j] < 1 else (CORAL, CREAM)[gore(i)], '5a2430', .28 * inside)
    for inside in (0, 1):
        P = [o + (p(i, t) - o - V((0, 0, z0))) * (.975 if inside else 1) + V((0, 0, z0)) for t in T for i in range(n)]; F = [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n][::-1 if inside else 1] for j in range(m - 1) for i in range(n)]
        b.add(P, F, [C(j, i, inside) for j in range(m - 1) for i in range(n)], True, None, .006)
    b.ball(p(0, 0) + V((-.06, 0, .06)), (.22, .22, .14), GOLD, 12, 7)
    for i in range(0, n, g): b.tube([p(i, 2.), p(i, 2.).lerp(o, .5) + V((0, 0, .08)), o] if b.level < 2 else [p(i, 2.), o], .035, 5 if not b.level else 3, 'fff8e6', None, True, False)
    b.m = RUBBER; [b.torus(.11, .035, BRASS2, Matrix.Translation(p(i, 1.96)) @ rot('X', 90), 10 if not b.level else 5, 5 if not b.level else 3) for i in range(0, n, g) if b.level < 2]; b.d = 0


def mouth(b):
    """The pipe swallows hard: a bulge that comes down the main, and the torn lip that spits."""
    way = (FAR - ELBOW).normalized(); q = (-way).to_track_quat('Z', 'Y').to_matrix().to_4x4(); b.m = RUBBER; b.bone = 'bulge'; K = Matrix.Translation(ELBOW) @ q; teal = lambda p: mix('138995', '35b4b4', .5 + .5 * sin(((K.inverted() @ p).z) * 5))
    b.lathe([(1.70, -2.6), (1.80, -2.2), (2.15, -1.4), (2.62, -.6), (2.75, 0), (2.62, .6), (2.15, 1.4), (1.80, 2.2), (1.70, 2.6)], 28, teal, K, True, (False, False)); b.m = PAINT
    b.bone = 'lip'; b.d = -1 if b.level else 0; n = (36, 24, 16, 12)[b.level]; P = []; r = brush.Random(4); rim = [r.uniform(-.25, .35) for _ in range(n)]
    L = ELBOW.y; prof = [(1.90, L - .15, 0), (2.02, L * .72, 0), (2.18, L * .4, 0), (2.44, .02, 1), (2.52, -.04, 1), (2.34, .0, 1), (2.12, L * .4, 0), (1.92, L * .75, 0)]
    for rr, y, jag in prof: P += [(rr * cos(tau * i / n), y - rim[i] * jag, rr * sin(tau * i / n)) for i in range(n)]
    F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)]; b.add(P, F, [c for c in (CORAL, 'd4452f', CORAL, 'ff8a6a', 'ff8a6a', '7a2a2a', '4a1c24') for _ in range(n)], True, None, .01); b.d = 0


def water(b):
    b.m = RUBBER; r = brush.Random(21); tone = lambda k: mix(mix(DEEP, SEA, min(1, k * 1.6)), WHITE, max(0, k * 1.5 - .5))
    b.even = True; b.bone = 'burst'                                    # the bang at the mouth: long drops in a cone, white in front
    for i in range(34): a = r.uniform(0, tau); s = r.uniform(.05, .62); k = r.uniform(4.5, 10.) * (1 - .35 * s); d = V((s * cos(a), -1, s * sin(a) + .10)).normalized(); spike(b, V((1.9 * s * cos(a), .4, 1.9 * s * sin(a))), d * k, r.uniform(.45, .85), tone(r.uniform(.2, 1)))
    for i in range(26): a = r.uniform(0, tau); q = r.uniform(.2, 1); b.ball((3.4 * q * cos(a), -r.uniform(1.0, 7.4), 3.1 * q * sin(a)), r.uniform(.35, .95), mix(SUDS, 'a9dfe8', r.random() * .7), 9, 6)
    foot = V((HANG.x, HANG.y, WATER)); b.bone = 'splash' # the crown and the geyser where it lands. It has to be higher than the road, 11 m above the river
    foam = lambda k: lambda p: mix(tone(k), WHITE, ease(clamp((p.z - WATER) / GEYSER * 2.2 - 1.15)) * .85)
    for i in range(24): a = tau * (i + r.uniform(-.3, .3)) / 24; h = r.uniform(4.5, 9.); spike(b, foot + V((2.7 * cos(a), 2.7 * sin(a), 0)), V((2.2 * cos(a), 2.2 * sin(a), h)), r.uniform(.42, .7), foam(r.uniform(.1, .7)))
    for i in range(26): a = tau * i / 26 * 5; q = r.uniform(.3, 2.1); spike(b, foot + V((q * cos(a), q * sin(a), 0)), V((.7 * q * cos(a), .7 * q * sin(a), GEYSER - 2.0 * q - r.uniform(0, 1.6))), r.uniform(.5, .85), foam(r.uniform(.1, .8)))
    for i in range(70):                                  # foam: thick at the top, single drops further down
        k = i / 70; a = r.uniform(0, tau); top = k < .55; q = 2.5 * sqrt(r.random()) if top else r.uniform(2.6, 5.); h = GEYSER - .55 * q * q - r.uniform(0, 1.8) if top else r.uniform(5., GEYSER) - q; b.ball(foot + V((q * cos(a), q * sin(a), h)), r.uniform(.45, .95) if top else r.uniform(.2, .5), mix(SUDS, '7fd0de', r.random() * .7), 9, 6)
    b.bone = 'ring'                                     # foam that stays round the tub
    for i in range(84):
        a = tau * (i + r.random()) / 84; near = i % 3; s = r.uniform(.30, .50) if near == 0 else r.uniform(.14, .32); q = (r.uniform(.98, 1.06), r.uniform(1.10, 1.24), r.uniform(.86, .96))[near]; b.ball(foot + V((1.95 * q * cos(a), 3.0 * q * sin(a), .04)), (s, s, s * .8), mix(SUDS, ('bfe6ef', 'dff5ea', 'cfeaf5')[i % 3], r.uniform(0, .6)), 9, 6)
    b.even = False


def build(b):
    tub(b); chute(b); mouth(b); water(b); b.d = 0; b.soften(.5, .9)


BONES = {'root': ((0, 0, 0), None), 'tub': ((0, 0, 0), 'root'), 'seat': (SEAT, 'tub'), 'suds': ((0, 0, .8 * SIZE), 'tub'), 'duck': (DUCK, 'root'), 'bundle': (V((.36, 1.40, 2.9)) * SIZE, 'tub'), 'chute': (V((0, 0, 3.08)) * SIZE, 'tub'),
         'lip': (ELBOW, 'root'), 'bulge': (ELBOW, 'root'), 'burst': ((0, .5, 0), 'root'), 'splash': ((HANG.x, HANG.y, WATER), 'root'), 'ring': ((HANG.x, HANG.y, WATER), 'root')}
GONE = .001
MID = V((0, 0, .86 * SIZE)); LEVEL = WATER - .52 * SIZE * GROW + MID.z * GROW       # the middle of the tub, which flies through the middle of the pipe, and how deep it floats
lin = lambda f, a, b: clamp((f - a) / (b - a))
def spring(f, at_, speed=.55, fade=7.): return 0. if f < at_ else exp(-(f - at_) / fade) * cos((f - at_) * speed)


def flight(f):
    """Where the tub is, and how it is turned: (place of its origin, turn round Z, pitch, roll)."""
    q = lin(f, OUT - 6, TOP); out = 1 - (1 - q) ** 2.2; start = ELBOW + V((0, 2.2, 0)); p = start.lerp(HANG, out); p.x = HANG.x * out ** 3; p.z = start.z + (HANG.z + .9 * sin(pi * q)) * out ** 1.6; yaw = 62 * ease(lin(f, OUT + 6, TOP + 6)); pitch = -24 * sin(pi * lin(f, OUT, TOP)) ; roll = 0.
    if f > TOP: b = f - TOP; w = 1 - lin(f, DROP - 6, DROP); p.z += .22 * sin(b * .32) * w; roll = 5 * sin(b * .21) * w
    if f > DROP: q = lin(f, DROP, SPLASH); fall = (LEVEL - HANG.z) * q ** 1.9; p.z = HANG.z + fall; pitch = 16 * ease(q); roll = 9 * sin(q * 9) * (1 - q)
    if f > SPLASH: q = f - SPLASH; dip = -2.9 * exp(-q / 9) * sin(min(q / 14, 1) * pi) + .55 * exp(-max(0, q - 14) / 10) * sin(max(0, q - 14) * .42); p.z = LEVEL + dip; pitch = 16 * exp(-q / 9) * cos(q * .3); roll = 7 * exp(-q / 14) * sin(q * .33)
    if f > DROP: yaw += 38 * ease(lin(f, SPLASH, END))
    return p, yaw, pitch, roll, keys(f, ((OUT + 2, GONE), (OUT + 9, .85), (TOP, GROW)))


def put(rig, bone, M): b = rig.pose.bones[bone]; R = b.bone.matrix_local; b.matrix_basis = R.inverted() @ M @ R
def where(p, yaw, pitch, roll, size):
    """Turns the tub round its own middle, not round its feet. p is where the middle is."""
    return Matrix.Translation(p) @ rot('Z', yaw) @ rot('X', pitch) @ rot('Y', roll) @ scale(size) @ Matrix.Translation(-MID)


def duck(f):
    """It stands on the rim, stays in the air when the tub leaves, rides the geyser and comes back down dry."""
    sit = lambda g, turn: where(*flight(g)) @ Matrix.Translation(DUCK) @ rot('Z', turn) @ Matrix.Translation(-DUCK)
    if f <= DROP: return sit(f, 35 * ease(lin(f, LOOK, LOOK + 6)))
    A = sit(DROP, 35); S = Matrix.Translation(-DUCK); a = A @ DUCK; mid = V((HANG.x, HANG.y, a.z)); q = lin(f, DROP, SPLASH + 5); top = WATER + GEYSER * jet(f)[1] - jet(f)[2] + .15
    z = a.z + .5 * sin(pi * min(1, q * 2)) - 3.6 * max(0, q * 1.6 - .6) ** 2; p = a.lerp(mid, ease(q)); p.z = max(z, top) if f < SPLASH + 14 else top; yaw = A.to_euler('XYZ').z + radians(900) * ease(lin(f, SPLASH + 2, UP + 14)); wob = 12 * sin(f * .8) * lin(f, SPLASH, SPLASH + 5) * (1 - lin(f, UP, UP + 10)); air = Matrix.LocRotScale(p, Matrix.Rotation(yaw, 3, 'Z').to_quaternion(), V((GROW,) * 3)) @ rot('X', wob) @ S
    E = sit(f, 35); k = ease(lin(f, UP - 2, UP + 14)); u, v = air @ DUCK, E @ DUCK; w = u.lerp(v, k); w.z = max(w.z, v.z); return Matrix.LocRotScale(w, air.to_quaternion().slerp(E.to_quaternion(), k), V((GROW,) * 3)) @ S
def jet(f):
    """The geyser: (how wide, how high, how many metres it has sunk back into the river)."""
    h = keys(f, ((SPLASH - 1, GONE), (SPLASH + 6, .96), (SPLASH + 11, 1.), (SPLASH + 14, .98))) if f < UP + 9 else GONE; return (keys(f, ((SPLASH - 1, .6), (SPLASH + 6, 1.), (UP + 8, 1.15))) if h > 2 * GONE else GONE), h, (GEYSER + 1.5) * lin(f, SPLASH + 11, UP + 8) ** 1.8


def clips(rig):
    def launch(f):
        put(rig, 'tub', where(*flight(f))); put(rig, 'duck', duck(f)); go = lin(f, 1, OUT)
        move(rig, 'bulge', shift=(FAR - ELBOW).normalized() * 17 * (1 - ease(go * .5) * 2), size=(GONE if f > OUT + 1 else 1 + .06 * sin(f * 1.9)) if f > 1 else GONE)
        sp = spring(f, OUT, .8, 6); shiver = .025 * sin(f * 2.6) * lin(f, 8, OUT) * (f < OUT); move(rig, 'lip', size=(1 + shiver + .30 * sp, 1 - .5 * shiver + .10 * sp, 1 + shiver + .30 * sp))
        g = keys(f, ((OUT - 1, GONE), (OUT + 4, 1.), (OUT + 9, 1.05), (OUT + 24, GONE))); move(rig, 'burst', size=(g * .8 + .2 * g * g, keys(f, ((OUT - 1, GONE), (OUT + 5, 1.15), (OUT + 24, .5))) if g > GONE * 2 else GONE, g), shift=(0, -3.0 * lin(f, OUT + 6, OUT + 24), -2.6 * lin(f, OUT + 6, OUT + 24) ** 2))
        move(rig, 'suds', size=(1, 1, 1 + .35 * abs(spring(f, OUT + 2)) + .9 * lin(f, DROP, DROP + 8) * (f < SPLASH + 2)), shift=(0, 0, .35 * lin(f, DROP, SPLASH) * (f < SPLASH)))
        move(rig, 'bundle', size=1 - (1 - GONE) * ease(lin(f, OPEN - 2, OPEN + 2)))
        if f <= OPEN: s = (GONE,) * 3
        elif f <= DROP - 3: k = lin(f, OPEN, OPEN + 5); o = ease(k) + .20 * spring(f, OPEN + 4, .75, 5) * (k >= .8); s = (o, o, ease(k) + .12 * sin((f - OPEN) * .32) * (k >= 1))
        else: k = ease(lin(f, DROP - 3, DROP + 5)); w = 1 - .72 * k; s = (w + .05 * k * sin(f * 1.7), w - .05 * k * sin(f * 1.7), 1 + .75 * k)   # it gives up
        if f > SPLASH: k = 1 - ease(lin(f, SPLASH, SPLASH + 6)); s = [max(GONE, q * k) for q in s]
        move(rig, 'chute', size=s, turn=(('Y', 4 * sin(f * .24)), ('X', 4 * sin(f * .19))) if f < DROP else ())
        w, h, d = jet(f); move(rig, 'splash', size=(w, w, h), shift=(0, 0, -d))
        w = keys(f, ((SPLASH - 1, GONE), (SPLASH + 4, .7), (SPLASH + 18, 1.5 * GROW), (END, GROW))); move(rig, 'ring', size=(w, w, min(1, w)), turn=(('Z', flight(f)[1]),))
    clip(rig, 'Tub_Launch', END, launch, 1)
    def afloat(f):
        t = tau * (f - 1) / 60; p, yaw, _, _, g = flight(END); T = where(V((p.x, p.y, LEVEL + .10 * sin(2 * t))), yaw, 2.5 * sin(t), 3 * sin(t + 1) - 3 * sin(1), g); put(rig, 'tub', T); w = GROW * (1 + .03 * sin(2 * t)); move(rig, 'ring', size=(w, w, 1 + .1 * sin(2 * t)), turn=(('Z', yaw),)); put(rig, 'duck', T @ Matrix.Translation(DUCK) @ rot('Z', 35 + 14 * sin(t)) @ Matrix.Translation(-DUCK))
        for n in ('bulge', 'burst', 'splash', 'chute', 'bundle'): move(rig, n, size=GONE)
    clip(rig, 'Tub_Float', 61, afloat, 2)


SPEC = dict(name='Pipe Tub', build=build, bones=BONES, clips=clips, lods=(.5, .22, .11), view=((-5, -4, 1), 22), who='kip', seat=SEAT)
