"""Flying Saucer: a flying cup, more exactly. Auntie came for tea, brought her own, and it hovers whenever it can. The wheels are biscuits."""
from base import *
NAME, TITLE = 'FlyingSaucer', 'FLYING SAUCER'
C = V((.299, .06, .22))
F_, R_ = (.90, -.98, .40), (.90, .98, .40)
SPOON, TEATAG = V((-.46, .52, 1.10)), V((.60, .62, 1.47))
PIVOT = dict(Spoon=SPOON, TeaTag=TEATAG)
CY = -.02                                   # middle of the cup, a little in front
RX_, RY_ = 1.22, 1.55                       # the saucer


def paints():
    paint('china', 'fbfaff', .10, wear=0, grain=.12, ao=.45); paint('blue', '2446c8', .12, wear=0, ao=.4); paint('gold', 'f3b73a', .2, .85); paint('tea', 'a9511c', .06, wear=0, ao=.3); paint('milk', 'e8b07c', .10, wear=0, ao=0); paint('steel', 'dfe4ea', .14, .9); paint('dark', '2b2c3c', .5)
    paint('cookie', 'c98238', .85, wear=0, grain=1, ao=.8); paint('choc', '4a2415', .4, wear=0); paint('cream', 'fff0d2', .6, wear=0); paint('teal', '2ff0d8', .15, wear=0, ao=0); paint('pink', 'ff5fb0', .15, wear=0, ao=0); paint('lemon', 'ffe14a', .2, wear=0, ao=.1); paint('peel', 'ffc21c', .5, wear=0); paint('sugar', 'ffffff', .8, wear=0, grain=.2); paint('jelly', 'ff3340', .12, wear=0, ao=.1); paint('tag', 'fff8e6', .6, wear=0); paint('string', 'efe6d2', .8, wear=0); paint('glow', 'b9fff4', .1, wear=0, ao=0)
    decal('china', 'moonface', (0, CY - .74, 1.165), X, Z, .80, .46, .5, .10)
    for s in (-1, 1): decal('china', 'cow', (s * .74, CY + .02, 1.17), Y * s, Z, .72, .43, .5, .30)
    decal('tag', 'teatag', (TEATAG.x + .02, TEATAG.y, TEATAG.z - .50), Y, Z, .30, .36, .5); decal('tag', 'teatag', (TEATAG.x - .02, TEATAG.y, TEATAG.z - .50), -Y, Z, .30, .36, .5)


def bowl(b, rows, k, n=56, cy=0, sy=1):
    """Turned shape: rows of (radius, height). sy stretches it along the car."""
    b.loft([((0, cy, z), X * r, Y * r * sy) for r, z in rows], m(k), n, False)


def parts():
    paints(); c = C + PILOT; O = {}; g = Mesh(); q = RY_ / RX_
    # ---- the saucer: white, a blue band, a gold edge
    top = [(.50, .735), (.62, .715), (.80, .735), (1.0, .800), (1.12, .858)]; g.loft([((0, 0, z), X * r, Y * r * q) for r, z in top], m('china'), 64, False); g.loft([((0, 0, z), X * r, Y * r * q) for r, z in ((1.12, .858), (1.20, .905))], m('blue'), 64, False)
    g.loft([((0, 0, z), X * r, Y * r * q) for r, z in ((1.20, .860), (1.05, .775), (.86, .690), (.62, .640), (.50, .600), (.44, .560), (.10, .555))], m('china'), 64, True); g.tube([(RX_ * .985 * cos(tau * i / 64), RY_ * .985 * sin(tau * i / 64), .885) for i in range(64)], .032, m('gold'), 8, closed=True)
    for i in range(18):          # the lights every flying saucer has
        a = tau * (i + .5) / 18; p = V((RX_ * .905 * cos(a), RY_ * .905 * sin(a), .845)); g.lathe(p, Z, [(0, .062), (.018, .062), (.026, .050)], m('gold'), 12); g.ball(p + Z * .030, (.050, .050, .042), m(('teal', 'pink', 'lemon')[i % 3]), 12, 6)
    # what makes it hover, when it feels like it
    g.lathe((0, 0, .555), -Z, [(0, .52), (.05, .50), (.09, .40)], m('dark'), 28); g.lathe((0, 0, .462), -Z, [(0, .36), (.02, .34), (.05, .20), (.06, 0)], m('glow'), 24, False); g.lathe((0, 0, .52), -Z, [(0, .53), (.03, .53)], m('gold'), 28)
    # ---- the cup
    cup = [(.40, .70), (.42, .745), (.46, .76), (.58, .84), (.68, .96), (.735, 1.12), (.765, 1.28), (.80, 1.40)]; bowl(g, cup, 'china', 56, CY); bowl(g, [(.80, 1.40), (.745, 1.40)], 'gold', 56, CY); bowl(g, [(.745, 1.40), (.72, 1.28), (.695, 1.14), (.66, 1.02), (.60, .94)], 'china', 56, CY); g.tube([(cos(tau * i / 56) * .772, CY + sin(tau * i / 56) * .772, 1.405) for i in range(56)], .030, m('gold'), 8, closed=True); g.tube([(cos(tau * i / 48) * .455, CY + sin(tau * i / 48) * .455, .757) for i in range(48)], .020, m('blue'), 6, closed=True)
    # tea, with a swirl of milk. Drivers sit in it up to the belt, nobody complains
    n = 44; v = len(g.v); rr = [.0, .16, .30, .44, .56, .690]; zt = 1.115
    for i, r in enumerate(rr): g.v += [V((cos(tau * j / n) * r, CY + sin(tau * j / n) * r, zt + .008 * sin(j * tau / n * 3 + r * 9) * (0 < r < .66))) for j in range(n)]
    for i in range(len(rr) - 1):
        for j in range(n): a = (j / n * 2 + i * .23) % 1; f_ = [v + i * n + j, v + (i + 1) * n + j, v + (i + 1) * n + (j + 1) % n, v + i * n + (j + 1) % n]; g.face(f_ if i else [f_[0], f_[1], f_[2]], m('milk' if a < .26 and 1 <= i <= 3 else 'tea'))
    # handle at the back
    h = curve([(0, CY + .73, 1.30), (0, CY + .93, 1.36), (0, CY + 1.10, 1.24), (0, CY + 1.10, 1.02), (0, CY + .92, .90), (0, CY + .70, .97)], 5); g.tube(h, [(.075, .050)] * len(h), m('china'), 12, axis=X); g.tube([V(p) + V((0, .052 * (V(p).y - CY - .8) * 2.2, .0)) for p in h[3:20]], .018, m('gold'), 6)
    # ---- on the saucer: two sugar cubes, two jellies for tail lamps, a biscuit, and headlamps on stalks like snail eyes
    for x, y, z, t in ((-.55, 1.02, .86, .4), (-.36, 1.12, .85, -.3), (-.47, 1.06, 1.02, .9)): g.box((x, y, z), (.085, .085, .080), m('sugar'), .014, (0, 0, t))
    for s in (-1, 1):
        g.lathe((s * .78, 1.10, .80), V((s * .1, .35, 1)), [(0, .098), (.03, .100), (.11, .070), (.13, .040), (.135, 0)], m('jelly'), 16, False); p = V((s * .56, -1.12, .84)); e = p + V((s * .03, -.10, .27)); g.tube(curve([p, p + V((0, -.01, .14)), e], 4), .022, m('steel'), 8); g.ball(e, .098, m('china'), 16, 9); d = V((s * .10, -1, .08)).normalized(); g.lathe(e + d * .055, d, [(0, .084), (.018, .084), (.026, .070)], m('gold'), 16); g.lathe(e + d * .08, d, [(0, .070), (.022, .052), (.030, 0)], m('lemon'), 14, False)
    bk = V((.60, -.93, .87)); g.lathe(bk, V((.25, -.25, 1)), [(-.02, .175), (.0, .185), (.025, .180), (.035, .15), (.037, 0)], m('cookie'), 20, False)
    for i in range(7): a = i * 2.4; g.ball(bk + V((cos(a) * .05 * sqrt(i), sin(a) * .05 * sqrt(i), .030 - .012 * cos(a) * sqrt(i) * .9 + .012 * sin(a) * sqrt(i) * .9)), (.022, .022, .014), m('choc'), 7, 4)
    # a slice of lemon on the rim
    L = V((.80, CY - .20, 1.44)); nn = V((.35, -.9, .1)).normalized(); g.lathe(L - nn * .018, nn, [(0, .165), (0, .180), (.036, .180), (.036, .165)], m('peel'), 26, False, closed=True); g.lathe(L - nn * .014, nn, [(0, .167), (.028, .167)], m('cream'), 26); uu = nn.cross(Z).normalized(); vv = uu.cross(nn)
    for i in range(8):
        a0, a1 = tau * (i + .10) / 8, tau * (i + .90) / 8
        for sd in (-1, 1): k = [L + nn * sd * .0175 + uu * cos(a) * r + vv * sin(a) * r for a, r in ((a0, .03), (a0, .148), ((a0 + a1) / 2, .152), (a1, .148), (a1, .03))]; w = len(g.v); g.v += k; N_ = (k[1] - k[0]).cross(k[2] - k[0]).dot(nn) * sd; g.face([w + j for j in range(5)][::1 if N_ > 0 else -1], m('lemon'), True)
    for x, y, r in (F_, R_):
        for s in (-1, 1): g.tube([(s * .40, y * .62, .62), (s * .62, y * .92, .52), (s * .76, y, r)], .050, m('steel'), 10); g.tube([(s * .72, y, r), (s * .88, y, r)], .06, m('gold'), 12)
    # the drivers' back rest is a biscuit that somebody dunked
    s_ = Mesh(); p = C + PILOT + V((0, .235, 1.03)); s_.lathe(p, V((0, .99, .12)), [(-.03, .23), (-.02, .245), (.05, .245), (.065, .22)], m('cookie'), 26)
    for i in range(9): a = i * 2.4; r = .068 * sqrt(i); s_.ball(p + V((cos(a) * r, .068 - .12 * sin(a) * r, sin(a) * r)), (.026, .014, .026), m('choc'), 7, 4); s_.ball(p + V((cos(a) * r, -.032 - .12 * sin(a) * r, sin(a) * r)), (.024, .010, .024), m('choc'), 7, 4)
    w = C + WHEEL; s_.tube([w + (X * cos(tau * i / 24) + UP * sin(tau * i / 24)) * .191 for i in range(24)], .0185, m('gold'), 8, closed=True)
    for a in (90, 210, 330): a = radians(a); s_.tube([w + AXIS * -.03, w + (X * cos(a) + UP * sin(a)) * .185], .013, m('steel'), 6)
    s_.lathe(w - AXIS * .045, AXIS, [(0, .045), (.03, .052), (.045, .034)], m('pink'), 12); s_.tube([w - AXIS * .04, w - AXIS * .34], .024, m('steel'), 8)
    O['Body'] = [g.build('china'), s_.build('seat')]
    # ---- the spoon: it stirs, and it is the aerial
    k = Mesh(); a = SPOON; d = V((-.30, .30, 1)).normalized(); k.tube([a - d * .10, a + d * .25, a + d * .70, a + d * .84], [(.022, .013), (.018, .012), (.020, .012), (.034, .014)], m('steel'), 8, axis=X); e = a + d * .98; u = d; s1 = d.cross(Y).normalized(); n1 = s1.cross(d)
    k.loft([(e + n1 * z, s1 * .115 * r, u * .165 * r) for r, z in ((0, .045), (.5, .036), (.85, .010), (1, -.015), (.93, -.012), (.6, .022), (0, .030))], m('steel'), 18, False); k.ball(e + n1 * -.05, .026, m('jelly'), 10, 6); k.tube([e + n1 * .03, e - n1 * .05], .007, m('steel'), 5); O['Spoon'] = [k.build('spoon')]
    # ---- the label of the tea bag. The string comes with it
    t = Mesh(); a = TEATAG; t.tube(curve([a, a + V((.04, .02, -.04)), a + V((.05, .02, -.20)), a + V((0, 0, -.32))], 3), .009, m('string'), 6); t.box(a - Z * .50, (.012, .165, .165), m('tag'), .008); t.loft([(a - Z * .30 + Z * z, X * .012, Y * w_) for z, w_ in ((0, .05), (-.035, .165))], m('tag'), 4, True, .6, True); O['TeaTag'] = [t.build('label')]
    # ---- a biscuit wheel: two halves with cream between them
    f = Mesh(); r_, w = F_[2], .135; x = lambda a_: a_ * w
    for s in (-1, 1): f.lathe((0, 0, 0), X * s, [(.030, 0), (.030, r_ * .985), (.050, r_), (w * .80, r_), (w * .97, r_ * .95), (w, r_ * .86), (w * .97, r_ * .55), (w * 1.0, 0)], m('cookie'), 30, False)
    f.lathe((0, 0, 0), X, [(-.034, r_ * .955), (0, r_ * .985), (.034, r_ * .955)], m('cream'), 30, False)
    for i in range(24): a = tau * i / 24; [f.box((s * .085, cos(a) * r_ * .992, sin(a) * r_ * .992), (.034, .020, .012), m('cookie'), .006, (a - pi / 2, 0, 0)) for s in (-1, 1)]
    for i in range(1, 16): a = i * 2.39996; r = .082 * sqrt(i); f.ball((w * .985, cos(a) * r, sin(a) * r), (.022, .030, .030), m('choc'), 8, 5)
    f.lathe((0, 0, 0), X, [(w * .9, .075), (w * 1.12, .070), (w * 1.25, .045), (w * 1.28, 0)], m('gold'), 16, False); O['Biscuit'] = [f.build('biscuit')]
    done(); return {k_: join(k_, v_) for k_, v_ in O.items()}


def place(A): W = A.pop('Biscuit'); O = dict(A); O.update(wheels(W, W, F_, R_)); return O
def pose(O, spoon=(0, 0), tag=0): O['Spoon'].rotation_euler = (radians(spoon[0]), radians(spoon[1]), 0); O['TeaTag'].rotation_euler = (radians(tag), 0, 0)
