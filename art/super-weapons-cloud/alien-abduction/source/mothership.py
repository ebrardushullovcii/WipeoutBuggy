"""The mothership: a flying upright vacuum cleaner, and the alien's mother at the wheel.

The saucer hovers, the nozzle runs a bathtub whirlpool backwards, up out of the ground, and the dust bag on the handle fills with surfers.
Ground is z = 0. One unit is one metre, she looks along -Y.
"""

HOVER = 8.0                          # height of the saucer's bumper
MOUTH = HOVER - 2.95                 # where the whirlpool ends in the nozzle
MUM = V((-.35, .10, HOVER))          # she sits a little to one side, the vacuum's handle is on the other
HEAD = MUM + V((0, 0, 4.75))
NECK = MUM + V((0, .05, 3.15))
GRIP = V((2.95, -.10, HOVER + 4.05))
CATCH, JUNK, STREAMS = 8, 3, 3
TURNS = 1.15                         # how far one stream winds round on its way up


def funnel(z):
    """Radius of the whirlpool: wide on the ground, narrow in the nozzle."""
    t = max(0, min(1, z / MOUTH))
    return 1.18 + 3.3 * (1 - t) ** 1.45


# ------------------------------------------------------------------ the saucer
def hull(b):
    b.bone = 'ship'
    with b.at((0, 0, HOVER)):
        turned(b, [(4.98, -.42), (4.55, -.72), (3.9, -1.02), (3.1, -1.28), (2.3, -1.46), (1.62, -1.56)], 'under', 40)
        turned(b, [(4.98, -.42), (5.20, -.36), (5.33, -.20), (5.36, .02), (5.30, .24), (5.14, .38), (4.92, .43)], 'rim', 40)
        turned(b, [(4.92, .43), (4.5, .60), (3.9, .86), (3.3, 1.06), (2.75, 1.18), (2.38, 1.24)], 'hull', 40)
        b.ring((0, 0, 1.25), 2.32, .15, 'gold', 28, 6)
        b.lathe([(2.24, 1.28), (2.05, .75), (0, .70)], 'navy', 20, cap=False)
        b.ring((0, 0, -.42), 5.0, .075, 'gold', 36, 5)
        # lace round the edge, like on a lampshade
        n = 28
        for i in range(n):
            t = tau * (i + .5) / n
            o = V((sin(t), -cos(t), 0)); u = V((cos(t), sin(t), 0)); w = tau * 4.9 / n / 2
            if abs(i + .5 - n) < 3.4 or i + .5 < 3.4:
                continue             # the name plate hangs here
            arc = [(-w * .98, .10), (w * .98, .10), (w * .98, -.10)] + [(w * .98 * cos(q), -.10 - .46 * sin(q)) for q in [pi * k / 6 for k in range(1, 6)]] + [(-w * .98, -.10)]
            M = frame(u, (Z - o * .22).normalized(), u.cross((Z - o * .22).normalized()), o * 4.93 + Z * -.50)
            b.prism(arc, .07, ('lace', 'hotpink')[i % 2], 'gold', 0, M)
            b.mat = 'glow'; b.ball(M @ V((0, -.55, 0)), .115, ('glowgold', 'glowpink')[i % 2], 6, 3); b.mat = 'paint'
        # lamps on the deck
        b.mat = 'glow'
        for i in range(12):
            t = tau * (i + .5) / 12
            b.ball((4.72 * sin(t), -4.72 * cos(t), .56), (.19, .19, .15), ('glowgold', 'glowpink', 'glowteal', 'glowwhite')[i % 4], 8, 4, z0=.35)
        b.mat = 'paint'
        # portholes with curtains, on a low cabin wall
        for i in range(8):
            t = tau * (i + .5) / 8
            o = V((sin(t), -cos(t), 0)); d = (o + Z * 1.6).normalized()
            p = o * 3.02 + Z * 1.14
            b.ring((0, 0, 0), .40, .08, 'gold', 14, 5, M=aim(p, d))
            b.disc(p + d * .03, d, .39, 'window', 14, up=o * -1 if d.z > .9 else Z, bulge=.09)
        # the front: name plate, two headlamps, an egg-shaped bumper horn
        plate = [(x, z) for x, z in rounded(3.7, .92, .22)]
        b.prism(plate, .14, 'gold', 'gold', .03, FRONT((0, -5.36, -.12)) @ T(r=(6, 0, 0)))
        b.prism([(x * .965, z * .90) for x, z in plate], .06, 'sign', 'navy', .0, FRONT((0, -5.45, -.12)) @ T(r=(6, 0, 0)), art=('sign', -1.785, -.415, 1.785, .415))
        for s in (-1, 1):
            t = radians(s * 30); d = V((sin(t), -cos(t), -.10)).normalized(); p = d * 5.22 + Z * .55
            with b.on(aim(p, d)):
                b.lathe([(.0, -.42), (.30, -.36), (.50, -.10), (.56, .12), (.60, .18), (.56, .24), (.48, .20)], ['navy', 'navy', 'chrome', 'chrome', 'chrome', 'chrome'], 16)
                b.mat = 'glow'; b.lathe([(.50, .16), (.36, .27), (.18, .33), (0, .35)], 'glowwhite', 16, cap=False); b.mat = 'paint'
        # number and gauge
        for t in (radians(62), radians(-62)):
            d = V((sin(t), -cos(t), .25)).normalized(); b.disc(V((sin(t) * 5.37, -cos(t) * 5.37, .02)), V((sin(t), -cos(t), .1)), .40, 'five', 18, bulge=.02)


def rounded(w, h, r, n=5):
    return [(sx * (w / 2 - r) + r * cos(a), sy * (h / 2 - r) + r * sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [radians(a0 + 90 * k / n) for k in range(n + 1)]]


def nozzle(b):
    b.bone = 'nozzle'
    with b.at((0, 0, HOVER)):
        b.lathe([(1.70, -1.50), (1.78, -1.58), (1.70, -1.68), (1.30, -1.72)], ['gold', 'gold', 'navy'], 24, cap=False)
        ribs = [(1.30, -1.70)]
        for i in range(4):
            z = -1.74 - .17 * i; ribs += [(1.36, z - .02), (1.36, z - .09), (1.18, z - .12), (1.18, z - .15)]
        b.lathe(ribs[::-1], ['navy' if (i + 2) % 4 > 1 else 'grey' for i in range(len(ribs))], 20, cap=False)
        turned(b, [(1.98, -3.02), (1.90, -2.86), (1.66, -2.62), (1.36, -2.46), (1.18, -2.40)], 'nozzle', 28)
        b.lathe([(1.98, -3.02), (2.06, -3.05), (2.06, -3.16), (1.94, -3.18), (1.84, -3.08), (1.50, -2.80), (1.05, -2.55), (0, -2.5)], ['rubber', 'rubber', 'rubber', 'rubber', 'hotpink', 'navy', 'ink'], 28, cap=False)
        # bristles
        for i in range(20):
            t = tau * i / 20; p = V((2.0 * sin(t), -2.0 * cos(t), -3.10)); b.tube([p, p + V((sin(t) * .07, -cos(t) * .07, -.24))], [.075, .105], 'cream' if i % 2 else 'wood', 4)
        # the drain inside: chrome ring and cross
        b.ring((0, 0, -2.72), 1.22, .09, 'chrome', 18, 5)
    # the plug on its chain, still swinging
    top = V((-1.62, -1.02, HOVER - 2.78))
    for i in range(7):
        b.bone = 'chain_1' if i < 4 else 'chain_2'
        c = top - Z * (.12 + .275 * i)
        b.ring((0, 0, 0), (.150, .085), .036, 'chrome', 7, 4, M=frame(Z, X if i % 2 else Y, Z.cross(X if i % 2 else Y), c))
    b.bone = 'chain_2'; c = top - Z * 2.22
    b.lathe([(0, -.56), (.36, -.56), (.41, -.50), (.52, -.10), (.55, -.07), (.55, .02), (.49, .06), (.14, .06), (.12, .13), (0, .14)], ['rubber', 'rubber', 'rubber', 'coral', 'coral', 'coral', 'rubber', 'chrome', 'chrome'], 16, Matrix.Translation(c))


# ------------------------------------------------------------------ the vacuum: handle, switch and dust bag
def bag_axis(t):
    """Middle line of the bag from its port on the deck (0) to the clip on the handle (1)."""
    return V((3.78 + .42 * sin(pi * t) - .42 * t, .62 - .12 * t, HOVER + 1.02 + 3.65 * t))


BAG_R = [(0, .42), (.06, .62), (.16, 1.02), (.32, 1.30), (.50, 1.34), (.68, 1.16), (.84, .82), (.94, .52), (1, .40)]


def vacuum(b):
    b.bone = 'handle'
    foot = V((2.85, .35, HOVER + 1.05)); top = V((3.02, -.02, HOVER + 4.75))
    b.lathe([(.56, -.05), (.56, .14), (.42, .24), (.26, .28)], ['gold', 'navy', 'navy'], 20, Matrix.Translation(foot))
    b.tube([foot, foot.lerp(top, .55), top], [.15, .13, .12], 'chrome', 12)
    for t in (.16, .52): b.lathe([(.17, -.11), (.21, -.08), (.21, .08), (.17, .11)], 'coral', 14, aim(foot.lerp(top, t), top - foot), cap=False)
    # grip: a loop she can hold on to, with the switch
    loop = [top + V(p) for p in ((0, 0, -.05), (-.10, -.18, .42), (.02, -.30, .92), (.38, -.14, 1.12), (.62, .12, .84), (.50, .16, .34), (.16, .08, .0))]
    b.tube(loop, [.15, .17, .17, .17, .16, .14, .12], 'navy', 9, sm=3, ends=True)
    b.box((.42, .34, .62), 'coral', .08, aim(top + V((.02, .05, -.36)), top - foot)); b.disc(top + V((.0, -.14, -.36)), (0, -1, .02), .155, 'glowgold' if 0 else 'yellow', 12, bulge=.06)
    # bag
    n, rows, ws = 32, [], []
    for i in range(19):
        t = i / 18; c = bag_axis(t); r = interp(BAG_R, t)
        d = (bag_axis(min(1, t + .04)) - bag_axis(max(0, t - .04))).normalized(); u = (X - d * X.dot(d)).normalized(); w = d.cross(u)
        rows.append((c, u * r, w * r * .86)); ws.append(blend(t, [('bag_1', .16), ('bag_2', .50), ('bag_3', .86)]))
    lumps = [(7, .30, .15), (20, .43, .14), (11, .69, .16)]     # knees, elbows and boards push from inside

    def cloth(i, a, dd):
        t = i / 18; th = atan2(a, -dd); k = 1 + .030 * sin(9 * th + 5 * t) * sin(pi * t) + .025 * sin(4 * th - 9 * t) * sin(pi * t)
        for j, tc, h in lumps:
            dt = (th - tau * j / n + pi) % tau - pi; k += h * exp(-(dt / .27) ** 2 - ((t - tc) / .085) ** 2)
        return a * k, dd * k
    b.loft(rows, 'bag', n, True, ws=ws, ring=cloth, uv=lambda u, v: (u, .02 + .96 * v), phase=n / 2)
    # port on the deck, clip at the top, a zip down the front seam, the patch and a dial
    b.bone = 'ship'; b.lathe([(.66, -.22), (.70, -.02), (.60, .10), (.46, .16)], ['navy', 'gold', 'gold'], 20, aim(bag_axis(0), bag_axis(.06) - bag_axis(0)))
    b.bone = 'bag_3'; e = bag_axis(1); b.box((1.02, .30, .24), 'gold', .06, T(e + V((-.06, 0, .06)), (0, 5, 0))); b.tube([e + V((-.40, .05, .08)), top + V((.02, .04, -.12))], .07, 'navy', 7)
    for s in (-1, 1):                     # two boards did not fit
        with b.on(T(e + V((.14 + s * .20, .10, .05)), (6 * s, 13 * s + 6, 14 * s))):
            o = [(.27 * sin(q) * (1 - .12 * cos(q)), .98 * cos(q)) for q in [tau * k / 16 for k in range(16)]]
            b.prism(o, .10, 'board1' if s < 0 else 'board2', 'cream', 0, FRONT((0, 0, .62)), art=('board1' if s < 0 else 'board2', -.32, -1.0, .32, 1.0))
    # patch and gauge follow the cloth
    for region, t, th, size, bone in (('patch', .52, 2, .86, 'bag_2'), ('gauge', .16, 10, .36, 'bag_1')):
        q = radians(th); r = interp(BAG_R, t); d = V((sin(q), -cos(q) * .86, 0)); p = bag_axis(t) + d * r; nrm = V((sin(q) * .86, -cos(q), .0)).normalized(); b.bone = bone
        if region == 'gauge':
            b.lathe([(size * 1.18, -.18), (size * 1.18, .02), (size, .08)], 'chrome', 20, aim(p + nrm * .06, nrm), cap=False); b.disc(p + nrm * .11, nrm, size, 'gauge', 20, bulge=.03)
        else:
            sheet(b, p + nrm * .11, nrm, size, r, region)


def sheet(b, p, nrm, size, r, region, n=4):
    """A square piece of cloth that bends round the bag."""
    u = Z.cross(nrm).normalized(); v0, f0 = len(b.v), len(b.f); G = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            x, z = (i / n - .5) * size * 1.25, (j / n - .5) * size * 1.25
            row.append(b.vt(p + u * x + Z * z - nrm * (x * x / (2 * r) + z * z / (2 * r * 2.0)) + nrm * .06 * (1 - max(abs(i / n - .5), abs(j / n - .5)) * 2)))
        G.append(row)
    for j in range(n):
        for i in range(n): b.fc([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], region, [(i / n, j / n), ((i + 1) / n, j / n), ((i + 1) / n, (j + 1) / n), (i / n, (j + 1) / n)])
    b.close(v0, f0, nrm)


# ------------------------------------------------------------------ Mum
FACE = [(-1.66, 0), (-1.60, .55), (-1.42, 1.02), (-1.10, 1.46), (-.70, 1.80), (-.25, 1.99), (.20, 2.02), (.65, 1.92), (1.05, 1.66), (1.38, 1.22), (1.58, .66), (1.64, 0)]
DEPTH = .88


def head_y(x, z):
    """Front of her face at x and z, both measured from the middle of the head."""
    r = interp(FACE, z)
    return -DEPTH * sqrt(max(.02, r * r - x * x))


LIDS = HEAD + V((0, head_y(.80, .30) + .16, .32))     # the axis through both eyes, so the lids roll shut


def mum_body(b):
    b.bone = 'mum'
    with b.on(Matrix.Translation(MUM)):
        rows = [(.70, 1.50, 1.20), (1.15, 1.52, 1.24), (1.7, 1.50, 1.20), (2.2, 1.46, 1.08), (2.6, 1.30, .92), (2.9, .98, .74), (3.08, .66, .58)]
        f0 = len(b.f); b.loft([((0, .05 * i, z), X * x, Y * y) for i, (z, x, y) in enumerate(rows)], 'gown', 24, uv=lambda u, v: ((u * 3) % 1, v * .98), phase=12, cap=False); tidy_tiles(b, f0)
        # collar: two soft rolls that cross on her chest, and a belt
        for s in (-1, 1): b.tube([(s * .78, .42, 3.12), (s * .92, -.12, 3.02), (s * .66, -.80, 2.62), (s * .16, -1.12, 2.02), (-s * .24, -1.02, 1.40)], [(.17, .20), (.21, .25), (.21, .26), (.17, .25), (.10, .22)], 'lace', 8, sm=2, ends=True)
        b.tube([(1.55 * sin(t), .12 - 1.27 * cos(t), 1.42) for t in [tau * i / 20 for i in range(20)]], [(.13, .10)] * 20, 'hotpink', 6, closed=True, up=Z)
        for s in (-1, 1): b.tube([(-.55, -1.32, 1.42), (-.55 + s * .30, -1.52, 1.60 if s > 0 else 1.54), (-.55 + s * .42, -1.46, 1.36), (-.55, -1.34, 1.40)], [.07, .10, .10, .06], 'hotpink', 7, sm=2, ends=True)
        b.ball((-.55, -1.38, 1.42), (.13, .11, .13), 'hotpink', 9, 6)
        b.tube([(0, .10, 2.85), (0, .06, 3.25), (0, .02, 3.6)], [.55, .50, .58], 'alien', 14)
        # a string of little planets
        for i in range(9):
            t = radians(-76 + 19 * i); c = ('glowteal', 'yellow', 'hotpink', 'aqua')[i % 4]; b.ball((.74 * sin(t), .02 - .74 * cos(t), 3.17 - .12 * cos(t)), .145, c, 7, 4)


def mum_head(b):
    b.bone = 'head'
    with b.on(Matrix.Translation(HEAD)):
        b.loft([((0, 0, z), X * r, Y * r * DEPTH) for z, r in FACE], 'skin', 32, uv=lambda u, v: (u, v), phase=16)
        # ears
        for s in (-1, 1):
            b.tube([(s * 1.86, .05, -.10), (s * 2.22, .10, .10), (s * 2.52, .16, .46)], [(.34, .20), (.30, .15), (.06, .05)], 'alien', 10, sm=3, ends=True, up=-Y)
            b.tube([(s * 2.02, -.10, -.02), (s * 2.24, -.04, .12), (s * 2.40, .02, .30)], [(.17, .06), (.15, .05), (.03, .02)], 'aliendk', 7, sm=2, ends=True, up=-Y)
        # eyes with heavy blue lids and lashes
        for s in (-1, 1):
            r = (.62, .70) if s < 0 else (.56, .63)
            c = V((s * .80, head_y(s * .80, .30) + .16, .32)); d = V((s * .34, -1, -.10)).normalized()
            b.bone = 'head'; b.eye(c, r, d, look=(-.06 * s, -.12), art='eye', n=20, flat=.60, z=.92)
            b.bone = 'lids'; b.lid(c, r, d, Z, 'shadow', .52 if s < 0 else .34, roll=(13 if s > 0 else -4), n=16)
            x_ = d.cross(Z).normalized() * -1; x_ = V((s * abs(x_.x), x_.y * (1 if x_.x * s > 0 else -1), 0))
            for k in range(3):
                a = radians(26 + 20 * k); p = c + x_ * r[0] * 1.06 * cos(a) + Z * r[1] * (.42 + .55 * sin(a)) + d * .22
                q = x_ * cos(a) + Z * sin(a) * .9; b.tube([p, p + q * .22 + d * .10, p + q * .44 + Z * .10 + d * .10], [.06, .05, .008], 'ink', 5, sm=2)
        # one eyebrow is asking a question
        f = lambda x, z: V((x, head_y(x, z) - .20, z))
        b.bone = 'brow_R'; b.tube([f(-.20, 1.08), f(-.56, 1.34), f(-1.00, 1.38), f(-1.44, 1.02)], [(.08, .10), (.12, .16), (.11, .14), (.02, .03)], 'hairdk', 8, sm=2, ends=True)
        b.bone = 'brow_L'; b.tube([f(.20, .84), f(.56, 1.02), f(.98, 1.12), f(1.38, .98)], [(.09, .12), (.13, .17), (.11, .14), (.02, .03)], 'hairdk', 8, sm=2, ends=True)
        # beauty spot, and the mouth in the middle of a sentence
        b.bone = 'head'; b.ball((.98, head_y(.98, -.62) - .01, -.62), (.075, .05, .075), 'aliendk', 8, 5)
        b.bone = 'mouth'
        tilt = lambda u: .10 * (u - .5)
        patch(b, lambda u: ((u - .5) * 1.66 - .06, -.60 + tilt(u) - .12 * (2 * u - 1) ** 2), lambda u: ((u - .5) * 1.52 - .06, -.74 + tilt(u) - .62 * (max(0, 1 - (2 * u - 1) ** 2)) ** .60), lambda x, z: head_y(x, z) - .05 - .05 * (z < -1.0), 'nag', 14, 5, side='aliendk', depth=.055)


def curler(b, p, axis, up, length=1.12, r=.34, n=12):
    """A plastic tube with a strand of hair wound round it and a pin."""
    axis, up = V(axis).normalized(), V(up).normalized(); M = aim(p, axis, up); w = length * .31
    for s in (-1, 1):
        end = [(r * .72, length / 2 - .05), (r * 1.02, length / 2), (r * 1.02, length / 2 - .10), (r * .98, w)]
        b.lathe([(q, s * z) for q, z in end], ['hotpink', 'hotpink', 'curler'], n, M, uv=lambda u, v: (u, v), cap=False)
        b.disc(M @ V((0, 0, s * (length / 2 - .05))), axis * s, r * .74, 'ink', n)
    b.lathe([(r * 1.02, -w * 1.2), (r * 1.26, -w * .95), (r * 1.33, -w * .62), (r * 1.18, -w * .33), (r * 1.33, 0), (r * 1.18, w * .33), (r * 1.33, w * .62), (r * 1.26, w * .95), (r * 1.02, w * 1.2)], 'hair', n, M, uv=lambda u, v: (v, (u * 2) % 1 if u < 1 else 1), cap=False)
    b.tube([M @ V((r * .55, r * 1.26, -length * .30)), M @ V((r * .10, r * 1.42, length * .34))], .042, 'gold', 4); b.ball(M @ V((r * .08, r * 1.43, length * .37)), .085, 'yellow', 6, 4)


def mum_hair(b):
    b.bone = 'hair'
    with b.on(Matrix.Translation(HEAD)):
        # smooth hair under the curlers, with a hairline high above the eyebrows
        rows = []
        for z, r, y in ((-.55, 1.70, .52), (-.2, 1.98, .42), (.30, 2.10, .30), (.80, 2.02, .16), (1.12, 1.76, .06), (1.44, 1.30, .02), (1.66, .72, .0), (1.72, .0, .0)): rows.append(((0, y, z), X * r, Y * r * DEPTH))
        f0 = len(b.f); b.loft(rows, 'hair', 24, uv=lambda u, v: ((u * 6) % 1, v), cap=False, ring=lambda i, a, d: (a, d if d > 0 else d * (.36, .36, .36, .36, .62, .90, 1, 1)[i])); tidy_tiles(b, f0)
        dome = lambda x, y, k=1.: V((x, y, 1.70 * sqrt(max(0, 1 - (x / 2.12) ** 2 - (y / 1.95) ** 2)))) * k
        up = lambda p: V((p.x / 2.12 ** 2, p.y / 1.95 ** 2, p.z / 1.7 ** 2)).normalized()
        for y, xs, l in ((-.66, (-1.06, .0, 1.06), 1.02), (.18, (-1.22, .0, 1.22), 1.12), (1.06, (-.58, .58), 1.06)):
            for x in xs:
                p = dome(x, y); q = up(p); ax = (X - q * X.dot(q)).normalized(); curler(b, p + q * .24, ax, q, l, .32 if y > -.5 else .30)
        for s in (-1, 1):                # one over each ear
            p = V((s * 1.98, .42, .62)); q = V((s, .15, .25)).normalized(); curler(b, p + q * .12, (Y * .25 + Z).normalized(), q, .92, .29)
    # antennae come out between the curlers. Of course they have curlers too
    for s, bone in ((-1, 'antenna_R'), (1, 'antenna_L')):
        b.bone = bone; h = HEAD + V((s * .56, -.52, 1.55))
        b.tube([h, h + V((s * .12, -.05, .75)), h + V((s * .42, -.10, 1.20))], [.095, .075, .065], 'alien', 7, sm=2)
        b.mat = 'glow'; b.ball(h + V((s * .50, -.11, 1.34)), .23, 'glowpink' if s < 0 else 'glowteal', 10, 7); b.mat = 'paint'


def glove_hand(b, M, pointing):
    """A yellow rubber glove, palm along local +Z, fingers curl towards local -Y."""
    with b.on(M):
        b.lathe([(.30, -.62), (.44, -.60), (.47, -.50), (.42, -.42), (.33, -.38), (.30, -.10)], ['glovedk', 'glovedk', 'glovedk', 'glove', 'glove'], 12, cap=False)
        b.ball((0, 0, .16), (.40, .27, .42), 'glove', 10, 6)
        for i in range(4):
            x = -.27 + .18 * i
            if pointing and i == 0:
                b.tube([(x, 0, .42), (x - .02, .02, .82), (x - .03, .0, 1.24)], [.135, .125, .105], 'glove', 8, sm=1, ends=True)
            elif pointing:
                b.tube([(x, -.02, .42), (x, -.26, .66), (x, -.46, .44), (x, -.34, .20)], [.13, .125, .12, .10], 'glove', 7, sm=1, ends=True)
            else:
                b.tube([(x, .02, .40), (x, -.10, .68), (x, -.40, .66), (x, -.50, .38)], [.13, .13, .125, .10], 'glove', 7, sm=1, ends=True)
        b.tube([(-.26, -.10, .02), (-.44, -.30, .22), (-.18, -.50, .40)] if pointing else [(-.30, -.06, .05), (-.40, -.34, .22), (-.18, -.52, .36)], [.15, .135, .10], 'glove', 7, sm=1, ends=True)


SHOULDER = {1: MUM + V((1.24, .10, 2.55)), -1: MUM + V((-1.24, .10, 2.55))}
ELBOW = {1: MUM + V((2.20, -1.20, 2.62)), -1: MUM + V((-2.75, -.55, 2.10))}
WRIST = {1: GRIP + V((-.52, -.62, -.38)), -1: MUM + V((-3.18, -1.25, 3.72))}


def mum_arms(b):
    for s, side in ((-1, 'R'), (1, 'L')):
        a, e, w = SHOULDER[s], ELBOW[s], WRIST[s]
        b.bone = 'arm_' + side
        m = a.lerp(e, .62)
        b.tube([a - (e - a) * .16, a.lerp(e, .3), m], [.50, .52, .56], 'gown', 14, uv=lambda u, v: (u, v * .5)); b.ring((0, 0, 0), .52, .13, 'lace', 14, 6, M=aim(m, e - a))
        c, d = (e - a).normalized(), (w - e).normalized(); up_, fore = 'arm_' + side, 'fore_' + side
        b.tube([m - c * .1, e - c * .42, e - c * .15, e + d * .15, e + d * .42, w], [.30, .30, .32, .32, .30, .25], 'alien', 10, ws=[up_, up_, {up_: .7, fore: .3}, {up_: .3, fore: .7}, fore, fore]); b.bone = fore
        if s < 0:
            glove_hand(b, aim(w + d * .40, V((.10, -.10, 1)), V((-.25, 1, 0))), True)
        else:
            glove_hand(b, aim(w + d * .40, d, V((.15, -1, .1))), False)


# ------------------------------------------------------------------ the whirlpool that runs upwards
def streams(b):
    b.mat = 'water'; n = 8
    for k in range(STREAMS):
        rows, ws, steps = [], [], 25
        for i in range(steps + 1):
            t = i / steps; z = -.35 + (MOUTH + .38) * t; r = funnel(z); a = tau * (k / STREAMS + TURNS * t ** .82); o = V((sin(a), -cos(a), 0))
            slope = V((o.x * (funnel(z + .1) - funnel(z - .1)) / .2, o.y * (funnel(z + .1) - funnel(z - .1)) / .2, 1)).normalized(); out = (o - slope * o.dot(slope)).normalized()
            w = (.66 - .32 * t) * (.06 + .94 * smoothstep(0, .16, t)); rows.append((o * r + Z * z, slope * w, out * (.17 - .08 * t) * (.15 + .85 * smoothstep(0, .10, t)))); ws.append(wind_weight(z))
        b.loft(rows, 'WATER', n, True, ws=ws, uv=lambda u, v: (v * 3.2, max(.03, min(.975, .5 + .5 * sin(tau * u)))))
    b.mat = 'paint'
    rnd = random.Random(5)
    for k in range(STREAMS):                # foam on the crest and drops flung off it
        for i in range(5):
            t = .05 + .17 * i; z = -.35 + (MOUTH + .55) * t; a = tau * (k / STREAMS + TURNS * t ** .82) + .10; r = funnel(z) * 1.02; w = (.66 - .32 * t); q = rnd.uniform(.17, .27) * (1 - .4 * t)
            b.ball((r * sin(a), -r * cos(a), z + w * .95), (q * 1.4, q * 1.4, q), 'foam' if i % 3 else 'soap', 7, 4)
        for i in range(5):
            t = rnd.uniform(.05, .8); z = MOUTH * t; a = rnd.uniform(0, tau); r = funnel(z) * rnd.uniform(1.12, 1.34); q = rnd.uniform(.06, .13); b.ball((r * sin(a), -r * cos(a), z), (q, q, q * 1.35), 'aqua' if i % 2 else 'soap', 5, 4)


WINDS = [('wind_1', .8), ('wind_2', 2.6), ('wind_3', 4.8)]
def wind_weight(z): return blend(z, WINDS)


def swirl(b):
    """Foam arms on the ground that show how far she reaches: 8 m."""
    b.bone = 'ground'
    for k in range(6):
        P_, q = [], []
        for i in range(10):
            t = i / 9; r = 7.95 - 4.1 * t ** .9; a = tau * k / 6 + 1.25 * t; e = sin(pi * min(1, .06 + .94 * t)) ** .7; P_.append((r * sin(a), -r * cos(a), .10)); q.append((.22 * e + .015, .15 * e + .015))
        b.tube(P_, q, 'foam' if k % 2 else 'soap', 6, up=Z)
    for i in range(13):
        a = tau * i / 13; r = 4.35 + .3 * sin(i * 2.7); q = .30 + .16 * abs(sin(i * 1.9)); b.ball((r * sin(a), -r * cos(a), q * .5), (q * 1.15, q * 1.15, q), 'foam', 7, 4)


def junk(b):
    """What else was lying on the beach. Each thing sits at its own bone."""
    b.bone = 'junk_1'                       # a cool box
    with b.on(Matrix.Translation(JUNK_AT[0]) @ T(r=(18, -24, 30))): b.box((.95, .62, .58), 'coral', .08); b.box((1.0, .67, .17), 'cream', .05, T((0, 0, .33))); b.tube([(-.36, 0, .40), (-.30, 0, .64), (.30, 0, .64), (.36, 0, .40)], .045, 'navy', 6, sm=2); b.disc((0, -.315, -.03), -Y, .20, 'five', 14)
    b.bone = 'junk_2'                       # a flip-flop
    with b.on(Matrix.Translation(JUNK_AT[1]) @ T(r=(60, 20, -30))):
        o = [(.30 * sin(t) * (1.12 if cos(t) > 0 else .92), .66 * cos(t)) for t in [tau * i / 18 for i in range(18)]]; b.prism(o, .16, 'yellow', 'teal', .03)
        for s in (-1, 1): b.tube([(0, .34, .08), (s * .17, .12, .24), (s * .27, -.14, .08)], .05, 'hotpink', 7, sm=2)
    b.bone = 'junk_3'                       # a parasol
    with b.on(Matrix.Translation(JUNK_AT[2]) @ T(r=(-28, 34, 0))):
        b.tube([(0, 0, -1.15), (0, 0, .62)], .05, 'cream', 7); b.lathe([(1.02, .10), (.80, .36), (.45, .55), (0, .64)], lambda i, j: ('coral', 'cream')[(j // 2) % 2], 16, cap=False); b.lathe([(1.0, .09), (.45, .48), (0, .58)], 'pink', 16, cap=False); b.ball((0, 0, .68), .075, 'gold', 7, 5)


BIG = 2.2                             # how much a caught surfer swells once he is above the crowd


def path(p, i):
    """Surfer i on his way up. p runs from 0 on the ground to 1 in the nozzle. Gives place, turn and size.
    He shoots up out of the crowd, goes round once in the open air between the whirlpool and the saucer's edge, and is then slurped in from the side.
    He turns with the water, between the junk (JUNK_AT). Every other surfer starts on the opposite side, so the big ones are not next to each other and each side always shows some."""
    k = keys(p, [(0, 1), (.20, BIG), (.62, BIG), (.88, .30), (.97, .20)])
    middle = keys(p, [(0, .8), (.24, 3.3), (.62, 4.75), (.88, MOUTH - .75), (1, MOUTH - .2)])
    r = keys(p, [(0, 4.7), (.24, 5.3), (.60, 5.0), (.93, .7), (1, 0)]); a = -tau * p + pi * i + radians(22.5)
    return V((r * sin(a), -r * cos(a), middle - .5 * k)), a, k          # the game lifts him by half a metre, times his size


JUNK_AT = [V((r * sin(a), -r * cos(a), z)) for r, a, z in ((3.9, radians(-45), 1.1), (2.9, radians(90), 2.4), (2.7, radians(225), 3.5))]


def mothership():
    root = empty('Mothership')
    bones = {'root': ((0, 0, 0), None), 'ground': ((0, 0, 0), 'root'), 'ship': ((0, 0, HOVER), 'root'), 'nozzle': ((0, 0, HOVER - 1.6), 'ship'), 'chain_1': ((-1.62, -1.02, HOVER - 2.78), 'nozzle'), 'chain_2': ((-1.62, -1.02, HOVER - 3.86), 'chain_1'),
             'handle': ((2.85, .35, HOVER + 1.05), 'ship'), 'bag_1': (bag_axis(.10), 'ship'), 'bag_2': (bag_axis(.50), 'ship'), 'bag_3': (bag_axis(.96), 'handle'),
             'mum': (MUM + V((0, 0, .9)), 'ship'), 'head': (NECK, 'mum'), 'lids': (LIDS, 'head'), 'brow_R': (HEAD + V((-.8, -1.5, 1.3)), 'head'), 'brow_L': (HEAD + V((.8, -1.5, 1.05)), 'head'), 'mouth': (HEAD + V((-.06, -1.5, -.62)), 'head'),
             'hair': (HEAD + V((0, 0, 1.2)), 'head'), 'antenna_R': (HEAD + V((-.56, -.52, 1.55)), 'head'), 'antenna_L': (HEAD + V((.56, -.52, 1.55)), 'head'),
             'arm_R': (SHOULDER[-1], 'mum'), 'fore_R': (ELBOW[-1], 'arm_R'), 'arm_L': (SHOULDER[1], 'mum'), 'fore_L': (ELBOW[1], 'arm_L')}
    for n, z in WINDS: bones[n] = ((0, 0, z), 'root')
    for i, p in enumerate(JUNK_AT): bones['junk_%d' % (i + 1)] = (p, 'root')
    for i in range(CATCH): bones['catch_%d' % (i + 1)] = ((0, 0, .8), 'root')
    rig = armature('Mothership_Rig', bone_table(bones), root)
    b = B()
    hull(b); nozzle(b); vacuum(b); mum_body(b); mum_head(b); mum_hair(b); mum_arms(b)
    w0 = len(b.v); b.bone = None; streams(b)
    for i in range(w0, len(b.v)): b.w[i] = wind_weight(b.v[i].z)
    swirl(b); junk(b)
    b.make('Mothership_Mesh', rig=rig, sharp=50)
    b = B(); b.mat = 'glass'
    zs = [-.2, .4, 1.0, 1.7, 2.5, 3.4, 4.4, MOUTH + .1]
    b.loft([((0, 0, z), X * funnel(z) * .90, Y * funnel(z) * .90) for z in zs], 'beam', 28, cap=False, ws=[wind_weight(z) for z in zs])
    b.make('Mothership_Beam', rig=rig, sharp=180)
    animate(rig)
    return root


# ------------------------------------------------------------------ moves
def hovering(f, N=48):
    """She nags, wags a finger and never looks where she is flying. Everything meets itself again after N frames."""
    a = tau * (f - 1) / N; at = about; D = {'root': I4}
    ship = Matrix.Translation(Z * .16 * sin(a)) @ at((0, 0, HOVER), rot('X', 2.2 * sin(a + .8)) @ rot('Y', 2.6 * sin(a)))
    D['ship'] = ship
    D['nozzle'] = ship @ at((0, 0, HOVER - 1.6), rot('X', 3.5 * sin(2 * a)) @ rot('Y', 3.5 * cos(2 * a)) @ scl(1 + .035 * sin(8 * a), 1 + .035 * sin(8 * a), 1 - .05 * sin(8 * a)))
    D['chain_1'] = D['nozzle'] @ at((-1.62, -1.02, HOVER - 2.78), rot('Y', 13 * sin(a + .4)) @ rot('X', 9 * sin(a + 1.6)))
    D['chain_2'] = D['chain_1'] @ at((-1.62, -1.02, HOVER - 3.86), rot('Y', 11 * sin(a - .5)) @ rot('X', 8 * sin(a + .7)))
    D['handle'] = ship @ at((2.85, .35, HOVER + 1.05), rot('Y', 2.4 * sin(2 * a)) @ rot('X', 2 * sin(2 * a + 1)))
    # every surfer that arrives travels up the bag as a bulge
    for i, (n, t) in enumerate((('bag_1', .10), ('bag_2', .50), ('bag_3', .96))):
        q = max(0, sin(8 * a / 2 - i * 1.25)) ** 2; k = 1 + (.17, .13, .10)[i] * q; base = D['handle'] if n == 'bag_3' else ship
        D[n] = base @ at(bag_axis(t), scl(k, k, 1 + (.05, .03, 0)[i] * q) @ rot('Y', 2.5 * sin(2 * a - i)))
    talk = .62 + .30 * sin(6 * a) + .20 * sin(4 * a + 1)
    D['mum'] = ship @ at(MUM + V((0, 0, .9)), rot('Z', 5 * sin(a)) @ rot('X', 3 + 2.5 * sin(2 * a)) @ rot('Y', 2.5 * sin(a + .5)))
    D['head'] = D['mum'] @ at(NECK, rot('Z', 10 * sin(a - .3)) @ rot('X', 5 + 4.5 * sin(4 * a)) @ rot('Y', 5 * sin(2 * a)))
    lids = keys((f - 1) % N, [(0, 0), (29, 0), (31, 1), (33, 0)])
    D['lids'] = D['head'] @ at(LIDS, rot('X', 44 * lids))
    D['brow_R'] = D['head'] @ Matrix.Translation(Z * (.08 + .10 * sin(2 * a))) @ at(HEAD + V((-.8, -1.5, 1.3)), rot('Y', 5 * sin(2 * a)))
    D['brow_L'] = D['head'] @ Matrix.Translation(Z * (-.03 - .06 * sin(2 * a)))
    D['mouth'] = D['head'] @ at(HEAD + V((-.06, -1.5, -.62)), scl(1.02 - .10 * talk, 1, .52 + .55 * talk))
    D['hair'] = D['head'] @ at(HEAD + V((0, 0, 1.0)), rot('Y', 1.6 * sin(4 * a + 1)) @ scl(1, 1, 1 + .025 * sin(4 * a + 2)))
    for n, s in (('antenna_R', -1), ('antenna_L', 1)): D[n] = D['head'] @ at(HEAD + V((s * .56, -.52, 1.55)), rot('X', 12 * sin(4 * a - .9 + s * .3)) @ rot('Y', 10 * sin(2 * a + s)))
    D['arm_R'] = D['mum'] @ at(SHOULDER[-1], rot('Y', 4 * sin(2 * a)) @ rot('X', -4 + 5 * sin(4 * a)))
    D['fore_R'] = D['arm_R'] @ at(ELBOW[-1], rot('Y', 17 * sin(4 * a + .5)) @ rot('X', 6 * sin(4 * a)))
    hold(D, ship)
    for n, z in WINDS: D[n] = Matrix.Translation(V((.10 * sin(a - z * .5), .10 * cos(a - z * .5), 0)) * (z / 3)) @ rot('Z', -360 * (f - 1) / N)
    D['ground'] = rot('Z', -120 * (f - 1) / N)      # six arms, two looks: a third of a turn brings them round
    for i, p in enumerate(JUNK_AT):
        n = 'junk_%d' % (i + 1); D[n] = rot('Z', -360 * (f - 1) / N) @ Matrix.Translation(Z * .35 * sin(a + 2 * i)) @ at(p, rot('Y', 360 * (f - 1) / N * (1, -1, 1)[i]) @ rot('X', 20 * sin(a + i)))
    for i in range(CATCH):
        p, turn_, k = path(((f - 1) / N + i / CATCH) % 1, i); D['catch_%d' % (i + 1)] = Matrix.Translation(p) @ rot('Z', degrees(turn_)) @ Matrix.Scale(k, 4) @ Matrix.Translation(-V((0, 0, .8)))
    return D


def hold(D, ship):
    """Her left hand stays on the grip, whatever she and the handle do."""
    a, e, w = SHOULDER[1], ELBOW[1], WRIST[1]; A = D['mum'] @ a; W_ = D['handle'] @ w; l1, l2 = (e - a).length, (w - e).length
    d = W_ - A; L = min(d.length, (l1 + l2) * .999); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = sqrt(max(0, l1 * l1 - x * x)); pole = D['mum'] @ e - A; pole = (pole - u * pole.dot(u)).normalized(); E = A + u * x + pole * h
    turn_to = lambda f_, t: f_.normalized().rotation_difference(t.normalized()).to_matrix().to_4x4()
    M1 = turn_to(e - a, E - A); D['arm_L'] = Matrix.Translation(A) @ M1 @ Matrix.Translation(-a); M2 = turn_to(w - e, W_ - E); D['fore_L'] = Matrix.Translation(E) @ M2 @ Matrix.Translation(-e)


SHIP_BONES = ('ship', 'nozzle', 'chain_1', 'chain_2', 'handle', 'bag_1', 'bag_2', 'bag_3', 'mum', 'head', 'lids', 'brow_R', 'brow_L', 'mouth', 'hair', 'antenna_R', 'antenna_L', 'arm_R', 'fore_R', 'arm_L', 'fore_L')
AIR_BONES = ('wind_1', 'wind_2', 'wind_3', 'junk_1', 'junk_2', 'junk_3')


def arrive(f):
    """Falls out of the sky, stops dead above the crowd, bounces, and switches the vacuum on. Frame 41 is frame 1 of the loop."""
    t = f - 1; D = hovering(f - 40 + 48)
    drop = keys(t, [(0, 46), (4, 34)]) if t < 4 else 34 * (1 - ((t - 4) / 8)) ** 1.6 if t < 12 else keys(t, [(12, 0), (15, -1.5), (20, .7), (25, -.2), (29, 0)])
    k = keys(t, [(0, 1.5), (9, 1.35), (13, .70), (17, 1.13), (22, .96), (27, 1)]); w = 1 / sqrt(k)
    M = Matrix.Translation(Z * drop) @ about((0, 0, HOVER), scl(w, w, k) @ rot('Y', keys(t, [(0, -16), (12, 9), (18, -5), (25, 0)])))
    for n in SHIP_BONES: D[n] = M @ D[n]
    for n, late in (('head', 2),):                  # the head arrives a moment later than the rest
        s = keys(t, [(0, 1.0), (13, 1.0), (15, .80), (19, 1.12), (24, .97), (28, 1)]); c = D[n] @ NECK
        for m in ('head', 'lids', 'brow_R', 'brow_L', 'mouth', 'hair', 'antenna_R', 'antenna_L'): D[m] = about(c, scl(1 / sqrt(s), 1 / sqrt(s), s)) @ D[m]
    air = keys(t, [(0, .004), (20, .004), (30, 1.10), (35, .96), (40, 1)]); wide = keys(t, [(0, .10), (20, .10), (28, .55), (34, 1.10), (40, 1)])
    for n in AIR_BONES: D[n] = about((0, 0, MOUTH), scl(wide, wide, air)) @ D[n]
    g = keys(t, [(0, .004), (25, .004), (34, 1.10), (40, 1)]); D['ground'] = scl(g, g, max(.004, min(1, g))) @ D['ground']
    s = keys(t, [(0, .55), (24, .55), (34, 1.10), (40, 1)])  # the bag is still flat
    for n, q in (('bag_1', .10), ('bag_2', .50)): c = D[n] @ bag_axis(q); D[n] = about(c, scl(s, s, 1)) @ D[n]
    for i in range(CATCH): D['catch_%d' % (i + 1)] = scale_at((0, 0, 0), .004)
    return D


def leave(f):
    """Switches off, gives the bag one last squeeze, nods, and shoots back up. Frame 1 is frame 1 of the loop."""
    t = f - 1; D = hovering(1 + t)
    air = keys(t, [(0, 1), (3, 1.05), (12, .004)]); wide = keys(t, [(0, 1), (9, .30), (12, .06)])
    for n in AIR_BONES: D[n] = about((0, 0, MOUTH), scl(wide, wide, air)) @ D[n]
    g = keys(t, [(0, 1), (3, 1.05), (11, .004)]); D['ground'] = scl(g, g, max(.004, min(1, g))) @ D['ground']
    s = keys(t, [(0, 1), (10, 1), (15, 1.34), (19, .72), (24, .80)])
    for n, q in (('bag_1', .10), ('bag_2', .50)): c = D[n] @ bag_axis(q); D[n] = about(c, scl(s, s, 1)) @ D[n]
    up = keys(t, [(0, 0), (18, 0), (25, -1.3)]) if t < 25 else -1.3 + 52 * ((t - 25) / 15) ** 2.1
    k = keys(t, [(0, 1), (18, 1), (25, .74), (30, 1.35), (40, 1.6)]); w = 1 / sqrt(k)
    M = Matrix.Translation(Z * up) @ about((0, 0, HOVER), scl(w, w, k) @ rot('Y', keys(t, [(0, 0), (18, 0), (25, -7), (40, 12)])))
    for n in SHIP_BONES: D[n] = M @ D[n]
    for i in range(CATCH): D['catch_%d' % (i + 1)] = D['catch_%d' % (i + 1)] if t < 1 else scale_at((0, 0, 0), .004)
    return D


def animate(rig):
    clip(rig, 'Mothership_Loop', 49, lambda f: move(rig, hovering(f)), 1)
    clip(rig, 'Mothership_Arrive', 41, lambda f: move(rig, arrive(f)), 1)
    clip(rig, 'Mothership_Leave', 41, lambda f: move(rig, leave(f)), 1)
    rest(rig)
