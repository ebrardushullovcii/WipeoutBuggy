"""Grandpa's Nap: Nana's husband asleep in a deckchair in the middle of the road, until the crowd gets too loud.

He is modelled standing. The clips carry him into the chair and out of it. Ground is z = 0, he looks along -Y.
"""

# ------------------------------------------------------------------ measures
HIP, WAIST, NECK = V((0, 0, .98)), V((0, 0, 1.18)), V((0, .04, 1.98))
HEAD = V((0, -.03, 2.58))                                   # the middle of his head
SHOULDER = {s: V((s * .52, .02, 1.77)) for s in (-1, 1)}
ELBOW = {s: V((s * .82, .06, 1.40)) for s in (-1, 1)}
WRIST = {s: V((s * .92, -.10, 1.02)) for s in (-1, 1)}
THIGH = {s: V((s * .27, 0, .94)) for s in (-1, 1)}
KNEE = {s: V((s * .30, -.03, .54)) for s in (-1, 1)}
ANKLE = {s: V((s * .31, .02, .14)) for s in (-1, 1)}
BELLY = V((0, -.10, 1.32))
SIDE = {-1: 'R', 1: 'L'}

FACE = [(-.69, 0), (-.665, .20), (-.59, .37), (-.46, .495), (-.28, .57), (-.08, .59), (.10, .575), (.26, .53), (.40, .43), (.50, .30), (.56, .15), (.58, 0)]
DEPTH = .93


def bulge(x, z):
    """Jowls, cheeks and chin: how far the skin stands out in front of the plain egg."""
    g = lambda a, c, w, h: exp(-((abs(x) - a) / w) ** 2 - ((z - c) / h) ** 2)
    return .065 * g(.32, -.13, .15, .13) + .075 * g(0, -.55, .18, .10) - .02 * g(.22, -.46, .06, .10) + .03 * g(.34, -.44, .12, .10)


def head_y(x, z):
    """Front of his face at x and z, both measured from the middle of the head."""
    r = interp(FACE, z)
    return -DEPTH * sqrt(max(.003, r * r - x * x)) - bulge(x, z)


EYE_R = .150
EYES = {s: V((s * .185, head_y(s * .185, .115) + .070, .115)) for s in (-1, 1)}
MOUTH = V((0, 0, -.365))
MOUTH.y = head_y(0, MOUTH.z) - .02


# ------------------------------------------------------------------ the man
def head(b):
    b.bone = 'head'
    with b.on(Matrix.Translation(HEAD)):
        zs = [z for (z0, _), (z1, _) in zip(FACE, FACE[1:]) for z in (z0, (z0 + z1) / 2)] + [FACE[-1][0]]      # twice as many rings, so the cheeks have something to work with
        n = 36
        grid = []
        for z in zs:
            r = interp(FACE, z); row = []
            for i in range(n + 1):
                t = tau * (i / n - .5); x, y = r * sin(t), -r * DEPTH * cos(t)
                row.append(V((x, y - (bulge(x, z) * max(0, cos(t)) if r > .01 else 0), z)))
            grid.append(row)
        v0, f0 = len(b.v), len(b.f); I = []
        for j, row in enumerate(grid):
            I.append([b.vt(row[0])] * (n + 1) if interp(FACE, zs[j]) < .01 else (lambda q: q + [q[0]])([b.vt(p) for p in row[:-1]]))
        for j in range(len(I) - 1):
            for i in range(n):
                q = [(I[j][i], (i / n, j / (len(I) - 1))), (I[j][i + 1], ((i + 1) / n, j / (len(I) - 1))), (I[j + 1][i + 1], ((i + 1) / n, (j + 1) / (len(I) - 1))), (I[j + 1][i], (i / n, (j + 1) / (len(I) - 1)))]
                seen = set(); q = [k for k in q if not (k[0] in seen or seen.add(k[0]))]
                b.fc([k[0] for k in q], 'skin', [k[1] for k in q])
        b.close(v0, f0)
        # nose: the biggest thing in the family
        ny = head_y(0, -.05)
        b.tube([(0, ny + .05, .12), (0, ny - .03, .04), (0, ny - .10, -.02)], [.055, .075, .10], 'tan', 12, sm=2, ends=True)
        b.ball((0, ny - .10, -.030), (.132, .125, .110), 'nose', 16, 10)
        for s in (-1, 1): b.ball((s * .093, ny - .04, -.058), (.060, .07, .050), 'nose', 10, 6)
        # ears, big ones
        for s in (-1, 1):
            b.tube([(s * .56, .03, -.13), (s * .66, .06, -.10), (s * .73, .07, .03), (s * .71, .07, .15), (s * .60, .05, .16)], [(.05, .06), (.07, .07), (.075, .07), (.07, .06), (.04, .05)], 'tan', 9, sm=3, ends=True, up=-Y)
            b.ball((s * .615, .07, .02), (.085, .05, .13), 'tandk', 10, 7)
            b.ball((s * .60, .02, -.17), (.055, .055, .075), 'tan', 9, 6)
        # what is left of his hair: tufts over the ears and round the back
        path, size = [], []
        for i in range(31):
            t = radians(62 + 236 * i / 30); e = min(i, 30 - i) / 30; z = .05 + .09 * smoothstep(.22, 0, e); lump = 1 + .13 * abs(sin(pi * i / 3))
            r = interp(FACE, z) * 1.0; path.append(V((r * sin(t), -r * DEPTH * cos(t), z))); q = smoothstep(-.03, .07, e); size.append((.165 * q * lump + .02, .105 * q * lump + .012))
        f0 = len(b.f); b.tube(path, size, 'hair', 12, up=-X, ends=True, uv=lambda u, v: ((v * 5) % 1, u)); tidy_tiles(b, f0)
        for s in (-1, 1):                # puffs over the ears, with ends that nobody has combed since breakfast
            for a, z, l in ((64, .23, .25), (82, .20, .30), (104, .02, .27), (126, -.03, .24), (150, -.05, .22), (172, -.05, .2)):
                t = radians(a); o = V((s * sin(t), -cos(t) * DEPTH, 0)); p = o * (interp(FACE, z) + .02) + Z * z; w = V((s * cos(t), sin(t), 0)) * .05
                b.tube([p, p + o * .10 - Z * l * .35, p + o * .10 - Z * l * .75, p + o * .19 - Z * l * .98 + w], [(.09, .07), (.10, .075), (.065, .05), (.006, .006)], 'hair', 8, sm=2, ends=True, up=o)
        # eyes, with bags under them
        for s in (-1, 1):
            c = EYES[s]
            b.bone = 'eyes_' + SIDE[s]; eyeball(b, c, EYE_R, (s * .10, -1, -.02), n=20)
            b.bone = 'head'
            b.tube([c + V((s * a, -.125 + .20 * abs(a) ** 1.4, -.135 + .55 * a * a)) for a in (-.13, -.07, 0, .07, .13)], [(.012, .015), (.026, .032), (.032, .038), (.028, .032), (.012, .015)], 'tandk', 8, sm=2, ends=True, up=Z)
            # upper lid: a shell that rolls over the eyeball. At rest it is half open
            b.bone = 'lid_' + SIDE[s]
            with b.on(Matrix.Translation(c) @ rot('X', LID_REST)):
                q = EYE_R * 1.10; k = 7
                rows = [((0, 0, q * sin(pi / 2 * i / k)), X * q * cos(pi / 2 * i / k) * (i < k), Y * q * cos(pi / 2 * i / k) * (i < k)) for i in range(k + 1)]
                b.loft(rows, 'tan', 20, False)
                b.tube([(q * sin(a) * 1.01, -q * cos(a) * 1.01, 0) for a in [radians(-88 + 22 * i) for i in range(9)]], [.006, .013, .017, .019, .020, .019, .017, .013, .006], 'tandk', 6, ends=True, up=Z)
        # eyebrows: long, wild and never at rest
        for s in (-1, 1):
            b.bone = 'brow_' + SIDE[s]
            f = lambda x, z, o=.0: V((s * x, head_y(s * x, z) - .045 - o, z))
            b.tube([f(.055, .285), f(.14, .335), f(.25, .355, .01), f(.36, .315, .02)], [(.05, .055), (.088, .07), (.088, .07), (.06, .05)], 'hair', 10, sm=3, ends=True)
            for k, (x, z, dx, dz) in enumerate(((.17, .37, .05, .11), (.28, .375, .13, .12), (.36, .33, .20, .06))):
                p = f(x, z, .01); b.tube([p, p + V((s * dx * .5, -.05, dz * .6)), p + V((s * dx * 1.15, -.045, dz * 1.15))], [(.065, .05), (.05, .04), (.005, .005)], 'hair', 8, sm=2)
        # the mouth, modelled at its widest. Lots of bare skin between nose and lips
        b.bone = 'mouth'
        w = .30
        patch(b, lambda u: ((2 * u - 1) * w, MOUTH.z + .055 - .035 * (2 * u - 1) ** 2), lambda u: ((2 * u - 1) * w * .95, MOUTH.z + .02 - .235 * max(0, 1 - (2 * u - 1) ** 2) ** .55), lambda x, z: head_y(x, z) - .022, 'shout', 16, 6, side='lip', depth=.015)


LID_REST = -14                        # the edge of the lid stands this far above the middle of the eye
LID_SHUT, LID_OPEN = 64, -44          # turns from there


def hanky(b):
    """A handkerchief with a knot in every corner, the official hat of all sleeping grandfathers."""
    b.bone = 'hanky'
    with b.on(Matrix.Translation(HEAD + Z * .02)):
        n, rows = 24, []
        for q in (0, .22, .45, .66, .83, .95, 1):
            r = .550 * sqrt(1 - q * q); rows.append(((0, .01 + .03 * q, .285 + .375 * q), X * r, Y * r * DEPTH))
        v0 = len(b.v)
        b.loft(rows, 'hanky', n, False, uv=lambda u, v: (.5 + .47 * (1 - v * .96) * sin(tau * u), .5 + .47 * (1 - v * .96) * cos(tau * u)))
        for i in range(v0, len(b.v)):       # the hem dips between the knots
            p = b.v[i] - HEAD; t = atan2(p.x, -p.y); low = max(0, 1 - (p.z - .305) / .16)
            b.v[i] = b.v[i] - Z * low * (.035 * cos(4 * t) + .01) + V((p.x, p.y, 0)).normalized() * .012
        r = .562
        b.tube([(r * sin(t), .01 - r * DEPTH * cos(t), .300 - .035 * cos(4 * t)) for t in [tau * i / 32 for i in range(32)]], .022, 'cream', 6, closed=True, up=Z)
        for i in range(4):
            t = tau * (i + .5) / 4; o = V((sin(t), -cos(t) * DEPTH, 0)); p = o * (r + .035) + Z * .335; q = V((cos(t), sin(t), 0))
            b.ball(p, (.075, .075, .07), 'hanky', 10, 7)
            for s in (-1, 1): d = (o * .7 + q * s * .75 + Z * (.55 if s > 0 else .15)).normalized(); b.tube([p, p + d * .11, p + d * .20], [(.03, .025), (.062, .032), (.05, .012)], 'hanky', 8, sm=2)


def trumpet(b):
    """His hearing aid. It works better than he would like."""
    b.bone = 'trumpet'
    with b.on(Matrix.Translation(HEAD)):
        p = [(.60, .02, .03), (.74, -.01, .04), (.88, -.06, .10), (.97, -.12, .23), (1.02, -.18, .38)]
        b.tube(p, [.032, .038, .052, .078, .115], 'brass', 14, sm=3)
        d = (V(p[-1]) - V(p[-2])).normalized(); M = aim(p[-1], d)
        b.lathe([(.112, -.02), (.145, .06), (.215, .13), (.29, .165), (.315, .165), (.30, .14)], 'brass', 22, M, cap=False)
        b.lathe([(.29, .163), (.20, .12), (.12, .04), (.04, -.06), (0, -.08)], ['golddk', 'golddk', 'brown', 'ink'], 22, M, cap=False)
        b.ring((0, 0, 0), .055, .018, 'golddk', 12, 5, aim(p[1], V(p[2]) - V(p[1])))


def torso(b):
    rows = [(.80, .28, .24, .0), (.90, .44, .38, -.01), (1.02, .555, .50, -.04), (1.16, .62, .60, -.08), (1.32, .635, .635, -.10), (1.48, .60, .59, -.085), (1.62, .555, .50, -.05), (1.76, .515, .41, -.01), (1.87, .42, .31, .02), (1.94, .27, .23, .03)]
    wt = [{'hips': 1}, {'hips': 1}, {'hips': .65, 'belly': .35}, {'hips': .2, 'belly': .8}, {'belly': 1}, {'belly': .75, 'chest': .25}, {'belly': .25, 'chest': .75}, {'chest': 1}, {'chest': 1}, {'chest': 1}]
    f0 = len(b.f); b.loft([((0, y, z), X * a, Y * d) for z, a, d, y in rows], 'vest', 28, ws=wt, uv=lambda u, v: ((u * 3) % 1, v), phase=14); tidy_tiles(b, f0)
    # shorts, pulled up as far as they go
    hem = [(.86, .47, .41, -.01), (.96, .555, .49, -.03), (1.08, .625, .585, -.065), (1.20, .665, .650, -.095), (1.27, .672, .668, -.102)]
    f0 = len(b.f); b.loft([((0, y, z), X * a, Y * d) for z, a, d, y in hem], 'shorts', 28, False, ws=[{'hips': 1}, {'hips': .85, 'belly': .15}, {'hips': .45, 'belly': .55}, {'hips': .12, 'belly': .88}, {'belly': 1}], uv=lambda u, v: ((u * 3) % 1, v * .55), phase=14); tidy_tiles(b, f0)
    b.bone = 'belly'; b.tube([(.672 * sin(t), -.102 - .668 * cos(t), 1.275) for t in [tau * i / 28 for i in range(28)]], (.030, .062), 'coral', 7, closed=True, up=Z)
    # braces
    for s in (-1, 1):
        front = [(s * .34, -.70, 1.27), (s * .345, -.695, 1.42), (s * .34, -.585, 1.60), (s * .33, -.42, 1.76), (s * .32, -.20, 1.885), (s * .31, .06, 1.915), (s * .27, .30, 1.80), (s * .20, .455, 1.60), (s * .15, .51, 1.42), (s * .12, .545, 1.27)]
        b.tube(front, (.055, .022), 'coral', 6, sm=2, up=-Y, ws=['belly', 'belly', {'belly': .3, 'chest': .7}, 'chest', 'chest', 'chest', 'chest', {'belly': .3, 'chest': .7}, 'belly', 'belly'])
        b.bone = 'belly'; b.ball((s * .34, -.735, 1.29), (.055, .03, .055), 'gold', 10, 6)
    # shoulders and neck
    for s in (-1, 1): b.tube([(0, .04, 1.90), (s * .22, .03, 1.875), (s * .40, .02, 1.82), SHOULDER[s]], [.16, .15, .15, .15], 'tan', 12, sm=2, ws=['chest', 'chest', 'chest', {'chest': .6, 'arm_' + SIDE[s]: .4}], ends=True)
    b.tube([(0, .05, 1.84), (0, .03, 1.99), (0, .0, 2.12)], [.22, .20, .24], 'tan', 14, ws=['chest', {'chest': .5, 'head': .5}, 'head'])


def hand(b, s, bone):
    """A fist that fits round a tube, thumb on top. It points down the arm."""
    b.bone = bone; w, d = WRIST[s], (WRIST[s] - ELBOW[s]).normalized()
    with b.on(aim(w, d, -Y)):
        b.lathe([(.105, -.06), (.095, .02), (.10, .05)], 'tan', 12, cap=False)
        b.ball((0, -.01, .125), (.125, .115, .125), 'tan', 12, 8)
        for i in range(4):
            x = s * (-.090 + .060 * i); b.tube([(x, .05, .14), (x, .105, .20), (x, .045, .265), (x, -.045, .245), (x, -.075, .18)], [.036, .042, .043, .040, .030], 'tan', 7, sm=2, ends=True)
        b.tube([(s * -.09, .03, .07), (s * -.155, .075, .13), (s * -.10, .13, .205), (s * -.02, .14, .215)], [.040, .046, .043, .032], 'tan', 8, sm=2, ends=True)


def limbs(b):
    for s in (-1, 1):
        q = SIDE[s]; a, e, w = SHOULDER[s], ELBOW[s], WRIST[s]
        up, fo = 'arm_' + q, 'fore_' + q
        b.bone = up; b.ball(a, (.145, .145, .145), 'tan', 12, 8)
        b.tube([a, a.lerp(e, .35), a.lerp(e, .75), e, e.lerp(w, .25), e.lerp(w, .6), w], [.130, .118, .100, .100, .112, .104, .082], 'tan', 12, ws=[up, up, up, {up: .5, fo: .5}, fo, fo, fo])
        hand(b, s, 'hand_' + q)
        if s > 0:                       # a watch, so that he knows how long he has slept
            b.bone = fo; m = e.lerp(w, .84); d = (w - e).normalized(); M = aim(m, d, -Y); b.lathe([(.090, -.035), (.108, -.03), (.108, .03), (.090, .035)], 'brown', 14, M, cap=False)
            o = V((.85, -.5, .3)); o = (o - d * o.dot(d)).normalized(); b.lathe([(.075, .085), (.082, .11), (.07, .13), (.06, .125), (0, .125)], ['gold', 'gold', 'gold', 'cream'], 16, aim(m, o), cap=False)
        h, k, f = THIGH[s], KNEE[s], ANKLE[s]; th, sh = 'thigh_' + q, 'shin_' + q
        # legs of his shorts, far too wide
        f0 = len(b.f); b.tube([h + V((-s * .02, 0, .06)), h.lerp(k, .30), h.lerp(k, .72)], [(.225, .235), (.245, .255), (.265, .275)], 'shorts', 16, ws=[{'hips': .55, th: .45}, th, th], uv=lambda u, v: ((u * 2) % 1, .5 + .4 * v), cap=False); tidy_tiles(b, f0)
        b.bone = th; b.lathe([(.262, -.012), (.275, .0), (.262, .012), (.16, -.05), (.10, -.08)], ['cream', 'cream', 'tealdk', 'tealdk'], 16, aim(h.lerp(k, .72), h - k), cap=False)
        b.tube([h.lerp(k, .5), h.lerp(k, .8), k, k.lerp(f, .20), k.lerp(f, .34)], [.125, .118, .122, .110, .100], 'tan', 12, ws=[th, th, {th: .5, sh: .5}, sh, sh])
        b.bone = sh; b.ball(k + V((0, -.075, 0)), (.075, .055, .075), 'nose', 10, 6)
        f0 = len(b.f); b.tube([k.lerp(f, .26), k.lerp(f, .34), k.lerp(f, .62), f + Z * .02], [.118, .122, .118, .100], 'sock', 14, uv=lambda u, v: (u, 1 - v)); b.ring((0, 0, 0), .118, .022, 'cream', 14, 5, aim(k.lerp(f, .27), k - f))
        foot(b, s, f, 'foot_' + q)


def foot(b, s, f, bone):
    """Socks in sandals. Of course."""
    b.bone = bone
    with b.at((f.x, f.y, 0), (0, 0, s * 9)):
        b.ball((0, .02, .15), (.105, .115, .11), 'navy', 12, 8)
        b.loft([((0, y, z), X * w, Z * h) for y, z, w, h in ((.17, .11, .02, .02), (.14, .11, .085, .065), (.02, .13, .105, .095), (-.14, .115, .125, .075), (-.27, .10, .135, .060), (-.36, .09, .11, .045), (-.395, .085, .03, .02))], 'navy', 14)
        sole = [(.150 * sin(t) * (1.02 if cos(t) > 0 else .86), .325 * cos(t)) for t in [tau * i / 22 for i in range(22)]]
        b.prism(sole, .075, 'rubber', 'brown', .014, frame(X, -Y, -Z, (0, -.115, .040)))
        for y, z, w in ((-.24, .115, .150), (-.09, .145, .140)): b.tube([(w * cos(a) * 1.0, y, .06 + (z + .015) * sin(a) * .98) for a in [pi * i / 8 for i in range(9)]], (.048, .017), 'brown', 6, up=Z)
        b.tube([(-.125, -.05, .10), (-.12, .10, .15), (0, .155, .17), (.12, .10, .15), (.125, -.05, .10)], (.016, .038), 'brown', 6, sm=2, up=Z); b.box((.06, .06, .02), 'gold', .008, T((s * .145, -.09, .13), (0, s * 70, 0)))


# ------------------------------------------------------------------ the deckchair
CROSS = V((0, -.316, .695))                                  # where the two frames are bolted together
A_FOOT, A_TOP = V((0, -1.02, .06)), V((0, 1.22, 2.08))
B_FOOT, B_TOP = V((0, 1.05, .06)), V((0, -.80, .92))
WIDE = .92
FOLD = degrees(atan2((A_TOP - A_FOOT).z, (A_TOP - A_FOOT).y) + pi - atan2((B_TOP - B_FOOT).z, (B_TOP - B_FOOT).y))    # turns frame B flat against frame A


def cloth(t):
    """Middle of the canvas from the top rail (0) to the front rail (1). It sags under his weight."""
    a, c = A_TOP + V((0, -.02, .02)), B_TOP + V((0, 0, .02)); m1, m2 = V((0, .84, 1.24)), V((0, .16, .42)); m3 = V((0, -.46, .50))
    p = [a, m1, m2, m3, c]; q = t * 4; i = min(3, int(q)); u = q - i; g = lambda k: p[max(0, min(4, k))]
    p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
    return .5 * ((2 * p1) + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)


def chair(b):
    for bone, foot_, top, w, c in (('chair_A', A_FOOT, A_TOP, WIDE, 'wood'), ('chair_B', B_FOOT, B_TOP, WIDE - .13, 'woodlt')):
        b.bone = bone; d = (top - foot_).normalized(); n = X.cross(d)
        for s in (-1, 1):
            m = (foot_ + top) / 2 + X * s * w; b.box((.095, .13, (top - foot_).length + .12), c, .025, frame(X, n, d, m))
            b.bone = bone
        for p, r in ((top, .062), (foot_ + d * .22, .045)): b.tube([p - X * (w + .10), p + X * (w + .10)], r, c, 10, ends=True)
    b.bone = 'chair_A'
    for s in (-1, 1): b.tube([CROSS + X * s * (WIDE - .19), CROSS + X * s * (WIDE + .09)], .055, 'gold', 10, ends=True)
    for s in (-1, 1): b.ball(A_TOP + X * s * (WIDE + .14), .095, 'coral', 10, 7)
    # canvas, two-sided, hangs between the rails
    n, m = 20, 8; ws = []
    for j in range(n + 1):
        t = j / n; ws.append(blend(t, [('chair_A', .04), ('cloth_1', .28), ('cloth_2', .62), ('chair_B', .94)]))
    def at(i, j, off):
        t = j / n; p = cloth(t); d = (cloth(min(1, t + .02)) - cloth(max(0, t - .02))).normalized(); nrm = V((0, -d.z, d.y)); nrm = -nrm if nrm.dot(V((0, -.5, 1))) < 0 else nrm
        x = (i / m - .5) * 2; return p + X * x * (WIDE - .20) + nrm * (off + .05 * x * x * sin(pi * t))
    for off, sg in ((.018, 1), (-.018, -1)):
        sheet(b, [[at(i, j, off) for i in range(m + 1)] for j in range(n + 1)], 'canvas', V((0, -.5, 1)) * sg, uv=lambda u, v: (u, 1 - v), W=[[ws[j]] * (m + 1) for j in range(n + 1)])
    for i in (0, m): b.tube([at(i, j, 0) for j in range(n + 1)], .026, 'cream', 5, ws=ws)
    # a pillow behind his head and the sign on the back
    b.bone = 'chair_A'; b.ball(A_TOP + V((0, -.17, -.10)), (.56, .15, .25), 'yellow', 16, 8, k=.7, rot=(-42, 0, 0))
    d = (A_TOP - A_FOOT).normalized(); p = A_TOP + V((0, .13, -.40)); w, h = 1.72, .75; b.bone = 'sign'
    M = BACK(p) @ rot('X', 2)
    b.prism(rounded(w, h, .10), .06, 'sign', 'coral', .0, M, art=('sign', -w / 2, -h / 2, w / 2, h / 2))
    for s in (-1, 1): b.tube([A_TOP + V((s * .62, .06, .03)), p + V((s * .66, .035, h / 2 - .06))], .022, 'rope', 5)


POLE = V((1.30, 1.00, 0))                                  # the parasol stands beside the chair and leans over him
ALONG = V((-.17, -.12, 1)).normalized()
HUB = POLE + ALONG * 3.95
SPREAD, SLOPE = 1.62, .66


def parasol(b):
    """His own private night. It is also what you see of him from the other end of the crowd."""
    b.bone = 'pole'; M = aim(POLE, ALONG)
    with b.on(M):
        for i in range(8): b.lathe([(.055, .48 * i), (.055, .48 * i + .48)], 'cream' if i % 2 else 'coral', 10, cap=False)
        b.lathe([(.40, 0), (.40, .05), (.28, .17), (.10, .22), (.06, .30)], ['coral', 'coral', 'reddk', 'gold'], 18)
    with b.on(aim(HUB, ALONG, -Y)):
        n = 32; rows = [0, .22, .45, .68, .86, 1]; share = lambda k: {'canopy': 1 - k, 'rim': k}
        scallop = lambda i, k: 1 - .085 * k ** 3 * (1 - abs(cos(pi * i / 4)))
        for off, sg in ((0, 1), (-.035, -1)):
            G = [[V((SPREAD * k * scallop(i, k) * sin(tau * i / n), SPREAD * k * scallop(i, k) * cos(tau * i / n), off - SLOPE * k ** 1.6 + .05 * k * abs(cos(pi * i / 4)))) for i in range(n + 1)] for k in rows]
            v0, f0 = len(b.v), len(b.f); I = [[b.vt(p, share(k)) for p in row] for k, row in zip(rows, G)]; at = lambda j, i: (.5 + .49 * rows[j] * sin(tau * i / n), .5 + .49 * rows[j] * cos(tau * i / n))
            for j in range(len(rows) - 1):
                for i in range(n):
                    c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)][1 if j == 0 else 0:]; b.fc([I[p][q] for p, q in c], 'night', [at(p, q) for p, q in c])
            b.close(v0, f0, b.M.to_3x3() @ Z * sg)
        b.tube([V((SPREAD * scallop(i, 1) * sin(tau * i / n), SPREAD * scallop(i, 1) * cos(tau * i / n), -.018 - SLOPE + .05 * abs(cos(pi * i / 4)))) for i in range(n)], .042, 'cream', 6, closed=True, up=Z, ws=[{'rim': 1}] * n)
        b.bone = 'canopy'; b.lathe([(.11, -.02), (.10, .05), (.05, .08), (.045, .16)], 'gold', 12)
        moon = [(.21 * sin(t), .21 * cos(t)) for t in [radians(25 + 310 * i / 16) for i in range(17)]] + [(.075 + .165 * sin(t), .055 + .165 * cos(t)) for t in [radians(322 - 278 * i / 12) for i in range(13)]]
        b.prism(moon, .085, 'yellow', 'gold', 0, FRONT((0, 0, .36)))


def parasol_set(D, sway=0., flip=0., shut=0., M=I4):
    """flip turns the canopy inside out, shut closes it."""
    P_ = M @ about(POLE, rot('Y', sway) @ rot('X', sway * .4)); D['pole'] = D['canopy'] = P_; L = aim(HUB, ALONG); k = 1 - .87 * shut - .10 * flip * (1 - shut)
    D['rim'] = P_ @ Matrix.Translation(ALONG * (1.42 * flip * (1 - shut) - .95 * shut)) @ L @ scl(k, k, 1) @ L.inverted()
    return D


PAPER = V((0, -.78, 1.36))


def newspaper(b):
    """THE DAILY NAP. Today's news: nothing happened."""
    w, h, n, m = .90, 1.08, 8, 10
    for off, sg in ((.012, -1), (-.012, 1)):
        G, W = [], []
        for j in range(m + 1):
            v = j / m - .5; row = []
            for i in range(n + 1):
                u = i / n - .5; row.append(PAPER + V((u * w, .30 * (2 * u) ** 2 * .55 + .30 * v * v * 2 - off * sg * 1. + (.02 if sg > 0 else 0), v * h + .02 * sin(5 * u))))
            G.append(row); W.append([blend(v, [('paper_1', -.12), ('paper_2', .12)])] * (n + 1))
        sheet(b, G, 'paper', Y * sg, uv=(lambda u, v: (u, v)) if sg < 0 else (lambda u, v: (1 - u, v)), W=W)


ZED = [(-.5, .5), (.5, .5), (.5, .24), (-.10, -.24), (.5, -.24), (.5, -.5), (-.5, -.5), (-.5, -.24), (.10, .24), (-.5, .24)]
ZEDS = [V((-2.2 - 1.2 * i, 0, .5)) for i in range(3)]


def zzz(b):
    b.mat = 'glow'
    for i, c in enumerate(('yellow', 'cream', 'yellow')):
        b.bone = 'zed_%d' % (i + 1); b.prism([(x * 1.2, z * 1.25) for x, z in ZED], .30, c, 'orange' if c == 'yellow' else 'coral', .035, FRONT(ZEDS[i]))
    b.mat = 'paint'


LOUD = 14.                             # how far the shout reaches, before the size of the whole piece


def shout_rings(b):
    """Three rings that race outwards over the ground, and the word itself."""
    b.mat = 'glow'
    for i in range(3):
        b.bone = 'ring_%d' % (i + 1); r = LOUD - .4
        for k in range(8):                # broken into dashes, like in a comic
            a0, a1 = tau * (k + .05 + .5 * (i % 2)) / 8, tau * (k + .95 + .5 * (i % 2)) / 8; m = 10
            b.tube([r * V((sin(a0 + (a1 - a0) * q / m), -cos(a0 + (a1 - a0) * q / m), 0)) + Z * .30 for q in range(m + 1)], [((.06 + .50 * sin(pi * q / m) ** .6) * (1, .8, .6)[i], .05 + .17 * sin(pi * q / m) ** .6) for q in range(m + 1)], ('glowwhite', 'glowgold', 'glowwhite')[i], 6, up=Z)
    b.mat = 'paint'
    b.bone = 'word'
    n = 15; o = []
    for i in range(2 * n):
        t = tau * i / (2 * n); k = (1.0, .80)[i % 2] * (1 + .07 * sin(3.7 * i)); o.append((2.75 * k * sin(t), 1.50 * k * cos(t)))
    M = FRONT(WORD)
    b.prism([(x * 1.10, y * 1.12) for x, y in o], .20, 'red', 'reddk', .0, M)
    b.mat = 'glow'; b.prism(o, .30, 'quiet', 'orange', .0, M, art=('quiet', -3.2, -1.6, 3.2, 1.6)); b.mat = 'paint'


WORD = V((0, .3, 5.0))


def grumble(b):
    """The little black cloud over his head when he leaves."""
    b.bone = 'cloud'; q = random.Random(4); p = []
    for i in range(46): t = i * .74; r = .30 + .10 * sin(i * 1.3); p.append(CLOUD + V((r * 1.35 * cos(t), .20 * sin(t * .61 + 1), r * .82 * sin(t) + .04 * q.uniform(-1, 1))))
    b.tube(p, .034, 'ink', 5, sm=2, ends=True)
    b.mat = 'glow'; b.prism([(x * .30, y * .30) for x, y in BOLT], .10, 'glowgold', 'orange', 0, FRONT(CLOUD + V((.52, -.10, -.36)))); b.mat = 'paint'


CLOUD = V((0, 0, 3.75))


def grandpa():
    root = empty('Grandpa')
    J = {'root': ((0, 0, 0), None), 'hips': (HIP, 'root'), 'belly': (BELLY, 'hips'), 'chest': (V((0, .02, 1.55)), 'hips'), 'head': (NECK, 'chest'), 'mouth': (HEAD + MOUTH, 'head'), 'hanky': (HEAD + Z * .32, 'head'), 'trumpet': (HEAD + V((.60, .02, .03)), 'head')}
    for s, q in SIDE.items():
        J['eyes_' + q] = (HEAD + EYES[s], 'head'); J['lid_' + q] = (HEAD + EYES[s], 'head'); J['brow_' + q] = (HEAD + BROW[s], 'head')
        J['arm_' + q] = (SHOULDER[s], 'chest'); J['fore_' + q] = (ELBOW[s], 'arm_' + q); J['hand_' + q] = (WRIST[s], 'fore_' + q)
        J['thigh_' + q] = (THIGH[s], 'hips'); J['shin_' + q] = (KNEE[s], 'thigh_' + q); J['foot_' + q] = (ANKLE[s], 'shin_' + q)
    J.update({'chair_A': (CROSS, 'root'), 'chair_B': (CROSS, 'root'), 'cloth_1': (cloth(.30), 'root'), 'cloth_2': (cloth(.62), 'root'), 'sign': (A_TOP, 'chair_A'), 'pole': (POLE, 'root'), 'canopy': (HUB, 'pole'), 'rim': (HUB, 'pole'), 'paper_1': (PAPER - Z * .3, 'root'), 'paper_2': (PAPER, 'paper_1'), 'word': (WORD, 'root'), 'cloud': (CLOUD, 'root')})
    for i in range(3): J['zed_%d' % (i + 1)] = (ZEDS[i], 'root'); J['ring_%d' % (i + 1)] = ((0, 0, .30), 'root')
    J = {n: (V(h) * SIZE, p) for n, (h, p) in J.items()}
    rig = armature('Grandpa_Rig', bone_table(J), root)
    for name, parts in (('Grandpa_Mesh', (torso, limbs, head, hanky, trumpet)), ('Grandpa_Chair', (chair,)), ('Grandpa_Parasol', (parasol,)), ('Grandpa_Paper', (newspaper,)), ('Grandpa_Zzz', (zzz,)), ('Grandpa_Shout', (shout_rings,)), ('Grandpa_Grumble', (grumble,))):
        b = B()
        with b.at(k=SIZE):
            for part in parts: part(b)
        b.make(name, rig=rig, sharp=50)
    animate(rig)
    return root


BROW = {s: V((s * .20, head_y(.20, .33) - .03, .33)) for s in (-1, 1)}
SIZE = 1.18                            # the whole piece. Everything above is measured before this


# ------------------------------------------------------------------ moves
def two_bones(D, base, names, rest_, target, pole, end=I4):
    """Bends an arm or a leg so that it ends at the target. rest_ are its three joints, pole is the side the elbow points to."""
    a, e, w = rest_; A = D[base] @ a; l1, l2 = (e - a).length, (w - e).length; d = V(target) - A
    L = max(abs(l1 - l2) + .001, min(d.length, (l1 + l2) * .999)); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = sqrt(max(0, l1 * l1 - x * x))
    p = V(pole); p = (p - u * p.dot(u)).normalized(); E = A + u * x + p * h; W_ = A + u * L
    def carry(j, k, J_, K_):          # turns the bone from its rest direction and keeps the pole on the same side
        f, t = (k - j).normalized(), (K_ - J_).normalized(); return Matrix.Translation(J_) @ (f.rotation_difference(t)).to_matrix().to_4x4() @ Matrix.Translation(-j)
    D[names[0]] = carry(a, e, A, E); D[names[1]] = carry(e, w, E, W_)
    D[names[2]] = Matrix.Translation(W_) @ (end if end is not None else D[names[1]].to_3x3().to_4x4()) @ Matrix.Translation(-w)
    return W_


def figure(hips, lean=0., chest=0., head_=(0, 0, 0), hands=None, feet=None, hand_turn=(None, None), foot_turn=(I4, I4), breath=0., knee=(0, -1, .3), elbow=None, twist=0., roll=0., head_size=1., yaw=0.):
    """Him in one pose. lean tips the body back (negative) or forward, chest adds to it. Hands and feet are given as places, right side first."""
    H = Matrix.Translation(V(hips)) @ rot('Z', yaw) @ rot('X', lean) @ rot('Y', roll) @ Matrix.Translation(-HIP); D = {'root': I4, 'hips': H}
    D['chest'] = H @ about((0, .02, 1.45), rot('X', chest) @ rot('Z', twist)) @ about((0, .02, 1.6), scl(1 + .5 * breath, 1 + .7 * breath, 1 + .3 * breath))
    mid = H @ about((0, .02, 1.45), rot('X', chest * .5) @ rot('Z', twist * .5)); D['belly'] = mid @ about(BELLY, scl(1 + .6 * breath, 1 + breath, 1 + .35 * breath))
    Hd = D['chest'].copy(); c = Hd @ NECK; base = H @ about((0, .02, 1.45), rot('X', chest) @ rot('Z', twist))      # his breath does not blow up the head
    D['head'] = Matrix.Translation(c) @ (base.to_3x3().to_4x4() @ rot('Z', head_[2]) @ rot('X', head_[0]) @ rot('Y', head_[1])) @ scl(head_size, head_size, head_size) @ Matrix.Translation(-NECK)
    for i, s in enumerate((-1, 1)):
        q = SIDE[s]
        el = (elbow or {}).get(s, V((s * .8, .8, -.3)))
        two_bones(D, 'chest', ('arm_' + q, 'fore_' + q, 'hand_' + q), (SHOULDER[s], ELBOW[s], WRIST[s]), hands[i] if hands else D['chest'] @ WRIST[s], el, hand_turn[i])
        kn = V(knee) + X * s * .25
        two_bones(D, 'hips', ('thigh_' + q, 'shin_' + q, 'foot_' + q), (THIGH[s], KNEE[s], ANKLE[s]), feet[i], kn, foot_turn[i])
    return D


def expression(D, lids=(LID_SHUT, LID_SHUT), brows=((0, 0), (0, 0)), mouth=(.30, .30), look=(0, 0), hanky_=(0, 0), trumpet_=0., mouth_x=0.):
    """lids in degrees, brows as (up, turned), mouth as (width, height) with 1 for the full shout, look as (right, up) in degrees."""
    H = D['head']; e = lambda s: HEAD + EYES[s]
    for i, s in enumerate((-1, 1)):
        q = SIDE[s]; D['eyes_' + q] = H @ about(e(s), rot('Z', look[0]) @ rot('X', -look[1])); D['lid_' + q] = H @ about(e(s), rot('X', lids[i]))
        up, turn_ = brows[i]; D['brow_' + q] = H @ Matrix.Translation(V((0, -.02 * abs(up) / .1, up))) @ about(HEAD + BROW[s], rot('Y', -s * turn_))
    c = HEAD + MOUTH; w, h = mouth; m = min(w, h)
    D['mouth'] = H @ Matrix.Translation(X * mouth_x) @ about(c + Z * .04, scl(w, .35 + .65 * m, h)) @ Matrix.Translation(Y * -.012 * (1 - m))
    D['hanky'] = H @ Matrix.Translation(Z * hanky_[0]) @ about(HEAD + Z * .32, rot('Y', hanky_[1])); D['trumpet'] = H @ about(HEAD + V((.60, .02, .03)), rot('Y', trumpet_) @ rot('X', trumpet_ * .4))
    return D


def chair_set(D, M=I4, fold=0., sag=0.):
    """The chair at M. fold runs from 0 (open) to 1 (flat). sag lets the canvas give under him."""
    turn_ = about(CROSS, rot('X', FOLD * fold)); A, B_ = M, M @ turn_; D['chair_A'] = A; D['chair_B'] = B_; D['sign'] = A
    # the canvas ends up flat between the frames
    up = (A_TOP - A_FOOT).normalized(); ang = lambda d: degrees(atan2(d.z, d.y))
    for n, t in (('cloth_1', .30), ('cloth_2', .62)):
        p = cloth(t); d = cloth(t - .05) - cloth(t + .05); flat = A_TOP - up * (2.95 * t) + V((0, .05, -.05)); a = (ang(up) - ang(d) + 180) % 360 - 180
        D[n] = M @ Matrix.Translation(p.lerp(flat, fold) - Z * sag * (1 - fold)) @ rot('X', a * fold) @ Matrix.Translation(-p)
    return D


GONE = scl(HIDDEN, HIDDEN, HIDDEN)


def put_away(D, *names):
    at = {'paper_1': PAPER, 'paper_2': PAPER, 'word': WORD, 'cloud': CLOUD, 'zed_1': ZEDS[0], 'zed_2': ZEDS[1], 'zed_3': ZEDS[2]}
    for n in names: D[n] = Matrix.Translation(Z * .5) @ GONE @ Matrix.Translation(-at.get(n, V((0, 0, .55))))
    return D


ZS, RINGS = ('zed_1', 'zed_2', 'zed_3'), ('ring_1', 'ring_2', 'ring_3')
LIE_HIPS = V((0, -.33, .84))
HEELS = [V((-.33, -1.05, 1.13)), V((.29, -1.08, 1.10))]


def asleep(f, N=96, stir=0.):
    """One breath in 96 frames: in for 40, out for 56. The belly lifts the newspaper and his eyebrows blow about."""
    p = ((f - 1) % N) / N; a = tau * p
    air = .5 - .5 * cos(pi * p / .42) if p < .42 else .5 + .5 * cos(pi * (p - .42) / .58)       # 1 when his lungs are full
    out = sin(pi * (p - .42) / .58) if p > .42 else 0
    flutter = out * sin(9 * a)
    fidget = stir * sin(2 * a)
    lie = -43 - 1.5 * air
    H = Matrix.Translation(LIE_HIPS + Z * (.015 * air)) @ rot('X', lie) @ Matrix.Translation(-HIP)
    belly = H @ about((0, .02, 1.45), rot('X', 3)) @ BELLY
    on_belly = [belly + V((-.36, -.50 - .06 * air, .33 + .08 * air)), V((1.22, .20, .30 + .02 * sin(a)))]       # one hand on the paper, the other hangs over the side
    tw = lambda s: rot('X', -66) @ rot('Z', s * 16 + 5 * fidget)
    D = figure(LIE_HIPS + Z * (.015 * air), lie, 6, (10 + 3 * air + 6 * stir * sin(4 * a), 14 + 5 * fidget, 10 * fidget), on_belly, [HEELS[0] + V((0, 0, .02 * fidget)), HEELS[1] + V((0, 0, .05 * max(0, fidget)))], (rot('X', -40) @ rot('Z', -40), None), (tw(-1), tw(1)), .085 * air, (0, -.3, 1),
               {-1: V((-1, .3, -.2)), 1: V((.6, .6, .2))})
    lid = LID_SHUT - 60 * stir * max(0, sin(2 * a + .6)) ** 3
    grump = stir * (.5 + .5 * sin(4 * a))
    expression(D, (lid, LID_SHUT), ((.035 * air + .035 * flutter - .03 * grump, 8 * flutter - 13 * grump), (.035 * air - .035 * flutter - .03 * grump, -8 * flutter - 13 * grump)),
               (.24 + .10 * out + .05 * flutter + .14 * grump, .20 + .34 * out + .05 * flutter), (0, 0), (.012 * air, 2 * flutter), 5 * flutter + 9 * stir * sin(6 * a), .02 * sin(a))
    chair_set(D, about((0, .0, 0), rot('Y', .5 * fidget)), 0, .012 * air); parasol_set(D, 1.6 * sin(a) + 1.2 * fidget, .05 * out)
    # the newspaper lies on the belly like a blanket
    nrm = (H.to_3x3() @ V((0, -1, 0))).normalized(); P0 = H @ V((.06, -.90 - .10 * air, 1.17))
    D['paper_1'] = Matrix.Translation(P0) @ rot('Z', 6) @ rot('X', lie + 2 * air) @ Matrix.Translation(-PAPER)
    D['paper_2'] = D['paper_1'] @ about(PAPER, rot('X', 5 - 9 * out * (.6 + .4 * sin(7 * a)) + 4 * air))
    for i, n in enumerate(ZS):       # one Z after the other rises from his mouth and grows on the way
        q = (p + .40 + i / 3) % 1; k = 1.25 * smoothstep(0, .16, q) * (.34 + .72 * q) * (1 - smoothstep(.90, 1, q)); q_ = q + 0
        c = V((.34 * sin(tau * q + .4) * (.4 + q) - .55 - .35 * q, .30 - .75 * q, 2.75 + 2.35 * q_)); k *= 1 - stir
        D[n] = Matrix.Translation(c) @ rot('Y', 14 * sin(tau * q + 1)) @ rot('Z', 12 * sin(tau * q)) @ scl(*[max(HIDDEN, k)] * 3) @ Matrix.Translation(-ZEDS[i])
    return put_away(D, 'word', 'cloud', *RINGS)


def mix_pose(P_, Q, t):
    """Between two poses, bone by bone, with turns taken the short way."""
    if t <= 0: return P_
    if t >= 1: return Q
    out = {}
    for n in P_:
        a, qa, sa = P_[n].decompose(); c, qc, sc = Q[n].decompose(); out[n] = Matrix.LocRotScale(a.lerp(c, t), qa.slerp(qc, t), sa.lerp(sc, t))
    return out


BEHIND = Matrix.Translation(V((0, 1.95, 0)))                # where the chair ends up when he jumps out of it
ASIDE = Matrix.Translation(V((.35, 1.70, 0)))               # and the parasol


def standing(lean=2., hip=V((0, 0, .93)), hands=None, breath=0., feet=None, head_=(4, 0, 0), chest=0., face=None, chair_at=BEHIND, fold=0., twist=0., elbow=None, hand_turn=(None, None), foot_turn=None, head_size=1., roll=0., yaw=0., flip=0.):
    hands = hands or [V((-.98, .12, 1.02)), V((.98, .12, 1.02))]
    D = figure(hip, lean, chest, head_, hands, feet or [V((-.40, .02, .14)), V((.40, .02, .14))], hand_turn, foot_turn or (rot('Z', -8), rot('Z', 8)), breath, (0, -1, .1), elbow, twist, roll, head_size, yaw)
    expression(D, **(face or CROSS_FACE)); chair_set(D, chair_at, fold); parasol_set(D, 0, flip, 0, ASIDE); return put_away(D, 'paper_1', 'paper_2', 'word', 'cloud', *ZS, *RINGS)


CROSS_FACE = dict(lids=(-8, -14), brows=((-.055, -19), (-.055, -19)), mouth=(.55, .16))
WIDE_FACE = dict(lids=(LID_OPEN, LID_OPEN), brows=((.12, 10), (.12, 10)), mouth=(.24, .26), hanky_=(.12, 0))


def drop(f):
    """Falls out of the sky, chair and all, and sleeps through the landing. Frame 41 is frame 1 of the sleep."""
    t = f - 1; D = asleep(1 + (t - 40) % 96)
    z = 15 * (1 - (t / 10) ** 1.7) if t < 10 else keys(t, [(10, 0), (13, 0), (17, .55), (21, 0), (24, .12), (27, 0)])
    q = keys(t, [(0, 1.08), (9, 1.08), (12, .74), (17, 1.10), (21, .92), (26, 1.02), (32, 1)]); M = Matrix.Translation(Z * z) @ rot('X', keys(t, [(0, 7), (10, 2), (17, -3), (22, 0)])) @ scl(1 / sqrt(q), 1 / sqrt(q), q)
    man = Matrix.Translation(Z * keys(t, [(0, .25), (10, .1), (12, -.05), (16, .42), (22, -.03), (26, .05), (30, 0)]))      # he lifts off the canvas for a moment
    loose = {'hips', 'chest', 'belly', 'head', 'mouth', 'hanky', 'trumpet', 'paper_1', 'paper_2'} | {n + q_ for n in ('eyes_', 'lid_', 'brow_', 'arm_', 'fore_', 'hand_', 'thigh_', 'shin_', 'foot_') for q_ in 'RL'}
    out = {}
    for n, m in D.items(): out[n] = M @ (man @ m if n in loose else m)
    small = keys(t, [(0, HIDDEN), (26, HIDDEN), (38, 1)])
    for i, n in enumerate(ZS): c = D[n] @ ZEDS[i]; out[n] = about(c, scl(small, small, small)) @ D[n]
    out['root'] = I4; return put_away(out, 'word', 'cloud', *RINGS)


def wake(f):
    """Eyes wide open, straight up into the air, the paper flies off, and he lands in front of his chair. Frame 25 is frame 1 of the shout."""
    t = f - 1; S0 = asleep(1); end = standing()
    if t < 4: D = mix_pose(S0, startled(t), smoothstep(0, 3, t))
    elif t <= 14:
        u = (t - 4) / 10; arc = V((0, .10 * (1 - u), .82 + (.93 - .82) * u + 1.75 * 4 * u * (1 - u) * .62)); s = sin(pi * u)
        hands = [V((-1.05 - .25 * s, .1, 1.1 + 1.5 * s + arc.z - .9)), V((1.05 + .25 * s, .1, 1.1 + 1.5 * s + arc.z - .9))]
        feet = [V((-.42, -1.2 * (1 - u) ** 2 - .25 * s, max(.14, arc.z - .86 + .20 * s))), V((.42, -1.2 * (1 - u) ** 2 - .05 * s, max(.14, arc.z - .86 + .05 * s)))]
        J = standing(-40 * (1 - u) + 4 * u, arc, hands, .05, feet, (10, 0, 0), 0, WIDE_FACE); D = mix_pose(startled(4), J, smoothstep(0, 3, t - 4))
    else:
        dip = keys(t, [(14, 0), (17, -.22), (21, .02), (24, 0)]); D = standing(2 + 40 * -dip, V((0, 0, .93 + dip)), None, 0, None, (4 + 30 * dip, 0, 0), 0, WIDE_FACE); D = mix_pose(D, end, smoothstep(17, 24, t))
    k = smoothstep(4, 12, t); chair_set(D, Matrix.Translation(V((0, 1.95 * k, 0))) @ rot('X', -10 * sin(pi * min(1, max(0, (t - 4) / 9))))); k = smoothstep(3, 9, t)
    parasol_set(D, 13 * sin(pi * min(1, max(0, (t - 3) / 13))) - 4 * sin(pi * min(1, max(0, (t - 16) / 8))), 0, 0, mix_pose({'c': I4}, {'c': ASIDE}, k)['c'])
    u = max(0, t - 3) / 20; p = V((-1.6 * u - .5 * sin(5 * u), -.9 - 1.3 * u, 1.45 + 6.4 * u - 7.6 * u * u)); g = keys(t, [(15, 1), (22, HIDDEN)])     # the news sails away
    if t > 3: D['paper_1'] = Matrix.Translation(p) @ rot('X', -50 + 300 * u) @ rot('Y', 160 * u) @ scl(g, g, g) @ Matrix.Translation(-PAPER); D['paper_2'] = D['paper_1'] @ about(PAPER, rot('X', 26 * sin(14 * u)))
    if t > 3: put_away(D, *ZS)
    else:
        for i, n in enumerate(ZS): c = S0[n] @ ZEDS[i]; q = max(HIDDEN, 1 - t / 3); D[n] = about(c, scl(q, q, q)) @ S0[n]
    D['root'] = I4; return put_away(D, 'word', 'cloud', *RINGS)


def startled(t):
    """Still in the chair, stiff as a board."""
    D = asleep(1); H = LIE_HIPS + Z * .10
    E = figure(H, -38, 10, (14, 0, 0), [V((-1.0, -.2, 1.35)), V((1.0, -.2, 1.35))], [HEELS[0] + V((-.12, .02, .16)), HEELS[1] + V((.12, .02, .22))], (None, None), (rot('X', -80), rot('X', -80)), .10, (0, -.3, 1)); expression(E, **WIDE_FACE)
    for n in D: E.setdefault(n, D[n])
    return E


BANG = 21                              # the frame of the shout on which the crowd flies


def shout(f):
    """Breathes in until frame 20, shouts on 21, holds it until 44. The parasol stays inside out, everything else is back where it was on frame 61."""
    t = f - 1; T0 = BANG - 1
    if t <= T0:
        u = smoothstep(0, 13, t); q = u + .04 * sin(t * 1.9) * u; tip = 2 - 20 * u
        D = standing(tip, V((0, .10 * u, .93 + .04 * u)), [V((-.98 - .16 * u, .12 + .42 * u, 1.02 + .55 * u)), V((.98 + .16 * u, .12 + .42 * u, 1.02 + .55 * u))], .24 * q, None, (4 - 14 * u, 0, 0), -6 * u,
                     dict(lids=(-8 + 60 * u, -14 + 66 * u), brows=((-.055 + .12 * u, -19 + 24 * u), (-.055 + .12 * u, -19 + 24 * u)), mouth=(.55 - .33 * u, .16 + .12 * u), hanky_=(.05 * u, 0), trumpet_=-14 * u), head_size=1 + .06 * u)
    else:
        go_ = smoothstep(T0, T0 + 2, t); back = smoothstep(43, 57, t); k = go_ * (1 - back); r = k * (1 - .25 * smoothstep(T0 + 4, 43, t)); jit = r * sin(t * 2.9)
        D = standing(2 + 20 * k, V((0, .16 * k, .93 - .06 * k)), [V((-.98 - .22 * k, .12 + .62 * k, 1.02 + .18 * k + .03 * jit)), V((.98 + .22 * k, .12 + .62 * k, 1.02 + .18 * k - .03 * jit))], .03 * (1 - k) - .02 * k, None, (4 - 24 * k + 1.5 * jit, 2 * jit, 0), 6 * k,
                     dict(lids=(-8 - 14 * k, -14 - 8 * k), brows=((-.055 - .030 * k + .010 * jit, -19 - 13 * k), (-.055 - .030 * k - .010 * jit, -19 - 13 * k)), mouth=(.55 + .53 * k + .03 * jit, .16 + 1.06 * k - .06 * jit), hanky_=(.52 * r + .05 * jit, 22 * r + 9 * jit), trumpet_=24 * r + 8 * jit), head_size=1 + .20 * k)
        for i, n in enumerate(RINGS):    # the last of the three rings is still wide when it fades
            q = (t - T0 - 4 * i) / 13
            if 0 < q < 1.35: s = min(1, .06 + .94 * q ** .8); fade = 1 - smoothstep(1.0, 1.35, q); D[n] = about((0, 0, 0), scl(s, s, max(HIDDEN, (.55 + .85 * s) * fade)))
        q = t - T0; s = keys(q, [(0, .15), (3, 1.28), (6, .94), (9, 1), (22, 1), (27, HIDDEN)])
        if q < 27: D['word'] = Matrix.Translation(V((.05 * jit, 0, .06 * jit))) @ about(WORD, rot('Y', -5 + 3 * jit) @ scl(s, s, s))
    chair_set(D, BEHIND @ rot('X', -5 * (smoothstep(T0, T0 + 3, t) - smoothstep(30, 44, t))))
    parasol_set(D, keys(t, [(0, 0), (T0, -3), (T0 + 3, 15), (T0 + 8, 8), (43, 9), (50, -3), (56, 1), (60, 0)]) + (1.6 * sin(t * 2.3) if T0 + 2 < t < 43 else 0), keys(t, [(0, 0), (13, -.05), (T0, -.12), (T0 + 2, 1.15), (T0 + 5, .92), (T0 + 8, 1)]), 0, ASIDE)
    D['root'] = I4; return D


def carried(M=I4):
    """Where the folded chair is when he has it under his right arm."""
    c = (A_TOP + A_FOOT) / 2; d = (A_TOP - A_FOOT).normalized()
    # long side along Y, its width upright
    flat = Matrix((V((0, 0, 1)), V((0, 1, 0)).cross(V((0, 0, 1))) * -1, V((0, 1, 0)))).transposed()
    have = Matrix((X, X.cross(d) * 1, d)).transposed()
    R3 = flat @ have.transposed()
    return M @ Matrix.Translation(CARRY) @ rot('X', 4) @ R3.to_4x4() @ Matrix.Translation(-c)


def parasol_carried(M=I4):
    """The closed parasol rides on top of the chair."""
    return M @ Matrix.Translation(CARRY + V((-.16, .25, .56))) @ ALONG.rotation_difference(V((.05, .99, .10)).normalized()).to_matrix().to_4x4() @ Matrix.Translation(-(POLE + ALONG * 2.2))


CARRY = V((-1.10, .16, 1.20))


def fold_up(f):
    """Turns round, claps the chair together, tucks it under his arm. Starts as he stands, ends on frame 1 of the stomp."""
    t = f - 1; end = stomp(1)
    turned_ = keys(t, [(0, 0), (9, 1), (27, 1), (38, 0)]); fold = keys(t, [(12, 0), (16, .12), (20, 1.06), (22, 1)]); up = smoothstep(22, 34, t)
    step = V((0, .55 * turned_, 0)); reach = smoothstep(5, 11, t) * (1 - smoothstep(28, 36, t)); yaw = 150 * turned_
    face = dict(lids=(-4, -10), brows=((-.055, -19), (-.055, -19)), mouth=(.45 + .14 * sin(t * 1.3), .18 + .10 * sin(t * 1.3 + 1)))
    hop = .10 * abs(sin(pi * t / 9)) * (t < 9) + .10 * abs(sin(pi * (t - 27) / 11)) * (27 < t < 38)
    M0 = BEHIND; c = (A_TOP + A_FOOT) / 2; M1 = carried(); clap = Matrix.Translation(V((0, -.25 * keys(t, [(12, 0), (20, 1)]), .10 * keys(t, [(12, 0), (17, 1), (21, 0)]))))
    M = mix_pose({'c': clap @ M0}, {'c': M1}, up)['c']
    grip = [M @ (c + V((s * .8, 0, 0)) + (A_TOP - A_FOOT) * .18) for s in (1, -1)]
    free = [V((-.98, .12, 1.02)) + step, V((.98, .12, 1.02)) + step]
    hands = [free[i].lerp(grip[i], reach) for i in (0, 1)]
    feet = [step + rot('Z', yaw) @ V((-.40, .02, .14)) + Z * max(0, hop), step + rot('Z', yaw) @ V((.40, .02, .14)) + Z * max(0, hop - .03)]
    ft = (rot('Z', yaw - 8), rot('Z', yaw + 8)); el = {s: rot('Z', yaw).to_3x3() @ V((s * .9, .5, -.2)) for s in (-1, 1)}
    D = figure(V((0, 0, .93 + hop - .10 * reach * (1 - up))) + step, 2 + 14 * reach * (1 - up), 0, (6 + 8 * reach, 0, 0), hands, feet, (None, None), ft, 0, rot('Z', yaw).to_3x3() @ V((0, -1, .1)), el, 0, 0, 1, yaw)
    expression(D, **face); chair_set(D, M, max(0, fold)); put_away(D, 'paper_1', 'paper_2', 'word', *ZS, *RINGS); D['cloud'] = cloud_at(D, t, keys(t, [(24, HIDDEN), (34, 1.1), (40, 1)]))
    parasol_set(D); D = mix_pose(standing(flip=1.), D, smoothstep(0, 4, t)) if t < 4 else D
    D = mix_pose(D, end, smoothstep(33, 40, t)); D['root'] = I4
    return parasol_set(D, 0, 1, smoothstep(20, 26, t), mix_pose({'c': ASIDE}, {'c': parasol_carried(stomp_sway(1))}, smoothstep(24, 36, t))['c'])


def cloud_at(D, t, k):
    p = D['head'] @ (HEAD + Z * 1.30); w = tau * t / 24
    return Matrix.Translation(p + V((.04 * sin(w), 0, .05 * sin(2 * w)))) @ rot('Y', 9 * sin(w)) @ scl(k, k * 1, k * (1 + .10 * sin(4 * w))) @ Matrix.Translation(-CLOUD)


STEP = .62                              # half a step. One loop covers 4 x STEP x SIZE metres


def stomp_hip(a): return V((.05 * sin(a), 0, .84 + .09 * abs(sin(a)) ** .8))
def stomp_sway(f, N=24): a = tau * (f - 1) / N; return about((-.9, 0, 1.2), rot('X', 3.5 * sin(2 * a))) @ Matrix.Translation(stomp_hip(a) - V((0, 0, .90)))


def stomp(f, N=24):
    """Two angry steps with the chair under his arm. In place: the game moves him along -Y."""
    p = ((f - 1) % N) / N; a = tau * p; feet, turns = [], []
    for s in (0, .5):
        q = (p + s) % 1
        if q < .5: y, z, r = -STEP + 4 * STEP * q, 0, keys(q, [(0, -22), (.07, 0), (.38, 0), (.5, 34)])
        else: u = (q - .5) * 2; y, z, r = STEP - 2 * STEP * smoothstep(0, 1, u), .42 * sin(pi * u) ** .9, 34 - 56 * u
        feet.append(V(((-.36, .36)[s > 0], y + .02, .14 + z + .27 * sin(radians(max(0, r)))))); turns.append(rot('X', r) @ rot('Z', (-8, 8)[s > 0]))
    land = abs(cos(a)); hip = stomp_hip(a); swing = cos(a)
    D = figure(hip, 11, 2, (3 + 5 * abs(sin(a)), 5 * sin(a), 5 * swing), [stomp_sway(f) @ (CARRY + V((.05, -.42, .80))), V((.95, .10 - .62 * swing, 1.28 + .22 * abs(swing)))], feet, (None, None), turns, .015 * sin(2 * a), (0, -1, .1), {-1: V((.1, .8, -1)), 1: V((.9, .7, -.3))}, 9 * swing, 4 * sin(a))
    talk = .5 + .5 * sin(4 * a); expression(D, (-4, -10), ((-.055 + .015 * talk, -19), (-.055 + .015 * talk, -19 - 3 * talk)), (.42 + .20 * talk, .14 + .26 * talk), (0, 0), (.03 * abs(sin(a)), 4 * sin(a)), 7 * sin(2 * a))
    sway = stomp_sway(f); chair_set(D, carried(sway), 1); parasol_set(D, 0, 1, 1, parasol_carried(sway)); put_away(D, 'paper_1', 'paper_2', 'word', *ZS, *RINGS); D['cloud'] = cloud_at(D, f - 1, 1); return D


def animate(rig):
    big, small = scl(SIZE, SIZE, SIZE), scl(1 / SIZE, 1 / SIZE, 1 / SIZE)
    go_ = lambda fn: (lambda f: move(rig, {n: big @ m @ small for n, m in fn(f).items()}))
    clip(rig, 'Grandpa_Drop', 41, go_(drop), 1)
    clip(rig, 'Grandpa_Sleep', 97, go_(asleep), 1)
    clip(rig, 'Grandpa_Stir', 97, go_(lambda f: asleep(f, stir=1.)), 1)
    clip(rig, 'Grandpa_Wake', 25, go_(wake), 1)
    clip(rig, 'Grandpa_Shout', 61, go_(shout), 1)
    clip(rig, 'Grandpa_Fold', 41, go_(fold_up), 1)
    clip(rig, 'Grandpa_Stomp', 25, go_(stomp), 1)
    rest(rig)
