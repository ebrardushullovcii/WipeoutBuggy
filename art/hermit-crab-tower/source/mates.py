"""The three flatmates: small hermit crabs in a teapot, a boot and a bucket. 1.8 m tall, they look to -Y, origin on the ground.
mate(kind, part) builds one part, so that the same model works as a figure in a window and on a skeleton."""
MATE_PARTS = ['body', 'eye.L', 'eye.R', 'claw.L', 'claw.R', 'leg.L1', 'leg.L2', 'leg.L3', 'leg.R1', 'leg.R2', 'leg.R3']
MATE_PIVOT = {'body': V((0, 0, .55)), **{'eye.' + n: V((s * .17, -.52, .74)) for n, s in SIDE.items()}, **{'claw.' + n: V((s * .36, -.48, .50)) for n, s in SIDE.items()},
              **{'leg.' + l: V((SIDE[l[0]] * .30, (-.30, -.08, .14)[int(l[1]) - 1], .46)) for l in LEGS}}
SKINS = {'Teapot': yellow, 'Boot': orange, 'Bucket': pink}


def mate_house(kind):
    if kind == 'Teapot':
        lat((0, .30, .30), UP, [(0, .30), (.05, .46), (.20, .60), (.42, .66), (.62, .60), (.78, .44), (.84, .40)], mint, 14)
        lat((0, .30, 1.13), UP, [(0, .42), (.05, .42), (.14, .30), (.20, .10), (.24, .07), (.30, .11), (.36, .06)], white, 10)
        pipe(curve((.55, .30, .58), (.95, .30, .55), (.85, .30, .95), (1.08, .30, 1.12), 7), [.17, .16, .14, .12, .10, .09, .09, .11], mint, 7)
        pipe(curve((-.58, .30, .92), (-1.12, .30, 1.10), (-1.08, .30, .45), (-.58, .30, .52), 9), .075, white, 6)
        n0 = Skin()
        for a in (-150, -100, 100, 150, 180): n0.spot((.66 * sin(radians(a)), .30 - .66 * cos(radians(a)), .72), .11, white, V((sin(radians(a)), -cos(radians(a)), 0)), n=6, rise=.01)
    elif kind == 'Boot':
        with moved(place(0, .30, .24, rx=-6)):
            join([[V((r * cos(tau * i / 12), y + r * 1.05 * sin(tau * i / 12), z)) for i in range(12)] for z, r, y in ((.05, .40, .05), (.30, .43, .05), (.65, .40, .10), (1.05, .42, .12), (1.38, .46, .12), (1.44, .50, .12), (1.52, .49, .12), (1.52, .40, .12), (1.2, .36, .12))], wood, 12)
            ball((0, -.32, .26), (.40, .46, .30), wood, 10, 6)
            slab((0, -.16, .0), X, Y, UP, [(.44 * cos(t) * (1 if sin(t) > 0 else 1.0), .66 * sin(t)) for t in [tau * i / 12 for i in range(12)]], .14, rub, .02)
            for z in (.62, .82, 1.02, 1.22):
                rod((-.15, -.31 + (z - .6) * .02, z), (.15, -.31 + (z - .6) * .02, z + .08), .03, cream, 5)
                rod((.15, -.32 + (z - .6) * .02, z), (-.15, -.32 + (z - .6) * .02, z + .08), .03, cream, 5)
    else:
        lat((0, .30, .26), UP, [(0, .42), (.02, .45), (.40, .53), (.42, .56), (.48, .56), (.50, .53), (.95, .62), (.97, .66), (1.05, .66), (1.05, .58), (.80, .54)], teal, 14)
        pipe([V((.64 * cos(t), .30 + .10 * sin(t), 1.24 + .42 * sin(t))) for t in [pi * k / 10 for k in range(11)]], .035, steel, 6)
        sticker((0, .30 + .60, .80), Y, .55, .45, fragile, k=.1)
        ball((0, .30, 1.10), (.55, .55, .22), sand, 12, 3, a0=0)


def mate(kind, part):
    skin_ = SKINS[kind]
    p = MATE_PIVOT[part]
    side = 1 if part[-1] == 'L' or '.L' in part else -1
    if part == 'body':
        mate_house(kind)
        n0 = len(G.vs)
        ball((0, -.30, .54), (.42, .40, .29), skin_, 12, 7)
        sk = Skin(n0)
        for x, z in ((-.24, .74), (.10, .80), (.30, .66)): sk.spot((x, -.4, z), .05, cream, UP, n=6, rise=.01)
        pts = [sk.hit((x, -1, .48 + .9 * x * x), F)[0] + F * .012 for x in [-.20 + .4 * i / 8 for i in range(9)]]
        pipe(pts, [.010, .026, .034, .036, .036, .036, .034, .026, .010], mouth, 5)
        slab(sk.hit((0, -1, .475), F)[0] + F * .035, X, UP, F, rect(.15, .06, .01), .03, white)
        slab((0, -.66, .30), X, UP, F, [(-.05, .06), (-.09, -.10), (0, -.17), (.09, -.10), (.05, .06)], .04, mintdark if skin_ != yellow else navy)
    elif part.startswith('eye'):
        e = p + V((side * .06, -.06, .52))
        pipe([p - UP * .08, p + V((0, -.02, .2)), e], [.075, .06, .055], skin_, 8)
        ball(e, .17, white, 10, 6)
        d = V((-side * .1, -1, .05)).normalized()
        eye_cap(e, d, .175, 34, iris, 10, 1)
        eye_cap(e, d, .180, 18, black, 10, 1)
        cup(e, (0, .55, 1), .19, skin_, 2, 88, .02, 10, 3)
    elif part.startswith('claw'):
        w = p + V((side * .22, -.32, .16))
        pipe([p, p + V((side * .22, -.12, -.06)), w], [.09, .10, .08], skin_, 6)
        ball(w + V((0, -.08, .17)), (.15, .12, .20), skin_, 8, 5)
        for q in (1, -1): pipe([w + V((q * .07, -.10, .28)), w + V((q * .13, -.12, .42)), w + V((q * .03, -.14, .56))], [.075, .06, .015], cream, 5)
    else:
        k = int(part[-1])
        a = p + V((side * .30, (k - 2) * .10, .16))
        b = p + V((side * .46, (k - 2) * .20, -.46))
        pipe([p, a, a + (b - a) * .5, b], [.07, .085, .06, .02], skin_, 6, colors=lambda i, j: cream if j == 2 else skin_)
