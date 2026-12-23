"""The Snow Globe: Shaken and Trapped for the five enemies, with the same lengths as the surfers' clips in ../../merged-towers/snow-globe.
Bosses don't fit into a globe. They each get a small one from the shop, and Souvenir shows what they do with it."""
from rigs import *
from carrying import body
from guilty import ORDER as KIDS, hold, kid, wear

SHAKEN, TRAPPED, SOUVENIR = 24, 60, 120
FLOOR, CENTRE, GLASS = .45, V((0, 0, 1.60)), 1.42                 # of SurferGlobe, at scale 1
SCALE = {'tower-breaker': 1.40, 'crowd-carrier': 1.75, 'car-hunter': 1.75, 'kite-surfer': 2.05, 'small-surfer': .60}
MIDDLE = {'tower-breaker': 1.40, 'crowd-carrier': 1.75, 'car-hunter': 1.45, 'kite-surfer': 1.75, 'small-surfer': .60}       # of the body, above the ground


def lift(r, basis, z, y=0.):
    """Moves everything that hangs on the root."""
    for n, p in r.PAR.items():
        if p == 'root': basis[n] = shift(r.B0[n].to_3x3().transposed() @ V((0, y, z))) @ basis[n]
    return basis


def gone(basis, *bones):
    """No room for a surfboard."""
    for n in bones: basis[n] = Matrix.Diagonal((.001, .001, .001, 1))
    return basis


def feet_down(r, basis, feet, z=0.):
    r.put(basis)
    return lift(r, basis, z - r.low(feet))


# ---------------------------------------------------------------- head over heels in the big globe. The root is the middle of the body
def shaken(r, t):
    a = tau * t / SHAKEN
    c, s = cos(a), sin(a)
    c2, s2 = cos(a - .8), sin(a - .8)
    if r.who == 'tower-breaker':
        p = {'pelvis': (-14 + 14 * s, 12 * c, 10 * s), 'spine': (10 * c, 6 * s, 0), 'chest': (10 * c, 8 * s, 6 * c), 'neck': (6 * s, 0, 8 * c), 'head': (-12 + 14 * s, 12 * c, 12 * s)}
        for d, n in ((1, '.L'), (-1, '.R')):
            p['upperarm' + n] = Aim((d * .90, -.45 * d * c, .35 + d * .40 * s), 'chest'); p['forearm' + n] = Aim((d * .55, -.60 * d * c2, .65 + d * .45 * s2), 'chest')
            p['thigh' + n] = Aim((d * .50, d * .60 * s - .15, -.75), 'pelvis'); p['calf' + n] = Aim((d * .25, .50 + d * .45 * s2, -.75), 'pelvis')
        b = r.solve(p)
    elif r.who == 'crowd-carrier': return body(r, shift((0, 0, -MIDDLE[r.who])), a, 1.5)
    elif r.who == 'car-hunter':
        p = {'body': (12 * s, 14 * c, 8 * s), 'tail': (20 * s2, 0, 24 * c), 'neck_1': (-52 + 14 * c, 16 * s, 26 * s), 'neck_2': (-20 + 20 * s2, 0, 34 * c2), 'beak': (20 + 20 * c2, 20 * s, 20 * s2), 'jaw': (18 + 8 * s, 0, 0),
             # the knight only still holds on with one hand
             'rider': (-24 + 12 * c, 14 * s, 16 * c, 0, .10, .34 + .10 * s), 'rider_head': (14 * s2, 16 * c, 0), 'rider_leg.L': (-50 + 30 * s, 20, 0), 'rider_leg.R': (-50 - 30 * s, -20, 0), 'arm_rein': (-40, 0, 20 * s),
             'arm_lance': (-60 + 30 * s, 0, 30 * c), 'noodle_1': (-30 + 20 * c, 0, 30 * s2), 'noodle_2': (-20 + 40 * c2, 0, 40 * s2), 'noodle_3': (-20 + 50 * s2, 0, 50 * c2)}
        for d, n in ((1, '.L'), (-1, '.R')):
            p['wing_1' + n] = (0, d * (-18 + 34 * s * d), 24 * c); p['wing_2' + n] = (0, d * (-14 + 40 * s2 * d), 0)
            p['thigh' + n] = (34 * s * d, d * 26, 0); p['shin' + n] = (24 + 34 * c * d, 0, 0); p['foot' + n] = (40 * s2 * d, 0, 0)
        b = r.solve(p)
    elif r.who == 'kite-surfer':
        p = {'hips': (-20 + 20 * s, 18 * c, 12 * s, .10 * c, 0, .10 * s), 'chest': (10 * c, 10 * s, 0), 'head': (-10 + 16 * s, 14 * c, 10 * s), 'board': (30 * s, 40 * c, 50 * s, 0, .1, .1 * c), 'kite': (14 * s2, 18 * c, 14 * s, .15 * s, .10 * c, -1.55 + .12 * c),
             'tail_1': (-34 + 20 * s, 0, 40 * c), 'tail_2': (-40 + 20 * c, 0, 50 * s), 'wedgie': (0, 0, 0)}
        for d, n in ((1, '.L'), (-1, '.R')):                         # the manta is folded up like an umbrella
            p['fin_1' + n] = (0, d * (54 + 12 * s), 0); p['fin_2' + n] = (0, d * (62 + 14 * c2), 0)
            p['arm_1' + n] = Aim((d * .8, -.5 * d * c, .5 + d * .45 * s), 'chest'); p['arm_2' + n] = Aim((d * .5, -.6 * d * c2, .6 + d * .5 * s2), 'chest')
            p['thigh' + n] = Aim((d * .4, d * .6 * s - .2, -.72), 'hips'); p['shin' + n] = Aim((d * .25, .5 + d * .45 * s2, -.72), 'hips')
        b = r.solve(p)
    else:
        p = {'body': (-16 + 18 * s, 16 * c, 14 * s), 'head': (-10 + 16 * s2, 14 * c, 12 * s)}
        for d, n in ((1, '.L'), (-1, '.R')):
            p['arm' + n] = Aim((d * .8, -.5 * d * c, .5 + d * .5 * s), 'body'); p['leg' + n] = Aim((d * .45, d * .7 * s, -.7), 'body')
        b = gone(r.solve(p), 'board')
    return lift(r, b, -MIDDLE[r.who])


# ---------------------------------------------------------------- a globe of their own. The root is on the ground, they already stand on its floor
def trapped(r, t):
    t %= TRAPPED
    k = SCALE[r.who]
    a = tau * t / TRAPPED
    look = key(t, (0, 0), (2, 0), (8, 1), (13, 1), (21, -1), (26, -1), (32, 0), (60, 0))
    knock = max(0, sin(tau * 5 * (t / TRAPPED - .10))) ** 3 * hold(t, 6, 9, 28, 32)
    hop = sum(max(0, 1 - ((t / TRAPPED - m) / .07) ** 2) for m in (.68, .85))
    duck = sum(max(0, 1 - ((t / TRAPPED - m) / .05) ** 2) for m in (.57, .765, .945))
    z = FLOOR * k
    if r.who == 'tower-breaker':                                     # two fists that break towers. The glass doesn't care
        hit = max(0, sin(tau * 5 * (t / TRAPPED - .10) - .9)) ** 2 * hold(t, 6, 9, 28, 32)
        p = {'pelvis': (6 + 6 * duck, 2 * sin(a), 0, .02 * sin(a), .22, -.02 - .10 * duck), 'spine': (4 + 4 * duck, 2 * sin(a), 0), 'chest': (4, 0, 6 * look), 'neck': (0, 0, 6 * look), 'head': (-8 - 5 * hop, 4 * sin(a), 24 * look),
             'ik': [('upperarm.L', 'forearm.L', 'hand.L', (.78, -.98, 1.72 + .10 * hop), (1, .2, -.3), None), ('upperarm.R', 'forearm.R', 'hand.R', (-.72, -.98 + .42 * knock, 1.75 + .10 * hop), (-1, .2, -.3), None),
                    ('thigh.L', 'calf.L', 'foot.L', (.40, .10, .17 + .16 * hop), (.35, -1, 0), (12 * hop, 0, 12)), ('thigh.R', 'calf.R', 'foot.R', (-.40, .10, .17 + .16 * hop), (-.35, -1, 0), (12 * hop, 0, -12))]}
        p['pelvis'] = p['pelvis'][:5] + (p['pelvis'][5] + .16 * hop,)
        return lift(r, r.solve(p), z)
    if r.who == 'crowd-carrier':                                     # everybody looks for the way out of another hole
        p = {'hem': (0, 0, 0, 0, .05, .14 * hop - .05 * duck), 'base': (2, 2 * sin(a), 0), 'mid': (3 + 3 * duck, -2 * sin(a), 4 * look), 'top': (4, 2 * sin(a), 6 * look), 'head': (2 - 6 * hop, 4 * sin(a), 34 * look),
             'feet_A': (0, 0, 6 * look, 0, 0, .14 * hop), 'feet_B': (0, 0, -6 * look, 0, 0, .14 * hop),
             'ik': [('arm.L', 'cuff.L', 'hands', (.86, -1.34, 2.55 + .1 * hop), (1, .2, -.2), None), ('arm.R', 'cuff.R', 'kid_cuff', (-.80, -1.36 + .30 * knock, 2.35 + .1 * hop), (-1, .2, -.2), None)]}
        for i, n in enumerate(KIDS): p[n] = kid(n, -.10 - .10 * sin(a * 2 + i * 1.9), 0, 34 * sin(a + i * 2.3))
        return lift(r, wear(r, p), z)
    if r.who == 'car-hunter':                                        # tap, tap, tap. A goose tries everything with its beak
        tap = max(0, sin(tau * 5 * (t / TRAPPED - .10))) ** 2 * hold(t, 6, 9, 28, 32)
        flap = hop
        p = {'body': (-6 - 4 * duck, 2 * sin(a), 0, 0, .25, -.05 - .05 * duck + .16 * hop), 'tail': (-14 + 8 * sin(a * 6), 0, 10 * look),
             'neck_1': (-62 + 10 * tap, 0, 9 * look), 'neck_2': (8 + 26 * tap, 0, 16 * look), 'beak': (58 - 16 * tap, 10 * look, 14 * look), 'jaw': (4 + 10 * hop, 0, 0),
             'rider': (-4, 2 * sin(a), -8 * look), 'rider_head': (-6 - 10 * hop, 0, -46 * look), 'arm_rein': (-20 * hop, 0, 0),
             'arm_lance': Aim((-.30, -.10, .95), 'rider'), 'noodle_1': Aim((-.10, -.15, 1), 'rider'), 'noodle_2': Aim((.55, -.20, .70 + .1 * sin(a * 2)), 'rider'), 'noodle_3': Aim((.75, .10, -.50 + .2 * sin(a * 2)), 'rider')}
        for d, n in ((1, '.L'), (-1, '.R')):
            p['wing_1' + n] = Aim((d * .60, .10, -.50 + 1.0 * flap), 'body'); p['wing_2' + n] = Aim((d * (-.05 + .5 * flap), .62, -.42 + .6 * flap), 'body')
        b = r.solve(p)
        p['ik'] = [('thigh' + n, 'shin' + n, 'foot' + n, (d * .36, .22, .10 + .16 * hop), (d * .1, -1, 0), (20 * hop, 0, d * 6)) for d, n in ((1, '.L'), (-1, '.R'))]
        return lift(r, r.solve(p), z)
    if r.who == 'kite-surfer':                                       # he stands under a wet umbrella with a face
        p = {'hips': (4 + 6 * duck, 2 * sin(a), 0, 0, .10, -.02 - .08 * duck + .14 * hop), 'chest': (6, 0, 8 * look), 'head': (-6 - 6 * hop, 4 * sin(a), 26 * look), 'kite': (10 + 4 * sin(a), 3 * sin(a), -12 * look, 0, .05, -1.40 + .10 * hop),
             'tail_1': (-66, 0, 16 * sin(a)), 'tail_2': (-62, 0, 20 * sin(a - .6)), 'board': (0, 0, 14 * sin(a), 0, .30, .14 * hop + .02),
             'arm_1.L': Aim((.50, -.70, .20), 'chest'), 'arm_2.L': Aim((.10, -.65, .75), 'chest'), 'arm_1.R': Aim((-.50, -.70 + .25 * knock, .20), 'chest'), 'arm_2.R': Aim((-.05, -.65 + .30 * knock, .78), 'chest'),
             'thigh.L': Aim((.30, -.10 - .45 * duck, -.95), 'hips'), 'shin.L': Aim((.05, .15 + .45 * duck, -1), 'hips'), 'thigh.R': Aim((-.30, -.10 - .45 * duck, -.95), 'hips'), 'shin.R': Aim((-.05, .15 + .45 * duck, -1), 'hips')}
        for d, n in ((1, '.L'), (-1, '.R')): p['fin_1' + n] = (0, d * (56 - 8 * hop), 0); p['fin_2' + n] = (0, d * (64 + 4 * sin(a * 2)), 0)
        return feet_down(r, r.solve(p), ['shin.L', 'shin.R', 'board'], z + .14 * hop)
    p = {'body': (4, 5 * sin(a), 0, 0, .03, 0), 'head': (-8 - 10 * hop, 6 * sin(a), 34 * look), 'leg.L': (0, 0, 0), 'leg.R': (0, 0, 0),
         'arm.L': Aim((.38, -.72, .45 + .3 * hop), 'body'), 'arm.R': Aim((-.38, -.72 + .5 * knock, .45 + .3 * hop), 'body')}
    return feet_down(r, gone(r.solve(p), 'board'), ['leg.L', 'leg.R'], z + .16 * hop)


# ---------------------------------------------------------------- the bosses and their souvenir
# bone, where the globe's own origin goes while the boss is in his rest pose, its turn and its scale
HOLDS = {'board-giant': ('hand_R', None, None, 1.45), 'surf-van': ('shaka', (-.05, 2.30, 7.75), (0, 0, 0), 1.62), 'kite-captain': ('head', (0, -.02, 2.72), (0, 0, 0), 1.18),
         'shark-rider': ('head', (0, -6.95, 4.02), (29, 0, 0), .95), 'surfer-king': ('hand.L', None, None, 1.0)}


def place(r):
    """The matrix of the globe in the boss's rest pose. It stays fixed to one bone."""
    bone, at, rot, k = HOLDS[r.who]
    if r.who == 'board-giant':                                       # over his fist, with the stand around the wrist
        way = r.J['fingers_R'] - r.J['hand_R']
        m = shift(r.J['hand_R'] - way.normalized() * .55) @ V((0, 0, 1)).rotation_difference(way).to_matrix().to_4x4()
    elif r.who == 'surfer-king':                                     # on the flat of his hand
        way = r.J['fingers.L'] - r.J['hand.L']
        up = V((-1, 0, 0)) - way.normalized() * V((-1, 0, 0)).dot(way.normalized())
        m = shift(r.J['hand.L'] + way * .55 + up.normalized() * .42) @ V((0, 0, 1)).rotation_difference(up).to_matrix().to_4x4()
    else: m = shift(at) @ turn(*rot).to_4x4()
    return bone, m @ Matrix.Scale(k, 4)


def souvenir(r, t):
    t %= SOUVENIR
    a = tau * t / SOUVENIR
    return {'board-giant': giant, 'surf-van': van, 'kite-captain': captain, 'shark-rider': shark, 'surfer-king': king}[r.who](r, a, t)


def giant(r, a, t):
    """It's stuck on his fist. Looks at it, shakes it, knocks on it."""
    shake = hold(t, 34, 40, 62, 68); j = sin(a * 14) * shake
    knock = max(0, sin(a * 10)) ** 3 * hold(t, 76, 82, 100, 108)
    look = 1 - .7 * shake
    p = {'pelvis': (0, 2 * sin(a), -6 + 3 * j, 0, 0, -.10 + .05 * j), 'spine': (4, 2 * sin(a), -4 + 2 * j), 'chest': (6 - 2 * shake, 2 * j, -6 + 5 * j), 'neck': (8 * look, 0, -4), 'head': (12 * look - 6 * shake, 6 * sin(a), -20 * look + 6 * j), 'jaw': (10 * shake + 4 * knock, 0, 0),
         'board': (-10, 6, 34, 6.0, 3.4, -.55), 'board_top': (0, 0, 0), 'gull': (0, 6 * j, 0, 0, 0, .25 * shake * abs(sin(a * 14))), 'gullwing_L': (0, -60 * shake * (1 + sin(a * 20)), 0), 'gullwing_R': (0, 60 * shake * (1 + sin(a * 20)), 0),
         'fingers_L': (-20, 0, 0),
         'ik': [('upperarm_R', 'forearm_R', 'hand_R', (-1.75 - .5 * j, -3.55, 6.6 + .9 * j), (-1, .4, -.5), (-118, 0, 18 + 16 * j)),
                ('upperarm_L', 'forearm_L', 'hand_L', V((2.2, -2.6, 5.6)).lerp(V((.75 - .5 * knock, -3.9, 8.9)), hold(t, 70, 80, 104, 114)), (1, .4, -.4), (-60, 0, -50)),
                ('thigh_L', 'calf_L', 'foot_L', (1.9, -.1, .90), (.5, -1, .1), (0, 0, 12)), ('thigh_R', 'calf_R', 'foot_R', (-1.9, .3, .90), (-.5, -1, .1), (0, 0, -12))]}
    return r.solve(p)


def van(r, a, t):
    """There's snow around its shaka now, and it's very proud of that. It dances on its springs."""
    b, c = sin(a * 4), abs(sin(a * 4))
    p = {'chassis': (1.5 * sin(a * 8), 4.5 * b, 0, .06 * b, 0, .20 * c - .06), 'ram': (0, 0, 0), 'shaka': (3 * sin(a * 8), 12 * sin(a * 4 - .5), 22 * sin(a * 2)), 'thumb': (0, 16 * sin(a * 8), 0), 'pinky': (0, -16 * sin(a * 8), 0), 'sign': (0, 2 * b, 0),
         'brow_L': (0, -9 - 4 * b, 0, 0, 0, .10), 'brow_R': (0, 9 - 4 * b, 0, 0, 0, .10), 'steer_FL': (0, 0, 14 * sin(a * 2)), 'steer_FR': (0, 0, 14 * sin(a * 2)), 'stack_L': (0, 3 * b, 0), 'stack_R': (0, 3 * b, 0)}
    for i, n in enumerate(('board_A', 'board_B', 'board_C')): p[n] = (0, 3 * sin(a * 4 + i), 2 * sin(a * 4 + i * 2), 0, 0, .10 * abs(sin(a * 4 + i)))
    q = r.solve(p)
    return q


def captain(r, a, t):
    """It never snows on the hair, only around it. He has waited for this all his life."""
    f = a * 4
    pose = hold(t, 46, 54, 74, 82)
    p = {'hips': (-4, 3 * sin(a), 8 * sin(a) + 10 * pose, .08 * sin(a), 0, .12 * sin(a * 2)), 'chest': (-6, 0, 6 * sin(a) + 8 * pose), 'head': (-6 - 4 * pose, 7 * sin(a * 2), 10 * sin(a) - 16 * pose), 'wig': (0, 0, 0), 'quiff': (5 * sin(f), 0, 0),
         'ik': [('arm_L', 'fore_L', 'hand_L', (1.40, -1.75, 4.05 + .06 * sin(f)), (1, .3, -.5), (-8, 0, -14)), ('arm_R', 'fore_R', 'hand_R', V((-1.25, .15, 2.35)).lerp(V((-1.7, -.9, 3.9)), pose), (-1, .5, 0), (0, 0, 0))],
         'thigh_L': (6 * sin(f), 0, 0), 'thigh_R': (-6 * sin(f), 0, 0), 'shin_L': (8 + 8 * sin(f - .8), 0, 0), 'shin_R': (8 - 8 * sin(f - .8), 0, 0), 'comb': (2 * sin(f), 0, 6 * sin(a)),
         'kite': (4 * sin(f), 4 * sin(a), 0, 0, 0, .15 * sin(f)), 'peak': (0, 0, 0, .08 * sin(a), 0, .13 * sin(a * 2))}
    for i in range(1, 5): p['tail%d' % i] = (-6 * sin(f - .5 * i), 0, 9 * sin(a - .5 * i))
    for d, n in ((1, 'L'), (-1, 'R')):
        for i, g in ((1, 10), (2, 14), (3, 16)): p['fin%d_%s' % (i, n)] = (0, d * g * sin(f - .5 * i), 0)
    return r.solve(p)


def shark(r, a, t):
    """A seal could do it. So can she. Joanie claps."""
    b = sin(a * 2)
    clap = abs(sin(a * 10)) * hold(t, 20, 30, 90, 100)
    up = hold(t, 20, 30, 90, 100)
    p = {'body': (-4, 3 * b, 4 * sin(a), .10 * b, 0, .10 * sin(a * 4)), 'neck': (-5, 2 * b, 5 * sin(a)), 'head': (-17 + 2 * sin(a * 4), 5 * sin(a * 2 - .5), 5 * sin(a - .5)), 'jaw': (3 + 3 * sin(a * 4), 0, 0), 'tail1': (0, 0, 9 * sin(a * 2 - .7)), 'tail2': (0, 0, 13 * sin(a * 2 - 1.3)), 'tail3': (0, 0, 15 * sin(a * 2 - 1.9)), 'ponytail': (0, 0, 18 * sin(a * 2 - 2.6)),
         'mane1': (3 * b, 0, 0), 'mane2': (-3 * b, 0, 0), 'ear_L': (8, 8 * b, 0), 'ear_R': (8, 8 * b, 0), 'brow_L': (0, -8, 0, 0, 0, .10), 'brow_R': (0, 8, 0, 0, 0, .10),
         'pect_L': (0, -26 - 14 * sin(a * 4), 0), 'pect_R': (0, 26 + 14 * sin(a * 4), 0), 'sock_L': (0, -16 * sin(a * 4 - .8), 0), 'sock_R': (0, 16 * sin(a * 4 - .8), 0),
         'r_hips': (0, 3 * b, 0, 0, 0, .12 * up * abs(sin(a * 10 + .6))), 'r_chest': (-6, 2 * b, 0), 'r_head': (-10, 6 * b, 0), 'r_hat': (0, 0, 0, 0, 0, .10 * up * abs(sin(a * 10)))}
    b_ = r.solve(p)
    if up > 0:
        q = {**p, 'r_arm_L': Aim((.72, -.60, .25)), 'r_fore_L': Aim((-.75 - .25 * clap, -.72, .45)), 'r_arm_R': Aim((-.72, -.60, .25)), 'r_fore_R': Aim((.75 + .25 * clap, -.72, .45))}
        b_ = r.mix(b_, r.solve(q), up)
    return b_


def king(r, a, t):
    """A crown, a sceptre, and now an orb. Finally complete."""
    shake = hold(t, 60, 65, 80, 86) * sin(a * 16)
    p = {'wave': (0, 1.5 * sin(a), 0, 0, 0, .15 * sin(a * 2)), 'crest': (2 * sin(a * 2), 0, 0), 'board': (0, 2 * sin(a - .4), 0), 'pelvis': (0, 2 * sin(a), 6, 0, 0, 0), 'spine': (-2, 1.5 * sin(a), 4), 'chest': (-4, 2 * sin(a), 5), 'neck': (2, 0, 4), 'head': (4, 7 * sin(a * 2), 12 + 3 * sin(a)),
         'crown': (0, 3 * sin(a * 2), 0), 'wig.L': (0, 0, 4 * sin(a * 2 - .7)), 'wig.R': (0, 0, 4 * sin(a * 2 - .7)), 'cape_1': (4 + 2 * sin(a * 2), 0, 0), 'cape_2': (4 + 3 * sin(a * 2 - .8), 0, 0), 'fingers.L': (0, 0, 0), 'thumb.L': (0, 0, 0)}
    way = r.J['fingers.L'] - r.J['hand.L']
    x = way.normalized(); up = V((-1, 0, 0)); up = (up - x * up.dot(x)).normalized()
    palm = Matrix((x, up, x.cross(up))).transposed()
    to_x = V((-.25, -1, .05)).normalized(); to_up = (V((0, 0, 1)) - to_x * to_x.z).normalized()
    flat = Matrix((to_x, to_up, to_x.cross(to_up))).transposed() @ palm.transposed()
    p['ik'] = [('upperarm.L', 'forearm.L', 'hand.L', (3.15, -2.6 + .10 * sin(a * 2), 11.3 + .25 * shake + .10 * sin(a)), (1, .4, -.6), turn(0, 8 * shake, 0) @ flat)]
    return r.solve(p)


ENEMIES = {'Shaken': (SHAKEN, lambda r, t: shaken(r, t % SHAKEN)), 'Trapped': (TRAPPED, trapped)}
BOSSES = {'Souvenir': (SOUVENIR, souvenir)}
