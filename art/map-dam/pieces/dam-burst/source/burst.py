"""From 38.6 s: the wall gives way behind the car. At frame 31 (39.6 s) the picture freezes into the postcard, so the splash is at its best there.
The middle opens last and stays low: the car flies through there, and the lake has to be seen behind it."""
BURST_END, BURST_LOOP, HERO = 120, 48, 31
PULL = 34.                                                        # flying things fall faster than in real life: up in a flash, gone in 3 s
EDGE = 25.                                                        # half the width of the hole


def edge(s): return EDGE + 1.6 * sin(s * .33 + 1) + 1.1 * sin(s * .9) + (3.5 * smooth(25, 46, s)) - 3 * smooth(-10, -16, s)


# name, v, s, lean (east, down the valley), height, width, curl, first frame, fingers
TONGUES = [('a1', -6, -13, (-.3, -1), 7.5, 10, 95, 15, 3), ('a2', 7, -13.5, (.4, -1), 6.5, 10, 90, 16, 3), ('b1', -17, -11, (-.8, -.6), 15, 13, 78, 6, 3), ('b2', 18, -11, (.9, -.5), 17, 13, 82, 5, 3),
           ('c1', -26, -7, (-1, -.1), 27, 16, 88, 1, 4), ('c2', 27, -6, (1, .0), 23, 16, 92, 2, 4), ('d1', -25, 6, (-1, .55), 19, 14, 105, 2, 3), ('d2', 25, 8, (1, .6), 25, 15, 98, 1, 4),
           ('e1', -24, 19, (-1, .8), 15, 13, 108, 4, 3), ('e2', 25, 22, (1, .7), 12, 12, 112, 5, 3), ('f1', -25, 33, (-1, .9), 9.5, 12, 112, 7, 3), ('f2', 27, 35, (.9, 1), 11, 12, 108, 7, 3),
           ('g1', -13, 44, (-.3, 1), 6.5, 11, 112, 9, 3), ('g2', 12, 45, (.4, 1), 5.5, 11, 115, 11, 3), ('h1', -34, 43, (-1, .6), 7, 10, 110, 10, 3), ('h2', 36, 44, (1, .5), 6, 10, 110, 10, 3)]


def burst(col, arm=None):
    b = Mesh(); rig = Rig(); r = random.Random(7); flood(b, rig, r); petals(b, rig, r)
    for i, (n, v, s, lean, h, w, curl, t0, fingers) in enumerate(TONGUES):
        side = V((lean[0], -lean[1], 0)); rise = 26 if h > 20 else 21; low = .30 if h > 12 else .42
        def life(f, t0=t0, rise=rise, low=low, i=i):
            if f < t0: return .01, .6, .2
            up = 1 - (1 - min(1, (f - t0 + 1) / rise)) ** 2.4; down = smooth(t0 + rise + 3, 88 + i % 3 * 3, f); w = tau * (f - BURST_END) / 24 + i * 1.7
            idle = smooth(80, 100, f); return up * (1 - (1 - low) * down) * (1 + .10 * sin(w) * idle), (.55 + .45 * up) * (1 + .22 * down) + .05 * sin(w + 1) * idle, (.45 + .55 * up) * (1 - .15 * down)
        tongue(b, rig, 'sheet_' + n, on(v, s, .4), side, h, w, curl, 20 + i, life, fingers)
    # cracks shoot out of the hole over the valley side and along the road
    lim = lambda v, s: -11.5 < s < 46 and abs(v) < 78
    for i, (v, s, a, n, w) in enumerate(((-24, 2, 176, 40, 1.5), (24, -2, 4, 44, 1.6), (-24, 17, 160, 34, 1.4), (25, 19, 22, 36, 1.5), (-24, 31, 196, 30, 1.2), (25, 33, -14, 32, 1.3), (-24, 40, 172, 20, 1.0), (26, 42, 8, 18, 1.0))):
        crack(b, rig, 'rift_%d' % (i + 1), (v, s), a, n, w, 90 + i, 1 + i % 3, 1.9, lim, h=.34, unit=14.)
    chunks(b, rig, r); spray(b, rig, r)
    if arm: return b.make('DamBurst_LOD%d' % LEVEL, arm, col)
    arm = rig.build('DamBurst_Rig', col); o = b.make('DamBurst_Mesh', arm, col); rig.clip('DamBurst_Break', BURST_END); rig.clip('DamBurst_Pour', BURST_LOOP + 1, BURST_END - 1); return arm, o


RUN = [0.]                                                        # how many pictures of water lie between s = -16 and each half metre further. It gets faster on the way down, so they get longer
for i in range(140): RUN.append(RUN[-1] + .5 / (16 + 14 * smooth(0, 40, -16 + i / 2)) * RUNNING['Burst water'] * FPS / BEAT)


def flow_to(s): q = max(0, min(139.999, (s + 16) * 2)); return RUN[int(q)] + (RUN[int(q) + 1] - RUN[int(q)]) * (q % 1)


def flow_at(n): i = max(0, min(139, sum(q <= n for q in RUN) - 1)); return -16 + (i + (n - RUN[i]) / (RUN[i + 1] - RUN[i])) / 2


def flood(b, rig, r):
    """The lake pours over the broken wall like over a weir."""
    rows_, cols = [-15, -4, 8, 19, 31, 45], [-1, 0, 1]; begin = [[4, 16, 4], [2, 17, 2], [2, 15, 2], [4, 12, 4], [7, 13, 7], [10, 15, 10]]; name = lambda i, k: 'flood_%d%s' % (i + 1, 'wme'[k])
    for i, s in enumerate(rows_):
        for k, c in enumerate(cols):
            p = on(c * 17, s); F = frame(c * 17, s); t0 = begin[i][k]
            def move(f, p=p, F=F, t0=t0, i=i, k=k):
                g = smooth(t0, t0 + 14, f) * (1 + .25 * exp(-((f - t0 - 13) / 7.) ** 2)); wave = 1 + .10 * sin(tau * (f - BURST_END) / 24 - i * 1.6 + k) * smooth(60, 90, f); return p - F.col[2] * (.9 * (1 - min(1, g)) + (3 if f <= t0 else 0)), Matrix.Identity(3), (1, 1, max(.02, g * wave))
            rig.bone(name(i, k), p, F, move)
    def share(a, s):
        i = max(0, min(4, next((q for q in range(5) if s <= rows_[q + 1]), 4))); t = max(0, min(1, (s - rows_[i]) / (rows_[i + 1] - rows_[i]))); x = max(-1, min(1, a / .72)); k = 0 if x < 0 else 1; e = x - cols[k]
        return {n: w for n, w in ((name(i, k), (1 - t) * (1 - e)), (name(i, k + 1), (1 - t) * e), (name(i + 1, k), t * (1 - e)), (name(i + 1, k + 1), t * e)) if w > .01}
    nv, ns = max(16, 40 >> LEVEL), along(44); n1, n2, n3 = Noise(81, 1.), Noise(82, 1.), Noise(83, 1.); S = [-16 + 64 * j / ns for j in range(ns + 1)]; A = [sin(pi / 2 * (2 * i / nv - 1)) * .35 + (2 * i / nv - 1) * .65 for i in range(nv + 1)]      # closer together at the edges
    def height(a, s):
        x = a * EDGE; body = 1.15 + 1.5 * smooth(.45, .8, abs(a)) + 1.5 * smooth(12, 30, s) * (1 - .3 * abs(a)); body *= 1 - abs(a) ** 9; lump = .95 * n1(x * .42 + s * .05) + .6 * n2(x * .9 + 5 + .5 * n3(s * .2)) + .85 * sin(s * .62 + 3.4 * n3(x * .23)) * smooth(6, 20, s)
        return body + lump * (1 - abs(a) ** 6) * (.45 + .55 * smooth(-4, 20, s)) - .5
    spot = lambda a, s: on(a * (edge(s) + 1.2), s) + frame(a * EDGE, s).col[2] * height(a, s)
    def run(j, i):                                                 # white at the edges, where it falls off a step, and at the foot
        a, s = A[i], S[j]; drop = height(a, s) - height(a, s + 2.5); return ((a + 1) * 1.5 + .10 * sin(s * .21 + 5 * a), flow_to(s), .14 + .34 * smooth(.72, 1., abs(a)) + .30 * smooth(.25, 1.5, drop) * smooth(6, 16, s) + .16 * exp(-((s - 13) / 3.) ** 2) + .55 * smooth(28, 46, s), 0.)
    b.mat = 'Burst water'; b.water([[spot(a, s) for a in A] for s in S], run, lambda j, i: mix(mix(DEEP, MINT, height(A[i], S[j]) / 3.4), FOAM, .12 * smooth(0, -14, S[j]) + .5 * smooth(36, 47, S[j])), [share(a, s) for s in S for a in A])
    b.mat = 'Burst foam'                                          # foam along both edges, on the lip and in a thick roll at the foot
    def suds(a, s, z, lift=.0): b.bone = max(share(a, s), key=share(a, s).get); b.ball(on(a * edge(s), s) + frame(a * EDGE, s).col[2] * (max(0, height(a, s)) + lift), (z * 1.15, z * 1.15, z), None, 7 if z < 1 else 8, 4 if z < 1 else 5)
    for k in (-1, 1):
        for j in range(17): s = -14 + 3.7 * j + r.uniform(-.8, .8); suds(k * r.uniform(.86, .97), s, r.uniform(.8, 1.6))
    for i in range(30): a = -1.02 + 2.04 * i / 29; z = r.uniform(1.3, 2.7); suds(a, 45.5 + r.uniform(-1.2, 2.2), z, -.2); (suds(a + .02, 49.5 + r.uniform(-1, 1.5), z * .72, -.3) if i % 2 else None)
    for i in range(26): a = r.uniform(-.8, .8); suds(a, r.uniform(16, 42), r.uniform(.3, .7), .1)
    # rolls of foam that run down with the water, again and again
    for i in range(12):
        a = -.84 + 1.68 * ((i * 5) % 12) / 11; n = 'roll_%d' % (i + 1); w = r.uniform(4, 6.5); t = 12 + (i * 7) % 48
        def at(f, a=a, t=t, i=i):
            u = ((f - t) % BURST_LOOP) / BURST_LOOP; s = flow_at(flow_to(46.) - RUNNING['Burst water'] * (1 - u)); size = smooth(0, .15, u) * (1 - .7 * smooth(.9, 1., u)) if f >= t else 0
            return on(a * edge(s), s) + frame(a * EDGE, s).col[2] * (height(a, s) - .1 - (4 if size < .01 else 0)), frame(a * EDGE, s) @ frame(a * EDGE, 24.).transposed(), max(.001, size)
        p = on(a * edge(24.), 24.) + frame(a * EDGE, 24.).col[2] * height(a, 24.); F = frame(a * EDGE, 24.); rig.bone(n, p, None, at); b.bone = n
        for q in range(5): x = (q / 4 - .5) * w; z = .85 * (1 - .5 * abs(q / 2 - 1)) * r.uniform(.8, 1.15); b.ball(p + F @ V((x, .7 * abs(q / 2 - 1) ** 2, 0)), (z * 1.35, z, z * .8), None, 7, 4)
    b.bone = 'root'


def petals(b, rig, r):
    """The wall round the hole stands up like the lid of a tin."""
    k = 0
    for e in (-1, 1):
        s = -13.5
        while s < 44:
            long_ = r.uniform(5.2, 7.6); wide = r.uniform(4.2, 6.2); thick = r.uniform(1.2, 1.7); s0 = s + long_ / 2; s += long_ * .93; v = e * (edge(s0) + wide * .52); F = frame(v, s0); hinge = on(v + e * wide * .45, s0, -.1); tilt = r.uniform(38, 66) * (1 if s0 > 8 else .8); twist = r.uniform(-9, 9); t0 = 1 + int(abs(s0 - 4) / 9); k += 1; n = 'edge_%d' % k
            axis = F.col[1].normalized(); turn = lambda g, e=e, axis=axis, tilt=tilt, twist=twist, up=F.col[2].copy(): Matrix.Rotation(radians(tilt * g) * e, 3, axis) @ Matrix.Rotation(radians(twist * g), 3, up)
            flat_ = Matrix.Translation(-F.col[2] * (thick / 2 - .12)) @ Matrix.Translation(on(v, s0)) @ F.to_4x4()
            def move(f, t0=t0, hinge=hinge, turn=turn, up=F.col[2].copy(), thick=thick):
                g = 1 - (1 - max(0, min(1, (f - t0) / 9))) ** 2; g *= 1 + .16 * exp(-((f - t0 - 9) / 4) ** 2) if f > t0 else 1; return hinge - up * (.6 if f <= t0 else 0) + up * .55 * thick * min(1, g), turn(g), 1
            rig.bone(n, hinge, None, move); b.bone = n; keep = b.M; b.M = flat_; road = abs(s0) < 11
            def top(x, y, s0=s0, v=v):
                if not road: return concrete(x + v, y + s0, .35 + .4 * tone(v + s0), .25)
                q = s0 - y
                return ('ff7a2f' if int(floor((x + v) / 2)) % 2 else 'f7f1e2') if abs(abs(q) - 11.6) < .9 else 'fff3d6' if abs(q) < .45 else mix('b4c0c2', 'd2d8d4', tone(x + v))
            slab(b, wide, long_, thick, 300 + k, top, moss=.2, bars=5); b.M = keep
    b.bone = 'root'


def fly(p0, hero, t0, spin, seed, end=None):
    """Thrown so that it is at its place in the postcard at frame 31, then it falls into the water behind the dam."""
    a = V((sin(seed * 1.7), cos(seed * 2.3), sin(seed * 3.1) * .6)).normalized(); T = (HERO - t0) / FPS; g = PULL; v = (hero - p0 + Z * g / 2 * T * T) / T
    def move(f):
        t = (f - t0) / FPS
        if t <= 0: return p0 - Z * 4, Matrix.Rotation(spin * -T, 3, a), .001
        end = (v.z + sqrt(v.z ** 2 + 2 * g * (p0.z - WATER + 5))) / g; t = min(t, end); p = p0 + v * t - Z * g / 2 * t * t; return p, Matrix.Rotation(spin * (t - T), 3, a), .001 if t >= end else min(1, .3 + t * 5)
    return move


LETTERS = {'T': ('0 6 4 6', '2 6 2 0'), 'O': ('1 0 0 1 0 5 1 6 3 6 4 5 4 1 3 0 1 0',), 'D': ('0 0 0 6 2.6 6 4 4.6 4 1.4 2.6 0 0 0',)}


def chunks(b, rig, r):
    """Pieces of the wall. v, s, h: where they are in the postcard. Three still carry letters of WELCOME TO THE DAM."""
    spec = [((-19, -2, 13), 7.6, 6.0, 1.7, 'road'), ((21, 4, 19), 7.8, 6.2, 1.7, 'T'), ((-31, 17, 15), 7.2, 6.4, 1.6, 'O'), ((33, 24, 13), 6.8, 5.6, 1.5, ''), ((-21, 8, 21), 4.4, 3.6, 1.1, ''), ((17.5, 13, 10), 4.6, 3.6, 1.1, 'road'),
            ((-40, 6, 25), 5.6, 4.6, 1.3, ''), ((42, 8, 26), 6.2, 4.8, 1.4, 'road'), ((-14.5, -9, 23), 4.2, 3.4, 1.0, ''), ((13.5, -10, 19), 3.6, 3.2, .9, ''), ((-24, 40, 11), 4.6, 4.2, 1.2, 'D'), ((25, 41, 12), 4.0, 3.4, 1.0, ''), ((-46, 28, 14), 4.4, 3.4, 1., ''), ((48, 30, 15), 4.2, 3.6, 1., ''),
            ((-34, -8, 33), 3.6, 2.8, .9, ''), ((31, -6, 34), 3.8, 3.0, .9, '')]
    for i, ((v, s, h), w, l, t, kind) in enumerate(spec):
        n = 'chunk_%d' % (i + 1); hero = on(v, s, h); start = on(copysign(max(18, min(22, abs(v) * .72)), v), min(38, max(-6, s * .8)), 0); rig.bone(n, hero, None, fly(start, hero, 2 + i % 4, r.uniform(1.6, 3.4) * r.choice((-1, 1)), i + 1)); b.bone = n; keep = b.M
        # letters show their face to the postcard, the others lie as they like
        face = V((-.12 * copysign(1, v), -1, .10 + .2 * r.random())).normalized() if kind else V((r.uniform(-.8, .8), -.7, r.uniform(-.2, .9))).normalized(); x = Z.cross(face).normalized(); R = Matrix((x, face.cross(x), face)).transposed() @ Matrix.Rotation(r.uniform(-.45, .45), 3, 'Z'); b.M = Matrix.Translation(hero) @ R.to_4x4()
        road = lambda x, y, l=l: ('ff7a2f' if int(floor(x / 1.5)) % 2 else 'f7f1e2') if y > l * .22 else mix('b4c0c2', 'd2d8d4', tone(x * 2 + 5))
        slab(b, w, l, t, 400 + i, road if kind == 'road' else None, moss=.42, bars=5)
        if kind in LETTERS:
            k = l * .80 / 6
            for up_, line in enumerate(LETTERS[kind]):
                q = list(map(float, line.split())); p = [V(((q[j] - 2) * k, (q[j + 1] - 3) * k)) for j in range(0, len(q), 2)]
                for a, c in zip(p, p[1:]): d = (c - a).normalized(); e = V((-d.y, d.x)) * .62 * k; a = a - d * .6 * k; c = c + d * .6 * k; b.add([(z.x, z.y, t / 2 + .05 + .025 * up_) for z in (a - e, c - e, c + e, a + e)], [(0, 1, 2, 3)], 'fffaf0', False, None, False)
        b.M = keep
        for q in range(4):                                        # crumbs travel with it
            z = r.uniform(.22, .62); p = hero + V((r.uniform(-1, 1) * w * .8, r.uniform(-1, 1) * 2.4, -r.uniform(.5, 1.1) * l * .7)); b.box(p, (z * 1.7, z * 1.3, z), mix('8fa0a8', 'dde6e6', r.random()), Matrix.Rotation(r.uniform(0, 3), 3, V((r.random(), r.random(), r.random())).normalized()), .08)
    # fish on the way to the fish ladder
    for i, ((v, s, h), turn, roll, size, t0) in enumerate((((-17, 12, 17), 24, 18, 1.75, 5), ((15.8, 28, 13.5), -30, -22, 1.6, 7), ((29.5, 15, 24), -48, 28, 1.8, 4), ((-28, 31, 20.5), 38, -20, 1.55, 6))):
        hero = on(v, s, h); body, tail = 'fish_%d' % (i + 1), 'fishtail_%d' % (i + 1); T = (HERO - t0) / FPS; p0 = on(v * 1.2, s * .8, 0); vel = (hero - p0 + Z * PULL / 2 * T * T) / T; base = Matrix.Rotation(radians(turn), 3, 'Z') @ Matrix.Rotation(radians(-16), 3, 'X') @ Matrix.Rotation(radians(roll), 3, 'Y')
        def place(f, p0=p0, vel=vel, t0=t0, base=base, roll=roll):
            t = (f - t0) / FPS; p = p0 + vel * t - Z * PULL / 2 * t * t; ok = t > 0 and p.z > WATER - 4; dive = Matrix.Rotation(radians(max(-34, min(70, (f - HERO) * 2.1))), 3, 'X'); return (p if ok else V((p0.x, p0.y - 12, WATER - 9))), base @ dive @ Matrix.Rotation(.16 * sin(f * .45) * ok, 3, 'Y') @ base.transposed(), min(1, .3 + 4 * t) if ok else .001
        rig.bone(body, hero, None, place); M = Matrix.Translation(hero) @ base.to_4x4() @ Matrix.Scale(size, 4); joint = M @ V((0, .7, 0))
        def wag(f, place=place, off=joint - hero, base=base):
            p, R, g = place(f); return p + R @ off * g, R @ base @ Matrix.Rotation(.5 * sin(tau * (f - HERO) / 9 + .9), 3, 'Z') @ base.transposed(), g
        rig.bone(tail, joint, None, wag); fish(b, M, body, tail, FISH[i % 3], i)
    # the guard. He slept through 50 years of leaks, so he sleeps through this
    turn = Matrix.Rotation(radians(52), 4, 'Z') @ Matrix.Scale(1.6, 4)
    def ride(f):
        u = smooth(6, 86, f); s = 8 + 49 * (max(0, f - 6) / 80) ** 1.4 if f < 86 else 57; s = min(57, s); v = -15.5 - 4 * u - 9 * smooth(60, 90, f); lift = 3.1 if s < 40 else 3.1 * (1 - smooth(40, 54, s)) + 0; p = on(v, s, 0) + frame(v, s).col[2] * lift
        if s > 44: k = smooth(44, 56, s); p.z = p.z * (1 - k) + (WATER - .55) * k
        bob = smooth(70, 95, f); q = tau * (f - BURST_END) / BURST_LOOP; p.z += .28 * sin(q) * bob; tilt = 20 * smooth(9, 24, s) * (1 - smooth(42, 55, s)); R = Matrix.Rotation(radians(tilt * .9), 3, 'X') @ Matrix.Rotation(radians(5 * sin(f * .28) * (1 - bob) + 3 * sin(q + 1) * bob), 3, 'Y') @ Matrix.Rotation(radians(-14 * u), 3, 'Z'); return p, R, max(.001, smooth(6, 12, f))
    p1, R1, _ = ride(HERO); bed = Matrix.Translation(p1) @ turn
    snore = lambda f: 1.0 + .42 * sin(tau * (f - BURST_END) / BURST_LOOP + .66)
    def with_bed(at, extra):
        def move(f):
            p, R, g = ride(f); E, k = extra(f); return p + R @ (at - p1) * g, R @ E, g * k
        return move
    rig.bone('bed', p1, None, ride); T3 = turn.to_3x3().normalized(); own = lambda M: T3 @ M @ T3.transposed(); h = bed @ V((0, 1.7, 1.6)); u = bed @ V((.10, .68, 2.62)); a = bed @ V((-.95, 1.05, 2.0))
    rig.bone('bed_head', h, None, with_bed(h, lambda f: (own(Matrix.Rotation(radians(3.5 * sin(tau * (f - BURST_END) / BURST_LOOP)), 3, 'X')), 1))); rig.bone('bed_bubble', u, None, with_bed(u, lambda f: (Matrix.Identity(3), snore(f)))); rig.bone('bed_arm', a, None, with_bed(a, lambda f: (own(Matrix.Rotation(radians(9 * sin(tau * (f - BURST_END) / BURST_LOOP + .8)), 3, 'X')), 1)))
    keep = b.M; b.M = bed; guard(b, ('bed', 'bed_head', 'bed_bubble', 'bed_arm')); b.M = keep; b.bone = 'root'
    b.mat = 'Burst foam'; b.bone = 'bed'                           # his bed has a bow wave
    for i in range(15):
        a = pi * (i / 14 - .5) * 1.7; z = r.uniform(.45, .85) * (1.1 - .3 * abs(a) / 1.6); b.ball(bed @ V((1.75 * sin(a), -.6 - 2.5 * cos(a), -.05)), (z * 1.2, z * 1.2, z * .85), None, 8, 5)
    b.bone = 'root'


def spray(b, rig, r):
    """Heavy drops, in small swarms."""
    b.mat = 'Burst foam'
    for i in range(26):
        e = -1 if i % 2 else 1; v = e * r.uniform(14, 46); s = r.uniform(-12, 44); h = r.uniform(8, 36) * (1 - .45 * smooth(10, 45, s)); hero = on(v, s, h); n = 'drops_%d' % (i + 1); rig.bone(n, hero, None, fly(on(v * .8, s * .85, 0), hero, 2 + i % 6, r.uniform(-1.2, 1.2), i + 50)); b.bone = n
        for q in range(6): z = r.uniform(.16, .62) * (1 if q else 1.5); b.ball(hero + V((r.gauss(0, 2.0), r.gauss(0, 1.8), r.gauss(0, 2.2))), z, None if q % 3 else 'c4f5e8', 6, 4)
    for i in range(6):                                             # low ones in the middle, behind the car
        hero = on(-7.5 + 3 * i, -12 - r.uniform(0, 3), r.uniform(6.5, 10)); n = 'mist_%d' % (i + 1); rig.bone(n, hero, None, fly(on(-6 + 2.4 * i, -13, 0), hero, 16 + i % 3, 1., i + 90)); b.bone = n
        for q in range(6): b.ball(hero + V((r.gauss(0, 1.3), r.gauss(0, .9), r.gauss(0, 1.1))), r.uniform(.14, .46), None, 7, 4)
    b.bone = 'root'
