"""Audiobook, his quieter half: his belly, his sides and the top of his head. Runs inside build.py after bigtalk.py."""
# 1 Side B: a tape deck in his belly
DK = V((0, -1.52, 5.68)); box(DK + Y * .12, (2.72, .62, 1.92), 'walnut', .07, radius=.14); box(DK + F * .14, (2.58, .16, 1.78), 'gold', .04, radius=.1); sticker(DK + F * .235, F, 2.46, 1.68, 'deckfront')
for i, m in enumerate(('cream', 'cream', 'coral', 'cream', 'cream')): box(DK + V((-.86 + i * .43, -.32, -.62)), (.37, .26, .26), m, .05)
pipe([DK + V((x, -.24, .335 if 0 else .37)) for x in (-1.0, 1.0)], .03, 'steel', 5); done('A1_Deck', WAIST, 'MV_Torso')
RL = lambda s: DK + V((s * .56, -.26, .10))
for s, n, R_ in ((1, 'L', .54), (-1, 'R', .44)):
    c = RL(s); lat(c, F, [(0, R_), (.08, R_), (.09, R_ - .02), (.09, .22)], 'walnutdark', 26, False); lat(c, F, [(0, .235), (.15, .235), (.17, .20), (.17, .11), (.06, .10)], 'white', 18)
    for i in range(6): a = tau * i / 6; box(c + F * .16 + V((.125 * cos(a), 0, .125 * sin(a))), (.07, .10, .07), 'white', ax=(V((cos(a), 0, sin(a))), Y, V((-sin(a), 0, cos(a)))))
    for i in range(3): a = tau * i / 3; box(c + F * .10 + V((.33 * cos(a), 0, .33 * sin(a))), (.18, .03, .05), 'cream', ax=(V((cos(a), 0, sin(a))), Y, V((-sin(a), 0, cos(a)))))
    done('A1_Reel_' + n, c, 'A1_Deck')
# 2 Fast forward: a pencil that is far too long
PD = V((.60, -.76, .24)).normalized(); P0 = RL(1) + F * .02; hexa = lambda a, b, r, m, r2=None: lat(P0 + PD * a, PD, [(0, r), (b - a, r if r2 is None else r2)], m, 6, phase=.3)
hexa(-.55, -.18, .05, 'rub', .11); hexa(-.18, .35, .11, 'handwood', .27); lat(P0 + PD * .35, PD, [(0, .27), (.02, .30), (5.35, .30)], 'yellow', 6, phase=.3); lat(P0 + PD * 5.7, PD, [(0, .31), (.06, .35), (.16, .31), (.24, .35), (.34, .31), (.44, .35), (.60, .33)], 'steel', 16); lat(P0 + PD * 6.3, PD, [(0, .32), (.42, .32), (.60, .24), (.64, .08)], 'coral', 16)
for q in (2.0,): lat(P0 + PD * q, PD, [(0, .304), (.5, .304)], 'navy', 6, False, phase=.3)
done('A2_Pencil', P0, 'A1_Deck'); GRIP = P0 + PD * 2.75
arm('A2_', 1, SHOULDER, GRIP + V((.10, .30, .30)), (7.6, .2, 5.4), 'suit', 'suitdark', fingers=(-.75, -.45, -.25), palm=(.25, -.35, -1), shapes=('fist', 'point'), watch=True)
# 3 Box set: psst, want to buy some motivation?
SIDE = [(3.2, 2.05), (4.1, 1.74), (5.5, 1.94), (7.0, 2.40), (8.4, 3.10), (9.2, 3.20), (9.7, 2.9), (10.2, 1.15)]
jacket('A3_Jacket', 'suit', 'suitdark', lapels=False, pocket=False, gap=SIDE)
def cassette(c, u, v, w, W, label=True, m='rub', thick=.17):
    "a cassette around c: u to its right, v up, w to the front"
    H_ = W * .64; slab(c, u, v, w, rect(W, H_, W * .05, 2), W * thick, m, W * .012); i = len(G.vs); e = W * thick / 2 + .006; q = [(-.43, -.24), (.43, -.24), (.43, .43), (-.43, .43)]; G.vs.extend([c + u * a * W + v * b * H_ + w * e for a, b in q]); face([i, i + 1, i + 2, i + 3], 'label', [(.065, .245), (.935, .245), (.935, .935), (.065, .935)], False); slab(c - v * H_ * .38 + w * (e + .02), u, v, w, [(-.30 * W, -.10 * H_), (.30 * W, -.10 * H_), (.25 * W, .09 * H_), (-.25 * W, .09 * H_)], .05, m)
    for s in (1, -1): lat(c + u * s * W * .185 + v * W * -.018 + w * (e - .02), w, [(0, W * .062), (.035, W * .062), (.036, W * .030)], 'white', 8)
def flap(s):
    n = 'L' if s > 0 else 'R'; J, K_ = 10, 12
    def at(i, j, off=0):
        q, t = i / K_, j / J; top = 9.75 - .9 * q * (1 - q) - .30 * q; low = 3.35 + .55 * q ** 2 + .25 * sin(q * 7); z = low + (top - low) * t; a = table(z, CABINET)[0] if z > 4 else 1.75; x0 = min(a + .15, 3.1); x = x0 + (8.0 - .35 * (1 - t) ** 2 - .25 * t ** 6 - x0) * q
        return V((s * x, -1.05 - 1.05 * sin(q * pi * .62) + .10 * sin(q * 9 + t * 3) * q + off, z))
    front = [[at(i, j) for i in range(K_ + 1)] for j in range(J + 1)]; back = [[at(i, j, .16) for i in range(K_ + 1)] for j in range(J + 1)]
    grid(front, 'lining', lambda j, i: (tw(i / K_ * 2 + 1e-6), tw(j / J * 2 + 1e-6)), flip=s < 0); grid(back, 'suit', lambda j, i: (tw(i / K_ * 2 + 1e-6), tw(j / J * 2 + 1e-6)), flip=s > 0)
    edge = [at(i, 0, .08) for i in range(K_ + 1)] + [at(K_, j, .08) for j in range(1, J + 1)] + [at(i, J, .08) for i in range(K_ - 1, -1, -1)]; pipe(edge, .12, 'suitdark', 6)
    for i in range(3):                               # nine tapes in three rows
        for j in range(3):
            q, t = (.27, .53, .80)[i] * K_, (.19, .47, .75)[j] * J; i0, j0 = int(q), int(t); fi, fj = q - i0, t - j0; pt = lambda a, b: at(a, b); c = pt(q, t); u = (pt(q + 1, t) - pt(q - 1, t)).normalized() * s; v = (pt(q, t + 1) - pt(q, t - 1)).normalized(); w = u.cross(v).normalized(); v = w.cross(u); turn = radians((7, -5, 4, -8, 6, -3, 5, -6, 3)[i * 3 + j]); u, v = u * cos(turn) + v * sin(turn), v * cos(turn) - u * sin(turn)
            cassette(c + w * .16, u, v, w, 1.52 if j else 1.36, m=('teal', 'coral', 'yellow', 'navy', 'white')[(i * 2 + j) % 5])
    done('A3_Flap_' + n, at(0, J), 'A3_Jacket'); return at(K_ - .3, J * .93)
GR = {s: flap(s) for s in (1, -1)}
for s in (-1, 1): arm('A3_', s, mx(SHOULDER, s), GR[s] + V((s * .05, .05, -.05)), (s * 7.0, 3.4, 10.4), 'suit', 'suitdark', fingers=(s * .25, -1, -.15), palm=(-s * .35, -.1, -1), shapes=('fist', 'point', 'thumb') if s < 0 else ('fist', 'point'), watch=s > 0)
# 4 In-car audio: furry dice and an aerial
W_ = POSE['A3_L'][2]; top = V((7.35, -2.55, 9.0)); C = [V((6.75, -3.05, 6.15)), V((7.75, -2.75, 4.35))]
pipe([W_ + V((0, .1, -.3)), top, C[0] + Z * .8], .05, 'cream', 5); pipe([top, (7.95, -2.75, 7.2), C[1] + Z * .8], .05, 'cream', 5)
for k, c in enumerate(C):
    q = Euler((radians(14 - 26 * k), radians(12 + 8 * k), radians(24 + 30 * k))).to_matrix(); ax = [q @ e for e in (X, Y, Z)]; r_ = .80; N = 6; pts = {}
    for d_ in range(3):
        for s in (1, -1):                            # a soft, furry cube
            w = ax[d_] * s; u = ax[(d_ + 1) % 3]; v = w.cross(u); f = lambda a, b: (lambda p: c + p * (r_ / (abs(a) ** 5 + abs(b) ** 5 + 1) ** .13))(w + u * a + v * b); grid([[f(-1 + 2 * i / N, -1 + 2 * j / N) + (w + u * (-1 + 2 * i / N) + v * (-1 + 2 * j / N)).normalized() * (.05 if (i + j) % 2 else 0) for i in range(N + 1)] for j in range(N + 1)], 'dicefur')
            for a, b in {1: ((0, 0),), 2: ((-.45, .45), (.45, -.45)), 3: ((-.5, .5), (0, 0), (.5, -.5)), 4: ((-.45, -.45), (.45, .45), (-.45, .45), (.45, -.45)), 5: ((-.48, -.48), (.48, .48), (-.48, .48), (.48, -.48), (0, 0)), 6: ((-.45, -.55), (.45, -.55), (-.45, 0), (.45, 0), (-.45, .55), (.45, .55))}[(d_ * 2 + (s > 0) + k) % 6 + 1]: lat(f(a, b) - w * .06, w, [(0, .20), (.12, .20), (.15, .12)], 'white', 10)
done('A4_Dice', W_, 'A3_Forearm_L')
a0 = V((-1.55, .95, 9.9)); lat(a0, V((-.10, .05, 1)), [(0, .34), (.25, .30), (.3, .14)], 'navy', 14); L = [a0 + V((-.10, .05, 1)).normalized() * h + X * -.012 * h * h for h in (.2, 2.6, 5.0, 7.4)]
for i in range(3): rod(L[i], L[i + 1], (.11, .08, .05)[i], 'steel', 8)
ball(L[3], .16, 'coral', 10, 6); n = 8; F_ = [[L[2].lerp(L[3], .30 + .62 * j / 3) + V((-.06 - 2.1 * i / n, .28 * sin(i * .9) * i / n, -.10 * i / n)) for i in range(n + 1)] for j in range(4)]; grid(F_, 'coral', lambda j, i: (i / n, j / 3)); grid([[p + Y * .03 for p in r] for r in F_], 'yellow', flip=True); done('A4_Aerial', a0, 'A3_Jacket')
# 5 Podcast: a studio microphone, so close that you can hear him swallow
Q0, Q1, Q2 = V((2.95, 2.10, STAGE)), V((3.75, 1.75, 13.6)), V((3.55, -3.45, 13.9)); lat(Q0, Z, [(0, .62), (.16, .62), (.24, .30)], 'navy', 20); rod(Q0, V((2.95, 2.1, 9.8)), .14, 'steel', 10); rod((2.95, 2.1, 9.8), Q1, .11, 'steel', 10); done('A5_Stand', Q0, 'MV_Stage')
for s in (1, -1): rod(Q1 + X * s * .13, Q2 + X * s * .13, .06, 'steel', 6); spring(Q1.lerp(Q2, .12) + X * s * .13 + Z * .16, Q1.lerp(Q2, .62) + X * s * .13 + Z * .16, .11, .035, 12, 'gold', 5, 7)
ball(Q1, .26, 'navy', 12, 7); ball(Q2, .22, 'navy', 12, 7); MC = V((1.62, -3.75, 12.1)); d = (MOUTH + F * .9 - MC).normalized(); d = V((-.85, .22, -.30)).normalized(); pipe(catmull([Q2, Q2 + V((-.3, -.25, -.6)), MC - d * 1.15], 4), .07, 'steel', 6); rod(MC - d * 1.35, MC + d * .1, .40, 'navy', 20, .05); ring(MC - d * .35, d, .41, .06, 'gold', 20, 5); ball(MC + d * .45, (.80, .80, .80), 'foamorange', 18, 11); ring(MC - d * .55, d, .78, .05, 'steel', 22, 5)
for i in range(4): a = tau * i / 4; u, v, _ = frame(d); rod(MC - d * .55 + (u * cos(a) + v * sin(a)) * .40, MC - d * .55 + (u * cos(a) + v * sin(a)) * .78, .03, 'coral', 5)
done('A5_Boom', Q1, 'A5_Stand')
# 6 Live on Air: he has become a radio station
MB = V((0, 3.0, 8.0)); H1 = 24.2; legs_ = [(cos(a), sin(a)) for a in (pi / 2, pi / 2 + tau / 3, pi / 2 + 2 * tau / 3)]; wid = lambda z: 1.0 - .80 * (z - MB.z) / (H1 - MB.z); lv = [MB.z + (H1 - MB.z) * (1 - (1 - i / 9) ** 1.0) for i in range(10)]; pt = lambda k, z: V((legs_[k % 3][0] * wid(z), MB.y + legs_[k % 3][1] * wid(z) * .75, z))
for i, (a, b) in enumerate(zip(lv, lv[1:])):
    m = 'coral' if i % 2 == 0 else 'white'
    for k in range(3): rod(pt(k, a), pt(k, b), .11, m, 7); rod(pt(k, a), pt(k + 1, b), .055, m, 5); rod(pt(k, b), pt(k + 1, b), .055, m, 5)
for s in (1, -1): pipe([(s * .8, 1.65, 8.2), (s * .75, 2.6, 8.2)], .20, 'navy', 8); pipe([(s * .8, 1.6, 9.4), (s * .70, 2.6, 9.4)], .20, 'navy', 8)
rod((0, 3, H1 - .1), (0, 3, H1 + .35), .16, 'steel', 9); ball((0, 3, H1 + .55), .30, 'onair', 12, 7)
for z, w in ((22.6, 1.5), (23.3, 1.1)): rod((-w, 3, z), (w, 3, z), .06, 'steel', 6); [rod((x, 2.7, z), (x, 3.3, z), .045, 'steel', 5) for x in (-w, -w / 2, w / 2, w)]
done('A6_Mast', MB, 'MV_Torso')
SC = V((0, 1.95, 19.3)); box(SC, (6.4, .55, 2.5), 'navy', .10, radius=.35); box(SC + F * .24, (6.05, .16, 2.15), 'lipgloss', .04, radius=.25); i0 = len(G.vs); words('ON AIR', 1.62, .12, 'cream', printed=True); moved(Matrix.Translation(SC + F * .36), i0)
for s in (1, -1): pipe([SC + V((s * .5, .2, 0)), SC + V((s * .35, 1.0, 0))], .12, 'steel', 7)
done('A6_Sign', SC, 'A6_Mast'); box(SC + F * .30, (6.10, .10, 2.20), 'onair', radius=.25) if 0 else slab(SC + F * .33, X, Z, F, rect(5.95, 2.05, .22), .06, 'onair'); G.uvs = [(REG['onair'][0] + 30) / SIZE if k % 2 == 0 else 1 - (REG['onair'][1] + 30) / SIZE for k, _ in enumerate(sum(([a, b] for a, b in G.uvs), []))]; G.uvs = list(zip(G.uvs[::2], G.uvs[1::2]))
i0 = len(G.vs); words('ON AIR', 1.62, .12, 'bulb', printed=True); moved(Matrix.Translation(SC + F * .42), i0)
for i in range(26): t = tau * i / 26; q = rect(6.1, 2.2, .35, 6); p = q[int(i * len(q) / 26)]
o = done('A6_SignLit', SC, 'A6_Sign'); o['shown'] = False
for s, n in ((1, 'L'), (-1, 'R')):
    k = V((s * 2.95, .1, 12.75)); d = V((s * .80, -.62, .30)).normalized(); c = k + d * .55 + Z * .1; rod(k - X * s * .1, c, .18, 'steel', 9); lat(c, d, [(0, .12), (.02, .5), (.12, 1.0), (.30, 1.45), (.56, 1.85), (.60, 1.90), (.62, 1.84), (.38, 1.42), (.20, 1.0), (.09, .5), (.07, .01)], 'white', 30, False, colors=lambda i, j: 'suitdark' if j < 4 else 'gold' if j < 6 else 'white'); f = c + d * 1.45; u, v, w = frame(d)
    for a in (0, tau / 3, 2 * tau / 3): rod(c + d * .52 + (u * cos(a) + v * sin(a)) * 1.75, f, .045, 'steel', 5)
    ball(f, .22, 'coral', 12, 7); done('A6_Dish_' + n, k, 'MV_Head')
