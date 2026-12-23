"""The Loan shark path: the steps, the columns and the sides. Runs inside build.py, after savings.py."""
exec(compile(open(os.path.join(SRC, 'shark.py'), encoding='utf8').read(), 'shark.py', 'exec'))
# ───────── 1 Small print: contracts as long as a road roll down the steps ─────────
start()
for s in (-1, 1):
    path = [V((0, -1.02, 2.64)), V((0, -1.6, 2.65)), V((0, -1.93, 2.60)), V((0, -1.99, 2.2)), V((0, -2.02, 1.76)), V((0, -2.10, TOP + .04))]
    for i in range(4, -1, -1): y, z = STEP[i]; path += [V((0, y - .05, z + .035)), V((0, y - .07, z - .20 if i else .30))]
    path += [V((0, -3.80, .16)), V((0, -3.90, .15))]; path = [p + X * s * (1.72 if s > 0 else 1.66) for p in path]
    half_ = len(path) // 2; ribbon(path[:half_ + 1], 1.22, 'contract', X, .02, lambda u, t: (u, 1 - t * .5), 'paper'); ribbon(path[half_:], 1.22, 'contract', X, .02, lambda u, t: (u, .5 - .5 * t), 'paper')
    c = V((s * 1.70, -3.80, .42)); rod(c - X * .66, c + X * .66, .27, 'paper', 18); [curl(c + X * .67 * k, 1, .24, 'cream', .02, 2.2, 1, 4, 14) for k in ()]
    for k in (-1, 1): rod(c + X * .66 * k, c + X * .78 * k, .10, 'wood', 9)
sticker(V((1.72, -1.52, 2.68)), V((0, 0, 1)), .5, .5, 'sale')
done('L1_Contracts', 'CL_Ground')
start(); p = V((2.86, -3.30, 1.76)); lathe(p, Z, [(0, .22), (.05, .24), (.16, .20), (.22, .13)], 'gold', 14); d = V((.10, .02, 1)).normalized()
lathe(p + d * .12, d, [(0, .02), (.34, .10), (.36, .13)], 'gold', 12); lathe(p + d * .48, d, [(0, .15), (.05, .18), (1.15, .19), (1.17, .215), (1.28, .215), (1.30, .19), (2.2, .165), (2.3, .06)], 'black', 14, True, lambda i, j: 'gold' if j in (2, 3, 4) else 'navy')
beam(p + d * 1.8 - Y * .22, p + d * 2.65 - Y * .20, (.07, .05), 'gold', .01)
pipe(smooth_line([p + d * 2.76, V((3.2, -3.55, 4.0)), V((3.45, -3.40, 3.1)), V((3.62, -3.05, 3.6)), V((3.62, -2.6, 4.05))], 6), .035, 'gold', 5)
done('L1_Pen', 'CL_Ground')


# ───────── 2 Credit: a cash machine in one column, with a hungry slot ─────────
def machine(c, color):
    'c: the middle of its foot'
    box(c + V((0, 0, 1.18)), (1.42, 1.26, 2.30), color, .10); box(c + V((0, 0, .10)), (1.50, 1.34, .20), 'iron', .03); box(c + V((0, -.02, 2.36)), (1.52, 1.40, .16), 'gold', .04)
    y = -.645; slab(c + V((0, y + .02, 1.86)), X, V((0, .16, 1)).normalized(), V((0, -1, .16)).normalized(), rect(1.14, .82, .08, 2), .10, 'navy', .02); sticker(c + V((0, y - .045, 1.86)), V((0, -1, .16)), 1.04, .74, 'atm')
    sticker(c + V((.34, y - .01, 1.20)), F, .44, .44, 'keys'); box(c + V((-.28, y, 1.22)), (.56, .10, .10), 'dark', .02); sticker(c + V((-.28, y - .01, 1.08)), F, .5, .16, 'coupon')
    m = c + V((0, y, .66)); slab(m, X, Z, F, rect(1.20, .56, .24, 4), .14, 'iron', .03); slab(m - Y * .035, X, Z, F, rect(1.06, .42, .18, 4), .12, 'mouth', .01)     # the slot is a mouth
    for i in range(6): x = (i - 2.5) * .165; slab(m + V((x, -.09, .20)), X, Z, F, [(-.075, .02), (0, -.17), (.075, .02)], .06, 'ivory', .01); slab(m + V((x + .02, -.09, -.20)), X, Z, F, [(-.075, -.02), (.075, -.02), (0, .13)], .06, 'ivory', .01)
    slab(m + V((.10, -.22, -.12)), X, V((0, -1, -.25)).normalized(), V((0, -.25, 1)).normalized(), rect(.40, .46, .18, 4), .07, 'gum', .02); star(m + V((.12, -.34, .02)), .20, 'xp', (X, Z, V((0, -1, 0))))
    for s in (-1, 1): ball(c + V((s * .28, -.42, 2.56)), .17, 'ivory', 12, 7); lathe(c + V((s * .28, -.42, 2.56)) + F * .14, F, [(0, .09), (.03, .07), (.035, .01)], 'rub', 10, False); beam(c + V((s * .08, -.58, 2.66)), c + V((s * .46, -.56, 2.80)), (.08, .08), 'iron', .02)


start(); machine(V((-3.2, -2.50, 1.75)), 'orange'); done('L2_CashMachine', 'CL_Ground')

# ───────── 3 The loan shark: he moves in. The bank grows a floor of black marble, with a window that wasn't there ─────────
RAISE = 3.25; ROOF3 = ROOF + RAISE; SILL = 4.62
start(); bank('black', 'gold', FLOOR, SILL - .1); counter(); back_door()
box(V((0, 1.55, (SILL + ROOF3) / 2)), (4.9, 3.1, ROOF3 - SILL + .1), 'black', .05)                            # behind the window
for s in (-1, 1): box(V((s * 2.22, -.45, (SILL + ROOF3) / 2)), (.46, 1.1, ROOF3 - SILL + .1), 'black', .04); box(V((s * 2.05, -1.03, (SILL + ROOF3) / 2)), (.22, .12, ROOF3 - SILL - .2), 'gold', .03)
box(V((0, -.45, ROOF3 - .22)), (4.9, 1.1, .5), 'black', .04); box(V((0, -1.03, ROOF3 - .42)), (4.3, .12, .20), 'gold', .03); box(V((0, .02, (SILL + ROOF3) / 2)), (4.0, .06, ROOF3 - SILL), 'glow')
box(V((0, -1.20, SILL)), (4.75, 1.05, .22), 'black', .05); box(V((0, -1.74, SILL)), (4.80, .08, .26), 'gold', .02)
for s in (-1, 1):                                                               # red curtains
    for k in range(3): pipe(smooth_line([V((s * (1.86 - .20 * k), -.86 - .05 * (k % 2), ROOF3 - .45)), V((s * (1.80 - .26 * k), -.86, 6.6)), V((s * 1.86, -.88, 5.7)), V((s * (1.84 - .06 * k), -.86, SILL + .12))]), [.13, .14, .15, .15, .14, .12, .10, .08, .07, .08, .10, .12, .13], 'carpet', 7)
    ring(V((s * 1.86, -.88, 5.7)), Z, .13, .04, 'gold', 12, 5)
for x in (-1.3, 1.3): sticker(V((x, -1.045, 3.42)), F, 1.1, 1.1, 'bill')
sign(V((0, -1.10, 3.45)), F, 1.4, .72, 'please', .10, 'gold')
done('L3_Bank', 'CL_Ground')
start(); [column(s * COL.x, 1.74, ROOF3, 'black', 'gold') for s in (-1, 1)]; done('L3_Columns', 'CL_Ground')
start(); beam_(ROOF3 + .24, 'black', 'gold'); lathe(V((0, -.6, ROOF3 + .55)), Z, [(0, 2.3), (.18, 2.1), (.28, 1.6), (.42, 1.5)], 'gold', 30); done('L3_Beam', 'CL_Ground')
start(); c = V((-5.55, -2.75, 6.05)); d = V((-.22, -1, 0)).normalized(); u = Z.cross(d).normalized()
slab(c, u, Z, d, rect(4.1, 2.15, .30, 3), .34, 'iron', .06); sticker(c + d * .185, d, 3.95, 2.0, 'easy')
for z in (-.6, .6): rod(V((-3.35, -2.45, 6.05 + z)), c + V((.9, .2, z)), .10, 'gold', 8)
for i in range(30):                                                             # bulbs around the edge
    t = i / 30 * 12.1; x, z = (t - 1.98, 1.03) if t < 3.96 else (1.98, 1.03 - (t - 3.96)) if t < 6.05 else (1.98 - (t - 6.05), -1.03) if t < 10.0 else (-1.98, -1.03 + t - 10.0); ball(c + d * .19 + u * x + Z * z, .085, 'glow', 6, 4)
done('L3_Neon', 'CL_Ground')
WINDOW = move((0, -.55, SILL - .48 - 1.55 * 1.18)) @ scale(1.18)                  # his feet, far below the sill
SPOTS = {'window': dict(lean=22, head=(2, 10, 5), jaw=8, lids=30, hands={-1: (V((-1.22, -1.0, 2.38)), V((-1, .2, .5)), V((.5, -1, -.12)), V((0, 0, -1))), 1: (V((1.35, -1.25, 2.95)), V((1, .5, -.2)), V((.1, -.35, -1)), V((-1, 0, 0)))}, swing=0)}
shark('L3', 'CL_Ground', WINDOW, shark_pose(**SPOTS['window']), False)

# ───────── 4 Better credit: a second machine, a red carpet and a velvet rope ─────────
start(); machine(V((3.2, -2.50, 1.75)), 'teal'); done('L4_CashMachine', 'CL_Ground')
start(); path = [V((0, -1.70, TOP + .03))]
for i in range(4, -1, -1): y, z = STEP[i]; path += [V((0, y - .05, z + .035)), V((0, y - .07, z - .20 if i else .30))]
path += [V((0, -3.80, .15)), V((0, -3.97, .14))]; ribbon(path, 1.55, 'carpet', X, .03)
POSTS = {s: [V((s * .92, -3.20, STEP[1][1])), V((s * .92, -2.52, STEP[3][1])), V((s * .92, -1.90, TOP))] for s in (-1, 1)}
for s in (-1, 1):
    for p in POSTS[s]: lathe(p, Z, [(0, .17), (.05, .17), (.09, .06), (.98, .05), (1.0, .10), (1.08, .10), (1.14, .03)], 'gold', 12)
    for a, b in zip(POSTS[s], POSTS[s][1:]): a, b = a + Z * .98, b + Z * .98; pipe([a.lerp(b, t / 8) - Z * .30 * (1 - (t / 4 - 1) ** 2) for t in range(9)], .065, 'carpet', 7)
done('L4_Carpet', 'CL_Ground')

# ───────── 5 Repo men: two pilot fish in overalls with a hand truck full of boards and pots ─────────


def pilot_fish(wave_):
    'a striped fish, 2.3 m tall, who stands on his tail fin in overalls'
    loft([(V((0, .02, .12)), .20, .16), (V((0, .02, .40)), .34, .30), (V((0, 0, .85)), .48, .44), (V((0, -.02, 1.30)), .52, .48), (V((0, -.03, 1.70)), .46, .46), (V((0, -.05, 2.02)), .30, .34), (V((0, -.05, 2.18)), .12, .14)], 'fishstripe', 18, lambda i, j: 'denim' if j < 3 else 'fishstripe' if j < 4 else 'steel')
    slab(V((0, -.485, 1.36)), X, Z, F, rect(.62, .42, .06, 2), .08, 'denim', .02); sticker(V((0, -.535, 1.36)), F, .52, .26, 'repo')
    for s in (-1, 1):
        pipe([V((s * .26, -.50, 1.52)), V((s * .36, -.30, 1.86)), V((s * .36, .25, 1.80)), V((s * .28, .44, 1.40))], .05, 'denim', 6); slab(V((s * .22, -.10, .10)), X, F, Z, [(-.16, -.14), (.16, -.14), (.24, .34), (-.10, .34)][::s and 1], .16, 'black', .04)
        ball(V((s * .24, -.36, 1.86)), .17, 'ivory', 12, 7); lathe(V((s * .24, -.36, 1.86)) + F * .145, F, [(0, .08), (.025, .06), (.03, .01)], 'rub', 10, False)
    pipe([V((x * .20, -.545 + .05 * x * x, 1.70 - .06 * (1 - x * x))) for x in (-1, -.5, 0, .5, 1)], .035, 'gum', 6)                      # a small worried mouth
    lathe(V((0, .0, 2.02)), Z, [(0, .36), (.10, .37), (.24, .30), (.30, .05)], 'orange', 16); slab(V((0, -.34, 2.06)), X, F, Z, [(-.30, -.08), (.30, -.08), (.20, .24), (-.20, .24)], .05, 'navy', .015)
    slab(V((0, .50, 1.35)), Y, Z, X, [(-.10, -.45), (.32, -.10), (.18, .35), (-.10, .45)], .09, 'navy', .03)
    for s, (e, h) in wave_.items(): pipe([V((s * .46, -.04, 1.42)), V(e), V(h)], [.12, .11, .09], 'steel', 7); ball(V(h), (.13, .16, .13), 'orange', 8, 5)


start(); f = here(); pilot_fish({1: ((.78, -.42, 1.30), (.52, -.86, 1.42)), -1: ((-.76, -.42, 1.22), (-.40, -.86, 1.42))}); SPOT1, SPOT2 = V((2.42, -3.12, STEP[2][1] - .02)), V((-1.72, -3.22, STEP[1][1])); moved(f, move(SPOT1) @ turn(-62, 'Z') @ scale(.86)); done('L5_Fish_1', 'CL_Ground', SPOT1)
start(); f = here(); pilot_fish({1: ((.80, -.20, 1.75), (.92, -.30, 2.30)), -1: ((-.78, -.30, 1.15), (-.62, -.62, .90))}); box(V((.95, -.36, 2.52)), (.50, .05, .62), 'wood', .02); sticker(V((.95, -.392, 2.52)), F, .42, .54, 'contract'); moved(f, move(SPOT2) @ turn(-14, 'Z') @ scale(.86)); done('L5_Fish_2', 'CL_Ground', SPOT2)
start(); f = here()                                                             # the hand truck. Pivot at its wheels
for s in (-1, 1): pipe(smooth_line([V((s * .42, 0, .15)), V((s * .42, 0, 2.2)), V((s * .42, .12, 2.6)), V((s * .30, .38, 2.75))]), .05, 'red', 7); rod(V((s * .55, .20, .26)), V((s * .72, .20, .26)), .27, 'rub', 16, .04); rod(V((s * .53, .20, .26)), V((s * .74, .20, .26)), .10, 'gold', 8)
for z in (.5, 1.1, 1.7, 2.2): rod(V((-.42, 0, z)), V((.42, 0, z)), .035, 'red', 6)
box(V((0, -.38, .10)), (1.0, .80, .07), 'iron', .02); box(V((0, -.36, .42)), (.92, .62, .56), 'carpet', .04); rod(V((-.5, .20, .26)), V((.5, .20, .26)), .04, 'steel', 6)
for k, (x, tl, lean) in enumerate(((-.30, 'boardA', -5), (0, 'boardB', 2), (.30, 'satin', 7))):
    g_ = here(); slab(V((0, -.16 - .10 * k, 2.35)), X, Z, F, [(.26 * sin(a) * (1 - .22 * cos(a)), 1.62 * cos(a)) for a in [-tau * i / 20 for i in range(20)]], .09, 'navy' if 0 else tl, .025, True, side='cream'); moved(g_, move((x, 0, .7)) @ turn(lean, 'Y') @ move((0, 0, -.7)))
for x, y, z, r_ in ((-.22, -.42, .72, .22), (.26, -.40, .72, .20), (.02, -.42, .98, .19)): lathe(V((x, y, z)), Z, [(0, r_ * .8), (.03, r_), (.24, r_), (.27, r_ * 1.1), (.28, r_ * .9)], 'steel', 14); [ball(V((x + s * r_ * 1.15, y, z + .18)), .05, 'rub', 6, 4) for s in (-1, 1)]
SPOT3 = V((1.50, -2.98, STEP[2][1] - .02)); moved(f, move(SPOT3) @ turn(30, 'Z') @ turn(-14, 'X') @ scale(.86)); done('L5_HandTruck', 'CL_Ground', SPOT3)

# ───────── 6 Hostile Takeover: a black skyscraper in the shape of a shark fin. He sits in the top office, she is the reception ─────────
LEAD = [(1.6, 3.35), (5, 3.45), (9, 3.15), (13, 2.4), (17, 1.25), (20, .0), (22.5, -1.6), (24.2, -3.3), (24.9, -4.3)]
TRAIL = [(1.6, -3.35), (5, -3.05), (9, -2.75), (13, -2.65), (17, -2.75), (20, -3.05), (22.5, -3.75), (24.2, -4.45), (24.9, -4.75)]


def between(table, z):
    for (a, x), (b, y) in zip(table, table[1:]):
        if z <= b: k = (z - a) / (b - a); return x + (y - x) * k
    return table[-1][1]


def slice_(z, n=32):
    'one floor, seen from above: pointed at the front edge of the fin, thin at the back'
    a, b = between(TRAIL, z), between(LEAD, z); deep = 1.35 * (1 - ((z - 1.6) / 23.6) ** 2.2 * .86); y = 2.35 - .2 * (z / 25); out = []
    for i in range(361): t = tau * i / 360; c, s = cos(t), sin(t); out.append(V(((a + b) / 2 + (b - a) / 2 * copysign(abs(c) ** .75, c), y + deep * copysign(abs(s) ** .62, s), z)))
    way = [0]
    for p, q in zip(out, out[1:]): way.append(way[-1] + (q - p).length)
    even = []; k = 0                                                            # the same width for every window
    for i in range(n):
        while way[k + 1] < way[-1] * i / n: k += 1
        even.append(out[k].lerp(out[k + 1], (way[-1] * i / n - way[k]) / max(1e-9, way[k + 1] - way[k])))
    return even


start(); r = random.Random(6); floors = [1.6 + .745 * i for i in range(32)]; rows = [slice_(min(24.9, z)) for z in floors]; b0 = here(); G.vs.extend(sum(rows, []))
for j in range(31):
    for i in range(32):
        a, b_ = b0 + j * 32, b0 + j * 32 + 32; q = (i + 1) % 32
        if j % 8 == 7 or j > 28: face([a + i, a + q, b_ + q, b_ + i], 'black' if j > 28 else 'gold', [(i % 8 / 8, 0), (i % 8 / 8 + .125, 0), (i % 8 / 8 + .125, .2), (i % 8 / 8, .2)]); continue
        c, w = r.randrange(8), r.randrange(32); e = .012; face([a + i, a + q, b_ + q, b_ + i], 'windows', [(c / 8 + e, w / 32 + e / 2), ((c + 1) / 8 - e, w / 32 + e / 2), ((c + 1) / 8 - e, (w + 1) / 32 - e / 2), (c / 8 + e, (w + 1) / 32 - e / 2)])
face([b0 + 31 * 32 + i for i in range(32)], 'gold')
pipe([V((between(LEAD, z) + .02, 2.35 - .2 * z / 25, z)) for z in [1.7 + 23.1 * i / 16 for i in range(17)]], [.16 - .11 * i / 16 for i in range(17)], 'gold', 6)
sign(V((.15, .62, 12.0)), F, 5.6, 1.40, 'takeover', .20, 'gold')
for s in (-1, 1): rod(V((.15 + s * 2.0, .7, 12.0)), V((.15 + s * 1.6, 1.6, 12.0)), .10, 'gold', 8)
# the office
OX, OY, OZ = -.45, -.95, 14.6
box(V((OX, OY, OZ - .15)), (5.2, 4.2, .30), 'black', .06); box(V((OX, OY, OZ - .32)), (5.3, 4.3, .10), 'gold', .03); box(V((OX, OY, OZ + 4.55)), (5.2, 4.2, .26), 'black', .06); box(V((OX, OY, OZ + 4.72)), (5.3, 4.3, .10), 'gold', .03)
box(V((OX, OY + 1.95, OZ + 2.2)), (4.9, .22, 4.4), 'wood', .03); box(V((OX, OY - .05, OZ + .02)), (4.3, 3.4, .05), 'carpet', .01)
for sx in (-1, 1): [rod(V((OX + sx * 2.42, OY + sy * 1.95, OZ)), V((OX + sx * 2.42, OY + sy * 1.95, OZ + 4.45)), .12, 'gold', 8) for sy in (-1, 1)]
for z in (.45, .9): [rod(V((OX - 2.42, OY - 1.95, OZ + z)), V((OX + 2.42, OY - 1.95, OZ + z)), .035, 'gold', 5)]
sign(V((OX - 1.35, OY + 1.80, OZ + 3.3)), F, 1.5, 1.1, 'please', .08, 'gold'); sticker(V((OX + 1.45, OY + 1.83, OZ + 3.3)), F, 1.0, 1.0, 'clock', True)
ball(V((OX, OY - .2, OZ + 4.32)), .30, 'glow', 12, 6)
done('L6_Tower', 'CL_Ground')
start(); D = V((OX - .25, OY - .75, OZ + .04))                                  # the desk and the chair
box(D + V((0, 0, .92)), (2.7, 1.0, .12), 'wood', .03); [box(D + V((s * 1.05, 0, .43)), (.46, .86, .86), 'wood', .03) for s in (-1, 1)]; box(D + V((0, .30, .55)), (1.7, .08, .6), 'wood', .02)
for i in range(4): lathe(D + V((1.0, -.05, .99 + .06 * i)), Z, [(0, .17), (.05, .17)], 'gold', 10)
box(D + V((-1.0, -.1, 1.02)), (.44, .34, .08), 'red', .02); pipe([D + V((-1.2, -.1, 1.12)), D + V((-1.1, -.1, 1.18)), D + V((-.9, -.1, 1.18)), D + V((-.8, -.1, 1.12))], .055, 'red', 6)
C_ = D + V((0, 1.30, 0)); box(C_ + V((0, 0, .72)), (1.5, 1.1, .24), 'red', .06); slab(C_ + V((0, .62, 1.75)), X, V((0, .18, 1)).normalized(), V((0, -1, .18)).normalized(), rect(1.7, 2.3, .4, 3), .26, 'red', .06); rod(C_ + Z * .05, C_ + Z * .65, .12, 'gold', 9)
for k in range(5): a = tau * k / 5; beam(C_ + Z * .12, C_ + polar(a) * .62 + Z * .08, (.10, .08), 'gold')
done('L6_Desk', 'CL_Ground')
start(); box(V((0, -.95, 2.75)), (5.2, 2.3, 2.26), 'navy', .10); box(V((0, -.95, 3.95)), (5.5, 2.6, .20), 'gold', .05); box(V((0, -.95, 1.74)), (5.4, 2.45, .22), 'black', .04); sign(V((-.42, -2.16, 3.30)), F, 3.7, .92, 'reception', .12, 'gold')
lathe(V((0, -1.45, 4.03)), Z, [(0, .80), (.10, .78), (.40, .55), (.75, .95), (.90, .9)], 'gold', 26); lathe(V((2.15, -1.75, 4.05)), Z, [(0, .30), (.06, .30), (.16, .25), (.27, .10), (.30, .04)], 'gold', 14); ball(V((2.15, -1.75, 4.38)), .06, 'gold', 6, 4)
done('L6_Reception', 'CL_Ground')
SEAT = move(C_ + V((0, -.05, .84 - 1.12 * .92))) @ scale(.92)
SPOTS['office'] = dict(lean=-16, head=(10, 0, 0), jaw=7, lids=30, hands={-1: (V((-.62, .62, 4.35)), V((-1, .1, .2)), V((.8, .2, .3)), V((0, -1, 0))), 1: (V((1.35, -.25, 2.05)), V((1, .6, -.2)), V((.2, -.6, -1)), V((-1, 0, 0)))},
                       feet={s: (V((s * .20 + .05, -1.72 - .10 * s, 1.52 + .14 * s)), V((0, -.2, 1))) for s in (-1, 1)}, hip=(0, .1, -.05))
shark('L6', 'CL_Ground', SEAT, shark_pose(**SPOTS['office']))
