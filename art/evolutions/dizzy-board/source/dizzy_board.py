"""Dizzy Board: the boomerang unfolds two more arms at the far end and hovers there as a propeller, until he's dizzy and comes home.

Needs kit.py. Two pieces: DizzyBoard (lies flat like the boomerang, face up, opening towards +Y) and DizzyWind (stands on the ground below him).
"""
TIP, HUB = 2.3, .80                                   # the tip reaches as far as the Radius of the boomerang at level 5
OPEN = (45, 135, 225, 315)                            # four arms, a quarter turn apart
SHUT = (33, 147, 147, 33)                             # folded: the new arms hide below the old ones, and he's a boomerang again
EYE = ((-.275, .244, .20), (.275, .244, .20))
BROW = ((-.31, .655, .33), (.31, .655, .33))
STARS = 3


def arm_mesh(b, lod, new):
    """One arm along +X, a wing of the boomerang: bent a little backwards and twisted like a propeller blade."""
    n, m = ((18, 12), (10, 8), (6, 6))[lod]
    z = -.125 if new else 0
    rows = []; path = []
    for i in range(n + 1):
        t = i / n; t = t if lod == 2 else 1 - (1 - t) ** 1.8
        x = .30 + (TIP - .30) * t
        half = .285 * (.80 + .42 * smoothstep(0, .75, t)) * (sqrt(1 - max(0, 1 - (1 - t) / .15) ** 2) if t < 1 else 0)
        thick = .062 * (min(1, (1 - t) / .10) ** .5 if t < 1 else 0)
        pitch = radians(17 * smoothstep(.12, .5, t))
        c = V((x, .16 * sin(pi * t) - .10 * t * t, z + .13 * t * t)); u = V((0, cos(pitch), sin(pitch))); w = V((0, -sin(pitch), cos(pitch)))
        rows.append((c, u * half, w * thick)); path.append((c, u * half, w))
    b.loft(rows, 'arm', m, True, k=.8, uv=lambda u, v: (path[min(n, round(v * n))][0].x / TIP * .98, .5 + .5 * sin(tau * u)))
    for s in (-1, 1):                                  # rubber rail, like on the boomerang
        b.tube([c + u * s * .98 for c, u, _ in path[:-1]] + [path[-1][0]], .045, 'teal' if new else 'navy', (6, 5, 3)[lod])
    if lod < 2:                                        # the little fin below the tip
        c, u, w = path[round(n * .62)]
        b.prism([(-.19, 0), (.19, 0), (.30, .34), (.14, .31)], .05, 'coral', 'coral', .015, frame(X, -Z, Y, c - w * .05))


def board_mesh(rig, lod=0):
    b = B(); n = (36, 20, 12)[lod]
    for i, a in enumerate(OPEN):
        b.bone = 'arm_%d' % (i + 1)
        with b.on(rot('Z', a)): arm_mesh(b, lod, i > 1)
        # a stroke behind every tip shows how fast he turns
        b.bone = 'stroke'
        k = (9, 6, 4)[lod]
        for r, w, l, name in ((2.20, .11, 40, 'cream'), (1.86, .07, 27, 'gold'))[:2 if lod < 2 else 1]:
            pts = [V((r * cos(radians(a + 12 + l * j / k)), r * sin(radians(a + 12 + l * j / k)), .10 - .125 * (i > 1))) for j in range(k + 1)]
            b.tube(pts, [(w * (1 - j / k) ** .8 + .004, w * .30 * (1 - j / k) + .004) for j in range(k + 1)], name, (6, 5, 4)[lod], up=Z)
    b.bone = 'hub'
    # his face: a round cap over the place where the arms meet
    dome = [(0, .47), (.22, .455), (.42, .41), (.60, .32), (.73, .20), (HUB, .06)] if lod < 2 else [(0, .47), (.42, .41), (.70, .23), (HUB, .06)]
    v0, f0 = len(b.v), len(b.f); G = [[b.vt((0, 0, dome[0][1]))]]
    for r, z in dome[1:]: G.append([b.vt((r * sin(tau * j / n), -r * cos(tau * j / n), z)) for j in range(n)])
    uv = lambda p: (.5 + p.x / 1.6, .5 + p.y / 1.6)
    for a, c in zip(G, G[1:]):
        for j in range(n):
            f = [a[j % len(a)], c[j], c[(j + 1) % n]] + ([a[(j + 1) % n]] if len(a) > 1 else []); b.fc(f, 'face', [uv(b.v[i]) for i in f])
    b.close(v0, f0, Z)
    b.ring((0, 0, .05), HUB, .062, 'navy', n, (7, 5, 3)[lod])
    b.lathe([(HUB, .04), (.74, -.10), (.60, -.22), (.30, -.28), (0, -.28)], ['navy', 'orange', 'orange', 'orange'], n)
    b.lathe([(.20, -.26), (.20, -.36), (.12, -.40), (0, -.40)], 'brass', (6, 6, 5)[lod])
    if lod < 2:
        for j in range(8): t = tau * (j + .5) / 8; b.ball((.80 * sin(t), .80 * cos(t), .10), (.045, .045, .035), 'brass', 7, 4)
    # real balls for eyes: a pupil in front, and a spiral on the back for when he's dizzy
    for i, (nm, at) in enumerate(zip(('eye_R', 'eye_L'), EYE)):
        b.bone = 'hub'; b.ring((at[0], at[1], at[2] + (.17, .17)[i]), (.262, .280), .036, 'navy', (22, 14, 8)[lod], (6, 5, 3)[lod])
        b.bone = nm
        for art, d in (('eye', Z), ('spiral', -Z)): eyeball(b, V(at) + Z * .06, .285, d, art, (20, 12, 8)[lod], 91, up=Y)
    for i, (nm, at) in enumerate(zip(('brow_R', 'brow_L'), BROW)):
        b.bone = nm; s = (-1, 1)[i]
        pts = [V((at[0] + s * x, at[1] + y, at[2] + z)) for x, y, z in ((-.23, -.05, .10), (-.05, .05, .07), (.13, .05, -.02), (.26, -.02, -.13))]
        b.tube(pts, [(.046, .055), (.066, .060), (.060, .055), (.032, .040)], 'navy', (8, 6, 4)[lod], sm=2 if lod == 0 else 0, ends=lod < 2, up=Z)
    # the tongue hangs out over the rim
    T_ = [(-.27, .36, .14, 0), (-.44, .41, .165, 0), (-.64, .36, .17, .15), (-.84, .24, .175, .5), (-1.03, .15, .185, 1), (-1.19, .11, .15, 1), (-1.29, .10, .05, 1)]
    T_ = T_ if lod < 2 else T_[::2]
    rows = []; ws = []
    for i, (y, z, w, k) in enumerate(T_):
        a, c = T_[max(0, i - 1)], T_[min(len(T_) - 1, i + 1)]; t = V((0, c[0] - a[0], c[1] - a[1])).normalized()
        rows.append(((0, y, z), X * w, X.cross(t) * -.060)); ws.append({'tongue_1': 1 - k, 'tongue_2': k})
    b.loft(rows, 'tongue', (12, 8, 6)[lod], ws=ws, k=.9, ring=lambda i, a, d: (a, d - (.75 * max(0, 1 - abs(a) * 3.2) if d > 0 else 0)))
    for i in range(STARS):
        b.bone = 'star_%d' % (i + 1); a = tau * i / STARS
        with b.on(Matrix.Rotation(-a, 4, 'Z') @ Matrix.Translation((0, 1.12, .62)) @ rot('X', 12)): b.prism(star(.24, .50), .10, 'gold', 'navy', .025 if lod < 2 else 0)
    return b.make('DizzyBoard' + ('_Mesh', '_LOD1', '_LOD2')[lod], rig=rig, sharp=50)


def dizzy_board():
    root = empty('DizzyBoard')
    zero = (0, 0, 0)
    bones = {'root': (zero, None), 'spin': (zero, 'root'), 'hub': (zero, 'root'), 'stroke': (zero, 'spin'), **{'arm_%d' % (i + 1): (zero, 'spin') for i in range(4)},
             'eye_R': (V(EYE[0]) + Z * .06, 'hub'), 'eye_L': (V(EYE[1]) + Z * .06, 'hub'), 'brow_R': (BROW[0], 'hub'), 'brow_L': (BROW[1], 'hub'),
             'tongue_1': ((0, -.30, .36), 'hub'), 'tongue_2': ((0, -.78, .30), 'hub'), **{'star_%d' % (i + 1): (zero, 'root') for i in range(STARS)}}
    rig = armature('DizzyBoard_Rig', bone_table(bones), root)
    board_mesh(rig)

    def pose(spin=0, hub=0, tilt=(0, 0), arms=(0, 0, 0, 0), stroke=0, look=((0, 0), (0, 0)), dizzy=0, roll=0, brow=(0, 0), tongue=(0, 0), stars=0, orbit=0, lift=0, wide=1.):
        """arms: how far each one is folded, 0 to 1. dizzy: 0 pupils, 1 spirals. brow: turn and height. tongue: sideways and up."""
        A = Matrix.Translation(Z * lift) @ rot('X', tilt[0]) @ rot('Y', tilt[1]); H = A @ rot('Z', hub); R_ = A @ rot('Z', spin)
        D = {'root': I4, 'spin': R_, 'hub': H, 'stroke': R_ @ scl(*[max(.004, stroke)] * 3)}
        for i in range(4): D['arm_%d' % (i + 1)] = R_ @ rot('Z', (SHUT[i] - OPEN[i]) * arms[i])
        for i, nm in enumerate(('eye_R', 'eye_L')):
            c = V(EYE[i]) + Z * .06; s = (-1, 1)[i]
            D[nm] = H @ about(c, scl(wide, wide, wide) @ rot('Y', look[i][0]) @ rot('X', -look[i][1]) @ rot('X', 180 * dizzy) @ rot('Z', s * roll))
            nm = nm.replace('eye', 'brow'); D[nm] = H @ Matrix.Translation(Y * brow[1]) @ about(BROW[i], rot('Z', s * brow[0]))
        k = V((0, -.30, .36)); D['tongue_1'] = H @ about(k, rot('Z', tongue[0] * .45) @ rot('X', -tongue[1] * .3))
        k = V((0, -.78, .30)); D['tongue_2'] = D['tongue_1'] @ about(k, rot('Z', tongue[0]) @ rot('X', -tongue[1]))
        for i in range(STARS):
            q = V((1.12 * sin(tau * i / STARS), 1.12 * cos(tau * i / STARS), .62)); D['star_%d' % (i + 1)] = A @ rot('Z', orbit) @ scale_at(q, stars) @ about(q, rot((q.x, q.y, 0), 25 * sin(2 * (tau * i / STARS - radians(orbit)))))
        move(rig, D)

    def fly(f):
        """Folded, on the way out: turns like the boomerang, twice as grim."""
        t = (f - 1) / 15
        pose(-360 * t, -360 * t, arms=(1, 1, 1, 1), brow=(-7, -.05), tongue=(24 * sin(tau * t) + 34, 12))

    def unfold(f):
        """Brakes, looks where he is, and the arms snap out one after the other."""
        turn = -360 * (1 - (1 - min(1, (f - 1) / 7)) ** 2)
        snap = lambda a: 1 - ease([(a, 0), (a + 2.4, 1.16), (a + 4, .95), (a + 5.5, 1)], f)
        s = -260 * max(0, (f - 15) / 7) ** 2
        pose(turn + s, turn, (0, 0), (snap(12), snap(12), snap(6), snap(9)), smoothstep(16, 22, f), look=[(ease([(6, 0), (8, -34), (10, -34), (12, 34), (15, 0)], f), 0)] * 2,
             brow=(ease([(1, -7), (8, 14), (15, 12), (19, -4)], f), ease([(1, -.05), (8, .07), (15, .05), (19, 0)], f)), tongue=(ease([(1, 34), (9, 0)], f), ease([(1, 12), (9, -6), (16, 0)], f)), wide=1 + .08 * smoothstep(5, 8, f) * (1 - smoothstep(16, 20, f)))

    def hover(f):
        """The propeller: two turns per loop. His face stays where it is and enjoys it."""
        t = (f - 1) / 24; a = tau * t
        pose(-260 - 720 * t, 5 * sin(a), (4 * sin(a), 4 * cos(a)), stroke=1, look=((13 * sin(a), 7 * cos(a)), (13 * sin(a), 7 * cos(a))), brow=(-4 + 6 * sin(2 * a), .02 * sin(2 * a)),
             tongue=(26 * sin(2 * a), 14 + 10 * cos(2 * a)), lift=.09 * sin(a))

    def turn_sick(f):
        """The eyes roll over and come up as spirals."""
        t = (f - 1) / 16; e = smoothstep(.1, 1, t); d = ease([(3, 0), (6, -.10), (12, 1.06), (15, 1)], f)
        pose(-260 - 470 * t + 10 * t, 0, (4 * 0 + 15 * e * sin(tau * t), 4 * (1 - e) + 15 * e * cos(tau * t)), stroke=1 - .4 * e, look=((0, 7 * (1 - e)),) * 2, dizzy=d, brow=(-4 + 27 * e, .05 * e), tongue=(26 * e * sin(tau * t), 24 * (1 - e) + 4 * e), stars=e)

    def sick(f):
        """Slower, and wobbling like a top that's about to fall over."""
        t = (f - 1) / 24; a = tau * t
        pose(-720 - 360 * t, 9 * sin(a), (15 * sin(a), 15 * cos(a)), stroke=.6, dizzy=1, roll=-360 * t, brow=(23 + 4 * sin(2 * a), .05), tongue=(30 * sin(a), 4 + 8 * sin(2 * a)), stars=1, orbit=120 * t, lift=.12 * sin(2 * a))

    def home(f):
        """Arms every which way, stars round his head. The game brings him back to the glove."""
        t = (f - 1) / 30; a = tau * t; w = .10 * sin(2 * a)
        pose(24 * sin(a), 24 * sin(a) + 7 * sin(2 * a), (22 * sin(a + 1), 17 * sin(2 * a)), (.75 + w, 1.35 - w, .52 - w, .30 + 1.6 * w), 0, dizzy=1, roll=-360 * t, brow=(27 + 3 * sin(2 * a), .06), tongue=(38 * sin(2 * a), 10 + 14 * sin(a)), stars=1, orbit=120 * t, lift=.16 * sin(2 * a))

    for name, n, fn in (('Dizzy_Fly', 16, fly), ('Dizzy_Unfold', 22, unfold), ('Dizzy_Hover', 25, hover), ('Dizzy_TurnSick', 17, turn_sick), ('Dizzy_Sick', 25, sick), ('Dizzy_Home', 31, home)): clip(rig, name, n, fn, 1)
    rest(rig)
    return root


# ------------------------------------------------------------------ the wind
RINGS = (('low', 0, .42, 3.05, 1.35), ('mid', 40, 1.05, 3.35, 1.55), ('high', 85, 1.75, 3.75, 1.35))      # name, start, height, radius, how far it widens


def wind_mesh(rig, lod=0):
    b = B(); k = (13, 8, 5)[lod]
    for nm, a0, z, r0, grow in RINGS:
        b.bone = nm
        for i in range(3):
            a1 = a0 + 120 * i; l = 88
            for dr, dz, w, name, cut in ((0, 0, .27, 'wind', 0), (.42, -.16, .15, 'winddk', 14), (-.34, .16, .10, 'wind', 26))[:3 if lod == 0 else 2]:
                pts = []; R_ = []
                for j in range(k + 1):
                    t = j / k; a = radians(a1 + cut + l * t); r = r0 + dr + grow * (1 - t) ** 1.6
                    pts.append(V((r * cos(a), r * sin(a), z + dz + .45 * (1 - t) ** 2)))
                    q = sin(pi * min(1, t * 1.02)) ** .7 if 0 < j < k else 0; R_.append((w * q * .30 + .003, w * q + .003))
                b.tube(pts, R_, name, (6, 4, 4)[lod], up=Z)
            # where it leaves the ring, it curls
            if nm != 'mid' and (lod == 0 or i == 0 and lod == 1):
                a = radians(a1 + 2); c = V(((r0 + grow) * cos(a), (r0 + grow) * sin(a), z + .45)); o = V((cos(a), sin(a), 0)); e = V((sin(a), -cos(a), 0))
                b.tube([c + e * (.10 + .46 * sin(s)) * (1 - s / 9) + (o * .7 + Z * .7) * .40 * (1 - cos(s)) * (1 - s / 8) for s in [4.9 * j / 9 for j in range(10)]], [(.028 + .001 * j, .10 - .008 * j) for j in range(10)], 'wind', 5)
    for i in range((9, 6, 0)[lod]):                    # sand he whirls up
        a = tau * i / 9 * (1 if lod == 0 else 1.5); b.bone = 'low'; r = 3.4 + .8 * (i % 3) / 2
        for q, (dx, dz, s) in enumerate(((0, .20, .28), (.34, .15, .20), (-.28, .13, .17))[:3 if lod == 0 else 1]): b.ball((r * cos(a) - dx * sin(a), r * sin(a) + dx * cos(a), dz), (s, s, s * .85), 'sand', (8, 6)[lod], (5, 4)[lod])
    # what surfers lose: flip-flops, and a palm leaf
    for i in range(2):
        b.bone = 'flop_%d' % (i + 1)
        with b.on(Matrix.Translation(FLOP[i]) @ rot('Z', 50 * i) @ rot('X', 50)):
            sole = [(.17 * (1 + .18 * sin(t)) * cos(t), .34 * sin(t)) for t in [tau * j / (16, 10, 6)[lod] for j in range((16, 10, 6)[lod])]]
            b.prism(sole, .09, ('teal', 'coral')[i], 'cream', .02 if lod < 2 else 0)
            if lod < 2:
                for s in (-1, 1): b.tube([(0, .20, .04), (s * .10, .08, .13), (s * .16, -.10, .05)], .028, 'navy', 5, sm=2)
    b.bone = 'leaf'
    if lod < 2:
        with b.on(Matrix.Translation(FLOP[2]) @ rot('Y', 24)):
            b.tube([(0, -.60, 0), (0, 0, .13), (0, .62, 0)], .028, 'green', 5, sm=3)
            for j in range(6):
                for s in (-1, 1): y = -.42 + .18 * j; b.prism([(0, 0), (s * .16, .05), (s * (.42 - .035 * abs(j - 2) * 2), .25), (s * .05, .13)], .025, 'green', 'green', 0, Matrix.Translation((0, y, .12 - .5 * y * y)) @ rot('Y', s * 18))
    return b.make('DizzyWind' + ('_Mesh', '_LOD1', '_LOD2')[lod], rig=rig, sharp=60)


FLOP = [(3.7, .4, 1.5), (-3.2, 1.6, 2.2), (-.6, -3.9, 1.9)]


def dizzy_wind():
    root = empty('DizzyWind')
    rig = armature('DizzyWind_Rig', bone_table({'root': ((0, 0, 0), None), **{r[0]: ((0, 0, 0), 'root') for r in RINGS}, 'flop_1': (FLOP[0], 'root'), 'flop_2': (FLOP[1], 'root'), 'leaf': (FLOP[2], 'root')}), root)
    wind_mesh(rig)

    def blow(f):
        """The rings turn a third per loop and look the same again. The flip-flops need a whole turn."""
        t = (f - 1) / 24; a = tau * t; D = {'root': I4}
        for i, r in enumerate(RINGS): D[r[0]] = Matrix.Translation(Z * .10 * sin(a + 2 * i)) @ rot('Z', -120 * t)
        for i, nm in enumerate(('flop_1', 'flop_2', 'leaf')): D[nm] = rot('Z', -360 * t) @ Matrix.Translation(Z * .35 * sin(a + 2 * i)) @ about(FLOP[i], rot('XYX'[i], 360 * t) @ rot('YXZ'[i], 30 * sin(a)))
        move(rig, D)
    clip(rig, 'Wind_Blow', 25, blow, 1)
    rest(rig)
    return root
