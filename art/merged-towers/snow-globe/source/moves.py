"""How everything moves. world(clip, frame) gives every bone its place on the tower; rig.py turns that into keys.

The parts are modelled in the pose of STAND. Angles in degrees, metres, Z up, front -Y.
"""
import random
from functools import lru_cache
from math import cos, exp, pi, radians, sin, tau

from mathutils import Matrix, Quaternion, Vector as V

LENGTH = {'SnowGlobe_Idle': 180, 'SnowGlobe_Attack': 195, 'SnowGlobe_KnockedOut': 50}     # last frame is this + 1

# ---- where things stand
PENGUIN = Matrix.Translation((-11.6, 0, 0)) @ Matrix.Rotation(radians(9), 4, 'Z')          # both look a little towards the globe
GUSTO = Matrix.Translation((11.6, 0, 0)) @ Matrix.Rotation(radians(-9), 4, 'Z')
CENTRE, R = V((0, 0, 11.1)), 6.8                                                             # the globe
HOLE = 28                                                                                  # half the opening angle at its top
FLOOR = -4.6                                                                               # the ground inside, below the centre
NECK, BEAK = V((0, 0, 8.01)), V((0, -2.51, 10.96))                                         # of the penguin
HEAD = V((0, 0, 11.53))
YAW, NOD, FAN = V((0, 0, 4.93)), V((0, 0, 5.53)), V((0, 0, 9.68))                          # of Gusto
MOUSTACHE = FAN + V((0, -1.75, 3.12))
TAIL = V((1.349, .163, 5.0))
POM = V((0, 0, 8.75))                                                                      # on the hat, from the centre of the globe
KEY = V((4.05, -4.05, 2.7))
TAG = V((3.15, -4.22, -4.3))                                                               # its string, from the centre of the globe
JOINTS = 10                                                                                # of each arm
RIDERS, FIRST, GAP, FLY = 10, 18, 2.6, 30                                                  # the first one leaves the ground at frame 18
SIZE = 1.3                                                                                 # glass makes everything look bigger, so in there they are
SHUT, OPEN = 80, 134                                                                       # the hat is on, the hat is off again


def eye(side):
    """The penguin's eye: middle of the eye, middle of the pupil, and the axes across, up and out."""
    d = V((side, 0, 0))
    n = (V((0, -1, 0)) * .942 + d * .336).normalized()
    u = V((0, 0, 1)).cross(n)
    q = HEAD + d * 1.026 + V((0, -1.767, -.052)) + n * .519 + V((0, 0, .493)) + d * .103
    return q, q + n * .354 - u * side * .065 - V((0, 0, .144)), u, V((0, 0, 1)), n


def fan_eye(side):
    p = FAN + V((side * 1.08, -.98, 3.98))
    n = (V((0, -1, 0)) + V((side * .1, 0, .2))).normalized()
    u = V((0, 0, 1)).cross(n).normalized()
    return p, u, n.cross(u), n


def turn(x=0, y=0, z=0):
    return Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(y), 4, 'Y') @ Matrix.Rotation(radians(x), 4, 'X')


def about(axis, degrees):
    return Matrix.Rotation(radians(degrees), 4, axis)


def move(p):
    return Matrix.Translation(V(p))


def grip(at, out, fingers):
    """A mitten that lies on something: its palm on the point `at`, `out` points away from the surface."""
    y = V(out).normalized()
    z = V(fingers)
    z = (z - y * z.dot(y)).normalized()
    m = Matrix((y.cross(z), y, z)).transposed()
    return Matrix.Translation(V(at) - m @ V((0, -.42, 1.55))) @ m.to_4x4()


# ---- keys: channel -> [(frame, value), ...], eased in between
STAND = dict(
    box=(0, 0, 0), hop=0., head=(2, 0, 0), beak=0., lid=0., look=(0, 0),                   # the penguin. lid 0 is his own sleepy look, 1 is wide awake, -1 is closed
    yaw=0., nod=0., rotor=0., brow=0., brow_roll=0., shut=0., gaze=(0, 0), whisk=0., puff=0., tail=(0, 0, 0),
    at=(0, 0, 0), roll=0., pitch=0., spin=0., hat=0., hat_at=(-4.9, -.6, 4.6), hat_turn=(0, -34, 0), snow_a=0., snow_b=0., storm=0., key=0., tag=(0, 0, 0), wind=0.)
S = 'SnowGlobe_'


def shaking():
    """Up, down, up, down, like a cocktail. Then he throws it."""
    up, side, roll, tag = [(1, (0, 0, 0)), (74, (0, 0, 0)), (SHUT, (0, 0, -.12)), (84, (0, 0, 0))], [], [(1, 0), (SHUT, 0)], [(1, (0, 0, 0)), (SHUT, (0, 0, 0))]
    for k in range(5):
        s = 1 if k % 2 else -1
        up += [(87 + 5 * k, (.30 * s, -.4, 3.0)), (89.5 + 5 * k, (-.15 * s, -.4, .9))]
        roll += [(87 + 5 * k, 15 * s), (89.5 + 5 * k, -6 * s)]
        tag += [(87 + 5 * k, (30, 0, 25 * s)), (89.5 + 5 * k, (-10, 0, -20 * s))]
    up += [(118, (0, -.6, 6.9)), (127, (0, -.6, 1.3)), (OPEN, (0, -1.6, 2.9)), (141, (0, -2.2, 3.1)), (145, (0, -2.0, 2.6)), (149, (0, -2.2, 3.2)), (153, (0, -2.0, 2.6)), (164, (0, 0, .9)), (171, (0, 0, 0)), (196, (0, 0, 0))]
    roll += [(110, 0), (125, 360), (196, 360)]
    tag += [(118, (60, 0, 0)), (127, (0, 0, 0)), (141, (-60, 0, 0)), (164, (20, 0, 0)), (172, (-12, 0, 0)), (180, (0, 0, 0)), (196, (0, 0, 0))]
    return up, roll, tag


UP, ROLL, SWING = shaking()
TABLE = {
    S + 'Idle': dict(
        head=[(1, (2, 0, 0)), (28, (2, 0, 0)), (44, (5, 0, 24)), (104, (5, 0, 24)), (126, (1, 0, -8)), (156, (1, 0, -8)), (181, (2, 0, 0))],
        look=[(1, (0, 0)), (30, (0, 0)), (38, (.13, -.05)), (104, (.13, -.05)), (116, (-.10, .04)), (150, (-.10, .04)), (172, (0, 0)), (181, (0, 0))],
        lid=[(1, 0), (20, 0), (24, -1), (29, 0), (56, 0), (66, .35), (92, .35), (102, 0), (140, 0), (150, -.55), (168, -.5), (181, 0)],
        box=[(1, (0, 0, 0)), (90, (0, .5, 0)), (181, (0, 0, 0))],
        roll=[(1, 0), (56, 0), (64, 5), (70, -6), (76, 4), (82, -2), (88, 0), (181, 0)],                       # bored, he gives it a little jiggle
        tag=[(1, (0, 0, 0)), (58, (0, 0, 0)), (66, (0, 0, 16)), (74, (0, 0, -18)), (82, (0, 0, 12)), (92, (0, 0, -7)), (104, (0, 0, 3)), (118, (0, 0, 0)), (181, (0, 0, 0))],
        yaw=[(1, 0), (50, 7), (80, 7), (130, -9), (160, -9), (181, 0)], nod=[(1, 0), (45, -3), (90, 1), (135, -2), (181, 0)],
        gaze=[(1, (0, 0)), (40, (0, 0)), (48, (-.17, -.06)), (96, (-.17, -.06)), (106, (.10, .02)), (150, (.10, .02)), (162, (0, 0)), (181, (0, 0))],
        brow=[(1, 0), (48, .16), (96, .16), (108, 0), (181, 0)], shut=[(1, 0), (124, 0), (127, 1), (131, 0), (181, 0)], whisk=[(1, 0), (60, 5), (66, -4), (72, 5), (78, 0), (150, -3), (181, 0)],
        tail=[(1, (0, 0, 0)), (45, (4, 0, 8)), (90, (-3, 0, -6)), (135, (3, 0, 7)), (181, (0, 0, 0))],
        rotor=[(1, 0), (181, -1080)], snow_a=[(1, 0), (181, 120)], snow_b=[(1, 0), (181, -120)], key=[(1, 0), (181, 180)]),
    S + 'Attack': dict(
        # awake at last. Hat off, everybody in, hat on, and shake
        lid=[(1, 0), (6, 1), (16, .8), (76, .55), (SHUT, 1), (150, 1), (166, .5), (182, -.7), (189, -.7), (196, 0)],
        head=[(1, (2, 0, 0)), (7, (-4, 0, 6)), (16, (4, 0, 22)), (40, (7, 0, 16)), (66, (-4, 0, 30)), (76, (-2, 0, 30)), (SHUT, (8, 0, 26)), (87, (-8, 0, 24)), (89.5, (6, 0, 24)), (92, (-8, 0, 24)), (94.5, (6, 0, 24)), (97, (-8, 0, 24)), (99.5, (6, 0, 24)),
              (102, (-8, 0, 24)), (104.5, (6, 0, 24)), (107, (-8, 0, 24)), (110, (8, 0, 22)), (117, (-17, 0, 30)), (127, (9, 0, 22)), (OPEN, (0, 0, 24)), (141, (8, 0, 30)), (156, (9, 0, 30)), (170, (0, 0, 10)), (180, (-5, 0, -4)), (196, (2, 0, 0))],
        look=[(1, (0, 0)), (10, (.12, .05)), (40, (.1, -.12)), (66, (.13, .13)), (SHUT, (.13, .02)), (110, (.13, 0)), (117, (.12, .17)), (127, (.12, 0)), (141, (.13, -.13)), (160, (.13, -.1)), (176, (0, 0)), (196, (0, 0))],
        box=[(1, (0, 0, 0)), (8, (0, -2, 0)), (16, (0, 1, 0)), (SHUT - 3, (0, -2, 0)), (SHUT, (0, 3, 0)), (87, (0, -2, 0)), (89.5, (0, 2, 0)), (92, (0, -2, 0)), (94.5, (0, 2, 0)), (97, (0, -2, 0)), (99.5, (0, 2, 0)), (102, (0, -2, 0)), (104.5, (0, 2, 0)), (107, (0, -2, 0)),
             (110, (0, 3, 0)), (115, (0, -3, 0)), (127, (0, 3, 0)), (OPEN, (0, 0, 0)), (142, (3, 2, 0)), (156, (3, 2, 0)), (170, (0, 0, 0)), (196, (0, 0, 0))],
        hop=[(1, 0), (SHUT, 0), (87, .16), (89.5, 0), (92, .16), (94.5, 0), (97, .16), (99.5, 0), (102, .16), (104.5, 0), (107, .16), (110, 0), (115, .4), (120, 0), (196, 0)],
        hat=[(1, 0), (4, 0), (15, 1), (72, 1), (SHUT, 0), (128, 0), (OPEN + 3, 1), (164, 1), (173, 0), (196, 0)],
        at=UP, roll=ROLL, tag=SWING, pitch=[(1, 0), (128, 0), (141, 116), (145, 106), (149, 120), (153, 108), (156, 110), (168, 0), (196, 0)],
        # Gusto takes a very deep breath
        nod=[(1, 0), (10, -11), (14, -12), (20, 9), (50, 8), (66, 2), (80, -6), (110, -4), (118, -12), (127, 2), (141, 4), (158, 2), (174, -7), (196, 0)],
        yaw=[(1, 0), (10, 14), (20, -34), (50, -34), (66, -26), (84, -12), (141, -14), (160, -8), (196, 0)],
        puff=[(1, 0), (10, 1), (15, 1.1), (20, .2), (60, .3), (72, 0), (196, 0)], brow=[(1, 0), (10, .42), (20, -.06), (60, 0), (80, .3), (110, .1), (118, .45), (130, .1), (174, .3), (196, 0)],
        brow_roll=[(1, 0), (10, -6), (20, 12), (60, 10), (80, 0), (196, 0)], shut=[(1, 0), (8, 0), (12, .5), (16, .5), (20, 0), (166, 0), (174, .75), (186, .75), (196, 0)],
        gaze=[(1, (0, 0)), (20, (-.08, -.14)), (50, (-.12, 0)), (72, (-.17, .10)), (110, (-.17, .06)), (118, (-.14, .17)), (127, (-.17, 0)), (142, (-.14, -.12)), (166, (0, 0)), (196, (0, 0))],
        whisk=[(1, 0), (10, -14), (19, 10), (24, 26), (28, 18), (32, 26), (36, 18), (40, 26), (44, 18), (48, 26), (52, 18), (60, 14), (72, 0), (87, 8), (92, -5), (97, 8), (102, -5), (107, 8), (118, -8), (127, 8), (136, 0), (172, -9), (184, -9), (196, 0)],
        tail=[(1, (0, 0, 0)), (10, (0, 0, -24)), (22, (12, 0, 26)), (34, (4, 0, 18)), (46, (14, 0, 26)), (60, (4, 0, 14)), (90, (0, 0, 0)), (196, (0, 0, 0))],
        rotor=[(1, 0), (12, 110), (22, -260), (60, -3300), (90, -4900), (196, -6120)], wind=[(1, 0), (17, 0), (30, 1), (58, 1), (74, 0), (196, 0)],
        snow_a=[(1, 0), (SHUT, 60), (110, 600), (127, 900), (160, 1240), (196, 1320)], snow_b=[(1, 0), (SHUT, -50), (110, -500), (127, -800), (160, -1130), (196, -1200)],
        storm=[(1, 0), (SHUT - 2, 0), (90, 1), (134, 1), (146, .4), (156, 0), (196, 0)], key=[(1, 0), (30, 0), (170, 1800), (196, 1800)]),
    S + 'KnockedOut': dict(
        lid=[(1, 0), (4, 1), (12, 1), (20, -.6), (24, -.3), (32, -1), (51, -1)], head=[(1, (2, 0, 0)), (6, (-9, 0, 4)), (12, (-4, 0, -6)), (24, (13, -10, -6)), (30, (10, -9, -6)), (51, (12, -10, -6))], look=[(1, (0, 0)), (8, (.1, .1)), (14, (-.1, .1)), (22, (0, -.1)), (51, (0, -.1))],
        box=[(1, (0, 0, 0)), (6, (-2, 0, 0)), (22, (2, -2.4, 0)), (30, (1, -1.6, 0)), (51, (1.4, -2, 0))], beak=[(1, 0), (24, 14), (51, 14)],
        yaw=[(1, 0), (10, -10), (28, 12), (51, 14)], nod=[(1, 0), (7, -11), (26, 13), (33, 9), (51, 11)], brow=[(1, 0), (6, .45), (26, -.28), (51, -.30)], brow_roll=[(1, 0), (26, -16), (51, -16)], shut=[(1, 0), (10, 0), (24, 1), (51, 1)],
        whisk=[(1, 0), (6, 18), (26, -24), (34, -16), (51, -20)], tail=[(1, (0, 0, 0)), (8, (10, 0, 10)), (30, (-20, 24, 0)), (51, (-20, 26, 0))], rotor=[(1, 0), (30, -330), (51, -360)], gaze=[(1, (0, 0)), (8, (0, .14)), (24, (0, -.1)), (51, (0, -.1))],
        roll=[(1, 0), (8, 0), (22, -21), (30, -12), (38, -17), (51, -15)], pitch=[(1, 0), (8, 0), (22, 8), (51, 7)], hat=[(1, 0), (10, 0), (24, 1), (51, 1)], hat_at=[(1, (0, 0, 0)), (51, (1.55, -.75, .10))], hat_turn=[(1, (0, 0, 0)), (24, (12, 26, 0)), (51, (10, 21, 0))],
        tag=[(1, (0, 0, 0)), (22, (0, 0, -20)), (34, (0, 0, 10)), (51, (0, 0, 0))], snow_a=[(1, 0), (51, 50)], snow_b=[(1, 0), (51, -40)], key=[(1, 0), (30, 160), (51, 180)]),
}
STRAIGHT = {'rotor', 'snow_a', 'snow_b', 'key'}

# ---- what the hands hold: (frame, name of the place). Between two keys a hand glides from one place to the other
HANDS = {
    S + 'Idle': dict(near=[(1, 'hat')], far=[(1, 'globe'), (112, 'globe'), (120, 'tap'), (126, 'globe'), (131, 'tap'), (137, 'globe'), (181, 'globe')]),
    S + 'Attack': dict(near=[(1, 'hat'), (109, 'hat'), (114, 'under_near'), (121, 'under_near'), (127, 'hat'), (173, 'hat'), (179, 'wipe_a'), (182, 'wipe_b'), (185, 'wipe_a'), (188, 'wipe_b'), (196, 'hat')],
                       far=[(1, 'globe'), (109, 'globe'), (114, 'under_far'), (122, 'under_far'), (127, 'globe'), (131, 'globe'), (138, 'back'), (158, 'back'), (168, 'globe'), (173, 'globe'), (179, 'wipe_c'), (182, 'wipe_d'), (185, 'wipe_c'), (188, 'wipe_d'), (196, 'globe')]),
    S + 'KnockedOut': dict(near=[(1, 'hat'), (8, 'hat'), (24, 'hang_near'), (51, 'hang_near')], far=[(1, 'globe'), (8, 'globe'), (22, 'hang_far'), (51, 'hang_far')]),
}
# leaves the shoulder this way, and this strongly bends at both ends
SHOULDER = {'near': V((2.95, 0, 8.95)), 'far': V((-2.95, 0, 8.95))}
LEAVE = {'near': V((.62, -.62, .30)), 'far': V((-.50, -.86, -.12))}


def value(clip, channel, frame):
    keys = TABLE.get(clip, {}).get(channel)
    if not keys: return STAND[channel]
    if frame <= keys[0][0]: return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if frame <= b:
            t = (frame - a) / (b - a)
            if channel not in STRAIGHT: t = t * t * (3 - 2 * t)
            return tuple(x + (y - x) * t for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * t
    return keys[-1][1]


def mix(a, b, t):
    (p, q, s), (p2, q2, s2) = a.decompose(), b.decompose()
    if q.dot(q2) < 0: q2 = -q2
    return Matrix.LocRotScale(p.lerp(p2, t), q.slerp(q2, t), s.lerp(s2, t))


# ---- the globe
def globe(clip, f):
    c = lambda k: value(clip, k, f)
    return move(CENTRE + V(c('at'))) @ turn(0, 0, c('spin')) @ about('X', c('pitch')) @ about('Y', c('roll'))


def hat(clip, f):
    t = value(clip, 'hat', f)
    ball = globe(clip, f)
    if t == 0: return ball
    away = V(value(clip, 'hat_at', f))
    if clip.endswith('KnockedOut'): return ball @ move(away * t) @ turn(*value(clip, 'hat_turn', f))
    free = move(CENTRE + away + V((0, 0, .15 * sin(f * .5)))) @ turn(*value(clip, 'hat_turn', f))     # held up in the air while the others fly in or out
    m = mix(ball, free, t)
    m.translation += V((0, 0, 2.6 * sin(pi * t)))                                          # up and over the edge, not through the glass
    return m


def places(clip, f, neck):
    """Every place a hand can be, at this moment."""
    ball, cap = globe(clip, f), hat(clip, f)
    out = V((-.70, -.60, -.40)).normalized()
    low = grip(out * R, out, (.72, -.70, .10))
    middle = globe(clip, f).translation
    sit = V((middle.x, middle.y, CENTRE.z + 1.0))
    tip = lambda x, y, z, n, g: grip(V((x, y, z)), n, g)
    return {
        'hat': cap @ grip(POM + V((-.84, -.40, .10)), (-.90, -.42, .12), (.35, -.45, .85)),
        'globe': ball @ low, 'tap': ball @ low @ about('X', -16),
        'under_near': grip(sit + V((-3.9, -1.2, -5.4)), (-.35, -.15, -1), (1, -.2, -.2)), 'under_far': grip(sit + V((-2.4, -4.4, -5.0)), (-.2, -.45, -1), (1, .25, -.1)),
        'back': grip(middle + V((-6.15, .3, -2.9)), (-.92, 0, -.40), (.1, -1, .1)),
        'wipe_a': tip(-8.6, -5.4, 9.5, (.35, -1, .1), (-.3, .1, 1)), 'wipe_b': tip(-8.6, -5.4, 10.6, (.35, -1, .1), (-.3, .1, 1)),
        'wipe_c': tip(-9.0, -4.6, 10.4, (-.35, 1, 0), (.4, .1, 1)), 'wipe_d': tip(-9.0, -4.6, 9.3, (-.35, 1, 0), (.4, .1, 1)),
        'hang_near': PENGUIN @ grip((3.95, -3.6, 5.2), (.5, -.85, 0), (.05, -.15, -1)), 'hang_far': PENGUIN @ grip((-4.3, -3.2, 5.0), (-.5, -.85, 0), (-.05, -.1, -1)),
    }


def hand(clip, f, which, where):
    keys = HANDS.get(clip, {}).get(which) or [(1, 'hat' if which == 'near' else 'globe')]
    if f <= keys[0][0]: return where[keys[0][1]]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if f <= b:
            t = (f - a) / (b - a)
            m = mix(where[p], where[q], t * t * (3 - 2 * t))
            if (p, q) in (('hat', 'hang_near'), ('hat', 'wipe_a'), ('wipe_b', 'hat'), ('hat', 'under_near'), ('under_near', 'hat')):
                m.translation += V((-2.6, -3.4, 0)) * sin(pi * t)                          # round the glass, not through it
            if (p, q) in (('globe', 'back'), ('back', 'globe')): m.translation += V((-1.6, 0, 0)) * sin(pi * t)
            return m
    return where[keys[-1][1]]


def arm(shoulder, leave, wrist, around=()):
    """Points along a rubber arm and the way it runs at each of them. It bends around (centre, radius)."""
    d = wrist.translation
    end = wrist.to_3x3() @ V((0, 0, 1))
    L = (d - shoulder).length
    a, b, c = shoulder, shoulder + leave * max(2.2, .42 * L), d - end * max(1.8, .36 * L)
    n = 28                                                                                # fine steps first, so it can be laid around things
    P = [a * (1 - t) ** 3 + b * (3 * (1 - t) ** 2 * t) + c * (3 * (1 - t) * t * t) + d * t ** 3 for t in (k / n for k in range(n + 1))]
    for _ in range(26):
        for k in range(2, n - 1):
            for centre, room in around:
                v = P[k] - centre
                if v.length < room: P[k] = centre + v.normalized() * room
        P = P[:2] + [P[k] * .5 + (P[k - 1] + P[k + 1]) * .25 for k in range(2, n - 1)] + P[n - 1:]
    for _ in range(8): P = P[:2] + [P[k] * .5 + (P[k - 1] + P[k + 1]) * .25 for k in range(2, n - 1)] + P[n - 1:]
    far = [0.]
    for p, q in zip(P, P[1:]): far.append(far[-1] + (q - p).length)
    out, i = [], 0
    for k in range(JOINTS):                                                                # evenly spaced joints
        s = far[-1] * k / (JOINTS - 1)
        while i < n - 1 and far[i + 1] < s: i += 1
        out.append(P[i].lerp(P[i + 1], min(1, (s - far[i]) / max(1e-6, far[i + 1] - far[i]))))
    way = [leave] + [(out[k + 1] - out[k - 1]).normalized() for k in range(1, JOINTS - 1)] + [end]
    return out, way


# ---- the wind: from his fan down to the road, up in front of the globe and in at the top
WIND = [(9.6, -3.2, 8.9), (8.2, -6.6, 6.0), (5.2, -10.2, 2.7), (.8, -11.8, 1.9), (-3.8, -11.4, 3.6), (-6.0, -10.0, 7.6), (-5.0, -8.8, 12.6), (-2.6, -7.0, 16.9), (-.5, -4.0, 20.6), (.35, -1.2, 21.0), (0, 0, 18.3), (0, 0, 15.7)]
PIECES = 9


def catmull(p, k=16):
    q = [V(a) for a in p]
    g = lambda j: q[max(0, min(len(q) - 1, j))]
    out = []
    for i in range(len(q) - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(k):
            t = j / k
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [q[-1]]


class Way:
    def __init__(self, points):
        self.p = catmull(points)
        self.d = [0.]
        for a, b in zip(self.p, self.p[1:]): self.d.append(self.d[-1] + (b - a).length)
        self.length = self.d[-1]

    def at(self, s):
        s = max(0, min(self.length - 1e-4, s))
        i = next(k for k in range(len(self.d) - 1) if self.d[k + 1] > s)
        t = (s - self.d[i]) / (self.d[i + 1] - self.d[i])
        return self.p[i].lerp(self.p[i + 1], t), (self.p[i + 1] - self.p[i]).normalized()


WAY = Way(WIND)
PICK_UP = min(range(len(WAY.p)), key=lambda i: WAY.p[i].z)
PICK_UP = WAY.d[PICK_UP] / WAY.length                                                      # how far along the wind is at the ground
piece = lambda k: (k + .5) / PIECES * .93                                                  # the middle of every bit of wind, as a share of the way


# ---- the tourists: fly in on the wind, then everything that happens to them in there is worked out step by step
@lru_cache(maxsize=None)
def flight():
    """frame -> [(place, turn, size)] for the attack, and the frame in which each one leaves the globe."""
    clip = S + 'Attack'
    rnd = random.Random(12)
    spin = [V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * rnd.uniform(4, 7) for _ in range(RIDERS)]
    p, v, q, state, out = [None] * RIDERS, [None] * RIDERS, [about('Z', 36 * i).to_quaternion() for i in range(RIDERS)], ['wait'] * RIDERS, [None] * RIDERS
    o, frames, step = .98, {}, 8
    offset = [V((sin(i * 2.4), cos(i * 2.4) * .5, abs(sin(i * 1.7)) * .6)) * .8 for i in range(RIDERS)]
    before = globe(clip, 1).inverted()
    for f in range(1, LENGTH[clip] + 2):
        for n in range(step):
            g = f - 1 + (n + 1) / step
            ball = globe(clip, g)
            inverse = ball.inverted()
            wall = ball @ before                                                           # what the glass did since the last step
            before = inverse
            dt = 1 / 30 / step
            for i in range(RIDERS):
                start = FIRST + GAP * i
                if state[i] == 'wait' and g >= start: state[i] = 'fly'
                if state[i] == 'fly':
                    t = (g - start) / FLY
                    s = WAY.length * (PICK_UP + (1 - PICK_UP) * (.55 * t + .45 * t * t))
                    a, w = WAY.at(s)
                    k = min(1, t * 5) * min(1, (1 - t) * 5)
                    new = a + offset[i] * k + V((0, 0, .5)) * (1 - min(1, t * 5))
                    v[i] = (new - p[i]) / dt if p[i] is not None else w * 10
                    p[i] = new
                    q[i] = Quaternion(spin[i].normalized(), spin[i].length * dt * 1.5) @ q[i]
                    if t >= 1:
                        state[i] = 'in'
                        v[i] = V((2.4 * sin(i * 2.1), 2.4 * cos(i * 2.1), -9))
                elif state[i] == 'in':
                    v[i].z -= 22 * dt
                    local = inverse @ p[i]
                    pouring = value(clip, 'pitch', g) > 55
                    if pouring:                                                            # they help a little: everybody wants to get out
                        v[i] += (ball.to_3x3() @ (V((0, 0, R + 2)) - local).normalized()) * 95 * dt
                    p[i] = p[i] + v[i] * dt
                    local = inverse @ p[i]
                    pushes = []
                    r = local.length
                    door = pouring and local.z > 0 and (local.x ** 2 + local.y ** 2) ** .5 < 3.0
                    if r > R - o and not door: pushes.append((-local / r, r - (R - o)))
                    if local.z < FLOOR + .8 and not door: pushes.append((V((0, 0, 1)), FLOOR + .8 - local.z))
                    d = V((local.x, local.y - 1.7, 0))                                     # the little water tank in the middle
                    if local.z < -.6 and 0 < d.length < 1.75 + o * .7: pushes.append((d.normalized(), 1.75 + o * .7 - d.length))
                    for n_, depth in pushes:
                        local = local + n_ * depth
                        n_ = ball.to_3x3() @ n_
                        moving = (wall @ p[i] - p[i]) / dt
                        rel = v[i] - moving
                        if rel.dot(n_) < 0:
                            rel = rel - n_ * rel.dot(n_) * 1.45
                            rel *= .94
                            v[i] = rel + moving
                    if pushes: p[i] = ball @ local
                    if v[i].length > 26: v[i] = v[i].normalized() * 26
                    if pouring and r > R + .5:
                        state[i], out[i] = 'out', g
                        v[i] = v[i].normalized() * min(9, v[i].length)
                    q[i] = Quaternion(spin[i].normalized(), dt * (.6 + spin[i].length * min(1, v[i].length / 12))) @ q[i]
                elif state[i] == 'out':
                    v[i].z -= 22 * dt
                    v[i] += V((sin(i * 2.4) * 3, -5, 0)) * dt * 2
                    p[i] = p[i] + v[i] * dt
                    if p[i].z < .9: p[i].z, v[i] = .9, V((v[i].x * .85, v[i].y * .85, 0)) if v[i].z < 0 else v[i]
                    else: q[i] = Quaternion(spin[i].normalized(), spin[i].length * dt) @ q[i]
            for i in range(RIDERS):                                                        # and they bump into each other
                for j in range(i):
                    if state[i] == state[j] == 'in' and value(clip, 'pitch', f) < 55:
                        d = p[i] - p[j]
                        if 0 < d.length < 1.7:
                            u = d.normalized()
                            push = u * (1.7 - d.length) * .5
                            p[i], p[j] = p[i] + push, p[j] - push
                            k = (v[i] - v[j]).dot(u)
                            if k < 0: v[i], v[j] = v[i] - u * k * .8, v[j] + u * k * .8
        row = []
        for i in range(RIDERS):
            start = FIRST + GAP * i
            if state[i] == 'wait': row.append((WAY.at(PICK_UP * WAY.length)[0] + V((0, 0, .5)), q[i].copy(), .001))
            else:
                big = 1 + (SIZE - 1) * max(0, min(1, (f - start) / FLY))
                if out[i]: big = SIZE - (SIZE - 1) * min(1, (f - out[i]) / 10)
                row.append((p[i].copy(), q[i].copy(), big if not out[i] or f < out[i] + 22 else .001))
        frames[f] = row
    return frames, out


# ---- everything together
def world(clip, f):
    """bone -> its place on the tower"""
    c = {k: value(clip, k, f) for k in STAND}
    o = {'root': Matrix()}
    fridge = PENGUIN @ move((0, 0, c['hop'])) @ turn(*c['box'])
    o['penguin_fridge'] = fridge
    neck = o['penguin_head'] = fridge @ move(NECK) @ turn(*c['head'])
    o['penguin_beak'] = neck @ move(BEAK - NECK) @ about('X', c['beak'])
    for s, side in (('L', 1), ('R', -1)):
        q, t, u, up, n = eye(side)
        k = c['lid']
        angle = -58 * k if k > 0 else -64 * k                                              # around the corners of the eye
        o['penguin_lid_' + s] = neck @ move(q - NECK) @ Matrix.Rotation(radians(angle), 4, u) @ Matrix.Diagonal((1, 1, 1 - .10 * max(0, k), 1))
        x, y = c['look']
        o['penguin_eye_' + s] = neck @ move(t - NECK + u * x * 1.3 + up * y * 1.3 - n * (abs(x) * .10))
    # Gusto
    yaw = o['gusto_yaw'] = GUSTO @ move(YAW) @ turn(0, 0, c['yaw'])
    o['gusto_scarf'] = yaw @ move(TAIL - YAW) @ turn(*c['tail'])
    head = o['gusto_head'] = yaw @ move(NOD - YAW) @ about('X', c['nod'])
    o['gusto_rotor'] = head @ move(FAN + V((0, -.45, 0)) - NOD) @ about('Y', c['rotor'])
    for s, side in (('L', 1), ('R', -1)):
        p, u, w, n = fan_eye(side)
        x, y = c['gaze']
        o['gusto_eye_' + s] = head @ move(p - NOD + u * x + w * y)
        o['gusto_brow_' + s] = head @ move(p - NOD + w * (.8 + c['brow'])) @ Matrix.Rotation(radians(side * c['brow_roll']), 4, n)
        o['gusto_lid_' + s] = head @ move(p + n * .08 - NOD) @ Matrix.Rotation(radians(96 * c['shut'] - 26 * max(0, c['brow'])), 4, u)
        o['gusto_moustache_' + s] = head @ move(MOUSTACHE - NOD) @ about('Y', -side * c['whisk']) @ Matrix.Diagonal((1 + .06 * c['puff'], 1 + .3 * c['puff'], 1 + .16 * c['puff'], 1))
    # the globe and what is in it
    ball = o['globe'] = globe(clip, f)
    o['globe_shine'] = move(ball.translation)                                              # a reflection stays where the light is
    o['globe_hat'] = hat(clip, f)
    o['globe_tag'] = ball @ move(TAG) @ turn(*c['tag'])
    wobble = 24 * c['storm']
    o['snow_a'] = ball @ turn(wobble * sin(f * .31), wobble * cos(f * .27), c['snow_a'])
    o['snow_b'] = ball @ turn(wobble * cos(f * .23), wobble * sin(f * .29), c['snow_b'])
    o['snow_storm'] = ball @ turn(0, wobble * sin(f * .37), c['snow_a'] * 1.5) @ Matrix.Scale(1 if clip == 'stand' else max(.001, c['storm'] * (.94 + .06 * sin(f * 1.3))), 4)
    o['key'] = move(KEY) @ Matrix.Rotation(radians(c['key']), 4, V((1, -1, 0)).normalized())
    for k in range(PIECES):
        s = piece(k)
        p, w = WAY.at(s * WAY.length)
        start, stop = 17 + 13 * s, 56 + 17 * s                                             # it grows along the way and leaves the same way
        big = max(0, min(1, (f - start) / 5)) * max(0, min(1, (stop - f) / 7)) if clip.endswith('Attack') else 0
        o['wind_%d' % (k + 1)] = move(p) @ (Matrix() if clip == 'stand' else Matrix.Rotation(-f * .62 - k, 4, w) @ Matrix.Scale(max(.001, big * (1 + .07 * sin(f * .9 + k * 2))), 4))
    # his arms follow what the hands hold
    where = places(clip, f, neck)
    for s in ('near', 'far'):
        m = hand(clip, f, s, where)
        P, T = arm(neck @ (SHOULDER[s] - NECK), (neck.to_3x3() @ LEAVE[s]).normalized(), m, ((ball.translation, R + 1.0), (neck @ (HEAD - NECK), 3.45)))
        o['hand_' + s] = m
        for k in range(JOINTS): o['arm_%s_%d' % (s, k)] = (P[k], T[k])
    # the tourists
    row = flight()[0][max(1, min(LENGTH[S + 'Attack'] + 1, int(round(f))))] if clip.endswith('Attack') else [(WAY.at(PICK_UP * WAY.length)[0], Quaternion(), .001 if clip != 'stand' else 1.)] * RIDERS
    for i, (p, q, big) in enumerate(row): o['rider_%d' % (i + 1)] = Matrix.LocRotScale(p, q, V((big,) * 3))
    return o


PARENT = {'penguin_fridge': 'root', 'penguin_head': 'penguin_fridge', 'penguin_beak': 'penguin_head', 'gusto_yaw': 'root', 'gusto_scarf': 'gusto_yaw', 'gusto_head': 'gusto_yaw', 'gusto_rotor': 'gusto_head',
          'globe': 'root', 'globe_hat': 'root', 'globe_tag': 'globe', 'snow_a': 'globe', 'snow_b': 'globe', 'snow_storm': 'globe', 'key': 'root'}


def parent(bone):
    if bone in PARENT: return PARENT[bone]
    if bone.startswith('penguin_'): return 'penguin_head'
    if bone.startswith('gusto_'): return 'gusto_head'
    return 'root'
