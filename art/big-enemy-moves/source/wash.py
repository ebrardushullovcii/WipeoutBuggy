"""The Car Wash: Scrubbed for all ten. The enemies face the tank and slide backwards in front of the brush, like the surfers.
The bosses are too heavy for the brush. They stay where they are and have a wash."""
from rigs import *
from globe import feet_down, lift
from guilty import ORDER as KIDS, hold, kid, wear

SCRUBBED, WASH = 32, 64

# SurferFoam: the bone it hangs on, where its origin goes in the rest pose (from the bone) and its scale. The captain and the king wear none
FOAM = {'tower-breaker': ('head', (0, -.22, -.14), 1.55), 'crowd-carrier': ('head', (0, -.10, .16), 1.15), 'car-hunter': ('beak', (0, .03, -.05), .85), 'kite-surfer': ('head', (0, 0, 0), 1.0), 'small-surfer': ('head', (0, .03, .0), .80),
        'board-giant': ('head', (0, -.7, -.1), 6.0), 'surf-van': ('chassis', (0, -1.0, 4.9), 4.4), 'shark-rider': ('head', (0, -2.0, 2.25), 2.8)}


def foam(r):
    bone, off, k = FOAM[r.who]
    return bone, shift(r.J[bone] + V(off)) @ Matrix.Scale(k, 4)


def scrubbed(r, t):
    """No use fighting it."""
    w = tau * (t % SCRUBBED) / SCRUBBED
    rub, shake, wiggle = sin(w * 4), sin(w * 8), sin(w * 2)
    if r.who == 'tower-breaker':                                     # on the seat of his trousers. The hair needs both hands
        p = {'pelvis': (-24 + 2 * shake, 4 * wiggle, 6 * sin(w), .04 * wiggle, 0, 0), 'spine': (6, -3 * wiggle, 0), 'chest': (10 + 2 * shake, -4 * wiggle, 6 * rub), 'neck': (4, 0, 4 * rub), 'head': (6 + 4 * rub, 8 * wiggle, 8 * rub)}
        for d, n in ((1, '.L'), (-1, '.R')):
            p['clavicle' + n] = (0, -d * 22, 0); p['upperarm' + n] = Aim((d * .74, -.42, .62 + .10 * d * rub)); p['forearm' + n] = Aim((-d * .62, -.10 + .34 * d * rub, .74))
            p['thigh' + n] = Aim((d * .42, -.88, .10 + .10 * d * shake)); p['calf' + n] = Aim((d * .10, -.92, -.10 + .26 * d * shake)); p['foot' + n] = (-62 + 10 * d * shake, 0, d * 16)
        b = r.solve(p)
        r.put(b)
        return lift(r, b, .02 * abs(shake) - r.low())
    if r.who == 'crowd-carrier':                                     # arms up like on a slide. In the coat everybody washes himself
        p = {'hem': (-8 + 2 * shake, 3 * wiggle, 0, .04 * wiggle, 0, .04 + .03 * abs(shake)), 'base': (0, 2 * sin(w), 0), 'mid': (4, -3 * wiggle, 4 * sin(w)), 'top': (6, 4 * sin(w * 2 - .7), 4 * sin(w)), 'head': (6, 8 * wiggle, 10 * sin(w)),
             'feet_A': (3 * shake, 0, 0, 0, -.26, 0), 'feet_B': (-3 * shake, 0, 0, 0, -.20, 0),
             'arm.L': Aim((.72, -.10 + .1 * rub, .70 + .1 * wiggle)), 'cuff.L': Aim((.42 + .3 * rub, -.20, .88)), 'arm.R': Aim((-.72, -.10 - .1 * rub, .70 - .1 * wiggle)), 'cuff.R': Aim((-.42 + .3 * rub, -.20, .88)), 'hands': (0, 0, 24 * rub), 'kid_cuff': (0, 0, 24 * shake)}
        for i, n in enumerate(KIDS): p[n] = kid(n, -.05 - .13 * abs(sin(w * 2 + i * 1.9)), 12 * sin(w * 4 + i), 30 * sin(w * 2 + i * 2.3))
        return feet_down(r, wear(r, p), ['feet_A', 'feet_B'], .02)
    if r.who == 'car-hunter':                                        # a duck in a bath, and the knight does its back
        p = {'body': (-14 + 2 * shake, 8 * wiggle, 6 * sin(w)), 'tail': (-20, 0, 40 * shake), 'neck_1': (-46 + 5 * rub, 8 * wiggle, 10 * sin(w)), 'neck_2': (-4 + 10 * sin(w * 4 - .8), 0, 14 * sin(w - .5)), 'beak': (52 - 8 * rub, 16 * rub, 10 * rub), 'jaw': (8 + 6 * shake, 0, 0),
             'rider': (16, 4 * wiggle, 40), 'rider_head': (10, 6 * rub, 14), 'arm_rein': (-24, 0, 0), 'arm_lance': (10 + 16 * rub, 0, 0),
             'noodle_1': Aim((.30, .42 + .30 * rub, -.62)), 'noodle_2': Aim((.62, .50 + .20 * sin(w * 4 - .6), -.42)), 'noodle_3': Aim((.70, .30, .36 + .3 * sin(w * 4 - 1.2)))}
        for d, n in ((1, '.L'), (-1, '.R')):                         # splash, splash
            f = sin(w * 4 + (0 if d > 0 else pi))
            p['wing_1' + n] = Aim((d * .90, -.10, .10 + .42 * f)); p['wing_2' + n] = Aim((d * .85, -.35, -.10 + .60 * sin(w * 4 + (0 if d > 0 else pi) - .7)))
            p['thigh' + n] = (-78, 0, d * -8); p['shin' + n] = (-8 + 12 * f, 0, 0); p['foot' + n] = (-20 + 26 * f, 0, d * 8)
        b = r.solve(p)
        r.put(b)
        return lift(r, b, .02 * abs(shake) - r.low(['body', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'foot.L', 'foot.R', 'tail']))
    if r.who == 'kite-surfer':                                       # he washes his hair, the manta shakes itself like a wet dog
        p = {'hips': (-24 + 2 * shake, 3 * wiggle, 6 * sin(w), .03 * wiggle, .10, 0), 'chest': (6 + 2 * shake, -4 * wiggle, 6 * rub), 'head': (16 + 4 * rub, 9 * wiggle, 9 * rub), 'kite': (-16 + 5 * rub, 26 * sin(w * 4 - .5), 8 * wiggle, .10 * wiggle, .55, -.45 + .06 * shake),
             'tail_1': (-20, 0, 26 * sin(w * 4 - 1.2)), 'tail_2': (-14, 0, 36 * sin(w * 4 - 2)), 'board': (10 + 3 * shake, 0, 4 * wiggle, 0, -.12, -.03)}
        for d, n in ((1, '.L'), (-1, '.R')):
            p['fin_1' + n] = (0, d * 16 + 16 * sin(w * 4 - 1.0), 0); p['fin_2' + n] = (0, d * 22 + 26 * sin(w * 4 - 1.7), 0)
            p['arm_1' + n] = Aim((d * .84, -.12, .52 + .10 * d * rub)); p['arm_2' + n] = Aim((-d * .56, -.06 + .30 * d * rub, .78))
            p['thigh' + n] = Aim((d * .34, -.84, -.50 + .06 * d * shake)); p['shin' + n] = Aim((d * .06, -.42, -.90))
        return feet_down(r, r.solve(p), ['shin.L', 'shin.R', 'board'], .03 * abs(shake))
    # the small one lies on his back on the board, feet first
    p = {'body': (-52 + 3 * shake, 4 * wiggle, 0, .02 * wiggle, .10, -.10), 'head': (30 + 5 * rub, 10 * wiggle, 10 * rub), 'board': (3 * shake, 4 * wiggle, 180 + 5 * wiggle, 0, 0, 0)}
    for d, n in ((1, '.L'), (-1, '.R')):
        p['arm' + n] = Aim((d * .42, -.10 + .26 * d * rub, .90)); p['leg' + n] = Aim((d * .28, -.86, .20 + .34 * d * shake))
    b = r.solve(p)
    r.put(b)
    low = r.low(['board'])
    b['board'] = shift(r.B0['board'].to_3x3().transposed() @ V((0, 0, .03 * abs(shake) - low))) @ b['board']
    r.put(b)
    return b


# ---------------------------------------------------------------- the bosses
def washed(r, t):
    t %= WASH
    a = tau * t / WASH
    return {'board-giant': giant, 'surf-van': van, 'kite-captain': captain, 'shark-rider': shark, 'surfer-king': king}[r.who](r, a, t)


def giant(r, a, t):
    """At last something to scratch his back with: the board."""
    saw, hip = sin(a * 4), sin(a * 4 + .5)
    lean = radians(38)
    axis = V((-sin(lean), 0, cos(lean)))
    c = V((0, 2.75, 7.5)) + axis * .62 * saw                        # the middle of the board, behind his back
    up, down = c + axis * 2.9 + V((0, -.25, 0)), c - axis * 2.9 + V((0, -.25, 0))
    p = {'pelvis': (4, 6 * hip, 6 * hip, .34 * hip, 0, -.22 - .08 * abs(hip)), 'spine': (-2, -4 * hip, -4 * hip), 'chest': (-4, -5 * hip, -5 * hip), 'neck': (-6, 4 * hip, 0), 'head': (-16 + 3 * sin(a * 8), 6 * hip, 5 * hip), 'jaw': (12 + 5 * saw, 0, 0),
         'board': (0, -38, 180, *(c - r.J['board'])), 'board_top': (0, 0, 0), 'gull': (0, -8 * hip, 0, 0, 0, .06 * abs(saw)), 'gullwing_L': (0, -26 * (1 + saw), 0), 'gullwing_R': (0, 26 * (1 + saw), 0),
         'ik': [('upperarm_R', 'forearm_R', 'hand_R', up, (-1, .5, .6), (-150, 0, 20)), ('upperarm_L', 'forearm_L', 'hand_L', down, (1, .8, -.3), (20, 0, -30)),
                ('thigh_L', 'calf_L', 'foot_L', (1.9, 0, .90), (.5, -1, .1), (0, 0, 12)), ('thigh_R', 'calf_R', 'foot_R', (-1.9, 0, .90), (-.5, -1, .1), (0, 0, -12))]}
    return r.solve(p)


def van(r, a, t):
    """First the springs, then it shakes itself dry like a dog."""
    dry = hold(t, 30, 36, 54, 62)
    b, s = sin(a * 4) * (1 - dry), sin(a * 8) * dry
    q = sin(a * 8 - .8) * dry
    p = {'chassis': (3 * sin(a * 4) * (1 - dry), 4.5 * s, 6 * q, .10 * q, 0, .16 * abs(b) - .10 * (1 - dry) + .10 * dry), 'ram': (0, 2.0 * s, 0, 0, 0, .05), 'shaka': (0, 16 * q, 26 * s + 14 * sin(a)), 'thumb': (0, 20 * q, 0), 'pinky': (0, -20 * q, 0), 'sign': (0, 4 * q, 0),
         'brow_L': (0, 10 + 6 * s, 0, 0, 0, .16 + .06 * b), 'brow_R': (0, -10 + 6 * s, 0, 0, 0, .16 + .06 * b), 'steer_FL': (0, 0, 6 * s), 'steer_FR': (0, 0, 6 * s), 'stack_L': (0, 6 * q, 0), 'stack_R': (0, 6 * q, 0)}
    for i, n in enumerate(('board_A', 'board_B', 'board_C')): p[n] = (0, 4 * q, 3 * s, 0, 0, .10 * abs(b) + .14 * abs(q))
    return r.solve(p)


def captain(r, a, t):
    """Not the hair! His manta becomes an umbrella."""
    f, j = a * 4, sin(a * 12)
    p = {'hips': (4, 2 * sin(a * 2), 0, .03 * j, 0, -.16), 'chest': (12, 0, 5 * sin(a * 2)), 'head': (10, 4 * j * .4, 20 * sin(a * 2)), 'wig': (0, 0, 0), 'quiff': (4 * j, 0, 0), 'comb': (1.5 * j, 0, 3 * sin(a)),
         'ik': [('arm_L', 'fore_L', 'hand_L', V((1.02, -.75, 4.60)) + V((0, 0, .04 * j)), (1, -.2, -.2), (-10, -30, -30)), ('arm_R', 'fore_R', 'hand_R', V((-1.02, -.75, 4.60)) + V((0, 0, -.04 * j)), (-1, -.2, -.2), (-60, 30, 30))],
         'thigh_L': (-10, 0, 0), 'thigh_R': (-10, 0, 0), 'shin_L': (20, 0, 0), 'shin_R': (20, 0, 0),
         'kite': (3 * sin(f), 3 * sin(a * 2), 0, 0, -.35, -1.75 + .10 * sin(f)), 'peak': (0, 0, 0, 0, -.35, -.62)}
    for i in range(1, 5): p['tail%d' % i] = (-9 + 3 * sin(f - .5 * i), 0, 9 * sin(a - .5 * i))
    for d, n in ((1, 'L'), (-1, 'R')):
        for i, g, h in ((1, 18, 4), (2, 26, 6), (3, 30, 9)): p['fin%d_%s' % (i, n)] = (0, d * (g + h * sin(f - .5 * i)), 0)
    return r.solve(p)


def shark(r, a, t):
    """Yes, there. Behind the ear. One fin starts to run all by itself."""
    b, k, rub = sin(a), sin(a * 8), sin(a * 6)
    p = {'body': (-2, 13 + 3 * b, 3 * b, 0, 0, .55 + .06 * sin(a * 2)), 'neck': (-3, 5 + 2 * b, -5), 'head': (-10 + 2 * sin(a * 2), 9 + 3 * rub, -9 + 3 * b), 'jaw': (10 + 3 * sin(a * 2), 0, 0), 'tail1': (0, 0, 8 * sin(a * 2)), 'tail2': (0, 0, 13 * sin(a * 2 - .6)), 'tail3': (0, 0, 16 * sin(a * 2 - 1.2)), 'ponytail': (0, 0, 20 * sin(a * 2 - 1.9)),
         'mane1': (4 * rub, 0, 0), 'mane2': (-4 * rub, 0, 0), 'ear_L': (0, 14 * rub, 0), 'ear_R': (-20, 0, 0), 'brow_L': (0, 6, 0, 0, 0, .14), 'brow_R': (0, -6, 0, 0, 0, .14),
         'pect_L': (16 * k, -30 + 18 * k, 0), 'sock_L': (0, 16 * sin(a * 8 - .9), 0), 'pect_R': (0, -4, 0), 'sock_R': (0, 0, 0),
         'r_hips': (12, -8, 0), 'r_chest': (24, -4 + 3 * rub, 4 * rub), 'r_head': (-14, 6 * b, 6), 'r_hat': (0, 0, 0, 0, 0, .03 * abs(rub)),
         'r_arm_L': Aim((.30 + .22 * rub, -.86, -.16)), 'r_fore_L': Aim((-.02 + .30 * rub, -.86, -.42)), 'r_arm_R': Aim((-.30 + .22 * rub, -.86, -.16)), 'r_fore_R': Aim((.02 + .30 * rub, -.86, -.42))}
    return r.solve(p)


def king(r, a, t):
    """Everybody sings in the shower. The sceptre is his microphone."""
    SLIDE, REACH = 2.85, 5.05 - 2.85                                 # he holds it right below the plunger
    k, s = sin(a * 2), sin(a)
    p = {'wave': (0, 1.5 * s, 0, 0, 0, .10 * k), 'crest': (2 * k, 0, 0), 'board': (0, 2 * s, 0), 'pelvis': (0, 4 * k, 12), 'spine': (-2, 2 * k, 10), 'chest': (-5, 2 * k, 14), 'neck': (0, 0, -14), 'head': (-9 + 3 * sin(a * 4), 5 * k, -20), 'jaw': (5 + 6 * sin(a * 4), 0, 0),
         'crown': (0, 4 * sin(a * 2 - .4), 0), 'wig.L': (0, 0, 6 * sin(a * 2 - .7)), 'wig.R': (0, 0, 6 * sin(a * 2 - .7)), 'cape_1': (4 + 3 * k, 0, 0), 'cape_2': (4 + 4 * sin(a * 2 - .8), 0, 0),
         'clavicle.L': (0, -10, 0), 'upperarm.L': Aim((.80, -.28, .10 + .28 * k)), 'forearm.L': Aim((.66, -.40, .50 + .30 * sin(a * 2 - .5)))}
    r.solve(p)
    mouth = r.at('head', (0, -2.75, 12.35))
    d = V((.22, .30, .93)).normalized()
    grip = V((0, 0, 1)).rotation_difference(d).to_matrix()
    f = mouth - d * REACH
    p['scepter'] = ('turn', grip)
    p['ik'] = [('upperarm.R', 'forearm.R', 'hand.R', f - grip @ (r.J['scepter'] - r.J['hand.R']), (-1, .3, -.6), grip)]
    r.solve(p)
    for d_, n in ((1, '.L'), (-1, '.R')): p['ik'].append(('thigh' + n, 'calf' + n, 'foot' + n, r.at('board', r.J['foot' + n]), (d_ * .3, -1, 0), None))
    b = r.solve(p)
    b['scepter'] = b['scepter'] @ shift(r.M['scepter'].to_3x3().normalized().transposed() @ (d * -SLIDE))
    return b


ENEMIES = {'Scrubbed': (SCRUBBED, scrubbed)}
BOSSES = {'Wash': (WASH, washed)}
