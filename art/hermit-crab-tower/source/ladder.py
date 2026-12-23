"""Property ladder: every tier a bigger house. Runs inside build.py after crab.py."""
Rl = random.Random(12)


# ---- shared bits ----------------------------------------------------------------------------------------------------------------------
def window_at(p, d, w, h, lit=True, trim=mint, awn=False, sill=True, bars=(1, 1), m=None):
    """A window on a wall: p is its middle on the wall, d points outwards."""
    d = V(d).normalized()
    u = UP.cross(d).normalized()
    p = V(p)
    slab(p + d * .05, u, UP, d, rect(w + .30, h + .30), .10, trim)
    b = len(G.vs)
    q = p + d * .106
    G.vs.extend([q - u * w / 2 - UP * h / 2, q + u * w / 2 - UP * h / 2, q + u * w / 2 + UP * h / 2, q - u * w / 2 + UP * h / 2])
    face([b, b + 1, b + 2, b + 3], m if m is not None else (glow if lit else window), [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    for k in range(bars[0]): slab(q + u * w * ((k + 1) / (bars[0] + 1) - .5) + d * .03, u, UP, d, rect(.09, h), .06, trim)
    for k in range(bars[1]): slab(q + UP * h * ((k + 1) / (bars[1] + 1) - .5) + d * .03, u, UP, d, rect(w, .09), .06, trim)
    if sill: slab(p + d * .16 - UP * (h / 2 + .17), u, UP, d, rect(w + .55, .16), .32, white)
    if awn: canopy(p + UP * (h / 2 + .22), d, w + .5, .85, .55)


def canopy(p, d, w, out, drop, m=None, n=5):
    """A striped awning with a scalloped edge."""
    d = V(d).normalized()
    u = UP.cross(d).normalized()
    p = V(p)
    m = awning if m is None else m
    a, b = p + d * .02, p + d * out - UP * drop
    rows = [[q + u * w * (i / n - .5) for i in range(n + 1)] for q in (a, b)]
    k = len(G.vs)
    G.vs.extend(rows[1] + rows[0])
    for i in range(n): face([k + i, k + i + 1, k + n + 2 + i, k + n + 1 + i], m, [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)], False)
    G.vs.extend([q - UP * .05 for q in rows[1] + rows[0]])
    k += 2 * (n + 1)
    for i in range(n): face([k + n + 1 + i, k + n + 2 + i, k + i + 1, k + i], cream, None, False)
    for i in range(n):
        q = b + u * w * ((i + .5) / n - .5)
        r = w / n / 2
        slab(q - UP * .02, u, UP, d, [(-r, .03), (-r, -.10)] + [(-r * cos(t), -.10 - r * .75 * sin(t)) for t in (pi / 4, pi / 2, 3 * pi / 4)] + [(r, -.10), (r, .03)], .05, mint if i % 2 else cream)


def railing(pts, h=.95, m=brass, gap=.42, r=.05, closed=False):
    pts = [V(p) for p in pts]
    for a, b in zip(pts, pts[1:] + (pts[:1] if closed else [])):
        rod(a + UP * h, b + UP * h, r * 1.3, m, 6)
        rod(a + UP * .12, b + UP * .12, r * .8, m, 5)
        n = max(1, round((b - a).length / gap))
        for i in range(n + 1): rod(a.lerp(b, i / n), a.lerp(b, i / n) + UP * h, r * (1.2 if i in (0, n) else .7), m, 5)


def rope_round(corners, z, r=.11, sag=.10):
    """A rope pulled tight around things, and a fat knot."""
    c = [V((x, y, z)) for x, y in corners]
    pts = []
    for i, p in enumerate(c):
        a, b = c[i - 1], c[(i + 1) % len(c)]
        pts += [p + (a - p).normalized() * .12, p + (b - p).normalized() * .12]
        k = max(1, int((b - p).length / 2))
        pts += [p.lerp(b, j / k) - UP * sag * sin(pi * j / k) for j in range(1, k)]
    pipe(pts, r, rope, 6, closed=True, rep=1, rv=30)


def knot(p, d, r=.24):
    u, v, w = frame(d)
    for a in (0, 1.1): ring(p, (u * cos(a) + v * sin(a)), r, .10, rope, 12, 6, flat=1)
    for s in (1, -1): pipe(curve(p, V(p) + u * s * .4 + w * .2, V(p) + u * s * .5 - UP * .4 + w * .2, V(p) + u * s * .35 - UP * .9 + w * .1, 6), [.09] * 6 + [.13], rope, 6)


# ---- 1: door knocker as big as the buggy, on the huge claw ------------------------------------------------------------------------------
with moved(CLAW_M['L']):
    c = V((.05, -.88, 1.72))
    lat(c + V((0, .28, 0)), F, [(0, 1.02), (.10, 1.06), (.20, 1.0), (.24, .84)], brass, 28)
    for i in range(10): bolt(c + V((.92 * cos(tau * i / 10), .06, .92 * sin(tau * i / 10))), F, .07, brass, 6)
    n_ = len(G.vs)
    ball(c + V((0, .02, .08)), (.60, .36, .62), brass, 18, 10)       # a grumpy fish who has been knocked on too often
    ball(c + V((0, -.30, .02)), (.17, .16, .15), brass, 12, 7)
    for s in (1, -1):
        ball(c + V((s * .25, -.24, .28)), (.15, .11, .15), white, 12, 7)
        ball(c + V((s * .23, -.33, .26)), (.06, .05, .07), black, 8, 5)
        pipe([c + V((s * .07, -.38, .37)), c + V((s * .25, -.37, .42)), c + V((s * .46, -.24, .52))], [.05, .075, .04], brass, 6)
        slab(c + V((s * .72, -.02, .10)), X, UP, F, [(-.16 * s, -.20), (.26 * s, -.34), (.18 * s, 0), (.28 * s, .34), (-.16 * s, .22)][::s], .10, brass, .02)
    pipe([c + V((x, -.33 - .05 * cos(x * 4), -.30 - .16 * (1 - (x / .36) ** 2) * -1 - .10)) for x in [-.36 + .72 * i / 8 for i in range(9)]], .07, brass, 6)
    slab(c + V((0, 0, .72)), X, UP, F, [(-.30, -.12), (.30, -.12), (.20, .24), (0, .40), (-.20, .24)], .10, brass, .02)
done('P1_Knocker', CLAW_M['L'] @ V((0, 0, 1.7)), 'HC_Claw_L')
with moved(CLAW_M['L']):
    c = V((.05, -1.20, 1.33))
    ring(c - UP * .78, F, .84, .15, brass, 28, 8)
    ball(c - UP * 1.62, (.30, .25, .27), brass, 14, 8)
    ring(c - UP * 1.62, X, .24, .06, brass, 14, 6)
done('P1_Ring', CLAW_M['L'] @ V((.05, -1.20, 1.40)), 'P1_Knocker')

# ---- 2: a chimney with coals, tied on with rope -------------------------------------------------------------------------------------------
C2 = CHIMNEY['hut']
CW = .84                                                        # half width
with moved(place(*C2, ry=2.5)):
    for z0, z1, w in ((0, 1.6, CW + .10), (1.6, 5.5, CW)): block((-w, -w, z0), (w, w, z1), brick, 1.7)
    for z, w, h in ((5.42, CW + .13, .22), (5.62, CW + .26, .24)): box((0, 0, z + h / 2), (2 * w, 2 * w, h), brick, .03)
    box((0, 0, -.10), (2.1, 2.1, .22), woodgrey, .04)
    ball((0, 0, 5.80), (.80, .80, .26), black, 14, 5, a0=0)
    for i in range(11): ball((.62 * sqrt((i + .5) / 11) * cos(i * 2.4), .62 * sqrt((i + .5) / 11) * sin(i * 2.4), 5.98 + .14 * cos(i)), Rl.uniform(.18, .27), coal, 6, 4)
    with moved(place(0, -.90, 3.2)):                             # a house needs a letterbox
        box((0, -.10, 0), (.86, .30, .56), mint, .05)
        box((0, -.27, .08), (.58, .05, .10), navy)
done('P2_Chimney', C2, 'HC_House')


def ropes(name, corners, zs, pivot=HOUSE):
    """Two ropes around a house and its chimney."""
    cx, cy = corners[-1]
    for z in zs: rope_round(corners, z)
    p = CHIMNEY[name] + V((CW + .22, 0, 0))
    knot(V((p.x, p.y - .2, zs[-1])), X, .26)
    done('P2_Rope_' + {'hut': 'Hut', 'villa': 'Villa', 'hotel': 'Hotel', 'van': 'Van', 'parcel': 'Parcel'}[name], pivot, 'HC_House')


def round_chimney(name, x, y0, y1, e=.10):
    """Corners of a rope: around the house (half width x, front y0, back y1) and out around the chimney."""
    c, w = CHIMNEY[name], CW + .16
    return [(-x - e, y0 - e), (x + e, y0 - e), (c.x + w, c.y - w), (c.x + w, c.y + w), (x + e, y1 + e), (-x - e, y1 + e)]


ropes('hut', round_chimney('hut', 2.32, -1.45, 3.92), (9.75, 11.35))
Rk = random.Random(3)                                            # coals on their way out: the game throws them, this is one frozen handful
for i in range(12):
    a, r, z = Rk.uniform(0, tau), Rk.uniform(.4, 2.6), Rk.uniform(.3, 2.6)
    p = C2 + V((r * cos(a), r * sin(a), 6.2 + z))
    q = Rk.uniform(.13, .26)
    lat(p, (cos(a), sin(a), .8), [(-q, q * .5), (-q * .3, q), (q * .5, q * .9), (q, q * .4)], coal, 6)
done('P2_FX_Coals', C2 + V((0, 0, 5.9)), 'P2_Chimney')

# ---- 3: beach villa -------------------------------------------------------------------------------------------------------------------------
VX, VY0, VY1 = 4.6, -1.75, 5.15                                  # upper floor
Z1, Z2 = 9.55, 13.0                                              # floors
block((-2.8, -1.35, 6.75), (2.8, 4.7, Z1), stucco, 3)
for s in (1, -1):
    window_at((s * 2.8, 1.6, 8.35), X * s, 2.6, 1.3, True, bars=(2, 0))
    for y in (-1.2, 4.5): board((s * 2.92, y, 6.8), (s * 4.25, y, Z1), .34, .34, wood, F, .04)      # timber props under the overhang
window_at((0, 4.7, 8.3), Y, 2.4, 1.3, False, bars=(2, 0))
box((0, (VY0 + VY1) / 2, Z1 - .02), (2 * VX + .5, VY1 - VY0 + .5, .30), white, .06)
block((-VX, VY0, Z1 + .1), (VX, VY1, Z2), stucco, 3.4)
box((0, (VY0 + VY1) / 2, Z2 + .10), (2 * VX + .7, VY1 - VY0 + .7, .34), white, .07)
wall((-VX - .2, VY0 - .2, Z2 + .275), X * (2 * VX + .4), Y * (VY1 - VY0 + .4), woodgrey, 6, 3)
for x in (-3.55, 3.55): window_at((x, VY0, 11.35), F, 1.35, 1.9, True, awn=True)
window_at((0, VY0, 11.5), F, 1.9, 1.5, True, bars=(3, 0))
for x in (-3.0, 0, 3.0): window_at((x, VY1, 11.4), Y, 1.5, 1.7, x == 0, awn=x != 0)
for s in (1, -1): window_at((s * VX, 3.9 if s < 0 else 2.55, 11.4), X * s, 1.1, 1.6, True)
for s in (1, -1):
    window_at((s * VX, .4, 11.05), X * s, 1.5, 2.6, True, bars=(1, 0), sill=False)              # doors to the balcony of tier 4
for x in (-2.35, 2.35): lat((x, VY0 - .02, 9.72), UP, [(0, .02), (.02, .30), (3.1, .26), (3.2, .02)], white, 12)
# garden on the roof: picket fence, and a gate that leads nowhere
RZ = Z2 + .28
for i in range(26):
    x = -VX - .05 + (2 * VX + .1) * i / 25
    if abs(x) < .72: continue
    slab((x, VY0 - .10, RZ + .42), X, UP, F, [(-.12, -.42), (.12, -.42), (.12, .34), (0, .52), (-.12, .34)], .07, white)
for s in (1, -1):
    for z in (.18, .58): box((s * (VX + .72) / 2, VY0 - .04, RZ + z), (VX - .62, .06, .11), white)
    box((s * .78, VY0 - .08, RZ + .72), (.22, .22, 1.44), white, .03)
    ball((s * .78, VY0 - .08, RZ + 1.52), .15, brass, 10, 6)
    for z in (.18, .58): box((s * (VX + .05), 1.7, RZ + z), (.06, VY1 - VY0, .10), white)
    for i in range(12): slab((s * (VX + .08), VY0 + .3 + (VY1 - VY0 - .3) * i / 11, RZ + .40), Y, UP, X, [(-.11, -.40), (.11, -.40), (.11, .32), (0, .48), (-.11, .32)], .06, white)
for i in range(3): box((-3.9 + 1.25 * i, VY0 + .42, RZ + .42), (1.2, .62, .9), hedge, .14)
# the pool sticks up, because the bedroom is under it
PX0, PX1, PY0, PY1 = .30, 4.25, -.75, 4.55
for a, b in (((PX0, PY0, RZ), (PX1, PY0 + .22, RZ + 1.15)), ((PX0, PY1 - .22, RZ), (PX1, PY1, RZ + 1.15)), ((PX0, PY0, RZ), (PX0 + .22, PY1, RZ + 1.15)), ((PX1 - .22, PY0, RZ), (PX1, PY1, RZ + 1.15))): block(a, b, pooltile, 1.3, top=white)
pool_n, rows = 9, []
for j in range(pool_n): rows.append([V((PX0 + .2 + (PX1 - PX0 - .4) * i / 7, PY0 + .2 + (PY1 - PY0 - .4) * j / (pool_n - 1), RZ + .93 + .05 * sin(i * 1.7 + j) + .04 * sin(j * 1.9))) for i in range(8)])
join(rows, water, 8, cap=False, wrap=False)
box((1.5, PY0 - .55, RZ + 1.42), (.72, 2.1, .12), mint, .04)      # diving board, towards the street
for s in (1, -1): rod((1.5 + s * .26, PY0 + .1, RZ + 1.1), (1.5 + s * .26, PY0 + .1, RZ + 1.38), .07, steel, 6)
for s in (1, -1): pipe(curve((3.4 + s * .24, PY0 - .10, RZ + .3), (3.4 + s * .24, PY0 - .12, RZ + 1.9), (3.4 + s * .24, PY0 + .5, RZ + 1.9), (3.4 + s * .24, PY0 + .45, RZ + 1.0), 7), .05, steel, 6)
ring((2.7, 2.6, RZ + 1.02), V((.1, -.12, 1)), .62, .24, white, 24, 8, cols=lambda i, j: red if (i // 3) % 2 else white)
lat((3.75, 4.3, RZ), UP, [(0, .30), (.12, .30), (.14, .06), (2.9, .06), (2.95, .02)], white, 8)      # parasol
para = 16
join([[V((3.75 + r * cos(tau * i / para), 4.0 + r * sin(tau * i / para), RZ + z)) for i in range(para)] for r, z in ((1.6, 2.42), (1.62, 2.52), (1.05, 2.90), (.45, 3.12), (.03, 3.22))], mint, para, cap=False, colors=lambda i, j: mint if (i // 2) % 2 else cream)
done('P3_Villa', HOUSE, 'HC_House')
with moved(place(-2.6, 2.0, RZ, rz=12)):                         # sun lounger with a towel, makes room for tier 5
    for s in (1, -1):
        rod((s * .5, -1.4, .42), (s * .5, 1.0, .42), .06, wood, 6)
        for y in (-1.2, .8): rod((s * .5, y, 0), (s * .5, y, .42), .06, wood, 6)
    slab((0, -.35, .50), X, Y, UP, rect(1.1, 2.0), .10, awning, .02)
    slab((0, 1.10, .92), X, (Y * .62 + UP * .78).normalized(), (UP * .62 - Y * .78).normalized(), rect(1.1, 1.35), .10, awning, .02)
    ball((0, 1.05, 1.02), (.42, .18, .20), orange, 10, 6)
done('P3_Lounger', V((-2.6, 2.0, RZ)), 'HC_House')
ropes('villa', round_chimney('villa', VX + .16, VY0 - .16, VY1 + .16), (10.05, 12.6))

# ---- 4: nosy neighbours --------------------------------------------------------------------------------------------------------------------------
BY0, BY1, BZ = -1.15, 2.05, 9.72
for s in (1, -1):
    x0, x1 = s * (VX + .05), s * (VX + 1.75)
    box(((x0 + x1) / 2, (BY0 + BY1) / 2, BZ), (1.8, BY1 - BY0 + .1, .26), white, .05)
    railing([(x0, BY0, BZ + .1), (x1, BY0, BZ + .1), (x1, BY1, BZ + .1), (x0, BY1, BZ + .1)], 1.0, brass, .45)
    for y in (BY0 + .35, BY1 - .35): pipe(curve((x0, y, BZ - 1.0), (x0 + s * .1, y, BZ - .3), (x0 + s * .6, y, BZ - .2), (x1 - s * .3, y, BZ - .12), 6), .10, mintdark, 6)
    canopy((s * VX, (BY0 + BY1) / 2, 13.0), X * s, BY1 - BY0 + .3, .55, .32, n=7)
    for y, m in ((BY0 + .5, red), (BY1 - .45, yellow)):           # flower boxes on the rail
        box((x1 + s * .20, y, BZ + .88), (.34, .80, .30), wood, .04)
        for k in range(3): ball((x1 + s * .20, y - .26 + .26 * k, BZ + 1.12), .17, hedge if k == 1 else m, 7, 5)
done('P4_Balcony', HOUSE, 'HC_House')


def lobster(granny):
    """An old lobster from the belly up. Local: standing on the balcony floor, looks to -Y, about 2.3 m tall."""
    red_, dark = (T['red'], T['shelldark'])
    pipe([(0, .05, 0), (0, .05, .5), (0, 0, 1.0), (0, -.06, 1.4)], [.44, .50, .52, .40], red_, 14, colors=lambda i, j: red_)
    for z, r in ((.35, .50), (.70, .54), (1.05, .50)): ring((0, .03 - z * .03, z), UP, r - .04, .07, dark, 16, 5)
    if granny:                                                    # flowery apron with a pocket
        n_ = Skin()
        n_.decal((0, -.4, .75), F, .74, 1.0, curtain, 6, 5, .05)
        for x, z in ((-.2, .9), (.18, .6), (.05, 1.05), (-.15, .5)): n_.spot((x, -1, z), .07, white, F, off=.06, n=8, rise=.01)
    else:                                                         # braces over nothing at all
        n_ = Skin()
        for s in (1, -1): n_.decal((s * .22, -.4, .85), F, .10, 1.0, navy, 1, 6, .05)
    n0 = len(G.vs)
    ball((0, -.12, 1.78), (.50, .46, .46), red_, 16, 10)
    sk = Skin(n0)
    for s in (1, -1):
        ball((s * .20, -.50, 1.95), (.155, .13, .165), white, 12, 8)
        ball((s * .19, -.62, 1.94), (.062, .04, .072), black, 8, 5)
        cup((s * .20, -.50, 1.95), (0, .25, 1), .185, dark, 8 if granny else -4, 88, .03, 12, 4)
        if granny: ring((s * .20, -.63, 1.93), F, .19, .028, brass, 16, 5)
        pipe(curve((s * .16, -.45, 2.12), (s * .35, -.8, 2.7), (s * .8, -.7, 2.9), (s * 1.0, -.2, 2.55), 7), [.045, .04, .035, .03, .028, .024, .02, .015], dark, 5)
    if granny: rod((-.03, -.64, 1.94), (.03, -.64, 1.94), .022, brass, 5)
    pipe([sk.hit((x, -1, 1.55 + (.35 if granny else -.35) * (x * x - .03) * -1), F)[0] + F * .015 for x in [-.20 + .4 * i / 8 for i in range(9)]], [.012, .03, .035, .035, .035, .035, .035, .03, .012], mouth, 6)
    if granny:                                                    # curlers
        for a, z, y in ((-34, 2.14, 0), (0, 2.23, 0), (34, 2.14, 0), (-20, 2.10, .24), (20, 2.10, .24)):
            x = .40 * sin(radians(a))
            rod((x - .14, y - .08, z), (x + .14, y - .08, z), .115, pink, 9, .02)
            rod((x - .17, y - .08, z), (x + .17, y - .08, z), .04, white, 6)
    else:                                                         # a flat cap
        ball((0, -.06, 2.10), (.50, .50, .22), navy, 16, 6, a0=-10)
        slab((0, -.52, 2.07), X, Y, UP, [(.36 * cos(t), .26 * sin(t)) for t in [pi + pi * k / 8 for k in range(9)]], .06, navy, .015)
        ball((0, -.06, 2.33), .05, orange, 6, 4)


def lobster_arms(up=True):
    """Both arms over the head, ready to throw."""
    for s in (1, -1):
        pipe(curve((s * .42, -.02, 1.28), (s * .85, -.05, 1.35), (s * .90, -.15, 1.9), (s * .56, -.25, 2.45), 6), [.13, .13, .12, .12, .11, .11, .10], T['red'], 8)
        soft([((s * .52, -.27, 2.55), (.19, .15, .24)), ((s * .60, -.27, 2.70), (s * .55, -.27, 2.98), .11, .06), ((s * .44, -.27, 2.72), (s * .36, -.27, 2.92), .09, .05)], T['red'], .075, 3)


def flowerpot(p, s=1.):
    """0.9 m with its flower, origin at the bottom of the pot."""
    with moved(place(*p, s=s)):
        lat(O, UP, [(0, .21), (.02, .24), (.40, .32), (.42, .38), (.56, .39), (.57, .32), (.50, .30)], shelldark, 14)
        ball((0, 0, .48), (.31, .31, .08), earth, 12, 4, a0=0)
        rod((0, 0, .5), (.03, 0, .95), .035, hedge, 6)
        for q in (40, 160, 280): slab((.13 * cos(radians(q)), .13 * sin(radians(q)), .66), V((cos(radians(q)), sin(radians(q)), .5)).normalized(), V((-sin(radians(q)), cos(radians(q)), 0)), V((-cos(radians(q)) * .5, -sin(radians(q)) * .5, 1)).normalized(), [(-.14, 0), (0, -.07), (.16, 0), (0, .07)], .02, hedge)
        for k in range(6): ball((.03 + .15 * cos(tau * k / 6), -.05, 1.02 + .15 * sin(tau * k / 6)), (.095, .05, .095), pink, 7, 5)
        ball((.03, -.08, 1.02), (.09, .06, .09), yellow, 8, 5)


for s, n, g_ in ((1, 'L', True), (-1, 'R', False)):
    p = V((s * (VX + .98), .30, BZ + .13))
    m_ = place(*p, rz=s * 48) @ Matrix.Scale(1.12, 4)
    with moved(m_): lobster(g_); lobster_arms()
    done('P4_Lobster_' + n, p, 'P4_Balcony')
    with moved(m_): flowerpot((0, -.27, 2.62), 1.15)
    done('P4_Pot_' + n, m_ @ V((0, -.27, 2.62)), 'P4_Lobster_' + n)

# ---- 5: extension: another floor, a crane, and a garage over the edge ---------------------------------------------------------------------------------
EX0, EX1, EY0, EY1, EZ1 = -4.35, -.15, -.55, 4.85, 16.1
for x in (EX0, EX1 - .3):
    for a, b, h in ((EY0, EY0 + 1.7, 2.6), (EY0 + 1.7, EY0 + 3.6, 1.3 if x < -1 else 2.8), (EY0 + 3.6, EY1, 2.8)): block((x, a, RZ), (x + .3, b, RZ + h), brick, 1.7)
for a, b, h in ((EX0, EX0 + 1.2, 2.6), (EX0 + 1.2, EX0 + 2.9, .9), (EX0 + 2.9, EX1, 1.9)): block((a, EY0, RZ), (b, EY0 + .3, RZ + h), brick, 1.7)
block((EX0, EY1 - .3, RZ), (EX1, EY1, RZ + 2.8), brick, 1.7)
window_at(((EX0 + EX1) / 2, EY1, RZ + 1.4), Y, 1.4, 1.3, False)
box(((EX0 + EX1) / 2, EY0 + 3.9, RZ + 2.88), (4.4, 2.6, .16), wood, .03)
for x, y in ((EX0 - .5, EY0 - .45), (-2.25, EY0 - .45), (EX1 + .1, EY0 - .45), (EX0 - .5, 2.2), (EX0 - .5, EY1 + .1)): rod((x, y, RZ), (x, y, RZ + 4.2), .075, steel, 7)
for z in (1.55, 3.15):
    for x, y, a in ((-2.25, EY0 - .45, 0), (EX0 - .5, 2.1, 1)):
        rod((EX0 - .7, y, RZ + z), (EX1 + .3, y, RZ + z), .06, steel, 6) if not a else rod((x, EY0 - .7, RZ + z), (x, EY1 + .3, RZ + z), .06, steel, 6)
    for k in range(3):
        board((EX0 - .55, EY0 - .32 - .26 * k + .28, RZ + z + .10), (EX1 + .25, EY0 - .32 - .26 * k + .28, RZ + z + .10), .24, .07, wood, UP, .01)
    for k in range(2): board((EX0 - .55 + .26 * k, EY0 - .5, RZ + z + .10), (EX0 - .55 + .26 * k, EY1 + .2, RZ + z + .10), .24, .07, wood, UP, .01)
for a, b in (((EX0 - .5, EY0 - .52, RZ), (-2.25, EY0 - .52, RZ + 3.15)), ((-2.25, EY0 - .52, RZ + 3.15), (EX1 + .1, EY0 - .52, RZ))): rod(a, b, .05, steel, 6)
for s in (1, -1): rod((-1.2 + s * .26, EY0 - 1.05, RZ), (-1.2 + s * .26, EY0 - .55, RZ + 3.9), .05, yellow, 6)
for k in range(9): rod((-1.46, EY0 - 1.02 + .05 * k, RZ + .3 + .4 * k), (-.94, EY0 - 1.02 + .05 * k, RZ + .3 + .4 * k), .035, yellow, 5)
sheet_rows = [[V((EX0 + 3.0 + 1.3 * i / 5, EY0 - .02 - .06 * sin(i * 2 + j), RZ + 2.75 - 1.9 * j / 4)) for i in range(6)] for j in range(5)]
join(sheet_rows[::-1], blanket, 6, cap=False, wrap=False)
sticker((-3.75, EY0 - .06, RZ + 1.65), F, 1.0, .82, sold, k=.08)
# garage, held up by one worried plank
GA0, GA1 = V((-7.55, 2.25, 9.75)), V((-4.72, 5.05, 12.25))
block(GA0, GA1, stucco, 2.4)
box((GA0 + GA1) / 2 + V((0, 0, 1.33)), (3.15, 3.15, .20), roof, .04)
for k in range(5): box((-6.13, GA0.y - .05 - .03 * (k % 2), 12.0 - .22 * k), (2.3, .10, .20), mint, .02)       # the door is stuck half way
box((-6.13, GA0.y - .01, 10.45), (2.3, .04, 1.4), navy)
for s in (1, -1): board((-6.13 + s * 1.25, GA0.y - .06, 9.8), (-6.13 + s * 1.25, GA0.y - .06, 12.15), .22, .16, mintdark, F, .03)
with moved(place(-6.13, GA0.y - .25, 10.05)):                    # a pedal car with no road
    box((0, .1, .30), (1.35, .9, .42), red, .12)
    for s in (1, -1):
        rod((s * .52, -.28, .16), (s * .78, -.28, .16), .24, rub, 12, .04)
        lat((s * .42, -.36, .36), F, [(0, .13), (.05, .13), (.07, .09)], yellow, 10)
    box((0, -.38, .22), (.55, .06, .10), chrome)
board((-7.2, 4.4, 9.7), (-4.7, 4.4, 8.35), .24, .20, woodgrey, F, .03)
board((-7.2, 2.7, 9.7), (-4.9, 2.7, 9.5), .24, .20, woodgrey, F, .03)
done('P5_Extension', HOUSE, 'HC_House')
CR = V((.06, 5.45, RZ - 1.2))                                     # crane mast behind the roof
for s in (1, -1):
    for q in (1, -1): rod(CR + V((s * .32, q * .32, 0)), CR + V((s * .32, q * .32, 7.4)), .06, yellow, 6)
for k in range(9):
    z = .8 * k
    for s in (1, -1):
        rod(CR + V((s * .32, -.32 * (1 if k % 2 else -1), z)), CR + V((s * .32, .32 * (1 if k % 2 else -1), z + .8)), .038, yellow, 5)
        rod(CR + V((-.32 * (1 if k % 2 else -1), s * .32, z)), CR + V((.32 * (1 if k % 2 else -1), s * .32, z + .8)), .038, yellow, 5)
box(CR + V((0, -.2, .2)), (1.1, 1.0, .3), concrete, .04)
done('P5_Mast', HOUSE, 'HC_House')
CT = CR + V((0, 0, 7.5))
lat(CT, UP, [(0, .5), (.16, .5), (.18, .3), (.4, .3)], iron, 14)
box(CT + V((.62, -.2, .55)), (.8, .95, 1.0), yellow, .08)
sticker(CT + V((.62, -.69, .68)), F, .6, .55, window, k=.05)
for s in (1, -1): rod(CT + V((s * .26, 2.6, .55)), CT + V((s * .26, -6.6, .55)), .055, yellow, 6)
rod(CT + V((0, 2.6, 1.1)), CT + V((0, -6.6, .85)), .055, yellow, 6)
for k in range(13):
    y = 2.5 - .75 * k
    for s in (1, -1): rod(CT + V((s * .26, y, .55)), CT + V((0, y - .37, 1.02)), .032, yellow, 5)
    rod(CT + V((-.26, y, .55)), CT + V((.26, y - .37, .55)), .032, yellow, 5)
box(CT + V((0, 2.5, .45)), (1.0, .8, .9), concrete, .06)
rod(CT + V((0, 0, .5)), CT + V((0, 0, 2.1)), .07, yellow, 6)
for y in (2.5, -5.6): rod(CT + V((0, 0, 2.05)), CT + V((0, y, 1.0)), .025, steel, 5)
done('P5_Crane', CT, 'P5_Mast')
HOOK = CT + V((0, -5.6, .5))
rod(HOOK, HOOK - UP * 1.9, .03, steel, 5)
box(HOOK - UP * 2.0, (.34, .3, .4), yellow, .05)
for s in (1, -1):
    for q in (1, -1): rod(HOOK - UP * 2.15, HOOK + V((s * .42, q * .95, -3.15)), .022, rope, 5)
with moved(place(*(HOOK - UP * 3.75))):                           # the bathroom arrives
    n_, rows = 20, []
    for r, z in ((.55, 0), (.78, .08), (.92, .35), (1.0, .62), (1.10, .66), (1.10, .72), (.94, .72), (.88, .5), (.70, .22)): rows.append([V((.62 * r * cos(tau * i / n_), 1.2 * r * sin(tau * i / n_), z)) for i in range(n_)])
    join(rows, white, n_, cap=True)
    for s in (1, -1):
        for q in (1, -1): ball((s * .36, q * .72, -.02), (.11, .11, .14), brass, 8, 5)
    pipe(curve((0, .98, .7), (0, .98, 1.15), (0, .65, 1.2), (0, .62, .95), 6), .05, brass, 6)
    ball((.05, -.1, .74), (.26, .36, .2), yellow, 10, 6)
    ball((.05, -.40, .98), .17, yellow, 10, 6)
    lat((.05, -.54, .97), (0, -1, -.1), [(0, .08), (.14, .03)], orange, 7)
    for s in (1, -1): ball((.05 + s * .08, -.53, 1.04), .03, black, 6, 4)
done('P5_Load', HOOK, 'P5_Crane')

# ---- 6: Grand Hotel ------------------------------------------------------------------------------------------------------------------------------------
KX, KY0, KY1 = 4.5, -1.7, 5.1
FLOORS = (9.4, 12.0, 14.55, 17.1, 19.65, 21.9)
block((-2.8, -1.35, 6.75), (2.8, 4.7, FLOORS[0]), stucco, 3)
for s in (1, -1):
    window_at((s * 2.8, 1.6, 8.2), X * s, 2.6, 1.2, True, bars=(3, 0))
    for y in (-1.2, 4.5): pipe(curve((s * 2.75, y, 6.95), (s * 2.9, y, 8.6), (s * 3.6, y, 9.1), (s * 4.3, y, 9.3), 6), .16, brass, 8)
for f in range(5):
    z0, z1 = FLOORS[f], FLOORS[f + 1]
    block((-KX, KY0, z0), (KX, KY1, z1), mint, 3.2)
    box((0, (KY0 + KY1) / 2, z0), (2 * KX + .55, KY1 - KY0 + .55, .26), white, .05)
    zm = (z0 + z1) / 2 + .05
    lit = lambda k: (f * 7 + k * 5) % 4 != 1
    for k, x in enumerate((-3.45, 3.45) if f == 0 else (-3.45, -1.25, 1.25, 3.45)): window_at((x, KY0, zm), F, 1.15, 1.45, lit(k), awn=f in (1, 3) or f == 0, sill=False, trim=white)
    for k, x in enumerate((-3.0, 0, 3.0)): window_at((x, KY1, zm), Y, 1.2, 1.45, lit(k + 2), sill=False, trim=white)
    for s in (1, -1):
        for k, y in enumerate((-.35, 1.7, 3.75)):
            if f == 4 and s < 0 and k == 1: continue
            window_at((s * KX, y, zm), X * s, 1.15, 1.45, lit(k + 3 * s), awn=f == 2, sill=False, trim=white)
for x in (-KX, KX):
    for y in (KY0, KY1): box((x, y, (FLOORS[0] + FLOORS[5]) / 2), (.40, .40, FLOORS[5] - FLOORS[0]), mintdark, .06)
# small balconies in the middle, with a guest who will not leave
for f in (2, 4):
    z = FLOORS[f] + .16
    box((0, KY0 - .42, z), (3.6, .9, .16), white, .04)
    railing([(-1.75, KY0 - .05, z + .06), (-1.75, KY0 - .82, z + .06), (1.75, KY0 - .82, z + .06), (1.75, KY0 - .05, z + .06)], .72, brass, .5, .045)
box((0, (KY0 + KY1) / 2, FLOORS[5]), (2 * KX + .7, KY1 - KY0 + .7, .34), white, .07)
for k in range(9):                                                # bulbs under the roof edge
    for y, d in ((KY0 - .42, F), (KY1 + .42, Y)): ball((-4.4 + 1.1 * k, y, FLOORS[5] - .02), .12, bulb, 7, 5)
# entrance: canopy with bulbs, carpet over his forehead
DOOR = V((0, -1.95, 8.55))
lat(DOOR - UP * .28, UP, [(0, 1.62), (.05, 1.70), (.26, 1.70), (.28, 1.55)], white, 28)
lat(DOOR + UP * 2.45, UP, [(0, 1.45), (.04, 1.62), (.34, 1.62), (.42, 1.45), (.60, .9), (.66, .1)], brass, 28)
for s in (1, -1):
    arc = [V((1.42 * sin(radians(a)) * s, -1.42 * cos(radians(a)), 0)) for a in (52, 64, 76, 90, 105)]
    rows = [[DOOR + q + UP * z for q in arc] for z in (0, 2.45)]
    join(rows, window, 5, cap=False, wrap=False)
    join([r for r in rows[::-1]], window, 5, cap=False, wrap=False)
    rod(DOOR + arc[0], DOOR + arc[0] + UP * 2.45, .10, brass, 8)
for k in range(13):
    a = radians(-84 + 14 * k)
    ball(DOOR + V((1.68 * sin(a), -1.68 * cos(a), 2.62)), .10, bulb, 7, 5)
with moved(place(0, KY0 - .42, 12.62, rx=0)):                     # his own plate, now with a better address
    box(O, (1.55, .12, 1.30), navy, .03)
    sticker((0, -.07, 0), F, 1.49, 1.24, plate, k=.08)
for s in (1, -1): rod((s * .5, KY0 - .4, 12.6), (s * .5, KY0, 12.6), .06, brass, 6)
cp = catmull([DOOR + V((0, -1.2, .0)), DOOR + V((0, -1.72, -.02)), skin(0, radians(34), .16), skin(0, radians(22), .16), skin(0, radians(11), .15), skin(0, radians(7.5), .15)], 3)
rows = [[p + X * (.62 * (2 * i / 4 - 1)) for i in range(5)] for p in cp]
join(rows[::-1], carpet, 5, cap=False, wrap=False)
for k in (1, 4): rod(cp[k * 2] - X * .72 + UP * .03, cp[k * 2] + X * .72 + UP * .03, .04, brass, 6)
# the sign on the roof
SG = V((0, KY0 + .7, 23.55))
for s in (1, -1):
    for x in (.8, 1.9): rod((s * x, KY0 + 2.2, FLOORS[5]), (s * x, KY0 + .85, 24.0), .07, iron, 6)
    for x in (.8, 1.9): rod((s * x, KY0 + .85, FLOORS[5]), (s * x, KY0 + .85, 24.4), .07, iron, 6)
box(SG, (4.9, .24, 2.75), navy, .06)
sticker(SG + F * .13, F, 4.55, 2.5, hotel, k=.05)
for k in range(15): [ball(SG + V((-2.45 + .35 * k, -.10, z)), .105, bulb, 7, 5) for z in (1.36, -1.36)]
for k in range(1, 8): [ball(SG + V((x, -.10, -1.36 + .34 * k)), .105, bulb, 7, 5) for x in (-2.45, 2.45)]
for s in (1, -1):                                                 # flags, because it is grand
    rod((s * 4.2, KY0 + .3, FLOORS[5]), (s * 4.2, KY0 + .3, 24.6), .06, brass, 6)
    ball((s * 4.2, KY0 + .3, 24.65), .13, brass, 8, 5)
    r_ = [[V((s * (4.24 + .22 * i), KY0 + .3 + .10 * sin(i * 1.1), 24.5 - (0 if j else .75) - .03 * i)) for i in range(6)] for j in range(2)]
    if s < 0: r_ = r_[::-1]
    join(r_, mint, 6, cap=False, wrap=False)
    join([[p + V((0, .02, 0)) for p in r] for r in r_[::-1]], mint, 6, cap=False, wrap=False)
done('P6_Hotel', HOUSE, 'HC_House')
rod(DOOR, DOOR + UP * 2.4, .09, brass, 8)
for k in range(4):
    a = tau * k / 4 + .5
    d = V((sin(a), -cos(a), 0))
    nn = d.cross(UP)
    for q in (.06, 1.28): rod(DOOR + d * q + UP * .06, DOOR + d * q + UP * 2.36, .05, brass, 6)
    for z in (.08, 1.05, 2.34): rod(DOOR + d * .06 + UP * z, DOOR + d * 1.28 + UP * z, .05, brass, 6)
    for z0_, z1_ in ((.12, 1.0), (1.1, 2.3)): slab(DOOR + d * .67 + UP * (z0_ + z1_) / 2, d, UP, d.cross(UP), rect(1.12, z1_ - z0_), .03, window)
done('P6_Door', DOOR, 'HC_House')
CH = [(-4.5, 1.7, 20.95), (-5.6, 1.7, 20.95), (-6.7, 1.3, 20.55), (-7.4, .3, 19.6), (-7.6, -.9, 18.6), (-7.6, -1.9, 18.1)]
cp = catmull(CH, 4)
pipe(cp, [.80] * (len(cp) - 2) + [.86, .98], steel, 16, cap=False, colors=lambda i, j: steel if j % 4 else mintdark)
pipe(cp[::-1], [.92, .80] + [.74] * (len(cp) - 2), navy, 12, cap=False)
ring(cp[-1], cp[-1] - cp[-2], .95, .10, mintdark, 20, 6)
ring((-4.55, 1.7, 20.95), X, .84, .14, brass, 20, 6)
rod((-7.5, -.4, 18.05), (-4.5, 0, 16.2), .09, iron, 6)
rod((-6.9, .9, 19.2), (-4.5, 1.2, 17.6), .09, iron, 6)
with moved(place(-7.6, -2.05, 17.35, rz=0)):                      # somebody's shorts got stuck
    slab(O, X, UP, F, [(-.42, .45), (.42, .45), (.52, -.35), (.08, -.35), (0, 0), (-.08, -.35), (-.52, -.35)], .10, orange, .03)
    slab((.0, 0, .40), X, UP, F, rect(.88, .14), .13, mint, .02)
done('P6_Chute', HOUSE, 'HC_House')
ropes('hotel', round_chimney('hotel', KX + .20, KY0 - .20, KY1 + .20), (10.4, 13.4))
