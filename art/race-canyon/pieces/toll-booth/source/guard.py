"""The dam's guard has a second job. The booth, his chair, and himself, in one skeleton, and his two clips.

His uniform is a front: from behind you see what he sleeps in."""
from base import *

SEAT = V((-1.9, .1, DECK)); HIP, WIDE, THIGH, SHIN, ANKLE = 1.45, .42, .72, .72, .20; CHEST, NECK = HIP + .60, HIP + 1.50; SHOULDER = V((.88, .02, HIP + 1.18)); UPPER, FORE = .78, .66; EYE = V((.31, -.62, NECK + .95)); R_EYE = .235
at0 = lambda x, y, z: SEAT + V((x, y, z)); SIGN = V((1.75, -.2, DECK + 6.35)); BUBBLE = at0(.24, -.98, NECK + .62)


def split(b, prof, n, front, back, M, turn=0.):
    """A lathe with two sides: what you see from the front and what you see from behind."""
    P = [(r * cos(tau * i / n), r * q * sin(tau * i / n), z) for r, z, q in prof for i in range(n)]; F, C = [], []
    for j in range(len(prof) - 1):
        for i in range(n): F.append([j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i]); C.append(back if sin(tau * (i + .5) / n) > .12 else front)
    F += [list(range(n))[::-1], [(len(prof) - 1) * n + i for i in range(n)]]; C += [back, front]; b.add(P, F, C, True, M, .004)


def booth(b):
    b.bone = 'root'; b.m = PAINT; wood = ('b9713a', 'c98246', 'a8632f')
    for i in range(9): b.box((-3.2 + .8 * i, 0, DECK - .10), (.77, 5.2, .20), wood[i % 3], None, .04)
    b.box((0, -2.5, DECK - .42), (7.3, .22, .5), '8a4c26', None, .05); b.box((0, 2.5, DECK - .42), (7.3, .22, .5), '8a4c26', None, .05)
    for x in (-3.2, 0, 3.2):
        for y in (-2.2, 2.2): b.box((x, y, DECK - 1.75), (.42, .42, 3.2), '8a4c26', None, .06)
    for i in range(3): b.box((-2.2, -2.85 - .42 * i, DECK - .45 - .45 * i), (2.0, .46, .16), wood[i], None, .04)
    # the hut: the guard house from the dam, one size smaller
    x0, x1, y0, y1 = .35, 3.25, -1.35, 1.75; mid = V(((x0 + x1) / 2, (y0 + y1) / 2, 0))
    for i in range(6): x = x0 + (x1 - x0) * (i + .5) / 6; b.box((x, mid.y, DECK + .85), ((x1 - x0) / 6 - .01, y1 - y0, 1.7), 'ff7a2f' if i % 2 else 'fff1d8', None, .04); b.box((x, mid.y, DECK + 3.75), ((x1 - x0) / 6 - .01, y1 - y0, .7), 'ff7a2f' if i % 2 else 'fff1d8', None, .04)
    for x in (x0 + .12, x1 - .12):
        for y in (y0 + .12, y1 - .12): b.box((x, y, DECK + 2.5), (.24, .24, 2.0), CREAM, None, .04)
    b.box((mid.x, y1 - .1, DECK + 2.5), (x1 - x0 - .2, .1, 2.0), '2c5468', None, .02); b.box((mid.x, y0 - .22, DECK + 1.74), (x1 - x0 + .4, .75, .14), TEAL, None, .05)
    roof = [(1.0, 0.), (1.12, .10), (1.12, .30), (.75, .95), (.16, 1.55), (.0, 1.62)]; b.add([(mid.x + r * sx * 1.72, mid.y + r * sy * 1.85, DECK + 4.1 + z) for r, z in roof for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i] for j in range(len(roof) - 1) for i in range(4)] + [[3, 2, 1, 0]], [c for c in ('1c8f88', '1c8f88', '23a79c', '1c8f88', '23a79c') for _ in range(4)] + ['1c8f88'], False, None, .02)
    b.box((mid.x, y0 - .10, DECK + .86), (2.7, .14, 1.25), NAVY2, None, .05); b.letters('TOLL', .62, 'ffd35a', lambda x, y, z: V((mid.x + x, y0 - .18 - z, DECK + 1.08 + y)), .04, res=2, fit=None); b.letters('1 SHELL', .34, CREAM, lambda x, y, z: V((mid.x + x, y0 - .18 - z, DECK + .53 + y)), .04, res=2, fit=None)
    b.ball((mid.x - .75, y0 - .3, DECK + 1.95), (.30, .24, .20), PINK, 12, 7); [b.tube([(mid.x - .75, y0 - .26, DECK + 1.80), (mid.x - .75 + .30 * sin(a), y0 - .36 - .14 * cos(a), DECK + 1.95 + .15 * cos(a))], .035, 5, 'ff9fbf') for a in (-.9, -.45, 0, .45, .9)]       # somebody has paid once
    b.lathe([(.20, 0), (.24, .05), (.24, .42), (.19, .42), (.18, .3)], 12, [TEAL, CREAM, TEAL, TEAL], at(mid.x + .7, y0 - .3, DECK + 1.81))
    # a sign that turns over: asleep on one side, awake on the other
    for k in (-1, 1): b.tube([(SIGN.x + k * 2.45, SIGN.y, DECK + 4.4), (SIGN.x + k * 2.45, SIGN.y, SIGN.z + .1)], .09, 8, NAVY2); b.ball((SIGN.x + k * 2.45, SIGN.y, SIGN.z + .12), .15, GOLD2, 10, 6)
    b.tube([(SIGN.x - 2.45, SIGN.y, DECK + 4.45), (SIGN.x + 2.45, SIGN.y, DECK + 4.45)], .10, 8, NAVY2); b.bone = 'sign'; b.d = -1 if b.level < 2 else 0; b.box(SIGN, (4.7, .16, 1.15), CREAM, None, .05); b.box(SIGN, (4.5, .20, .95), NAVY2, None, .04)
    b.letters('GUARD: ASLEEP', .62, 'ffd35a', lambda x, y, z: SIGN + V((x, -.11 - z, y)), .035, res=2, fit=None); T = Matrix.Translation(SIGN) @ rot('X', 180); b.letters('GUARD: AWAKE', .64, '8ff0a4', lambda x, y, z: T @ V((x, -.11 - z, y)), .035, res=2, fit=None); b.d = 0
    # his stool
    b.bone = 'root'; b.m = PAINT; o = at0(0, .28, 0); b.lathe([(.62, .82), (.70, .88), (.70, 1.0), (.62, 1.08)], 18, [TEAL, TEAL, '3bb5a9'], Matrix.Translation(o))
    for a in range(4): c, s = cos(tau * (a + .5) / 4), sin(tau * (a + .5) / 4); b.tube([o + V((.35 * c, .35 * s, .86)), o + V((.62 * c, .62 * s, 0))], .075, 7, '8a4c26')


def person(b):
    b.m = PAINT; I = Matrix.Translation(SEAT); front = lambda c: c
    for k, s in ((1, 'L'), (-1, 'R')):                   # legs: uniform in front, long johns behind
        x = k * WIDE; knee = HIP - THIGH; b.bone = lambda p: (lambda t: {'thigh.' + s: t, 'shin.' + s: 1 - t} if 0 < t < 1 else {'thigh.' + s if t >= 1 else 'shin.' + s: 1.})(ease((p.z - SEAT.z - knee + .14) / .28))
        split(b, [(.19, ANKLE + .02, 1), (.24, ANKLE + .1, 1), (.25, knee - .2, 1), (.27, knee - .08, 1), (.28, knee, 1), (.29, knee + .08, 1), (.32, knee + .3, 1), (.36, HIP - .05, 1), (.25, HIP + .15, 1)], 16, NAVY, JOHNS, I @ at(x, 0, 0))
        b.bone = 'foot.' + s; b.ball(at0(x, -.16, .15), (.25, .42, .17), '2f8f8a' if k > 0 else GOLD2, 12, 7); k > 0 and b.ball(at0(x + .07, -.52, .17), (.10, .09, .09), SKIN, 9, 5)       # odd socks. One has a hole
    b.bone = lambda p: (lambda t: {'hips': 1 - t, 'chest': t} if 0 < t < 1 else {'hips' if t <= 0 else 'chest': 1.})(ease((p.z - SEAT.z - CHEST + .3) / .6))
    split(b, [(.45, HIP - .28, .9), (.74, HIP - .16, .92), (.92, HIP + .12, .95), (.98, HIP + .45, .97), (.92, HIP + .85, .92), (.74, HIP + 1.2, .85), (.46, HIP + 1.45, .85), (.30, HIP + 1.58, .9)], 28, NAVY, JOHNS, I)
    for z in (.18, .55, .92): r = {.18: .90, .55: .95, .92: .84}[z]; b.ball(at0(0, -r - .0, HIP + z), (.075, .05, .075), GOLD2, 9, 5)
    b.bone = 'hips'; b.torus(.955, .055, NAVY2, I @ at(0, 0, HIP + .22) @ scale(1, .95, 1), 28, 7, 185, 355); b.box(at0(0, -.93, HIP + .22), (.30, .09, .24), GOLD2, None, .03)
    # behind: a flap with two buttons, and bows that hold the front in place
    f = lambda x, z: at0(x, .905 * sqrt(max(0., 1 - (x / .97) ** 2)) * (.93 if z < .1 else .97) + .05, HIP + z); n = 6; P = [f(-.48 + .96 * i / n, z) + V((0, .02 + (.10 if z < -.1 else 0), 0)) for z in (-.17, .08, .34) for i in range(n + 1)]; b.add(P, [[j * (n + 1) + i + 1, j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1] for j in range(2) for i in range(n)], 'c23a31', True)
    rim = [f(-.48, .34), f(-.48, .08), f(-.48, -.17) + V((0, .1, 0)), f(-.24, -.17) + V((0, .11, 0)), f(0, -.17) + V((0, .11, 0)), f(.24, -.17) + V((0, .11, 0)), f(.48, -.17) + V((0, .1, 0)), f(.48, .08), f(.48, .34), f(.24, .34), f(0, .34), f(-.24, .34), f(-.48, .34)]; b.tube([p + V((0, .03, 0)) for p in rim], .035, 6, CREAM)
    for k in (-1, 1): b.ball(f(k * .36, .25) + V((0, .06, 0)), (.085, .05, .085), CREAM, 10, 6)
    for z, r in ((.62, .95), (1.02, .78)):
        b.bone = 'chest'; o = at0(0, r + .02, HIP + z)
        for k in (-1, 1): b.tube([o + V((k * .55, -.22, 0)), o + V((k * .25, -.02, .01)), o], .032, 6, CREAM); b.ball(o + V((k * .13, .03, .04)), (.12, .04, .07), CREAM, 9, 5, None); b.tube([o + V((0, .03, 0)), o + V((k * .10, .07, -.22))], .028, 6, CREAM)
    for k, s in ((1, 'L'), (-1, 'R')):                   # arms, straight out
        o = at0(k * SHOULDER.x, SHOULDER.y, SHOULDER.z); X_ = V((k, 0, 0)); b.bone = lambda p: (lambda t: {'arm.' + s: 1 - t, 'fore.' + s: t} if 0 < t < 1 else {'arm.' + s if t <= 0 else 'fore.' + s: 1.})(ease((abs(p.x - SEAT.x) - SHOULDER.x - UPPER + .14) / .28))
        b.ball(o, (.29, .29, .29), NAVY, 14, 9); b.tube([o - X_ * .05, o + X_ * .02, o + X_ * UPPER * .5, o + X_ * (UPPER - .1), o + X_ * UPPER, o + X_ * (UPPER + .1), o + X_ * (UPPER + FORE * .85)], [.27, .27, .23, .21, .21, .20, .19], 12, NAVY); b.bone = 'fore.' + s; b.tube([o + X_ * (UPPER + FORE * .62), o + X_ * (UPPER + FORE * .92)], .225, 12, GOLD2); h = o + X_ * (UPPER + FORE + .12)
        b.ball(h, (.22, .20, .13), CREAM, 12, 7); [b.tube([h + V((k * .12, y, 0)), h + V((k * .30, y * 1.15, 0)), h + V((k * .44, y * 1.1, -.0))], [.065, .062, .05], 7, CREAM) for y in (-.13, -.045, .045, .13)]; b.tube([h + V((0, -.12, 0)), h + V((k * .12, -.28, .02))], [.065, .05], 7, CREAM)


def head(b):
    b.bone = 'head'; b.m = PAINT; H = at0(0, 0, NECK + .78); dark = mix(SKIN, '8a4a30', .12); b.ball(H + V((0, .02, 0)), (.80, .74, .82), SKIN, 24, 15); b.ball(H + V((0, -.18, -.40)), (.60, .55, .42), SKIN, 18, 9)
    for k in (-1, 1): b.ball(H + V((k * .80, .08, -.02)), (.15, .20, .26), SKIN, 10, 7); b.ball(H + V((k * .89, .01, -.02)), (.09, .11, .15), BLUSH, 8, 5); b.ball(H + V((k * .47, -.55, -.24)), (.20, .10, .14), BLUSH, 10, 5); b.ball(H + V((k * .12, -.80, -.10)), (.09, .11, .08), SKIN, 8, 5)
    b.ball(H + V((0, -.86, -.06)), (.18, .21, .17), SKIN, 14, 9)
    for k in (-1, 1): b.tube([H + V((k * .04, -.80, -.25)), H + V((k * .22, -.80, -.30)), H + V((k * .42, -.66, -.22))], [.09, .10, .03], 8, '6b4a34')          # a moustache that sleeps too
    b.bone = 'mouth'; m = H + V((0, -.70, -.46)); b.ball(m, (.17, .10, .14), '4a1420', 14, 8); b.ball(m + V((0, -.05, -.07)), (.10, .05, .045), 'ff8f8f', 8, 4)
    for k, s in ((1, 'L'), (-1, 'R')):
        p = at0(k * EYE.x, EYE.y, EYE.z); b.even = True; b.m = RUBBER; b.bone = 'eye.' + s; b.eye(p, R_EYE, V((-k * .08, -1, 0)), '3a7f9a', 16); b.m = PAINT; b.bone = 'lid.' + s; n, q, R = 16, 5, R_EYE * 1.17; K = Matrix.Translation(p) @ rot('X', 90); P = [(0, 0, R)] + [(R * sin(pi / 2 * j / q) * cos(tau * i / n), R * sin(pi / 2 * j / q) * sin(tau * i / n), R * cos(pi / 2 * j / q)) for j in range(1, q + 1) for i in range(n)] + [(R * .9 * cos(tau * i / n), R * .9 * sin(tau * i / n), 0) for i in range(n)]
        b.add(P, [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n] for j in range(q) for i in range(n)], dark, True, K, .004); e = [p + V((R * .92 * cos(a), -R * 1.0 * (1 - .55 * cos(a) ** 2), R * .30 * sin(a) - .02)) for a in [pi + pi * j / 8 for j in range(9)]]; b.tube(e, .024, 5, '2a2230')
        b.even = False; b.bone = 'brow.' + s; b.tube([p + V((k * x, -.16 + .1 * abs(x), .33 + z)) for x, z in ((-.18, -.03), (0, .05), (.22, -.02))], [.05, .075, .045], 7, '6b4a34')
    b.bone = 'cap'; C = Matrix.Translation(H + V((0, .06, .52))) @ rot('X', 5); n = 24; ring = [(.76, .02), (.80, .06), (.80, .30), (.98, .46), (.96, .58), (.70, .66), (.05, .68)]; b.lathe(ring, n, [NAVY2, GOLD2, NAVY, '3d6a82', NAVY, NAVY], C)
    A = [-1.05 + 2.1 * q / 10 for q in range(11)]; P = [C @ V((.74 * sin(a) * f, -.72 * cos(a) * f - (f - 1) * .25, .08 - (f - 1) * .16 + t)) for t in (0, .05) for f in (1., 1.42) for a in A]; b.add(P, [[q, q + 1, q + 12, q + 11] for q in range(10)] + [[22 + q, 33 + q, 34 + q, 23 + q] for q in range(10)] + [[11 + q, 12 + q, 34 + q, 33 + q] for q in range(10)], NAVY2, True, None, .004); b.ball(C @ V((0, -.95, .42)), (.17, .07, .19), GOLD2, 12, 7); b.ball(C @ V((0, -1.0, .42)), (.08, .05, .10), ORANGE, 8, 5)
    b.m = RUBBER; b.bone = 'bubble'; b.ball(BUBBLE + V((0, -.42, .0)), .42, 'a9e8ea', 18, 11); b.ball(BUBBLE + V((-.14, -.75, .20)), (.09, .06, .09), WHITE, 8, 5); b.m = PAINT
    for i in range(3): b.bone = 'z%d' % (i + 1); b.d = -1 if b.level < 2 else 1; o = at0(.9, -.3, NECK + 1.9); z = 1.25; b.letters('Z', z, 'fdf6e3', lambda x, y, q: o + V((x, -q, y)), .16, res=2, fit=None); b.d = 0
    b.bone = 'scrap'; w = .55; b.add([at0(x * w, y * w * .7, 0) for x, y in ((-1, -1), (.2, -1.2), (1, -.7), (.8, .9), (-.1, .7), (-.9, 1))], [[0, 1, 2, 3, 4, 5], [5, 4, 3, 2, 1, 0]], [CREAM, CORAL_], False); b.box(at0(.05, 0, .012), (.5, .16, .02), 'd9361f', None, 0)
CORAL_ = 'efe2c6'


def build(b): booth(b); person(b); head(b); b.d = 0; b.soften(.45, .8)


BONES = {'root': ((0, 0, 0), None), 'sign': (SIGN, 'root'), 'hips': (at0(0, 0, HIP), 'root'), 'chest': (at0(0, 0, CHEST), 'hips'), 'head': (at0(0, 0, NECK), 'chest'), 'mouth': (at0(0, -.70, NECK + .32), 'head'), 'cap': (at0(0, .06, NECK + 1.35), 'head'), 'bubble': (BUBBLE, 'head'), 'scrap': (at0(0, 0, 0), 'root')}
for i_ in range(3): BONES['z%d' % (i_ + 1)] = (at0(.9, -.3, NECK + 1.9), 'root')
for k_, s_ in ((1, 'L'), (-1, 'R')):
    BONES.update({'thigh.' + s_: (at0(k_ * WIDE, 0, HIP), 'hips'), 'shin.' + s_: (at0(k_ * WIDE, 0, HIP - THIGH), 'thigh.' + s_), 'foot.' + s_: (at0(k_ * WIDE, 0, ANKLE), 'shin.' + s_), 'arm.' + s_: (at0(k_ * SHOULDER.x, SHOULDER.y, SHOULDER.z), 'chest'), 'fore.' + s_: (at0(k_ * (SHOULDER.x + UPPER), SHOULDER.y, SHOULDER.z), 'arm.' + s_),
                  'eye.' + s_: (at0(k_ * EYE.x, EYE.y, EYE.z), 'head'), 'lid.' + s_: (at0(k_ * EYE.x, EYE.y, EYE.z), 'head'), 'brow.' + s_: (at0(k_ * EYE.x, EYE.y - .16, EYE.z + .33), 'head')})


# ---- posing
def leg(rig, H, s, x, y, z, pitch=0., yaw=0.):
    """Stands the ankle on a place seen from his seat, in his own turned space, with the knee in front."""
    k = 1 if s == 'L' else -1; q = H.inverted() @ at0(x, y, z + ANKLE) - at0(k * WIDE, 0, HIP); d = min(q.length, (THIGH + SHIN) * .999); a = degrees(atan2(-q.y, -q.z)); c = degrees(acos(clamp((THIGH ** 2 + d * d - SHIN ** 2) / (2 * THIGH * d), -1, 1))); e = degrees(acos(clamp((THIGH ** 2 + SHIN ** 2 - d * d) / (2 * THIGH * SHIN), -1, 1))); side = degrees(atan2(q.x, hypot(q.y, q.z))) * .9
    t = -(a + c); u = 180 - e; move(rig, 'thigh.' + s, turn=(('X', t), ('Y', -side))); move(rig, 'shin.' + s, turn=(('X', u),)); move(rig, 'foot.' + s, turn=(('X', -(t + u) + pitch),))
def body(rig, down=0., fwd=0., turn=0., lean=0., roll=0., chest=0., chest_r=0., shift=(0, 0), squash=1.):
    T = (shift[0], shift[1] - fwd, -down); move(rig, 'hips', turn=(('Y', roll), ('X', lean), ('Z', turn)), shift=T); move(rig, 'chest', turn=(('X', chest), ('Y', chest_r)), size=(1 / sqrt(squash), 1 / sqrt(squash), squash))
    h = at0(0, 0, HIP); return Matrix.Translation(h + V(T)) @ rot('Z', turn) @ rot('X', lean) @ rot('Y', roll) @ Matrix.Translation(-h)
def arm(rig, s, up=0., fwd=0., fore=0., fore_fwd=0., twist=0.): k = 1 if s == 'L' else -1; move(rig, 'arm.' + s, turn=(('X', twist), ('Y', -k * up), ('Z', -k * fwd))); move(rig, 'fore.' + s, turn=(('Y', -k * fore), ('Z', -k * fore_fwd)))
def face(rig, lids=0., x=0., brow=0., mouth=(.8, 1, .55), one=None):
    for k, s in ((1, 'L'), (-1, 'R')): o = one if one is not None and s == 'L' else lids; move(rig, 'eye.' + s, turn=(('Z', x),)); move(rig, 'lid.' + s, turn=(('X', -118 * o),)); move(rig, 'brow.' + s, shift=(0, 0, brow))
    move(rig, 'mouth', size=mouth)
