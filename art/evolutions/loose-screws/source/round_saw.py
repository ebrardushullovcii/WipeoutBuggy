"""Loose Screws. The saw fish has bent his own saw into a full circle, bolted the tip to the start of it, and now he is the hub of a wheel.
One of the two bolts was never done up.

RoundSaw lies flat on its hub like the blade of a lawn mower and rolls upright. The origin is the middle of the wheel. SawHub stays on the car.
"""
R0, WIDE, REACH = .785, .100, 1.04        # middle of the blade, half its width, tips of the teeth
NB = 18                                 # bones along the saw
LONG = 3.2                              # the straight saw of level 5, before he bends it
BOLT = 18.                              # degrees


def saw_path(n=360):
    """Middle of the saw from his nose, once round, to the tip that lies over the start. Returns points, headings, distances."""
    p = catmull([V((.44, -.03, 0)), V((.575, -.02, 0)), V((.68, .055, 0)), V((.738, .165, 0))] + [V((R0 * cos(radians(a)), R0 * sin(radians(a)), 0)) for a in range(20, 393, 12)], 12)
    L = [0]
    for a, b in zip(p, p[1:]): L.append(L[-1] + (b - a).length)
    out = []
    j = 0
    for i in range(n + 1):
        s = L[-1] * i / n
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        q = p[j].lerp(p[j + 1], (s - L[j]) / (L[j + 1] - L[j])); q.z = .046 * smoothstep(.90, .955, i / n) ; out.append(q)
    return out, L[-1]


PATH, ARC = saw_path()


def frame_at(s):
    """Rest frame of the saw at s = 0..1: X along it, Y away from the middle of the wheel, Z up."""
    n = len(PATH) - 1; i = s * n; k = min(n - 1, int(i)); p = PATH[k].lerp(PATH[k + 1], i - k)
    a, b = PATH[max(0, k - 3)], PATH[min(n, k + 4)]; t = (b - a); t.z = 0; t.normalize(); out = V((t.y, -t.x, 0))
    return p, t, out


def bone_of(s):
    """Weights: every point follows the two nearest pieces of the saw."""
    x = s * NB - .5; k = floor(x); f = x - k; q = {}
    for i, w in ((k, 1 - f), (k + 1, f)):
        if w > .001: i = max(0, min(NB - 1, i)); q['saw_%02d' % (i + 1)] = q.get('saw_%02d' % (i + 1), 0) + w
    return q


def round_saw():
    root = empty('RoundSaw')
    bones = {'root': ((0, 0, 0), None), 'tip': ((0, 0, 0), 'root'), 'fish': ((0, 0, 0), 'tip'), 'tongue': ((.36, .20, 0), 'fish'), 'stars': ((.14, 0, .30), 'tip')}
    for i in range(NB): bones['saw_%02d' % (i + 1)] = (frame_at((i + .5) / NB)[0], 'fish')
    bolt = V((R0 * cos(radians(BOLT)), R0 * sin(radians(BOLT)), 0)); tight = V((R0 * cos(radians(7)), R0 * sin(radians(7)) , 0))
    bones['bolt'] = (bolt, 'fish'); bones['bolt_tight'] = (tight, 'fish')
    rig = armature('RoundSaw_Rig', bones_up(bones), root); b = B()

    # ---- the saw: steel with the fish's own skin running down the middle, like the straight one
    m = 96; rows, skin, W = [], [], []
    for i in range(m + 1):
        s = i / m; p, t, o = frame_at(s); w = WIDE * (1 - .55 * smoothstep(.93, 1, s)) * (.80 + .20 * smoothstep(0, .05, s))
        rows.append((p, o * w, Z * .019)); W.append(bone_of(s))
        if s < .90: skin.append((p, o * (.040 - .014 * s), Z * (.032 - .004 * s)))
    b.loft(rows, 'steel', 8, True, .45, ws=W, phase=.5); b.loft(skin, 'fishlt', 8, True, 1, ws=W[:len(skin)])
    n = 27
    for i in range(n):          # big raked teeth outside, so it reads as a circular saw, and small ones inside
        s = .085 + .895 * i / (n - 1); p, t, o = frame_at(s); w = WIDE * (1 - .55 * smoothstep(.93, 1, s)); g = bone_of(s); M = frame(t, o, t.cross(o), p); v0 = len(b.v)
        h = (REACH - R0 - WIDE) * (1 if .10 < s < .95 else .6)
        b.prism([(-.082, w * .75), (.066, w * .75), (.080, w + h * .97), (.058, w + h), (.020, w + h * .60)], .034, 'blade', 'chrome', .006, M)
        if 1 < i < n - 1 and i % 2: b.prism([(-.040, -w * .8), (.040, -w * .8), (.022, -w - .052)], .028, 'blade', 'chrome', .005, M)
        for k in range(v0, len(b.v)): b.w[k] = g

    # ---- two bolts through both ends. The gold one sits high on its thread
    b.bone = 'bolt_tight'; b.lathe([(.040, .055), (.040, .078), (.030, .086), (0, .086)], 'steel', 6, move(tight)); b.lathe([(.034, -.055), (.034, -.020)], 'steel', 6, move(tight))
    b.bone = 'bolt'
    with b.on(move(bolt)):
        b.lathe([(.030, -.12), (.034, -.11), (.034, .16)], 'steel', 10); [b.ring((0, 0, .075 + .020 * k), .035, .007, 'chrome', 10, 5) for k in range(4)]
        b.lathe([(.088, .150), (.094, .165), (.088, .190), (.060, .212), (0, .220)], 'gold', 16, k=1); b.box((.150, .024, .02), 'ink', .004, T((0, 0, .214)))
        b.lathe([(.066, .064), (.070, .068), (.066, .076), (.036, .076)], 'chrome', 14, cap=False); b.lathe([(.062, -.100), (.066, -.092), (.066, -.040), (.062, -.030)], 'chrome', 6)

    # ---- the fish, spread out in his wheel like a gymnast
    b.bone = 'fish'; k = 1.38; F = move((-.62, 0, 0)) @ scl(k)
    rowsf = [(.05, .035, .060, 0), (.13, .050, .055, 0), (.24, .090, .088, 0), (.36, .142, .122, 0), (.48, .178, .130, 0), (.60, .180, .112, 0), (.70, .148, .082, 0), (.76, .100, .052, 0), (.795, .052, .032, 0)]
    with b.on(F):
        rr = catmull([V((x, w, h)) for x, w, h, z in rowsf], 2)
        b.loft([((q.x, 0, 0), Y * q.y, Z * q.z) for q in rr], lambda i, j: 'fishdk' if j in (0, 1, 22, 23) or 10 <= j <= 13 else 'fish' if j in (2, 3, 20, 21, 8, 9, 14, 15) else 'fishlt', 24)
        for z in (1, -1):       # upside down half of the time, so he has a pair of eyes on each side, as before
            for s in (-1, 1):
                b.eye((.632, s * .100, z * .102), (.094, .098), (.22, s * .20, z), up=X, art='dizzy', n=24, z=1.06, flat=.66, rim='ink')
                b.tube([(.735, s * .085, z * .128), (.752, s * .135, z * .112), (.725, s * .188, z * .080)], [(.010, .010), (.017, .015), (.006, .006)], 'fishdk', 7, sm=2, ends=True)
                with using(b, 'extra'): b.disc((.520, s * .152, z * .072), (.05, s * 1.25, z), (.050, .040), 'queasy', 14, bulge=.018)
        b.prism([(.47, .09), (.42, .150), (.35, .190), (.27, .200), (.20, .185), (.235, .150), (.235, .110), (.19, .05)], .034, 'fishdk', 'fish', .010, frame(X, Z, -Y))
        for s in (-1, 1):       # a queasy mouth round the front edge
            b.tube([(.775, s * .055, 0), (.742, s * .116, .012), (.690, s * .160, -.012), (.632, s * .184, .006)], [(.010, .014), (.014, .024), (.014, .024), (.005, .008)], 'mouth', 6, sm=2, ends=True)
            [b.tube([(.43 - .036 * i, s * (.170 - .013 * i), .035), (.415 - .036 * i, s * (.176 - .013 * i), -.035)], .007, 'fishdk', 5, ends=True) for i in range(3)]
    # fins that hold on for dear life: two at the sides and the tail
    def grip(angle, root_, w0, w1, tips):
        a = radians(angle); u = V((cos(a), sin(a), 0)); t = V((-sin(a), cos(a), 0)); e = u * (R0 - WIDE - .045); r_ = V(root_); side = 1 if angle > 0 else -1
        P_ = catmull([r_, r_.lerp(e, .5) - t * .035 * side, e], 6); m = len(P_) - 1
        b.loft([(p, t * (w0 + (w1 - w0) * smoothstep(0, 1, i / m) - .22 * w0 * sin(pi * i / m)), Z * (.050 - .026 * i / m)) for i, p in enumerate(P_)], lambda i, j: 'fishdk' if j in (3, 4, 10, 11) else 'fish', 14)
        for q in tips:
            o = t * q * w1
            for z in (1, -1):
                b.tube([r_.lerp(e, .45) + o * .45 + Z * z * .034, e + o * .85 + Z * z * .022], [.010, .014], 'fishdk', 6, ends=True)        # rays
                b.tube([e + o * .84 - u * .04, e + u * .03 + o + Z * z * .034, e + u * .115 + o * 1.05 + Z * z * .050, e + u * .205 + o * 1.08 + Z * z * .036], [(.044, .026), (.046, .026), (.044, .024), (.024, .016)], 'fish', 6, up=Z, sm=2, ends=True)
    for s in (-1, 1): grip(s * 100, (-.02, s * .17, 0), .17, .125, (-1, 0, 1))
    grip(180, (-.50, 0, 0), .055, .205, (-1, -.36, .36, 1))
    # the socket that clicks onto the hub
    b.lathe([(.105, -.185), (.112, -.178), (.112, -.150), (.090, -.120)], 'gold', 18); b.lathe([(.085, -.187), (.085, -.170), (0, -.170)], 'ink', 18)
    b.bone = 'tongue'; b.tube([(.36, .20, -.004), (.35, .29, .030), (.28, .39, .06), (.18, .45, .09), (.08, .47, .06)], [(.030, .013), (.042, .015), (.044, .015), (.044, .015), (.026, .010)], 'tongue', 10, up=Z, sm=3, ends=True)
    # stars
    b.bone = 'stars'; b.mat = 'glow'
    for i in range(5): a = tau * i / 5; b.prism(star(.068, .45), .026, 'glowgold', 'gold', .005, T((.14 + .29 * cos(a), .29 * sin(a), .30)) @ T(r=(0, 0, 72 * i)) @ T(r=(14, 9, 0)))      # all alike, so a fifth of a turn is a loop
    b.mat = 'paint'; b.make('RoundSaw_Mesh', None, rig=rig, sharp=50)

    # ------------------------------------------------------------------ how he moves
    def curl(u, length=None):
        """The saw at any moment between straight (0) and closed (1), as movements of its pieces from rest."""
        n = 180; L_ = ARC * u + LONG * (1 - u) if length is None else length; p = V((.44, -.03 * u, 0)); D = {}; a0 = 0; k = 0; prev = None
        for i in range(n + 1):
            s = i / n; q, t, o = frame_at(s); h = atan2(t.y, t.x)
            if prev is not None:
                while h < prev - pi: h += tau
                while h < prev - .5: h += tau
            prev = h; a = h * u
            if k < NB and s >= (k + .5) / NB - 1e-9:
                r = frame(t, o, t.cross(o), q); g = L_ / ARC; T_ = V((cos(a), sin(a), 0)); O_ = V((sin(a), -cos(a), 0)); z = q.z * u
                D['saw_%02d' % (k + 1)] = frame(T_, O_, T_.cross(O_), V((p.x, p.y, z))) @ scl(g, 1, 1) @ r.inverted(); k += 1
            p = p + V((cos(a), sin(a), 0)) * L_ / n
        return D
    closed = curl(1)
    still = {n_: I4 for n_ in closed}

    def pose(tip=0, lean=0, yaw=0, spin=0, up=0, squash=0, wob=(0, 0), stars=1, sturn=0, bolt_=(0, 0), tongue=0, saw=None, bolts=1, fish=I4):
        """tip: 0 flat, 90 upright and rolling towards -Y. squash flattens him towards the ground."""
        q = 1 - squash; W_ = move((0, 0, up)) @ rot('Z', yaw) @ rot('Y', lean) @ (scl(1 / sqrt(q), 1 / sqrt(q), q) if squash else I4) @ rot('Y', tip) @ rot('X', wob[0]) @ rot('Y', wob[1])
        D = {'root': I4, 'tip': W_, 'fish': W_ @ rot('Z', spin) @ fish}
        for n_, M in (saw or still).items(): D[n_] = D['fish'] @ M
        D['bolt'] = D['fish'] @ move(bolt) @ rot('X', bolt_[0]) @ rot('Z', bolt_[1]) @ scl(max(.001, bolts)) @ move(-bolt) if bolts else D['fish'] @ at(bolt, scl(.001))
        D['bolt_tight'] = D['fish'] @ at(tight, scl(max(.001, bolts))); D['tongue'] = D['fish'] @ at((.36, .20, 0), rot('Z', tongue)); D['stars'] = W_ @ rot('Z', sturn) @ move((-.14, 0, 0)) @ at((.14, 0, .30), scl(max(.001, stars)))      # around the middle of the wheel
        return D
    rattle = lambda f, k=1: (7 * k * sin(f * 2.1), 24 * k * sin(f * 1.3))

    def cut(f):
        a = tau * (f - 1) / 8; return pose(spin=45. * (f - 1), wob=(1.6 * sin(a), 1.6 * cos(a)), sturn=-9 * (f - 1), bolt_=(7 * sin(2 * a), 20 * sin(a)), tongue=-10 + 6 * sin(2 * a))

    def roll(f):
        a = tau * (f - 1) / 12; return pose(90, 4 * sin(a), 3 * cos(a), -30. * (f - 1), sturn=6 * (f - 1), bolt_=(7 * sin(3 * a), 20 * sin(2 * a)), tongue=8 * sin(2 * a))

    def letgo(f):
        # ducks, jumps off the hub, turns upright in the air and lands rolling
        t = f - 1; q = ease([(0, 0), (3, .16), (5, -.12), (9, 0), (14, 0), (16, .14), (18, 0)], t); return pose(90 * smoothstep(4, 13, t), 0, 3 * smoothstep(10, 18, t), -720 * smoothstep(0, 18, t), ease([(0, 0), (3, -.02), (9, .42), (14, .02), (18, 0)], t), q, stars=1, sturn=6 * t * smoothstep(0, 4, t), bolt_=(12 * sin(t * 2) * (t not in (0, 18)), 0), tongue=0)

    def clipon(f):
        # hops up, falls flat onto the hub, and bounces once
        t = f - 1; q = ease([(0, 0), (3, .18), (6, -.12), (12, 0), (13, .16), (15, -.06), (18, 0)], t); return pose(90 * (1 - smoothstep(3, 11, t)), 0, 3 * (1 - smoothstep(0, 6, t)), 720 * smoothstep(0, 18, t), ease([(0, 0), (3, -.12), (8, .48), (13, -.02), (15, .05), (18, 0)], t), q, sturn=-6 * t + 0, bolt_=(12 * sin(t * 2) * (t not in (0, 18)), 0))

    def turn_(f):
        # once round the corner, leaning like a coin. Ends half a turn further
        t = f - 1; u = smoothstep(0, 24, t); return pose(90, 34 * sin(pi * u) + 0, 3 + 180 * u, -30. * t, sturn=6 * t, bolt_=(7 * sin(t * 1.57), 0), tongue=8 * sin(t * 1.05))

    def rest_(f):
        # the car stands still, and so does the world. Almost
        a = tau * (f - 1) / 72; return pose(wob=(5 * sin(a), 5 * cos(a)), spin=10 * sin(a) + .01, stars=.8 + .1 * sin(4 * a), sturn=360 * (f - 1) / 72, bolt_=(0, 14 * sin(3 * a)), tongue=5 * sin(2 * a), fish=I4)

    def bend(f):
        # the evolution itself: pulls, pulls, and it snaps round to the back of his head
        t = f - 1; u = ease([(0, 0), (4, -.05), (8, .10), (10, .06), (18, 1.05), (20, .96), (22, 1)], t); sh = sin(t * 2.6) * (1 - smoothstep(8, 12, t)) * smoothstep(0, 4, t)
        kick = ease([(0, 0), (18, 0), (19, 10), (22, -6), (26, 3), (32, 0), (36, 0)], t)
        return pose(wob=(kick * .7 + 2 * sh, kick), spin=.01 + 720 * smoothstep(24, 36, t) ** 2, up=ease([(0, 0), (17, 0), (20, .12), (24, 0), (36, 0)], t), stars=ease([(0, 0), (18, 0), (22, 1.35), (26, 1), (36, 1)], t), sturn=8 * t, saw=curl(u) if t < 22 else None, bolts=ease([(0, 0), (19, 0), (22, 1.5), (25, 1), (36, 1)], t), bolt_=(0, 500 * smoothstep(19, 27, t)))
    for n_, k_, fn in (('Round_Bend', 37, bend), ('Round_LetGo', 19, letgo), ('Round_ClipOn', 19, clipon), ('Round_Turn', 25, turn_), ('Round_Rest', 73, rest_), ('Round_Roll', 13, roll), ('Round_Cut', 9, cut)): absclip(rig, n_, k_, fn)
    return root


ARM = 1.32


def saw_hub():
    """Stays on the wheel when the fish is out. The wheel is at the origin and the blade spins ARM metres further out along +X."""
    root = empty('SawHub'); rig = armature('SawHub_Rig', bones_up({'root': ((0, 0, 0), None), 'spring': ((ARM, 0, -.29), 'root'), 'sign': ((ARM, 0, -.20), 'spring')}), root); b = B(); b.bone = 'root'
    b.lathe([(.150, -.02), (.160, .0), (.160, .05), (.135, .075), (.09, .08)], ['navy', 'gold', 'gold', 'navy'], 20, frame(-Z, Y, X))
    for i in range(5): a = tau * i / 5; b.lathe([(.020, .06), (.020, .095), (0, .10)], 'chrome', 6, frame(-Z, Y, X, (0, .118 * sin(a), .118 * cos(a))))
    b.tube([(.05, 0, 0), (.13, 0, -.05), (.20, 0, -.22), (.36, 0, -.31), (.80, 0, -.32), (ARM, 0, -.32)], [(.055, .055), (.050, .050), (.045, .045), (.045, .040), (.040, .036), (.045, .036)], ['steel', 'steel', 'steel', 'navy', 'gold', 'gold'], 10, up=Y, sm=4, ends=True)
    b.lathe([(.120, -.36), (.128, -.35), (.128, -.31), (.110, -.295), (0, -.295)], ['navy', 'gold', 'navy', 'navy'], 18, move((ARM, 0, 0)))
    b.bone = 'spring'; b.tube([(ARM + .055 * cos(tau * 3 * k / 36), .055 * sin(tau * 3 * k / 36), -.295 + .10 * k / 36) for k in range(37)], .012, 'chrome', 6); b.lathe([(.078, -.200), (.082, -.194), (.082, -.182), (.05, -.172), (0, -.170)], 'chrome', 16, move((ARM, 0, 0)))
    b.bone = 'sign'; b.tube([(ARM, 0, -.18), (ARM, 0, .145)], .018, 'wood', 7)
    with using(b, 'extra'): b.prism([(-.30, -.165), (.30, -.165), (.30, .165), (-.30, .165)], .030, 'backsoon', 'signback', .006, FRONT((ARM, 0, .30)) @ T(r=(0, 0, 4)), art=('backsoon', -.30, -.165, .30, .165))
    b.make('SawHub_Mesh', None, rig=rig, sharp=50); c = V((ARM, 0, -.29)); g = V((ARM, 0, -.20)); empty('Round_Spot', root, (ARM, 0, 0), size=.3)

    def pose(up, sway, sq=1): S_ = at(c, scl(1, 1, sq)); return {'root': I4, 'spring': S_, 'sign': move((0, 0, .10 * (sq - 1))) @ at(g, rot('Y', sway) @ scl(max(.001, up)))}
    # held down while the blade is on. Pops up as he leaves and is pushed down when he is back
    absclip(rig, 'Hub_Hold', 9, lambda f: pose(0, 0, .82)); absclip(rig, 'Hub_Open', 15, lambda f: pose(ease([(0, 0), (4, 0), (8, 1.25), (11, .92), (14, 1)], f - 1), ease([(0, 0), (8, 20), (11, -12), (14, 0)], f - 1), ease([(0, .82), (4, .6), (7, 1.5), (10, .9), (14, 1)], f - 1)))
    absclip(rig, 'Hub_Shut', 9, lambda f: pose(1 - smoothstep(0, 5, f - 1), 0, ease([(0, 1), (5, .6), (8, .82)], f - 1))); absclip(rig, 'Hub_Wait', 25, lambda f: pose(1, 9 * sin(tau * (f - 1) / 24), 1 + .08 * sin(2 * tau * (f - 1) / 24)))
    return root


PIECES = (round_saw, saw_hub)
