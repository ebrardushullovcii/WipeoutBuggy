"""Lost Luggage: a suitcase that has been on the belt since 1987 and got tired of waiting. Socks hang out, and the lock still says 000."""
from base import *
NAME, TITLE = 'LostLuggage', 'LOST LUGGAGE'
C = V((.299, -.02, .26))
F_, R_ = (.93, -1.10, .35), (.93, 1.12, .35)
LID, TAG = V((0, .50, 1.27)), V((.34, 1.80, 1.93))
PIVOT = dict(Lid=LID, Tag=TAG)
HW, HL, LO, HI = .84, 1.56, .60, 1.30       # half width, half length, belly and top
MID = .95


def paints():
    paint('shell', 'ffcf1f', .28, wear=.35, wear_col='fff3b0', grain=.25); paint('shade', 'f0a80c', .32, wear=0); paint('black', '27252e', .5, wear=.2); paint('chrome', 'd9dfe6', .16, .9); paint('zip', '3a3743', .5); paint('rubber', '24222a', .8, wear=0); paint('pink', 'ff4f9a', .35); paint('lamp', 'fff6cf', .12, wear=0, ao=.1); paint('red', 'ff3b30', .25, wear=0, ao=.1)
    paint('sock', '19b9b0', .85, wear=0); paint('stripe', 'fff4dc', .85, wear=0); paint('odd', 'ff7a2e', .85, wear=0); paint('boxer', 'fff4f6', .85, wear=0); paint('tie', '2b4fd0', .7, wear=0); paint('shirt', '27a567', .85, wear=0); paint('tag', 'fff8e4', .5, wear=0); paint('seat', '2b4fd0', .7); paint('dial', 'fff5d8', .4); paint('lining', 'c9486f', .8, wear=0); paint('ink', '17131d', .3, wear=0); paint('strap', 'b0342e', .7)
    side = lambda s, im, y, z, w, h: decal('shell', im, (s * HW, y, z), Y * s, Z, w, h, .22)
    side(1, 'fragile', -.42, .98, .62, .31); side(1, 'palm', .30, .96, .44, .44); side(1, 'oops', .98, .98, .62, .34); side(-1, 'oops', -.46, .98, .66, .36); side(-1, 'upside', .32, .97, .40, .48); side(-1, 'moon', .96, .96, .44, .44)
    decal('shell', 'fragile', (-.44, -.98, HI), X, Y, .62, .31, .3); decal('shell', 'palm', (.48, -1.02, HI), X, Y, .42, .42, .3); decal('shell', 'lost', (0, 1.02, HI + .02), -X, -Y, 1.0, .52, .3); decal('shell', 'heavy', (0, HL + .02, .775), -X, Z, .56, .24, .3)
    decal('boxer', 'hearts', (HW + .08, .72, .76), Y, Z, .50, .30, .4); decal('tag', 'tag', (TAG.x, TAG.y + .02, TAG.z - .33), -X, Z, .28, .39, .3); decal('tag', 'tag', (TAG.x, TAG.y - .02, TAG.z - .33), X, Z, .28, .39, .3)


def shell(P0=0):
    """The hard case with its ribs. Same shape for the case and its lid, so they fit."""
    base = rbox((0, 0, (LO + HI) / 2), (HW, HL, (HI - LO) / 2), .19)

    def f(P):
        d = base(P); rib = np.minimum(np.abs(((P[0] + F(.105)) % F(.21)) - F(.105)), 9) - F(.050); z = np.abs(P[2] - F(MID)); return d - F(.020) * np.clip(1 - rib / F(.02), 0, 1) * (np.abs(P[0]) < F(.80)) * (z > F(.10)) * np.clip((F(HL + .1) - np.abs(P[1])) * 9, 0, 1)
    f.box = (np.array((-HW - .03, -HL - .03, LO - .03)), np.array((HW + .03, HL + .03, HI + .03))); return f


def sock(b, p, d, c1, c2, L=.30, r=.050):
    """A sock that hangs out: leg, heel, foot."""
    p, d = V(p), V(d).normalized(); q = curve([p, p + d * .08 - Z * .01, p + d * .13 - Z * L * .5, p + d * .13 - Z * L, p + d * .24 - Z * (L + .05), p + d * .33 - Z * (L + .035)], 3); n = len(q)
    for i in range(0, n - 1): b.tube(q[i:i + 2], [r * (1 if i < n - 4 else 1.1), r * (1 if i < n - 5 else 1.08 if i < n - 2 else .8)], m(c1 if (i // 2) % 2 == 0 or i > n - 5 else c2), 10, axis=V((0, 1, 0)) if abs(d.y) < .5 else X)


def parts():
    paints(); c = C + PILOT; O = {}; g = Mesh(); back = rbox((0, 1.02, 1.25), (HW - .10, .45, .285), .06)
    b = solid('case', [('+', shell(), 0), ('-', back, 0), ('-', rbox((c.x, c.y - .14, 1.38), (.31, .50, .62), .09), .03), ('-', rbox((c.x, c.y - .42, 1.05), (.25, .26, .38), .06), .02)], 9500, m('shell'), .020)
    me = b.data; me.materials.append(m('lining')); me.materials.append(m('shade'))
    for p in me.polygons:
        q = p.center
        if abs(q.x - c.x) < .33 and c.y - .70 < q.y < c.y + .39 and q.z < HI - .012 and abs(q.x) < HW - .1 and (V((q.x, q.y, 0)) - V((c.x, c.y - .16, 0))).length < .62: p.material_index = 1
        elif .54 < q.y < 1.50 and abs(q.x) < HW - .09 and q.z < HI - .03 and q.z > .93: p.material_index = 1
    # the zip and its two rows of teeth
    def path(gx, z, n=9):
        r = .19; x, y = HW + gx, HL + gx; q = []
        for sx, sy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)): q += [V((sx * (x - r) + r * cos(radians(a0 + 90 * i / 5)), sy * (y - r) + r * sin(radians(a0 + 90 * i / 5)), z)) for i in range(6)]
        return q
    g.tube(path(.0, MID), (.030, .050), m('zip'), 8, axis=Z, closed=True); g.tube(path(.022, MID), .014, m('chrome'), 6, closed=True)
    # black corners, where the belts have been unkind
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z, q in ((LO + .10, -1), (HI - .10, 1)):
                if sy > 0 and q > 0: continue
                g.ball((sx * (HW - .125), sy * (HL - .125), z), (.190, .190, .165), m('black'), 14, 8, None, .72)
    # ---- the face: latches for eyes, the handle for a mouth, the lock for a nose
    y = -HL - .015
    for s in (-1, 1):
        g.box((s * .45, y, 1.06), (.155, .030, .125), m('chrome'), .035); g.lathe((s * .45, y - .02, 1.06), -Y, [(0, .098), (.05, .098), (.06, .082)], m('black'), 20); g.lathe((s * .45, y - .075, 1.06), -Y, [(0, .084), (.025, .068), (.036, 0)], m('lamp'), 18, False); g.box((s * .45, y - .06, 1.150), (.115, .045, .022), m('chrome'), .014, (0, s * .20, 0))
        g.box((s * .40, y, .775), (.075, .035, .055), m('chrome'), .02); g.lathe((s * .56, HL + .01, 1.12), Y, [(-.02, .078), (.035, .078), (.045, .06)], m('chrome'), 16); g.lathe((s * .56, HL + .05, 1.12), Y, [(0, .064), (.02, .05), (.03, 0)], m('red'), 14, False)
    g.tube(curve([(-.40, y - .02, .775), (-.36, y - .12, .765), (-.20, y - .15, .73), (0, y - .155, .72), (.20, y - .15, .73), (.36, y - .12, .765), (.40, y - .02, .775)], 3), .042, m('black'), 12)
    g.box((0, y - .005, .955), (.125, .045, .062), m('chrome'), .02)
    for i in (-1, 0, 1): g.lathe((i * .066 - .023, y - .05, .955), X, [(0, .040), (.046, .040)], m('ink'), 14); g.box((i * .066, y - .092, .955), (.012, .004, .020), m('tag'), .002); g.box((i * .066, y - .0945, .955), (.005, .003, .011), m('ink'), .001)
    # a strap that was meant to hold it all
    for yy in (-.72,): g.tube([V((x, yy, z)) for x, z in [(HW + .012, .72), (HW + .014, 1.12), (HW - .06, HI + .01), (.38, HI + .028)]], (.012, .060), m('strap'), 6, axis=X, k=.5); g.tube([V((-x, yy, z)) for x, z in [(HW + .012, .72), (HW + .014, 1.12), (HW - .06, HI + .01), (.38, HI + .028)]], (.012, .060), m('strap'), 6, axis=X, k=.5)
    # ---- the pull handle, a rear wing nobody designed
    for s in (-1, 1): g.box((s * .46, HL - .01, 1.24), (.075, .05, .06), m('black'), .02); g.tube([(s * .46, HL, 1.24), (s * .46, HL + .08, 1.60)], .034, m('chrome'), 10); g.tube([(s * .46, HL + .07, 1.58), (s * .46, HL + .20, 1.98)], .025, m('chrome'), 10)
    g.tube(curve([(-.46, HL + .19, 1.95), (-.45, HL + .21, 2.03), (-.36, HL + .22, 2.07), (.36, HL + .22, 2.07), (.45, HL + .21, 2.03), (.46, HL + .19, 1.95)], 4), .050, m('black'), 12); g.tube([(-.10, HL + .222, 2.075), (.10, HL + .222, 2.075)], .056, m('pink'), 12)
    # ---- wheel boxes, one axle each
    for x, y_, r in (F_, R_):
        for s in (-1, 1): g.box((s * .70, y_, .56), (.10, .17, .13), m('black'), .05); g.tube([(s * .62, y_, r), (s * (x - .05), y_, r)], .055, m('chrome'), 10); g.box((s * .70, y_, .42), (.05, .09, .10), m('black'), .03)
    # ---- laundry
    sock(g, (HW - .02, -.02, .95), (1, .2, 0), 'sock', 'stripe'); sock(g, (HW - .02, .20, .95), (1, -.1, 0), 'odd', 'odd', .22); sock(g, (-HW + .02, .60, .95), (-1, .3, 0), 'odd', 'stripe', .30);
    g.sheet([[(HW + .02 + .09 * sin(pi * min(1, t * 1.6) / 2) + .02 * sin(u * 14 + t * 3), .48 + .48 * u - .03 * t * (1 - 2 * u), .95 - .36 * t) for t in np.linspace(0, 1 if abs(u - .5) > .07 else .62, 7)] for u in np.linspace(0, 1, 15)], m('boxer'), .012); g.tube([(HW + .03, .47 + .5 * i / 6, .955) for i in range(7)], .022, m('pink'), 6)
    t_ = curve([(-HW + .02, -.10, .96), (-HW - .06, -.08, .93), (-HW - .09, .06, .84), (-HW - .06, .24, .80), (-HW - .11, .44, .76), (-HW - .08, .58, .74)], 3); g.tube(t_, [(.045 + .003 * i, .010) for i in range(len(t_) - 2)] + [(.060, .010), (.004, .004)], m('tie'), 8, axis=Z, k=.5)
    # what waits under the lid: a heap that wants out
    r = random.Random(8); heap = []
    for i in range(26): a, q = i * 2.4, sqrt((i + .5) / 26); heap.append(('+', ell((cos(a) * q * .60, 1.04 + sin(a) * q * .40, 1.02 + .10 * (1 - q)), (.17, .12, .075), (r.uniform(-.6, .6), r.uniform(-.5, .5), r.uniform(0, 3))), .015))
    hp = solid('heap', heap, 2600, m('sock'), .022); cs = ['stripe', 'odd', 'shirt', 'boxer', 'tie', 'pink']; [hp.data.materials.append(m(k)) for k in cs]; cen = [(f.box[0] + f.box[1]) / 2 for _, f, _ in heap]
    for p in hp.data.polygons: p.material_index = int(np.argmin([np.sum((q - np.array(p.center)) ** 2) for q in cen])) % 7
    O['Body'] = [b, g.build('gear'), hp] + driver_place(C, 'seat', 'black', 'black', 'chrome', dial='dial')
    # ---- the lid
    l = solid('lid', [('+', shell(), 0), ('&', rbox((0, 1.05, 1.30), (HW - .115, .50, .090), .05), .01)], 2600, m('shell'), .020, box=((-HW - .05, .45, 1.10), (HW + .05, 1.62, 1.42))); e = Mesh(); q = [V((sx * (HW - .115), 1.05 + sy * .50, 1.262)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; e.tube(sum([[q[i].lerp(q[(i + 1) % 4], t) for t in (.06, .5, .94)] for i in range(4)], []), .022, m('zip'), 6, closed=True)
    for s in (-1, 1): e.box((s * .42, .545, 1.315), (.085, .045, .022), m('chrome'), .01); e.box((s * .36, 1.565, 1.255), (.07, .022, .05), m('chrome'), .012)
    O['Lid'] = [l, e.build('trim')]
    # ---- the tag
    k = Mesh(); T_ = TAG; k.tube(ring(T_ - V((0, 0, .055)), X, Z, .062, 14), .011, m('strap'), 6, closed=True); k.box(T_ - Z * .33, (.158, .014, .215), m('tag'), .012); k.box(T_ - Z * .125, (.075, .018, .034), m('strap'), .012); k.lathe(T_ - Z * .125 - Y * .022, Y, [(0, .022), (.044, .022)], m('chrome'), 10); O['Tag'] = [k.build('tag')]
    # ---- luggage wheels, much too small and very proud of it
    f = Mesh(); r_, w = F_[2], .125; tire(f, r_, w, 'rubber', 'rubber', 'pink', 'chrome', 16, .024, .40, 'stripe'); f.lathe((0, 0, 0), X, [(.02, .14), (.10, .10), (.125, .05)], m('chrome'), 16)
    for i in range(5): a = tau * i / 5; f.tube([(.07, cos(a) * .06, sin(a) * .06), (.085, cos(a) * .19, sin(a) * .19)], (.022, .034), m('pink'), 6)
    O['Roller'] = [f.build('roller')]; done(); return {k_: join(k_, v_) for k_, v_ in O.items()}


def place(A): W = A.pop('Roller'); O = dict(A); O.update(wheels(W, W, F_, R_)); return O
def pose(O, lid=0, tag=(0, 0)): O['Lid'].rotation_euler = (radians(lid), 0, 0); O['Tag'].rotation_euler = (radians(tag[0]), radians(tag[1]), 0)
