"""The Leap of Shame: five hoops held up by seagulls, so they can hang above any cliff, and a jury that laughs when you miss."""
from base import *
RI, RT = 5.6, .50      # open radius and thickness of the ring. 11.2 m of room for a car 3.6 m wide


def gull():
    """Origin in the chest, 1 m long. The hoops use it 2.6 times as big, the jury 3.4 times."""
    f = Find('Gull'); body = solid('b', [('+', ell((0, .05, 0), (.20, .36, .19)), 0), ('+', cone((0, -.18, .08), (0, -.30, .26), .14, .12), .08), ('+', cone((0, .3, .02), (0, .60, .06), .11, .03, (Z, .45)), .06), ('+', ell((0, -.13, -.03), (.185, .23, .19)), .06)], 1700, M('feather'), .022); m = kit.Mesh(); [m.sheet([[(x * .6 + q * .5, .42, .05), (x * .6 + q, .42, .05)], [(x + q * .5, .74, .055), (x + q * 1.2, .74, .055)]], M('grey' if i % 2 else 'feather'), .025) for i, x in enumerate((-.12, -.04, .04)) for q in (.07,)]; f.add('Body', [body, m])
    head = solid('h', [('+', ell((0, -.33, .37), (.168, .178, .165)), 0), ('+', cone((0, -.24, .48), (0, -.10, .56), .05, .008), .04), ('+', cone((0, -.22, .44), (0, -.05, .48), .05, .008), .04)], 800, M('feather'), .018); m = kit.Mesh()
    for s in (1, -1): eye(m, (s * .088, -.440, .435), .074, (s * .16, -1, -.05), 'orange', .56)
    m.tube(curve([(0, -.45, .355), (0, -.60, .35), (0, -.73, .315), (0, -.755, .245)], 3), [(.085, .050), (.082, .050), (.078, .049), (.071, .046), (.063, .043), (.054, .039), (.045, .034), (.034, .027), (.022, .018), (.006, .006)], M('yellow'), 11, axis=X); m.ball((0, -.715, .285), (.034, .022, .022), M('red'), 9, 6); f.add('Head', [head, m], (0, -.27, .22), 'Body')
    m = kit.Mesh(); m.tube([(0, -.43, .305), (0, -.57, .288), (0, -.68, .278)], [(.070, .026), (.062, .023), (.022, .010)], M('orange'), 10, axis=X); m.ball((0, -.55, .306), (.030, .09, .010), M('velvet'), 8, 5); f.add('Beak', m, (0, -.44, .315), 'Head')
    for s, n in ((1, 'L'), (-1, 'R')):
        m = kit.Mesh(); lid(m, (s * .088, -.440, .435), .074, M('feather'), .62, -s * 12, 12); m.tube([(s * .02, -.525, .490), (s * .09, -.520, .515), (s * .155, -.465, .520)], [.012, .016, .008], M('ink'), 7, Z); f.add('Lid_' + n, m, (s * .088, -.440, .435), 'Head')
        F_ = lambda x0, y0, x1, y1, r0, r1, z=.09: cone((s * x0, y0, z), (s * x1, y1, z + .012), r0, r1, (Z, .30))      # one flat, rounded feather
        w = solid('w', [('+', cone((s * .12, -.08, .09), (s * .60, -.13, .11), .105, .085, (Z, .62)), 0)] + [('+', F_(.17 + .105 * i, -.02, .20 + .11 * i, .27 - .012 * i, .085, .055), .022) for i in range(5)], 1100, M('feather'), .016); g = solid('g', [('+', F_(.17 + .105 * i, .10, .205 + .11 * i, .335 - .012 * i, .055, .042, .076), .010) for i in range(5)], 500, M('grey'), .015); f.add('Wing_' + n, [w, g], (s * .14, 0, .09), 'Body')
        w = solid('w', [('+', cone((s * .60, -.13, .11), (s * .90, -.05, .10), .086, .050, (Z, .60)), 0)] + [('+', F_(.63 + .085 * i, -.02, .69 + .13 * i, .25 - .01 * i, .080, .048), .020) for i in range(4)], 800, M('grey'), .016); g = solid('g', [('+', F_(.92 - .02 * i, -.05 + .035 * i, 1.32 - .085 * i, .06 + .085 * i, .052, .030, .094 - .004 * i), .006) for i in range(4)], 500, M('ink'), .013); f.add('Tip_' + n, [w, g], (s * .59, 0, .09), 'Wing_' + n)
    m = kit.Mesh()
    for s in (1, -1): m.tube([(s * .08, .08, -.12), (s * .085, .06, -.33)], .020, M('orange'), 7); [m.tube([(s * .085, .06, -.335), (s * .085 + x, -.045, -.345)], [.016, .010], M('orange'), 6) for x in (-.05, 0, .05)]
    f.add('Feet', m, (0, .08, -.14), 'Body'); return f


COLORS = (('red', 'cream'), ('orange', 'cream'), ('yellow', 'navy'), ('green', 'cream'), ('teal', 'gold'))
def hoop(i):
    """Number i of 5. The middle of the ring is the origin and you fly along +Y."""
    f = Find('Hoop_%d' % i); a, b = COLORS[i - 1]; m = kit.Mesh(); n = 16; Q = RI + RT
    for k in range(n): t0, t1 = tau * k / n, tau * (k + 1) / n; m.tube([(Q * sin(t), 0, Q * cos(t)) for t in np.linspace(t0, t1, 5)], RT, M((a, b)[k % 2]), 14, axis=Y, cap=False)
    for y in (-1, 1): m.box((0, y * .42, Q + .20), (.92, .10, .92), M('navy'), .16); m.box((0, y * .53, Q + .20), (.78, .03, .78), label('n%d' % i, 'cream', (0, y * .55, Q + .20), X * -y, Z, 1.5, 1.5), .12)
    for s in (1, -1):
        for t in (s * .42, s * .56): m.tube([((Q + (RT + .03) * cos(u)) * sin(t), (RT + .03) * sin(u), (Q + (RT + .03) * cos(u)) * cos(t)) for u in np.linspace(0, tau, 15)[:-1]], .06, M('straw'), 6, closed=True); m.tube([(Q * 1.09 * sin(t), 0, Q * 1.09 * cos(t)), (s * 2.6, 0, 8.45)], .055, M('straw'), 6)
        m.tube([(s * 2.6 - .55, 0, 8.45), (s * 2.6 + .55, 0, 8.45)], .07, M('wood'), 8)
    f.add('Ring', m)
    for k in (0, 1): m = kit.Mesh(); bulbs(m, [(Q * sin(t), y * (RT + .02), Q * cos(t)) for j, t in enumerate(np.arange(24) * tau / 24 + tau / 48) if j % 2 == k for y in (-1, 1)], .11); f.add('Bulbs_' + 'AB'[k], m, (0, 0, 0), 'Ring')
    return f


J = 3.4      # the jury is this many times as big as life. You fall past it fast
def jury():
    """A bench, a sign and score cards. 13 m wide, so it reads in half a second."""
    f = Find('Jury'); m = kit.Mesh(); m.box((0, 1.2, 3.55), (6.4, 1.1, .20), M('wood'), .08); [m.tube([(s * 5.2, 1.2, -1.6), (s * 5.2, 1.2, 3.5)], .30, M('woodd'), 10) for s in (1, -1)]; m.box((0, -1.0, 2.1), (6.6, .20, 1.75), M('teal'), .15); m.box((0, -1.24, 2.1), (6.0, .06, 1.30), label('jury', 'cream', (0, -1.31, 2.1), X, Z, 11.8, 2.5), .08); m.box((0, -.9, 3.95), (6.9, .62, .18), M('red'), .10)
    for s in (1, -1): m.tube([(s * 6.5, 1.8, -1.2), (s * 6.5, 1.8, 10.6)], .20, M('white'), 10); m.ball((s * 6.5, 1.8, 10.7), .40, M('gold'), 12, 7)
    for i in range(8):      # awning
        a, b = -6.6 + 1.65 * i, -6.6 + 1.65 * (i + 1); m.sheet([[(x, y, z - (.28 * sin((x - a) / 1.65 * pi) if y < -1.4 else 0)) for x in np.linspace(a, b, 5)] for y, z in ((2.0, 10.5), (.2, 10.2), (-1.3, 9.6), (-1.5, 8.9))], M(('red', 'cream')[i % 2]), .08)
    f.add('Bench', m)
    for i, x in enumerate((-4.0, 0, 4.0)): m = kit.Mesh(); m.tube([(x + 1.35, -.75, 3.9), (x + 1.35, -.75, 6.3)], .09, M('wood'), 8); m.box((x + 1.35, -.86, 7.05), (.86, .05, .98), label('score%d' % (i + 1), 'white', (x + 1.35, -.92, 7.05), X, Z, 1.66, 1.9), .06); f.add('Card_%d' % (i + 1), m, (x + 1.35, -.75, 4.0), 'Bench')
    return f
def sign():
    f = Find('Sign'); m = kit.Mesh(); [m.tube([(s * 2.6, 0, -1.2), (s * 2.5, 0, 5.4)], .19, M('woodd'), 10) for s in (1, -1)]; m.box((0, -.18, 4.3), (3.9, .12, 1.05), label('leap', 'yellow', (0, -.32, 4.3), ry(-3) @ X, ry(-3) @ Z, 7.6, 2.0), .10, ry(-3)); m.box((.15, -.18, 2.45), (2.9, .10, .55), label('leap2', 'cream', (.15, -.30, 2.45), ry(2) @ X, ry(2) @ Z, 5.6, 1.04), .08, ry(2)); f.add('Board', m)
    m = kit.Mesh(); m.sheet([[(x, -.36, z) for x in (-.8, 0, .8)] for z in (7.6, 6.7)], M('red'), .2); m.sheet([[(-1.7, -.36, 6.72), (0, -.36, 6.72), (1.7, -.36, 6.72)], [(-.04, -.36, 5.55), (0, -.36, 5.52), (.04, -.36, 5.55)]], M('red'), .2); f.add('Arrow', m, (0, -.3, 6.6), 'Board'); return f


def _w(a, b, sweep=0): return dict(Wing_L=(0, -a, -sweep), Wing_R=(0, a, sweep), Tip_L=(0, -b, -sweep * .6), Tip_R=(0, b, sweep * .6))
def fly(t): a = 34 * sin(tau * t / .5); return dict(_w(a + 8, 30 * sin(tau * t / .5 - .9)), Body=dict(move=(0, 0, -.07 * sin(tau * t / .5)), rot=(-14, 0, 0)), Head=(12 + 3 * S(t, .5), 0, 14 * S(t, 2)), Feet=(8, 0, 0), Beak=(4, 0, 0))
def strain(t): a = 44 * sin(tau * t / .3333); return dict(_w(a + 10, 34 * sin(tau * t / .3333 - .9)), Body=dict(move=(0, 0, -.10 * sin(tau * t / .3333)), rot=(-26, 0, 0)), Head=(-8, 0, 20 * S(t, .6667)), Feet=(16, 0, 0), Beak=(20, 0, 0), Lid_L=(-20, 0, 0), Lid_R=(-20, 0, 0))
def fold(q=0): return dict(Wing_L=(-78, 0, 76 - 8 * q), Wing_R=(-78, 0, -76 + 8 * q), Tip_L=dict(rot=(0, 0, 8), size=.62), Tip_R=dict(rot=(0, 0, -8), size=.62))
def hug(q): return dict(Wing_L=(-62, 0, -38 - 10 * q), Wing_R=(-62, 0, 38 + 10 * q), Tip_L=dict(rot=(0, 78, 0), size=.7), Tip_R=dict(rot=(0, -78, 0), size=.7))      # holds its belly
def sit(t): return dict(fold(max(0, S(t, 4))), Body=dict(rot=(-20, 0, 0)), Head=(18, 0, K(t % 4, (.6, 0), (.8, 24), (1.8, 24), (2.0, -20), (3.2, -20), (3.4, 0))), Feet=(20, 0, 0), Lid_L=(8, 0, 0), Lid_R=(8, 0, 0))
def laugh(t):      # the reason for the name
    q = abs(S(t, .30)); return dict(hug(q), Body=dict(rot=(-20 - 9 * q, 5 * S(t, .6), 0), move=(0, 0, .05 * q)), Head=(-22 - 12 * q, 8 * S(t, .6), 0), Beak=(16 + 22 * q, 0, 0), Lid_L=(44, 0, 0), Lid_R=(44, 0, 0), Feet=(20, 0, 0))
def cheer(t): q = abs(S(t, .5)); return dict(_w(-20 + 60 * q, 30, 0), Body=dict(rot=(-24, 0, 0), move=(0, 0, .22 * q)), Head=(4, 0, 0), Beak=(20 * q, 0, 0), Lid_L=(-20, 0, 0), Lid_R=(-20, 0, 0), Feet=(20, 0, 0))
def show(t): return {'Card_%d' % i: dict(move=(0, 0, K(t, (.0 + .22 * i, -2.6), (.18 + .22 * i, .35), (.30 + .22 * i, 0), (3.0, 0), (3.3, -2.6))), rot=(0, 7 * shake(t, .18 + .22 * i, 3, 4), 0)) for i in (1, 2, 3)}
def point(t): return dict(Arrow=dict(move=(0, 0, -.45 * abs(S(t, 1.2)))))
def hit(t): return dict(Ring=dict(size=1 + .10 * shake(t, 0, 3, 3), rot=(0, 0, 0)))
def droop(t): return dict(Ring=dict(rot=(7 * S(t, 2), 0, 0), move=(0, 0, .12 * S(t, 2, .3))))
CLIPS = {'Gull': dict(Fly=Clip(2, fly, True, 'Carries a hoop'), Strain=Clip(.6667, strain, True, 'A car just touched the hoop'), Sit=Clip(4, sit, True, 'On the jury bench'), Laugh=Clip(.6, laugh, True, 'You missed'), Cheer=Clip(1, cheer, True, 'All five')), 'Jury': dict(Score=Clip(3.4, show, False, 'The cards go up one after another')), 'Sign': dict(Point=Clip(1.2, point, True, 'The arrow hops')), **{'Hoop_%d' % i: dict(Hang=Clip(2, droop, True, 'Hangs from the ropes'), Hit=Clip(1.2, hit, False, 'You flew through')) for i in range(1, 6)}}
FINDS = dict(Gull=gull, Jury=jury, Sign=sign, **{'Hoop_%d' % i: (lambda i=i: hoop(i)) for i in range(1, 6)})
