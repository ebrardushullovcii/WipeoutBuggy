"""The gold crown in four pieces. Origin in the middle of the lower edge, front is -Y, about 4.4 m wide at size 1. Run after kit.py.

crown(b): the gold. cushion(b): the velvet inside. leg(b, side): the surfer who is stuck in it, head first.
"""
RIM = 1.72                                          # radius of the band
FIVE = [72 * i for i in range(5)]                   # words and waves stand here, the surfboards in between


def out(deg, r=0, z=0):
    """A place on the circle and the axes there: x along the band, y up, z outwards."""
    a = radians(deg)
    o = V((sin(a), -cos(a), 0))
    return frame(V((cos(a), sin(a), 0)), Z, o, o * r + Z * z)


def board_outline(w, h, n=11):
    """A surfboard standing on its tail."""
    side = []
    for i in range(n + 1):
        t = i / n
        x = .5 * w * (.62 + .38 * sin(min(1, t / .42) * pi / 2)) if t < .42 else .5 * w * max(0, cos((t - .42) / .58 * pi / 2)) ** .72
        side.append((max(x, 0), h * t))
    return side[:-1] + [(0, h)] + [(-x, y) for x, y in side[:-1][::-1]]


def wave_outline(s=1.):
    """A breaking wave that rolls to the right. The pearl lies in its barrel."""
    back = bez2((-.62, 0), (-.52, .34), (-.34, .98), (.10, 1.06), 7)
    lip = bez2((.10, 1.06), (.46, 1.08), (.70, .84), (.62, .60), 6)[1:] + [(.56, .53), (.48, .56)]
    under = bez2((.48, .56), (.44, .74), (.24, .82), (.08, .70), 5)[1:]
    barrel = bez2((.08, .70), (-.14, .56), (-.06, .24), (.30, .20), 6)[1:]
    return [((x - .05) * s, y * s) for x, y in back + lip + under + barrel + [(.56, .20), (.68, .12), (.70, 0)]]


def bez2(a, b, c, d, n):
    f = lambda t, k: (1 - t) ** 3 * a[k] + 3 * t * (1 - t) ** 2 * b[k] + 3 * t * t * (1 - t) * c[k] + t ** 3 * d[k]
    return [(f(i / n, 0), f(i / n, 1)) for i in range(n + 1)]


def crown(b):
    n = 40
    # the band: a fat roll above and below, the words between them
    b.lathe([(RIM - .14, .06), (RIM + .06, .02), (RIM + .15, .12), (RIM + .13, .25), (RIM + .02, .31)], 'gold', n, cap=False)
    b.loft([((0, 0, z), X * (RIM + .02), Y * (RIM + .02)) for z in (.31, .83)], 'words', n, False, uv=lambda u, v: (u, v))
    b.lathe([(RIM + .02, .83), (RIM + .13, .88), (RIM + .17, .99), (RIM + .10, 1.10), (RIM - .04, 1.12), (RIM - .14, 1.04), (RIM - .14, .06)], ['gold', 'gold', 'goldlt', 'gold', 'golddk', 'golddk'], n, cap=False)
    # foam instead of fur
    r = random.Random(8)
    for i in range(24):
        t = tau * (i + r.uniform(-.2, .2)) / 24
        big = i % 2 == 0
        s = r.uniform(.30, .37) if big else r.uniform(.19, .26)
        q = RIM + (.07 if big else .17) + r.uniform(-.03, .03)
        b.ball((q * sin(t), -q * cos(t), r.uniform(-.03, .03) if big else r.uniform(-.10, .10)), (s, s, s * .84), 'foam', *((12, 7) if big else (10, 5)), phase=r.random())
    for i, deg in enumerate(FIVE):
        # a wave with a pearl in front of the cushion
        with b.on(out(deg, RIM + .0, 1.02)):
            b.prism(wave_outline(), .30, 'gold', side='goldlt', bev=.045)
            b.ball((.22, .43, .02), .225, 'pearl', 14, 8)
        # a surfboard, leaning outwards, and its jewel on the band
        deg += 36
        with b.on(out(deg, RIM + .0, .92) @ T(r=(11, 0, 0))):
            w, h = 1.16, 2.62
            b.prism(board_outline(w, h), .24, 'gold', side='goldlt', bev=.075, art=('board' + 'AB'[i % 2], -w / 2, 0, w / 2, h))
        with b.on(out(deg, RIM + .03, .57)):
            b.lathe([(.36, -.04), (.37, .06), (.30, .12), (.25, .08)], 'gold', 18, cap=False)
            g = [(.27, .06), (.25, .15), (.15, .23), (0, .25)]
            b.loft([((0, 0, z), X * q, Y * q) for q, z in g], 'gem' + 'AB'[i % 2], 10, False, uv=None)
            gem_uv(b, 'gem' + 'AB'[i % 2], .27)


def gem_uv(b, name, r):
    """Paints the last jewel straight from the front."""
    inv = b.M.inverted()
    for f, u in zip(b.f[::-1], b.uv[::-1]):
        if u[0] != name: break
        u[1] = [(.5 + .48 * p.x / r, .5 + .48 * p.y / r) for p in (inv @ b.v[i] for i in f)]


def cushion(b):
    """Velvet in five puffs with a tuck in the middle."""
    n = 40
    prof = [(RIM - .16, .42), (RIM - .13, .95), (RIM - .16, 1.22), (1.30, 1.56), (.95, 1.72), (.60, 1.68), (.30, 1.48), (0, 1.40)]
    rows = []
    for r, z in prof: rows.append(((0, 0, z), X * r, Y * r))
    v0 = len(b.v)
    b.loft(rows, 'velvet', n, True, uv=lambda u, v: (u, v))
    for i in range(v0, len(b.v)):
        p = b.v[i]
        q = hypot(p.x, p.y)
        a = atan2(p.x, -p.y)
        fold = abs(sin(2.5 * (a - radians(0)))) ** .6 if q > .05 else 1
        if p.z > 1.0: p.z -= .22 * (1 - fold) * min(1, q / .5)


HIPS = (0, 0, 1.44)                                 # where he went in


def leg(b, s):
    """One golden leg in board shorts, s = -1 or 1. The rest of him is in the cushion. Local origin at the hips."""
    if s < 0: b.ball((0, 0, .02), (.46, .37, .40), 'shorts', 14, 7, uv=lambda u, v: (u, .85 * v))
    hip, mid, knee, ankle = map(V, {-1: ((-.20, 0, .22), (-.42, -.10, .78), (-.82, .02, 1.24), (-.92, .12, 1.62)), 1: ((.20, 0, .22), (.38, .10, .82), (.46, -.26, 1.34), (.62, .08, 1.80))}[s])
    b.tube([hip, hip.lerp(mid, .49) + V((s * .02, 0, 0)), hip.lerp(mid, .98)], [.27, .27, .30], 'shorts', 12, cap=False, uv=lambda u, v: (u, v))
    b.tube([hip.lerp(mid, .96), hip.lerp(mid, .86)], [.30, .14], 'velvetdk', 12, cap=False)
    b.tube([hip.lerp(mid, .7), mid, knee, ankle], [.17, .175, .15, .105], 'gold', 11, sm=3)
    toes = V((s * .30, -.92, .24)) if s > 0 else V((-.52, -.70, .46))
    with b.on(aim(ankle, ankle - knee, up=toes)):                # local y towards the toes, z to the sole
        b.ball((0, .13, .05), (.20, .40, .14), 'gold', 12, 6)
        for x, y, r in ((-s * .115, .50, .115), (s * .02, .52, .082), (s * .12, .46, .068), (s * .19, .37, .058)):
            b.ball((x, y, .06), r, 'goldlt', 8, 5)
        if s > 0:                                                # one flip-flop stayed on
            b.prism([((.20 + .035 * sin(t)) * cos(t), .17 + .43 * sin(t)) for t in [tau * i / 18 for i in range(18)]], .09, 'coral', side='cream', bev=.025, M=T((0, 0, .20)))
            for q in (-1, 1): b.tube([(-s * .06, .40, .16), (q * .16, .24, .0), (q * .19, .04, .16)], .032, 'cream', 6, sm=2)


PIECES = {'GC_Crown': (crown, (0, 0, 0)), 'GC_Cushion': (cushion, (0, 0, 0)), 'GC_Leg_L': (lambda b: leg(b, -1), HIPS), 'GC_Leg_R': (lambda b: leg(b, 1), HIPS)}


def build():
    """All pieces as objects. The cushion and the legs hang from the gold."""
    made = {}
    for name, (f, at) in PIECES.items():
        b = B()
        with b.at(at): f(b)
        made[name] = b.make(name, made.get('GC_Crown'), at, sharp=48)
    return made


def shows(name, pieces):
    """pieces as in places.py: c = cushion, s = the surfer."""
    return name == 'GC_Crown' or {'Cushion': 'c', 'Leg_L': 's', 'Leg_R': 's'}[name[3:]] in pieces
