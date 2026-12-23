"""Max's baby. Same seat, same 14 bones and same clips as the other nine.

A baby monitor with a tiny tie. His father is on MAX, he is still on MIN, but he has already started to motivate people. He doesn't shoot, so there is no shot."""
QUIFF, SHOULDER = V((0, .040, .705)), V((-.072, -.004, .385))   # what the hair turns around, and where the pointing arm starts
EYES = [(V((s * .056, -.070, .626)), (s * .16, -1, .06), s) for s in (-1, 1)]; FRONT = -.066; CABLE = V((.050, -.185, .395)); PLUG = V((.004, -.212, .474))


def rounded(w, h, r, n=3): return [(sx * (w / 2 - r) + r * cos(a), sz * (h / 2 - r) + r * sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in (radians(a0 + 90 * k / n) for k in range(n + 1))]


# ---- shapes

def torso(b):
    """A powder-blue romper with the nappy, belts and booties of the others. And the tie."""
    body(b, 'quilt', None, 'cream', 'bibmax', 'suitdark'); b.bone = 'body'; b.ring((0, .022, .398), (.098, .092), .013, 'white', 16, 5)
    for s, n in ((-1, 'R'), (1, 'L')): b.bone = 'foot.' + n; b.ball((s * .098, -.206, .220), (.040, .017, .053), 'orange', 11, 5)       # his father's soles
    b.bone = 'body'
    with b.on(T((0, -.1165, .337), (-14, 0, 0)) @ frame(X, Z, -Y)):
        b.prism([(-.012, .060), (.012, .060), (.025, .012), (0, -.012), (-.025, .012)], .010, 'tie', 'orange', .002, art=('tie', -.030, -.014, .030, .062), back=False)
        b.box((.032, .024, .019), 'coral', .005, T((0, .066, .002)), 1)


def arm(b, s, bone):
    """A quilted sleeve, a white cuff and a wooden hand. His right one hangs on `spin`: thumb up, or a finger at you."""
    b.bone = bone; p = lambda x, y, z: V((s * x, y, z)); b.tube([p(.066, .000, .388), p(.112, -.020, .384), p(.146, -.056, .398), p(.158, -.092, .424)], [.036, .036, .032, .029], 'quilt', 9, sm=2)
    d = (p(.158, -.092, .424) - p(.146, -.056, .398)).normalized(); w = p(.161, -.101, .431); b.ring((0, 0, 0), .025, .0105, 'white', 11, 5, M=aim(w, d)); h = w + d * .032; b.ball(h, (.026, .026, .025), 'handwood', 8, 5)
    if s < 0:       # a fist with the thumb up
        for k in range(3): b.ball(h + V((.012 - .001 * k, -.019, .011 - .012 * k)), (.015, .011, .0075), 'handwood', 6, 4)
        b.tube([h + V((0, -.002, .012)), h + V((-.002, -.003, .034)), h + V((-.007, .003, .053))], [.0115, .0110, .0085], 'handwood', 7, sm=2, ends=True)
    else:           # an open hand
        for k, a in enumerate((-32, -2, 28)): q = V((sin(radians(a)), -.35, cos(radians(a)))); b.tube([h + q * .012, h + q * .044], [.0100, .0088], 'handwood', 6, ends=True)
        b.tube([h + V((-.010, -.004, .002)), h + V((-.036, -.010, .010))], [.0098, .0085], 'handwood', 6, ends=True)


def head(b):
    """The monitor: a soft white case with his father's wooden face in it."""
    b.bone = 'head'; b.tube([(0, .030, .400), (0, .030, .470)], [.052, .060], 'suitdark', 12); b.box((.268, .170, .268), 'shell', .050, T((0, .030, .585)), 3)
    P = lambda y: T((0, y, .588)) @ frame(X, Z, -Y); b.prism(rounded(.232, .232, .046), .020, 'walnut', None, .005, P(-.054), back=False); b.prism(rounded(.206, .206, .036), .012, 'baffle', 'walnut', 0, P(-.0612), art=('baffle', -.106, -.106, .106, .106), back=False)
    b.ball((0, FRONT - .014, .578), (.0165, .0165, .0155), 'red', 7, 5)
    for s in (-1, 1):
        b.disc((s * .080, FRONT - .0025, .562), (0, -1, 0), .017, 'cheek', 11)
        b.lathe([(.030, 0), (.031, .010), (.026, .016), (.020, .017), (.018, .027), (0, .028)], ['suitdark', 'suitdark', 'gold', 'gold', 'gold'], 14, aim((s * .130, .020, .598), (s, 0, 0)))
    for k in range(4): b.box((.0125, .008, .0145), ('ledgreen', 'ledgreen', 'ledyellow', 'ledred')[k], .002, T((.0905, FRONT - .003, .492 + .0185 * k)), 1)          # how loud he is
    b.lathe([(.0125, 0), (.0125, .009), (.010, .012), (0, .012)], 'gold', 10, aim((-.090, FRONT, .513), (0, -1, 0))); b.box((.0035, .004, .010), 'ink', 0, T((-.090, FRONT - .0125, .518), (0, 0, 0)))
    b.prism(rounded(.150, .094, .012, 2), .006, 'label', 'navy', 0, T((0, .117, .590)) @ frame(-X, Z, Y), art=('label', -.075, -.047, .075, .047), back=False)


def face(b):
    b.bone = 'head'
    for c, d, s in EYES: b.eye(c, (.043, .049), d, look=(-s * .05, -.03), art='eyemax', n=14, flat=.58, rim='walnut', z=1.08)
    b.bone = 'lids'
    for c, d, s in EYES: b.lid(c, (.0445, .0505), d, (0, 0, 1), 'baffle', .50, roll=s * 6, flat=.70, n=13)
    b.bone = 'brows'
    for s in (-1, 1): b.tube([(s * .024, -.098, .688), (s * .050, -.104, .704), (s * .080, -.098, .698), (s * .102, -.084, .674)], [(.0085, .008), (.0145, .011), (.0135, .010), (.004, .004)], 'hair', 7, up=Y, sm=2, ends=True)


def mouth(b):
    """A small loudspeaker that already works."""
    F = frame(X, Z, -Y, (0, 0, .505)); b.bone = 'gun'; b.lathe([(.060, .060), (.058, .066), (.056, .100), (.059, .106)], ['gold', 'suitdark', 'suitdark'], 18, F, cap=False); b.ring((0, 0, .110), .0535, .0100, 'rubber', 18, 5, M=F); b.lathe([(.046, .112), (.048, .090)], 'rubber', 18, F, cap=False)
    b.box((.019, .010, .020), 'tooth', .004, T((-.008, -.111, .541)), 1); b.bone = 'jaw'; b.disc((0, -.093, .505), (0, -1, 0), .049, 'cone', 18, bulge=-.012)


def hair(b):
    """His father's hair, as far as he has any. It gets ahead of him. So does the aerial."""
    b.bone = 'hair'; b.ball((0, .036, .708), (.106, .070, .024), 'hair', 13, 5)
    for x, y, z, w, up in ((-.084, .052, .726, .019, .010), (-.080, .022, .730, .022, .020), (-.070, -.010, .728, .024, .030)):       # three combed locks, each one a bit prouder than the one behind it
        b.tube([(x, y, z - .008), (x + .050, y - .022, z + .014 + up * .4), (x + .108, y - .034, z + .012 + up), (x + .150, y - .030, z - .004 + up), (x + .160, y - .022, z + .016 + up)], [(w * .55, w * .6), (w, w), (w * 1.05, w), (w * .7, w * .7), (.003, .003)], 'hair', 7, up=Z, sm=2, ends=True)
    b.tube([(-.012, -.046, .738), (.010, -.078, .728), (.022, -.094, .706), (.010, -.100, .694), (-.002, -.098, .704), (.004, -.096, .712)], [.012, .0115, .0095, .0080, .0060, .0015], 'hair', 6, sm=2)        # one curl that never listens
    b.tube([(-.098, .074, .700), (-.102, .074, .728)], [.0150, .0125], 'suitdark', 9); b.tube([(-.102, .074, .726), (-.112, .076, .765), (-.120, .080, .800)], [.0066, .0060, .0055], 'chrome', 6, sm=2); b.ball((-.121, .080, .806), .0135, 'orange', 8, 5)


def pacifier_(b):
    """The pacifier is a microphone. It has never kept anybody quiet."""
    b.bone = 'paci'; p = MOUTH + V((0, .030, 0)); b.ball(p, (.047, .010, .035), 'orange', 16, 5, k=.8); b.ball(p + V((0, .020, 0)), (.017, .020, .016), 'cream', 7, 4)
    b.tube([p + V((0, -.004, 0)), p + V((0, -.020, 0))], [.0150, .0185], 'ink', 11); b.ring((0, 0, 0), .0195, .0048, 'gold', 12, 5, M=frame(X, Z, -Y, p + V((0, -.022, 0)))); b.ball(p + V((0, -.038, 0)), (.0255, .0235, .0255), 'chrome', 10, 6)
    b.bone = 'cord.1'; b.tube([RIBBON, (.064, -.150, .388), CABLE], [.0042] * 3, 'ink', 5, sm=2); b.bone = 'cord.2'; b.tube([CABLE, (.030, -.212, .425), PLUG], [.0042] * 3, 'ink', 5, sm=2); b.bone = 'body'; b.ball(RIBBON, (.013, .010, .012), 'gold', 6, 4)


# ---- moves

def monitor():
    rig = armature('Baby_Max_Rig', BONES); b = B(); torso(b); arm(b, 1, 'body'); arm(b, -1, 'spin'); head(b); face(b); mouth(b); hair(b); pacifier_(b); b.make('Baby_Max', None, rig=rig, sharp=55)

    def pose(tilt=0, sway=0, bob=0, squash=1, head=(0, 0, 0), headlift=0, headsize=1, gun=0, gunsize=1, cone=0, lids=0, brows=0, tip=0, hop=0, point=0, wag=0, left=0, right=0, paci=(0, 0, 0), paciturn=(0, 0, 0)):
        """cone: how far the loudspeaker comes out. tip and hop: the hair and the aerial. point: 0 the thumb is at rest, 1 the arm is up and shows it to everybody."""
        D = {'root': I4}; D['body'] = Matrix.Translation(BODY + Z * bob) @ E3(tilt, sway, 0).to_4x4() @ Matrix.Diagonal((1 / squash ** .5, 1 / squash ** .5, squash, 1)) @ Matrix.Translation(-BODY)
        D['head'] = H = D['body'] @ about(NECK, E3(*head), (0, 0, headlift), headsize); D['gun'] = G = H @ Matrix.Translation(SNOUT + V((0, gun, 0))) @ Matrix.Diagonal((gunsize, 2 - gunsize, gunsize, 1)) @ Matrix.Translation(-SNOUT)
        D['jaw'] = G @ Matrix.Translation((0, -cone, 0)); D['lids'] = H @ about(EYES[0][0] * V((0, 1, 1)), E3(lids, 0, 0)); D['brows'] = H @ about((0, -.10, .69), None, (0, -.3 * brows, brows))
        D['hair'] = H @ about(QUIFF, E3(tip, 0, 0), (0, 0, hop)); D['spin'] = D['body'] @ about(SHOULDER, E3(-16 * point, 20 * point + wag, -24 * point), (-.008 * point, 0, .016 * point), 1 + .06 * point)
        for side, s, a in (('L', 1, left), ('R', -1, right)): D['foot.' + side] = D['body'] @ about((s * .070, -.05, .195), E3(a, 0, 0))
        D['paci'] = P = G @ Matrix.Translation(V(paci)) @ about(MOUTH, E3(*paciturn)); D['cord.1'], D['cord.2'] = reach(RIBBON, CABLE, PLUG, D['body'] @ RIBBON, P @ PLUG, (.5, -.6, -1)); return D

    def suck(f):
        # tells everybody how good they are, all through the pacifier. His battery runs down, his eyes shut, and then he is back: thumb up!
        t = f - 1; a = tau * t / 72; s = .5 + .5 * sin(6 * a); nap = ease([(0, 0), (22, 0), (40, 1), (45, 1), (48, -.25), (53, 0), (72, 0)], t); up = ease([(0, 0), (47, 0), (51, 1), (64, 1), (70, 0), (72, 0)], t); chat = (sin(t * 2.3) * .6 + sin(t * 3.7) * .4) * ease([(0, 0), (4, 1), (20, 1), (34, 0), (49, 0), (52, 1), (66, 1), (72, 0)], t)
        return pose(sin(a) + 3 * max(0, nap), 2 * sin(a + .6), .008 * up * max(0, sin(tau * (t - 51) / 6)), 1 + .010 * sin(2 * a) + .012 * chat, (2 * sin(2 * a) + 13 * nap, 3 * sin(a + 1) + 4 * nap, 14 * sin(a)), 0, 1, 0, 1 + .05 * s, .006 * chat, 62 * max(0, nap) + 2 * sin(3 * a), .004 * up - .006 * max(0, nap), 9 * nap - 5 * up, .003 * abs(chat), up, 9 * up * sin(tau * (t - 51) / 6),
                    12 * sin(4 * a), -12 * sin(4 * a + .5), (0, .008 * s, 0), (4 * sin(3 * a) + 3 * chat, 0, 6 * sin(6 * a)))

    def fire(f):
        # deep breath, and then the pacifier flies out: YOU! ARE! GREAT! The loudest moment is frame 6, when the others shoot
        t = f - 1; up = ease([(0, 0), (3, 1), (4, 1.1), (6, -.7), (10, .2), (14, 0), (18, 0)], t); o = ease([(0, 0), (3.5, 0), (5, 1), (11, .9), (16, 0), (18, 0)], t); swing = sin(t * .9) * o; giggle = sin(t * 2.6) * smoothstep(7, 9, t) * (1 - smoothstep(14, 18, t)); back, full = max(0, -up), max(0, up); shout = o * (.55 + .45 * cos((t - 5) * tau / 3.4))
        return pose(-8 * back, 0, .012 * giggle, 1 + .06 * up, (5 * up - 9 * back, 0, 0), .012 * giggle, 1 + .05 * full, -.022 * shout, 1 + .10 * full + .12 * shout, .020 * shout - .008 * full, 26 * full, .014 * back + .010 * shout, 6 * full - 10 * back, (.010 * shout), o, 12 * giggle, -30 * o + 8 * giggle, -30 * o - 8 * giggle, (.090 * o + .02 * swing, -.075 * o, -.135 * o + .02 * swing), (70 * o, 20 * swing, 30 * o))
    absclip(rig, 'Baby_Fire', 19, fire); absclip(rig, 'Baby_Suck', 73, suck)
    spot = empty('Shot_Spot_Max', None, MOUTH, size=.05); spot.parent = rig; return rig


def build(): collection('Baby'); return [monitor()]
