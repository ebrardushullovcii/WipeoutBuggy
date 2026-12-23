"""How the Big Cheese moves. A clip is a list of keys for a few simple things, like where he looks or how far his mouth is open; `body` turns them into bones."""
from cheese import *

N0 = dict(head=(0, 0, 0), up=0, squash=0, look=(0, 0), lids=(-58, -58), brows=(.35, .35), frown=(7, 7), smile=(0, 0), lip=(0, 0), L=(0, 0, 0), Lr=(0, 0, 0), R=(0, 0, 0), Rr=(0, 0, 0), card=(.001,), binos=(0, 9, -3, .001), snack=(.001,), corn=(0,), bucket=(0, 0), legs=(0, 0), cloud=(0, 0, 0), nose=(1,))
ARM = dict(L=(1.4, 3.6, -3.1), Lr=(62, 0, 8))                                        # left hand on the arm of the sofa
DIP = dict(R=(.6, 2.2, -2.2), Rr=(165, 0, 0))                                        # right hand in the popcorn
BITE = dict(R=(8.4, -1.7, -1.5), Rr=(8, 74, -14))                                    # popcorn at his mouth
CHEEKS = dict(L=(-3.3, 1.2, 2.6), Lr=(4, 24, 50), R=(2.9, 1.4, 1.0), Rr=(4, -24, -50))
SHOW = dict(L=(1.0, -.4, -1.2), Lr=(0, 0, -6))                                       # holds up the card
GLASSES = dict(L=(-6.4, -2.4, 5.6), Lr=(20, -22, 40), R=(6.0, -2.2, 4.0), Rr=(20, 22, -40))
SAT = {**ARM, **DIP}


def turn(x=0, y=0, z=0): return Quaternion(Z, radians(z)) @ Quaternion(Y, radians(y)) @ Quaternion(X, radians(x))


def keys(tracks, base):
    """tracks: what -> [(frame, value), ...]. Slow at every key, like a hand on a slider."""
    def at(f):
        q = {**N0, **base}
        for k, pts in tracks.items():
            v = [np.atleast_1d(np.array(p[1], float)) for p in pts]; t = [p[0] for p in pts]
            if f <= t[0]: q[k] = v[0]
            elif f >= t[-1]: q[k] = v[-1]
            else: i = next(i for i in range(len(t) - 1) if t[i] <= f < t[i + 1]); q[k] = v[i] + (v[i + 1] - v[i]) * ease((f - t[i]) / (t[i + 1] - t[i]))
        return q
    return at


def body(q):
    one = lambda k: float(np.atleast_1d(q[k])[0]); out = {}; sq = one('squash'); out['cloud'] = (V((0, 0, q['cloud'][2])), turn(q['cloud'][0], q['cloud'][1]), 1.); out['head'] = (V((0, 0, one('up'))), turn(*q['head']), (1 + sq * .5, 1 + sq * .5, 1 - sq))
    n = one('nose'); out['nose'] = (V(), Quaternion(), n)
    for i, s in enumerate(KIDS):
        out['eye.' + s] = (V(), turn(-q['look'][1], 0, q['look'][0]), 1.); out['lid.' + s] = (V(), turn(q['lids'][i]), 1.); x = 1 if s == 'L' else -1; out['brow.' + s] = (V((0, -.1 * q["brows"][i], .72 * q["brows"][i])), turn(0, x * q['frown'][i]), 1.)
        hand = V(q[s]); out['hand.' + s] = (hand, turn(*q[s + 'r']), 1.); out['elbow.' + s] = (hand * .45 + V((x * .5, 0, -.12 * hand.length)), Quaternion(), 1.); out['leg.' + s] = (V(), turn(q['legs'][i]), 1.)
    out.update(grin(tuple(q['smile']), None, *q['lip'])); out['card'] = (V(), Quaternion(), one('card')); out['snack'] = (V(), Quaternion(), one('snack')); b = q['binos']; out['binos'] = (V(b[:3]), Quaternion(), float(b[3])); out['corn'] = (V((0, 0, one('corn'))), Quaternion(), 1.); out['bucket'] = (V(), turn(q['bucket'][0], q['bucket'][1]), 1.)
    return out


def swing(q, f, n, legs=9, cloud=.25, laps=1):
    """The life under everything: legs dangle, the cloud floats, its bolts step from one to the other."""
    a = tau * f / n * laps; q = dict(q); q['legs'] = np.array(q['legs']) + (legs * sin(a), legs * sin(a + 2.2)); q['cloud'] = np.array(q['cloud']) + (.6 * sin(a + 1), .8 * sin(a), cloud * sin(a)); p = body(q)
    for i in range(3): p['bolt_%d' % (i + 1)] = (V(), Quaternion(), (1, 1, 1 + .12 * sin(a * 3 + i * 2.1)))
    return p


def blink(f, *at):
    """Lids that shut for a moment at these frames."""
    c = max((max(0, 1 - abs(f - a) / 3.5) for a in at), default=0); return c


def peek(f):
    a = tau * f / 120; q = keys({'look': [(0, (0, 0))]}, GLASSES)(f); yaw = 17 * sin(a); q.update(head=(2 + 1.5 * sin(2 * a), 2 * sin(a), yaw), binos=(0, 0, .25 * sin(2 * a), 1), brows=(1.3 + .4 * sin(3 * a), 1.3 + .4 * sin(3 * a + 1)), smile=(-.2, .1), lip=(0, .8), up=.25 * sin(2 * a))
    p = swing(q, f, 120, 4); r = turn(*q['head']); pivot = UP + V((0, 0, -9))                                   # his hands stay on the glasses while he turns
    for s in KIDS: h = UP + HAND[s] + V(q[s]); p['hand.' + s] = (pivot + r @ (h - pivot) + V((0, 0, q['up'])) - UP - HAND[s], r @ turn(*q[s + 'r']), 1.); o = p['hand.' + s][0]; p['elbow.' + s] = (o * .45 + V(((1.5 if s == 'L' else -1.5), 0, -2)), Quaternion(), 1.)
    return p


WAVE = dict(L=(1.6, -.6, 3.6), R=(-1.2, -.4, 2.6))
come_keys = keys({'L': [(0, GLASSES['L']), (12, (-1, 2, -4)), (24, WAVE['L']), (44, WAVE['L']), (60, ARM['L'])], 'Lr': [(0, GLASSES['Lr']), (12, (30, 0, 10)), (22, (0, -24, 0)), (28, (0, 26, 0)), (34, (0, -24, 0)), (40, (0, 26, 0)), (47, (0, 0, 0)), (60, ARM['Lr'])], 'R': [(0, GLASSES['R']), (14, (1, 1, 1)), (36, (0, 0, 2)), (60, DIP['R'])], 'Rr': [(0, GLASSES['Rr']), (14, (0, 0, 0)), (36, (0, 0, 0)), (52, (150, 0, 0)), (60, DIP['Rr'])],
    'binos': [(0, (0, 0, 0, 1)), (8, (0, -.8, -5, .9)), (15, (0, 1, -11, .5)), (18, (0, 6, -11, .001)), (22, N0['binos'])], 'head': [(0, (2, 0, 0)), (16, (-5, 0, 0)), (34, (3, 5, 4)), (48, (3, -3, -3)), (60, (0, 0, 0))], 'brows': [(0, (1.3, 1.3)), (18, (1.2, 1.2)), (60, (.35, .35))], 'smile': [(0, (-.2, .1)), (18, (.5, .5)), (48, (.5, .5)), (60, (0, 0))], 'lip': [(0, (0, .8)), (18, (.3, -.6)), (48, (.3, -.5)), (60, (0, .7))], 'up': [(0, 0), (12, -.6), (20, .8), (30, 0)]}, {})
def come(f): q = come_keys(f); c = blink(f, 14, 50); q['lids'] = (-58 + 106 * c,) * 2; return swing(q, f, 60, 9)


watch_keys = keys({'R': [(0, DIP['R']), (10, (.6, 2.2, -2.8)), (22, (2.5, -2.4, -.4)), (32, BITE['R']), (38, BITE['R']), (52, (2.6, -1.6, 0)), (64, DIP['R'])], 'Rr': [(0, DIP['Rr']), (10, (175, 0, 0)), (22, (70, 30, 0)), (32, BITE['Rr']), (38, BITE['Rr']), (52, (60, 20, 0)), (64, DIP['Rr'])], 'snack': [(9, .001), (11, 1), (35, 1), (39, .001)], 'smile': [(0, (0, 0)), (22, (0, 0)), (31, (-.7, 0)), (40, (.1, .2)), (72, (.1, .2)), (88, (0, 0))],
    'lip': [(0, (0, .7)), (22, (0, .7)), (30, (.35, -.5)), (38, (0, 1.8)), (43, (0, .9)), (48, (0, 1.85)), (53, (0, 1)), (58, (0, 1.85)), (63, (0, 1.1)), (69, (0, 1.85)), (80, (0, .7))], 'brows': [(0, (.35, .35)), (28, (.9, .9)), (40, (.4, .4)), (52, (.8, .1)), (76, (.8, .1)), (90, (.35, .35))], 'corn': [(0, 0), (8, 0), (11, .5), (16, 0)]}, ARM)
def watch(f):
    q = watch_keys(f); a = tau * f / 96; c = blink(f, 44, 82); q['look'] = (13 * sin(a), 5 * sin(2 * a)); q['head'] = (1.5 * sin(2 * a), 2.5 * sin(a), 5 * sin(a)); q['lids'] = (-58 + 106 * c,) * 2; q['nose'] = 1 + .05 * sin(4 * a); return swing(q, f, 96, 10)


ooh_keys = keys({**{k: [(0, SAT[k]), (9, CHEEKS[k]), (31, CHEEKS[k]), (45, SAT[k])] for k in SAT}, 'smile': [(0, (0, 0)), (8, (-1.55, .3)), (31, (-1.45, .3)), (45, (0, 0))], 'lip': [(0, (0, .7)), (8, (.55, -.9)), (31, (.5, -.7)), (45, (0, .7))], 'lids': [(0, (-58, -58)), (6, (-80, -80)), (32, (-78, -78)), (45, (-58, -58))], 'brows': [(0, (.35, .35)), (7, (1.7, 1.7)), (31, (1.5, 1.5)), (45, (.35, .35))], 'frown': [(0, (7, 7)), (7, (17, 17)), (31, (17, 17)), (45, (7, 7))], 'head': [(0, (0, 0, 0)), (4, (-5, 0, 0)), (10, (8, 0, 0)), (31, (7, 0, 0)), (45, (0, 0, 0))], 'up': [(0, 0), (4, -.5), (10, 1.1), (31, .9), (45, 0)], 'nose': [(0, 1), (8, 1.15), (31, 1.1), (45, 1)]}, SAT)
def ooh(f): q = ooh_keys(f); a = 0 if not 9 < f < 32 else 1; q['head'] = np.array(q['head']) + (0, 2.2 * a * sin(f * 1.5) * sin(pi * (f - 9) / 23), 0); return swing(q, f, 45, 10)


HOLD = {**DIP, **SHOW, 'card': 1, 'smile': (.45, .35), 'lip': (.1, .2)}
score_keys = keys({'L': [(0, ARM['L']), (9, (-1.5, .2, .6)), (19, (-1.5, .2, .6)), (27, (3.0, 5.5, -7)), (34, (1.0, -.6, 1.6)), (39, (1.0, -.4, -1.9)), (45, SHOW['L'])], 'Lr': [(0, ARM['Lr']), (9, (0, -50, 30)), (19, (0, -50, 30)), (27, (0, 30, 0)), (34, (0, -8, -6)), (39, (0, 5, -6)), (45, SHOW['Lr'])], 'card': [(0, .001), (26, .001), (31, 1)], 'look': [(0, (0, 0)), (8, (14, 22)), (19, (-12, 24)), (28, (0, 0)), (45, (0, 0))], 'head': [(0, (0, 0, 0)), (9, (-4, -7, 5)), (19, (-4, 6, -5)), (27, (5, 0, 4)), (34, (-6, 0, 0)), (45, (0, 0, 0))], 'smile': [(0, (0, 0)), (9, (-.9, -.1)), (21, (-.9, -.1)), (34, (.6, .5)), (45, HOLD['smile'])], 'lip': [(0, (0, .7)), (9, (-.1, 1.7)), (21, (-.1, 1.7)), (34, (.3, -.7)), (45, HOLD['lip'])], 'brows': [(0, (.35, .35)), (9, (1.4, -.1)), (19, (-.1, 1.4)), (28, (.2, .2)), (34, (1.4, 1.4)), (45, (.35, .35))], 'up': [(0, 0), (27, -.7), (34, .9), (40, -.2), (45, 0)]}, DIP)
def score(f): q = score_keys(f); return swing(q, f, 45, 10)


def wait(f):
    q = {**N0, **HOLD}; a = tau * f / 96; c, w = blink(f, 24), blink(min(f, 62) if f < 66 else f - 4, 62); q['lids'] = (-58 + 106 * max(c, w), -58 + 106 * c); q['brows'] = (.35 - .8 * w, .35 + .7 * w); q['smile'] = (.45, .35 + .15 * w); q['L'] = np.array(SHOW['L']) + (0, 0, .4 * sin(2 * a)); q['Lr'] = np.array(SHOW['Lr']) + (0, 4 * sin(a), 0); q['head'] = (1.2 * sin(2 * a), 3 * sin(a), 0); q['corn'] = 0; return swing(q, f, 96, 10)


laugh_keys = keys({'R': [(0, DIP['R']), (9, (-1, 1, 5)), (15, (.6, 1.6, -1.6)), (22, (-1, 1, 5)), (28, (.6, 1.6, -1.6)), (35, (-1, 1, 5)), (41, (.6, 1.6, -1.6)), (50, (-1, .6, 3.2)), (62, (0, 0, 2)), (75, DIP['R'])], 'Rr': [(0, DIP['Rr']), (9, (30, 0, 0)), (15, (95, 0, 0)), (22, (30, 0, 0)), (28, (95, 0, 0)), (35, (30, 0, 0)), (41, (95, 0, 0)), (50, (20, 0, 0)), (62, (120, 0, 0)), (75, DIP['Rr'])], 'corn': [(0, 0), (15, 0), (18, 1.7), (25, 0), (28, 0), (31, 1.9), (38, 0), (41, 0), (44, 1.9), (51, 0)], 'bucket': [(0, (0, 0)), (15, (0, 0)), (17, (0, -7)), (24, (0, 0)), (28, (0, 0)), (30, (0, 7)), (37, (0, 0)), (41, (0, 0)), (43, (0, -7)), (50, (0, 0))],
    'head': [(0, (0, 0, 0)), (8, (-13, 0, 0)), (54, (-10, 0, 0)), (75, (0, 0, 0))], 'lids': [(0, (-58, -58)), (7, (46, 46)), (55, (46, 46)), (64, (-58, -58))], 'brows': [(0, (.35, .35)), (8, (.9, .9)), (55, (.9, .9)), (68, (.35, .35))], 'frown': [(0, (7, 7)), (8, (16, 16)), (55, (16, 16)), (68, (7, 7))], 'smile': [(0, HOLD['smile']), (8, (.9, .7)), (55, (.9, .7)), (75, HOLD['smile'])], 'lip': [(0, HOLD['lip']), (8, (.7, -1.0)), (55, (.6, -.8)), (75, HOLD['lip'])]}, HOLD)
def laugh(f):
    q = laugh_keys(f); k = ease(f / 8) * (1 - ease((f - 54) / 14)); b = abs(sin(pi * f / 6.5)); q['up'] = .9 * k * b; q['squash'] = .035 * k * (1 - 2 * b); q['L'] = np.array(q['L']) + (0, 0, 1.2 * k * b); q['Lr'] = np.array(q['Lr']) + (0, 7 * k * sin(tau * f / 13), 0); q['lip'] = np.array(q['lip']) + (0, .55 * k * (1 - b)); q['legs'] = (30 * k * sin(tau * f / 13), -30 * k * sin(tau * f / 13)); return swing(q, f, 75, 10)


CLIPS = [('Cheese_Peek', 120, peek, True), ('Cheese_Come', 60, come, False), ('Cheese_Watch', 96, watch, True), ('Cheese_Ooh', 45, ooh, False), ('Cheese_Score', 45, score, False), ('Cheese_Laugh', 75, laugh, False), ('Cheese_Wait', 96, wait, True)]
def cheese_clips(rig):
    for c in CLIPS: clip(rig, *c)
