"""35 to 38.6 s: a plaster from 1974 gives up, cracks run along the lake side of the wall and the first jets shoot out."""
LEAK_END, LEAK_LOOP = 109, 48
PLASTER = (15., -29.)
KEEP_OUT = 13.                                                    # nothing but flat cracks closer than this to the middle: the ride comes through there

# v, s, first frame, turn outwards in degrees, how steep, speed in m/s, thickness
JETS = [(18.5, -31, 14, 16, 34, 12.5, .62), (-19, -30, 26, -10, 40, 13.5, .74), (31, -26, 38, 24, 46, 14.5, .85), (-34, -34, 47, -24, 30, 14, .70), (22, -20, 56, 5, 58, 14.5, .95), (-25, -19, 62, -14, 52, 16, 1.0),
        (45, -33, 67, 30, 36, 14, .8), (-49, -25, 71, -28, 48, 15.5, .95), (37, -17, 75, 14, 60, 16.5, 1.05), (-38, -17, 79, -16, 62, 16, 1.1), (60, -24, 82, 28, 44, 15, .9), (-63, -31, 85, -32, 38, 14.5, .85), (52, -18, 87, 20, 56, 16, 1.05), (-54, -17.5, 89, -18, 58, 16.5, 1.05)]
RIDERS = {3: 0, 6: 1, 8: 2}                                       # fish on these jets


def jet_path(v, s, yaw, pitch, speed):
    p = on(v, s, .1); a = v / RADIUS + pi + radians(yaw); lake = V((-sin(v / RADIUS) + sin(radians(yaw)), cos(radians(yaw)), 0)).normalized(); d = (lake * cos(radians(pitch)) + Z * sin(radians(pitch))) * speed
    t = (d.z + sqrt(d.z ** 2 + 2 * 9.81 * (p.z - WATER))) / 9.81
    return (lambda u: p + d * (t * u) - Z * 4.905 * (t * u) ** 2), (lambda u: (d - Z * 9.81 * t * u).normalized()), t


def jet(b, rig, k, spec):
    v, s, t0, yaw, pitch, speed, r0 = spec; at, dir_, T = jet_path(v, s, yaw, pitch, speed); name = 'jet%02d' % (k + 1); U = [0, .3, .62, .93]; B = []; r = random.Random(k + 40); per = 24
    grow = lambda f: smooth(t0, t0 + 15, f) if f < t0 + 15 else 1.
    for i, u in enumerate(U):
        def move(f, u=u, i=i):
            g = grow(f)
            if f <= t0: return (at(0) - Z * 3, Matrix.Identity(3), .001)
            pulse = 1 + (.10 + .10 * u) * sin(tau * (f / per - 1.3 * u + k * .37)); turn = dir_(u).rotation_difference(dir_(u * g)).to_matrix(); return (at(u * g) + Z * .25 * u * sin(tau * (f / per * 2 + k * .21)) * (g >= 1), turn, pulse * min(1, .25 + 1.1 * g))
        B.append(rig.bone('%s_%d' % (name, i + 1), at(u), None, move))
    def share(u):
        for i in range(3):
            if u <= U[i + 1] or i == 2: t = max(0, min(1, (u - U[i]) / (U[i + 1] - U[i]))); return {B[i]: 1 - t, B[i + 1]: t}
    def round_(u): d = dir_(u); x = Z.cross(d).normalized(); return x, d.cross(x), d
    bump = Noise(k * 9 + 5, .16); cut = r.random(); n = max(6, 12 - 3 * LEVEL); m = along(22)
    def pipe(wide, white, torn, lobes, drag, first=0.):
        """A skin of water round the path. wide, white and torn change along it, drag lets it hang down as it slows."""
        rows = []; ws = []; U_ = [first + (1.02 - first) * i / m for i in range(m + 1)]
        for u in U_:
            x, y, d = round_(u); q = r0 * wide(u); row = []
            for j in range(n):
                a = tau * j / n; z = q * (1 + (.10 + .12 * u) * cos(lobes * a + 5 * u + k) + .22 * (bump(j / n * 6 + 3.1 * u + 9 * lobes) - .5)); row.append(at(u) + x * cos(a) * z + y * sin(a) * z * (1 + .25 * u) - Z * drag * q * u * (.5 - .5 * sin(a)))
            rows.append(row); ws += [share(u)] * n
        b.water(rows, lambda i, j: (cut + j / n, cut + RUNNING['Burst jet'] * U_[i], white(U_[i]), torn(U_[i])), lambda i, j: mix(mix(DEEP, JADE, .4 + sin(tau * j / n)), PALE, U_[i] * .8), ws, True)
    b.mat = 'Burst jet'
    pipe(lambda u: .66 + .42 * u, lambda u: .14 + .52 * u ** 1.3, lambda u: .62 * smooth(.62, 1., u), 3, .1)                                      # the water itself
    pipe(lambda u: .74 + 1.35 * u ** 1.15, lambda u: .30 + .52 * smooth(.0, .8, u), lambda u: .50 + .16 * u, 2, .5, .03)                        # what comes loose around it
    b.mat = 'Burst foam'                                         # drops that fly from the hole to the lake, over and over. Each swarm is thrown a little differently
    for g in range(3):
        way, turn_, T_ = jet_path(v, s, yaw + r.uniform(-4, 4), pitch + r.uniform(-5, 4), speed * r.uniform(.93, 1.02)); n_ = '%s_drops%d' % (name, g + 1); d0 = turn_(.5); p0 = way(.5); go = t0 + 2 + g * min(LEAK_LOOP / 3, (LEAK_END - 4 - t0) / 2)      # all three are under way before the loop begins
        def swarm(f, way=way, turn_=turn_, d0=d0, go=go):
            w = f - go; u = (w % LEAK_LOOP) / LEAK_LOOP; ok = w >= 0
            return way(u) if ok else at(0) - Z * 3, d0.rotation_difference(turn_(u)).to_matrix(), max(.001, smooth(0, .10, u) * (1 - smooth(.94, 1., u)) * (.75 + .5 * u)) if ok else .001
        rig.bone(n_, p0, None, swarm); b.bone = n_; x = Z.cross(d0).normalized(); y = d0.cross(x)
        for i in range(8): a = r.uniform(0, tau); q = r0 * r.uniform(.5, 2.3); b.drop(p0 + (x * cos(a) + y * sin(a)) * q + d0 * r.uniform(-3.2, 3.2), r0 * r.uniform(.12, .34) * (1.25 if i < 2 else 1), d0 + V((r.gauss(0, .1), r.gauss(0, .1), r.gauss(0, .1))), r.uniform(1.3, 2.4))
    # broken lip round the hole
    b.bone = B[0]; b.mat = 'Concrete • wet'; F = frame(v, s)
    for j in range(6): a = tau * j / 6 + r.uniform(-.2, .2); q = r0 * r.uniform(1.25, 1.6); z = r0 * r.uniform(.5, .85); d = F @ V((cos(a), sin(a), 0)); b.box(at(0) + d * q + F.col[2] * .15, (z * 1.4, z, z * .8), mix('a3b4bb', 'e2eae9', r.random()), F @ Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(r.uniform(-.9, -.3), 3, 'Y'), .06)
    # where it hits the flood: a crown and a ring of foam
    p = at(1.); p.z = WATER; top = name + '_splash'
    def hit(f):
        g = smooth(t0 + 11, t0 + 20, f); q = 1 + .12 * sin(tau * (f / per + k * .3)); return (p - Z * (2 if g <= 0 else 0), Matrix.Identity(3), (max(.001, g) * (2 - q), max(.001, g) * (2 - q), max(.001, g) * q))
    rig.bone(top, p, None, hit); b.bone = top; q = r0 * 2.3; n = max(10, 20 - 5 * LEVEL); b.mat = 'Burst jet'; tall = [r.uniform(.75, 1.3) for _ in range(5)]; tip = lambda j: (tall[int(5 * j / n) % 5] * (.55 + .45 * sin(tau * (5 * j / n) - pi / 2))) * q
    def ring(rows, white, torn, long_, colour):
        """Water that runs outwards from where the jet hits. rows: (how wide, how high) of each ring, for the j-th point."""
        h = len(rows) - 1; b.water([[p + V((cos(tau * j / n) * w(j) * q, sin(tau * j / n) * w(j) * q, z(j))) for j in range(n)] for w, z in rows], lambda i, j: (cut + 3 * j / n, cut + long_ * i / h, white(i / h), torn(i / h)), lambda i, j: colour(i / h), None, True)
    ring([(lambda j: .10, lambda j: .62 * q), (lambda j: .55, lambda j: .50 * q), (lambda j: .95, lambda j: .16 * q), (lambda j: 1.2, lambda j: -.5)], lambda u: .95 - .3 * u, lambda u: 0, .35, lambda u: PALE)                                  # it boils in the middle
    ring([(lambda j: .85, lambda j: -.5), (lambda j: 1.0, lambda j: .30 * tip(j)), (lambda j: 1.18, lambda j: .72 * tip(j)), (lambda j: 1.42, lambda j: 1.05 * tip(j)), (lambda j: 1.72, lambda j: 1.18 * tip(j))], lambda u: .22 + .75 * u, lambda u: .72 * smooth(.45, 1., u), 1.3, lambda u: mix(DEEP, PALE, u))      # the crown
    ring([(lambda j: 1.0, lambda j: .16), (lambda j: 2.0, lambda j: .13), (lambda j: 3.1, lambda j: .10)], lambda u: 1., lambda u: .22 + .66 * u, 1.3, lambda u: FOAM)                                                  # lace on the lake
    b.mat = 'Burst foam'
    for j in range(7): a = tau * j / 7 + r.uniform(-.25, .25); z = q * r.uniform(.8, 1.75); b.drop(p + V((cos(a) * q * 1.75, sin(a) * q * 1.75, z)), q * r.uniform(.05, .13), V((cos(a), sin(a), 1.2 - z / q)), r.uniform(1.2, 2.))
    for j in range(7): a = tau * j / 7 + r.uniform(-.2, .2); z = q * r.uniform(.16, .36); b.ball(p + V((cos(a) * q * 1.22, sin(a) * q * 1.22, z * .1)), (z * 1.3, z * 1.3, z * .75), None, 8, 5)
    b.bone = 'root'
    if k in RIDERS:                                              # a fish surfs down the jet, once in 48 frames
        f0 = t0 + 16; body, tail = name + '_fish', name + '_fishtail'; size = 1.6
        def place(f):
            u = ((f - f0) % LEAK_LOOP) / 34; ok = f >= f0 and u < 1; u = max(0, min(1, u)) if ok else 0; d = dir_(u); x = d.cross(Z).normalized(); R = Matrix((-x, -d, (-x).cross(-d))).transposed(); g = size * smooth(0, .12, u) * (1 - smooth(.94, 1, u)) if ok else .001; return at(u) + R.col[2] * (r0 * (.75 + 1.25 * u) + 1.2), R @ Matrix.Rotation(.35 * sin(tau * f / 12) * ok, 3, 'Y'), max(.001, g)
        rig.bone(body, (0, 0, 0), None, place)
        def wag(f): p_, R, g = place(f); return p_ + R @ V((0, .7 * g, 0)), R @ Matrix.Rotation(.55 * sin(tau * f / 8), 3, 'Z'), g
        rig.bone(tail, (0, .7, 0), None, wag); fish(b, I4, body, tail, FISH[RIDERS[k]], k)


def plaster(b, rig):
    """11 x 4 m. It holds the first crack until frame 60, then one end lets go, and on frame 82 it flies off into the lake."""
    L, W, n = 11.6, 4.1, 28; v, s = PLASTER; F = frame(v, s) @ Matrix.Rotation(radians(13), 3, 'Z'); F = Matrix((F.col[0] * -1, F.col[1] * -1, F.col[2])).transposed(); o = on(v, s, .62)     # read from the lake: right is west, up is uphill... turned below
    F = Matrix((-frame(v, s).col[0], frame(v, s).col[1], frame(v, s).col[2])).transposed(); F = Matrix((F.col[0], F.col[2].cross(F.col[0]), F.col[2])).transposed() @ Matrix.Rotation(radians(-12), 3, 'Z')
    seg = L / 4; names = ['plaster_%d' % (i + 1) for i in range(4)]
    def chain(f):
        """Place and turn of the four quarters. The first one sticks longest."""
        shake = .10 * sin(f * 1.9) * smooth(10, 60, f) * (f < 82); lift = keys([(1, 0), (12, .02), (40, .10), (60, .22), (72, .95), (80, 1.35), (86, .5), (109, .35)], f); wave = .30 * smooth(58, 72, f) * sin(f * .8); out = []
        M = Matrix.Translation(o) @ F.to_4x4() @ Matrix.Translation((-L / 2, 0, 0))
        if f > 82:
            t = (f - 82) / FPS; M = Matrix.Translation(V((20, 30, 6)) * t - Z * 17 * t * t) @ Matrix.Translation(o) @ Matrix.Rotation(t * 4.2, 4, 'X') @ Matrix.Rotation(t * 2.2, 4, 'Z') @ Matrix.Translation(-o) @ M
        for i in range(4):
            a = 0 if i == 0 else -(lift * (.35 + .3 * i) + wave * i * .4 + shake * i * .3) * .8; M = M @ Matrix.Rotation(a, 4, 'Y'); out.append(M.copy()); M = M @ Matrix.Translation((seg, 0, 0))
        return out
    rest = [Matrix.Translation(o) @ F.to_4x4() @ Matrix.Translation((-L / 2 + seg * i, 0, 0)) for i in range(4)]
    for i, nme in enumerate(names):
        def move(f, i=i):
            m = chain(min(f, 108))[i]; gone = f >= 108; return m.translation, (m @ rest[i].inverted()).to_3x3(), .001 if gone else 1
        rig.bone(nme, rest[i].translation, None, move)
    def share(x):
        u = max(0, min(3.999, (x + L / 2) / seg)); i = int(u); t = u - i
        if t < .25 and i: k = .5 + 2 * t; return {names[i - 1]: 1 - k, names[i]: k}
        if t > .75 and i < 3: k = 2 * (t - .75); return {names[i]: 1 - k, names[i + 1]: k}
        return {names[i]: 1.}
    at = lambda x, y, z: o + F @ V((x, y, z)); half = lambda x: W / 2 * sqrt(max(.0, 1 - max(0, (abs(x) - (L / 2 - W / 2)) / (W / 2)) ** 2.6)); b.mat = 'Burst paint'
    xs = [-L / 2 + L * i / n for i in range(n + 1)]; ys = [-1, -.94, -.5, 0, .5, .94, 1]
    def sheet(xs, half, z0, z1, colour):
        rows = []; ws = []
        for x in xs:
            h = max(.12, half(x)); a = [at(x, h * y, z1 - (.07 if abs(y) == 1 else 0)) for y in ys]; c = [at(x, h * y, z0) for y in ys[::-1]]; rows.append(a + c); ws += [share(x)] * 14
        b.grid(rows, colour, True, True, True, ws)
    sheet(xs, half, -.05, .12, lambda i, j: shade('f0b27a', .92 + .1 * ((i * 7 + j * 3) % 5) / 5) if j < 6 else 'c98a58'); sheet([-2.35 + 4.7 * i / 12 for i in range(13)], lambda x: 1.62, .08, .30, lambda i, j: 'fff6e4' if j < 6 else 'e6d8bd')
    for x in [q for a in (-1, 1) for q in (a * 3.0, a * 3.75, a * 4.5)]:
        for y in (-.95, 0, .95):
            if abs(y) < half(x) - .4: b.add([at(x + .15 * cos(tau * k / 8), y + .15 * sin(tau * k / 8), .155) for k in range(8)], [tuple(range(8))], 'a8693c', False, [share(x)] * 8, False)
    for words, size, up, colour in (('TEMPORARY FIX', .60, .62, 'c93a22'), ('1974', 1.55, -.45, '24303a')):
        k0 = len(b.v); b.text(words, lambda u, w, d: at(u, w + up, .335 + d), size, colour, .03, 1.05)
        for q in range(k0, len(b.v)): b.w[q] = share((F.inverted() @ (b.v[q] - o)).x)


def leak(col, arm=None):
    b = Mesh(); rig = Rig(); lim = lambda v, s: -45.5 < s < 12.5 and abs(v) < 74; v, s = PLASTER
    # two long ones run away from the plaster, others climb from them to the road and cross it. All of them get faster
    east = crack(b, rig, 'crack_e', (v + 2, s), 6, 52, 1.5, 11, 3, .55, lim, h=.26); west = crack(b, rig, 'crack_w', (v - 2, s), 184, 76, 1.7, 12, 6, .82, lim, h=.26)
    crack(b, rig, 'crack_m', (v - 3.2, s + .1), 0, 5.4, 1.7, 5, 1, .6, lambda q, s: q < v + 3.4, turn=20, taper=False, forks=False, h=.25)         # under the plaster, seen when it is gone
    up = lambda log, q: min(log, key=lambda p: abs(p[0].x - q))
    for i, (log, q, a, n, w, sp) in enumerate(((east, 24, 72, 34, 1.15, .75), (east, 40, 100, 30, 1.0, .9), (east, 58, 60, 30, 1.0, 1.5), (west, 2, 100, 42, 1.35, .85), (west, -16, 76, 34, 1.15, .95), (west, -30, 112, 36, 1.1, 1.1), (west, -47, 80, 32, 1.0, 1.6), (west, -58, 120, 24, .9, 1.7), (east, 30, -70, 15, .8, .7), (west, -9, -104, 16, .9, .8), (west, -38, -66, 14, .8, .9))):
        p, f = up(log, q); crack(b, rig, 'crack_%d' % (i + 1), p, a, n, w, 60 + i, f + 1, sp, lim, h=.25)
    for k, spec in enumerate(JETS): jet(b, rig, k, spec)
    plaster(b, rig)
    if arm: return b.make('DamLeak_LOD%d' % LEVEL, arm, col)
    arm = rig.build('DamLeak_Rig', col); o = b.make('DamLeak_Mesh', arm, col); rig.clip('DamLeak_Run', LEAK_END); rig.clip('DamLeak_Loop', LEAK_LOOP + 1, LEAK_END - 1); return arm, o
