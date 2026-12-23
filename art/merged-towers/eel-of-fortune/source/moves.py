"""How all three of them move. pose(clip, frame) gives every bone its shift, turn and size, or both ends for a sleeve. rig.py puts them on the skeleton.

Angles are in degrees in Blender's axes. The wheel turns clockwise as you see it from the road. Riptide: + X points down, + Z looks at the wheel. She stands half turned, because the barrel hides her eyes from straight ahead. Livewire: - Z looks at the wheel.
Keys: channel -> [(frame, value), ...], eased in between.
"""
from math import cos, pi, radians, sin

from mathutils import Euler, Matrix, Quaternion, Vector as V

LENGTH = {'EelOfFortune_Idle': 120, 'EelOfFortune_Spin': 180, 'EelOfFortune_KnockedOut': 60}      # last frame is this + 1
GRAB, LETGO = 10, 17                                # his hand is on the fin
STUCK, SLIP, SHOCK, OVER = 90, 112, 120, 140        # the arrow points at the toaster, slips off, everybody wet gets the shock, dark again
WHEEL = V((0, 0, 24.6))
TOASTER = 20                                        # degrees between the middle of the toaster and the middle of SHOCK

REST = dict(
    # the eel
    turn=0., nod=(0, 0, 0), jaw=0., look=(0, 0, 0), pupil=1., dizzy=0., lid=0., brow=0., brow_tilt=0., fins=0., hair=(0, 0, 0), hair_turn=(0, 0, 0), arrow=0., sign=0., zap=0.,
    # Riptide
    yaw=0., pitch=0., plumes=0., spread=0.,
    # Livewire
    head=(0, 0, 0), chat=0., eyes=(0, 0, 0), brows=0., lever=0., bow=0.,
    hand_L=(0, 0, 0), wrist_L=(0, 0, 0), hand_R=(0, 0, 0), wrist_R=(0, 0, 0))


def at_wheel(a, r=9.35, y=-2.0):
    return WHEEL + V((r * sin(radians(a)), y, r * cos(radians(a))))


def chatter(first, last, big, every=4):
    """He never stops talking."""
    out, k = [], 0
    for f in range(first, last, every):
        out.append((f, (0, big, big * .3, big * .8, 0, big * .6)[k % 6]))
        k += 1
    return out + [(last, 0)]


TABLE = {
    'EelOfFortune_Idle': dict(
        turn=[(1, 0), (31, 1.6), (61, 0), (91, -1.6), (121, 0)], arrow=[(1, 0), (31, -1.6), (61, 0), (91, 1.6), (121, 0)],
        look=[(1, (0, 0, 0)), (12, (0, 0, 20)), (38, (0, 0, 20)), (46, (12, 0, -18)), (84, (12, 0, -20)), (94, (0, 0, 0)), (121, (0, 0, 0))],
        nod=[(1, (0, 0, 0)), (24, (0, 0, 3)), (60, (2, 0, -3)), (90, (1, 0, -2)), (121, (0, 0, 0))],
        jaw=[(1, 0), (30, 3), (60, 0), (90, 4), (121, 0)], lid=[(1, 0), (60, 0), (63, 1), (66, 0), (104, 0), (107, 1), (110, 0), (121, 0)],
        brow=[(1, 0), (14, .12), (38, .12), (48, 0), (96, 0), (100, .22), (106, 0), (110, .22), (116, 0), (121, 0)], fins=[(1, 0), (16, 12), (31, 0), (46, 12), (61, 0), (76, 12), (91, 0), (106, 12), (121, 0)],
        hair_turn=[(1, (0, 0, 0)), (40, (0, 1.5, 0)), (80, (0, -1.5, 0)), (121, (0, 0, 0))],
        # he sighs, and looks at the audience he has to impress
        yaw=[(1, 30), (30, 22), (56, 22), (84, 37), (104, 37), (121, 30)], pitch=[(1, 9), (24, 2), (40, 14), (56, 13), (84, 7), (104, 9), (121, 9)], plumes=[(1, 0), (30, 4), (44, -7), (62, 2), (90, 4), (121, 0)], spread=[(1, 0), (40, -4), (80, 3), (121, 0)],
        head=[(1, (0, 0, 0)), (20, (0, 0, 14)), (44, (2, 0, 12)), (58, (-4, 0, -24)), (92, (-4, 0, -26)), (121, (0, 0, 0))], chat=chatter(1, 44, 4.5) + [(60, 0)] + chatter(64, 104, 4.5) + [(121, 0)],
        eyes=[(1, (0, 0, 0)), (18, (0, 0, 10)), (44, (0, 0, 8)), (54, (-8, 0, -14)), (92, (-8, 0, -14)), (121, (0, 0, 0))], brows=[(1, 0), (20, .12), (46, 0), (58, .16), (92, .12), (121, 0)],
        bow=[(1, 0), (121, 0)], hand_L=[(1, (0, 0, 0)), (22, (-.12, 0, .12)), (48, (.10, 0, -.08)), (80, (-.30, .05, .06)), (121, (0, 0, 0))],
        hand_R=[(1, (0, 0, 0)), (24, (.35, -.35, -.75)), (44, (.35, -.35, -.75)), (58, (-.25, .10, .75)), (92, (-.25, .10, .85)), (121, (0, 0, 0))], wrist_R=[(1, (0, 0, 0)), (24, (0, 20, 0)), (44, (0, 12, 0)), (58, (0, -14, 0)), (75, (0, 6, 0)), (92, (0, -12, 0)), (121, (0, 0, 0))]),
    'EelOfFortune_Spin': dict(
        nod=[(1, (0, 0, 0)), (8, (4, 0, 6)), (12, (-5, 0, -8)), (30, (-3, 0, 4)), (50, (-2, 0, -4)), (70, (-2, 0, 4)), (90, (0, 0, 0)), (100, (4, 0, 0)), (112, (4, 0, 0)), (118, (0, 0, 0)), (120, (-8, 0, 0)), (124, (-6, 4, 0)), (128, (-8, -4, 0)), (132, (-6, 4, 0)), (136, (-8, -4, 0)), (142, (6, 0, 0)), (160, (2, 0, 0)), (181, (0, 0, 0))],
        jaw=[(1, 0), (8, 0), (14, 15), (26, 9), (38, 15), (50, 8), (62, 14), (76, 8), (90, 3), (112, 3), (117, 0), (120, 16), (138, 16), (144, 4), (150, 9), (158, 2), (181, 0)],
        look=[(1, (0, 0, 0)), (6, (10, 0, 24)), (12, (10, 0, 24)), (88, (0, 0, 0)), (96, (26, 0, 0)), (112, (26, 0, 0)), (117, (0, 0, 0)), (140, (0, 0, 0)), (150, (0, 0, -16)), (164, (0, 0, 12)), (181, (0, 0, 0))],
        pupil=[(1, 1), (112, 1), (116, .7), (119, .7), (120, .45), (140, .5), (160, 1), (181, 1)], dizzy=[(1, 0), (15, 0), (16, 1), (88, 1), (89, 0), (181, 0)],
        lid=[(1, 0), (8, -.5), (14, -.5), (30, .25), (80, .35), (92, -.4), (112, -.5), (120, -1), (140, -1), (146, .8), (156, .5), (170, 0), (181, 0)],
        brow=[(1, 0), (8, .3), (14, .35), (30, .1), (88, .1), (96, .4), (112, .45), (120, .75), (140, .7), (148, 0), (181, 0)], brow_tilt=[(1, 0), (12, -14), (30, -8), (88, -8), (96, -16), (114, -16), (120, 0), (140, 0), (148, -10), (181, 0)],
        fins=[(1, 0), (10, 0)] + [(f, 26 if k % 2 else -22) for k, f in enumerate(range(14, 88, 5))] + [(92, 0), (118, 0), (120, -34), (140, -34), (150, 10), (181, 0)],
        hair=[(1, (0, 0, 0)), (12, (0, 0, 0)), (18, (0, .1, .30)), (30, (0, .05, .16)), (44, (0, .1, .34)), (58, (0, 0, .14)), (72, (0, .1, .28)), (90, (0, 0, 0)), (119, (0, 0, 0)), (122, (0, 0, 1.25)), (138, (0, 0, 1.0)), (144, (.25, 0, .05)), (158, (.25, 0, .05)), (166, (0, 0, .15)), (172, (0, 0, 0)), (181, (0, 0, 0))],
        hair_turn=[(1, (0, 0, 0)), (12, (0, 0, 0)), (18, (-8, -12, 0)), (30, (-5, -7, 0)), (44, (-9, -13, 0)), (58, (-4, -6, 0)), (72, (-6, -9, 0)), (92, (0, -3, 0)), (119, (0, -3, 0)), (124, (0, 8, 14)), (130, (0, -8, -14)), (136, (0, 8, 14)), (144, (6, 15, 0)), (158, (6, 15, 0)), (166, (-3, -4, 0)), (172, (0, 0, 0)), (181, (0, 0, 0))],
        sign=[(1, 0), (114, 0), (119, 180), (162, 180), (170, 360), (181, 360)],
        # Riptide makes the audience wet, from one side to the other
        yaw=[(1, 30), (18, -16), (26, -16), (72, 40), (80, 36), (92, 24), (112, 24), (120, 40), (142, 40), (160, 34), (181, 30)], pitch=[(1, 9), (12, 3), (20, -9), (23, -5), (26, -9), (50, -4), (72, -9), (82, 4), (94, -8), (112, -10), (118, 4), (122, 11), (142, 11), (158, 7), (181, 9)],
        plumes=[(1, 0), (12, 2), (22, -14), (40, -8), (60, -11), (76, 6), (94, 0), (118, 0), (121, 20), (140, 16), (150, -8), (164, 4), (181, 0)], spread=[(1, 0), (22, 5), (76, 0), (118, 0), (121, 14), (125, 8), (129, 14), (133, 8), (137, 14), (148, -3), (181, 0)],
        # Livewire winds up, pulls, and is the only one who already knows
        head=[(1, (0, 0, 0)), (8, (-10, 0, -16)), (17, (6, 0, -34)), (30, (0, 0, -20)), (46, (0, 0, 14)), (66, (0, 0, 8)), (86, (-8, 0, -30)), (112, (-9, 0, -34)), (119, (-4, 0, -8)), (122, (-9, 0, 6)), (140, (-7, 0, 0)), (156, (2, 0, 10)), (181, (0, 0, 0))],
        chat=[(1, 0), (8, 5), (14, 0), (17, 5), (22, 0)] + chatter(26, 84, 5) + [(90, 0), (110, 0), (117, 5), (142, 5)] + chatter(146, 172, 4.5) + [(181, 0)],
        eyes=[(1, (0, 0, 0)), (8, (-10, 0, -14)), (30, (-8, 0, -12)), (46, (0, 0, 8)), (80, (0, 0, 0)), (90, (-14, 0, -12)), (112, (-14, 0, -12)), (119, (0, 0, 0)), (181, (0, 0, 0))],
        brows=[(1, 0), (8, .2), (17, .05), (46, .14), (88, 0), (96, .24), (112, .28), (120, .34), (142, .3), (160, .08), (181, 0)], lever=[(1, 0), (112, 0), (119, 20), (150, 20), (164, 0), (181, 0)], bow=[(1, 0), (118, 0), (150, 1080), (181, 1080)],
        hand_L=[(1, (0, 0, 0)), (8, (.2, 0, -.3)), (17, (-.2, .1, .1)), (46, (-.05, 0, .1)), (90, (.25, 0, -.35)), (112, (.25, 0, -.4)), (120, (1.5, 1.1, 3.1)), (142, (1.4, 1.1, 2.9)), (158, (0, 0, 0)), (181, (0, 0, 0))], wrist_L=[(1, (0, 0, 0)), (112, (0, 0, 0)), (120, (-20, 26, 0)), (142, (-20, 22, 0)), (158, (0, 0, 0)), (181, (0, 0, 0))],
        hand_R=None, wrist_R=[(1, (0, 0, 0)), (8, (0, 62, 0)), (GRAB, (30, 66, 0)), (LETGO, (30, -10, 0)), (30, (0, 0, 0)), (90, (0, -8, 0)), (112, (0, -8, 0)), (120, (0, 18, 0)), (142, (0, 16, 0)), (160, (0, 0, 0)), (181, (0, 0, 0))]),
    'EelOfFortune_KnockedOut': dict(
        turn=[(1, 0), (6, -4), (30, 30), (44, 24), (54, 27), (61, 26)], nod=[(1, (0, 0, 0)), (6, (-7, 0, 0)), (26, (7, 0, 0)), (61, (6, 0, 0))], jaw=[(1, 0), (6, 10), (26, 15), (61, 13)],
        look=[(1, (0, 0, 0)), (6, (-10, 0, 0)), (26, (24, 0, 0)), (61, (24, 0, 0))], lid=[(1, 0), (6, -1), (20, .6), (34, 1), (61, 1)], brow=[(1, 0), (6, .5), (26, -.1), (61, -.1)], brow_tilt=[(1, 0), (26, -18), (61, -18)],
        fins=[(1, 0), (6, 30), (26, -30), (61, -28)], hair=[(1, (0, 0, 0)), (6, (0, 0, .5)), (22, (.45, -.10, -.05)), (61, (.5, -.12, -.08))], hair_turn=[(1, (0, 0, 0)), (6, (0, 0, 0)), (22, (6, 24, 0)), (61, (6, 26, 0))],
        yaw=[(1, 30), (6, 26), (28, 34), (61, 34)], pitch=[(1, 9), (6, -10), (22, 26), (30, 20), (38, 25), (61, 24)], plumes=[(1, 0), (6, -14), (22, 34), (32, 24), (61, 28)], spread=[(1, 0), (6, 10), (26, 16), (61, 16)],
        head=[(1, (0, 0, 0)), (6, (-9, 0, 0)), (24, (10, 6, -12)), (32, (7, 5, -12)), (61, (8, 6, -12))], chat=[(1, 0), (6, 5), (24, 4), (61, 4)], eyes=[(1, (0, 0, 0)), (24, (22, 0, 10)), (61, (24, 0, 10))], brows=[(1, 0), (6, .3), (24, -.12), (61, -.12)],
        bow=[(1, 0), (6, 0), (30, 40), (40, 32), (61, 36)], lever=[(1, 0), (20, -20), (61, -20)], hand_L=[(1, (0, 0, 0)), (6, (.3, 0, .4)), (24, (.5, .55, -4.2)), (30, (.5, .65, -3.9)), (61, (.5, .65, -4.0))], wrist_L=[(1, (0, 0, 0)), (24, (70, 0, 40)), (61, (75, 0, 40))],
        hand_R=[(1, (0, 0, 0)), (6, (0, 0, .5)), (26, (.35, .15, -7.0)), (33, (.45, .15, -6.6)), (61, (.4, .15, -6.8))], wrist_R=[(1, (0, 0, 0)), (24, (0, -140, 0)), (61, (0, -142, 0))]),
}


def turn(x=0, y=0, z=0):
    return Euler([radians(a) for a in (x, y, z)]).to_quaternion()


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


def spin(f):
    """Two turns. It crawls up to the toaster, stays there for one long moment, and drops onto SHOCK."""
    stop = 720 - TOASTER
    if f <= 6: return -5 * ease(f / 6)
    if f <= GRAB: return -5
    if f <= LETGO: return -5 + 39 * ((f - GRAB) / (LETGO - GRAB)) ** 1.6
    if f <= STUCK: return 34 + (stop - 4 - 34) * (1 - (1 - (f - LETGO) / (STUCK - LETGO)) ** 2.1)
    if f <= SLIP: return stop - 4 + 8 * ease((f - STUCK) / (SLIP - STUCK))
    if f <= SLIP + 5: return stop + 4 + (TOASTER + 1) * ((f - SLIP) / 5) ** 1.5
    return 720 + 5 * cos((f - SLIP - 5) * .75) * max(0, 1 - (f - SLIP - 5) / 14)


def arrow(f, angle):
    """Bends with every peg. On the toaster it holds the whole wheel."""
    if f < GRAB or f > SLIP + 4: return 0
    if f >= STUCK: return -1 - 4 * ease((f - STUCK) / (SLIP - STUCK))
    return -6 * abs(sin(radians(angle * 12.4))) if f < STUCK - 4 else -1


def bow(f):
    """The arrow lies down when the head comes past, and jumps up again. It would never hit a colleague."""
    away = abs((spin(f) % 360) - 180)
    return 104 * ease((56 - away) / 34)


def hair_angle(f):
    """How far the hair goes round with the wheel. It doesn't: it waits at the top, and the head gets it back on every turn."""
    if f <= GRAB: return spin(f)
    if f <= LETGO: return -5 * (1 - ease((f - GRAB) / (LETGO - GRAB)))
    return 0 if f <= SLIP + 5 else spin(f) - 720


def host_hand(f, home):
    """His right hand: takes the fin, pulls it round and lets go."""
    near = lambda a: at_wheel(a)
    path = [(1, home), (8, near(136) + V((.3, -.5, .3))), (GRAB, near(133))]
    if f <= GRAB: pass
    elif f <= LETGO: return near(133 + spin(f) + 5) + V((0, -1.2 * ((f - GRAB) / (LETGO - GRAB)) ** 2, 0))      # in front of the arrow
    path += [(LETGO, near(172) + V((0, -1.2, 0))), (19, near(158) + V((.3, -1.0, -1.5))), (23, home + V((1.2, -.4, -2.3))), (34, home + V((.9, -.2, -1.9))), (46, home + V((1.2, -.3, -2.3))), (54, home + V((1.2, -.3, -2.3))), (66, home + V((.2, -.2, -.6))), (92, home + V((-.3, 0, .9))), (112, home + V((-.3, 0, 1.0))), (120, home + V((-.55, .1, 1.9))), (142, home + V((-.5, .1, 1.7))), (160, home), (181, home)]
    for (a, p), (b, q) in zip(path, path[1:]):
        if f <= b: return p.lerp(q, ease((f - a) / (b - a)))
    return home


def elbow(s, h, l1, l2, pole):
    d = h - s
    k = max(1, d.length / ((l1 + l2) * .985))                    # rubber arms: they get longer when he can't reach
    l1, l2 = l1 * k, l2 * k
    L = d.length
    w = d.normalized()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    q = pole - s
    q = (q - w * q.dot(w)).normalized()
    return s + w * a + q * max(0, l1 * l1 - a * a) ** .5


def pose(clip, frame, arms):
    """bone -> (shift in metres, turn, size), or (start, end) for a sleeve. arms: shoulders, hands and lengths from tower.py."""
    c = {k: value(clip, k, frame) for k in REST}
    o = {}
    f = frame

    def put(bone, shift=(0, 0, 0), q=None, size=1.):
        o[bone] = V(shift), q or Quaternion(), V(size) if isinstance(size, tuple) else V((size,) * 3)
    angle = spin(f) if clip.endswith('Spin') else c['turn']
    put('wheel', q=turn(0, angle, 0))
    put('arrow', q=turn(bow(f)) @ turn(0, arrow(f, angle), 0) if clip.endswith('Spin') else turn(0, c['arrow'], 0))
    put('applause', q=turn(0, 0, c['sign']))
    on = clip.endswith('Spin') and SHOCK <= f < OVER
    beat = int(f - SHOCK) // 2
    put('zap', q=turn(0, (0, 108, 36, 252, 180)[beat % 5] if on else 0, 0), size=(1.0, .86, 1.08, .93, 1.12)[beat % 5] if on else .001)
    put('zap_down', q=turn(0, 0, (0, 8, -7, 14, -13)[beat % 5] if on else 0), size=1 if on else .001)     # these always go down to the road

    put('eel_head', q=turn(*c['nod']))
    put('eel_jaw', q=turn(c['jaw']))
    whirl = c['dizzy'] > .5
    for s, side in (('L', -1), ('R', 1)):
        put('eel_pupil_' + s, q=turn(*c['look']), size=.001 if whirl else (c['pupil'], 1, c['pupil']))
        put('eel_dizzy_' + s, q=turn(0, side * 24 * f, 0), size=1 if whirl else .001)
        put('eel_lid_' + s, q=turn((62 if c['lid'] > 0 else 34) * c['lid']))
        put('eel_brow_' + s, (0, 0, c['brow']), turn(0, -side * c['brow_tilt'], 0))
        put('eel_fin_' + s, q=turn(0, 0, side * c['fins']))
    if clip.endswith('Spin'):                                       # undo the turn of the wheel, and add the bit the hair does follow
        at = lambda p, q: Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p)
        head, hair = arms['HEAD'], arms['HAIR']
        nod = at(head, o['eel_head'][1])
        back = (at(WHEEL, turn(0, angle, 0)) @ nod).inverted() @ at(WHEEL, turn(0, hair_angle(f), 0)) @ (nod if f <= GRAB or f > SLIP + 5 else Matrix())
        m = Matrix.Translation(-hair) @ back @ Matrix.Translation(hair) @ Matrix.Translation(c['hair']) @ turn(*c['hair_turn']).to_matrix().to_4x4()
        o['eel_toupee'] = m.to_translation(), m.to_quaternion(), V((1, 1, 1))
    else: put('eel_toupee', c['hair'], turn(*c['hair_turn']))

    put('riptide_turn', q=turn(0, 0, c['yaw']))
    put('riptide_gun', q=turn(c['pitch']))
    for s, side in (('L', -1), ('M', 0), ('R', 1)): put('riptide_plumes_' + s, q=turn(c['plumes'], side * c['spread'], 0))

    buzz = 2.2 * sin(f * 2.6) if on else 0
    put('livewire_head', q=turn(c['head'][0], c['head'][1] + buzz, c['head'][2]))
    put('livewire_jaw', q=turn(c['chat']))
    for s in 'LR':
        put('livewire_eye_' + s, q=turn(*c['eyes']))
        put('livewire_brow_' + s, (0, 0, c['brows']))
    put('livewire_lever', q=turn(c['lever']))
    put('livewire_bow', q=turn(0, c['bow'], 0))
    for s in 'LR':
        home = arms['HAND'][s]
        h = host_hand(f, home) if s == 'R' and clip.endswith('Spin') else home + V(c['hand_' + s])
        a = arms['SHOULDER'][s]
        e = elbow(a, h, arms['UPPER'], arms['LOWER'], arms['POLE'][s])
        o['livewire_arm_' + s] = a, e
        o['livewire_fore_' + s] = e, h
        rest = (home - arms['ELBOW'][s]).rotation_difference(h - e)
        put('livewire_hand_' + s, h - home, turn(*c['wrist_' + s]) @ Quaternion().slerp(rest, .35 if s == 'R' else .5))
    return o
