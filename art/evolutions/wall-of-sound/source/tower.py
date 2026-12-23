"""Towers of speakers that shoot out of the ground, taller than the car, and wobble with every beat.

Who puts up a stage? The road crew. Who works underground? Moles. This one came up with his own tower, hangs on for dear life
and holds the plug. Nobody has plugged it in, but the music plays anyway.
"""
BEAT = 24                                   # frames from one hit to the next. Two per loop: the tower swings left, then right

SIZE = 1.2                                  # everything below is measured before this last step

# bottom to top: name of the front, width, depth, height, colour, trim, turn in degrees, shift in x
STACKS = {
    'A': (('sub', 1.90, 1.45, 1.42, 'coral', 'cream', -4, 0), ('pair', 1.62, 1.22, 1.00, 'teal', 'eqyel', 7, .06), ('horn', 1.28, 1.05, .84, 'yellow', 'navy', -9, -.07), ('head', .98, .88, .72, 'pink', 'cream', 6, .03)),
    'B': (('sub', 1.84, 1.45, 1.36, 'blue', 'cream', 5, 0), ('horn', 1.50, 1.20, .90, 'orange', 'navy', -8, -.07), ('pair', 1.42, 1.08, .90, 'red', 'eqyel', 9, .07), ('head', 1.00, .90, .76, 'eqlime', 'cream', -5, -.02)),
}


def levels(stack):
    z, out = 0, []
    for q in stack:
        out.append(z)
        z += q[3]
    return out, z


def woofer(b, c, r, bone, box, dust='gold'):
    """A cone in a chrome ring. The ring belongs to the cabinet, the cone jumps on its own bone"""
    M = FRONT(c)
    b.bone = box
    with b.on(M):
        e = .10 + .17 * r                                                       # how far the rim stands out, deep enough for a real cone
        b.lathe([(r * 1.20, -.02), (r * 1.18, e * .75), (r * 1.13, e), (r * 1.02, e), (r * .99, e * .9), (r * .97, -.01)], ['navy', 'chrome', 'chrome', 'chrome', 'ink'], 26, cap=False)
        for i in range(8):
            w = tau * (i + .5) / 8
            b.ball((r * 1.075 * cos(w), r * 1.075 * sin(w), e), r * .042, 'navy', 6, 3)
    b.bone = bone
    with b.on(M):
        b.lathe([(r * .985, e * .62), (r * .91, e * .86), (r * .82, e * .66), (r * .34, .035)], ['rubber', 'rubber', 'navy'], 26, cap=False)
        b.ball((0, 0, .03), (r * .37, r * .37, r * .26), dust, 16, 7)


def cabinet(b, i, q, z):
    kind, w, d, h, colour, trim, turn_, dx = q
    box, cone = 'box%d' % (i + 1), 'cone%d' % (i + 1)
    b.bone = box
    y = -d / 2
    with b.at((dx, 0, z), (0, 0, turn_)):
        b.box((w, d, h - .035), colour, .085, T((0, 0, h / 2)), 2)
        b.box((w + .035, d + .035, .11), trim, .03, T((0, 0, .125)), 1)
        # metal corners and rubber feet, a stage case after all
        for s in (-1, 1):
            for t in (-1, 1):
                for u in (.075, h - .075):
                    b.box((.17, .17, .15), 'steel', .035, T((s * (w / 2 - .062), t * (d / 2 - .062), u)), 1)
        # sides: a grille and a handle
        for s in (-1, 1):
            a, g = d * .30, h * .24
            b.prism([(-a, -g), (a, -g), (a, g), (-a, g)], .05, 'grille', 'navy', .012, frame(Y * s, Z, X * s, (s * w / 2, 0, h * .47)), art=('grille', -a, -g, a, g))
            b.tube([(s * (w / 2), -.20, h * .85), (s * (w / 2 + .085), -.16, h * .85), (s * (w / 2 + .085), .16, h * .85), (s * (w / 2), .20, h * .85)], .030, 'navy', 7, sm=2)
        # back: a panel with a sign or a volume dial that goes to eleven, and a vent
        if kind in ('sub', 'horn'):
            r = h * .30
            b.prism([(-r, -r), (r, -r), (r, r), (-r, r)], .05, 'plate', 'cream', .012, BACK((0, d / 2, h * .53)), art=('plate', -r, -r, r, r))
        else:
            r = h * .30
            b.lathe([(r * 1.06, -.02), (r * 1.06, .03)], 'navy', 26, aim((0, d / 2, h * .53), Y))
            b.disc((0, d / 2 + .034, h * .53), Y, r, 'knob', 26)
            e = radians(-45)
            b.lathe([(r * .36, 0), (r * .40, .05), (r * .34, .13), (0, .145)], 'red', 16, aim((0, d / 2 + .03, h * .53), Y))
            b.tube([(-r * .04 * cos(e), d / 2 + .175, h * .53 + r * .04 * sin(e)), (-r * .30 * cos(e), d / 2 + .165, h * .53 + r * .30 * sin(e))], .018, 'cream', 6, ends=True)
        if kind == 'sub':
            woofer(b, (0, y, h * .54), h * .335, cone, box)
            b.bone = box
            for s in (-1, 1):
                b.lathe([(.105, -.01), (.115, .050), (.080, .058), (.070, .008), (0, .008)], ['chrome', 'chrome', 'ink', 'ink'], 14, FRONT((s * w * .405, y, h * .20)), cap=False)
                b.prism(star(.085, .5), .04, 'eqyel', 'eqyel', .010, FRONT((s * w * .405, y - .012, h * .86)))
        elif kind == 'pair':
            for s in (-1, 1):
                woofer(b, (s * w * .245, y, h * .50), h * .270, cone, box)
            b.bone = box
            b.box((.10, .11, h * .56), trim, .03, T((0, y - .02, h * .50)), 1)
            for k in range(3):
                b.ball((0, y - .078, h * (.34 + .16 * k)), .036, ('eqcor', 'eqyel', 'eqlime')[k], 8, 4)
        elif kind == 'horn':
            # a square horn with a deep throat, over a row of level lights
            a, g = w * .37, h * .255
            rows = [((0, 0, -.02), a * 1.08, g * 1.10), ((0, 0, .20), a * 1.14, g * 1.18), ((0, 0, .225), a * 1.10, g * 1.13), ((0, 0, .215), a * 1.01, g * 1.02), ((0, 0, .12), a * .74, g * .70), ((0, 0, .045), a * .44, g * .42), ((0, 0, .02), a * .36, g * .34), ((0, 0, .02), 0, 0)]
            with b.on(FRONT((0, y, h * .60))):
                b.loft([(c, X * u, Y * v) for c, u, v in rows], ['navy', 'chrome', 'chrome', 'cream', 'cream', 'ink', 'ink'], 28, k=.42, cap=False)
                b.bone = cone
                b.ball((0, 0, .03), (a * .30, g * .30, .09), 'gold', 12, 6)
                b.bone = box
            for k in range(7):
                b.box((w * .085, .05, .105), ('eqteal', 'eqteal', 'eqlime', 'eqlime', 'eqyel', 'eqyel', 'eqcor')[k], .02, T(((k - 3) * w * .115, y - .012, h * .245)), 1)
        else:
            woofer(b, (0, y, h * .40), h * .235, cone, box)
            b.bone = box
            for s in (-1, 1):
                with b.on(FRONT((s * w * .33, y, h * .76))):
                    b.lathe([(.125, -.02), (.130, .060), (.110, .072), (.095, .062), (.040, .010)], ['navy', 'chrome', 'chrome', 'ink'], 16, cap=False)
                    b.ball((0, 0, .012), (.060, .060, .045), 'gold', 10, 5)


def cable(b, points, ws, r=.032):
    b.tube(points, r, 'ink', 7, sm=4, ws=ws, ends=True)


def mole(b, z):
    """Kev from the road crew: ear defenders, thick glasses, work vest, and a plug that belongs somewhere"""
    b.bone = 'mole'
    c = V((0, .02, z))
    # body, lying on his belly over the edge of the top cabinet would hide him, so he sits
    rows = [(.0, .0, 0), (.02, .30, .02), (.16, .405, .0), (.36, .40, .0), (.56, .345, .01), (.74, .31, .0), (.93, .315, -.02), (1.08, .27, -.02), (1.18, .15, -.01), (1.21, 0, 0)]
    b.loft([(c + V((0, y, h)), X * r, Y * r * .92) for h, r, y in rows], 'maroon', 20)
    # pale belly
    b.ball(c + V((0, -.165, .33)), (.27, .245, .235), 'dillo', 14, 8)
    # work vest: two front panels with a reflecting stripe, open at the front
    for s in (-1, 1):
        rr = [(.10, .425), (.30, .428), (.52, .380), (.66, .345)]
        for lo, hi, col in ((.10, .24, 'eqcor'), (.24, .33, 'cream'), (.33, .66, 'eqcor')):
            pts = []
            for k in range(9):
                w = radians(34 + 146 * k / 8) * s
                pts.append(w)
            hs = [lo, (lo + hi) / 2, hi]
            grid = [[c + V((sin(w) * (interp(rr, h) + .012), -cos(w) * (interp(rr, h) + .012) * .93, h)) for w in pts] for h in hs]
            v0, f0 = len(b.v), len(b.f)
            idx = [[b.vt(p) for p in row] for row in grid]
            inn = [[b.vt(p + (V((c.x, c.y, p.z)) - p).normalized() * .03) for p in row] for row in grid]
            for u in range(len(hs) - 1):
                for k in range(8):
                    b.fc([idx[u][k], idx[u][k + 1], idx[u + 1][k + 1], idx[u + 1][k]], col)
            for u in range(len(hs) - 1):
                for k in (0, 8): b.fc([idx[u][k], idx[u + 1][k], inn[u + 1][k], inn[u][k]], col)
            for u in (0, len(hs) - 1):
                for k in range(8): b.fc([idx[u][k], idx[u][k + 1], inn[u][k + 1], inn[u][k]], col)
            # faces outwards
            for f in range(f0, len(b.f)):
                p = [b.v[i] for i in b.f[f]]
                m = sum(p, V((0, 0, 0))) / len(p)
                n = (p[1] - p[0]).cross(p[2] - p[0])
                if n.dot(m - V((c.x, c.y, m.z))) < 0 and abs(n.normalized().z) < .8: b.f[f].reverse()
                if b.uv[f][1] is None: b.uv[f][1] = [(.1 + .8 * k / 4, .15 + .7 * ((b.v[i].z - z - lo) / (hi - lo))) for k, i in enumerate(b.f[f])]
    # feet over the edge of the cabinet
    for s in (-1, 1):
        b.ball(c + V((s * .23, -.40, .085)), (.135, .20, .10), 'pink', 12, 7, rot=(-14, 0, s * 14))
        for k in (-1, 0, 1):
            b.ball(c + V((s * .23 + k * .070 - s * .045, -.575, .095)), (.036, .062, .036), 'cream', 7, 4)
    # head: snout, nose, teeth
    b.bone = 'molehead'
    h = c + V((0, -.02, .93))
    b.loft([(h + V((0, y, u)), X * a, Z * g) for y, u, a, g in ((-.12, -.02, .0, .0), (-.14, -.02, .235, .195), (-.28, -.045, .205, .160), (-.41, -.055, .150, .118), (-.505, -.050, .095, .080), (-.54, -.048, 0, 0))], 'dogdk', 16)
    b.ball(h + V((0, -.56, -.022)), (.095, .075, .078), 'pink', 12, 7)
    b.tube([h + V((x, -.40 + .55 * x * x * 6 - .010, -.165 + .9 * x * x)) for x in (-.13, -.065, 0, .065, .13)], .020, 'mouth', 6, ends=True)
    for s in (-1, 1):
        b.box((.060, .030, .085), 'tooth', .012, T(h + V((s * .034, -.425, -.205)), (8, 0, 0)), 1)
        # glasses as thick as jam jars, and eyes that fill them
        e = h + V((s * .150, -.255, .135))
        look_ = (s * .20, -1, .10)
        b.eye(e, .125, look_, look=(-.12 * s, .04), art='eye', n=18, flat=.55, rim=None)
        b.ring((0, 0, 0), .138, .028, 'eqyel', 20, 6, M=aim(e, look_))
        b.tube([e + V((s * .125, .03, .0)), e + V((s * .175, .18, .0)), h + V((s * .30, .06, .10))], .018, 'eqyel', 6, sm=2)
        # brows, worried
        b.tube([h + V((s * .065, -.300, .335)), h + V((s * .150, -.300, .322)), h + V((s * .245, -.245, .268))], [.020, .030, .014], 'ink', 7, sm=2, ends=True)
        # ear defenders
        b.lathe([(.125, -.03), (.150, 0), (.145, .055), (.105, .090), (0, .096)], ['ink', 'coral', 'coral', 'coral'], 18, aim(h + V((s * .290, .02, .06)), (s, 0, .06)))
        b.disc(h + V((s * .393, .02, .066)), (s, 0, .06), .075, 'eqyel', 14, bulge=.012)
        # whiskers of hair
    b.tube([h + V((x, -.36, .115)) for x in (-.035, .035)], .020, 'eqyel', 6)
    b.tube([h + V((s, .02, dz)) for s, dz in ((-.330, .10), (-.325, .22), (-.20, .335), (0, .375), (.20, .335), (.325, .22), (.330, .10))], [(.050, .022)] * 7, 'coral', 8, up=Y, sm=3)
    for k, (x, q) in enumerate(((-.06, -22), (0, 0), (.06, 24))):
        b.tube([h + V((x * .5, .0, .27)), h + V((x, -.015, .43)), h + V((x * 2.2, -.04, .49))], [.035, .028, .006], 'maroon', 6, sm=2, ends=True)
    # arms. The left one holds up the plug, the right one holds on to the cabinet
    for s, n in ((1, 'armL'), (-1, 'armR')):
        b.bone = n
        a = c + V((s * .315, -.03, .60))
        e, w = (a + V((.20, -.13, .03)), a + V((.27, -.25, .30))) if s > 0 else (a + V((-.21, -.06, -.20)), a + V((-.12, -.21, -.46)))
        b.tube([a, e, w], [.105, .095, .085], 'maroon', 10, sm=3, ends=True)
        b.tube([a.lerp(e, .0), a.lerp(e, .55)], [.128, .122], 'eqcor', 10)
        up_ = V((0, -.25, 1)) if s > 0 else V((-.1, -.75, -.65))
        with b.on(aim(w, up_, -Y)):
            b.ball((0, .02, .10), (.150, .075, .145), 'pink', 12, 7)
            for k in range(4):
                x = (k - 1.5) * .070
                b.tube([(x, .02, .17), (x * 1.25, .035, .29), (x * 1.3, .085, .35)], [.036, .030, .008], 'cream', 6, sm=2, ends=True)
            if s > 0:
                with b.at((0, .115, .10), (0, 90, 0)):      # the plug, two pins, nowhere to go
                    b.lathe([(.040, -.22), (.075, -.15), (.095, -.06), (.120, -.03), (.120, .07), (.095, .10), (0, .10)], ['ink', 'eqyel', 'eqyel', 'eqyel', 'eqyel', 'eqyel'], 14)
                    for t in (-1, 1): b.box((.030, .022, .15), 'chrome', .006, T((t * .050, 0, .165)), 1)


def trumpet(b, z):
    """Tower B ends in a brass horn"""
    b.bone = 'horn'
    b.lathe([(.20, 0), (.21, .04), (.09, .10), (.085, .22)], ['navy', 'gold', 'gold'], 16, T((0, .05, z)))
    p = [(0, .05, z + .20), (0, .20, z + .34), (0, .22, z + .56), (0, .02, z + .70), (0, -.24, z + .74)]
    b.tube(p, [.085, .095, .115, .150, .200], 'gold', 16, sm=4)
    with b.on(aim((0, -.22, z + .74), (0, -1, .10), Z)):
        b.lathe([(.20, 0), (.25, .12), (.34, .24), (.47, .33), (.62, .385), (.640, .400), (.625, .415), (.46, .355), (.32, .26), (.21, .14), (.15, .0), (0, -.02)],
                lambda i, j: 'gold' if i < 6 else 'navy' if i > 8 else ('cream', 'eqcor')[(j // 3) % 2], 30, cap=False)
        b.bone = 'hornball'
        b.ball((0, 0, .20), (.115, .115, .10), 'eqyel', 12, 6)


def ground(b, seed):
    """Broken ground round the foot. It hides where the tower comes from"""
    q = random.Random(seed)
    b.bone = 'dirt'
    n = 26
    lumps = [q.uniform(.80, 1.2) for _ in range(n)]
    def ring(r, z): return [V((r * (1 + .05 * lumps[k]) * cos(tau * k / n), .90 * r * (1 + .05 * lumps[k]) * sin(tau * k / n), z * lumps[k])) for k in range(n)]
    v0, f0 = len(b.v), len(b.f)
    rows = [[b.vt(p) for p in ring(r, z)] for r, z in ((1.86, -.06), (1.66, .10), (1.42, .27), (1.20, .30), (1.02, .16), (.95, -.10))]
    for a, c in zip(rows, rows[1:]):
        for k in range(n): b.fc([a[k], a[(k + 1) % n], c[(k + 1) % n], c[k]], 'dust')
    b.close(v0, f0, None)
    m = V((0, 0, 0))
    if sum((b.v[b.f[f0 + k][1]] - b.v[b.f[f0 + k][0]]).cross(b.v[b.f[f0 + k][2]] - b.v[b.f[f0 + k][0]]).z for k in range(2 * n)) < 0:
        for f in range(f0, len(b.f)):
            b.f[f].reverse()
            if b.uv[f][1]: b.uv[f][1].reverse()
    for k in range(11):                                     # slabs of the road, pushed up and outwards
        w = tau * (k + q.uniform(-.25, .25)) / 11
        r = q.uniform(1.34, 1.52)
        s = q.uniform(.24, .36)
        pts = [(s * q.uniform(.8, 1.15) * cos(tau * j / 6 + .3), s * q.uniform(.7, 1.1) * sin(tau * j / 6 + .3)) for j in range(6)]
        with b.at((r * cos(w), .92 * r * sin(w), .27), (0, 0, degrees(w))):
            with b.at((0, 0, 0), (0, q.uniform(-62, -38), q.uniform(-20, 20))):
                b.prism(pts, .11, 'dust', 'brown', .022)
    for k in range(12):
        w = q.uniform(0, tau); r = q.uniform(1.75, 2.25); s = q.uniform(.06, .13)
        b.ball((r * cos(w), .92 * r * sin(w), s * .5), (s, s * .85, s * .75), 'dust', 7, 5, rot=(0, 0, q.uniform(0, 90)))


def tower(kind):
    root = empty('SpeakerTower_' + kind)
    stack = STACKS[kind]
    zs, top = levels(stack)
    O = lambda z, y=0: ((0, y, z), (0, y, z + .3))
    bones = {'root': (*O(0), None), 'dirt': (*O(0), 'root')}
    for i, z in enumerate(zs):
        bones['box%d' % (i + 1)] = (*O(z), 'box%d' % i if i else 'root')
        bones['cone%d' % (i + 1)] = (*O(z + stack[i][3] / 2, -stack[i][2] / 2), 'box%d' % (i + 1))
    if kind == 'A':
        c = V((0, .02, top))
        bones.update({'mole': (*O(top), 'box4'), 'molehead': (*O(top + .80), 'mole'), 'armL': (*[tuple(c + V((.315, -.03, .60)) + V((0, 0, k))) for k in (0, .3)], 'mole'),
                      'armR': (*[tuple(c + V((-.315, -.03, .60)) + V((0, 0, k))) for k in (0, .3)], 'mole')})
    else:
        bones.update({'horn': (*O(top), 'box4'), 'hornball': (*O(top + .74, -.4), 'horn')})
    rig = armature('SpeakerTower_%s_Rig' % kind, bones, root)
    b = B()
    for i, (q, z) in enumerate(zip(stack, zs)): cabinet(b, i, q, z)
    # one long cable down the back
    pts, ws = [], []
    for i in range(3, -1, -1):
        kindq, w, d, h, *_, turn_, dx = stack[i]
        s = 1 if i % 2 else .86
        pts += [(s * w * .44, d / 2 + .05, zs[i] + h * .80), (s * w * .43, d / 2 + .15, zs[i] + h * .35)]
        ws += [{'box%d' % (i + 1): 1}] * 2
    cable(b, pts + [(.74, .86, .06)], ws + [{'box1': 1}])
    if kind == 'A':
        mole(b, top)
        hand = c + V((.585, -.28, .90))
        cable(b, [(.30, .50, zs[3] + .35), (.46, .52, top + .02), (.62, .30, top + .16), (.76, .00, top + .46), hand + V((.27, -.24, .02)), hand + V((.17, -.12, .06))],
              [{'box4': 1}, {'box4': 1}, {'box4': .5, 'mole': .5}, {'mole': .4, 'armL': .6}, {'armL': 1}, {'armL': 1}], .026)
    else:
        trumpet(b, top)
    ground(b, 3 if kind == 'A' else 8)
    ob = b.make('SpeakerTower_%s_Mesh' % kind, None, rig=rig, sharp=40)
    motion(rig, kind, stack, zs, top)
    shrink(root, SIZE)
    return root


def motion(rig, kind, stack, zs, top):
    C = [V((0, 0, z)) for z in zs]
    n = kind == 'A'

    def pose_(lean, squash, pump, shift=(0, 0, 0, 0), dirt=1, sink=0, t=0, fear=0):
        """lean: degrees per cabinet, squash: height of each, pump: how far each cone jumps out, shift: metres each one is off its place"""
        D = {'root': I4, 'dirt': Matrix.Diagonal((.75 + .25 * min(1, dirt), .75 + .25 * min(1, dirt), max(.001, dirt), 1))}
        M = Matrix.Translation(Z * sink)
        for i in range(4):
            k = squash[i]
            w = 1 / sqrt(max(k, .05))
            M = M @ Matrix.Translation(C[i] + Z * shift[i]) @ E3(0, lean[i], .25 * lean[i]).to_4x4() @ Matrix.Diagonal((w, w, k, 1)) @ Matrix.Translation(-C[i])
            D['box%d' % (i + 1)] = M
            D['cone%d' % (i + 1)] = M @ Matrix.Translation(-Y * pump[i])
            # the next cabinet stands on this one but does not take over its squash
            M = M @ Matrix.Translation(Z * (zs[i] + stack[i][3])) @ Matrix.Diagonal((1 / w, 1 / w, 1 / k, 1)) @ Matrix.Translation(-Z * (zs[i] + stack[i][3]))
        T_ = V((0, 0, top))
        if n:
            g = M @ about(T_, E3(-6 * fear, -1.5 * lean[3], 0), (0, 0, .10 * fear))
            D['mole'] = g
            D['molehead'] = g @ about((0, 0, top + .80), E3(-7 * fear + 3 * sin(t * tau / BEAT), -2.0 * lean[3], 9 * sin(t * tau / BEAT / 2)))
            D['armL'] = g @ about((.315, -.01, top + .60), E3(8 * sin(t * tau / BEAT), -12 * fear - 1.5 * lean[3], 0))
            D['armR'] = g @ about((-.315, -.01, top + .60), E3(0, 3 * lean[3] * .5, 0))
        else:
            g = M @ about(T_, E3(0, -1.5 * lean[3], 0), k=1 + .16 * pump[3] / .09)
            D['horn'] = g
            D['hornball'] = g @ Matrix.Translation(-Y * pump[3] * 1.4)
        return D

    def bump(u, late=0):
        """After a hit: jumps out, falls back, trembles. u in frames since the hit"""
        u = u - late
        return 0 if u < 0 else exp(-u / 4.2) * cos(u * 1.25)

    out = lambda x: x if x > 0 else .12 * x                                     # a cone jumps out, but never back through the wood

    DOWN = -(zs[3] + .50)                                                       # how deep he goes to keep his head down: a bit of the top cabinet still shows

    def beat_(f, sink=0):
        """sink: metres. In the ground the tower bounces up a little with every hit"""
        t = (f - 1) % (2 * BEAT)
        u, a = t % BEAT, tau * t / (2 * BEAT)
        lean = [(2.2 + .9 * i) * sin(a + .35 - .42 * i) + (1.4 if i % 2 else -1.4) * (bump(u, i) if u >= i else bump(u + BEAT, i)) for i in range(4)]
        late = lambda i: bump(u, i * .8) if u >= i * .8 else bump(u + BEAT, i * .8)
        lift = .09 * max(0, sin(pi * u / BEAT)) ** 2
        return pose_(lean, [1 - .13 * late(i) + .02 * sin(pi * u / BEAT) for i in range(4)], [out(.15 * late(i) * (1, .8, .6, .7)[i]) for i in range(4)], (0, lift * .3, lift * .5, lift), 1 + .10 * bump(u), sink + (.22 * max(0, sin(pi * u / BEAT)) if sink else 0), t, max(0, late(3)))

    def rise(f):
        t = f - 1
        z = ease([(0, -top - 1.6), (4, -top - 1.0), (10, .55), (13, .62), (17, 0), (28, 0)], t)
        s = [ease([(0, 1), (4, 1.22), (10, 1.16), (13, 1.02), (17 + i, .80), (20 + i, 1.10), (24, .97), (28, 1)], t) for i in range(4)]
        apart = [ease([(0, 0), (9, 0), (13 + i * .6, .13 * i), (17 + i, 0), (28, 0)], t) for i in range(4)]
        lean = [6 * sin(t * .9 + i) * smoothstep(8, 12, t) * (1 - smoothstep(18, 27, t)) * (.4 + .2 * i) for i in range(4)]
        D = pose_(lean, s, [.10 * smoothstep(14, 17, t) * (1 - smoothstep(18, 23, t))] * 4, apart, ease([(0, .02), (3, .7), (8, 1.35), (13, .95), (17, 1.12), (22, 1), (28, 1)], t), z, 0, smoothstep(6, 10, t) * (1 - smoothstep(20, 28, t)))
        return settle(D, smoothstep(21, 28, t))

    def settle(D, g, sink=0):
        if g:
            E = beat_(1, sink)
            for k in D: D[k] = blend(D[k], E[k], g)
        return D

    def sink_(f):
        t = f - 1
        z = ease([(0, 0), (3, .28), (6, .2), (17, -top - 1.6), (20, -top - 1.6)], t)
        lean = [5 * sin(t * 1.1 + i) * smoothstep(2, 6, t) for i in range(4)]
        D = pose_(lean, [ease([(0, 1), (3, 1.10), (8, .86), (20, .86)], t)] * 4, [0] * 4, (0,) * 4, ease([(0, 1), (6, 1.25), (15, 1), (20, .02)], t), z, 0, smoothstep(1, 5, t))
        return settle(D, 1 - smoothstep(0, 4, t))
    def duck(f):
        t = f - 1
        z = ease([(0, 0), (3, .22), (10, DOWN - .35), (13, DOWN + .08), (16, DOWN)], t)
        s_ = [ease([(0, 1), (3, 1.08), (9, .92), (13, 1.04), (16, 1)], t)] * 4
        D = settle(pose_([0] * 4, s_, [0] * 4, (0,) * 4, 1 + .22 * sin(pi * smoothstep(3, 14, t)), z, 0, smoothstep(1, 5, t) * (1 - smoothstep(12, 16, t))), 1 - smoothstep(0, 4, t))
        return settle(D, smoothstep(12, 16, t), DOWN)

    def up(f):
        t = f - 1
        z = ease([(0, DOWN), (3, DOWN - .20), (10, .40), (13, .30), (17, 0), (20, 0)], t)
        s_ = [ease([(0, 1), (3, .92), (9, 1.12), (13, 1), (16 + i, .88), (20, 1)], t) for i in range(4)]
        D = settle(pose_([0] * 4, s_, [0] * 4, (0,) * 4, 1 + .22 * sin(pi * smoothstep(3, 14, t)), z, 0, smoothstep(3, 8, t) * (1 - smoothstep(14, 20, t))), 1 - smoothstep(0, 4, t), DOWN)
        return settle(D, smoothstep(15, 20, t))
    p = 'Tower_%s_' % kind
    absclip(rig, p + 'Duck', 17, duck)
    absclip(rig, p + 'DuckBeat', 2 * BEAT + 1, lambda f: beat_(f, DOWN))
    absclip(rig, p + 'Up', 21, up)
    absclip(rig, p + 'Sink', 21, sink_)
    absclip(rig, p + 'Rise', 29, rise)
    absclip(rig, p + 'Beat', 2 * BEAT + 1, beat_)


def blend(a, b_, g):
    """Between two poses. Squash and lean are mixed separately, so nothing collapses on the way"""
    la, ra, sa = a.decompose()
    lb, rb, sb = b_.decompose()
    return Matrix.LocRotScale(la.lerp(lb, g), ra.slerp(rb, g), sa.lerp(sb, g))
