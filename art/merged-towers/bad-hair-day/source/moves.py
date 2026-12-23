"""How everybody moves. pose(clip, frame, where) gives every bone its shift, turn and size; rig.py puts them on the skeleton.

Angles are in degrees in Blender's axes: + X looks down, + Z looks towards +X, which is where Livewire sits.
Keys: channel -> [(frame, value), ...], eased in between. A channel starts and ends where the first and last key say.
"""
from math import cos, pi, sin, tau

from mathutils import Euler, Quaternion, Vector as V

LENGTH = {'BadHairDay_Idle': 120, 'BadHairDay_Attack': 150, 'BadHairDay_KnockedOut': 60}      # last frame is this + 1
AIM = 78                                            # Gusto blows at Livewire
GLANCE = -52                                        # and looks at the road meanwhile
DOWN = 15                                           # a bit down, or the moustache hides his eyes from the road
BOOM = 40                                           # everybody within reach is charged
HEMS = 6

REST = dict(
    # Gusto
    yaw=float(AIM), nod=(0, 0, 0), shake=0., face=(0, 0, float(GLANCE)), lid=0., wink=0., brow=0., brow_up=0., whisker=0., closed=0., scarf=0., switch=0., rotor=0., wind=1., gust=1.,
    # Livewire
    chair=0., lift=0., head=(0, 0, 0), jaw=0., look_L=(0, 0, 0), look_R=(0, 0, 0), live_brow=0., live_up=0., live_closed=0., grip=0., flap=0., lever=0., pump=0.,
    # its hair: how far it is blown away, how far it hangs, how big it is, how much it trembles
    blown=1., limp=0., big=1., shiver=0., flutter=1., bolts=0.)

TABLE = {
    'BadHairDay_Idle': dict(
        yaw=[(1, AIM), (30, AIM + 3), (62, AIM - 4), (92, AIM + 2), (121, AIM)], nod=[(1, (0, 0, 0)), (31, (1.6, 0, 0)), (61, (-1.4, 0, 0)), (91, (1.2, 0, 0)), (121, (0, 0, 0))],
        face=[(1, (0, 0, GLANCE)), (18, (3, 0, GLANCE + 6)), (40, (3, 0, GLANCE + 6)), (54, (2, 0, GLANCE - 26)), (84, (3, 0, GLANCE - 30)), (100, (0, 0, GLANCE)), (121, (0, 0, GLANCE))],
        lid=[(1, 0), (40, 0), (54, 8), (84, 8), (100, 0), (121, 0)], brow=[(1, 0), (54, 8), (84, 8), (100, 0), (121, 0)], brow_up=[(1, 0), (18, .14), (40, .14), (54, 0), (121, 0)],
        whisker=[(1, 0), (10, 5), (20, -5), (30, 4), (40, 0), (72, 0), (80, 6), (88, -5), (96, 0), (121, 0)],
        head=[(1, (0, 0, 0)), (30, (-3, 4, -8)), (60, (0, 5, 4)), (90, (-3, 3, 10)), (121, (0, 0, 0))], jaw=[(1, 0), (20, 2.5), (40, .5), (60, 3), (80, 1), (100, 3), (121, 0)],
        look_L=[(1, (0, 0, 0)), (24, (-12, 0, -18)), (52, (-12, 0, -14)), (66, (6, 0, 14)), (96, (6, 0, 16)), (121, (0, 0, 0))], look_R=[(1, (0, 0, 0)), (24, (-8, 0, -20)), (52, (-10, 0, -14)), (70, (8, 0, 10)), (96, (6, 0, 14)), (121, (0, 0, 0))],
        live_up=[(1, 0), (30, .10), (60, 0), (90, .12), (121, 0)], chair=[(1, 0), (45, 2), (90, -2), (121, 0)]),
    'BadHairDay_Attack': dict(
        # OOPS. He turns it all the way up
        switch=[(1, 0), (6, 0), (10, 1), (104, 1), (112, 0), (151, 0)],
        yaw=[(1, AIM), (10, AIM - 4), (20, AIM + 4), (37, AIM + 6), (42, AIM - 14), (52, AIM - 20), (66, 20), (100, 14), (122, AIM - 6), (134, AIM + 2), (151, AIM)],
        nod=[(1, (0, 0, 0)), (10, (3, 0, 0)), (20, (-3, 0, 0)), (37, (-4, 0, 0)), (42, (-6, 0, 0)), (52, (1, 0, 0)), (68, (6, 0, 0)), (84, (3, 0, 0)), (100, (6, 0, 0)), (122, (0, 0, 0)), (151, (0, 0, 0))],
        shake=[(1, 0), (10, 0), (20, .6), (37, 1), (42, .7), (56, 0), (151, 0)],
        face=[(1, (0, 0, GLANCE)), (8, (4, 0, GLANCE + 4)), (18, (0, 0, -24)), (36, (0, 0, -20)), (42, (0, 0, -44)), (54, (2, 0, -40)), (66, (8, 0, -12)), (100, (8, 0, -8)), (124, (0, 0, GLANCE)), (151, (0, 0, GLANCE))],
        lid=[(1, 0), (8, 14), (18, 10), (37, 20), (41, -16), (54, -10), (68, 12), (100, 12), (130, 0), (151, 0)], brow=[(1, 0), (8, 12), (37, 14), (41, -8), (54, 0), (68, 8), (100, 8), (130, 0), (151, 0)],
        brow_up=[(1, 0), (8, -.08), (37, -.12), (41, .42), (54, .2), (68, .05), (76, .25), (84, .05), (92, .25), (100, 0), (151, 0)],
        whisker=[(1, 0), (10, 0), (20, 6), (24, -6), (28, 7), (32, -7), (37, 8), (42, -16), (48, 12), (54, -6), (60, 0), (72, 8), (78, -8), (84, 8), (90, -8), (98, 0), (151, 0)],
        wind=[(1, 1), (10, 1), (20, 1.25), (38, 1.35), (40, 0), (118, 0), (130, 1), (151, 1)], gust=[(1, 1), (12, 1), (22, 1.35), (39, 1.5), (40, 1), (151, 1)],
        # the hair: flat, then it pulls itself together, and then it is everywhere
        blown=[(1, 1), (10, 1), (24, 1.45), (33, 1.35), (38, .55), (41, 0), (108, 0), (130, 1.1), (151, 1)], big=[(1, 1), (24, 1.06), (33, 1.02), (38, .60), (42, 1.30), (47, 1.10), (54, 1.17), (62, 1.12), (100, 1.10), (126, .98), (151, 1)],
        shiver=[(1, 0), (14, .3), (37, 1.2), (42, 1), (60, .6), (100, .5), (118, 0), (151, 0)], flutter=[(1, 1), (30, 1), (38, 0), (112, 0), (132, 1), (151, 1)],
        bolts=[(1, 0), (39, 0), (41, 1), (45, .82), (47, 1.12), (52, .9), (56, 0), (151, 0)],
        head=[(1, (0, 0, 0)), (12, (4, 0, 0)), (26, (2, 14, 6)), (36, (6, 12, 4)), (41, (-16, 0, 0)), (50, (-6, 0, 0)), (64, (4, 0, -14)), (74, (4, -8, -10)), (84, (4, 8, 4)), (94, (4, -8, -8)), (106, (2, 0, 0)), (151, (0, 0, 0))],
        jaw=[(1, 0), (14, 5), (22, 1), (28, 5), (34, 0), (37, 0), (41, 13), (56, 10), (66, 4), (72, 9), (78, 3), (84, 9), (90, 3), (96, 8), (108, 2), (151, 0)],
        look_L=[(1, (0, 0, 0)), (12, (0, 0, -24)), (34, (0, 0, -24)), (41, (-6, 0, 0)), (54, (-10, 0, 8)), (66, (10, 0, 0)), (100, (10, 0, 0)), (151, (0, 0, 0))],
        look_R=[(1, (0, 0, 0)), (12, (0, 0, -20)), (34, (0, 0, -20)), (41, (-6, 0, 0)), (54, (-10, 0, -4)), (66, (12, 0, 0)), (100, (12, 0, 0)), (151, (0, 0, 0))],
        live_up=[(1, 0), (14, .1), (34, -.06), (41, .55), (56, .3), (70, .1), (100, .1), (151, 0)], live_brow=[(1, 0), (34, 10), (41, -6), (60, 0), (151, 0)],
        lift=[(1, 0), (37, -.12), (42, .55), (50, .15), (58, .25), (70, .2), (108, .2), (126, 0), (151, 0)], chair=[(1, 0), (24, 6), (38, 8), (44, -4), (64, -16), (82, 12), (100, -8), (124, 0), (151, 0)],
        grip=[(1, 0), (24, .5), (38, 1), (42, 0), (151, 0)], flap=[(1, 0), (20, .5), (37, .8), (42, 2.6), (52, 1.5), (62, .4), (74, .2), (110, 0), (151, 0)],
        lever=[(1, 0), (10, 0), (14, 1), (106, 1), (112, 0), (151, 0)], pump=[(1, 0), (37, 0), (42, 1), (50, 0), (151, 0)]),
    'BadHairDay_KnockedOut': dict(
        # the power goes, and so does the hairstyle
        yaw=[(1, AIM), (8, AIM + 6), (28, 40), (38, 44), (61, 43)], nod=[(1, (0, 0, 0)), (8, (-8, 0, 0)), (28, (17, 0, 0)), (36, (13, 0, 0)), (44, (15, 0, 0)), (61, (15, 0, 0))],
        face=[(1, (0, 0, GLANCE)), (8, (-8, 0, -40)), (28, (12, 6, -26)), (61, (13, 8, -26))], lid=[(1, 0), (7, -16), (20, 24), (26, 24), (61, 24)], closed=[(1, 0), (24, 0), (25, 1), (61, 1)],
        brow=[(1, 0), (7, -8), (28, -16), (61, -16)], brow_up=[(1, 0), (7, .35), (28, .05), (61, .05)], whisker=[(1, 0), (7, 10), (14, -10), (28, 0), (61, 0)],
        wind=[(1, 1), (8, .8), (18, 0), (61, 0)], switch=[(1, 0), (61, 0)],
        blown=[(1, 1), (10, .3), (26, 0), (61, 0)], limp=[(1, 0), (10, 0), (30, 1.08), (38, .95), (46, 1.02), (61, 1)], big=[(1, 1), (8, 1.08), (30, .88), (61, .88)], flutter=[(1, 1), (14, 0), (61, 0)],
        head=[(1, (0, 0, 0)), (8, (-10, 0, 0)), (28, (13, -9, 8)), (36, (10, -8, 8)), (61, (11, -9, 8))], jaw=[(1, 0), (8, 8), (28, 6), (61, 6)], live_closed=[(1, 0), (22, 0), (23, 1), (61, 1)],
        live_up=[(1, 0), (8, .45), (28, -.05), (61, -.05)], live_brow=[(1, 0), (8, 0), (28, -14), (61, -14)], chair=[(1, 0), (30, -20), (44, -24), (61, -24)], lift=[(1, 0), (8, .2), (26, -.4), (61, -.42)],
        lever=[(1, 0), (6, 0), (12, 1), (61, 1)]),
}
TURNS = {'BadHairDay_Idle': (18, 3, 2), 'BadHairDay_Attack': (30, 4, 3), 'BadHairDay_KnockedOut': (3, 0, 0)}       # whole turns of the blades, the barber poles and the wind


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


def arc(a, b, share):
    """A part of the turn from one direction to another. Straight down from straight up goes over the outside."""
    q = a.rotation_difference(b)
    axis, angle = q.to_axis_angle()
    if angle > pi: axis, angle = -axis, tau - angle
    return Quaternion(axis, angle * share)


def pose(clip, frame, tufts):
    """bone -> (shift in metres, turn, size). tufts: for each tuft of hair the way it points when it stands on end."""
    c = {k: value(clip, k, frame) for k in REST}
    o = {}
    zero, still = V((0, 0, 0)), Quaternion()
    w = tau * (frame - 1) / LENGTH[clip]                      # everything that repeats does so a whole number of times
    blades, stripes, swirl = TURNS[clip]
    done = (frame - 1) / LENGTH[clip]
    slowing = 1 - (1 - min(1, (frame - 1) / 40)) ** 2 if clip.endswith('KnockedOut') else done

    def put(bone, shift=zero, q=still, size=1.):
        o[bone] = (V(shift), q, V(size) if not isinstance(size, (int, float)) else V((size,) * 3))

    # ---- Gusto
    buzz = c['shake']
    put('gusto_yaw', q=turn(0, 0, c['yaw'] + .8 * buzz * sin(frame * 2.3)))
    put('gusto_head', (0, 0, .05 * buzz * sin(frame * 2.9)), turn(c['nod'][0] + .7 * buzz * sin(frame * 1.9), c['nod'][1] + .8 * buzz * cos(frame * 2.6), 0))
    put('gusto_rotor', q=turn(0, 360 * blades * slowing, 0))
    put('gusto_switch', (0, 0, -1.62 * c['switch']))
    put('gusto_face', q=turn(c['face'][0] + DOWN, *c['face'][1:]))
    for s, k in (('L', 1), ('R', -1)):
        put('gusto_lid_' + s, q=turn(c['lid']))
        put('gusto_brow_' + s, (0, 0, c['brow_up'] * 1.2), turn(0, k * c['brow'], 0))
        put('gusto_closed_' + s, size=max(.001, c['closed']))
    put('gusto_moustache', q=turn(0, c['whisker'], c['whisker'] * .5))
    put('gusto_scarf', q=turn(9 * sin(3 * w) * (1 - c['limp']), 0, 16 * sin(2 * w + .6) * (1 - c['limp']) - 12 * sin(.6)))

    # ---- between them
    for s, k in (('L', 1), ('R', -1)): put('pole_' + s, q=turn(0, 0, k * 360 * stripes * done))
    put('fx_wind', size=(max(.001, min(1.12, c['wind'])), max(.001, c['wind'] ** .5 * c['gust'] ** .5), max(.001, c['wind'] ** .5 * c['gust'] ** .5)), q=turn(360 * swirl * done * (2 if clip.endswith('Attack') else 1)))
    put('fx_bolts', size=max(.001, c['bolts']), q=turn(0, 0, 47 * (int(frame) // 3)) if c['bolts'] else still)

    # ---- Livewire
    fear = c['shiver']
    put('chair', (0, 0, c['lift']), turn(0, 0, c['chair']))
    put('chair_pump', q=turn(0, 9 * c['pump'] + 14 * c['lift'], 0))
    put('live_lever', q=turn(-20 + 40 * c['lever']))
    h = c['head']
    put('live_head', (0, 0, .03 * fear * sin(frame * 3.1)), turn(h[0] + .9 * fear * sin(frame * 2.2), h[1] + 1.1 * fear * sin(frame * 2.7), h[2]))
    put('live_jaw', q=turn(c['jaw'] + .8 * fear * (sin(frame * 2.9) + 1)))
    for s, k in (('L', 1), ('R', -1)):
        put('live_eye_' + s, q=turn(*c['look_' + s]))
        put('live_brow_' + s, (0, 0, c['live_up'] * 1.1), turn(0, k * c['live_brow'], 0))
        put('live_closed_' + s, size=max(.001, c['live_closed']))
        put('live_hand_' + s, (0, 0, .03 * fear * sin(frame * 2.5 + k)), size=(1 + .07 * c['grip'], 1 - .04 * c['grip'], 1 - .08 * c['grip']))
    for k in range(HEMS):
        a = tau * k / HEMS
        out = V((sin(a), -cos(a), 0))
        axis = out.cross(V((0, 0, 1)))                         # + lifts the hem
        breeze = 5 + 4 * sin(4 * w + 1.9 * k) + (6 + 5 * sin(5 * w + k)) * max(0, sin(a))         # most of it on the far side of the wind
        still_ = 1 - .92 * min(1, c['limp'])
        put('cape_%d' % k, q=Quaternion(axis, (breeze * still_ * min(1, c['wind'] + .25) + 15 * c['flap']) * pi / 180))

    # ---- its hair. Each tuft bends in three places
    away = V((1.0, .10, .40 - .75 * max(0, c['blown'] - 1))).normalized()
    head = o['live_head'][1].inverted() @ o['chair'][1].inverted()
    for i, d in enumerate(tufts):
        k = i * 2.4
        blown, limp = c['blown'], c['limp']
        target = (d * .36 + away).normalized()
        q = arc(d, target, min(1.12, blown * .92)) if blown else still
        if limp:
            flat = V((d.x, d.y, 0))
            if flat.length < .35: flat = V((sin(k), -abs(cos(k)) * .4 + .3, 0))
            down = (head @ (flat.normalized() * .30 + V((0, 0, -1)))).normalized()
            q = q.slerp(arc(d, down, 1), min(1, limp))
        axis, angle = q.to_axis_angle()
        if angle > pi: axis, angle = -axis, tau - angle
        side = d.cross(V((0, 0, 1)))
        side = side.normalized() if side.length > .2 else V((1, 0, 0))
        other = d.cross(side).normalized()
        for j, share in enumerate((.42, .33, .29) if not limp else (.42 - .10 * limp, .33 + .06 * limp, .29 + .06 * limp)):
            f = c['flutter'] * (2.2, 4.2, 7.0)[j]
            wave = f * sin((5 if i % 2 else 4) * w - 1.0 * j + k)
            cross = f * .7 * sin((6 if i % 3 else 3) * w - 1.2 * j + 1.7 * k)
            s = c['shiver'] * (.7, 1.4, 2.4)[j]
            wave += s * sin(frame * 2.4 + k + j)
            cross += s * sin(frame * 2.9 + 1.3 * k - j)
            extra = Quaternion(side, wave * pi / 180) @ Quaternion(other, cross * pi / 180)
            put('hair_%d_%d' % (i, j + 1), q=Quaternion(axis, angle * share * max(1, limp)) @ extra, size=c['big'] if j == 0 else 1.)
    return o
