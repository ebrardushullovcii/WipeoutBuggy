"""Scenic route: the tusk and the ground around the bucket. Runs inside build.py after norbert.py."""
around = lambda az, r, z: V((r * sin(radians(az)), -r * cos(radians(az)), z))        # az: 0 is the front, 90 his left

# ---------------------------------------------------------------- 1 Group ticket: a machine, and far too many tickets

M1 = V((-3.42, -3.40, 0))


def machine():
    box((0, 0, .10), (1.02, .96, .24), concrete, .03)
    box((0, 0, 1.28), (.92, .84, 2.2), green, .06); box((0, 0, 2.42), (1.04, .96, .20), white, .04)
    box((0, -.42, 1.80), (.74, .06, .62), navy, .02); picture((0, -.455, 1.80), X, Z, .66, .54, askme, ((.1, .1), (.9, .1), (.9, .9), (.1, .9)))
    box((0, -.43, 1.16), (.60, .10, .12), rub, 0)
    for k, m in enumerate((red, yellow, blue)): rod((-.22 + .22 * k, -.40, 1.38), (-.22 + .22 * k, -.47, 1.38), .07, m, 10)
    lat((-.42, 0, 3.12), X, [(0, .10), (0, .70), (.04, .72), (.10, .70), (.10, .62), (.74, .62), (.74, .70), (.80, .72), (.84, .70), (.84, .10)], tickets, 26, True, lambda i, j: orange if j in (1, 2, 3, 5, 6, 7) else tickets)
    for s in (1, -1): beam((s * .47, 0, 2.45), (s * .47, 0, 3.2), (.08, .30), steel, .01)
    rod((-.56, 0, 3.12), (.56, 0, 3.12), .09, steel, 10)


moved(Matrix.Translation(M1) @ Matrix.Rotation(radians(-38), 4, 'Z'), machine)
done('S1_Machine', M1, 'NB_Base')


def ribbon(points, ups, w, tile, per=1.25):
    """A paper strip with a ticket every `per` metres. ups: which way its width goes."""
    pts, up, at, run = [V(points[0])], [V(ups[0])], [0.], 0.
    for p, q, u, v in zip(points, points[1:], ups, ups[1:]):                         # an extra cut wherever a new ticket starts
        p, q, L = V(p), V(q), (V(q) - V(p)).length
        cuts = [k * per for k in range(int(run / per) + 1, int((run + L) / per) + 1) if .02 < k * per - run < L - .02]
        for d in cuts + [run + L]: f = (d - run) / L; pts.append(p.lerp(q, f)); up.append(V(u).lerp(V(v), f).normalized()); at.append(d)
        run += L
    b = len(G.vs)
    for p, u in zip(pts, up): G.vs.extend([p - u * w / 2, p + u * w / 2])
    for k in range(len(pts) - 1):
        n = int((at[k] + at[k + 1]) / 2 / per); x0, x1 = max(0, at[k] / per - n), min(1, at[k + 1] / per - n)
        q = [b + 2 * k, b + 2 * k + 2, b + 2 * k + 3, b + 2 * k + 1]
        uv = [(x0, 0), (x1, 0), (x1, 1), (x0, 1)]
        face(q, tile, uv); face(q[::-1], tile, uv[::-1])


n_ = 104                                                                             # two and a half times round, and a loose end on the ground
wind = [(-52 + 900 * i / n_) for i in range(n_ + 1)]
rad = lambda z: 2.17 + .15 * (z - .62) if z < 1.62 else 2.42
pts = [around(a, max(rad(z), 2.26) + .16 + .05 * sin(i * .7), z) for i, a in enumerate(wind) for z in [1.72 - 1.18 * i / n_ + .05 * sin(i * .33)]]
start_ = V(M1) + V((.34, .42, 1.16))
lead = catmull([start_, start_ + V((.22, .22, -.18)), pts[0] + V((-.35, -.32, .18)), pts[0]], 3)[:-1]
end_ = catmull([pts[-1], pts[-1] + V((-.2, -.5, -.25)), (1.3, -3.3, .16), (2.1, -3.45, .30), (2.75, -3.1, .16), (2.95, -2.6, .30)], 3)[1:]
ups = [Z] * (len(lead) + len(pts)) + [(Z * (1 - k / len(end_)) + V((.25, .95, .1)) * (k / len(end_))).normalized() for k in range(1, len(end_) + 1)]
ribbon(lead + pts + end_, ups, .46, tickets)
done('S1_Tickets', O, 'NB_Bucket')

# ---------------------------------------------------------------- 2 Scenic view: a coin telescope and nine views of the same car park

P2 = V((3.45, -3.42, 0))
C2 = P2 + Z * 4.35
box(P2 + Z * .12, (1.0, 1.0, .26), concrete, .04)
lat(P2, Z, [(.2, .34), (.5, .22), (3.3, .17), (3.5, .26), (3.8, .30), (4.1, .24)], navy, 14)
ring(P2 + Z * 1.9, Z, .20, .05, gold, 14, 5)
for k in range(3): box(P2 + V((-.30 + .0, .50, .38 + .42 * k)), (.62, .34 + .0, .08), wood, .02)
for s in (1, -1): beam(P2 + V((-.30 + s * .33, .50, 0)), P2 + V((-.30 + s * .33, .50, 1.35)), .07, steel, .01)
done('S2_Post', P2, 'NB_Base')
d = (around(27, 1, 0) * cos(radians(40)) + Z * sin(radians(40))).normalized()
A = C2 - d * 1.30
lat(A, d, [(0, .10), (0, .24), (.10, .27), (.34, .20), (.42, .30), (1.0, .34), (2.3, .36), (2.35, .44), (2.6, .44), (2.65, .40), (4.2, .45), (4.25, .54), (4.55, .54), (4.6, .50), (5.55, .58), (5.6, .70), (5.98, .74), (6.0, .66), (5.86, .62), (5.86, .02)], green, 22, True,
    lambda i, j: gold if j in (6, 7, 8, 11, 12, 13) else white if j in (15, 16, 17) else rub if j < 4 else lens if j >= 18 else dark if j == 17 else green if j < 8 else cream if j < 11 else green)
r_ = Z.cross(d).normalized(); u_ = d.cross(r_)
box(C2 - u_ * .42, (.5, .6, .30), steel, .03, (r_, d, u_)); box(C2 + r_ * .46 - d * .5, (.18, .5, .42), red, .03, (r_, d, u_)); box(C2 + r_ * .56 - d * .5, (.03, .22, .05), rub, 0, (r_, d, u_))      # it wants a coin
for s in (1, -1): rod(C2 - r_ * s * .30, C2 - r_ * s * .52, .15, steel, 10)
done('S2_Telescope', C2, 'S2_Post')

R2 = V((3.42, 3.40, 0))
cw, ch_ = .60, .72
for tag, rows, top in (('', 5, 4.35), ('_Low', 2, 2.07)):                             # the low one fits under the bus shelter
    lat(R2, Z, [(0, .56), (.10, .56), (.16, .30), (.22, .07), (top, .07), (top + .05, .02)], navy, 14)
    done('S2_Rack' + tag, R2, 'NB_Base')
    for k in range(4):
        a = 90 * k + 20
        out = around(a, 1, 0); right = Z.cross(out)
        for j in range(rows):
            c = R2 + out * (.40 - .02 * j) + Z * (.78 + .76 * j)
            up2 = (Z - out * .16).normalized()
            i_, j_ = (k + j) % 3, (k * 2 + j) % 3
            uv = [(i_ / 3 + .01, j_ / 3 + .01), (i_ / 3 + .32, j_ / 3 + .01), (i_ / 3 + .32, j_ / 3 + .32), (i_ / 3 + .01, j_ / 3 + .32)]
            picture(c + out * .03, right, up2, cw, ch_ * .92, SIGN['postcards'], uv); picture(c, -right, up2, cw, ch_ * .92, paper)
            pipe([c + right * cw * .52 + Z * -.12 + out * .03, c + right * cw * .5 - Z * .36 + out * .07, c - right * cw * .5 - Z * .36 + out * .07, c - right * cw * .52 - Z * .12 + out * .03], .022, steel, 4)
            rod(R2 + Z * (c.z - .3), c - Z * .3, .022, steel, 4)
    lat(R2 + Z * (top + .07), Z, [(0, .50), (.05, .56), (.12, .50), (.50, .05), (.52, .02)], orange, 12)
    ball(R2 + Z * (top + .65), .11, gold, 8, 5)
    done('S2_Cards' + tag, R2 + Z * .4, 'S2_Rack' + tag)

# ---------------------------------------------------------------- 3 Roundabout: an island, a ring of blue arrows, and his signs on a merry-go-round

lat((0, 0, 0), Z, [(.0, 3.96), (.34, 3.95), (.40, 3.88), (.40, 3.60), (.30, 3.56)], kerb, 56, False, rep=7)
lat((0, 0, 0), Z, [(.30, 3.58), (.42, 3.3), (.44, 2.9), (.34, 2.3)], soil, 40, False)
q = random.Random(11)
for k in range(30):
    a, r = 360 * k / 30 + q.uniform(-4, 4), q.uniform(2.72, 3.42)
    if abs((a + 180) % 360 - 180) < 23 and r < 3.1: r = 3.32
    flowers(around(a, r, .74 + q.uniform(-.06, .10)), q.uniform(.24, .32), [orange, white, yellow, red][k % 4], 6)
for k in range(26):
    a, r = 360 * k / 26 + 6, q.uniform(2.7, 3.45)
    for j in range(3): t = q.uniform(0, tau); lat(around(a, r, .38) + polar(t) * .08, Z + polar(t) * .7, [(0, .08), (.16, .09), (.36, .01)], leaf, 5, False)
done('S3_Island', O, 'NB_Base')
RZ, RR = 2.86, 3.90
for z in (-.30, .30): ring((0, 0, RZ + z), Z, RR - .05, .05, steel, 48, 6)
for k in range(8):
    a0 = 45 * k
    rows = [[around(a0 + 32 * (i / 4 - .5), RR + o, RZ + z) for i in range(5)] for z, o in ((-.36, .02), (.36, .02))]
    grid(rows, chevron, lambda j, i: (i / 4, j)); grid([[around(a0 + 32 * (i / 4 - .5), RR - .06, RZ + z) for i in range(4, -1, -1)] for z in (-.36, .36)], steel, lambda j, i: (i / 4, j))
    for i in (0, 4): beam(around(a0 + 32 * (i / 4 - .5), RR - .02, RZ - .38), around(a0 + 32 * (i / 4 - .5), RR - .02, RZ + .38), (.07, .07), white, 0)
for k in range(4):                                                                   # small wheels carry it on posts in the flower bed
    p = around(45 + 90 * k, RR - .28, RZ - .45); ball(p, .13, rub, 9, 5)
done('S3_Ring', (0, 0, RZ), 'NB_Base')
for k in range(4): p = around(45 + 90 * k, RR - .28, 0); rod(p + Z * .3, p + Z * (RZ - .5), .075, white, 8); ring(p + Z * 1.3, Z, .075, .025, red, 8, 4)
done('S3_Posts', O, 'S3_Island')

CZ, CR, SEG = 13.05, 5.55, 16
top = [(0, CR + .05), (.22, CR), (.95, 4.0), (1.85, 2.35), (2.75, 1.05), (3.15, .55), (3.25, .40)]
rows = [[around(360 * i / (SEG * 2), r * (1 - (.022 if i % 2 else 0) * (0 < j < 5)), CZ + z - (.05 if i % 2 else 0) * (0 < j < 5)) for i in range(SEG * 2 + 1)] for j, (z, r) in enumerate(top)]
grid(rows, lambda j, i: green if (i // 2) % 2 else cream, lambda j, i: (tw(i / 2), tw(j / 2)))
under = [[around(360 * i / 32, r, CZ + z) for i in range(32, -1, -1)] for z, r in ((.0, CR - .02), (.55, 3.0), (.9, .45))]
grid(under, lambda j, i: cream if ((31 - i) // 2) % 2 else orange, lambda j, i: (tw(i / 2), j / 2))
for i in range(SEG):                                                                 # the frill
    A_, m = [around(360 * (i + t) / SEG, CR + .06, CZ + z) for t, z in ((0, .10), (0, -.12), (.18, -.36), (.5, -.46), (.82, -.36), (1, -.12), (1, .10))], orange if i % 2 else green
    b = len(G.vs); G.vs.extend(A_ + [p * 1 - (V((p.x, p.y, 0)).normalized() * .04) for p in A_]); u = [(0, 1), (0, .6), (.18, .2), (.5, 0), (.82, .2), (1, .6), (1, 1)]
    face([b + k for k in range(7)], m, u, False); face([b + 7 + k for k in range(7)][::-1], m, u[::-1], False)
ring((0, 0, CZ + .13), Z, CR + .06, .10, gold, 48, 6)
for i in range(SEG): ball(around(360 * i / SEG, CR + .17, CZ + .13), .13, amber, 8, 5)
lat((0, 0, 0), Z, [(CZ + 3.15, .50), (CZ + 3.25, .62), (CZ + 3.40, .62), (CZ + 3.5, .34), (CZ + 3.62, .30)], gold, 18, False)
lat((0, 0, 0), Z, [(CZ - .75, .34), (CZ - .7, .50), (CZ - .3, .50), (CZ + .9, .40)], gold, 18, False)
for k in range(8):
    u = around(45 * k, 1, 0); beam(u * .4 + Z * (CZ - .35), u * (CR - .1) + Z * (CZ + .02), (.10, .13), wood, .01)
RIDE = [('tank', cream), ('toilet', navy), ('parking', orange), ('shortcut', cream), ('beach', navy), ('still', orange), ('mum', cream), ('here', navy)]
SPOTS = []
for k, (w, m) in enumerate(RIDE):                                                    # they all chase each other now
    az = 45 * k + 22.5
    mid = around(az, CR - .22, CZ - 1.02)
    turn = az                                                                        # along the rim
    u = polar(radians(turn))
    arrow(mid - u * 1.52, turn, .30, .0, 2.72, 3.38, .84, .14, m, w, EDGE[m], [2, -2, 3][k % 3])
    for x in (-.95, .85): rod(mid + u * x + Z * .36, mid + u * x + Z * 1.12, .045, steel, 6)
    SPOTS.append((mid, az))
done('S3_Carousel', (0, 0, CZ), 'NB_Tusk')

# ---------------------------------------------------------------- 4 Guided tour: umbrellas for everybody, and headsets everywhere

fin(1, (3.10, -.80, 5.75), (4.75, -1.75, 6.35), (.25, -1, .15), 'S4_')
HAND = V((4.55, -1.72, 6.30))
q = random.Random(3)
for k, (x, y, m, m2) in enumerate(((-.62, .10, orange, cream), (-.36, -.28, navy, orange), (-.10, .16, red, cream), (.10, -.30, teal, cream), (.30, .14, yellow, navy), (-.20, .42, green, white))):
    t = V((x * 1.35, y * 1.2, 2.55 + .22 * (k % 3))); base = HAND + V((x * .16, y * .16, 0)); brolly_closed(base + t * .96, base - t * .42, m, m2)
    e = base - t * .42; pipe([e + V((.13 - .13 * cos(a), 0, -.13 * sin(a))) for a in [pi * j / 6 for j in range(7)]], .045, wood, 5)
ring(HAND + Z * .35, Z, .36, .07, rub, 14, 5)
done('S4_Umbrellas', HAND, 'S4_Fin_L')
moved(Matrix.Translation(HAND + V((1.72, -.55, 1.05))) @ Matrix.Rotation(radians(28), 4, 'Y') @ Matrix.Rotation(radians(14), 4, 'X'), brolly_open, 1.95, (orange, cream, orange, cream), 8, .92)
done('S4_Open', HAND, 'S4_Fin_L')


def headset(k=1., m=navy, m2=orange):
    """Hangs from its middle at the origin, looks to -Y."""
    pipe([(.42 * k * sin(t), 0, -.44 * k + .44 * k * cos(t)) for t in [radians(-100 + 200 * i / 14) for i in range(15)]], .05 * k, m, 7)
    for s in (1, -1): rod((s * .32 * k, 0, -.56 * k), (s * .52 * k, 0, -.56 * k), .20 * k, m2, 12, .03 * k); rod((s * .28 * k, 0, -.56 * k), (s * .33 * k, 0, -.56 * k), .22 * k, rub, 12)
    pipe(catmull([(.46 * k, -.05 * k, -.70 * k), (.36 * k, -.32 * k, -.86 * k), (.10 * k, -.42 * k, -.88 * k)], 3), .025 * k, m, 5); ball((.08 * k, -.42 * k, -.88 * k), .07 * k, rub, 7, 4)


for k, (mid, az) in enumerate(SPOTS):
    p = around(az + 22.5, CR + .16, CZ - .42)
    moved(Matrix.Translation(p) @ Matrix.Rotation(radians(az + 22.5), 4, 'Z'), headset, 1.02, [navy, teal, red][k % 3], [orange, cream, yellow][k % 3])
    ring(p + Z * .0, polar(radians(az + 22.5)), .07, .025, steel, 8, 4)
done('S4_Headsets', (0, 0, CZ), 'S3_Carousel')
C = V((0, .15, 8.02))                                                                # his own is a bit bigger
pipe([C + V((2.12 * sin(t), .55 - .1 * cos(t), 1.18 * cos(t))) for t in [radians(-92 + 184 * i / 22) for i in range(23)]], .12, navy, 8)
for s in (1, -1): rod(C + X * s * 1.72, C + X * s * 2.28, .62, orange, 22, .08); rod(C + X * s * 2.26, C + X * s * 2.34, .36, cream, 18); rod(C + X * s * 1.55, C + X * s * 1.76, .66, rub, 22, .06)
pipe(catmull([C + V((-2.1, -.45, -.35)), C + V((-1.9, -1.75, -.95)), C + V((-1.15, -2.62, -1.22))], 5), .065, navy, 7); ball(C + V((-1.10, -2.66, -1.22)), (.20, .16, .16), rub, 12, 7)
done('S4_Headset', C, 'NB_Head')

# ---------------------------------------------------------------- 5 Coach parties: a motorway sign across his back

B5 = V((0, 3.15, 7.55))
for s in (1, -1):
    pipe(catmull([(s * 1.05, 2.05, 3.5), (s * 1.35, 2.75, 4.6), (s * 1.9, 3.05, 6.0), (s * 2.15, 3.10, 8.75)], 4), .16, steel, 10)
    pipe(catmull([girth(6.35, s * a, .16) for a in (2.75, 2.35, 1.95, 1.5, 1.1, .78)] + [girth(z, s * .72, .16) for z in (5.6, 4.8, 4.1)], 3), .17, orange, 7, flat=.45, up=V((s * .3, -1, .2)))
for z in (6.75, 8.35): beam((-8.2, 3.12, z), (8.2, 3.12, z), (.16, .16), steel, .02)
for x0, x1, u0, u1, s in ((-8.45, -2.95, .055, .556, -1), (2.95, 8.45, .556, .945, 1)):
    c = V(((x0 + x1) / 2, 2.98, 7.55)); w = x1 - x0
    box(c, (w, .18, 2.45), white, .03, radius=.22); box(c + F * .03, (w - .16, .18, 2.29), green, .02, radius=.18)
    picture(c + F * .13 + Z * .38, X, Z, w - .5, 1.05, SIGN['wide'], ((u0, .13), (u1, .13), (u1, .87), (u0, .87)))
    a = c + F * .15 - Z * .62                                                        # one arrow each, and they don't agree
    pts = [(-1.5, -.11), (.55, -.11), (.55, -.36), (1.35, 0), (.55, .36), (.55, .11), (-1.5, .11)]
    plate([(p[0] * s, p[1]) for p in (pts if s > 0 else pts[::-1])], a, X, Z, .05, white, white)
    picture(c + Y * .10, -X, Z, w - .1, 2.3, steel)
    for k in range(3):
        x = x0 + w * (k + .5) / 3; pipe([(x, 2.95, 8.75), (x, 2.75, 9.02), (x, 2.35, 9.02)], .04, steel, 5); box((x, 2.25, 8.98), (.5, .30, .12), navy, .02); box((x, 2.25, 8.90), (.42, .24, .05), lamp, 0)
done('S5_Sign', B5, 'NB_Body')

# ---------------------------------------------------------------- 6 Spaghetti Junction


def road(points, w=1.45, step=1.0, closed=False, bank=.10):
    """A small motorway along points. Gives the middle line with its axes, for lamps and cars."""
    pts = [V(p) for p in points]
    n, rows, out = len(pts), [], []
    for i, p in enumerate(pts):
        a, b = pts[(i - 1) % n] if closed or i else p, pts[(i + 1) % n] if closed or i < n - 1 else p
        t = (b - a).normalized()
        s = Z.cross(t).normalized()
        middle = V((p.x, p.y, 0)).normalized()
        up = (t.cross(s) * -1 if t.cross(s).z < 0 else t.cross(s))
        up = (up - middle * bank).normalized(); s = up.cross(t).normalized()
        h = (w(p) if callable(w) else w) / 2
        rows.append([p + s * x + up * y for x, y in ((-h, .20), (-h + .12, .20), (-h + .12, 0), (h - .12, 0), (h - .12, .20), (h, .20), (h, -.20), (h * .5, -.34), (-h * .5, -.34), (-h, -.20))])
        out.append((p, t, s, up))
    paint_ = [white, white, T['road'], white, white, green, concrete, concrete, concrete, green]
    m = len(rows[0])
    join([r[::-1] for r in rows], concrete, m, False, not closed, closed, colors=lambda i, j: paint_[(m - 2 - i) % m])
    for i in range(0, len(out) - 1, 3):                                              # dashes
        (p, t, s, up), (p2, _, s2, up2) = out[i], out[i + 1]
        b = len(G.vs); G.vs.extend([p + up * .02 + s * .05, p2 + up2 * .02 + s2 * .05, p2 + up2 * .02 - s2 * .05, p + up * .02 - s * .05]); face([b, b + 3, b + 2, b + 1], white, None, False); face([b, b + 1, b + 2, b + 3], white, None, False)
    return out


def even(points, step):
    """The same line in equal steps."""
    p = catmull(points, 12); out, left = [p[0]], step
    for a, b in zip(p, p[1:]):
        L = (b - a).length; d = 0
        while L - d >= left: d += left; out.append(a.lerp(b, d / L)); left = step
        left -= L - d
    return out


RAMP = [(88, 3.36, .30), (130, 3.42, .75), (180, 3.42, 1.5), (230, 3.45, 2.15), (272, 3.52, 2.8), (315, 4.25, 3.35), (360, 4.75, 3.6), (405, 5.05, 3.95), (450, 5.3, 4.7), (495, 5.5, 5.7), (540, 5.9, 6.9), (585, 6.5, 7.9), (630, 7.3, 9.0), (675, 7.65, 10.4),
        (720, 7.5, 12.1), (765, 7.0, 13.2), (810, 6.4, 14.0), (855, 5.8, 14.8), (900, 5.4, 15.5), (945, 5.1, 16.2), (990, 4.9, 16.9), (1035, 4.8, 17.6), (1080, 4.9, 18.2), (1125, 5.1, 18.8), (1170, 5.3, 19.4), (1215, 5.4, 20.0), (1260, 5.2, 20.6),
        (1305, 4.9, 21.2), (1350, 4.7, 21.7), (1395, 4.6, 22.1), (1440, 4.5, 22.4), (1485, 4.5, 22.6), (1520, 4.5, 22.7)]


def at(a):
    """Radius and height of the ramp at an angle."""
    k = max(i for i, q in enumerate(RAMP) if q[0] <= a); k = min(k, len(RAMP) - 2)
    (a0, r0, z0), (a1, r1, z1) = RAMP[k:k + 2]; f = (a - a0) / (a1 - a0)
    return r0 + (r1 - r0) * f, z0 + (z1 - z0) * f


WAY = even([around(*q) for q in RAMP], .92)
A6 = road(WAY, lambda p: 1.5 + .5 * min(1, max(0, (p.z - 8) / 4)))                   # narrow round his bucket, wide up in the air
HOOP = even([around(a, 7.6, 16.6 + 2.35 * cos(radians(a - 55))) for a in range(0, 361, 30)], .95)[:-1]
B6 = road(HOOP, 1.8, closed=True)
C6 = []
for begin, turn in ((735, 170), (930, 175), (1135, 170)):                            # three shortcuts past the tusk. They come out where they went in
    line = []
    for k in range(9):
        f = k / 8; r, z = at(begin + turn * f); line.append(around(begin + turn * f, r - (r - 2.35) * sin(pi * f) ** .8, z - .035))
    C6 += [road(even(line, .8), 1.7)]
p, t, s_, up = A6[-1]                                                                # it isn't finished
beam(p + s_ * .75 + up * .55 - t * .1, p - s_ * .75 + up * .55 - t * .1, (.10, .42), hazard, .01)
for k in (.6, -.6): rod(p + s_ * k - t * .1, p + s_ * k - t * .1 + up * .85, .05, steel, 6); ball(p + s_ * k - t * .1 + up * .95, .12, redlight, 8, 5)
done('S6_Roads', O, 'NB_Base')
for az, line in ((45, ((5.4, 0), (6.7, 6), (7.0, 12.95))), (135, ((5.4, 0), (7.2, 8), (7.6, 16.75))), (225, ((5.3, 0), (6.5, 7.6))), (315, ((5.3, 0), (7.65, 10.1)))):
    pts = [around(az, r, z) for r, z in line]                                        # straight pillars, each under its own bit of road
    for k, (p, q) in enumerate(zip(pts, pts[1:])): pipe([p, q], [.42, .34] if not k else [.34, .30], concrete, 12)
    if len(pts) > 2: ball(pts[1], .37, concrete, 12, 6)
    d = (pts[1] - pts[0]).normalized()
    lat(pts[0], Z, [(0, .70), (.22, .68), (.30, .48)], concrete, 12); ring(pts[0] + d * 1.5, d, .40, .06, yellow, 12, 5); ring(pts[0] + d * 1.8, d, .40, .06, rub, 12, 5); lat(pts[-1] - Z * .35, Z, [(0, .32), (.35, .62)], concrete, 12)
for a in (890, 990, 1070, 1140):                                                     # and the thin ones between one turn and the next
    (r, z), (r2, z2) = at(a), at(a + 360); pipe([around(a, r + .8, z - .1), around(a, r2 + .8, z2 - .2)], [.16, .13], concrete, 8)
done('S6_Pillars', O, 'NB_Base')


def street_lamp(p, s, up, side, h=1.25):
    a = p + s * side * .66
    pipe(catmull([a, a + up * h * .7, a + up * h - s * side * .12, a + up * h - s * side * .42], 3), .035, steel, 5); ball(a + up * (h - .04) - s * side * .46, (.14, .14, .08), lamp, 8, 4)


for i in range(5, len(A6) - 4, 7): p, t, s_, up = A6[i]; street_lamp(p, s_, up, 1 if (V((p.x, p.y, 0)).dot(s_) > 0) else -1)
for i in range(3, len(B6), 7): p, t, s_, up = B6[i]; street_lamp(p, s_, up, 1 if (V((p.x, p.y, 0)).dot(s_) > 0) else -1)
done('S6_Lamps', O, 'S6_Roads')


def small_car(m):
    """1.5 m of holiday traffic. Drives to -Y."""
    box((0, 0, .30), (.62, 1.40, .30), m, .05); box((0, .10, .58), (.54, .72, .30), white, .07); box((0, .10, .57), (.56, .60, .17), dark, .01)
    for x in (.28, -.28):
        for y in (.42, -.42): rod((x - .07, y, .17), (x + .07, y, .17), .17, tire, 8)
        ball((x * .75, -.71, .33), .07, lamp, 6, 4)
    box((0, .10, .80), (.40, .50, .14), wood, .02)


CARS = [(A6, i, m, 1) for i, m in ((9, red), (24, yellow), (29, blue), (47, orange), (52, teal), (70, red), (75, white), (94, yellow), (100, orange), (112, blue))] + [(B6, i, m, -1) for i, m in ((2, orange), (14, teal), (18, red), (31, yellow), (42, blue))] + [(C6[k], i, m, 1) for k, i, m in ((0, 5, red), (1, 9, yellow), (2, 6, teal))]
for line, i, m, way in CARS:
    p, t, s_, up = line[i % len(line)]
    f = -(t * way); side = f.cross(up) if False else up.cross(-f).normalized() * -1
    M = Matrix((side, f, up)).transposed().to_4x4(); M.translation = p + up * .01
    if M.to_3x3().determinant() < 0: M = Matrix((-side, f, up)).transposed().to_4x4(); M.translation = p + up * .01
    moved(M, small_car, m)
done('S6_Cars', O, 'S6_Roads')
