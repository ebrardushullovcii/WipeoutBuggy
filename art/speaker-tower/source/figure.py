"""Everything of Max that exists in more than one suit: trousers, cabinet, jacket, head, arms and hands. Runs inside build.py. L is his left, at +X."""
STAGE = 1.1                                         # top of the stage
WAIST, NECK = V((0, 0, 4.15)), V((0, .1, 10.15))
SHOULDER = V((4.25, .05, 9.0)); UP, LOW = 2.75, 2.7
MOUTH = V((0, -1.62, 11.45)); EYE = V((.93, -1.42, 13.62)); EYE_R = .82
CABINET = [(4.0, 1.75, 1.32, 0), (5.5, 2.0, 1.40, 0), (7.0, 2.62, 1.56, 0), (8.4, 3.42, 1.68, 0), (9.2, 3.86, 1.64, 0), (9.72, 3.80, 1.48, .02), (10.02, 3.0, 1.18, .05), (10.2, 1.3, .95, .08)]
OPEN = [(3.2, 1.62), (4.1, 1.42), (5.5, 1.50), (7.0, 1.52), (8.4, 1.36), (9.4, 1.02), (10.2, .72)]          # half the gap at the front of the jacket
E_ = .62                                            # roundness of the cabinet: 1 is an ellipse, 0 a box


def around(z, a, off=0, T=CABINET, e=E_):
    "point on the cabinet at a height and an angle. -90 degrees is the front"
    if z < T[0][0]: w, d, yc = T[0][1], T[0][2], T[0][3]
    else: w, d, yc = table(z, T)
    c, s = cos(a), sin(a); return V(((w + off) * copysign(abs(c) ** e, c), yc + (d + off) * copysign(abs(s) ** e, s), z))


def legs(name='MV_Legs'):
    "platform shoes and what holds the trousers up. Everything above moves with this part"
    rod((0, 0, 3.6), (0, 0, 4.1), 1.2, 'walnutdark', 20)
    for s in (1, -1):
        c = V((s * 1.42, -.55, STAGE)); shoe = [(x * .98, y) for x, y in ((cos(t) * .92 * (1 + .10 * (sin(t) < 0)), sin(t) * 1.75) for t in [tau * i / 26 for i in range(26)])]
        slab(c + Z * .20, X, Y, Z, shoe, .40, 'orange', .05, True); slab(c + Z * .43, X, Y, Z, [(x * .97, y * .985) for x, y in shoe], .07, 'cream', .02, True)
        ball(c + V((0, -.70, .52)), (.86, .98, .50), 'white', 18, 8); ball(c + V((0, -1.18, .62)), (.60, .50, .36), 'white', 14, 7); ring(c + V((0, -.52, .82)), V((0, -.45, 1)), .52, .055, 'gold', 16, 5)
    return done(name, V((0, 0, STAGE)), 'MV_Stage')


def trousers(name, suit, trim):
    "short bell-bottoms"
    rows = [[around(z, tau * i / 28, 0, [(3.3, 1.0, .80, 0), (3.7, 1.62, 1.26, 0), (4.0, 1.80, 1.38, 0), (4.3, 1.80, 1.38, 0)]) for i in range(28)] for z in (3.3, 3.5, 3.7, 4.0, 4.3)]; join(rows, suit, 28, rep=2)
    for s in (1, -1):
        pts = catmull([(s * .86, 0, 4.0), (s * .98, -.02, 3.2), (s * 1.16, -.04, 2.35), (s * 1.34, -.06, 1.52)], 4); r = smooth1([.90, .80, .84, 1.22], 4)
        pipe(pts, r, suit, 22, mod=lambda i, a: 1 + .035 * sin(i * 1.3 + 4 * tau * a) * min(1, i / 6), vrep=1); h = pts[-1]; ring(h + Z * .03, Z, 1.20, .085, trim, 24, 6)
        front = [p + V((s * .10, -q * 1.0, 0)) for p, q in zip(pts, r)]; pipe(front[2:], .035, trim, 5)              # the crease, ironed sharp
    return done(name, V((0, 0, STAGE)), 'MV_Legs')


def cabinet(z0, z1, n=36, k=8):
    rows = [[around(z0 + (z1 - z0) * j / k, tau * i / n) for i in range(n)] for j in range(k + 1)]; join(rows, 'walnut', n, rep=3)


def belly(name='MV_Torso'):
    "the lower half of the cabinet. It never changes, so the tape deck always has a place"
    cabinet(4.0, 7.05, k=5); rows = [[around(4.28, tau * i / 32, .05 + q, e=E_) + Z * dz for i in range(32)] for dz, q in ((-.24, 0), (-.24, .05), (.24, .05), (.24, 0))]; join(rows, 'navy', 32, True, False)
    p = V((0, -1.44, 4.28)); lat(p, F, [(0, .50), (.14, .50), (.20, .44), (.20, .34), (.16, .32)], 'gold', 22); lat(p + F * .10, F, [(0, .30), (.18, .28), (.22, .22)], 'coral', 18); slab(p + F * .33 + Z * .10, X, Z, F, rect(.07, .22, 0), .04, 'cream')
    slab(V((0, .0, 5.6)) + Y * 1.70, X, Z, Y, rect(2.6, 1.9, .12), .12, 'walnutdark', .03)                                                          # connectors at the back
    for i, m in enumerate(('coral', 'rub', 'coral', 'rub')): lat(V((-.75 + .5 * i, 1.74, 5.3)), Y, [(0, .15), (.16, .15), (.22, .10)], m, 10); lat(V((-.75 + .5 * i, 1.74, 5.95)), Y, [(0, .10), (.10, .10)], 'gold', 10)
    return done(name, WAIST, 'MV_Legs')


def chest(name='MV_Chest'):
    "the upper half: wood, a false shirt front with frills, and a very wide tie"
    cabinet(6.9, 10.2, k=9); t = tree(); zs = [6.75 + 3.3 * j / 10 for j in range(11)]; w = lambda z: .60 + .52 * ease((z - 6.7) / 1.4)
    put = lambda x, z, off: onto([(x, -2.4, z)], off, t)[0]; front = lambda x, z, off: V((x, around(z, -pi / 2).y + abs(x) ** 2.2 * .035 - off, z))
    grid([[front(w(z) * (i / 6 - 1) * 1.0, z, .10 if 0 < i < 12 else -.05) for i in range(13)] for z in zs], 'cream')
    for x0 in (-.86, -.56, .56, .86):                # frills
        n = 34; grid([[front(x0 * min(1, w(z) / 1.12) + dx + (.09 * sin(j * 1.45 + x0 * 9) if dx else 0), z, off + (.05 * cos(j * 1.45) if dx else 0)) for dx, off in ((-.02, .10), (.14 * copysign(1, x0), .30), (.20 * copysign(1, x0), .22))] for j, z in enumerate([6.95 + 2.75 * q / n for q in range(n + 1)])], 'white', flip=x0 < 0)
        grid([[front(x0 * min(1, w(z) / 1.12) + dx + (.09 * sin(j * 1.45 + x0 * 9) if dx else 0), z, off - .01 + (.05 * cos(j * 1.45) if dx else 0)) for dx, off in ((-.02, .10), (.14 * copysign(1, x0), .30), (.20 * copysign(1, x0), .22))] for j, z in enumerate([6.95 + 2.75 * q / n for q in range(n + 1)])], 'white', flip=x0 > 0)
    rod((0, .1, 9.9), (0, .1, 10.35), .95, 'rub', 22)
    for z in (10.12, 10.28): ring((0, .1, z), Z, .95, .09, 'rub', 22, 6)
    return done(name, WAIST, 'MV_Torso')


def tie(name='MV_Tie'):
    K_ = V((0, -1.70, 9.62)); L = [(0, .22, .02), (.35, .30, -.10), (.9, .40, -.20), (1.6, .54, -.25), (2.3, .66, -.20), (2.62, .60, -.16), (3.0, .04, -.10)]
    for back in (0, 1):
        rows = [[K_ + V((x * w, y - .05 * (1 - x * x) + .10 * back, -z)) for x in (-1, -.5, 0, .5, 1)] for z, w, y in L]; grid(rows, 'lining', lambda j, i: (.1 + .35 * i / 4, .95 - j / 6 * .9), flip=not back)
    for s in (1, -1): pipe([K_ + V((s * w, y + .05, -z)) for z, w, y in L], .045, 'coral', 5)
    slab(K_ + V((0, -.10, .02)), X, Z, F, [(-.42, .28), (-.24, -.30), (.24, -.30), (.42, .28)], .34, 'coral', .08, True)
    for s in (1, -1):                                # butterfly collar, wide enough to take off
        c = V((s * .30, -1.52, 10.08)); d = V((s * .30, -1, .42)).normalized(); u = V((s, 0, 0)); u = (u - d * u.dot(d)).normalized(); v = d.cross(u) * s; poly = [(-.12, .22), (.95, .30), (1.55, -1.25), (.12, -.52)]; slab(c, u, v, d, poly if s > 0 else poly[::-1], .11, 'white', .03)
    return done(name, K_, 'MV_Torso')


def jacket(name, suit, trim, parent='MV_Torso', pocket=True, lapels=True, gap=None, keep=None):
    "quilted, open at the front. gap: another opening. keep: gets the outside point for a height and an angle, for whatever sits on it"
    n = 34; zs = [3.25, 3.6, 4.1, 4.8, 5.5, 6.2, 7.0, 7.7, 8.4, 8.85, 9.2, 9.5, 9.72, 9.92, 10.08, 10.2]; hem = lambda z: .20 + max(0, 4.4 - z) ** 1.5 * .30; rows = []
    def span(z, off): xo = table(z, gap or OPEN)[0]; w = (table(z, CABINET) if z > 4 else CABINET[0][1:])[0] + off; a = acos(min(.98, (xo / w)) ** (1 / E_)); return a
    for z in zs:
        off = hem(z); a = span(z, off); A = [-a + (pi + 2 * a) * i / (n - 1) for i in range(n)]; r = [around(z, q, off) for q in A]; r = [around(z, A[0], .02)] + r + [around(z, A[-1], .02)]; rows.append([V((p.x, p.y, z)) for p in r])
    m = n + 2; rows = [[around(3.25, -span(3.25, hem(3.25)) + (pi + 2 * span(3.25, hem(3.25))) * min(1, max(0, (i - 1) / (n - 1))), .05) for i in range(m)]] + rows
    join(rows, suit, m, True, False, colors=lambda i, j: trim if i in (0, m - 2) or j == 0 else suit, wrap=False, rep=5, vrep=2); t = tree()
    a = span(4.4, hem(4.4)); inner = [[around(z, -a + (pi + 2 * a) * i / 20, .06 + (hem(z) - .20)) for i in range(21)] for z in (3.27, 3.9, 4.6)]; grid(inner, 'lining', lambda j, i: (tw(i / 20 * 4 + 1e-6), j / 2), flip=True)
    B = [around(z, pi / 2, hem(z) + .02) for z in (3.3, 3.8, 4.5, 5.2)]; pipe(B, .05, trim, 5)                # vent at the back
    for s in (1, -1) if lapels else ():              # lapels as long as surfboards
        top, end = V((s * 1.08, -2.4, 10.12)), V((s * 1.98, -2.6, 5.75)); prof = [(0, .20), (.06, .42), (.16, .66), (.24, .70), (.27, .52), (.30, .58), (.40, .72), (.55, .72), (.70, .60), (.84, .40), (.95, .18), (1, .02)]; R = []
        for q, w in prof: c = top.lerp(end, q) + X * s * .22 * sin(pi * q); R.append([c + X * s * w * k for k in (-1, -.5, 0, .5, 1)])
        L = [onto(r, .11 + .07 * (1 - abs(q[0] - .5)), t) for r, q in zip(R, prof)]; L = [[p + V((s * .03 * (k - 2), -.05 * (1 if k in (1, 2, 3) else 0), 0)) for k, p in enumerate(r)] for r in L]; grid(L[::-1], 'suitdark' if suit != 'suitgold' else 'cream', flip=s < 0)
        pipe([r[-1] for r in L] + [r[0] for r in L[::-1]], .055, 'cream' if suit != 'suitgold' else 'coral', 6, True)
    if pocket:
        c = onto([(2.55, -2.4, 7.55)], .02, t)[0]; d = V((.42, -1, 0)).normalized(); u = V((1, .42, 0)).normalized(); v = Z + X * .1; slab(c + d * .05, u, v, d, rect(.95, .20, .05), .10, trim, .02)
        for i, h in ((-1, .42), (0, .62), (1, .38)): slab(c + d * .06 + u * i * .24, u, v, d, [(-.24, 0), (.24, 0), (.05, h)], .07, 'orange' if i else 'lining', .015)
        c = onto([(-3.24, -2.4, 7.80)], .06, t)[0]; d = V((-.50, -1, .05)).normalized(); slab(c + d * .02, Z.cross(d).normalized(), d.cross(Z.cross(d).normalized()), d, rect(1.0, 1.0, .14), .08, 'coral', .02); sticker(c + d * .075, d, .96, .96, 'badge')
    if keep: keep(lambda z, q, off=0: around(z, q, hem(z) + off), span, hem, t)
    return done(name, WAIST, parent)


def planar(poly, p, u, v, m, s, uv0=(.5, .5)):
    "flat piece with the paint laid on in metres: one tile covers s metres"
    i = len(G.vs); G.vs.extend([V(p) + u * a + v * b for a, b in poly]); face(list(range(i, len(G.vs))), m, [(uv0[0] + a / s, uv0[1] + b / s) for a, b in poly], False)


def headbox(z0, z1, W=2.28, y0=-1.52, y1=1.62, r=.95, taper=.10, cut=None, wood='walnut'):
    "a rounded cabinet lying on its back: rows run from the back to the front frame"
    c = (z0 + z1) / 2; H_ = (z1 - z0) / 2; base = rect(2, 2, .42, 5); N = len(base)
    def row(y, k, inset=0): return [V(((W * k - inset) * a * (1 + taper * b), y, c + (H_ * k - inset) * b)) for a, b in base]
    rows = [row(y1, .80), row(y1 - .12, .92), row(y1 - .42, 1), row(.5, 1.02), row(-.6, 1.02), row(y0, 1), row(y0 - .16, .985), row(y0 - .20, .95), row(y0 - .20, .90), row(y0 - .10, .885)]
    join(rows, wood, N, True, False, colors=lambda i, j: 'gold' if j == 6 else wood, rep=2, vrep=2); q = [(p.x, p.z - c) for p in rows[-1]]; planar(q, V((0, y0 - .10, c)), X, Z, 'face', 5.2)
    b = [(p.x, p.z - c) for p in rows[0]][::-1]; planar([(-x, z) for x, z in b][::-1], V((0, y1, c)), -X, Z, 'walnutdark', 5.2)
    return c


def eyes(pre, dz=0, parent=None, lower=True, dy=0):
    head_ = parent
    for s, n in ((1, 'L'), (-1, 'R')):
        e = mx(EYE, s) + V((0, dy, dz)); r = EYE_R; d = V((s * .03, -1, .0)).normalized(); ax = frame(d); ball(e, r, 'white', 24, 12, ax)
        lat(e, d, [(.665 * r / .8, .49 * r / .8), (.735 * r / .8, .415 * r / .8), (.775 * r / .8, .30 * r / .8), (.79 * r / .8, .28 * r / .8)], 'foamblue', 22, False); lat(e, d, [(.755 * r / .8, .33 * r / .8), (.80 * r / .8, .25 * r / .8), (.835 * r / .8, .12 * r / .8), (.84 * r / .8, .01)], 'rub', 20, False)
        ball(e + d * .80 * r / .8 + V((-.13, 0, .16)), (.115, .06, .125), 'white', 10, 6); ball(e + d * .82 * r / .8 + V((.12, 0, -.13)), (.05, .04, .05), 'white', 8, 5); done(pre + 'Eye_' + n, e, head_)
        q = Euler((radians(-44), 0, 0)).to_matrix(); R = r + .07; la = (X, q @ Y, q @ Z); g = radians(6)       # a dome tipped back. Tipped forward again it shuts the eye
        shell(e, (R, R, R), 'face', 6, 89, 24, 8, la, .06); pipe([e + R * cos(g) * cos(a) * la[0] + R * cos(g) * sin(a) * la[1] + R * sin(g) * la[2] for a in [tau * i / 24 for i in range(24)]], .05, 'walnutdark', 6, True); done(pre + 'Lid_' + n, e, head_)
        b = e + V((s * .10, -.40, 1.06)); pts = catmull([b + V((s * -.70, -.10, .02)), b + V((s * -.18, -.16, .24)), b + V((s * .42, -.02, .14)), b + V((s * .92, .30, -.34))], 4)
        pipe(pts, smooth1([.16, .25, .22, .07], 4), 'haircloth', 10, flat=.85); done(pre + 'Brow_' + n, b, head_)


def lowerlids(dz=0, dy=0):
    "cheeks push the lower lids up: a smile you can see without a mouth"
    for s in (1, -1):
        e = mx(EYE, s) + V((0, dy, dz)); r = EYE_R + .06; g = radians(-34); shell(e, (r, r, r), 'face', -89, -34, 24, 5, thick=.05); pipe([e + V((r * cos(g) * cos(a), r * cos(g) * sin(a), r * sin(g))) for a in [tau * i / 24 for i in range(24)]], .035, 'walnutdark', 5, True)


def hair(name, dz=0, parent='MV_Head', dy=0, back=True):
    "one perfect swoop of speaker cloth, combed into five thick locks, and one curl that he left out on purpose"
    A = lambda x, y, z: V((x, y + dy, z + dz)); S = [(A(0, .35, 14.92), (2.44, 1.66, .60)), (A(0, .62, 15.25), (2.05, 1.40, .60))]
    if back: S += [(A(0, 1.42, 14.0), (2.40, .62, 1.30)), (A(0, 1.72, 12.95), (1.95, .42, .62)), (A(0, 1.85, 12.35), (1.3, .34, .45))]
    soft(S, 'haircloth', .20, 5, rep=4)
    for k in range(5):
        t = k / 4; y = -1.30 + 2.45 * t; up = .62 * sin(pi * min(1, t * 1.15 + .12)) ** .8; w = 1 - .22 * t
        p = [A(-2.35 + .15 * t, y + .55, 14.78 + .25 * t), A(-1.75, y - .02, 15.18 + up * .7), A(-.55, y - .38, 15.62 + up), A(.85, y - .42, 15.86 + up), A(1.95, y - .22, 15.62 + up * .9), A(2.52, y + .05, 15.30 + up * .8), A(2.78, y + .16, 15.52 + up * .8)]
        pipe(catmull(p, 3), smooth1([.22 * w, .50 * w, .66 * w, .66 * w, .52 * w, .30 * w, .05], 3), 'haircloth', 11, flat=.86, up=Z, vrep=2)
    pipe(catmull([A(.55, -1.62, 15.55), A(.80, -2.18, 15.40), A(.86, -2.36, 14.98), A(.55, -2.40, 14.72), A(.30, -2.38, 14.92), A(.48, -2.36, 15.08)], 3), smooth1([.24, .22, .19, .16, .11, .03], 3), 'haircloth', 8)
    if back:
        for s in (1, -1): slab(A(s * 2.42, -.55, 13.55), Y * s, Z, X * s, [(-.55, -1.2), (.42, -1.05), (.30, 1.4), (-.45, 1.4)] if s > 0 else [(-.42, -1.05), (.55, -1.2), (.45, 1.4), (-.30, 1.4)], .26, 'haircloth', .07)
    return done(name, NECK + V((0, dy, dz)) if dz else NECK, parent)


def head():
    headbox(10.3, 14.95); lat(MOUTH + V((0, .10, 0)), F, [(0, 1.66), (.12, 1.64), (.50, 1.52), (.60, 1.46), (.60, 1.36)], 'gold', 36, False, colors=lambda i, j: 'walnutdark' if j < 2 else 'gold')
    ring(MOUTH + F * .56, F, 1.22, .20, 'rub', 36, 10); lat(MOUTH + F * .52, F, [(0, 1.08), (-.16, 1.05), (-.50, .98)], 'mouth', 32, False)      # the rubber edge of the cone does for lips
    for i in range(8): a = tau * (i + .5) / 8; bolt(MOUTH + F * .50 + V((1.44 * cos(a), 0, 1.44 * sin(a))), F, .075)
    for i in range(5):                               # whiter than anything in nature. The row hangs lowest in the middle, so it's a laugh
        x = (i - 2) * .37; hi = sqrt(1.10 ** 2 - x * x) + .02; lo = .36 + .22 * (x / .8) ** 2; slab(MOUTH + F * .62 + V((x, 0, (hi + lo) / 2)), X, Z, F, rect(.355, hi - lo, .07, 2), .16, 'white', .03)
    n = V((0, -1.72, 13.10)); lat(n, F, [(0, .56), (.12, .56), (.20, .48), (.20, .42)], 'gold', 24); lat(n + F * .14, F, [(0, .42), (.16, .40), (.32, .32), (.42, .19), (.46, .02)], 'coral', 22); [bolt(n + V((.50 * cos(a), -.13, .50 * sin(a))), F, .045) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
    lowerlids()
    for s in (1, -1):
        c = V((s * 1.62, -1.635, 12.35)); sticker(c, F, .62, .62, 'coral', True)                                                                  # rosy cheeks
        pipe(catmull([(s * 1.42, -1.66, 12.42), (s * 1.72, -1.66, 12.12), (s * 1.80, -1.66, 11.72)], 3), smooth1([.02, .055, .02], 3), 'walnutdark', 5)
        k = V((s * 2.36, .1, 12.75)); lat(k, X * s, [(-.1, .78), (.10, .78), (.14, .70), (.16, .60), (.52, .56), (.58, .50)], 'gold', 26, colors=lambda i, j: 'navy' if j < 2 else 'gold')
        for i in range(12): a = tau * i / 12; box(k + V((s * .34, .585 * cos(a), .585 * sin(a))), (.34, .09, .09), 'steel', .02)
        slab(k + V((s * .60, 0, .25)), Y, Z, X * s if s > 0 else -X, rect(.10, .36, 0), .04, 'coral') if s > 0 else slab(k + V((s * .60, 0, .25)), -Y, Z, -X, rect(.10, .36, 0), .04, 'coral')
    return done('MV_Head', NECK, 'MV_Torso')


def conepart(name, c, R, m, cap, parent, n=36, depth=.42):
    "the part that moves in and out"
    lat(c, F, [(0, R), (-.10 * R, R * .90), (-depth * R, R * .42)], m, n, False); lat(c, F, [(-depth * R, R * .43), (-(depth - .10) * R, R * .40), (-(depth - .24) * R, R * .28), (-(depth - .30) * R, R * .10), (-(depth - .305) * R, .01)], cap, max(18, n // 2), False); ring(c + F * -depth * R, F, R * .43, R * .035, 'gold', max(18, n // 2), 5)
    return done(name, c, parent)


def headset(name='MV_Headset'):
    k = V((-2.90, .1, 12.75)); tip = V((-1.52, -2.55, 10.42)); lat(k - X * .02, -X, [(0, .34), (.12, .34), (.16, .26)], 'rub', 16); pipe(catmull([k + V((-.05, -.05, -.1)), (-2.95, -1.0, 12.0), (-2.45, -2.1, 11.05), tip], 5), .05, 'steel', 6)
    ball(tip, (.30, .27, .27), 'rub', 14, 8); ring(tip + V((-.20, .06, .05)), V((1, -.35, -.2)), .20, .05, 'coral', 14, 5); return done(name, k, 'MV_Head')


# ---- arms
def hand(name, p, d, palm, s, shape, parent, k=1.72, rest=True, m='handwood'):
    "p: middle of the palm, d: where the fingers go, palm: where the palm looks. shape: open, point, fist or thumb"
    d = V(d).normalized(); palm = V(palm); palm = (palm - d * palm.dot(d)).normalized(); t = palm.cross(d) * s; Q = lambda a, b, c: p + (d * a + t * b + palm * c) * k; S = [(Q(-.02, 0, 0), Q(.16, 0, 0), .33 * k, .33 * k), (Q(0, .22, 0), Q(.10, -.24, 0), .26 * k, .25 * k), (Q(-.45, 0, 0), Q(0, 0, 0), .22 * k, .28 * k)]
    curl = {'open': (), 'point': (0, -1), 'fist': (1, 0, -1), 'thumb': (1, 0, -1)}[shape]
    for i in (1, 0, -1):
        b = i * .27
        if shape in ('fist', 'thumb'): S += [(Q(.26, b * 1.16, .02), Q(.64, b * 1.16, .10), .15 * k, .15 * k), (Q(.64, b * 1.16, .10), Q(.56, b * 1.16, .52), .15 * k, .14 * k), (Q(.56, b * 1.16, .52), Q(.28, b * 1.16, .50), .14 * k, .13 * k)]      # clear rows, one per finger
        elif i in curl: S += [(Q(.32, b, .02), Q(.54, b, .16), .155 * k, .15 * k), (Q(.54, b, .16), Q(.36, b, .46), .15 * k, .13 * k)]
        elif shape == 'point': S += [(Q(.30, b, 0), Q(.75, b, .02), .16 * k, .145 * k), (Q(.75, b, .02), Q(1.12, b, .0), .145 * k, .135 * k)]
        else: S += [(Q(.28, b, 0), Q(.66 - .05 * abs(i), b * 1.25, .05), .155 * k, .14 * k), (Q(.66 - .05 * abs(i), b * 1.25, .05), Q(.96 - .08 * abs(i), b * 1.45, .16), .14 * k, .12 * k)]
    S += {'open': [(Q(.0, .30, .02), Q(.26, .62, .16), .16 * k, .13 * k)], 'point': [(Q(.0, .30, .04), Q(.16, .66, .06), .16 * k, .135 * k)], 'fist': [(Q(.02, .30, .10), Q(.36, .20, .44), .16 * k, .13 * k)], 'thumb': [(Q(.04, .28, .04), Q(.04, .62, .02), .20 * k, .185 * k), (Q(.04, .62, .02), Q(-.14, .90, -.02), .185 * k, .165 * k)]}[shape]
    soft(S, m, .072 * k, 2 if shape in ('fist', 'thumb') else 3); o = done(name, p, parent); o['shown'] = rest; return o


POSE = {}; SETS_ = {}


def arm(pre, s, shoulder, target, pole, suit, trim, fingers=None, palm=None, shapes=('point',), parent='MV_Torso', fat=1., watch=False, hold=None):
    "sleeve, cuff and one or more hands. The first shape is the one he shows at rest, the others are scaled to nothing until a move needs them"
    n = 'L' if s > 0 else 'R'; S = V(shoulder); H = V(target); E = ik(S, H, UP, LOW, pole); u = (E - S).normalized(); w = (H - E).normalized(); H = E + w * LOW
    pipe(catmull([S - u * .25, S.lerp(E, .3), S.lerp(E, .7), E], 4), [q * fat for q in smooth1([1.02, .98, .82, .74], 4)], suit, 20, mod=lambda i, a: 1 + .022 * sin(i * 1.9 + 2 * sin(tau * a)), vrep=2); ball(S, 1.06 * fat, suit, 20, 10); ball(E, .75 * fat, suit, 16, 8)
    o = V(pole) - E; o = (E - S.lerp(H, .5)).normalized(); ball(E + o * .42 * fat, (.44 * fat, .44 * fat, .44 * fat), trim, 14, 7); done(pre + 'UpArm_' + n, S, parent)
    c = E.lerp(H, .60); pipe(catmull([E - w * .05, E.lerp(H, .3), c], 4), [q * fat for q in smooth1([.74, .76, .98], 4)], suit, 20, mod=lambda i, a: 1 + .02 * sin(i * 2.1 + 2 * sin(tau * a + 1))); ring(c, w, .92 * fat, .10, trim, 24, 6)
    lat(c - w * .1, w, [(0, .60), (.46, .66), (.52, .64), (.52, .5)], 'white', 22); rod(c, H - w * .35, .40, 'handwood', 16, .02, .36); q = V((s, -.6, .3)); q = (q - w * q.dot(w)).normalized(); lat(c + w * .24 + q * .60, q, [(0, .17), (.10, .17), (.15, .10)], 'gold', 12)
    if watch: ring(c + w * .66, w, .42, .10, 'gold', 20, 6, flat=1.3); lat(c + w * .66 + q * .42, q, [(0, .30), (.14, .30), (.18, .25)], 'gold', 18); sticker(c + w * .66 + q * .605, q, .46, .46, 'white', True)
    done(pre + 'Forearm_' + n, E, pre + 'UpArm_' + n); f = V(fingers) if fingers else w; pm = V(palm) if palm else V((-s, 0, 0))
    for i, sh in enumerate(shapes): hand(pre + 'Hand_%s_%s' % (n, sh.capitalize()), H, *((V((s * .68, -.73, .12)), V((-s * .72, -.69, -.08))) if sh == 'thumb' else (f, pm)), s, sh, pre + 'Forearm_' + n, rest=i == 0)      # thumb: straight up with the curled fingers in front, so nobody mistakes it for another finger
    POSE[pre + n] = (S, E, H, V(pole)); SETS_.setdefault(pre, {})[n] = shapes
