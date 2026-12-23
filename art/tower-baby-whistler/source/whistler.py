"""Whistler's baby and what it shoots. Same seat, same 14 bones and same clips as the other eight.

A walrus pup in his father's cap. He can't talk yet, but he can already blow a whistle, so that's his pacifier."""
CAP, SHOULDER = V((0, .060, .672)), V((-.070, -.005, .385))     # what the cap turns around, and where the pointing flipper starts
CUSHIONS = V((0, -.075, .505)); EYES = [(V((s * .055, -.081, .612)), (s * .25, -1, .10), s) for s in (-1, 1)]


# ---- shapes

def torso(b):
    """Striped bathing suit, nappy with a safety pin, bib and belts, like the others."""
    b.bone = 'body'; b.ball((0, .030, .290), (.131, .121, .130), 'suit', 18, 8)
    b.ball((0, .022, .220), (.142, .132, .072), 'white', 16, 6); b.ring((0, .022, .262), (.134, .124), .011, 'white', 16, 4)
    b.tube([(-.030, -.114, .232), (0, -.120, .226), (.030, -.114, .232)], .0055, 'chrome', 4); b.ball((.034, -.112, .234), (.012, .009, .011), 'pink', 6, 4)
    b.prism([(-.062, .058), (-.032, .070), (.032, .070), (.062, .058), (.075, -.010), (.056, -.064), (0, -.079), (-.056, -.064), (-.075, -.010)], .012, 'bibwhistler', 'capred', .003, T((0, -.110, .337), (-14, 0, 0)) @ frame(X, Z, -Y), art=('bibwhistler', -.079, -.083, .079, .075), back=False)
    b.ring((0, .022, .398), (.100, .094), .012, 'navy', 16, 4)
    for s in (-1, 1): b.tube([(s * .085, .135, .420), (s * .098, .040, .425), (s * .092, -.075, .360), (s * .060, -.118, .280), (s * .012, -.145, .222)], [(.020, .006)] * 5, 'red', 6, up=Z, sm=2)
    b.box((.062, .026, .050), 'chrome', .010, T((0, -.148, .212), (10, 0, 0)), 1); b.box((.030, .012, .022), 'red', .004, T((0, -.162, .212), (10, 0, 0)), 1)


def tail(b, s):
    """Half of his tail, sole to the front. It replaces a bootie and takes the same room."""
    b.bone = 'foot.' + ('L' if s > 0 else 'R'); b.tube([(s * .070, -.060, .195), (s * .092, -.135, .205)], [.044, .036], 'pup', 9)
    cuff = V((s * .090, -.128, .204)); b.ring(cuff, .037, .012, 'white', 11, 4, M=Matrix.Translation(cuff) @ aim((0, 0, 0), (s * .25, -1, .15)) @ Matrix.Translation(-cuff))
    # broad and webbed, with the longest toes on the outside
    fan = [(-s * .020, -.040), (s * .020, -.040)] + [(s * r * sin(a), r * cos(a)) for a, r in ((radians(68 - 124 * k / 12), (.108 - .020 * k / 12) * (1 if k % 3 == 0 else .885)) for k in range(13))]
    with b.on(T((s * .094, -.172, .196), (-12, s * 20, s * 10)) @ frame(X, Z, -Y)):
        b.prism(fan, .024, 'pup', 'pupdark', .006)
        for k in range(0, 13, 3): a, r = radians(68 - 124 * k / 12), .108 - .020 * k / 12; b.tube([(s * r * .35 * sin(a), r * .35 * cos(a), .012), (s * r * .86 * sin(a), r * .86 * cos(a), .012)], [.0060, .0080], 'pupdark', 5, cap=False); b.ball((s * r * .90 * sin(a), r * .90 * cos(a), .013), (.0075, .0075, .006), 'tooth', 5, 3)


def arm(b, s, bone):
    """A stubby flipper with a water wing. On his right it hangs on `spin`, so it can point."""
    b.bone = bone; p = lambda x, y, z: (s * x, y, z)
    b.tube([p(.070, -.005, .385), p(.120, -.036, .402), p(.146, -.078, .416), p(.161, -.116, .434), p(.166, -.148, .456), p(.168, -.161, .470)], [(.034, .034), (.034, .032), (.036, .024), (.047, .017), (.040, .013), (.016, .007)], 'pup', 8, up=(0, -.8, .6), sm=2)
    tip = V(p(.166, -.150, .458)); along = (V(p(.168, -.161, .470)) - V(p(.161, -.116, .434))).normalized(); across = along.cross(V((0, -.8, .6))).normalized()
    for k in (-1, 0, 1): b.ball(tip + across * .027 * k + along * (.017 - .010 * k * k), (.008, .008, .008), 'tooth', 5, 3)
    b.ring((0, 0, 0), .040, .0255, 'orange', 13, 6, M=aim(p(.118, -.035, .402), p(.052, -.042, .015)))


def head(b):
    """No neck, only rolls. Two whisker cushions, a nose, and his first tusks."""
    b.bone = 'head'; b.ring((0, .024, .432), (.090, .084), .034, 'pup', 14, 5); b.ball((0, .030, .578), (.130, .122, .112), 'pup', 16, 8); b.ball((0, .018, .496), (.146, .128, .068), 'pup', 16, 6)
    b.ball((0, -.093, .548), (.044, .050, .040), 'pup', 11, 6)
    b.ball((0, -.138, .562), (.033, .023, .021), 'pupdark', 12, 6); b.ball((-.010, -.157, .571), (.009, .005, .005), 'white', 5, 3)
    # one tusk is well on its way. The other one had an accident with a rattle
    b.tube([(-.064, -.112, .485), (-.071, -.137, .440), (-.075, -.147, .395), (-.071, -.142, .352)], [.0225, .0215, .0165, .0030], 'tooth', 9, sm=2)
    b.tube([(.064, -.112, .485), (.071, -.135, .440), (.074, -.143, .412)], [.0225, .0215, .0195], 'tooth', 9, sm=2); b.tube([(.0702, -.1305, .447), (.0728, -.1400, .425)], .0240, 'plaster', 9)
    b.bone = 'jaw'
    for s in (-1, 1):
        b.ball((s * .062, -.092, .505), (.071, .062, .050), 'muzzle', 13, 7); spots = random.Random(5 + s)
        for x, z in ((.030, .022), (.080, .026), (.052, 0), (.096, .002), (.064, -.026), (.108, -.018)):
            q = V((s * x, -.092 - .062 * sqrt(max(.02, 1 - ((x - .062) / .071) ** 2 - (z / .050) ** 2)), .505 + z)); d = (V((s * (.35 + 9 * (x - .062)), -1, 10 * z - .25))).normalized(); long = spots.uniform(.034, .044)
            b.ball(q, (.0070, .005, .0070), 'pupdark', 5, 3); b.tube([q, q + d * long * .55, q + d * long - Z * .008], [.0052, .0044, .0010], 'tooth', 4, cap=False)
    b.bone = 'gun'; b.tube([(0, -.085, .500), (0, -.150, .500), (0, -.192, .504), (0, -.204, .505)], [.040, .034, .026, .018], 'muzzle', 10, sm=2); b.disc((0, -.2045, .505), (0, -1, 0), .0145, 'mouth', 9)


def face(b):
    """Strict eyes and his father's eyebrows."""
    b.bone = 'head'
    for c, d, s in EYES: b.eye(c, (.041, .046), d, look=(-s * .05, -.03), art='eyepup', n=15, flat=.58, rim='pupdark', z=1.12)
    b.bone = 'lids'
    for c, d, s in EYES: b.lid(c, (.0425, .0475), d, (0, 0, 1), 'pup', .30, roll=-s * 13, flat=.68, n=13)
    b.bone = 'brows'
    for s in (-1, 1): b.tube([(s * .012, -.124, .634), (s * .042, -.130, .650), (s * .078, -.112, .672), (s * .104, -.078, .678)], [(.011, .010), (.0155, .011), (.0135, .010), (.003, .003)], 'navy', 6, up=Y, sm=2, ends=True)


def cap(b):
    """His father's spare cap, pushed back so that he can see something."""
    b.bone = 'hair'
    with b.on(T((0, .032, .662), (-15, 9, 0))):
        b.lathe([(.116, -.012), (.123, -.004), (.124, .028), (.121, .032)], ['cream', 'cream', 'navy'], 18, cap=False); b.lathe([(.121, .030), (.146, .058), (.151, .078), (.140, .094), (.090, .104), (0, .107)], 'capred', 18)
        crescent = [(.176 * sin(a) * .92, -.176 * cos(a)) for a in (radians(-56 + 112 * k / 12) for k in range(13))] + [(.104 * sin(a), -.104 * cos(a)) for a in (radians(56 - 112 * k / 8) for k in range(9))]
        b.prism(crescent, .012, 'navy', None, .003, T((0, 0, .012), (11, 0, 0))); b.lathe([(.047, 0), (.047, .008), (.043, .011)], 'navy', 16, aim((0, -.149, .048), (0, -1, .16))); b.disc((0, -.1608, .0499), (0, -1, .16), .042, 'emblem', 16)
        b.ball((0, 0, .108), .012, 'cream', 7, 4)


def whistle(b):
    """The pacifier. Whoever thought that this would keep him quiet?"""
    b.bone = 'paci'; p = MOUTH; b.ball(p + V((0, -.006, 0)), (.048, .012, .034), 'capred', 16, 5, k=.8); b.ball(p + V((0, .015, 0)), (.020, .022, .018), 'cream', 9, 5)
    b.box((.026, .040, .020), 'yellow', .004, T(p + V((0, -.031, .008))), 1); drum = p + V((0, -.052, -.008)); b.lathe([(.021, -.020), (.0255, -.016), (.0255, .016), (.021, .020)], 'yellow', 14, frame(Y, Z, X, drum))
    for s in (-1, 1): b.disc(drum + X * s * .0205, X * s, .012, 'capred', 9)
    b.box((.018, .013, .007), 'ink', 0, T(p + V((0, -.038, .017))), 1); b.ring((0, 0, 0), .010, .0032, 'chrome', 9, 4, M=frame(Y, Z, X, drum + V((0, -.030, -.012))))
    b.bone = 'cord.1'; b.tube([RIBBON, (.056, -.165, .392), (.030, -.205, .410)], [.0042] * 3, 'capred', 5, sm=2)
    b.bone = 'cord.2'; b.tube([(.030, -.205, .410), (.020, -.240, .440), (.006, -.269, .478)], [.0042] * 3, 'capred', 5, sm=2)
    b.bone = 'body'; b.ball(RIBBON, (.013, .010, .012), 'yellow', 6, 4)


# ---- moves

def pup():
    rig = armature('Baby_Whistler_Rig', BONES); b = B(); torso(b); arm(b, 1, 'body'); arm(b, -1, 'spin')
    for s in (-1, 1): tail(b, s)
    head(b); face(b); cap(b); whistle(b); b.make('Baby_Whistler', None, rig=rig, sharp=58)

    def pose(tilt=0, sway=0, bob=0, squash=1, head=(0, 0, 0), headlift=0, headsize=1, gun=0, gunsize=1, puff=0, lids=0, brows=0, tip=0, slide=0, hop=0, point=0, wag=0, left=0, right=0, paci=(0, 0, 0), paciturn=(0, 0, 0)):
        """puff: whisker cushions full of air. tip and hop: the cap. point: 0 the flipper is at rest, 1 it points ahead. wag: degrees sideways."""
        D = {'root': I4}; D['body'] = Matrix.Translation(BODY + Z * bob) @ E3(tilt, sway, 0).to_4x4() @ Matrix.Diagonal((1 / squash ** .5, 1 / squash ** .5, squash, 1)) @ Matrix.Translation(-BODY)
        D['head'] = H = D['body'] @ about(NECK, E3(*head), (0, 0, headlift), headsize); D['gun'] = H @ Matrix.Translation(SNOUT + V((0, gun, 0))) @ Matrix.Diagonal((gunsize, 2 - gunsize, gunsize, 1)) @ Matrix.Translation(-SNOUT)
        D['jaw'] = H @ about(CUSHIONS, None, (0, 0, .004 * puff), 1 + .24 * puff); D['lids'] = H @ about((0, -.081, .612), E3(lids, 0, 0)); D['brows'] = H @ about((0, -.10, .65), None, (0, -.6 * brows, brows))
        D['hair'] = H @ about(CAP, E3(tip, 0, 0), (0, -slide, hop)); D['spin'] = D['body'] @ about(SHOULDER, E3(0, 0, 16 * point + wag) @ E3(-26 * point, 0, 0), k=1 + .05 * point)
        for side, s, a in (('L', 1, left), ('R', -1, right)): D['foot.' + side] = D['body'] @ about((s * .070, -.05, .195), E3(a, 0, 0))
        D['paci'] = P = D['gun'] @ Matrix.Translation(V(paci)) @ about(MOUTH, E3(*paciturn)); S, E, W = RIBBON, V((.030, -.205, .410)), V((.006, -.269, .478)); D['cord.1'], D['cord.2'] = reach(S, E, W, D['body'] @ S, P @ W, (.3, -.6, -1)); return D

    def suck(f):
        # looks left and right for anybody who breaks a rule, while the cap slips over his eyes. Then he throws it back and wags a flipper at all of you
        t = f - 1; a = tau * t / 72; s = .5 + .5 * sin(6 * a); slip = ease([(0, 0), (8, 0), (40, 1), (44, 1), (48, -.35), (52, 0), (72, 0)], t); toss = ease([(0, 0), (40, 0), (44, 1), (48, -1), (54, 0), (72, 0)], t); no = ease([(0, 0), (50, 0), (54, 1), (66, 1), (71, 0), (72, 0)], t)
        return pose(sin(a), 2 * sin(a + .6), 0, 1 + .010 * sin(2 * a), (2 * sin(2 * a) + 8 * toss, 3 * sin(a + 1), 16 * sin(a)), 0, 1, 0, 1 + .05 * s, .22 * s, 3 * sin(2 * a), -.004 * no + .003 * sin(a) - .046 * max(0, slip), 15 * slip, .034 * slip, .006 * max(0, -toss), .45 * no, 15 * no * sin(tau * (t - 54) / 6), 12 * sin(4 * a), -12 * sin(4 * a + .5), (0, .010 * s, 0), (4 * sin(3 * a), 0, 6 * sin(6 * a)))

    def fire(f):
        # cheeks full until the cap jumps, pop, shot on frame 6, and the flipper shows who it was meant for. All timings are those of the first six
        t = f - 1; up = ease([(0, 0), (3, 1), (4, 1.1), (6, -.7), (10, .2), (14, 0), (18, 0)], t); o = ease([(0, 0), (3.5, 0), (5, 1), (11, .9), (16, 0), (18, 0)], t); swing = sin(t * .9) * o; giggle = sin(t * 2.6) * smoothstep(7, 9, t) * (1 - smoothstep(14, 18, t)); back, full = max(0, -up), max(0, up)
        hop = ease([(0, 0), (3, .012), (4, .016), (7, .055), (11, 0), (13, .006), (15, 0), (18, 0)], t)
        return pose(-9.8 * back, 0, .010 * giggle, 1 + .05 * up, (6 * up - 10 * back, 0, 0), .012 * giggle, 1 + .04 * full, .038 * back, 1 + .22 * full - .10 * back, full - .25 * back, 14 * full - 24 * back + 4 * giggle, -.006 * full + .016 * back, 5 * full + 9 * back, .022 * back, hop, o, 5 * giggle, -30 * o + 8 * giggle, -30 * o - 8 * giggle, (.075 * o + .02 * swing, -.085 * o, -.135 * o + .02 * swing), (70 * o, 20 * swing, 30 * o))
    absclip(rig, 'Baby_Fire', 19, fire); absclip(rig, 'Baby_Suck', 73, suck)
    spot = empty('Shot_Spot_Whistler', None, MOUTH, size=.05); spot.parent = rig; return rig


def shot():
    """A swimming ring with the head of a sea lion. Real lifeguards are for grown-ups. Flies along -Y, about half a metre long."""
    root = empty('Shot_Baby_Whistler'); b = B(); n = 20; b.tube([(.165 * cos(tau * i / n), .030 + .165 * sin(tau * i / n), 0) for i in range(n)], .064, ['capred' if (i * 8 // n) % 2 else 'cream' for i in range(n)], 7, up=Z, closed=True)
    b.tube([(0, -.150, .020), (0, -.185, .095), (0, -.190, .150)], [.056, .044, .048], 'seal', 9); b.ball((0, -.196, .172), (.066, .070, .060), 'seal', 11, 6)
    for s in (-1, 1): b.ball((s * .021, -.262, .158), (.028, .022, .020), 'cream', 7, 4); b.ball((s * .030, -.250, .196), (.017, .011, .020), 'ink', 7, 4); b.ball((s * .030 - .005, -.260, .203), .0055, 'white', 5, 3)
    b.ball((0, -.284, .170), (.013, .009, .009), 'ink', 7, 4)
    for s in (-1, 1): b.tube([(s * .105, -.140, .030), (s * .200, -.165, .020), (s * .285, -.120, .000)], [(.034, .016), (.036, .012), (.012, .005)], 'seal', 6, up=Z); b.tube([(s * .012, .235, .010), (s * .045, .290, .035), (s * .085, .330, .060)], [(.022, .014), (.034, .010), (.014, .004)], 'seal', 6, up=Z)
    b.lathe([(.060, 0), (.063, .014), (.048, .034), (0, .040)], ['cream', 'capred', 'capred'], 12, T((0, -.186, .205), (-12, 0, 0))); ring_ = b.make('Shot_Whistler', root, sharp=60)

    def fly(f):     # he's doing the crawl
        a = tau * (f - 1) / 12; ring_.location = (0, 0, 0); ring_.scale = (1, 1, 1); ring_.rotation_euler = (radians(5 * cos(2 * a)), radians(18 * sin(a)), radians(7 * cos(a)))
    clip([ring_], 'Shot_Fly', 13, fly, 1); linear('Shot_Fly'); return root


def build():
    collection('Baby'); rig = pup(); collection('Shot'); return [rig, shot()]
