"""How the two of them move. pose(clip, frame) gives every bone its shift, turn and size; rig.py puts them on the skeleton.

Angles are in degrees in Blender's axes. Glare: + X looks down, + Z looks towards Whistler. Whistler's hands follow his pencil and his clipboard.
Keys: channel -> [(frame, value), ...], eased in between. A channel starts and ends where the first and last key say.
"""
from math import cos, pi, sin, tau

from mathutils import Euler, Matrix, Quaternion, Vector as V

G, W = 1.12, 1.15                                   # how much bigger the two are here than on their own towers
LENGTH = {'SpeedTrap_Idle': 120, 'SpeedTrap_Attack': 150, 'SpeedTrap_KnockedOut': 48}      # last frame is this + 1
TILT = 16                                           # he looks down at the road, or the whisker pads hide his eyes from below
LEAN = V((0, -.55, .16))                             # and leans forward for it, so the tusks stay clear of his chest
BIG = 1.6                                           # the photo is this much bigger while it is in the air, so you can see who it is
FLASH, STAMP = 18, 62                               # the surfers freeze, the photo lands on the wall

# ---- his arms at rest, in the axes of the lifeguard post
SHOULDER = {'L': V((2.20, -.55, 11.55)), 'R': V((-2.20, -.55, 11.55))}
HAND = {'L': V((4.45, -2.25, 9.45)), 'R': V((-5.35, -1.85, 12.95))}
FLAT = {'L': V((.55, -1, .25)), 'R': V((-.25, -1, .25))}
POLE = {'L': V((6.2, -.2, 11.6)), 'R': V((-4.2, -.6, 8.0))}
HIP, NECK, HEAD = V((0, .25, 7.13)), V((0, .10, 12.6)), V((0, -.35, 14.05))
WHISTLE = V((0, -3.30, 10.35))

REST = dict(
    # her
    lift=0., lean=0., sway=(0, 0, 0), yaw=0., nod=(4, 0, 0), eye=(0, 0, 0), pupil=1., top=0., bottom=0., brow=0., brow_up=0., shutter=0., bulb=1., flash=0., vane=0., zero=0.,
    # him
    body=(0, 0, 0), head=(0, 0, 0), look=(0, 0, 0), lid=0., frown=0., puff=0., cap=0., mouth=0., tail=0., breath=0., papers=0.,
    clip=(0, 0, 0), clip_turn=(0, 0, 0), hand_L=(0, 0, 0), flat_L=tuple(FLAT['L']), pole_L=tuple(POLE['L']),
    pen=(0, 0, 0), pen_turn=(0, 0, 0), hand_R=(0, 0, 0), flat_R=tuple(FLAT['R']), pole_R=tuple(POLE['R']))

# where things go while he writes, as shifts from rest
DESK, DESK_TURN = (-2.35, -1.55, 1.05), (38, 0, 178)
SHOW, SHOW_TURN = (-.85, -1.45, 2.45), (6, 0, -8)


def scribble():
    """The pencil runs over the paper, faster and faster."""
    keys = []
    for k in range(19):
        f = 46 + 2 * k
        x = (.42 if k % 2 else -.34) * (1 - .25 * (k // 6))
        keys.append((f, (3.10 + x, -2.35 + .1 * (k % 2), -1.40 - .034 * k)))
    return keys + [(85, (3.0, -2.30, -1.15)), (88, (3.05, -2.42, -2.10)), (91, (3.05, -2.42, -2.10))]


def hand_with(keys, off):
    return [(f, tuple(a + b for a, b in zip(p, off))) for f, p in keys]


WRITE = scribble()
TABLE = {
    'SpeedTrap_Idle': dict(
        eye=[(1, (0, 0, 0)), (16, (4, 0, 20)), (42, (4, 0, 21)), (58, (6, 0, -20)), (92, (6, 0, -21)), (110, (0, 0, 0)), (121, (0, 0, 0))],
        yaw=[(1, 0), (24, 7), (44, 8), (70, -8), (94, -9), (121, 0)],
        nod=[(1, (4, 0, 0)), (40, (6, 0, 0)), (80, (3, 0, 0)), (121, (4, 0, 0))],
        top=[(1, 0), (30, 6), (64, 12), (96, 9), (121, 0)], bottom=[(1, 0), (64, -4), (121, 0)], brow=[(1, 0), (64, 6), (96, 5), (121, 0)],
        vane=[(1, 0), (34, 22), (80, -16), (121, 0)],
        head=[(1, (0, 0, 0)), (20, (1, 0, 20)), (46, (2, 0, 22)), (66, (2, 0, -18)), (90, (1, 0, -20)), (121, (0, 0, 0))],
        look=[(1, (0, 0, 0)), (14, (2, 0, 14)), (46, (2, 0, 12)), (60, (2, 0, -14)), (90, (2, 0, -12)), (121, (0, 0, 0))],
        body=[(1, (0, 0, 0)), (34, (1, 0, 2.5)), (80, (1, 0, -2.5)), (121, (0, 0, 0))],
        lid=[(1, 0), (98, 0), (101, 1), (104, 0), (121, 0)], breath=[(1, 0), (31, 1), (61, 0), (91, 1), (121, 0)], tail=[(1, 0), (50, 0), (56, 9), (62, 0), (68, 9), (74, 0), (121, 0)],
        pen_turn=[(1, (0, 0, 0)), (30, (0, 5, 0)), (75, (0, -6, 0)), (121, (0, 0, 0))], pen=[(1, (0, 0, 0)), (30, (0, 0, .16)), (75, (.05, 0, -.10)), (121, (0, 0, 0))],
        hand_R=[(1, (0, 0, 0)), (30, (0, 0, .16)), (75, (.05, 0, -.10)), (121, (0, 0, 0))],
        clip=[(1, (0, 0, 0)), (40, (0, 0, .08)), (90, (0, 0, -.05)), (121, (0, 0, 0))], hand_L=[(1, (0, 0, 0)), (40, (0, 0, .08)), (90, (0, 0, -.05)), (121, (0, 0, 0))],
        papers=[(1, 0), (30, 5), (75, -5), (121, 0)]),
    'SpeedTrap_Attack': dict(
        # I SAW THAT. She stretches, holds still, and takes the picture
        lift=[(1, 0), (8, .95), (15, .55), (18, .55), (20, .25), (28, .3), (60, .1), (100, .2), (151, 0)], lean=[(1, 0), (8, 3), (16, 4), (20, -4), (28, 0), (151, 0)],
        nod=[(1, (4, 0, 0)), (8, (2, 0, 0)), (15, (12, 0, 0)), (18, (12, 0, 0)), (20, (3, 0, 0)), (27, (9, 0, 0)), (40, (4, 0, 0)), (60, (8, 0, 0)), (96, (7, 0, 0)), (151, (4, 0, 0))],
        yaw=[(1, 0), (44, 0), (62, 12), (86, 12), (104, 0), (151, 0)],
        eye=[(1, (0, 0, 0)), (8, (4, 0, 0)), (44, (8, 0, 0)), (50, (14, 0, 12)), (64, (16, 0, 24)), (84, (16, 0, 24)), (98, (6, 0, 0)), (132, (6, 0, 0)), (151, (0, 0, 0))],
        pupil=[(1, 1), (6, .66), (17, .8), (18, .42), (26, .8), (44, 1), (151, 1)],
        top=[(1, 0), (6, -22), (11, -20), (15, 10), (18, 10), (20, -10), (30, 6), (62, 20), (86, 20), (100, 12), (134, 12), (151, 0)],
        bottom=[(1, 0), (6, 6), (15, -10), (20, 0), (62, -5), (86, -5), (134, -4), (151, 0)],
        brow=[(1, 0), (6, -4), (15, 12), (22, 6), (44, 0), (62, 6), (100, 9), (134, 9), (151, 0)], brow_up=[(1, 0), (6, .34), (15, -.05), (20, .3), (30, .05), (62, .12), (100, -.03), (151, 0)],
        shutter=[(1, 0), (14, 0), (17, 1), (20, 1), (25, 0), (151, 0)], bulb=[(1, 1), (17, 1), (18, 1.3), (22, 1.1), (30, 1), (151, 1)], flash=[(1, 0), (17, 0), (18, 1), (20, 1.12), (22, .55), (25, 0), (151, 0)],
        vane=[(1, 0), (18, 0), (24, 130), (50, 340), (70, 360), (151, 360)],
        # NO RUNNING! He whistles, writes and shows
        mouth=[(1, 0), (9, 1), (30, 1), (39, 0), (151, 0)], puff=[(1, 0), (10, .2), (13, 1), (16, .75), (18, 1), (21, .75), (24, 1), (27, .75), (30, .9), (35, 0), (151, 0)],
        cap=[(1, 0), (12, 0), (14, .42), (17, .12), (19, .40), (22, .1), (25, .32), (29, 0), (87, 0), (89, .22), (93, 0), (151, 0)],
        body=[(1, (0, 0, 0)), (8, (-5, 0, 0)), (13, (6, 0, 4)), (28, (5, 0, 4)), (44, (8, 0, -4)), (86, (9, 0, -4)), (89, (11, 0, -4)), (96, (-3, 0, 2)), (104, (6, 0, 5)), (134, (6, 0, 5)), (151, (0, 0, 0))],
        head=[(1, (0, 0, 0)), (8, (-10, 0, 0)), (13, (0, 0, 4)), (30, (-1, 0, 4)), (44, (-2, 0, 8)), (64, (-1, 0, 2)), (86, (-1, 0, 8)), (96, (-8, 0, 0)), (104, (0, 0, 0)), (112, (0, 0, -14)), (122, (0, 0, 10)), (134, (0, 0, 0)), (151, (0, 0, 0))],
        look=[(1, (0, 0, 0)), (44, (0, 0, 0)), (48, (16, 0, 6)), (86, (16, 0, 6)), (94, (0, 0, 0)), (112, (3, 0, -10)), (122, (3, 0, 10)), (134, (0, 0, 0)), (151, (0, 0, 0))],
        lid=[(1, 0), (100, 0), (106, .30), (134, .30), (142, 0), (151, 0)], frown=[(1, 0), (10, .20), (30, .16), (44, -.03), (88, -.05), (96, .16), (106, -.05), (134, -.05), (151, 0)],
        breath=[(1, 0), (10, 1.5), (30, 0), (90, 0), (98, 1.5), (110, 0), (151, 0)], tail=[(1, 0), (13, 14), (20, 0), (96, 0), (102, 12), (110, 0), (151, 0)], papers=[(1, 0), (13, -14), (19, 10), (26, -6), (34, 0), (89, 10), (96, -9), (104, 6), (112, 0), (151, 0)],
        # pencil: points at the culprit, then writes
        pen=[(1, (0, 0, 0)), (7, (.2, .2, .7)), (13, (.5, -2.0, -.3)), (28, (.5, -2.0, -.2)), (38, (2.2, -2.3, .1))] + WRITE + [(98, (.6, -1.1, .6)), (110, (0, 0, 0)), (151, (0, 0, 0))],
        pen_turn=[(1, (0, 0, 0)), (7, (-16, -8, 0)), (13, (78, 0, -22)), (17, (70, 0, -22)), (21, (82, 0, -22)), (25, (72, 0, -22)), (28, (76, 0, -22)), (38, (60, 128, 0)), (46, (14, 148, 0)), (91, (14, 150, 0)), (100, (0, 60, 0)), (110, (0, 0, 0)), (151, (0, 0, 0))],
        hand_R=[(1, (0, 0, 0)), (7, (.2, .3, .7)), (13, (1.0, -1.9, -.6)), (28, (1.0, -1.9, -.5)), (38, (2.9, -1.6, .1))] + hand_with(WRITE, (1.05, .55, -.15)) + [(98, (1.0, -.7, .7)), (110, (0, 0, 0)), (151, (0, 0, 0))],
        flat_R=[(1, tuple(FLAT['R'])), (13, (-.9, -.3, .3)), (28, (-.9, -.3, .3)), (44, (0, -.6, 1)), (91, (0, -.6, 1)), (110, tuple(FLAT['R'])), (151, tuple(FLAT['R']))],
        clip=[(1, (0, 0, 0)), (10, (0, 0, .2)), (28, (0, -.2, .2)), (42, DESK), (86, DESK), (89, tuple(a + b for a, b in zip(DESK, (0, .05, -.22)))), (92, DESK), (98, (-.7, -1.9, 1.7)), (104, SHOW), (110, (-.85, -1.7, 2.35)), (116, SHOW), (122, (-.85, -1.7, 2.35)), (134, SHOW), (151, (0, 0, 0))],
        clip_turn=[(1, (0, 0, 0)), (28, (0, 0, 10)), (42, DESK_TURN), (92, DESK_TURN), (98, (20, 0, 80)), (104, SHOW_TURN), (110, (14, 0, -8)), (116, SHOW_TURN), (122, (14, 0, -8)), (134, SHOW_TURN), (151, (0, 0, 0))],
        hand_L=[(1, (0, 0, 0)), (28, (0, -.2, .2)), (42, (-1.65, -1.75, .35)), (92, (-1.65, -1.75, .35)), (98, (-.6, -1.6, .9)), (104, (-1.15, -1.55, 1.35)), (110, (-1.15, -1.8, 1.25)), (116, (-1.15, -1.55, 1.35)), (122, (-1.15, -1.8, 1.25)), (134, (-1.15, -1.55, 1.35)), (151, (0, 0, 0))],
        flat_L=[(1, tuple(FLAT['L'])), (42, (0, -.5, 1)), (92, (0, -.5, 1)), (104, (.3, -1, .1)), (134, (.3, -1, .1)), (151, tuple(FLAT['L']))]),
    'SpeedTrap_KnockedOut': dict(
        # the first blink since 1887
        lift=[(1, 0), (7, .8), (26, -.25), (32, -.15), (49, -.2)], lean=[(1, 0), (7, -3), (26, 7), (34, 5), (49, 6)], sway=[(1, (0, 0, 0)), (7, (-1, 0, 0)), (28, (2.2, 2.0, 0)), (49, (1.8, 1.8, 0))],
        nod=[(1, (4, 0, 0)), (7, (-6, 0, 0)), (26, (16, 0, 0)), (34, (13, 0, 0)), (49, (15, 0, 0))], top=[(1, 0), (6, -22), (12, -20), (24, 40), (49, 40)], bottom=[(1, 0), (6, 6), (24, -22), (49, -22)],
        brow=[(1, 0), (6, -3), (26, -12), (49, -12)], brow_up=[(1, 0), (6, .32), (26, .1), (49, .1)], pupil=[(1, 1), (6, .6), (49, .6)], vane=[(1, 0), (10, 40), (30, 80), (49, 75)], zero=[(1, 0), (23, 0), (24, 1), (49, 1)],
        body=[(1, (0, 0, 0)), (5, (-9, 0, 0)), (19, (10, 5, 0)), (26, (7, 4, 0)), (49, (9, 5, 0))], head=[(1, (0, 0, 0)), (5, (-20, 0, 0)), (19, (-2, 9, 8)), (49, (0, 11, 10))], frown=[(1, 0), (5, .24), (19, -.02), (49, -.05)], cap=[(1, 0), (5, .8), (11, .1), (19, 0), (49, 0)],
        lid=[(1, 0), (6, 0), (19, .7), (30, 1), (49, 1)], tail=[(1, 0), (6, 12), (22, -8), (49, -8)], papers=[(1, 0), (6, -16), (20, 14), (30, 4), (49, 8)],
        clip=[(1, (0, 0, 0)), (6, (.2, -.2, .5)), (20, (-.55, -.85, -.30)), (49, (-.55, -.85, -.30))], clip_turn=[(1, (0, 0, 0)), (20, (-20, 14, 6)), (49, (-20, 14, 6))], hand_L=[(1, (0, 0, 0)), (6, (.2, -.2, .5)), (20, (-.75, -.55, -.15)), (49, (-.75, -.55, -.15))],
        pen=[(1, (0, 0, 0)), (6, (0, 0, .5)), (20, (.95, -.85, -3.2)), (49, (.95, -.85, -3.3))], pen_turn=[(1, (0, 0, 0)), (20, (24, -46, 0)), (49, (24, -50, 0))], hand_R=[(1, (0, 0, 0)), (6, (0, 0, .5)), (20, (1.5, -.5, -3.4)), (49, (1.5, -.5, -3.5))], pole_R=[(1, tuple(POLE['R'])), (20, (-6, -.4, 10.4)), (49, (-6, -.4, 10.4))]),
}


def turn(x=0, y=0, z=0):
    return Euler([a * pi / 180 for a in (x, y, z)]).to_quaternion()


def value(clip, channel, frame):
    keys = TABLE[clip].get(channel)
    if not keys:
        return REST[channel]
    if frame <= keys[0][0]:
        return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if frame <= b:
            t = (frame - a) / (b - a)
            t = t * t * (3 - 2 * t)
            return tuple(x + (y - x) * t for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * t
    return keys[-1][1]


def basis(along, flat):
    """Axes of a flipper: the way it points and the way its flat side faces."""
    w = V(along).normalized()
    f = V(flat)
    f = (f - w * f.dot(w)).normalized()
    return Matrix((f.cross(w), f, w)).transposed()


def elbow(s, h, l1, l2, pole):
    d = h - s
    L = min(d.length, (l1 + l2) * .999)
    w = d.normalized()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    q = V(pole) - s
    q = (q - w * q.dot(w)).normalized()
    return s + w * a + q * max(0, l1 * l1 - a * a) ** .5


UPPER, LOWER = 1.15, 2.65
ELBOW = {s: elbow(SHOULDER[s], HAND[s], UPPER, LOWER, POLE[s]) for s in 'LR'}


def pose(clip, frame, where):
    """bone -> (shift in metres, turn, size). where: rest positions of the bones, on the tower."""
    c = {k: value(clip, k, frame) for k in REST}
    o = {}
    zero, one = V((0, 0, 0)), V((1, 1, 1))
    still = Quaternion()

    def put(bone, shift=zero, q=still, size=one):
        o[bone] = (V(shift), q, V(size) if not isinstance(size, (int, float)) else V((size,) * 3))

    # ---- Glare
    put('glare_sway', q=turn(*c['sway']))
    put('glare_neck', (0, 0, c['lift'] * G), turn(c['lean']))
    put('glare_turn', q=turn(0, 0, c['yaw']))
    put('glare_head', q=turn(*c['nod']))
    put('glare_eye', q=turn(*c['eye']))
    put('glare_pupil', size=(c['pupil'], 1, c['pupil']))
    put('glare_lid_top', q=turn(c['top']))
    put('glare_lid_bottom', q=turn(c['bottom'] + .8 * max(0, c['eye'][0])))
    put('glare_brow_L', (0, 0, c['brow_up'] * G), turn(0, c['brow']))
    put('glare_brow_R', (0, 0, c['brow_up'] * G), turn(0, -c['brow']))
    put('glare_shutter', (0, 0, -.26 * G * c['shutter']))
    put('glare_bulb', size=c['bulb'])
    put('glare_flash', size=max(.001, c['flash']), q=turn(0, 11 * frame))
    put('glare_vane', q=turn(0, 0, c['vane']))
    put('glare_days', size=max(.001, 1 - c['zero']))
    put('glare_zero', size=max(.001, c['zero']))

    # ---- the photo: out of the slot like a tongue, through the air, onto the wall, and in the end the pin gives up
    home = where['photo']
    head = where['glare_head'] + V((0, 0, c['lift'] * G))
    nod = turn(*c['nod'])
    slot = lambda out: head + nod @ (V((0, -1.05 - out, -3.03)) * G)
    flat_ = turn(-90, 0, 0)                                      # lying in the slot, picture up
    if clip != 'SpeedTrap_Attack' or frame < 26:
        put('photo', slot(0) - home, flat_, .001)
    elif frame <= 46:
        t = min(1, (frame - 26) / 16)
        buzz = .05 * sin(frame * 2.4) if frame < 42 else 0
        droop = 26 * t * t
        put('photo', slot(1.62 * t) + V((buzz, 0, -.25 * t * t)) - home, nod @ turn(-90 + droop), BIG)
    elif frame <= STAMP:
        t = (frame - 46) / (STAMP - 46)
        s = t * t * (3 - 2 * t)
        a = slot(1.62) + V((0, 0, -.25))
        p = a.lerp(home + V((0, -.02, 0)), s) + V((0, -1.6 * sin(pi * t), 1.5 * sin(pi * t)))
        put('photo', p - home, turn(-64 + 64 * s, 0, 360 * s), BIG + (1 - BIG) * s)
    elif frame <= 136:
        k = max(0, 1 - (frame - STAMP) / 14)
        put('photo', q=turn(0, 12 * k * sin((frame - STAMP) * 1.1) - 4 * (1 - k)), size=1 + .22 * max(0, 1 - (frame - STAMP) / 4))
    else:
        t = (frame - 136) / 14
        put('photo', (.35 * sin(5 * t), -.45 * t, -2.0 * t * t), turn(-70 * t, -4 + 30 * t), max(.001, 1 if t < .72 else 1 - (t - .72) / .26))

    # ---- lights: whole turns in every clip, so the clips fit together
    turns = {'SpeedTrap_Idle': 3, 'SpeedTrap_Attack': 6, 'SpeedTrap_KnockedOut': 1}[clip]
    a = 360 * turns * (frame - 1) / LENGTH[clip]
    if clip == 'SpeedTrap_KnockedOut':
        a = 360 * turns * (1 - (1 - min(1, (frame - 1) / 40)) ** 2)
    put('light_red', q=turn(0, 0, a))
    put('light_blue', q=turn(0, 0, -a))

    # ---- Whistler
    put('whistler_body', q=turn(*c['body']), size=1 + .010 * c['breath'])
    head = turn(c['head'][0] + TILT, *c['head'][1:])
    put('whistler_head', LEAN, head)
    for s in 'LR':
        side = 1 if s == 'L' else -1
        put('whistler_eye_' + s, q=turn(*c['look']))
        put('whistler_lid_' + s, q=turn(66 * c['lid']))
        put('whistler_brow_' + s, (0, 0, c['frown'] * W))
        put('whistler_pad_' + s, size=(1 + .26 * c['puff'], 1 + .16 * c['puff'], 1 + .30 * c['puff']))
        put('whistler_tail_' + s, q=turn(-c['tail'], 0, side * c['tail'] * .5))
    put('whistler_cap', (0, .1 * c['cap'] * W, c['cap'] * W), turn(-9 * c['cap']))
    put('whistler_receipts', q=turn(c['papers'], 0, c['papers'] * .6))
    # the whistle travels from his belly to his mouth, always on its cord
    m = c['mouth']
    lips = NECK + LEAN / W + head @ (HEAD + V((0, -2.30, -.98)) - NECK)
    p = WHISTLE.lerp(lips, m) + V((0, -1.1 * sin(pi * m), 0))
    q = turn(-82 * m) if m < 1 else turn(-82)
    put('whistler_whistle', (p - WHISTLE) * W, q)
    for s in 'LR':
        o['whistler_cord_' + s] = p + q @ V((0, -.06, .60))      # where the lower end is, in his axes. rig.py stretches the cord
    # hands and what they hold
    put('clipboard', V(c['clip']) * W, turn(*c['clip_turn']))
    put('pencil', V(c['pen']) * W, turn(*c['pen_turn']))
    for s in 'LR':
        a, e0, h0 = SHOULDER[s], ELBOW[s], HAND[s]
        h = h0 + V(c['hand_' + s])
        e = elbow(a, h, UPPER, LOWER, c['pole_' + s])
        q1 = (e0 - a).rotation_difference(e - a)
        q2 = (basis(h - e, c['flat_' + s]) @ basis(h0 - e0, FLAT[s]).transposed()).to_quaternion()
        put('whistler_arm_' + s, q=q1)
        put('whistler_flipper_' + s, q=q1.inverted() @ q2)
    return o
