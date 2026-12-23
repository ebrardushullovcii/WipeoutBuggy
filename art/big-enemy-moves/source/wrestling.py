"""The five bosses while the Big Hunk has them in his flippers. They follow his finished Wrestle, frame by frame.
The boss stands at a fixed distance in front of him, face to face. Frames 18 to 108 can go round and round for as long as he holds on."""
from rigs import *
from carrying import hold_pose

GRIP, LETGO, PUSH, OVER, END = 18, 108, 116, 126, 150
AWAY = {'board-giant': 4.1, 'surf-van': 8.2, 'kite-captain': 2.5, 'shark-rider': 8.3, 'surfer-king': 9.0}     # from the lifeguard's origin to the boss's


class Hunk:
    """Where his chest, head and shoulders are, seen from the boss."""
    def __init__(self, rig, away): self.r, self.away, self.c = rig, away, {}

    def basis(self, t):
        t = min(t, OVER)
        if t not in self.c: self.c[t] = self.r.read('Hunk_Wrestle', t + 1)
        return self.c[t]

    def at(self, t, bone, p):
        """p: a point of his rest pose that goes along with the bone."""
        hold_pose(self.r, self.basis(t))
        q = self.r.at(bone, p)
        return V((-q.x, -self.away - q.y, q.z))


def sway(t):
    """1 while the Big Hunk pushes, -1 while the boss does. The same rhythm as Wrestle."""
    f = (t - GRIP) / 15
    i = int(f // 1)
    a, b = (1 if i % 2 == 0 else -1), (1 if i % 2 else -1)
    return a + (b - a) * smooth(f - i)


def fast(t, n): return tau * n * (t - GRIP) / (LETGO - GRIP)       # n times around while he holds on


def play(r, t, held, pushed, by=PUSH):
    """Into the grip, held, pushed away by a certain frame, and back to the basic loop."""
    b = r.base
    if t < GRIP: return r.mix(b, held(t), (t - 2) / (GRIP - 2))
    if t <= LETGO: return held(t)
    if t <= by: return r.mix(held(t), pushed(t), (t - LETGO) / (by - LETGO))
    return r.mix(pushed(t), b, (t - PUSH - 8) / (END - PUSH - 8))


# ---- Tiny leans over him and shoves
def giant(r, h, t):
    def held(t):
        u = sway(t); w = fast(t, 3)
        lift = max(0, -u)
        hands, grab = [], {}
        for d, n in ((1, 'L'), (-1, 'R')):
            p = h.at(t, 'chest', (-d * 1.35, .85, 4.55))
            hands.append(('upperarm_' + n, 'forearm_' + n, 'hand_' + n, p + V((d * .25, .55, 1.05)), (d * 1, .35, .1), (-8, d * 10, d * 18)))
            grab['fingers_' + n] = (-62, 0, 0); grab['thumb_' + n] = (-20, 0, d * 20)
        # the front foot digs in, the back foot slips and catches itself
        slip = .55 * max(0, sin(fast(t, 6)))
        return r.solve({'pelvis': (10 - 4 * u, 3 * sin(w), 5 * sin(w), .10 * sin(w), .95 + .30 * u, -.70 - .10 * lift), 'spine': (14 - 6 * u, 2 * sin(w), 4 * sin(w)), 'chest': (12 - 6 * u, -3 * sin(w), 4 * sin(w)),
                        **grab, 'neck': (-4, 0, -4 * sin(w)), 'head': (2 + 5 * u, 5 * sin(w), -6 * sin(w)), 'jaw': (8 + 6 * u, 0, 0), 'gull': (0, 7 * sin(fast(t, 6)), 0, 0, 0, .10 * abs(sin(fast(t, 6)))),
                        'gullwing_L': (0, -50 - 40 * sin(fast(t, 18)), 0), 'gullwing_R': (0, 50 + 40 * sin(fast(t, 18)), 0), **board(),
                        'ik': hands + [('thigh_L', 'calf_L', 'foot_L', (2.5, -.7, .86), (.5, -1, .1), (0, 0, 12)), ('thigh_R', 'calf_R', 'foot_R', (-2.5, 2.3 + slip, 1.38 + .05 * slip), (-.5, -1, .1), (14, 0, -16))]})

    def board(): return {'board': (-10, 0, -34, -6.0, 3.4, -.95), 'board_top': (0, 0, 0)}     # stuck in the sand beside him

    def pushed(t):
        w = (t - PUSH) * .5
        return r.solve({'pelvis': (-12, 0, 0, 0, 1.5, -.35), 'spine': (-10, 0, 0), 'chest': (-8, 4 * sin(w), 0), 'neck': (6, 0, 0), 'head': (8, 0, 5 * sin(w)), **board(),
                        'clavicle_L': (0, -8, 0), 'clavicle_R': (0, 8, 0), 'upperarm_L': (-50 + 30 * sin(w * 2), -58, 0), 'forearm_L': (-30, -20, 0), 'upperarm_R': (-50 - 30 * sin(w * 2), 58, 0), 'forearm_R': (-30, 20, 0),
                        'ik': [('thigh_L', 'calf_L', 'foot_L', (2.0, -.9, 1.12), (.5, -1, .1), (-24, 0, 12)), ('thigh_R', 'calf_R', 'foot_R', (-2.1, 2.6, 1.04), (-.5, -1, .1), (4, 0, -14))]})
    return play(r, t, held, pushed, 124)                             # such long arms need a moment


# ---- the van spins its wheels and can't get anywhere
def wheels(t, stop=[]):
    """How far the wheels have turned: up to speed until he has the grip, 10 full turns while he holds on, and back to where they started."""
    def rolled(t, end): return sum(40 * smooth((k - 6) / 12) * (1 - smooth((k - LETGO) / end)) for k in range(t))
    if not stop:                                                    # they have to stop on a full turn, the fans with their 1.5 as well
        a, b = 10., 42.
        while b - a > 1e-6: a, b = ((a + b) / 2, b) if rolled(END, (a + b) / 2) < 4320 else (a, (a + b) / 2)
        stop.append(a)
    return rolled(t, stop[0])


def van(r, h, t):
    spin = wheels(t)

    def held(t, back=0., hop=0.):
        u = sway(t); w = fast(t, 3); j = fast(t, 18)
        p = {'all': shift((0, .14 * u + back, 0)) @ shift((0, -5.5, 0)) @ turn(0, 0, 2.2 * sin(w)).to_4x4() @ shift((0, 5.5, 0)),
             'chassis': (-3.4 + 2.4 * u - 5 * hop, 2.2 * sin(w), 0, .03 * sin(j), 0, .16 - .06 * u + .03 * cos(j) + .5 * hop), 'ram': (0, 0, 0, 0, .75 + .12 * sin(j), 0),
             'shaka': (12 * sin(w * 2) + 10 * u, 12 * sin(w * 3), 0), 'thumb': (0, 34 + 6 * sin(j), 0), 'pinky': (0, -30 + 6 * sin(j), 0), 'sign': (0, 0, 2 * sin(j), 0, 0, .05 * abs(sin(j))),
             'brow_L': (0, 14 + 3 * u, 0), 'brow_R': (0, -14 - 3 * u, 0),
             'stack_L': (0, 3 * sin(j), 0), 'stack_R': (0, -3 * sin(j + 1), 0)}
        for i, n in enumerate(('board_A', 'board_B', 'board_C')): p[n] = (0, 2 * sin(j + i * 2), 2 * sin(j + i), 0, 0, .06 * abs(sin(j / 2 + i)))
        for i, n in enumerate(('guard_front_L', 'guard_front_R', 'guard_rear_L', 'guard_rear_R')): p[n] = (1.5 * sin(j + i * 1.7), 0, 0)
        steer = 16 * sin(w * 2)
        p['steer_FL'] = p['steer_FR'] = (0, 0, steer)
        return r.solve(p)

    def pushed(t): return held(t, 1.5, max(0, sin(pi * (t - LETGO) / 22)) if t < LETGO + 22 else 0)
    b = play(r, t, held, pushed)
    for n, to in [(n, (spin, 0, 0)) for n in ('wheel_FL', 'wheel_FR', 'wheel_RL', 'wheel_RR')] + [('fan_L', (0, spin * 1.5, 0)), ('fan_R', (0, -spin * 1.5, 0))]:
        q = r.B0[n].to_3x3()                                         # a spinning wheel can't be blended, so it turns on its own
        b[n] = r.base[n] @ (q.transposed() @ turn(*to) @ q).to_4x4()
    return b


# ---- the captain: anything but the hair
def captain(r, h, t):
    def held(t, up=.95, away=0.):
        u = sway(t); w = fast(t, 3); k = fast(t, 9); f = fast(t, 6)
        face = h.at(t, 'head', (.12, -1.25, 6.35))
        p = {'hips': (-6 + 4 * u, 5 * u, 6 * sin(w), .10 * u, .12 + away, up + .10 * sin(k)), 'chest': (-8 + 3 * u, 4 * u, 5 * sin(w)), 'head': (-10, 0, 26 + 8 * sin(w)), 'wig': (4 * sin(f), 0, 3 * sin(f)), 'quiff': (12 * sin(f - .6), 0, 0),
             # the mirror high up where nobody can break it, the other hand in the lifeguard's face
             'ik': [('arm_L', 'fore_L', 'hand_L', (1.55 + .10 * sin(w), .45 + away, 5.35 + .10 * sin(k)), (1, .3, -.2), (0, 0, 0)), ('arm_R', 'fore_R', 'hand_R', face, (-1, .3, .1), (0, 0, 60))],
             'thigh_L': (-34 + 34 * sin(k), 0, 0), 'shin_L': (24 + 26 * sin(k - .9), 0, 0), 'thigh_R': (-34 - 34 * sin(k), 0, 0), 'shin_R': (24 - 26 * sin(k - .9), 0, 0),
             'comb': (0, 0, 14, .35, .25, -.02), 'peak': (0, 0, 0, .10 * u, .5 + away, .35 + .10 * sin(f)),
             # the manta pulls as hard as it can
             'kite': (-16 + 5 * sin(f), 5 * u, 5 * sin(w), .25 * u, 1.3 + away, .55 + .25 * sin(f)), 'tail1': (-8 * sin(f - .5), 0, 10 * sin(w)), 'tail2': (-12 * sin(f - 1), 0, 12 * sin(w - .5)), 'tail3': (-14 * sin(f - 1.5), 0, 14 * sin(w - 1)), 'tail4': (-14 * sin(f - 2), 0, 14 * sin(w - 1.5))}
        for d, n in ((1, 'L'), (-1, 'R')):
            for i, a in ((1, 14), (2, 18), (3, 20)): p['fin%d_%s' % (i, n)] = (0, d * (-4 + a * sin(f - .5 * i)), 0)
            p['horn_' + n] = (0, 0, d * 6 * sin(f))
        return r.solve(p)

    def pushed(t): return held(t, .55, .9)
    return play(r, t, held, pushed)


# ---- Princess with her mouth held shut
def shark(r, h, t):
    def held(t, back=0., free=0.):
        u = sway(t); w = fast(t, 3); k = fast(t, 6)
        s = sin(w)
        p = {'body': (-2 + 2 * u, 5 * s, 6 * s, 0, .30 + .16 * u + back, 0), 'neck': (0, 0, -7 * s), 'head': (-3 * u - 7 * free, 7 * s, -4 * s), 'jaw': (3 + 4 * max(0, sin(k * 2)) + 22 * free, 0, 0),
             'tail1': (0, 0, 16 * sin(w - .7)), 'tail2': (0, 0, 24 * sin(w - 1.3)), 'tail3': (0, 6 * sin(w), 28 * sin(w - 1.9)), 'ponytail': (18 * sin(k), 0, 24 * sin(w - 2.6)),
             'mane1': (6 * sin(k), 0, 0), 'mane2': (-6 * sin(k), 0, 0), 'ear_L': (-26, 8 * sin(k), 0), 'ear_R': (-26, 8 * sin(k), 0), 'brow_L': (0, 14, 0), 'brow_R': (0, -14, 0),
             'pect_L': (0, -14 + 20 * sin(k), 16 * sin(k)), 'sock_L': (0, 14 * sin(k - .8), 0), 'pect_R': (0, 14 + 20 * sin(k), 16 * sin(k)), 'sock_R': (0, 14 * sin(k - .8), 0),
             # Joanie leans back and pulls
             'r_hips': (-8 + 5 * sin(k), -4 * s, 0, 0, .04, .10 * abs(sin(k))), 'r_chest': (-16 + 8 * sin(k), -3 * s, 0), 'r_head': (12 - 8 * sin(k), 0, 8 * s), 'r_hat': (6 * sin(k - .5), 0, 0, 0, 0, .12 * max(0, sin(k - .8))),
             'r_puff_L': (0, 12 * sin(k - .8), 0), 'r_puff_R': (0, 12 * sin(k - .8), 0), 'r_arm_L': (0, 14 * sin(k * 2), 22 * sin(k)), 'r_fore_L': (-20 + 30 * sin(k * 2 - .6), 0, 0), 'r_leg_L': (0, -12 * max(0, sin(k)), 0), 'r_leg_R': (0, 12 * max(0, sin(k)), 0)}
        return r.solve(p)

    def pushed(t): return held(t, 1.3, max(0, sin(pi * (t - 110) / 26)) if 110 < t < 136 else 0)
    return play(r, t, held, pushed)


# ---- the king defends his board with the plunger
def king(r, h, t):
    REACH = 5.05                                                    # from his fist to the rim of the plunger
    def held(t, back=0., miss=0.):
        u = sway(t); w = fast(t, 3); k = fast(t, 6)
        plop = .22 * max(0, sin(fast(t, 6)))                        # plop, plop, plop
        top = h.at(min(t, LETGO), 'head', (0, .10, 6.95)) + V((0, .10, .15 + plop + miss))
        f = V((-1.75, -3.15 + back * .3, 9.55))
        d = (top - f).normalized()
        f = top - d * REACH
        grip = V((0, 0, 1)).rotation_difference(d).to_matrix()
        off = grip @ (r.J['scepter'] - r.J['hand.R'])
        p = {'wave': (-2.5 + 1.8 * u, 1.6 * sin(w), 0, 0, .15 * u + back, 0), 'crest': (6 * u, 0, 0), 'board': (-2.0 + 1.6 * u, 2.5 * sin(w), 1.5 * sin(w)), 'front': (0, 0, 0, 0, .3 * u, .10 * sin(k)),
             'side.L': (0, 2 * sin(k), 0), 'side.R': (0, -2 * sin(k), 0), 'horn_1.L': (0, 4 * sin(k), 0), 'horn_1.R': (0, -4 * sin(k), 0), 'horn_2.L': (0, 6 * sin(k - .6), 0), 'horn_2.R': (0, -6 * sin(k - .6), 0),
             'pelvis': (17 - 3 * u, 2 * sin(w), 13, 0, -.10, 0), 'spine': (4, 1 * sin(w), 5), 'chest': (9 - 2 * u, 2 * sin(w), 9), 'neck': (-8, 0, -12), 'head': (-2, 4 * sin(w), -14),
             'crown': (0, 5 * sin(k), 0), 'wig.L': (0, 0, 8 * sin(k - .7)), 'wig.R': (0, 0, 8 * sin(k - .7)), 'cape_1': (10 + 5 * sin(k), 0, 0), 'cape_2': (8 + 7 * sin(k - .8), 0, 0),
             # the other arm keeps his balance
             'clavicle.L': (0, 0, 0), 'upperarm.L': (-46 + 14 * sin(k), -26 + 10 * sin(k + .6), 0), 'forearm.L': (-22 + 16 * sin(k - .6), -8, 0),
             'scepter': ('turn', grip),
             'ik': [('upperarm.R', 'forearm.R', 'hand.R', f - off, (-1, .5, .3), grip)]}
        r.solve(p)
        for d, n in ((1, '.L'), (-1, '.R')):                        # the shoes stay on the board
            p['ik'].append(('thigh' + n, 'calf' + n, 'foot' + n, r.at('board', r.J['foot' + n]), (d * .3, -1, 0), None))
        b = r.solve(p)
        r.miss = (r.at('scepter') - f).length                       # how far the fist is from where it should be
        return b

    def pushed(t): return held(t, .9, 1.6)
    return play(r, t, held, pushed)


BOSS = {'board-giant': giant, 'surf-van': van, 'kite-captain': captain, 'shark-rider': shark, 'surfer-king': king}
