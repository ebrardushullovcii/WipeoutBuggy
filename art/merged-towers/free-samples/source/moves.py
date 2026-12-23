"""How they move. pose(clip, frame) gives bones their shift, turn and size; rig.py puts them on the skeleton.

Angles are in degrees in Blender's axes: + X looks down, + Z turns to the right of the picture. The penguin's right hand follows the bell pull.
Keys: channel -> [(frame, value), ...], eased in between. A channel starts and ends where the first and last key say.
The two bag clips only move the fridge door, the drawer and the plate, so they can run on top of any other clip.
"""
from math import cos, pi, radians, sin, tau

from mathutils import Euler, Matrix, Quaternion, Vector as V

import free_shape as shape                          # the places of tower.py, handed over by rig.py

LENGTH = {'FreeSamples_Idle': 180, 'FreeSamples_Attack': 204, 'FreeSamples_KnockedOut': 75, 'FreeSamples_BagReady': 36, 'FreeSamples_BagThrow': 60}      # last frame is this + 1
BAG_CLIPS = ('FreeSamples_BagReady', 'FreeSamples_BagThrow')
BAG_BONES = ('fridge_door', 'bag_tray', 'bag_kick', 'bag')
FREEZE, END = 36, 186                               # stuck from here to here: 5 seconds
LET_GO = 16                                         # of BagThrow: from here the game moves the bag
GONE = .001

# Big Phony's hands: wrist, fingers, back of the hand. In the axes of the tower, as long as his body doesn't lean
R, L = shape.PHONY_ARMS['R'], shape.PHONY_ARMS['L']
SHOW, WAVE = (*R[2], *R[3], *R[4]), (*L[2], *L[3], *L[4])
CURL = (-15.4, -3.6, 18.0, .10, -.95, .35, -.35, .5, .9)                   # come here
CURL2 = (-15.4, -3.4, 18.1, .15, -.25, 1, -.30, 1, .1)
CHEEK_R, CHEEK_L = (-5.15, -5.0, 12.2, -.10, -.05, 1, .55, -.85, .05), (-12.85, -5.0, 12.2, .10, -.05, 1, -.55, -.85, .05)        # oh no
FLAP_R, FLAP_R2 = (-2.6, -3.6, 17.8, .7, -.2, .8, .2, 1, .1), (-2.4, -4.2, 14.8, .9, -.4, -.1, .1, .5, .9)
FLAP_L, FLAP_L2 = (-15.4, -3.6, 17.8, -.7, -.2, .8, -.2, 1, .1), (-15.6, -4.2, 14.8, -.9, -.4, -.1, -.1, .5, .9)
FAINT, LIMP = (-6.2, -5.6, 18.2, -1, .1, .25, .1, 1, .2), (-14.6, -2.6, 9.9, -.15, -.35, -1, -.9, .3, .1)

REST = dict(
    # Big Phony
    body=(0, 0, 0), sink=0., look=(0, 0), lid_pL=0., lid_pR=0., brow_pL=(0, 0), brow_pR=(0, 0), wow=0., hand_pR=SHOW, hand_pL=WAVE, wig=(1., 1.), wig_turn=(0, 0, 0), cherry=(0, 0, 0),
    # Brain Freeze
    head=(0, 0, 0), head_at=(0, 0, 0), lid_L=1., lid_R=1., pupil=1., glance=(0, 0), hat=0., beak=0., pull=0., grip=1., hand_L=(0, 0, 0), wrist_L=(0, 0, 0), hand_R=(0, 0, 0),
    # the rest
    ice=0., blind=0., sold=0., sold_swing=0.,
    door=0., tray=0., kick=0.)

LAUGH = [(f, (3 if k % 2 else -2, -5 if k % 2 else 5, 4 if k % 2 else -4)) for k, f in enumerate(range(46, 178, 7))]
FLAPS = lambda a, b: [(f, a if k % 2 else b) for k, f in enumerate(range(76, 168, 9))]

TABLE = {
    'FreeSamples_Idle': dict(
        body=[(1, (0, 0, 0)), (46, (0, 3, 0)), (91, (0, 0, 0)), (136, (0, -3, 0)), (181, (0, 0, 0))],
        look=[(1, (0, 0)), (24, (0, 0)), (30, (-14, 4)), (74, (-14, 4)), (82, (16, 2)), (128, (16, 2)), (136, (0, 0)), (181, (0, 0))],
        lid_pL=[(1, 0), (30, -6), (60, 0), (64, 78), (69, 0), (104, 0), (108, 78), (118, 78), (124, 0), (181, 0)], lid_pR=[(1, 0), (30, -6), (60, 0), (64, 78), (69, 0), (100, -10), (118, -10), (128, 0), (181, 0)],
        brow_pL=[(1, (0, 0)), (30, (.25, 0)), (74, (.25, 0)), (84, (0, 0)), (181, (0, 0))], brow_pR=[(1, (0, 0)), (98, (0, 0)), (106, (.55, -6)), (118, (.55, -6)), (130, (0, 0)), (181, (0, 0))],
        hand_pL=[(1, WAVE), (26, CURL), (38, CURL2), (50, CURL), (62, CURL2), (74, CURL), (92, WAVE), (181, WAVE)],
        cherry=[(1, (0, 0, 0)), (30, (0, 4, 0)), (60, (0, 0, 0)), (90, (0, -4, 0)), (120, (0, 0, 0)), (150, (0, 4, 0)), (181, (0, 0, 0))],
        wig_turn=[(1, (0, 0, 0)), (56, (0, 1.6, 0)), (101, (0, 0, 0)), (146, (0, -1.6, 0)), (181, (0, 0, 0))],
        # he has worked here for eleven years
        head=[(1, (0, 0, 0)), (40, (3, 0, -10)), (84, (3, 0, -10)), (104, (5, 3, 8)), (150, (5, 3, 8)), (181, (0, 0, 0))], lid_L=[(1, 1), (52, 1.1), (56, 1.9), (66, 1.9), (72, 1.1), (140, 1.25), (146, 1.9), (152, 1.1), (181, 1)],
        lid_R=[(1, 1), (52, 1.1), (56, 1.9), (66, 1.9), (72, 1.1), (140, 1.25), (146, 1.9), (152, 1.1), (181, 1)], glance=[(1, (0, 0)), (40, (-.10, -.04)), (84, (-.10, -.04)), (104, (.08, -.08)), (150, (.08, -.08)), (181, (0, 0))],
        beak=[(1, 0), (112, 0), (122, 13), (136, 13), (148, 0), (181, 0)], hand_L=[(1, (0, 0, 0)), (60, (0, 0, .18)), (120, (0, 0, -.12)), (181, (0, 0, 0))]),
    'FreeSamples_Attack': dict(
        # come and have a lick
        body=[(1, (0, 0, 0)), (10, (5, 6, 0)), (19, (5, -6, 0)), (28, (3, 2, 0)), (34, (6, 0, 0)), (39, (-9, 0, 0)), (43, (-5, 0, 0))] + LAUGH + [(182, (-3, 0, 0)), (190, (4, 0, 0)), (198, (-1, 0, 0)), (205, (0, 0, 0))],
        sink=[(1, 0), (34, .10), (38, -.12), (43, 0), (205, 0)],
        look=[(1, (0, 0)), (8, (0, -8)), (33, (0, -8)), (40, (0, 0)), (70, (0, -18)), (96, (-12, -20)), (124, (12, -20)), (150, (-12, -20)), (176, (0, -16)), (188, (0, 0)), (205, (0, 0))],
        lid_pL=[(1, 0), (8, -12), (32, -12), (37, -28), (66, -28), (76, 30), (92, 46), (110, 24), (128, 48), (150, 28), (172, 44), (184, -16), (194, 0), (205, 0)], lid_pR=[(1, 0), (8, 14), (28, 14), (37, -22), (66, -22), (76, 34), (92, 46), (110, 28), (128, 48), (150, 30), (172, 44), (184, -12), (194, 0), (205, 0)],
        brow_pL=[(1, (0, 0)), (8, (.35, 0)), (32, (.35, 0)), (38, (.75, 14)), (66, (.70, 14)), (78, (.15, 16)), (176, (.15, 16)), (190, (0, 0)), (205, (0, 0))], brow_pR=[(1, (0, 0)), (8, (-.1, 0)), (32, (-.1, 0)), (38, (.55, -8)), (66, (.5, -8)), (78, (.05, -10)), (176, (.05, -10)), (190, (0, 0)), (205, (0, 0))],
        wow=[(1, 0), (35, 0), (37, 1), (68, 1), (71, 0), (205, 0)],
        hand_pL=[(1, WAVE), (7, CURL), (13, CURL2), (19, CURL), (25, CURL2), (32, CURL), (40, CHEEK_L), (66, CHEEK_L)] + FLAPS(FLAP_L, FLAP_L2) + [(182, FLAP_L), (196, WAVE), (205, WAVE)],
        hand_pR=[(1, SHOW), (28, SHOW), (40, CHEEK_R), (66, CHEEK_R)] + FLAPS(FLAP_R2, FLAP_R) + [(182, FLAP_R2), (196, SHOW), (205, SHOW)],
        wig=[(1, (1, 1)), (33, (1.02, .97)), (38, (.94, 1.12)), (44, (1.02, .97)), (50, (1, 1)), (205, (1, 1))], wig_turn=[(1, (0, 0, 0)), (12, (0, 4, 0)), (21, (0, -4, 0)), (30, (0, 0, 0)), (39, (-4, 0, 0)), (48, (0, 0, 0)), (205, (0, 0, 0))],
        cherry=[(1, (0, 0, 0)), (12, (0, 9, 0)), (21, (0, -9, 0)), (30, (0, 0, 0)), (39, (-14, 0, 0)), (48, (6, 0, 0)), (56, (0, 0, 0)), (205, (0, 0, 0))],
        # one short pull. He doesn't even look
        pull=[(1, 0), (20, 0), (24, -.18), (31, 1), (34, .92), (178, 1), (188, 0), (192, .10), (196, 0), (205, 0)],
        head=[(1, (0, 0, 0)), (16, (2, 0, -12)), (24, (2, 0, -12)), (32, (5, 0, -4)), (40, (3, 0, 6)), (60, (4, 5, 16)), (100, (4, 5, 16)), (118, (4, 0, -16)), (164, (4, 0, -16)), (178, (0, 0, 0)), (205, (0, 0, 0))],
        lid_L=[(1, 1), (30, 1.1), (44, 1.2), (72, 1.15), (76, 1.9), (82, 1.15), (134, 1.2), (138, 1.9), (150, 1.9), (156, 1.1), (205, 1)], lid_R=[(1, 1), (30, 1.1), (44, 1.2), (72, 1.15), (76, 1.9), (82, 1.15), (134, 1.2), (138, 1.9), (150, 1.9), (156, 1.1), (205, 1)],
        glance=[(1, (0, 0)), (44, (0, 0)), (56, (.10, -.08)), (100, (.10, -.08)), (116, (-.12, -.10)), (164, (-.12, -.10)), (178, (0, 0)), (205, (0, 0))],
        beak=[(1, 0), (56, 0), (64, 16), (72, 4), (80, 15), (90, 0), (205, 0)], hand_L=[(1, (0, 0, 0)), (44, (0, 0, 0)), (62, (.5, -.3, .55)), (96, (.5, -.3, .55)), (114, (0, 0, 0)), (205, (0, 0, 0))],
        ice=[(1, 0), (34, 0), (39, 1.12), (43, 1), (END - 4, 1), (END + 8, 0), (205, 0)], blind=[(1, 0), (32, 0), (38, 1.05), (41, .97), (44, 1), (END, 1), (END + 9, 0), (205, 0)]),
    'FreeSamples_KnockedOut': dict(
        # melting, with one hand on his forehead
        body=[(1, (0, 0, 0)), (8, (-7, 0, 0)), (22, (-5, 5, 0)), (34, (5, 10, 0)), (40, (3, 8, 0)), (48, (4, 9, 0)), (76, (4, 9, 0))], sink=[(1, 0), (24, 0), (36, .45), (76, .5)],
        look=[(1, (0, 0)), (10, (0, 22)), (30, (0, 22)), (44, (10, -10)), (76, (10, -10))], lid_pL=[(1, 0), (6, -26), (18, -10), (34, 74), (76, 80)], lid_pR=[(1, 0), (6, -26), (18, -10), (34, 40), (50, 34), (76, 38)],
        brow_pL=[(1, (0, 0)), (8, (.6, 14)), (76, (.15, 18))], brow_pR=[(1, (0, 0)), (8, (.6, -14)), (76, (.1, -16))], wow=[(1, 0), (4, 0), (6, 1), (76, 1)],
        hand_pR=[(1, SHOW), (12, FAINT), (76, FAINT)], hand_pL=[(1, WAVE), (12, FLAP_L), (32, LIMP), (76, LIMP)],
        wig=[(1, (1, 1)), (8, (.96, 1.08)), (30, (1.10, .74)), (36, (1.16, .62)), (42, (1.13, .67)), (76, (1.15, .64))], wig_turn=[(1, (0, 0, 0)), (10, (-5, 0, 0)), (32, (4, 10, 0)), (76, (5, 11, 0))], cherry=[(1, (0, 0, 0)), (32, (10, 30, 0)), (40, (6, 24, 0)), (76, (8, 28, 0))],
        head=[(1, (0, 0, 0)), (8, (-8, 0, 0)), (24, (15, 6, -8)), (30, (12, 5, -8)), (76, (14, 6, -8))], lid_L=[(1, 1), (6, .4), (14, .5), (26, 1.9), (76, 1.95)], lid_R=[(1, 1), (6, .4), (14, .5), (28, 1.6), (76, 1.7)],
        pupil=[(1, 1), (6, .6), (76, .6)], beak=[(1, 0), (8, 22), (26, 12), (76, 12)], hat=[(1, 0), (8, .8), (16, 0), (76, 0)], grip=[(1, 1), (7, 1), (16, 0), (76, 0)], pull=[(1, 0), (7, .3), (12, -.15), (18, 0), (76, 0)],
        hand_R=[(1, (0, 0, 0)), (8, (0, 0, 0)), (26, (-.6, -1.2, -4.6)), (32, (-.6, -1.1, -4.3)), (76, (-.6, -1.2, -4.5))], hand_L=[(1, (0, 0, 0)), (8, (.3, 0, .5)), (28, (1.4, .3, -2.4)), (34, (1.4, .3, -2.2)), (76, (1.4, .3, -2.4))],
        wrist_L=[(1, (0, 0, 0)), (28, (12, 24, 0)), (76, (14, 26, 0))],
        blind=[(1, 0), (76, 0)], sold=[(1, 0), (27, 0), (28, 1), (76, 1)], sold_swing=[(1, 0), (28, 80), (38, -18), (47, 11), (55, -5), (63, 2), (76, 0)]),
    # the bag is ready: the door opens a crack more and everybody can see what's in there
    'FreeSamples_BagReady': dict(door=[(1, 0), (4, 4), (13, 128), (18, 116), (23, 121), (37, 120)], tray=[(1, 0), (10, 0), (24, 1.10), (30, .96), (37, 1.)]),
    'FreeSamples_BagThrow': dict(door=[(1, 120), (24, 120), (40, -3), (44, 3), (48, 0), (61, 0)], tray=[(1, 1), (7, .62), (13, 1.25), (22, 1.25), (34, 0), (61, 0)], kick=[(1, 0), (11, 0), (LET_GO, 62), (20, 70), (30, 0), (61, 0)]),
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


def limb(a, h0, e0, h, e, along0, flat0, along, flat):
    """Turns of upper arm, forearm and hand, each inside the one before."""
    q1 = (e0 - a).rotation_difference(e - a)
    q2 = (h0 - e0).rotation_difference(h - e)
    q3 = (shape.basis(along, flat) @ shape.basis(along0, flat0).transposed()).to_quaternion()
    return q1, q1.inverted() @ q2, q2.inverted() @ q3


ELBOW = {s: elbow(shape.SHOULDER[s], shape.HAND[s], shape.UPPER, shape.LOWER, shape.POLE[s]) for s in 'LR'}
LIMP_ALONG, LIMP_FLAT = V((-.15, -.5, -1)), V((0, -1, .4))
CARRY = 2.45                                        # how far the drawer comes out, in metres


def pose(clip, frame, where):
    """bone -> (shift in metres, turn, size). where: rest positions of the bones."""
    c = {k: value(clip, k, frame) for k in REST}
    o = {}
    zero, one, still = V((0, 0, 0)), V((1, 1, 1)), Quaternion()

    def put(bone, shift=zero, q=still, size=one):
        o[bone] = (V(shift), q, V(size) if not isinstance(size, (int, float)) else V((size,) * 3))

    if clip in BAG_CLIPS:
        put('fridge_door', q=turn(0, 0, c['door']))
        put('bag_tray', (0, -CARRY * c['tray'], 0))
        put('bag_kick', q=turn(c['kick']))
        put('bag')
        return o

    # ---- Big Phony
    cold = max(0, min(1, (frame - FREEZE) / 4, (END - frame) / 10)) if clip == 'FreeSamples_Attack' else 0
    shiver = V((.07 * sin(frame * 2.6), .05 * sin(frame * 3.7 + 1), 0)) * cold
    put('phony_body', V((0, 0, -c['sink'])) + shiver, turn(*c['body']))
    tilt = c['wig']
    put('phony_wig', q=turn(*c['wig_turn']), size=(tilt[0], tilt[0], tilt[1]))
    put('phony_cherry', q=turn(*c['cherry']), size=(1 / tilt[0], 1 / tilt[0], 1 / tilt[1]))
    put('phony_mouth', size=max(GONE, 1 - c['wow']))
    put('phony_wow', size=(max(GONE, c['wow']), max(GONE, c['wow']), max(GONE, c['wow']) * (1 + .03 * sin(frame * 1.7))))
    for s, k in (('L', -1), ('R', 1)):
        put('phony_eye_' + s, q=turn(-c['look'][1], 0, c['look'][0]))
        side = Matrix.Rotation(radians(k * 26.4), 3, 'Z') @ V((1, 0, 0))
        put('phony_lid_' + s, q=Quaternion(side, radians(c['lid_p' + s])))
        up, lean = c['brow_p' + s]
        put('phony_brow_' + s, (0, 0, up), turn(0, lean))
        a, e0, h0, al0, fl0 = shape.PHONY_ARMS[s]
        t = c['hand_p' + s]
        h, along, flat = V(t[:3]), V(t[3:6]), V(t[6:])
        e = elbow(a, h, (e0 - a).length, (h0 - e0).length, shape.PHONY_POLE[s])
        for bone, q in zip(('upper', 'fore', 'hand'), limb(a, h0, e0, h, e, al0, fl0, along, flat)): put('phony_%s_%s' % (bone, s), q=q)

    # ---- Brain Freeze
    put('penguin_head', V(c['head_at']), turn(*c['head']))
    put('penguin_cap', (0, .10 * c['hat'], c['hat']), turn(-7 * c['hat'], 5 * c['hat']))
    for s in 'LR':
        put('penguin_lid_' + s, size=(1, 1, c['lid_' + s]))
        put('penguin_pupil_' + s, (c['glance'][0], .24 * max(0, min(1, (c['lid_' + s] - 1.3) / .3)), c['glance'][1]), size=(c['pupil'], 1, c['pupil']))
    put('beak_top', q=turn(-c['beak'] * .6))
    put('beak_bottom', q=turn(c['beak'] * 1.1))
    drop = V((0, 0, -1.25 * c['pull']))
    put('pull', drop)
    for s in 'LR':
        a, e0, h0 = shape.SHOULDER[s], ELBOW[s], shape.HAND[s]
        along, flat, pole = shape.ALONG[s].normalized(), shape.FLAT[s].normalized(), shape.POLE[s]
        h = h0 + V(c['hand_' + s])
        if s == 'R':
            h = h + drop * c['grip']
            free = 1 - c['grip']
            along, flat, pole = along.lerp(LIMP_ALONG, free), flat.lerp(LIMP_FLAT, free), pole.lerp(V((2, 2, 8)), free)
        else:
            q = turn(*c['wrist_L'])
            along, flat = q @ along, q @ flat
        e = elbow(a, h, shape.UPPER, shape.LOWER, pole)
        for bone, q in zip(('arm', 'forearm', 'mitten'), limb(a, h0, e0, h, e, shape.ALONG[s], shape.FLAT[s], along, flat)): put('penguin_%s_%s' % (bone, s), q=q)

    # ---- the rest
    k = max(GONE, c['ice'])
    put('ice_top', size=(min(1, .72 + .28 * k) if k > .01 else GONE, min(1, .72 + .28 * k) if k > .01 else GONE, k))
    put('ice_low', size=((.80 + .20 * k) if k > .01 else GONE, (.80 + .20 * k) if k > .01 else GONE, k))
    put('blind', size=(1 if c['blind'] > .01 else GONE, 1 if c['blind'] > .01 else GONE, max(GONE, c['blind'])))
    put('sold', q=turn(c['sold_swing']), size=max(GONE, c['sold']))
    return o
