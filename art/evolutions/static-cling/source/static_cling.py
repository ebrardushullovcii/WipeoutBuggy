"""Static Cling, the mini evolution of the lightning link. The cat has been through the dryer, and now everybody sticks to her.

FluffCat    the cat on the car, a ball of fur
ClingLine   two metres of washing line made of lightning, in the four link colours
ClingPeg    a clothes peg that bites
OddSock     there is always one left over
"""
BALL = V((0, .10, .50)); HEAD = V((0, -.17, .57)); NECK = V((0, -.02, .50))
# position, radius and colour of the four balloons, one per linked tower like on the old cat
BALLOONS = {1: (V((.385, .02, .84)), .150, 'ball1'), 2: (V((-.385, .02, .81)), .148, 'ball3'), 3: (V((-.175, .20, 1.06)), .138, 'ball2'), 4: (V((.215, .21, 1.05)), .134, 'ball4')}
LINKS = {1: 'ball1', 2: 'ball3', 3: 'ball2', 4: 'ball4'}
TAIL = [V((0, .42, .48)), V((0, .53, .70)), V((0, .39, .90)), V((0, .53, 1.10)), V((0, .44, 1.36))]
PAWS = {'FL': (V((.150, -.27, .27)), V((.20, -1, -.10))), 'FR': (V((-.150, -.27, .27)), V((-.20, -1, -.10))),
        'BL': (V((.265, -.13, .19)), V((.80, -.62, -.12))), 'BR': (V((-.265, -.13, .19)), V((-.80, -.62, -.12)))}
SOCK = V((-.375, -.13, .47))


def sock_shape(b, k=1, art='sock'):
    """A sock along -Z from its cuff at the origin, toe towards +X. k is its length in metres."""
    path = [(0, 0, -.12), (0, 0, -.12), (0, 0, 0), (0, 0, -.10), (.005, 0, -.30), (.01, 0, -.50), (.035, 0, -.66), (.13, 0, -.77), (.27, 0, -.81), (.37, 0, -.80)]
    size = [(.001, .001), (.120, .062), (.145, .080), (.138, .074), (.122, .066), (.120, .070), (.138, .078), (.128, .078), (.108, .070), (.080, .052)]
    # the first two rows are the dark inside of the cuff
    b.tube([V(p) * k for p in path[:3]], [(x * k, y * k) for x, y in size[:3]], 'pegdk', 14, up=Y, cap=False)
    pts = catmull([V(p) * k for p in path[2:]], 3); rad = [(q.x * k, q.y * k) for q in catmull([V((*a, 0)) for a in size[2:]], 3)]
    end = pts[-1] + V((.040, 0, .004)) * k; b.tube(pts + [end, end + V((.022, 0, .004)) * k], rad + [(rad[-1][0] * .66, rad[-1][1] * .66), (.0, .0)], art, 14, up=Y, uv=lambda u, v: (u, 1 - v))
    b.tube([(.150 * k * cos(t), .084 * k * sin(t), -.012 * k) for t in (tau * i / 16 for i in range(16))], .020 * k, 'red', 6, up=Z, closed=True)


def balloon(b, p, r, colour, away):
    prof = [(0, -1.16), (.10, -1.12), (.34, -1.0), (.66, -.74), (.91, -.36), (1, .06), (.92, .46), (.66, .78), (.34, .95), (0, 1)]
    b.on(aim(p, away, Y)); b.lathe([(q.x * r, q.y * r) for q in catmull([V((*a, 0)) for a in prof], 2)], colour, 20)
    b.ball((-.42 * r, -.45 * r, .55 * r), (.20 * r, .12 * r, .26 * r), 'white', 8, 5, rot=(-30, -35, 20)); b.M = b.stack.pop()
    k = p - away * 1.10 * r; b.lathe([(.008, .02), (.012, .0), (.034, -.026), (0, -.014)], colour, 9, aim(k, away, Y))


def fluff_cat():
    # origin: middle of the cushion, like the old cat. Faces -Y
    root = empty('FluffCat')
    bones = {'root': ((0, 0, 0), (0, 0, .1), None), 'body': ((0, .10, .14), (0, .10, .50), 'root'), 'fluff': (BALL, BALL + Z * .2, 'body'), 'head': (NECK, NECK + Z * .3, 'body'),
             'ears': ((0, -.10, .74), (0, -.10, .86), 'head'), 'lids': ((0, -.30, .62), (0, -.36, .62), 'head'), 'brows': ((0, -.31, .71), (0, -.36, .71), 'head'), 'whisk': ((0, -.32, .54), (0, -.38, .54), 'head'),
             'sock': (SOCK, SOCK - Z * .2, 'body')}
    for n, (p, d) in PAWS.items(): bones['paw.' + n] = (p, p + d.normalized() * .15, 'body')
    for i in range(4): bones['tail.%d' % (i + 1)] = (TAIL[i], TAIL[i + 1], 'tail.%d' % i if i else 'body')
    for i, (p, r, c) in BALLOONS.items(): bones['ball.%d' % i] = (p, p + Z * .1, 'body')
    rig = armature('FluffCat_Rig', bones, root); b = B(); b.bone = 'root'

    # the same good cushion with its gold cord. It has seen better days
    b.ball((0, .04, .070), (.300, .300, .075), 'coral', 24, 8, k=.55, phase=.5)
    b.tube([(.262 * copysign(abs(sin(t)) ** .62, sin(t)), .04 - .262 * copysign(abs(cos(t)) ** .62, cos(t)), .070) for t in (tau * i / 28 for i in range(28))], .014, 'gold', 6, up=Z, closed=True)
    for sx in (-1, 1):
        for sy in (-1, 1): p = V((sx * .260, .04 + sy * .260, .070)); b.ball(p, .020, 'gold', 8, 5); b.tube([p, p + V((sx * .030, sy * .030, -.050))], [.012, .022], 'gold', 7)

    # one big ball of fur. Long tufts, light at the front where the face is
    b.bone = 'fluff'; b.ball(BALL, (.345, .325, .345), 'furry', 22, 14, uv=lambda u, v: (u * 2 % 1.0001, v * .9))
    face = lambda d: d.y < -.58 and abs(d.x) < .62 and -.42 < d.z < .62
    spikes(b, BALL, (.345, .325, .345), 236, .165, .055, ('fur', 'furlt', 'fur', 'furdk', 'fur'), lambda d: not face(d) and d.z > -.86, (0, 0, .10), 7, 4)
    # a ruff of white fur around the face
    q = random.Random(3)
    for i in range(26):
        a = tau * i / 26; p = HEAD + V((.205 * cos(a), .015, .185 * sin(a))); o = V((cos(a), -.62, sin(a) + .05)).normalized(); l = .125 * q.uniform(.85, 1.2)
        b.tube([p - o * .03, p + o * l * .5, p + o * l], [.040, .026, .002], ('furlt', 'fur')[i % 2], 5, cap=False)

    # the face: the same cat, but wide awake
    b.bone = 'head'; b.ball(HEAD, (.200, .165, .172), 'furry', 20, 12, uv=lambda u, v: (u, v * .9))
    for s in (-1, 1): b.ball((s * .050, -.318, .520), (.064, .046, .046), 'furlt', 12, 7)
    b.tube([(-.015, -.352, .560), (.015, -.352, .560)], [.015, .015], 'nose', 8, ends=True); b.ball((0, -.354, .549), (.014, .011, .015), 'nose', 8, 5)
    for s in (-1, 1):
        b.eye((s * .086, -.300, .630), (.078, .080), (s * .22, -1, .05), look=(-s * .02, 0), art='cateye', n=20, flat=.52, rim='furdk')
        b.tube([(0, -.362, .530), (0, -.362, .510), (s * .032, -.354, .492), (s * .062, -.334, .476)], [.0055, .0062, .0065, .004], 'ink', 6, sm=2, ends=True)
        b.tube([(s * .042, -.350, .496), (s * .045, -.355, .458)], [.012, .001], 'tooth', 6)
    b.bone = 'whisk'
    for s in (-1, 1):
        for k in range(3): b.tube([(s * .085, -.340, .524 - .013 * k), (s * .200, -.390, .550 - .036 * k), (s * .330, -.400, .600 - .070 * k)], [.0050, .0042, .0012], 'white', 4, sm=2)
    b.bone = 'ears'
    for s in (-1, 1):
        b.tube([(s * .125, -.115, .690), (s * .165, -.125, .800), (s * .195, -.130, .910)], [(.066, .028), (.045, .021), (.004, .004)], 'fur', 10, up=Y, sm=2, ends=True)
        b.tube([(s * .130, -.140, .710), (s * .164, -.145, .795), (s * .187, -.143, .870)], [(.038, .012), (.025, .009), (.002, .002)], 'nose', 8, up=Y, sm=2, ends=True)
    b.bone = 'lids'
    for s in (-1, 1): b.lid((s * .086, -.300, .630), (.081, .083), (s * .22, -1, .05), (0, 0, 1), 'furdk', .62, roll=-s * 10, flat=.60)
    b.bone = 'brows'
    for s in (-1, 1): b.tube([(s * .030, -.338, .706), (s * .088, -.345, .742), (s * .152, -.300, .740)], [(.011, .014), (.013, .020), (.004, .006)], 'furlt', 7, sm=2, ends=True)

    # four stiff little legs that no longer reach the cushion
    for n, (p, d) in PAWS.items():
        b.bone = 'paw.' + n; d = d.normalized(); e = p + d * .150; b.tube([p - d * .05, p + d * .07, e], [.052, .046, .044], 'fur', 10, ends=True)
        with b.on(aim(e, d)):
            b.ball((0, 0, .018), (.060, .054, .042), 'furlt', 11, 6); b.ball((0, -.006, .054), (.026, .022, .012), 'nose', 8, 4)
            for k in range(4): a = radians(-58 + 38.7 * k); b.tube([(.040 * sin(a), .036 * cos(a), .034), (.074 * sin(a), .066 * cos(a), .048)], [.021, .016], 'furlt', 7, ends=True); b.ball((.056 * sin(a), .050 * cos(a), .060), (.011, .011, .007), 'nose', 6, 3)

    # the tail: the same bolt, but a bottle brush. The peg on its tip was an accident
    for i in range(4):
        b.bone = 'tail.%d' % (i + 1); p, q_ = TAIL[i], TAIL[i + 1]; d = (q_ - p).normalized()
        b.tube([p - d * .014, q_ + d * .014], [.056 - .004 * i, .054 - .004 * i] if i < 3 else [.042, .012], 'fur', 9, ends=i < 3)
        for k in range(12):
            t = (k + .4) / 12; a = k * 2.4 + i; u = d.orthogonal().normalized(); w = d.cross(u); o = (u * cos(a) + w * sin(a) + d * .30).normalized(); c = p.lerp(q_, t); l = .145 * (1 if i < 3 else 1 - .45 * t)
            b.tube([c, c + o * l * .55, c + o * l], [.034, .021, .001], ('fur', 'furlt', 'furdk')[k % 3], 5, cap=False)
    b.bone = 'tail.4'
    with b.on(T(TAIL[4] + V((0, -.02, .07)), (0, 24, 90), .26)): peg_half(b, 1, False); peg_half(b, -1, False); peg_spring(b)

    # somebody's sock. She has given up trying to shake it off
    b.bone = 'sock'
    with b.on(T(SOCK + V((-.05, -.05, .19)), (0, 14, 205))): sock_shape(b, .40)
    b.make('FluffCat_Mesh', None, rig=rig, sharp=80)

    b = B(); b.bone = 'root'; M = T((0, -.350, .100), (-16, 0, 0)); b.box((.300, .022, .206), 'yellow', .010, M, 2)
    b.prism([(-.144, -.098), (.144, -.098), (.144, .098), (-.144, .098)], .006, 'tumble', 'yellow', .001, T((0, -.364, .100), (-16, 0, 0)) @ frame(X, Z, -Y), art=('tumble', -.144, -.098, .144, .098))
    b.make('FluffCat_Sign', root)
    for i, (p, r, c) in BALLOONS.items():
        b = B(); b.bone = 'ball.%d' % i; o = (p - BALL).normalized(); balloon(b, p, r, c, o); b.make('FluffCat_Balloon_%d' % i, None, rig=rig, sharp=60); empty('Cling_Spot_%d' % i, root, p + o * r * .9)

    # sparks that crawl over the fur
    b = B(); b.mat = 'hot'; q = random.Random(4)
    for i in range(9):
        z = 1 - 2 * (i + .8) / 10; a = i * 2.4 + .6; s = sqrt(1 - z * z); d = V((s * cos(a), s * sin(a), z)); b.bone = 'fluff'
        if d.y < -.6: continue
        u = d.orthogonal().normalized(); w = d.cross(u); t = q.uniform(0, tau); u, w = u * cos(t) + w * sin(t), w * cos(t) - u * sin(t); p = BALL + V((d.x * .345, d.y * .325, d.z * .345)) * 1.28
        b.tube([p + u * (k - 2) * .060 + w * (.034 if k % 2 else -.034) - d * .012 * (k - 2) ** 2 for k in range(5)], [.002, .011, .013, .011, .002], 'halo' if i % 2 else 'bolt', 4)
    b.make('FluffCat_Sparks', None, rig=rig, sharp=30)

    def pose_(puff=1, bob=0, sway=(0, 0), hd=(0, 0, 0), hb=0, ear=0, lid=0, brow=0, wh=0, tail=(0,) * 4, yaw_=(0,) * 4, paw=(0,) * 4, bl=None, size=1, sock=0, j=0):
        D = {'root': I4}; C = V((0, .10, .14)); D['body'] = P = Matrix.Translation((j, 0, bob)) @ about(C, E3(sway[0], sway[1], 0), (0, 0, 0), size)
        D['fluff'] = P @ about(BALL, None, (0, 0, 0), puff); D['head'] = H = P @ about(NECK, E3(*hd), (0, -.32 * (puff - 1), hb)); D['ears'] = H @ about((0, -.12, .72), E3(ear, 0, 0))
        D['lids'] = H @ about((0, -.300, .630), E3(lid, 0, 0)); D['brows'] = H @ Matrix.Translation((0, 0, brow)); D['whisk'] = H @ about((0, -.340, .52), E3(wh, 0, 0))
        for k, (n, (p, d)) in enumerate(PAWS.items()): D['paw.' + n] = P @ about(p, E3(paw[k], 0, paw[k] * .5), d.normalized() * .30 * (puff - 1))
        for i in range(4): D['tail.%d' % (i + 1)] = (D['tail.%d' % i] if i else P @ Matrix.Translation((0, .30 * (puff - 1), 0))) @ about(TAIL[i], E3(tail[i], 0, yaw_[i]))
        for i, (p, r, c) in BALLOONS.items():
            o = (p - BALL).normalized(); s, a = bl[i - 1] if bl else (0, 0); D['ball.%d' % i] = P @ Matrix.Translation(o * .36 * (puff - 1) + o.cross(Y).normalized() * s) @ about(p, E3(a, a * .6, a))
        D['sock'] = P @ about(SOCK, E3(0, sock, sock * .5), V((-.32, -.1, 0)) * (puff - 1)); return D

    def grumble(f):
        # nobody to shock. Breathes, crackles, and one ear twitches at every crackle. The sock swings
        a = tau * (f - 1) / 72; tw = max(0, sin(9 * a)) ** 3 * (sin(a) > 0)
        return pose_(1 + .018 * sin(2 * a), .006 * sin(2 * a), (1.2 * sin(2 * a), 1.6 * sin(a)), (2 * sin(2 * a), 3 * sin(a), 12 * sin(a - .4)), 0, -10 * tw, 6 + 26 * max(0, sin(2 * a + 1)) ** 8, -.006 * sin(a), 5 * sin(6 * a),
                     (3 * sin(2 * a), 4 * sin(2 * a + 1), 5 * sin(2 * a + 2), 12 * sin(4 * a)), (0, 0, 5 * sin(a), 12 * sin(3 * a)), [6 * sin(2 * a + k) for k in range(4)], [(.012 * sin(a + i), 6 * sin(3 * a + i)) for i in range(4)], 1, 7 * sin(3 * a))

    def zap(f):
        # everybody hangs on, and every hair knows it
        a = tau * (f - 1) / 12; j = sin(5 * a); k = .5 + .5 * cos(a)
        return pose_(1.05 + .05 * k + .018 * sin(6 * a), .020 + .012 * abs(j), (0, 2 * j), (-5 + 3 * sin(6 * a), 2 * j, 2.5 * j), .012, 12 + 5 * j, -22, .020, 10 * j, (-6 + 3 * j, 5 * j, -6 * j, 8 * j), (5 * j, -6 * j, 7 * j, -9 * j),
                     [-10 + 7 * sin(6 * a + 2 * i) for i in range(4)], [(.010 * sin(6 * a + i), 6 * sin(6 * a + 2 * i)) for i in range(4)], 1, 9 * sin(4 * a), .004 * j)

    def puff(f):
        # the moment it happens: a normal cat for a blink, then POOF
        t = f - 1; size = ease([(0, .62), (4, .56), (8, 1.16), (12, .95), (16, 1.03), (24, 1)], t); pf = ease([(0, .74), (4, .70), (8, 1.16), (12, .97), (24, 1)], t); a = tau * t / 24
        return pose_(pf, .16 * max(0, sin(pi * (t - 4) / 9)) if 4 < t < 13 else 0, (0, 6 * sin(2 * a) * (1 - t / 24)), (ease([(0, 8), (4, 14), (9, -12), (24, 0)], t), 0, 0), 0, ease([(0, 0), (8, 20), (24, 0)], t), ease([(0, 40), (4, 60), (8, -30), (24, 6)], t), ease([(0, -.01), (8, .03), (24, 0)], t),
                     0, (ease([(0, 14), (8, -14), (24, 0)], t),) * 4, (0,) * 4, [ease([(0, 0), (8, -26), (24, 0)], t)] * 4, None, size, ease([(0, 0), (9, 30), (15, -14), (24, 0)], t))
    absclip(rig, 'Fluff_Puff', 25, puff); absclip(rig, 'Fluff_Zap', 13, zap); absclip(rig, 'Fluff_Grumble', 73, grumble)
    return root


def cling_line():
    # two metres along -Y, end to end like the old lightning. It turns like a rope, so the line hums from the cat to the tower
    root = empty('ClingLine'); all_ = []
    for c, colour in LINKS.items():
        b = B(); b.mat = 'hot'; q = random.Random(c); b.tube([(0, -2 * i / 8, 0) for i in range(9)], [.050, .062] * 4 + [.050], 'bolt', 7)
        b.mat = 'glow'; n = 16
        for k in (0, 1): b.tube([(.115 * cos(2 * tau * i / n + pi * k), -2 * i / n, .115 * sin(2 * tau * i / n + pi * k)) for i in range(n + 1)], .058, colour, 6, up=X, cap=False)
        for i in range(4):
            # short sparks, always in pairs, so half a turn looks the same again
            y, a, l = -.25 - .5 * i, q.uniform(0, tau), q.uniform(.24, .34)
            for k in (0, 1):
                d = V((cos(a + pi * k), 0, sin(a + pi * k))); u = d.cross(Y) * (-1) ** i; p = V((0, y, 0)) + d * .10; b.mat = 'hot' if i % 2 else 'glow'
                b.tube([p, p + d * l * .35 + u * .05 - Y * .04, p + d * l * .60 - u * .04, p + d * l], [.034, .028, .020, .002], 'bolt' if i % 2 else colour, 5)
        o = b.make('ClingLine_%d' % c, root, sharp=40); o.rotation_mode = 'XYZ'; all_.append(o)

    def hum(f):
        for o in all_: o.rotation_euler = (0, pi * (f - 1) / 12, 0)
    clip(all_, 'Line_Hum', 13, hum, 1); linear('Line_Hum'); return root


PIVOT = V((0, 0, -.50))


def peg_half(b, s, full=True):
    """One wooden half of a peg, seen from the side: handle at the top, teeth at the bottom. s: +1 or -1, its side of the middle."""
    out = [(.030, -.50), (.062, -.42), (.150, -.13), (.215, -.10), (.275, -.13), (.262, -.30), (.228, -.55), (.215, -.80), (.190, -.95), (.120, -1.08), (.050, -1.10), (.018, -1.06), (.020, -1.00), (.095, -.93), (.100, -.86), (.030, -.78), (.022, -.62)]
    b.prism([(s * x, z) for x, z in out], .30, 'peg', 'peg', .018, frame(X, Z, -Y))
    # dark notches on the handle, so a thumb would find a hold
    for z in (-.18, -.25, -.32): b.box((.030, .24, .020), 'pegdk', .006, T((s * (.268 + (z + .13) * .10), 0, z), (0, s * 6, 0)), 1)


def peg_spring(b):
    # a fat steel coil in the middle, one leg around each half
    b.lathe([(.040, -.20), (.092, -.20), (.092, .20), (.040, .20)], 'steel', 14, T(PIVOT, (90, 0, 0)))
    for i in range(5): b.ring((0, 0, -.16 + .08 * i), .098, .026, 'chrome', 16, 6, T(PIVOT, (90, 0, 0)))
    for s in (-1, 1): b.tube([(0, s * .175, -.40), (s * .12, s * .185, -.42), (s * .235, s * .178, -.56), (s * .262, s * .10, -.60), (s * .252, -s * .02, -.60)], .023, 'chrome', 7, sm=2, ends=True)


def cling_peg():
    # origin: on the line. The peg hangs below it and bites whatever is at Peg_Grip. Its face looks along -Y, the game turns that to the camera
    root = empty('ClingPeg')
    rig = armature('Peg_Rig', {'root': ((0, 0, 0), (0, 0, .2), None), 'swing': ((0, 0, 0), (0, 0, -.4), 'root'), 'jaw.L': (PIVOT, PIVOT + V((.1, 0, -.5)), 'swing'), 'jaw.R': (PIVOT, PIVOT + V((-.1, 0, -.5)), 'swing'), 'lids': (PIVOT + V((0, -.2, .1)), PIVOT + V((0, -.3, .1)), 'swing')}, root)
    b = B()
    for s, n in ((1, 'jaw.L'), (-1, 'jaw.R')):
        b.bone = n; peg_half(b, s)
        # pointed teeth, those of one half between those of the other
        for z in ((-.800, -.900, -1.000) if s > 0 else (-.850, -.950)):
            for y in (-.075, .075): b.tube([(s * .090, y, z), (s * .004, y, z - .006)], [.036, .004], 'tooth', 6)
    b.bone = 'swing'; peg_spring(b)
    # the hook: from the coil up between the handles and once around the line
    b.tube([(0, 0, -.44), (0, 0, -.30), (.012, 0, -.20)] + [(.125 * sin(t), 0, .02 - .150 * cos(t)) for t in (radians(a) for a in range(20, 321, 30))], .030, 'gold', 8, up=Y, sm=2, ends=True)
    for s in (-1, 1): b.eye((s * .105, -.190, -.395), (.088, .088), (s * .10, -1, .06), look=(-s * .10, -.22), art='eyemad', n=16, flat=.55, rim='ink')
    b.bone = 'lids'
    for s in (-1, 1): b.lid((s * .105, -.190, -.395), (.092, .092), (s * .10, -1, .06), (0, 0, 1), 'pegdk', .34, roll=s * 20, flat=.60)
    b.make('Peg_Mesh', None, rig=rig, sharp=50)
    # a ribbon in the colour of the link, so you see whose washing this is
    for c, colour in LINKS.items():
        b = B(); b.bone = 'swing'
        for s in (-1, 1): b.tube([(0, -.02, -.235), (s * .11, -.03, -.155), (s * .20, -.03, -.200), (s * .11, -.03, -.265), (0, -.02, -.235)], [(.030, .016), (.062, .030), (.070, .030), (.052, .026), (.030, .016)], colour, 8, up=Y, sm=2)
        b.ball((0, -.035, -.235), (.048, .040, .048), colour, 10, 6); b.make('Peg_Bow_%d' % c, None, rig=rig, sharp=60)
    e = empty('Peg_Grip', None, size=.12); e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = 'swing'; e.matrix_world = Matrix.Translation((0, 0, -1.02))

    def pose_(gape=0, sw=(0, 0, 0), lid=0, up=0, k=1):
        D = {'root': I4}; D['swing'] = P = about((0, 0, 0), E3(*sw), (0, 0, up), k)
        for s, n in ((1, 'jaw.L'), (-1, 'jaw.R')): D[n] = P @ about(PIVOT, E3(0, -s * gape, 0))
        D['lids'] = P @ about(PIVOT + V((0, -.19, .105)), E3(lid, 0, 0)); return D

    def snap(f):
        # drops onto the line, opens wide and bites on frame 7
        t = f - 1; return pose_(ease([(0, 6), (4, 25), (5, 25), (6, 0), (8, 5), (10, 2), (12, 3)], t), (0, 9 * sin(t * 1.1) * (1 - t / 12), 0), ease([(0, -20), (4, -34), (6, 26), (12, 0)], t), ease([(0, .7), (4, -.05), (6, .05), (12, 0)], t), ease([(0, .1), (4, 1.08), (6, 1)], t))

    def hold(f):
        # swings with its catch, teeth clenched, and gives it a shake twice per loop
        a = tau * (f - 1) / 48; sh = max(0, sin(2 * a)) ** 6 * sin(24 * a); return pose_(3 + .8 * sin(2 * a), (3 * sin(a + 1), 8 * sin(a) + 3 * sh, 4 * sin(a)), 8 * sin(2 * a))

    def let_go(f):
        # the lightning is gone: opens on frame 3, so everybody drops, and fades out
        t = f - 1; return pose_(ease([(0, 3), (2, 27), (12, 20)], t), (0, 12 * sin(t * .9) * (1 - t / 12), 0), ease([(0, 0), (2, -34), (12, -20)], t), .10 * sin(pi * min(1, t / 6)), ease([(0, 1), (6, 1.05), (12, .02)], t))
    absclip(rig, 'Peg_Snap', 13, snap); absclip(rig, 'Peg_Let_Go', 13, let_go); absclip(rig, 'Peg_Hold', 49, hold); return root


def odd_sock():
    # hangs on the line between the surfers, on the same peg as they do. Origin: where the peg holds it
    root = empty('OddSock'); rig = armature('Sock_Rig', {'root': ((0, 0, 0), (0, 0, .1), None), 'leg': ((0, 0, 0), (0, 0, -.45), 'root'), 'foot': ((0, 0, -.62), (.3, 0, -.8), 'leg')}, root)
    b = B(); v0 = len(b.v); b.bone = 'leg'; sock_shape(b, 1.25)
    for i in range(v0, len(b.v)): z = b.v[i].z / 1.25; k = smoothstep(-.35, -.75, z); b.w[i] = {'leg': 1 - k, 'foot': k}
    # it is not even clean
    b.bone = 'foot'; b.box((.17, .012, .15), 'aqua', .004, T((.175, -.098, -.965), (0, -14, 0)), 1); b.make('Sock_Mesh', None, rig=rig, sharp=60)

    def flap(f): a = tau * (f - 1) / 48; P = about((0, 0, 0), E3(5 * sin(a), 7 * sin(a - .5), 10 * sin(a))); return {'root': I4, 'leg': P, 'foot': P @ about((0, 0, -.75), E3(9 * sin(2 * a), 12 * sin(a - 1.4), 0))}
    absclip(rig, 'Sock_Flap', 49, flap); return root


FILE = 'static-cling'; LOOPS = ('Fluff_Zap', 'Fluff_Grumble', 'Line_Hum', 'Peg_Hold', 'Sock_Flap'); LIMIT = {'FluffCat_Mesh': 15000}
INSPECT = {'ClingLine': (2.5, 1, 1), 'ClingPeg': (-2, 0, 1.5), 'OddSock': (-3.5, 0, 1.5)}


def build(): collection('Static Cling'); return [fluff_cat(), cling_line(), cling_peg(), odd_sock()]


def level(n):
    """Every weapon has evolved from level 5, so all four links are there. n shows only the first n balloons, for fewer towers."""
    for i in LINKS:
        bpy.data.objects['FluffCat_Balloon_%d' % i].hide_render = i > n
