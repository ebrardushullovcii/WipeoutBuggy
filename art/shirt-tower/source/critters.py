"""T-shirts and little sea animals: the fans, the substitutes and the crabs all come from here. Runs inside build.py."""


def tee(w, h, sl=.30, neck=.20):
    'outline of a T-shirt, hanging from 0, w wide without sleeves, h tall'
    a = w / 2
    return [(-a * .92, -h), (a * .92, -h), (a, -h * .42), (a + sl * w * .62, -h * .50), (a + sl * w, -h * .26), (a * .86, -.02 * h), (neck * w, .03 * h), (neck * w * .55, -.055 * h), (-neck * w * .55, -.055 * h), (-neck * w, .03 * h), (-a * .86, -.02 * h), (-a - sl * w, -h * .26), (-a - sl * w * .62, -h * .50), (-a, -h * .42)]


def hanger(c, u, w, m, r=.04):
    pipe([c - u * w * .5 - Z * .14 * w, c - u * w * .1 + Z * .04 * w, c + u * w * .1 + Z * .04 * w, c + u * w * .5 - Z * .14 * w], r, m, 6)
    pipe([c + Z * .04 * w, c + Z * .16 * w, c + Z * .22 * w + u * .06 * w, c + Z * .28 * w], r * .7, steel, 5)


def bigshirt(w, h, sl, bulge, nu=22, nv=14, waves=4.5):
    'a real shirt with a front and a back, hanging from 0'
    wd = lambda v: .5 * w * (1 + .07 * v - .06 * sin(pi * v))

    def body(sgn):
        def f(u, v):
            x = 2 * u - 1; nk = exp(-(x / .30) ** 4); top = -.13 * h * abs(x) ** 1.6 - (.10 if sgn < 0 else .03) * h * nk; e = sqrt(max(0, 1 - x ** 6))
            return V((x * wd(v), sgn * (bulge * e * (.35 + .65 * sin(pi * min(1, v * .8 + .12))) + .05 * w * v * sin(x * waves * pi * .5 + 1) * e * .5), lerp(top, -h, v)))
        return f
    front, back = body(-1), body(1)
    grid(front, nu, nv, sail, lambda u, v: (u, 1 - v), flip=True); grid(back, nu, nv, sail, lambda u, v: (1 - u, 1 - v))
    for s in (-1, 1):                                  # sleeves
        a = V((s * w * .47, 0, -.13 * h)); b = V((s * w * (.5 + sl), 0, -.36 * h)); n = 12; rows = []; d = (b - a).normalized(); v_ = V((-d.z * s, 0, d.x * s))
        for i in range(5):
            t = i / 4; c = a.lerp(b, t) - Z * .06 * h * t; r1 = lerp(.21, .17, t) * h * .9; r2 = max(bulge * .7, .05 * h) * lerp(.9, 1, t); rows.append([c + v_ * r1 * cos(tau * j / n) + Y * r2 * sin(tau * j / n) for j in range(n)])
        join(rows, dye, n, True, False); join([r[::-1] for r in rows], dye, n, True, False); pipe(rows[-1], .012 * w, orange, 5, True)
    pipe([front(i / nu, 1) for i in range(nu + 1)] + [back(1 - i / nu, 1) for i in range(1, nu)], .012 * w, orange, 5, True)
    pipe([front(.5 + .17 * (2 * i / 10 - 1), 0) for i in range(11)] + [back(.5 + .17 * (1 - 2 * i / 10), 0) for i in range(1, 10)], .015 * w, orange, 5, True)


def eyes(c, dx, r, n=6, k=4):
    for s in (-1, 1):
        q = V(c) + X * s * dx
        if n > 5: ball(q, r, white, n, k); ball(q + F * r * .62, r * .55, rub, n - 1, 3)
        else:
            for y_, l, m in ((.62, 1.15, white), (.75, .62, rub)): b = mark(); G.vs.extend([q + F * r * y_ + V((cos(tau * i / 6), 0, sin(tau * i / 6))) * r * l for i in range(6)]); face(list(range(b, b + 6)), m, smooth=False)


def grin(c, w):
    'a small open mouth, flat on the face'
    b = mark(); G.vs.extend([V(c) + V((x * w, 0, z * w)) for x, z in ((-.5, .16), (-.3, -.18), (0, -.30), (.3, -.18), (.5, .16))]); face(list(range(b, b + 5)), mouth, smooth=False)


def critter(kind, p, yaw=0., k=1., arms=0., c=None, fine=0):
    'about 1 m tall. arms: how high they are up. fine: more triangles for the ones you see up close, -1 for a crowd'
    i0 = mark(); n = (7, 12, 6)[fine]; h = (4, 7, 3)[fine]; e = (6, 8, 5)[fine]; t = (5, 6, 3)[fine]
    if kind == 'crab':
        ball(V((0, 0, .42)), (.46, .34, .32), c, n, h)
        for s in (-1, 1):
            rod(V((s * .15, -.12, .62)), V((s * .17, -.16, .88)), .05, c, t); a = V((s * .42, -.05, .45)); b = V((s * .66, -.12, .50 + .45 * arms)); pipe([a, a.lerp(b, .6) + V((s * .08, 0, -.05)), b], .075, c, t)
            ball(b + Z * .15, (.15, .1, .2), c, (5, 7, 4)[fine], (4, 4, 2)[fine])
            for j in range((2, 3, 0)[fine]): pipe([V((s * .30, .05 * j, .30)), V((s * (.52 + .05 * j), .1 * j, .28)), V((s * (.60 + .05 * j), .12 * j, 0))], .045, c, 4)
        eyes(V((0, -.18, .94)), .17, .13, e); grin(V((0, -.345, .46)), .34)
    if kind == 'fish':
        ball(V((0, 0, .55)), (.34, .40, .50), c, n, h); slab(V((0, .30, .30)), Y, Z, X, [(0, .05), (.42, -.24), (.32, .02), (.42, .30)], .08, orange); slab(V((0, .05, 1.05)), Y, Z, X, [(-.2, -.06), (.24, -.1), (.2, .22)], .07, orange)
        for s in (-1, 1): slab(V((s * .36, 0, .52)), (X * s + Z * (.2 + arms)).normalized(), Y, (Z - X * s * (.2 + arms)).normalized(), [(0, -.12), (.34, -.2), (.42, .02), (.32, .2), (0, .12)][::s], .06, orange)
        eyes(V((0, -.30, .72)), .16, .14, e); grin(V((0, -.405, .46)), .32)
    if kind == 'octo':
        ball(V((0, 0, .62)), (.40, .38, .44), c, n, h + 1); m = (5, 6, 5)[fine]
        for j in range(m): a = tau * j / m + .3; l = arms if j % 2 == 0 else 0; pipe([bn(a) * .22 + Z * .32, bn(a) * .48 + Z * (.14 + .5 * l), bn(a) * .66 + Z * (.06 + 1.1 * l)], [.13, .10, .03], c, t)
        eyes(V((0, -.32, .72)), .17, .15, e); grin(V((0, -.385, .50)), .30)
    if kind == 'star':
        slab(V((0, 0, .52)), X, Z, F, star(.58, .26), .2, c, .05); eyes(V((0, -.14, .62)), .13, .12, e); grin(V((0, -.106, .42)), .28)
    if kind == 'puff':
        ball(V((0, 0, .48)), .44, c, n, h + 1)
        for j in range((9, 9, 6)[fine]): a = tau * j / (9, 9, 6)[fine]; d = (bn(a) + Z * (.5 if j % 2 else -.1)).normalized(); lat(V((0, 0, .48)) + d * .42, d, [(0, .07), (.16, .004)], ivory, 4, False)
        eyes(V((0, -.34, .64)), .18, .15, e); grin(V((0, -.445, .42)), .32)
    moved(i0, shift(p) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(k, 4))


def lump(p, k, m, q):
    'a crumpled piece of clothing'
    i0 = mark(); n = 11; f = [q.uniform(.82, 1.18) for _ in range(n)]
    join([[V((cos(tau * i / n) * r * f[i], sin(tau * i / n) * r * f[(i + 3) % n], z + .07 * sin(i * 2.1 + z * 5))) for i in range(n)] for r, z in ((1, -.35), (1.02, -.05), (.82, .24), (.42, .40), (.05, .42))], m, n, cap=False)
    moved(i0, shift(p) @ Matrix.Rotation(q.uniform(0, tau), 4, 'Z') @ turn(q.uniform(-14, 14), 'X') @ Matrix.Scale(k, 4))


def pompom(seed, R_=1.45, n=120, cols=(TN['orange'], TN['ivory'], TN['aqua'], TN['orange'], TN['ivory'])):
    q = rng(seed); ball(O, R_ * .42, orange, 10 if n > 40 else 6, 7 if n > 40 else 4); uv = [(.3, .1), (.6, .1), (.6, .9), (.3, .9)]
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; d = V((cos(a) * sqrt(1 - z * z), sin(a) * sqrt(1 - z * z), z)); t = d.cross(V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1)))).normalized()
        l = R_ * q.uniform(.82, 1.08); w = R_ * .105; g = V((0, 0, -.12 * R_)); m = cols[i % len(cols)]; b = mark()
        G.vs.extend([d * .3 * R_ - t * w * .6, d * .3 * R_ + t * w * .6, d * l * .7 - t * w * 1.3, d * l * .7 + t * w * 1.3, d * l + g - t * w * .8, d * l + g + t * w * .8])
        for ids in ([0, 1, 3, 2], [2, 3, 5, 4]): ids = [b + j for j in ids]; face(ids, m, uv, False); face(ids[::-1], m, uv, False)
