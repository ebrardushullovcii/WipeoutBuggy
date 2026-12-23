"""The aerial, its five charms and what the enemies get, in two versions: near, and _LOD1 for everything farther away. package.py puts them in the .blend.
A charm hangs from its origin, down along -Z, and faces -Y. d is the detail, 0 near and 1 far."""
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/kit.py').read())
from places import curve, HOOKS, HEIGHT
OUT_ = .13                                      # how far the hooks stick out
def pick(d, a, b): return a if d == 0 else b
def string(b, p, r=.0045, d=0): b.tube(p, r, 'rope', pick(d, 4, 3), cap=False)
def flat(b, w, h, front, back, M, t=.012, bend=0, n=1, sw='cream'):
    """A card: painted on both sides, w wide, h high, top edge at the origin, bent towards the front at the bottom."""
    with b.on(M):
        v0, f0 = len(b.v), len(b.f); G = [[[b.vt((s * w / 2, y - bend * (i / n) ** 2, -h * i / n)) for s in (-1, 1)] for i in range(n + 1)] for y in (-t / 2, t / 2)]
        for i in range(n):
            q = [(0, 1 - i / n), (0, 1 - (i + 1) / n), (1, 1 - (i + 1) / n), (1, 1 - i / n)]; a, c = G
            b.fc([a[i][0], a[i + 1][0], a[i + 1][1], a[i][1]], front, q); b.fc([c[i][1], c[i + 1][1], c[i + 1][0], c[i][0]], back, q if back != sw else [(.5, .5)] * 4)
            b.fc([c[i][0], c[i + 1][0], a[i + 1][0], a[i][0]], sw, [(.5, .5)] * 4); b.fc([a[i][1], a[i + 1][1], c[i + 1][1], c[i][1]], sw, [(.5, .5)] * 4)
        b.fc([a[0][0], a[0][1], c[0][1], c[0][0]], sw, [(.5, .9)] * 4); b.fc([a[n][1], a[n][0], c[n][0], c[n][1]], sw, [(.5, .1)] * 4)
def drop(b, p, r, d=0): b.lathe([(0, 2.4 * r), (.5 * r, 1.05 * r), (1.0 * r, 0), (.6 * r, -.8 * r), (0, -1.0 * r)] if d == 0 else [(0, 2.4 * r), (r, 0), (0, -1.0 * r)], 'aqua', pick(d, 6, 4), T(p))
def knit(b, M, art, d, k=1, ws=None):
    """A sock that hangs from its cuff. The heel is behind (+Y) and the foot points to the front."""
    P_ = [((0, 0, 0), .040, .034), ((0, 0, -.030), .037, .032), ((0, 0, -.072), .034, .032), ((0, .004, -.108), .036, .040), ((0, -.012, -.142), .037, .043), ((0, -.046, -.158), .037, .034), ((0, -.084, -.162), .036, .030), ((0, -.112, -.162), .026, .021), ((0, -.124, -.162), 0, 0)]
    A = [0, 0, 0, 14, 42, 74, 88, 92, 92]; V_ = [1, .90, .74, .60, .46, .32, .19, .06, 0]
    if d: q = (0, 2, 4, 6, 8); P_, A, V_ = [[z[i] for i in q] for z in (P_, A, V_)]
    rows = []
    for (c, w, h), a in zip(P_, A): a = radians(a); rows.append((V(c) * k, X * w * k, V((0, -cos(a), sin(a) if a else 0)) * h * k))
    n = pick(d, 9, 5); m = len(rows)
    with b.on(M): b.loft(rows, art, n, True, 1, ws=ws, uv=lambda u, v: ((u) % 1.0001, V_[min(m - 1, round(v * (m - 1)))]))


# ------------------------------------------------------------------ the aerial
def aerial(d=0):
    """1.6 m, bent backwards like in the wind, five bones, six hooks that take turns left and right."""
    b = B(); N = 5; w = lambda s: {('a%d' % (i + 1)): t for i, t in weights(s).items()}
    def weights(s):
        q = s * N - .5; i = int(floor(q)); f = q - i; o = {}
        for j, t in ((i, 1 - f), (i + 1, f)): j = max(0, min(N - 1, j)); o[j] = o.get(j, 0) + t
        return o
    S_ = [0, .06, .12, .2, .3, .4, .5, .6, .7, .8, .9, 1] if d == 0 else [0, .2, .4, .6, .8, 1]
    b.tube([V(curve(s)) for s in S_], [.020 - .013 * s for s in S_], ['steel' if (i % 2 == 0 or s < .12) else 'steel' for i, s in enumerate(S_)], pick(d, 7, 4), ws=[w(s) for s in S_])
    b.bone = 'a1'
    b.lathe([(.055, 0), (.055, .022), (.036, .034), (.030, .060), (.0, .062)] if d == 0 else [(.055, 0), (.05, .03), (0, .06)], ['navy', 'teal', 'teal', 'navy'] if d == 0 else 'teal', pick(d, 12, 6))
    if d == 0: b.tube([V(curve(.045 + .075 * i / 24)) + V((.031 * cos(tau * 4 * i / 24), .031 * sin(tau * 4 * i / 24), 0)) for i in range(25)], .0075, 'orange', 3, up=Z)          # the spring
    tip = V(curve(1)); b.bone = 'a5'; b.ball(tip + V((0, .006, .036)), .062, 'fuzz', pick(d, 10, 7), pick(d, 7, 4), uv=lambda u, v: (u, v)); hooks = []
    for i, h in enumerate(HOOKS):
        s = h / HEIGHT; s += (h - curve(s)[2]) / HEIGHT; p = V(curve(s)); e = V((1 if i % 2 == 0 else -1, 0, 0)); q = p + e * OUT_; b.bone = w(s); b.bone = max(b.bone, key=b.bone.get)
        b.tube([p, p + e * .05 + Z * .016, p + e * .105 + Z * .010, q + Z * .004, q + e * .012 + Z * .026] if d == 0 else [p, q + Z * .004], .0085, 'steel', pick(d, 5, 3))
        if d == 0: b.lathe([(.024, -.018), (.024, .018)], 'orange', 6, aim(p, V(curve(s + .02)) - V(curve(s - .02))))
        hooks.append((q, b.bone))
    b.bone = None; B_ = {('a%d' % (i + 1)): (V(curve(i / N)), V(curve((i + 1) / N)), 'a%d' % i if i else 'root') for i in range(N)}; return b, {'root': (V((0, 0, 0)), V((0, 0, -.08)), None), **B_}, hooks


# ------------------------------------------------------------------ the five charms. Each gives its mesh and its bones
def wet_socks(d=0):
    b = B(); b.bone = 'root'; string(b, [(0, 0, 0), (0, 0, -.052)], d=d); string(b, [(-.088, 0, -.058), (-.03, 0, -.050), (.03, 0, -.050), (.088, 0, -.058)] if d == 0 else [(-.088, 0, -.056), (.088, 0, -.056)], .007, d); J = {}
    for s, art, y, rz in ((-1, 'sockA', .008, 28), (1, 'sockB', -.008, -28)):
        n = 'sock.L' if s > 0 else 'sock.R'; b.bone = n; M = T((s * .050, y, -.062), (0, 0, rz + 180), 1.10); knit(b, M, art, d); J[n] = (V((s * .050, y, -.055)), V((s * .050, y, -.20)), 'root')
        if d == 0:              # one peg each
            with b.on(T((s * .050, y - .036, -.052), (0, s * 6, 0))): [b.prism([(q * .002, -.030), (q * .011, -.028), (q * .012, .0), (q * .016, .026), (q * .006, .028), (q * .002, .004)], .016, 'wood', 'wood', 0, FRONT()) for q in (-1, 1)]
        t = M @ V((0, -.095, -.185)); k = 'drip.L' if s > 0 else 'drip.R'; b.bone = k; drop(b, t - Z * .012, .0125, d); J[k] = (t + Z * .012, t - Z * .02, 'root')
    b.bone = 'tag'; p = V((.108, -.01, -.070)); flat(b, .094, .050, 'tag', 'tag', T(p + V((.012, 0, -.022)), (0, 14, 0)), .006); string(b, [(.086, 0, -.058), p + V((.010, .002, -.024))], .003, d); J['tag'] = (V((.086, 0, -.058)), p - Z * .05, 'root')
    return b, J
def grudge(d=0):
    b = B(); b.bone = 'root'; string(b, [(0, 0, 0), (-.045, 0, -.040)], d=d); string(b, [(0, 0, 0), (.045, 0, -.040)], d=d); w, h = .172, .205
    with b.at((0, .004, -.046), (0, 0, 0)):
        b.box((w + .014, .010, h + .014), 'navy', .004 if d == 0 else 0, T((0, .016, -h / 2 - .002)), 1); flat(b, w, h, 'page', 'page', T((0, -.004, 0)), .026)
        if d == 0:
            for x in (-.062, -.031, 0, .031, .062): b.tube([(x, -.024, -.018), (x, -.026, .010), (x, .004, .022), (x, .026, .004)], .0052, 'steel', 4)
        else: b.box((w * .85, .044, .016), 'steel', 0, T((0, .002, .004)))
        b.bone = 'cover'; flat(b, w + .010, h + .004, 'cover', 'coral', T((0, -.030, .008), (-10, 0, 0)), .007, sw='coral'); J = {'cover': (V((0, -.024, -.038)), V((0, -.024, -.038)) + V((0, -.03, -.18)), 'root')}
        # the pencil on its cord, chewed through and mended
        b.bone = 'pencil'; q = V((.098, -.020, -.010)); string(b, [(.070, .0, .004), q + V((.002, 0, .014)), q + V((.004, 0, -.030))] if d == 0 else [(.07, 0, 0), q - Z * .03], .003, d); J['pencil'] = (V((.070, .004, -.042)), V((.10, -.016, -.15)), 'root')
        with b.on(T(q + V((.004, 0, -.030)), (0, -5, 0))):
            b.lathe([(.0, .006), (.0125, .004), (.0125, -.014), (.0125, -.020), (.0125, -.120), (.004, -.148), (0, -.156)] if d == 0 else [(.012, .004), (.0125, -.02), (.0125, -.12), (0, -.155)], ['pink', 'pink', 'steel', 'yellow', 'crumb', 'red'] if d == 0 else ['pink', 'yellow', 'crumb'], pick(d, 6, 3))
            if d == 0: b.lathe([(.0145, -.052), (.0145, -.080)], 'plaster', 7, uv=lambda u, v: (u, v))
    return b, J
def show_off(d=0, art='card', k=1):
    """The judge's card, held up by a judge who has already left."""
    b = B(); b.bone = 'root'
    if k == 1: string(b, [(0, 0, 0), (-.05, 0, -.030)], d=d); string(b, [(0, 0, 0), (.05, 0, -.030)], d=d)
    b.bone = 'card'
    with b.at((0, 0, -.028), (0, 5, 0)):
        flat(b, .222, .156, art, art, I4, .018, sw='coral')
        if d == 0: [b.ball((x, 0, .002), (.011, .013, .011), 'gold', 6, 4) for x in (-.05, .05)]
        b.tube([(0, 0, -.150), (0, 0, -.225)], .0095, 'wood', pick(d, 6, 3))
        g = 'white'
        if d == 0:              # the glove
            b.ball((.002, .002, -.200), (.026, .021, .024), g, 8, 5)
            for i in range(4): b.tube([(-.018, -.008, -.184 - .0115 * i), (-.004, -.024, -.183 - .0115 * i), (.016, -.021, -.184 - .0115 * i)], .0072, g, 5, ends=False)
            b.tube([(.020, .000, -.196), (.020, -.020, -.186), (.006, -.031, -.176)], [.008, .0085, .006], g, 5); b.lathe([(.018, -.222), (.025, -.226), (.025, -.236), (.017, -.240), (0, -.240)], ['white', 'white', 'coral', 'coral'], 8)
        else: b.ball((0, 0, -.205), (.026, .026, .030), g, 5, 3)
    return b, {'card': (V((0, 0, -.028)), V((0, 0, -.15)), 'root')}
def sausage(b, M, d, wrench=False):
    """0.29 long, along X, open at the top."""
    n = pick(d, 9, 5); xs = [(-.128, 0), (-.122, .55), (-.095, .88), (-.04, 1), (.04, 1), (.095, .88), (.122, .55), (.128, 0)] if d == 0 else [(-.128, .1), (-.09, .95), (.09, .95), (.128, .1)]
    with b.on(M):
        for s in (-1, 1): b.loft([((x, s * .026, -.012 + .25 * x * x), Y * .034 * q, Z * .040 * q) for x, q in xs], 'bun', n)
        if d == 0: [b.loft([((x, s * .012, .013 + .25 * x * x), Y * .014 * q, Z * .013 * q) for x, q in xs[1:-1]], 'crumb', 5) for s in (-1, 1)]
        ys = (-.150, -.143, -.10, 0, .10, .143, .150) if d == 0 else (-.148, -.08, .08, .148); rr = (.006, .020, .0255, .0265, .0255, .020, .006) if d == 0 else (.012, .025, .025, .012)
        b.tube([(x, 0, .018 + 1.1 * x * x) for x in ys], list(rr), 'wurst', pick(d, 9, 5), up=Z); z = lambda x: .045 + 1.1 * x * x; m = pick(d, 9, 6)
        b.tube([(-.105 + .21 * i / (m - 1), .013 if i % 2 else -.013, z(-.105 + .21 * i / (m - 1))) for i in range(m)], [.004] + [.0068] * (m - 2) + [.004], 'mustard', pick(d, 5, 3), up=Z)
def wrench(b, M, d):
    with b.on(M):
        o = [(.021 * cos(radians(a)), .062 + .021 * sin(radians(a))) for a in range(130, 411, pick(d, 40, 70))] + [(.010, .071), (.008, .060), (-.008, .060), (-.010, .071)]
        b.prism([(-.0068, 0), (.0068, 0), (.0062, .046), (-.0062, .046)], .009, 'steel', 'steel', 0, FRONT()); b.prism(o, .012, 'steel', 'steel', 0, FRONT())
def snacks(d=0):
    """A hot dog, tied up like a parcel."""
    b = B(); b.bone = 'root'; e = (-.052, .052); M = T((0, 0, -.148), (0, 32, 0)) @ T(r=(-16, 0, 0), s=.93); K = [M @ V((x, 0, .062)) for x in e]; [string(b, [(0, 0, 0), k], .0045, d) for k in K]; b.bone = 'dog'; sausage(b, M, d); n = pick(d, 8, 5)
    for x in e:
        with b.on(M): b.tube([(x, y, z) for y, z in (((0, .058), (.036, .040), (.066, .008), (.067, -.024), (.044, -.055), (-.044, -.055), (-.067, -.024), (-.066, .008), (-.036, .040)) if d == 0 else ((0, .056), (.068, .012), (.052, -.055), (-.052, -.055), (-.068, .012)))], .0046, 'red', 3, up=X, closed=True)
    return b, {'dog': (V((0, 0, -.07)), V((0, 0, -.20)), 'root')}
def cactus(d=0):
    b = B(); b.bone = 'root'; top = -.036
    for a in ((90, 210, 330) if d == 0 else (0, 180)): p = V((.062 * cos(radians(a)), .062 * sin(radians(a)), -.196)); q = V((.074 * cos(radians(a)), .074 * sin(radians(a)), -.13)); string(b, [(0, 0, 0), q, p] if d == 0 else [(0, 0, 0), V((q.x * 1.02, 0, -.1)), p], .0042, d)
    b.bone = 'body'; C = V((0, 0, -.140)); r = V((.066, .063, .073)); n = pick(d, 12, 8); l = pick(d, 7, 5); b.ball(C, tuple(r), 'cactus', n, l, uv=lambda u, v: (u % 1.0001, v), phase=n / 2)
    b.bone = 'root'; b.lathe([(.043, -.272), (.047, -.258), (.057, -.216), (.066, -.210), (.066, -.192), (.060, -.189), (0, -.194)] if d == 0 else [(.042, -.272), (.047, -.258), (.057, -.214), (.066, -.210), (.066, -.190), (0, -.192)], ['coral', 'hugs', 'coral', 'coral', 'coral', 'soil'] if d == 0 else ['coral', 'hugs', 'coral', 'coral', 'soil'], n, uv=None if False else (lambda u, v: (u % 1.0001, HV(v, d))))
    b.bone = 'body'; J = {'body': (V((0, 0, -.20)), V((0, 0, -.07)), 'root')}; g = random.Random(3)
    def spine(p, q, l_=.024, w=.0042): q = V(q).normalized(); b.lathe([(w, 0), (0, l_)], 'spine', 3, aim(p, q), cap=False)
    if d == 0:
        for i in range(17):
            z = .84 - 1.40 * i / 16; a = i * 2.399963; s = sqrt(1 - z * z); q = V((s * sin(a), -s * cos(a), z))
            if q.y < -.62 and abs(q.x) < .72 and -.62 < q.z < .52: continue                # not in its face
            spine(C + V((q.x * r.x, q.y * r.y, q.z * r.z)) * .97, q)
    for s in (-1, 1):
        S1, E1, H1 = V((s * .056, -.004, -.150)), V((s * .098, -.012, -.146)), V((s * .118, -.016, -.092)); u, f = ('upper.L', 'fore.L') if s > 0 else ('upper.R', 'fore.R')
        P_ = [S1, S1.lerp(E1, .55) - Z * .003, E1, E1.lerp(H1, .5) + X * s * .003, H1] if d == 0 else [S1, E1, H1]; W_ = [{u: 1}, {u: 1}, {u: .5, f: .5}, {f: 1}, {f: 1}] if d == 0 else [{u: 1}, {u: .5, f: .5}, {f: 1}]
        b.tube(P_, [.015, .018, .020, .021, .017] if d == 0 else [.016, .02, .018], 'green', pick(d, 6, 4), ws=W_, ends=d == 0, up=Y); J[u] = (S1, E1, 'body'); J[f] = (E1, H1, u)
        if d == 0:
            for p, q, k in ((E1 + V((s * .012, 0, -.014)), (s * .6, 0, -1), u), (E1.lerp(H1, .5) + V((s * .02, 0, 0)), (s, 0, .1), f), (E1.lerp(H1, .6) + V((0, -.018, 0)), (0, -1, .1), f), (H1 + V((0, 0, .013)), (0, 0, 1), f), (E1.lerp(H1, .8) + V((-s * .017, 0, 0)), (-s, 0, .2), f)): b.bone = k; spine(p, q, .020)
        b.bone = 'body'
    # the flower
    with b.on(T((-.022, -.016, -.074), (16, -18, 0), 1.15)):
        for i in range(pick(d, 5, 0)):
            with b.on(T(r=(0, 0, 72 * i))): b.loft([((.004, 0, .0), Y * .004, Z * .004), ((.019, 0, .007), Y * .0125, Z * .004), ((.034, 0, .010), Y * .003, Z * .002)], 'pink', 4)
        b.ball((0, 0, .007), (.011, .011, .009) if d == 0 else (.03, .03, .012), 'yellow' if d == 0 else 'pink', 6 if d == 0 else 5, 3)
    return b, J
def HV(v, d):
    m = pick(d, 6, 5); return max(0, min(1, v * m - 1))         # only the band shows the word, once from bottom to top


# ------------------------------------------------------------------ what lies on the ground, and what the enemies get
def hot_dog(d=0):
    """0.9 m, in a paper tray with a white edge, tilted so that its long side shows. Origin on the ground below its middle."""
    b = B(); b.bone = 'dog'; k = 3.0
    with b.on(T((0, 0, .37), (26, 0, 0)) @ T(s=k)):
        sausage(b, T((0, 0, .014)), d); o = [(-.146, -.070), (.146, -.070), (.146, .070), (-.146, .070)]; lo = [(-.122, -.054), (.122, -.054), (.122, .054), (-.122, .054)]; v0, f0 = len(b.v), len(b.f)
        for j, sgn in ((0, 1), (1, -1)):        # outside checked, inside white
            A = [b.vt((x * (1 - .012 * j), y * (1 - .02 * j), -.056 + .001 * j)) for x, y in lo]; C_ = [b.vt((x * (1 - .012 * j), y * (1 - .02 * j), .002)) for x, y in o]
            for i in range(4):
                q = [A[i], A[(i + 1) % 4], C_[(i + 1) % 4], C_[i]]; u = [(0, 0), (1, 0), (1, 1), (0, 1)] if i % 2 == 0 else [(0, 0), (.45, 0), (.45, 1), (0, 1)]; b.fc(q if sgn > 0 else q[::-1], 'check' if j == 0 else 'white', u if sgn > 0 else u[::-1])
            b.fc(A[::-1] if sgn > 0 else A, 'check' if j == 0 else 'white', [(0, 0), (1, 0), (1, .5), (0, .5)])
        rim = [(x, y, .002) for x, y in o]; b.tube([V(p) for a, c in zip(rim, rim[1:] + rim[:1]) for p in (V(a).lerp(V(c), .04), V(a).lerp(V(c), .96))], .0085, 'white', pick(d, 6, 3), closed=True, up=Z)
        wrench(b, T((.050, .010, .030), (-16, 14, 0), 1.15), d)
    return b, {'dog': (V((0, 0, .30)), V((0, 0, .70)), 'root')}
def wet_foot(s, d=0):
    """A soaked sock around a crowd surfer's foot, in the pose the surfer was built in. s: 1 left, -1 right. Follows calf and foot like the skin does."""
    b = B(); n = pick(d, 10, 6); f, c = ('foot.L', 'calf.L') if s > 0 else ('foot.R', 'calf.R'); a0 = radians(13)
    R_ = [((.178, -.030, .315), .092, .088, 0, {c: 1}), ((.178, -.028, .292), .097, .092, 0, {c: 1}), ((.180, -.030, .245), .090, .092, 0, {c: 1}), ((.186, -.016, .190), .102, .112, 5, {c: .6, f: .4}), ((.196, .004, .135), .114, .166, 22, {c: .2, f: .8}), ((.210, -.022, .092), .122, .168, 50, {f: 1}), ((.222, -.115, .084), .122, .100, 80, {f: 1}), ((.232, -.185, .080), .128, .090, 90, {f: 1}), ((.238, -.245, .078), .112, .080, 90, {f: 1}), ((.244, -.285, .076), .062, .046, 90, {f: 1}), ((.246, -.296, .076), 0, 0, 90, {f: 1})]
    V_ = [1, .92, .82, .70, .56, .42, .32, .22, .13, .04, 0]
    if d: q = (0, 2, 4, 5, 7, 9, 10); R_ = [(R_[i][0], R_[i][1] * 1.08, R_[i][2] * 1.10, *R_[i][3:]) for i in q]; V_ = [V_[i] for i in q]
    rows = []; m = len(R_)
    for (p, w, h, a, _) in R_: a = radians(a); t = a0 * min(1, a / 1.2) * s; x = V((cos(t), sin(t) * -1 * 0 + 0, 0)); rows.append((V((p[0] * s, p[1], p[2])), V((cos(a0 * s * min(1, a)), sin(a0 * s * min(1, a)), 0)) * w, V((0, -cos(a), sin(a))) * h))
    b.loft(rows, 'sockwet', n, True, .92, ws=[q[4] for q in R_], uv=lambda u, v: (u % 1.0001, V_[min(m - 1, round(v * (m - 1)))])); b.v = [V((p.x, p.y, max(p.z, -.012))) for p in b.v]
    return b
def drops(d=0):
    """Three drops that fall off a wet foot. One small mesh for all, to scatter."""
    b = B(); [drop(b, p, r, 1) for p, r in (((0, 0, .02), .022), ((.07, -.05, .05), .015), ((-.05, .06, .035), .017))]; return b
def footprint():
    """A wet footprint, 5 mm above the sand, toes to the front."""
    b = B(); o = [(0, .13), (.05, .115), (.062, .06), (.045, 0), (.062, -.06), (.072, -.10), (.03, -.13), (-.03, -.135), (-.06, -.10), (-.048, -.03), (-.045, .05), (-.05, .11)]
    b.prism(o, .010, 'wet', 'wet', 0, back=False); [b.prism([(x + r * cos(tau * i / 5), y + r * sin(tau * i / 5)) for i in range(5)], .010, 'wet', 'wet', 0, back=False) for x, y, r in ((.055, -.150, .020), (.020, -.165, .017), (-.012, -.166, .015), (-.040, -.158, .013), (-.062, -.142, .012))]; return b
def kick_me(d=0):
    """0.35 m. Its top edge is the origin, the written side faces +Y, away from the surfer's back."""
    b = B(); flat(b, .35, .35, 'kick', 'kick', T(r=(0, 0, 180)), .008, .055, pick(d, 4, 1), sw='note'); return b
def spines():
    """Three spines, pointing to +Y. Origin where they went in."""
    b = B(); [b.lathe([(.017, -.04), (.014, .06), (0, .21)], ['spine', 'spine'], 6, aim((x, 0, z), (x * 1.6, 1, z * 1.2 + .1)), cap=False) for x, z in ((-.07, .02), (.02, .07), (.065, -.03))]; return b
