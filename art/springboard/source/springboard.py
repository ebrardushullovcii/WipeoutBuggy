"""The springboard that throws items: a board, a stand of two bent tubes and one fat spring. Run by package.py.

Built the way it stands ready to throw. The root is the front end of the long hinge, on the right side of the car.
The board lies out to the right (-X) and its free end points back and up (+Y, +Z).
"""
LONG, WIDE, THICK = 1.60, .45, .054
OUT = -.40                              # the middle of the board, from the hinge
FOOT = V((OUT, .02, .075))              # where the board turns on its stand
READY = 33.                             # how steeply the board stands before anyone bends it, in degrees
JOINT = (.50, 1.02)                     # where the second and third bone of the board begin, from its foot
SPRING = .44                            # where the spring pushes, from the foot
TUBE = .030
M_READY = about(FOOT, rot('X', READY))  # lifts a board that lies flat to where it stands
SEAT = V((OUT, FOOT.y + SPRING, TUBE + .012))
PUSH = M_READY @ V((OUT, FOOT.y + SPRING, FOOT.z))


def board_weight(y):
    """How a slice of the board follows its three bones. Wide, soft steps, so it bends in one curve."""
    a, b_ = smoothstep(JOINT[0] - .30, JOINT[0] + .30, y), smoothstep(JOINT[1] - .30, JOINT[1] + .30, y)
    return {'board_1': 1 - a, 'board_2': a * (1 - b_), 'board_3': a * b_}


def board(b, detail):
    """White board with a coral edge all round, a painted top and a pool sign below."""
    n = (22, 11, 6)[detail]
    k = (3, 1, 1)[detail]
    ys = [LONG * i / n for i in range(n + 1)]
    r = (.10, .10, .08)[detail]                       # round corners at the free end
    turns = (6, 3, 1)[detail]                         # the corner in even steps
    ys = [y for y in ys if y < LONG - r - .02] + [LONG - r + r * sin(pi / 2 * i / turns) for i in range(turns + 1)]
    half = lambda y: WIDE / 2 - (r - sqrt(max(0, r * r - max(0, y - (LONG - r)) ** 2)) if y > LONG - r else 0)
    z0, z1 = FOOT.z, FOOT.z + THICK
    rim = .013
    with b.on(M_READY @ Matrix.Translation((OUT, FOOT.y, 0))):
        rows = []
        for y in ys:
            w = board_weight(y)
            h = half(y)
            side = [(h - rim, z1), (h, z1 - rim), (h, z0 + rim), (h - rim, z0)] if detail < 2 else [(h, z1), (h, z0)]
            rows.append([b.vt((s * x, y, z), w) for s, part in ((1, side), (-1, side[::-1])) for x, z in part])
        m = len(rows[0])
        v = lambda y: 1 - y / LONG
        for i in range(len(ys) - 1):
            a, c = rows[i], rows[i + 1]
            for j in range(m):
                q = [a[j], c[j], c[(j + 1) % m], a[(j + 1) % m]]
                x = [b.v[p] for p in q]
                if j == m // 2 - 1 or j == m - 1:      # below and on top
                    at = [(M_LOCAL @ p) for p in x]
                    if j == m - 1: uv = [((.5 - p.x / WIDE), 1 - p.y / LONG) for p in at]
                    else: uv = [(1 - p.y / LONG, .5 - p.x / WIDE) for p in at]
                    b.fc(q, 'top' if j == m - 1 else 'under', uv)
                else: b.fc(q, 'coral', [(.1 + .8 * (y_ % 1), .15 + .7 * min(1, max(0, ((M_LOCAL @ p).z - z0) / THICK))) for y_, p in zip((ys[i], ys[i + 1], ys[i + 1], ys[i]), x)])
        b.fc(rows[0], 'coral', [(.5, .5)] * m); b.fc(rows[-1][::-1], 'coral', [(.5, .5)] * m)


M_LOCAL = (M_READY @ Matrix.Translation((OUT, FOOT.y, 0))).inverted()


def bolt(b, p, d, r, detail):
    if detail < 2: b.lathe([(r, 0), (r, r * .55), (r * .62, r * .95), (0, r * .95)], 'chrome', (8, 6)[detail], aim(p, d), cap=False)


def stand(b, detail):
    """Two bent tubes from the hinge out below the board, a cross bar with the spring's seat, and the hinge's sleeves."""
    n, sm = ((10, 2), (6, 2), (4, 1))[detail]
    b.bone = 'hinge'
    for y, x, end in ((.02, OUT - .155, .70), (.30, OUT + .155, .70)):
        path = [(0, y, 0), (x * .45, y, 0), (x + .07, y, 0), (x + .015, y + .018, 0), (x, y + .08, 0), (x, (y + end) / 2 + .05, 0), (x, end, 0)]
        b.tube(path, TUBE, 'chrome', n, sm=sm)
        b.tube([(x, end - .055, 0), (x, end + .02, 0)], TUBE * 1.34, 'rubber', n)
        b.tube([(0, y - .065, 0), (0, y + .065, 0)], TUBE * 1.75, 'coral', max(5, n))
        if not detail:
            for s in (-1, 1): b.tube([(0, y + s * .066, 0), (0, y + s * .080, 0)], TUBE * 2.0, 'steel', 10)
    b.tube([(OUT - .185, SEAT.y, 0), (OUT + .185, SEAT.y, 0)], TUBE * 1.05, 'steel', n)
    b.lathe([(.135, -.010), (.145, 0), (.145, .010), (.05, .014)], 'coral', (18, 10, 6)[detail], Matrix.Translation(SEAT - Z * .004))
    # the foot of the board: a bar across both tubes, and two straps that hold the board
    b.tube([(OUT - .20, FOOT.y, FOOT.z - .036), (OUT + .235, FOOT.y, FOOT.z - .036)], .026, 'steel', n)
    if detail < 2:
        # the wheel that every springboard has at its side, so the edge of the pool looks serious
        w = Matrix.Translation((OUT - .235, .50, 0)) @ rot('Y', -90)
        b.ring((0, 0, .022), .066, .011, 'coral', (16, 9)[detail], (6, 4)[detail], w)
        b.lathe([(.020, -.03), (.020, .034), (0, .040)], 'chrome', (8, 5)[detail], w)
        for i in range(3): b.box((.128, .012, .010), 'coral', 0, w @ Matrix.Translation((0, 0, .022)) @ rot('Z', 60 * i))
    b.bone = 'board_1'
    with b.on(M_READY @ Matrix.Translation((OUT, FOOT.y, FOOT.z))):
        for s in ((-1, 1) if detail < 2 else ()):
            b.box((.075, .150, THICK + .030), 'steel', .010, Matrix.Translation((s * .125, .035, THICK / 2)), 1)
            for y in (-.010, .078): bolt(b, (s * .125, y, THICK + .014), Z, .020, detail)
        if detail == 2: b.box((.33, .12, THICK + .03), 'steel', 0, Matrix.Translation((0, .035, THICK / 2)))


def spring(b, detail):
    """One fat cone of a spring. Its turns lie inside each other when the board is folded, so it takes no room then."""
    b.bone = 'spring'
    turns, per, m = ((4.5, 12, 10), (4.5, 7, 3), (3.5, 5, 3))[detail]
    d = (PUSH - SEAT)
    L = d.length
    M = aim(SEAT, d, X)
    N = int(turns * per)
    path = []
    for i in range(N + 1):
        t = i / N
        lift = min(1, max(0, (t * turns - .5) / (turns - 1)))        # half a turn lies flat at both ends
        a = tau * turns * t
        r = .124 - .054 * t
        path.append(M @ V((r * cos(a), r * sin(a), .024 + (L - .048) * lift)))
    b.tube(path, .026, 'coral', m, ws=None)
    b.bone = 'board_1'
    if detail < 2: b.lathe([(.085, 0), (.085, .012), (.0, .012)], 'steel', (14, 8)[detail], M_READY @ Matrix.Translation((OUT, FOOT.y + SPRING, FOOT.z - .010)))


def hinge_bar(b, detail):
    """The long hinge that stays on the car."""
    n = (10, 6, 4)[detail]
    b.tube([(0, -.09, 0), (0, .41, 0)], TUBE * 1.05, 'steel', n, ends=detail == 0)


def bars(b, detail):
    """Two bars from the hinge into the car, exactly 1 m long. The game stretches them along X to where the car begins."""
    n = (10, 6, 4)[detail]
    for y in (.115, .205):
        b.tube([(.0, y, 0), (.25, y, 0), (.75, y, 0), (1.0, y, 0)], TUBE * 1.1, 'chrome', n)


def bike_bars(b, detail):
    """The motorcycle is too narrow for straight bars, so it gets two bent ones that run forward and hold on to the exhaust."""
    n, sm = ((10, 4), (6, 2), (4, 1))[detail]
    k = 1 / .62                                              # the game draws everything on the bike 0.62 times as big
    p = lambda x, y, z: V(((x + .65) * k, (y - 1.80) * k, (z - .42) * k))      # from the bike's own space
    for path in (((-.65, 1.871, .42), (-.63, 1.80, .43), (-.56, 1.60, .47), (-.50, 1.42, .58), (-.46, 1.28, .82)),
                 ((-.65, 1.927, .42), (-.62, 1.83, .40), (-.55, 1.52, .40), (-.49, 1.28, .50), (-.46, 1.10, .78))):
        b.tube([p(*q) for q in path], TUBE * 1.1, 'chrome', n, sm=sm)
        if detail < 2: b.tube([p(-.46, path[-1][1] + s * .03, path[-1][2] - .035) for s in (-1, 1)], .07, 'coral', (10, 6)[detail])


BONES = {
    'root': ((0, 0, 0), None), 'hinge': ((0, 0, 0), 'root'), 'spring': (tuple(SEAT), 'hinge'),
    'board_1': (tuple(FOOT), 'hinge'),
    'board_2': (tuple(M_READY @ (FOOT + Y * JOINT[0])), 'board_1'), 'board_3': (tuple(M_READY @ (FOOT + Y * JOINT[1])), 'board_2'),
}


def pose(rig, fold=0., lift=READY, bend2=0., bend3=0., twist=0.):
    """fold: 0 out to the side, 90 flat against the car. lift: how steep the board stands. bend2 and bend3: up is positive."""
    H_ = rot('Y', fold)
    first = H_ @ about(FOOT, rot('X', lift - READY))
    second = first @ about(BONES['board_2'][0], rot('X', bend2))
    third = second @ about(BONES['board_3'][0], M_READY.to_3x3().to_4x4() @ rot('Y', twist) @ M_READY.to_3x3().inverted().to_4x4() @ rot('X', bend3))
    # the spring stands on its seat and always reaches the board
    top = about(FOOT, rot('X', lift - READY)) @ PUSH
    d, d0 = top - SEAT, PUSH - SEAT
    turn_ = d0.rotation_difference(d).to_matrix().to_4x4()
    axis = d0.normalized()
    k = max(.12, d.length / d0.length)
    frame_ = aim((0, 0, 0), axis, X)
    squash = frame_ @ scl(1, 1, k) @ frame_.inverted()
    move(rig, {'root': I4, 'hinge': H_, 'spring': H_ @ about(SEAT, turn_ @ squash), 'board_1': first, 'board_2': second, 'board_3': third})


HELD = dict(lift=15., bend2=-13., bend3=-17.)          # as deep as it goes


def held(f):
    """A light tremble. 48 frames, and every wave fits a whole number of times."""
    t = tau * (f - 1) / 48
    s = sin(8 * t) * .55 + sin(5 * t + 1) * .45
    return dict(lift=HELD['lift'] + .55 * s, bend2=HELD['bend2'] - .9 * s, bend3=HELD['bend3'] - 1.3 * sin(8 * t + .9), twist=1.1 * sin(3 * t))


def steps(table):
    """One row for each frame that matters: frame, fold, lift, bend2, bend3. Soft steps between."""
    def at(f):
        rows = [(r[0], tuple(float(x) for x in r[1:])) for r in table]
        if f <= rows[0][0]: q = rows[0][1]
        elif f >= rows[-1][0]: q = rows[-1][1]
        else:
            for (a, p), (c, r) in zip(rows, rows[1:]):
                if a <= f <= c:
                    t = smoothstep(a, c, f); q = tuple(x + (y - x) * t for x, y in zip(p, r)); break
        return dict(zip(('fold', 'lift', 'bend2', 'bend3'), q))
    return at


first = held(1)
CLIPS = {
    'Board_Out': (8, steps([(1, 90, 0, 0, 0), (2, 82, 0, -2, -3), (3, 52, 4, -5, -8), (4, 18, 16, -7, -10), (5, -5, 32, -4, -8), (6, -3, 39, 4, 5), (7, 1, 35, 2, 4), (8, 0, READY, 0, 0)])),
    'Board_Hold': (49, held),
    'Board_Fling': (12, steps([(1, 0, first['lift'], first['bend2'], first['bend3']), (2, 0, 22, -9, -15), (3, 0, 33, -1, -8), (4, 0, 41, 9, 6), (5, 0, 42, 14, 17), (6, 0, 38, 9, 13), (7, 0, 32, -1, 1), (8, 0, 29, -6, -8), (9, 0, 31, -4, -7), (10, 0, 34.5, 2, 2), (11, 0, 34, 2, 3), (12, 0, READY, 0, 0)])),
    'Board_Flick': (10, steps([(1, 0, READY, 0, 0), (2, 0, 36, 5, 6), (3, 0, 24, -4, -5), (4, 0, 10, -9, -14), (5, 0, 12, -8, -12), (6, 0, 28, 1, 2), (7, 0, 37, 6, 8), (8, 0, 35, 1, 2), (9, 0, 32, -2, -3), (10, 0, READY, 0, 0)])),
    'Board_Away': (15, steps([(1, 0, READY, 0, 0), (3, 0, 36, 3, 4), (7, 6, 16, -4, -6), (10, 48, 3, 3, 4), (13, 92, 0, 2, 3), (14, 88, 0, -1, -2), (15, 90, 0, 0, 0)])),
}


def springboard():
    root = empty('Springboard')
    rig = armature('Springboard_Rig', bone_table(BONES), root)
    lods = {}
    for detail in range(3):
        end = '_Mesh' if detail == 0 else '_LOD%d' % detail
        b = B()
        b.bone = 'root'
        hinge_bar(b, detail)
        stand(b, detail)
        spring(b, detail)
        b.bone = None
        board(b, detail)
        o = b.make('Springboard' + end, rig=rig, sharp=40)
        b = B()
        bars(b, detail)
        lods[detail] = [o, b.make('Springboard_Bars' + ('' if detail == 0 else end), root)]
        b = B()
        bike_bars(b, detail)
        lods[detail].append(b.make('Springboard_BikeBars' + ('' if detail == 0 else end), root))
    spot = empty('Item_Spot', None, size=.12)
    spot.parent, spot.parent_type, spot.parent_bone = rig, 'BONE', 'board_3'
    place = M_READY @ Matrix.Translation(FOOT + V((0, 1.30, THICK)))
    bone = rig.data.bones['board_3']
    spot.matrix_parent_inverse = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted()
    spot.matrix_basis = place
    for name, (end, q) in CLIPS.items(): clip(rig, name, end, lambda f, q=q: pose(rig, **q(f)), step=1)
    pose(rig)
    return lods
