"""Ride Ring: one of King Kelvin's secret spare swim rings, big enough to surf through. He can't swim, and nobody is supposed to know.

The seahorse is the one from his own swim ring. The ring can't swim either, so it wears water wings.
Front faces -Y, towards the car. Origin: the middle of the opening, on the water."""
from kit import *

MID, BIG, TUBE = V((0, 0, 2.3)), 4.4, .82              # middle of the hole, radius of the ring, radius of its tube
RING = Matrix.Translation(MID) @ FRONT                  # its X is right, its Y is up, its Z looks at the car
NECK, HEAD, CROWN = V((0, 0, 7.2)), V((0, -.35, 9.0)), V((.12, -.12, 10.15))
WING = 208.                                             # degrees round the ring where the left water wing sits
BONES = {'root': ((0, 0, 0), None), 'ring': (MID, 'root'), 'neck': (NECK - Z * .5, 'ring'), 'head': (HEAD, 'neck'), 'crown': (CROWN - Z * .35, 'head'), 'wing.L': (MID + V((BIG * cos(radians(WING)), 0, BIG * sin(radians(WING)))), 'ring'), 'wing.R': (MID + V((-BIG * cos(radians(WING)), 0, BIG * sin(radians(WING)))), 'ring'), 'foam': ((0, 0, 0), 'root')}
STRIPE = 360 / 14


def build(b):
    # ---- the ring: fat stripes, pinched where the sheets are welded
    b.bone = 'ring'; b.m = RUBBER; 
    def pinch(a, w): k = abs(((a + STRIPE / 2) % STRIPE) / STRIPE - .5) * 2; return 1 - .055 * k ** 6 + .012 * sin(radians(w * 6)) * k ** 3
    def paint(a, w):
        c = YELLOW if int((a + STRIPE / 2) // STRIPE) % 2 else '0fa7a6'
        return mix(c, 'ffffff', .10 * max(0, sin(radians(a)) * cos(radians(w))))
    n, m, across, tall = ((70, 16, 30, 6), (42, 12, 20, 6), (28, 8, 14, 4), (14, 6, 8, 4))[b.level]; b.d = -1 if b.level else 0      # built coarser for the lighter versions, so the stripes stay straight
    b.torus(BIG, TUBE, paint, RING, n, m, wob=pinch)
    b.d = 2
    for r, up in ((BIG + TUBE + .035, 0), (BIG - TUBE - .03, 0)): b.torus(r, .055, CREAM, RING @ scale(1, 1, .55), 56, 4)            # the welded seam, outside and inside
    # ---- printed ribbon on the front and the back, with what the king wants you to believe
    b.d = 0
    def onto(front, up=90., R=BIG):
        """Bends a line of letters round the top of the ring. The surface of the tube carries it."""
        s = 1 if front else -1
        def f(x, y, z): a = radians(up) - s * x / R * s; t = clamp(y / TUBE, -.95, .95); q = (TUBE + .02 + z) * sqrt(1 - t * t); r = BIG + (TUBE + .02 + z) * t; k = V((s * r * cos(a), r * sin(a), s * q)); return RING @ k
        return f
    for front, text, wide, size in ((1, "NOT THE KING'S", 54, 1.04), (0, 'HE CAN SWIM', 45, 1.04)):
        f = onto(front); m, g = across, tall; b.d = -1 if b.level else 0; h = .58; P = []; W = radians(wide) * BIG
        for i in range(m + 1):
            for j in range(g + 1): x = W * (2 * i / m - 1); y = h * (2 * j / g - 1); e = .09 * (abs(j / g * 2 - 1) > .99); P.append(f(x, y, .05 - e))
        b.add(P, [[i * (g + 1) + j, (i + 1) * (g + 1) + j, (i + 1) * (g + 1) + j + 1, i * (g + 1) + j + 1] for i in range(m) for j in range(g)], [CREAM if 0 < j < g - 1 else RED for i in range(m) for j in range(g)], True)
        b.d = 1; b.letters(text, size, INK, lambda x, y, z: f(x, y, z + .07), .05, (-.25, 0, .25), 1.1, 1); b.d = 0
    # ---- valve, blown up by mouth
    b.d = 1; K = RING @ rot('Z', -63) @ at(BIG, 0, 0) @ rot('X', -14) @ at(0, 0, TUBE); b.lathe([(.34, -.05), (.3, .05), (.17, .08), (.16, .3), (.21, .32), (.21, .42), (.12, .44)], 14, [CREAM, CREAM, CREAM, PINK, PINK, PINK], K); b.tube([K @ V(p) for p in ((.2, 0, .1), (.42, .05, .2), (.5, .1, .45))], .035, 6, PINK); b.d = 0
    # ---- water wings
    for k, name in ((-1, 'wing.L'), (1, 'wing.R')):
        b.bone = name; a = WING if k < 0 else 180 - WING; K = RING @ rot('Z', a) @ at(BIG, 0, 0) @ rot('X', -90)
        prof = [(TUBE + .0, -.62), (TUBE + .22, -.72), (TUBE + .42, -.62), (TUBE + .50, -.38), (TUBE + .40, -.1), (TUBE + .34, 0), (TUBE + .40, .1), (TUBE + .50, .38), (TUBE + .42, .62), (TUBE + .22, .72), (TUBE + .0, .62)]
        b.lathe(prof, 28, [PINK, PINK, PINK, PINK, 'ffd9e4', 'ffd9e4', PINK, PINK, PINK, PINK], K, True, (False, False))
        b.d = 1
        for i in range(6): t = tau * (i + .5) / 6; b.ball(K @ V(((TUBE + .47) * cos(t), (TUBE + .47) * sin(t), .37)), .13, WHITE, 8, 5)
        b.d = 0
    # ---- the seahorse, melted into one skin
    b.bone = lambda p: {'ring': 1 - ease((p.z - 6.7) / .7), 'neck': ease((p.z - 6.7) / .7) * (1 - ease((p.z - 7.7) / .8)), 'head': ease((p.z - 7.7) / .8)}
    S = [((0, .05, 6.75), (.95, .85, .7)), ((0, .1, 6.9), (0, .3, 7.7), .74, .6), ((0, .3, 7.7), (0, .05, 8.6), .6, .72), (HEAD + V((0, .1, .12)), (1.08, .98, .92)), (HEAD + V((0, -.5, -.28)), (.86, .7, .58)), (HEAD + V((-.62, -.55, -.24)), (.42, .4, .38)), (HEAD + V((.62, -.55, -.24)), (.42, .4, .38)),
         (HEAD + V((0, -.8, -.36)), HEAD + V((0, -1.95, -.52)), .40, .29), (HEAD + V((0, -1.95, -.52)), (.44, .3, .42))]
    def skin(p):
        q = p - HEAD; c = mix('ffae3d', SEAHORSE, clamp((9.4 - p.z) / 1.4)); c = mix(c, 'f0641e', clamp((7.6 - p.z) / 1.2) * .5)
        if p.y < .02 and p.z < 8.35 and abs(p.x) < .47: c = mix('ffe3a1', 'ffcf74', .5 + .5 * sin(p.z * 15)) if abs(p.x) < .42 else c
        for x in (-.72, .72): c = mix(c, 'ff6a5e', .75 * clamp(1.25 - (q - V((x, -.78, -.3))).length / .3))
        return c
    b.sculpt(S, skin, .085, 5, 2300)
    b.bone = 'head'; tip = HEAD + V((0, -2.22, -.54)); b.lathe([(.2, .0), (.36, .02), (.42, .12), (.36, .22), (.2, .23), (.17, .06)], 18, ['ffb850', 'ffb850', 'ff9c3c', 'ff9c3c', '6b1226'], Matrix.Translation(tip) @ FRONT @ scale(1, 1, .8), True, (False, False)); b.ball(tip + V((0, .0, 0)), (.24, .1, .24), '6b1226', 14, 8)
    b.d = 1
    for x in (-.13, .13): b.ball(tip + V((x * 1.15, .55, .36)), (.05, .08, .04), 'b5461c', 8, 5)
    b.d = 0
    for k in (-1, 1): b.eye(HEAD + V((k * .54, -.62, .36)), .56, (k * .10 - .0, -1, -.16), '19a39d', 24, 'ffa63c', k * 12, 30)
    for k in (-1, 1):                                    # ears like little fans, ribbed
        P = []; F = []; C = []; m = 6
        for side in (-1, 1):
            for r in (0, .55, 1.):
                for i in range(2 * m + 1): t = i / (2 * m); a = radians(-38 + 112 * t); l = r * (.98 + (.13 if i % 2 == 0 else -.10)) * (1 - .25 * abs(t - .45)); P.append(HEAD + V((k * (.86 + l * cos(a)), .12 + .34 * r + side * (.09 - .05 * r) + (.05 if i % 2 else -.03) * r, .05 + l * sin(a))))
        w = 2 * m + 1; j0 = 3 * w
        for r in (0, 1):
            for i in range(2 * m): q = [r * w + i, r * w + i + 1, (r + 1) * w + i + 1, (r + 1) * w + i]; F += [q, [j0 + x for x in q[::-1]]]; C += [('ffd76e' if i // 2 % 2 else 'ff7a4e') if r else 'ff8f2e'] * 2
        for i in range(2 * m): F.append([2 * w + i, 2 * w + i + 1, j0 + 2 * w + i + 1, j0 + 2 * w + i]); C.append('ffe6a8')
        F += [[0, w, j0 + w, j0], [w, 2 * w, j0 + 2 * w, j0 + w], [2 * m, j0 + 2 * m, j0 + w + 2 * m, w + 2 * m], [w + 2 * m, j0 + w + 2 * m, j0 + 2 * w + 2 * m, 2 * w + 2 * m]]; C += ['ff8f2e'] * 4
        b.add(P, [f[::-k] for f in F], C, True, None, .01)
    b.bone = lambda p: {'neck': 1 - ease((p.z - 8.) / .6), 'head': ease((p.z - 8.) / .6)}
    for i, (y, z, r) in enumerate(((.98, 7.25, .30), (.98, 7.75, .32), (.82, 8.28, .34), (.98, 8.85, .36), (1.02, 9.4, .33))): b.ball((0, y, z), (.15, r, r * .85), 'ffd76e', 12, 8)          # bumps down the back
    b.bone = 'head'
    for k in (-1, 1): K = Matrix.Translation(HEAD + V((k * .60, -.98, 1.0))) @ rot('Y', k * 24) @ rot('X', 14); b.ball((0, 0, 0), (.42, .13, .13), 'b5461c', 12, 7, K)      # worried brows
    # ---- a paper crown, because he insisted
    b.bone = 'crown'; b.m = PAINT; K = Matrix.Translation(CROWN) @ rot('Y', 9) @ rot('X', -6); n = 24
    b.lathe([(.80, -.34), (.86, -.32), (.86, -.12), (.80, -.10)], n, [GOLD, 'ffd65a', GOLD], K, True, (True, False)); b.ball((0, 0, -.08), (.76, .76, .52), 'c22436', 18, 9, K)
    for i in range(6):
        t = tau * i / 6 - pi / 2; Q = K @ rot('Z', degrees(t)) @ at(.83, 0, -.12) @ rot('Y', 8); w, h = .30, 1.0; o = [(-.24, 0), (.24, 0), (w, .38), (.2, .72), (0, h), (-.2, .72), (-w, .38)]; m = len(o)
        P = [(x, y, z) for x in (-.05, .06) for y, z in o] + [(.10, 0, .42), (-.09, 0, .42)]; F = [[m + j, m + (j + 1) % m, 2 * m] for j in range(m)] + [[(j + 1) % m, j, 2 * m + 1] for j in range(m)] + [[j, (j + 1) % m, m + (j + 1) % m, m + j] for j in range(m)]
        b.add(P, F, [('ffd65a' if j in (1, 2, 3) else GOLD) for j in range(m)] + [GOLD] * m + ['ffe48a'] * m, False, Q); b.ball(Q @ V((0, 0, h + .08)), .115, (PINK, '0fa7a6')[i % 2], 10, 6)
        b.d = 1; b.ball(K @ rot('Z', degrees(t) + 30) @ V((.86, 0, -.22)), (.09, .09, .09), ('0fa7a6', PINK)[i % 2], 8, 5); b.d = 0
    # ---- foam where the ring stands in the water
    b.bone = 'foam'; b.m = PAINT; r = brush.Random(5)
    for k in (-1, 1):
        a = asin(-MID.z / BIG); cx = k * BIG * cos(a)
        for i in range(12): t = tau * i / 12 + r.uniform(-.1, .1); q = r.uniform(.3, .52); b.ball((cx + 1.42 * cos(t), 1.12 * sin(t), .02 + .1 * q), (q, q, q * .72), mix(FOAM, 'bfe6e4', r.uniform(0, .5)), 7, 5)
    b.d = 0; b.bone = 'root'; b.soften(ground=0)


def clips(rig):
    w = lambda f, n, k=1, p=0.: sin(tau * k * (f - 1) / (n - 1) + p)
    def bob(f):
        n = 49; s = w(f, n); move(rig, 'ring', turn=(('Y', 3.5 * s), ('X', 2.5 * w(f, n, 1, 1.2))), size=(1 + .012 * w(f, n, 2), 1, 1 - .012 * w(f, n, 2)), shift=(0, 0, .16 * w(f, n, 1, .6)))
        move(rig, 'neck', turn=(('Y', -5 * w(f, n, 1, -.5)), ('X', 3 * w(f, n, 2)))); move(rig, 'head', turn=(('Y', -6 * w(f, n, 1, -.9)), ('Z', 9 * w(f, n, 1, .4)), ('X', 4 * w(f, n, 2, -.6)))); move(rig, 'crown', turn=(('Y', 6 * w(f, n, 1, -1.6)),), shift=(0, 0, .03 + .03 * w(f, n, 2, -1)))
        for q, k in (('wing.L', 0), ('wing.R', 2)): move(rig, q, size=1 + .035 * w(f, n, 2, k))
        move(rig, 'foam', size=(1 + .03 * w(f, n, 2), 1 + .05 * w(f, n, 2), 1))
    clip(rig, 'Ring_Bob', 49, bob)
    def appear(f):
        g = keys(f, ((1, .02), (10, 1.12), (15, .95), (19, 1.03), (23, 1))); move(rig, 'ring', size=(g, g * keys(f, ((1, .3), (9, .6), (15, 1.15), (23, 1))), g), turn=(('Y', keys(f, ((1, -40), (13, 5), (19, -2), (23, 0)))),), shift=(0, 0, keys(f, ((1, -3.2), (11, .5), (17, -.12), (23, .09)))))
        move(rig, 'neck', turn=(('X', keys(f, ((1, -60), (12, -40), (18, 12), (23, 0)))),)); move(rig, 'head', turn=(('X', keys(f, ((1, -40), (13, -30), (19, 14), (23, 0)))),)); h = keys(f, ((1, 0), (9, 0), (15, .9), (21, 0), (23, .03))); move(rig, 'crown', shift=(0, 0, h), turn=(('Z', keys(f, ((9, 0), (21, 360)))),))
        move(rig, 'foam', size=keys(f, ((1, .3), (8, 1.5), (23, 1))))
    clip(rig, 'Ring_Appear', 23, appear, 1)
    def got(f):
        """Closes round the car like a hug, spins, and pops. The game moves the ring along with the board."""
        g = keys(f, ((1, 1), (4, 1.14), (13, .62), (16, .74), (19, .01))); move(rig, 'ring', turn=(('Y', keys(f, ((1, 0), (4, -14), (18, 340)))),), size=(g, g * keys(f, ((1, 1), (6, 1.3), (16, .8))), g), shift=(0, 0, keys(f, ((1, 0), (16, -.6)))))
        move(rig, 'neck', turn=(('X', keys(f, ((1, 0), (5, -24), (12, 18), (18, 0)))),)); move(rig, 'head', turn=(('X', keys(f, ((1, 0), (5, -22), (12, 14)))),)); move(rig, 'crown', shift=(0, 0, keys(f, ((1, 0), (4, .2), (11, 1.5), (19, 2.4)))), turn=(('Y', keys(f, ((3, 0), (19, 300)))),), size=keys(f, ((14, 1), (19, .01))))
        move(rig, 'foam', size=keys(f, ((1, 1), (6, 1.35), (12, .01))))
    clip(rig, 'Ring_Collect', 19, got, 1)


SPEC = dict(name='Ride Ring', build=build, bones=BONES, clips=clips, lods=(.5, .2, .07), view=((0, 0, 4.4), 14.5))
