"""What the drain swallows. The company's seventh ferry, whose captain has seen this before, a pianist who plays on until the end, and three boots:
the lake floor is full of left ones, so this is where the right one was."""

exec(compile(open(KIT + '/critters.py', encoding='utf8').read().replace("'Burst paint'", "'Whirl paint'"), 'critters.py', 'exec'))


def ferry(b, bones):
    """10.5 m long, bow at -Y, the water at 0."""
    hull, body, tail = bones; b.bone = hull; b.mat = 'Whirl paint'; n = 14
    def beam(t): return 2.05 * (1 - max(0, -t - .15) ** 2.4 / .72 ** 1.0 * .80) * (1 - .10 * max(0, t - .5))
    def half(y): t = y / 5.25; return max(.16, 2.05 * (1 - (max(0, -t - .10) / .90) ** 2.3 * .93) * (1 - .22 * max(0, t - .55)))
    sheer = lambda y: 1.35 + .95 * (max(0, -y) / 5.25) ** 2 + .30 * (max(0, y) / 5.25) ** 2; ys = [-5.25 + 10.5 * i / n for i in range(n + 1)]
    levels = [(-1.15, .30), (-.85, .74), (-.25, .93), (.10, .97), (.62, 1.0), (.98, 1.02), (1., 1.04)]; bands = ['24404f', '24404f', 'fff1d8', 'e2562f', 'e2562f', 'ffc93a']
    def ring(y):
        h = half(y); z = lambda q: q if q < 0 else q * sheer(y); right = [V((h * k, y + (.35 * (1 - k) if y > 0 else -.35 * q * (y < -5)), z(q))) for q, k in levels]; return right + [V((-p.x, p.y, p.z)) for p in right[::-1]]
    m = len(levels); b.grid([ring(y) for y in ys], lambda i, j: bands[j] if j < m - 1 else 'c99f6d' if j == m - 1 else bands[2 * m - 2 - j] if j < 2 * m - 1 else '24404f', False, True, True)
    for k in (-1, 1):                           # railing and tyres
        b.tube([V((k * (half(y) - .06), y, sheer(y) + .62)) for y in ys[1:]], .065, 'fff1d8', 6)
        for y in ys[1::2]: b.tube([(k * (half(y) - .06), y, sheer(y) - .1), (k * (half(y) - .06), y, sheer(y) + .62)], .055, 'fff1d8', 5)
        for y in (-2.0, 3.6): b.tube([V((k * (half(y) * 1.03 + .10), y + .36 * cos(tau * q / 12), .55 + .36 * sin(tau * q / 12))) for q in range(13)], .13, '24303a', 6)
        b.text('UNSINKABLE 7', lambda u, w, d, k=k: V((k * (half(.9 + k * u) + .03 + d), .9 + k * u, .87 + w)), .62, 'fffaf0', .03, 1.06)
    b.box((0, 1.5, 2.25), (2.9, 4.6, 1.9), 'fff1d8', None, .16); b.box((0, 1.5, 3.28), (3.25, 5.0, .2), 'e2562f', None, .07); b.box((0, .1, 4.0), (2.3, 1.9, 1.35), 'fff1d8', None, .14); b.box((0, .1, 4.74), (2.65, 2.3, .18), '2f8f8a', None, .06)
    for k in (-1, 1):
        for y in (.0, 1.15, 2.3, 3.2): b.tube([(k * 1.44, y, 2.4), (k * 1.50, y, 2.4)], .37, 'ffc93a', 12, False); b.tube([(k * 1.46, y, 2.4), (k * 1.52, y, 2.4)], .26, '2c5468', 12, False)
        b.box((k * .52, -.87, 4.08), (.86, .06, .66), '2c5468', None, .03); b.box((k * 1.17, .1, 4.08), (.06, 1.2, .66), '2c5468', None, .03)
    b.tube([(0, 2.3, 3.3), (0, 2.42, 4.5), (0, 2.5, 5.2)], [.62, .60, .58], '24404f', 14, True); b.tube([(0, 2.36, 4.0), (0, 2.43, 4.6)], .66, 'ffc93a', 14, False); b.tube([(0, 2.5, 5.12), (0, 2.51, 5.3)], .68, 'e2562f', 14, False)
    for q in range(9): a0, a1 = tau * q / 9, tau * (q + .96) / 9; b.tube([V((.60 * cos(a), -.96, 3.0 + .0 + .42 * sin(a) - .55)) for a in np.linspace(a0, a1, 4)], .13, 'ff7a2f' if q % 2 else 'fff1d8', 7)
    b.tube([(0, 4.75, 1.6), (0, 4.95, 4.4)], .07, 'c99f6d', 6); b.add([V((x, 4.93 + y, z)) for x in (0, .06) for y, z in ((0, 4.35), (-.06, 3.35), (1.75, 3.5), (1.3, 3.85), (1.75, 4.2))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], 'ffc93a')
    b.box((0, 5.28, -.42), (.16, .55, 1.3), 'ffc93a', None, .05); b.tube([(0, 4.7, -.72), (0, PROP.y + .1, PROP.z)], .13, '24303a', 8); b.bone = 'ferry_prop'; b.ball(PROP, (.24, .30, .24), 'ffc93a', 10, 6)          # the propeller, still working
    for q in range(3):
        a = tau * q / 3; o, e = V((cos(a), 0, sin(a))), V((-sin(a), 0, cos(a))); c = [PROP + o * x + e * y + Y * y * .55 for x, y in ((.15, -.12), (.6, -.36), (.98, -.26), (1.06, .05), (.8, .34), (.15, .14))]; b.add([v + Y * .045 for v in c] + [v - Y * .045 for v in c], [tuple(range(6)), tuple(range(11, 5, -1))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], 'ffc93a')
    fish(b, Matrix.Translation(CAPTAIN) @ Matrix.Rotation(radians(-34), 4, 'X') @ Matrix.Scale(.74, 4), body, tail, FISH[1])          # the captain, on the bow
CAPTAIN, PROP = V((0, -2.75, 2.72)), V((0, 5.75, -.62))


def piano(b, bones):
    """A grand piano, 5 m long, keys at -Y. It floats with its legs in the air of nobody."""
    case, body, tail = bones; b.bone = case; b.mat = 'Whirl paint'; dark, red = '24303a', 'b8324a'
    line = [(-1.75, -1.5), (1.75, -1.5), (1.75, -.2), (1.62, .7), (1.15, 1.35), (.62, 1.9), (.30, 2.6), (-.25, 3.0), (-.95, 3.02), (-1.5, 2.7), (-1.75, 2.1)]; m = len(line); up = lambda z, k=1.: [V(((x + .1) * k - .1, (y - .7) * k + .7, z)) for x, y in line]
    b.grid([up(-.35, .94), up(-.25), up(.95), up(1.02, .97)], lambda i, j: (dark, 'c9414f', 'ffc93a')[i], False, True, True); b.grid([up(1.03, .90), up(1.05, .90)], 'd9a03a', False, True, True)
    for i in range(9): x = -1.35 + i * .30; b.tube([(x, -1.0, 1.09), (x + .05, 2.6 - max(0, x) * 1.35, 1.09)], .022, 'fff1d8', 4)
    b.box((0, -1.95, .55), (3.5, .95, .34), dark, None, .06); b.box((0, -1.50, .98), (3.5, .12, .55), dark, None, .04)
    for k in (-1, 1): b.box((k * 1.68, -1.95, .80), (.22, .98, .34), 'c9414f', None, .06)
    for i in range(16): b.box((-1.46 + i * .195, -2.02, .765), (.18, .74, .11), 'fffaf0', None, .02)
    for i in range(15):
        if i % 7 not in (2, 6): b.box((-1.36 + i * .195, -1.86, .84), (.11, .44, .10), '14202a', None, .02)
    L = Matrix.Translation((-1.75, 0, 1.04)) @ Matrix.Rotation(radians(-48), 4, 'Y') @ Matrix.Translation((1.75, 0, 0)); keep = b.M; b.M = keep @ L; b.grid([up(0), up(.12)], 'c9414f', False, True, True); b.M = keep; b.tube([(1.45, .1, 1.0), (.62, .1, 2.72)], .06, 'ffc93a', 6)
    for x, y in ((-1.35, -1.2), (1.35, -1.2), (-.7, 2.4)): b.tube([(x, y, -.3), (x, y, -1.5)], [.20, .12], dark, 8); b.ball((x, y, -1.6), .17, 'ffc93a', 8, 5)
    b.box((0, -3.25, .28), (1.9, .85, .22), 'ff4fa0', None, .09); b.tube([(-.8, -3.25, .2), (-.8, -2.1, -.1)], .09, dark, 6); b.tube([(.8, -3.25, .2), (.8, -2.1, -.1)], .09, dark, 6)
    fish(b, Matrix.Translation(PIANIST) @ Matrix.Rotation(pi, 4, 'Z') @ Matrix.Rotation(radians(-38), 4, 'X') @ Matrix.Scale(.72, 4), body, tail, FISH[2])
PIANIST = V((0, -3.15, 1.45))


def boot(b, bone, letter, colour):
    """A rubber boot, 3 m tall, toe at -Y."""
    b.bone = bone; b.mat = 'Whirl paint'; n = 16; dark = shade(colour, .6)
    ring = lambda y, z, w, h: [V((w * cos(tau * j / n), y + h * sin(tau * j / n), z)) for j in range(n)]
    leg = [ring(.12, -.82, .70, .74), ring(.10, -.45, .73, .78), ring(.12, 0, .70, .74), ring(.20, .45, .66, .70), ring(.25, .72, .67, .72), ring(.27, 1.4, .72, .76), ring(.25, 2.1, .80, .82), ring(.25, 2.3, .82, .84), ring(.25, 2.3, .70, .72), ring(.25, 1.5, .66, .68)]
    b.grid(leg, lambda i, j: colour if i < 5 else 'fff1d8' if i == 5 else colour if i < 8 else dark, True, True, True); b.tube([p + V((0, 0, .02)) for p in leg[7]] + [leg[7][0]], .12, 'fff1d8', 6)
    b.tube([(0, .1, -.32), (0, -.45, -.34), (0, -.95, -.40)], [.70, .72, .66], colour, n, True, .92, None, True)
    b.box((0, -.66, -.90), (1.42, 1.95, .30), '24303a', None, .12); b.box((0, .42, -.80), (1.22, .9, .5), '24303a', None, .12); b.tube([(-.35, .78, .62), (0, .92, .34), (.35, .78, .62)], .10, dark, 6)
    for k in (-1, 1): b.text(letter, lambda u, w, d, k=k: V((k * (.735 + d), .28 + k * u, 1.02 + w)), .95, 'fffaf0', .05)


# ---- the way they go. Each one comes up from the lake, goes round with the waves, over the rim and down the drain
SPOT = {'ferry': V((0, 38, 0)), 'piano': V((36, 8, 0)), 'boot_1': V((-36, 3.4, 0)), 'boot_2': V((-36, 0, 0)), 'boot_3': V((-36, -3.4, 0))}       # where they stand in the file at rest
START = {'ferry': 4 / 9, 'piano': 2 / 9, 'boot_1': 1 / 9, 'boot_2': 0., 'boot_3': 8 / 9}; PLACE = {'ferry': 0, 'piano': 2, 'boot_1': 3, 'boot_2': 4, 'boot_3': 5}          # how far along each one is on frame 1, and behind which wave
SIZE = {'ferry': 1.25, 'piano': 1.45}         # they stand in the file at size 1 and the clips make them bigger, so they can be read from the board
FAR = [(0, 45), (.35, 36.5), (.62, 27), (.76, 17), (.84, 8.5), (.885, 1.2), (1, .4)]
_q = np.linspace(0, 1, 1261); _far = np.convolve(np.pad(np.interp(_q, *zip(*FAR)), 40, 'edge'), np.ones(81) / 81, 'valid')


def trip(name, q, u, f=0):
    """Place and turn at q, 0 to 1 of the way, u loops after it came up. It keeps to the back of one wave, so no crest ever runs through it. f: frame of the emptying lake."""
    r = float(np.interp(q, _q, _far)); s = way_in(r); a = -((3.9 - tau * (s - u) + tau * PLACE[name]) / ARMS + turned(s)); p = V((r * cos(a), r * sin(a), 0)); e = 2.6 if name == 'ferry' else 1.6
    def h(x, y): d = max(3.2, hypot(x, y)); g = d / max(1e-6, hypot(x, y)); return max(height(x * g, y * g, u), 3.1 - .35 * abs(d - 26.5))          # and never sinks into the rim
    z = [h(p.x + x, p.y + y) for x, y in ((0, 0), (e, 0), (-e, 0), (0, e), (0, -e))]; p.z = z[0] * .4 + sum(z[1:]) * .15 + (emptying(s, f)[1] - level(s) if f else 0); n = V((z[2] - z[1], z[4] - z[3], 2 * e)).normalized(); n = (n + Z * .35).normalized()
    go = V((sin(a), -cos(a), 0)); go = (go - n * go.dot(n)).normalized(); R = Matrix(((-go).cross(n), -go, n)).transposed()
    end = smooth(.80, .885, q); wobble = Matrix.Rotation(.10 * sin(q * 95) * (1 - end), 3, 'Y') @ Matrix.Rotation(.07 * sin(q * 71 + 1) * (1 - end), 3, 'X'); R = R @ wobble
    if end:                                     # nose first, upright for a moment, and then down
        long_ = {'ferry': 4.4, 'piano': 2.4}.get(name, 1.); down = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(radians(83 + 5 * sin(q * 160)), 3, 'X'); R = R.to_quaternion().slerp(down.to_quaternion(), end).to_matrix(); p.z += (-5.2 + long_ - p.z) * end
    p.z -= smooth(.945, .995, q) * 13 + 9 * (1 - smooth(0, .035, q)); return p, R, max(.001, SIZE.get(name, 1.45) * min(1 - smooth(.985, .998, q), smooth(-.004, .006, q)))


def toy_rig(clip):
    rig = Rig()
    def pose(name, f):
        if clip == 'loop': q = ((f - 1) / TOYS + START[name]) % 1; return trip(name, q, q * TOYS / LOOP)
        q = (420 / TOYS + START[name]) % 1; t = (f - 1) / FPS; end = {'piano': 2.3, 'boot_1': 3.6, 'boot_2': 5., 'boot_3': 6.3, 'ferry': 9.4}[name]          # it takes over from frame 421 of the loop, and hurries more and more
        return trip(name, min(1, q + t / 21 + (1 - q - end / 21) * (t / end) ** 2), q * TOYS / LOOP + (f - 1) / LOOP, f)
    for name, at in SPOT.items():
        rig.bone(name, at, None, lambda f, n=name: pose(n, f))
    for name, place, tilt, turn, size, speed in (('ferry', CAPTAIN, -34, 0, .74, 9), ('piano', PIANIST, -38, 180, .72, 15)):
        M = Matrix.Rotation(radians(turn), 3, 'Z') @ Matrix.Rotation(radians(tilt), 3, 'X')
        for part, y in (('fish', 0.), ('tail', .5)):
            off = place + M @ V((0, y * size, 0))
            def move(f, n=name, off=off, part=part, M=M, speed=speed):
                p, R, s = pose(n, f); t = tau * speed * (f - 1) / (TOYS if clip == 'loop' else EMPTY) * 2; w = M @ (Matrix.Rotation(.55 * sin(t), 3, 'Z') if part == 'tail' else Matrix.Rotation(.10 * sin(2 * t), 3, 'X') @ Matrix.Rotation(.12 * sin(t), 3, 'Z')) @ M.transposed(); return p + R @ off * s, R @ w, s
            rig.bone('%s_%s' % (name, part), SPOT[name] + off, None, move)
    def spin(f): p, R, s = pose('ferry', f); return p + R @ PROP * s, R @ Matrix.Rotation(tau * (f - 1) / 21, 3, 'Y'), s
    rig.bone('ferry_prop', SPOT['ferry'] + PROP, None, spin); return rig


def toys(col, arm=None):
    b = Mesh()
    for name in SPOT:
        b.M = Matrix.Translation(SPOT[name])
        if name == 'ferry': ferry(b, ('ferry', 'ferry_fish', 'ferry_tail'))
        elif name == 'piano': piano(b, ('piano', 'piano_fish', 'piano_tail'))
        else: boot(b, name, 'R' if name == 'boot_2' else 'L', {'boot_1': 'ffb51f', 'boot_2': 'ff5a4a', 'boot_3': '3f8fd0'}[name])
    b.M = I4; loop, empty = toy_rig('loop'), toy_rig('empty'); arm = loop.build('PlugholeToys_Rig', col); o = b.make('PlugholeToys_Mesh', arm, col); loop.clip('Toys_Loop', TOYS + 1); empty.o = arm; empty.clip('Toys_Empty', EMPTY + 1); return arm, o
