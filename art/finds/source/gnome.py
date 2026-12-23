"""Gnorman, one metre tall. He fishes in a bucket and does nothing, until a boss walks past. Then: TOO SMALL.
The joke needs a fishing rod that grows from half a metre to twenty-eight. It is eight pieces inside each other, held in one hand the whole time."""
from base import *
HAND = V((-.300, -.200, .497)); SEG = 8; UP = V((-.10, -.62, .78)).normalized(); P0 = HAND - UP * .12; STEP = .055; REACH = 3.50      # one piece slides out this far. The tallest boss is 18.4 m and has to hang free


def gnome():
    f = Find('Gnorman'); m = kit.Mesh(); base = solid('g', [('+', ell((0, .02, -.02), (.42, .36, .11)), 0), ('+', ell((.22, .16, .02), (.13, .12, .10)), .05), ('+', ell((-.26, .17, .0), (.12, .10, .08)), .05)], 700, M('stone'), .02); moss = solid('mo', [('+', ell((.02, .10, .055), (.26, .20, .035)), 0), ('+', ell((.23, .17, .10), (.09, .08, .03)), .04), ('+', ell((-.27, .18, .065), (.07, .06, .025)), .02)], 420, M('moss'), .014)
    for x, y, k in ((.30, -.16, 1), (.37, -.05, .7), (-.35, .02, 1.1), (-.28, -.22, .6)):      # little toadstools
        m.lathe((x, y, .02), Z, [(0, .022 * k), (.07 * k, .018 * k)], M('cream'), 8); m.lathe((x, y, .02 + .06 * k), Z, [(0, .03 * k), (.004 * k, .052 * k), (.022 * k, .046 * k), (.042 * k, .02 * k), (.047 * k, 0)], M('red'), 12); [m.ball((x + .034 * k * cos(q), y + .034 * k * sin(q), .02 + .092 * k), .008 * k, M('white'), 6, 4) for q in (4.0, 5.3, 1.2)]
    f.add('Base', [base, moss, m])
    m = kit.Mesh()
    for s in (1, -1): m.tube([(s * .10, .01, .10), (s * .105, .01, .26)], .078, M('navy'), 12); m.ball((s * .115, -.040, .125), (.085, .135, .064), M('woodd'), 16, 9, None, .85); m.lathe((s * .105, .01, .165), Z, [(0, .082), (.01, .092), (.045, .094), (.055, .084)], M('wood'), 16); m.box((s * .115, -.04, .068), (.088, .138, .012), M('ink'), .01)
    f.add('Legs', m, (0, 0, .1), 'Base')
    body = solid('b', [('+', ell((0, .01, .385), (.228, .205, .19)), 0), ('+', cone((0, .01, .45), (0, .01, .56), .19, .13), .05)], 1300, M('teal'), .016); m = kit.Mesh(); m.lathe((0, .01, .325), Z, [(0, .214), (.004, .226), (.046, .229), (.05, .215)], M('woodd'), 28); m.box((0, -.222, .35), (.050, .014, .040), M('gold'), .010); m.box((0, -.234, .35), (.030, .010, .022), M('woodd'), .006)
    [m.ball((0, -.170 - .02 * i, .47 - .045 * i), .014, M('gold'), 8, 5) for i in range(1)]; f.add('Body', [body, m], (0, .01, .22), 'Base')
    beard = solid('d', [('+', cone((0, -.12, .60), (.015, -.215, .36), .13, .035, (Y, .62)), 0)] + [('+', cone((x, -.13, .60), (x * 1.55, -.20, .42 + abs(x) * .5), .065, .018), .02) for x in (-.115, -.06, .06, .115)] + [('+', cone((x, -.17, .52), (x * 1.3 + .01, -.225, .385), .035, .010), .015) for x in (-.05, .035)], 1500, M('beard'), .011)
    head = solid('h', [('+', ell((0, -.01, .675), (.150, .145, .135)), 0), ('+', ell((.15, .0, .665), (.032, .032, .048)), .02), ('+', ell((-.15, .0, .665), (.032, .032, .048)), .02), ('-', ell((.172, -.02, .668), (.014, .02, .028)), .01), ('-', ell((-.172, -.02, .668), (.014, .02, .028)), .01)], 1100, M('skin'), .011); m = kit.Mesh(); m.ball((0, -.187, .655), (.062, .062, .055), M('nose'), 18, 11)
    for s in (1, -1): m.ball((s * .098, -.137, .640), (.036, .018, .028), M('pink'), 10, 6); m.tube(curve([(0, -.180, .607), (s * .06, -.190, .60), (s * .125, -.160, .612), (s * .170, -.12, .650)], 4), [.030 * k for k in (.9, 1.05, 1.15, 1.2, 1.2, 1.15, 1.1, 1, .9, .75, .58, .38, .1)], M('beard'), 10); eye(m, (s * .062, -.128, .715), .043, (s * .04, -1, -.03), big=.68)
    f.add('Head', [head, beard, m], (0, 0, .58), 'Body')
    for s, n in ((1, 'L'), (-1, 'R')):
        m = kit.Mesh(); lid(m, (s * .062, -.128, .715), .043, M('skin'), .42, -s * 4, 14); f.add('Lid_' + n, m, (s * .062, -.128, .715), 'Head')
        m = kit.Mesh(); m.tube(curve([(s * .018, -.178, .764), (s * .062, -.186, .784), (s * .115, -.155, .776), (s * .142, -.135, .750)], 3), [.010, .016, .020, .022, .022, .021, .019, .016, .012, .005], M('beard'), 9, Z); f.add('Brow_' + n, m, (s * .065, -.16, .78), 'Head')
    hat = solid('t', [('+', cone((0, 0, .79), (0, .02, .93), .165, .115), 0), ('+', cone((0, .02, .93), (.02, .06, 1.05), .115, .055), .03), ('+', cone((.02, .06, 1.05), (.06, .14, 1.085), .055, .02), .02), ('-', rbox((0, 0, .68), (.4, .4, .10), .01), 0)], 1100, M('red'), .012); m = kit.Mesh(); m.lathe((0, 0, .778), Z, [(0, .150), (.0, .166), (.010, .174), (.034, .172), (.044, .160)], M('velvet'), 28); f.add('Hat', [hat, m], (0, 0, .76), 'Head')
    def arm(n, s, sh, el, ha, par):      # upper arm, forearm with cuff and hand. Two bones, so he can really reach
        sh, el, ha = V(sh), V(el), V(ha); m = kit.Mesh(); m.tube([sh, sh.lerp(el, .5), el], [.066, .062, .056], M('teal'), 12); m.ball(sh, .066, M('teal'), 12, 8); m.ball(el, .057, M('teal'), 12, 8); f.add('Arm_' + n, m, sh, 'Body')
        d = (ha - el).normalized(); w = ha - d * .06; m = kit.Mesh(); m.tube([el, w], [.056, .054], M('teal'), 12); m.lathe(w - d * .025, d, [(0, .055), (.0, .066), (.034, .066), (.036, .05)], M('cream'), 16); m.ball(ha - d * .01, (.047, .050, .047), M('skin'), 14, 9); side = d.cross(Z).normalized()
        for i in range(4): q = ha + d * (.022) + Z * (.026 - .0175 * i); m.tube([q - side * .036, q + d * .014, q + side * .036], .0125, M('skin'), 7)
        m.tube([ha - d * .02 + Z * .035, ha + d * .012 + Z * .058, ha + d * .036 + Z * .045], [.017, .016, .013], M('skin'), 8); f.add('Fore_' + n, m, el, 'Arm_' + n); return 'Fore_' + n
    r = arm('R', -1, (-.165, 0, .535), (-.300, -.015, .44), HAND, 'Body'); arm('L', 1, (.165, 0, .535), (.310, .020, .42), (.215, -.115, .365), 'Body')
    # telescope rod
    m = kit.Mesh(); m.tube([P0 - UP * .02, P0 + UP * .16], [.022, .018], M('wood'), 10); m.lathe(P0 - UP * .03, UP, [(0, .018), (.0, .025), (.02, .025)], M('ink'), 10); m.lathe(P0 + UP * .15, UP, [(0, .025), (.02, .025)], M('gold'), 10); c = HAND + UP * .10 + V((0, .040, -.022)); m.lathe(c, X, [(-.026, .02), (-.026, .036), (-.018, .036), (-.018, .022), (.018, .022), (.018, .036), (.026, .036), (.026, .02)], M('chrome'), 16); m.tube([c, HAND + UP * .10], .008, M('steel'), 6); f.add('Rod_0', m, HAND, r)
    m = kit.Mesh(); m.tube([c - X * .026, c - X * .058], .006, M('ink'), 6); m.tube([c - X * .055, c - X * .055 + Y * .034], .006, M('ink'), 6); m.ball(c - X * .068 + Y * .034, .012, M('red'), 8, 5); f.add('Crank', m, c, 'Rod_0'); par = 'Rod_0'
    for i in range(SEG):      # every piece is long enough to hide its own length when pushed together
        q = P0 + UP * (.17 + STEP * i); a = .0165 - .0016 * i; m = kit.Mesh(); m.tube([q, q + UP * STEP * 1.05], a, M(('green', 'cream')[i % 2]), 8); m.lathe(q + UP * STEP * .86, UP, [(0, a + .004), (.009, a + .004)], M('gold'), 8); f.add('Rod_%d' % (i + 1), m, q, par); par = 'Rod_%d' % (i + 1)
        m = kit.Mesh(); m.tube([q - UP * STEP * .98, q + UP * STEP * .02], a * .9, M(('green', 'cream')[i % 2]), 8); f.add('Tube_%d' % (i + 1), m, q, par, UP)      # the part that comes out of the piece below
    tip = P0 + UP * (.17 + STEP * SEG + .008); f.tip = tip; b = V((tip.x, tip.y, .180)); m = kit.Mesh(); m.tube([tip, b], .004, M('white'), 5); f.add('Line', m, tip, None, -Z + X * 1e-4); m = kit.Mesh(); m.ball(b, .030, M('red'), 14, 8); m.lathe(b, Z, [(-.034, 0), (-.022, .022), (-.008, .0305), (0, .0308)], M('white'), 14); m.lathe(b, Z, [(.028, .006), (.05, .005)], M('ink'), 6); f.add('Bobber', m, b)
    m = kit.Mesh(); m.tube(curve([b, b - Z * .05, b - Z * .085 + Y * .012, b - Z * .10 + Y * .035, b - Z * .075 + Y * .05], 3), [.006] * 9 + [.005, .004, .003, .001], M('chrome'), 6); f.add('Hook', m, b, 'Bobber')
    m = kit.Mesh(); c = V((tip.x, tip.y, 0)); m.lathe(c, Z, [(-.05, .105), (0, .108), (.17, .135), (.180, .145), (.19, .143), (.188, .130), (.15, .124), (.02, .100)], M('chrome'), 24, cap=False); [m.lathe(c, Z, [(z, .110 + .15 * z), (z + .006, .117 + .15 * z), (z + .012, .110 + .15 * z)], M('steel'), 24, cap=False) for z in (.04, .11)]; m.lathe(c, Z, [(.02, .1), (.150, .124)], M('water'), 24); m.tube([c + V((.140 * cos(t), -.02 - .05 * sin(t), .182 - .10 * sin(t))) for t in np.linspace(0, pi, 9)], .006, M('ink'), 6); f.add('Bucket', m, c, 'Base')
    # his sign. It stands with one side to the front, and turns once
    m = kit.Mesh(); c = V((.43, .13, .63)); m.tube([(.43, .13, -.05), (.43, .13, .75)], .018, M('wood'), 8); m.ball((.43, .13, .76), .024, M('wood'), 8, 5); f.add('Post', m, (.43, .13, 0), 'Base'); m = kit.Mesh(); m.box(c - Y * .024, (.20, .010, .105), label('gone', 'cream', c - Y * .03, X, Z, .40, .21, .02), .008); m.box(c + Y * .024, (.20, .010, .105), label('small', 'cream', c + Y * .03, -X, Z, .40, .21, .02), .008); m.box(c, (.215, .015, .12), M('woodd'), .010); [m.lathe(c + V((x, 0, z)), Y, [(-.040, .008), (.040, .008)], M('steel'), 7) for x in (-.18, .18) for z in (-.085, .085)]; f.add('Sign', m, c, 'Post')
    # the ruler he pulls out of his pocket
    m = kit.Mesh(); m.box((.215, -.165, .365), (.085, .004, .016), label('ruler', 'yellow', (.215, -.17, .365), X, Z, .17, .032, .02), .003); f.add('Ruler', m, (.215, -.150, .365), 'Fore_L')
    m = kit.Mesh(); f.add('Catch', empty_(m, b - Z * .10), b - Z * .10, 'Bobber'); f.extra = fishing(f); return f
HAND_L = np.array((.215, -.115, .365))
def fishing(f):
    """The line always hangs from the tip of the rod, whatever the arm does. In the game the hook flies to the boss, here to a spot 16 m ahead."""
    tip, b = np.array(tuple(f.tip)), f.parts['Bobber']['at']; rest = tip[2] - b[2]; spot = np.array((0, -16., 5.)); last = 'Rod_%d' % SEG
    def go(q, R, P, Z_):
        a = P[last] + R[last] @ (tip - f.parts[last]['at']); sw = q.get('swing', (0, 0)); L = q.get('line', rest) - q.get('dip', 0); w = turn(radians(sw[0]), radians(sw[1]), 0); h = a + w @ np.array((0, 0, -L)); k = q.get('bite', 0); e = h + (spot - h) * k + np.array((0, 0, 3.5 * sin(pi * k) if 0 < k < 1 else 0)); d = a - e; n = np.linalg.norm(d); d /= n; x = np.cross((0, 1, 0), d); x /= np.linalg.norm(x); F_ = np.stack([x, np.cross(d, x), d], 1)
        B = f.parts['Line']['B']; P['Line'] = a; R['Line'] = F_; g = q.get('big', 0); Z_['Line'] = B @ np.diag((1 + 9 * g, n / rest, 1 + 9 * g)) @ B.T; big = 1 + 15 * g
        for m in ('Bobber', 'Hook', 'Catch'): Z_[m] = np.eye(3) * (1 if m == 'Catch' else big); R[m] = F_ if k == 0 else np.eye(3); P[m] = e + R[m] @ (big * (f.parts[m]['at'] - b))
        c = q.get('pull', 0)
        if c: R['Ruler'] = turn(0, radians(-6), radians(-14)) @ np.eye(3); P['Ruler'] = P['Fore_L'] + R['Fore_L'] @ (HAND_L - f.parts['Fore_L']['at']) + np.array((-.03, -.045, .055))
    return go
def empty_(m, p): m.lathe(p, Z, [(-.001, .001), (.001, .001)], M('white'), 3); return m      # a point for the boss to hang on


# ---------------------------------------------------------------- the show, 12.4 seconds. Times are on purpose: every pause is part of the joke
BEATS = [(0.0, 'Bite', 'The bobber dips twice'), (1.0, 'Look', 'One brow, then the head turns to the boss'), (2.1, 'Cast', 'The rod grows, eight clicks'), (3.2, 'Hooked', 'The boss stops. Take him over from here: he hangs on Catch'), (3.9, 'Yank', 'Up he goes, upside down'), (4.7, 'Hang', 'Swings to a stop'), (5.6, 'Measure', 'One eye closed, a ruler of 15 centimetres'), (7.5, 'No', 'He shakes his head'), (8.4, 'Sign', 'The sign turns: TOO SMALL'), (9.0, 'Silence', 'Nothing moves. Nothing at all'), (10.2, 'Throw', 'A little swing back, then a flick of the wrist'), (10.42, 'Release', 'Let go here: the boss flies off to the sea'), (11.1, 'Fold', 'The rod clicks back together'), (12.0, 'Plop', 'The bobber is back in the bucket, the sign turns back')]
T1 = 12.4
def still(t): return dict(Ruler=dict(size=.001), dip=.004 * S(t, 2) - (.010 * sin((t - 5) / .5 * pi) if 5 < t < 5.5 else 0), Lid_L=(K(t, (6.4, 0), (6.5, 40), (6.6, 0)), 0, 0), Lid_R=(K(t, (6.4, 0), (6.5, 40), (6.6, 0)), 0, 0))
def lift(t):      # how steep the rod is, in degrees above where he always holds it
    return K(t, (1.9, 0), (2.15, 22), (2.5, -34), (3.2, -30), (3.85, -34), (4.25, 28), (4.7, 14), (5.0, 17), (10.15, 17), (10.34, 33), (10.40, 30), (10.56, -4), (10.9, 20), (11.5, 0))
def out(t, i):      # piece i slides out, biggest first, and in again, smallest first
    return K(t, (2.15 + .10 * i, 0), (2.24 + .10 * i, 1), (11.0 + .08 * (SEG - i), 1), (11.08 + .08 * (SEG - i), 0))
def bend(t): return K(t, (3.2, 0), (3.6, .6), (3.85, 1.2), (4.2, 5.4), (4.5, 2.4), (4.8, 3.6), (5.1, 3.0), (10.2, 3.0), (10.34, .8), (10.46, 6), (10.60, -3.5), (10.78, 1.8), (10.95, 0))
def too_small(t):
    q = {}; dip = -.055 * (max(0, sin(tau * t * 1.6)) if t < .62 else 0) - .02 * shake(t, .62, 3, 6); a = lift(t); turn = K(t, (1.25, 0), (1.8, -26), (2.4, -8), (3.3, -8), (4.0, -8), (5.0, -8), (11.4, -8), (12.0, 0)); look_up = K(t, (1.3, 0), (1.8, -14), (2.5, -4), (3.9, -4), (4.3, -30), (8.3, -30), (8.6, -8), (9.0, -30), (10.3, -30), (10.6, -36), (11.1, -20), (11.7, 0)); no = 13 * sin((t - 7.5) / .8 * tau * 1.5) if 7.5 < t < 8.3 else 0
    q['Head'] = (look_up, 0, turn + no); q['Hat'] = (6 * shake(t, 4.25, 3, 4) + 4 * shake(t, 10.5, 3, 4), 0, 0); q['Body'] = (K(t, (2, 0), (2.15, -5), (2.5, 7), (3.85, 7), (4.2, -9), (4.7, -5), (10.2, -5), (10.3, 5), (10.55, -8), (11.2, 0)), 0, 0)
    wide = K(t, (1.2, 0), (1.5, -26), (2.4, -18), (4.5, -10), (11, -10), (11.8, 0)); one = K(t, (5.9, 0), (6.05, 62), (7.35, 62), (7.5, 0)); q['Lid_L'] = (wide, 0, 0); q['Lid_R'] = (wide + one, 0, 0); q['Brow_L'] = dict(rot=(0, 0, 0), move=(0, 0, K(t, (.75, 0), (.9, .030), (2.3, .012), (5.9, .012), (6.05, .030), (7.4, .030), (7.6, .0), (11.8, 0)))); q['Brow_R'] = dict(rot=(0, 0, 0), move=(0, 0, K(t, (1.2, 0), (1.4, .02), (5.9, .01), (6.05, -.014), (7.35, -.014), (7.5, 0))))
    q['Arm_R'] = (-a * .55, 0, 0); q['Fore_R'] = (-a * .45, 0, 0); b = bend(t); ext = [out(t, i) for i in range(1, SEG + 1)]
    for i in range(1, SEG + 1): q['Rod_%d' % i] = dict(rot=(b * (.45 + .16 * i), 0, 0), move=tuple(UP * (REACH - STEP) * ext[i - 1]), size=1); fat = 1 + 3.2 * ext[i - 1]; q['Rod_%d' % i]['size'] = fat; q['Tube_%d' % i] = dict(size=(fat, 1, fat), stretch=1 + ext[i - 1] * (REACH - STEP) / (STEP * .98))
    q['Crank'] = (720 * K(t, (3.9, 0), (4.4, 1), (11.0, 1), (12.0, 3), soft=False), 0, 0); q['line'] = K(t, (2.4, .68 + dip * 0), (3.15, 2.6), (3.8, 2.6), (4.3, 2.2), (10.4, 2.2), (10.7, 4.5), (11.2, 1.0), (11.8, .68)); q['dip'] = dip; q['swing'] = (26 * shake(t, 4.3, .55, .9), 14 * shake(t, 4.3, .43, .8)); q['big'] = K(t, (2.4, 0), (3.1, 1), (10.9, 1), (11.5, 0)); q['bite'] = K(t, (2.4, 0), (3.1, 1), (3.85, 1), (4.25, 0))
    pull = K(t, (5.4, 0), (5.75, 1), (7.4, 1), (7.75, 0)); q['Arm_L'] = (-91 * pull, -41 * pull, -20 * pull); q['Fore_L'] = (27 * pull, -52 * pull, 43 * pull); q['pull'] = pull; q['Ruler'] = dict(size=max(.001, K(t, (5.44, .001), (5.60, 1), (7.50, 1), (7.66, .001)))); q['Sign'] = (0, 0, K(t, (8.4, 0), (8.55, -20), (8.9, 200), (9.0, 180), (11.9, 180), (12.25, 372), (12.35, 360)))
    return q
CLIPS = {'Gnorman': dict(Idle=Clip(8, still, True, 'Nothing. He blinks once'), TooSmall=Clip(T1, too_small, False, 'The moment a boss walks past'))}
FINDS = dict(Gnorman=gnome)
