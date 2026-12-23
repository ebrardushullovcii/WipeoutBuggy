"""The Golden Duck: the duck, its nest, its pond and the throne on a spring that carries it above every roof."""
from base import *


def duck():
    """1.27 m tall with its crown. Origin under the belly."""
    f = Find('Duck'); G = M('gold')
    body = solid('b', [('+', ell((0, .04, .34), (.41, .54, .33)), 0), ('+', cone((0, .38, .42), (0, .72, .72), .22, .045), .16), ('+', cone((-.07, .42, .42), (-.10, .66, .66), .14, .03), .08), ('+', cone((.07, .42, .42), (.10, .66, .66), .14, .03), .08), ('+', cone((0, -.16, .50), (0, -.24, .74), .23, .19), .14), ('-', rbox((0, 0, -.06), (1, 1, .10), .01), .02)], 5200, G, .024)
    m = kit.Mesh(); m.tube(curve([(.222 * sin(t), -.215 + .205 * -cos(t), .665 + .035 * cos(t)) for t in np.linspace(0, tau, 13)[:-1]], 2, True), .026, M('velvet'), 7, closed=True)
    f.add('Body', [body, m]); m = kit.Mesh(); m.box((0, -.505, .455), (.135, .012, .085), label('tag', 'cream', (0, -.505, .455), X, rx(-14) @ Z, .27, .17), .01, rx(-14)); m.tube([(0, -.425, .645), (0, -.482, .535)], .007, M('velvetd'), 5); m.lathe((0, -.482, .525), (0, -1, .2), [(-.02, .02), (.02, .02)], M('gold'), 8); f.add('Tag', m, (0, -.425, .645), 'Body')
    head = solid('h', [('+', ell((0, -.27, .90), (.30, .31, .285)), 0), ('+', ell((.155, -.42, .83), (.125, .12, .11)), .06), ('+', ell((-.155, -.42, .83), (.125, .12, .11)), .06), ('+', cone((0, -.20, 1.15), (.02, -.04, 1.29), .05, .010), .05), ('+', cone((0, -.12, 1.14), (.03, .08, 1.22), .045, .008), .05), ('+', cone((0, -.10, 1.10), (-.03, .13, 1.12), .045, .008), .05)], 4200, G, .02)
    m = kit.Mesh()
    for x in (1, -1): eye(m, (x * .125, -.505, .985), .108, (x * .06, -1, -.04), big=.70); m.ball((x * .215, -.50, .845), (.05, .022, .035), M('pink'), 10, 6, rz(x * 28))
    # a broad beak with a smirk: the corners turn up
    m.sheet([[(.215 * s * w, -.50 - d * (1 - .72 * s * s), z - .02 + .03 * s * s) for s in np.linspace(-1, 1, 13)] for w, d, z in ((.80, -.07, .925), (.84, .0, .912), (.92, .09, .885), (1.02, .16, .87), (1.0, .225, .868), (.84, .275, .88), (.55, .30, .90))], M('beak'), .04)
    for x in (1, -1): m.ball((x * .045, -.715, .882), (.014, .02, .009), M('ink'), 7, 4)
    f.add('Head', [head, m], (0, -.22, .68), 'Body')
    m = kit.Mesh(); m.sheet([[(.19 * s * w, -.49 - d * (1 - .72 * s * s), z - .02 + .03 * s * s) for s in np.linspace(-1, 1, 11)] for w, d, z in ((.9, 0, .845), (1, .10, .838), (.98, .18, .838), (.6, .235, .85))], M('beak'), .032); m.ball((0, -.58, .862), (.075, .10, .018), M('velvet'), 10, 5); f.add('Beak', m, (0, -.48, .865), 'Head')
    for x, n in ((1, 'L'), (-1, 'R')): m = kit.Mesh(); lid(m, (x * .125, -.505, .985), .108, G, .60, x * 12); m.tube([(x * .035, -.615, 1.055), (x * .13, -.63, 1.045), (x * .225, -.565, 1.065), (x * .27, -.52, 1.10)], [.008, .012, .010, .004], M('goldd'), 6, Z); f.add('Lid_' + n, m, (x * .125, -.505, .985), 'Head')
    m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(0, .125), (.055, .13), (.06, .115), (.01, .11)], M('goldd'), 24, closed=True)
    for a in np.arange(6) * tau / 6: d = V((cos(a), sin(a), 0)); m.tube([d * .122 + Z * .04, d * .145 + Z * .15], [(.05, .012), (.006, .006)], M('goldd'), 6, axis=V((-sin(a), cos(a), 0))); m.ball(d * .147 + Z * .158, .019, M('velvet'), 8, 5); m.ball(V((cos(a + .52), sin(a + .52), 0)) * .13 + Z * .03, .014, M('teal'), 7, 4)
    o = m.build('c'); o.data.transform(Matrix.Translation((-.10, -.24, 1.145)) @ (ry(-18) @ rx(-6)).to_4x4()); f.add('Crown', o, (-.10, -.24, 1.14), 'Head')
    for s, n in ((1, 'L'), (-1, 'R')): w = solid('w', [('+', ell((s * .41, .06, .42), (.07, .29, .17), (radians(-14), 0, 0)), 0)] + [('+', cone((s * .42, .20, .40 + .07 * i), (s * (.45 + .015 * i), .44 + .035 * i, .43 + .10 * i), .075, .02), .05) for i in range(3)], 1100, G, .02); f.add('Wing_' + n, w, (s * .37, -.14, .47), 'Body')
    return f


def _up(h=0, l=0, b=0, w=0, **k):
    """head pitch, lids (0 as built, minus is wider open, plus is shut), beak, wings"""
    return dict(dict(Lid_L=(l, 0, 0), Lid_R=(l, 0, 0), Beak=(b, 0, 0), Wing_L=(0, -w, 0), Wing_R=(0, w, 0), Head=(h, 0, 0)), **k)
def blink(t, *at): return max([0] + [max(0, 1 - abs(t - a) / .10) for a in at]) * 42
def idle(t): return _up(-5 + 2 * S(t, 4), blink(t, 1.1, 3.2), 0, 2 + 2 * S(t, 2), Body=dict(size=(1 + .008 * S(t, 2), 1 + .008 * S(t, 2), 1 - .010 * S(t, 2))), Head=(-5 + 2 * S(t, 4), 0, K(t % 4, (.8, 0), (1.3, 26), (2.4, 26), (3.2, -14), (3.7, -14), (4, 0))))
def quack(t): q = max(0, S(t, .5)) ** .6; return _up(0, -6, 26 * q, 6 + 10 * q, Head=dict(rot=(-14 * q, 0, 5 * S(t, 1)), move=(0, -.03 * q, .02 * q)), Tag=(-10 * q, 0, 6 * S(t, 1)), Body=dict(size=(1 - .02 * q, 1 - .02 * q, 1 + .035 * q)), Crown=(-8 * q, 0, 0))
def offended(t):      # every bump is an insult
    return _up(0, K(t, (0, 0), (.08, -34), (.35, -34), (.55, 40), (2.0, 40), (2.3, 0)), K(t, (0, 0), (.08, 30), (.40, 24), (.55, 0)), K(t, (0, 0), (.10, 48), (.45, 20), (.7, 34), (2.0, 34), (2.4, 2)), Head=(K(t, (0, 0), (.08, 16), (.3, -10), (.6, -24), (2.0, -24), (2.4, -5)), 0, K(t, (.4, 0), (.75, 58), (1.4, 58), (1.55, 50), (1.7, 58), (2.0, 58), (2.4, 0))), Body=dict(move=(0, 0, K(t, (0, 0), (.09, .13), (.24, 0))), size=(1, 1, 1 + .10 * shake(t, .24, 5, 9))), Crown=dict(rot=(0, 0, 0), move=(0, 0, K(t, (.05, 0), (.17, .20), (.32, 0)))))
def beam(t):      # she sees her pond
    j = abs(S(t, .8)); return _up(0, -30, 14 + 10 * max(0, S(t, .4)), 30 + 34 * S(t, .2), Body=dict(move=(0, 0, .13 * j), rot=(0, 5 * S(t, .8), 0), size=(1 + .05 * (1 - j), 1 + .05 * (1 - j), 1 - .07 * (1 - j))), Head=(-10 + 5 * S(t, .8), 6 * S(t, .8, .1), 0))
def leap(t):      # the game carries her along the arc
    return _up(K(t, (0, 0), (.25, 12), (.45, -22), (1.1, -12), (1.4, 8)), -30, K(t, (.2, 0), (.4, 28), (1.1, 28), (1.3, 0)), K(t, (.2, 4), (.4, 80), (1.0, 80), (1.4, 10)) + (22 * S(t, .16) if .4 < t < 1 else 0), Body=dict(rot=(K(t, (0, 0), (.25, 6), (.45, -24), (1.0, 18), (1.4, 0)), 0, 0), size=K(t, (0, (1, 1, 1)), (.25, (1.12, 1.12, .78)), (.42, (.92, .92, 1.16)), (1.0, (1, 1, 1)), (1.12, (1.14, 1.14, .8)), (1.4, (1, 1, 1)))))
def swim(t): return _up(-8, -8 + blink(t, 1.7), 8, 6 + 5 * S(t, 1), Body=dict(rot=(3 * S(t, 2), 4 * S(t, 4), 7 * S(t, 1)), move=(0, 0, -.09 + .02 * S(t, 2, .2))), Head=(-8 + 3 * S(t, 2, .3), 0, 12 * S(t, 4)))
CLIPS = {'Duck': dict(Idle=Clip(4, idle, True, 'Sits, looks down on everybody'), Quack=Clip(1, quack, True, 'Never stops while she is carried'), Offended=Clip(2.4, offended, False, 'For every bump. The crown hops, she turns away'), Beam=Clip(1.6, beam, True, 'When her pond comes into view, within about 60 m'), Leap=Clip(1.4, leap, False, 'From the cushion into the pond. In the air from 0.42 to 1.0 s'), Swim=Clip(4, swim, True, 'In the pond, for the rest of the round'))}


def throne(h=1.25):
    """Stands on the pole. The spring puts the duck above everything else up there."""
    f = Find('Throne'); m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(-.05, .046), (-.05, .062), (.05, .066), (.09, .085), (.16, .08)], M('goldd'), 18); f.add('Foot', m)
    m = kit.Mesh(); m.tube([(.075 * cos(t), .075 * sin(t), .15 + (h - .16) * t / (tau * 9)) for t in np.linspace(0, tau * 9, 9 * 12)], .017, M('chrome'), 6); m.lathe((0, 0, .1), Z, [(0, .028), (h - .12, .028)], M('goldd'), 8); f.add('Spring', m, (0, 0, .14), 'Foot')
    c = solid('k', [('+', rbox((0, 0, h + .11), (.50, .56, .11), .10), 0), ('-', ell((0, .02, h + .56), (.42, .52, .42)), .06)], 1800, M('velvet'), .03); m = kit.Mesh()
    m.tube([(sx * x, sy * y, h + .11) for sx, sy, x, y in ((-1, -1, .49, .55), (1, -1, .49, .55), (1, 1, .49, .55), (-1, 1, .49, .55))], .024, M('gold'), 6, closed=True)
    for x in (1, -1):
        for y in (1, -1): p = V((x * .49, y * .55, h + .11)); m.ball(p, .055, M('gold'), 10, 6); m.lathe(p - Z * .05, -Z, [(0, .018), (.03, .045), (.05, .036), (.17, .058), (.18, .04)], M('gold'), 9)
    m.lathe((0, 0, h - .08), Z, [(0, .07), (.05, .10), (.08, .30), (.11, .30)], M('goldd'), 20); f.add('Cushion', [c, m], (0, 0, h - .06), 'Spring'); return f
def sway(t): return dict(Spring=(1.5 * S(t, 2), 1.8 * S(t, 2, .25), 0), Cushion=(-1 * S(t, 2), -1.2 * S(t, 2, .25), 0))
def bump(t): q = shake(t, 0, 3.2, 2.6); return dict(Spring=dict(rot=(3 * q, 2 * shake(t, 0, 2.6, 2.6), 0), size=(1, 1, 1 - .12 * q)), Cushion=(-7 * q, 0, 0))
CLIPS['Throne'] = dict(Sway=Clip(2, sway, True, 'While driving'), Bump=Clip(1.4, bump, False, 'Landing or crash, together with Offended'))


def pole():
    """Exactly one metre tall. The game stretches it in Z to the length in places.json, and the throne stands on its end."""
    f = Find('Pole'); m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(0, .046), (1, .046)], M('gold'), 14); f.add('Pole', m); m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(-.05, .095), (.03, .095), (.05, .075), (.09, .056)], M('goldd'), 18); [m.bolt((.078 * cos(a), .078 * sin(a), .032), Z, .013, M('steel')) for a in np.arange(5) * tau / 5]; f.add('Clamp', m); return f


def nest():
    """Golden straw behind a velvet rope, on a step that is much too grand. 3.9 m across."""
    f = Find('Nest'); r = random.Random(4); m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(-.5, 1.52), (.06, 1.5), (.12, 1.42), (.14, 1.0)], M('cream'), 36); m.lathe((0, 0, .13), Z, [(0, 1.15), (.09, 1.12), (.12, .95)], M('velvet'), 32); m.tube([(1.13 * cos(a), 1.13 * sin(a), .17) for a in np.arange(32) * tau / 32], .03, M('gold'), 6, closed=True)
    for i in range(210):
        a = r.uniform(0, tau); q = r.gauss(.68, .075); z = .27 + r.uniform(0, .27) * (1 - abs(q - .68) * 2); t = a + pi / 2 + r.uniform(-.5, .5); l = r.uniform(.22, .40); c = V((q * cos(a), q * sin(a), z)); d = V((cos(t), sin(t), r.uniform(-.22, .3))) * l; m.tube([c - d, c + V((cos(a), sin(a), 0)) * .05, c + d], r.uniform(.015, .025), M(r.choice(('straw', 'gold', 'straw', 'goldd'))), 4)
    for i in range(4):
        a = tau * i / 4 + pi / 4; p = V((1.75 * cos(a), 1.75 * sin(a), 0)); m.lathe(p - Z * .4, Z, [(0, .2), (.42, .2), (.46, .15), (.50, .055), (1.12, .045)], M('gold'), 14); m.lathe(p + Z * .84, Z, [(-.03, .065), (.03, .065)], M('goldd'), 12); m.ball(p + Z * .98, .085, M('gold'), 12, 7)
        if i == 2: continue      # the open side
        b = V((1.75 * cos(a + pi / 2), 1.75 * sin(a + pi / 2), 0)); m.tube(curve([p + Z * .86, p.lerp(b, .25) + Z * .62, p.lerp(b, .5) + Z * .54, p.lerp(b, .75) + Z * .62, b + Z * .86], 3), .04, M('velvet'), 8)
    f.add('Base', m); m = kit.Mesh(); m.tube([(-1.95, -1.35, -.4), (-1.95, -1.35, 1.0)], .035, M('gold'), 8); m.box((-1.95, -1.39, 1.12), (.42, .022, .24), label('nest', 'cream', (-1.95, -1.39, 1.12), X, Z, .84, .48), .02); m.box((-1.95, -1.365, 1.12), (.45, .018, .27), M('gold'), .02); f.add('Board', m); return f


def pond():
    """A bathing pond for one very important duck. 9.7 m across, the edge is so low that every car drives through it."""
    f = Find('Pond'); r = random.Random(2); m = kit.Mesh(); n = 28
    for i in range(n): a = tau * i / n; k = r.uniform(.85, 1.15); m.ball((4.35 * cos(a), 4.35 * sin(a), .0), (.42 * k, .54, .15 * k), M('gold' if i % 7 == 3 else ('stone', 'cream')[i % 2]), 10, 6, rz(degrees(a)), .75)
    m.lathe((0, 0, 0), Z, [(-.6, 4.7), (-.05, 4.75), (-.04, 4.2)], M('stone'), 40, cap=False); f.add('Edge', m); m = kit.Mesh(); m.lathe((0, 0, 0), Z, [(-.3, 4.25), (.05, 4.25)], M('water'), 40); f.add('Water', m)
    m = kit.Mesh(); m.lathe((0, 1.9, 0), Z, [(-.3, 1.02), (.10, .98), (.17, .84)], M('velvet'), 28); m.tube([(1.02 * cos(a), 1.9 + 1.02 * sin(a), .05) for a in np.arange(28) * tau / 28], .07, M('gold'), 7, closed=True); m.tube([(.62, 2.3, .1), (.62, 2.3, 2.5)], .05, M('white'), 8)
    f.add('Island', m); m = kit.Mesh(); m.box((-1.25, 2.55, .55), (.03, .03, .55), M('gold'), .01); m.box((-1.25, 2.50, 1.05), (.46, .022, .20), label('pond', 'cream', (-1.25, 2.50, 1.05), X, Z, .92, .40), .02); f.add('Board', m)
    m = kit.Mesh(); c = V((.62, 2.3, 2.55)); k = 10; e = lambda t, q, z: c + V((q * cos(t), q * sin(t), z))
    for i in range(k):
        a, b = tau * i / k, tau * (i + 1) / k; h = (a + b) / 2; m.sheet([[e(a, .04, .03), e(h, .04, .03), e(b, .04, .03)], [e(a, .75, -.10), e(h, .74, -.13), e(b, .75, -.10)], [e(a, 1.45, -.42), e(h, 1.40, -.48), e(b, 1.45, -.42)]], M(('gold', 'white')[i % 2]), .03)
        m.sheet([[e(a, 1.45, -.42), e(h, 1.40, -.48), e(b, 1.45, -.42)], [e(a * .8 + b * .2, 1.47, -.56), e(h, 1.43, -.66), e(a * .2 + b * .8, 1.47, -.56)]], M(('white', 'gold')[i % 2]), .025)
    m.ball(c + Z * .10, .09, M('gold'), 10, 6); f.add('Umbrella', m, c)
    for s, n in ((1, 'L'), (-1, 'R')):      # two smaller golden admirers spit water
        m = kit.Mesh(); p = V((s * 3.15, 3.0, 0)); m.lathe(p, Z, [(-.4, .44), (.46, .36), (.52, .46), (.64, .46), (.68, .2)], M('cream'), 20); m.ball(p + Z * .95, (.25, .31, .23), M('gold'), 14, 8); m.tube([p + V((0, .2, 1.0)), p + V((0, .40, 1.16))], [.10, .02], M('gold'), 8); m.ball(p + V((0, -.15, 1.26)), .185, M('gold'), 14, 8); m.tube([p + V((0, -.30, 1.25)), p + V((0, -.45, 1.23))], [(.085, .032), (.065, .016)], M('beak'), 8, axis=X); [m.ball(p + V((x, -.31, 1.31)), .028, M('ink'), 7, 5) for x in (.07, -.07)]; f.add('Fountain_' + n, m, p + Z * .7)
    return f
def greet(t): q = K(t, (0, (1., 1., 1.)), (.15, (1.15, 1.15, .8)), (.3, (.92, .92, 1.15)), (.5, (1., 1., 1.))); return dict(Umbrella=dict(rot=(0, 0, K(t, (0, 0), (1.2, 36))), size=K(t, (0, (.16, .16, 1.5)), (.25, (1.15, 1.15, .85)), (.4, (.96, .96, 1.05)), (.55, (1., 1., 1.)))), Fountain_L=dict(size=q), Fountain_R=dict(size=q))
CLIPS['Pond'] = dict(Greet=Clip(1.2, greet, False, 'She has arrived: the umbrella pops open, the fountains start'))
FINDS = dict(Duck=duck, Throne=throne, Pole=pole, Nest=nest, Pond=pond)
