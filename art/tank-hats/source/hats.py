"""The nine hats. Each function gives a mesh for the current LEVEL. exec'd after kit.py"""
import random


def star(n, R_, r):
    return [((R_ if i % 2 == 0 else r) * -sin(tau * i / (2 * n)), (R_ if i % 2 == 0 else r) * cos(tau * i / (2 * n))) for i in range(2 * n)]


def rounded(w, h, r, k=3):
    w, h = w / 2, h / 2
    return [(sx * (w - r) + r * cos(a0 + pi / 2 * q / k), sy * (h - r) + r * sin(a0 + pi / 2 * q / k)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 1.5 * pi)) for q in range(k + 1)]


def basis(o, x, y):
    x, y = V(x).normalized(), V(y); z = x.cross(y).normalized(); y = z.cross(x); m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = V(o); return m


def flower(m, M, size, petals=5, heart='yellow'):
    """A hibiscus. It opens towards the +z of M."""
    f = Mesh(); nu, nv = at(4, 2, 1), at(3, 2, 1)
    for i in range(petals):
        T = Matrix.Rotation(tau * i / petals, 4, 'Z')
        def q(u, v, up=0): w = .16 + .40 * sin(pi * min(1, v * .74 + .06)); return T @ V(((u - .5) * 2 * w * size, size * (.08 + 1.0 * v - .16 * (2 * u - 1) ** 2 * v), size * (.05 + .62 * v - .42 * v ** 3 - .05 * (2 * u - 1) ** 2 * v) + up))
        f.patch(q, 'petal', nu, nv); f.grid([[q(k / nu, j / nv, -.05 * size) for k in range(nu + 1)] for j in range(nv + 1)], 'petal', 1, False, flip=True)
    if LEVEL < 2:
        f.tube([(0, 0, 0), (0, .12 * size, .42 * size), (0, .3 * size, .72 * size)], [.13 * size, .08 * size, .06 * size], heart, at(6, 4)); f.ball((0, .32 * size, .74 * size), .15 * size, 'cherry', at(7, 5), at(4, 3))
    else: f.ball((0, 0, .15 * size), .2 * size, heart, 4, 2)
    m.add(f, M)


# ------------------------------------------------------------------ 1
def sun_hat():
    m = Mesh(); n = at(64, 32, 16); R0, R1 = 4.25, 7.25
    def brim(a, s, up=0):
        wave = .42 * sin(3 * a + .5) + .22 * sin(5 * a + 2) + .25 * max(0, -cos(a)); r = R0 + (R1 - R0) * s
        return V((r * cos(a), r * sin(a), .12 - .55 * s ** 1.6 + s ** 1.4 * wave + up))
    def crown(a, k):
        r, z = [(4.25, .3), (4.32, 1.0), (4.25, 2.1), (3.95, 3.3), (3.15, 4.35), (1.7, 4.85), (0, 4.75)][k]; r *= 1 + .02 * sin(4 * a + 1); d = .7 * exp(-((r * cos(a) - 1.9) / 1.7) ** 2 - ((r * sin(a) + 1.6) / 1.5) ** 2) * (z / 4.8); return V((r * cos(a), r * sin(a), z - d))
    inner = [(0, 2.7), (3.2, 2.3), (4.0, 1.2), (4.2, 0)]
    m.lathe(inner[::at(1, 1, 3)], n, 'straw_under', at(8, 8, 4))
    under = [0, .35, .7, 1] if LEVEL == 0 else [0, 1] if LEVEL == 2 else [0, .5, 1]
    m.turn(lambda a, s: brim(a, s, -.12), under, n, 'straw_under', at(8, 8, 4), vs=[1 - s for s in under])
    top = [1, .92, .66, .33, 0] if LEVEL == 0 else [1, .5, 0] if LEVEL == 1 else [1, 0]
    m.grid([[brim(tau * i / n, 1, -.12) for i in range(n)], [brim(tau * i / n, 1.012, .02) for i in range(n)], [brim(tau * i / n, 1, .14) for i in range(n)]], 'straw', at(8, 8, 4), vs=[0, .02, .045])
    m.turn(lambda a, s: brim(a, s, .14 + (.14 if s == .92 else 0)), top, n, 'straw', at(8, 8, 4), vs=[.0 if s == 1 else .045 + .42 * (1 - s) for s in top])
    ks = range(7) if LEVEL == 0 else (0, 2, 4, 5, 6) if LEVEL == 1 else (0, 3, 5, 6)
    m.turn(crown, ks, n, 'straw', at(8, 8, 4), vs=[.46 + .54 * k / 6 for k in ks])
    m.turn(lambda a, k: V((cos(a), sin(a), 0)) * [4.36, 4.52, 4.52, 4.30][k] + Z * [.12, .3, 1.55, 1.68][k], range(4) if LEVEL < 2 else (1, 2), n, 'ribbon', at(16, 16, 8), vs=[0, .06, .94, 1] if LEVEL < 2 else None)
    # loose straws at the edge
    q = random.Random(4)
    for _ in range(at(30, 0, 0)):
        a = q.uniform(0, tau); p = brim(a, .97, .1); d = V((cos(a + q.uniform(-.7, .7)), sin(a + q.uniform(-.7, .7)), q.uniform(-.3, .5))); m.tube([p, p + d * q.uniform(.35, .8)], [.07, .015], 'string', 3, cap=False)
    # flower on the ribbon, on the side the players see most
    a = radians(-24); c = V((cos(a), sin(a), 0)); flower(m, basis(c * 4.55 + Z * 1.35, V((-sin(a), cos(a), 0)), Z * .9 - c * .45), 2.05)
    for s in (-1, 1):
        l = [c * 4.6 + Z * 1.1, c * (5.2 + .1 * s) + V((-sin(a), cos(a), 0)) * 1.5 * s + Z * (.95 + .3 * s), c * 5.3 + V((-sin(a), cos(a), 0)) * 2.9 * s + Z * .75]; w = [.1, .75, .03]; u_ = (l[2] - l[0]).normalized(); v_ = c.cross(u_) * 1
        rows = [[p - v_ * k, p + v_ * k] for p, k in zip(bow(l, at(3, 1, 1)), np.interp(np.linspace(0, 2, 2 * at(3, 1, 1) + 1), [0, 1, 2], w))]
        m.grid(rows, 'leaf', 1, False); m.grid([[p - c * .06 for p in r] for r in rows], 'leaf', 1, False, flip=True)
    # the price tag, still on
    a = radians(-62); c = V((cos(a), sin(a), 0)); t = V((-sin(a), cos(a), 0)); e = brim(a, 1.0, .22); down = (c * .62 - Z * .78).normalized(); side = (t + down * -.16).normalized(); down = (down - side * down.dot(side)).normalized(); w, h = 4.3, 2.87
    hole = e + down * .55 + c * .12; mid = hole + side * (w * .5 - .52) + down * (h * .5 - .53); T = basis(mid, side, -down)
    m.slab(rounded(w, h, .3, at(3, 1, 1)), .16, T, 'tag', 'tag', 'cherry')
    m.tube(bow([c * 4.45 + Z * .75 + t * .1, brim(a, .3, .3), brim(a, .75, .32), e + c * .1, hole], at(3, 1, 1)), .075, 'foam', at(5, 3, 3), cap=False)
    return m


# ------------------------------------------------------------------ 2
def ice_cream():
    m = Mesh(); n = at(56, 28, 14); g = V((.52, -.18, -.84)).normalized()          # where melted ice runs to
    def wob(a, k=0): return .05 * sin(3 * a + k) + .05 * sin(5 * a + 1.7 * k + 1) + .035 * sin(8 * a + k * 2.1)
    def skirt(a): return max(0, cos(a + .35)) ** 1.0 * (.55 + .55 * sin(6 * a + .4))
    def low(a, k):        # the vanilla, already very soft
        r, z = [(5.2, -.25), (5.95, -.5), (6.4, -.05), (6.35, .8), (5.9, 1.6), (4.9, 2.2)][k]; e = 1 + wob(a) * (1 if k > 0 else .5); return V((r * e * cos(a), r * e * sin(a), z - (skirt(a) * .8 if 0 < k < 4 else 0) + .15 * sin(4 * a + 2) + .5 * max(0, -cos(a)) * (k < 4)))
    def high(a, k):       # the strawberry
        r, z = [(5.0, 1.5), (5.5, 1.35), (5.65, 2.1), (5.35, 3.2), (4.6, 4.2), (3.4, 4.8), (1.8, 5.0)][k]; e = 1 + wob(a, 2.3) * .8; return V((r * e * cos(a), r * e * sin(a), z - (.75 * (.5 + .5 * sin(7 * a + 1)) if k < 2 else .35 * (.5 + .5 * sin(7 * a + 1)) if k == 2 else 0)))
    cup = [(0, 2.0), (3.0, 1.75), (4.4, .95), (5.25, -.2)][::at(1, 1, 3)]
    m.turn(lambda a, k: V((cup[k][0] * cos(a), cup[k][0] * sin(a), cup[k][1])) if k < len(cup) - 1 else low(a, 0), range(len(cup)), n, 'under', at(4, 4, 2))
    ks = at(range(6), (0, 1, 2, 4, 5), (0, 2, 5)); m.turn(low, ks, n, 'vanilla', at(8, 4, 2), vs=[k / 5 for k in ks])
    ks = at(range(7), (0, 1, 3, 4, 5), (1, 3, 5)); m.turn(high, ks, n, 'berry', at(4, 4, 2), vs=[k / 6 for k in ks])
    # drips
    for i, (deg, l, r, col) in enumerate(((-72, 2.3, .52, 'vanilla'), (-46, 3.7, .62, 'berry'), (-20, 2.0, .5, 'vanilla'), (4, 4.2, .66, 'vanilla'), (27, 2.7, .55, 'berry'), (52, 3.3, .58, 'vanilla'), (78, 1.7, .46, 'berry'))):
        if i % 2 == 0 and LEVEL == 2: continue
        a = radians(deg); p = low(a, 3) * .97 + Z * (.9 if col == 'berry' else .1); out = V((cos(a), sin(a), 0))
        k = [p - Z * -.3 - out * .3, p + out * .28 - Z * .5, p + out * .42 + g * (.55 * l), p + out * .42 + g * (.86 * l), p + out * .42 + g * l, p + out * .42 + g * (l + .42)]
        m.tube(bow(k, 2) if LEVEL == 0 else k, [r * q for q in (np.interp(np.arange(11), np.arange(6) * 2, [1.1, 1.05, .62, 1.0, 1.02, .4]) if LEVEL == 0 else (1.1, 1.05, .62, 1.0, 1.02, .4))], col, at(8, 6, 4))
    # the cone, a little soft in the tip
    prof = [(4.0, 4.4), (3.35, 6.3), (2.55, 8.6), (1.7, 10.9), (.95, 12.8), (.5, 13.7), (0, 13.95)]; ks = at(range(7), (0, 2, 4, 5, 6), (0, 3, 6)); nc = at(32, 16, 8)
    def cone(a, k): r, z = prof[k]; s = (z - 4.4) / 9.5; b = 1.25 * s ** 2.4; return V((r * cos(a) + b * .4, r * sin(a) - b, z - .25 * s ** 4))
    m.turn(cone, ks, nc, 'waffle', at(2, 2, 1), vs=[k / 6 for k in ks])
    m.lathe([(3.7, 4.0), (4.35, 3.9), (4.62, 5.3), (4.5, 5.55), (4.15, 5.5), (3.6, 5.0)] if LEVEL < 2 else [(4.3, 3.9), (4.6, 5.4), (3.6, 5.3)], at(32, 16, 8), 'wafer', at(4, 2, 1), vs=[0, .1, .85, .93, .97, 1] if LEVEL < 2 else None)
    # sprinkles and a cherry on its way down
    q = random.Random(11)
    for i in range(at(46, 20, 0)):
        a = q.uniform(0, tau); k = q.uniform(2.2, 4.6); p = high(a, int(k)).lerp(high(a, int(k) + 1), k % 1); nrm = V((cos(a), sin(a), .35 + .3 * (k - 2))).normalized(); d = nrm.cross(V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1)))).normalized() * .36
        m.tube([p + nrm * .06 - d, p + nrm * .06 + d], at(.15, .18), ('yellow', 'blue', 'mint', 'foam')[i % 4], at(5, 3))
    a = radians(-36); p = V((5.75 * cos(a), 5.75 * sin(a), 3.45)); m.ball(p, 1.05, 'cherry', at(14, 9, 6), at(9, 6, 3)); m.tube(bow([p + V((0, 0, .9)), p + V((.25, -.1, 1.8)), p + V((.95, -.2, 2.6))], at(3, 1, 1)), at(.09, .1, .14), 'stem', at(5, 4, 3))
    return m


# ------------------------------------------------------------------ 3
def moon_cheese():
    """A round cheese with holes, a cup below and a bite out of its upper edge. Cut with booleans, then every corner gets the exact normal of the ball it came from."""
    C, RB = V((0, 0, 3.75)), 6.3; q = random.Random(5); d = lambda az, el: V((cos(radians(az)) * cos(radians(el)), sin(radians(az)) * cos(radians(el)), sin(radians(el))))
    balls = [(C, RB, 'cheese', 1)]
    balls.append((V((0, 0, -6)), 8.1, 'cheese_under', -1))
    axis = d(-46, 44); bite = C + axis * 7.5; u, v, w = frame(axis); balls.append((bite, 3.7, 'bite', -1))
    for i in range(at(7, 7, 0)): a = tau * i / 7 + .2; balls.append((bite - axis * .9 + (u * cos(a) + v * sin(a)) * 2.25, 2.25, 'bite', -1))
    if LEVEL == 2: balls[-1] = (bite, 4.3, 'bite', -1)
    holes = [(22, 3, 1.3), (62, 28, 1.0), (-92, 4, 1.35), (100, 5, 1.25), (140, 38, 1.5), (-140, 20, 1.2), (180, 2, 1.0), (-8, -14, .75), (-50, -14, .85), (78, 62, .85), (-128, 60, 1.0), (44, -12, .7), (-160, 55, .7), (125, -14, .7), (-118, -14, .6), (28, 58, .6)]
    for az, el, r in holes[:at(16, 9, 4)]: balls.append((C + d(az, el) * (RB + r * .28), r, 'hole', -1))
    obs = []
    for i, (c, r, region, sign) in enumerate(balls):
        b = Mesh(); big = i == 0; low = region == 'cheese_under'
        nu, nv = (at(40, 24, 14), at(22, 13, 8)) if big else (at(32, 20, 12), at(20, 12, 8)) if low else (at(18, 9, 7), at(11, 6, 5)) if region == 'bite' else (at(14, 9, 7), at(9, 5, 5)) if r > 1.1 else (at(11, 7, 6), at(7, 4, 4))
        b.ball(c, r, region, nu, nv); me = b.build('ball%d' % i); me.materials.clear()
        for k in range(len(balls)): me.materials.append(bpy.data.materials.get('_b%d' % k) or bpy.data.materials.new('_b%d' % k))
        me.polygons.foreach_set('material_index', [i] * len(me.polygons)); o = bpy.data.objects.new('ball%d' % i, me); bpy.context.scene.collection.objects.link(o); obs.append(o)
    for o in obs[1:]:
        x = obs[0].modifiers.new('cut', 'BOOLEAN'); x.object = o; x.operation = 'DIFFERENCE'; x.solver = 'EXACT'
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(obs[0].evaluated_get(bpy.context.evaluated_depsgraph_get()))
    import bmesh
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.035); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=.01); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
    names = [int(x.name.split('.')[0][2:]) for x in me.materials]; m = Mesh(); m.v = [V(p.co) for p in me.vertices]; uv = me.uv_layers[0].data; m.normals = []
    for p in me.polygons:
        c, r, region, sign = balls[names[p.material_index]]; m.f.append(list(p.vertices)); m.uv.append([tuple(uv[l].uv) for l in p.loop_indices]); m.smooth.append(True); m.normals += [((m.v[i] - c).normalized() * sign) for i in p.vertices]
    for o in obs: bpy.data.objects.remove(o)
    # a cocktail stick with a flag, because somebody was here first
    f = Mesh(); a, t = V((-1.2, 1.0, 9.6)), V((-1.75, 1.45, 14.6)); f.tube([a, t], .16, 'pick', at(8, 5, 3)); f.ball(t, .3, 'cherry', at(8, 5, 4), at(5, 3, 2)); up = (t - a).normalized(); s = V((.86, -.52, .0)); s = (s - up * s.dot(up)).normalized(); nn = s.cross(up); k = at(8, 3, 1)
    pt = lambda x, y, e: t - up * .45 + s * (4.1 * x + .1) - up * (2.8 * (1 - y)) + nn * (.32 * sin(5.2 * x) * x ** .5 + e) - up * .25 * x
    rows = lambda e: [[pt(i / k, j, e) for i in range(k + 1)] for j in (0, 1)]
    f.grid(rows(.05), 'flag', 1, False, flip=False); f.grid([r[::-1] for r in rows(-.05)], 'flag', 1, False)
    m.stick = f; return m


# ------------------------------------------------------------------ 4
def cowboy_hat():
    m = Mesh(); n = at(72, 32, 16); lift = 1.0
    def brim(a, s, up=0):
        c, e = cos(a), sin(a); r = lambda x, y: 1 / sqrt((c / x) ** 2 + (e / y) ** 2); r0, r1 = r(2.75, 3.25), r(5.35, 6.1); roll = abs(c) ** 1.7
        q = s ** 1.25; rr = r0 + (r1 - r0) * (s - .20 * roll * s ** 4); return V((rr * c, rr * e, lift + 2.75 * roll * q ** 1.7 - .55 * abs(e) ** 5 * s ** 2 * (1.3 if e < 0 else .8) + up))
    def crown(a, k):
        f, z = [(1, 0), (1.02, .9), (.98, 2.2), (.94, 3.3), (.89, 3.95), (.79, 4.4), (.64, 4.6), (.45, 4.6), (.22, 4.6), (0, 4.6)][k]; r = f / sqrt((cos(a) / 2.75) ** 2 + (sin(a) / 3.25) ** 2); x, y = r * cos(a), r * sin(a); h = smooth(.8, 4.2, z)
        x *= 1 - .30 * h * smooth(.6, -3.2, y); z -= h * (1.15 * exp(-(x / 1.0) ** 2) * (1 - .4 * smooth(0, 3, y)) + .5 * smooth(-.6, -3.4, y)); return V((x, y, z + lift + .05))
    inner = at([(0, 2.6), (.8, 2.4), (.98, 1.1), (1, 0)], [(0, 2.5), (.95, 1.8), (1, 0)], [(0, 1.8), (1, 0)])
    m.turn(lambda a, k: V((inner[k][0] * brim(a, 0).x, inner[k][0] * brim(a, 0).y, lift - .16 + inner[k][1])), range(len(inner)), n, 'leather_under', 4)
    ss = at([0, .25, .5, .75, .92, 1], [0, .45, .8, 1], [0, .6, 1])
    m.turn(lambda a, s: brim(a, s, -.17), ss, n, 'leather_under', 4)
    m.turn(lambda a, k: brim(a, (1, 1.015, 1)[k], (-.17, 0, .17)[k]), range(3), n, 'string', 4)
    m.turn(lambda a, s: brim(a, s, .17), ss[::-1], n, 'leather', 4, vs=[(1 - s) * .55 for s in ss[::-1]])
    ks = at(range(10), (0, 2, 4, 5, 6, 7, 9), (0, 3, 5, 7, 9)); m.turn(crown, ks, n, 'leather', 4, vs=[.16 + .84 * k / 9 for k in ks], phase=pi / n)
    m.turn(lambda a, k: (crown(a, 0) * (1.015, 1.055, 1.055, 1.02)[k]) * 1 + Z * ((.1, .2, 1.1, 1.2)[k] - crown(a, 0).z * ((1.015, 1.055, 1.055, 1.02)[k] - 1)), range(4) if LEVEL < 2 else (1, 2), n, 'band', 4, vs=[0, .1, .9, 1] if LEVEL < 2 else None)
    # the sheriff's star, one at the front and one on the outer side
    for a, big in ((-90, 1.15), (0, 1.15)):
        a = radians(a); c = V((cos(a), sin(a), 0)); p = crown(a, 2); p = p + c * .22 + Z * .15; T = basis(p, V((-sin(a), cos(a), 0)), Z - c * .10)
        m.slab(star(5, big, big * .5), .24, T, 'gold2', 'gold2', 'gold2')
        if LEVEL == 0:
            for x, y in star(5, big, big * .5)[::2]: m.ball(T @ V((x, y, .02)), .17, 'yellow', 6, 4)
            m.ball(T @ V((0, 0, .1)), (.36, .36, .2), 'yellow', 9, 4, T.to_3x3().to_4x4())
    return m


# ------------------------------------------------------------------ 5
def cactus():
    m = Mesh()
    def body(m, prof, ribs, deep, region, M, k):
        n = ribs * k; m.turn(lambda a, j: M @ V((prof[j][0] * (1 - deep * (.5 + .5 * cos(a * ribs))) * cos(a), prof[j][0] * (1 - deep * (.5 + .5 * cos(a * ribs))) * sin(a), prof[j][1])), range(len(prof)), n, region, ribs, vs=[p[2] for p in prof] if len(prof[0]) > 2 else None)
    def spikes(m, prof, ribs, zs, M, l, count):
        z_, r_ = [p[1] for p in prof], [p[0] for p in prof]
        for i in range(ribs):
            a = tau * (i + .5) / ribs; c = V((cos(a), sin(a), 0)); t = V((-sin(a), cos(a), 0))
            for j, z in enumerate(zs):
                z += .35 * (i % 2); r = np.interp(z, z_, r_); s = (np.interp(z + .1, z_, r_) - np.interp(z - .1, z_, r_)) / .2; nn = (c - Z * s).normalized(); p = c * r + Z * z - nn * .05; w = nn.cross(t)
                for h in range(count): b = tau * h / count + i; m.tube([M @ p, M @ (p + (nn + (t * cos(b) + w * sin(b)) * .75).normalized() * l)], [.075, .012], 'spine', 3, cap=False)
    prof = [(4.75, .1), (4.95, .95), (5.12, 2.4), (5.1, 4.2), (4.72, 5.9), (3.9, 7.2), (2.6, 8.05), (1.2, 8.35), (0, 8.4)]; prof = [(r, z, i / 8) for i, (r, z) in enumerate(prof)]; pr = [prof[i] for i in at(range(9), (0, 2, 4, 5, 6, 8), (0, 3, 5, 8))]
    m.lathe([(0, 2.3), (3.3, 2.0), (4.15, 1.0), (4.3, .3)][::at(1, 1, 3)], at(24, 12, 12), 'navy', 1); body(m, pr, 12, .11, 'cactus', Matrix(), at(4, 2, 1))
    spikes(m, prof, 12, at((1.2, 3.0, 4.8, 6.4), (), ()), Matrix(), .62, 4)
    # arms: one raised as if it wanted to ask something, one that gave up
    for pts, r in (([(.2, -4.3, 2.9), (.3, -6.0, 2.9), (.3, -6.75, 3.7), (.3, -6.75, 5.5), (.3, -6.7, 6.9)], 1.12), ([(-.2, 4.3, 4.2), (-.3, 5.9, 4.3), (-.4, 6.6, 3.7), (-.4, 6.7, 2.7)], 1.0)):
        p = bow(pts, at(3, 2, 1)); e = (p[-1] - p[-2]).normalized(); p += [p[-1] + e * r * .55, p[-1] + e * r * .88]; m.tube(p, [r] * (len(p) - 2) + [r * .84, r * .42], 'cactus', at(18, 12, 6), 6, ribs=at(.12, .1, 0))
        if LEVEL == 0:
            for s in (.35, .62, .88):
                i = int(s * (len(pts) - 1) * 3); c = p[i]; w = (p[i + 1] - p[i - 1]).normalized(); u, v, w = frame(w)
                for h in range(6): b = tau * (h + .5) / 6; d = u * cos(b) + v * sin(b); m.tube([c + d * r * .95, c + d * (r + .5) + w * .1], [.07, .012], 'spine', 3, cap=False)
    # the smaller cactus it wears, tipped over one side
    T = Matrix.Translation((.35, -.5, 7.75)) @ Matrix.Rotation(radians(13), 4, 'X') @ Matrix.Rotation(radians(9), 4, 'Y'); sp = [(2.05, -.1), (2.3, .7), (2.3, 1.7), (1.95, 2.7), (1.2, 3.35), (0, 3.55)]; sp = [(r, z, i / 5) for i, (r, z) in enumerate(sp)]; s = [sp[i] for i in at(range(6), (0, 2, 3, 5), (0, 3, 5))]
    body(m, s, 9, .13, 'cactus_small', T, at(4, 2, 1)); m.lathe([(0, .1), (2.05, -.1)], at(18, 9, 9), 'stem', 1, T); spikes(m, sp, 9, at((.9, 2.1), (), ()), T, .42, 3)
    for side in (-1, 1):
        k = Mesh(); k.tube(bow([(0, side * 1.9, 1.2), (0, side * 2.75, 1.2), (0, side * 3.05, 1.9), (0, side * 3.05, 2.7 - .5 * (side > 0))], at(2, 1, 1)), at([.5] * 6 + [.25], [.5, .5, .5, .3], [.5, .5, .5, .3]), 'cactus_small', at(10, 8, 5), 5 if LEVEL < 2 else 1); m.add(k, T)
    flower(m, T @ Matrix.Translation((.1, 0, 3.4)) @ Matrix.Rotation(radians(18), 4, 'Y'), 1.75)
    return m


# ------------------------------------------------------------------ 6
def shark_fin():
    m = Mesh(); n = at(64, 32, 16)
    def loop(a, r, z): w = .10 * sin(6 * a + 1) + .06 * sin(11 * a); return V(((r + w) * cos(a), (r + w) * sin(a) * 1.05, z + .10 * sin(5 * a)))
    prof = [(5.86, .15), (6.0, 0), (6.12, .1), (6.16, .85), (6.12, 1.6), (6.0, 1.7), (5.86, 1.6)] if LEVEL < 2 else [(6.12, 0), (6.12, 1.7)]
    m.turn(lambda a, k: loop(a, *prof[k]), range(len(prof)), n, 'elastic', at(8, 8, 4), vs=[0, .0, .06, .5, .94, 1, 1] if LEVEL < 2 else None)
    m.turn(lambda a, k: loop(a, 5.86 if LEVEL < 2 else 6.0, (1.6, .15)[k]), range(2), n, 'elastic', at(8, 8, 4))
    # the pad the fin is glued to
    def pad(a, s, up): y = 6.35 * s * sin(a); x = 3.0 * s * cos(a) * (1 - .12 * sin(a)); return V((x, y, 1.05 + 1.55 * (1 - (y / 6.4) ** 2) * (1 - .10 * x * x / 4) - .25 * (x / 3) ** 2 + up))
    k = at(36, 20, 12); ss = at([0, .4, .8, 1], [0, .7, 1], [0, 1])
    m.turn(lambda a, s: pad(a, s, -.32), ss, k, 'navy'); m.turn(lambda a, j: pad(a, (1, 1.03, 1)[j], (-.32, 0, .3)[j]), range(3), k, 'steel'); m.turn(lambda a, s: pad(a, s, .3), ss[::-1], k, 'steel')
    # the fin: a drop-shaped slice that gets thinner and leans back
    H = 9.6; ts = at(np.r_[0, .03, .08, .16, .24, .315, .37, .425, .46, .52, .58, .66, .74, .82, .89, .945, .985, 1.0], [0, .15, .35, .5, .58, .75, .92, 1], [0, .4, .7, 1])
    def fin(t, q):
        lead = -4.9 + 6.2 * t ** 1.7 + 1.5 * t ** 7; trail = 4.5 - 2.6 * sin(pi * min(1, t * .9)) ** 1.1 + .5 * t ** 3; trail = trail - 1.0 * max(0, 1 - abs(t - .52) / .06) - .7 * max(0, 1 - abs(t - .37) / .055)
        trail = max(trail, lead + .05) if t < 1 else lead + .55; c = trail - lead; th = (1.5 * (1 - t) ** .7 + .16) * (1 if t < .99 else .35); a = tau * q; s = .5 - .5 * cos(a); w = sin(a) * (1 - s) ** .55 * 1.45
        flare = 1 + .35 * exp(-t / .045); return V((th * w * flare * -1, lead + c * s, 1.85 + H * t + (1.05 + 1.55 * (1 - ((lead + c * s) / 6.4) ** 2) - 1.85) * exp(-t / .10)))
    k = at(20, 12, 6); rows = [[fin(t, i / k) for i in range(k)] for t in ts] + [[fin(1, .5) + V((0, -.25, .06))] * k]; b = len(m.f); m.grid(rows, 'fin', 1)
    for j in range(b, len(m.f)):      # painted from the side, the same on both sides
        m.uv[j] = [paint_at('fin', min(1, max(0, (m.v[i].y + 5) / 10)), min(1, max(0, (m.v[i].z - 1.5) / 10.5))) for i in m.f[j]]
    def on(y, z, side, off=.05):
        t = (z - 1.85) / H; best = min(range(41), key=lambda i: abs(fin(t, i / 80).y - y)); p = fin(t, best / 80); return V((side * (abs(p.x) + off), y, z))
    # a plaster from an earlier film
    if LEVEL < 2:
        for a, w in ((32, 2.9), (-34, 2.9)):
            ca, sa = cos(radians(a)), sin(radians(a)); f = lambda u, v, a=a: on(-1.15 + (u - .5) * 2.9 * ca - (v - .5) * 1.15 * sa, 5.3 + (u - .5) * 2.9 * sa + (v - .5) * 1.15 * ca, 1, .09 if a > 0 else .15); m.patch(f, 'plaster', at(5, 2), at(2, 1))
    # tabs that hold pad and band together, and the knot at the back
    for s in (-1, 1):
        T = Matrix.Translation((0, s * 6.32, .95)); m.add(box(1.9, .75, 2.25, 'rubber'), T)
        if LEVEL == 0: [m.ball(T @ V((x, s * .4, .55)), .2, 'gold2', 7, 4) for x in (-.55, .55)]
    if LEVEL < 2:
        a = radians(38); c = loop(a, 6.3, .85); o = V((cos(a), sin(a), 0)); t = V((-sin(a), cos(a), 0)); m.ball(c + o * .15, (.62, .62, .62), 'cream', at(9, 6), at(6, 4))
        for s, l in ((-1, 1.9), (1, 2.5)): m.tube(bow([c + o * .2, c + o * .8 + t * s * .5 - Z * .2, c + o * 1.0 + t * s * .9 - Z * l], at(3, 1)), [.16] + [.3] * (at(6, 2) - 1) + [.34], 'cream' if s < 0 else 'rubber', at(6, 4))
    return m


def box(a, b, c, region, r=.16):
    k = Mesh(); a, b, c = a / 2, b / 2, c / 2; o = lambda e, z: [(x * (a - e) + (0), y * (b - e), z) for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    rows = [[(0, 0, -c)] * 4, o(r, -c), o(0, -c + r), o(0, c - r), o(r, c), [(0, 0, c)] * 4]; k.grid(rows, region, 4, smooth_=False); return k


# ------------------------------------------------------------------ 7
def hard_hat():
    m = Mesh(); n = at(56, 32, 16); A, B, H, p_ = 5.75, 6.35, 5.9, 2.35
    def fit(v): k = ((v.x / A) ** 2 + (v.y / B) ** 2) ** (p_ / 2) + max(0, v.z / H) ** p_; return v * k ** (-1 / p_)
    dent = fit(V((2.6, 5.0, 3.4)))
    def shell(v, up=0):
        q = fit(v); g = V((q.x / A ** 2, q.y / B ** 2, q.z / H ** 2)).normalized(); d = (q - dent).length; return q + g * (up - .95 * exp(-(d / 1.25) ** 4) + .10 * exp(-((d - 1.75) / .4) ** 2))
    def dome(a, t, up=0): return shell(V((A * cos(a) * cos(t), B * sin(a) * cos(t), H * sin(t))), up)
    ts = [radians(q) for q in at((0, 10, 21, 33, 45, 57, 69, 80, 90), (0, 16, 34, 52, 72, 90), (0, 32, 64, 90))]
    ins = at((90, 60, 30, 0), (90, 45, 0), (90, 0)); m.turn(lambda a, t: dome(a, radians(t)) * .93 + Z * -.05 if t else V((A * .93 * cos(a), B * .93 * sin(a), 0)), ins, n, 'hard_in', at(4, 4, 2), vs=[1 - t / 90 for t in ins])
    peak = lambda a: .62 + 2.0 * max(0, -sin(a)) ** 3.2
    def edge(a, s, z): r = V((A * cos(a), B * sin(a), 0)); o = r.normalized(); return r * (.93 if s < 0 else 1) + o * peak(a) * max(0, s) + Z * (z - .32 * max(0, s) * peak(a) / 2.6 * 1.4)
    pr = [(-1, 0), (.95, -.02), (1.04, .16), (.95, .34), (.8, .28), (.0, .42)] if LEVEL < 2 else [(-1, 0), (1, 0), (0, .42)]; m.turn(lambda a, k: edge(a, *pr[k]), range(len(pr)), n, 'hard', at(4, 4, 2), vs=[0, .3, .35, .4, .45, .6] if LEVEL < 2 else None)
    m.turn(dome, ts, n, 'hard', at(4, 4, 2), vs=[.1 + .9 * k / (len(ts) - 1) for k in range(len(ts))])
    # three ridges from front to back
    for x, w, h in ((0, 1.05, .5), (-2.45, .42, .36), (2.45, .42, .36)):
        if LEVEL == 2 and x: continue
        k = at(18, 9, 6); rows = []; top = 66 if x == 0 else 58
        for s, e in ((-w * 1.25, -.08), (-w, h * .8), (-w * .7, h), (w * .7, h), (w, h * .8), (w * 1.25, -.08)):
            row = []
            for i in range(k + 1):
                t = radians(-38 + (top + 38) * i / k); f = min(1, 4.0 * (1 - abs(2 * i / k - 1)) + .02); v = V((x + s, B * sin(t), H * cos(t) * .98)); row.append(shell(v, e * f if e > 0 else e))
            rows.append(row)
        m.grid(rows[::-1], 'hard', 2, False, vs=[.62, .68, .74, .86, .92, .98], flip=True)
    # the verdict. One at the front, one on the outer side
    for a, el, w in ((-90, 22, 5.9), (0, 27, 5.9)):
        a, el = radians(a), radians(el); c = V((cos(a) * cos(el), sin(a) * cos(el), sin(el))); s = V((-sin(a), cos(a), 0)); up = c.cross(s); r = radians(-5 if a else 7); s, up = s * cos(r) + up * sin(r), up * cos(r) - s * sin(r); q = fit(c)
        h = w * .625; f = lambda u, v: shell(q + s * (u - .5) * w + up * (v - .5) * h, .10)
        m.patch(f, 'failed', at(14, 8, 3), at(8, 5, 2))
    # a bandage of grey tape next to the dent
    if LEVEL < 2:
        for r, l in ((35, 3.4), (-50, 3.0)):
            c = fit(V((3.0, 5.4, 2.1))); nn = V((c.x / A ** 2, c.y / B ** 2, c.z / H ** 2)).normalized(); s = Z.cross(nn).normalized(); up = nn.cross(s); s, up = s * cos(radians(r)) + up * sin(radians(r)), up * cos(radians(r)) - s * sin(radians(r))
            m.patch(lambda u, v: shell(c + s * (u - .5) * l + up * (v - .5) * 1.0, .1 if r > 0 else .15), 'tape', at(7, 4), at(2, 1))
    return m


# ------------------------------------------------------------------ 8
def shower_cap():
    m = Mesh(); n = at(98, 42, 16); pl = 14
    pr = [(5.45, .55), (6.15, 1.05), (6.6, 2.0), (6.6, 3.2), (6.1, 4.45), (5.0, 5.5), (3.4, 6.15), (1.7, 6.4), (0, 6.45)]; ks = at((0, 1, 2, 3, 4, 5, 6, 8), (0, 1, 2, 4, 5, 6, 8), (0, 2, 4, 6, 8))
    def cap(a, k): r, z = pr[k]; e = 1 - .055 * (.5 + .5 * cos(pl * a)) * max(0, 1 - k / 5) ** .7 * (LEVEL < 2) + .018 * sin(3 * a + k); return V((r * e * cos(a), r * e * sin(a), z + .12 * sin(2 * a + 1) * (k > 3)))
    inn = [(0, 3.0), (3.3, 2.7), (5.0, 1.5), (5.35, .5)][::at(1, 1, 3)]; m.lathe(inn, at(40, 20, 16), 'cap_in', 1)
    m.turn(cap, ks, n, 'cap', at(7, 6, 4), vs=[k / 8 for k in ks])
    def ruff(a, s, up=0): w = s * (.42 * sin(pl * a) if LEVEL < 2 else .2 * sin(5 * a)); r = 5.4 + 1.35 * s; return V((r * cos(a), r * sin(a), .55 - .55 * s + w * .8 + up))
    m.turn(lambda a, s: ruff(a, s, -.05), at([0, .5, 1], [0, 1], [0, 1]), n, 'ruffle', at(7, 6, 4), vs=at([1, .5, 0], [1, 0], [1, 0])); m.turn(lambda a, s: ruff(a, s, .06), at([1, .5, 0], [1, 0], [1, 0]), n, 'ruffle', at(7, 6, 4))
    m.lathe([(5.4, .35), (5.72, .45), (5.72, .72), (5.4, .85)] if LEVEL < 2 else [(5.6, .4), (5.6, .8)], at(40, 20, 12), 'cherry', 1)
    # shampoo that didn't get rinsed out
    q = random.Random(8)
    for i in range(at(19, 9, 4)):
        a = radians(q.uniform(-75, 62)); r = q.uniform(.5, 1.05) * (1.0 if LEVEL < 2 else 1.5); d = q.uniform(5.7, 6.6); m.ball((d * cos(a), d * sin(a), q.uniform(-.75, .05)), r, 'foam', at(9, 6, 5), at(6, 4, 3))
    for x, y, z, r in ((3.9, -3.2, 5.55, .75), (4.75, -2.6, 5.25, .5), (3.6, -4.1, 5.1, .42))[:at(3, 1, 0)]: m.ball((x, y, z), r, 'foam', at(10, 6), at(7, 4))
    return m


# ------------------------------------------------------------------ 9
def crown():
    """King Kelvin's crown of golden surfboards, the same recipe and proportions as in art/bosses/surfer-king/source/king.py, 4.55 times as large."""
    m = Mesh(); K = 4.55; n = at(48, 24, 14)
    P = lambda l: [(r * K, z * K) for z, r in l]
    outer = P([(0, 1.18), (0, 1.36), (.1, 1.42), (.18, 1.36), (.55, 1.38), (.62, 1.45), (.72, 1.38), (.72, 1.2)]) if LEVEL < 2 else P([(0, 1.18), (0, 1.39), (.72, 1.42), (.72, 1.2)])
    m.lathe(outer, n, 'gold_band', at(8, 4, 2), vs=[0, .02, .12, .2, .8, .88, .97, 1] if LEVEL < 2 else [0, .02, .9, 1]); m.lathe(P([(.72, 1.2), (0, 1.18)]), n, 'gold_band', at(8, 4, 2), vs=[.9, .3])
    m.turn(lambda a, t: V((1.21 * K * cos(a) * cos(t), 1.21 * K * sin(a) * cos(t), K * (.5 + .98 * sin(t)))), [radians(q) for q in at((0, 22, 44, 66, 90), (0, 40, 90), (0, 90))], at(24, 16, 10), 'velvet', at(4, 4, 2)); m.lathe([(0, .62 * K), (1.2 * K, .42 * K)], at(24, 16, 10), 'navy', 1)
    for i in range(12):
        e = tau * (i + .5) / 12; big = i % 2 == 0; r = K * (.2 if big else .15)
        if LEVEL < 2 or big: m.ball((sin(e) * 1.38 * K, -cos(e) * 1.38 * K, .36 * K), r, 'gem' if big else 'foam', at(10, 6, 4), at(6, 4, 2))
    prof = [(0, .2), (.12, .29), (.35, .38), (.6, .37), (.8, .27), (.93, .14), (1, .02)]; prof = [prof[i] for i in at(range(7), (0, 2, 3, 4, 6), (0, 3, 4, 6))]
    for i in range(7):
        e = tau * i / 7; d = V((sin(e), -cos(e), 0)); u = V((cos(e), sin(e), 0)); L = 2.0 if i == 0 else 1.55; ax = (Z + d * .22).normalized(); base = (d * 1.3 + Z * .6) * K; nrm = ax.cross(u).normalized(); nrm = nrm if nrm.dot(d) > 0 else -nrm; k = at(10, 6, 4)
        # each board: flat, with round edges
        ring = [(abs(cos(q)) ** .8 * (1 if cos(q) >= 0 else -1), abs(sin(q)) ** .8 * (1 if sin(q) >= 0 else -1)) for q in (tau * j / k for j in range(k))]
        b = len(m.f); m.grid([[base + (ax * L * t + u * w * x + nrm * .085 * y) * K for x, y in ring] for t, w in prof], 'gold', 1)
        for j in range(b, len(m.f)): m.uv[j] = [paint_at('gold', min(1, max(0, .5 + (m.v[h] - base).dot(u) / (.8 * K))), min(1, max(0, (m.v[h] - base).dot(ax) / (L * K)))) for h in m.f[j]]
        if LEVEL < 2: m.tube([base + (ax * L * t + nrm * .085) * K for t in at((.1, .5, .86), (.1, .86))], .035 * K, 'rubber', at(5, 4), cap=LEVEL == 0)
        m.ball(base + (ax * L * .45 + d * .1) * K, .13 * K, 'gem' if i % 2 == 0 else 'rubber', at(8, 6, 4), at(5, 4, 2)); m.ball(base + ax * (L + .1) * K, .13 * K, 'gold2', at(8, 6, 4), at(5, 4, 2))
    return m


HATS = {'SunHat': sun_hat, 'IceCreamCone': ice_cream, 'MoonCheese': moon_cheese, 'CowboyHat': cowboy_hat, 'Cactus': cactus, 'SharkFin': shark_fin, 'HardHat': hard_hat, 'ShowerCap': shower_cap, 'Crown': crown}


def mesh_of(name, level=0):
    """The finished mesh of a hat. level 0, 1 or 2."""
    global LEVEL
    LEVEL = level; m = HATS[name](); label = 'Hat_' + name + ('_LOD%d' % level if level else '')
    if not hasattr(m, 'normals'): return m.build(label)
    # the cheese keeps the exact normals of its balls
    n = len(m.f); normals = m.normals; m.add(m.stick); me = bpy.data.meshes.new(label); me.from_pydata(m.v, [], m.f); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [c for f in m.uv for p in f for c in p]); me.polygons.foreach_set('use_smooth', m.smooth); me.materials.append(material()); me.update()
    c = [V(x.vector) for x in me.corner_normals]; c[:len(normals)] = normals; me.normals_split_custom_set(c)
    return me
