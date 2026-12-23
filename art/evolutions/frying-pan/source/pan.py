"""Frying Pan, the evolution of the fire trail. The player closes a loop of fire, and it becomes a frying pan.

The game draws its weapons from a baked list of poses, one per frame. So the size of the pan is a clip: Pan_Size goes from 4 m to 16 m radius,
and the wall, the lip and the lettering keep their proportions all the way, which an even resize would not do.
"""
PRE, FILE = 'Pan', 'frying-pan'
R0, FLAT, FOLK = 10., 8.3, 24                       # radius the pan is built at, its flat floor, bones along the rim
R_MIN, R_MAX, SIZES = 4., 16., 25                   # Pan_Size: frame 1 is 4 m, every frame adds half a metre
TOP = .22                                           # height of the iron floor, where surfers stand


def wall_scale(r): return .78 + .022 * r            # 0.87 at 4 m, 1.0 at 10 m, 1.13 at 16 m
def handle_scale(r): return (3.3 + .57 * r) / 9     # the handle is 5.6 m long on the smallest pan and 12.4 m on the largest


def rim_weights(a):
    t = (a / tau * FOLK) % FOLK; i = int(t); f = t - i
    return {'rim_%02d' % i: 1 - f, 'rim_%02d' % ((i + 1) % FOLK): f} if f > 1e-4 else {'rim_%02d' % i: 1}


def frying_pan():
    root = empty('Pan'); bones = {'root': ((0, 0, 0), (0, 0, .5), None), 'floor': ((0, 0, 0), (0, 0, .4), 'root'), 'handle': ((0, -R0, .5), (0, -R0, 1.1), 'root')}
    at = lambda a: V((R0 * sin(a), -R0 * cos(a), 0))
    for i in range(FOLK): p = at(tau * i / FOLK); bones['rim_%02d' % i] = (p, p + Z * .5, 'root')
    rig = armature('Pan_Rig', bones, root); b = B(); n = 96

    # the wall in one sweep: foot in the ground, red-hot base, flared outside, rolled lip, inside down to the floor
    PROF = [(-1.62, -1.6, 'irondk'), (-1.50, -.02, 'hot'), (-1.30, .16, 'hot'), (-1.02, .46, 'iron'), (-.62, .92, 'iron'), (-.34, 1.17, 'iron'), (-.20, 1.27, 'ironlt'), (-.04, 1.30, 'ironlt'), (.08, 1.37, 'ironlt'), (.10, 1.47, 'ironlt'),
            (.0, 1.55, 'ironlt'), (-.16, 1.56, 'ironlt'), (-.32, 1.49, 'iron'), (-.52, 1.26, 'seasoned'), (-.84, .84, 'seasoned'), (-1.16, .50, 'seasoned'), (-1.44, .31, 'seasoned'), (-1.78, TOP, 'seasoned'), (-1.95, TOP - .02, 'seasoned')]
    G = []; v0, f0 = len(b.v), len(b.f)
    for dr, z, _ in PROF:
        row = []
        for j in range(n):
            a = tau * j / n; up = smoothstep(.5, 1.5, z)
            # two pouring lips, left and right of the handle
            s = max(exp(-(((a - q + pi) % tau - pi) / .085) ** 2) for q in (pi / 2, 3 * pi / 2)); r = R0 + dr + .62 * s * up
            row.append(b.vt((r * sin(a), -r * cos(a), z - .20 * s * up), rim_weights(a)))
        G.append(row)
    for i in range(len(PROF) - 1):
        for j in range(n):
            k = (j + 1) % n; sw = PROF[i + 1][2]
            if sw == 'hot': b.mat = 'glow'; lo, hi = ((0, .02), (.02, .30))[i] if i < 2 else (.3, 1)
            uv = [(j / n, lo), ((j + 1) / n, lo), ((j + 1) / n, hi), (j / n, hi)] if sw == 'hot' else None
            if i == 2: uv = None
            b.fc([G[i][j], G[i][k], G[i + 1][k], G[i + 1][j]], sw, uv); b.mat = 'paint'
    # glow fades into the iron just above the base
    b.close(v0, f0)

    # floor: seasoned iron with turning marks, then the butter
    b.bone = 'floor'; v0, f0 = len(b.v), len(b.f); rows = [(8.75, TOP - .03), (7.9, TOP), (7.82, TOP + .025), (7.70, TOP + .025), (7.62, TOP), (4, TOP), (0, TOP)]
    b.loft([((0, 0, z), X * r, Y * r) for r, z in rows], ['seasoned', 'seasoned', 'ironlt', 'seasoned', 'seasoned', 'seasoned'], 72, cap=False, fix=False); b.close(v0, f0, Z)
    edge = lambda a: 6.9 + .28 * sin(3 * a + .6) + .20 * sin(5 * a + 2) + .13 * sin(9 * a + 1) + .10 * sin(14 * a)
    v0, f0 = len(b.v), len(b.f); G = []; m = 84
    RW = [(1.0, .0), (1.012, .05), (.995, .095), (.965, .11), (.90, .085), (.72, .08), (.5, .085), (.25, .08)]
    for k, z in RW: G.append([b.vt((edge(tau * j / m) * k * sin(tau * j / m), -edge(tau * j / m) * k * cos(tau * j / m), TOP + z)) for j in range(m)])
    mid = b.vt((0, 0, TOP + .08)); uv = lambda i: (.5 + b.v[i].x / 15.4, .5 + b.v[i].y / 15.4)
    for i in range(len(RW) - 1):
        for j in range(m): q = [G[i][j], G[i][(j + 1) % m], G[i + 1][(j + 1) % m], G[i + 1][j]]; b.fc(q, 'pool', [uv(k) for k in q])
    for j in range(m): q = [G[-1][j], G[-1][(j + 1) % m], mid]; b.fc(q, 'pool', [uv(k) for k in q])
    b.close(v0, f0, Z)
    q = random.Random(4)
    for i in range(22):         # splashes that got away
        a = q.uniform(0, tau); r = edge(a) + q.uniform(.18, .62); s = q.uniform(.06, .17); b.ball((r * sin(a), -r * cos(a), TOP + .01), (s * 1.2, s, .05), 'butter', 8, 4)

    # the handle, straight out over the place where the loop was closed
    b.bone = 'handle'; tilt_ = radians(5)
    # own space of the handle: +Y away from the pan, +Z up
    H = Matrix.Translation((0, -R0, 1.0)) @ frame(-X, V((0, -cos(tilt_), sin(tilt_))), V((0, sin(tilt_), cos(tilt_))))
    with b.on(H):
        path = [(0, -.75, -.10), (0, -.2, -.02), (0, .5, 0), (0, 1.3, 0), (0, 2.4, 0), (0, 5.8, 0), (0, 6.7, 0), (0, 7.15, 0)]; wide = [(1.25, .46), (1.05, .40), (.72, .31), (.60, .27), (.80, .28), (.88, .28), (.80, .27), (.60, .25)]
        b.tube(path, wide, 'iron', 20, up=Z, sm=3, k=.62)
        # the ring at the end, for hanging it up
        N = 32; b.tube([(.86 * sin(tau * i / N), 8.0 + 1.0 * cos(tau * i / N), 0) for i in range(N)], (.30, .27), 'iron', 10, up=Z, closed=True, k=.8)
        # a raised frame around the lettering
        o = [(-.52, 1.70), (.52, 1.70), (.62, 6.72), (-.62, 6.72)]; b.tube([V((x, y, .265)) for x, y in catmull([V((*p, 0)).to_2d() for p in o], 1, True)], (.05, .045), 'ironlt', 6, up=Z, closed=True)
        for s in (-1, 1): b.lathe([(.17, -.02), (.17, .07), (.12, .13), (0, .15)], 'ironlt', 12, T((s * .40, .05, .33)))
        lettering(b, 'TOO HOT TO HANDLE', .60, .12, 'cream', T((0, 4.21, .305), (0, 0, 90)))
    b.make('Pan_Mesh', None, rig=rig, sharp=38)

    def size(f):
        r = R_MIN + (R_MAX - R_MIN) * (f - 1) / (SIZES - 1); k = wall_scale(r); D = {'root': I4}
        fl = (r - (R0 - FLAT) * k) / FLAT; D['floor'] = Matrix.Diagonal((fl, fl, 1, 1))
        for i in range(FOLK): p = at(tau * i / FOLK); D['rim_%02d' % i] = about(p, k=k, off=p * (r / R0 - 1))
        h = V((0, -R0, 0)); hk = handle_scale(r); D['handle'] = Matrix.Translation((0, -r, 1.0 * k)) @ Matrix.Scale(hk, 4) @ Matrix.Translation((0, R0, -1.0))
        return D
    absclip(rig, 'Pan_Size', SIZES, size)
    return root


# ------------------------------------------------------------------ the butter
def butter_man():
    """A pat of butter who only came for a tan. He lies on his own wrapper, and he is browning from below"""
    root = empty('Butter'); lean = 38
    bones = {'root': ((0, 0, 0), (0, 0, .3), None), 'squash': ((0, 0, 0), (0, 0, .4), 'root'), 'squash_shades': ((0, 0, 0), (0, 0, .5), 'root'), 'towel': ((0, 0, .02), (0, 0, .3), 'squash'), 'puddle': ((0, 0, 0), (0, 0, .25), 'root'), 'body': ((0, .05, .15), (0, .5, 1.0), 'squash'), 'shades': ((0, -.35, 1.60), (0, -.7, 1.6), 'squash_shades'), 'mouth': ((0, -.5, 1.1), (0, -.8, 1.1), 'body'),
             'arm.L': ((.86, .30, 1.25), (1.35, .45, 1.7), 'body'), 'arm.R': ((-.86, .30, 1.25), (-1.35, .45, 1.7), 'body'), 'leg.L': ((.42, -.55, .42), (.46, -1.5, .5), 'squash'), 'leg.R': ((-.42, -.55, .42), (-.2, -1.5, .7), 'squash'), 'foot.R': ((.10, -1.42, .92), (.12, -1.62, 1.2), 'leg.R')}
    rig = armature('Butter_Rig', bones, root); b = B()

    # the wrapper: gold foil below, printed side up, corners curling
    b.bone = 'towel'; nx, ny = 16, 12; v0, f0 = len(b.v), len(b.f); G = []; q = random.Random(3)
    def cloth(u, v):
        x, y = (u - .5) * 3.5, -1.85 + v * 3.7; c = abs(2 * u - 1) ** 3 * abs(2 * v - 1) ** 3; back = max(0, y - .55)
        return V((x + .07 * sin(9 * v), y - .32 * back ** 1.5 + .05 * sin(8 * u), .05 + .55 * c + .035 * sin(13 * u + 5 * v) + .74 * back ** 1.25))
    for lay in (0, 1): G.append([[b.vt(cloth(i / nx, j / ny) - Z * .03 * lay) for i in range(nx + 1)] for j in range(ny + 1)])
    for lay in (0, 1):
        for j in range(ny):
            for i in range(nx):
                g = G[lay]; f = [g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]]; uv = [(i / nx, j / ny), ((i + 1) / nx, j / ny), ((i + 1) / nx, (j + 1) / ny), (i / nx, (j + 1) / ny)]
                b.fc(f if not lay else f[::-1], 'towel' if not lay else 'foil', uv if not lay else uv[::-1])
    ring = [(0, i) for i in range(nx)] + [(j, nx) for j in range(ny)] + [(ny, i) for i in range(nx, 0, -1)] + [(j, 0) for j in range(ny, 0, -1)]
    b.tube([b.v[G[0][j][i]].copy() - Z * .012 for j, i in ring], .035, 'gold', 6, up=Z, closed=True)

    # melted butter around him
    b.bone = 'puddle'; rim = lambda a: 1.95 + .26 * sin(3 * a + 1) + .17 * sin(5 * a) + .09 * sin(8 * a + 2); m = 48; G = []; v0, f0 = len(b.v), len(b.f)
    for k, z in ((1., 0), (1.02, .05), (.985, .115), (.93, .14), (.80, .10), (.55, .06)): G.append([b.vt((rim(tau * j / m) * k * sin(tau * j / m), -rim(tau * j / m) * k * cos(tau * j / m) - .1, z)) for j in range(m)])
    for i in range(5):
        for j in range(m): b.fc([G[i][j], G[i][(j + 1) % m], G[i + 1][(j + 1) % m], G[i + 1][j]], 'butterlt')
    b.close(v0, f0, Z)
    for i in range(7): a = tau * i / 7 + .3; r = rim(a) + .22; b.ball((r * sin(a), -r * cos(a) - .1, .01), (.10 + .05 * (i % 3), .09 + .04 * (i % 2), .06), 'butterlt', 9, 4)

    # body: a stick of butter, a little slumped, leaning back
    b.bone = 'body'; BM = T((0, .10, .12), (-lean, 0, 0)); tan = lambda u, v: (u, v)
    rows = [(0, .72, .44), (.05, .90, .58), (.18, .97, .63), (.45, .93, .56), (.9, .86, .50), (1.4, .84, .49), (1.72, .84, .49), (1.86, .80, .45), (1.92, .70, .36)]
    with b.on(BM):
        b.loft([((.03 * sin(z * 3), 0, z), X * x, Y * y) for z, x, y in rows], 'body', 40, k=.42, uv=tan)
        # what runs down his front and sides
        for x, y, z0, z1, r in ((-.72, -.47, 1.70, 1.02, .13), (-.44, -.50, 1.72, 1.40, .10), (.70, -.47, 1.72, 1.18, .12), (.86, .1, 1.6, .7, .13), (-.86, .15, 1.6, .9, .12)):
            b.tube([(x, y * .92, z0 + .10), (x, y, z0 - .05), (x * 1.01, y * 1.03, (z0 + z1) / 2), (x * 1.01, y * 1.06, z1)], [(r * .8, r * .4), (r * .95, r * .55), (r * .7, r * .5), (r * 1.05, r * .8)], 'butterlt', 10, up=Y, sm=3, ends=True)
        fy = -.505
        for s in (-1, 1): b.ball((s * .52, fy - .005, 1.12), (.14, .045, .10), 'blush', 12, 5)
        # mouth: a satisfied smile, a little open
        b.bone = 'mouth'; b.lathe([(0, .0), (.9, .0), (1, .3), (0, .5)], 'mouth', 20, T((0, fy + .005, 1.02), (90, 0, 0), (.24, .13, .05)))
        b.ring((0, 0, 0), (.24, .13), .026, 'maroon', 22, 6, M=FRONT((0, fy - .022, 1.02))); b.box((.34, .05, .07), 'tooth', .02, T((0, fy - .03, 1.095))); b.ball((0, fy - .02, .955), (.13, .035, .055), 'tongue', 12, 5)
        for s in (-1, 1): b.tube([(s * .235, fy - .02, 1.05), (s * .31, fy - .02, 1.11), (s * .35, fy - .01, 1.17)], [.024, .028, .012], 'maroon', 6, sm=2, ends=True)
        # sunglasses
        b.bone = 'shades'; SZ = 1.43
        for s in (-1, 1):
            o = [(-.33, .13), (-.20, .19), (.10, .20), (.33, .22), (.36, .10), (.27, -.12), (.08, -.21), (-.14, -.19), (-.29, -.06)]; o = [(p.x * s, p.y) for p in catmull([V((*p, 0)) for p in o], 3, True)]
            M = FRONT((s * .385, fy - .075, SZ)) @ T(r=(0, 0, s * 3)); b.prism([(x * 1.16, y * 1.20) for x, y in o], .09, 'coral', 'coral', .03, M); b.prism([(x * .93, y * .93) for x, y in o], .12, 'ink', 'ink', .03, M)
            b.prism([(-.20, .03), (-.08, .15), (.0, .15), (-.15, -.01)], .012, 'glint', 'glint', .002, M @ T((0, 0, .064))); b.prism([(.04, .15), (.08, .15), (-.09, -.03), (-.12, -.01)], .012, 'glint', 'glint', .002, M @ T((0, 0, .064)))
            b.tube([(s * .74, fy - .07, SZ + .15), (s * .90, fy + .05, SZ + .15), (s * .93, .10, SZ + .12)], [.045, .05, .04], 'coral', 8, sm=2, ends=True)
        b.tube([(-.10, fy - .09, SZ + .09), (0, fy - .11, SZ + .13), (.10, fy - .09, SZ + .09)], .042, 'coral', 8, sm=2)
        # brows above the frames
        for s in (-1, 1): b.tube([(s * .18, fy - .02, 1.76), (s * .38, fy - .03, 1.83), (s * .60, fy - .02, 1.79)], [(.03, .03), (.045, .045), (.02, .02)], 'brown', 8, sm=2, ends=True)
        # arms, folded behind his head
        for s, n in ((1, 'arm.L'), (-1, 'arm.R')):
            b.bone = n; b.tube([(s * .78, .02, 1.02), (s * 1.12, .06, 1.24), (s * 1.36, .10, 1.58), (s * 1.16, .22, 1.90), (s * .80, .30, 1.96), (s * .55, .30, 1.92)], [.19, .18, .165, .155, .15, .17], 'butter', 12, sm=3, ends=True)
    # legs: one stretched out, the other crossed over it, and flip-flops
    def flop(M):
        o = [(p.x, p.y) for p in catmull([V(p) for p in ((-.17, -.30, 0), (-.20, .02, 0), (-.22, .30, 0), (-.08, .46, 0), (.12, .44, 0), (.22, .26, 0), (.17, 0, 0), (.16, -.30, 0), (0, -.38, 0))], 2, True)]
        b.prism(o, .10, 'teal', 'coral', .025, M)
        for s in (-1, 1): b.tube([(0, .28, .06), (s * .11, .16, .20), (s * .19, -.02, .07)], .034, 'coral', 7, sm=3, M=None) if 0 else None
        with b.on(M):
            for s in (-1, 1): b.tube([(0, .28, .06), (s * .12, .16, .21), (s * .19, -.02, .07)], .036, 'coral', 7, sm=3)
    b.bone = 'leg.L'; b.tube([(.42, -.42, .40), (.46, -.85, .50), (.44, -1.30, .34), (.42, -1.62, .28)], [.24, .21, .18, .165], 'butter', 12, sm=3, ends=True)
    b.ball((.42, -1.74, .40), (.17, .13, .25), 'butter', 12, 7); flop(T((.42, -1.90, .42), (96, 0, 0)))
    b.bone = 'leg.R'; b.tube([(-.42, -.42, .42), (-.36, -.82, .92), (-.08, -1.12, .90), (.20, -1.40, .80)], [.24, .21, .18, .165], 'butter', 12, sm=3, ends=True)
    b.bone = 'foot.R'; b.ball((.27, -1.52, .92), (.17, .13, .25), 'butter', 12, 7); flop(T((.28, -1.68, .97), (100, 0, -14)))
    b.make('Butter_Mesh', None, rig=rig, sharp=50)

    def rest_(f, N=48):
        a = tau * (f - 1) / N; br = .5 - .5 * cos(2 * a); D = {'root': I4}     # squash carries the uneven scale, because a turned bone can't hold that itself
        D['towel'] = about((0, 0, 0), E3(1.2 * sin(a), 0, 2 * sin(a))); D['puddle'] = about((0, 0, 0), k=1 + .045 * sin(2 * a + 1))
        D['body'] = Matrix.Translation((0, .10, .12)) @ E3(0, 1.5 * sin(a), 2 * sin(a)).to_4x4() @ Matrix.Diagonal((1 + .035 * br, 1 + .06 * br, 1 - .035 * br, 1)) @ Matrix.Translation((0, -.10, -.12))
        nod = .5 - .5 * cos(a); D['shades'] = D['body'] @ about((0, .5, 1.2), None, V((0, -.012, -.055)) * nod); D['mouth'] = D['body'] @ about(BM @ V((0, -.5, 1.02)), E3(0, 5 * sin(a), 0), k=1 + .07 * br)
        for s, n in ((1, 'arm.L'), (-1, 'arm.R')): D[n] = D['body'] @ about(BM @ V((s * .8, .02, 1.05)), E3(0, s * 3.5 * sin(2 * a + .5), 0))
        D['leg.L'] = about((.42, -.45, .4), E3(1.5 * sin(2 * a), 0, 2 * sin(a))); D['leg.R'] = about((-.42, -.45, .42), E3(2.5 * sin(2 * a), 0, 2.5 * sin(a))); D['foot.R'] = D['leg.R'] @ about((.22, -1.42, .82), E3(15 * sin(4 * a), 0, 7 * sin(2 * a)))
        return D
    absclip(rig, 'Butter_Rest', 49, rest_)

    def drop(f):
        # falls in from above, lands flat on his back pockets, wobbles, and puts his arms behind his head
        t = f - 1; z = ease([(0, 7.5), (0, 7.5)], t) if 0 else (7.5 * (1 - (t / 8) ** 2) if t < 8 else ease([(8, 0), (11, .75), (14, 0), (24, 0)], t)); sq = ease([(0, -.14), (7.5, -.20), (9, .42), (11.5, -.14), (14.5, .20), (17, -.07), (20, .03), (24, 0)], t)
        D = rest_(1 + 0 * t); S_ = Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((1 + .75 * sq, 1 + .75 * sq, 1 - sq, 1)); up = smoothstep(9, 1, t) if 0 else 1 - smoothstep(9, 20, t)
        for n in list(D): D[n] = S_ @ D[n]
        D['puddle'] = about((0, 0, 0), k=max(.03, ease([(0, .03), (8, .03), (10, 1.35), (14, .95), (18, 1.05), (24, 1)], t)))
        D['shades'] = D['body'] @ Matrix.Translation(Z * ease([(0, .25), (8, .10), (9.5, -.18), (12, .42), (15, -.06), (18, .02), (24, 0)], t))
        for s, n in ((1, 'arm.L'), (-1, 'arm.R')): D[n] = D['body'] @ about(BM @ V((s * .8, .02, 1.05)), E3(0, s * (70 * up + 10 * sin(t * 1.3) * up), 0))
        D['leg.R'] = S_ @ about((-.42, -.45, .42), E3(-26 * up + 8 * up * sin(t * 1.4), 0, -14 * up)); D['foot.R'] = D['leg.R']; D['leg.L'] = S_ @ about((.42, -.45, .4), E3(-34 * up - 8 * up * sin(t * 1.4), 0, 0)); D['root'] = I4; D['squash'] = D['squash_shades'] = S_
        if t >= 24: return rest_(1)
        return D
    absclip(rig, 'Butter_Drop', 25, drop)

    def melt(f):
        # he goes flat with a smile. The sunglasses are the last thing to go
        t = f - 1; k = ease([(0, 1), (6, 1.06), (26, .06), (36, .03)], t); w = ease([(0, 1), (6, .98), (26, 1.35), (36, 1.40)], t); g = ease([(0, 1), (28, 1), (36, .03)], t); D = rest_(1 + t); S_ = Matrix.Diagonal((w * g, w * g, k, 1))
        for n in list(D): D[n] = S_ @ D[n]
        D['puddle'] = about((0, 0, 0), k=ease([(0, 1), (26, 1.45), (30, 1.40), (36, .03)], t))
        fall = smoothstep(4, 24, t); D['shades'] = Matrix.Translation(V((0, -.25, -1.05)) * fall) @ about((0, .5, 1.3), E3(-38 * fall + 5 * sin(t * .8) * fall, 7 * sin(t * .6) * fall, 0), k=max(.03, ease([(0, 1), (31, 1), (36, .03)], t))) @ (rest_(1)['shades']); D['root'] = D['squash_shades'] = I4; D['squash'] = S_
        D['towel'] = about((0, 0, 0), k=max(.03, ease([(0, 1), (27, 1), (36, .03)], t))); return D
    absclip(rig, 'Butter_Melt', 37, melt)
    return root


# ------------------------------------------------------------------ bubbles, one patch of about 2 m, as many as the pan has room for
def sizzle():
    root = empty('Sizzle'); q = random.Random(8); S = [(0, 0, .40, 0), (.78, .30, .30, .45), (-.62, .55, .34, .72), (-.70, -.50, .26, .20), (.42, -.72, .33, .88), (.10, .85, .20, .60), (.95, -.30, .18, .10)]
    bones = {'root': ((0, 0, 0), (0, 0, .3), None)}
    for i, (x, y, r, _) in enumerate(S):
        bones['dome_%d' % i] = ((x, y, 0), (x, y, .3), 'root'); bones['spit_%d' % i] = ((x, y, .05), (x, y, .35), 'root')
    rig = armature('Sizzle_Rig', bones, root); b = B()
    for i, (x, y, r, _) in enumerate(S):
        b.bone = 'dome_%d' % i; b.ball((x, y, 0), (r, r, r * .92), 'butterlt', 12, 4, z0=.5); b.ring((x, y, .012), r * 1.10, (r * .16, r * .12), 'foam', 12, 3)
        b.ball((x - r * .38, y - r * .42, r * .60), (r * .17, r * .10, r * .15), 'glint', 6, 3, rot=(35, -25, 0))
        b.bone = 'spit_%d' % i
        for k in range(3): a = tau * k / 3 + i; s = r * .17 * (1 + .4 * (k % 2)); b.ball((x + r * .8 * sin(a), y - r * .8 * cos(a), .06), (s, s, s * 1.3), 'butterlt', 5, 3)
    b.make('Sizzle_Mesh', None, rig=rig, sharp=50)

    def loop(f):
        D = {'root': I4}
        for i, (x, y, r, ph) in enumerate(S):
            u = ((f - 1) / 24 + ph) % 1; k = ease([(0, .04), (.10, .30), (.62, 1.0), (.70, 1.14), (.74, .04), (1, .04)], u); flat = ease([(0, .5), (.62, 1), (.70, 1.18), (1, 1)], u)
            D['dome_%d' % i] = Matrix.Translation((x, y, 0)) @ Matrix.Diagonal((k, k, k * flat, 1)) @ Matrix.Translation((-x, -y, 0))
            v = max(0, (u - .70) / .30); z = 5.2 * r * v * (1 - v) * 1.9 if u > .70 else 0; s = .03 if u <= .70 else max(.03, 1 - v ** 3); out = 1 + 1.3 * v
            D['spit_%d' % i] = Matrix.Translation((x, y, z)) @ Matrix.Diagonal((out * s, out * s, s, 1)) @ Matrix.Translation((-x, -y, 0))
        return D
    absclip(rig, 'Sizzle_Loop', 25, loop)
    return root


INSPECT = {'Pan': (0, 0, 0), 'Butter': (22, 0, 0), 'Sizzle': (27, 0, 0)}
LODS = {'Pan_Mesh': (.40, .16), 'Butter_Mesh': (.35, .12), 'Sizzle_Mesh': (.40, .20)}
LOOPS = ('Butter_Rest', 'Sizzle_Loop')


def build():
    collection('Frying pan'); return [frying_pan(), butter_man(), sizzle()]


PIECES = {'Pan': [], 'Butter': [], 'Sizzle': []}


def extra_check(ends, need):
    """The radius at the lip has to be exactly the one Pan_Size promises, and the wall may only grow a little"""
    s = bpy.context.scene; o = bpy.data.objects['Pan_Mesh']; play('Pan_Size')
    for f in range(1, SIZES + 1):
        s.frame_set(f); bpy.context.view_layer.update(); r = R_MIN + (f - 1) * .5; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = [v.co.copy() for v in e.to_mesh().vertices]
        wall = [p for p in a if .1 < abs(abs(degrees(atan2(p.x, p.y))) - 90) and p.y > 0 and abs(degrees(atan2(p.x, p.y))) < 60 and p.z > .8]; lip = max(p.to_2d().length for p in wall); high = max(p.z for p in wall)
        need(abs(lip - r) < .16, 'lip at %.2f m instead of %.1f' % (lip, r)); need(abs(high - 1.56 * wall_scale(r)) < .02, 'wall is %.2f m high at %.1f' % (high, r))
        if f in (1, 13, 25): print('OUT pan of %.1f m: lip at %.2f m, wall %.2f m high' % (r, lip, high))
