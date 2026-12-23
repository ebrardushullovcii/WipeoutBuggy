"""The part on the car: her son, on holiday, has to call his mother. He holds the receiver as far away as his arm allows.

It stands where the UFO's claw machine stood. The player looks at it from behind the car, so its front is +Y.
"""

SEAT = .335                              # top of the telephone
BOY = V((.03, -.02, SEAT))
EAR = V((-.255, .10, SEAT + .335))       # middle of the receiver
DISH = V((.02, -.165, .99))


def telephone(b):
    b.bone = 'root'
    b.box((.48, .44, .035), 'navy', .012, T((0, 0, .0175)))
    for x in (-.20, .20):
        for y in (-.18, .18): b.ball((x, y, .037), .017, 'gold', 6, 3)
    # body: wide at the foot, sloping towards the player
    b.loft([((0, y, z), X * x, Y * d) for y, z, x, d in ((.0, .035, .215, .195), (.0, .060, .225, .200), (-.005, .11, .215, .190), (-.025, .20, .178, .150), (-.035, .275, .150, .118), (-.035, .300, .140, .108))], ['navy', 'coral', 'coral', 'coral', 'coral'], 24, k=.55)
    face = V((0, .30, .42)).normalized(); c = V((0, .142, .182))
    b.lathe([(.108, -.03), (.108, .012), (.098, .020)], 'gold', 22, aim(c, face), cap=False); b.disc(c + face * .018, face, .099, 'dial', 22)
    b.lathe([(.022, .018), (.024, .030), (0, .034)], 'gold', 10, aim(c, face), cap=False)
    # the sign on a bracket under the dial, and the cradle he sits on
    b.prism([(x, z) for x, z in rounded_box(.34, .088, .02)], .022, 'callmum', 'gold', .004, BACK((0, .208, .076)), art=('callmum', -.17, -.044, .17, .044))
    b.box((.25, .19, .035), 'cream', .012, T((0, -.035, SEAT - .02)))
    for x in (-.115, .115): b.tube([(x, -.10, SEAT - .02), (x * 1.12, -.10, SEAT + .045), (x * 1.12, .02, SEAT + .045), (x, .03, SEAT - .02)], .013, 'chrome', 6, sm=2)
    # mast of the dish
    b.tube([(.02, -.185, .03), (.02, -.185, .60), DISH - V((0, .0, .05))], [.018, .016, .014], 'chrome', 7)
    b.box((.07, .05, .06), 'navy', .012, T((.02, -.18, .12)))


def rounded_box(w, h, r, n=3):
    return [(sx * (w / 2 - r) + r * cos(a), sy * (h / 2 - r) + r * sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [radians(a0 + 90 * k / n) for k in range(n + 1)]]


def dish(b):
    """A kitchen colander with a fork for an aerial."""
    b.bone = 'dish'; d = V((0, .55, .83)).normalized()
    with b.on(aim(DISH, d)):
        b.lathe([(.0, -.045), (.085, -.035), (.150, .010), (.190, .075), (.200, .083), (.194, .090), (.183, .080), (.143, .020), (.080, -.020), (0, -.028)], ['steel', 'steel', 'steel', 'chrome', 'chrome', 'chrome', 'grey', 'grey', 'grey'], 22)
        for ring_, n, q in ((.075, 6, .012), (.125, 11, .014)):
            for i in range(n):
                t = tau * i / n; z = interp([(0, -.028), (.080, -.020), (.143, .020), (.183, .080)], ring_); b.disc((ring_ * cos(t), ring_ * sin(t), z + .006), (-cos(t) * ring_ * 3, -sin(t) * ring_ * 3, 1), q, 'ink', 7)
        for s in (-1, 1): b.tube([(s * .195, 0, .080), (s * .255, .0, .090), (s * .255, .06, .090), (s * .188, .055, .082)], .011, 'coral', 6, sm=2)
        b.tube([(0, 0, -.03), (0, 0, .135)], .009, 'chrome', 6); b.box((.050, .014, .022), 'chrome', .004, T((0, 0, .145)), 1)
        for x in (-.019, 0, .019): b.tube([(x, 0, .15), (x, 0, .215)], [.0055, .003], 'chrome', 5)
    for k in (1, 2):                      # the call on its way. Hidden inside the dish until he gets through
        b.bone = 'ring_%d' % k; b.mat = 'glow'; b.ring((0, 0, 0), .105, .016, 'glowpink' if k == 1 else 'glowgold', 18, 5, M=aim(DISH + d * .05, d)); b.mat = 'paint'


def boy(b):
    """The alien of the UFO weapon, same face, same hat. This time bored to tears."""
    o = BOY; b.bone = 'body'
    b.lathe([(0, .0), (.095, .005), (.112, .05), (.100, .12), (.072, .185), (.05, .215)], 'alien', 14, Matrix.Translation(o) @ T(s=(1, .85, 1)))
    b.prism([(-.075, .035), (.075, .035), (.058, .145), (-.058, .145)], .016, 'coral', 'coral', .005, BACK(o + V((0, .092, 0))) @ T(r=(9, 0, 0)))
    for s in (-1, 1):                     # legs dangle over the dial
        b.bone = 'leg_L' if s > 0 else 'leg_R'
        b.tube([o + V((s * .055, .055, .035)), o + V((s * .072, .150, .045)), o + V((s * .078, .185, -.030)), o + V((s * .080, .180, -.085))], [.034, .032, .026, .026], 'alien', 8, sm=2, ends=True)
        b.tube([o + V((s * .080, .168, -.092)), o + V((s * .088, .238, -.088))], [(.034, .024), (.036, .022)], 'alien', 8, ends=True); b.tube([o + V((s * .076, .150, -.112)), o + V((s * .090, .262, -.108))], [(.042, .009), (.046, .009)], 'yellow', 8, ends=True)
    b.bone = 'head'; c = o + V((0, .0, .325))
    b.ball(c, (.155, .137, .131), 'alien', 20, 12); b.ball(c + V((0, .015, -.070)), (.108, .108, .070), 'alien', 12, 7)
    for s in (-1, 1):
        e = c + V((s * .064, .103, .016)); d = V((s * .34, 1, .04))
        b.bone = 'head'; b.eye(e, (.054, .063), d, look=(.10, .20), art='eye', n=18, flat=.62, rim='aliendk'); b.bone = 'lids'; b.lid(e, (.054, .063), d, Z, 'aliendk', .20, roll=-8 * s, n=12); b.bone = 'head'
        b.tube([c + V((s * .020, .140, .070 + .004 * s)), c + V((s * .066, .146, .084 + .008 * s)), c + V((s * .114, .112, .070 + .006 * s))], [(.007, .008), (.010, .012), (.004, .004)], 'aliendk', 6, sm=2, ends=True)
        b.tube([c + V((s * .145, 0, .010)), c + V((s * .198, 0, .036))], [.028, .018], 'alien', 7, ends=True)
    b.tube([c + V((-.040, .121, -.084)), c + V((-.008, .134, -.072)), c + V((.045, .122, -.090))], .0075, 'aliendk', 6, sm=2, ends=True)
    b.bone = 'hat'
    with b.on(Matrix.Translation(c + V((0, -.022, .092))) @ T(r=(13, -5, 0))):
        b.lathe([(.143, 0), (.137, .012), (.119, .080), (.092, .101), (0, .104)], 'yellow', 18, cap=False); b.lathe([(.137, .008), (.203, -.027), (.210, -.019), (.140, .022)], 'yellow', 20, cap=False); b.lathe([(.142, .015), (.137, .040)], 'coral', 18, cap=False)
    # one arm holds Mum at a distance, the other hand props up his chin
    b.bone = 'arm_R'; sh = o + V((-.075, .015, .165)); b.tube([sh, o + V((-.150, .055, .180)), EAR + V((.055, .010, -.030))], [.024, .021, .019], 'alien', 8, sm=2, ends=True)
    for z in (-.030, .0, .030): b.tube([EAR + V((.048, .012, z)), EAR + V((.010, .040, z)), EAR + V((-.030, .020, z))], .0135, 'alien', 6, sm=2, ends=True)
    b.bone = 'arm_L'; b.tube([o + V((.075, .015, .165)), o + V((.165, .075, .120)), o + V((.095, .125, .205))], [.024, .022, .020], 'alien', 8, sm=2, ends=True); b.ball(o + V((.085, .125, .215)), (.030, .026, .024), 'alien', 8, 5)


def receiver(b):
    b.bone = 'receiver'
    with b.on(Matrix.Translation(EAR) @ T(r=(0, 9, 0))):
        b.tube([(0, 0, -.125), (-.040, 0, -.095), (-.046, 0, 0), (-.040, 0, .095), (0, 0, .125)], [(.026, .026), (.027, .023), (.025, .021), (.027, .023), (.026, .026)], 'coral', 10, sm=2, ends=True)
        for s in (-1, 1): b.lathe([(.030, -.030), (.052, -.018), (.060, .012), (.055, .024), (.030, .020), (0, .018)], ['coral', 'coral', 'coral', 'cream', 'ink'], 16, aim((.012, 0, s * .128), (1, 0, -s * .22)))
    # curly cord down to the telephone
    a, e = V((-.205, -.02, .10)), EAR + V((-.004, .0, -.165)); path_, ws = [], []; n = 70
    for i in range(n + 1):
        t = i / n; p = a.lerp(e, t) + V((-.055 * sin(pi * t), 0, -.050 * sin(pi * t))); q = tau * 9 * t; k = .022 * min(1, 8 * t, 8 * (1 - t)); path_.append(p + V((k * cos(q), k * sin(q), 0))); ws.append({'root': 1 - smoothstep(0, 1, t), 'receiver': smoothstep(0, 1, t)} if 0 < t < 1 else {'root' if t == 0 else 'receiver': 1})
    b.tube(path_, .0070, 'navy', 4, ws=ws)


def hitch_arms(b):
    """Bracket for the place on the rear bumper, same shape as on the claw machine: two arms back to the bumper bar."""
    for x in (-.15, .15):
        b.tube([(x, .12, -.013), (x, -.40, -.013), (x, -.545, -.020)], .024, 'steel', 8, ends=True); b.ring((0, 0, 0), .066, .020, 'chrome', 14, 6, M=frame(Y, Z, X, (x, -.60, -.020)))


def mumphone():
    root = empty('MumPhone'); c = BOY + V((0, 0, .325))
    bones = {'root': ((0, 0, 0), None), 'dish': (DISH, 'root'), 'ring_1': (DISH, 'dish'), 'ring_2': (DISH, 'dish'), 'body': (BOY + V((0, 0, .02)), 'root'), 'leg_L': (BOY + V((.055, .055, .035)), 'body'), 'leg_R': (BOY + V((-.055, .055, .035)), 'body'),
             'head': (BOY + V((0, 0, .205)), 'body'), 'lids': (c + V((0, .103, .016)), 'head'), 'hat': (c + V((0, -.01, .083)), 'head'), 'arm_L': (BOY + V((.075, .015, .165)), 'body'), 'arm_R': (BOY + V((-.075, .015, .165)), 'body'), 'receiver': (EAR, 'arm_R')}
    rig = armature('MumPhone_Rig', bone_table(bones), root); b = B()
    telephone(b); dish(b); boy(b); receiver(b); b.make('MumPhone_Mesh', rig=rig, sharp=50)
    b = B(); hitch_arms(b); b.make('MumPhone_HitchArms', root, sharp=50)
    at = lambda n, M, o=V((0, 0, 0)): Matrix.Translation(o) @ about(bones[n][0], M)

    def build_up(D, body, head, arm_r, arm_l, rec, hat=I4, legs=(0, 0), lids=0):
        D['body'] = body; D['head'] = body @ head; D['lids'] = D['head'] @ at('lids', rot('X', -40 * lids)); D['hat'] = D['head'] @ hat
        D['arm_R'] = body @ arm_r; D['arm_L'] = body @ arm_l; D['receiver'] = D['arm_R'] @ rec
        for n, a in (('leg_L', legs[0]), ('leg_R', legs[1])): D[n] = body @ at(n, rot('X', a))
        return D

    def quiet(D, scale=.004):
        for k in (1, 2): D['ring_%d' % k] = D['dish'] @ about(DISH, Matrix.Scale(scale, 4))

    def idle(f):
        """Yes, Mum. No, Mum. The receiver never stops."""
        a = tau * (f - 1) / 48; D = {'root': I4}; q = sin(6 * a) * (.6 + .4 * sin(a))
        D['dish'] = at('dish', rot('Z', 16 * sin(a)) @ rot('X', 4 * sin(2 * a))); quiet(D)
        return build_up(D, at('body', rot('Y', 2 * sin(a))), at('head', rot('Y', 4 + 3 * sin(a)) @ rot('X', -5 + 4 * max(0, sin(2 * a))) @ rot('Z', -8 + 6 * sin(a))), at('arm_R', rot('Z', 2 * q)), at('arm_L', rot('Y', 2 * sin(a))),
                        at('receiver', rot('Y', 7 * q) @ rot('X', 4 * q), V((.0, 0, .006 * abs(q)))), legs=(7 + 7 * sin(2 * a), 7 - 7 * sin(2 * a)), lids=keys(f, [(1, 0), (30, 0), (33, 1), (36, 0), (49, 0)]))

    def call(f):
        """She has heard enough and is on her way. The hat takes off, the dish sends the call, and he pretends nothing happened."""
        t = f - 1; e = keys(t, [(0, 0), (3, 1), (20, 1), (28, 0)]); s = sin(t * 2.5) * e; c_ = cos(t * 3.1) * e; D = {'root': I4}
        turn_ = keys(t, [(0, 0), (5, -30), (10, 360), (28, 360)]); D['dish'] = at('dish', rot('Z', turn_) @ rot('X', 30 * keys(t, [(0, 0), (6, 1), (22, 1), (30, 0)])))
        d = V((0, .55, .83)).normalized()
        for k, t0 in ((1, 7), (2, 12)):
            u = max(0, min(1, (t - t0) / 10)); live = 0 < u < 1; D['ring_%d' % k] = D['dish'] @ Matrix.Translation(d * .95 * u) @ about(DISH, Matrix.Scale(.4 + 2.6 * u if live else .004, 4))
        hop = V((0, 0, .02 * abs(s)))
        hat = Matrix.Translation(V((0, -.03 * e, keys(t, [(0, 0), (3, .02), (9, .20), (15, .12), (20, .0), (32, 0)])))) @ at('hat', rot('X', 10 * s))
        return build_up(D, at('body', rot('Y', keys(t, [(0, 0), (4, 13), (20, 11), (28, 0)])) @ rot('X', 3 * s), hop), at('head', rot('Y', 4 + 14 * e + 3 * s) @ rot('X', -5 + 9 * e) @ rot('Z', -8 + 24 * e)), at('arm_R', rot('Z', 9 * s) @ rot('Y', 7 * e + 5 * c_)), at('arm_L', rot('X', 12 * e)),
                        at('receiver', rot('Y', 20 * s) @ rot('X', 16 * c_) @ Matrix.Scale(1 + .22 * e + .10 * s, 4)), hat, legs=(7 + 27 * e + 20 * s, 7 + 27 * e - 20 * s), lids=.75 * e)

    clip(rig, 'MumPhone_Idle', 49, lambda f: move(rig, idle(f)), 1); clip(rig, 'MumPhone_Call', 37, lambda f: move(rig, call(f)), 1); rest(rig)
    return root
