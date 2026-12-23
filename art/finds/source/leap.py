"""The Leap of Shame: five hoops held up by seagulls, so they can hang above any cliff, and a jury that laughs when you miss."""
from base import *
RI = 3.9; NUM = 5


def gull(name='Gull', face=1):
    """Origin in the chest, 1 m long. Wings, head, beak and feet move."""
    f = Find(name); body = solid('b', [('+', ell((0, .05, 0), (.20, .36, .19)), 0), ('+', cone((0, -.18, .08), (0, -.30, .26), .14, .12), .08), ('+', cone((0, .3, .02), (0, .58, .06), .11, .035, (Z, .5)), .06)], 1500, M('feather'), .024); f.add('Body', body)
    head = solid('h', [('+', ell((0, -.33, .36), (.165, .175, .16)), 0)], 700, M('feather'), .02); m = kit.Mesh()
    for s in (1, -1): eye(m, (s * .085, -.435, .425), .068, (s * .22, -1, 0), 'orange', .5); m.tube([(s * .03, -.50, .50), (s * .15, -.44, .515)], [.018, .012], M('ink'), 6)
    m.tube(curve([(0, -.46, .35), (0, -.60, .345), (0, -.72, .31), (0, -.745, .255)], 3), [(.075, .045), (.072, .045), (.068, .044), (.062, .042), (.055, .04), (.048, .036), (.04, .032), (.03, .026), (.02, .018), (.008, .008)], M('yellow'), 9, axis=X); m.ball((0, -.70, .285), (.03, .02, .02), M('red'), 8, 5); f.add('Head', [head, m], (0, -.27, .22), 'Body')
    m = kit.Mesh(); m.tube([(0, -.44, .30), (0, -.57, .285), (0, -.67, .275)], [(.062, .025), (.055, .022), (.02, .01)], M('orange'), 9, axis=X); f.add('Beak', m, (0, -.45, .31), 'Head')
    for s, n in ((1, 'L'), (-1, 'R')):
        m = kit.Mesh(); m.sheet([[(s * x, y0 + (y1 - y0) * t, .09 + .02 * sin(t * pi)) for t in (0, .35, .7, 1)] for x, y0, y1 in ((.12, -.20, .24), (.36, -.24, .22), (.60, -.22, .16))], M('feather'), .035); f.add('Wing_' + n, m, (s * .14, 0, .09), 'Body')
        m = kit.Mesh(); m.sheet([[(s * x, y0 + (y1 - y0) * t, .09 + .02 * sin(t * pi)) for t in (0, .35, .7, 1)] for x, y0, y1 in ((.58, -.22, .16), (.88, -.12, .16), (1.08, .02, .16))], M('grey'), .03); m.sheet([[(s * x, y0 + (y1 - y0) * t, .092) for t in (0, .5, 1)] for x, y0, y1 in ((1.05, .0, .16), (1.24, .13, .20))], M('ink'), .028); f.add('Tip_' + n, m, (s * .59, 0, .09), 'Wing_' + n)
    m = kit.Mesh(); [m.tube([(s * .08, .08, -.14), (s * .085, .06, -.33)], .018, M('orange'), 6) for s in (1, -1)]; [m.box((s * .085, .02, -.34), (.05, .08, .012), M('orange'), .008) for s in (1, -1)]; f.add('Feet', m, (0, .08, -.14), 'Body'); return f


def hoop(i):
    """Number i of 5. The middle of the ring is the origin and you fly along +Y."""
    f = Find('Hoop_%d' % i); a, b = (('red', 'cream'), ('orange', 'cream'), ('yellow', 'navy'), ('green', 'cream'), ('teal', 'gold'))[i - 1]; m = kit.Mesh(); n = 16
    for k in range(n): t0, t1 = tau * k / n, tau * (k + 1) / n; m.tube([((RI + .42) * sin(t), 0, (RI + .42) * cos(t)) for t in np.linspace(t0, t1, 5)], .42, M((a, b)[k % 2]), 12, axis=Y, cap=False)
    m.box((0, -.30, RI + .95), (.62, .12, .62), M('navy'), .12); m.box((0, -.42, RI + .95), (.50, .03, .50), M('cream'), .08)
    for s in (1, -1): m.tube([(s * 1.9, 0, 4.0), (s * 1.75, 0, 5.0), (s * 1.6, 0, 6.0)], .05, M('straw'), 6); m.tube([((RI + .42) * sin(t) + .43 * cos(u) * sin(t), .43 * sin(u), (RI + .42) * cos(t) + .43 * cos(u) * cos(t)) for u in np.linspace(0, tau, 15)[:-1] for t in (s * .44,)], .05, M('straw'), 6, closed=True)
    f.add('Ring', m); m = kit.Mesh(); bulbs(m, [((RI + .42) * sin(t), -.42, (RI + .42) * cos(t)) for t in np.arange(16) * tau / 16 + tau / 32], .10); f.add('Bulbs', m, (0, 0, 0), 'Ring'); return f


def jury():
    """A bench, a sign and score cards."""
    f = Find('Jury'); m = kit.Mesh(); m.box((0, .35, 1.15), (1.9, .34, .07), M('wood'), .03); [m.tube([(s * 1.5, .35, -.4), (s * 1.5, .35, 1.12)], .09, M('woodd'), 8) for s in (1, -1)]; m.box((0, -.32, .75), (2.0, .06, .55), M('teal'), .05); m.box((0, -.39, .75), (1.75, .02, .38), M('cream'), .03); m.box((0, -.32, 1.36), (2.1, .22, .06), M('red'), .04); f.add('Bench', m)
    for i, x in enumerate((-1.2, 0, 1.2)): m = kit.Mesh(); m.tube([(x + .34, -.12, 1.3), (x + .34, -.12, 1.95)], .025, M('wood'), 6); m.box((x + .34, -.15, 2.12), (.23, .015, .28), M('white'), .02); f.add('Card_%d' % (i + 1), m, (x + .34, -.12, 1.3))
    return f
def sign():
    f = Find('Sign'); m = kit.Mesh(); [m.tube([(s * 1.4, 0, -.6), (s * 1.35, 0, 3.6)], .12, M('woodd'), 9) for s in (1, -1)]; m.box((0, -.10, 2.8), (2.1, .08, .62), M('yellow'), .06, ry(-3)); m.box((.1, -.10, 1.55), (1.7, .07, .36), M('cream'), .05, ry(2)); f.add('Board', m)
    m = kit.Mesh(); m.sheet([[(x, -.22, z) for x in (-.55, 0, .55)] for z in (4.55, 4.0)], M('red'), .12); m.sheet([[(-1.05, -.22, 4.02), (0, -.22, 4.02), (1.05, -.22, 4.02)], [(-.03, -.22, 3.35), (0, -.22, 3.33), (.03, -.22, 3.35)]], M('red'), .12); f.add('Arrow', m, (0, -.2, 4)); return f
