"""Caught by Speed Trap's flash, and guilty: the five enemies that don't have the crowd's skeleton.
Same names, lengths and timing as the surfers' two clips in ../../merged-towers/speed-trap, so the game can treat everybody the same."""
from rigs import *

CAUGHT, GUILTY = 20, 96


def hold(t, a, b, c, d): return smooth((t - a) / (b - a)) * (1 - smooth((t - c) / (d - c)))


def beats(t):
    """w runs around once. peek: is he still writing? away: looks away and whistles."""
    return tau * t / GUILTY, hold(t, 39, 45, 57, 63), hold(t, 67, 73, 87, 93)


def ground(r, basis, top, feet):
    """Puts the feet on the sand."""
    r.put(basis)
    b = r.B0[top].to_3x3()
    basis[top] = shift(b.transposed() @ V((0, 0, -r.low(feet)))) @ basis[top]
    return basis


# ---------------------------------------------------------------- the tower breaker: two fists that break towers, and nowhere to put them
def breaker_guilty(r, t):
    w, peek, away = beats(t)
    tap = max(0, sin(w * 6)) * (1 - .8 * peek) * (1 - away)          # the knuckles of both fists tap together
    x, y = .06 * sin(w * 3), .08 * cos(w * 3)                        # his toes draw circles
    sway = 3 * sin(w)
    a, f = {}, {}
    for d, n in ((1, '.L'), (-1, '.R')):
        g = .30 + .07 * (1 - tap)
        a[n] = ('upperarm' + n, 'forearm' + n, 'hand' + n, (d * g + .012 * sway, -.80 + .03 * d * sin(w * 6), 1.10 + .05 * peek + .02 * sin(w * 6 + d)), (d * 1, .1, -.45), None)
    legs = [('thigh.L', 'calf.L', 'foot.L', (.36, .06, .17), (.45, -1, 0), (0, 0, 14)),
            ('thigh.R', 'calf.R', 'foot.R', (-.40 - x, -.30 - y, .31), (-.35, -1, 0), (26, 0, 34))]
    p = {'pelvis': (4, sway * .5, -4, .05, .02, -.02), 'spine': (4 - 2 * peek, sway * .4, 0), 'chest': (4 - 4 * peek - 3 * away, 0, -4 * sin(w)),
         'neck': (5 - 7 * peek - 6 * away, 0, 0), 'head': (9 - 14 * peek - 20 * away, -9 + 7 * peek - 6 * away, -16 + 20 * peek + 44 * away),
         'clavicle.L': (0, -9 - 5 * peek, 0), 'clavicle.R': (0, 9 + 5 * peek, 0), 'ik': list(a.values()) + legs}
    return ground(r, r.solve(p), 'pelvis', ['foot.L'])


def breaker_frozen(r, t):
    b = sin(t * 2.1) * max(0, 1 - (t - 3) / 8)
    p = {'pelvis': (-14 + 2 * b, 0, 0, 0, .10, -.05), 'spine': (-5 + 3 * b, 0, 0), 'chest': (-8, 0, 5 * b), 'neck': (-4, 0, 0), 'head': (-10 + 5 * b, 0, 4 * b),
         'ik': [('upperarm.L', 'forearm.L', 'hand.L', (1.28, -.36, 2.02 + .05 * b), (1, .3, -.6), None), ('upperarm.R', 'forearm.R', 'hand.R', (-1.28, -.36, 1.98 - .05 * b), (-1, .3, -.6), None),
                ('thigh.L', 'calf.L', 'foot.L', (.46, -.40, .20), (.3, -1, .3), (-26, 0, 8)), ('thigh.R', 'calf.R', 'foot.R', (-.44, -.26, .20), (-.3, -1, .3), (-20, 0, -8))]}
    return ground(r, r.solve(p), 'pelvis', ['foot.L', 'foot.R'])


# ---------------------------------------------------------------- the crowd carrier: nine children, and nobody wants to have been the feet
KIDS = {'kid_1': (.10, 1), 'kid_2': (-.12, 1), 'kid_3': (0, 1), 'kid_4': (0, 1), 'kid_5': (-1, .4), 'kid_6': (1, .4), 'kid_7': (0, -1)}   # which way is into the coat
ORDER = ['kid_3', 'kid_1', 'kid_5', 'kid_4', 'kid_6', 'kid_2', 'kid_7']


def kid(n, deep, tilt=0, look=0):
    x, y = KIDS[n]
    d = V((x, y, 0)).normalized() * .52 * deep
    return (tilt, 0, look, d.x, d.y, -.10 * deep)


def carrier_guilty(r, t):
    w, peek, away = beats(t)
    sway = sin(w)
    p = {'hem': (0, 0, 0, 0, 0, -.05), 'base': (2, 2.0 * sway, 0), 'mid': (4, -2.6 * sway, 3 * sin(w + .6)), 'top': (7 - 5 * peek - 5 * away, -2 * sin(w - .5), 3 * sway),
         'head': (15 - 18 * peek - 24 * away, 6 * sway, -10 + 14 * peek + 40 * away)}
    # both sleeves hold the coat shut, the hands pluck at it
    pl = sin(w * 6) * (1 - away)
    p['ik'] = [('arm.L', 'cuff.L', 'hands', (.52 + .02 * pl, -1.02, 1.86 + .03 * pl), (1, .1, -.5), None), ('arm.R', 'cuff.R', 'kid_cuff', (-.50 - .02 * pl, -1.06, 1.60 - .03 * pl), (-1, .1, -.5), None)]
    p['kid_cuff'] = (0, 0, 0, .05, .18, .12)
    # the children vanish into the coat. One after the other looks out again, and all of them when they think it's over
    for i, n in enumerate(ORDER):
        out = max(hold(t, 4 + i * 5, 8 + i * 5, 11 + i * 5, 15 + i * 5) * (i < 5), peek)
        p[n] = kid(n, 1 - out, 0, (14 if i % 2 else -14) * out * sin(w * 4))
    p['feet_A'] = (0, 0, 5 * sin(w * 2)); p['feet_B'] = (0, 0, -5 * sin(w * 2 + .5))
    b = r.solve(p)
    return wear(r, p)


def wear(r, p, hat=(0, 0, 0), up=0.):
    """Hat and moustache hang on the root, so they have to be taken along with the head."""
    b = r.solve(p)
    H = r.M['head'] @ r.B0['head'].inverted()
    for n in ('hat', 'mustache'):
        m = H @ shift((0, 0, up if n == 'hat' else 0)) @ r.B0[n]
        if n == 'hat': m = m @ (r.B0[n].to_3x3().transposed() @ turn(*hat) @ r.B0[n].to_3x3()).to_4x4()
        b[n] = (r.M['root'] @ r.REL[n]).inverted() @ m
    return b


def carrier_frozen(r, t):
    k = max(0, 1 - (t - 3) / 9)
    b = sin(t * 2.1) * k
    p = {'hem': (-4, 0, 0, 0, .05, 0), 'base': (-7 + 3 * b, 0, 0), 'mid': (-6, 3 * b, 0), 'top': (-8 - 3 * b, -3 * b, 0), 'head': (-10, 5 * b, 0),
         'arm.L': (-30, -78 + 6 * b, 0), 'cuff.L': (-40, -30, 0), 'arm.R': (-30, 74 + 6 * b, 0), 'cuff.R': (-40, 30, 0), 'feet_A': (0, 0, 0, 0, -.12, 0), 'feet_B': (0, 0, 0, 0, .06, 0)}
    for i, n in enumerate(ORDER): p[n] = kid(n, -.16 - .05 * b, -8)
    return wear(r, p, (-10 * k, 0, 0), .30 * k * smooth(t / 4))


# ---------------------------------------------------------------- the car hunter: the goose did it
def hunter_guilty(r, t):
    w, peek, away = beats(t)
    sway = sin(w)
    x, y = .07 * sin(w * 3), .10 * cos(w * 3)
    tap = max(0, sin(w * 6)) * (1 - .8 * peek) * (1 - away)
    p = {}
    for d, n in ((1, '.L'), (-1, '.R')):                             # the wings are clasped in front of the belly, like the hands of a schoolboy
        p['wing_1' + n] = Aim((d * .72, -.52, -.46), 'body'); p['wing_2' + n] = Aim((-d * (.52 + .10 * tap), -.72, -.34 + .04 * sin(w * 6 + d)), 'body')
    p.update({'body': (-10, 1.5 * sway, 0, 0, .05, -.02), 'tail': (-14 + 10 * sin(w * 6) * (1 - peek), 0, 10 * sin(w * 3)),
              'neck_1': (-46 - 8 * peek - 10 * away, 5 * sway, 5), 'neck_2': (34 - 14 * peek - 20 * away, 0, 10 - 8 * peek + 14 * away),
              'beak': (62 - 24 * peek - 26 * away, 8 * sway, 6 - 4 * peek + 40 * away), 'jaw': (-14 + 16 * away, 0, 0),
              'rider': (12 - 8 * peek, -3 * sway, -6 * sway), 'rider_head': (20 - 22 * peek - 20 * away, 0, -14 + 14 * peek - 38 * away),
              # the lance goes behind his back
              'arm_lance': Aim((-.62, .55, -.35), 'rider'), 'noodle_1': Aim((.55, .75, -.10), 'rider'), 'noodle_2': Aim((.75, .60, .10 + .10 * sin(w * 2)), 'rider'), 'noodle_3': Aim((.55, .55, .60 + .15 * sin(w * 2 - .6)), 'rider'),
              'arm_rein': (-6, 0, 0),
              'ik': [('thigh.L', 'shin.L', 'foot.L', (.34, .06, .10), (.1, -1, 0), (0, 0, 6)), ('thigh.R', 'shin.R', 'foot.R', (-.40 - x, -.24 - y, .34), (-.1, -1, 0), (34, 0, 22))]})
    return ground(r, r.solve(p), 'body', ['foot.L'])


def hunter_frozen(r, t):
    k = max(0, 1 - (t - 3) / 9)
    b = sin(t * 2.1) * k
    p = {'body': (-16 + 3 * b, 0, 0, 0, .12, -.10), 'tail': (-20, 0, 12 * b), 'neck_1': (-58 + 5 * b, 0, 0), 'neck_2': (-16, 0, 8 * b), 'beak': (66, 0, -6 * b), 'jaw': (24, 0, 0),
         'wing_1.L': (0, -26 + 14 * b, 0), 'wing_2.L': (0, -18, 0), 'wing_1.R': (0, 26 - 14 * b, 0), 'wing_2.R': (0, 18, 0),
         'rider': (14 + 6 * b, 0, 0), 'rider_head': (10 - 8 * b, 0, 0), 'arm_lance': (-40, 0, 0), 'noodle_1': (-18, 0, 0), 'noodle_2': (-12 + 14 * b, 0, 0), 'noodle_3': (-12 + 20 * b, 0, 0),
         'ik': [('thigh.L', 'shin.L', 'foot.L', (.40, -.42, .12), (.1, -1, 0), (-28, 0, 8)), ('thigh.R', 'shin.R', 'foot.R', (-.40, -.30, .12), (-.1, -1, 0), (-22, 0, -8))]}
    return ground(r, r.solve(p), 'body', ['foot.L', 'foot.R'])


# ---------------------------------------------------------------- the kite surfer: hangs there like washing. Even the manta lets its wings droop
def kite_guilty(r, t):
    w, peek, away = beats(t)
    sway = sin(w)
    fl = sin(w * 4)
    p = {'kite': (10 - 6 * peek, 3 * sin(w - .7), 4 * sway, 0, .03 * sway, .04 * fl)}
    for d, n in ((1, '.L'), (-1, '.R')):
        p['fin_1' + n] = (0, d * (26 + 5 * fl) * (1 - .5 * peek), 0); p['fin_2' + n] = (0, d * (34 + 8 * sin(w * 4 - .8)) * (1 - .5 * peek), 0)
    p.update({'tail_1': (-20, 0, 10 * sway), 'tail_2': (-16, 0, 16 * sin(w - .6)),
              'hips': (8, 4 * sway, 9 * sway), 'chest': (5 - 4 * peek - 4 * away, 0, 0), 'head': (14 - 20 * peek - 26 * away, 6 * sway, -8 + 8 * peek + 42 * away),})
    # arms behind the back, feet that rub against each other
    for d, n in ((1, '.L'), (-1, '.R')):
        p['arm_1' + n] = Aim((d * .55, .55, -.75), 'chest'); p['arm_2' + n] = Aim((-d * .80, .45, -.30), 'chest')
        p['thigh' + n] = (34 + 10 * sin(w * 3 + d), d * -8, d * -10); p['shin' + n] = (-6 + 8 * sin(w * 3 + d), d * -6, 0)
    p['board'] = (6 * sin(w * 2), 5 * sway, 14 * sway, 0, .06, -.02)
    return r.solve(p)


def kite_frozen(r, t):
    k = max(0, 1 - (t - 3) / 9)
    b = sin(t * 2.1) * k
    p = {'kite': (-20 + 5 * b, 0, 0, 0, .10, .10), 'fin_1.L': (0, -16 + 8 * b, 0), 'fin_2.L': (0, -18, 0), 'fin_1.R': (0, 16 - 8 * b, 0), 'fin_2.R': (0, 18, 0), 'tail_1': (18 * b, 0, 0), 'tail_2': (24 * b, 0, 0),
         'hips': (-18 + 6 * b, 0, 0), 'chest': (-8, 0, 5 * b), 'head': (-6 + 6 * b, 0, 0), 'thigh.L': (-12, 0, 6), 'thigh.R': (-6, 0, -6), 'shin.L': (-14, 0, 0), 'shin.R': (-14, 0, 0),
         'arm_1.L': Aim((.7, -.2, .75), 'chest'), 'arm_2.L': Aim((.1, -.3, 1), 'chest'), 'arm_1.R': Aim((-.7, -.2, .75), 'chest'), 'arm_2.R': Aim((-.1, -.3, 1), 'chest'), 'board': (-22 + 5 * b, 0, 0, 0, -.06, .06)}
    return r.solve(p)


# ---------------------------------------------------------------- the small surfer: if I can't see him, he can't see me
def small_guilty(r, t):
    w, peek, away = beats(t)
    side = hold(t, 8, 13, 24, 29)                                    # looks past the left edge of the board, later past the right one
    s = side * 1 - peek
    look = max(side, peek)
    shake = .008 * sin(w * 12) * (1 - look) * (1 - away)
    p = {'body': (4, 15 * s, 0, .03 * s, .05, 0), 'head': (4 - 6 * look - 12 * away, 9 * s, 6 * s), 'leg.L': (0, -13 * s, 0), 'leg.R': (0, -13 * s, 0),
         'arm.L': Aim((.27, -.86, .12 + .1 * away), 'body'), 'arm.R': Aim((-.27, -.86, .12 + .1 * away), 'body'),
         'board': (-82, 0, 180, shake - .04 * s, -.58, -.46 + .06 * away + .012 * sin(w * 2))}
    return ground(r, r.solve(p), 'body', ['leg.L', 'leg.R'])


def small_frozen(r, t):
    k = max(0, 1 - (t - 3) / 9)
    b = sin(t * 2.1) * k
    p = {'body': (-16 + 3 * b, 0, 0, 0, .05, 0), 'head': (-6 + 6 * b, 0, 0), 'leg.L': (-30, -10, 0), 'leg.R': (-18, 10, 0), 'arm.L': (-4, 0, 0), 'arm.R': (-4, 0, 0), 'board': (-18 + 6 * b, 0, 0, 0, .12, .02)}
    return ground(r, r.solve(p), 'body', ['leg.L', 'leg.R'])


MOVES = {'tower-breaker': (breaker_frozen, breaker_guilty), 'crowd-carrier': (carrier_frozen, carrier_guilty), 'car-hunter': (hunter_frozen, hunter_guilty),
         'kite-surfer': (kite_frozen, kite_guilty), 'small-surfer': (small_frozen, small_guilty)}


def caught(r, t):
    """Out of the running, frozen by the flash, and then into the first moment of Guilty."""
    frozen, guilty = MOVES[r.who]
    if t <= 3: return r.mix(r.base, frozen(r, 3), t / 3)
    if t <= 11: return frozen(r, t)
    return r.mix(frozen(r, 11), guilty(r, 0), (t - 11) / 9)


def clips(who):
    return {'Caught': (CAUGHT, caught), 'Guilty': (GUILTY, lambda r, t: MOVES[r.who][1](r, t % GUILTY))}
