"""Joyride, the evolved UFO: roof down, goggles on, and a fishing net full of surfers below.

The claw never held anything, so he has bought a net. The root is the middle of the saucer, exactly like the UFO's.
One unit is one metre, he looks and flies along -Y.
"""

HEAD = V((0, .02, 1.24))                 # middle of his head
NECK = V((0, .02, .86))
HOOP = V((0, 0, -1.66))                  # middle of the net's ring
CLAW = V((0, 0, -.36))
HOOP_R, DEPTH = 1.08, 2.30
BAG = [(0, 1.08), (.12, 1.17), (.30, 1.27), (.48, 1.27), (.64, 1.15), (.78, .92), (.90, .58), (.97, .26), (1, .12)]   # radius of the full net from ring to knot
SURFERS = [(.52, -.42, -3.02), (-.58, -.30, -3.08), (.02, .58, -3.00), (-.50, -.52, -2.10), (.60, -.34, -2.02), (-.02, .56, -1.98)]


def hull_z(r):
    """Height of the hull's top at radius r."""
    return interp([(.80, .42), (1.0, .37), (1.34, .27), (1.64, .15)], r)


# ------------------------------------------------------------------ the convertible
def saucer(b):
    b.bone = 'hull'
    n = 40
    turned(b, [(1.70, -.02), (1.52, -.13), (1.18, -.24), (.80, -.31), (.52, -.35)], 'under', n)
    b.lathe([(.52, -.35), (.50, -.43), (.36, -.46), (0, -.46)], ['gold', 'navy', 'navy'], 24, cap=False)
    turned(b, [(1.70, -.02), (1.80, .00), (1.835, .055), (1.80, .11), (1.66, .145)], 'rim', n)
    turned(b, [(1.66, .145), (1.34, .27), (1.0, .37), (.82, .42)], 'hull', n, phase=n / 2)
    b.ring((0, 0, .425), .80, .050, 'chrome', 32, 7)
    # the cockpit: a well with a tufted bench
    b.lathe([(.78, .42), (.74, .16), (0, .12)], ['navy', 'ink'], 24, cap=False)
    for k, (z, r) in enumerate(((.30, .60), (.50, .66), (.70, .62))):
        arc = [V((r * sin(a), .06 + r * cos(a) * .95, z)) for a in [radians(-86 + 172 * i / 16) for i in range(17)]]
        f0 = len(b.f); b.tube(arc, [(.060 * (1 + .12 * (i % 2)), .115) for i in range(17)], 'seat', 8, up=Z, uv=lambda u, v: ((v * 4) % 1, u)); tidy_tiles(b, f0)
        for e in (arc[0], arc[-1]): b.ball(e, (.075, .045, .105), 'chrome', 8, 6)
    # number on the nose, lamps on the coral band
    p = V((0, -1.20, hull_z(1.20))); b.lathe([(.205, -.02), (.205, .018), (.18, .026)], 'chrome', 20, aim(p, (0, -.30, 1)), cap=False); b.disc(p + V((0, -.006, .024)), (0, -.30, 1), .185, 'five', 20, up=Y)
    b.mat = 'glow'
    for i in range(14):
        a = tau * (i + .5) / 14
        if abs(sin(a)) < .55 and cos(a) < 0: continue           # the fins stand here
        b.ball((1.545 * sin(a), -1.545 * cos(a), .195), (.085, .085, .06), ('glowgold', 'glowmint', 'glowpink')[i % 3], 8, 4, z0=.3)
    b.mat = 'paint'
    # two headlamps and a chrome bumper with bullets, as on a very expensive old car
    for s in (-1, 1):
        a = radians(s * 33); o = V((sin(a), -cos(a), 0)); p = o * 1.56 + Z * .27; d = (o + V((-s * .35, 0, -.10))).normalized()
        with b.on(aim(p, d)):
            b.lathe([(0, -.34), (.11, -.28), (.19, -.08), (.205, .10), (.225, .13), (.205, .17), (.17, .15)], ['coral', 'coral', 'coral', 'chrome', 'chrome', 'chrome'], 16, cap=False)
            b.mat = 'glow'; b.lathe([(.18, .13), (.13, .19), (.06, .215), (0, .22)], 'glowwhite', 16, cap=False); b.mat = 'paint'
        b.lathe([(.10, -.16), (.105, -.02), (.085, .08), (.045, .16), (0, .19)], 'chrome', 12, aim(V((s * .34, -1.86, .03)), (0, -1, 0)))
    b.tube([(1.90 * sin(a), -1.90 * cos(a), .03) for a in [radians(-34 + 68 * i / 12) for i in range(13)]], [(.045, .070)] * 13, 'chrome', 8, up=Z, ends=True)
    # tail fins with rocket lights
    fin = [(.22, .30), (.62, .44), (1.05, .66), (1.48, .98), (1.86, 1.10), (1.80, .84), (1.72, .56), (1.74, .30), (1.70, .06), (1.20, .10), (.70, .20)]
    for s in (-1, 1):
        with b.on(T((s * .92, 0, 0), (0, s * 13, -s * 4))):
            b.prism(fin, .15, 'coral', 'coral', .035, SIDE())
            b.tube([(0, y, z + .012) for y, z in fin[:5]], [.022, .030, .034, .036, .030], 'chrome', 7, sm=2, ends=True)
            b.prism([(1.62, .84), (1.10, .56), (.66, .36), (1.10, .40), (1.58, .54)], .168, 'cream', 'cream', .0, SIDE())
            for z, r in ((.80, .125), (.44, .125)):
                with b.on(aim((0, 1.72 + (.06 if z > .6 else 0), z), Y)):
                    b.lathe([(r * 1.2, -.12), (r * 1.25, .03), (r, .07)], 'chrome', 12, cap=False); b.mat = 'glow'; b.lathe([(r, .05), (r * .92, .14), (r * .5, .25), (0, .30)], 'glowred', 12, cap=False); b.mat = 'paint'
    # number plate between the fins
    with b.on(BACK((0, 1.79, .13)) @ T(r=(-8, 0, 0))):
        b.prism(rounded(.98, .32, .05), .05, 'chrome', 'chrome', .012); b.prism(rounded(.92, .27, .04), .02, 'plate', 'chrome', 0, T((0, 0, .032)), art=('plate', -.46, -.135, .46, .135))


def roof(b):
    """The soft top, folded down behind the seat in four fat pleats."""
    b.bone = 'hull'
    for k, (r, z, w, h) in enumerate(((1.03, .45, .13, .085), (1.13, .54, .13, .085), (1.05, .64, .12, .080), (.96, .725, .10, .070))):
        m = 16; reach = 74 - 5 * k
        path = [V((r * sin(a), r * cos(a) * 1.0, z - .10 * (abs(a) / 1.3) ** 3)) for a in [radians(-reach + 2 * reach * i / m) for i in range(m + 1)]]
        b.tube(path, [(w * (1 - .45 * abs(2 * i / m - 1) ** 4), h * (1 + .10 * sin(i * 2.1 + k))) for i in range(m + 1)], 'roof', 9, up=Z, ends=True, uv=lambda u, v: (v, u))
    for s in (-1, 1):
        a = radians(s * 78); b.tube([(s * .86, -.02, .44), (s * .98, .14, .56), (s * .94, .28, .74)], [.030, .024, .024], 'chrome', 7, sm=2, ends=True); b.ball((s * .86, -.02, .45), .052, 'gold', 9, 6)


def windshield(b):
    """Low, curved, and much too small for his head."""
    b.bone = 'hull'
    a_ = [radians(-60 + 120 * i / 14) for i in range(15)]
    low = [V((.84 * sin(a), -.84 * cos(a), .43)) for a in a_]; top = [V((.76 * sin(a), -.72 * cos(a) - .02, .43 + .40 * cos(a * .92) ** .6)) for a in a_]
    b.tube(low[:1] + top + low[-1:], .030, 'chrome', 7, ends=True); b.tube(low, .034, 'chrome', 7, ends=True)
    b.tube([low[7], top[7]], .018, 'chrome', 6)
    with b.on(aim(top[7] + V((0, .05, -.075)), (0, 1, -.1))): b.box((.26, .10, .03), 'chrome', .012)
    b.mat = 'glass'; v0, f0 = len(b.v), len(b.f); A = [b.vt(p) for p in low]; C = [b.vt(p) for p in top]
    for i in range(14): b.fc([A[i], A[i + 1], C[i + 1], C[i]], 'glass')
    b.close(v0, f0, -Y); b.mat = 'paint'


def aerials(b):
    for s in (-1, 1):
        b.bone = 'aerial_L' if s > 0 else 'aerial_R'
        b.lathe([(.06, -.02), (.05, .05), (.02, .07)], 'chrome', 10, Matrix.Translation((s * 1.08, -.28, .36)))
        b.tube([(s * 1.08, -.28, .38), (s * 1.16, -.16, .78), (s * 1.28, .10, 1.08), (s * 1.40, .46, 1.24)], [.026, .022, .018, .014], 'chrome', 7, sm=3)
        b.mat = 'glow'; b.ball((s * 1.41, .50, 1.25), .095, 'glowpink' if s > 0 else 'glowmint', 10, 7); b.mat = 'paint'


# ------------------------------------------------------------------ the driver
FACE = [(-.47, 0), (-.455, .15), (-.40, .275), (-.29, .38), (-.14, .445), (.02, .470), (.15, .455), (.27, .385), (.35, .285), (.40, .15), (.415, 0)]
DEEP = .87


def head_y(x, z):
    r = interp(FACE, z)
    return -DEEP * sqrt(max(.004, r * r - x * x))


def hand(b, p, d, up, s, fist=False):
    """Three fingers and a thumb. d: where the fingers point, up: back of the hand."""
    with b.on(aim(p, d, up)):
        b.ball((0, 0, .045), (.078, .050, .080), 'alien', 10, 7)
        for i in (-1, 0, 1):
            x = i * .050
            if fist: b.tube([(x, .02, .085), (x, -.03, .135), (x, -.085, .10), (x, -.080, .045)], .027, 'alien', 7, sm=2, ends=True)
            else: b.tube([(x, 0, .09), (x * 1.5, .012, .165), (x * 1.9, .0, .225)], [.028, .027, .024], 'alien', 7, sm=2, ends=True)
        b.tube([(s * .055, -.01, .02), (s * .120, -.03, .055), (s * .130, -.05 if fist else -.02, .110)], [.028, .027, .023], 'alien', 7, sm=2, ends=True)


def driver(b):
    b.bone = 'body'
    b.loft([((0, .03, z), X * x, Y * y) for z, x, y in ((.18, .25, .22), (.34, .285, .24), (.52, .275, .23), (.68, .25, .20), (.80, .19, .16), (.86, .12, .11))], 'shirt', 18, uv=lambda u, v: ((u * 2) % 1, v * .75), phase=9)
    b.tube([(0, .03, .82), (0, .02, .98)], [.105, .11], 'alien', 12)
    # steering wheel on its column
    b.bone = 'wheel'; W_ = aim((0, -.47, .69), (0, .62, .78))
    with b.on(W_):
        b.ring((0, 0, 0), .215, .030, 'cream', 22, 8); b.ball((0, 0, .0), (.062, .062, .035), 'gold', 12, 6)
        for a in (90, 210, 330): b.tube([(0, 0, -.005), (.21 * cos(radians(a)), .21 * sin(radians(a)), 0)], .018, 'chrome', 6)
        b.tube([(0, 0, 0), (0, 0, -.30)], .035, 'steel', 8)
    # one hand on the wheel, the other in the wind
    b.bone = 'arm_L'
    b.tube([(.20, .02, .775), (.33, -.05, .72), (.37, -.16, .665)], [.092, .098, .108], 'shirt', 10, sm=2)
    b.tube([(.20, .02, .775), (.37, -.15, .66), (.33, -.33, .655), (.215, -.45, .715)], [.055, .052, .046, .044], 'alien', 9, sm=2, ends=True); hand(b, V((.225, -.44, .715)), (-.25, -.75, .30), (.3, -.1, 1), -1, True)
    b.bone = 'arm_R'
    b.tube([(-.20, .02, .775), (-.33, .03, .83), (-.40, .04, .91)], [.092, .098, .108], 'shirt', 10, sm=2)
    b.tube([(-.20, .02, .775), (-.41, .04, .90), (-.54, .03, 1.10), (-.62, .00, 1.32)], [.055, .052, .046, .044], 'alien', 9, sm=2, ends=True); b.lathe([(.058, -.03), (.066, 0), (.058, .03)], 'yellow', 12, aim((-.60, .01, 1.26), (-.3, -.1, 1)), cap=False); hand(b, V((-.625, .0, 1.33)), (-.20, .05, 1), (0, 1, 0), 1)
    head(b)


def head(b):
    b.bone = 'head'
    with b.on(Matrix.Translation(HEAD)):
        rows = [((0, 0, z), X * r, Y * r * DEEP) for z, r in FACE]
        b.loft(rows, 'face', 28, uv=lambda u, v: (u, v), phase=14)
        # ears flat against the wind
        for s in (-1, 1):
            b.tube([(s * .43, .04, .02), (s * .58, .13, .07), (s * .74, .30, .17), (s * .86, .46, .27)], [(.105, .05), (.095, .042), (.062, .03), (.012, .010)], 'alien', 10, sm=3, ends=True, up=Y)
            b.tube([(s * .50, .045, .045), (s * .62, .12, .095), (s * .74, .25, .175)], [(.055, .02), (.050, .018), (.012, .008)], 'aliendk', 7, sm=2, ends=True, up=Y)
        # the grin
        w = .335
        top = lambda u: (w * (2 * u - 1), -.128 + .070 * (2 * u - 1) ** 2)
        bot = lambda u: (w * (2 * u - 1), -.058 - .295 * max(0, 1 - (2 * u - 1) ** 2) ** .55)
        patch(b, top, bot, lambda x, z: head_y(x, z) - .012, 'grin', 14, 6, 'aliendk', .024)
        # brows up as far as they go
        for s in (-1, 1): b.tube([(s * .075, head_y(.075, .36) - .012, .355), (s * .19, head_y(.19, .365) - .02, .368), (s * .31, head_y(.29, .28) - .015, .292)], [(.020, .024), (.028, .036), (.010, .012)], 'aliendk', 7, sm=2, ends=True)
        # three hairs
        for x, l in ((-.05, .8), (.02, 1), (.08, .75)): b.tube([(x, -.02, .40), (x * 1.3, .07, .40 + .11 * l), (x * 1.5, .07 + .15 * l, .43 + .13 * l), (x * 1.6, .07 + .30 * l, .40 + .12 * l)], [.017, .015, .011, .004], 'aliendk', 6, sm=2)
        # goggles: leather cups, chrome rims, and both eyes right behind the glass
        band = [((.478 * sin(t)), -.478 * DEEP * cos(t), .105 + .03 * cos(t)) for t in [tau * i / 28 for i in range(28)]]
        b.tube(band, [(.020, .052)] * 28, 'leather', 6, up=Z, closed=True)
        for s in (-1, 1):
            c = V((s * .188, head_y(s * .188, .10) + .045, .095)); d = V((s * .34, -1, .03)).normalized()
            with b.on(aim(c, d)):
                b.lathe([(.225, -.10), (.232, .015), (.205, .05)], 'leather', 20, cap=False); b.lathe([(.210, .035), (.222, .070), (.206, .105), (.178, .095)], 'chrome', 20, cap=False)
            b.eye(c + d * .075, .182, d, look=(-.05 * s, .02), art='goggle', n=20, flat=.40, rim=None, span=.98)
        b.tube([(-.05, head_y(.05, .10) - .105, .115), (.05, head_y(.05, .10) - .105, .115)], [(.026, .032)] * 2, 'chrome', 8, up=Z)
        # chin cord of the hat
        b.tube([(s_ * .47, y, z) for s_, y, z in ((-1, .14, .13), (-.98, -.02, -.10), (-.64, -.10, -.385), (0, -.12, -.485), (.64, -.10, -.385), (.98, -.02, -.10), (1, .14, .13))], .013, 'leather', 6, sm=3)
        # the tongue has its own opinion about the wind
        path = catmull([V(p) for p in ((.06, -.33, -.29), (.17, -.47, -.315), (.35, -.47, -.31), (.52, -.32, -.265), (.67, -.09, -.225), (.80, .16, -.215))], 3); m = len(path) - 1; ws = [{'head': 1} if i <= 3 else stops(i / m, [('head', .20), ('tongue_1', .45), ('tongue_2', .80)]) for i in range(m + 1)]
        wide = [(0, .080), (.3, .095), (.6, .112), (.82, .118), (.93, .092), (.985, .050), (1, .012)]
        def groove(i, a, dd): return a * (1 if abs(dd) > .5 else .62), dd      # thinner along the middle line
        rows = []
        for i, p in enumerate(path):
            d_ = (path[min(m, i + 1)] - path[max(0, i - 1)]).normalized(); up = (Z - d_ * Z.dot(d_)).normalized(); rows.append((p + up * .012 * sin(i * 1.5) * min(1, i / 5), d_.cross(up) * .036 * (1 if i < m else .5), up * interp(wide, i / m)))
        b.loft(rows, 'tongue', 12, ws=ws, ring=groove)
        # the bucket hat hangs on its cord behind his head
        b.bone = 'hat'
        with b.on(aim(V((0, .33, .17)), (0, .90, .42), Z)):
            b.lathe([(.40, 0), (.385, .035), (.335, .23), (.26, .29), (0, .30)], 'yellow', 22, cap=False); b.lathe([(.385, .02), (.585, -.085), (.605, -.062), (.395, .062)], 'yellow', 26, cap=False); b.lathe([(.398, .042), (.383, .115)], 'coral', 22, cap=False); b.lathe([(.40, .005), (.30, .03), (0, .05)], 'orange', 22, cap=False)


SCARF = [(.10, .20, .90), (.17, .46, 1.00), (.21, .84, 1.09), (.22, 1.26, 1.13), (.22, 1.70, 1.15), (.22, 2.14, 1.15), (.22, 2.58, 1.14)]      # joints of the long end
SHORT = [(-.12, .20, .88), (-.24, .44, .96), (-.33, .78, 1.02), (-.38, 1.16, 1.04), (-.40, 1.56, 1.04)]


def scarf(b):
    b.bone = 'body'
    b.tube([(.185 * sin(t), .02 - .175 * cos(t), .875 + .018 * sin(3 * t)) for t in [tau * i / 18 for i in range(18)]], [(.070, .085)] * 18, 'red', 9, up=Z, closed=True)
    b.tube([(.165 * sin(t), .02 - .185 * cos(t), .935 + .02 * cos(2 * t)) for t in [tau * i / 18 for i in range(18)]], [(.055, .050)] * 18, 'cream', 8, up=Z, closed=True)
    b.ball((0, .215, .90), (.105, .07, .085), 'red', 10, 7)
    for name, J, wide, bones, u0 in (('scarf', SCARF, .175, 6, 1.0), ('short', SHORT, .155, 4, .66)):
        path = catmull([V(p) for p in J], 3); n = len(path); ws = []
        for i in range(n):
            k = i / 3; j = min(bones, int(k) + 1); f = k - int(k)
            ws.append({'%s_%d' % (name, j): 1} if j == 1 and f == 0 or j == bones and k >= bones - .01 else {'%s_%d' % (name, max(1, j - 1)): (1 - f) * .5 if j > 1 else 0, '%s_%d' % (name, j): 1 - ((1 - f) * .5 if j > 1 else 0)})
        b.tube(path, [(.030, wide * (.55 + .45 * min(1, i / 4))) for i in range(n)], 'scarf', 8, up=Z, ws=ws, uv=lambda u, v, q=u0: (v * q, abs(2 * u - 1)), k=.8)
        b.bone = '%s_%d' % (name, bones); e, t_ = path[-1], (path[-1] - path[-2]).normalized()
        for i in range(6): z = wide * (i / 2.5 - 1) * .88; b.tube([e + Z * z - t_ * .02, e + Z * z * 1.06 + t_ * .17], [.026, .017], 'red' if i % 2 else 'cream', 5)


# ------------------------------------------------------------------ claw and net
def bag_point(t, a, k=1):
    return V((interp(BAG, t) * k * sin(a), -interp(BAG, t) * k * cos(a), HOOP.z - DEPTH * t))


BAG_STOPS = [('hoop', .02), ('bag_1', .22), ('bag_2', .56), ('bag_3', .90)]


def claw(b):
    b.bone = 'claw'
    # the arm reaches from the saucer to the claw. Its rings share both bones, so it grows as long as it has to
    b.lathe([(.16, -.44), (.17, -.49), (.13, -.52)], 'gold', 14, cap=False)
    b.tube([(0, 0, -.42 - .035 * j) for j in range(7)], .098, 'chrome', 10, cap=False, ws=[{'hull': 1 - j / 6, 'claw': j / 6} if 0 < j < 6 else {'hull' if j == 0 else 'claw': 1} for j in range(7)])
    b.lathe([(.12, -.66), (.14, -.65), (.14, -.60), (.12, -.59)], 'yellow', 12)
    b.ball((0, 0, -.74), (.215, .215, .165), 'yellow', 18, 9); b.lathe([(.200, -.775), (.222, -.76), (.222, -.72), (.200, -.71)], 'navy', 18, cap=False)
    for i in range(3):
        with b.at((0, 0, 0), (0, 0, 120 * i + 60)):
            b.ball((0, -.17, -.76), .065, 'navy', 9, 6); b.tube([(0, -.17, -.76), (0, -.33, -.86), (0, -.30, -1.04), (0, -.10, -1.13)], [(.062, .052), (.062, .05), (.052, .042), (.034, .030)], 'chrome', 8, sm=3, ends=True); b.tube([(0, -.26, -1.075), (0, -.09, -1.14)], [(.056, .048), (.038, .034)], 'coral', 8, ends=True)
    b.ring((0, 0, 0), .115, .034, 'gold', 16, 7, M=T((0, 0, -1.13), (90, 0, 30)))


def net(b):
    # four ropes. Their upper end hangs on the claw, the lower one on the ring, so they stay straight whatever the ring does
    for i in range(4):
        a = tau * (i + .5) / 4; p, q = V((.05 * sin(a), -.05 * cos(a), -1.20)), V((HOOP_R * sin(a), -HOOP_R * cos(a), HOOP.z + .05)); m = 6
        b.tube([p.lerp(q, j / m) for j in range(m + 1)], .036, 'rope', 6, ws=[{'claw': 1 - j / m, 'hoop': j / m} if 0 < j < m else {'claw' if j == 0 else 'hoop': 1} for j in range(m + 1)])
        b.bone = 'hoop'; b.ball(q, .085, 'ropedk', 8, 6)
    # the ring with its floats
    b.bone = 'hoop'; b.ring(HOOP, HOOP_R, .062, 'ropedk', 36, 7)
    for i in range(12):
        a = tau * i / 12; c = HOOP + V((HOOP_R * sin(a), -HOOP_R * cos(a), 0)); r = .150
        b.lathe([(r * .45, -.17), (r * .92, -.13), (r, 0), (r * .92, .13), (r * .45, .17)], 'cork' if i % 2 else 'cream', 12, aim(c, (cos(a), sin(a), 0)))
    # the mesh: ropes that wind down in both directions and cross in diamonds
    n, m = 12, 14
    for s in (-1, 1):
        for i in range(n):
            path, ws = [], []
            for j in range(m + 1):
                t = j / m; k = 1 + .022 * (1 if (i + j) % 2 else -1) * s * (0 < j < m)
                path.append(bag_point(t, tau * (i + s * j * .5) / n, k)); ws.append(stops(t, BAG_STOPS))
            b.tube(path, [.036] * m + [.028], 'rope', 4, ws=ws, cap=False)
    for j in range(1, m):                   # a knot wherever two ropes cross
        for i in range(n):
            w_ = stops(j / m, BAG_STOPS); b.bone = max(w_, key=w_.get); v0 = len(b.v); p = bag_point(j / m, tau * (i + j * .5) / n); b.ball(p, .066 if j < m - 2 else .05, 'ropedk', 5, 3)
            for v in range(v0, len(b.v)): b.w[v] = w_
    b.bone = 'bag_3'; e = bag_point(1, 0); e.x = e.y = 0
    b.ring(e + Z * .05, .125, .045, 'coral', 14, 6); b.ball(e - Z * .03, (.12, .12, .10), 'ropedk', 9, 6)
    for a in (0, 2.2, 4.2): b.tube([e - Z * .05, e + V((.06 * sin(a), .06 * cos(a), -.22)), e + V((.14 * sin(a), .14 * cos(a), -.40))], [.034, .032, .040], 'rope', 6, sm=2, ends=True)
    fish(b)


def fish(b):
    """He was in the net when it was bought. Nobody has told him anything."""
    b.bone = 'fish'
    with b.on(T((.10, -.98, -3.24), (18, 0, 16))):
        b.loft([((0, y, 0), X * x, Z * z) for y, x, z in ((-.40, .05, .06), (-.36, .11, .13), (-.24, .165, .215), (-.05, .18, .25), (.16, .135, .19), (.32, .06, .09), (.38, .04, .07))], ['fish', 'fish', 'fish', 'yellow', 'fish', 'fish'], 14)
        for s in (-1, 1):
            b.eye((s * .125, -.27, .075), .098, (s * .95, -.62, .12), look=(.0, 0), art='fisheye', n=14, flat=.6, rim='fish'); b.tube([(s * .16, -.02, -.04), (s * .29, .08, -.08), (s * .34, .17, -.07)], [(.02, .055), (.02, .07), (.01, .03)], 'orange', 7, sm=2, ends=True)
        b.ring((0, 0, 0), .058, .030, 'coral', 12, 6, M=aim((0, -.41, -.02), (0, -1, 0)))
        b.prism([(.34, .03), (.60, .24), (.55, .0), (.60, -.24), (.34, -.03)], .05, 'orange', 'orange', .012, SIDE()); b.prism([(-.16, .20), (.05, .40), (.16, .34), (.18, .14)], .045, 'orange', 'orange', .01, SIDE())


# ------------------------------------------------------------------ skeleton and movement
def joints():
    d = {'root': ((0, 0, 0), None), 'hull': ((0, 0, .05), 'root'), 'aerial_L': ((1.08, -.28, .38), 'hull'), 'aerial_R': ((-1.08, -.28, .38), 'hull'), 'body': ((0, .03, .20), 'hull'), 'wheel': ((0, -.47, .69), 'hull'),
         'arm_L': ((.20, .02, .775), 'body'), 'arm_R': ((-.20, .02, .775), 'body'), 'head': (tuple(NECK), 'body'), 'hat': (tuple(HEAD + V((0, .33, .17))), 'head'),
         'tongue_1': (tuple(HEAD + V((.16, -.45, -.265))), 'head'), 'tongue_2': (tuple(HEAD + V((.52, -.24, -.24))), 'tongue_1')}
    for name, J in (('scarf', SCARF), ('short', SHORT)):
        for i in range(len(J) - 1): d['%s_%d' % (name, i + 1)] = (J[i], 'body' if i == 0 else '%s_%d' % (name, i))
    d.update({'claw': (tuple(CLAW), 'hull'), 'hoop': (tuple(HOOP), 'claw'), 'bag_1': ((0, 0, HOOP.z - .30), 'hoop'), 'bag_2': ((0, 0, HOOP.z - 1.05), 'bag_1'), 'bag_3': ((0, 0, HOOP.z - 1.80), 'bag_2'), 'fish': ((.10, -.80, -3.24), 'bag_3')})
    for i, p in enumerate(SURFERS): d['net_%d' % (i + 1)] = (p, 'bag_2' if p[2] < -2.6 else 'bag_1')
    return d


JOINT = joints()


def pose(hull=I4, down=0, claw_swing=(0, 0), hoop=(0, 0), hoop_at=(0, 0, 0), bend=((0, 0), (0, 0), (0, 0)), full=1, flat=1, stretch=1, body=(0, 0, 0), head_=(0, 0, 0), arm_l=(0, 0, 0), arm_r=(0, 0, 0), wheel=0, wind=0, blow=1, lift=0, tongue=1, wriggle=0):
    """One pose. down: how far the claw is let out. hoop: tilt of the net's ring. full: how wide the net is. wind: phase of everything that flaps, blow: how strong."""
    J = {k: V(p) for k, (p, _) in JOINT.items()}; D = {'root': I4, 'hull': hull}
    after = lambda parent, bone, M: D.__setitem__(bone, D[parent] @ about(J[bone], M))
    after('hull', 'body', turn(*body)); after('hull', 'wheel', Matrix.Rotation(radians(wheel), 4, V((0, .62, .78))))
    for s, k in ((1, 'aerial_L'), (-1, 'aerial_R')): after('hull', k, turn(4 * sin(3 * wind + s) * blow, 3 * s * sin(2 * wind), 0))
    after('body', 'arm_L', turn(*arm_l)); after('body', 'arm_R', turn(*arm_r)); after('body', 'head', turn(*head_))
    after('head', 'hat', turn(7 * sin(4 * wind) * blow - 9 * blow + 9, 4 * sin(3 * wind + 1) * blow, 0))
    after('head', 'tongue_1', turn(0, 13 * sin(5 * wind) * tongue, 10 * sin(3 * wind) * tongue)); after('tongue_1', 'tongue_2', turn(0, 24 * sin(5 * wind - 1.3) * tongue, 16 * sin(3 * wind - 1) * tongue))
    for name, count, side in (('scarf', 6, 1), ('short', 4, -1)):
        for i in range(count):
            q = 2 * wind - i * 1.05 + (0 if side > 0 else 1.7); a = (7 + 3.2 * i) * blow
            after('body' if i == 0 else '%s_%d' % (name, i), '%s_%d' % (name, i + 1), turn((4 * sin(q * 1. + .8) - lift * (17 if i < 4 else 8)), 5 * sin(q + 2), a * sin(q) + side * (3 if i == 0 else 0)))
    D['claw'] = hull @ Matrix.Translation((0, 0, -down)) @ about(CLAW, turn(claw_swing[0], claw_swing[1], 0))
    D['hoop'] = D['claw'] @ Matrix.Translation(V(hoop_at)) @ about(HOOP, turn(hoop[0], hoop[1], 0))
    for i, p in enumerate(('hoop', 'bag_1', 'bag_2')):
        k = 'bag_%d' % (i + 1); w = 1 + (full - 1) * (.55, 1.0, 1.0)[i]; prev = 1 + (full - 1) * (0, .55, 1.0)[i]
        after(p, k, turn(bend[i][0], bend[i][1], 0) @ scl(w / prev, w / prev * (flat if i == 0 else 1), stretch if i == 0 else 1))
    un = 1 / max(.2, full)
    D['fish'] = D['bag_3'] @ about(J['fish'], scl(un, un / flat, 1 / stretch) @ turn(8 * sin(2 * wind), 10 * sin(3 * wind), 12 * sin(2 * wind + 1)))
    for i in range(6):
        k = 'net_%d' % (i + 1); q = wriggle + i * 1.9; after('bag_2' if JOINT[k][1] == 'bag_2' else 'bag_1', k, Matrix.Translation(V((.03 * sin(q), .03 * cos(q), .035 * sin(2 * q)))) @ turn(5 * sin(q), 5 * cos(q), 6 * sin(q + 1)) @ scl(un, un / flat, 1 / stretch))
    return D


def sway(rx=0, ry=0, z=0, y=0, x=0, rz=0):
    return Matrix.Translation(V((x, y, z))) @ about((0, 0, 0), turn(rx, ry, rz))


LOW = 1.35             # how far the claw comes down to scoop. He flies about 5 m above the ground


def fly_empty(f):
    """Looking for a good crowd. The net trails behind like a wind sock."""
    a = tau * (f - 1) / 48
    return pose(sway(9 + 2 * sin(a), 5 * sin(a), .07 * sin(2 * a), 0, 0, 0), .0, (22 + 4 * sin(a + .6), 5 * sin(a - .5)), (34 + 5 * sin(2 * a), 6 * sin(a)), (0, .15, 0), ((14 + 5 * sin(2 * a - 1), 6 * sin(a - 1)), (10 + 7 * sin(2 * a - 2), 7 * sin(a - 2)), (6 + 10 * sin(2 * a - 3), 9 * sin(a - 3))), .62, 1, 1.02,
                (3, 0, 0), (-4 + 3 * sin(2 * a), 5 * sin(a), 24 * sin(a)), (0, 0, 3 * sin(a)), (10 * sin(4 * a), 12 * sin(2 * a), 0), 14 * sin(a), a, 1.0)


def fly_full(f):
    """Heavy. The net swings, the saucer works for it, he is having the time of his life."""
    a = tau * (f - 1) / 48
    return pose(sway(7 + 2.5 * sin(a), 6 * sin(a), .06 * sin(2 * a)), .10 + .05 * sin(2 * a), (10 + 5 * sin(a - .9), -9 * sin(a - .7)), (4 + 4 * sin(a), 4 * sin(a - 1)), (0, 0, 0), ((3 * sin(a - 1.2), -4 * sin(a - 1.1)), (3 * sin(a - 1.7), -4 * sin(a - 1.6)), (4 * sin(a - 2.2), -5 * sin(a - 2.1))), 1 + .018 * sin(4 * a), 1, 1 + .025 * sin(2 * a),
                (2, 0, 0), (-7 + 4 * sin(2 * a), 7 * sin(a), 12 * sin(a + .5)), (0, 0, 4 * sin(a)), (-14 + 14 * sin(4 * a), 8 * sin(2 * a), 0), 20 * sin(a), a, 1.0, wriggle=2 * a)


def scoop(f):
    """36 frames. Down comes the ring, mouth to the front, through the group from frame 10 to 20, and up with everybody in it by 30."""
    t = f - 1; w = tau * t / 36
    dip = keys(t, [(0, 0), (9, 1), (20, 1), (31, 0), (36, 0)]); fill = keys(t, [(0, .62), (6, .80), (10, .84), (20, 1.03), (27, 1.08), (32, .98), (36, 1)]); up = smoothstep(20, 29, t)
    A, Z_ = fly_empty(1), None
    k0 = 1 - smoothstep(0, 8, t); tilt = keys(t, [(0, 34), (9, 82), (20, 86), (28, -8), (32, 8), (36, 4 + 0)]); lag = keys(t, [(0, 14), (8, 4), (18, 10), (24, 16), (30, -8), (36, 3 * sin(-1.2))])
    e = smoothstep(28, 36, t); swing = keys(t, [(0, 22 + 4 * sin(.6)), (9, 8), (20, 14), (28, -7), (36, 10 + 5 * sin(-.9))])
    nose = keys(t, [(0, 9), (7, 20), (16, 14), (24, -13), (31, 4), (36, 7)])
    return pose(sway(nose, 0, keys(t, [(0, 0), (9, -.30), (20, -.22), (29, .22), (36, 0)])), LOW * dip + .10 * smoothstep(20, 36, t), (swing, 5 * sin(-.5) * k0 + e * -9 * sin(-.7)), (tilt, e * 4 * sin(-1)), (0, .15 * k0 + .55 * dip, -.25 * dip),
                ((lag + 5 * sin(-1) * k0, 6 * sin(-1) * k0 - e * 4 * sin(-1.1)), (keys(t, [(0, 10 + 7 * sin(-2)), (10, -4), (20, -6), (26, 14), (31, -6), (36, 3 * sin(-1.7))]), 7 * sin(-2) * k0 - e * 4 * sin(-1.6)), (keys(t, [(0, 6 + 10 * sin(-3)), (10, -4), (20, -8), (27, 16), (32, -5), (36, 4 * sin(-2.2))]), 9 * sin(-3) * k0 - e * 5 * sin(-2.1))),
                fill, 1, keys(t, [(0, 1.02), (12, 1.0), (28, 1.09), (33, .98), (36, 1)]), (3 - e + 9 * dip, 0, 0), (keys(t, [(0, -4), (8, 16), (18, 14), (26, -16), (36, -7)]), 0, 12 * sin(.5) * e), (0, 0, 0), (keys(t, [(0, 0), (8, 34), (18, 30), (25, -26), (36, -14)]), 0, 0), 0, w, 1.0, wriggle=2 * w * up)


def tip(f):
    """40 frames. Brakes over the next group, the ring turns over, everybody is out between frames 14 and 24. Ends as frame 1 of the empty flight."""
    t = f - 1; w = tau * t / 40; e = smoothstep(30, 40, t); s0 = 1 - smoothstep(0, 7, t)
    tilt = keys(t, [(0, 4), (5, -12), (14, 146), (24, 152), (31, 40), (40, 34)]); swing = keys(t, [(0, 10 + 5 * sin(-.9)), (6, -26), (14, -12), (22, -6), (31, 26), (40, 22 + 4 * sin(.6))])
    nose = keys(t, [(0, 7), (6, -17), (15, -11), (24, -7), (32, 13), (40, 9)]); shake = sin(t * 2.4) * smoothstep(13, 15, t) * (1 - smoothstep(22, 25, t)); out = keys(t, [(0, 1), (13, 1.02), (24, .60), (32, .56), (40, .62)]); over = keys(t, [(5, 0), (14, 1), (24, 1), (31, 0)])
    return pose(sway(nose, 5 * shake, keys(t, [(0, 0), (6, .10), (14, .05), (24, .26), (33, -.06), (40, 0)])), .10 * (1 - e) + 1.0 * over, (swing, -9 * sin(-.7) * s0 + 4 * shake + e * 5 * sin(-.5)), (tilt, 4 * sin(-1) * s0 + 6 * shake), (0, .15 * e - .10 * over, -.15 * over),
                ((keys(t, [(0, 3 * sin(-1.2)), (6, -6), (14, -26), (24, -34), (31, 16), (40, 14 + 5 * sin(-1))]) + 6 * shake, -4 * sin(-1.1) * s0 + e * 6 * sin(-1)), (keys(t, [(0, 3 * sin(-1.7)), (6, -8), (14, -20), (24, -30), (31, 12), (40, 10 + 7 * sin(-2))]) + 8 * shake, -4 * sin(-1.6) * s0 + e * 7 * sin(-2)), (keys(t, [(0, 4 * sin(-2.2)), (6, -10), (14, -10), (24, -26), (31, 8), (40, 6 + 10 * sin(-3))]) + 10 * shake, -5 * sin(-2.1) * s0 + e * 9 * sin(-3))),
                out, 1, keys(t, [(0, 1), (6, 1.05), (14, .96), (24, .80), (32, 1.0), (40, 1.02)]), (2 + e, 0, 0), (keys(t, [(0, -7), (6, -20), (14, 20), (24, 16), (33, -6), (40, -4)]), 4 * shake, 12 * sin(.5) * s0), (0, 0, 0), (keys(t, [(0, -14), (6, -30), (14, 26), (24, 20), (33, -10), (40, 0)]) + 16 * shake, 0, 0), 0, w, 1 - .35 * over, wriggle=2 * w * (1 - over))


def joyride():
    root = empty('Joyride')
    rig = armature('Joyride_Rig', bone_table(JOINT), root)
    b = B(); saucer(b); roof(b); windshield(b); aerials(b); driver(b); scarf(b); claw(b)
    b.make('Joyride_Mesh', None, rig=rig, sharp=48)
    b = B(); net(b)
    b.make('Joyride_Net', None, rig=rig, sharp=100)
    for name, frames, fn in (('Joyride_FlyFull', 49, fly_full), ('Joyride_FlyEmpty', 49, fly_empty), ('Joyride_Scoop', 37, scoop), ('Joyride_Tip', 41, tip)): smooth_clip(rig, name, frames, fn)
    return root


# for package.py: how much the lighter versions keep, and what is never thinned
LODS = {'Joyride_Mesh': (.36, .13), 'Joyride_Net': (.42, .20)}
KEEP = ('tongue_1', 'tongue_2')
KEEP_ART = ('goggle', 'grin', 'plate', 'five', 'fisheye')
SMALL = .040
