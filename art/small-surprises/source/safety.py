"""Safety Inspection, the props: a hard hat for the crowd's bone `head`, the sign on its stand and a crate full of hats. python safety.py [picture size]     The beaver's half is in beaver_clips.py."""
from crowd import *


def hat(m, c, k=1., mat='yellow', turn_=None, near=True):
    """One size for everybody, so it's too big for all of them. c: the middle of its rim."""
    R_ = turn_ or Matrix.Identity(3); c = V(c); f = lambda x, y, z: c + R_ @ V((x, y, z)) * k; n = 24 if near else 14; X_, Y_ = R_ @ X * k, R_ @ Y * k; rows = []
    for t in np.linspace(0, .97, 7 if near else 4): a = t * pi / 2; rows.append((f(0, .01, .485 * sin(a)), X_ * .445 * cos(a) ** .82, Y_ * .475 * cos(a) ** .82))
    m.loft(rows, M(mat), n); rim = [(f(0, -.02, z), X_ * a, Y_ * b) for z, a, b in ((-.035, .47, .52), (.0, .505, .565), (.030, .47, .52))]; m.loft(rim, M(mat), n)
    m.loft([(f(0, -.36 - .10 * t, -.005 - .045 * t), X_ * w, R_ @ V((0, .10 - .08 * t, .022)) * k) for t, w in ((0, .40), (.6, .37), (1.6, .27), (2.2, .16))], M(mat), 12)      # the peak
    if not near: return
    for x, w in ((0, .050), (-.17, .034), (.17, .034)): m.tube([f(x, -.45 * cos(a) * (1 - .3 * abs(x)), .485 * sin(a) * (1.03 - 1.1 * x * x) + .012) for a in np.linspace(.30, pi - .30, 9)], [(w * k, .030 * k)] * 9, M('white' if x == 0 else mat), 7, X_)
    p = f(0, -.472, .165); q = R_ @ rx(18); m.lathe(p, q @ V((0, -1, 0)), [(-.02, .088 * k), (.018, .088 * k), (.024, .078 * k)], M('navy'), 14); m.box(p + q @ V((0, -.026, 0)) * k, (.055 * k, .008 * k, .018 * k), M('white'), .004, q); m.box(p + q @ V((0, -.026, 0)) * k, (.018 * k, .008 * k, .055 * k), M('white'), .004, q)
def head_hat(): m = kit.Mesh(); hat(m, (0, -.075, 1.665)); [m.tube(curve([(s * .44, -.03, 1.66), (s * .37, -.10, 1.42), (s * .22, -.20, 1.25), (0, -.27, 1.205)], 3), (.026, .010), M('navy'), 6, X) for s in (-1, 1)]; return m


def sign():
    m = kit.Mesh(); W, H = 1.50, 1.066; c = V((0, 0, 2.45)); m.box(c, (W, .07, H), label('helmet', 'yellow', c + V((0, -.07, 0)), X, Z, 2 * W, 2 * H, .10), .05); m.box(c + V((0, .06, 0)), (W - .06, .03, H - .06), M('navy'), .03)
    for s in (-1, 1):
        for y, r in ((-.42, 1), (.52, -1)): m.tube([(s * 1.05, .10, 2.9 if y > 0 else 1.55), (s * 1.12, y, .06)], .06, M('steel'), 8); m.lathe((s * 1.12, y, 0), Z, [(0, .13), (.05, .13), (.10, .07)], M('black'), 10)
        m.tube([(s * 1.11, -.36, .42), (s * 1.11, .46, .42)], .035, M('steel'), 6); [m.bolt((s * 1.30, -.07, z), (0, -1, 0), .045, M('chrome')) for z in (1.62, 3.28)]
        m.box((s * 1.13, .05, .13), (.20, .34, .12), M('straw'), .08)      # sandbags
    m.lathe((0, 0, 3.52), Z, [(-.02, .20), (.05, .20), (.07, .15)], M('navy'), 14); m.ball((0, 0, 3.62), (.16, .16, .20), M('glowr'), 14, 8); [m.tube([V((.18 * cos(a), .18 * sin(a), 3.57)), V((.17 * cos(a), .17 * sin(a), 3.76)), V((0, 0, 3.86))], .016, M('steel'), 5) for a in np.arange(4) * pi / 2]; return m
def crate():
    """Hats in every colour a warehouse has."""
    m = kit.Mesh(); w, d, h = .95, .62, .72
    for z in (.14, .38, .62):
        for s in (-1, 1): m.box((0, s * d, z), (w, .035, .095), M('wood'), .02); m.box((s * w, 0, z), (.035, d, .095), M('wood'), .02)
    for x in (-1, 1):
        for y in (-1, 1): m.box((x * (w - .05), y * (d - .05), h / 2), (.06, .06, h / 2 + .02), M('woodd'), .02)
    m.box((0, 0, .05), (w, d, .04), M('woodd'), .02); m.box((0, 0, .45), (w - .06, d - .06, .06), M('woodd'), .02); r = random.Random(3)
    for i, (x, y, z, c) in enumerate(((-.48, -.10, .62, 'yellow'), (.10, -.12, .66, 'orange'), (.58, .06, .60, 'white'), (-.16, .22, .76, 'red'), (.36, .20, .84, 'yellow'), (-.10, -.05, 1.00, 'teal'))): hat(m, (x, y, z), .72, c, rz(r.uniform(-60, 60)) @ rx(r.uniform(-16, 16)) @ ry(r.uniform(-14, 14)), False)
    return m


if __name__ == '__main__':
    px = next((int(a) for a in sys.argv[1:] if a.isdigit()), 2048); start(); arm = surfer_rig(); done(arm)
    pack('safety-inspection', [Piece('HardHat', {'head': (built(head_hat()), (0, 0, 0))}, (), (460, 140), rig=arm), Piece('InspectionSign', {'all': (built(sign()), (0, 0, 0))}, (), (900, 300), [block((0, .05, 2.4), (1.5, .12, 1.1)), block((0, .05, .7), (1.3, .5, .7))]), Piece('HatCrate', {'all': (built(crate()), (0, 0, 0))}, (), (1100, 340), [block((0, 0, .5), (.98, .66, .5))])], px)
