"""The Plughole burps: eight lost things that fly out of it, and the round shadow that shows where one comes down. python burps.py [picture size]
The origin of every thing is its middle, so it tumbles around itself. They have the colours of the lost things on the lake floor."""
from pack import *


def weed(m, p, d, L, w=.09, seed=0, mat='weed', n=6):
    """A wet ribbon that hangs from p along d and gives in to its weight."""
    r = random.Random(seed); d = V(d).normalized(); side = d.cross(Z); side = side.normalized() if side.length > .1 else V((1, 0, 0)); rows = []
    for i in range(n): t = i / (n - 1); q = V(p) + d * L * t + side * .07 * L * sin(t * 6 + r.random() * 6); k = w * (1 - .75 * t ** 2) * (1 + .2 * sin(t * 9)); rows.append([q - side * k, q + d.cross(side) * .02, q + side * k])
    m.sheet(rows, M(mat), .014)
def drape(m, pts, w=.09, seed=0, mat='weed', n=9):
    """A wet ribbon that lies along a path, so it follows what's under it."""
    r = random.Random(seed); P = [V(p) for p in curve(pts, 5)]; L = len(P) - 1; rows = []
    for i in np.linspace(0, L, n).astype(int): t = i / L; d = (P[min(i + 1, L)] - P[max(i - 1, 0)]).normalized(); side = X if abs(d.x) < .7 else Y; q = P[i] + side * .035 * sin(t * 8 + seed); k = w * (1 - .8 * t ** 3) * (1 + .22 * sin(t * 11 + seed)); rows.append([q - side * k, q, q + side * k])
    m.sheet(rows, M(mat), .03)
def arc(c, r, a0, a1, n, u, v): return [V(c) + V(u) * r * cos(a) + V(v) * r * sin(a) for a in np.linspace(radians(a0), radians(a1), n)]


def piano():
    """An upright with its lid open. It has been played by fish, and not well."""
    m = kit.Mesh(); P = M('piano'); m.box((0, .10, .98), (1.18, .34, .92), P, .06); m.box((0, .10, 1.93), (1.26, .42, .06), P, .04); m.box((0, -.42, .92), (1.18, .26, .09), P, .05); m.box((0, -.26, .30), (1.10, .05, .22), M('woodd'), .03)
    for s in (-1, 1): m.box((s * 1.10, -.44, .46), (.08, .10, .42), P, .04); m.lathe((s * 1.10, -.44, .08), Z, [(-.08, .10), (-.02, .13), (.05, .09)], M('goldd'), 10); m.box((s * 1.13, -.42, 1.06), (.06, .26, .09), P, .04)
    for i in range(14):
        up = (.045, 9) if i in (4, 9) else (0, 0); m.box((-.98 + i * .1508, -.46 - up[0], 1.045 + up[0]), (.066, .21, .035), M('white'), .015, rx(-up[1] * 2))
        if i % 7 not in (2, 6) and i < 13: m.box((-.905 + i * .1508, -.38, 1.095), (.038, .13, .035), M('black'), .012)
    m.box((0, -.262, 1.55), (.86, .03, .22), M('woodd'), .02); m.sheet([[V((x, -.32 - .10 * (1 - k), 1.36 + .36 * k + .02 * cos(x * 8))) for x in np.linspace(-.42, .42, 7)] for k in (0, .5, 1)], M('paper'), .014)
    for x in (-.16, 0, .16): m.lathe((x, -.40, .12), (0, -1, 0), [(-.05, .035), (.10, .055), (.13, .04)], M('brass'), 8)
    m.ball((-.72, .06, 2.03), (.34, .27, .13), M('weed'), 10, 6); [weed(m, (-.95 + .18 * i, -.26, 2.02 - .01 * i), (.1 * (i - 1), -.22, -1), .55 + .17 * (i % 3), .07, i, 'weedd' if i % 2 else 'weed') for i in range(4)]
    fish(m, (.55, .02, 2.13), 25, .62, 'orange', 'white'); return m, [block((0, -.05, 1.0), (1.2, .55, 1.0))], (0, 0, -1.0)
def fish(m, c, turn_, L, a, b, up=0):
    R_ = rz(turn_) @ ry(-up); c = V(c); f = lambda x, y, z: c + R_ @ V((x * L, y * L, z * L)); m.loft([(f(x, 0, 0), R_ @ V((0, w * L, 0)), R_ @ V((0, 0, h * L))) for x, w, h in ((-.36, .03, .05), (-.24, .07, .13), (-.02, .13, .24), (.22, .14, .23), (.40, .10, .15), (.50, .05, .06))], M(a), 12)
    m.sheet([[f(-.32, 0, .03), f(-.56, .015, .23)], [f(-.36, 0, 0), f(-.50, .015, 0)], [f(-.32, 0, -.03), f(-.56, .015, -.23)]], M(b), .02 * L); m.sheet([[f(-.12, 0, .20), f(-.22, 0, .36)], [f(.10, 0, .22), f(.02, 0, .36)]], M(b), .02 * L)
    for s in (-1, 1): m.ball(f(.30, s * .115, .06), (.07 * L, .045 * L, .07 * L), M('white'), 10, 6, R_); m.ball(f(.315, s * .15, .06), (.038 * L, .022 * L, .038 * L), M('ink'), 8, 4, R_)


def fridge():
    """Something in there has been alive for years. The magnet still says EAT ME FIRST."""
    m = kit.Mesh(); E = M('enamel'); m.box((0, .06, 1.22), (.62, .52, 1.16), E, .14); m.box((0, -.49, 1.90), (.58, .07, .40), M('enamell'), .06); m.box((0, -.475, .78), (.52, .02, .64), M('navy'), .02)
    for z in (.52, .98): m.box((0, -.44, z), (.50, .08, .018), M('chrome'), .008)
    R_ = rz(-58); h = V((.56, -.52, .78)); m.box(h + R_ @ V((-.56, -.02, 0)), (.56, .07, .66), M('enamell'), .06, R_); [m.box(h + R_ @ V((-.56, .12, z)), (.44, .07, .05), M('teal'), .03, R_) for z in (-.38, .12)]; m.lathe(h + R_ @ V((-.70, .13, .32)), Z, [(-.15, .07), (.05, .07), (.12, .03), (.19, .03)], M('green'), 9)
    m.tube(curve([(-.40, -.57, 1.66), (-.40, -.68, 1.72), (-.40, -.68, 2.04), (-.40, -.57, 2.10)], 3), .035, M('chrome'), 7); g = h + R_ @ V((-1.02, -.09, 0)); d = R_ @ V((0, -.10, 0)); m.tube(curve([g + Z * -.30, g + d - Z * .22, g + d + Z * .22, g + Z * .30], 3), .035, M('chrome'), 7)
    lab = label('fridge', 'white', (.20, -.57, 1.93), X, Z, .50, .38, .2); m.box((.20, -.565, 1.93), (.25, .018, .19), lab, .01, rz(0)); [m.ball((x, -.59, 2.09), .035, M(c), 7, 4) for x, c in ((.02, 'red'), (.38, 'yellow'))]
    for x, z, r in ((-.20, .30, .13), (.08, .28, .16), (.30, .33, .12)): m.ball((x, -.52, z), (r, r * .8, r * 1.1), M('weed'), 9, 6)
    for s in (-1, 1): eye(m, (.08 + s * .10, -.66, .42), .075, (.0, -1, .2)); weed(m, (s * .3, -.5, .2), (s * .3, -1, -.3), .45, .06, s + 2, 'weedd')
    [m.box((s * .44, s2 * .30 + .05, .05), (.08, .08, .06), M('black'), .03) for s in (-1, 1) for s2 in (-1, 1)]; return m, [block((0, .02, 1.2), (.64, .60, 1.2))], (0, 0, -1.2)


def telephone_box():
    """Red, wide at the top, and the receiver is still off the hook. Whoever it is, they're patient."""
    m = kit.Mesh(); B = M('booth'); m.box((0, 0, .11), (.80, .80, .11), B, .05); m.box((0, 0, 2.86), (.80, .80, .20), B, .06); m.loft([((0, 0, z), (w, 0, 0), (0, w, 0)) for z, w in ((3.05, 1.05), (3.16, .98), (3.28, .66), (3.33, .10))], B, 16, k=.45)
    for x in (-1, 1):
        for y in (-1, 1): m.box((x * .70, y * .70, 1.42), (.10, .10, 1.26), B, .04)
    for k, (d, u) in enumerate(((V((0, -1, 0)), X), (V((1, 0, 0)), Y), (V((-1, 0, 0)), Y))):
        m.box(d * .66 + Z * 1.45, (.60 if abs(d.y) else .012, .012 if abs(d.y) else .60, 1.22), M('glass'), .005)
        for t in (-.21, .21): m.box(d * .70 + u * t + Z * 1.45, tuple(abs(u[i]) * .025 + abs(d[i]) * .035 for i in range(2)) + (1.22,), B, .01)
        for z in (.62, 1.03, 1.44, 1.85, 2.26): m.box(d * .70 + Z * z, tuple(abs(u[i]) * .60 + .025 for i in range(3)), B, .01)
    m.box((0, .68, 1.45), (.62, .05, 1.24), B, .02)
    for d, r in ((V((0, -1, 0)), X), (V((1, 0, 0)), Y), (V((-1, 0, 0)), -Y)): lab = label('phone', 'plastic', d * .84 + Z * 2.87, r, Z, 1.16, .26, .10) if d.y else M('plastic'); m.box(d * .81 + Z * 2.87, tuple(abs(r[i]) * .58 + abs(d[i]) * .02 + (.13 if i == 2 else 0) for i in range(3)), lab, .015)
    # the receiver hangs out of the door on its cord
    c = curve([(-.30, -.60, 1.78), (-.36, -.84, 1.52), (-.48, -.90, 1.02), (-.46, -.92, .70)], 9); m.tube([V(p) + V((.05 * sin(i * 1.9), .05 * cos(i * 1.9), 0)) for i, p in enumerate(c)], .024, M('black'), 5); q = V((-.46, -.93, .52)); R_ = ry(24); m.tube([q + R_ @ V((-.06, 0, .20)), q + R_ @ V((.05, 0, .12)), q + R_ @ V((.05, 0, -.12)), q + R_ @ V((-.06, 0, -.20))], .055, M('black'), 8); [m.lathe(q + R_ @ V((-.06, 0, z)), R_ @ X, [(-.09, .10), (.02, .09), (.06, .05)], M('black'), 10) for z in (.21, -.21)]
    m.ball((.34, -.02, 3.36), (.30, .26, .10), M('weed'), 9, 5); [weed(m, (.55 + .12 * i, -.55 + .3 * i, 3.18), (.6, -.5 + .4 * i, -1.6), .7 + .15 * i, .07, i + 9, 'weed' if i % 2 else 'weedd') for i in range(3)]; starfish(m, (.60, -.86, 1.20), (0, -1, 0), .20)
    return m, [block((0, 0, 1.55), (.82, .82, 1.55)), block((0, 0, 3.2), (.98, .98, .12))], (0, 0, -1.65)
def starfish(m, c, n, r, mat='orange'):
    q = V(n).to_track_quat('Z', 'Y').to_matrix(); c = V(c); m.ball(c, (r * .42, r * .42, r * .2), M(mat), 10, 4, q)
    for i in range(5): a = tau * i / 5 + .3; d = q @ V((cos(a), sin(a), 0)); m.tube([c + d * r * .2, c + d * r * .7, c + d * r * 1.05 + q @ V((0, 0, r * .08))], [(r * .24, r * .15), (r * .17, r * .11), (r * .05, r * .04)], M(mat), 7, q @ Z.cross(V((cos(a), sin(a), 0))))


def boot():
    """Left. The right one is in the desert, nobody knows why. 3 m from heel to toe."""
    m = kit.Mesh(); B = M('rubber'); L = 1.5
    rows = [((.0, 1.02, z), w, d) for z, w, d in ((2.58, .56, .58), (2.45, .55, .57), (2.0, .50, .53), (1.5, .47, .50))] + [((0, .96, 1.12), .50, .56), ((0, .78, .78), .54, .72)]
    m.loft([(c, (w, 0, 0), (0, d, .0)) for c, w, d in rows] + [((0, .22, .52), (.58, 0, 0), (0, 1.18, -.10)), ((0, .06, .28), (.62, 0, 0), (0, 1.40, 0)), ((0, .06, .16), (.62, 0, 0), (0, 1.42, 0))], B, 26, k=.85)
    m.ball((-.04, -.72, .50), (.60, .70, .42), B, 20, 10); m.loft([((0, .04, z), (w, 0, 0), (0, d, 0)) for z, w, d in ((.0, .64, 1.46), (.05, .68, 1.50), (.18, .68, 1.50), (.22, .64, 1.47))], M('yellow'), 26, k=.8); m.box((0, 1.06, .02), (.52, .42, .10), M('yellow'), .06)
    m.tube([V((.575 * cos(a), 1.02 + .595 * sin(a), 2.50)) for a in np.linspace(0, tau, 29)[:-1]], (.10, .07), M('yellow'), 7, closed=True); m.lathe((0, 1.02, 2.5), Z, [(-.02, .50), (.0, .50), (.012, .3)], M('water'), 18, cap=False); m.lathe((0, 1.02, 2.505), Z, [(0, .30), (.005, .02)], M('water'), 12, cap=False)
    m.tube(arc((0, 1.60, 2.32), .22, -60, 240, 10, Y, Z), .055, M('yellow'), 7); lab = label('left', 'rubber', (-.60, .55, 1.75), -Y, Z, .1, .1, .1)
    for i, (y, z) in enumerate(((-.06, .92), (.14, 1.06), (-.27, .84))): weed(m, (.30 - .2 * i, y, z), (.5 - .5 * i, -.7, -.7), .6, .08, 30 + i, 'weedd' if i % 2 else 'weed')
    # somebody has moved in: a crab looks over the edge
    m.ball((0, .74, 2.62), (.30, .22, .17), M('red'), 14, 7)
    for s in (-1, 1): m.tube([(s * .09, .66, 2.72), (s * .11, .62, 2.92)], .028, M('red'), 6); eye(m, (s * .115, .60, 2.98), .085, (0, -1, -.15)); m.tube(curve([(s * .26, .70, 2.62), (s * .44, .54, 2.62), (s * .42, .40, 2.70)], 3), .05, M('red'), 6); m.ball((s * .40, .37, 2.78), (.10, .08, .13), M('red'), 9, 5); m.ball((s * .30, .36, 2.86), (.045, .05, .09), M('red'), 7, 4, ry(-s * 30))
    m.lathe((-.51, 1.1, 1.72), (-1, 0, .03), [(0, .27), (.03, .25)], M('white'), 18); m.box((-.565, 1.16, 1.70), (.012, .035, .15), M('red'), .005); m.box((-.565, 1.07, 1.585), (.012, .11, .035), M('red'), .005)
    return m, [block((0, .04, .55), (.66, 1.48, .55)), block((0, 1.02, 1.75), (.56, .58, .85))], (0, 0, -1.2)


def bathtub():
    """On golden claws, with the shower curtain still on it, and the plug still in. For once."""
    m = kit.Mesh(); n = 28; out = lambda z, w, d, y=0: ((0, y, z), (w, 0, 0), (0, d, 0)); W = M('enamell')
    m.loft([out(.26, .30, .82), out(.30, .46, 1.02), out(.52, .60, 1.22), out(.86, .68, 1.34), out(1.02, .74, 1.42), out(1.09, .77, 1.46), out(1.12, .75, 1.44), out(1.10, .68, 1.36), out(.98, .62, 1.28)], M('teal'), n, cap=False, k=.9); m.loft([out(1.105, .70, 1.38), out(1.0, .63, 1.29), out(.90, .60, 1.25)], W, n, cap=False, k=.9)
    m.loft([out(.88, .02, .04), out(.93, .30, .8), out(.92, .61, 1.26)], M('water'), n, cap=False, k=.9); r = random.Random(4)
    for i in range(24): a = r.uniform(0, tau); q = r.uniform(.35, .95); s = r.uniform(.08, .19); m.ball((.50 * q * cos(a), 1.10 * q * sin(a), .95), (s, s, s * .8), M('foam'), 8, 5)
    for x in (-1, 1):
        for y in (-1, 1):
            p = V((x * .42, y * .82, .34)); m.tube(curve([p + V((-x * .06, 0, .10)), p + V((x * .10, y * .04, -.02)), p + V((x * .06, y * .03, -.20)), p + V((x * .12, y * .04, -.28))], 3), [.10, .10, .09, .075, .065, .06, .06, .07, .08, .09], M('gold'), 8); [m.ball(p + V((x * (.17 + .03 * (k == 0)), y * .04 + k * .07, -.31)), (.06, .035, .035), M('gold'), 7, 4) for k in (-1, 0, 1)]
    m.tube(curve([(0, 1.36, 1.05), (0, 1.40, 1.44), (0, 1.22, 1.56), (0, 1.06, 1.46)], 4), .055, M('gold'), 8); [m.lathe((s * .22, 1.38, 1.13), Z, [(0, .05), (.10, .05), (.12, .10), (.17, .10), (.20, .04)], M('gold'), 8) for s in (-1, 1)]
    duck = V((.10, -.35, 1.10)); m.ball(duck, (.19, .24, .15), M('yellow'), 12, 7); m.ball(duck + V((0, -.12, .21)), .135, M('yellow'), 12, 7); m.ball(duck + V((0, -.26, .20)), (.07, .08, .03), M('orange'), 8, 4); [m.ball(duck + V((s * .06, -.22, .26)), .026, M('ink'), 6, 4) for s in (-1, 1)]; m.ball(duck + V((0, .22, .07)), (.07, .08, .08), M('yellow'), 7, 4)
    m.tube([(-.30, -1.36, 1.10), (-.34, -1.42, .80), (-.30, -1.43, .55)], .022, M('chrome'), 5); m.lathe((-.30, -1.45, .47), (0, -1, .15), [(-.03, .11), (.02, .12), (.05, .06)], M('black'), 12)
    for i in range(3): weed(m, (-.70, -.5 + .5 * i, 1.10), (-.35, .1 * i, -1), .55 + .1 * i, .09, 50 + i, 'weedd' if i == 1 else 'weed')
    return m, [block((0, 0, .68), (.72, 1.42, .44))], (0, 0, -.70)


def fishing_rod():
    """Gnorman's, 4.4 m. It has caught something: a tin. The tin has caught a fish."""
    m = kit.Mesh(); pts = curve([(0, 1.9, .16), (0, .9, .22), (0, -.2, .42), (0, -1.2, .86), (0, -1.95, 1.62)], 5); m.tube(pts, list(np.linspace(.085, .030, len(pts))), M('wood'), 8); m.tube([(0, 2.20, .14), (0, 1.55, .17)], [.12, .115], M('coco'), 10); m.lathe((0, 2.18, .14), Y, [(0, .13), (.05, .15), (.10, .10)], M('red'), 12)
    for i, k in enumerate((8, 12, 16)): p = V(pts[k]); m.tube([p + V((0, .02, -.03 - .10 * (1 + cos(a)) * .5)) + V((.07 * sin(a), 0, 0)) for a in np.linspace(0, tau, 11)[:-1]], .016, M('gold'), 5, closed=True)
    m.lathe((-.16, 1.30, .02), X, [(0, .24), (.05, .25), (.07, .15), (.25, .15), (.27, .25), (.32, .24)], M('teal'), 18); m.lathe((-.09, 1.30, .02), X, [(0, .19), (.18, .19)], M('white'), 14, cap=False); m.tube([(.16, 1.30, .02), (.26, 1.30, .02), (.28, 1.30, .20)], .03, M('chrome'), 6); m.lathe((.28, 1.30, .22), X, [(-.02, .05), (.12, .06), (.14, .04)], M('red'), 8); m.box((0, 1.30, .15), (.05, .12, .10), M('chrome'), .03)
    tip = V(pts[-1]); end = tip + V((0, -.10, -1.05)); m.tube([tip, tip * .5 + end * .5 + V((0, -.03, 0)), end], .012, M('white'), 4); b = end * .45 + tip * .55; m.ball(b, (.10, .10, .11), M('red'), 10, 6); m.lathe(b, Z, [(-.02, .103), (.02, .103)], M('white'), 10); m.tube([b, b + Z * .2], .018, M('white'), 5)
    t = end - Z * .22; R_ = ry(18); m.lathe(t, R_ @ Z, [(-.20, .15), (-.18, .16), (-.06, .155), (-.04, .165), (.06, .165), (.08, .155), (.18, .16), (.20, .15)], M('chrome'), 14, cap=False); m.lathe(t - R_ @ Z * .19, R_ @ Z, [(0, .15), (.02, .14)], M('steel'), 14); m.lathe(t, R_ @ Z, [(-.12, .162), (.12, .162)], label('beans', 'orange', t + V((0, -.16, 0)), X, Z, .30, .24, .12), 14, cap=False); o = t + R_ @ V((-.13, 0, .24)); m.lathe(o, R_ @ rz(0) @ V((.9, 0, .55)), [(0, .15), (.015, .15)], M('steel'), 12)
    fish(m, t - Z * .36 + V((.04, 0, 0)), 0, .42, 'teal', 'yellow', 74); return m, [block((0, .35, .35), (.14, 1.85, .2), (-10, 0, 0)), block((0, -1.6, 1.2), (.14, .65, .3), (-44, 0, 0))], (0, 0, -.62)


def sofa():
    """Pink, deep, and occupied. The cushions have their own opinions by now."""
    m = kit.Mesh(); C, D = M('sofa'), M('sofal'); m.box((0, 0, .42), (1.42, .60, .22), C, .12); m.box((0, .52, .98), (1.42, .20, .62), C, .18, rx(-8))
    for s in (-1, 1): m.box((s * 1.40, -.04, .66), (.20, .64, .42), C, .16); m.lathe((s * 1.40, -.66, 1.02), Y, [(0, .20), (.04, .24), (1.24, .24), (1.28, .20)], C, 14); m.lathe((s * 1.40, -.665, 1.02), -Y, [(0, .12), (.03, .06)], M('gold'), 10)
    for i, x in enumerate((-.80, 0, .80)): m.box((x, -.08, .74 + (.05 if i == 1 else 0)), (.385, .56, .13), D, .12, rz((-1, 4, -2)[i])); m.box((x, .36, 1.12), (.37, .13, .33), D, .12, rx(-12)); m.ball((x, .225, 1.13), (.05, .03, .05), M('gold'), 7, 4)
    for x in (-1.2, 1.2):
        for y in (-.42, .42): m.lathe((x, y, 0), Z, [(0, .05), (.06, .08), (.20, .10)], M('woodd'), 8)
    m.tube(curve([(.55, -.55, .80), (.62, -.72, .92), (.70, -.66, 1.12), (.62, -.56, 1.05)], 3), .02, M('chrome'), 5)      # a spring that has had enough
    m.tube([V((.62 + .09 * cos(i * 1.05), -.60 + .09 * sin(i * 1.05), .86 + .030 * i)) for i in range(26)], .018, M('chrome'), 5)
    # an octopus with the remote
    o = V((-.72, -.02, 1.12)); m.ball(o + Z * .22, (.29, .27, .34), M('orange'), 16, 9)
    for s in (-1, 1): eye(m, o + V((s * .12, -.235, .22)), .085, (s * .1, -1, -.05)); m.sheet([[o + V((s * .12 + x * .10, -.30 + .02 * abs(x), .30 + z)) for x in (-1, 0, 1)] for z in (0, .05)], M('orange'), .03)
    for i in range(7):
        a = tau * (i + .5) / 7; d = V((cos(a), sin(a), 0)); m.tube(curve([o + d * .15 + Z * .0, o + d * .36 - Z * .16, o + d * .52 - Z * (.18 if d.y > -.8 else .3), o + d * .62 - Z * .08], 3), list(np.linspace(.085, .025, 10)), M('orange'), 7)
    m.box(o + V((.34, -.50, .16)), (.05, .13, .025), M('black'), .015, rz(24) @ rx(30)); m.tube(curve([o + V((.12, -.15, 0)), o + V((.30, -.32, -.03)), o + V((.36, -.44, .12))], 3), list(np.linspace(.08, .035, 7)), M('orange'), 7)
    for i in range(4): drape(m, [(.42 + .30 * i, .60, 1.60), (.42 + .30 * i, .40, 1.63), (.42 + .30 * i, .22, 1.50), (.44 + .30 * i, .16, 1.30), (.45 + .30 * i, .15, 1.0 + .16 * (i % 2))], .09, i, 'weed' if i % 2 else 'weedd')
    return m, [block((0, 0, .52), (1.6, .66, .40)), block((0, .52, 1.1), (1.5, .24, .5))], (0, 0, -.75)


def weedy_chest():
    """The eighth. The game's own chest, dressed as a compost heap, so it's worth a second look. Its colours are the real chest's."""
    m = kit.Mesh(); Gd, N = M('gold'), M('navy'); m.box((0, 0, .47), (.86, .54, .42), M('yellow'), .06); m.box((0, 0, .10), (.90, .58, .08), N, .04); m.box((0, 0, .86), (.90, .58, .07), N, .04)
    lid = [V((0, .54 * cos(a), .93 + .46 * sin(a))) for a in np.linspace(0, pi, 11)]; m.sheet([[p + X * x for p in lid] for x in (-.86, .86)], M('yellow'), .06)
    for x in (-.88, .88): m.v += []; m.loft([((x, 0, .92), (0, .001, 0), (0, 0, .001)), ], N, 8, False) if 0 else m.lathe((x - .03 * (x > 0) + .03 * (x < 0), 0, .93), X, [(-.03, .52), (.03, .52)], N, 22)
    for x in (-.55, .55): m.sheet([[V((x + w, p.y * 1.05, .93 + (p.z - .93) * 1.08)) for p in lid] for w in (-.10, .10)], N, .05); m.box((x, -.565, .48), (.10, .03, .30), N, .02); [m.ball((x, -.60, z), .035, M('chrome'), 7, 4) for z in (.26, .48, .70)]
    m.lathe((0, -.53, .52), (0, -1, 0), [(0, .22), (.05, .22), (.07, .18)], M('chrome'), 18); m.lathe((0, -.60, .52), (0, -1, 0), [(0, .17), (.012, .16)], label('query', 'red', (0, -.61, .52), X, Z, .32, .32, .1), 18)
    for i in range(7): m.box((-.60 + .2 * i, -.56, .955), (.075, .035, .055), M('white'), .02)
    r = random.Random(12); m.ball((.06, .02, 1.40), (.62, .46, .16), M('weed'), 14, 6); m.ball((-.42, .05, 1.34), (.34, .40, .14), M('weedd'), 11, 5)
    over = lambda x, a, k=1.09: (x, .54 * k * cos(a), .93 + .46 * k * sin(a) + .02)
    for i, x in enumerate(np.linspace(-.80, .80, 9)):      # over the front, a gap in the middle for the question mark
        L = .28 if abs(x) < .25 else r.uniform(.45, .85); drape(m, [over(x * .7, 1.7), over(x * .9, 2.3), over(x, 2.85), (x, -.64, .92 - L * .3), (x * 1.02, -.66, .92 - L)], r.uniform(.075, .11), i, 'weed' if i % 2 else 'weedd')
    for i, x in enumerate(np.linspace(-.75, .75, 7)): L = r.uniform(.4, .8); drape(m, [over(x * .7, 1.5), over(x * .9, .85), over(x, .3), (x, .64, .92 - L * .3), (x * 1.02, .66, .92 - L)], r.uniform(.08, .12), i + 20, 'weed' if i % 2 else 'weedd')
    for i, (s, y) in enumerate(((-1, -.28), (-1, .10), (-1, .34), (1, -.22), (1, .06), (1, .32))): L = r.uniform(.45, .85); drape(m, [(s * .5, y * .5, 1.44), (s * .82, y * .8, 1.36), (s * .99, y, 1.12), (s * 1.02, y, .8), (s * 1.02, y * 1.05, .98 - L)], r.uniform(.08, .11), i + 40, 'weed' if i % 2 else 'weedd')
    for x in (-1, 1): m.tube([V((x * .93, .15 * cos(a), .55 + .15 * sin(a))) for a in np.linspace(0, tau, 13)[:-1]], .035, M('chrome'), 6, closed=True)
    starfish(m, (.42, -.30, 1.50), (.3, -.7, .7), .24, 'red'); fish(m, (-.30, .0, 1.62), 200, .52, 'orange', 'white', -8)
    for s in (-1, 1): m.lathe((s * .20 + .06, -.42, 1.30), (0, -1, .25), [(0, .02), (.05, .02)], M('ink'), 6)
    return m, [block((0, 0, .72), (.92, .60, .72))], (0, 0, -.80)


def shadow():
    """A flat disc, 4 m in radius, for the 2 seconds before something lands. Fades to the edge."""
    n = 40; me = bpy.data.meshes.new('Shadow'); v = [(0, 0, .04)]; f = []; col = [1.]
    for r, a in ((.55, 1), (.82, .85), (.93, .5), (1., 0)): v += [(4 * r * cos(tau * i / n), 4 * r * sin(tau * i / n), .04) for i in range(n)]; col += [a] * n
    f += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(3): o = 1 + k * n; f += [(o + i, o + n + i, o + n + (i + 1) % n, o + (i + 1) % n) for i in range(n)]
    me.from_pydata(v, [], f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for l in me.loops for c in (.5 + v[l.vertex_index][0] / 8, .5 + v[l.vertex_index][1] / 8)]); a = me.color_attributes.new('COLOR_0', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [x for c in col for x in (.02, .03, .06, c * .62)]); o = bpy.data.objects.new('Shadow', me); m = bpy.data.materials.new('M_BurpShadow'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'COLOR_0'; tr, em, mx, ou = [nt.nodes.new('ShaderNode' + k) for k in ('BsdfTransparent', 'Emission', 'MixShader', 'OutputMaterial')]; nt.links.new(at.outputs[1], mx.inputs[0]); nt.links.new(at.outputs[0], em.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0]); m.surface_render_method = 'BLENDED'; me.materials.append(m)
    c = bpy.data.collections.new('piece Shadow'); bpy.context.scene.collection.children.link(c); c.objects.link(o); return o


THINGS = dict(Piano=piano, Fridge=fridge, TelephoneBox=telephone_box, LeftBoot=boot, Bathtub=bathtub, FishingRod=fishing_rod, Sofa=sofa, WeedyChest=weedy_chest)
def pieces(only=None): return [Piece(n, {'all': (built(m, n), (0, 0, 0))}, (), (1500, 420), col, shift=sh) for n, f in THINGS.items() if not only or n in only for m, col, sh in [f()]]
if __name__ == '__main__': px = next((int(a) for a in sys.argv[1:] if a.isdigit()), 2048); start(); p = pieces([a for a in sys.argv[1:] if not a.isdigit()]); shadow(); pack('plughole-burps', p, px)
