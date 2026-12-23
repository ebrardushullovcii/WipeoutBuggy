"""Rush hour: his back, his fins and the bucket. Runs inside build.py after norbert.py."""
exec(compile(open(HERE + '/bus.py', encoding='utf8').read(), 'bus.py', 'exec'))

# ---------------------------------------------------------------- 1 Heavy signs: thick iron, and one hangs on a chain
IRON = {cream: iron_, navy: iron_, orange: iron_}
for k, (z, turn, end, tip, h, m, w, lean) in enumerate(ARROWS, 1):
    o_ = (0, 0, z)
    if k != 5:
        arrow(o_, 0, .78 - .035 * k, .48 - .025 * k, end, tip, h, .32 - .012 * k, iron_, w, rust, lean, iron=True)
        for s in (1, -1): bolt(V((-.32, s * (.17 - .006 * k), z)), Y * s, .11, steel)
        r = tusk_r(z); lat((0, 0, z), Z, [(-h * .42, r + .02), (-h * .42, r + .13), (h * .42, r + .13), (h * .42, r + .02)], iron_, 12, False)
    else:                                                                            # one screw gave up
        r = tusk_r(z)
        lat((0, 0, z), Z, [(-.12, r), (-.12, r + .12), (.12, r + .12), (.12, r)], iron_, 12, False)
        swing_at = V((.42, 0, z))
    o = done('R1_Arrow_%d' % k, o_, 'NB_Tusk')
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Quaternion(Z, radians(turn))
a = swing_at                                                                         # built along +X like every arrow, it hangs on the clamp of no. 5
for j in range(4): ring(a + V((.12 + .17 * j, 0, -.10 - .10 * j)), Y if j % 2 else V((.5, 0, 1)), .10, .032, steel, 9, 5)
i = len(G.vs)
z, turn, end, tip, h, m, w, lean = ARROWS[4]
arrow((0, 0, 0), 0, .30, .10, 2.75, 3.35, h, .26, iron_, w, rust, 0, iron=True)
M = Matrix.Translation(a + V((.98, 0, -.52))) @ Matrix.Rotation(radians(32), 4, 'Y')
G.vs[i:] = [M @ p for p in G.vs[i:]]
done('R1_Swing', a, 'R1_Arrow_5')
for s in (1, -1):                                                                    # iron for the big one too
    for y in (-.60, .60): beam(BIG + V((-.95, s * .13, y)), BIG + V((4.72, s * .13, y)), (.10, .16), iron_, .01)
    for x in (-.75, .42, 1.9, 3.35, 4.6):
        for y in (-.60, .60): bolt(BIG + V((x, s * .19, y)), Y * s, .10, steel)
done('R1_Rim', BIG, 'NB_Big')
for k in range(8):                                                                   # and weights for the merry-go-round
    a = 45 * k
    p = V((5.2 * sin(radians(a)), -5.2 * cos(radians(a)), 12.95))
    for j in range(5): ring(p - Z * (.10 + .15 * j), X if j % 2 else Y, .085, .028, steel, 8, 4)
    lat(p - Z * 1.36, Z, [(0, .24), (.06, .30), (.40, .24), (.50, .12), (.58, .10)], iron_, 14)
done('R1_Weights', (0, 0, 13.05), 'S3_Carousel') if 'S3_Carousel' in P else done('R1_Weights', (0, 0, 13.05), 'NB_Tusk')

# ---------------------------------------------------------------- 2 Wet paint


def paint_bucket(k=1.):
    """Hangs from its handle at the origin."""
    c = V((0, 0, -1.28 * k))
    lat(c, Z, [(0, .36 * k), (.03 * k, .40 * k), (.78 * k, .46 * k), (.80 * k, .50 * k), (.86 * k, .50 * k), (.86 * k, .42 * k), (.74 * k, .41 * k), (.74 * k, .02)], steel, 20, True, lambda i, j: paint if j >= 5 else steel if j != 1 else green)
    for t, L in ((.3, .42), (1.0, .28), (1.5, .55), (2.6, .34), (4.1, .50), (4.8, .30), (5.5, .44)): q = polar(t) * .475 * k; rod(c + q + Z * .84 * k, c + q * .96 + Z * (.84 - L) * k, .055 * k, paint, 6); ball(c + q * .97 + Z * (.84 - L) * k, .07 * k, paint, 6, 4)
    pipe([(.47 * k * cos(t), 0, (-.44 + .44 * sin(t)) * k) for t in [pi * j / 10 for j in range(11)]], .03 * k, rub, 5)


for s, n, at in ((-1, 'R', V((-3.72, -1.02, 6.30))), (1, 'L', V((3.10, -1.08, 4.60)))):
    i = len(G.vs); paint_bucket(1.12); M = Matrix.Translation(at)
    G.vs[i:] = [M @ p for p in G.vs[i:]]
    done('R2_Bucket_' + n, at, 'NB_Fin_' + n)
if 'S4_Fin_L' in P: moved(Matrix.Translation((3.75, -1.18, 5.72)), paint_bucket, 1.12); done('R2_Bucket_L2', (3.75, -1.18, 5.72), 'S4_Fin_L')
a, b = V((-2.35, 2.45, 4.0)), V((2.62, 2.35, 7.55))                                  # five metres of roller across his back
d = (b - a).normalized()
rod(a, b, .085, wood, 9); rod(a, a + d * .8, .12, orange, 10, .03)
sd = d.cross(Y).normalized()
pipe([b, b + d * .25, b + d * .35 + sd * .95, b + d * .55 + sd * .95], .05, steel, 6)
c = b + d * .62
rod(c - sd * .92, c + sd * .92, .30, paint, 18, .05); rod(c - sd * .97, c - sd * .90, .20, steel, 10)
for z, a_ in ((5.35, pi - .55), (6.1, pi + .45)): ring(girth(z, a_, .30), d, .16, .05, orange, 10, 5)
done('R2_Roller', (a + b) / 2, 'NB_Body')
q = random.Random(9)                                                                 # the line knows where it's going. He told it
mid = [(.30 * sin(t * 4.2) * (t > .2), -2.5 - 5.0 * t) for t in [i / 18 for i in range(19)]]
rows = [[V((x + s * (.40 + .035 * q.uniform(-1, 1)), y, .150 if y > -3.38 else .035)) for s in (-1, 1)] for x, y in mid]
grid(rows[::-1], paint, lambda j, i: (i, tw(j / 3)), False)
for x, y, r in ((-.72, -3.1, .30), (.85, -4.2, .24), (-.9, -5.4, .18), (.62, -6.6, .26), (.25, -7.7, .32)):
    i = len(G.vs); m = 14; z = .152 if y > -3.3 else .037
    G.vs.extend([V((x + r * (1 + .18 * sin(3 * t + x)) * cos(t), y + r * (1 + .18 * sin(3 * t + x)) * sin(t), z)) for t in [tau * j / m for j in range(m)]]); face(list(range(i, i + m)), paint, None, False)
done('R2_Line', O, 'NB_Base')

# ---------------------------------------------------------------- 3 The Number 9: his back is a bus stop


def shelter(z, name, top):
    """A glass shelter behind him, 7.4 m wide."""
    w, y0, y1, h = 3.7, 2.35, 4.35, 3.0
    box((0, (y0 + y1) / 2, z), (2 * w, y1 - y0, .20), steel, .04); box((0, y0 - .02, z), (2 * w + .06, .10, .28), green, .02)
    for x in (-w + .1, -1.25, 1.25, w - .1): beam((x, y1 - .08, z), (x, y1 - .08, z + h), .14, green, .02)
    for x in (-w + .1, w - .1): beam((x, y0 + .08, z), (x, y0 + .08, z + h), .14, green, .02)
    i = len(G.vs)
    for a, b in (((-w + .1, y1 - .08), (w - .1, y1 - .08)), ((-w + .1, y0 + .1), (-w + .1, y1 - .1)), ((w - .1, y1 - .1), (w - .1, y0 + .1))):
        i = len(G.vs); G.vs.extend([V((*a, z + .35)), V((*b, z + .35)), V((*b, z + h - .1)), V((*a, z + h - .1))]); face([i, i + 1, i + 2, i + 3], GLASS, None, False)
    box((0, y1 - .55, z + .72), (6.6, .52, .10), wood, .02)
    for x in (-2.9, 2.9, 0): beam((x, y1 - .55, z + .1), (x, y1 - .55, z + .70), .12, navy, .01)
    for s in (1, -1):                                                                # they've been waiting for a while
        m = {(1, 0): fishorange, (-1, 0): fishteal, (1, 1): fishyellow, (-1, 1): fishorange}[s, int(top)]
        moved(place(s * 3.0, y1 - .95, z + 1.42, s * 10, 1.35), fish, m, True)
    if not top:
        rows = [[V((w * 1.05 * (2 * i / 10 - 1), y0 - .22 + (y1 - y0 + .35) * j, z + h + .10 + .34 * sin(pi * i / 10))) for i in range(11)] for j in (0, 1)]
        grid(rows, green, lambda j, i: (i / 10, j)); grid([[p - Z * .12 for p in r[::-1]] for r in rows], cream, lambda j, i: (i / 10, j))
        for r in rows: pipe([p - Z * .06 for p in r], .10, white, 6)
    if name.startswith('R3'):
        for s in (1, -1):                                                            # straps, so that it stays on
            pipe(catmull([V((s * 1.5, 2.45, 5.75))] + [girth(z_, s * a, .16) for z_, a in ((6.35, 2.3), (6.45, 1.8), (6.25, 1.3), (5.6, .86), (4.8, .74), (4.1, .86), (3.75, 1.25), (3.6, 1.9), (3.6, 2.5))] + [V((s * 1.4, 2.4, 3.4))], 3), .20, navy, 7, flat=.42, up=X * s)


Z3 = 3.0
shelter(Z3, 'R3', False)
c = V((-3.05, 2.18, Z3 + 1.62))                                                      # the timetable
box(c, (1.62, .10, 1.72), navy, .02); picture(c + F * .056, X, Z, 1.54, 1.62, SIGN['timetable'])
c = V((3.62, 2.12, Z3 + 3.75)); rod((3.62, 2.3, Z3 + 2.9), c + V((0, .1, .8)), .07, steel, 8); box(c, (1.35, .10, 1.35), white, .02, radius=.12); picture(c + F * .056, X, Z, 1.28, 1.28, nine); picture(c + Y * .056, -X, Z, 1.28, 1.28, nine)
done('R3_Shelter', (0, 2.3, 4.6), 'NB_Body')
tilt_ = Matrix.Translation((0, -.05, 8.70)) @ Matrix.Rotation(radians(5), 4, 'Y') @ Matrix.Rotation(radians(4), 4, 'X') @ Matrix.Diagonal((1, 1, .84, 1))     # the conductor's cap
i = len(G.vs)
lat(O, Z, [(-.04, 1.02), (.02, 1.06), (.22, 1.05), (.24, 1.09), (.38, 1.24), (.50, 1.20), (.58, .85), (.60, .42)], navy, 28, False, lambda i, j: gold if j == 1 else navy)
rows = [[V((r * sin(a), -r * cos(a) * 1.0, z - .10 * abs(sin(a)) ** 2)) for a in [radians(-56 + 112 * k / 14) for k in range(15)]] for r, z in ((1.0, .06), (1.40, -.02), (1.62, -.14), (1.60, -.19), (1.36, -.08), (1.0, 0))]
grid([r[::-1] for r in rows], rub, lambda j, i: (i / 14, j / 5))
disc((0, -1.235, .30), X, Z, .20, nine, 18)
G.vs[i:] = [tilt_ @ p for p in G.vs[i:]]
done('R3_Cap', (0, -.05, 8.84), 'NB_Head')

# ---------------------------------------------------------------- 4 Request stop: a button as big as a car
base = V((3.72, 1.95, 0)); hub = V((5.45, .35, 7.15))
d = V((.16, -1, .10)).normalized()
r_ = Z.cross(d).normalized(); u_ = d.cross(r_)
lat(base, Z, [(0, .46), (.20, .44), (.26, .24)], concrete, 14)
pipe(catmull([base + Z * .2, base + V((.05, 0, 2.4)), base + V((.45, -.1, 4.4)), hub - d * .75], 5), .19, yellow, 10)
for t in (1.0, 1.6): ring(base + Z * t, Z, .19, .05, rub, 12, 5)
box(hub - d * .30, (3.5, 3.5, .62), yellow, .10, (r_, u_, d), radius=.55)
box(hub + d * .02, (3.2, 3.2, .10), white, .02, (r_, u_, d), radius=.48)
for x in (-1.36, 1.36):
    for y in (-1.36, 1.36): bolt(hub + r_ * x + u_ * y + d * .08, d, .11, steel)
done('R4_Post', hub, 'NB_Base')
lat(hub + d * .06, d, [(0, 1.42), (.16, 1.42), (.20, 1.30)], steel, 32, False)
lat(hub + d * .10, d, [(0, 1.24), (.42, 1.22), (.52, 1.12), (.54, .98)], redlight, 32, False)
disc(hub + d * .642, r_, u_, .985, stopword, 32)
d_press = d
done('R4_Button', hub + d * .1, 'R4_Post')

# ---------------------------------------------------------------- 5 Double-decker: one more on top, and a spiral staircase
Z5 = 6.05
shelter(Z5 - .0, 'R5', True)
rows = [[V((3.86 * (2 * i / 10 - 1), 2.1 + 2.4 * j, Z5 + 2.90 + .16 * sin(pi * i / 10))) for i in range(11)] for j in (0, 1)]
grid(rows, orange, lambda j, i: (i / 10, j)); grid([[p - Z * .12 for p in r[::-1]] for r in rows], cream, lambda j, i: (i / 10, j))
for r in rows: pipe([p - Z * .06 for p in r], .09, white, 6)
c = V((3.05, 2.18, Z5 + 1.55)); box(c, (1.5, .10, 1.5), white, .02); picture(c + F * .056, X, Z, 1.42, 1.42, nine)
C5 = V((-4.75, 3.25, Z3)); n = 15
rod(C5 - Z * .3, C5 + Z * 4.1, .12, navy, 10); ball(C5 + Z * 4.2, .20, gold, 10, 6)
rail_ = []
for k in range(n):
    a = radians(20 + 400 * k / n); u = polar(a); z = .12 + 3.0 * k / (n - 1)
    slab(C5 + u * .55 + Z * z, u, Z.cross(u), Z, [(-.45, -.10), (.45, -.24), (.45, .24), (-.45, .10)], .07, orange if k % 2 else cream)
    rail_.append(C5 + u * .98 + Z * (z + .85)); rod(C5 + u * .95 + Z * z, rail_[-1], .025, steel, 4)
pipe(catmull(rail_, 2), .05, white, 6)
box((-4.05, 3.25, Z3), (.9, 1.3, .14), steel, .02); box((-4.05, 3.25, Z5), (.9, 1.3, .14), steel, .02)
done('R5_Deck', (0, 2.3, 6.0), 'R3_Shelter')

# ---------------------------------------------------------------- 6 Rush Hour: he stands on a bus station, with a clock tower on his tusk
LIFT = 4.6
w, h = 3.72, 4.35
def bay_wall(side):
    """One wall with an open bay, in the plane y = -w, built for the front and turned."""
    o = 1.72
    for x0, x1, z0, z1 in ((-w, -o, 0, h), (o, w, 0, h), (-o, o, 4.05, h)): box(((x0 + x1) / 2, -w + .16, (z0 + z1) / 2), (x1 - x0, .32, z1 - z0), cream, 0)
    pipe([(-o, -w - .02, 0), (-o, -w - .02, 3.45), (-o + .6, -w - .02, 4.05), (o - .6, -w - .02, 4.05), (o, -w - .02, 3.45), (o, -w - .02, 0)], .11, green, 6)
    box((0, -w + .02, .32 + 0), (2 * w + .06, .14, .0 + .5), navy, 0) if False else None
    for s in (1, -1): box((s * (w + o) / 2, -w - .03, .45), (w - o - .12, .10, .8), hazard, .01); ball((s * (w + o) / 2, -w - .12, 3.0), (.20, .13, .20), amber, 10, 5); rod((s * (w + o) / 2, -w + .02, 3.0), (s * (w + o) / 2, -w - .10, 3.0), .25, navy, 12)


for t in (0, 90, 180, 270):
    if t != 180: moved(Matrix.Rotation(radians(t), 4, 'Z'), bay_wall, t)
box((0, w - .16, h / 2), (2 * w, .32, h), cream, .02)                                # a wall with posters at the back
for x, m in ((-2.2, SIGN['postcards']), (0, SIGN['timetable']), (2.2, SIGN['chart'])): box((x, w + .03, 2.3), (1.9, .10, 2.5), navy, .02); picture((x, w + .09, 2.3), -X, Z, 1.76, 2.3, m)
box((0, 0, .06), (7.5, 7.5, .20), T['road'], 0)
box((0, 0, 1.8), (1.3, 1.3, 3.5), dark, 0)
box((0, 0, h + .12), (8.0, 8.0, .26), green, .05, radius=.4); box((0, 0, h + .02), (8.1, 8.1, .12), white, .03, radius=.4)
for k in range(28):                                                                  # a row of bulbs under the roof
    t = k / 7; side, x = int(t), (t % 1) * 7.4 - 3.7 + .53
    ball(Matrix.Rotation(radians(90 * side), 4, 'Z') @ V((x, -4.07, h + .02)), .10, amber, 6, 4)
c = V((0, -4.12, h - .26)); box(c + Z * .42, (6.2, .20, 1.06), navy, .04, radius=.1); picture(c + Z * .42 + F * .106, X, Z, 6.0, .98, SIGN['rush'])
done('R6_Station', O, 'NB_Base')
for t in (0, 90, 270):                                                               # three halves of a bus
    moved(Matrix.Rotation(radians(t), 4, 'Z') @ Matrix.Translation((0, .62, 0)) @ Matrix.Scale(.92, 4) @ Matrix.Translation((0, 0, -.12)), bus_body, -BUS_L + 2.15, False)
    for s in (1, -1): moved(Matrix.Rotation(radians(t), 4, 'Z') @ Matrix.Translation((s * 1.18, -2.15, .70)) @ Matrix.Scale(.92, 4), bus_wheel, s)
done('R6_Buses', O, 'R6_Station')
K0, K1, kw = 11.75, 17.85, 1.72                                                      # the clock house, in his own heights
lat((0, 0, 0), Z, [(11.38, .55), (11.42, 1.0), (K0, 2.0)], gold, 4, True, phase=pi / 4)
box((0, 0, (K0 + K1) / 2), (2 * kw, 2 * kw, K1 - K0), cream, .06)
for x in (kw, -kw):
    for y in (kw, -kw): beam((x, y, K0 - .05), (x, y, K1 + .05), .34, green, .04)
box((0, 0, K0 + .12), (3.95, 3.95, .28), green, .05); box((0, 0, K1), (4.2, 4.2, .34), green, .06); box((0, 0, K1 + .22), (4.5, 4.5, .16), white, .04)
box((0, 0, K0 + 1.82), (3.62, 3.62, .16), orange, .02)
for t in range(4):
    M = Matrix.Rotation(radians(90 * t), 4, 'Z')
    f_ = M @ F; r_ = M @ X; c = V((0, 0, K1 - 2.06)) + f_ * (kw + .02)
    rod(c, c + f_ * .10, 1.70, navy, 32, .02); disc(c + f_ * .11, r_, Z, 1.60, SIGN['clock'], 36); ring(c + f_ * .10, f_, 1.64, .09, gold, 32, 6)
    e = V((0, 0, K0 + 1.0)) + f_ * (kw + .02)
    picture(e + f_ * .012, r_, Z, 3.0, 1.02, SIGN['left'], ((.09, .1), (.91, .1), (.91, .9), (.09, .9)))
lat((0, 0, 0), Z, [(K1 + .28, 3.0), (K1 + .42, 2.9), (K1 + 1.75, .55), (K1 + 1.85, .52)], green, 4, True, phase=pi / 4)
lat((0, 0, 0), Z, [(K1 + 1.80, .30), (K1 + 1.9, .42), (K1 + 2.05, .42), (K1 + 2.15, .16), (K1 + 2.4, .14), (K1 + 2.62, .02)], gold, 14)
done('R6_Clock', (0, 0, 11.4), 'NB_Tusk')
HANDS = [(20, 200), (140, 95), (265, 310), (75, 15)]                                 # hour and minute, each clock has its own opinion
for t, (hour, minute) in enumerate(HANDS):
    M = Matrix.Rotation(radians(90 * t), 4, 'Z'); f_ = M @ F; r_ = M @ X; c = V((0, 0, K1 - 2.06)) + f_ * (kw + .16)
    for ang, L, wd, nm, lay in ((hour, .82, .20, 'Hour', 0), (minute, 1.26, .14, 'Minute', .05)):
        slab(c + f_ * lay, r_, Z, f_, [(-wd * .5, -.28), (wd * .5, -.28), (wd * .62, L * .72), (0, L), (-wd * .62, L * .72)], .035, navy if nm == 'Hour' else red); rod(c + f_ * lay, c + f_ * (lay + .05), .13, gold, 12)
        a = radians(ang); R_ = Matrix.Rotation(a, 3, -f_)
        G.vs[:] = [c + R_ @ (p - c) for p in G.vs]
        done('R6_%s_%d' % (nm, t + 1), c, 'R6_Clock')
