"""How they move. pose(clip, frame) gives every bone its shift, turn and size; rig.py puts them on the skeleton.

Angles are in degrees in Blender's axes: + X looks down, + Z turns to the right of the picture. The lamp is to the right of Livewire and to the left of Big Phony.
Keys: channel -> [(frame, value), ...], eased in between. A channel starts and ends where the first and last key say.
"""
from math import cos, pi, sin, tau

from mathutils import Euler, Quaternion, Vector as V

import zapper_shape as shape                        # the places of tower.py, handed over by rig.py

LENGTH = {'BugZapper_Idle': 120, 'BugZapper_Attack': 165, 'BugZapper_BagUp': 24, 'BugZapper_BagWait': 120, 'BugZapper_BagThrow': 60, 'BugZapper_KnockedOut': 60}      # last frame is this + 1
TOUCH, SHOT, END = 33, 36, 78                       # his finger is on the lamp, damage, the current stops
THROW = 14                                          # the bag leaves the lamp
GONE = .001
PEEK = .60                                          # how far the bag stands out of the lamp while it waits

# hands of Big Phony, seen from himself: wrist, fingers, palm, elbow towards. L is next to the lamp
off = lambda d, x, y, z: tuple(shape.TOUCH + V((x, y, z)) - V(d).normalized() * 1.98)
TO_LAMP = (-.80, .42, .34)
HANDS = {
    'touch': (off(TO_LAMP, 0, 0, 0), TO_LAMP, (-.2, .5, -1), (4.6, -3, 5)),
    'longing': (off(TO_LAMP, 1.0, -.6, -.2), TO_LAMP, (-.2, .5, -1), (4.6, -3, 5)),
    'nearly': (off(TO_LAMP, .30, -.18, .05), TO_LAMP, (-.2, .5, -1), (4.6, -3, 5)),
    'finger': ((6.3, -5.5, 9.4), (.1, -.1, 1), (.35, 1, 0), (4.5, -3, 5)),              # look what it did to me
    'chest': ((7.1, -5.1, 7.0), (.9, -.05, .35), (0, 1, .1), (3.4, -2.4, 6)),
    'limp': ((4.75, -.9, 4.1), (.1, -.1, -1), (1, 0, 0), (3, .5, 6)),
    # R is the free one, for everybody else
    'come_a': ((15.6, -1.6, 10.8), (.25, -.55, .8), (-.2, -.5, .8), (17, 0, 5)), 'come_b': ((14.9, -2.6, 10.9), (-.45, .10, .95), (-.3, .9, .1), (17, 0, 5)),
    'up': ((16.0, -.9, 11.6), (.35, 0, 1), (0, -1, 0), (17, 0, 6)), 'stiff': ((18.0, -.6, 9.6), (1, 0, .15), (0, -1, 0), (15, 1, 5)),
    'brow': ((12.6, -4.75, 11.35), (-1, -.12, .22), (0, 1, -.2), (17, -3, 13)), 'point': ((14.7, -3.6, 12.2), (-.45, -.35, 1), (-.2, -1, 0), (17, 0, 6)), 'low': ((14.9, -.8, 4.2), (.1, 0, -1), (-1, 0, 0), (17, .5, 6))}

REST = dict(
    # the lamp
    wobble=(0, 0, 0), beat=1., shine=1., burst=0., lid=0., lift=0., out=0., out_swing=0.,
    # Livewire
    head=(0, 0, 0), jaw=0., look=(0, 0), lids=(0, 0), brows=(0, 0), hair=1., cap=0., arm_out=(0, 0, 0), arm_in=(0, 0, 0), swat=(0, 0, 0), switch=0.,
    # Big Phony
    lean=(0, 0, 0), eyes=(0, 0), wink=(0, 0), brow_up=(0, 0), brow_turn=(0, 0), wow=0., flap=0., droop=0., feel=(0, 0), duck=0., sign=0.)

flaps = lambda *at: sum(([(a, 0), (a + 4, 24), (a + 8, 0)] for a in at), [])
LOVE = (-24, 4)                                     # where the light is, for his eyes

IDLE = dict(
    beat=[(1, 1), (6, 1.10), (12, 1), (17, 1.06), (25, 1), (41, 1), (46, 1.10), (52, 1), (57, 1.06), (65, 1), (81, 1), (86, 1.10), (92, 1), (97, 1.06), (105, 1), (121, 1)],
    wobble=[(1, (0, 0, 0)), (31, (.25, .4, 0)), (61, (0, 0, 0)), (91, (-.25, -.4, 0)), (121, (0, 0, 0))],
    # he watches the beach, then the moth, and enjoys his job
    head=[(1, (0, 0, 0)), (22, (3, 0, -16)), (44, (3, 0, -16)), (64, (0, 3, 24)), (92, (0, 5, 24)), (121, (0, 0, 0))], look=[(1, (0, 0)), (14, (-22, -6)), (46, (-22, -6)), (56, (30, 0)), (96, (30, 0)), (108, (0, 0)), (121, (0, 0))],
    lids=[(1, (0, 0)), (48, (0, 0)), (51, (1, 1)), (55, (0, 0)), (70, (.35, .25)), (94, (.35, .25)), (104, (0, 0)), (121, (0, 0))], brows=[(1, (0, 0)), (66, (0, 0)), (74, (.16, 10)), (92, (.16, 10)), (106, (0, 0)), (121, (0, 0))],
    jaw=[(1, 0), (66, 0), (72, 5), (76, 1), (80, 5), (84, 1), (88, 5), (94, 0), (121, 0)], arm_out=[(1, (0, 0, 0)), (31, (0, 3, 0)), (61, (0, 0, 0)), (91, (0, 4, 0)), (121, (0, 0, 0))], arm_in=[(1, (0, 0, 0)), (40, (0, 4, 0)), (80, (0, -2, 0)), (121, (0, 0, 0))],
    swat=[(1, (0, 0, 0)), (31, (4, 0, 0)), (61, (0, 0, 0)), (74, (16, 0, 0)), (82, (-4, 0, 0)), (90, (12, 0, 0)), (100, (0, 0, 0)), (121, (0, 0, 0))],
    # he only wants to look at it
    lean=[(1, (0, -1.5, -14)), (40, (0, -3, -17)), (58, (0, -3.2, -17)), (74, (0, -.5, -9)), (98, (0, -.5, -9)), (121, (0, -1.5, -14))], eyes=[(1, LOVE), (64, LOVE), (70, (16, -4)), (98, (16, -4)), (106, LOVE), (121, LOVE)],
    wink=[(1, (-14, -14)), (40, (-26, -26)), (60, (-26, -26)), (66, (45, 45)), (70, (0, 0)), (84, (0, 0)), (88, (50, 0)), (94, (0, 0)), (102, (45, 45)), (107, (-14, -14)), (121, (-14, -14))],
    brow_up=[(1, (.10, .10)), (40, (.26, .26)), (60, (.26, .26)), (74, (0, .1)), (98, (0, .1)), (121, (.10, .10))], brow_turn=[(1, (8, -8)), (40, (18, -18)), (60, (18, -18)), (74, (0, -6)), (98, (0, -6)), (121, (8, -8))],
    hand_L=[(1, 'longing'), (44, 'nearly'), (58, 'nearly'), (74, 'longing'), (121, 'longing')], hand_R=[(1, 'come_a'), (12, 'come_b'), (24, 'come_a'), (36, 'come_b'), (50, 'come_a'), (74, 'come_a'), (82, 'come_b'), (90, 'come_a'), (98, 'come_b'), (108, 'come_a'), (121, 'come_a')],
    flap=[(1, 0)] + flaps(8, 16, 66, 74, 82) + [(121, 0)], feel=[(1, (0, 0)), (30, (7, 3)), (58, (-6, 0)), (90, (6, -3)), (121, (0, 0))], duck=[(1, 0), (31, 5), (61, 0), (91, -5), (121, 0)], sign=[(1, 0), (31, 5), (61, 0), (91, -5), (121, 0)])
WAIT = dict(IDLE, lift=[(1, PEEK), (31, PEEK + .05), (61, PEEK), (91, PEEK + .05), (121, PEEK)], lid=[(1, 104), (61, 107), (121, 104)])


def begins(clip, *channels):
    """The first value of a channel, so a clip can start where another one does."""
    return {c: clip[c][0][1] for c in channels}


def hold(clip, last, **more):
    """Everything from the first moment of a clip, and what is different."""
    out = {c: [(1, k[0][1]), (last, k[0][1])] for c, k in clip.items()}
    out.update(more)
    return out


buzz = lambda a, b, step, p, q: [(f, p if k % 2 else q) for k, f in enumerate(range(a, b, step))]
A = {c: k[0][1] for c, k in IDLE.items()}
TABLE = {
    'BugZapper_Idle': IDLE,
    'BugZapper_BagWait': WAIT,
    'BugZapper_Attack': dict(
        beat=[(1, 1), (5, 1.12), (9, 1), (13, 1.14), (17, 1), (21, 1.18), (25, 1), (28, 1.20), (31, 1), (SHOT, 1.45)] + buzz(40, END, 3, 1.38, 1.18) + [(END + 4, .82), (100, 1), (118, 1.08), (128, 1), (146, 1.10), (152, 1), (166, 1)],
        wobble=[(1, (0, 0, 0)), (32, (0, 0, 0))] + buzz(35, END, 3, (1.0, 1.4, 1.5), (-1.0, -1.4, -1.5)) + [(END + 6, (0, 0, 0)), (166, (0, 0, 0))],
        burst=[(1, 0), (SHOT - 2, 0), (SHOT + 2, 1.05)] + buzz(SHOT + 5, END - 2, 3, .92, 1.02) + [(END + 4, 0), (166, 0)],
        # Livewire knows exactly what comes next
        head=[(1, (0, 0, 0)), (14, (0, 6, 26)), (31, (2, 9, 28)), (37, (-9, 0, 16))] + buzz(42, 92, 5, (-13, 4, 14), (-3, -4, 14)) + [(104, (0, 0, 20)), (138, (0, 6, 24)), (166, (0, 0, 0))],
        look=[(1, (0, 0)), (10, (30, 0)), (150, (30, 0)), (160, (0, 0)), (166, (0, 0))], lids=[(1, (0, 0)), (14, (.35, .25)), (30, (.45, .30)), (35, (-.1, -.1)), (46, (-.1, -.1)), (52, (.55, .55)), (90, (.55, .55)), (100, (0, 0)), (166, (0, 0))],
        brows=[(1, (0, 0)), (14, (.18, 12)), (30, (.22, 14)), (36, (.40, -6)), (92, (.30, -6)), (110, (0, 0)), (166, (0, 0))], jaw=[(1, 0), (30, 1), (37, 13)] + buzz(42, 92, 5, 12, 5) + [(102, 0), (166, 0)],
        hair=[(1, 1), (33, 1), (37, 1.22)] + buzz(40, END, 3, 1.12, 1.24) + [(96, 1), (166, 1)], cap=[(1, 0), (33, 0), (38, .9), (44, .45), (50, .75), (56, .5), (74, .6), (88, 0), (166, 0)],
        arm_out=[(1, (0, 0, 0)), (20, (0, 6, 0)), (32, (8, 10, 0)), (40, (-10, -4, 0)), (52, (6, 8, 0)), (62, (-10, -4, 0)), (74, (6, 8, 0)), (92, (0, 0, 0)), (166, (0, 0, 0))],
        swat=[(1, (0, 0, 0)), (20, (-14, 0, 0)), (32, (-30, 0, 0)), (40, (74, 0, 0)), (44, (58, 0, 0)), (54, (-24, 0, 0)), (62, (76, 0, 0)), (66, (60, 0, 0)), (78, (-10, 0, 0)), (92, (6, 0, 0)), (104, (0, 0, 0)), (166, (0, 0, 0))],
        arm_in=[(1, (0, 0, 0)), (30, (0, -6, 0)), (36, (0, 12, 0)), (END, (0, 10, 0)), (96, (0, 0, 0)), (166, (0, 0, 0))], switch=[(1, 0), (30, 0), (35, 40), (END, 40), (84, 0), (166, 0)],
        # Big Phony can't help it. Every single time
        lean=[(1, A['lean']), (20, (0, -3.4, -18)), (30, (0, -4, -19)), (SHOT, (-1, 1.5, -10))] + buzz(39, END, 3, (-1, 2.6, -8), (1, .4, -12)) + [(86, (0, 2, -8)), (98, (0, -2, -6)), (108, (0, 1, -6)), (134, (0, 0, -8)), (152, (0, -1.5, -14)), (166, A['lean'])],
        eyes=[(1, LOVE), (92, LOVE), (98, (-6, 0)), (103, (-22, 2)), (126, (-22, 2)), (134, LOVE), (166, LOVE)],
        wink=[(1, A['wink']), (20, (-32, -32)), (30, (-34, -34)), (36, (-40, -40)), (84, (-40, -40)), (90, (30, 30)), (95, (-20, 10)), (100, (36, 40)), (106, (14, 14)), (124, (14, 14)), (130, (40, 40)), (136, (-24, -24)), (166, A['wink'])],
        brow_up=[(1, A['brow_up']), (24, (.30, .30)), (36, (.42, .42)), (84, (.42, .42)), (100, (-.1, -.05)), (126, (0, 0)), (138, (.24, .24)), (166, A['brow_up'])], brow_turn=[(1, A['brow_turn']), (24, (20, -20)), (36, (24, -24)), (84, (24, -24)), (100, (-10, 12)), (126, (-6, 8)), (138, (18, -18)), (166, A['brow_turn'])],
        wow=[(1, 0), (SHOT - 2, 0), (SHOT - 1, 1), (92, 1), (93, 0), (166, 0)],
        hand_L=[(1, 'longing'), (16, 'nearly'), (26, 'nearly'), (TOUCH, 'touch'), (END + 2, 'touch'), (92, 'longing'), (102, 'finger'), (124, 'finger'), (142, 'longing'), (166, 'longing')],
        hand_R=[(1, 'come_a'), (9, 'come_b'), (18, 'come_a'), (30, 'come_a'), (SHOT, 'stiff'), (END, 'stiff'), (94, 'come_a'), (146, 'come_a'), (154, 'come_b'), (166, 'come_a')],
        flap=[(1, 0)] + flaps(4, 12, 20) + [(32, 0), (SHOT, 26)] + buzz(38, END, 2, 24, 12) + [(92, 28), (122, 28), (136, 0)] + flaps(140, 148) + [(166, 0)], droop=[(1, 0), (END, 0), (92, 13), (122, 13), (138, 0), (166, 0)],
        feel=[(1, (0, 0)), (30, (-10, 4)), (SHOT, (-34, 0))] + buzz(38, END, 2, (-38, 6), (-28, -6)) + [(88, (14, 26)), (120, (10, 24)), (138, (0, 0)), (166, (0, 0))], duck=[(1, 0), (32, 0)] + buzz(SHOT, END, 3, 13, -13) + [(86, 0), (166, 0)], sign=[(1, 0), (32, 0)] + buzz(SHOT, END, 4, 14, -10) + [(96, 6), (112, 0), (166, 0)]),
    # the lid opens and the bag stands there, for everybody to see
    'BugZapper_BagUp': hold(IDLE, 25, lift=[(1, 0), (7, 0), (15, PEEK + .14), (20, PEEK - .04), (25, PEEK)], lid=[(1, 0), (4, -0), (11, 118), (17, 98), (25, 104)], wobble=[(1, (0, 0, 0)), (4, (1, 0, 0)), (10, (-1.6, 0, 0)), (17, (.6, 0, 0)), (25, (0, 0, 0))],
                             head=[(1, (0, 0, 0)), (13, (-12, 0, 16)), (25, (0, 0, 0))], look=[(1, (0, 0)), (8, (24, 16)), (18, (24, 16)), (25, (0, 0))], eyes=[(1, LOVE), (8, (-24, 20)), (18, (-24, 20)), (25, LOVE)]),
    # and off it goes
    'BugZapper_BagThrow': hold(IDLE, 61, lift=[(1, PEEK), (8, .12), (10, .12), (THROW, 1.0), (17, 1.10), (22, .94), (27, 1.03), (33, 1), (46, 0), (61, 0)], lid=[(1, 104), (8, 88), (13, 124), (20, 108), (42, 110), (50, -0), (52, 9), (55, 0), (61, 0)],
                                wobble=[(1, (0, 0, 0)), (8, (1.6, 0, 0)), (15, (-3.2, 0, 0)), (22, (1.6, 0, 0)), (30, (-.6, 0, 0)), (38, (0, 0, 0)), (50, (1.0, 0, 0)), (56, (-.3, 0, 0)), (61, (0, 0, 0))], beat=[(1, 1), (8, .8), (15, 1.35), (24, 1), (61, 1)],
                                head=[(1, (0, 0, 0)), (12, (-10, 0, 14)), (22, (-14, 0, 6)), (40, (0, 0, 0)), (61, (0, 0, 0))], look=[(1, (0, 0)), (8, (20, 14)), (20, (4, 22)), (34, (0, -8)), (50, (0, 0)), (61, (0, 0))], jaw=[(1, 0), (12, 0), (18, 9), (34, 4), (46, 0), (61, 0)],
                                eyes=[(1, LOVE), (8, (-24, 18)), (18, (-10, 24)), (34, (0, -6)), (48, LOVE), (61, LOVE)], wink=[(1, A['wink']), (12, (-34, -34)), (36, (-28, -28)), (61, A['wink'])], hand_R=[(1, 'come_a'), (12, 'up'), (18, 'point'), (32, 'up'), (46, 'come_a'), (61, 'come_a')],
                                flap=[(1, 0)] + flaps(14, 23, 32) + [(61, 0)]),
    'BugZapper_KnockedOut': dict(
        beat=[(1, 1), (6, 1.3), (12, .7), (17, 1.0), (22, .4), (26, .4), (27, 0), (61, 0)], wobble=[(1, (0, 0, 0)), (6, (0, 3, 0)), (12, (0, -2, 0)), (20, (0, 1, 0)), (28, (0, 0, 0)), (61, (0, 0, 0))],
        shine=[(1, 1), (5, 1), (6, 0), (9, 0), (10, 1), (13, 1), (14, 0), (18, 0), (19, 1), (21, 1), (22, 0), (61, 0)], out=[(1, 0), (27, 0), (28, 1), (61, 1)], out_swing=[(1, 0), (28, 88), (36, -20), (43, 12), (50, -6), (56, 2), (61, 0)],
        head=[(1, (0, 0, 0)), (8, (-8, 0, 10)), (24, (15, -8, 6)), (30, (11, -6, 6)), (36, (14, -8, 6)), (61, (14, -8, 6))], look=[(1, (0, 0)), (8, (26, 0)), (22, (6, -22)), (61, (6, -22))], lids=[(1, (0, 0)), (8, (-.1, -.1)), (24, (.72, .85)), (61, (.72, .85))],
        brows=[(1, (0, 0)), (8, (.35, -8)), (26, (.05, -22)), (61, (.05, -22))], jaw=[(1, 0), (8, 8), (26, 9), (61, 9)], hair=[(1, 1), (8, 1.1), (26, .86), (61, .86)], cap=[(1, 0), (8, .5), (26, -.35), (61, -.35)],
        arm_out=[(1, (0, 0, 0)), (10, (0, 8, 0)), (30, (0, -16, 0)), (61, (0, -16, 0))], swat=[(1, (0, 0, 0)), (10, (-10, 0, 0)), (32, (0, -142, 0)), (38, (0, -128, 0)), (45, (0, -138, 0)), (61, (0, -134, 0))], arm_in=[(1, (0, 0, 0)), (30, (0, 12, 0)), (61, (0, 12, 0))],
        # his second opera death of the day
        lean=[(1, A['lean']), (8, (0, -4, -16)), (20, (-2, 3, -4)), (32, (-3.5, -2.5, -8)), (61, (-3, -2, -8))], eyes=[(1, LOVE), (20, LOVE), (30, (0, 0)), (61, (0, 0))], wink=[(1, A['wink']), (8, (-38, -38)), (20, (-30, -30)), (34, (52, 52)), (61, (52, 52))],
        brow_up=[(1, A['brow_up']), (8, (.4, .4)), (61, (.2, .2))], brow_turn=[(1, A['brow_turn']), (8, (24, -24)), (61, (24, -24))], wow=[(1, 0), (6, 0), (7, 1), (61, 1)],
        hand_L=[(1, 'longing'), (12, 'nearly'), (30, 'chest'), (61, 'chest')], hand_R=[(1, 'come_a'), (10, 'up'), (28, 'brow'), (61, 'brow')], flap=[(1, 0), (8, 20), (24, 20), (36, 34), (61, 34)], droop=[(1, 0), (14, 0), (34, 19), (40, 16), (61, 17)],
        feel=[(1, (0, 0)), (10, (-20, 0)), (32, (20, 36)), (61, (18, 34))], duck=[(1, 0), (10, 8), (32, -16), (61, -16)], sign=[(1, 0), (12, 12), (26, -8), (40, 3), (61, 0)])}


def turn(x=0, y=0, z=0):
    return Euler([a * pi / 180 for a in (x, y, z)]).to_quaternion()


def value(clip, channel, frame):
    keys = TABLE[clip].get(channel)
    if not keys: return REST[channel]
    if frame <= keys[0][0]: return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if frame <= b:
            t = (frame - a) / (b - a)
            t = t * t * (3 - 2 * t)
            return tuple(x + (y - x) * t for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * t
    return keys[-1][1]


def hand(clip, side, frame):
    """Wrist, fingers, palm and elbow of a hand on its way from one place to the next, round his face and not across it."""
    keys = TABLE[clip]['hand_' + side]
    if frame <= keys[0][0]: return [V(q) for q in HANDS[keys[0][1]]]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if frame <= b:
            t = (frame - a) / (b - a)
            t = t * t * (3 - 2 * t)
            m, n = [V(x) for x in HANDS[p]], [V(x) for x in HANDS[q]]
            far = min(1, (m[0] - n[0]).length / 5)
            return [m[0].lerp(n[0], t) + V((0, -1.1, 0)) * far * sin(pi * t)] + [m[k].normalized().slerp(n[k].normalized(), t, m[k].normalized()) for k in (1, 2)] + [m[3].lerp(n[3], t)]
    return [V(q) for q in HANDS[keys[-1][1]]]


def elbow(s, h, l1, l2, pole):
    d = h - s
    L = min(d.length, (l1 + l2) * .999)
    w = d.normalized()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    q = V(pole) - s
    q = (q - w * q.dot(w)).normalized()
    return s + w * a + q * max(0, l1 * l1 - a * a) ** .5


def pulses(clip, frame):
    """Three lumps of current on their way up the cable. They hurry before the big one, and stop when the light goes out."""
    L = shape.WIRE_LONG
    if clip in ('BugZapper_Idle', 'BugZapper_BagWait'): run = (frame - 1) / 120
    elif clip == 'BugZapper_Attack':
        a, b = min(1, (frame - 1) / 75), min(1, max(0, (frame - 100) / 66))
        run = 5 * a ** 1.2 + b ** 1.3
    elif clip == 'BugZapper_KnockedOut': run = .10 * (1 - (1 - min(1, (frame - 1) / 14)) ** 2)
    else: run = {'BugZapper_BagUp': 1, 'BugZapper_BagThrow': 1}[clip] * (frame - 1) / LENGTH[clip]
    for k in range(3):
        t = ((k + .35 + run) / 3) % 1
        size = min(1, t / .08, (1 - t) / .06)
        if clip == 'BugZapper_KnockedOut': size *= max(0, 1 - (frame - 1) / 20)
        yield k + 1, L * (.03 + .94 * t), max(GONE, size)


def pose(clip, frame, where):
    """bone -> (shift in metres, turn, size). where: rest positions of the bones."""
    c = {k: value(clip, k, frame) for k in REST}
    o = {}
    zero, one, still = V((0, 0, 0)), V((1, 1, 1)), Quaternion()

    def put(bone, shift=zero, q=still, size=one):
        o[bone] = (V(shift), q, V(size) if not isinstance(size, (int, float)) else V((size,) * 3))
    zapping = clip == 'BugZapper_Attack' and SHOT <= frame < END
    beat3 = int(frame // 3) % 2

    # ---- the lamp
    put('lamp', q=turn(*c['wobble']))
    put('heart', size=max(GONE, c['beat'] * (1 if c['shine'] > .5 or c['beat'] > .01 else 0)))
    lit = max(GONE, 1 if c['shine'] > .5 else 0)
    put('halo', size=lit)
    for k, n in enumerate('ab'): put('light_' + n, size=lit if not (zapping and beat3 == k and frame % 9 < 3) else GONE)
    put('lid', q=turn(-c['lid']))
    drop = (c['lift'] - 1) * (shape.LIFT_HIGH - shape.LIFT_LOW)
    put('lift', (0, 0, drop))
    put('bag')
    long = shape.LIFT_HIGH - .3 - where['spring'].z
    put('spring', size=(1, 1, max(.02, (long + drop) / long)))
    put('out', q=turn(c['out_swing']), size=max(GONE, c['out']))
    put('burst', size=max(GONE, c['burst']))
    for k, n in enumerate('ab'):
        put('zap_' + n, q=turn(0, 0, 0), size=1 if zapping and beat3 == k else GONE)
        spark = c['shine'] > .5 and not zapping and int(frame // 4) % 2 == k and (frame % 40 > 12 or clip == 'BugZapper_Attack')
        put('spark_' + n, size=1 if spark else GONE)
    for k, s, size in pulses(clip, frame):
        p, d = shape.on_wire(s)
        put('pulse_%d' % k, p, V((0, 0, 1)).rotation_difference(d), size)

    # ---- Livewire
    put('livewire_head', q=turn(*c['head']))
    put('livewire_jaw', q=turn(c['jaw']))
    put('livewire_hair', size=(1 + (c['hair'] - 1) * .4, 1 + (c['hair'] - 1) * .4, c['hair']))
    put('livewire_cap', (0, .25 * c['cap'], .85 * max(0, c['cap'])), turn(-9 * c['cap'], 6 * c['cap']))
    for s, k in (('L', 0), ('R', 1)):
        put('livewire_eye_' + s, q=turn(0, 0, c['look'][0]) @ turn(-c['look'][1]))
        put('livewire_lid_' + s, q=turn(shape.LID_OPEN * 1.12 * c['lids'][k]))
        put('livewire_brow_' + s, (0, -.10 * abs(c['brows'][0]), c['brows'][0]), turn(0, (1 if s == 'L' else -1) * c['brows'][1]))
    put('livewire_arm_L', q=turn(*c['arm_out']))
    put('livewire_arm_R', q=turn(*c['arm_in']))
    put('swatter', q=turn(*c['swat']))
    put('livewire_switch', q=turn(c['switch']))

    # ---- Big Phony. His places are seen from himself, the lamp's from the world
    body = turn(0, 0, c['lean'][2]) @ turn(c['lean'][0], c['lean'][1])
    foot = where['phony']
    put('phony', q=body)
    put('phony_mouth', size=GONE if c['wow'] > .5 else 1)
    put('phony_wow', size=1 if c['wow'] > .5 else GONE)
    for s, k in (('L', 0), ('R', 1)):
        axis = shape.AXES['BP_Lid_' + s][0]
        put('phony_eye_' + s, q=turn(0, 0, c['eyes'][0]) @ turn(-c['eyes'][1]))
        put('phony_lid_' + s, q=Quaternion(axis, c['wink'][k] * pi / 180))
        put('phony_brow_' + s, (0, 0, c['brow_up'][k]), Quaternion(shape.AXES['BP_Brow_' + s][1], c['brow_turn'][k] * pi / 180))
        a, e0, h0 = shape.SHOULDER[s], shape.ELBOW[s], shape.WRIST[s]
        h, along, flat, pole = hand(clip, s, frame)
        if s == 'L' and frame_near_lamp(clip, frame):                    # these places are on the lamp, so they stay there when he sways
            back = body.inverted()
            h, along, flat, pole = foot + back @ (h - foot), back @ along, back @ flat, foot + back @ (pole - foot)
        if zapping: h += V((.05 * sin(frame * 2.7), .05 * sin(frame * 3.9), .05 * sin(frame * 3.1)))
        e = elbow(a, h, (e0 - a).length, (h0 - e0).length, pole)
        h = e + (h - e).normalized() * (h0 - e0).length
        q1 = (e0 - a).rotation_difference(e - a)
        q2 = (h0 - e0).rotation_difference(h - e)
        q3 = (shape.basis(along, flat) @ shape.basis(shape.FINGERS[s], shape.PALM[s]).transposed()).to_quaternion()
        put('phony_upper_' + s, q=q1)
        put('phony_fore_' + s, q=q1.inverted() @ q2)
        put('phony_hand_' + s, q=q2.inverted() @ q3)
        side = 1 if s == 'R' else -1
        put('wing_' + s, q=turn(0, side * c['droop'], 0) @ turn(0, 0, side * c['flap']))
        put('feeler_' + s, q=turn(c['feel'][1], -side * c['feel'][0] * -1, 0), size=(1, 1, 1.0))
    put('duck', q=turn(0, c['duck']))
    put('moth_sign', q=turn(c['sign']))

    # ---- smoke from his finger and both aerials
    for k in (1, 2, 3):
        t = (frame - END - 2 - 3 * k) / 34 if clip == 'BugZapper_Attack' else -1
        p = shape.TOUCH + V((.7, -.4, .2)) if k == 1 else shape.FEELER_TIP['L' if k == 2 else 'R']
        up = max(0, min(1, t))
        put('smoke_%d' % k, p + V((.3 * sin(up * 5 + k), 0, .3 + 3.4 * up)), turn(0, 40 * up, 90 * up), max(GONE, sin(pi * min(1, up * 1.02)) ** .7 * (.55 + .9 * up)) if 0 < t < 1 else GONE)
    return o


def frame_near_lamp(clip, frame):
    """True while his left hand is at one of the places on the lamp. In between, the difference is too small to see."""
    keys = TABLE[clip]['hand_L']
    near = ('touch', 'longing', 'nearly')
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if a <= frame <= b: return p in near and q in near
    return keys[-1][1] in near
