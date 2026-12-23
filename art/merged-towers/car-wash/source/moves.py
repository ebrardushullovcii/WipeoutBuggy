"""How everything moves. pose(clip, frame) gives every bone its shift, turn and size; rig.py puts them on the skeleton.

Angles are in degrees in Blender's axes. + X looks down, + Z looks towards +X. The hands follow the sponge and the moustache.
Keys: channel -> [(frame, value), ...], eased in between. A channel that has no keys in a clip stays at REST.
"""
from math import cos, pi, sin, tau

from mathutils import Euler, Quaternion, Vector as V

LENGTH = {'CarWash_Idle': 120, 'CarWash_Attack': 150, 'CarWash_Wash': 90, 'CarWash_KnockedOut': 60}      # last frame is this + 1
GO = 24                                             # the brush leaves for the road
R_YAW, G_YAW = -33, -13                             # he looks the other way, he wants nothing to do with this. That also shows his eye next to the shower head

REST = dict(
    r_yaw=R_YAW, r_nod=5., cap=(0, 0, 0), cap_up=0., r_lid=.30, water=0., drop=.6, drop_fall=0.,
    g_yaw=G_YAW, g_nod=3., rotor=0., droop=0., turban=(0, 0, 0), g_lid=0., brows=0., scarf=(0, 0, 0), sparkle_L=0., sparkle_R=0.,
    spin=0., close=0., lean=(0, 0), lift=0., roll=0., roller=1., curtain=0., go=1., wait=0., badge=0.,
    foam=(1, 1), up=0., look=0., bend=0., bubbles=1.,
    hold_L=1., hand_L=(-7, -1, 19), turn_L=(0, 0, 0), scrub=0., pole_L=(-6.5, .5, 26),
    hold_R=1., hand_R=(5, -1, 19), turn_R=(0, 0, 0), pole_R=(1.5, 2.0, 26))

SCRUB = V((0, -1.75, 14.02))                        # on his head, in the axes of the water cannon
TIP = V((-4.47, -1.98, 14.45))                      # the moustache between two fingers, in the axes of the giant fan


def swing(a, b, n, first, last, middle=0.):
    """n swings between a and b."""
    k = (last - first) / (2 * n)
    return [(first + k * i, middle if i in (0, 2 * n) else (a if i % 2 else b)) for i in range(2 * n + 1)]


TABLE = {
    'CarWash_Idle': dict(
        # he hates every second of it
        r_yaw=[(1, R_YAW), (22, R_YAW + 5), (46, R_YAW - 3), (74, R_YAW + 5), (100, R_YAW - 2), (121, R_YAW)], r_nod=[(1, 5), (18, 9), (40, 4), (62, 9), (88, 5), (106, 8), (121, 5)],
        r_lid=[(1, .30), (12, .48), (40, .40), (56, .30), (60, 1), (64, .34), (90, .48), (121, .30)], cap=[(1, (0, 0, 0)), (14, (0, 3, 0)), (34, (0, -3, 0)), (62, (0, 3, 0)), (92, (0, -3, 0)), (121, (0, 0, 0))],
        drop=[(1, .6), (70, 1.1), (76, 1.25), (92, 1.0), (93, .05), (121, .6)], drop_fall=[(1, 0), (76, 0), (92, 1), (93, 0), (121, 0)],
        # he loves it
        g_yaw=[(1, G_YAW), (36, G_YAW + 5), (78, G_YAW - 3), (121, G_YAW)], g_nod=[(1, 3), (30, -3), (64, 1), (94, -3), (121, 3)], g_lid=[(1, 0), (34, 0), (39, 1), (52, 1), (57, 0), (121, 0)],
        brows=[(1, 0), (24, .16), (56, .02), (88, .16), (121, 0)], turban=[(1, (0, 0, 0)), (40, (0, 2, 0)), (84, (0, -2, 0)), (121, (0, 0, 0))], scarf=[(1, (0, 0, 0)), (30, (6, 0, 8)), (62, (-4, 0, -5)), (92, (6, 0, 8)), (121, (0, 0, 0))],
        sparkle_L=[(1, 0), (66, 0), (73, 1), (82, 0), (121, 0)], sparkle_R=[(1, 0), (58, 0), (65, 1), (74, 0), (121, 0)], turn_R=[(1, (0, 0, 0)), (20, (0, 16, 0)), (42, (0, -10, 0)), (66, (0, 16, 0)), (92, (0, -8, 0)), (121, (0, 0, 0))],
        curtain=[(1, 0), (32, 4), (62, 0), (92, -4), (121, 0)], badge=swing(6, -6, 2, 1, 121), foam=[(1, (1, 1)), (31, (1.012, 1.035)), (61, (1, 1)), (91, (1.012, 1.035)), (121, (1, 1))],
        look=[(1, 0), (16, -52), (42, -52), (58, 48), (86, 48), (104, 0), (121, 0)], up=[(1, 0), (48, 0), (54, -.30), (60, 0), (121, 0)]),
    'CarWash_Attack': dict(
        go=[(1, 1), (3, 1), (4, 0), (138, 0), (139, 1), (151, 1)], wait=[(1, 0), (3, 0), (4, 1), (138, 1), (139, 0), (151, 0)],
        # both hands up, and one lands on his head like on a soap pump
        hold_L=[(1, 1), (6, 0), (118, 0), (134, 1), (151, 1)], hand_L=[(1, (-8, -1.6, 18)), (10, (-6.6, -.8, 20.6)), (15, (-6.6, -.8, 20.8)), (20, (-10.6, -1.7, 16.25)), (25, (-10.6, -1.7, 16.15)), (38, (-6.3, -2.0, 19.6)), (100, (-6.3, -2.0, 19.6)), (120, (-7.6, -1.6, 18.4)), (151, (-8, -1.6, 18))],
        turn_L=[(1, (0, 0, 0)), (12, (0, 26, 0)), (20, (0, 0, -20)), (26, (0, 0, -20)), (40, (62, 0, 0)), (50, (62, 22, 0)), (60, (62, -18, 0)), (70, (62, 22, 0)), (80, (62, -18, 0)), (92, (62, 10, 0)), (118, (0, 0, 0)), (151, (0, 0, 0))],
        hold_R=[(1, 1), (6, 0), (118, 0), (134, 1), (151, 1)], hand_R=[(1, (4.8, -2.2, 17)), (10, (5.4, -1.2, 20.8)), (16, (5.4, -1.2, 21.0)), (22, (5.2, -3.4, 17.4)), (34, (5.2, -3.4, 17.6)), (50, (5.6, -1.8, 20.2)), (62, (5.0, -1.8, 20.5)), (74, (5.8, -1.8, 20.2)), (86, (5.0, -1.8, 20.5)), (98, (5.4, -1.8, 20.2)), (118, (4.6, -2.4, 18)), (151, (4.8, -2.2, 17))],
        turn_R=[(1, (0, 0, 0)), (10, (0, 20, 0)), (22, (30, 60, 0)), (34, (30, 60, 0)), (50, (0, 26, 0)), (62, (0, -22, 0)), (74, (0, 26, 0)), (86, (0, -22, 0)), (98, (0, 14, 0)), (118, (0, 0, 0)), (151, (0, 0, 0))],
        r_nod=[(1, 5), (10, -9), (17, -10), (21, 15), (27, 8), (34, 12), (60, 10), (84, 14), (100, 6), (151, 5)], r_yaw=[(1, R_YAW), (18, R_YAW), (28, -30), (52, 16), (76, -26), (96, 8), (118, R_YAW), (151, R_YAW)],
        r_lid=[(1, .30), (8, 0), (17, 0), (20, .85), (25, .5), (96, .4), (151, .30)], cap=[(1, (0, 0, 0)), (17, (-6, 0, 0)), (22, (12, 0, 0)), (28, (-5, 0, 0)), (34, (0, 0, 0)), (151, (0, 0, 0))], cap_up=[(1, 0), (17, .1), (21, -.35), (25, .5), (31, 0), (151, 0)],
        water=[(1, 0), (20, 0), (25, 1), (84, 1), (92, 0), (151, 0)], drop=[(1, .6), (6, 0), (100, 0), (151, .6)],
        # the big brush comes down, leaves for the road, and a new one grows
        lift=[(1, 0), (10, .5), (14, .5), (22, -5.55), (24, -5.55), (60, -5.55), (90, 0), (151, 0)], roller=[(1, 1), (GO, 1), (GO + 1, .001), (96, .001), (106, 1.12), (112, .95), (118, 1), (151, 1)],
        close=[(1, 0), (14, -.35), (24, .35), (96, .35), (118, 0), (151, 0)],
        g_nod=[(1, 3), (14, -8), (30, 11), (90, 11), (112, 2), (151, 3)], g_yaw=[(1, G_YAW), (18, -4), (40, -24), (66, 8), (92, -20), (116, G_YAW), (151, G_YAW)], brows=[(1, 0), (14, .30), (32, -.06), (92, -.06), (106, .22), (130, 0), (151, 0)],
        turban=[(1, (0, 0, 0)), (16, (6, 0, 0)), (34, (-7, 0, 0)), (48, (-5, 3, 0)), (62, (-7, -3, 0)), (78, (-5, 3, 0)), (92, (-6, 0, 0)), (110, (3, 0, 0)), (122, (0, 0, 0)), (151, (0, 0, 0))],
        scarf=[(1, (0, 0, 0)), (30, (-14, 0, 18)), (44, (10, 0, -8)), (58, (-14, 0, 18)), (72, (10, 0, -8)), (90, (-10, 0, 10)), (116, (0, 0, 0)), (151, (0, 0, 0))], sparkle_L=[(1, 0), (122, 0), (129, 1.2), (139, 0), (151, 0)], sparkle_R=[(1, 0), (132, 0), (139, 1.2), (148, 0), (151, 0)],
        curtain=[(1, 0), (18, -5), (30, 16), (44, -10), (58, 14), (74, -9), (92, 9), (112, -3), (130, 0), (151, 0)], badge=[(1, 0), (22, 0), (26, 16), (34, -13), (44, 9), (56, -5), (70, 0), (151, 0)],
        foam=[(1, (1, 1)), (14, (.98, 1.10)), (21, (1.05, .82)), (28, (.98, 1.12)), (38, (1, 1)), (151, (1, 1))], look=[(1, 0), (30, 0), (58, -46), (92, -60), (118, 0), (151, 0)], up=[(1, 0), (12, .35), (21, -.5), (30, .45), (112, .3), (130, 0), (151, 0)]),
    'CarWash_Wash': dict(
        # a car is under the brushes
        close=[(1, 0), (12, .75), (56, .75), (78, 0), (91, 0)], lift=[(1, 0), (14, -2.7), (30, -2.1), (44, -2.7), (56, -2.4), (76, 0), (91, 0)],
        r_yaw=[(1, R_YAW), (13, 40), (40, 48), (56, 40), (76, R_YAW), (91, R_YAW)], r_nod=[(1, 5), (12, 22), (44, 24), (72, 5), (91, 5)], r_lid=[(1, .30), (12, .15), (50, .15), (76, .30), (91, .30)], water=[(1, 0), (8, 0), (13, .8), (46, .8), (54, 0), (91, 0)], drop=[(1, .6), (6, 0), (60, 0), (91, .6)],
        g_yaw=[(1, G_YAW), (24, -34), (62, -38), (82, G_YAW), (91, G_YAW)], g_nod=[(1, 3), (24, 11), (62, 11), (82, 3), (91, 3)], brows=[(1, 0), (24, .22), (62, .22), (82, 0), (91, 0)], turban=[(1, (0, 0, 0)), (24, (-6, 0, 0)), (62, (-6, 0, 0)), (82, (0, 0, 0)), (91, (0, 0, 0))],
        curtain=[(1, 0), (26, 0), (38, 30), (52, 18), (62, 26), (74, -9), (84, 4), (91, 0)], badge=swing(10, -10, 3, 1, 91), scarf=swing(10, -8, 1, 1, 91) and [(1, (0, 0, 0)), (30, (-10, 0, 12)), (60, (8, 0, -8)), (91, (0, 0, 0))],
        hold_L=[(1, 1), (10, 0), (70, 0), (84, 1), (91, 1)], hand_L=[(1, (-8, -1.6, 18)), (16, (-6.0, -4.3, 15.6)), (28, (-5.4, -4.3, 15.2)), (40, (-6.4, -4.3, 15.5)), (52, (-5.4, -4.3, 15.2)), (62, (-6.4, -4.0, 16)), (74, (-7.4, -1.8, 18.2)), (91, (-8, -1.6, 18))], turn_L=[(1, (0, 0, 0)), (16, (0, -8, 0)), (62, (0, -8, 0)), (74, (0, 0, 0)), (91, (0, 0, 0))],
        turn_R=[(1, (0, 0, 0)), (24, (0, 16, 0)), (46, (0, -10, 0)), (68, (0, 16, 0)), (91, (0, 0, 0))], sparkle_L=[(1, 0), (62, 0), (69, 1.3), (80, 0), (91, 0)], sparkle_R=[(1, 0), (68, 0), (75, 1.3), (86, 0), (91, 0)],
        foam=[(1, (1, 1)), (16, (1.03, .92)), (40, (.99, 1.08)), (64, (1.02, .95)), (91, (1, 1))], look=[(1, 0), (10, 0), (18, 0), (44, 150), (62, 180), (84, 0), (91, 0)], up=[(1, 0), (14, .5), (62, .5), (84, 0), (91, 0)]),
    'CarWash_KnockedOut': dict(
        # out of hot water. The foam goes down, and so does the moustache
        go=[(1, 1), (5, 1), (6, 0), (9, 0), (10, 1), (13, 1), (14, 0), (61, 0)], foam=[(1, (1, 1)), (8, (1, 1.12)), (34, (.99, .42)), (44, (.99, .46)), (61, (.99, .44))], bubbles=[(1, 1), (14, 0), (61, 0)],
        r_nod=[(1, 5), (8, -8), (26, 24), (34, 19), (61, 21)], r_yaw=[(1, R_YAW), (61, R_YAW - 4)], r_lid=[(1, .30), (7, 0), (22, .8), (32, 1), (61, 1)], cap=[(1, (0, 0, 0)), (8, (-10, 0, 0)), (28, (17, 5, 0)), (36, (14, 5, 0)), (61, (15, 5, 0))], drop=[(1, .6), (30, 1.1), (61, 1.1)],
        g_nod=[(1, 3), (8, -10), (30, 15), (38, 11), (61, 12)], g_lid=[(1, 0), (8, 0), (28, 1), (61, 1)], brows=[(1, 0), (8, .35), (28, -.10), (61, -.10)], droop=[(1, 0), (10, -6), (30, 74), (38, 60), (46, 68), (61, 66)], turban=[(1, (0, 0, 0)), (8, (-6, 0, 0)), (30, (12, -15, 0)), (38, (10, -12, 0)), (61, (10, -13, 0))], scarf=[(1, (0, 0, 0)), (30, (0, 24, 0)), (61, (0, 20, 0))],
        hold_L=[(1, 1), (8, 0), (61, 0)], hand_L=[(1, (-8, -1.6, 18)), (10, (-6.4, -1.0, 20.2)), (26, (-5.2, -5.55, 13.0)), (32, (-5.2, -5.5, 13.4)), (40, (-5.2, -5.55, 13.0)), (61, (-5.2, -5.55, 13.0))], turn_L=[(1, (0, 0, 0)), (10, (0, 20, 0)), (26, (66, 0, 74)), (61, (66, 0, 74))], pole_L=[(1, (-5.5, .5, 26)), (26, (-9, -3, 19)), (61, (-9, -3, 19))],
        hold_R=[(1, 1), (8, 0), (61, 0)], hand_R=[(1, (4.8, -2.2, 17)), (10, (4.8, -.8, 20.4)), (28, (3.6, -5.35, 12.7)), (34, (3.6, -5.3, 13.1)), (42, (3.6, -5.35, 12.7)), (61, (3.6, -5.35, 12.7))], turn_R=[(1, (0, 0, 0)), (10, (0, 20, 0)), (28, (20, 108, 0)), (61, (20, 108, 0))], pole_R=[(1, (1.5, 2, 26)), (28, (6, -3, 19)), (61, (6, -3, 19))],
        up=[(1, 0), (8, .7), (30, -1.5), (61, -1.5)], look=[(1, 0), (8, 0), (30, 70), (61, 70)], bend=[(1, 0), (16, 0), (32, 20), (61, 18)], lean=[(1, (0, 0)), (12, (0, 0)), (30, (4, 3)), (61, (4, 3))], lift=[(1, 0), (10, 0), (28, -2.2), (34, -1.9), (61, -2.0)], roll=[(1, 0), (28, 0), (34, 0), (61, 0)],
        curtain=[(1, 0), (10, -8), (26, 6), (42, -3), (61, 0)], badge=[(1, 0), (12, -10), (26, 62), (34, 48), (42, 56), (61, 54)]),
}
# whole turns, so that every clip can follow every other one: standing brushes, big brush, his fan
TURNS = {'CarWash_Idle': (2, 1, 5), 'CarWash_Attack': (12, 12, 22), 'CarWash_Wash': (7, 6, 12), 'CarWash_KnockedOut': (1, 1, 2)}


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


def pose(clip, frame, T):
    """bone -> (shift in metres, turn, size). T is tower.py: the places of the joints and the arms."""
    c = {k: value(clip, k, frame) for k in REST}
    o, zero, still = {}, V((0, 0, 0)), Quaternion()
    where = T.where

    def put(bone, shift=zero, q=still, size=1.):
        o[bone] = (V(shift), q, V((size,) * 3) if isinstance(size, (int, float)) else V(size))
    t = (frame - 1) / LENGTH[clip]
    out = clip == 'CarWash_KnockedOut'
    fast = 1 - (1 - min(1, t * 1.5)) ** 2 if out else t if clip == 'CarWash_Idle' else t * t * (3 - 2 * t)
    side, big, fan = (360 * n * fast for n in TURNS[clip])

    # ---- Riptide
    r_yaw, r_nod = turn(0, 0, c['r_yaw']), turn(c['r_nod'])
    put('riptide_yaw', q=r_yaw)
    put('riptide_head', q=r_nod)
    put('riptide_cap', (0, 0, c['cap_up']), turn(*c['cap']))
    put('riptide_water', (0, -.55 * (frame % 3) / 3 * c['water'], 0), size=max(.001, c['water']))
    put('riptide_drop', (0, 0, -7.5 * c['drop_fall'] ** 2), size=max(.001, c['drop']))
    # ---- Gusto
    g_yaw, g_nod = turn(0, 0, c['g_yaw']), turn(c['g_nod'])
    put('gusto_yaw', q=g_yaw)
    put('gusto_head', q=g_nod)
    put('gusto_rotor', q=turn(0, fan))
    put('gusto_scarf', q=turn(*c['scarf']))
    put('gusto_brows', (0, 0, c['brows']))
    put('gusto_turban', q=turn(*c['turban']))
    for s, k in (('L', 1), ('R', -1)):
        put('gusto_moustache_' + s, q=turn(0, k * c['droop']))
        put('sparkle_' + s, size=max(.001, c['sparkle_' + s]), q=turn(0, 3 * frame))
        for who, shut in (('riptide', c['r_lid'] * 1.1), ('gusto', c['g_lid'])):
            b = '%s_lid_%s' % (who, s)
            put(b, q=Quaternion(T.EYES[b], 96 * pi / 180 * shut))
    # ---- the wash
    for s, k in (('L', 1), ('R', -1)):
        put('brush_' + s, (k * c['close'], 0, 0), turn(c['lean'][0], k * c['lean'][1]) @ turn(0, 0, -k * side))
    put('roller_lift', (0, 0, c['lift']))
    put('roller', q=turn(big), size=(1 if c['roller'] > .5 else max(.001, c['roller'] * 2), c['roller'], c['roller']))
    put('curtain', q=turn(c['curtain']))
    put('light_go', size=max(.001, c['go']))
    put('light_wait', size=max(.001, c['wait']))
    put('free_wax', q=turn(0, c['badge']))
    put('foam', size=(c['foam'][0], c['foam'][0], c['foam'][1]))
    put('periscope', (0, 0, c['up']), turn(0, c['bend']) @ turn(0, 0, c['look']))
    # bubbles rise, burst and start again. Every group has its own moment
    for i, n in ((1, 2), (2, 2), (3, 2)):
        n = {'CarWash_Idle': 2, 'CarWash_Attack': 3, 'CarWash_Wash': 2, 'CarWash_KnockedOut': 1}[clip]
        u = (t * n + i / 3) % 1
        size = min(1, u * 5) * (1 if u < .93 else max(0, 1 - (u - .93) / .03)) * c['bubbles']
        put('bubbles_%d' % i, (.35 * sin(tau * u + i), .2 * cos(tau * u), 3.4 * u), size=max(.001, size))

    # ---- the hands. The sponge sits on Riptide's head, the fingers hold the moustache
    def on(matrix, yaw_at, head_at, p):
        """A point of one of the two, after he has turned and nodded."""
        y, n = yaw_at
        a, b = matrix @ V(head_at[0]), matrix @ V(head_at[1])
        q = matrix @ p
        q = b + n @ (q - b)
        return a + y @ (q - a)
    circle = 6 * tau * t if clip == 'CarWash_Idle' else 0
    p = on(T.RIPTIDE, (r_yaw, r_nod), ((0, 0, 8.41), (0, 0, 12.02)), SCRUB + V((.55 * sin(circle), .40 * cos(circle) - .40, 0)))
    q = r_yaw @ r_nod @ turn(0, 7 * sin(circle))
    k = c['hold_L']
    hand = {'L': (V(c['hand_L']).lerp(p + V((0, 0, .50)), k), turn(*c['turn_L']).slerp(q, k))}
    p = on(T.GUSTO, (g_yaw, g_nod), ((0, 0, 4.93), (0, 0, 5.53)), TIP)
    k = c['hold_R']
    own = turn(*c['turn_R'])
    hand['R'] = (V(c['hand_R']).lerp(p, k), own.slerp(g_yaw @ own, k))
    for s in 'LR':
        h, q = hand[s]
        a, e0, w0 = T.SHOULDER[s], T.ELBOW[s], T.REST_WRIST[s]
        a_now = a + V((0, 0, 0))
        w = h + q @ T.WRIST[s]
        reach = (w - a_now).length
        if reach > (T.UPPER + T.LOWER) * .995:                       # too far: the hand comes closer
            w2 = a_now + (w - a_now) * ((T.UPPER + T.LOWER) * .995 / reach)
            h, w = h + w2 - w, w2
        e = T.elbow(a_now, w, c['pole_' + s])
        q1 = (e0 - a).rotation_difference(e - a_now)
        q2 = (w0 - e0).rotation_difference(w - e)
        put('arm_' + s, q=q1)
        put('forearm_' + s, q=q1.inverted() @ q2)
        put('hand_' + s, h - T.REST_HAND[s], q)
    return o
