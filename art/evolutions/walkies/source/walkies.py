"""Walkies, the evolution of the tornado drift. The pink tornado has always worn boxers. Now he is one: ears, fangs, a wagging tail,
a spiked collar round his middle and a name tag that spoils the effect. He leans away from the car with all his weight.

The body, the trouser legs and the way he sways come from tornado.py of more-weapons, whose helpers are used here."""
text = open(MORE + '/tornado.py', encoding='utf8').read(); exec(text[:text.index('def tornado():')])
PRE, FILE, GLOW = 'Walkies', 'walkies', .30
ZC, RC = 2.98, 1.20                                 # height and radius of the collar
LEAN = 12                                           # degrees he leans back in the loop
SEATS = [(20, 2.9, 2.6), (200, 2.9, 3.0), (75, 3.35, 4.2), (195, 3.4, 4.5), (315, 3.35, 4.0), (30, 3.75, 5.7), (150, 3.75, 5.4), (270, 3.8, 5.8)]


def dog():
    root = empty('Walkies'); up = lambda x, y, z, d=.5: ((x, y, z), (x, y, z + d))
    bones = {'root': (*up(0, 0, 0), None), 'foot': (*up(.44, 0, .05), 'root'), 'hips': (*up(0, 0, 1.9, .4), 'root'), 'leg': ((-.40, 0, 1.35), (-.8, 0, .7), 'hips')}
    for k, z in SPIN: bones[k] = (*up(0, 0, z), 'root')
    bones.update({'face': ((0, 0, 4.6), (0, -.6, 4.6), 'root'), 'eye.L': ((.52, -1.5, 5.0), (.52, -1.9, 5.0), 'face'), 'eye.R': ((-.52, -1.5, 5.0), (-.52, -1.9, 5.0), 'face'),
                  'brow.L': ((.55, -1.9, 5.55), (.9, -1.9, 5.55), 'face'), 'brow.R': ((-.55, -1.9, 5.55), (-.9, -1.9, 5.55), 'face'), 'tongue': ((.30, -1.35, 3.75), (.8, -1.6, 3.5), 'face'), 'tongue_tip': ((.8, -1.62, 3.5), (1.3, -1.6, 3.55), 'tongue'),
                  'sock': ((-.95, -1.55, 4.25), (-1.6, -1.6, 4.2), 'face'), 'sock_tip': ((-1.9, -1.6, 4.2), (-2.4, -1.6, 4.1), 'sock'), 'collar': (*up(0, 0, ZC, .4), 'root'), 'ring': ((0, -RC - .14, ZC - .1), (0, -RC - .6, ZC - .1), 'collar'),
                  'lead': ((0, -RC - 1.4, ZC - .07), (0, -RC - 1.8, ZC - .07), 'ring'), 'tag': ((0, -RC - .22, ZC - .22), (0, -RC - .22, ZC - .8), 'collar'), 'ear.L': (*up(1.45, -.9, 6.3), 'wind_4'), 'ear.R': (*up(-1.45, -.9, 6.3), 'wind_4'), 'ear_tip.L': (*up(2.35, -1.0, 8.0), 'ear.L'), 'ear_tip.R': (*up(-2.35, -1.0, 8.0), 'ear.R'),
                  'tail': ((0, 1.0, 2.35), (0, 1.7, 2.6), 'hips'), 'tail_tip': ((0, 2.15, 3.2), (0, 2.1, 3.9), 'tail'), 'storm': (*up(0, 0, 6.6), 'root'), **{'bolt_%d' % i: (*up(0, 0, 5.4), 'root') for i in range(3)}, 'suds': (*up(0, 0, .1, .4), 'root')})
    for i, (a, r, z) in enumerate(SEATS): bones['catch_%d' % (i + 1)] = (*up(r * sin(radians(a)), -r * cos(radians(a)), z), 'root')
    # ears hang on the head, not on the turning wind
    for n in ('ear.L', 'ear.R'): bones[n] = (*bones[n][:2], 'face')
    rig = armature('Walkies_Rig', bones, root); b = B()

    helix(b, Z0, H, radius, 5, 2, 34, wt=lambda z: lerpw(z, SPIN))
    v0, f0 = len(b.v), len(b.f); b.mat = 'water'; G = []; n = 30           # inside of the funnel
    for i in range(7):
        s = i / 6; z = H - .02 - 1.9 * s ** 1.2; r = 2.42 * (1 - s) ** .8 + .02; G.append([b.vt((r * sin(tau * j / n), -r * cos(tau * j / n), z), lerpw(z, SPIN)) for j in range(n)])
    for i in range(6):
        for j in range(n): k = (j + 1) % n; u = lambda q, e: (2 * (q / n + e * .09), .50 - .08 * e); b.fc([G[i][j], G[i][k], G[i + 1][k], G[i + 1][j]], 'WATER', [u(j, i), u(j + 1, i), u(j + 1, i + 1), u(j, i + 1)])
    b.close(v0, f0, Z); b.mat = 'paint'
    # wisps torn from the shoulders
    for i, (a0, z, r, l, w, k) in enumerate(((125, 5.55, 1.95, 85, .24, 1.30), (320, 5.1, 1.75, 60, .18, 1.28), (150, 4.3, 1.42, 75, .18, 1.34), (60, 3.75, 1.3, 70, .16, 1.36))):
        pts, q = [], []
        for j in range(9): t = j / 8; a = radians(a0 + l * t); rr = r * (1 + (k - 1) * t ** 1.3); pts.append((rr * sin(a), -rr * cos(a), z + .45 * t * w / .3)); g = sin(pi * (.12 + .88 * t)) ** .7; q.append((w * .42 * g + .002, w * g + .004))
        q[-1] = (0, 0); b.tube(pts, q, 'pinklt' if i % 2 else 'pink', 8, up=Z, ws=[lerpw(z, SPIN)] * 9)

    # the leg he digs into the sand, and what flies up
    b.bone = 'foot'; helix(b, .04, 1.75, lambda z: .12 + .36 * min(1, z / 1.3) ** .8, 3, 2, 20, cx=.44, cu=1); b.bone = 'suds'
    for i in range(15): a = tau * i / 15; r = .72 + .26 * sin(i * 2.7); q = .16 + .10 * abs(sin(i * 1.9)); b.ball((.44 + r * sin(a), -r * cos(a), q * .62), (q * 1.15, q * 1.15, q), 'foam', 8, 5)
    for i in range(4):
        a0 = 90 * i + 20; pts, q = [], []
        for j in range(7): t = j / 6; a = radians(a0 + 80 * t); rr = .62 + .75 * t; pts.append((.44 + rr * sin(a), -rr * cos(a), .12 + .30 * t * t)); q.append((.05 + .05 * sin(pi * t), .02 + .13 * sin(pi * min(1, .15 + t))))
        q[-1] = (0, 0); b.tube(pts, q, 'pinklt', 6, up=Z)

    # the boxers, as he always wore them
    b.bone = 'hips'; uvh = lambda u, v: (min(1, max(0, u)), .30 + .66 * v)
    b.loft([((0, 0, z), X * r, Y * r * .94) for z, r in ((2.42, 1.02), (2.30, 1.10), (2.0, 1.20), (1.66, 1.24), (1.36, 1.16), (1.14, .96), (1.02, .62), (.98, .02))][::-1], 'hearts', 28, cap=False, uv=uvh, phase=14)
    b.lathe([(1.0, 2.24), (1.075, 2.28), (1.10, 2.36), (1.09, 2.50), (1.04, 2.56), (.98, 2.50)], ['coral', 'cream', 'coral', 'coral', 'coral'], 28, cap=False)
    for s in (1, -1):
        L = [(1.62, .50, .58), (1.36, .52, .62), (1.12, .50, .62), (.92, .48, .64), (.80, .47, .66)] if s > 0 else [(1.62, -.50, .56), (1.36, -.58, .55), (1.08, -.68, .48), (.80, -.80, .50), (.58, -.90, .62)]
        flat = 1 if s > 0 else .74; ws = ['hips'] * 5 if s > 0 else ['hips', {'hips': .6, 'leg': .4}, 'leg', 'leg', 'leg']
        b.loft([((x, 0, z), X * r, Y * r * flat) for z, x, r in L], 'hearts', 20, cap=False, uv=lambda u, v: (.04 + .46 * u + (.48 if s > 0 else 0), .62 - .42 * v), ws=ws, phase=10); z, x, r = L[-1]; b.bone = 'hips' if s > 0 else 'leg'
        with b.at((x, 0, z - .01)): b.tube([V((r * 1.02 * cos(tau * i / 20), r * flat * 1.02 * sin(tau * i / 20), 0)) for i in range(20)], .045, 'coral', 6, up=Z, closed=True)
        if s < 0: b.lathe([(r * .98, z + .02), (.0, z + .30)], 'maroon', 16, T((x, 0, 0), s=(1, .74, 1)), cap=False)
        b.bone = 'hips'

    # the tail comes out of the boxers and curls up
    tw = ['tail', 'tail', {'tail': .6, 'tail_tip': .4}, 'tail_tip', 'tail_tip', 'tail_tip', 'tail_tip']; TP = [(0, .95, 2.30), (0, 1.55, 2.38), (0, 2.12, 2.85), (0, 2.28, 3.55), (0, 1.98, 4.15), (0, 1.55, 4.10), (0, 1.50, 3.78)]
    b.tube(TP, [.20, .26, .32, .32, .25, .16, 0], ['pinkdk', 'pinkdk', 'pink', 'pink', 'pinklt', 'pinklt'], 12, up=X, sm=3, ws=tw)

    # ---- the collar: thick red leather, gold buckle, spikes nobody would argue with
    b.bone = 'collar'; prof = [(RC - .10, -.27), (RC + .03, -.28), (RC + .09, -.23), (RC + .10, .0), (RC + .09, .23), (RC + .03, .28), (RC - .10, .27)]
    b.lathe([(r, ZC + z) for r, z in prof], ['dinodk', 'dinodk', 'dino', 'dino', 'dinodk', 'dinodk'], 44, cap=False)
    for z in (-.19, .19): b.ring((0, 0, ZC + z), RC + .098, .018, 'yellow', 44, 4)
    for i in range(16):
        a = tau * (i + .5) / 16
        if abs((a + pi) % tau - pi) < .3 or abs(degrees(a) - 56) < 11: continue
        d = V((sin(a), -cos(a), 0)); q = d * (RC + .08) + Z * ZC; M = aim(q, d + Z * .10)
        b.lathe([(.205, -.02), (.215, .03), (.175, .06)], 'gold', 14, M); b.lathe([(.165, .04), (.13, .20), (.075, .40), (.028, .56), (0, .60)], 'chrome', 14, M)
    a = radians(56); d = V((sin(a), -cos(a), 0)); M = frame(V((cos(a), sin(a), 0)), Z, d, d * (RC + .12) + Z * ZC)
    o = [(-.24, -.33), (.24, -.33), (.24, .33), (-.24, .33)]; b.tube([M.inverted() @ (M @ V((x, y, 0))) for x, y in o] and [M @ V((x, y, .02)) for x, y in catmull([V((*p, 0)).to_2d() for p in o], 3, True)], .055, 'gold', 8, up=d, closed=True); b.box((.50, .07, .06), 'gold', .02, M @ T((0, 0, .05)))

    # ring and snap hook, where the lead begins
    b.bone = 'ring'; FR = V((0, -RC - .10, ZC - .02)); b.box((.34, .16, .30), 'gold', .05, T(FR)); b.ring((0, 0, 0), (.25, .27), .060, 'gold', 20, 8, M=frame(Y, Z, X, FR + V((0, -.27, -.05))))
    hk = FR + V((0, -.50, -.05)); b.tube([hk + V(p) for p in ((0, .02, .20), (0, .10, .02), (0, .02, -.17), (0, -.16, -.20), (0, -.34, -.12), (0, -.42, 0))], [.055, .062, .065, .065, .07, .08], 'chrome', 10, up=X, sm=3, ends=True)
    b.tube([hk + V(p) for p in ((0, .02, .20), (0, -.14, .22), (0, -.32, .13), (0, -.42, 0))], [.055, .052, .052, .07], 'chrome', 10, up=X, sm=3, ends=True)
    b.lathe([(.10, .36), (.14, .39), (.14, .47), (.10, .50), (.075, .54), (.075, .60), (.12, .63), (.12, .70), (0, .71)], 'chrome', 14, aim(hk, -Y)); b.box((.52, .11, .12), 'chrome', .04, T(hk + V((0, -.74, 0))))

    # name tag: a gold bone
    b.bone = 'tag'; TC = V((0, -RC - .30, ZC - .98))
    o = [(p.x, p.y) for p in catmull([V((x * 1.22, y * 1.22, 0)) for x, y in ((-.55, .15), (-.62, .33), (-.84, .36), (-.93, .18), (-.86, .0), (-.93, -.18), (-.84, -.36), (-.62, -.33), (-.55, -.15), (0, -.17), (.55, -.15), (.62, -.33), (.84, -.36), (.93, -.18), (.86, 0), (.93, .18), (.84, .36), (.62, .33), (.55, .15), (0, .17))], 3, True)]
    b.prism([(x, y * 1.12) for x, y in o], .12, 'yellow', 'gold', .035, FRONT(TC)); lettering(b, 'FLUFFY', .47, .06, 'navy', FRONT(TC + V((0, -.065, -.005)))); b.ring((0, 0, 0), .11, .030, 'gold', 14, 6, M=frame(Y, Z, X, TC + Z * .34)); b.ring((0, 0, 0), .15, .028, 'chrome', 14, 6, M=FRONT(TC + Z * .54 + Y * .06))

    # ---- the face: the old eyes and brows, a lower jaw that sticks out, fangs, and the red sock he has finally caught
    fy = lambda x, z: -(sqrt(max(.05, (radius(z) * 1.13) ** 2 - x * x)) + .10)
    for s in (-1, 1):
        b.bone = 'eye.L' if s > 0 else 'eye.R'; b.eye(V((s * .50, fy(s * .50, 5.0) + .02, 5.02)), (.50, .56) if s < 0 else (.43, .48), (s * .30, -1, -.12), look=(.12, -.05), art='eyemad', n=18, flat=.55)
        b.bone = 'brow.L' if s > 0 else 'brow.R'; z = 5.60 if s < 0 else 5.50
        b.tube([(s * x, fy(s * x, z) - .22, z + h) for x, h in ((.10, -.26), (.38, -.02), (.72, .14), (1.06, .08))], [(.09, .11), (.13, .18), (.12, .15), (.03, .03)], 'maroon', 8, up=Z, sm=2, ends=True)
    b.bone = 'face'
    patch(b, lambda u: ((u - .5) * 2.0, 4.32 + .24 * (2 * u - 1) ** 2), lambda u: ((u - .5) * 1.90, 4.24 - .84 * (1 - (2 * u - 1) ** 2) ** .55), fy, 'grin', 16, 6, depth=.055, side='maroon')
    # muzzle: two soft cheeks above the mouth and a nose
    for s in (-1, 1): b.ball((s * .30, fy(s * .30, 4.56) + .06, 4.55), (.36, .22, .15), 'pinklt', 14, 7, rot=(0, s * 10, 0)); [b.ball((s * (.22 + .13 * i), fy(s * (.22 + .13 * i), 4.56) - .165 + .035 * i, 4.56 - .05 * (i % 2)), .022, 'maroon', 5, 3) for i in range(3)]
    b.ball((0, fy(0, 4.70) - .16, 4.71), (.19, .15, .12), 'ink', 14, 8); b.ball((-.06, fy(0, 4.70) - .285, 4.76), (.05, .03, .03), 'white', 7, 4)
    for s in (-1, 1): b.tube([(s * .60, fy(s * .60, 3.70) - .04, 3.62), (s * .62, fy(s * .62, 3.9) - .10, 3.92), (s * .57, fy(s * .57, 4.2) - .10, 4.20)], [(.135, .10), (.105, .085), 0], 'tooth', 10, sm=3)
    for s in (-1, 1): b.ball((s * 1.06, fy(s * 1.06, 4.72) + .02, 4.68), (.15, .10, .17), 'pinkdk', 8, 5)
    y = lambda x, z: fy(x, z) - .08
    b.tube([(.20, y(.20, 3.92) + .12, 3.86), (.36, y(.36, 3.60) - .06, 3.60), (.62, -1.46, 3.36), (.98, -1.30, 3.34), (1.32, -1.02, 3.48)], [(.17, .05), (.25, .07), (.28, .07), (.26, .065), (.14, .05)], 'tongue', 10, up=V((.4, -.2, 1)), sm=2, ends=True, ws=['tongue', {'tongue': .8, 'tongue_tip': .2}, {'tongue': .35, 'tongue_tip': .65}, 'tongue_tip', 'tongue_tip'])

    # ears, pricked, with the tips folded over
    for s in (-1, 1):
        L, tip = ('ear.L', 'ear_tip.L') if s > 0 else ('ear.R', 'ear_tip.R')
        E = [(s * 1.28, -.95, 6.10), (s * 1.62, -1.0, 6.85), (s * 2.0, -1.0, 7.6), (s * 2.40, -1.08, 8.10), (s * 2.86, -1.28, 8.02), (s * 3.10, -1.40, 7.62)]; w = [(.62, .22), (.74, .22), (.60, .18), (.44, .14), (.27, .10), 0]
        b.tube(E, w, ['pink', 'pink', 'pink', 'pinklt', 'pinklt'], 14, up=Y, sm=4, ws=[L, L, {L: .8, tip: .2}, {L: .3, tip: .7}, tip, tip]); b.tube([(x, y_ - .17, z) for x, y_, z in E[:4]], [(.30, .05), (.46, .08), (.34, .08), (.10, .04)], 'pinkdk', 10, up=Y, sm=3, ws=[L, L, {L: .8, tip: .2}, {L: .3, tip: .7}])

    # the red sock that once turned him pink, between his teeth
    v0 = len(b.v); O = [(-.27, 0), (.27, 0)] + [(p.x, p.y) for p in catmull([V((x, z, 0)) for x, z in ((.28, .55), (.30, .95), (.42, 1.22), (.36, 1.52), (.06, 1.70), (-.45, 1.66), (-1.0, 1.48), (-1.40, 1.16), (-1.42, .86), (-1.18, .72), (-.84, .86), (-.50, .90), (-.31, .74), (-.27, .40))], 2)]
    SK = FRONT((-.80, fy(-.80, 4.2) - .06, 4.18)) @ T(r=(0, 0, 98), s=.92); b.bone = 'sock'; b.prism(O, .30, 'red', 'red', .07, SK)
    b.prism([(p.x, p.y) for p in catmull([V((*p, 0)) for p in ((.16, 1.02), (.34, 1.02), (.475, 1.22), (.40, 1.58), (.16, 1.71), (.02, 1.50))], 2, True)], .33, 'cream', 'cream', .08, SK)
    b.prism([(p.x, p.y) for p in catmull([V((*p, 0)) for p in ((-.96, 1.50), (-1.22, 1.38), (-1.46, 1.16), (-1.48, .84), (-1.20, .68), (-1.04, .76), (-1.08, 1.10))], 2, True)], .33, 'cream', 'cream', .08, SK)
    for z in (.26, .42): b.box((.62, .36, .10), 'cream', .045, SK @ T((.005, z, 0), (90, 0, 0)))
    S_ = SK.inverted()
    for i in range(v0, len(b.v)): t = smoothstep(.55, 1.25, (S_ @ b.v[i]).y); b.w[i] = {'sock': 1 - t, 'sock_tip': t} if 0 < t < 1 else 'sock_tip' if t else 'sock'

    # a thundercloud sits on the rim, with lightning in it
    b.bone = 'storm'; q = random.Random(6)
    for i in range(13): a = tau * i / 13 + .1; r = 2.34 + q.uniform(-.10, .14); s = q.uniform(.60, .80); b.ball((r * sin(a), -r * cos(a), 6.52 + q.uniform(-.10, .06)), (s, s, s * .86), ('rockdk', 'rock')[i % 2], 13, 7)
    for i in range(11): a = tau * i / 11 + .35; r = 2.05 + q.uniform(-.14, .12); s = q.uniform(.46, .70); b.ball((r * sin(a), -r * cos(a), 7.02 + q.uniform(-.08, .16)), (s, s, s * .9), ('rock', 'pinkdk', 'pink')[i % 3], 13, 7)
    b.mat = 'glow'; Zg = [(-.10, .62), (.22, .62), (.10, .16), (.30, .16), (-.14, -.72), (-.02, -.10), (-.26, -.10)]
    for i, (a, r, z, k) in enumerate(((84, 2.85, 5.25, 1.35), (276, 2.85, 5.35, 1.3), (180, 2.8, 5.2, 1.4), (118, 2.3, 4.0, .95), (236, 2.35, 4.2, 1.0), (62, 2.1, 3.9, .80))):
        d = V((sin(radians(a)), -cos(radians(a)), 0)); f_ = -Y if abs(d.y) < .6 else d; b.bone = 'bolt_%d' % (i % 3); b.prism([(x * k, y_ * k) for x, y_ in Zg], .14 * k, 'dinolt', 'dinolt', .03, frame(Z.cross(f_), Z, f_, d * r + Z * z) @ T(r=(0, 0, -12 if a < 180 else 10)))
    b.mat = 'paint'
    b.make('Walkies_Mesh', None, rig=rig, sharp=60)

    def sway(f, N=48, amt=1, lean=LEAN, tug=1):
        """Turning, swaying, and hauling at the lead: two long pulls per loop, each with a shudder at the end"""
        a = tau * (f - 1) / N; D = {}; pull = (.5 - .5 * cos(2 * a)) ** 1.5; L = lean + tug * (4.5 * pull + .8 * sin(12 * a) * pull)
        off = lambda z: V((.13 * (z / H) ** 1.2 * z * .35 * sin(a - z * .42), .06 * (z / H) ** 1.2 * z * .30 * cos(a - z * .42), 0)) * amt
        back = lambda z: V((0, sin(radians(L)) * z * (1 + .05 * z * (z / H) ** 1), (cos(radians(L)) - 1) * z)); bend = lambda z: E3(-L * (.55 + .7 * z / H), 0, 0)
        # the collar holds him back in the middle
        hold = lambda z: V((0, -.16 * exp(-((z - ZC) / .8) ** 2), 0)) * tug * (.4 + pull)
        at_ = lambda z: off(z) + back(z) + hold(z); til = lambda z: bend(z) @ E3(0, degrees((off(z + .2) - off(z - .2)).x / .4), 0); spin = 720 * (f - 1) / N
        for k, z in SPIN: D[k] = about((0, 0, z), til(z) @ E3(0, 0, spin), at_(z))
        D['foot'] = about((.44, 0, 0), E3(-7, 0, spin * 2)); D['suds'] = about((.44, 0, 0), E3(0, 0, spin / 2), k=1 + .12 * pull)
        D['hips'] = about((0, 0, 1.9), til(1.9) @ E3(0, 0, 6 * sin(2 * a)), at_(1.9)); D['leg'] = D['hips'] @ about((-.40, 0, 1.35), E3(22 * sin(4 * a), 24 + 16 * sin(2 * a), 0))
        F = about((0, 0, 4.6), til(4.6) @ E3(1 + 3 * sin(a + 1), 4 * sin(a), 7 * sin(a + .6) + 2.5 * sin(12 * a) * pull), at_(4.6) + V((0, -.20, 0))); D['face'] = F
        for s, k in ((1, 'eye.L'), (-1, 'eye.R')): c = V((s * .50, fy(s * .5, 5.0), 5.02)); D[k] = F @ about(c, k=1 + .04 * sin(4 * a + s) + .05 * pull)
        D['brow.L'] = F @ about((.5, -1.8, 5.5), E3(0, 7 * pull, 0), Z * (.05 * sin(2 * a + .5) - .07 * pull)); D['brow.R'] = F @ about((-.5, -1.8, 5.6), E3(0, -7 * pull, 0), Z * (.05 * sin(2 * a + 2) - .07 * pull))
        D['tongue'] = F @ about((.24, -1.5, 3.86), E3(6 * sin(8 * a), 9 * sin(8 * a), 6 * sin(4 * a + 1))); D['tongue_tip'] = D['tongue'] @ about((.62, -1.4, 3.36), E3(0, 20 * sin(8 * a - 1), 12 * sin(4 * a)))
        D['sock'] = F @ about((-.80, -1.6, 4.18), E3(6 * sin(3 * a), 9 * sin(4 * a), 8 * sin(4 * a + 1))); D['sock_tip'] = D['sock'] @ about((-1.75, -1.65, 4.1), E3(0, 20 * sin(4 * a - .9), 16 * sin(4 * a)))
        for s, n in ((1, 'ear.L'), (-1, 'ear.R')): D[n] = F @ about((s * 1.35, -.95, 6.2), E3(-9 * pull + 4 * sin(4 * a + s), s * (7 * pull + 5 * sin(4 * a + s)), 0), about((0, 0, 0), k=1).translation); D['ear_tip' + n[-2:]] = D[n] @ about((s * 2.2, -1.05, 7.9), E3(6 * sin(4 * a), s * 15 * sin(4 * a - 1 + s), 0))
        C = about((0, 0, ZC), til(ZC) @ E3(5 + 4 * pull, 0, 3 * sin(2 * a)), at_(ZC) + V((0, -.07 * pull, 0))); D['collar'] = C; D['ring'] = C @ about(FR, E3(-L * .2 + 7 + 5 * pull, 0, -3 * sin(2 * a)))
        D['tag'] = C @ about((0, -RC - .22, ZC - .30), E3(L - 8 * pull + 9 * sin(6 * a), 14 * sin(4 * a + .5), 9 * sin(4 * a)))
        wag = 34 * sin(8 * a); D['tail'] = D['hips'] @ about((0, 1.0, 2.35), E3(L * .8, 0, wag)); D['tail_tip'] = D['tail'] @ about((0, 2.15, 2.95), E3(0, .9 * 26 * sin(8 * a - .9), 0))
        D['storm'] = about((0, 0, 6.6), til(6.6) @ E3(0, 0, spin / 2), at_(6.6))
        for i in range(3):      # lightning: two short flashes per loop, one pair after the other
            u = ((f - 1) / N * 2 + i / 3) % 1; D['bolt_%d' % i] = about((0, 0, 5.4), til(5.4), at_(5.4), ease([(0, .03), (.06, 1.12), (.12, .92), (.17, 1.08), (.50, 1.0), (.60, .03), (1, .03)], u))
        for i, (ca, r, z) in enumerate(SEATS): D['catch_%d' % (i + 1)] = about((0, 0, z), til(z) @ E3(0, 0, spin if z < 4 else spin / 2), at_(z)) @ Matrix.Translation(Z * .25 * sin(2 * a + i * 2))
        return D
    absclip(rig, 'Fluffy_Loop', 49, sway)

    def appear(f):
        """Pours up from the ground, yanks his shorts up, and runs into the end of the lead"""
        t = f - 1; k = ease([(0, .05), (8, .55), (13, 1.14), (17, .95), (22, 1.02), (30, 1)], t); lean = ease([(0, -6), (12, -4), (17, LEAN + 16), (22, LEAN - 7), (26, LEAN + 3), (30, LEAN)], t); amt = smoothstep(16, 30, t); D = sway(1 + t - 30 + 48, 48, .5 + .5 * amt, lean, amt)
        base = about((.44, 0, 0), k=max(.03, k))
        for n in list(D): D[n] = base @ D[n]
        shorts = ease([(0, .05), (9, .3), (13, .62), (17, 1.12), (21, .97), (24, 1)], t); drop = ease([(0, 0), (10, -.15), (14, -.95), (18, .12), (24, 0)], t)
        for n in ('hips', 'leg', 'tail', 'tail_tip'): D[n] = Matrix.Translation(Z * drop) @ about((0, 0, 0), k=max(.03, shorts)) @ base.inverted() @ D[n] if t < 24 else D[n]
        c = ease([(0, .03), (11, .03), (16, 1.35), (20, .94), (24, 1)], t); C = V((0, 0, ZC))
        for n in ('collar', 'ring', 'tag'): D[n] = D[n] @ about(C, k=c)
        D['root'] = I4; return D
    absclip(rig, 'Fluffy_Appear', 31, appear)

    def shake(f):
        """The lead is off: he shakes himself like a wet dog, so everybody flies, and is gone with the last wag"""
        t = f - 1; e = smoothstep(0, 4, t) * (1 - smoothstep(20, 27, t)); lean = ease([(0, LEAN), (4, 0), (40, 0)], t); D = sway(1 + t, 48, 1 - smoothstep(0, 5, t) * .8, lean, 1 - smoothstep(0, 4, t)); k = ease([(0, 1), (3, 1.05), (22, 1.10), (26, 1.16), (38, .03)], t)
        for n in list(D):
            z = {'hips': 1.9, 'leg': 1.9, 'tail': 2.0, 'tail_tip': 2.6, 'collar': 3, 'ring': 3, 'tag': 2.4, 'foot': 0, 'suds': 0, 'wind_1': 1.6, 'wind_2': 3.1, 'wind_3': 4.7, 'wind_4': 6.4, 'storm': 6.6}.get(n, 4.8)
            D[n] = about((.44, 0, 0), k=max(.03, k)) @ about((0, 0, 0), E3(0, 9 * e * sin(t * 1.65 - z * .55) * z / H, 30 * e * sin(t * 1.65 - z * .55))) @ D[n]
        for s, n in ((1, '.L'), (-1, '.R')): D['ear' + n] = D['face'] @ about((s * 1.35, -.95, 6.2), E3(0, s * 45 * e * (.5 + .5 * sin(t * 1.65 + s)), 0)); D['ear_tip' + n] = D['ear' + n] @ about((s * 2.2, -1.05, 7.9), E3(0, 40 * e * sin(t * 1.65 - 1.2), 0))
        D['tag'] = D['collar'] @ about((0, -RC - .22, ZC - .30), E3(20 * e, 60 * e * sin(t * 1.65 - 2), 0)); D['root'] = I4; return D
    absclip(rig, 'Fluffy_Shake', 39, shake)
    return root


def lead():
    """One metre of lead along +Y, starting at the origin, like Chain_Meter. Both ends match, so any number make one lead"""
    root = empty('Lead'); b = B(); n = 6
    def strip(z, flip):
        v0, f0 = len(b.v), len(b.f); G = [[b.vt((x, j / n, z * h)) for x, h in ((-.21, .55), (-.17, 1), (0, 1.12), (.17, 1), (.21, .55))] for j in range(n + 1)]; W_ = (0, .10, .5, .90, 1)
        for j in range(n):
            for i in range(4): b.fc([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], 'webbing', [(j / n, W_[i]), (j / n, W_[i + 1]), ((j + 1) / n, W_[i + 1]), ((j + 1) / n, W_[i])])
        b.close(v0, f0, Z * (1 if z > 0 else -1)); return G
    A, C = strip(.055, 0), strip(-.055, 1); v0, f0 = len(b.v), len(b.f)
    for k in (0, 4):
        for j in range(n): b.fc([A[j][k], A[j + 1][k], C[j + 1][k], C[j][k]] if k == 0 else [A[j + 1][k], A[j][k], C[j][k], C[j + 1][k]], 'dinodk', [(.5, .2), (.5, .8), (.6, .8), (.6, .2)])
    b.make('Lead_Meter', root, sharp=70)
    # on top of the washing machine: a gold swivel with the end of the lead knotted round it. +Y points at the tornado
    knot = empty('LeadKnot'); b = B(); b.lathe([(.17, 0), (.18, .02), (.15, .05), (.07, .06), (.055, .10), (.055, .16), (.08, .18), (.05, .22), (0, .225)], 'gold', 18)
    b.tube([V(((.115 + .045 * cos(3 * t)) * cos(2 * t), (.115 + .045 * cos(3 * t)) * sin(2 * t), .125 + .045 * sin(3 * t))) for t in (tau * i / 40 for i in range(40))], (.055, .036), 'dino', 8, closed=True, k=.8)
    b.tube([(0, .08, .13), (0, .20, .13), (0, .32, .13)], [(.08, .05), (.13, .05), (.27, .070)], 'dino', 10, up=Z, sm=2, k=.7); b.tube([(-.10, -.05, .13), (-.20, -.13, .10), (-.27, -.16, -.02), (-.29, -.17, -.12)], [(.06, .03), (.075, .03), (.08, .03), (.085, .03)], 'dino', 8, up=Z, sm=2)
    b.make('LeadKnot_Mesh', knot, sharp=60)
    return root, knot


INSPECT = {'Walkies': (0, 0, 0), 'Lead': (6, 0, 1), 'LeadKnot': (8, 0, 1)}
LODS = {'Walkies_Mesh': (.36, .13), 'Lead_Meter': (.5, .25), 'LeadKnot_Mesh': (.4, .15)}; LOOPS = ('Fluffy_Loop',)


def build():
    collection('Walkies'); a = dog(); return [a, *lead()]


PIECES = {'Walkies': ['catch_%d' % (i + 1) for i in range(8)] + ['lead'], 'Lead': [], 'LeadKnot': []}
