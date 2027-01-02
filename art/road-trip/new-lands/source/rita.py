"""Rigged Rita, the boss of the amusement park: a claw machine that has never lost. python3 rita.py builds ../glb/bosses/rita.glb, python3 rita.py look out.jpg Clip:frame[:step] ... takes pictures."""
import sys
from bosskit import *
from park import CREAM, CORAL, TEAL, GOLD, VIOLET, PINK, NAVY, MINT, DARK, RED, SKY, BULBS, plush, duck
BODY, TRIM, CHROME, SHOE = '8a3fd0', GOLD, 'dfe6f2', 'e22c4c'
HIP, KNEE, ANKLE = 2.9, 1.75, .75
B = dict(root=((0, 0, 0), None), all=((0, 0, 0), 'root'), hips=((0, 0, HIP), 'all'), body=((0, 0, HIP + .3), 'hips'), jaw=((0, -2.2, 3.66), 'body'), head=((0, 0, 9.3), 'body'), hook=((0, 0, 9.0), 'body'), coin=((1.5, -2.2, 5.1), 'body'))
for s, x in (('L', 1), ('R', -1)):
    B[f'lid_{s}'] = ((x * 1.05, -1.75, 10.95), 'head'); B[f'thigh_{s}'] = ((x * 1.35, 0, HIP), 'hips'); B[f'shin_{s}'] = ((x * 1.35, 0, KNEE), f'thigh_{s}'); B[f'shoe_{s}'] = ((x * 1.35, 0, ANKLE), f'shin_{s}')
    B[f'arm_{s}'] = ((x * 2.75, 0, 7.5), 'body'); B[f'fore_{s}'] = ((x * 4.3, 0, 6.3), f'arm_{s}'); B[f'claw_{s}'] = ((x * 4.6, -.2, 4.5), f'fore_{s}')
    for i in range(3): a = tau * i / 3 - pi / 2; B[f'prong{i}_{s}'] = ((x * 4.6 + .42 * cos(a), -.2 + .42 * sin(a), 4.1), f'claw_{s}')


def prong(m, at, a, k=1.):
    """One finger of a claw, closed it meets the others under the middle."""
    m.push(at, (0, 0, degrees(a)), k); m.tube([(0, 0, 0), (.62, 0, -.45), (.78, 0, -1.05), (.5, 0, -1.6), (.02, 0, -1.85)], .15, CHROME, 'shine', 7); m.ball(.2, (0, 0, 0), GOLD, 'shine', 10, 6); m.ball(.17, (.02, 0, -1.85), RED, 'shine', 8, 6); m.pop()


def parts(step):
    P = {b: Model(b, shade=False) for b in B}; hurt = step >= 1; bad = step >= 2; wreck = step == 3; pl = lambda m, at, rot=(0, 0, 0): (m.box((1.1, .1, .34), at, rot, 'f0c396', bevel=.05), m.box((1.1, .1, .34), at, (rot[0], rot[1] + 90, rot[2]), 'f0c396', bevel=.05))
    m = P['hips']; m.box((3.9, 3.1, .7), (0, 0, HIP + .1), col=NAVY, bevel=.2)
    for s, x in (('L', 1), ('R', -1)):
        m = P[f'thigh_{s}']; m.cyl(.44, HIP - KNEE, (x * 1.35, 0, KNEE), col=CHROME, mat='shine', seg=12); m.ring(.46, .1, (x * 1.35, 0, KNEE + .55), (0, 0, 0), TEAL, seg=14)
        m = P[f'shin_{s}']; m.ball(.52, (x * 1.35, 0, KNEE), GOLD, 'shine', 14, 9); m.cyl(.36, KNEE - ANKLE, (x * 1.35, 0, ANKLE), col=CHROME, mat='shine', seg=12)
        m = P[f'shoe_{s}']; X = x * 1.35                     # she dances in these
        m.ball(.72, (X, -.55, .42), SHOE, 'shine', 16, 10, scale=(.92, 1.55, .62)); m.ball(.5, (X, .25, .72), SHOE, 'shine', 14, 9, scale=(1, .9, .95)); m.cyl(.2, .6, (X, .5, 0), col=DARK, seg=10, r2=.3); m.box((1.1, 1.9, .14), (X, -.6, .08), col=DARK, bevel=.06); m.star(.34, .2, (X, -1.3, .85), (-50, 0, 0), GOLD)
    m = P['body']; lean = 0
    m.box((5., 4.2, 3.), (0, 0, 4.7), col=BODY, mat='shine', bevel=.3)                                    # the part with the buttons
    m.box((5.3, 4.5, .36), (0, 0, 3.3), col=TRIM, mat='shine', bevel=.12); m.box((5.3, 4.5, .4), (0, 0, 6.3), col=TRIM, mat='shine', bevel=.12)
    for x in (-1, 1):
        for y in (-1, 1): m.box((.42, .42, 2.9), (x * 2.35, y * 1.9, 7.9), col=BODY, mat='shine', bevel=.1)
        for z in (3.9, 4.7, 5.5): m.star(.36, .18, (x * 2.56, -.9 + .9 * (z - 3.9), z), (0, 0, x * 90), (GOLD, PINK, SKY)[int(z * 1.2) % 3])
    m.box((4.5, .2, 2.8), (0, 1.9, 7.9), col='2c2f74'); [m.star(.24, .1, (-1.7 + i * .85, 1.75, 7.6 + (i * 37 % 10) * .14), col='ffe08a') for i in range(5)]           # back wall with a night sky
    m.box((5.2, 4.4, .4), (0, 0, 9.3), col=TRIM, mat='shine', bevel=.12)
    for i in range(3): m.tube([(-1.75 + i * .38, -1.96, 6.7), (-1.2 + i * .38, -1.96, 8.9)], .05, 'eaf6ff', 'neon', 5)                          # where the light falls on the glass
    rnd = random.Random(3)                                                                            # the prizes: everybody who ever tried
    for i in range(17):
        a = i * 2.4; r = 1.75 * (i / 17) ** .5; plush(m, (r * cos(a), r * sin(a) * .8 - .05, 6.75 + .55 * (1 - r / 1.9)), (PINK, SKY, MINT, GOLD, CORAL, 'c9a0ff')[i % 6], .42)
    m.ball(.45, (.55, -1.3, 7.15), 'f3b48b'); m.ball(.47, (.55, -1.22, 7.35), 'ffd23a', cut=.1); [m.ball(.08, (.55 + x * .16, -1.72, 7.2), DARK, seg=6, rings=5) for x in (-1, 1)]; m.ball(.1, (.55, -1.73, 7.0), '5a1f3c', seg=6, rings=5); m.tube([(1.0, -1.2, 6.9), (1.35, -1.5, 7.4), (1.3, -1.75, 7.85)], .13, 'f3b48b', seg=6)            # a surfer in there waves
    m.box((3.4, .5, 1.7), (0, -2.05, 4.35), col=NAVY, bevel=.16); m.box((2.9, .5, 1.25), (0, -2.15, 4.4), col='3a0f2c', bevel=.14)               # the chute is her mouth
    for i in range(5): m.box((.42, .24, .42), (-1.06 + i * .53, -2.3, 4.86), col='fff6e2', bevel=.1)
    m.ball(.62, (0, -2.1, 4.02), 'ff6f86', scale=(1.5, .7, .42))
    m.box((1.7, .9, .22), (-1.25, -2.35, 5.75), (-24, 0, 0), NAVY, bevel=.08); m.cyl(.09, .6, (-1.7, -2.45, 5.8), (18, 10, 0), CHROME, 'shine', 8); m.ball(.27, (-1.6, -2.62, 6.42), RED, 'shine', 12, 8); [m.cyl(.17, .16, (-1.15 + i * .42, -2.5, 5.82), (-24, 0, 0), (TEAL, GOLD)[i], 'shine', 12) for i in range(2)]
    m = P['coin']; m.box((1.3, .3, .95), (1.5, -2.2, 5.35), col=CREAM, bevel=.1); m.box((.12, .2, .5), (1.2, -2.34, 5.4), col=DARK); m.text('25c', .42, (1.68, -2.37, 5.4), col=CORAL)
    m = P['jaw']; m.box((3.1, .34, .62), (0, -2.35, 3.95), (10, 0, 0), BODY, 'shine', bevel=.14); m.box((2.5, .2, .2), (0, -2.52, 4.24), col=PINK, bevel=.08); m.text('PRIZES', .34, (0, -2.56, 3.95), (10, 0, 0), CREAM)
    m = P['hook']; m.cyl(.09, 1.0, (0, 0, 8.1), col=CHROME, mat='shine', seg=7); m.ball(.3, (0, 0, 8.1), GOLD, 'shine', 12, 8); [prong(m, (.16 * cos(a), .16 * sin(a), 8.05), a, .42) for a in (-pi / 2, pi / 6, 5 * pi / 6)]
    m = P['head']                                                                                    # the sign, her eyes and a hairdo of lamps
    m.box((5.6, 1.9, 1.5), (0, -.9, 10.15), col=NAVY, bevel=.25); m.box((5.9, .5, 1.75), (0, -1.75, 10.15), col=CORAL, mat='shine', bevel=.2); m.text('SO CLOSE!' if not bad else 'SO CL SE', .98, (0, -2.05, 10.05), (0, 0, 0), 'fff2c9', 'neon', wide=4.9, depth=.12)
    m.bulbs([(-2.75 + i * .55, -2.03, 10.86) for i in range(11) if not (hurt and i in (3, 8))] + [(-2.75 + i * .55, -2.03, 9.44) for i in range(11) if not (bad and i % 3)], .12, BULBS)
    for s, x in (('L', 1), ('R', -1)):
        m.eye(.92, (x * 1.05, -1.25, 11.5), look=(-x * .22, -.18), iris='2e7d6b'); k = P[f'lid_{s}']; k.push((x * 1.05, -1.25, 11.5), (-62, 0, 0)); k.ball(.98, col='c77bff', mat='shine', seg=16, rings=7, cut=.0001); k.pop(); m.tube([(x * 1.05 - .8, -1.75, 12.55 + (x < 0) * .22), (x * 1.05, -1.9, 12.75), (x * 1.05 + .8, -1.75, 12.55 + (x > 0) * .22)], .14, DARK, seg=6)
        for i in range(3): a = radians(35 + i * 28); k.tube([(x * (1.05 + .9 * cos(a)), -1.75, 11.75 + .5 * sin(a)), (x * (1.05 + 1.35 * cos(a)), -2.0, 11.95 + .75 * sin(a))], .06, DARK, seg=5)
    hair = [(x, .1 - .1 * abs(x), 11.3 + 1.9 * (1 - (x / 3.1) ** 2)) for x in np.linspace(-2.6, 2.6, 8)]; [m.ball(.82, p, (CORAL, 'ff7a45')[i % 2], 'shine', 12, 8) for i, p in enumerate(hair)]; [m.ball(.7, (x, .7, 11.1 + 1.1 * (1 - (x / 3.) ** 2)), 'd93a4d', 'shine', 12, 8) for x in np.linspace(-2.2, 2.2, 6)]
    m.push((1.9, -.5, 13.1), (0, -24, 0)); m.ball(.62, (-.62, 0, 0), PINK, 'shine', 12, 8, scale=(1.1, .5, .8)); m.ball(.62, (.62, 0, 0), PINK, 'shine', 12, 8, scale=(1.1, .5, .8)); m.ball(.28, (0, -.1, 0), GOLD, 'shine', 10, 7); m.pop()
    for s, x in (('L', 1), ('R', -1)):
        m = P[f'arm_{s}']; m.ball(.72, (x * 2.75, 0, 7.5), GOLD, 'shine', 16, 10); m.tube([(x * 2.75, 0, 7.5), (x * 3.6, 0, 7.25), (x * 4.3, 0, 6.3)], .36, CHROME, 'shine', 10); [m.ring(.4, .09, (x * (2.95 + .36 * i), 0, 7.45 - .12 * i * i * .5), (0, 90 - x * 20, 0), BODY, seg=12, sides=6) for i in range(3)]
        m = P[f'fore_{s}']; m.ball(.48, (x * 4.3, 0, 6.3), GOLD, 'shine', 14, 9); m.tube([(x * 4.3, 0, 6.3), (x * 4.55, -.1, 5.4), (x * 4.6, -.2, 4.6)], .3, CHROME, 'shine', 10)
        m = P[f'claw_{s}']; m.cyl(.62, .5, (x * 4.6, -.2, 4.1), col=CORAL, mat='shine', seg=18, bevel=.1); m.bulbs([(x * 4.6 + .64 * cos(a), -.2 + .64 * sin(a), 4.36) for a in np.arange(0, tau, tau / 8)], .09, BULBS)
        for i in range(3): a = tau * i / 3 - pi / 2; prong(P[f'prong{i}_{s}'], (x * 4.6 + .42 * cos(a), -.2 + .42 * sin(a), 4.1), a)
    m = P['body']
    if hurt: pl(m, (1.35, -2.16, 3.72), (0, 28, 0)); pl(m, (-2.56, .6, 5.), (0, 20, 90)); m.box((.14, .1, 1.), (1.5, -2.02, 8.2), (0, 26, 0), 'ffffff'); m.box((.1, .1, .8), (1.9, -2.02, 7.8), (0, -38, 0), 'ffffff')
    if bad: pl(m, (2.56, -.7, 4.3), (0, 50, 90)); [m.tube([(x + .16 * cos(k * 1.3), -2.1 - .05 * k, 6.1 + .15 * k + .1 * sin(k * 1.3)) for k in range(9)], .05, CHROME, 'shine', 5) for x in (1.9, -2.1)]; m.box((2., .14, .5), (-.7, -2.06, 7.5), (0, 34, 0), 'b5713c', bevel=.05); m.box((2., .14, .5), (-.7, -2.1, 8.), (0, -18, 0), 'b5713c', bevel=.05)
    if wreck:                                                                                         # all the prizes come out at last
        rnd = random.Random(8)
        for i in range(22): a = rnd.uniform(0, tau); r = rnd.uniform(2.6, 6.2); plush(P['root'], (r * cos(a), r * sin(a) - 1.2, .45), (PINK, SKY, MINT, GOLD, CORAL, 'c9a0ff')[i % 6], rnd.uniform(.42, .6))
    return {b: m for b, m in P.items() if m.v}


# ---------------------------------------------------------------- clips. Turns are in degrees and X forward is negative for every part, whether it hangs (arms, legs) or stands (the body, which flip() turns round).
def arms(up=0., out=0., bend=0., l=None, r=None, open_=0., swing=0.):
    q = {}
    for s, x in (('L', 1), ('R', -1)):
        u, o, b, g = (l if s == 'L' else r) or (up, out, bend, open_); q[f'arm_{s}'] = ((-u + swing * x, -x * o, 0),); q[f'fore_{s}'] = ((-b, 0, 0),)
        for i in range(3): a = 360 * i / 3 - 90; q[f'prong{i}_{s}'] = (tuple(g * v for v in (sin(radians(a)), -cos(radians(a)), 0)),)
    return q
def legs(q, ph, k=1., lift=34.):
    for s, d in (('L', 0), ('R', .5)):
        t = (ph + d) % 1; a = 24 * k * cos(tau * t); up = max(0., sin(tau * t)) * k; q[f'thigh_{s}'] = ((a - up * lift * .7, 0, 0),); q[f'shin_{s}'] = ((up * lift * 1.5, 0, 0),); q[f'shoe_{s}'] = ((-a * .8 - up * lift * .5, 0, 0),)
    return q
LID = 40.
def eyes(q, shut=0., one=0.): q['lid_L'] = ((-shut * LID * 3, 0, 0),); q['lid_R'] = ((-(shut + one) * LID * 3, 0, 0),); return q
def run(f):
    ph = (f - 1) / 30; w = tau * ph; q = legs(arms(18, 10, 38, open_=16 + 14 * sin(w * 2), swing=26 * sin(w)), ph); q['hips'] = ((0, 5 * sin(w), 6 * cos(w)), (.28 * sin(w), 0, .22 * abs(cos(w)))); q['body'] = ((-5, -7 * sin(w), 0),); q['head'] = ((3, 6 * sin(w - .6), 0),); q['hook'] = ((14 * sin(w * 2), 16 * sin(w), 0),); q['jaw'] = ((-9 - 7 * sin(w * 2), 0, 0),); return eyes(q, .12)
def idle(f):
    w = tau * (f - 1) / 60; q = arms(8 + 5 * sin(w), 6, 30, open_=10 + 10 * sin(w * 2)); q['hips'] = ((0, 2 * sin(w), 0), (.16 * sin(w), 0, .06 * sin(w * 2) - .06)); q['body'] = ((-2, -3 * sin(w), 0),); q['head'] = ((0, 4 * sin(w - .7), 0),); q['hook'] = ((8 * sin(w * 2), 10 * sin(w), 0),); q['jaw'] = ((-6 - 4 * sin(w * 2), 0, 0),); return eyes(q, hop((f - 34) / 7) if 34 < f < 41 else .1)
def attack(f):                                                                                        # both claws come down together on frame 24
    u = keys(f, (1, 8), (14, 158), (20, 164), (24, 34), (32, 32), (45, 8)); q = arms(u, 8, keys(f, (1, 30), (14, 14), (24, 4), (45, 30)), open_=keys(f, (1, 10), (14, 46), (22, 50), (26, -4), (34, 0), (45, 10))); q['body'] = ((keys(f, (1, -2), (15, 14), (24, -42), (32, -38), (45, -2)), 0, 0),); q['hips'] = ((0, 0, 0), (0, 0, keys(f, (1, -.06), (14, .1), (24, -.55), (32, -.5), (45, -.06))))
    for s in 'LR': k = keys(f, (14, 0), (24, 1), (32, .9), (45, 0)); q[f'thigh_{s}'] = ((-30 * k, 0, 0),); q[f'shin_{s}'] = ((52 * k, 0, 0),); q[f'shoe_{s}'] = ((-22 * k, 0, 0),)
    q['jaw'] = ((-keys(f, (1, 6), (14, 34), (26, 40), (45, 6)), 0, 0),); q['head'] = ((keys(f, (1, 0), (14, 10), (24, -12), (45, 0)), 0, 0),); return eyes(q, 0)
def hit(f): k = keys(f, (1, 0), (4, 1), (15, 0)); q = arms(8 + 40 * k, 6 + 24 * k, 30, open_=10 + 30 * k); q['body'] = ((14 * k, 5 * k, 0),); q['head'] = ((12 * k, -8 * k, 0),); q['hook'] = ((40 * k, 0, 0),); q['jaw'] = ((-30 * k - 6, 0, 0),); return eyes(q, .55 * k)
def entrance(f):                                                                                      # up through the ground, a spin, and she is open
    z = keys(f, (1, -15), (26, .8), (32, 0)); t = keys(f, (30, 0), (62, 720)); q = arms(keys(f, (30, 20), (44, 86), (62, 86), (74, 150), (96, 150), (110, 8)), keys(f, (30, 6), (44, 40), (62, 40), (74, 14), (110, 6)), keys(f, (60, 30), (74, 8), (110, 30)), open_=keys(f, (60, 10), (74, 48), (110, 10)) + (18 * sin(f * 1.1) if 74 < f < 98 else 0)); q['all'] = ((0, 0, t), (0, 0, z)); q['body'] = ((keys(f, (62, 0), (74, 10), (110, -2)), 5 * sin(f * .5) * (f < 30), 0),); q['jaw'] = ((-keys(f, (62, 6), (76, 38), (98, 36), (110, 6)), 0, 0),); q['hook'] = ((20 * sin(f * .3), 20 * sin(f * .23), 0),); return eyes(q, keys(f, (1, 1), (30, 1), (34, 0)))
def stunned(f): w = tau * (f - 1) / 60; q = arms(-4, 4, 12, open_=34); q['body'] = ((-15 + 3 * sin(w * 2), 7 * sin(w), 0),); q['head'] = ((-12, 12 * sin(w - .5), 8 * cos(w)),); q['hook'] = ((26 * sin(w * 2), 26 * cos(w * 2), 0),); q['jaw'] = ((-36, 0, 0),); q['hips'] = ((0, 3 * sin(w), 0), (.25 * sin(w), 0, -.28)); [q.update({f'thigh_{s}': ((-20, 0, 0),), f'shin_{s}': ((36, 0, 0),), f'shoe_{s}': ((-16, 0, 0),)}) for s in 'LR']; return eyes(q, .5, .2 * sin(w * 3))
def call(f): k = ease((f - 1) / 14); q = loop(1); return {b: tuple(tuple(x * k for x in v) if isinstance(v, tuple) else v for v in p) for b, p in q.items()}
def loop(f):                                                                                          # one claw up, working the one that hangs in the sky
    w = tau * (f - 1) / 30; q = arms(l=(150 + 8 * sin(w), 16, 12, 40 + 10 * sin(w * 2)), r=(64 + 8 * sin(w * 2), 4, 64, 6)); q['body'] = ((8, 4 * sin(w), 0),); q['head'] = ((8, 6 * sin(w), 0),); q['hook'] = ((18 * sin(w), 18 * cos(w), 0),); q['jaw'] = ((-22 - 10 * sin(w * 2), 0, 0),); q['hips'] = ((0, 0, 0), (0, 0, .07 * sin(w * 2) - .07)); return eyes(q, 0)
def close(f): k = 1 - ease((f - 1) / 14); q = loop(1); return {b: tuple(tuple(x * k for x in v) if isinstance(v, tuple) else v for v in p) for b, p in q.items()}
def cheer(f): w = tau * (f - 1) / 30; q = arms(140 + 20 * sin(w * 2), 20, 14, open_=30 + 20 * sin(w * 4)); q['hips'] = ((0, 6 * sin(w), 0), (0, 0, .35 * abs(sin(w)))); q['head'] = ((6, 8 * sin(w), 0),); q['jaw'] = ((-34, 0, 0),); return eyes(q, .1)
def wipeout(f):                                                                                       # JACKPOT: she shakes, bounces, falls on her back and everything comes out. Step 3 from frame 58
    sh = keys(f, (1, 0), (10, 1), (44, 1), (52, 0)); fall = keys(f, (46, 0), (60, 1), (66, .93), (72, 1)); q = arms(keys(f, (1, 8), (12, 120), (46, 150), (62, 96), (90, 88)), keys(f, (12, 20), (62, 52)), 14, open_=keys(f, (1, 10), (20, 50), (90, 20)))
    q['all'] = ((84 * fall + 3 * sh * sin(f * 2.1), 5 * sh * sin(f * 2.7), 14 * sh * sin(f * .9)), (0, -2.3 * fall, 2.05 * fall + .3 * sh * abs(sin(f * .8)))); q['jaw'] = ((-52 * keys(f, (8, .2), (20, 1)), 0, 0),); q['hook'] = ((40 * sh * sin(f), 40 * sh * cos(f), 0),); q['head'] = ((-8 * fall, 10 * sh * sin(f * 1.7), 0),)
    for s, x in (('L', 1), ('R', -1)): k = fall * (1 if f < 84 else .5 + .5 * keys(f, (84, 1), (100, 0))); q[f'thigh_{s}'] = ((-40 * k + 24 * fall * sin(f * .5 + x) * (f < 100), 0, 0),); q[f'shin_{s}'] = ((30 * k, 0, 0),)
    return eyes(q, keys(f, (1, 0), (96, 0), (108, .85)))
def flip(pose):
    def turned(f):
        q = pose(f)
        for b in ('all', 'body', 'head', 'jaw', 'lid_L', 'lid_R'):
            if b in q: t, *more = q[b]; q[b] = ((-t[0], t[1], t[2]), *more)
        return q
    return turned
CLIPS = {'Run': (30, True, run), 'Idle': (60, True, idle), 'Attack': (45, False, attack), 'Hit': (15, False, hit), 'Entrance': (112, False, entrance), 'Block': (15, False, call), 'Block_Loop': (30, True, loop), 'Doors_Close': (15, False, close), 'Stunned': (60, True, stunned), 'Cheer': (30, True, cheer), 'Wipeout': (140, False, wipeout)}


def build():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    b = Boss('rita', 'RR', B); [b.step(n, parts(n)) for n in range(4)]; b.picture(); return b.rig({n: (a, l, flip(p)) for n, (a, l, p) in CLIPS.items()})

if __name__ == '__main__':
    if sys.argv[1:2] == ['look']:
        from PIL import Image
        b = build(); keep = list(b.parts) + [b.A]; shots = []; old = [o.name for o in keep]
        # studio() clears the scene, so the boss waits outside of it
        for o in keep: bpy.context.scene.collection.objects.unlink(o)
        studio(True, keep)
        for o in keep: bpy.context.scene.collection.objects.link(o)
        for i, want in enumerate(sys.argv[3:]):
            clip, f, *st = want.split(':'); b.use(clip, int(f), int(st[0]) if st else 0); x = -12 if i % 2 == 0 else 15; shoot(f'/tmp/rita/{i}.jpg', (x, -24, 8), (0, 0, 6.2), 46, (480, 480)); shots.append(Image.open(f'/tmp/rita/{i}.jpg'))
        n = min(4, len(shots)); out = Image.new('RGB', (480 * n, 480 * ((len(shots) + n - 1) // n))); [out.paste(s, (480 * (i % n), 480 * (i // n))) for i, s in enumerate(shots)]; out.save(sys.argv[2], quality=88)
    else: b = build(); print(b.save(OUT.parent / 'bosses' / 'rita.glb'))
