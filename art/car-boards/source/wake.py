"""The foam round a board while it surfs: a moustache at the nose, two arms that open towards the back, and a heap behind the tail.
A stand-in the game can use until it has its own spray. It hangs on the root, at the height of the water."""
from shape import *


def draft(B): return DECK - B.thick * .55               # where the water touches the board


def wake(b, B):
    r = brush.Random(5); z = draft(B); lo = B.front - B.nose * ((B.thick * .6) / max(.1, B.rise)) ** (1 / 2.1)               # the nose leaves the water here
    n, m = ((8, 5), (6, 4), (5, 3))[b.level]; k = (40, 28, 18)[b.level]; end = B.back + B.tail * .55
    def half(y):
        if y < B.front: return B.w * B.wide['nose'](min(1, (B.front - y) / B.nose))
        if y > B.back: return B.w * max(.75, B.wide['tail'](min(1, (y - B.back) / B.tail)))
        return B.w
    size = .55 + .3 * B.w; b.m = PAINT
    for s, bone in ((1, 'foam.L'), (-1, 'foam.R')):
        b.bone = bone
        for i in range(k):
            t = i / (k - 1); y = lo - .1 + (end + 1.6 - lo) * t; out = .06 + .5 * max(0, t - .25) ** 1.4 * size; big = r.uniform(.6, 1.15) * (.17 + .13 * sin(pi * min(1, t * 1.6)) + .1 * t) * size
            b.ball((s * (half(y) + out + r.uniform(-.04, .1)), y + r.uniform(-.06, .06), z + big * .15 + (.2 * size * (1 - t * 5) if t < .2 else 0)), (big, big * 1.1, big * .75), mix(FOAM, 'a9dcea', r.uniform(0, .55)), n, m)
            if i % 3 == 0 and b.level < 2: q = big * .5; b.ball((s * (half(y) + out + big * 1.2), y + .1, z + r.uniform(0, .1)), (q, q, q * .7), mix(FOAM, 'a9dcea', r.uniform(.2, .8)), n, m)
    b.bone = 'foam.back'
    for i in range((14, 9, 6)[b.level]): x = r.uniform(-.62, .62) * B.w; big = r.uniform(.16, .34) * size; b.ball((x, end + .75 + r.uniform(0, .9) + .3 * (1 - abs(x) / B.w), z + big * .1), (big, big * 1.15, big * .7), mix(FOAM, 'a9dcea', r.uniform(0, .6)), n, m)
