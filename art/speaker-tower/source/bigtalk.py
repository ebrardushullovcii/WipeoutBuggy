"""Big Talk, his louder half: everything on his shoulders, on the stage and behind him. Runs inside build.py after base.py."""
# 1 Deep breath: a foot pump as long as the buggy, with a hose into his back
PX_, PY = -2.92, 1.05                                # the hinge of the pump
box((PX_, -.45, STAGE + .09), (1.42, 3.0, .18), 'navy', .04, radius=.2); box((PX_, -.45, STAGE + .20), (1.30, 2.86, .06), 'gold', .02, radius=.18); rod((PX_ - .70, PY - .1, STAGE + .34), (PX_ + .70, PY - .1, STAGE + .34), .14, 'steel', 12)
rod((PX_, PY + .1, STAGE + .28), (PX_, PY + .42, STAGE + .28), .20, 'steel', 12); done('B1_Pump', (PX_, PY, STAGE), 'MV_Stage')
BE = V((PX_, -.62, STAGE + .22)); n_ = 8; lat(BE, Z, sum([[(.12 * k, .50 if k % 2 else .66)] for k in range(n_ + 1)], []), 'orange', 22, False); o = done('B1_Bellows', BE, 'B1_Pump')
i0 = len(G.vs); box((PX_, -.55, STAGE + 1.28), (1.42, 2.75, .20), 'orange', .05, radius=.2)
for k in range(6): box((PX_, -1.72 + k * .34, STAGE + 1.41), (1.10, .16, .10), 'rub', .03)
for s in (1, -1): slab(V((PX_ + s * .66, .55, STAGE + .85)), Y, Z, X, [(-.55, .42), (-.55, .28), (.40, -.62), (.52, -.50), (.45, .42)], .10, 'orange', .02)
done('B1_Pedal', (PX_, PY - .1, STAGE + .34), 'B1_Pump')
HOSE = lambda up: pipe(catmull([(PX_, PY + .30, STAGE + .28), (PX_ + .25, 2.05, STAGE + .45), (-2.0, 2.42, 2.7 + up * .45), (-1.05, 2.42, 4.1 + up * .85), (-.45, 2.0, 4.85 + up)], 6), .19, 'coral', 10, mod=lambda i, a: 1.10 if i % 2 else .94)
HOSE(0); done('B1_Hose', (PX_, PY, STAGE), 'MV_Stage')
# 2 The long cable: a reel behind him and a bundle over the shoulder
RC = V((-.55, 3.22, STAGE + 2.5))
for y, d in ((-.66, F), (.66, Y)):
    lat(RC + Y * y, d, [(-.10, 2.36), (-.08, 2.48), (.08, 2.48), (.10, 2.40)], 'reelwood', 34, False); c = RC + Y * y + d * .10; planar([(2.40 * cos(tau * i / 34), 2.40 * sin(tau * i / 34)) for i in range(34)], c, Z.cross(d), Z, 'reelwood', 5.2); planar([(2.40 * cos(-tau * i / 34), 2.40 * sin(-tau * i / 34)) for i in range(34)], c - d * .20, Z.cross(d), Z, 'reelwood', 5.2)
    rod(c - d * .02, c + d * .10, .50, 'navy', 18, .03); ring(c, d, 2.05, .07, 'coral', 34, 5); [bolt(c + V((1.2 * cos(a), 0, 1.2 * sin(a))), d, .13) for a in (.5, 2.1, 3.7, 5.3)]
lat(RC - Y * .56, Y, sum([[(.14 * k, 1.86), (.14 * k + .07, 1.98)] for k in range(8)], []), 'cable', 30, False)
for s in (1, -1): box(RC + V((s * 1.05, 0, -2.36)), (.5, 1.5, .28), 'navy', .06)
done('B2_Reel', RC, 'MV_Stage')
def bundle(name, wide=0):
    for k in range(3):
        L = []
        for i in range(40): a = tau * i / 40; z = 8.02 - 2.02 * cos(a) * (1 if cos(a) < 0 else .92); L.append(around(z, a, .40 + .14 * (k == 1)) + V((.02, 0, (k - 1) * .33)))
        pipe(L, .185, 'cable', 8, True)
    for a in (-2.1, .35): z = 8.02 - 2.02 * cos(a); p = around(z, a, .46); q = around(8.02 - 2.02 * cos(a + .1), a + .1, .46); slab(p, Z.cross(q - p).normalized(), (q - p).normalized().cross(Z.cross(q - p).normalized()), (q - p).normalized(), rect(.66, 1.12, .2), .22, 'navy', .04)
    done(name, WAIST, 'MV_Torso')
bundle('B2_Bundle')
LINK = lambda up: pipe(catmull([RC + V((1.2, -.45, 1.45)), (1.0, 2.55, 5.4 + up * .3), (1.45, 2.42, 5.7 + up * .7), (1.55, 1.75, 5.95 + up)], 5), .185, 'cable', 8)
LINK(0); done('B2_Link', RC, 'MV_Stage')
# 3 Power suit: plugged in, with shoulders you need a permit for
trousers('B3_Trousers', 'suitstripe', 'glow')
def stripes(at, span, hem, t):
    for i in range(12):
        zs = [3.3, 4.1, 5.5, 7, 8.4, 9.2, 9.6]; a = lambda z: -span(z, hem(z)) + (pi + 2 * span(z, hem(z))) * (i + .5) / 12
        if .5 < i < 10.5: pipe([at(z, a(z), .02) for z in zs], .035, 'glow', 4)
jacket('B3_Jacket', 'suitstripe', 'gold', keep=stripes)
PAD = [(2.1, 9.55, .50, 1.05), (3.2, 9.62, 1.02, 1.66), (4.7, 9.78, 1.22, 1.92), (6.2, 10.05, 1.16, 1.95), (7.2, 10.36, 1.12, 1.88), (7.8, 10.56, .92, 1.62), (8.0, 10.64, .45, .95)]
for s in (1, -1):
    N = 24; S_ = catmull([V((a, b, 0)) for a, b, c, d in PAD], 3); R_ = catmull([V((c, d, 0)) for a, b, c, d in PAD], 3); at = lambda p, r, a, off=0: V((s * p.x, .05 + (r.y + off) * copysign(abs(cos(a)) ** .75, cos(a)), p.y + (r.x + off) * copysign(abs(sin(a)) ** .75, sin(a))))
    join([[at(p, r, s * tau * i / N) for i in range(N)] for p, r in zip(S_, R_)], 'suitstripe', N, rep=2)
    for i in range(12): a = tau * (i + .5) / 12; pipe([at(p, r, a, .015) for p, r in zip(S_[2:], R_[2:])], .04, 'glow', 4)
    k = 13; ring(V((s * S_[k].x, .05, S_[k].y)), X, 1.0, .01, 'gold', 6, 3) if 0 else pipe([at(S_[14], R_[14], tau * i / N, .02) for i in range(N)], .09, 'gold', 6, True)
done('B3_Pads', WAIST, 'MV_Torso')
B3S = V((5.75, .05, 9.25)); arm('B3_', -1, mx(B3S, -1), V((-7.1, -3.2, 10.9)) + V((-.75, -.4, -.5)), (-8.4, 1.0, 6.2), 'suitstripe', 'gold', palm=(1, .2, -.4), shapes=('point', 'thumb', 'fist'), fat=1.08)
arm('B3_', 1, B3S, V((6.9, -2.7, 7.6)) + V((.8, -.3, .2)), (9.0, 1.6, 6.4), 'suitstripe', 'gold', fingers=(.62, -.72, .30), palm=(-.10, -.45, 1), shapes=('open', 'point'), watch=True, fat=1.08)
SG = V((0, 2.55, 18.35))                             # his name in light bulbs
for s in (1, -1): rod((s * 3.35, 1.95, STAGE), (s * 3.35, 1.95, 17.0), .17, 'gold', 10); rod((s * 3.35, 1.95, STAGE), (s * 3.35, 1.95, STAGE + .3), .42, 'navy', 14, .05); pipe([(s * 3.35, 1.95, 15.4), (s * 3.35, SG.y, 16.4)], .12, 'gold', 7)
for z in (-1.75, 1.75): box(SG + V((0, .32, z)), (10.6, .30, .26), 'steel', .04)
for x in range(-4, 5, 2): pipe([SG + V((x - 1, .32, -1.75)), SG + V((x, .32, 1.75)), SG + V((x + 1, .32, -1.75))], .07, 'steel', 5)
i0 = len(G.vs); words('MAX', 5.6, .5, 'coral'); moved(Matrix.Translation(SG) @ Matrix.Diagonal((1.12, 1, .80, 1)), i0); LET = [(p.x - SG.x, p.z - SG.z) for p in G.vs[i0:]]
i0 = len(G.vs); words('MAX', 5.6, .12, 'navy'); moved(Matrix.Translation(SG + Y * .24 + V((.13, 0, -.13))) @ Matrix.Diagonal((1.14, 1, .84, 1)), i0)
done('B3_Sign', SG, 'MV_Stage')
def bulbs(name, step=.47):
    "one row of bulbs along the middle of every stroke"
    xs = sorted({round(x, 2) for x, _ in LET}); cuts = [xs[0]] + [m for a, b in zip(xs, xs[1:]) for m in [(a + b) / 2] if b - a > .10] + [xs[-1]]; h = max(z for _, z in LET); w = .43
    M0, M1, A0, A1, X0, X1 = LETTERS; lines = [[(M0 + w, -h + .4), (M0 + w, h - .45), ((M0 + M1) / 2, -h * .30), (M1 - w, h - .45), (M1 - w, -h + .4)], [(A0 + w * 1.25, -h + .4), ((A0 + A1) / 2, h - .45), (A1 - w * 1.25, -h + .4)], [((A0 + A1) / 2 - .35, -h * .42), ((A0 + A1) / 2 + .35, -h * .42)], [(X0 + w * 1.2, h - .4), (X1 - w * 1.2, -h + .4)], [(X1 - w * 1.2, h - .4), (X0 + w * 1.2, -h + .4)]]
    for L in lines:
        L = [V((x, 0, z)) for x, z in L]
        for a, b in zip(L, L[1:]):
            n = max(1, round((b - a).length / step))
            for q in range(n + (b == L[-1])): ball(SG + a.lerp(b, q / n) + F * .33, (.14, .12, .14), 'bulb', 7, 4)
    done(name, SG, 'B3_Sign')
if 'LETTERS' not in globals():                       # where each letter begins and ends
    H_ = max(z for _, z in LET); g_ = []
    for t in 'MAX': i0 = len(G.vs); g_.append(words(t, 5.6, .5, 'coral') * 1.12); start()
    lo, hi = min(x for x, _ in LET), max(x for x, _ in LET); LETTERS = (lo, lo + g_[0], None, None, hi - g_[2], hi); mid = (LETTERS[1] + LETTERS[4]) / 2; LETTERS = LETTERS[:2] + (mid - g_[1] / 2, mid + g_[1] / 2) + LETTERS[4:]
bulbs('B3_Bulbs')
def plug(up): pipe(catmull([(2.25, .9, 3.9 + up), (3.0, 1.35, 3.0 + up * .6), (3.55, .65, 1.9), (3.35, .15, 1.62), (3.1, .1, 1.62)], 5), .13, 'rub', 8)
box((2.72, .1, STAGE + .50), (.40, .9, .95), 'white', .06, radius=.12); rod((2.90, .1, STAGE + .52), (3.35, .1, STAGE + .52), .30, 'coral', 14, .04, .22); plug(0); done('B3_Plug', (2.7, .1, STAGE), 'MV_Stage')
# 4 Group hug: four foam hands on springs
for k, (az, m) in enumerate(((-38, 'foamorange'), (-142, 'foamblue'), (38, 'foamblue'), (142, 'foamorange'))):
    a = radians(az); out = polar(a); foot = out * 3.62 + Z * STAGE; tip = out * 6.55 + Z * 4.55; rod(foot, foot + Z * .22, .46, 'navy', 16, .04); d = (tip - foot).normalized(); spring(foot + Z * .15, tip, .40, .10, 7, 'steel', 6, 12)
    w = (out * .92 + Z * -.22).normalized(); u = Z.cross(w).normalized(); v = w.cross(u); s = 1 if cos(a) > 0 else -1
    hand_ = [(-.55, -1.0), (.55, -1.0), (.78, -.35), (1.42, .02), (1.62, .42), (1.36, .66), (.92, .50), (.98, 1.55), (.78, 1.80), (.52, 1.62), (.44, .95), (.38, 1.98), (.12, 2.18), (-.14, 1.98), (-.18, .98), (-.34, 1.78), (-.60, 1.92), (-.80, 1.66), (-.70, .72), (-.98, 1.20), (-1.22, 1.22), (-1.34, .96), (-.95, .0)]
    q = catmull([V((x * s, y, 0)) for x, y in hand_] + [V((hand_[0][0] * s, hand_[0][1], 0))], 2)[:-1]; q = [(p.x, p.y) for p in q]; q = q if s > 0 else q[::-1]; c = tip + v * .85; slab(c, u, v, w, q, .62, m, .16, True)
    rod(tip - v * .35, tip + v * .10, .62, 'white', 18, .06); heart = [(.62 * .85 * sin(t) ** 3, .62 * (.72 * cos(t) - .28 * cos(2 * t) - .11 * cos(3 * t) - .05 * cos(4 * t))) for t in [-tau * i / 22 for i in range(22)]]; slab(c + w * .33 + v * .05, u, v, w, heart, .08, 'coral' if m == 'foamblue' else 'white', .02)
    done('B4_Hug_%d' % (k + 1), foot, 'MV_Stage')
# 5 Bestseller: he stands on a pile of his own book
for k, (turn, m, x) in enumerate(((5, 'coral', 0), (-7, 'suitdark', .12), (3, 'teal', -.10), (-4, 'coral', .05))):
    i0 = len(G.vs); W_, D_, H_ = 4.75, 3.7, .985
    for z in (.06, H_ - .06): box((0, 0, z), (W_, D_, .12), m, .03)
    slab(V((0, -D_ / 2 - .02, H_ / 2)), X, Z, F, rect(W_, H_, .10), .14, m, .03); box((0, .06, H_ / 2), (W_ - .22, D_ - .20, H_ - .22), 'paper'); i1 = len(G.vs); w = words('SHOUT YOUR WAY UP', .46, .07, 'cream' if m != 'cream' else 'navy', printed=True); moved(Matrix.Translation(V((0, -D_ / 2 - .115, H_ / 2))), i1)
    for s in (1, -1): box((s * 2.18, -D_ / 2 - .10, H_ / 2), (.10, .04, H_ - .06), 'gold')
    moved(Matrix.Translation(V((x, -.42, STAGE + k * 1.0 + .007))) @ Matrix.Rotation(radians(turn), 4, 'Z'), i0)
d = V((-.08, -1, .22)).normalized(); u = Z.cross(d).normalized(); v = d.cross(u); c = V((-1.75, -2.60, STAGE + 1.06)); slab(c, u, v, d, rect(1.80, 2.02, .06), .26, 'paper', .02); slab(c + d * .15, u, v, d, rect(1.88, 2.10, .06), .07, 'coral', .02); sticker(c + d * .19, d, 1.82, 2.05, 'book'); slab(c - d * .15, u, v, d, rect(1.88, 2.10, .06), .07, 'coral', .02)
for s in (1, -1): rod((s * 3.35, 1.95, STAGE), (s * 3.35, 1.95, STAGE + 4.1), .24, 'gold', 10); rod((s * 3.35, 1.95, STAGE), (s * 3.35, 1.95, STAGE + .3), .46, 'navy', 14, .05)      # what holds the sign up here
done('B5_Books', (0, 0, STAGE), 'MV_Stage')
HOSE(4); LINK(4); plug(4); done('B5_Lines', (0, 0, STAGE), 'MV_Stage')
# 6 Maximum Volume: the whole man is one loudspeaker
trousers('B6_Trousers', 'suitgold', 'coral'); jacket('B6_Jacket', 'suitgold', 'coral', pocket=False, lapels=False, gap=[(3.2, 1.62), (5.5, 1.62), (6.5, 1.75), (10.2, .9)])
BC = V((0, -2.72, 11.18)); lat(BC + Y * 1.36, F, [(0, 2.9), (.01, .01)], 'walnutdark', 30, False); lat(BC, F, [(-1.35, 2.9), (-.2, 4.30), (.62, 4.50), (.86, 4.50), (.92, 4.40), (.92, 4.12)], 'walnut', 56, False, colors=lambda i, j: 'walnut' if j < 2 else 'gold', rep=4); ring(BC + F * .84, F, 3.92, .34, 'rub', 56, 9)
for i in range(24): a = tau * (i + .5) / 24; ball(BC + F * .95 + V((4.33 * cos(a), 0, 4.33 * sin(a))), .125, 'bulb', 8, 5)
for s in (1, -1): pipe(catmull([(s * 1.6, .9, 9.6), (s * 3.2, .8, 10.4), (s * 5.1, .6, 10.6)], 3), 1.02, 'suitgold', 18, vrep=2)
done('B6_Chest', WAIST, 'MV_Torso'); conepart('B6_Cone', BC + F * .74, 3.66, 'goldcone', 'rub', 'B6_Chest', 48, .40)
DZ = 2.72; headbox(12.35 + DZ, 14.95 + DZ, taper=.04); lowerlids(DZ)
for s in (1, -1): k = V((s * 2.36, .1, 13.3 + DZ)); lat(k, X * s, [(-.1, .72), (.10, .72), (.14, .64), (.16, .56), (.46, .52), (.52, .46)], 'gold', 24, colors=lambda i, j: 'navy' if j < 2 else 'gold')
done('B6_Head', (0, .1, 12.35 + DZ), 'B6_Chest'); eyes('B6_', DZ, 'B6_Head'); hair('B6_Hair', DZ, 'B6_Head')
DC, DR = V((0, 2.75, 16.25)), 4.62; lat(DC, F, [(-.28, 4.3), (-.2, DR), (.16, DR), (.22, DR - .08), (.22, DR - .28), (.12, DR - .30)], 'gold', 56, False); i = len(G.vs); G.vs.extend([DC + F * .12 + V((DR * .945 * cos(tau * q / 56), 0, DR * .945 * sin(tau * q / 56))) for q in range(56)])
face(list(range(i, i + 56)), 'dial', [(.5 + .47 * cos(tau * q / 56), 1 - (.5 - .47 * sin(tau * q / 56)) * 682 / 768) for q in range(56)], False); planar([(4.3 * cos(-tau * q / 40), 4.3 * sin(-tau * q / 40)) for q in range(40)], DC + Y * .28, X, Z, 'walnutdark', 9.4)
for i in range(30): a = tau * i / 30; bolt(DC + F * .20 + V((4.44 * cos(a), 0, 4.44 * sin(a))), F, .10, 'bulb')
for s in (1, -1): pipe([(s * 1.2, 1.5, 7.5), (s * 1.3, 2.7, 9.0), (s * 1.3, 2.9, 12.6)], .22, 'gold', 9)
done('B6_Dial', DC, 'MV_Torso'); slab(DC + F * .42, X, Z, F, [(-.20, -.4), (.20, -.4), (.09, 3.55), (0, 3.95), (-.09, 3.55)], .14, 'coral', .03); rod(DC + F * .15, DC + F * .6, .42, 'navy', 20, .04); done('B6_Needle', DC, 'B6_Dial')
B6S = V((5.15, .6, 10.6)); arm('B6_', -1, mx(B6S, -1), (-7.35, -1.35, 14.9), (-9.5, 1.6, 11.0), 'suitgold', 'coral', fingers=(-.25, -.45, 1), palm=(1, -.35, .1), shapes=('point', 'thumb', 'fist'), parent='B6_Chest')
arm('B6_', 1, B6S, (7.35, -1.35, 14.9), (9.5, 1.6, 11.0), 'suitgold', 'coral', fingers=(.25, -.3, 1), palm=(-.35, -1, .1), shapes=('open', 'point'), parent='B6_Chest', watch=True)
