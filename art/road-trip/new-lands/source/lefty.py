"""Lefty, the boss of the bed: the sock that is always missing. He has looked for the other one for years, and now he's in a bad mood. python3 lefty.py builds ../bosses/lefty.glb, python3 lefty.py look out.jpg Clip:frame[:step] ... takes pictures."""
import sys
from bosskit import *
CREAM, TEAL, BERRY, BUTTER, BLUE, NAVY, WOOD, DARK, RED, PINK, STEEL = 'fff0d4', '2fa79c', 'd24a78', 'ffcf5c', '4f86d6', '2f3a68', 'c98b56', '2b2440', 'e5484d', 'ff9db5', 'dbe4ee'
B = dict(root=((0, 0, 0), None), all=((0, 0, 0), 'root'), base=((0, 0, 0), 'all'), body=((0, 0, 2.2), 'base'), neck=((0, 0, 6.), 'body'), head=((0, .9, 9.6), 'neck'), jaw=((0, .3, 9.35), 'head'), brow=((0, -1.6, 12.6), 'head'), peg=((0, .8, 11.9), 'head'), twin=((5.4, .6, 0), 'root'))
for s, x in (('L', 1), ('R', -1)): B[f'lid_{s}'] = ((x * 1.02, -1.4, 11.75), 'head'); B[f'arm_{s}'] = ((x * 1.9, 0, 7.5), 'neck'); B[f'fore_{s}'] = ((x * 3.7, -.1, 6.5), f'arm_{s}'); B[f'hand_{s}'] = ((x * 4.3, -.5, 4.7), f'fore_{s}')
B['band'] = ((-4.3, -1.5, 7.9), 'hand_R')
HEAD = [(1.95, 0), (2.2, .9), (2.28, 2.1), (2.24, 3.2), (2.1, 4.3), (1.72, 5.5), (1.0, 6.4), (0, 6.75)]


def sock(m, lo, hi, n, r, r2, a=TEAL, b=CREAM):
    """A striped piece of leg, a bit too wide everywhere."""
    for i in range(n):
        z, k = lo + (hi - lo) * i / n, (hi - lo) / n; q = r + (r2 - r) * i / n; w = r + (r2 - r) * (i + 1) / n; m.lathe([(q * .97, z), (q * 1.02, z + k * .25), ((q + w) / 2 * 1.03, z + k * .5), (w * 1.02, z + k * .75), (w * .97, z + k)], (a, b)[i % 2], seg=26)


def face(P, parts=('head', 'jaw'), a=TEAL, b=CREAM, tip=BERRY):
    """The foot is his head: toes are the nose, and the mouth opens where the sole was."""
    m, j = P[parts[0]], P[parts[1]]
    col = lambda k, i: tip if k >= 4 or k == 0 else (b, a)[k % 2]
    m.push((0, 1.2, 9.5), (90, 0, 0)); m.lathe(HEAD, col, seg=22, turn=180); m.pop(); m.ball(2.15, (0, 1.2, 9.5), tip, seg=26, rings=14, scale=(.98, .78, 1.04))
    o = [(r, z) for r, z in HEAD]; pts = [(x, 1.2 - z, 9.49) for x, z in o] + [(-x, 1.2 - z, 9.49) for x, z in o[-2::-1]]; m.add(pts, [tuple(range(len(pts)))[::-1]], '8f2448')
    j.push((0, 1.2, 9.44), (90, 0, 0), (.95, -.62, .9)); j.lathe(HEAD, lambda k, i: tip if k >= 4 else (b, a)[k % 2], seg=22, turn=180); j.pop(); j.add([(x * .95, 1.2 - (1.2 - y) * .9, 9.46) for x, y, _ in pts], [tuple(range(len(pts)))], 'b23560'); j.ball(1.05, (0, -2.1, 9.5), PINK, seg=16, rings=6, scale=(1, 1.7, .3))


def mitten(m, x, at, col):
    m.push(at); m.cyl(.62, .6, (0, 0, -.2), col=CREAM, seg=14, bevel=.15); m.ball(.95, (0, -.05, -.95), col, seg=16, rings=12, scale=(1, .72, 1.1)); m.ball(.42, (-x * .85, -.15, -.7), col, seg=10, rings=8, scale=(.8, .8, 1.25), rot=(0, x * 32, 0)); m.star(.5, .2, (0, -.72, -.95), (8, 0, 0), CREAM, 'matt', 6, .35); m.pop()


def parts(step):
    P = {b: Model(b, shade=False) for b in B}; hurt = step >= 1; bad = step >= 2; wreck = step == 3
    m = P['base']; m.lathe([(0, .05), (2.5, 0), (2.75, .25), (2.5, 1.3), (2.25, 2.5), (0, 2.5)], lambda j, i: (BERRY, 'b83c67')[i % 2], seg=36); m.ring(2.68, .2, (0, 0, .3), col=BERRY, seg=30, sides=6)
    m = P['body']; sock(m, 2.1, 6.1, 4, 2.2, 2.08); m.ball(2.05, (0, 0, 6.05), CREAM, seg=24, rings=10)
    m.push((0, -2.16, 4.2), (-2, 4, 0)); m.box((2.5, .1, 3.), col='fffaf0', bevel=.03); m.text('LOST', .78, (0, -.08, 1.), col=RED, depth=.06); m.text('1 SOCK', .5, (0, -.08, -1.1), col=NAVY, depth=.06); m.box((.5, .1, .9), (.05, -.04, .05), col=TEAL, bevel=.03); m.box((.95, .1, .42), (-.18, -.04, -.3), col=BERRY, bevel=.03); [m.ball(.1, (x, -.1, 1.33), STEEL, 'metal', 6, 4) for x in (-1.05, 1.05)]; m.pop()
    m = P['neck']; sock(m, 5.9, 9.6, 4, 2.06, 1.95, CREAM, TEAL); m.ball(1.95, (0, .15, 9.5), TEAL, seg=22, rings=10)
    face(P); m = P['head']
    for s, x in (('L', 1), ('R', -1)):
        r = 1.28 if x > 0 else 1.08
        if bad and x < 0: m.push((x * 1.02, -2.2, 11.1), (78, 0, -6)); m.lathe([(0, 0), (.84, 0), (.88, .12), (.8, .26), (.62, .26), (.55, .16), (0, .14)], BLUE, 'shine', 20); [m.ball(.1, (a * .18, b * .18, .17), DARK, seg=6, rings=4) for a in (-1, 1) for b in (-1, 1)]; m.pop(); m.tube([(x * 1.02, -1.6, 11.3), (x * 1.1, -1.9, 11.)], .05, CREAM, seg=5); P[f'lid_{s}'].ball(.16, (x * 1.02, -1.4, 11.75), TEAL, seg=6, rings=4); continue
        m.eye(r, (x * 1.02, -1.4, 11.75), (0, 0, x * 6), look=(-x * .12, -.1), iris='7a4fd0' if x > 0 else '2c8f86'); P[f'lid_{s}'].push((x * 1.02, -1.4, 11.75), (22, 0, 0)); P[f'lid_{s}'].ball(r * 1.09, col=BERRY, seg=18, rings=7, cut=.0001); P[f'lid_{s}'].pop()
    m = P['brow']
    for x in (-1, 1): m.tube([(x * 2.1, -2.2, 13.1), (x * 1.2, -2.6, 13.35), (x * .3, -2.6, 12.95)], [.14, .23, .17], NAVY, seg=7)
    [m.ball(.14, (x * .55, -5.45, 9.95), '8f2448', seg=8, rings=5) for x in (-1, 1)] if False else None; [P['head'].ball(.17, (x * .5, -5.1, 10.35), '8f2448', seg=8, rings=5) for x in (-1, 1)]
    m = P['peg']; [m.box((.42, .34, 3.), (x * .3, .8, 13.), (0, x * 7, 0), WOOD, bevel=.1) for x in (-1, 1)]; m.ring(.34, .1, (0, .8, 12.9), (90, 0, 0), STEEL, 'metal', 12, 5)
    for s, x in (('L', 1), ('R', -1)):
        m = P[f'arm_{s}']; m.tube([(x * 1.8, 0, 7.5), (x * 2.8, 0, 7.3), (x * 3.7, -.1, 6.5)], .3, BUTTER, seg=8); m.ball(.5, (x * 1.9, 0, 7.5), BUTTER, seg=12, rings=8); m = P[f'fore_{s}']; m.ball(.33, (x * 3.7, -.1, 6.5), BUTTER, seg=10, rings=7); m.tube([(x * 3.7, -.1, 6.5), (x * 4.2, -.35, 5.6), (x * 4.3, -.5, 4.7)], .3, BUTTER, seg=8)
        mitten(P[f'hand_{s}'], x, (x * 4.3, -.5, 4.6), BLUE if x > 0 else RED)
    m = P['hand_R']; m.push((-4.3, -1.3, 3.7)); m.cyl(.3, 2.6, (0, 0, -1.), col=WOOD, seg=10); [m.tube([(0, 0, 1.4), (x * .7, 0, 2.2), (x * 1.05, 0, 3.2), (x * 1.05, 0, 4.4)], .28, WOOD, seg=8) for x in (-1, 1)]; [m.ring(.32, .09, (x * 1.05, 0, 4.1), col=RED, seg=10, sides=5) for x in (-1, 1)]; m.pop()
    m = P['band']; [m.tube([(-4.3 + x * 1.05, -1.3, 7.85), (-4.3 + x * .3, -.5, 7.8)], .12, 'e8b13c', seg=6) for x in (-1, 1)]; m.box((.85, .2, .6), (-4.3, -.45, 7.8), col=NAVY, bevel=.08); m.ball(.34, (-4.3, -.62, 7.8), CREAM, seg=10, rings=7)
    def patch(m, at, rot, col, w=1.5):
        m.push(at, rot); m.box((w, .12, w), col=col, bevel=.05); [m.box((.1, .16, .42), (a * w * .5, 0, b * w * .28), (0, 90, 0), CREAM, bevel=.02) for a in (-1, 1) for b in (-1, 1)]; [m.box((.1, .16, .42), (b * w * .28, 0, a * w * .5), col=CREAM, bevel=.02) for a in (-1, 1) for b in (-1, 1)]; m.pop()
    patch(P['neck'], (1.25, -1.62, 7.9), (0, 12, 36), BUTTER, 1.3)
    if hurt: patch(P['body'], (-1.75, -1.25, 5.2), (0, -14, -54), PINK, 1.3); P['body'].tube([(2.1, -.6, 3.2), (2.7, -1., 3.3), (2.9, -1.5, 2.7), (2.6, -1.9, 2.9)], .09, TEAL, seg=5); P['head'].tube([(1.9, -2.6, 10.8), (2.6, -3., 11.2), (2.9, -2.7, 10.7)], .08, CREAM, seg=5)
    if bad:
        P['neck'].ball(.75, (-1.35, -1.38, 7.3), DARK, seg=14, rings=6, scale=(1, .5, 1.1), rot=(0, 0, -44)); P['body'].ball(.6, (1.72, -1.05, 5.), DARK, seg=12, rings=6, scale=(1, .5, 1.1), rot=(0, 0, 58)); [P['body'].tube([(a, b, 2.4), (a * 1.35, b * 1.35, 1.6), (a * 1.5, b * 1.5, .7)], .08, (TEAL, CREAM)[i % 2], seg=5) for i, (a, b) in enumerate((2.1 * cos(t), 2.1 * sin(t)) for t in (3.6, 4.1, 5.3, 5.9, .4))]
        m = P['head']; m.tube([(-.5, .6, 11.5), (-1., .9, 12.6), (-.3, 1.1, 13.1), (-.9, 1.3, 13.7)], .09, CREAM, seg=5)
    if wreck:
        # Here she is. She was behind the washing machine all the time
        m = P['twin']; X = 5.4; m.push((X, .6, 0)); m.lathe([(0, .05), (2.3, 0), (2.5, .25), (2.3, 1.2), (2.05, 2.3), (0, 2.3)], lambda j, i: (TEAL, '24867d')[i % 2], seg=32); sock(m, 1.9, 9., 8, 2., 1.8, CREAM, BERRY); Q = {'head': Model('a', shade=False), 'jaw': Model('b', shade=False)}; face(Q, a=BERRY, b=CREAM, tip=TEAL); m.join(Q['head'], at=(0, 0, -.8), scale=.95); m.join(Q['jaw'], at=(0, 0, -.8), scale=.95)
        for x in (-1, 1): m.eye(.95, (x, -1.3, 10.15), (0, 0, x * 6), look=(-.7, .1), iris='2c8f86', lid=TEAL, lidded=1.05); m.tube([(x * 1.7, -1.9, 10.9), (x * 2.2, -2.2, 11.3)], .08, NAVY, seg=5); m.tube([(x * 1.4, -2.05, 11.1), (x * 1.7, -2.4, 11.6)], .08, NAVY, seg=5)
        [m.ball(.75, (x * .8 + .2, .3, 11.9), BUTTER, seg=12, rings=8, scale=(1.1, .5, .8), rot=(0, x * 20, 0)) for x in (-1, 1)]; m.ball(.35, (.2, .1, 11.9), RED, seg=8, rings=6)
        for x in (-1, 1): m.ball(.75, (-2.6 + x * .52, 0, 14.6), RED, 'glow', 14, 10); 
        m.lathe([(0, 13.1), (1.16, 14.35), (.9, 14.6), (0, 14.6)], RED, 'glow', 16, (-2.6, 0, 0), squash=.62); m.pop()
    return {b: m for b, m in P.items() if m.v}


# ---------------------------------------------------------------- clips. Turns in degrees, X forward is negative for every part, see flip().
def arms(up=0., out=0., bend=0., l=None, r=None):
    q = {}
    for s, x in (('L', 1), ('R', -1)): u, o, b, h = (l if s == 'L' else r) or (up, out, bend, 0); q[f'arm_{s}'] = ((-u, -x * o, 0),); q[f'fore_{s}'] = ((-b, 0, 0),); q[f'hand_{s}'] = ((-h, 0, 0),)
    return q
def eyes(q, shut=0., frown=0.): q['lid_L'] = q['lid_R'] = ((-(shut - .62) * 108, 0, 0),); q['brow'] = ((0, 0, 0), (0, 0, -.35 * frown)); return q
def both(q, **more):
    for b, v in more.items(): q[b] = v
    return q
def squash(k): return ((0, 0, 0), (0, 0, 0), (1 + .5 * k, 1 + .5 * k, 1 - k))
def spine(q, a=0., b=0., c=0., turn=0., lean=0.): q['body'] = ((a, lean, turn * .4),); q['neck'] = ((b, lean * .6, turn * .3),); q['head'] = ((c, 0, turn * .6),); return q


def run(f):                                                                                            # he has no feet, he is one: hop, hop
    u = ((f - 1) % 15) / 15; up = hop(u); w = tau * (f - 1) / 30; land = math.cos(tau * u); q = arms(l=(30 * sin(w) + 10, 26 + 22 * up, 36, 0), r=(-26 * sin(w) + 34, 24 + 22 * up, 50, 20)); spine(q, -9 - 7 * up, 6 - 9 * land, 4 + 12 * land, 5 * sin(w), 4 * sin(w)); q['all'] = ((0, 0, 0), (0, 0, 1.7 * up)); q['base'] = squash(.13 * land); q['jaw'] = ((-8 - 12 * up, 0, 0),); q['peg'] = ((0, 10 * land, 0),); return eyes(q, 0, .7)
def idle(f):                                                                                           # he looks left, he looks right. Nothing
    w = tau * (f - 1) / 60; q = arms(l=(8 + 3 * sin(w), 22, 30, 0), r=(20 + 4 * sin(w), 18, 48, 20)); spine(q, -3 + 2 * sin(w), 6 - 2 * sin(w), -3 + 3 * sin(w * 2), 34 * sin(w), 5 * sin(w)); q['base'] = squash(.03 * sin(w * 2)); q['jaw'] = ((-5 - 3 * sin(w * 2), 0, 0),); q['peg'] = ((0, 4 * sin(w * 2), 0),); return eyes(q, .9 * max(0, sin(w * 2 - 1)) ** 20, .4)
def attack(f):                                                                                         # the whole sock comes down like a whip on frame 24
    k = keys(f, (1, 0), (14, 1), (19, 1.05), (24, -1), (32, -.9), (45, 0)); q = arms(l=(20 + 90 * max(k, 0), 34, 24, 0), r=(24 + 90 * max(k, 0), 28, 30, 20)); spine(q, 24 * k - 2, 26 * k + 2, 20 * k); q['all'] = ((0, 0, 0), (0, -1.2 * max(-k, 0), .9 * hop((f - 14) / 10))); q['base'] = squash(.14 * keys(f, (14, 1), (19, -1), (24, 1.2), (32, .6), (45, 0)) * (f > 4)); q['jaw'] = ((-keys(f, (1, 5), (16, 34), (24, 6), (45, 5)), 0, 0),); return eyes(q, 0, .9)
def hit(f): k = keys(f, (1, 0), (4, 1), (15, 0)); q = arms(20 + 50 * k, 20 + 44 * k, 30); spine(q, 16 * k, 14 * k, 18 * k, 0, 9 * k); q['base'] = squash(.1 * k); q['jaw'] = ((-32 * k - 4, 0, 0),); q['peg'] = ((0, 26 * k, 0),); return eyes(q, .8 * k, -.6 * k)
def pull(k, w=0.):                                                                                     # the sling up, and the rubber band all the way back
    q = arms(l=(78 * k + 8 * (1 - k), 22 - 46 * k, 30 + 34 * k, 0), r=(66 * k + 20 * (1 - k), 18 * (1 - k) - 8 * k, 48 - 34 * k, 20 - 62 * k)); spine(q, 11 * k - 3, 9 * k + 5 + 1.2 * sin(w * 3) * k, -14 * k, -20 * k, 1.4 * sin(w * 4) * k); q['base'] = squash(.1 * k); q['band'] = ((0, 0, 0), (0, 0, 0), (1, 1 + 4.2 * k + .25 * sin(w * 5) * k, 1)); q['jaw'] = ((-6 - 6 * k, 0, 0),); return eyes(q, .32 * k, 1)
def call(f): return pull(ease((f - 1) / 14))
def loop(f): return pull(1, tau * (f - 1) / 30)
def close(f):                                                                                          # and he lets go
    k = 1 - min(1., (f - 1) / 3); q = pull(k); j = hop((f - 3) / 9); spine(q, -14 * j - 3, -12 * j + 5, -10 * j); q['band'] = ((0, 0, 0), (0, 0, 0), (1, 1 + 4.2 * k - 1.6 * j * math.cos(f * 2.2), 1)); q['jaw'] = ((-34 * j - 5, 0, 0),); return eyes(q, 0, .6)
def entrance(f):                                                                                       # falls out of the laundry, rolled up, and comes undone
    z = keys(f, (1, 20), (18, 0)) if f < 18 else 2.2 * hop((f - 18) / 12); roll = keys(f, (18, 1), (42, 0)); g = keys(f, (58, 0), (70, 1), (92, 1), (104, 0)); q = arms(20 + 110 * g, 24 + 20 * g, 40 - 20 * g); spine(q, -62 * roll + 4 * g - 3, -74 * roll + 6, -58 * roll + 12 * g, 30 * sin((f - 42) * .16) * (42 < f < 62)); q['all'] = ((0, 0, keys(f, (1, 900), (30, 0))), (0, 0, z)); q['base'] = squash(.24 * (hop((f - 17) / 5) * (f > 17) * (f < 23)) + .18 * hop((f - 30) / 8) * (f > 30)); q['jaw'] = ((-5 - 34 * g, 0, 0),); q['peg'] = ((0, 14 * sin(f * .7) * (1 - f / 112), 0),); return eyes(q, .9 * roll, .2 + .7 * g)
def stunned(f): w = tau * (f - 1) / 60; q = arms(-4 + 6 * sin(w), 12, 8); spine(q, -14 + 4 * sin(w * 2), -22 + 5 * sin(w * 2 + 1), -26, 14 * sin(w), 12 * sin(w)); q['base'] = squash(.12 + .03 * sin(w * 2)); q['jaw'] = ((-26, 0, 0),); q['peg'] = ((0, 18 * sin(w * 2), 0),); return eyes(q, .6 + .15 * sin(w), -.8)
def cheer(f): w = tau * (f - 1) / 30; u = abs(sin(w)); q = arms(l=(140 + 20 * sin(w * 2), 24, 12, 0), r=(140 - 20 * sin(w * 2), 24, 12, 0)); spine(q, 4, 8, 10, 0, 12 * sin(w)); q['all'] = ((0, 0, 0), (0, 0, .9 * u)); q['base'] = squash(.1 - .16 * u); q['jaw'] = ((-32, 0, 0),); return eyes(q, .1, -.5)
def wipeout(f):                                                                                        # dizzy, and then she stands there. They lean on each other and fall asleep
    sh = keys(f, (1, 1), (40, .6), (52, 0)); m = keys(f, (52, 0), (62, 1)); hug = keys(f, (80, 0), (100, 1)); q = arms(l=(keys(f, (1, 40), (52, 20), (64, 120), (80, 60), (100, 30)), 30 + 20 * sh + 34 * hug, 20, 0), r=(20 + 60 * sh, 30 + 30 * sh, 20, 20)); spine(q, -10 * sh * sin(f * .5) - 4, 12 * sh * cos(f * .43), 14 * sh * sin(f * .6) + 8 * m * (1 - hug) - 16 * hug, 26 * m, 16 * sh * sin(f * .37) + 15 * hug)
    q['all'] = ((0, 0, 720 * keys(f, (1, 0), (46, 1))), (0, 0, 1.3 * hop((f - 56) / 9) * (56 < f < 65))); q['base'] = squash(.1 * sh + .12 * hug + .02 * sin(f * .16) * hug); q['jaw'] = ((-30 * sh - 24 * m * (1 - hug) - 3, 0, 0),); q['peg'] = ((0, 20 * sh * sin(f * .8), 0),)
    t = keys(f, (44, 0), (56, 1)); j = hop((f - 44) / 14) if 44 < f < 58 else 0.; q['twin'] = ((0, -13 * hug, -30 * m), (9 * (1 - keys(f, (44, 0), (58, 1))) - .9 * hug, 0, 4 * j), max(t, .001)); return eyes(q, .5 * sh + .95 * keys(f, (100, 0), (114, 1)), -.8)
def flip(pose):
    def turned(f):
        q = pose(f); q.setdefault('twin', ((0, 0, 0), (0, 0, 0), .001))  # she only shows up at the very end
        for b in ('all', 'body', 'neck', 'head', 'jaw', 'lid_L', 'lid_R', 'brow'):
            if b in q: t, *more = q[b]; q[b] = ((-t[0], t[1], t[2]), *more)
        return q
    return turned
CLIPS = {'Run': (30, True, run), 'Idle': (60, True, idle), 'Attack': (45, False, attack), 'Hit': (15, False, hit), 'Entrance': (112, False, entrance), 'Block': (15, False, call), 'Block_Loop': (30, True, loop), 'Doors_Close': (15, False, close), 'Stunned': (60, True, stunned), 'Cheer': (30, True, cheer), 'Wipeout': (140, False, wipeout)}


def build():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    b = Boss('lefty', 'LY', B); [b.step(n, parts(n)) for n in range(4)]; b.picture(); return b.rig({n: (a, l, flip(p)) for n, (a, l, p) in CLIPS.items()})


if __name__ == '__main__': show(build, 'lefty', sys.argv)
