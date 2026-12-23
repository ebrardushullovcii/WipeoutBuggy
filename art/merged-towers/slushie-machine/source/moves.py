"""How they move. pose(clip, frame) gives every bone its shift, turn and size; rig.py puts them on the skeleton.

Angles are in degrees in Blender's axes: + X looks down, + Z turns to the right of the picture. His right hand follows the lever while grip is 1.
Keys: channel -> [(frame, value), ...], eased in between. A channel starts and ends where the first and last key say.
"""
from math import cos, pi, radians, sin, tau

from mathutils import Euler, Matrix, Quaternion, Vector as V

import slushie_shape as shape                       # the places of tower.py, handed over by rig.py

LENGTH = {'Slushie_Idle': 120, 'Slushie_Attack': 165, 'Slushie_KnockedOut': 60}       # last frame is this + 1
FREEZE, SHOT, END = 27, 36, 104                     # brain freeze, damage starts, the tap is shut again
BITE = 12                                           # how far each half of the beak opens around the straw
GONE = .001

REST = dict(
    # Brain Freeze
    head=(0, 0, 0), head_at=(0, 0, 0), lid_L=1., lid_R=1., pupil=1., look=(0, 0), cap=0., beak=float(BITE), tongue=1., ice=0.,
    grip=1., lever=0., hand_R=(0, 0, 0), hand_L=(0, 0, 0), on_head_R=0., on_head_L=0.,
    # Riptide
    yaw=0., tilt=0., swell=0., glance=(0, 0), stare=1., brow=0., brow_turn=0.,
    # the machine
    peak=1., blast=0., gush=0., needle=0., order=0., order_swing=0.)

SHAKE = [(f, (-13 + 1.5 * (k % 2), 7 if k % 2 else -7, 9 if k % 2 else -9)) for k, f in enumerate(range(34, 82, 4))]
BUZZ = [(f, 1 + (.03 if k % 2 else -.03)) for k, f in enumerate(range(40, 96, 3))]

TABLE = {
    'Slushie_Idle': dict(
        # he drinks. That's all he does
        head=[(1, (0, 0, 0)), (30, (2, 0, 1)), (60, (0, 0, 0)), (90, (2, 0, -1)), (121, (0, 0, 0))],
        lid_L=[(1, 1), (24, 1.12), (46, 1.0), (70, 1.0), (74, 1.9), (79, 1.0), (121, 1)], lid_R=[(1, 1), (24, 1.12), (46, 1.0), (72, 1.0), (76, 1.9), (81, 1.0), (121, 1)],
        look=[(1, (0, 0)), (28, (0, 0)), (34, (-.10, .03)), (56, (-.10, .03)), (62, (0, 0)), (121, (0, 0))],
        # Riptide watches the road, and now and then that lever
        yaw=[(1, 0), (28, 13), (50, 13), (80, -14), (96, -14), (121, 0)], tilt=[(1, 0), (28, 4), (50, 4), (80, 2), (121, 0)],
        glance=[(1, (0, 0)), (16, (.05, .02)), (36, (.12, .02)), (56, (.12, .02)), (66, (-.08, 0)), (100, (-.08, 0)), (112, (0, 0)), (121, (0, 0))],
        brow=[(1, 0), (36, .08), (56, .08), (70, 0), (121, 0)], swell=[(1, 0), (31, 1), (61, 0), (91, 1), (121, 0)],
        needle=[(1, 0), (24, 10), (50, -6), (80, 12), (121, 0)]),
    'Slushie_Attack': dict(
        # one greedy sip too many
        head=[(1, (0, 0, 0)), (12, (5, 0, 0)), (20, (6, 0, 0)), (24, (3, 0, 0)), (27, (2, 0, 0)), (31, (-15, 0, 0))] + SHAKE + [(86, (-8, 0, 0)), (96, (4, 4, 0)), (112, (0, 0, -6)), (126, (0, 0, -6)), (142, (3, 0, 0)), (152, (4, 0, 0)), (166, (0, 0, 0))],
        head_at=[(1, (0, 0, 0)), (20, (0, -.05, -.05)), (27, (0, 0, 0)), (31, (0, .30, .30)), (80, (0, .22, .12)), (96, (0, 0, 0)), (166, (0, 0, 0))],
        lid_L=[(1, 1), (14, 1.35), (20, 1.45), (24, .16), (74, .16), (86, .75), (96, 1.25), (106, 1.05), (118, 1.0), (122, 1.9), (127, 1.0), (166, 1)],
        lid_R=[(1, 1), (14, 1.35), (20, 1.45), (25, .16), (74, .16), (88, .75), (98, 1.25), (106, 1.05), (118, 1.0), (122, 1.9), (127, 1.0), (166, 1)],
        pupil=[(1, 1), (22, 1), (25, .42), (76, .45), (92, 1), (166, 1)], look=[(1, (0, 0)), (100, (0, 0)), (106, (-.10, -.06)), (118, (-.10, -.06)), (128, (0, 0)), (166, (0, 0))],
        beak=[(1, BITE), (14, BITE - 2), (24, BITE), (28, BITE), (32, 27), (74, 25), (90, 9), (98, 3), (128, 3), (138, BITE + 6), (146, BITE), (166, BITE)],
        tongue=[(1, 1), (29, 1), (34, 1.55), (74, 1.5), (90, 1), (166, 1)], cap=[(1, 0), (28, 0), (33, 1.5), (39, .55), (45, .95), (52, .55), (76, .45), (92, 0), (166, 0)],
        ice=[(1, 0), (28, 0), (33, 1.15), (37, 1), (78, 1), (94, 0), (166, 0)],
        # both hands go to the head. One of them was needed elsewhere
        grip=[(1, 1), (27, 1), (30, 0), (92, 0), (100, 1), (166, 1)], on_head_R=[(1, 0), (27, 0), (35, 1), (82, 1), (95, 0), (166, 0)], on_head_L=[(1, 0), (29, 0), (37, 1), (86, 1), (102, 0), (166, 0)],
        lever=[(1, 0), (28, 0), (32, 76), (35, 62), (39, 72), (43, 67), (100, 68), (108, 0), (111, 3), (114, 0), (166, 0)],
        # Riptide did not see that coming
        yaw=[(1, 0), (24, 0), (36, 0), (44, -9), (62, 9), (80, -8), (98, 4), (112, 0), (126, 14), (144, 14), (166, 0)], tilt=[(1, 0), (26, 0), (31, 7), (35, 8), (38, -7), (44, -3), (96, -2), (106, 4), (120, 2), (166, 0)],
        swell=[(1, 0), (28, 0), (35, 5), (38, -1)] + [(f, (v - 1) * 60) for f, v in BUZZ] + [(100, 0), (166, 0)],
        stare=[(1, 1), (28, 1), (32, .55), (92, .6), (106, 1), (166, 1)], glance=[(1, (0, 0)), (112, (0, 0)), (120, (.14, .02)), (146, (.14, .02)), (158, (0, 0)), (166, (0, 0))],
        brow=[(1, 0), (28, 0), (32, .42), (92, .36), (106, 0), (120, -.06), (146, -.06), (166, 0)], brow_turn=[(1, 0), (28, 0), (32, -16), (92, -14), (106, 0), (166, 0)],
        peak=[(1, 1), (32, 1), (SHOT, .94), (100, .42), (112, .42), (166, 1)], blast=[(1, 0), (SHOT - 3, 0), (SHOT + 3, 1), (96, 1), (END, 0), (166, 0)], gush=[(1, 0), (33, 0), (39, 1), (98, 1), (107, 0), (166, 0)],
        needle=[(1, 0), (20, 14), (27, 20), (33, 118), (37, 104), (41, 116), (80, 112), (104, 0), (166, 0)]),
    'Slushie_KnockedOut': dict(
        head=[(1, (0, 0, 0)), (6, (-10, 0, 0)), (20, (10, 15, 0)), (26, (7, 12, 0)), (61, (9, 14, 0))],
        lid_L=[(1, 1), (5, .25), (12, .3), (20, 1.7), (28, 1.95), (61, 1.95)], lid_R=[(1, 1), (5, .25), (12, .3), (22, 1.2), (34, 1.62), (61, 1.62)], pupil=[(1, 1), (5, .6), (61, .6)],
        beak=[(1, BITE), (6, 24), (20, 19), (61, 19)], tongue=[(1, 1), (20, 1.5), (61, 1.5)], cap=[(1, 0), (6, .8), (14, 0), (61, 0)],
        hand_L=[(1, (0, 0, 0)), (6, (.4, -.2, .5)), (22, (1.6, .9, -1.4)), (61, (1.6, .9, -1.5))],
        yaw=[(1, 0), (8, -4), (24, 8), (61, 8)], tilt=[(1, 0), (6, -12), (20, 25), (25, 20), (31, 24), (61, 24)], stare=[(1, 1), (6, .55), (61, .55)], glance=[(1, (0, 0)), (20, (0, -.12)), (61, (0, -.12))],
        brow=[(1, 0), (6, .35), (20, -.22), (61, -.26)], brow_turn=[(1, 0), (6, -14), (20, 6), (61, 6)], needle=[(1, 0), (8, 60), (24, -112), (28, -104), (32, -112), (61, -112)], peak=[(1, 1), (30, .8), (61, .8)],
        order=[(1, 0), (23, 0), (24, 1), (61, 1)], order_swing=[(1, 0), (24, 88), (34, -20), (42, 12), (49, -6), (56, 2), (61, 0)]),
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


def elbow(s, h, l1, l2, pole):
    d = h - s
    L = min(d.length, (l1 + l2) * .999)
    w = d.normalized()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    q = V(pole) - s
    q = (q - w * q.dot(w)).normalized()
    return s + w * a + q * max(0, l1 * l1 - a * a) ** .5


ELBOW = {s: elbow(shape.SHOULDER[s], shape.HAND[s], shape.UPPER, shape.LOWER, shape.POLE[s]) for s in 'LR'}
# hands on the forehead: wrist, fingers, back of the hand and elbow, measured on the head at rest
TEMPLE = {s: (V((9 + k * 2.55, -2.55, 13.70)), V((-k * .62, -.10, .85)), V((k * .42, -1, .10)), V((9 + k * 8, -4.0, 10.5))) for s, k in (('L', 1), ('R', -1))}


def gulps(clip, frame):
    """Three lumps on their way through the straw. They go faster when he gets greedy, and stand still when he can't."""
    L = shape.STRAW_LONG
    third = lambda f: (f - 1) / 120                     # the idle moves everything by one third of the way
    if clip == 'Slushie_Idle': run = third(frame)
    elif clip == 'Slushie_KnockedOut': run = .06 * (1 - (1 - min(1, (frame - 1) / 12)) ** 2)
    else:                                               # two thirds of the way in this clip, most of it before the freeze
        a = min(1, max(0, (frame - 1) / 27)) ** 1.35
        b = min(1, max(0, (frame - 140) / 26)) ** 1.5
        run = 1.55 * a + .45 * b
    for k in range(3):
        t = ((k + .35 + run) / 3) % 1
        size = min(1, t / .10, (1 - t) / .035)
        yield k + 1, L * (.045 + .93 * t), max(GONE, size)


def pose(clip, frame, where):
    """bone -> (shift in metres, turn, size). where: rest positions of the bones."""
    c = {k: value(clip, k, frame) for k in REST}
    o = {}
    zero, one, still = V((0, 0, 0)), V((1, 1, 1)), Quaternion()

    def put(bone, shift=zero, q=still, size=one):
        o[bone] = (V(shift), q, V(size) if not isinstance(size, (int, float)) else V((size,) * 3))

    # ---- Brain Freeze
    shiver = zero
    if clip == 'Slushie_Attack' and FREEZE < frame < 86: shiver = V((.05 * sin(frame * 2.7), .03 * sin(frame * 3.9 + 1), 0)) * min(1, (frame - FREEZE) / 4, (86 - frame) / 10)
    head, at = turn(*c['head']), V(c['head_at']) + shiver
    if clip == 'Slushie_KnockedOut':                    # he hangs on his straw
        b = shape.BEAK - where['penguin_head']
        at = b - head @ b
    put('penguin_head', at, head)
    put('penguin_cap', (0, .10 * c['cap'], c['cap']), turn(-7 * c['cap'], 5 * c['cap']))
    for s in 'LR':
        put('penguin_lid_' + s, size=(1, 1, c['lid_' + s]))
        put('penguin_pupil_' + s, (c['look'][0], .24 * max(0, min(1, (c['lid_' + s] - 1.3) / .3)), c['look'][1]), size=(c['pupil'], 1, c['pupil']))
    put('beak_top', q=turn(-c['beak'] * .9))
    put('beak_bottom', q=turn(c['beak'] * 1.1))
    put('tongue', q=turn(0), size=(1, c['tongue'], 1))
    put('brain_ice', size=max(GONE, c['ice']))
    put('lever', q=turn(-c['lever']))
    knob = shape.LEVER + turn(-c['lever']) @ (shape.KNOB - shape.LEVER)
    for s in 'LR':
        a, e0, h0 = shape.SHOULDER[s], ELBOW[s], shape.HAND[s]
        h, along, flat, pole = h0 + V(c['hand_' + s]), shape.ALONG[s], shape.FLAT[s], shape.POLE[s]
        if s == 'R':
            free = V((5.0, -4.6, 11.6))                                  # on its way through the air
            h = free.lerp(h0 + knob - shape.KNOB, c['grip'])
        t = c['on_head_' + s]
        if t:
            p, al, fl, po = TEMPLE[s]
            on = lambda q: where['penguin_head'] + at + head @ (q - where['penguin_head'])
            out = V((2.6 if s == 'L' else -2.2, -.9, 0)) * sin(pi * t)   # round his face, not across it
            h, along, flat, pole = h.lerp(on(p), t) + out, along.normalized().lerp(head @ al, t), flat.normalized().lerp(head @ fl, t), pole.lerp(po, t)
        e = elbow(a, h, shape.UPPER, shape.LOWER, pole)
        q1 = (e0 - a).rotation_difference(e - a)
        q2 = (h0 - e0).rotation_difference(h - e)
        q3 = (shape.basis(along, flat) @ shape.basis(shape.ALONG[s], shape.FLAT[s]).transposed()).to_quaternion()
        put('penguin_arm_' + s, q=q1)
        put('penguin_forearm_' + s, q=q1.inverted() @ q2)
        put('penguin_mitten_' + s, q=q2.inverted() @ q3)
    for k, s, size in gulps(clip, frame):
        p, d = shape.on_straw(s)
        put('gulp_%d' % k, p, V((0, 0, 1)).rotation_difference(d), size)

    # ---- Riptide
    b = .007 * c['swell']
    put('riptide_turn', q=turn(0, 0, c['yaw']))
    put('riptide_tilt', q=turn(c['tilt']), size=(1 + b, 1 - .6 * b, 1 + b))
    for s in 'LR':
        k = 1 if s == 'L' else -1
        put('riptide_pupil_' + s, (.35 * c['glance'][0], -k * .45 * c['glance'][0], c['glance'][1]), size=(1, c['stare'], c['stare']))
        put('riptide_brow_' + s, (0, 0, c['brow']), turn(0, k * c['brow_turn']))
    flicker = 1 + .05 * sin(frame * 2.3) if c['blast'] > .9 else 1
    put('blast', size=(max(GONE, min(1, c['blast'] * 1.6) * flicker), max(GONE, c['blast']), max(GONE, min(1, c['blast'] * 1.6))))

    # ---- the machine: whole turns in every clip, so the clips fit together
    turns = {'Slushie_Idle': 1, 'Slushie_Attack': 3, 'Slushie_KnockedOut': .25}[clip]
    t = (frame - 1) / LENGTH[clip]
    if clip == 'Slushie_KnockedOut': t = 1 - (1 - min(1, (frame - 1) / 40)) ** 2
    if clip == 'Slushie_Attack': t = t + .10 * sin(tau * t - pi / 2) + .10
    put('peak', q=turn(0, 0, 360 * turns * t), size=(1, 1, c['peak']))
    put('tank', q=turn(0, 0, -360 * turns * t))
    put('gush', size=(max(GONE, c['gush']) * (1 + .06 * sin(frame * 1.9)), max(GONE, c['gush']) * (1 + .06 * sin(frame * 1.9 + 2)), max(GONE, c['gush'])))
    put('needle', q=turn(0, c['needle']))
    put('order', q=turn(c['order_swing']), size=max(GONE, c['order']))
    return o
