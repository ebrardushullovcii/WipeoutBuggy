"""The Golden Duck: the duck, its nest, its pond and the throne on a spring that carries it above every roof."""
from base import *


def duck():
    """1.15 m tall with its crown. Origin under the belly."""
    f = Find('Duck'); G = M('gold')
    body = solid('b', [('+', ell((0, .04, .34), (.41, .54, .33)), 0), ('+', cone((0, .38, .42), (0, .70, .70), .22, .05), .16), ('+', cone((0, -.18, .50), (0, -.24, .74), .22, .19), .14), ('-', rbox((0, 0, -.06), (1, 1, .10), .01), .02)], 5200, G, .026)
    m = kit.Mesh(); m.tube(curve([(.30 * sin(t), -.215 + .24 * -cos(t), .60 + .03 * cos(t)) for t in np.linspace(0, tau, 13)[:-1]], 2, True), .024, M('velvet'), 6, closed=True)
    m.box((0, -.52, .43), (.115, .012, .085), M('white'), .01, rx(-14)); m.tube([(0, -.47, .57), (0, -.515, .51)], .006, M('ink'), 5)      # price tag
    f.add('Body', [body, m])
    head = solid('h', [('+', ell((0, -.27, .90), (.30, .31, .285)), 0), ('+', ell((.13, -.44, .84), (.13, .12, .11)), .06), ('+', ell((-.13, -.44, .84), (.13, .12, .11)), .06), ('+', cone((0, -.20, 1.15), (.02, -.06, 1.27), .05, .012), .05), ('+', cone((0, -.14, 1.14), (.03, .04, 1.20), .045, .01), .05)], 4200, G, .022)
    m = kit.Mesh()
    for x in (1, -1): eye(m, (x * .125, -.505, .985), .105, (x * .06, -1, -.04), big=.70); lid(m, (x * .125, -.50, .985), .098, G, .60, x * 12)
    m.sheet([[(.20 * s * w, -.55 - d * (1 - .75 * s * s), z + .02 * s * s) for s in np.linspace(-1, 1, 9)] for w, d, z in ((1, 0, .885), (1.12, .10, .875), (1.02, .19, .90), (.62, .24, .935))], M('beak'), .035)
    f.add('Head', [head, m], (0, -.22, .68), 'Body')
    m = kit.Mesh(); m.sheet([[(.17 * s * w, -.53 - d * (1 - .7 * s * s), z + .015 * s * s) for s in np.linspace(-1, 1, 9)] for w, d, z in ((1, 0, .85), (1, .12, .842), (.7, .18, .845))], M('beak'), .03); f.add('Beak', m, (0, -.50, .86), 'Head')
    m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(0, .125), (.055, .13)], M('goldd'), 20); [m.tube([(.125 * cos(a), .125 * sin(a), .05), (.145 * cos(a), .145 * sin(a), .15)], [.035, .006], M('goldd'), 5) for a in np.arange(6) * tau / 6]; [m.ball((.147 * cos(a), .147 * sin(a), .155), .018, M('velvet'), 8, 5) for a in np.arange(6) * tau / 6]
    o = m.build('c'); o.data.transform(Matrix.Translation((-.10, -.24, 1.145)) @ (ry(-18) @ rx(-6)).to_4x4()); f.add('Crown', o, (-.10, -.24, 1.14), 'Head')
    for s, n in ((1, 'L'), (-1, 'R')): w = solid('w', [('+', ell((s * .41, .08, .42), (.075, .30, .17), (radians(-14), 0, 0)), 0), ('+', cone((s * .42, .28, .46), (s * .46, .50, .60), .10, .02), .08)], 900, G, .022); f.add('Wing_' + n, w, (s * .37, -.10, .47), 'Body')
    return f


def throne(h=1.25):
    """Clamps to the roof. The spring puts the duck above everything else up there."""
    f = Find('Throne'); m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(0, .17), (.05, .17), (.07, .11), (.16, .09)], M('goldd'), 20); f.add('Foot', m)
    m = kit.Mesh(); m.tube([(.085 * cos(t), .085 * sin(t), .14 + (h - .14) * t / (tau * 9)) for t in np.linspace(0, tau * 9, 9 * 14)], .02, M('chrome'), 6); m.lathe((0, 0, .1), Z, [(0, .03), (h - .15, .03)], M('goldd'), 8); f.add('Spring', m, (0, 0, .14), 'Foot')
    c = solid('k', [('+', rbox((0, 0, h + .11), (.50, .56, .11), .10), 0), ('-', ell((0, .02, h + .56), (.42, .52, .42)), .06)], 1800, M('velvet'), .03); m = kit.Mesh()
    for x in (1, -1):
        for y in (1, -1): p = V((x * .47, y * .53, h + .11)); m.ball(p, .05, M('gold'), 10, 6); m.lathe(p - Z * .05, -Z, [(0, .018), (.03, .045), (.16, .06)], M('gold'), 9)
    m.lathe((0, 0, h - .06), Z, [(0, .10), (.06, .30), (.09, .30)], M('goldd'), 20); f.add('Cushion', [c, m], (0, 0, h - .04), 'Spring'); return f


def nest():
    """Golden straw behind a velvet rope, on a step that is much too grand. 3.4 m across."""
    f = Find('Nest'); r = random.Random(4); m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(-.4, 1.5), (.06, 1.5), (.12, 1.42), (.14, 1.0)], M('cream'), 32); m.lathe((0, 0, .13), Z, [(0, 1.15), (.09, 1.12), (.12, .95)], M('velvet'), 28)
    for i in range(170):
        a = r.uniform(0, tau); R_ = r.gauss(.66, .07); z = .27 + r.uniform(0, .28); t = a + pi / 2 + r.uniform(-.5, .5); l = r.uniform(.22, .42); c = V((R_ * cos(a), R_ * sin(a), z)); d = V((cos(t), sin(t), r.uniform(-.25, .35))) * l; m.tube([c - d, c + V((cos(a), sin(a), 0)) * .04, c + d], .022, M(r.choice(('straw', 'gold', 'straw', 'goldd'))), 4)
    for i in range(4):
        a = tau * i / 4 + pi / 4; p = V((1.72 * cos(a), 1.72 * sin(a), 0)); m.lathe(p - Z * .3, Z, [(0, .2), (.33, .2), (.37, .06), (1.05, .045)], M('gold'), 14); m.ball(p + Z * .98, .085, M('gold'), 12, 7)
        if i == 2: continue      # the open side
        b = V((1.72 * cos(a + pi / 2), 1.72 * sin(a + pi / 2), 0)); m.tube(curve([p + Z * .86, p.lerp(b, .25) + Z * .62, p.lerp(b, .5) + Z * .54, p.lerp(b, .75) + Z * .62, b + Z * .86], 3), .04, M('velvet'), 8)
    f.add('Base', m); return f


def pond():
    """A bathing pond for one very important duck. 9 m across, the edge is so low that every car drives through it."""
    f = Find('Pond'); r = random.Random(2); m = kit.Mesh(); n = 26
    for i in range(n): a = tau * i / n; k = r.uniform(.85, 1.15); m.ball((4.3 * cos(a), 4.3 * sin(a), .02), (.40 * k, .56, .15 * k), M(('stone', 'cream', 'gold')[i % 3 if i % 6 == 2 else i % 2]), 10, 5, rz(degrees(a)), .75)
    f.add('Edge', m); m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(-.3, 4.25), (.06, 4.25)], M('water'), 40); f.add('Water', m)
    m = kit.Mesh()      # the bathing island, with an umbrella
    m.lathe((0, 1.9, 0), Z, [(-.2, 1.0), (.12, .98), (.20, .86)], M('velvet'), 24); m.lathe((0, 1.9, 0), Z, [(-.2, 1.1), (.10, 1.08)], M('gold'), 24)
    m.tube([(.62, 2.3, .1), (.62, 2.3, 2.5)], .05, M('white'), 8); f.add('Island', m)
    m = kit.Mesh(); c = V((.62, 2.3, 2.55)); k = 10
    for i in range(k): a, b = tau * i / k, tau * (i + 1) / k; e = lambda t, q, z: c + V((q * cos(t), q * sin(t), z)); m.sheet([[c + Z * .02, c + Z * .021], [e(a, .75, -.12), e(b, .75, -.12)], [e(a, 1.45, -.45), e(b, 1.45, -.45)]], M(('gold', 'white')[i % 2]), .03)
    m.ball(c + Z * .06, .09, M('gold'), 10, 6); f.add('Umbrella', m, c)
    m = kit.Mesh()
    for s in (1, -1): m.lathe((s * 3.0, 2.9, 0), Z, [(-.3, .42), (.5, .36), (.56, .46), (.66, .46), (.70, .2)], M('cream'), 18); m.ball((s * 3.0, 2.9, .98), (.24, .30, .22), M('gold'), 12, 7); m.ball((s * 3.0, 2.72, 1.27), .17, M('gold'), 12, 7); m.tube([(s * 3.0, 2.58, 1.26), (s * 3.0, 2.44, 1.24)], [(.08, .03), (.06, .015)], M('beak'), 8, axis=X)
    f.add('Fountains', m); return f
