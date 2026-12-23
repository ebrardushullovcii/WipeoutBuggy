"""Free Samples: Lick, LickStuck and LickFree for the five enemies, with the same moments as the surfers' clips in ../../merged-towers/free-samples,
and a tongue clip for each. The bosses don't fall for it: Refuse."""
from rigs import *
from globe import lift
from guilty import ORDER as KIDS, hold, kid, wear

LICK, STUCK, FREE, REFUSE = 30, 120, 25, 90

# where the mouth is (bone, place in the rest pose), where the tongue touches the ice, how thick the tongue is,
# and how far the middle of a SampleCone and of Big Phony's cone is from his feet
WHERE = {'tower-breaker': ('head', (0, -.69, 1.93), (0, -1.62, 1.60), 1.45, 2.37, 6.42), 'crowd-carrier': ('head', (0, -.44, 3.00), (0, -1.95, 2.10), 1.10, 2.42, 6.75), 'car-hunter': ('jaw', (0, -2.35, 1.36), (0, -3.15, 1.20), .95, 4.03, 7.95),
         'kite-surfer': ('head', (0, -.24, 1.60), (0, -1.02, 1.36), 1.0, 1.90, 5.82), 'small-surfer': ('head', (0, -.20, .55), (0, -.72, 1.16), .62, 1.58, 5.52)}


def beats(t):
    """The four moments of LickStuck: pull, snap back into the ice, push, and give up for a second."""
    pull = smooth((t - 11) / 6) * (1 - smooth((t - 55) / 6))
    push = smooth((t - 61) / 9) * (1 - smooth((t - 103) / 12))
    return pull, smooth((t - 55) / 6) * (1 - smooth((t - 61) / 9)), push, pull * sin(tau * (t - 13) / 14), push * sin(tau * (t - 69) / 9), push * sin(tau * (t - 69) / 12)


def ground(r, b, feet, u=1.):
    r.put(b)
    b = lift(r, b, -r.low(feet) * u)
    return b


# ---------------------------------------------------------------- one function per enemy: how he stands. All values are 0 to 1, or -1 to 1 for the shaking
# up: the tongue goes up the ice. w runs around once
def breaker(r, w, up, pull, snap, push, beat, run, shake):
    """Both hands on his own tongue, one foot against the ice. Then his fists, and they stick to nothing either."""
    lean = 17 - 44 * pull + 10 * snap - 8 * push - 5 * beat
    p = {'pelvis': (lean, 2 * sin(w), 0, 0, -.30 + .20 * pull + .10 * push, -.10 * pull), 'spine': (5 - 6 * pull, 0, 3 * shake), 'chest': (7 - 6 * pull, 0, 4 * shake), 'neck': (4, 0, 0), 'head': (-7 - 9 * up + 20 * pull - 6 * snap + 4 * push, 4 * shake, 3 * sin(w) + 9 * shake)}
    for d, n in ((1, '.L'), (-1, '.R')):
        behind = V((d * .72, .55, -.45)), V((-d * .45, .50, -.62))
        tug = V((d * .52, -.70, -.42 + .1 * beat)), V((-d * .52, -.80, .52))
        press = V((d * .62, -.78, .05)), V((-d * .22, -.96, .10 + .1 * d * shake))
        wide = V((d * .92, -.20, .30)), V((d * .30, -.40, .85))
        k = max(0, 1 - pull - push - snap)
        for bone, i in (('upperarm' + n, 0), ('forearm' + n, 1)): p[bone] = Aim(behind[i] * k + tug[i] * pull + press[i] * push + wide[i] * snap)
        step = max(0, d * run)
        if d > 0: leg, low = V((.34, -.30 - .62 * pull + .5 * step, -.80 + .42 * pull)), V((.20, .25 - .75 * pull + .7 * step, -.90 + .32 * pull))
        else: leg, low = V((-.34, -.30 - .22 * pull + .5 * step, -.80)), V((-.20, .25 - .10 * pull + .7 * step, -.90))
        p['thigh' + n], p['calf' + n] = Aim(leg), Aim(low)
        p['foot' + n] = (-52 * pull * (d > 0) - 18 * pull * (d < 0) + 16 * step, 0, d * 14)
    return ground(r, r.solve(p), ['foot.L', 'foot.R', 'calf.L', 'calf.R'])


def carrier(r, w, up, pull, snap, push, beat, run, shake):
    """The boss of the coat licks. The others would like to know what's going on up there. And then they all pull."""
    lean = 16 - 26 * pull + 5 * snap - 6 * push - 4 * beat
    p = {'hem': (lean * .35, 1.5 * sin(w), 0, 0, -.30 + .45 * pull + .10 * push, .05), 'base': (lean * .4, 0, 2 * shake), 'mid': (lean, 0, 3 * shake), 'top': (lean * 1.15, 0, 4 * shake), 'head': (12 - 12 * up - 4 * pull + 6 * push, 4 * shake, 3 * sin(w) + 8 * shake),
         'feet_A': (9 * run, 0, 0, 0, -.12 - .22 * pull - .16 * run, 0), 'feet_B': (-9 * run, 0, 0, 0, -.12 - .22 * pull + .16 * run, 0)}
    for d, a, c in ((1, 'arm.L', 'cuff.L'), (-1, 'arm.R', 'cuff.R')):
        behind = V((d * .75, .45, -.55)), V((-d * .15, .55, -.75))
        tug = V((d * .62, -.62, -.42 + .08 * beat)), V((-d * .30, -.88, .10))
        press = V((d * .45, -.70, -.55)), V((-d * .12, -.90, -.36 + .1 * d * shake))
        wide = V((d * .90, -.10, .35)), V((d * .60, -.10, .80))
        k = max(0, 1 - pull - push - snap)
        for bone, i in ((a, 0), (c, 1)): p[bone] = Aim(behind[i] * k + tug[i] * pull + press[i] * push + wide[i] * snap)
    for i, n in enumerate(KIDS):
        calm = 34 * sin(w + i * 2.1)
        p[n] = kid(n, -.10 - .10 * (pull + push) * (.5 + .5 * sin(w * 4 + i * 1.9)) - .08 * snap, -14 * (1 - push), calm * (1 - pull) + 26 * shake)
    return ground(r, wear(r, p), ['feet_A', 'feet_B'])


def hunter(r, w, up, pull, snap, push, beat, run, shake):
    """The goose walks backwards with all its weight and all its wings, and the knight reins it in as hard as he can."""
    p = {'body': (6 - 20 * pull + 4 * push, 2 * sin(w), 3 * shake, 0, -.16 + .44 * pull + .14 * push, -.06 - .14 * pull), 'tail': (-8 - 14 * pull, 0, 12 * sin(w * 2) + 20 * shake), 'neck_1': (-20 + 36 * pull - 4 * up + 6 * push, 0, 3 * sin(w) + 7 * shake), 'neck_2': (6 - 12 * pull, 0, 8 * shake),
         'beak': (18 - 8 * up - 6 * pull, 5 * shake, 0), 'jaw': (16 + 4 * up, 0, 0),
         'rider': (4 - 34 * pull + 8 * snap - 6 * push, 2 * sin(w), 0), 'rider_head': (6 + 16 * pull, 0, 14 * sin(w) * (1 - pull) + 10 * shake), 'arm_rein': (-20 + 34 * pull + 8 * beat, 0, 0), 'arm_lance': (-24 - 30 * pull, 0, 0), 'noodle_1': (-16, 0, 10 * shake), 'noodle_2': (-14 + 8 * sin(w - .5), 0, 14 * shake), 'noodle_3': (-14 + 12 * sin(w - 1), 0, 20 * shake)}
    flap = sin(w * 8)
    for d, n in ((1, '.L'), (-1, '.R')):
        work = max(pull, push)
        p['wing_1' + n] = (0, d * -(46 * (1 - work) * -1 + work * (14 + 34 * flap)), 22 * d * pull); p['wing_2' + n] = (0, d * -(58 * (1 - work) * -1 + work * (10 + 34 * sin(w * 8 - .8))), 0)
        step = d * run
        p['thigh' + n] = (-20 * pull + 30 * step, 0, 0); p['shin' + n] = (-14 * pull - 16 * step, 0, 0); p['foot' + n] = (14 * pull + 14 * max(0, step), 0, d * 8)
    return ground(r, r.solve(p), ['foot.L', 'foot.R', 'shin.L', 'shin.R'])


def kiter(r, w, up, pull, snap, push, beat, run, shake):
    """The manta pulls. That's what it is for."""
    fl = sin(w * 8) * max(pull, push * .7) + .35 * sin(w * 2)
    p = {'hips': (20 - 46 * pull + 6 * snap - 8 * push - 5 * beat, 2 * sin(w), 0, 0, -.30 + .50 * pull + .06 * push, 0), 'chest': (4 - 4 * pull, 0, 4 * shake), 'head': (-10 - 12 * up + 26 * pull - 6 * snap + 4 * push, 4 * shake, 3 * sin(w) + 9 * shake),
         'kite': (-10 - 26 * pull, 5 * shake + 3 * sin(w), 0, 0, .30 + 1.05 * pull + .20 * push, .06 * fl - .55 * pull), 'tail_1': (-10 + 36 * pull + 10 * fl, 0, 10 * sin(w)), 'tail_2': (-8 + 14 * sin(w * 8 - 1) * pull, 0, 14 * sin(w - .6)), 'board': (-4, 8, 20, .62, .42, -.10)}
    for d, n in ((1, '.L'), (-1, '.R')):
        p['fin_1' + n] = (0, d * (6 - 22 * fl), 0); p['fin_2' + n] = (0, d * (8 - 26 * fl), 0)
        behind = V((d * .55, .55, -.62)), V((-d * .40, .30, -.80))
        tug = V((d * .55, -.72, -.15)), V((-d * .42, -.85, .30))
        press = V((d * .55, -.80, -.05)), V((-d * .05, -1, .10))
        wide = V((d * .95, .10, .05)), V((d * .70, -.45, .50))
        k = max(0, 1 - pull - push - snap)
        for bone, i in (('arm_1' + n, 0), ('arm_2' + n, 1)): p[bone] = Aim(behind[i] * k + tug[i] * pull + press[i] * push + wide[i] * snap)
        step = d * run
        p['thigh' + n] = Aim((d * .24, -.10 - .62 * pull + .45 * step, -.95 + .18 * pull)); p['shin' + n] = Aim((d * .06, .16 - .34 * pull - .35 * step, -1))
    return ground(r, r.solve(p), ['shin.L', 'shin.R'])


def small(r, w, up, pull, snap, push, beat, run, shake):
    """Too short for ice cream, so he hangs on the rim of the wafer. Later he puts both feet against it and pulls."""
    p = {'body': (14 - 74 * pull + 8 * snap - 6 * push - 6 * beat, 3 * sin(w), 0, 0, -.24 + .10 * pull + .02 * push, .58 + .06 * up + .04 * pull), 'head': (-20 - 10 * up + 66 * pull + 4 * push, 5 * shake, 4 * sin(w) + 12 * shake), 'board': (90, 0, 24, .42, .55, -.62)}
    for d, n in ((1, '.L'), (-1, '.R')):
        rim, tug, press, wide = V((d * .16, -1, .02)), V((d * .10, -.70, .75)), V((d * .10, -1, .10 + .2 * d * shake)), V((d * .9, -.1, .4))
        k = max(0, 1 - pull - push - snap)
        p['arm' + n] = Aim(rim * k + tug * pull + press * push + wide * snap)
        p['leg' + n] = Aim(V((d * .16, .12 + .30 * d * sin(w * 2) * (1 - push), -1)) * (1 - pull) + V((d * .22, -.98, -.16)) * pull + V((0, .75 * d * run, 0)))
    return r.solve(p)


STAND = {'tower-breaker': breaker, 'crowd-carrier': carrier, 'car-hunter': hunter, 'kite-surfer': kiter, 'small-surfer': small}
WAY = {}                                                             # what the tongue does in the pose from the last call: tip and how loose it is


def lick(r, t):
    w = tau * (t % LICK) / LICK
    up = .5 - .5 * cos(w)
    ice, k = V(WHERE[r.who][2]), WHERE[r.who][3]
    WAY[r.who] = (ice + V((0, .015 * sin(w), -.02 + .17 * up * k)), 0.)
    return STAND[r.who](r, w, up, 0, 0, 0, 0, 0, 0)


def stuck(r, t):
    t %= STUCK
    WAY[r.who] = (V(WHERE[r.who][2]) - V((0, 0, .02)), 0.)
    return STAND[r.who](r, tau * t / STUCK, 0, *beats(t))


def free(r, t):
    """The tongue comes home first. Ends on the first frame of the clip he usually runs with."""
    a = stuck(r, 49)
    if r.__dict__.get('_fall') is None:                              # the moment it lets go he sits in the air
        q = {n: m.copy() for n, m in a.items()}
        first = r.ORD[1]
        r.solve({}, q)
        q[first] = (r.B0[first].to_3x3().transposed() @ turn(-9, 0, 0) @ r.B0[first].to_3x3()).to_4x4() @ q[first]
        q = lift(r, q, 0, .30)
        r.put(q)
        r._fall = lift(r, q, -r.low([n for n in r.J if n not in ('board', 'kite') and not n.startswith(('fin', 'tail', 'noodle'))]))
    b = r.mix(a, r._fall, t / 8) if t <= 8 else r.mix(r._fall, r.base, (t - 9) / (FREE - 9))
    if 0 < t < FREE:
        r.put(b)
        b = lift(r, b, max(0, -r.low()) * (1 - smooth((t - 15) / (FREE - 15))))
    WAY[r.who] = (V(WHERE[r.who][2]) - V((0, 0, .02)), min(1, max(0, t / 6)))
    return b


def tongue(r):
    """Location, turn and scale for the bones mouth, tongue and tip of SurferTongue, for the pose that was put last."""
    bone, mouth, ice, k = WHERE[r.who][:4]
    tip, loose = WAY[r.who]
    m = r.arm.pose.bones[bone].matrix @ r.B0[bone].inverted()
    q = m.to_quaternion()
    M0, T0 = V((0, -.352, 1.375)), V((0, -1.05, 1.30))               # the bones of the surfers' tongue
    at = m @ V(mouth)
    tip = tip.lerp(at + q @ V((0, -.10, -.03)) * k, loose)
    way = tip - at
    long = max(.05 * k, way.length)
    thin = k * max(.72, min(1.12, (.55 * k / long) ** .35))
    one = V((1, 1, 1))
    return {'mouth': (at - M0, q, one * k), 'tongue': (at - M0, V((0, -1, 0)).rotation_difference(way), V((thin, long, thin))), 'tip': (tip - T0, Matrix().to_quaternion().slerp(q, loose), one * k * (1 - .45 * loose))}


# ---------------------------------------------------------------- the bosses: no, thank you
def refuse(r, t):
    e = hold(t, 0, 15, 72, REFUSE)
    p, base = {'board-giant': giant, 'surf-van': van, 'kite-captain': captain, 'shark-rider': shark, 'surfer-king': king}[r.who](r, t)
    return r.base if e <= 0 else r.mix(r.base, base, e)


def giant(r, t):
    """It says so right there on his board. He shows it to them twice."""
    no = sin(tau * (t - 18) / 18) * hold(t, 14, 24, 62, 74)
    shove = max(0, sin(tau * (t - 20) / 24)) * hold(t, 16, 24, 64, 74)
    c = V((0, -4.7 - 1.0 * shove, 5.9 + .35 * shove))
    tilt = 7 * no
    side = turn(0, tilt, 0) @ V((1, 0, 0))
    p = {'pelvis': (6 + 3 * shove, 0, 0, 0, .1, -.30 - .12 * shove), 'spine': (4 + 3 * shove, 0, 0), 'chest': (4 + 4 * shove, 0, 0), 'neck': (-2, 0, 0), 'head': (-4, 0, 17 * no), 'jaw': (8 * shove, 0, 0), 'board': (0, tilt, 0, *(c - r.J['board'])), 'board_top': (0, 0, 0),
         'gull': (0, 0, 14 * no), 'gullwing_L': (0, -20 * shove, 0), 'gullwing_R': (0, 20 * shove, 0),
         'ik': [('upperarm_L', 'forearm_L', 'hand_L', c + side * 1.25 + V((0, .85, -2.2)), (1, .5, -.6), (-60, 0, -18)), ('upperarm_R', 'forearm_R', 'hand_R', c - side * 1.25 + V((0, .85, -2.2)), (-1, .5, -.6), (-60, 0, 18)),
                ('thigh_L', 'calf_L', 'foot_L', (1.9, 0, .90), (.5, -1, .1), (0, 0, 12)), ('thigh_R', 'calf_R', 'foot_R', (-1.9, 0, .90), (-.5, -1, .1), (0, 0, -12))]}
    return p, r.solve(p)


def van(r, t):
    """No-no-no, says the hand on the roof, and the blade stays shut."""
    no = sin(tau * (t - 16) / 14) * hold(t, 14, 22, 64, 76)
    p = {'chassis': (-3.0, 0, 3.0 * no, 0, .10, .10), 'ram': (0, 0, 0, 0, 0, .12), 'shaka': (14, 0, 0, 0, -.2, .35), 'thumb': (0, 6 * no, 0), 'pinky': (0, 6 * no, 0), 'sign': (0, 3 * no, 0), 'brow_L': (0, 12, 0, 0, 0, -.12), 'brow_R': (0, -12, 0, 0, 0, -.12), 'steer_FL': (0, 0, 16 * no), 'steer_FR': (0, 0, 16 * no)}
    p['shaka'] = (10, 26 * no, 0, 0, 0, .30)
    return p, r.solve(p)


def captain(r, t):
    """Sugar? With this hair? He asks the mirror, and the mirror agrees."""
    wave = sin(tau * (t - 20) / 13) * hold(t, 16, 24, 60, 72)
    f = tau * t / 45
    p = {'hips': (-6, 0, 16, .10, .10, .06 * sin(f)), 'chest': (-8, 0, 12), 'head': (-10 + 2 * wave, 6, 34), 'quiff': (5 * sin(f), 0, 0),
         'ik': [('arm_L', 'fore_L', 'hand_L', (1.55, -.95, 3.95), (1, .3, -.6), (0, 0, 20)), ('arm_R', 'fore_R', 'hand_R', V((-1.95, -.95, 3.75)) + V((-.14, 0, .12)) * wave, (-1, .3, -.7), (-70 + 30 * wave, 0, 10))],
         'kite': (4, 5 * sin(f), 0, 0, 0, .1 * sin(f)), 'comb': (3, 0, 8)}
    for d, n in ((1, 'L'), (-1, 'R')):
        for i, g in ((1, 8), (2, 11), (3, 13)): p['fin%d_%s' % (i, n)] = (0, d * g * sin(f * 2 - .5 * i), 0)
    for i in range(1, 5): p['tail%d' % i] = (-4 * sin(f * 2 - .5 * i), 0, 8 * sin(f - .5 * i))
    return p, r.solve(p)


def shark(r, t):
    """Lips together, nose in the air. Joanie says: not before dinner."""
    no = sin(tau * (t - 18) / 12) * hold(t, 14, 22, 62, 74)
    q = sin(tau * (t - 20) / 30)
    p = {'body': (-4, 0, -8, 0, .3, .15), 'neck': (-5, 0, -13), 'head': (-13, 5, -21 + 2 * q), 'jaw': (-4, 0, 0), 'tail1': (0, 0, 9 * q), 'tail2': (0, 0, 12 * q), 'tail3': (0, 0, 14 * q), 'ponytail': (0, 0, 24 * sin(tau * (t - 26) / 30)), 'mane1': (0, 0, 0), 'ear_L': (10, 0, 0), 'ear_R': (10, 0, 0), 'brow_L': (0, 10, 0, 0, 0, -.06), 'brow_R': (0, -10, 0, 0, 0, -.06),
         'pect_L': (0, -14, 0), 'pect_R': (0, 14, 0), 'r_hips': (0, 0, 8), 'r_chest': (-4, 0, 6), 'r_head': (0, 0, 12 * no), 'r_arm_R': Aim((-.90, -.25, .30)), 'r_fore_R': Aim((-.15 + .50 * no, -.25, .92)), 'r_arm_L': Aim((.75, .10, -.62)), 'r_fore_L': Aim((-.72, -.25, -.62))}
    return p, r.solve(p)


def king(r, t):
    """A king doesn't lick. A king is served."""
    flick = max(0, sin(tau * (t - 18) / 16)) * hold(t, 14, 22, 62, 74)
    s = sin(tau * t / 45)
    p = {'wave': (-1, 1.5 * s, 0, 0, .2, .1 * s), 'crest': (2 * s, 0, 0), 'pelvis': (-2, 0, -8), 'spine': (-3, 0, -5), 'chest': (-6, 0, -7), 'neck': (-4, 0, -8), 'head': (-13, 5, -26 + 3 * s), 'crown': (0, 3 * s, 0), 'wig.L': (0, 0, 7 * s), 'wig.R': (0, 0, 7 * s), 'cape_1': (5, 0, 0), 'cape_2': (5 + 3 * s, 0, 0),
         'clavicle.L': (0, 0, 0), 'upperarm.L': Aim((.72, -.62, -.10)), 'forearm.L': Aim((.30 - .10 * flick, -.86, .10 + .34 * flick)), 'hand.L': (-52 * flick, 0, 0), 'fingers.L': (26 - 60 * flick, 0, 0)}
    return p, r.solve(p)


ENEMIES = {'Lick': (LICK, lick), 'LickStuck': (STUCK, stuck), 'LickFree': (FREE, free)}
BOSSES = {'Refuse': (REFUSE - 1, lambda r, t: refuse(r, t * REFUSE / (REFUSE - 1)))}
