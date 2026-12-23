"""Juggling Act, the evolved giant octopus. For the first time he puts the newspaper down, on his head, and looks up.

juggler()    Car part: he stands on his deckchair in a paper hat and a ruff, and conducts.
grab_arm()   The long arm of the finished weapon with a striped cuff and an end that grabs. The same arm juggles, picks up and throws.
surfers_in_the_air()   Three bones that carry the juggled surfers.
Timing: a beat is 12 frames. Three surfers, two arms, so the pattern repeats after 6 beats.
"""
import os

if 'HOME' not in globals():
    HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARENT = 'weapons3'
exec(open(os.path.join(HOME, '..', 'juggling-act', 'source', 'kit.py'), encoding='utf8').read())

NB, LA = 9, 7.5                 # bones and length of the arm without the hand
H = 1.32                        # size of the hand. A surfer has to fit into it
LB = LA / NB
BASE = 2.43                     # the arms leave him this high above the ground
BEAT, DWELL = 12, 13            # frames between two throws, and how long a hand keeps a surfer
FINGERS = {n: (turn, x * H, y * H) for n, (turn, x, y) in {'finger_1': (-34, -.36, -1.02), 'finger_2': (0, 0, -1.12), 'finger_3': (34, .36, -1.02), 'thumb_1': (-98, -.44, -.42), 'thumb_2': (98, .44, -.42)}.items()}
FL = .40 * H                    # length of one finger bone, three to a finger
PALM = V((0, -LA - .72 * H, -.50 * H))      # where he is held: the middle of a surfer


def sucker(b, c, d, r):
    b.lathe([(r * .92, -r * .20), (r, r * .24), (r * .60, r * .34), (0, r * .06)], ['sucker', 'sucker', 'octodk'], 10, aim(c, d))


# ---------------------------------------------------------------- the arm
def arm_weights(y):
    """A quarter of a bone is blended around every joint, like on the finished arm."""
    q = max(0, min(NB - 1e-4, -y / LB))
    i, f, e = int(q), q - int(q), .28
    if f < e and i > 0:
        t = .5 + .5 * f / e
        return {'arm_%d' % (i + 1): t, 'arm_%d' % i: 1 - t}
    if f > 1 - e:
        t = .5 + .5 * (1 - f) / e
        return {'arm_%d' % (i + 1): t, ('arm_%d' % (i + 2) if i < NB - 1 else 'hand'): 1 - t}
    return {'arm_%d' % (i + 1): 1}


def grab_arm():
    root = empty('GrabArm')
    bones = {'root': ((0, 0, 0), (0, 0, .4), None)}
    for i in range(NB):
        bones['arm_%d' % (i + 1)] = ((0, -i * LB, 0), (0, -(i + 1) * LB, 0), 'root' if i == 0 else 'arm_%d' % i)
    bones['hand'] = ((0, -LA, 0), (0, -LA - .9, 0), 'arm_%d' % NB)
    way = {}
    for n, (turn, x, y) in FINGERS.items():
        d = V((sin(radians(turn)), -cos(radians(turn)), 0)); p = V((x, -LA + y, 0)); way[n] = (p, d)
        for k in range(3):
            bones['%s_%s' % (n, 'abc'[k])] = (p + d * FL * k, p + d * FL * (k + 1), 'hand' if k == 0 else '%s_%s' % (n, 'abc'[k - 1]))
    bones['hold'] = (PALM, PALM + Z * .3, 'hand')
    rig = armature('GrabArm_Rig', bones, root)
    b = B(); N = 40
    P = [V((0, .25 - (LA + .25) * i / N, 0)) for i in range(N + 1)]
    r = [(.055 + .36 * smoothstep(0, .24, i / N)) * (1 - .38 * smoothstep(.22, 1, i / N)) for i in range(N + 1)]
    b.tube(P, [(a, a * .92) for a in r], 'ospots', 12, up=Z, ws=[arm_weights(p.y) for p in P], uv=lambda u, v: (u, .02 + .96 * abs((v * 4) % 2 - 1)))
    for i in range(6, N - 4, 2):
        for s in (-1, 1):
            d = (-Z * .86 + X * s * .50).normalized(); b.bone = arm_weights(P[i].y); sucker(b, P[i] + d * r[i] * .96, d, r[i] * .30)

    # circus cuff: a striped tube that flares, with a gold hem and bobbles
    b.bone = 'hand'
    turn = frame(X, Z, -Y, (0, -LA, 0)) @ Matrix.Scale(1.12, 4)
    b.lathe([(.24, -.62), (.335, -.60), (.37, -.34), (.44, -.08), (.53, .10), (.50, .13), (.40, .02), (.25, -.10)], ['a_cuff'] * 4 + ['a_sun', 'a_red', 'a_red'], 24, turn, uv=lambda u, v: (u * 2 % 1 if u < 1 else 1, min(1, v * 1.7)), cap=False)
    b.ring((0, 0, .10), .53, .045, 'a_sun', 24, 6, M=turn)
    b.ring((0, 0, -.60), .325, .040, 'a_sun', 20, 6, M=turn)
    for k in range(8):
        t = tau * (k + .5) / 8; b.ball(turn @ V((.60 * cos(t), .60 * sin(t), .11)), .085, 'a_sun', 9, 6)

    # the palm, a soft pad that is wider than it is thick
    rows = [(.10, .24, .22), (-.12, .34, .235), (-.42, .56, .25), (-.76, .62, .25), (-1.02, .55, .225), (-1.20, .34, .17), (-1.28, 0, 0)]
    b.loft([((0, -LA + y * H, 0), X * a * H, Z * h * H) for y, a, h in rows], 'ospots', 16, uv=lambda u, v: (u, .10 + .5 * v))
    for x, y, q in ((0, -.72, .245), (-.33, -.52, .12), (.33, -.52, .12), (-.33, -.92, .12), (.33, -.92, .12), (0, -.34, .11)):
        sucker(b, (x * H, -LA + y * H, (-.235 + .30 * x * x) * H), (x * .55, 0, -1), q * H)
    for n, (p, d) in way.items():
        # fat at the root, a little hook at the tip
        big = 1. if 'finger' in n else .92; Q = [p - d * .26 * H + d * (3 * FL + .30 * H) * i / 14 for i in range(15)]; ra = [big * H * (.205 - .125 * (i / 14) ** 1.25) for i in range(15)]; ws = []
        for q in Q:
            m = (q - p).dot(d) / FL
            k = max(0, min(2, int(m))); f = m - k; bn = lambda i: '%s_%s' % (n, 'abc'[i])
            if m < .3:
                t = smoothstep(-.35, .35, m); ws.append({'hand': 1 - t, bn(0): t})
            elif f < .3 and k > 0:
                t = .5 + .5 * f / .3; ws.append({bn(k): t, bn(k - 1): 1 - t})
            elif f > .7 and k < 2:
                t = .5 + .5 * (1 - f) / .3; ws.append({bn(k): t, bn(k + 1): 1 - t})
            else:
                ws.append({bn(k): 1})
        b.tube(Q, [(a, a * .92) for a in ra], 'ospots', 10, up=Z, ws=ws, ends=True, uv=lambda u, v: (u, .1 + .8 * v))
        for i in range(4, 14, 2):
            b.bone = ws[i]; sucker(b, Q[i] - Z * ra[i] * .90, -Z, ra[i] * .48)
    b.make('GrabArm_Mesh', None, rig=rig, sharp=60)

    for s, side in ((1, 'L'), (-1, 'R')):
        absclip(rig, 'Juggle_Ready_' + side, 49, lambda f, s=s: ready(s, f))
        absclip(rig, 'Juggle_' + side, 6 * BEAT + 1, lambda f, s=s: juggle(s, f))
    absclip(rig, 'Arm_Throw', 28, throw)
    absclip(rig, 'Arm_Grab', 37, grab)
    e = empty('Grab_Spot', root, (0, -9.0, -BASE), size=1, kind='CIRCLE'); e['what'] = 'the feet of the surfer Arm_Grab picks up'
    return root


def arm_pose(wrist, fingers, palm, curl, leave=(0, -1, .55), k=None, centre=0., spread=0., wag=0., whip=Z, length=LA):
    """Bone movements for a hand at `wrist` with the fingers along `fingers` and the suckers towards `palm`. curl: degrees per finger joint.
    centre: which way round the arm twists when the palm faces up. length: the arm bows towards `whip` until it is this long. The hand keeps its size."""
    wrist, t1, up1 = V(wrist), V(fingers).normalized(), -V(palm)
    P, total = along((0, 0, 0), leave, wrist, t1, NB, length, whip)
    k = k or total / LA
    # carry the upper side along the curve, then share out the twist that is still missing at the hand
    tan = [(P[i + 1] - P[i]).normalized() for i in range(NB)] + [t1]
    u = V(Z); U = []
    for t in tan:
        u = (u - t * u.dot(t)).normalized(); U.append(u)
    goal = (up1 - t1 * up1.dot(t1)).normalized()
    miss = atan2(U[-1].cross(goal).dot(t1), U[-1].dot(goal)); miss = centre + (miss - centre + pi) % tau - pi
    D = {'root': I4}
    for i in range(NB + 1):
        t, a = tan[i], miss * smoothstep(0, 1, (i + .5) / (NB + .5)) if i < NB else miss
        u = Matrix.Rotation(a, 3, t) @ U[i]
        R3 = Matrix((-t.cross(u), -t, u)).transposed()      # rest: X right, -Y forward, Z up
        if R3.determinant() < 0:
            R3 = Matrix((t.cross(u), -t, u)).transposed()
        n = 'arm_%d' % (i + 1) if i < NB else 'hand'
        D[n] = Matrix.Translation(P[i]) @ R3.to_4x4() @ Matrix.Scale(k if i < NB else 1, 4) @ Matrix.Translation((0, i * LB, 0))
    for n, (turn, x, y) in FINGERS.items():
        # a finger curls towards the suckers, about the axis across it
        d = V((sin(radians(turn)), -cos(radians(turn)), 0)); axis = d.cross(-Z); M = D['hand']; c = curl if isinstance(curl, (tuple, list)) else (curl,) * 3
        thumb = 'thumb' in n
        for j in range(3):
            p = V((x, -LA + y, 0)) + d * FL * j
            a = c[j] * (.9 if thumb else 1) + wag * sin(j * .8 + turn * .03)
            M = M @ Matrix.Translation(p) @ (Matrix.Rotation(radians(a), 4, axis) @ (Matrix.Rotation(radians(spread * (turn > 0) - spread * (turn < 0)), 4, 'Z') if j == 0 else I4)) @ Matrix.Translation(-p)
            D['%s_%s' % (n, 'abc'[j])] = M
    return D


def cycle(K, period, t):
    """Smooth closed path through keys [(time, value ...)]."""
    t %= period; n = len(K)
    i = max(j for j in range(n) if K[j][0] <= t)
    at = lambda j: (K[j % n][0] + period * (j // n), V(K[j % n][1:]))
    (t0, a), (t1, b_), (t2, c), (t3, d) = at(i - 1), at(i), at(i + 1), at(i + 2)
    m1, m2, h = (c - a) / (t2 - t0), (d - b_) / (t3 - t1), t2 - t1; q = (t - t1) / h
    return b_ * (2 * q ** 3 - 3 * q * q + 1) + m1 * h * (q ** 3 - 2 * q * q + q) + c * (3 * q * q - 2 * q ** 3) + m2 * h * (q ** 3 - q * q)


# one arm, seen from above the car: throws on the inside, follows through, catches on the outside, swings back low
HAND = [(0, 2.55, -2.3, 2.15), (3, 2.75, -2.3, 2.75), (7, 3.55, -2.3, 2.75), (2 * BEAT - DWELL, 4.10, -2.3, 2.15), (15, 4.00, -2.3, 1.35), (19, 3.30, -2.35, .95), (22, 2.70, -2.35, 1.40)]
ELBOW = dict(leave=(1, -.35, .10), length=6.6)          # out to the side and up again, so the driver sees both hands and what is in them


def hand_at(s, t):
    """Wrist, finger direction and palm of the juggling hand on side s, t frames after its throw."""
    p = cycle(HAND, 2 * BEAT, t); lean = (p.x - 3.3) * .30
    return V((s * (p.x - .3), p.y + .45, p.z)), V((s * .70, -.42, .52)), V((-s * (.25 + lean), .05, 1))


def juggling_pose(s, wrist, d, palm, curl, wag=0.):
    return arm_pose(wrist, d, palm, curl, leave=(s * ELBOW['leave'][0], *ELBOW['leave'][1:]), length=ELBOW['length'], centre=s * pi, wag=wag, whip=V((s * .55, -.1, -.62)))


def side_time(s, f):
    return f - 1 if s < 0 else f - 1 - BEAT


def juggle(s, f):
    t = side_time(s, f) % (2 * BEAT)
    wrist, d, palm = hand_at(s, t)
    # open for the throw and the catch, closed a little while he is in there
    c = interp([(0, 16), (3, 6), (8, 10), (11, 18), (14, 38), (20, 38), (24, 16)], t)
    return juggling_pose(s, wrist, d, palm, (c * .7, c, c * 1.1))


def ready(s, f):
    """Nobody to juggle yet: both hands wait, palms up, and the fingers can hardly wait."""
    a = tau * (f - 1) / 48
    wrist = V((s * (3.0 + .12 * sin(a)), -1.9 + .1 * cos(a), 1.75 + .20 * sin(2 * a + (s > 0) * pi)))
    return juggling_pose(s, wrist, (s * .70, -.42, .52), (-s * .25, .05, 1), (12, 18, 20), 16 * sin(4 * a + s))


def hold_of(D):
    return D['hand'] @ PALM


def between(A, B_, t):
    """From one pose to another, wrist, directions and curl alike."""
    return [a + (b_ - a) * t if not isinstance(a, V) else a.lerp(b_, t) for a, b_ in zip(A, B_)]


# poses: wrist, fingers, palm, curl
HOME_ = [V((0, -1.1, .9)), V((0, -.5, 1)), V((0, -1, 0)), 60]
REACH = [V((-.80, -8.05, -1.62)), V((0, -1, -.05)), V((1, -.10, .0)), 4]
SHUT = [V((-.66, -8.05, -1.62)), V((.05, -1, -.05)), V((1, -.10, .0)), 48]
LIFT = [V((0, -5.2, 2.2)), V((0, -1, .25)), V((.35, 0, 1)), 48]
TOSS = [V((0, -5.0, 3.3)), V((0, -1, .55)), V((0, .2, 1)), 8]


def path_of(K, t):
    for (a, p), (c, q) in zip(K, K[1:]):
        if t <= c:
            return between(p, q, smoothstep(a, c, t))
    return list(K[-1][1])


def grab(f):
    """Out over the grass, once round the waist on frame 13, up, and into the pattern: he leaves the hand on frame 27."""
    t = f - 1
    K = [(0, HOME_), (9, REACH), (12, SHUT), (14, SHUT), (22, LIFT), (26, TOSS), (29, TOSS), (36, HOME_)]
    w, d, palm, c = path_of(K, t)
    w = w + Z * 1.6 * sin(pi * smoothstep(0, 9, t)) * (t < 9)
    size = ease([(0, .05), (5, .9), (8, 1), (28, 1), (35, .05), (36, .05)], t)
    return sized(arm_pose(w, d, palm, c, leave=(0, -.7, 1), centre=0, spread=6 * (1 - c / 60)), size)


def throw(f):
    """Takes him back over the car, waits just long enough, and lets go on frame 13."""
    t = f - 1
    back = [V((.5, 3.2, 3.6)), V((.1, .9, .5)), V((0, -.4, 1)), 48]; high = [V((0, -2.6, 5.0)), V((0, -.75, .7)), V((0, -.7, .7)), 40]; far = [V((0, -6.4, 2.0)), V((0, -1, -.25)), V((0, -.25, -1)), 2]
    K = [(0, LIFT), (7, back), (9, back), (12, high), (15, far), (19, far), (27, HOME_)]
    w, d, palm, c = path_of(K, t)
    return sized(arm_pose(w, d, palm, c, leave=(0, -.45, 1), centre=0), ease([(0, 1), (19, 1), (26, .05), (27, .05)], t))


def sized(D, k):
    return {n: Matrix.Scale(max(.05, k), 4) @ M for n, M in D.items()}


# ---------------------------------------------------------------- the surfers' way through the air
def surfers_in_the_air():
    root = empty('JuggledSurfers')
    bones = {'root': ((0, 0, 0), (0, 0, .4), None)}
    for j in range(3):
        bones['surfer_%d' % (j + 1)] = ((0, 0, 0), (0, 0, .5), 'root')
    rig = armature('JuggledSurfers_Rig', bones, root)
    b = B()             # one tiny triangle per bone, so that every importer keeps the skeleton
    for j in range(3):
        b.bone = 'surfer_%d' % (j + 1); v0, f0 = len(b.v), len(b.f); b.fc([b.vt((0, 0, 0)), b.vt((.01, 0, 0)), b.vt((0, 0, .01))], 'cream'); b.close(v0, f0, -Y)
    b.make('JuggledSurfers_Mesh', None, rig=rig)

    def held(s, t):
        """Where the palm is, measured on the finished pose of the arm."""
        w, d, palm = hand_at(s, t % (2 * BEAT))
        return hold_of(juggling_pose(s, w, d, palm, 20))
    spots = {(s, t): held(s, t) for s in (-1, 1) for t in range(2 * BEAT)}

    def pose(f):
        D = {'root': I4}
        for j in range(3):
            q = f - 1 - j * BEAT; n = q // (3 * BEAT); t = q - n * 3 * BEAT       # n throws so far, t frames since the last one
            s = -1 if (j + 3 * n) % 2 == 0 else 1                                # the hand that threw him. Right starts
            fly = 3 * BEAT - DWELL
            if t < fly:
                a, c, u = spots[s, 0], spots[-s, 2 * BEAT - DWELL], t / fly
                p = a.lerp(c, u) + Z * 4 * 2.8 * u * (1 - u)
            else:
                p = spots[-s, (2 * BEAT - DWELL + t - fly) % (2 * BEAT)]
            # half a turn per throw plus one: he always lands lying across the palm, face to the driver
            u = smoothstep(-.1, 1.05, t / fly); turn = 90 + 540 * (n + u) * 1
            D['surfer_%d' % (j + 1)] = Matrix.Translation(p) @ Matrix.Rotation(radians(turn), 4, 'Y') @ Matrix.Rotation(pi, 4, 'Z')
        return D
    absclip(rig, 'Juggle_Surfers', 6 * BEAT + 1, pose)
    return root


# ---------------------------------------------------------------- the octopus on the car
def juggler():
    car = empty('Juggler'); car['socket'] = 'flat'
    chair = finished('more-weapons/giant-octopus.blend', ('Octopus_Chair',))['Octopus_Chair']
    chair.name = 'Juggler_Chair'; chair.parent = car; chair.matrix_parent_inverse = I4.copy(); chair.location = (0, 0, 0)
    bones = {'root': ((0, 0, 0), (0, 0, .1), None), 'body': ((0, .02, .20), (0, .02, .40), 'root'), 'head': ((0, .03, .40), (0, .06, .70), 'body'), 'lids': ((0, -.10, .56), (0, -.10, .66), 'head'),
             'eyes': ((0, -.09, .555), (0, -.19, .555), 'head'), 'hat': ((0, .06, .78), (0, .06, .98), 'head'), 'glasses': ((0, -.10, .70), (0, -.10, .78), 'head'), 'paper': ((0, -.18, .30), (0, -.18, .50), 'root'),
             'arm.L': ((.13, .0, .33), (.26, -.05, .40), 'body'), 'hand.L': ((.33, -.07, .55), (.34, -.09, .72), 'arm.L'), 'arm.R': ((-.13, .0, .33), (-.26, -.05, .40), 'body'), 'hand.R': ((-.33, -.07, .55), (-.34, -.09, .72), 'arm.R')}
    rig = armature('Juggler_Rig', bones, car); b = B()
    # four arms to stand on, curling over the edge of the canvas
    for s in (-1, 1):
        for pts in ([(s * .06, -.02, .24), (s * .13, -.12, .205), (s * .16, -.22, .235), (s * .13, -.30, .275), (s * .09, -.31, .325)], [(s * .08, .05, .24), (s * .17, .07, .215), (s * .245, .03, .235), (s * .285, -.04, .275), (s * .27, -.09, .325)]):
            P, r = tapered(pts, .062, .022)
            b.tube(P, r, 'octo', 9, ends=True, ws=[{'body': 1 - smoothstep(0, .5, i / len(P)), 'root': smoothstep(0, .5, i / len(P))} for i in range(len(P))])
    b.bone = 'body'
    b.ball((0, .03, .275), (.160, .150, .130), 'octo', 14, 8)
    for x, y in ((.15, .10), (-.15, .10)):          # sleeves of the two long arms, with a little of the same cloth
        d = V((x, y, .02)).normalized(); b.ball((x, y, .28), (.072, .072, .066), 'octodk', 10, 6); b.ring((0, 0, 0), .070, .020, 'a_sun', 14, 5, M=aim(V((x, y, .28)) + d * .035, d))
    # the ruff: a pleated ring that is higher at every other fold
    n = 72; rows = []
    v0, f0 = len(b.v), len(b.f)
    for i in range(n):
        t = tau * i / n; w = sin(12 * t); rows.append([b.vt((r_ * cos(t) * (1 + .03 * w * (q > 0)), .020 + r_ * (.74 if sin(t) > 0 else 1.) * sin(t) * (1 + .03 * w * (q > 0)), z + a * w)) for q, (r_, z, a) in enumerate(((.115, .372, .0), (.185, .366, .024), (.262, .345, .038), (.262, .328, .038), (.185, .344, .024), (.115, .350, .0)))])
    for i in range(n):
        for j in range(5):
            u0, u1 = (i % 12) / 12, (i % 12 + 1) / 12; v = (0, .62, 1, 1, .62, 0)
            b.fc([rows[i][j], rows[(i + 1) % n][j], rows[(i + 1) % n][j + 1], rows[i][j + 1]], 'a_ruff', [(u0, v[j]), (u1, v[j]), (u1, v[j + 1]), (u0, v[j + 1])])
    b.close(v0, f0)
    # head: the same soft bag, upright now
    AX = V((0, .13, 1)).normalized(); M = aim((0, .04, .44), AX, up=Y); b.bone = 'head'
    with b.on(M):
        b.loft([((0, 0, z), X * r, Y * r2) for z, r, r2 in ((-.09, 0, 0), (-.075, .115, .11), (.0, .165, .155), (.09, .176, .168), (.20, .205, .195), (.31, .205, .195), (.40, .155, .150), (.455, .075, .075), (.470, 0, 0))], 'ospots', 18, uv=lambda u, v: (.31 + .38 * abs(2 * u - 1), v), phase=9)
    for s in (-1, 1):
        c, d = V((s * .083, -.098, .560)), V((s * .16, -1, .10)).normalized()
        b.bone = 'eyes'; b.eye(c, (.079, .092), d, look=(0, .16), art='eye', n=18, flat=.6, rim=None)
        b.bone = 'head'; b.ring((0, 0, 0), (.080, .093), .012, 'octodk', 20, 6, M=aim(c - d * .004, d))
        b.bone = 'lids'; b.ball(c - d * .010, (.090, .070, .101), 'octo', 14, 6, rot=(-34, 0, 0), z0=.66)
        # brows as high as they go
        b.bone = 'lids'; b.tube([(s * .030, -.128, .690), (s * .085, -.120, .722), (s * .148, -.082, .700)], [(.010, .013), (.017, .020), (.007, .007)], 'octodk', 8, sm=2, ends=True)
    # a grin from ear to ear, if he had ears
    b.bone = 'head'
    sm = lambda x: -.128 + 1.35 * x * x
    top, low = [], []
    for i in range(15):
        x = -.098 + .196 * i / 14; q = 1 - (x / .098) ** 2; top.append((x, sm(x) - .004, .452 + .020 * (x / .098) ** 2)); low.append((x, sm(x) - .002 + .012 * q, .452 + .020 * (x / .098) ** 2 - .078 * q ** .7))
    v0, f0 = len(b.v), len(b.f); G = []
    for j in range(5):
        G.append([b.vt(V(a).lerp(V(c), j / 4) + V((0, .020 * sin(pi * j / 4) * (1 - (a[0] / .098) ** 2), 0))) for a, c in zip(top, low)])
    for j in range(4):
        for i in range(14):
            q = 1 - ((i - 6.5) / 7) ** 2; sw = 'tooth' if j == 0 else 'tongue' if j == 3 and q > .55 or j == 2 and q > .85 else 'mouth'
            b.fc([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], sw)
    b.close(v0, f0, -Y)
    b.tube([V(p) - Y * .004 for p in top] + [V(p) - Y * .004 for p in low[-2:0:-1]], .009, 'octodk', 6, closed=True, up=Y)
    # reading glasses, pushed up
    b.bone = 'glasses'
    for s in (-1, 1):
        b.ring((0, 0, 0), (.062, .056), .009, 'eqyel', 18, 5, M=aim((s * .070, -.150, .752), (s * .10, -.62, .75)))
        b.tube([(s * .130, -.135, .748), (s * .190, -.05, .735), (s * .205, .05, .725)], .008, 'eqyel', 5, sm=2)
    b.tube([(-.012, -.152, .752), (0, -.158, .758), (.012, -.152, .752)], .008, 'eqyel', 5)
    paper_hat(b, aim((0, .078, .795), V((0, .12, 1)), up=Y))
    # the paper as he held it until now
    b.bone = 'paper'
    for s in (-1, 1):
        with b.on(Matrix.Translation((0, -.215, .47)) @ Matrix.Rotation(radians(-10), 4, 'X') @ Matrix.Rotation(radians(s * -11), 4, 'Z')):
            x0, x1 = (0, .175) if s > 0 else (-.175, 0); b.prism([(x0, -.125), (x1, -.125), (x1, .125), (x0, .125)], .007, 'news', 'cream', .001, FRONT(), art=('news', -.175, -.125, .175, .125))
    for s, side in ((1, 'L'), (-1, 'R')):
        P, r = tapered([(s * .10, .02, .30), (s * .21, -.02, .31), (s * .30, -.06, .40), (s * .335, -.07, .55), (s * .32, -.09, .68), (s * .37, -.12, .75), (s * .42, -.13, .715)], .054, .020)
        ws = [{'body': 1 - smoothstep(0, .22, i / len(P)), 'arm.' + side: smoothstep(0, .22, i / len(P)) * (1 - smoothstep(.45, .65, i / len(P))), 'hand.' + side: smoothstep(.45, .65, i / len(P))} for i in range(len(P))]
        b.tube(P, r, 'octo', 9, ends=True, ws=ws)
        for i in range(4, len(P) - 2, 2):
            b.bone = ws[i]; d = V((-s * .75, -.62, .1)).normalized(); sucker(b, P[i] + d * r[i] * .92, d, r[i] * .42)
    b.make('Juggler_Mesh', None, rig=rig, sharp=60)
    empty('Arm_Spot', car, (0, .08, .25), size=.2)
    absclip(rig, 'Juggler_PaperDown', 45, paper_down)
    absclip(rig, 'Juggler_Juggle', 6 * BEAT + 1, conduct)
    return car


def paper_hat(b, M):
    """The hat every child can fold: a turned-up band with the headline, a triangle above it. Open below."""
    n = 24; v0, f0 = len(b.v), len(b.f)

    def round_(i, wide, deep, z, sharp=1.25):
        t = tau * i / n; a, c = sin(t), -cos(t)             # starts in front, runs to his left
        return V((wide * copysign(abs(a) ** .85, a), deep * copysign(abs(c) ** sharp, c), z))
    b.bone = 'hat'; b.on(M)
    lay = [(.262, .205, -.02), (.255, .200, .06), (.170, .120, .155), (.085, .055, .240), (.016, .010, .300)]
    G = [[b.vt(round_(i, *q)) for i in range(n)] for q in lay]
    face = lambda p: (max(.02, min(.98, .5 + p.x / .56)), max(.02, min(.98, (p.z + .02) / .32)))
    inv = b.M.inverted()
    for j in range(len(lay) - 1):
        for i in range(n):
            q = [G[j][i], G[j][(i + 1) % n], G[j + 1][(i + 1) % n], G[j + 1][i]]; uv = [face(inv @ b.v[k]) for k in q]
            if n // 4 <= i < 3 * n // 4:
                uv = [(1 - a, c) for a, c in uv]            # reads the right way round from behind, too
            b.fc(q, 'a_tri', uv)
    b.fc(G[-1], 'a_print')
    # the band stands off a little, so it throws a shadow
    lay = [(.255, .198, -.055), (.292, .228, -.050), (.305, .238, .062), (.290, .226, .066), (.262, .204, .02)]
    G = [[b.vt(round_(i, *q)) for i in range(n)] for q in lay]
    for j in range(len(lay) - 1):
        for i in range(n):
            q = [G[j][i], G[j][(i + 1) % n], G[j + 1][(i + 1) % n], G[j + 1][i]]
            if j == 1:
                h = (i + n // 4) % (n // 2) / (n // 2); g = h + 2 / n; b.fc(q, 'a_band', [(h, 0), (g, 0), (g, 1), (h, 1)])
            else:
                b.fc(q, 'a_print')
    b.M = b.stack.pop(); b.close(v0, f0)
    # turned-up corners
    with b.on(M):
        for s in (-1, 1):
            b.ball((s * .292, 0, .005), (.020, .045, .058), 'a_print', 8, 5)


def conduct(f):
    """One bob per throw. His head goes with the surfer who is flying, and each arm swings just before its long one throws."""
    t = f - 1; a = tau * t / (2 * BEAT); D = {}; beat = abs(cos(a))
    D['body'] = about((0, .02, .18), E3(0, 5 * sin(a), 0), Z * .020 * beat, 1)
    D['head'] = D['body'] @ about((0, .03, .40), E3(-5, 9 * sin(a - .5), 14 * sin(a - .3)))
    D['eyes'] = D['head'] @ about((0, -.075, .56), E3(-7 + 5 * cos(2 * a), 0, 13 * sin(a)))
    D['lids'] = D['head'] @ Matrix.Translation(Z * .006 * cos(2 * a))
    D['hat'] = D['head'] @ about((0, .07, .80), E3(4 * sin(2 * a), 5 * sin(a - 1.2), 0), Z * .016 * max(0, sin(2 * a - .4)))
    D['paper'] = about((0, -.18, .30), None, (0, 0, 0), .001)
    for s, side in ((1, 'L'), (-1, 'R')):
        w = sin(a + (0 if s < 0 else pi)); D['arm.' + side] = D['body'] @ about((s * .13, 0, .32), E3(10 * w, s * (-6 + 13 * w), 0)); D['hand.' + side] = D['arm.' + side] @ about((s * .335, -.07, .55), E3(-14 * w, s * (4 - 24 * cos(a + (0 if s < 0 else pi))), 0))
    return D


def paper_down(f):
    """Reads. Notices. Folds the paper into a hat, puts it on, and rises. Ends on frame 1 of Juggler_Juggle."""
    t = f - 1; E = conduct(1); up = ease([(0, 0), (20, .08), (29, 1.12), (33, .97), (37, 1), (44, 1)], t); wide = ease([(0, 0), (9, 0), (12, 1.25), (16, 1), (44, 1)], t)
    sit = lambda M: Matrix.Translation(-Z * .075 * (1 - up)) @ M; D = {n: sit(M) for n, M in E.items()}
    D['head'] = sit(Matrix.Translation(-Z * .03 * (1 - up)) @ E['head']); D['eyes'] = D['head'] @ E['head'].inverted() @ E['eyes']
    D['lids'] = D['head'] @ about((0, -.075, .56), E3(62 * (1 - wide), 0, 0))
    # glasses on his nose until the hat goes on
    g = 1 - smoothstep(10, 15, t); D['glasses'] = D['head'] @ about((0, -.150, .752), E3(-50 * g, 0, 0), (0, -.045 * g, -.205 * g))
    low = smoothstep(9, 14, t) * (1 - smoothstep(17, 21, t)); fold = smoothstep(17, 23, t); D['paper'] = about((0, -.21, .47), E3(24 * low, 0, 260 * fold), V((0, -.062 * (1 - fold) + .28 * fold, -.16 * low + .55 * fold)), max(.001, (1 - .55 * fold) * (t < 23)))
    pop = ease([(0, .001), (22.5, .001), (25, 1.22), (28, .92), (31, 1), (44, 1)], t); D['hat'] = D['head'] @ E['head'].inverted() @ E['hat'] @ about((0, .07, .80), E3(0, 0, 200 * (1 - smoothstep(22, 28, t))), (0, 0, 0), pop)
    for s, side in ((1, 'L'), (-1, 'R')):
        # both hands on the paper, then up with the hat, then ta-da
        h = 1 - smoothstep(20, 30, t); D['arm.' + side] = D['body'] @ E['body'].inverted() @ E['arm.' + side] @ about((s * .13, 0, .32), E3(27 * h, s * -2 * h, s * -22 * h)); D['hand.' + side] = D['arm.' + side] @ E['arm.' + side].inverted() @ E['hand.' + side] @ about((s * .335, -.07, .55), E3(34 * h, s * -20 * h, 0))
    return D


ONCE = ('PaperDown', 'Arm_Grab', 'Arm_Throw')
LODS = {'GrabArm_Mesh': (.50, .20)}
SMALL = {'GrabArm_Mesh': (.028, .085)}          # the suckers go in LOD2
KEEP = tuple('arm_%d' % (i + 1) for i in range(NB))     # so the long arm stays round


def build():
    collection('01 Juggler'); r = [juggler()]
    collection('02 Arm that grabs'); r += [grab_arm()]
    collection('03 Juggled surfers'); r += [surfers_in_the_air()]
    return r
