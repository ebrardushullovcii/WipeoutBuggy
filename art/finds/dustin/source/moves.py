"""How Dustin moves. Every function takes a time in frames, starting at 0, and gives a pose for the rig: {bone: dict(r=degrees, t=metres, s=size)}. Everything happens on the spot: hopping on the car and flying off is up to the game."""
from dustin import *
import importlib.util
_s = importlib.util.spec_from_file_location('wildlife_kit', os.path.join(ART, 'wildlife', 'source', 'kit.py')); wk = importlib.util.module_from_spec(_s); _s.loader.exec_module(wk)
class Bare(wk.Rig):
    """The rig's sums without anything in Blender."""
    def __init__(s, bones): s.bones = {b: (V(h), p) for b, (h, p) in bones.items()}
R = Bare(BONES)


def trunk(q, pitch, side=(0,) * (SEG + 1), fat=(0,) * (SEG + 1), base=0):
    """The hose by the direction of every joint: 0 is straight ahead, 90 is up, -90 is down. side: to his left. fat: how much thicker each one is. base: how far the whole body leans."""
    was = base; aside = 0; size = 1
    for i, n in enumerate(['hose%d' % k for k in range(1, SEG + 1)] + ['nozzle']):
        z = 1 + fat[i]; q[n] = dict(r=(-(pitch[i] - was), 0, side[i] - aside), s=(z / size, 1, z / size)); was, aside, size = pitch[i], side[i], z
    return q
def face(q, look=(0, 0), shut=0, wide=0):
    """look: to his left and up, in degrees. shut: 0 open, 1 closed. wide: the eyes pop out."""
    for n in 'LR':
        q['eye.' + n] = dict(r=(-look[1], 0, look[0]), s=1 + .16 * wide, t=(0, -.03 * wide, 0)); q['lid.' + n] = dict(r=(96 * shut - 14 * wide, 0, 0), s=1 + .10 * wide)
    return q
def tail(q, up, wag, a): q.update({'cord%d' % (i + 1): dict(r=(up[i], 0, wag * sin(a - i * .9))) for i in range(3)}); return q
def blink(t, at, long=5): return max(0, 1 - abs(t - at) / long * 2)


REST = (12, 24, 14, -8, -30, -50, -64, -74, -82)      # out in a bow and down, the trumpet over the sand
UP = (30, 62, 84, 93, 96, 95, 93, 91, 90)      # straight up into the air
IDLE, HOP, SUCK, BURP, FLY = 60, 18, 24, 36, 15


def stand(q):
    """Lifts him until the lowest of his four wheels just touches the ground."""
    D, _ = R.solve({'body': q['body']}); low = min((D['body'] @ V(p)).z for p in ((.23, -.25, 0), (-.23, -.25, 0), (.41, .16, .003), (-.41, .16, .003))); x, y, z = q['body'].get('t', (0, 0, 0)); q['body']['t'] = (x, y, z - low); return q
def rim(q):
    """How high the lowest point of the trumpet is."""
    D, _ = R.solve(q); y = HY - LONG * SEG - .262; return min((D['nozzle'] @ V((.275 * cos(a), y, HZ + .275 * sin(a)))).z for a in np.linspace(0, tau, 13))
def idle(t):
    """Sniffs the sand from one side to the other."""
    a = tau * t / IDLE; q = {}; sn = sin(a * 6) * .5 + .5; lean = -3 + 2 * sin(a); q['body'] = dict(t=(0, 0, .012 * sin(a * 2)), r=(-lean, 2.5 * sin(a), 0), s=(1 + .012 * sin(a * 2), 1 + .012 * sin(a * 2), 1 - .018 * sin(a * 2)))
    stand(q); lo, hi = -30, 40; want = .035 + .05 * sn      # up and down with every sniff, and never into the ground
    for _ in range(14):
        more = (lo + hi) / 2; trunk(q, [p + 3 * sin(a * 2 - i * .5) + more * max(0, 1 - i / 4) for i, p in enumerate(REST)], [34 * sin(a - i * .22) * i / SEG for i in range(SEG + 1)], [.05 * sn * (i / SEG) + .10 * max(0, sin(a * 3 - i * .9)) for i in range(SEG)] + [.07 * sn], lean)
        lo, hi = (more, hi) if rim(q) < want else (lo, more)
    face(q, (24 * sin(a - .35), -16), max(blink(t, 14), blink(t, 44)) * .98 + .12); q['ring'] = dict(r=(2 * sin(a * 2), 3 * sin(a), 4 * sin(a))); tail(q, (18, 16, 14), 26, a * 3)
    for s, n in ((1, 'L'), (-1, 'R')): q['wheel.' + n] = dict(r=(9 * sin(a) * s, 0, 0))
    return q


def suck(t):
    """The hose straight up, and one lump after the other goes down into him."""
    a = tau * t / SUCK; q = {}; j = sin(a * 6); q['body'] = dict(t=(.006 * j, 0, .02 * sin(a * 2)), r=(3 + 2 * sin(a * 2), 3 * sin(a), 1.5 * j), s=(1.06 + .05 * sin(a * 2), 1.06 + .05 * sin(a * 2), 1.0 - .05 * sin(a * 2)))
    stand(q); lump = [max(0, 1 - abs(((SEG - i) / SEG * 1.4 - t / SUCK * 2) % 1 - .5) * 4.6) for i in range(SEG + 1)]
    trunk(q, [p + 5 * sin(a * 2 - i * .6) for i, p in enumerate(UP)], [7 * sin(a - i * .5) * i / SEG for i in range(SEG + 1)], [.42 * x for x in lump[:SEG]] + [.12 + .08 * sin(a * 4)], -3 - 2 * sin(a * 2))
    face(q, (6 * sin(a * 2), 26), 0, 1 + .12 * j); q['ring'] = dict(t=(0, 0, .03 * sin(a * 2 + .8)), r=(3 * sin(a), 3 * cos(a), 0), s=(1.06 + .05 * sin(a * 2), 1.06 + .05 * sin(a * 2), 1)); tail(q, (62, 14, 6), 16, a * 4)
    for n in 'LR': q['wheel.' + n] = dict(r=(9 * j, 0, 0))
    return q


def hop(t):
    """Crouches, jumps, swings the hose up. The game carries him to the roof."""
    sq = K(t, (0, 0), (3, -.24), (6, .22), (12, .06), (15, -.20), (18, 0)); up = K(t, (3, 0), (13, 1)); q = {}; q['body'] = dict(r=(K(t, (0, 0), (3, 10), (7, -14), (13, 6), (18, 0)), 0, 0), s=(1 - sq * .5, 1 - sq * .5, 1 + sq))
    side = K(t, (0, 0), (8, 14), (18, 0)); trunk(q, [REST[i] + (UP[i] - REST[i]) * max(0, min(1, up * 1.5 - .5 * i / SEG)) for i in range(SEG + 1)], [side * i / SEG for i in range(SEG + 1)]); face(q, (0, K(t, (0, -10), (6, 26))), K(t, (0, .1), (3, .5), (5, 0)), K(t, (3, 0), (8, 1)))
    w = K(t, (0, 0), (4, -10), (9, 16), (18, 0)); q['ring'] = dict(t=(0, 0, .06 * w / 16)); tail(q, (18 + 44 * up, 16, 10), 0, 0)
    for n in 'LR': q['wheel.' + n] = dict(r=(-540 * K(t, (2, 0), (16, 1)), 0, 0))
    return R.blend(idle(0), q, min(1, t / 2)) if t < 2 else R.blend(q, suck(0), K(t, (14, 0), (18, 1)))


def full(t, size=1.0):
    """Round as a ball and rather proud of it. From suck to fly, by way of a burp on frame 14."""
    p = K(t, (0, 0), (9, 1), (12.5, 1.15), (14.5, -.35), (17, .15), (20, 0), (36, 0)); q = {}; q['body'] = dict(t=(0, 0, .02 * p), r=(K(t, (0, 0), (10, 13), (14.5, -17), (20, 4), (28, 0)), 0, 3 * shake(t, 14, 8 / 30, 3 / 30)), s=(1.05 + .26 * p, 1.05 + .26 * p, 1 + .10 * p))
    stand(q); drop = [K(t, (0, 0), (10, -16), (14, 6), (17, 0)) * i / SEG for i in range(SEG + 1)]; wave = [.75 * max(0, 1 - abs((SEG - i) - (SEG - K(t, (11, 0), (14.5, 9.5), soft=False))) / 1.8) if 11 < t < 15.5 else 0 for i in range(SEG + 1)]
    trunk(q, [p_ + d for p_, d in zip(UP, drop)], [10 * shake(t, 14, 5 / 30, 3 / 30) * i / SEG for i in range(SEG + 1)], [w + (.25 * K(t, (13, 0), (14.5, 1), (18, 0)) if i >= SEG - 1 else 0) for i, w in enumerate(wave)])
    face(q, (0, K(t, (0, 26), (8, 6), (14, 26), (20, 0))), K(t, (0, 0), (6, .45), (12, .92), (14, 0), (20, .1), (24, .55), (30, .5), (36, 0)), K(t, (0, 1), (6, 0), (13, 0), (14.5, 1.25), (20, .2), (36, 1)))
    q['ring'] = dict(t=(0, 0, .02 * p), s=(1.05 + .24 * p, 1.05 + .24 * p, 1)); tail(q, (62, 14, 6), 10 * K(t, (18, 0), (22, 1), (32, 0)), t * .9); return q
def burp(t): q = full(t); return R.blend(suck(0), q, t / 3) if t < 3 else R.blend(q, fly(0), K(t, (30, 0), (BURP, 1)))


def fly(t):
    """The air goes out of the hose, which whips around behind him."""
    a = tau * t / FLY; q = {}; q['body'] = dict(r=(0, 6 * sin(a * 2), 0), s=(1.10 + .05 * sin(a * 2), 1.10 + .05 * sin(a * 2), 1 - .05 * sin(a * 2)))
    trunk(q, [u - 20 + 34 * sin(a - i * .75) * (i + 1) / (SEG + 1) for i, u in enumerate(UP)], [34 * cos(a - i * .75) * (i + 1) / (SEG + 1) for i in range(SEG + 1)], [.10 * sin(a * 3 - i) + .1 for i in range(SEG + 1)])
    face(q, (20 * sin(a), 20 * cos(a)), 0, 1.15); q['ring'] = dict(r=(6 * sin(a), 6 * cos(a), 0)); tail(q, (20, 10, 10), 34, a)
    for s, n in ((1, 'L'), (-1, 'R')): q['wheel.' + n] = dict(r=(-360 * t / FLY, 0, 0))
    return q


# name, frames, function, loop
CLIPS = [('Dustin_Idle', IDLE, idle, True), ('Dustin_Hop', HOP, hop, False), ('Dustin_Suck_Loop', SUCK, suck, True), ('Dustin_Burp', BURP, burp, False), ('Dustin_Fly', FLY, fly, True)]
