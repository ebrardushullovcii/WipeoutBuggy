"""How they move. pose(clip, frame) gives every bone its shift, turn and size; rig.py puts them on the skeleton.

Angles are in degrees in Blender's axes. Big Phony's arms and face use the poses and the arm of his own tower, in his own measures.
Keys: channel -> [(frame, value), ...], eased in between. A channel starts and ends where the first and last key say.
"""
import importlib.util
from math import atan2, cos, degrees, exp, pi, radians, sin, tau

from mathutils import Euler, Matrix, Quaternion, Vector as V

import dunk_shape as shape                          # the places of tower.py, handed over by rig.py

_spec = importlib.util.spec_from_file_location('phony_moves', shape.ART + '/decoy-tower/source/moves.py')
old = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(old)
A = old.A

LENGTH = {'Dunk_Idle': 180, 'Dunk_Attack': 165, 'Dunk_Bag': 60, 'Dunk_KnockedOut': 90}      # last frame is this + 1
HIT, FALL, SHOT = 20, 45, 52                        # the ball hits the target, he drops, everybody is wet
POUR, POURED = 113, 148                             # Riptide fills the tank again
OUT = 22                                            # the handbag is over the edge: the game takes over
GONE = .001
DEEP = shape.DROP                                   # stuck in the edge of the tank
SUNK = 8.25                                         # knocked out: all the way in

YAW = degrees(atan2(15.6, 2.3))                     # Riptide turned to the tank

# arms, for the +X side: wrist, direction of the elbow, fingers, palm
ARMS = dict(hip=old.HIP, up=old.UP, wave1=old.WAVE1, wave2=old.WAVE2, tuck=old.TUCK, high=old.HIGH, high2=old.HIGH2, spread=old.SPREAD, reach=old.REACH, brow=old.BROW, shy=old.SHY, out=old.OUT,
            come=A((5.4, -2.9, 9.2), (1, .2, -.8), (0, -.75, .65), (0, .2, 1)), come2=A((5.0, -2.5, 9.9), (1, .2, -.8), (0, .35, 1), (0, 1, -.2)),
            dust=A((3.9, -3.7, 6.2), (1, .1, -.1), (-.95, -.2, .1), (0, .9, -.3)), dust2=A((4.2, -3.6, 7.0), (1, .1, -.1), (-.9, -.2, .4), (0, .9, -.3)),
            thumb=A((5.6, -2.2, 9.0), (1, .2, -.8), (.1, -.9, .2), (-1, 0, .1)), over=A((6.2, -1.1, 5.4), (1, .1, .8), (.25, -.1, -1), (-1, 0, 0)), point=A((6.3, -3.3, 7.0), (1, .3, .2), (.15, -.75, -.65), (-.2, .6, -.8)))

REST = dict(
    # Big Phony
    drop=0., side=0., lean=0., nod=0., look=(0, 0), lid_L=0., lid_R=0., brow_L=(0, 0), brow_R=(0, 0), wow=0., duck=0., shin_L=0., shin_R=0.,
    # his ring and his seat
    ring_drop=0., squash=1., wide=1., ring_lean=0., seat=0.,
    # Riptide
    yaw=0., tilt=0., swell=0., glance=(0, 0), stare=1., brow=0., brow_turn=0., hat=0., hat_tip=0., twirl=0., fill=0.,
    # the machine
    level=1., splash=0., target=0., bell=0., him=0., you=0., bag=(0, 0, 0), bag_turn=0., bag_splash=0.)


def ringing(a, b, high, wild=6, step=3):
    """Swings that die out, as keys."""
    return [(f, high * exp(-3.2 * (f - a) / (b - a)) * (1 if k % 2 else -1)) for k, f in enumerate(range(a + step, b, step))] + [(b, 0)]


TABLE = {
    'Dunk_Idle': dict(
        # he calls everybody a coward, and swings his feet
        side=[(1, 0), (46, 1.6), (91, 0), (136, -1.6), (181, 0)],
        arm_R=[(1, 'up'), (20, 'wave1'), (34, 'wave2'), (48, 'wave1'), (62, 'wave2'), (80, 'come'), (92, 'come2'), (104, 'come'), (116, 'come2'), (128, 'come'), (146, 'up'), (181, 'up')],
        arm_L=[(1, 'hip'), (90, 'tuck'), (181, 'hip')],
        look=[(1, (0, 0)), (68, (0, 0)), (74, (-10, -8)), (128, (-10, -8)), (136, (-24, -6)), (156, (-24, -6)), (162, (0, 0)), (181, (0, 0))],
        lid_L=[(1, 0), (24, 0), (28, 52), (32, 0), (72, 0), (80, 10), (126, 10), (131, 52), (136, -8), (156, -8), (164, 0), (181, 0)], lid_R=[(1, 0), (24, 0), (28, 52), (32, 0), (72, 0), (80, -10), (126, -10), (131, 52), (136, -8), (156, -8), (164, 0), (181, 0)],
        brow_R=[(1, (0, 0)), (74, (0, 0)), (82, (.24, -8)), (126, (.24, -8)), (134, (0, 0)), (181, (0, 0))],
        # Riptide watches the crowd, and is proud of that moustache
        yaw=[(1, 0), (34, -14), (60, -14), (96, 12), (130, 12), (181, 0)], tilt=[(1, 0), (34, 4), (60, 4), (96, 1), (130, 3), (181, 0)],
        glance=[(1, (0, 0)), (22, (-.05, 0)), (60, (-.05, 0)), (82, (.10, .03)), (134, (.10, .03)), (150, (0, 0)), (181, (0, 0))], brow=[(1, 0), (60, .06), (90, .1), (134, .1), (150, 0), (181, 0)],
        twirl=[(1, 0), (62, 0), (68, 7), (74, -6), (80, 7), (86, -5), (92, 0), (181, 0)], hat=[(1, 0), (134, 0), (140, .22), (147, 0), (181, 0)], hat_tip=[(1, 0), (134, 0), (140, -10), (148, 0), (181, 0)]),
    'Dunk_Attack': dict(
        # smug, surprised, gone, stuck, and still dry
        drop=[(1, 0), (HIT, 0), (24, -.06), (30, -.10), (FALL - 2, -.12)], ring_lean=[(1, 0), (SHOT, 0), (56, 3), (61, -3), (66, 2), (72, 0), (166, 0)],
        side=[(1, 0), (12, -2), (HIT, -1), (30, 0), (SHOT, 0), (56, 2.6), (61, -2.6), (66, 1.6), (72, 0), (84, -2.5), (96, 2), (104, 0), (117, 0), (122, 1.6), (128, 0), (166, 0)],
        nod=[(1, 0), (24, 0), (29, 7), (35, 7), (38, 0), (166, 0)],
        arm_R=[(1, 'up'), (8, 'wave1'), (15, 'wave2'), (22, 'wave1'), (28, 'out'), (36, 'out'), (43, 'high2'), (SHOT, 'high'), (56, 'spread'), (64, 'spread'), (72, 'dust'), (76, 'dust2'), (80, 'dust'), (84, 'dust2'), (90, 'out'), (101, 'hip'), (108, 'high'), (117, 'spread'), (126, 'wave1'), (134, 'wave2'), (142, 'wave1'), (151, 'wave2'), (166, 'up')],
        arm_L=[(1, 'hip'), (24, 'hip'), (30, 'reach'), (36, 'out'), (43, 'high'), (SHOT, 'high2'), (56, 'spread'), (66, 'spread'), (76, 'hip'), (101, 'hip'), (108, 'high'), (117, 'spread'), (130, 'hip'), (166, 'hip')],
        look=[(1, (0, 0)), (6, (-6, -4)), (HIT, (-14, -6)), (25, (-14, -6)), (28, (0, -24)), (35, (0, -24)), (38, (0, 0)), (74, (0, 0)), (78, (18, -14)), (90, (18, -14)), (94, (0, 0)), (110, (0, 0)), (120, (-22, -10)), (140, (-22, -10)), (148, (0, 0)), (166, (0, 0))],
        lid_L=[(1, 0), (HIT, 8), (24, -12), (30, -18), (37, -38), (SHOT - 2, -38), (SHOT + 1, 55), (66, 55), (70, -6), (78, 6), (100, 6), (106, -26), (117, 30), (122, 0), (166, 0)],
        lid_R=[(1, 0), (HIT, 4), (24, -12), (30, -18), (37, -38), (SHOT - 2, -38), (SHOT + 1, 55), (72, 55), (76, -14), (100, -14), (106, -26), (117, 30), (122, 0), (166, 0)],
        brow_L=[(1, (0, 0)), (24, (.1, 0)), (30, (.2, 24)), (SHOT, (.24, 24)), (54, (-.12, -8)), (66, (-.12, -8)), (74, (0, 0)), (166, (0, 0))], brow_R=[(1, (0, 0)), (24, (.1, 0)), (30, (.2, -24)), (SHOT, (.24, -24)), (54, (-.12, 8)), (70, (-.12, 8)), (78, (.28, -8)), (100, (.28, -8)), (112, (0, 0)), (166, (0, 0))],
        wow=[(1, 0), (25, 0), (26, 1), (62, 1), (63, 0), (105, 0), (106, 1), (117, 1), (118, 0), (166, 0)],
        duck=[(1, 0), (30, 0), (SHOT, 16)] + ringing(54, 90, 20) + [(110, 12), (117, -14), (124, 6), (132, 0), (166, 0)],
        squash=[(1, 1), (26, 1), (30, 1.04), (SHOT, 1.06), (55, .60), (59, 1.14), (63, .90), (68, 1.03), (74, 1), (98, 1), (102, .74), (107, 1.10), (116, 1.04), (119, .74), (124, 1.07), (129, 1), (166, 1)],
        seat=[(1, 0), (HIT + 1, 0), (27, 95), (31, 84), (35, 93), (39, 90), (104, 90), (111, -5), (114, 0), (117, 0), (119, 3), (123, 0), (166, 0)],
        # Riptide has seen it coming
        yaw=[(1, 0), (14, -6), (30, 0), (52, 0), (84, 0), (107, YAW), (152, YAW), (166, 0)], tilt=[(1, 0), (14, 6), (30, 0), (48, 0), (54, 14), (74, 12), (90, 0), (109, 0), (POUR - 2, 3), (POUR + 1, -2), (POUR + 6, 0), (166, 0)],
        swell=[(1, 0), (100, 0), (POUR - 2, 6), (POUR + 1, -1), (POURED - 8, 0), (166, 0)], stare=[(1, 1), (44, 1), (50, .5), (74, .5), (86, 1), (166, 1)], glance=[(1, (0, 0)), (24, (.10, .04)), (46, (.10, .04)), (56, (0, -.05)), (84, (0, 0)), (166, (0, 0))],
        brow=[(1, 0), (24, .30), (46, .30), (52, -.10), (76, -.10), (88, 0), (166, 0)], brow_turn=[(1, 0), (24, -10), (46, -10), (52, 4), (88, 0), (166, 0)],
        hat=[(1, 0), (SHOT, 0), (57, 1.3), (64, 0), (POUR - 1, 0), (POUR + 3, .5), (POUR + 9, 0), (166, 0)], hat_tip=[(1, 0), (SHOT, 0), (57, -22), (64, 6), (70, 0), (166, 0)], twirl=[(1, 0), (24, 0), (28, 8), (33, -7), (38, 7), (43, 0), (POUR, 0), (118, 6), (124, -6), (130, 6), (136, -5), (143, 0), (166, 0)],
        fill=[(1, 0), (POUR - 1, 0), (POUR + 5, 1), (POURED - 4, 1), (POURED, 0), (166, 0)],
        level=[(1, 1), (SHOT, 1), (57, .42), (62, .30), (70, .34), (POUR + 4, .33), (POURED, 1.03), (158, 1), (166, 1)], splash=[(1, 0), (SHOT - 1, 0), (57, 1), (80, 1), (93, 0), (166, 0)],
        target=[(1, 0), (HIT, 0), (24, -62), (28, -50), (32, -58), (38, -55), (POURED + 1, -55), (157, 7), (161, -2), (164, 0), (166, 0)], bell=[(1, 0), (HIT + 1, 0)] + ringing(HIT + 1, 62, 34) + [(166, 0)], you=[(1, 0), (54, 0), (72, 1080), (166, 1080)]),
    'Dunk_Bag': dict(
        # something large wants out. Feet up!
        side=[(1, 0), (10, 3), (24, -4), (36, 2), (48, 0), (61, 0)], look=[(1, (0, 0)), (5, (-12, -24)), (16, (-16, -20)), (24, (-20, -6)), (42, (-16, -10)), (52, (0, 0)), (61, (0, 0))],
        arm_R=[(1, 'up'), (10, 'high2'), (24, 'high'), (34, 'wave1'), (42, 'wave2'), (50, 'wave1'), (61, 'up')], arm_L=[(1, 'hip'), (10, 'high'), (24, 'point'), (40, 'point'), (56, 'hip'), (61, 'hip')],
        lid_L=[(1, 0), (6, -28), (24, -28), (36, 0), (61, 0)], lid_R=[(1, 0), (6, -28), (24, -28), (36, 0), (61, 0)], brow_L=[(1, (0, 0)), (8, (.2, 12)), (24, (.2, 12)), (38, (0, 0)), (61, (0, 0))], brow_R=[(1, (0, 0)), (8, (.2, -12)), (24, (.2, -12)), (38, (.1, -4)), (52, (0, 0)), (61, (0, 0))],
        wow=[(1, 0), (6, 0), (7, 1), (27, 1), (28, 0), (61, 0)], shin_L=[(1, 0), (10, -84), (28, -84), (40, 0), (61, 0)], shin_R=[(1, 0), (12, -76), (28, -76), (42, 0), (61, 0)],
        squash=[(1, 1), (10, .94), (18, 1.05), (30, 1), (61, 1)], duck=[(1, 0), (14, 8), (22, -8), (30, 4), (38, 0), (61, 0)], yaw=[(1, 0), (12, 16), (28, 16), (44, 0), (61, 0)], glance=[(1, (0, 0)), (10, (.12, .02)), (28, (.12, .02)), (44, (0, 0)), (61, (0, 0))],
        brow=[(1, 0), (12, .24), (28, .24), (44, 0), (61, 0)], hat=[(1, 0), (14, 0), (20, .5), (27, 0), (61, 0)],
        bag_turn=[(1, 0), (8, -6), (OUT, 26)], bag_splash=[(1, 0), (12, 0), (18, 1), (24, 1), (34, 0), (61, 0)], level=[(1, 1), (10, 1.05), (18, .93), (30, 1.02), (40, 1), (61, 1)]),
    'Dunk_KnockedOut': dict(
        # the ring gives up first. This time he goes all the way in
        side=[(1, 0), (6, -4), (12, 5), (18, -4), (30, 0), (48, 0), (54, 3), (62, 4), (91, 4)], nod=[(1, 0), (46, 0), (54, -4), (91, -4)],
        arm_R=[(1, 'up'), (8, 'out'), (14, 'high2'), (20, 'high'), (44, 'high2'), (54, 'spread'), (66, 'over'), (91, 'over')], arm_L=[(1, 'hip'), (8, 'reach'), (14, 'high'), (20, 'high2'), (44, 'high'), (52, 'spread'), (62, 'over'), (91, 'over')],
        look=[(1, (0, 0)), (10, (0, -22)), (20, (0, -22)), (24, (0, 0)), (68, (0, 0)), (72, (18, 2)), (77, (-16, 2)), (82, (0, 0)), (91, (0, 0))],
        lid_L=[(1, 0), (8, -30), (44, -38), (48, 55), (91, 55)], lid_R=[(1, 0), (8, -30), (44, -38), (48, 55), (66, 55), (70, 6), (80, 6), (84, 55), (91, 55)],
        brow_L=[(1, (0, 0)), (8, (.2, 24)), (91, (.1, 20))], brow_R=[(1, (0, 0)), (8, (.2, -24)), (91, (.1, -20))], wow=[(1, 0), (5, 0), (6, 1), (91, 1)], duck=[(1, 0), (20, 0), (44, 14), (50, -24), (58, 10), (66, -16), (91, -16)],
        shin_L=[(1, 0), (30, 0), (44, 34), (91, 38)], shin_R=[(1, 0), (30, 0), (44, 26), (91, 24)], squash=[(1, 1), (6, 1.08), (14, .82), (22, .74), (36, .52), (44, .30), (91, .27)], wide=[(1, 1), (30, 1.02), (44, 1.10), (50, 1.16), (91, 1.16)], ring_lean=[(1, 0), (8, 5), (14, -5), (20, 4), (32, 0), (91, 0)],
        seat=[(1, 0), (20, 0), (27, 95), (31, 86), (36, 90), (91, 90)], level=[(1, 1), (42, 1), (48, .8), (58, 1.10), (70, 1.06), (91, 1.06)], splash=[(1, 0), (91, 0)], him=[(1, 0), (56, 0), (66, 180), (91, 180)],
        yaw=[(1, 0), (10, 10), (30, 10), (50, 0), (66, 6), (91, 6)], tilt=[(1, 0), (10, -4), (46, -4), (58, 25), (63, 20), (69, 23), (91, 23)], stare=[(1, 1), (8, .6), (91, .6)], brow=[(1, 0), (8, .35), (46, .35), (58, -.24), (91, -.24)], hat=[(1, 0), (44, 0), (50, .7), (58, .05), (91, .05)], hat_tip=[(1, 0), (46, 0), (58, 17), (91, 17)]),
}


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
            return tuple(x + (y - x) * t for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * t
    return keys[-1][1]


def arm_at(clip, side, frame):
    keys = TABLE[clip].get('arm_' + side) or [(1, 'up' if side == 'R' else 'hip')]
    return old.K(frame, [(f, ARMS[n]) for f, n in keys])


def falling(clip, frame, c):
    """How far he and his ring are below the seat."""
    if clip == 'Dunk_Attack':
        if frame < FALL - 2: d = -c['drop']
        elif frame < SHOT: d = .12 + (DEEP - .12) * ((frame - FALL + 2) / (SHOT - FALL + 2)) ** 2
        elif frame < 98: d = DEEP + .30 * exp(-(frame - SHOT) / 5) * cos((frame - SHOT) * .9)
        elif frame < 103: d = DEEP + .28 * ease((frame - 98) / 5)
        elif frame < 117:                               # out he pops, like a cork
            t = (frame - 103) / 14
            d = (DEEP + .28) * (1 - t) - 5.4 * t * (1 - t)
        else: d = .20 * exp(-(frame - 117) / 4) * sin((frame - 117) * .8)
        return d, d
    if clip == 'Dunk_KnockedOut':
        t = max(0, min(1, (frame - 26) / 20))
        d = SUNK * t ** 2.0 if t < 1 else SUNK - .35 * exp(-(frame - 46) / 6) * abs(sin((frame - 46) * .35))
        d += .35 * ease((frame - 8) / 14) * (1 - t)     # the air goes out
        return d, min(d, DEEP + .62 * ease((frame - 36) / 10))
    return 0, 0


PH = shape.towers.PHONY
PHI = PH.inverted()
Rx, Ry, Rz = (lambda k: lambda a: Matrix.Rotation(radians(a), 4, k))('X'), (lambda k: lambda a: Matrix.Rotation(radians(a), 4, k))('Y'), (lambda k: lambda a: Matrix.Rotation(radians(a), 4, k))('Z')


def phony(clip, frame, c, where, o):
    """Everything of him as places in the world, then every bone inside its parent."""
    g = shape.towers.G
    W = g['WM']
    down, ring_down = falling(clip, frame, c)
    foot = shape.RING
    B = Matrix.Translation(V((0, 0, -down)) + foot) @ Ry(c['side']) @ Rx(c['nod']) @ Matrix.Translation(-foot)
    D = {'phony': B}
    his = lambda new, name: B @ PH @ new @ W[name].inverted() @ PHI
    for s, n in ((-1, 'L'), (1, 'R')):
        m = lambda v: V((v.x * s, v.y, v.z))
        u, f, h = g['arm'](s, *(m(v) for v in arm_at(clip, n, frame)))
        for part, new in (('Upper', u), ('Fore', f), ('Hand', h)): D['phony_%s_%s' % (part.lower(), n)] = his(new, 'BP_%s_%s' % (part, n))
        E = W['BP_Eye_' + n]
        D['phony_eye_' + n] = his(Matrix.Translation(E.translation) @ Rz(c['look'][0]) @ Rx(-c['look'][1]) @ E.to_quaternion().to_matrix().to_4x4(), 'BP_Eye_' + n)
        D['phony_lid_' + n] = his(W['BP_Lid_' + n] @ Rx(c['lid_' + n]), 'BP_Lid_' + n)
        dz, a = c['brow_' + n]
        D['phony_brow_' + n] = his(Matrix.Translation((0, 0, dz)) @ W['BP_Brow_' + n] @ Ry(a), 'BP_Brow_' + n)
    D['phony_duck'] = his(W['BP_Duck'] @ Ry(c['duck']), 'BP_Duck')
    for b, M in D.items():
        parent = {'phony': None, **{'phony_fore_' + n: 'phony_upper_' + n for n in 'LR'}, **{'phony_hand_' + n: 'phony_fore_' + n for n in 'LR'}}.get(b, 'phony')
        L = M if parent is None else D[parent].inverted() @ M
        L = Matrix.Translation(-where[b]) @ L @ Matrix.Translation(where[b])
        o[b] = (L.to_translation(), L.to_quaternion(), V((1, 1, 1)))
    return ring_down


def pose(clip, frame, where):
    """bone -> (shift in metres, turn, size). where: rest positions of the bones."""
    c = {k: value(clip, k, frame) for k in REST}
    o = {}
    zero, one, still = V((0, 0, 0)), V((1, 1, 1)), Quaternion()

    def put(bone, shift=zero, q=still, size=one):
        o[bone] = (V(shift), q, V(size) if not isinstance(size, (int, float)) else V((size,) * 3))

    # ---- Big Phony
    ring_down = phony(clip, frame, c, where, o)
    put('phony_smile', (0, .5 * c['wow'], 0), size=max(GONE, 1 - c['wow'])); put('phony_wow', (0, .5 - .5 * c['wow'], 0), size=max(GONE, c['wow']))
    kick = {'Dunk_Idle': 1., 'Dunk_Bag': 1 - ease(frame / 8) + ease((frame - 44) / 14), 'Dunk_KnockedOut': 1 - ease((frame - 1) / 5)}.get(clip)
    if kick is None: kick = 1 - ease((frame - HIT) / 4) + ease((frame - 146) / 18)
    beat = tau * (frame - 1) / 45 if clip == 'Dunk_Idle' else tau * (frame - 1) / 45 if frame < 60 else tau * (frame - LENGTH[clip] - 1) / 45
    run = ease((frame - 24) / 3) * (1 - ease((frame - 46) / 4)) if clip == 'Dunk_Attack' else 0     # there is nothing under him, so he runs
    for s, k in (('L', 1), ('R', -1)): put('phony_shin_' + s, q=turn(c['shin_' + s] + kick * (-14 + 22 * k * sin(beat)) + run * (-22 + 46 * k * sin(frame * 1.5)) + (-14) * max(0, 1 - kick - run) * (clip != 'Dunk_Bag')))
    bend = (1 - c['squash']) * .32
    put('ring', (0, 0, -ring_down - shape.towers.GROW * .95 * (1 - c['squash'])), turn(0, c['side'] * .7 + c['ring_lean']), (c['wide'] + bend * .5, c['wide'] + bend * .5, c['squash']))
    put('seat', q=turn(c['seat']))

    # ---- the tank
    wave = .012 * sin(tau * (frame - 1) / 60) if clip == 'Dunk_Idle' else 0
    level = c['level'] + wave
    put('water', size=(1, 1, level))
    put('surface', (0, 0, (shape.FULL - shape.FLOOR) * (level - 1)))
    t = tau * (frame - 1) / 60
    mild = 1 if clip == 'Dunk_Idle' else 0
    rock = 0 if mild else max(0, 1 - abs(level - 1) * 0) * .9 * sin((frame - 1) * .7) * min(1, (frame - 1) / 10, max(0, LENGTH[clip] + 1 - frame) / 14)
    put('duckling', (0, 0, .05 * mild * sin(t + 1) - .05 * mild * sin(1)), turn(7 * mild * (sin(t)) + 13 * rock, 6 * mild * (sin(t + 2) - sin(2)), 10 * mild * sin(t / 3 * 1)))
    flicker = 1 + .025 * sin(frame * 2.1) if c['splash'] > .9 else 1
    put('splash', size=(max(GONE, min(1, .30 + .70 * c['splash']) * flicker) if c['splash'] > .01 else GONE, max(GONE, min(1, .30 + .70 * c['splash']) * flicker) if c['splash'] > .01 else GONE, max(GONE, c['splash'])))
    put('bag_splash', (0, 0, (shape.FULL - shape.FLOOR) * (level - 1)), size=max(GONE, c['bag_splash']))
    if clip == 'Dunk_Bag' and frame <= OUT:
        b = old.K(frame, [(1, (V((0, 0, 0)),)), (6, (V((-.3, -.2, -.05)),)), (12, (V((-1.3, -.9, 2.9)),)), (17, (V((-1.9, -1.9, 6.0)),)), (OUT, (V((-2.7, -3.8, 7.6)),))])[0]
        put('bag', b, turn(0, c['bag_turn'], 0))
    else:
        put('bag', (0, 0, .05 * mild * sin(t)), turn(0, 2 * mild * sin(t), 0))

    # ---- the target
    put('target', q=turn(c['target'])); put('bell', q=turn(0, c['bell'])); put('score_him', q=turn(0, 0, c['him'])); put('score_you', q=turn(c['you']))
    if clip == 'Dunk_Attack' and 4 < frame < 44:
        rest = shape.EYE + V((0, -.5, 0))
        if frame <= HIT:
            t = (frame - 4) / (HIT - 4)
            p = V((-6, -27, 1.8)).lerp(rest, t) + V((0, 0, 14 * t * (1 - t)))
        else:
            t = (frame - HIT) / 23
            p = rest + V((-2.5 * t, -6.5 * t, 5 * t - (rest.z + 4.6) * t * t))
        put('ball', p - rest, turn(37 * frame, 12 * frame), 1 if frame < 40 else max(GONE, (43 - frame) / 4))
    else: put('ball', size=GONE)

    # ---- Riptide
    b = .007 * c['swell']
    put('riptide_turn', q=turn(0, 0, c['yaw']))
    put('riptide_tilt', q=turn(c['tilt']), size=(1 + b, 1 - .6 * b, 1 + b))
    for s in 'LR':
        k = 1 if s == 'L' else -1
        put('riptide_pupil_' + s, (.35 * c['glance'][0], -k * .45 * c['glance'][0], c['glance'][1]), size=(1, c['stare'], c['stare']))
        put('riptide_brow_' + s, (0, 0, c['brow']), turn(0, k * c['brow_turn']))
    put('riptide_hat', (0, -.55 * max(0, c['hat_tip'] - 6) / 11 if clip == 'Dunk_KnockedOut' else 0, c['hat']), turn(c['hat_tip']))
    put('moustache', q=turn(0, c['twirl']))
    f = c['fill']
    put('fill', size=(max(GONE, min(1, f * 1.6) * (1 + .05 * sin(frame * 2.3) * (f > .9))), max(GONE, f), max(GONE, f)))
    return o
