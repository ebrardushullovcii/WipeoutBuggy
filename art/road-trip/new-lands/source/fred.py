"""Red Light Fred, the boss of the city: a traffic light that has been red since 1987. python3 fred.py builds ../bosses/fred.glb, python3 fred.py look out.jpg Clip:frame[:step] ... takes pictures."""
import sys
from bosskit import *
CREAM, GOLD, GOLD2, DARK, NAVY, RED, GREEN, GLOVE, CHROME, SKY, TIN = 'fff0d2', 'ffb61e', 'e2920c', '2b2f40', '28376e', 'ff2f25', '2fdd72', 'fff8ea', 'dfe6f2', '6cc4f5', '565d72'
HIP, KNEE, ANKLE = 2.7, 1.65, .7
B = dict(root=((0, 0, 0), None), all=((0, 0, 0), 'root'), hips=((0, 0, HIP), 'all'), body=((0, 0, HIP + .3), 'hips'), jaw=((0, -1.5, 4.55), 'body'), brow=((0, -1.3, 11.35), 'body'), head=((0, 0, 12.1), 'body'), tache=((0, -1.9, 6.55), 'body'))
for s, x in (('L', 1), ('R', -1)):
    B[f'lid_{s}'] = ((x * .82, -1.55, 9.85), 'body'); B[f'thigh_{s}'] = ((x * 1.05, 0, HIP), 'hips'); B[f'shin_{s}'] = ((x * 1.05, 0, KNEE), f'thigh_{s}'); B[f'shoe_{s}'] = ((x * 1.05, 0, ANKLE), f'shin_{s}')
    B[f'arm_{s}'] = ((x * 2.35, 0, 7.7), 'body'); B[f'fore_{s}'] = ((x * 3.75, 0, 6.4), f'arm_{s}'); B[f'hand_{s}'] = ((x * 4.0, -.2, 4.75), f'fore_{s}')


def glove(m, x, at, spread=0.):
    m.push(at); m.cyl(.44, .34, (0, 0, -.1), col=NAVY, seg=14, bevel=.08); m.ball(.58, (0, -.05, -.5), GLOVE, seg=14, rings=10, scale=(1, .8, 1.05))
    for i, a in enumerate((-26, -2, 22)): m.push((0, -.05, -.62), (0, a, 0)); m.tube([(0, 0, -.2), (0, 0, -.72), (0, -.04, -.98)], .2, GLOVE, seg=8); m.pop()
    m.tube([(-x * .35, -.15, -.35), (-x * .72, -.3, -.55), (-x * .8, -.34, -.8)], .19, GLOVE, seg=8); m.pop()


def parts(step):
    P = {b: Model(b, shade=False) for b in B}; hurt = step >= 1; bad = step >= 2; wreck = step == 3
    m = P['hips']; m.cyl(1.35, .8, (0, 0, HIP - .25), col=DARK, seg=18, bevel=.15); m.ring(1.38, .12, (0, 0, HIP + .2), col=GOLD, seg=18, sides=6)
    for s, x in (('L', 1), ('R', -1)):
        X = x * 1.05; m = P[f'thigh_{s}']; m.cyl(.42, HIP - KNEE, (X, 0, KNEE), col=NAVY, seg=12)
        m = P[f'shin_{s}']; m.ball(.46, (X, 0, KNEE), NAVY, seg=14, rings=9); m.cyl(.44, KNEE - ANKLE, (X, 0, ANKLE), col=DARK, mat='shine', seg=12, bevel=.05); m.ring(.47, .1, (X, 0, 1.45), col=GOLD, seg=14, sides=6)
        m = P[f'shoe_{s}']; m.ball(.66, (X, -.5, .4), DARK, 'shine', 16, 10, scale=(.95, 1.55, .66)); m.ball(.5, (X, .2, .6), DARK, 'shine', 14, 9); m.box((1.1, 1.9, .16), (X, -.5, .08), col='14161f', bevel=.06)
    m = P['body']; m.box((4.3, 2.7, 8.7), (0, 0, 7.55), col=GOLD, mat='shine', bevel=.55); m.box((5.5, .34, 9.4), (0, .7, 7.6), col=DARK, bevel=.4)                                     # the box, with the black board behind it
    for i in range(7): m.box((5.1, .1, .28), (0, .9, 4.2 + i * 1.15), col=TIN, bevel=.05)
    for x in (-1, 1): [m.cyl(.14, .12, (x * 1.9, -1.36, z), (90, 0, 0), GOLD2, 'shine', 8) for z in (3.7, 11.4)]
    # Red is where his eyes are, yellow is his nose, and green is a mouth that never lights up
    m.disc(1.72, .3, (0, -1.3, 9.85), col='8e1712' if not wreck else '3a1a1c', side=DARK, mat='shine', seg=32); m.ring(1.74, .18, (0, -1.4, 9.85), (90, 0, 0), DARK, seg=32, sides=8)
    m.disc(1.25, .3, (0, -1.3, 7.2), col='c77a0a', side=DARK, mat='shine', seg=28); m.ring(1.27, .16, (0, -1.4, 7.2), (90, 0, 0), DARK, seg=28, sides=8); m.ball(.82, (0, -1.65, 7.3), 'ffb63a', 'shine', 18, 12, scale=(1.1, 1.05, .95))
    m.disc(1.4, .3, (0, -1.3, 4.65), col='0e3a22', side=DARK, seg=30); m.ring(1.42, .17, (0, -1.4, 4.65), (90, 0, 0), DARK, seg=30, sides=8); [m.box((.46, .26, .42), (-.78 + i * .52, -1.5, 5.4 - .12 * abs(i - 1.5) ** 1.6), col='fff6e2', bevel=.1) for i in range(4)]; m.ball(.66, (0, -1.42, 4.1), 'ff6f86', scale=(1.2, .4, .55))
    for s, x in (('L', 1), ('R', -1)):
        m.eye(.84, (x * .82, -1.35, 9.85), look=(-x * .2, -.1), iris=RED); k = P[f'lid_{s}']; k.push((x * .82, -1.35, 9.85), (-50, 0, 0)); k.ball(.9, col=GOLD2, mat='shine', seg=16, rings=7, cut=.0001); k.pop()
    m = P['brow']; k = 10                                                                              # the hood over his eyes is his eyebrow
    pts = [(1.95 * cos(radians(a)), -y, 9.85 + 1.95 * sin(radians(a))) for y in (1.25, 2.7) for a in np.linspace(22, 158, k)]; inner = [(p[0] * .92, p[1], 9.85 + (p[2] - 9.85) * .92) for p in pts]
    F = [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)]; n = len(pts); m.add(pts + inner, F + [tuple(n + j for j in f[::-1]) for f in F] + [(i + k, i + 1 + k, n + i + 1 + k, n + i + k) for i in range(k - 1)] + [(0, k, n + k, n), (2 * k - 1, k - 1, n + k - 1, n + 2 * k - 1)], DARK)
    m = P['tache']; [m.tube([(0, -2.1, 6.32), (x * .6, -2.15, 6.2), (x * 1.25, -2.0, 6.3), (x * 1.72, -1.85, 6.75)], [.3, .38, .28, .08], '7a4326', seg=10) for x in (-1, 1)]
    m = P['jaw']; m.tube([(1.15 * cos(radians(a)), -1.65 - .12 * abs(sin(radians(a))), 4.75 + 1.2 * sin(radians(a))) for a in np.linspace(195, 345, 11)], .24, GOLD, 'shine', 8); [m.box((.42, .22, .34), (-.27 + i * .54, -1.6, 3.94), col='fff6e2', bevel=.09) for i in range(2)]
    m = P['head']                                                                                      # the cap of somebody who is in charge
    m.cyl(1.9, .7, (0, 0, 11.9), col=NAVY, seg=26, bevel=.1); m.lathe([(1.95, 0), (2.5, .55), (2.45, .95), (1.6, 1.3), (0, 1.38)], NAVY, seg=26, at=(0, .05, 12.55)); m.ring(1.93, .13, (0, 0, 12.08), col=GOLD, seg=26, sides=6); m.ball(1.75, (0, -1.2, 11.95), DARK, 'shine', 22, 8, scale=(1, 1, .16)); m.star(.66, .3, (0, -2.1, 13.0), (-18, 0, 0), GOLD)
    if not bad: m.cyl(.3, .26, (0, 0, 13.85), col=DARK, seg=12); m.ball(.48, (0, 0, 14.2), SKY, 'glow', 14, 9)
    else: m.tube([(0, 0, 13.8), (.2, 0, 14.2), (.05, .1, 14.5), (.35, 0, 14.8)], .07, CHROME, 'shine', 6)
    for s, x in (('L', 1), ('R', -1)):
        m = P[f'arm_{s}']; m.ball(.66, (x * 2.35, 0, 7.7), GOLD, 'shine', 16, 10); m.tube([(x * 2.35, 0, 7.7), (x * 3.2, 0, 7.35), (x * 3.75, 0, 6.4)], .36, NAVY, seg=10); m.box((.95, .9, .2), (x * 2.5, 0, 8.3), (0, x * 18, 0), GOLD, bevel=.08)
        m = P[f'fore_{s}']; m.ball(.42, (x * 3.75, 0, 6.4), NAVY, seg=14, rings=9); m.tube([(x * 3.75, 0, 6.4), (x * 3.95, -.1, 5.6), (x * 4., -.2, 4.75)], .33, NAVY, seg=10); glove(P[f'hand_{s}'], x, (x * 4., -.2, 4.75))
    m = P['hand_R']; m.push((-4., -.55, 3.95), (78, 0, 0)); m.cyl(.13, 3.6, (0, 0, -.7), col=CREAM, seg=8); m.push((0, 0, 4.3)); m.add([(1.75 * cos(tau * (i + .5) / 8), y, 1.75 * sin(tau * (i + .5) / 8)) for y in (-.14, .14) for i in range(8)], [tuple(range(8)), tuple(range(15, 7, -1))] + [((i + 1) % 8, i, i + 8, (i + 1) % 8 + 8) for i in range(8)], CREAM); m.add([(1.55 * cos(tau * (i + .5) / 8), y, 1.55 * sin(tau * (i + .5) / 8)) for y in (-.19, .19) for i in range(8)], [tuple(range(8)), tuple(range(15, 7, -1))] + [((i + 1) % 8, i, i + 8, (i + 1) % 8 + 8) for i in range(8)], 'd4222a', 'shine'); m.text('STOP', .95, (0, -.2, 0), col=CREAM, wide=2.5); m.text('STILL', .7, (0, .2, 0), (0, 0, 180), CREAM, wide=2.5); m.pop(); m.pop()
    m = P['body']; note = lambda at, rot, c=CREAM: (m.box((.9, .06, 1.2), at, rot, c, bevel=.03), m.box((.6, .1, .1), (at[0], at[1] - .01, at[2] + .2), rot, 'd4222a', bevel=.02))
    if hurt: note((1.6, -1.42, 8.1), (0, 12, 0)); note((-1.65, -1.42, 5.9), (0, -16, 0)); [m.tube([(-.2, -1.47, 10.9), (-.45, -1.47, 10.5), (-.15, -1.47, 10.2)], .05, 'fff6e2', seg=5) for _ in (0,)]; m.box((1.3, .12, .4), (1.5, -1.4, 3.6), (0, -30, 0), 'f0c396', bevel=.06); m.box((1.3, .12, .4), (1.5, -1.42, 3.6), (0, 60, 0), 'f0c396', bevel=.06)
    if bad: note((-1.5, -1.43, 8.6), (0, 24, 0), 'bfe4ff'); note((1.72, -1.43, 6.1), (0, -9, 0), 'ffd3e4'); m.tube([(x, -1.48, z) for x, z in ((.3, 8.4), (.05, 8.0), (.5, 7.8), (.2, 6.4))], .05, DARK, seg=5); [m.tube([(x * 2.2 + .16 * cos(k * 1.3), -.6 - .05 * k, 10.6 + .16 * k) for k in range(8)], .05, CHROME, 'shine', 5) for x in (-1, 1)]
    if wreck:
        rnd = random.Random(5)
        for i in range(16): a = rnd.uniform(0, tau); r = rnd.uniform(2.6, 6.); k = P['root']; k.push((r * cos(a), r * sin(a) - 1, .1), (rnd.uniform(-12, 12), rnd.uniform(-12, 12), rnd.uniform(0, 360))); k.box((1.1, .8, .05), col=(CREAM, 'bfe4ff', 'ffd3e4')[i % 3], bevel=.02); k.box((.7, .12, .07), (0, .15, 0), col='d4222a', bevel=.02); k.pop()
    return {b: m for b, m in P.items() if m.v}


# ---------------------------------------------------------------- clips. Turns in degrees, X forward is negative for every part, see flip().
def arms(up=0., out=0., bend=0., l=None, r=None):
    q = {}
    for s, x in (('L', 1), ('R', -1)): u, o, b, h = (l if s == 'L' else r) or (up, out, bend, 0); q[f'arm_{s}'] = ((-u, -x * o, 0),); q[f'fore_{s}'] = ((-b, 0, 0),); q[f'hand_{s}'] = ((-h, 0, 0),)
    return q
def eyes(q, shut=0., frown=0.): q['lid_L'] = q['lid_R'] = ((-shut * 115, 0, 0),); q['brow'] = ((-frown * 20, 0, 0), (0, 0, -.35 * frown)); return q
def both(q, **more):
    for b, v in more.items(): q[b] = v
    return q
def run(f):                                                                                            # he marches
    w = tau * (f - 1) / 30; q = arms(l=(52 * sin(w), 8, 26 + 16 * max(0, sin(w)), 0), r=(-44 * sin(w) + 22, 10, 62, 20))
    for s, d in (('L', pi), ('R', 0)): a = sin(w + d); u = max(0., a); q[f'thigh_{s}'] = ((-62 * u + 26 * max(0., -a), 0, 0),); q[f'shin_{s}'] = ((40 * u ** 2 + 14 * max(0., cos(w + d)), 0, 0),); q[f'shoe_{s}'] = ((16 * u, 0, 0),)
    q['hips'] = ((0, 4 * sin(w), 7 * sin(w)), (.2 * sin(w), 0, .3 * abs(cos(w)) - .1)); q['body'] = ((-4 - 3 * abs(cos(w)), -5 * sin(w), 0),); q['head'] = ((4 * cos(w * 2), 5 * sin(w - .7), 0), (0, 0, .25 * max(0, -cos(w * 2)))); q['tache'] = ((0, 7 * sin(w * 2), 0),); q['jaw'] = ((-5 - 5 * abs(sin(w)), 0, 0),); return eyes(q, 0, .5 + .3 * sin(w * 2))
def idle(f):                                                                                           # taps his foot and looks at the time that isn't there
    w = tau * (f - 1) / 60; t = max(0, sin(w * 4)) * (sin(w) > -.2); q = arms(l=(12 + 3 * sin(w), 34, 76, -20), r=(26 + 4 * sin(w), 12, 52, 20)); q['shoe_L'] = ((-22 * t, 0, 0),); q['body'] = ((-2, 3 * sin(w), 5 * sin(w)),); q['hips'] = ((0, -2 * sin(w), 0), (.14 * sin(w), 0, .05 * sin(w * 2) - .05)); q['head'] = ((0, 4 * sin(w - .7), 0),); q['tache'] = ((0, 5 * sin(w * 3), 0),); q['jaw'] = ((-3, 0, 0),); return eyes(q, .0 if f < 50 else .9 * hop((f - 50) / 8), .25 + .25 * sin(w))
def attack(f):                                                                                         # the sign comes down on frame 24
    u = keys(f, (1, 26), (14, 150), (20, 154), (24, 44), (32, 42), (45, 26)); q = arms(l=(keys(f, (1, 12), (15, -40), (24, 30), (45, 12)), 30, 40, 0), r=(u, 4, keys(f, (1, 52), (14, 40), (24, 4), (45, 52)), keys(f, (1, 20), (14, -40), (24, -26), (45, 20)))); k = keys(f, (14, 0), (24, 1), (32, .9), (45, 0))
    for s in 'LR': q[f'thigh_{s}'] = ((-32 * k, 0, 0),); q[f'shin_{s}'] = ((54 * k, 0, 0),); q[f'shoe_{s}'] = ((-22 * k, 0, 0),)
    return eyes(both(q, body=((keys(f, (1, -2), (15, 18), (24, -34), (32, -30), (45, -2)), 0, keys(f, (1, 0), (15, -16), (24, 12), (45, 0))),), hips=((0, 0, 0), (0, 0, keys(f, (1, 0), (15, .2), (24, -.45), (32, -.4), (45, 0)))), jaw=((-keys(f, (1, 4), (14, 30), (26, 36), (45, 4)), 0, 0),), head=((keys(f, (1, 0), (20, 8), (24, -14), (45, 0)), 0, 0), (0, 0, keys(f, (20, 0), (27, .7), (34, 0))))), 0, .9)
def hit(f): k = keys(f, (1, 0), (4, 1), (15, 0)); return eyes(both(arms(20 + 50 * k, 12 + 34 * k, 40), body=((16 * k, 6 * k, 0),), head=((14 * k, 0, 9 * k), (0, 0, .9 * k)), jaw=((-30 * k - 3, 0, 0),), tache=((0, 14 * k, 0),)), .6 * k, -.6 * k)
def stop(k, w=0.):                                                                                     # the hand up: nobody moves
    q = arms(l=(92 * k + 12 * (1 - k), 10 + 24 * (1 - k), 76 * (1 - k) + 4, 76 * k + 3 * sin(w)), r=(26 + 62 * k + 7 * sin(w * 2) * k, 12 + 14 * k, 52 - 14 * k, 20 - 42 * k + 8 * sin(w * 2) * k)); q['body'] = ((-9 * k, 2 * sin(w) * k, -12 * k),); q['hips'] = ((0, 0, 0), (0, -.3 * k, -.1 * k + .05 * sin(w * 2) * k)); q['thigh_L'] = ((-26 * k, 0, 0),); q['shin_L'] = ((18 * k, 0, 0),); q['thigh_R'] = ((16 * k, 0, 0),); q['jaw'] = ((-k * (20 + 12 * sin(w * 2)), 0, 0),); q['head'] = ((0, 5 * sin(w) * k, 0),); q['tache'] = ((0, 8 * sin(w * 2) * k, 0),); return eyes(q, 0, k)
def call(f): return stop(ease((f - 1) / 14))
def loop(f): return stop(1, tau * (f - 1) / 30)
def close(f): return stop(1 - ease((f - 1) / 14))
def entrance(f):                                                                                       # up out of a manhole, a salute, and everybody waits
    z = keys(f, (1, -15), (24, .9), (30, 0)); k = keys(f, (36, 0), (48, 1), (70, 1), (80, 0)); g = keys(f, (80, 0), (92, 1), (104, 1), (112, 0)); q = stop(g)
    if f < 82: q = arms(l=(12 + 20 * (f < 30), 34, 76, -20), r=(26 + 20 * (f < 30), 12, 52, 20)); q['arm_L'] = ((-12 - 108 * k, -34 - 26 * k, 0),); q['fore_L'] = ((-76 - 58 * k, 0, 46 * k),); q['hand_L'] = ((20 - 20 * k, 0, 0),)
    sq = keys(f, (26, 0), (31, 1), (40, 0)); q['hips'] = ((0, 0, keys(f, (1, 720), (28, 0))), (0, 0, z - .4 * sq)); q['head'] = ((0, 0, 0), (0, 0, keys(f, (22, 0), (30, 1.5), (38, 0)))); q.setdefault('jaw', ((-4, 0, 0),))
    for s in 'LR':
        if sq > 0: q[f'thigh_{s}'] = ((-30 * sq, 0, 0),); q[f'shin_{s}'] = ((52 * sq, 0, 0),); q[f'shoe_{s}'] = ((-22 * sq, 0, 0),)
    return eyes(q, 0, .3 + .6 * g)
def stunned(f): w = tau * (f - 1) / 60; q = arms(-4, 8, 8); return eyes(both(q, body=((-16 + 3 * sin(w * 2), 8 * sin(w), 0),), hips=((0, 3 * sin(w), 0), (.25 * sin(w), 0, -.25)), head=((-6, 9 * sin(w - .5), 24 * sin(w)), (0, 0, .2 + .15 * sin(w * 2))), jaw=((-32, 0, 0),), tache=((0, 10 * sin(w * 2), 0),), thigh_L=((-20, 0, 0),), shin_L=((36, 0, 0),), shoe_L=((-16, 0, 0),), thigh_R=((-20, 0, 0),), shin_R=((36, 0, 0),), shoe_R=((-16, 0, 0),)), .5 + .1 * sin(w), -.8)
def cheer(f): w = tau * (f - 1) / 30; q = arms(l=(150 + 16 * sin(w * 2), 20, 14, 0), r=(150 - 16 * sin(w * 2), 20, 14, 10)); return eyes(both(q, hips=((0, 6 * sin(w), 0), (0, 0, .35 * abs(sin(w)))), jaw=((-34, 0, 0),), head=((6, 8 * sin(w), 0), (0, 0, .5 * abs(sin(w))))), .1, -.4)
def wipeout(f):                                                                                        # every light at once, then he spins and falls, and the tickets come down
    sh = keys(f, (1, 0), (8, 1), (30, 1), (40, 0)); t = keys(f, (26, 0), (56, 1080)); fall = keys(f, (54, 0), (68, 1), (74, .94), (80, 1)); q = arms(keys(f, (1, 20), (12, 130), (30, 80), (56, 60), (68, 150), (90, 96)), keys(f, (12, 20), (34, 80), (56, 80), (70, 40)), 10)
    q['all'] = ((86 * fall + 4 * sh * sin(f * 2.1), 5 * sh * sin(f * 2.7), 0), (0, -2.1 * fall, 1.6 * fall + .25 * sh * abs(sin(f)))); q['hips'] = ((0, 0, t + 10 * sh * sin(f * 1.3)),); q['jaw'] = ((-44, 0, 0),); q['head'] = ((0, 0, 0), (0, 0, keys(f, (54, 0), (64, 2.2), (78, .3)))); q['tache'] = ((0, 16 * sin(f * .7) * (1 - fall * .8), 0),)
    for s, x in (('L', 1), ('R', -1)): k = fall * (1 if f < 92 else .5 + .5 * keys(f, (92, 1), (108, 0))); q[f'thigh_{s}'] = ((-50 * k + 26 * fall * sin(f * .5 + x) * (f < 108), 0, 0),); q[f'shin_{s}'] = ((34 * k, 0, 0),)
    return eyes(q, keys(f, (1, 0), (104, 0), (116, .9)), -.9)
def flip(pose):
    def turned(f):
        q = pose(f)
        for b in ('all', 'body', 'head', 'jaw', 'lid_L', 'lid_R', 'brow'):
            if b in q: t, *more = q[b]; q[b] = ((-t[0], t[1], t[2]), *more)
        return q
    return turned
CLIPS = {'Run': (30, True, run), 'Idle': (60, True, idle), 'Attack': (45, False, attack), 'Hit': (15, False, hit), 'Entrance': (112, False, entrance), 'Block': (15, False, call), 'Block_Loop': (30, True, loop), 'Doors_Close': (15, False, close), 'Stunned': (60, True, stunned), 'Cheer': (30, True, cheer), 'Wipeout': (140, False, wipeout)}


def build():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    b = Boss('fred', 'FR', B); [b.step(n, parts(n)) for n in range(4)]; b.picture(); return b.rig({n: (a, l, flip(p)) for n, (a, l, p) in CLIPS.items()})


if __name__ == '__main__': show(build, 'fred', sys.argv)
