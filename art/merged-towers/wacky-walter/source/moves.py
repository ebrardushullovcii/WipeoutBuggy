"""How they move. pose(clip, frame) gives every bone its shift, turn and size; rig.py puts them on the skeleton.

Walter has no bones of his own. His body and each arm are three links, and a smooth line runs along them:
  body links (side, forward) in degrees: 0, 0 is straight up, forward 90 is flat to the front, 180 hangs down
  arm links (height, forward) in degrees: 0, 0 points out to the side, height 90 up, forward 90 to the front. Height goes on past 90, over his head
The dance is always there. A clip fades its own keys in and out again over it, so every clip fits the idle.
"""
import math
from math import cos, pi, radians, sin, tau

from mathutils import Euler, Matrix, Quaternion, Vector as V

import walter_shape as shape                        # the places of tower.py, handed over by rig.py

LENGTH = {'Walter_Idle': 120, 'Walter_Attack': 165, 'Walter_Throw': 100, 'Walter_KnockedOut': 80}      # last frame is this + 1
SLAP, RELEASE = 44, 31                              # damage starts; the bag leaves his hand
GONE = .001
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
Line = shape.Line

REST = dict(
    # Walter
    own=0., hip=(0, 0, 0), body=(0, 0, 0, 0, 0, 0), arm_L=(0, 0, 0, 0, 0, 0), arm_R=(0, 0, 0, 0, 0, 0), long_L=1., long_R=1., hand_L=1., hand_R=1., roll_L=0., roll_R=0.,
    air=1., wave=1., slack=0., grin=1., brows=(0, 0), limp=0., front=0.,
    # Gusto
    puff=0., fan_look=(0, 0), fan_lid=(0, 0), fan_brow=(0, 0), droop=0.,
    # Big Phony
    sway=(0, 0), look=(0, 0), lids=(0, 0), brow=(0, 0, 0, 0), wow=0., reach_L='HIP', reach_R='KEYS')

UP_ = (95, 0, 85, 10, 100, 0)                       # an arm straight up
TABLE = {
    'Walter_Idle': dict(
        fan_look=[(1, (0, 0)), (20, (0, 0)), (26, (16, 6)), (52, (16, 6)), (58, (-14, -2)), (92, (-14, -2)), (98, (0, 0)), (121, (0, 0))],
        fan_lid=[(1, (0, 0)), (54, (0, 0)), (57, (42, 42)), (60, (0, 0)), (121, (0, 0))], fan_brow=[(1, (0, 0)), (26, (.12, 5)), (52, (.12, 5)), (60, (0, 0)), (121, (0, 0))],
        look=[(1, (0, 0)), (14, (0, 0)), (20, (-20, -10)), (44, (-20, -10)), (50, (0, 0)), (74, (0, 0)), (80, (18, 0)), (100, (18, 0)), (106, (0, 0)), (121, (0, 0))],
        lids=[(1, (0, 0)), (46, (0, 0)), (49, (55, 55)), (52, (0, 0)), (121, (0, 0))], brow=[(1, (0, 0, 0, 0)), (20, (.12, 0, .24, -6)), (44, (.12, 0, .24, -6)), (54, (0, 0, 0, 0)), (121, (0, 0, 0, 0))],
        sway=[(1, (0, 0)), (31, (1.2, 0)), (91, (-1.2, 0)), (121, (0, 0))],
        reach_L=[(1, 'HIP'), (14, 'HIP'), (24, 'SHOW'), (46, 'SHOW'), (58, 'HIP'), (121, 'HIP')], reach_R=[(1, 'KEYS'), (60, 'KEYS'), (72, 'KEYS2'), (84, 'KEYS'), (96, 'KEYS2'), (110, 'KEYS'), (121, 'KEYS')]),
    'Walter_Attack': dict(
        # everybody looks. Then he winds up his left arm like a spring, and it comes down to the road
        own=[(1, 0), (12, .85), (20, 1), (84, 1), (122, 0), (166, 0)],
        hip=[(1, (0, 0, 0)), (16, (0, 0, .5)), (34, (1.0, 1.0, .2)), (41, (.4, -.9, -.8)), (47, (-.4, -.6, -.5)), (66, (0, 0, .3)), (90, (0, 0, 0))],
        body=[(1, (0, 0, 0, 0, 0, 0)), (15, (0, -4, 0, -2, 0, 24)), (22, (4, -8, 6, -12, 4, 10)), (34, (16, -16, 22, -30, 16, -6)), (39, (10, 38, 8, 46, 4, -6)), (44, (0, 62, -4, 98, -8, 14)), (50, (-10, 50, -20, 84, -26, 24)), (60, (-6, 4, -10, 20, -14, 36)), (70, (0, -8, 4, -12, 4, 0)), (90, (0, 0, 0, 6, 0, 26))],
        arm_L=[(1, UP_), (14, UP_), (22, (70, -20, 95, -30, 120, 0)), (34, (12, -62, 34, -92, 64, -112)), (39, (-18, 8, -14, -44, 10, -84)), (42, (-46, 60, -40, 30, -24, -10)), (44, (-54, 92, -56, 84, -50, 62)), (47, (-46, 118, -52, 130, -52, 132)), (54, (-22, 112, -20, 140, -10, 170)), (64, (-30, 84, -34, 104, -28, 124)), (75, (-6, 20, 10, 24, 22, 30)), (90, UP_)],
        arm_R=[(1, UP_), (14, (100, 0, 80, 0, 92, 0)), (34, (62, 10, 70, 20, 40, 20)), (41, (20, -30, 50, -40, 70, -40)), (47, (10, -56, 34, -66, 70, -60)), (60, (50, 0, 40, -20, 30, -30)), (78, (88, 0, 96, 0, 82, 0)), (90, UP_)],
        long_L=[(1, 1), (22, 1), (34, .92), (41, 1.04), (44, 1.09), (48, 1.06), (60, 1), (166, 1)], hand_L=[(1, 1), (28, 1), (38, 1.35), (44, 1.7), (50, 1.6), (66, 1), (166, 1)],
        roll_L=[(1, 0), (26, 0), (40, -60), (47, -60), (66, 0), (166, 0)],
        wave=[(1, 1), (18, 1.5), (30, .5), (38, 0), (48, 0), (70, 1.6), (120, 1.3), (166, 1)], air=[(1, 1), (16, 1.07), (34, .96), (44, 1.02), (66, 1.08), (90, 1), (166, 1)],
        grin=[(1, 1), (16, 1.12), (34, .72), (42, 1.2), (62, 1.15), (100, 1), (166, 1)], brows=[(1, (0, 0)), (16, (.35, 6)), (30, (-.12, -20)), (42, (-.12, -20)), (56, (.45, 8)), (100, (.2, 0)), (130, (0, 0)), (166, (0, 0))],
        puff=[(1, 0), (14, 1), (30, 1.3), (46, .3), (66, 1), (100, 0), (166, 0)], fan_look=[(1, (0, 0)), (12, (0, 8)), (34, (0, 8)), (42, (8, -14)), (72, (8, -14)), (90, (0, 0)), (166, (0, 0))],
        fan_lid=[(1, (0, 0)), (12, (-14, -14)), (30, (22, 22)), (40, (22, 22)), (48, (-20, -20)), (80, (0, 0)), (166, (0, 0))], fan_brow=[(1, (0, 0)), (14, (.18, 4)), (30, (-.12, -10)), (40, (-.12, -10)), (48, (.25, 8)), (90, (0, 0)), (166, (0, 0))],
        sway=[(1, (0, 0)), (34, (-3, 4)), (44, (2, -5)), (56, (0, 2)), (70, (2.5, 0)), (82, (-2.5, 0)), (94, (2.5, 0)), (108, (0, 0)), (166, (0, 0))],
        look=[(1, (0, 0)), (12, (-22, -14)), (36, (-22, -14)), (43, (-10, 12)), (60, (-10, 12)), (72, (0, 0)), (166, (0, 0))], lids=[(1, (0, 0)), (12, (-20, -14)), (40, (-34, -34)), (60, (-34, -34)), (76, (0, 0)), (166, (0, 0))],
        brow=[(1, (0, 0, 0, 0)), (14, (.2, 0, .3, -6)), (44, (.3, 16, .3, -16)), (60, (.3, 0, .3, 0)), (110, (0, 0, 0, 0)), (166, (0, 0, 0, 0))], wow=[(1, 0), (36, 0), (40, 1), (58, 1), (62, 0), (166, 0)],
        reach_L=[(1, 'HIP'), (12, 'SHOW'), (34, 'SHOW'), (44, 'SHY'), (54, 'SHY'), (66, 'HIGH'), (74, 'HIGH2'), (82, 'HIGH'), (90, 'HIGH2'), (110, 'HIP'), (166, 'HIP')],
        reach_R=[(1, 'KEYS'), (34, 'KEYS'), (44, 'KEYS2'), (66, 'HIGH'), (74, 'HIGH2'), (82, 'HIGH'), (90, 'HIGH2'), (110, 'KEYS'), (166, 'KEYS')]),
    'Walter_Throw': dict(
        # the whole tube is one long whip
        own=[(1, 0), (10, .9), (16, 1), (56, 1), (92, 0), (101, 0)],
        hip=[(1, (0, 0, 0)), (20, (.3, 1.0, -.3)), (31, (0, -.8, .5)), (44, (0, -.5, -.3)), (62, (0, 0, 0))],
        body=[(1, (0, 0, 0, 0, 0, 0)), (14, (8, -12, 10, -22, 6, -4)), (21, (10, -20, 12, -34, 8, -6)), (27, (4, 6, 6, -10, 4, 4)), (31, (-6, 20, -14, 24, -20, 24)), (38, (-10, 32, -18, 50, -22, 30)), (50, (0, 2, -2, 4, 0, 40)), (62, (0, -6, 2, 0, 0, 22))],
        # over the head: with -90 the height runs from the back (0) over the top (90) to the front (180)
        arm_R=[(1, (70, -90, 80, -90, 90, -90)), (12, (40, -76, 44, -90, 20, -90)), (21, (14, -72, 4, -90, -22, -90)), (26, (74, -84, 40, -90, 6, -90)), (29, (112, -106, 92, -100, 60, -84)), (31, (128, -110, 122, -108, 108, -100)), (34, (142, -110, 152, -108, 164, -104)), (40, (168, -108, 196, -106, 222, -104)), (50, (150, -108, 176, -106, 200, -104)), (62, (110, -104, 116, -102, 120, -100)), (92, (90, -90, 90, -90, 90, -90))],
        arm_L=[(1, UP_), (14, (40, 40, 30, 50, 20, 60)), (21, (30, 62, 24, 74, 16, 80)), (31, (16, -20, 30, -50, 34, -70)), (40, (20, -50, 36, -70, 50, -80)), (62, UP_)],
        long_R=[(1, 1), (21, .95), (31, 1.18), (36, 1.15), (56, 1), (101, 1)], hand_R=[(1, 1), (101, 1)], wave=[(1, 1), (14, .4), (24, 0), (38, 0), (62, 1.5), (101, 1)],
        air=[(1, 1), (21, .97), (31, 1.05), (56, 1), (101, 1)], grin=[(1, 1), (20, .75), (31, 1.2), (60, 1.1), (101, 1)], brows=[(1, (0, 0)), (20, (-.1, -16)), (31, (.35, 6)), (60, (.35, 6)), (92, (0, 0)), (101, (0, 0))],
        puff=[(1, 0), (18, 1.2), (31, .2), (60, 0), (101, 0)], fan_look=[(1, (0, 0)), (14, (14, 8)), (28, (14, 8)), (36, (4, -10)), (66, (4, -10)), (84, (0, 0)), (101, (0, 0))], fan_brow=[(1, (0, 0)), (20, (-.1, -8)), (34, (.22, 6)), (66, (.22, 6)), (88, (0, 0)), (101, (0, 0))],
        look=[(1, (0, 0)), (14, (-16, -14)), (26, (-16, -14)), (36, (-6, 8)), (70, (-6, 8)), (84, (0, 0)), (101, (0, 0))], lids=[(1, (0, 0)), (30, (-20, -20)), (66, (-20, -20)), (84, (0, 0)), (101, (0, 0))], brow=[(1, (0, 0, 0, 0)), (30, (.25, 0, .3, 0)), (66, (.25, 0, .3, 0)), (88, (0, 0, 0, 0)), (101, (0, 0, 0, 0))],
        sway=[(1, (0, 0)), (22, (0, -3)), (33, (0, 4)), (48, (0, 0)), (101, (0, 0))], reach_L=[(1, 'HIP'), (18, 'SHOW'), (34, 'POINT'), (66, 'POINT'), (84, 'HIP'), (101, 'HIP')], reach_R=[(1, 'KEYS'), (101, 'KEYS')]),
    'Walter_KnockedOut': dict(
        # somebody pulled the plug. All the air goes out of him
        own=[(1, 0), (8, .5), (18, 1), (81, 1)],
        hip=[(1, (0, 0, .2)), (12, (.6, .3, -.2)), (34, (0, -.3, -1.1)), (42, (0, -.3, -.6)), (52, (-.5, -.3, -.9)), (81, (-.5, -.3, -.9))],
        # he folds over to the side, so that his face stays in front
        body=[(1, (0, 0, 0, 0, 0, 0)), (12, (-14, -4, 10, -8, 30, 0)), (22, (-20, 14, 24, 18, 84, 14)), (34, (-34, 24, 74, 24, 192, 12)), (42, (-26, 22, 56, 22, 158, 12)), (51, (-32, 24, 68, 24, 184, 12)), (62, (-32, 24, 64, 24, 176, 12)), (72, (-34, 24, 67, 24, 183, 12)), (81, (-33, 24, 66, 24, 181, 12))],
        front=[(1, 0), (10, 0), (24, 1), (81, 1)],
        arm_L=[(1, UP_), (12, (50, 0, 80, 0, 60, 0)), (24, (30, 20, 10, 30, -30, 30)), (36, (-8, 18, -52, 20, -88, 20)), (46, (4, 18, -44, 20, -74, 20)), (56, (-2, 18, -50, 20, -88, 20)), (81, (-2, 18, -50, 20, -86, 20))],
        arm_R=[(1, UP_), (14, (70, 0, 40, 0, 80, 0)), (27, (30, 20, 0, 30, -40, 30)), (39, (16, 24, -40, 24, -90, 24)), (49, (24, 24, -32, 24, -76, 24)), (59, (18, 24, -38, 24, -88, 24)), (81, (18, 24, -38, 24, -86, 24))],
        long_L=[(1, 1), (30, .86), (81, .86)], long_R=[(1, 1), (30, .86), (81, .86)], air=[(1, 1), (10, .92), (36, .66), (44, .70), (56, .66), (81, .66)], wave=[(1, 1), (12, 1.8), (32, 0), (81, 0)], slack=[(1, 0), (10, .1), (34, 1), (42, .8), (52, 1), (81, 1)],
        grin=[(1, 1), (12, .6), (36, .55), (81, .55)], brows=[(1, (0, 0)), (12, (.4, 22)), (81, (.15, 22))], limp=[(1, 0), (14, .2), (34, 1), (81, 1)],
        fan_look=[(1, (0, 0)), (8, (0, 10)), (24, (0, 10)), (34, (0, -12)), (81, (0, -12))], fan_lid=[(1, (0, 0)), (6, (-20, -20)), (24, (-12, -12)), (40, (52, 58)), (81, (52, 58))], fan_brow=[(1, (0, 0)), (8, (.25, 10)), (40, (-.05, 14)), (81, (-.05, 14))], droop=[(1, 0), (14, .1), (40, 1), (81, 1)],
        sway=[(1, (0, 0)), (14, (0, -3)), (30, (3, 2)), (50, (2.5, 1)), (81, (2.5, 1))], look=[(1, (0, 0)), (8, (-22, -16)), (30, (-20, -10)), (44, (6, 14)), (81, (6, 14))], lids=[(1, (0, 0)), (8, (-34, -34)), (30, (-34, -34)), (50, (30, 44)), (81, (30, 44))],
        brow=[(1, (0, 0, 0, 0)), (10, (.3, 22, .3, -22)), (81, (.15, 24, .15, -24))], wow=[(1, 0), (6, 0), (9, 1), (81, 1)], reach_L=[(1, 'HIP'), (12, 'SHOW'), (28, 'SHY'), (46, 'LIMP'), (81, 'LIMP')], reach_R=[(1, 'KEYS'), (16, 'KEYS2'), (36, 'BROW'), (81, 'BROW')]),
}

# Big Phony's arms, for the +X side: wrist, where the elbow points, fingers, palm. Most of them are poses from his own moves
ARMS = {k: tuple(V(q) for q in v) for k, v in dict(
    HIP=((4.68, -1.35, 4.9), (1, 1, .2), (-.9, -.35, -.25), (-.3, .9, 0)), KEYS=((5.75, -1.0, 10.05), (1, .1, -.9), (.22, -.1, 1), (.05, -1, .1)), KEYS2=((6.3, -1.3, 9.9), (1, .1, -.9), (.55, -.1, .9), (.05, -1, .1)),
    SHOW=((5.6, -2.6, 10.6), (1, 0, -.5), (.1, -.1, 1), (.9, -.5, .2)), SHY=((3.4, -4.3, 7.4), (1, .1, -.5), (-.35, -.3, .95), (-.4, .8, .1)), HIGH=((5.2, -.5, 13.05), (1, 0, .2), (.2, 0, 1), (0, -1, 0)),
    HIGH2=((5.9, -1.2, 12.6), (1, 0, -.2), (.35, 0, 1), (0, -1, 0)), POINT=((6.0, -4.2, 8.8), (.6, 0, -1), (.35, -.9, .25), (0, -.2, 1)), LIMP=((4.35, -.6, 3.5), (1, .2, 0), (.1, 0, -1), (-1, 0, 0)),
    BROW=((2.75, -4.35, 10.45), (1, -.3, .55), (-1, -.12, .22), (0, -1, .35))).items()}
SHOULDER = V((3.55, -.05, 8.35))
UPPER = 2.7
SIDE = 9.0


def turn(x=0, y=0, z=0):
    return Euler([a * pi / 180 for a in (x, y, z)]).to_quaternion()


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def value(clip, channel, frame):
    keys = TABLE[clip].get(channel)
    if not keys: return REST[channel]
    if frame <= keys[0][0]: return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if frame <= b:
            t = ease((frame - a) / (b - a))
            if isinstance(p, str): return p, q, t
            return tuple(x + (y - x) * t for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * t
    return keys[-1][1]


# ---------------------------------------------------------------- Walter

def dance(p):
    """The dance of every tube man. p: 0 to 1 is once around. He waves, folds up, and shoots up again."""
    w = tau * p
    s = lambda n, late=0, shift=0: sin(n * w - late + shift)
    f = p % 1 * 120
    fold = ease((f - 62) / 11) * (1 - ease((f - 76) / 8))
    whip = ease((f - 78) / 8) * (1 - ease((f - 90) / 18))
    body = [11 * s(2) - 30 * fold, -3 + 5 * s(3) + 26 * fold - 8 * whip, 20 * s(2, .7) - 52 * fold, 2 + 8 * s(3, .7) + 58 * fold - 14 * whip, 26 * s(2, 1.5) - 78 * fold, 20 + 10 * s(3, 1.4) + 6 * fold - 16 * whip]
    arms = {}
    for n, lead, k in (('L', 0, 1), ('R', 2.3, -1)):
        lift = lambda late: 46 + 44 * s(2, late, lead) + 14 * s(5, late * 1.6, lead)
        front = lambda late: 14 + 24 * s(3, late, lead)
        arms[n] = [v for j in range(3) for v in (lift(.85 * j) - 44 * fold + 26 * whip, front(.8 * j) + 24 * fold)]
    return dict(hip=(.55 * s(2, -.4), .25 * s(3), .28 * s(4) - 1.1 * fold + .45 * whip), body=body, arm_L=arms['L'], arm_R=arms['R'])


def where_in_dance(clip, frame):
    t = (frame - 1) / LENGTH[clip]
    if clip == 'Walter_KnockedOut': return .16 * (1 - (1 - min(1, max(0, t) * 2.6)) ** 2) if t > 0 else t * .8
    return t


def along(points):
    """The smooth line of three links."""
    return shape.bezier(*points, 22)


def swell(line, amount, phase, long_wave=6.5, start=0.):
    """Air runs through the tube in waves. They grow towards the end."""
    out = []
    for p, q, s in zip(line.p, line.q, line.run):
        a = amount * max(0, s - start) / line.long
        out.append(p + q @ V((a * sin(tau * s / long_wave - phase), a * .7 * sin(tau * s / long_wave - phase + 1.3), 0)))
    return out


def chain(name, line, base, air):
    """bones of a tube -> (shift, turn, size). base: how the start is turned."""
    rest, steps = shape.LINES[name], shape.JOINTS[name]
    long_rest = steps[-1]
    fat = air * max(.86, min(1.12, (long_rest / line.long) ** .5))
    here = [line.at(line.long * s / long_rest) for s in steps]
    q = (base @ rest.at(0)[1] @ Z).rotation_difference(here[0][1] @ Z) @ base
    out, before = [], here[0][1] @ Z
    first = rest.at(0)[1] @ Z
    for k, (s, (p, f)) in enumerate(zip(steps, here)):
        p0, q0 = rest.at(s)
        d, d0 = f @ Z, q0 @ Z
        q = before.rotation_difference(d) @ q
        # q carries the start along the new line, carry carries it along the old one
        carry = shape.LINES[name].at(0)[1].inverted()
        turned = q @ (q0 @ carry).inverted()
        before = d
        out.append((p, turned, fat, p0))
    return out


def walter(clip, frame):
    """All the places of his tubes at one moment."""
    c = {k: value(clip, k, frame) for k in ('own', 'hip', 'body', 'arm_L', 'arm_R', 'long_L', 'long_R', 'air', 'wave', 'slack', 'roll_L', 'roll_R', 'front')}
    p = where_in_dance(clip, frame)
    d, own = dance(p), c['own']
    get = lambda k: [a + (b - a) * own for a, b in zip(d[k], c[k])]
    phase = tau * 4 * p
    hip = V((0, 0, shape.HIPS)) + V(get('hip'))
    b = [radians(v) for v in get('body')]
    if c['slack'] or clip == 'Walter_KnockedOut': phase *= 1 + 2 * (1 - c['slack'])
    points = [hip]
    for side, front in zip(b[::2], b[1::2]): points.append(points[-1] + V((cos(front) * sin(side), -sin(front), cos(front) * cos(side))) * shape.HEAD_AT / 3)
    spine = Line(swell(Line(along(points)), .28 * c['wave'], phase, 7))
    o = {'spine': chain('spine', spine, Quaternion(), c['air'])}
    if c['front']:                                                         # folding turns him about. This wrings him so that you still see his face
        up, face = o['spine'][-1][1] @ Z, o['spine'][-1][1] @ -Y
        want = -Y - up * (-Y).dot(up)
        angle = c['front'] * math.atan2(face.cross(want).dot(up), face.dot(want))
        for k, (p_, q, fat, p0) in enumerate(o['spine']): o['spine'][k] = p_, Quaternion(q @ Z, angle * ease((k - .5) / (len(o['spine']) - 1.5))) @ q, fat, p0
    chest_at, chest, _, chest_rest = o['spine'][5]
    before_at, before, _, before_rest = o['spine'][4]
    on = lambda q: (before_at + before @ (q - before_rest)).lerp(chest_at + chest @ (q - chest_rest), .36)
    turn_ = before.slerp(chest, .36)
    for n, k in (('L', -1), ('R', 1)):
        a = [radians(v) for v in get('arm_' + n)]
        points = [on(shape.LINES['arm_' + n].p[0])]
        for high, front in zip(a[::2], a[1::2]): points.append(points[-1] + V((k * cos(high) * cos(front), -cos(high) * sin(front), sin(high))) * 4 * (1 + (c['long_' + n] - 1) * own))
        line = Line(swell(Line(along(points)), .85 * c['wave'], phase + k, 6))
        o['arm_' + n] = chain('arm_' + n, line, turn_, c['air'])
        # legs: out of the tower straight up, into the trousers from the side
        rest = shape.LINES['leg_' + n]
        hip_at, hip_turn, _, hip_rest = o['spine'][0]
        end = hip_at + hip_turn @ (rest.p[-1] - hip_rest)
        into = hip_turn @ (rest.q[-1] @ Z)
        foot = rest.p[0]
        slack = c['slack']
        points = [foot, foot + Z * (4.6 - .6 * slack) + X * k * (.9 * sin(phase / 2 + k) * .5 * c['wave'] + 1.2 * slack), end - into * 3.6 + Z * .5 * slack, end]
        line = Line(along(points))
        both = [q + (r - q) for q, r in zip(line.p, line.p)]
        for i, s in enumerate(line.run):                                  # the waves die out at both ends
            u = s / line.long
            both[i] = line.p[i] + line.q[i] @ V((.42 * sin(tau * s / 6 - phase + k), 0, 0)) * sin(pi * u) * c['wave']
        o['leg_' + n] = chain('leg_' + n, Line(both), Quaternion(), c['air'])
    return o, c, phase


def head_at(clip, frame):
    p, q, _, p0 = walter(clip, frame)[0]['spine'][-1]
    return p, q


def googly(clip, frame):
    """Loose pupils: they fall, and they fly when he shakes his head. Returns how far they are turned (side, down) in degrees."""
    def one(f):
        if clip == 'Walter_KnockedOut' and f > 78: f = 78
        middle = V((0, -1.5, 4.6))
        a, b, c = [(lambda pq: pq[0] + pq[1] @ middle)(head_at(clip, f + d)) for d in (-2, 0, 2)]
        push = (a + c - b * 2) / 4 * 900 / 60                              # what the head does, compared with falling
        g = V((0, 0, -1)) * .62 - V([max(-1.6, min(1.6, x)) for x in push]) * .55
        g = head_at(clip, f)[1].inverted() @ g
        return V((g.x, g.z))
    v = one(frame) * .34 + one(frame - 2) * .33 + one(frame - 4) * .33     # they are a bit late
    if v.length > 1: v.normalize()
    return v


def arm(name, k):
    """One of Big Phony's arm poses, for the side k."""
    get = lambda n: [V((k * q.x, q.y, q.z)) for q in ARMS[n]]
    if isinstance(name, str): return get(name)
    a, b, t = get(name[0]), get(name[1]), name[2]
    s = V((k * SHOULDER.x, SHOULDER.y, SHOULDER.z))
    p, q = a[0] - s, b[0] - s
    way = p.normalized().slerp(q.normalized(), t, p.normalized().lerp(q.normalized(), t)) if t not in (0, 1) else (p if t == 0 else q).normalized()
    return [s + way * (p.length * (1 - t) + q.length * t)] + [x.normalized().slerp(y.normalized(), t, x.normalized().lerp(y.normalized(), t)) for x, y in zip(a[1:], b[1:])]


def elbow(s, h, pole):
    d = h - s
    L = min(d.length, UPPER * 2 - .01)
    w = d.normalized()
    q = V(pole) - w * V(pole).dot(w)
    return s + w * (L / 2) + q.normalized() * max(0, UPPER ** 2 - (L / 2) ** 2) ** .5


def basis(fingers, palm):
    w = V(fingers).normalized()
    f = V(palm)
    f = (f - w * f.dot(w)).normalized()
    return Matrix((f.cross(w), f, w)).transposed()


def pose(clip, frame, where):
    """bone -> (shift in metres, turn, size). where: rest positions of the bones."""
    c = {k: value(clip, k, frame) for k in REST}
    o = {}
    zero, one, still = V((0, 0, 0)), V((1, 1, 1)), Quaternion()

    def put(bone, shift=zero, q=still, size=one):
        o[bone] = (V(shift), q, V(size) if not isinstance(size, (int, float)) else V((size,) * 3))

    # ---- Walter
    tubes, body, phase = walter(clip, frame)
    flat = c['slack']                                                      # an empty tube is flat
    for name, joints in tubes.items():
        for k, (p, q, fat, p0) in enumerate(joints):
            size = {'s': (fat * (1 + .42 * flat), fat * (1 - .22 * flat), 1), 'a': (1, fat * (1 - .25 * flat), fat * (1 + .25 * flat)), 'l': (fat,) * 3}[name[0]]
            put('%s_%d' % (name, k), p - p0, q, size)
    head, head_turn, _, head_rest = tubes['spine'][-1]
    crumple = 1 - .12 * flat
    put('walter_head', head - head_rest, head_turn, (1 + .06 * flat, crumple, 1))
    on_head = lambda q: head + head_turn @ (q - head_rest)
    side, up = googly(clip, frame)
    if clip != 'Walter_Idle':                                              # starts and ends where the dance has them
        w = ease((frame - 1) / 8) * (1 if clip == 'Walter_KnockedOut' else ease((LENGTH[clip] + 1 - frame) / 8))
        s0, u0 = googly('Walter_Idle', 1)
        side, up = s0 + (side - s0) * w, u0 + (up - u0) * w
    put('walter_mouth', size=(1, 1, c['grin']))
    for n, k in (('L', -1), ('R', 1)):
        put('walter_pupil_' + n, q=turn(-24 * up, 0, 24 * side * (1.08 if k > 0 else .95)))
        put('walter_brow_' + n, (0, -.05, c['brows'][0] + .10 * sin(phase / 2 + k)), turn(0, -k * c['brows'][1]))
        p, q, _, p0 = tubes['arm_' + n][-1]
        q = Quaternion(q @ X, radians(k * body['roll_' + n] * body['own'])) @ q
        put('walter_hand_' + n, p - where['walter_hand_' + n], q, c['hand_' + n])
        if k > 0:
            swing = turn(9 * sin(phase / 2 + 1), 11 * sin(phase / 2), 0)
            put('bag', q=q.inverted() @ swing)
    # his hair stands in the wind, or it hangs when there is none
    for k in range(shape.HAIR):
        line = shape.LINES['hair_%d' % k]
        steps = shape.JOINTS['hair_%d' % k]
        rest = [line.at(s)[0] for s in steps]
        d0 = (rest[1] - rest[0]).normalized()
        p = on_head(rest[0])
        put('hair_%d_0' % k, p - rest[0], head_turn)
        for j in (1, 2):
            a = j * (.13 + .05 * j)
            blow = head_turn @ (d0 + V((a * 1.5 * sin(phase * 1.0 - 1.1 * j + 1.9 * k), a * 1.5 * sin(phase * 1.0 - 1.1 * j + 1.9 * k + 1.7), 0)) * body['wave'] ** .5)
            out = head_turn @ V((d0.x, d0.y, 0)).normalized()
            hang = (V((out.x, out.y, 0)) * .35 - Z * .75).normalized()
            d = blow.normalized().lerp(hang, c['limp']).normalized()
            p = p + d * (rest[j] - rest[j - 1]).length * (1 - .35 * c['limp'])
            put('hair_%d_%d' % (k, j), p - rest[j], (head_turn @ d0).rotation_difference(d) @ head_turn, (1, 1, 1))
    # the tie
    at, chest, _, chest_rest = tubes['spine'][5]
    rest = [shape.LINES['tie'].at(s)[0] for s in shape.JOINTS['tie']]
    p = at + chest @ (rest[0] - chest_rest)
    put('tie_0', p - rest[0], chest)
    d0 = (rest[1] - rest[0]).normalized()
    for j in (1, 2):
        loose = .30 * j * (1 - .5 * c['limp'])
        d = (chest @ d0 * (1.25 - loose) * (1 - c['limp']) - (Z + Y * (.62 - .3 * j)) * c['limp'] - Z * loose + chest @ V((.34 * sin(phase - 1.2 * j), -.16 - .22 * (1 + sin(phase - 1.2 * j + .8)), 0)) * j * .55 * (1 - c['limp']) + chest @ V((0, -.10, 0))).normalized()
        p = p + d * (rest[j] - rest[j - 1]).length
        put('tie_%d' % j, p - rest[j], (chest @ d0).rotation_difference(d) @ chest)

    # ---- Gusto
    t = where_in_dance(clip, frame)
    if clip == 'Walter_KnockedOut': spin = 1.2 * (1 - (1 - min(1, (frame - 1) / 46)) ** 2.2)
    else: spin = {'Walter_Idle': 6, 'Walter_Attack': 11, 'Walter_Throw': 6}[clip] * t
    buzz = (1 - c['droop']) * (.6 + .5 * max(0, c['puff']))
    puff = 1 + .022 * c['puff'] + .006 * buzz * sin(phase * 2)
    put('gusto', (0, 0, .03 * buzz * sin(phase * 2 + 1)), turn(1.0 * buzz * sin(phase), 1.1 * buzz * sin(phase + 1)), (puff, puff, 1))
    put('gusto_rotor', q=turn(0, 0, -360 * spin))
    put('gusto_face', (0, 0, .07 * buzz * sin(phase + 2) - .10 * c['droop']), turn(3 * c['droop']))
    put('gusto_moustache', (0, 0, -.12 * c['droop']), turn(2.5 * buzz * sin(phase * 2), 1.8 * buzz * sin(phase * 2 + 1.5)), (1 - .04 * c['droop'], 1, 1 - .16 * c['droop'] + .02 * buzz * sin(phase * 2)))
    put('gusto_scarf', q=turn(0, 0, 5 * sin(phase / 2) * (1 - c['droop'])))
    for n, k in (('L', -1), ('R', 1)):
        i = 0 if k < 0 else 1
        put('gusto_pupil_' + n, (.30 * sin(radians(c['fan_look'][0])), 0, .30 * sin(radians(c['fan_look'][1]))))
        put('gusto_lid_' + n, q=turn(c['fan_lid'][i]))
        put('gusto_brow_' + n, (0, -.02, c['fan_brow'][0]), turn(0, k * c['fan_brow'][1]))

    # ---- Big Phony
    puffs = .008 * sin(phase / 2) * (1 - c['limp']) + .012 * c['puff']
    put('phony', q=turn(c['sway'][1], c['sway'][0]), size=(1 + puffs, 1 + puffs, 1))
    put('phony_mouth', size=1 if c['wow'] < .5 else GONE)
    put('phony_wow', size=1 if c['wow'] >= .5 else GONE)
    for i, (n, k) in enumerate((('L', -1), ('R', 1))):
        put('phony_eye_' + n, q=turn(0, 0, c['look'][0]) @ turn(c['look'][1]))
        out = turn(0, 0, k * 26.4)
        put('phony_lid_' + n, q=out @ turn(c['lids'][i]) @ out.inverted())
        put('phony_brow_' + n, (0, 0, c['brow'][2 * i]), turn(0, c['brow'][2 * i + 1]))
        s = V((k * SHOULDER.x, SHOULDER.y, SHOULDER.z))
        first = 'HIP' if k < 0 else 'KEYS'
        h0, pole0, fingers0, palm0 = arm(first, k)
        h, pole, fingers, palm = arm(c['reach_' + n], k)
        e0, e = elbow(s, h0, pole0), elbow(s, h, pole)
        h0, h = e0 + (h0 - e0).normalized() * UPPER, e + (h - e).normalized() * UPPER
        q1 = (e0 - s).rotation_difference(e - s)
        q2 = (q1 @ (h0 - e0)).rotation_difference(h - e) @ q1
        q3 = (basis(fingers, palm) @ basis(fingers0, palm0).transposed()).to_quaternion()
        put('phony_upper_' + n, q=q1)
        put('phony_fore_' + n, q=q1.inverted() @ q2)
        put('phony_hand_' + n, q=q2.inverted() @ q3)
        if k > 0: put('key', q=q3.inverted() @ turn(6 * sin(phase / 2 + 2) * (1 - c['limp']), 9 * sin(phase / 2 + .6) * (1 - c['limp'])))
    put('duck', q=turn(0, 7 * sin(phase / 2) * (1 - c['limp'])))
    return o
