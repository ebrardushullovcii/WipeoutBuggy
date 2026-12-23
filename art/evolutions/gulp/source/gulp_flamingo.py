"""Gulp. The inflatable flamingo no longer pecks, he swallows. He stands on a dinner plate with a bib, and his belly takes the shape of whoever is in it.

Gulp: the car part, six bellies from empty to full. GulpNeck: the neck that does the work. BurpBlast and BurpWord: what comes back out.
"""
C0, RAD, BOT = V((0, .02, .70)), V((.36, .335, .40)), .30          # the full belly: middle, half sizes, lowest point
HEADS = ((1, 0, 1.0), (2, .15, .86), (3, -.15, .86))
UPN = .47                                                       # necks sit this much higher than on the level 5 bird when he is full


def ball_at(az, el, k=1.0):
    """A point on the full belly and the way out from there. az from the front, towards +X."""
    a, e = radians(az), radians(el); n = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); p = C0 + V((n.x * RAD.x, n.y * RAD.y, n.z * RAD.z)) * k
    return p, V((n.x / RAD.x, n.y / RAD.y, n.z / RAD.z)).normalized()


def stuck(az, el, roll=0, k=.97, s=1): p, n = ball_at(az, el, k); return aim(p, n) @ rot('Z', roll) @ scl(s)


# ------------------------------------------------------------------ whoever is inside. +Z is out, +Y is up
def face(b, M, s=1):
    with using(b, 'extra'), b.on(M @ scl(s)):
        b.ball((0, .005, -.02), (.150, .178, .080), 'over', 18, 9)
        for q in (-1, 1):
            b.ball((q * .058, .045, .052), (.043, .050, .026), 'shade', 14, 6); b.ball((q * .057, .045, .062), (.029, .035, .027), 'stretch', 14, 6)
            b.tube([(q * .022, .096, .066), (q * .064, .118, .060), (q * .108, .098, .042)], [(.010, .010), (.015, .014), (.006, .006)], 'stretch', 6, sm=2, ends=True); b.ball((q * .100, -.028, .046), (.034, .030, .024), 'over', 8, 4)
            b.ball((q * .150, .012, -.004), (.026, .040, .030), 'over', 8, 5)
        b.ball((0, .008, .078), (.025, .024, .028), 'stretch', 12, 6)
        # a grin that he cannot hide
        L_ = [(.086 * cos(t), -.052 + .012 * (abs(cos(t)) ** 2)) for t in [pi * k / 12 for k in range(13)]] + [(-.086 * cos(t), -.052 - .058 * sin(t)) for t in [pi * k / 12 for k in range(1, 12)]]
        G = lambda x, y: .066 - 2.4 * x * x - 1.1 * y * y
        v0, f0 = len(b.v), len(b.f); c = b.vt((0, -.070, G(0, -.07) + .004)); e = [b.vt((x, y, G(x, y) + .004)) for x, y in L_]
        for k in range(len(e)): b.fc([c, e[k], e[(k + 1) % len(e)]], 'shade')
        b.close(v0, f0, b.M.to_3x3() @ Z)
        b.tube([(x, y, G(x, y) + .004) for x, y in L_], .0085, 'stretch', 5, up=Z, closed=True)
        b.tube([(x, -.058 + .5 * x * x, G(x, -.058) + .008) for x in (-.066, -.033, 0, .033, .066)], [(.012, .007)] * 5, 'stretch', 6, up=Z, ends=True)


def hand(b, M, s=1, side=1):
    with using(b, 'extra'), b.on(M @ scl(s)):
        b.ball((0, -.01, -.01), (.062, .062, .045), 'over', 12, 6)
        for k, (a, l) in enumerate(((-30, .108), (-10, .128), (10, .126), (31, .104))): t = radians(a); b.tube([(sin(t) * .03, cos(t) * .03, .012), (sin(t) * l * .62, cos(t) * l * .62, .024), (sin(t) * l, cos(t) * l, .016)], [.022, .021, .020], 'stretch', 6, ends=True)
        t = radians(-82 * side); b.tube([(sin(t) * .03, -.02, .010), (sin(t) * .085, .010, .020)], [.024, .021], 'stretch', 6, ends=True)


def foot(b, M, s=1, side=1):
    with using(b, 'extra'), b.on(M @ scl(s)):
        b.loft([((0, y, 0), X * w, Z * h) for y, w, h in ((-.125, .01, .01), (-.115, .036, .036), (-.07, .046, .048), (0, .044, .046), (.06, .060, .052), (.095, .056, .046), (.118, .02, .02))], 'stretch', 12)
        for k in range(5): b.ball((side * (-.054 + .026 * k), .122 - .010 * k - .002 * k * k, .022), .023 - .0026 * k + (.004 if k == 0 else 0), 'stretch', 8, 5)


def swallowed_board(b, c, d, half, w, th):
    """The board went down sideways. Both tips make a tent of him."""
    d = V(d).normalized(); n = (V((0, -1, .1)) - d * V((0, -1, .1)).dot(d)).normalized(); s = d.cross(n); R_ = []
    for k in range(25): q = -1 + 2 * k / 24; g = max(.0, 1 - abs(q) ** 2.3) ** .72; R_.append((V(c) + d * half * q, s * (.010 + w * g), n * (.010 + th * (max(0, 1 - abs(q) ** 3)))))
    with using(b, 'extra'):
        b.loft(R_, 'stretch', 16); b.tube([V(c) + d * half * q + n * (.004 + th * (max(0, 1 - abs(q) ** 3))) for q in [-.93 + 1.86 * k / 20 for k in range(21)]], .008, 'shade', 6, ends=True)


# ------------------------------------------------------------------ a head with a beak that opens
HINGE = V((0, -.045, -.020))


def beak(b, up, jaw):
    """Wide as a shovel. Needs the bones up and jaw. Around the middle of the head, which looks along -Y."""
    top = lambda i, a, d: (a, d if d > 0 else d * .22); low = lambda i, a, d: (a, d if d < 0 else -d * .30)
    b.bone = up; r = catmull([V((y, z, w)) for y, z, w in ((-.05, .020, .078), (-.12, .016, .098), (-.20, .006, .112), (-.28, -.010, .110), (-.345, -.034, .094), (-.395, -.074, .062), (-.418, -.118, .024))], 2); h = catmull([.080, .076, .062, .052, .048, .040, .020], 2)
    b.loft([((0, q.x, q.y), X * q.z, Z * k) for q, k in zip(r, h)], lambda i, j: 'mouth' if j <= 2 or j >= 13 else 'ink' if i > 6 else 'cream', 16, ring=top)
    for s in (-1, 1): b.tube([(s * .036, -.165, .066), (s * .040, -.205, .058)], [(.010, .005), (.006, .004)], 'ink', 7, ends=True)
    b.ball((0, -.055, -.010), (.072, .060, .060), 'mouth', 12, 7)
    b.bone = jaw; r = catmull([V((y, z, w)) for y, z, w in ((-.040, -.030, .074), (-.12, -.024, .094), (-.20, -.030, .108), (-.28, -.044, .104), (-.335, -.062, .080), (-.365, -.078, .034))], 2); h = catmull([.050, .092, .098, .066, .036, .016], 2)
    b.loft([((0, q.x, q.y), X * q.z, Z * k) for q, k in zip(r, h)], lambda i, j: 'mouth' if 4 <= j <= 11 else 'ink' if i > 6 else 'cream' if j in (3, 12) else 'pink', 16, ring=low)
    b.tube([(0, -.06, -.030), (0, -.15, -.030), (0, -.24, -.036), (0, -.295, -.044)], [(.040, .014), (.052, .016), (.050, .014), (.030, .010)], 'tongue', 12, up=Z, sm=2, ends=True)


def head(b, c, k, bone, jaw):
    with b.at(c, (0, 0, 0), k):
        b.bone = bone; b.ball((0, 0, 0), (.115, .135, .115), 'pink', 16, 10); b.tube([(0, .13, .0), (0, .0, .117), (0, -.10, .085)], (.006, .004), 'pinkdk', 5, sm=3)
        for i, (x, z, l) in enumerate(((0, .115, .10), (-.03, .105, .075), (.03, .105, .075))): b.tube([(x, .04, z), (x * 1.6, .065, z + l * .7), (x * 2.2, .12, z + l)], [(.020, .010), (.022, .010), (.006, .005)], 'pinkdk', 6, sm=2, ends=True)      # a little tuft
        for s in (-1, 1):
            d = (s * .55, -1, .22); e = V((s * .073, -.068, .078)); b.ring((0, 0, 0), .062, .017, 'aqua', 16, 6, M=aim(e + V((s * .020, -.030, .006)), d)); b.eye(e, (.058, .062), d, look=(-.10 * s, -.10), art='eyemad', n=14, flat=.62, rim='aqua')
            b.tube([(s * .020, -.128, .128), (s * .066, -.118, .152), (s * .120, -.072, .154)], [(.008, .011), (.015, .019), (.005, .005)], 'navy', 7, sm=2, ends=True)
            b.tube([(s * .108, -.045, .070), (s * .121, .03, .055), (s * .09, .105, .040), (0, .140, .036)], (.013, .007), 'aqua', 6, up=Z, sm=2)
        beak(b, bone, jaw)


# ------------------------------------------------------------------ the car part
def gulp():
    root = empty('Gulp'); root['socket'] = 'flat'; bones = {'root': ((0, 0, 0), None), 'leg': ((0, .02, .05), 'root'), 'body': ((0, .02, BOT), 'leg'), 'belly': ((0, .02, BOT), 'body'), 'ring': ((0, .02, BOT + .27), 'body'), 'duck': ((0, -.36, BOT + .30), 'body'), 'chest': ((0, -.02, 1.05), 'body')}
    for s, n in ((1, 'L'), (-1, 'R')): bones['wing.' + n] = ((s * .31, -.03, .86), 'body')
    for j, x, k in HEADS: bones['neck%d_1' % j] = ((x, -.10, 1.03), 'chest'); bones['neck%d_2' % j] = ((x, -.17, 1.19), 'neck%d_1' % j); bones['head%d' % j] = ((x * 1.5, -.04, 1.33), 'neck%d_2' % j); c = V((x * 2, -.09, 1.075 + UPN)); bones['jaw%d' % j] = (c + HINGE * k, 'head%d' % j)
    spots = {1: (-30, 12), 2: (52, -4), 3: (0, 0), 4: (138, 16), 5: (22, -33)}
    for g, (a, e) in spots.items(): bones['guest_%d' % g] = (ball_at(a, e, .80)[0] if g != 3 else C0, 'belly')
    rig = armature('Gulp_Rig', bones_up(bones), root); b = B(); b.bone = 'root'

    # a dinner plate, bolted down, and what he left on it
    b.box((.50, .42, .020), 'navy', .008, T((0, 0, .010)))
    with using(b, 'extra'): b.lathe([(.16, .012), (.24, .022), (.300, .046), (.303, .054), (.292, .056), (.225, .034), (0, .032)], 'china', 32, T(s=(1, .92, 1)))
    b.ring((0, 0, .0505), .270, .007, 'blue', 32, 5, M=T(s=(1, .92, 1)))
    for i, (x, y, r_, z, c_) in enumerate(((-.17, -.165, 28, .052, 'teal'), (-.215, -.085, -34, .064, 'teal'))):
        with b.on(T((x, y, z), (0, 6 - 12 * i, r_))): b.prism([(.040 * sin(t) * (1 + .22 * cos(t)), .078 * cos(t)) for t in [tau * k / 18 for k in range(18)]], .016, 'yellow', c_, .004); [b.tube([(0, .040, .008), (s * .020, .012, .030), (s * .034, -.020, .008)], .006, c_, 6, sm=2) for s in (-1, 1)]
    b.tube([(.165, -.215, .04), (.165, -.215, .20)], .010, 'wood', 6)
    with using(b, 'extra'): b.prism([(-.165, -.086), (.165, -.086), (.165, .086), (-.165, .086)], .016, 'eat', 'back', .004, FRONT((.135, -.232, .19)) @ T(r=(0, 0, -5)), art=('eat', -.165, -.086, .165, .086))
    # one leg, bending under all this
    b.bone = 'leg'; b.lathe([(.046, .045), (.060, .075), (.044, .105), (.062, .140), (.046, .170), (.064, .205), (.050, .235), (.075, .275), (.09, .32)], 'pinkdk', 14, T((0, .02, 0))); [b.tube([(0, .02, .060), (.13 * sin(a), .02 - .13 * cos(a), .056)], [.040, .026], 'pinkdk', 8, ends=True) for a in (0, -.8, .8)]

    # the belly. The swim ring is a size too small
    b.bone = 'belly'; waist = lambda e: 1 - .17 * exp(-((e + 19) / 11) ** 2)
    with using(b, 'extra'):
        G = [((0, C0.y, C0.z + RAD.z * sin(radians(e))), X * RAD.x * cos(radians(e)) * waist(e), Y * RAD.y * cos(radians(e)) * waist(e)) for e in [-90 + 180 * i / 26 for i in range(27)]]; b.loft([(c, u * (0 if i in (0, 26) else 1), w * (0 if i in (0, 26) else 1)) for i, (c, u, w) in enumerate(G)], 'belly', 36, uv=lambda u, v: (u, v))
    b.tube([(0, .30, .92), (0, .42, 1.00), (0, .47, 1.10)], [(.10, .06), (.085, .04), (.03, .014)], 'pinkdk', 10, sm=2, ends=True)
    b.lathe([(.028, 0), (.028, .02), (.018, .024), (.018, .05), (0, .052)], 'white', 10, aim((0, .345, .62), (0, 1, -.1)))
    # whoever is in there
    b.bone = 'guest_1'; face(b, stuck(-30, 12, 10), 1.02); hand(b, stuck(10, 6, -20, 1.0), 1.0, 1); hand(b, stuck(-74, 18, 22, 1.0), 1.0, -1)
    b.bone = 'guest_2'; foot(b, stuck(44, 8, -24, .985), 1.05, 1); foot(b, stuck(76, 0, 14, .985), 1.05, -1)
    b.bone = 'guest_3'; swallowed_board(b, C0 + V((0, -.03, .02)), (.80, -.10, .56), .56, .125, .115)
    b.bone = 'guest_4'; face(b, stuck(138, 16, 168), 1.05); hand(b, stuck(100, 32, 10, 1.0), 1.0, 1); hand(b, stuck(-150, 20, -8, 1.0), 1.0, -1)
    b.bone = 'guest_5'; hand(b, stuck(30, -36, 170, 1.0), .95, 1); hand(b, stuck(-20, -36, 188, 1.0), .95, -1)
    # the duck ring
    b.bone = 'ring'; rr = .318; z = BOT + .27; q = [(rr * sin(t), .02 - rr * .93 * cos(t), z) for t in (tau * i / 30 for i in range(30))]; b.tube(q, (.062, .062), 'yellow', 12, up=Z, closed=True)
    for t in (.9, 2.1, 4.2, 5.4): b.tube([((rr + .064 * cos(a)) * sin(t), .02 - (rr + .064 * cos(a)) * .93 * cos(t), z + .064 * sin(a)) for a in (radians(-70 + 160 * k / 8) for k in range(9))], .008, 'orange', 5, ends=True)
    b.bone = 'duck'; y = -.325; b.tube([(0, y, z + .02), (0, y - .045, z + .08)], [.052, .046], 'yellow', 10); b.ball((0, y - .055, z + .125), (.080, .076, .066), 'yellow', 14, 9); b.ball((0, y - .130, z + .108), (.044, .036, .011), 'orange', 9, 5); b.ball((0, y - .128, z + .126), (.040, .034, .010), 'orange', 9, 5)
    for s in (-1, 1): b.eye((s * .038, y - .108, z + .155), (.026, .030), (s * .4, -1, .2), art='eye', n=12, flat=.8, rim=None); b.ball((s * .070, y - .085, z + .105), (.022, .02, .018), 'coral', 7, 5)
    # wings with arm floats, knife and fork
    for s, n in ((1, 'wing.L'), (-1, 'wing.R')):
        b.bone = n; b.tube([(s * .27, .00, .87), (s * .385, -.10, .84), (s * .365, -.27, .90)], [(.066, .046), (.064, .040), (.044, .032)], 'pink', 12, up=Z, sm=4, ends=True); b.tube([(s * .345, -.045, .853), (s * .388, -.125, .846)], [(.082, .070), (.080, .068)], 'orange', 12, up=Z, ends=True)
        f = V((s * .365, -.29, .905)); b.ball(f, (.050, .046, .050), 'pink', 12, 8); [b.tube([f + V((s * .035, -.02, .028 - .028 * k)), f + V((0, -.052, .028 - .028 * k)), f + V((-s * .035, -.025, .028 - .028 * k))], .015, 'pinklt', 6, sm=2, ends=True) for k in range(3)]
        b.lathe([(.013, -.13), (.017, -.12), (.013, 0), (.011, .11)], 'chrome', 8, move(f))
        if s > 0:
            b.prism([(-.042, .11), (.042, .11), (.052, .15), (.052, .30), (.034, .30), (.034, .20), (.009, .20), (.009, .30), (-.009, .30), (-.009, .20), (-.034, .20), (-.034, .30), (-.052, .30), (-.052, .15)], .016, 'chrome', 'steel', .003, FRONT(f))
        else: b.prism([(-.020, .10), (.026, .10), (.040, .16), (.040, .27), (.022, .33), (-.020, .345)], .014, 'chrome', 'steel', .003, FRONT(f))
    # the bib, over the top of the belly
    b.bone = 'chest'; nu, nv = 10, 10; v0, f0 = len(b.v), len(b.f); G = []
    for j in range(nv + 1):
        e = 71 - 47 * j / nv; row = []
        for i in range(nu + 1): x = (-1 + 2 * i / nu) * .135; p, n_ = ball_at(degrees(asin(max(-1, min(1, x / (RAD.x * cos(radians(e))))))), e, 1.035 + .012 * sin(i * 1.9) * j / nv + .02 * (j / nv) ** 3); row.append(b.vt(p))
        G.append(row)
    with using(b, 'extra'):
        for j in range(nv):
            for i in range(nu): b.fc([G[j + 1][i], G[j + 1][i + 1], G[j][i + 1], G[j][i]], 'bib', [(i / nu, 1 - (j + 1) / nv), ((i + 1) / nu, 1 - (j + 1) / nv), ((i + 1) / nu, 1 - j / nv), (i / nu, 1 - j / nv)])
        b.close(v0, f0, V((0, -1, .6))); v1, f1 = len(b.v), len(b.f)
        G2 = [[b.vt(b.v[k] + V((0, .008, -.008))) for k in row] for row in G]
        for j in range(nv):
            for i in range(nu): b.fc([G2[j][i], G2[j][i + 1], G2[j + 1][i + 1], G2[j + 1][i]], 'china')
        b.close(v1, f1, V((0, 1, -.6)))
    b.ring((0, 0, 0), (.098, .092), .016, 'red', 20, 7, M=T((0, -.105, 1.095), (24, 0, 0)))
    b.make('Gulp_Mesh', None, rig=rig, sharp=55); b = hitch(); b.make('Gulp_HitchArms', root)

    for j, x, k in HEADS:
        b = B(); n1, n2, h = 'neck%d_1' % j, 'neck%d_2' % j, 'head%d' % j; P_ = catmull([(x * .6, -.07, .50 + UPN), (x, -.155, .62 + UPN), (x * 1.1, -.165, .72 + UPN), (x * 1.35, -.09, .80 + UPN), (x * 1.55, -.035, .88 + UPN), (x * 1.9, -.05, .98 + UPN), (x * 2, -.08, 1.04 + UPN)], 2); m = len(P_) - 1
        r = [(.080 - .020 * i / m) * k * (1 + .13 * sin(i * 2.6)) for i in range(m + 1)]; w = [{n1: 1 - smoothstep(.40, .62, i / m), n2: smoothstep(.40, .62, i / m) * (1 - smoothstep(.70, .9, i / m)), h: smoothstep(.70, .9, i / m)} for i in range(m + 1)]
        b.tube(P_, r, lambda i, j_: 'pinklt' if i % 2 else 'pink', 14, ws=[{a: c for a, c in q.items() if c > 0} for q in w]); head(b, (x * 2, -.09, 1.075 + UPN), k, h, 'jaw%d' % j); b.make('Gulp_Head_%d' % j, None, rig=rig, sharp=60)
        empty('Gulp_Spot_%d' % j, root, (x, -.12, .62 + UPN - .30), size=.1)

    # ------------------------------------------------------------------ how he moves. full: 0 to 5 surfers
    B0 = V((0, .02, BOT)); JP = {j: V((x * 2, -.09, 1.075 + UPN)) + HINGE * k for j, x, k in HEADS}

    def pose(full, sway=(0, 0, 0), wob=0, hd=((0, 0, 0),) * 3, jaw=(0, 0, 0), wing=(0, 0), pop=None, kick=0, duck=0, stretch=0, neck=1):
        """wob: jelly, sideways fat against tall. pop: which guest is just arriving, and how far. kick: phase of the kicks from inside"""
        F = full / 5; lk = 1.10 - .30 * F; tz = .05 + .25 * lk; sx = (.60 + .40 * F) * (1 + wob); sz = (.62 + .38 * F) * (1 - 1.1 * wob + stretch); Q = move((0, 0, tz - BOT)) @ at(B0, E3(*sway).to_4x4())
        D = {'root': I4, 'leg': at((0, .02, .05), scl(1 + .22 * F, 1 + .22 * F, lk)), 'body': Q}; S_ = at(B0, scl(sx, sx, sz)); D['belly'] = Q @ S_
        for g, (a, e) in spots.items():
            p = V(bones['guest_%d' % g][0]); k = max(.001, min(1, full - g + 1) if pop is None or pop[0] != g else pop[1]); jig = 1 + (.07 * sin(kick * 2 + g * 2.1) if k > .5 else 0); n = (p - C0).normalized() if g != 3 else V((0, 0, 0))
            D['guest_%d' % g] = Q @ move((S_ @ p) - p + n * .022 * sin(kick * 2 + g * 2.1)) @ at(p, scl(k * jig * (.80 + .20 * F)) @ rot('Y', 4 * sin(kick + g)))
        r_ = sx * (1 + .05 * F) / 1.05; zr = (S_ @ V((0, 0, BOT + .27))).z - BOT - .27; D['ring'] = Q @ move((0, 0, zr)) @ at((0, .02, 0), scl(r_, r_, 1)); D['duck'] = Q @ move((0, .345 * (1 - r_), zr)) @ at((0, -.325, BOT + .30), rot('X', duck) @ scl(.86 + .24 * F, 1, .86 + .20 * F))
        top = (S_ @ V((0, 0, C0.z + RAD.z))).z - C0.z - RAD.z; CH = Q @ move((0, 0, top)); cs = .74 + .26 * F; D['chest'] = CH @ at((0, -.03, 1.10), scl(sx * .35 + .65, sx * .35 + .65, cs))
        for s, n in ((1, 'wing.L'), (-1, 'wing.R')): i = 0 if s > 0 else 1; p = V((s * .31, -.03, .86)); zz = (S_ @ V((0, 0, .86))).z - .86; D[n] = Q @ move((-s * .31 * (1 - sx), .03 * (1 - sx), zz)) @ at(p, rot('Y', -s * wing[i]) @ rot('X', -abs(wing[i]) * .4))
        for j, x, k in HEADS:
            a = hd[j - 1]; D['neck%d_1' % j] = CH @ at((x, -.10, 1.02), E3(a[0] * .35, a[1] * .4, a[2] * .2).to_4x4() @ scl(neck)); D['neck%d_2' % j] = D['neck%d_1' % j] @ at((x, -.165, 1.19), E3(a[0] * .3, a[1] * .3, a[2] * .3).to_4x4()); D['head%d' % j] = D['neck%d_2' % j] @ at((x * 1.5, -.04, 1.34), E3(a[0] * .5, a[1] * .4, a[2] * .7).to_4x4()); D['jaw%d' % j] = D['head%d' % j] @ at(JP[j], rot('X', jaw[j - 1]))
        return D

    def idle(n):
        def f_(f):
            a = tau * (f - 1) / 48; h = n / 5      # hungry and quick at first. Full, he can only breathe and be kicked
            return pose(n, (1.2 * sin(2 * a), (2.6 - 1.2 * h) * sin(a), 5 * (1 - h) * sin(a)), .012 * sin(2 * a) + .008 * h * sin(4 * a), ((4 * sin(2 * a) - 8 * h, 5 * sin(a), (34 - 18 * h) * sin(a)), (5 * sin(2 * a + 1) - 6 * h, 5 * sin(a + 2), -28 * sin(a + .8)), (4 * sin(2 * a + 2) - 6 * h, -5 * sin(a), 30 * sin(a + 2.2))),
                        tuple(7 + 7 * max(0, sin(3 * a + i * 2)) * (1 - .4 * h) for i in range(3)), (10 * sin(4 * a) * (1 - .5 * h), -10 * sin(4 * a + .5) * (1 - .5 * h)), kick=2 * a, duck=6 * sin(4 * a + 1))
        return f_

    def swallow(n):
        a_, z_ = idle(n - 1), idle(n)
        def f_(f):
            t = f - 1; u = ease([(0, 0), (5, 1.22), (8, .90), (11, 1.05), (14, 1), (16, 1)], t); k = 1 - smoothstep(0, 3, t); e = smoothstep(12, 16, t)
            w = ease([(0, 0), (3, .10), (6, -.08), (9, .05), (12, -.02), (16, 0)], t); P1 = pose(n - 1 + min(1, max(0, u)) if u <= 1 else n + (u - 1) * .6, (0, 0, 0), w, ((-14 * sin(pi * t / 16), 0, 0),) * 3, (7, 7 + 5 * smoothstep(3, 10, t), 7), (0, 0), (n, max(.001, u)), kick=0, duck=20 * w * 5)
            A = a_(1) if t < 3 else z_(1); q = k if t < 3 else e
            return P1 if q <= 0 else {n_: mixm(P1[n_], A[n_], q) for n_ in P1}
        return f_

    def burp(f):
        # it rumbles, it rises, and out they come. The middle head is GulpNeck, so hide the small one
        t = f - 1; full = ease([(0, 5), (18, 5), (22, 2.2), (26, .6), (30, 0), (48, 0)], t); r_ = smoothstep(0, 4, t) * (1 - smoothstep(18, 21, t)); w = r_ * .055 * sin(t * 2.4) + ease([(0, 0), (12, .06), (17, .10), (21, -.12), (26, .08), (30, -.05), (35, .03), (42, 0), (48, 0)], t)
        back = ease([(0, 0), (16, -34), (20, 26), (30, 14), (38, -6), (48, 0)], t); hic = max(0, sin(pi * (t - 38) / 4)) if 38 < t < 42 else 0; A = pose(max(0, full), (ease([(0, 0), (16, 9), (20, -12), (30, -4), (40, 0), (48, 0)], t), 0, 2.5 * r_ * sin(t * 1.9)), w, ((back, 0, 0), (back * .6 - 10 * hic, 0, -30 * r_), (back * .6 - 10 * hic, 0, 30 * r_)),
            (ease([(0, 7), (16, 2), (20, 66), (30, 40), (36, 7), (48, 7)], t),) + (ease([(0, 7), (17, 3), (21, 50), (29, 24), (35, 7), (48, 7)], t) + 22 * hic,) * 2, (24 * r_ * sin(t * 1.3) + 30 * smoothstep(18, 21, t) * (1 - smoothstep(30, 40, t)), -24 * r_ * sin(t * 1.3 + 1) + 30 * smoothstep(18, 21, t) * (1 - smoothstep(30, 40, t))), kick=t * 1.4, duck=22 * r_ * sin(t * 2), stretch=.10 * hic)
        e = 1 - smoothstep(0, 3, t) if t < 4 else smoothstep(43, 48, t); Z_ = idle(5)(1) if t < 4 else idle(0)(1)
        return A if e <= 0 else {n_: mixm(A[n_], Z_[n_], e) for n_ in A}

    def inflate(f):
        # the evolution: the foot pump, the knife and fork, and a very big appetite
        t = f - 1; w = ease([(0, .10), (5, -.10), (10, .07), (15, -.05), (20, .02), (28, 0)], t); q = ease([(0, .25), (6, 1.12), (10, .95), (14, 1.03), (20, 1)], t); A = pose(0, (0, 0, 360 * (1 - smoothstep(0, 18, t)) ** 2), w, ((-24 * sin(pi * t / 28), 0, 0),) * 3, tuple(7 + 50 * max(0, sin(pi * (t - 12 - 3 * i) / 7)) * (12 + 3 * i < t < 19 + 3 * i) for i in range(3)), (50 * sin(pi * min(1, t / 20)), 50 * sin(pi * min(1, t / 20))), stretch=.25 * max(0, sin(pi * t / 9)) * (t < 9))
        A = {n_: at((0, 0, 0), scl(q)) @ M for n_, M in A.items()}; A['root'] = I4; e = smoothstep(22, 28, t); Z_ = idle(0)(1); return A if e <= 0 else {n_: mixm(A[n_], Z_[n_], e) for n_ in A}
    absclip(rig, 'Gulp_Appear', 29, inflate); absclip(rig, 'Gulp_Burp', 49, burp)
    for n in range(1, 6): absclip(rig, 'Gulp_Swallow_%d' % n, 17, swallow(n))
    for n in range(5, -1, -1): absclip(rig, 'Gulp_Idle_%d' % n, 49, idle(n))
    return root


def mixm(A, B_, u):
    """From one movement to another, halfway poses included."""
    a, b_ = A.decompose(), B_.decompose(); q = b_[1].copy()
    if a[1].dot(q) < 0: q.negate()
    return Matrix.LocRotScale(a[0].lerp(b_[0], u), a[1].slerp(q, u), a[2].lerp(b_[2], u))


def hitch(): return hitch_arms_back()


def hitch_arms_back():
    # the level 5 bird's own bracket for the rear bumper
    b = B()
    for x in (-.15, .15): b.tube([(x, -.12, -.013), (x, .40, -.013), (x, .545, -.020)], .024, 'steel', 8, ends=True); b.ring((0, 0, 0), .066, .020, 'chrome', 14, 6, M=frame(Y, Z, X, (x, .60, -.020)))
    return b


# ------------------------------------------------------------------ the neck that does the work
HK = 3.2; NN = 8; HC = V((0, -6.58, .04))


def gulp_neck():
    """Lies along -Y from a Gulp_Spot, like the level 5 neck. At size 1 the open beak closes 7.3 m out and 1.5 m lower on frame 7."""
    root = empty('GulpNeck'); bones = {'root': ((0, 0, 0), None)}
    for i in range(NN): bones['n%d' % (i + 1)] = ((0, -.40 - .80 * i, 0), 'root' if i == 0 else 'n%d' % i)
    bones['head'] = (HC, 'n%d' % NN); bones['jaw'] = (HC + HINGE * HK, 'head'); GP = HC + V((0, -.35, -.03)) * HK; bones['gulp'] = (GP, 'head'); LP = V((0, -3.2, 0)); bones['lump'] = (LP, 'root')
    rig = armature('GulpNeck_Rig', bones_up(bones), root); b = B(); P_, r, w = [], [], []; m = 56
    for i in range(m + 1):
        y = 6.4 * i / m; P_.append((0, -y, 0)); r.append((.160 - .030 * i / m) * (1 + .14 * (1 if i % 4 < 2 else -1) * (0 < i < m))); k = y / .8; j = min(NN - 1, int(k)); u = k - j; q = {}
        for g, c in ((j - 1, max(0, .5 - u)), (j, 1 - abs(u - .5)), (j + 1, max(0, u - .5))):
            if c > 0: n_ = 'n%d' % (max(0, g) + 1) if g < NN else 'head'; q[n_] = q.get(n_, 0) + c
        w.append(q)
    b.tube(P_, r, lambda i, j: 'pinklt' if (i // 2) % 2 else 'pink', 16, ws=w); head(b, HC, HK, 'head', 'jaw')
    # somebody on his way down, head first
    b.bone = 'lump'; n = 30; hl = 1.02
    with using(b, 'extra'), b.on(move(LP)):
        rows = []
        for i in range(n + 1): q = -1 + 2 * i / n; e = .13 + .30 * max(0, 1 - abs(q) ** 2.4) ** .9 + (.045 * exp(-((q - .48) / .22) ** 2)); e *= 1 + .045 * (1 if i % 4 < 2 else -1); rows.append(((0, q * hl, 0), X * e, Z * e))
        b.loft(rows, lambda i, j: 'stretch' if (i // 2) % 2 else 'skin', 20)
        out = lambda a, y, r_: frame(V((cos(radians(a)), 0, sin(radians(a)))).cross(V((0, 1, 0))) * -1, V((0, 1, 0)), V((cos(radians(a)), 0, sin(radians(a)))), V((cos(radians(a)) * r_, y, sin(radians(a)) * r_)))
    b.on(move(LP)); face(b, out(90, .46, .40), 1.55); face(b, out(-90, .46, .40), 1.55) if 0 else None
    for s in (-1, 1): hand(b, out(90 - s * 62, .60, .415), 1.55, s); foot(b, out(90 - s * 34, -.52, .30) @ rot('Z', 180), 1.35, s)
    b.M = b.stack.pop(); b.make('GulpNeck_Mesh', None, rig=rig, sharp=60)
    for n_, bone, p in (('GulpNeck_Guest', 'gulp', GP), ('GulpNeck_Beak', 'head', HC + V((0, -.40, -.09)) * HK)):
        e = empty(n_, None, size=.25); e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = bone; e.matrix_world = Matrix.Translation(p) @ (frame(X, -Z, Y) if n_ == 'GulpNeck_Guest' else I4)

    def bend(sc, fold, down, side, hd, jaw=8, hs=1, lump=None, gulp=(0, 1), puff=1, wave=0, ph=0):
        """The level 5 neck's own way to stretch. lump: (how far along the neck, 0 to 1, size). gulp: (how far down the throat, size)"""
        D = {'root': I4}; p = V((0, 0, 0)); A = 0; last = None
        for i in range(NN):
            A += down / NN + fold * (95 if i < 2 else -70 if i < 5 else 48) + wave * sin(ph - i * .8); R_ = E3(A, 0, side * (i + 1) / NN + wave * .8 * cos(ph - i * .8)); mid_ = V((0, -.40 - .80 * i, 0)); s_ = V((0, -.40 * sc, 0)); p = p + (R_ @ s_ if last is None else last @ s_ + R_ @ s_); D['n%d' % (i + 1)] = move(p) @ R_.to_4x4() @ move(-mid_); last = R_
        p = p + last @ V((0, -.40 * sc, 0)); H_ = move(p) @ E3(hd, 0, side).to_4x4() @ scl(hs) @ move((0, .80 * NN, 0)); D['head'] = H_; D['jaw'] = H_ @ at(HC + HINGE * HK, rot('X', jaw) @ scl(puff, 1, puff)); D['gulp'] = H_ @ move((0, gulp[0] * .38 * HK, 0)) @ at(GP, scl(max(.001, gulp[1])))
        q, k = lump or (.5, .001); y = -6.4 * q; j = min(NN - 1, max(0, int(-y / .8))); a = D['n%d' % (j + 1)] @ V((0, y, 0)); d_ = V((0, 0, 0))
        for i_, w_ in ((j - 1, 1), (j, 2), (j + 1, 1)):
            if 0 <= i_ < NN: d_ += w_ * (D['n%d' % (i_ + 1)].to_3x3() @ V((0, -1, 0)))
        d_.normalize(); up_ = D['n%d' % (j + 1)].to_3x3() @ Z; x_ = (-d_).cross(up_).normalized(); D['lump'] = Matrix.Translation(a) @ Matrix((x_, -d_, x_.cross(-d_))).transposed().to_4x4() @ scl(max(.001, k)) @ move(-LP); return D

    def swallow(f):
        # strikes wide open, shuts on frame 7, throws his head back with the legs still kicking, and one gulp later it travels down
        t = f - 1
        return bend(ease([(0, .06), (1.5, .10), (6, .96), (7, .96), (13, .60), (19, .44), (27, .14), (31, .06)], t), ease([(0, .55), (2, .6), (5, .06), (6, 0), (8, .02), (16, .05), (25, .30), (31, .55)], t), ease([(0, -10), (3, -26), (6, 14), (7, 16), (13, -62), (19, -74), (26, -40), (31, -6)], t), 0,
                    ease([(0, 0), (3, -30), (5, -10), (6, 30), (7, 30), (12, -84), (15, -88), (19, -30), (24, -6), (31, 0)], t), ease([(0, 8), (2, 20), (5, 82), (6, 66), (7, 30), (11, 34), (14, 26), (16.5, 2), (31, 8)], t), ease([(0, .34), (4, 1), (27, 1), (31, .34)], t),
                    (ease([(0, .97), (15, .97), (28, .03), (31, 0)], t), ease([(0, .001), (14.5, .001), (17, .95), (22, 1.05), (27, .8), (29.5, .5), (31, .001)], t)), (ease([(0, 0), (12, .04), (15.5, 1)], t), ease([(0, 1), (13, 1), (15.5, .35), (16.2, .001)], t)), ease([(0, 1), (6, 1), (9, 1.16), (14, 1.10), (16, 1)], t), 3 * smoothstep(15, 20, t) * (1 - smoothstep(26, 31, t)), t * 1.1)

    def hover(f): a = tau * (f - 1) / 48; return bend(.42, .32, -20, 16 * sin(a), 8 * sin(2 * a) - 6, 14 + 9 * sin(3 * a), 1, wave=3, ph=a)

    def burp(f):
        # rises out of him, two of them on the way up, leans back, and lets go on frame 21
        t = f - 1; sh = sin(t * 2.9) * smoothstep(19, 21, t) * (1 - smoothstep(31, 35, t)); hic = max(0, sin(pi * (t - 38) / 4)) if 38 < t < 42 else 0; up_ = (t / 17)
        return bend(ease([(0, .06), (7, .34), (15, .40), (18, .38), (21, .56), (32, .52), (38, .26), (44, .16), (48, .06)], t), ease([(0, .55), (7, .10), (16, .06), (21, .04), (34, .12), (42, .4), (48, .55)], t), ease([(0, -10), (7, -84), (16, -112), (18, -114), (21, -46), (32, -40), (38, -30), (48, -6)], t) - 8 * hic, 2 * sh,
                    ease([(0, 0), (7, -20), (16, -62), (18, -66), (20.5, -14), (32, -16), (36, 24), (42, 6), (48, 0)], t) + 4 * sh - 20 * hic, ease([(0, 8), (15, 2), (18, 0), (20, 84), (30, 76), (34, 20), (37, 8), (48, 8)], t) + 7 * sh + 30 * hic, ease([(0, .34), (6, 1), (44, 1), (48, .34)], t) * (1 + .10 * ease([(0, 0), (14, 0), (18, 1), (21, 0), (48, 0)], t)),
                    (max(0, min(.95, (t - 6) / 12)), ease([(0, .001), (5, .001), (8, 1.1), (16, 1.35), (18.5, .7), (19.5, .001), (48, .001)], t)), (0, 1), ease([(0, 1), (13, 1), (18, 1.45), (20, 1.1), (32, 1), (48, 1)], t), 5 * smoothstep(4, 8, t) * (1 - smoothstep(16, 19, t)) + 2 * abs(sh), t * 1.6)
    absclip(rig, 'GulpNeck_Burp', 49, burp); absclip(rig, 'GulpNeck_Swallow', 32, swallow); absclip(rig, 'GulpNeck_Hover', 49, hover)
    return root


# ------------------------------------------------------------------ the burp
def outline(ch, size, far):
    """The outline of a letter in the game's font, grown by far with round corners: [(outer ring, holes)]. Needs shapely; Blender's own growing leaves needles at sharp corners."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    font = bpy.data.fonts.load(os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf'), check_existing=True)
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = ch; cu.font = font; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 3
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.to_mesh()
    flat = unary_union([Polygon([me.vertices[i].co.xy for i in f.vertices]).buffer(1e-4) for f in me.polygons if f.area > 1e-8])
    o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    flat = flat.buffer(far, quad_segs=3).simplify(.004); parts = getattr(flat, 'geoms', [flat])
    return [(list(q.exterior.coords)[:-1], [list(r.coords)[:-1] for r in q.interiors if Polygon(r).area > .002]) for q in parts]


def letter(b, ch, size, M):
    """One fat letter in the game's font: yellow, on navy, on cream."""
    from mathutils.geometry import tessellate_polygon
    for far, z0, z1, c, s in ((.105, -.13, -.07, 'cream', 'cream'), (.060, -.07, .01, 'navy', 'ink'), (0, .01, .13, 'yellow', 'orange')):
        for ring, holes in outline(ch, size, far):
            loops = [ring] + holes; pts = [q for l in loops for q in l]; n = len(pts)
            with b.on(M):
                v0, f0 = len(b.v), len(b.f)
                for z in (z0, z1): [b.vt(V((x, y, z))) for x, y in pts]
                for i, j, k in tessellate_polygon([[V((x, y, 0)) for x, y in l] for l in loops]):
                    (ax, ay), (bx, by), (cx, cy) = pts[i], pts[j], pts[k]
                    if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) < 0: j, k = k, j
                    b.fc([v0 + n + i, v0 + n + j, v0 + n + k], c); b.fc([v0 + k, v0 + j, v0 + i], s)
                at_ = 0
                for l in loops:
                    m_ = len(l)
                    for i in range(m_): j = (i + 1) % m_; b.fc([v0 + at_ + i, v0 + at_ + j, v0 + n + at_ + j, v0 + n + at_ + i], s)
                    at_ += m_
                b.close(v0, f0)


def burp_word():
    """BURP! Turn -Y to the camera. 4.6 m wide."""
    root = empty('BurpWord'); X_ = ((-1.85, 'B', -7), (-.80, 'U', 5), (.22, 'R', -4), (1.22, 'P', 6), (2.0, '!', 12)); rig = armature('BurpWord_Rig', bones_up({'root': ((0, 0, 0), None), **{'l%d' % i: ((x, 0, .8), 'root') for i, (x, c, a) in enumerate(X_)}}), root); b = B()
    for i, (x, c, a) in enumerate(X_): b.bone = 'l%d' % i; letter(b, c, 1.55, FRONT((x, -.02 * i, .8 + .16 * sin(i * 1.7))) @ T(r=(0, 0, -a)))
    b.make('BurpWord_Mesh', None, rig=rig, sharp=40)

    def pop(f):
        t = f - 1; D = {'root': I4}
        for i, (x, c, a) in enumerate(X_):
            u = t - 1.3 * i; k = ease([(0, .001), (3, 1.35), (5, .88), (7, 1.06), (9, 1)], u) * (1 - smoothstep(27, 34, t + i * .3)); D['l%d' % i] = move((0, 0, .035 * sin(t * 1.7 + i) * smoothstep(9, 12, t) + .5 * smoothstep(24, 36, t))) @ at((x, 0, .8), rot('Y', 5 * sin(t * 1.1 + i * 1.3)) @ scl(max(.001, k)))
        return D
    absclip(rig, 'Burp_Word', 37, pop); return root


def burp_blast():
    """What comes along: a cone of burp from the beak along -Y, 7 m long and 5 m wide, with a few things he should not have eaten."""
    root = empty('BurpBlast'); q = random.Random(4); puffs = []; bones = {'root': ((0, 0, 0), None)}
    for i in range(20):
        d_ = .5 + 6.0 * (i / 19) ** .8; a = tau * .382 * i; r_ = .30 * d_ * q.uniform(.55, 1.0); puffs.append((V((cos(a) * r_, -d_, sin(a) * r_ * .75)), .15 + .078 * d_ * q.uniform(.75, 1.2))); bones['puff_%02d' % (i + 1)] = (puffs[-1][0], 'root')
    rings = [(1.6, .75), (3.4, 1.35), (5.4, 2.05)]; junk = [V((-.5, -3.0, .5)), V((.7, -3.8, .2)), V((.1, -4.6, .9)), V((-1.1, -4.8, .1))]
    for i, (y, r_) in enumerate(rings): bones['ring_%d' % (i + 1)] = ((0, -y, 0), 'root')
    for i, p in enumerate(junk): bones['junk_%d' % (i + 1)] = (p, 'root')
    rig = armature('BurpBlast_Rig', bones_up(bones), root); b = B()
    with using(b, 'extra'):
        for i, (p, r_) in enumerate(puffs):
            b.bone = 'puff_%02d' % (i + 1); b.ball(p, (r_, r_, r_ * .9), 'gas', 14, 9)
            for k in range(3): a = tau * (k / 3 + i * .17); b.ball(p + V((cos(a), sin(a) * .6, .5 * sin(a * 2 + i))) * r_ * .72, r_ * .58, 'gasdk' if k == 0 else 'gas', 9, 6)
        for i, (y, r_) in enumerate(rings): b.bone = 'ring_%d' % (i + 1); b.tube([(cos(tau * k / 36) * r_, -y + .06 * sin(5 * tau * k / 36 + 1), sin(tau * k / 36) * r_) for k in range(36)], .075 + .025 * i, 'gas', 8, up=Y, closed=True)
    # flip-flop, sunglasses, fish bone, flip-flop
    for i, c in ((0, 'teal'), (3, 'coral')):
        b.bone = 'junk_%d' % (i + 1)
        with b.on(move(junk[i]) @ T(r=(50, 30 * i, 40))): b.prism([(.12 * sin(t) * (1 + .22 * cos(t)), .24 * cos(t)) for t in [tau * k / 20 for k in range(20)]], .05, 'yellow', c, .012); [b.tube([(0, .12, .02), (s * .06, .03, .09), (s * .10, -.06, .02)], .018, c, 6, sm=2) for s in (-1, 1)]
    b.bone = 'junk_2'
    with b.on(move(junk[1]) @ T(r=(10, 20, -20))): [b.ring((s * .13, 0, 0), .105, .022, 'red', 16, 6, M=FRONT()) or b.ball((s * .13, 0, 0), (.10, .02, .10), 'ink', 14, 6) or b.tube([(s * .235, 0, .03), (s * .245, .28, .03), (s * .240, .34, -.03)], .018, 'red', 6, ends=True) for s in (-1, 1)]; b.tube([(-.03, 0, .03), (.03, 0, .03)], .018, 'red', 6)
    b.bone = 'junk_3'
    with b.on(move(junk[2]) @ T(r=(20, -30, 10))):
        b.tube([(-.30, 0, 0), (.22, 0, 0)], .020, 'white', 6, ends=True); b.ball((.30, 0, 0), (.11, .05, .10), 'white', 12, 7); b.ball((.33, -.045, .03), (.025, .012, .025), 'ink', 8, 4); b.prism([(-.28, 0), (-.42, .12), (-.37, 0), (-.42, -.12)], .03, 'white', 'cream', .006, FRONT())
        for k in range(4): x = -.20 + .11 * k; h = .075 + .025 * k; b.tube([(x - .03, 0, h), (x, 0, 0), (x - .03, 0, -h)], .014, 'white', 6, ends=True)
    b.make('BurpBlast_Mesh', None, rig=rig, sharp=50)

    def blow(f):
        t = f - 1; D = {'root': I4}
        for i, (p, r_) in enumerate(puffs): s = -p.y * 1.25; u = max(0, min(1, (t - s) / 6)); k = ease([(0, .001), (.5, 1.18), (1, 1)], u) * (1 - smoothstep(14 + s * .6, 22 + s * .5, t)); D['puff_%02d' % (i + 1)] = move(-p * (.45 * (1 - u)) + V((0, -.02 * t, .018 * t))) @ at(p, scl(max(.001, k)) @ rot('Y', 8 * t))
        for i, (y, r_) in enumerate(rings): u = max(0, (t - 1.2 * y) / 10); k = min(1, .25 + u) * (1 + .15 * u); g = 0 < u < 1; D['ring_%d' % (i + 1)] = move((0, y * .30 * (1 - min(1, u)) - .4 * u, 0)) @ at((0, -y, 0), scl(k, 1, k) if g else scl(.001))
        for i, p in enumerate(junk): u = min(1, t / 20); s = .001 if t < 1 or t > 25 else 1; pos = p * (u * 1.35) + V((0, 0, 3.2 * u * (1 - u) * 1.6 - 2.2 * u * u)); D['junk_%d' % (i + 1)] = move(pos - p) @ at(p, rot('X', 47 * t + 60 * i) @ rot('Z', 31 * t) @ scl(s * 1.25 if s == 1 else s))
        return D
    absclip(rig, 'Burp_Blast', 31, blow); return root


PIECES = (gulp, gulp_neck, burp_blast, burp_word)
