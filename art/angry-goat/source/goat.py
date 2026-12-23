"""The angry goat. He was in the middle of eating Grandpa's beach towel when somebody threw him.

Ground is z = 0, he looks along -Y, the origin is between his feet. 30 bones, seven clips.
"""

# ------------------------------------------------------------------ measures
BODY, BODY_R = V((0, .20, 1.13)), V((.615, .80, .635))              # the round belly
CHEST, NECK = V((0, -.22, 1.16)), V((0, -.52, 1.52))              # where he bends
HEAD = V((0, -.88, 1.86))                                         # the middle of his skull
SIDE = {-1: 'R', 1: 'L'}
LEGS = {}                                                         # name: hip or shoulder, knee or hock, ankle
for s, q in SIDE.items():
    LEGS['front_' + q] = (V((s * .29, -.36, .92)), V((s * .31, -.42, .54)), V((s * .31, -.36, .17)))
    LEGS['hind_' + q] = (V((s * .31, .66, .92)), V((s * .33, .76, .54)), V((s * .33, .68, .17)))
KNEE_WAY = {'front': V((0, -1, 0)), 'hind': V((0, 1, 0))}         # front knees bend forward, hocks backward
JAW = HEAD + V((0, -.10, -.26))
EYES = {s: HEAD + V((s * .185, -.335, .115)) for s in (-1, 1)}
EYE_R = .165
BROW = {s: HEAD + V((s * .20, -.47, .27)) for s in (-1, 1)}
EAR = {s: HEAD + V((s * .36, .02, .06)) for s in (-1, 1)}
BEARD = HEAD + V((0, -.50, -.50))
JOINT, PARENT = {}, {}                                            # filled when the skeleton is made
TAIL = V((0, .93, 1.52))
SPIT = V((0, -1.62, 1.50))                                        # where the thread leaves his mouth
TOWEL = [V(p) for p in ((.05, -1.40, 1.475), (.31, -1.42, 1.48), (.62, -1.24, 1.50), (.90, -.82, 1.52), (1.05, -.24, 1.54), (1.11, .42, 1.58), (1.10, 1.08, 1.64), (1.04, 1.74, 1.68))]
TOWEL_W = (.05, .10, .19, .27, .305, .315, .32, .32)              # half as wide as the towel is there
FLAP = (2.0, 4.1, 5.6)                                            # where the towel's bones sit, counted along its points
LID_REST, LID_SHUT, LID_OPEN = -20, 74, -38                       # degrees


LEVEL = 0                                                         # 0 is the full goat, 1 and 2 the lighter ones, which are built with fewer points from the start


def few(n, least=4):
    return n if not LEVEL else max(least, round(n * (1, .62, .42)[LEVEL]))


class Goat(B):
    """The mesh builder, with fewer sides on the lighter goats."""
    def tube(b, path, r, sw, n=8, up=None, sm=0, **k): return B.tube(b, path, r, sw, few(n), up, min(sm, 1) if LEVEL else sm, **k)
    def ball(b, c, r, sw, n=12, l=7, **k): return B.ball(b, c, r, sw, few(n), few(l, 3), **k)


def chest_body(y):
    return blend(y, [('chest', -.30), ('body', .22)])


# ------------------------------------------------------------------ fur
def fringe(b, place, n, size, seed, ws, cols=4, rows=3, thick=.05, span=(0, tau), region='fleece', sweep=0.):
    """A layer of locks. place(a, v, out) is a point at the angle a, v from the root (0) to the tip (1), lifted by out.

    size is (shortest lock, longest lock) as a part of v. The layer turns in again under its tips, so nobody sees its inside.
    """
    q = random.Random(seed); cuts = [0]
    if LEVEL: cols, rows, n = 2, min(rows, 3 - LEVEL), n if LEVEL == 1 else max(4, round(n * .75))
    inner = LEVEL < 2                 # from far away nobody sees the turned-in edge
    for i in range(n): cuts.append(cuts[-1] + q.uniform(.75, 1.25))
    cuts = [span[0] + (span[1] - span[0]) * c / cuts[-1] for c in cuts]; closed = abs(span[1] - span[0] - tau) < 1e-4
    line_ = []
    for i in range(n):
        long_ = q.uniform(*size)
        for k in range(cols):
            t = k / cols * 2 - 1; line_.append((cuts[i] + (cuts[i + 1] - cuts[i]) * k / cols, long_ * (1 - .42 * abs(t) ** 1.2), 1 - abs(t) ** 2.2, i + k / cols))
    line_.append((cuts[-1],) + line_[0][1:3] + (n,))
    G, v0, f0 = [], len(b.v), len(b.f)
    for j in range(rows + 1 + inner):
        row = []
        for m, (a, long_, ridge, u) in enumerate(line_):
            if closed and m == len(line_) - 1: row.append(row[0]); continue
            if j <= rows: t = j / rows; v = long_ * t; out = thick * ridge * sin(pi * min(1, .15 + .80 * t)) ** .8 + .022 * t
            else: v, out = long_ * .62, -.05
            aa = a + sweep * (v ** 2) * (1 if j <= rows else .6); p = place(aa, v, out); row.append(b.vt(p, ws(p) if callable(ws) else ws))
        G.append(row)
    for j in range(rows + inner):
        for m in range(len(line_) - 1):
            c = [(j, m), (j, m + 1), (j + 1, m + 1), (j + 1, m)]; vv = lambda j_: 1 - min(j_, rows) / rows * .98 if j_ <= rows else .02
            seen = set(); ids = [(G[x][y], (line_[y][3] / n * max(1, round(n / 7)), vv(x))) for x, y in c]; ids = [z for z in ids if not (z[0] in seen or seen.add(z[0]))]
            if len(ids) < 3: continue
            k0 = min(z[1][0] for z in ids); base = floor(k0); b.fc([z[0] for z in ids], region, [(min(1, z[1][0] - base), z[1][1]) for z in ids])
    # outside is away from the axis of the layer
    mid = sum((b.v[i] for i in range(v0, len(b.v))), V((0, 0, 0))) / (len(b.v) - v0); s_ = 0
    for k in range(f0, len(b.f) - (len(line_) - 1) * inner):
        p = [b.v[i] for i in b.f[k]]; s_ += (p[1] - p[0]).cross(p[2] - p[0]).dot((p[0] + p[2]) / 2 - mid)
    if s_ < 0:
        for k in range(f0, len(b.f)): b.f[k].reverse(); b.uv[k][1] = b.uv[k][1][::-1]


def egg(c, r, top, long_, tilt=0., cap=104.):
    """A place() for fringe(): from the angle top (degrees from the pole) down over an egg. Below its waist the hair hangs straight down."""
    R3 = rot('X', tilt).to_3x3(); c = V(c)

    def place(a, v, out):
        e = top + long_ * v; f = radians(min(e, cap)); d = V((sin(f) * sin(a), -sin(f) * cos(a), cos(f)))
        p = V((r[0] * d.x, r[1] * d.y, r[2] * d.z)); nrm = V((d.x / r[0], d.y / r[1], d.z / r[2])).normalized()
        if e > cap: p.z -= radians(e - cap) * r[2] * 1.05
        return c + R3 @ (p + nrm * out)
    return place


def lock(b, pts, r, region='fleece', n=5, sm=1, up=None, ws=None):
    """One loose tuft that ends in a point. The combing follows it."""
    b.tube(pts, r, region, n, up=up, sm=sm, ends=True, ws=ws, uv=lambda u, v: (u * .3, 1 - v))


# ------------------------------------------------------------------ the goat
def torso(b):
    ws = lambda p: chest_body(p.y)
    n, m = few(14), few(8); rows = []
    for i in range(m + 1):
        t = pi * i / m; rows.append((BODY + V((0, -BODY_R.y * cos(t), 0)), X * BODY_R.x * sin(t) * (i % m > 0), Z * BODY_R.z * sin(t) * (i % m > 0)))
    v0 = len(b.v); b.loft(rows, 'fleece', n, False, uv=lambda u, v: (v, .1 + .8 * abs(2 * u - 1)))
    for i in range(v0, len(b.v)): b.w[i] = ws(b.v[i])
    # three layers of coat, each over the one below, and a parting along his back
    fringe(b, egg(BODY, BODY_R * 1.00, 58, 84), 15, (.84, 1.06), 5, ws, thick=.060, sweep=0)
    fringe(b, egg(BODY, BODY_R * 1.03, 24, 74), 13, (.82, 1.08), 6, ws, thick=.062)
    fringe(b, egg(BODY + Z * .01, BODY_R * 1.05, 0, 62), 10, (.80, 1.1), 9, ws, thick=.060)
    # neck and ruff
    b.tube([V((0, -.10, 1.30)), V((0, -.42, 1.46)), V((0, -.66, 1.70)), HEAD + V((0, .10, -.02))], [(.44, .44), (.40, .38), (.34, .32), (.30, .28)], 'fleece', 12, sm=1, up=Z, ws=['chest', {'chest': .85, 'head': .15}, {'chest': .4, 'head': .6}, 'head'])
    c = V((0, -.46, 1.50)); nw = lambda p: blend(p.z - .35 * (p.y + .5), [('chest', 1.36), ('head', 1.86)])
    fringe(b, egg(c - V((0, .00, .05)), (.47, .42, .44), 42, 108, 28), 11, (.84, 1.08), 11, nw, thick=.062)
    fringe(b, egg(c + V((0, -.05, .09)), (.44, .40, .42), 14, 94, 30), 10, (.88, 1.1), 12, nw, thick=.060)


def tail(b):
    b.bone = 'tail'
    for k, (x, l, w) in enumerate(((0, 1.0, .10), (-.075, .80, .075), (.075, .84, .075), (0, .62, .085))):
        y = (0, .02, .02, .07)[k]
        lock(b, [TAIL + V((x * .4, y - .08, -.10)), TAIL + V((x, y + .08, .04)), TAIL + V((x * 1.6, y + .15, .19 * l)), TAIL + V((x * 2.4, y + .10, .38 * l))], [(w, w * .9), (w * 1.25, w), (w * 1.0, w * .8), (.008, .008)], n=6)


SKULL = [((0, .33, -.02), .20, .20), ((0, .20, .02), .335, .32), ((0, .02, .04), .395, .375), ((0, -.15, .02), .390, .365), ((0, -.29, -.06), .325, .300), ((0, -.41, -.145), .272, .228), ((0, -.52, -.205), .272, .196), ((0, -.62, -.245), .262, .172), ((0, -.69, -.27), .205, .130)]


def head(b):
    b.bone = 'head'
    with b.on(Matrix.Translation(HEAD)):
        f0 = len(b.f)
        b.tube([p for p, _, _ in SKULL], [(w, h) for _, w, h in SKULL], 'face', 18, sm=1, up=Z, ends=True, uv=lambda u, v: (u, v))
        # nose pad with two nostrils and the groove under it
        b.ball((0, -.735, -.185), (.165, .075, .095), 'nose', 14, 6, rot=(-24, 0, 0))
        for s in (-1, 1):
            b.ball((s * .083, -.795, -.180), (.040, .022, .030), 'mouth', 8, 5, rot=(-24, 0, s * 26))
            if not LEVEL: b.tube([(s * .035, -.775, -.135), (s * .085, -.780, -.118), (s * .135, -.760, -.140), (s * .150, -.735, -.185)], [.012, .022, .022, .010], 'nose', 5, sm=1, ends=True)
        # the roof of his mouth. The jaw closes over it
        b.ball((0, -.40, -.345), (.215, .30, .06), 'mouth', 10, 4)
        # cheeks full of hair
        for s in (-1, 1):
            for k, (y, z, l, w) in enumerate(((.0, -.12, .30, .115), (-.16, -.22, .26, .10))):
                lock(b, [V((s * .30, y, z + .10)), V((s * .39, y + .04, z - .02)), V((s * .40, y + .10, z - .16)), V((s * .33, y + .20, z - .10 - l * .75))], [(w * .7, w * .5), (w, w * .6), (w * .8, w * .5), (.006, .006)], up=X * s)
        # forelock: it never lies flat
        for x, y, h, t, w in ((0, -.20, .15, -.34, .105), (-.10, -.14, .15, -.20, .090), (.10, -.15, .19, -.22, .095), (.02, -.03, .22, -.02, .10)):
            lock(b, [V((x * .8, y + .12, .34)), V((x, y, .42 + h * .45)), V((x * 1.4 + .03, y + t * .35, .40 + h)), V((x * 1.9 + .07, y + t * .8, .36 + h * .75))], [(w, w * .7), (w * 1.05, w * .75), (w * .7, w * .5), (.006, .006)], n=6)
    for s in (-1, 1):
        q = SIDE[s]; c = EYES[s]
        b.bone = 'eye_' + q; eyeball(b, c, EYE_R, (s * .20, -1, .0), n=few(16, 6))
        b.bone = 'head'               # the rim his eye sits in
        b.tube([c + V((s * x_ - 0, y_, z_)) for x_, y_, z_ in ((-.150, -.035, .02), (-.115, -.110, -.095), (-.01, -.130, -.150), (.105, -.085, -.115), (.165, .015, -.02))], [(.014, .016), (.026, .030), (.031, .034), (.026, .030), (.012, .014)], 'lash', 6, sm=1, ends=True, up=Z)
        b.bone = 'lids'
        with b.on(Matrix.Translation(c) @ rot('X', LID_REST)):
            r = EYE_R * 1.10; k = few(5, 2)
            b.loft([((0, 0, r * sin(pi / 2 * i / k)), X * r * cos(pi / 2 * i / k) * (i < k), Y * r * cos(pi / 2 * i / k) * (i < k)) for i in range(k + 1)], 'lid', few(16, 6), False)
            b.tube([(r * 1.01 * sin(a), -r * 1.01 * cos(a), 0) for a in [radians(-88 + 25.14 * i) for i in range(8)]], [.006, .016, .021, .023, .023, .021, .016, .006], 'lash', 5, ends=True, up=Z)
        # eyebrows that say everything
        b.bone = 'brow_' + q; o = HEAD
        f = lambda x, y, z: o + V((s * x, y, z))
        lock(b, [f(.030, -.50, .205), f(.12, -.525, .265), f(.24, -.480, .305), f(.35, -.38, .315), f(.45, -.27, .37)], [(.050, .050), (.088, .078), (.090, .078), (.070, .060), (.006, .006)], 'brow', 7, 2)
        for p, d, w in (((.13, -.51, .31), (.05, -.02, .13), .058), ((.24, -.46, .34), (.12, .01, .14), .060), ((.055, -.515, .25), (-.015, -.04, .11), .045)):
            p, d = f(*p), V((s * d[0], d[1], d[2])); lock(b, [p - d * .3, p + d * .45, p + d], [(w, w * .8), (w * .9, w * .7), (.005, .005)], 'brow', 6)
        ear(b, s)
        horn(b, s)


def ear(b, s):
    """Hangs out sideways like a handlebar."""
    b.bone = 'ear_' + SIDE[s]; e = EAR[s]; along = [V((0, 0, 0)), V((s * .12, .02, .015)), V((s * .27, .05, -.02)), V((s * .40, .08, -.09)), V((s * .47, .10, -.15))]
    size = [(.055, .055), (.105, .045), (.125, .040), (.085, .030), (.010, .010)]
    b.tube([e + p for p in along], size, 'face', 9, sm=1, up=V((0, -.55, .8)), ends=True, uv=lambda u, v: (u, .1 + .4 * v))
    n = V((0, -.80, -.55)).normalized()
    b.tube([e + p + n * .026 for p in along[1:4]], [(.050, .020), (.080, .026), (.040, .016)], 'pink', 7, sm=1, up=V((0, -.55, .8)), ends=True)


def horn(b, s):
    """Thick, ringed and curled once round."""
    b.bone = 'head'; p = [(.15, -.10, .30), (.225, -.02, .54), (.33, .17, .690), (.455, .39, .66), (.555, .50, .47), (.610, .43, .27), (.655, .25, .19), (.710, .09, .27)]
    path = catmull([V((s * x, y, z)) for x, y, z in p], 3 - LEVEL); n = len(path); size = []
    for i in range(n):
        t = i / (n - 1); r = .150 * (1 - t) ** .62 + .012; size.append((r * (1.0 + .085 * ((i % 2 * 2 - 1) * (LEVEL == 0)) * (1 - t)), r * (1.12 + .085 * ((i % 2 * 2 - 1) * (LEVEL == 0)) * (1 - t))))
    b.tube([HEAD + q for q in path], size, 'horn', 9, up=Y, ends=True, uv=lambda u, v: (u, v))
    b.ball(HEAD + V((s * .148, -.09, .315)), (.185, .185, .085), 'fleece', 8, 4, uv=lambda u, v: (u, v))


def jaw(b):
    b.bone = 'jaw'
    with b.on(Matrix.Translation(HEAD)):
        b.tube([(0, -.10, -.27), (0, -.26, -.355), (0, -.42, -.415), (0, -.555, -.430)], [(.15, .080), (.200, .088), (.212, .080), (.165, .062)], 'skin', 14, sm=1, up=Z, ends=True)
        b.ball((0, -.40, -.375), (.180, .235, .045), 'gum', 10, 4)
        for x, h in ((-.105, .070), (-.035, .088), (.035, .080), (.105, .066)):       # goats only have teeth at the bottom, at the front
            if LEVEL < 2: b.box((.064, .048, h + .05), 'tooth', 0 if LEVEL else .014, T((x, -.600 + 1.6 * x * x * 1.6, -.392 + h / 2), (-12, 0, 0)), seg=1)


def beard(b):
    """The wind always comes from his left."""
    b.bone = 'beard'; c = BEARD
    for x, y, l, w, k in ((0, .02, 1.0, .110, 0), (.08, .06, .78, .085, .05), (-.09, .05, .86, .090, -.04), (.03, .14, .70, .090, .02), (-.03, -.04, .64, .070, -.05)):
        lock(b, [c + V((x * .8, y + .02, .06)), c + V((x - .02, y - .02, -.10 * l)), c + V((x - .12 * l, y + .01, -.27 * l)), c + V((x - .34 * l, y + .06, -.39 * l + k)), c + V((x - .56 * l, y + .09, -.36 * l + k))], [(w * .8, w * .7), (w * 1.1, w * .9), (w, w * .8), (w * .62, w * .5), (.006, .006)], n=6)


def legs(b):
    for name, (h, k, a) in LEGS.items():
        s = 1 if h.x > 0 else -1; hind = name[0] == 'h'; top, low, hoof = name + '_1', name + '_2', name + '_3'; trunk = 'body' if hind else 'chest'
        b.tube([h + Z * .06, h.lerp(k, .45), h.lerp(k, .85), k, k.lerp(a, .22), k.lerp(a, .75), a + Z * .01], [(.150, .22 if hind else .18), (.140, .19 if hind else .155), (.118, .125), (.105, .112), (.092, .096), (.080, .084), (.086, .092)], 'leg', 9,
               ws=[{trunk: .6, top: .4}, top, {top: .85, low: .15}, {top: .5, low: .5}, {top: .1, low: .9}, low, {low: .5, hoof: .5}], up=Y, uv=lambda u, v: (u, 1 - v))
        b.bone = low; w = V((0, -.075 if not hind else .070, .01)); b.ball(k + w, (.075, .050, .080), 'tandk', 8, 4)       # bare knees
        # bell-bottoms
        cuff = lambda c, d: (lambda t, v, out: c + V((sin(t) * (.085 + .085 * v + out), -cos(t) * (.090 + .085 * v + out), .10 - .20 * v)))
        fringe(b, cuff(a, 0), 6, (.8, 1.1), 20 + int(s) + 4 * hind, lambda p: {low: .5, hoof: .5}, cols=2, rows=2, thick=.030)
        b.bone = hoof                  # cloven, and polished
        for t in (-1, 1):
            c = a + V((t * .058, -.010, 0)); rows = [(-.17, .064, .105, -.030), (-.13, .064, .106, -.028), (-.04, .056, .086, -.008), (.03, .046, .070, .0)]
            b.loft([((c.x + t * .004, c.y + y, a.z + z), X * u, Y * v_) for z, u, v_, y in rows], ['hoofdk', 'hoof', 'hoof'], few(8), k=.86)


def towel_at(q):
    """Middle and half width of the towel, q counted along its points."""
    i = min(len(TOWEL) - 2, int(q)); u = q - i; g = lambda A, j: A[max(0, min(len(A) - 1, j))]; h = lambda A: .5 * ((2 * g(A, i)) + (g(A, i + 1) - g(A, i - 1)) * u + (2 * g(A, i - 1) - 5 * g(A, i) + 4 * g(A, i + 1) - g(A, i + 2)) * u * u + (3 * g(A, i) - g(A, i - 1) - 3 * g(A, i + 1) + g(A, i + 2)) * u ** 3)
    return h(TOWEL), TOWEL_W[i] + (g(TOWEL_W, i + 1) - TOWEL_W[i]) * u


def towel(b):
    """What is left of it. It is Grandpa's, and it says so."""
    n, m = ((18, 6), (11, 4), (7, 2))[LEVEL]; last = len(TOWEL) - 1
    def at(i, j, off):
        q = last * (i / n) ** 1.0; p, w = towel_at(q); a = towel_at(max(0, q - .05))[0]; c = towel_at(min(last, q + .05))[0]; d = (c - a).normalized(); out = d.cross(Z).normalized(); v = j / m * 2 - 1
        pleat = .050 * (1 - smoothstep(1.2, 4.6, q)) * cos(v * 3 * pi) * smoothstep(0, .8, q)
        wave = .055 * sin(q * 2.2 + .8) * smoothstep(2.5, 4, q) + .035 * v * sin(q * 1.7) * smoothstep(3, 5, q)
        return p + Z * (v * w + .03 * sin(q * 1.9) * smoothstep(2, 4, q)) + out * (pleat + wave + off)
    def W_(i):
        q = last * i / n
        for bones, q0, q1 in ((('head', 'towel_1'), .2, 1.5), (('towel_1', 'towel_2'), FLAP[1] - .9, FLAP[1] + .7), (('towel_2', 'towel_3'), FLAP[1] + .7, FLAP[2] + .8)):
            if q <= q1: t = smoothstep(q0, q1, q); return {bones[0]: 1 - t, bones[1]: t}
        return {'towel_3': 1}
    out = X
    for off, region in ((.014, 'towel'), (-.014, 'inside')):
        G = [[at(i, j, off) for i in range(n + 1)] for j in range(m + 1)]; W = [[W_(i) for i in range(n + 1)] for j in range(m + 1)]
        sheet(b, G, region, out if off > 0 else -out, W=W)
    # the crumpled bit between his teeth
    b.bone = 'head'; b.ball(TOWEL[0] + V((.06, .03, .0)), (.15, .10, .040), 'red', 9, 5)
    if LEVEL: return                  # no hem and no fringe
    for j in (0, m): b.tube([at(i, j, 0) for i in range(0, n + 1)], .020, 'cream', 3, ws=[W_(i) for i in range(0, n + 1)])
    b.bone = 'towel_3'; b.tube([at(n, j, 0) for j in range(m + 1)], .020, 'cream', 4)
    for j in range(m + 1):
        p = at(n, j, 0); b.tube([p, p + V((.0, .15, -.03 + .02 * (j % 2)))], [.016, .026], 'cream' if j % 2 else 'red', 4)


def thread(b):
    """What he spits out when he leaves."""
    b.bone = 'thread'; q = random.Random(8)
    b.tube([SPIT + V((.10 * sin(i * 1.9) * (1 + .03 * i), .07 * cos(i * 2.3), .055 * sin(i * 1.27))) for i in range(16)], .018, 'red', 3, sm=1, ends=True)
    b.tube([SPIT + V(p) for p in ((.06, .02, .03), (.17, .05, .05), (.24, .0, -.03), (.33, .03, .02))], .017, 'cream', 3, sm=1, ends=True)


def star_piece():
    """The yellow star for the moment he hits. One loose mesh without bones: the game places it, grows it and takes it away."""
    b = B(); b.mat = 'glow'; o = []
    for i in range(18): t = pi * i / 9; r = (.62, .30)[i % 2] * (1 + .10 * sin(2.6 * i)); o.append((r * sin(t), r * cos(t)))
    b.prism([(x * 1.22, y * 1.22) for x, y in o], .10, 'orange', 'orange', .0, FRONT((0, .02, 0))); b.prism(o, .20, 'glowgold', 'glowgold', .03, FRONT()); b.prism([(x * .52, y * .52) for x, y in o], .26, 'glowwhite', 'glowwhite', .03, FRONT()); b.mat = 'paint'
    root = empty('Goat_Star'); o = b.make('Goat_Star_Mesh', par=root, sharp=40); return root


PARTS = {}


def skin(name, rig):
    b = Goat()
    for part in PARTS[name]: part(b); b.bone = None
    return b.make(name, rig=rig, sharp=50)


def plain(o, level):
    """The mesh of a lighter goat, before it is thinned to its number of triangles."""
    global LEVEL
    if o.name not in PARTS: return o.data.copy()
    LEVEL = level; new = skin(o.name, o.find_armature()); LEVEL = 0
    me = new.data; print('OUT level', level, o.name, tris(new)); bpy.data.objects.remove(new); return me


def goat():
    root = empty('Goat')
    J = {'root': ((0, 0, 0), None), 'body': (BODY, 'root'), 'chest': (CHEST, 'body'), 'head': (NECK, 'chest'), 'jaw': (JAW, 'head'), 'lids': ((0, EYES[1].y, EYES[1].z), 'head'), 'beard': (BEARD, 'jaw'), 'tail': (TAIL, 'body'), 'thread': (SPIT, 'root')}
    for s, q in SIDE.items(): J['eye_' + q] = (EYES[s], 'head'); J['brow_' + q] = (BROW[s], 'head'); J['ear_' + q] = (EAR[s], 'head')
    for i in range(3): J['towel_%d' % (i + 1)] = (towel_at(FLAP[i])[0], 'towel_%d' % i if i else 'head')
    for n, p in LEGS.items():
        for i in range(3): J['%s_%d' % (n, i + 1)] = (p[i], '%s_%d' % (n, i) if i else 'body' if n[0] == 'h' else 'chest')
    JOINT.update({n: V(h) for n, (h, _) in J.items()}); PARENT.update({n: q for n, (_, q) in J.items() if q})
    rig = armature('Goat_Rig', bone_table(J), root)
    for name, parts in (('Goat_Mesh', (torso, tail, legs, head, jaw, beard)), ('Goat_Towel', (towel,)), ('Goat_Thread', (thread,))):
        PARTS[name] = parts; skin(name, rig)
    animate(rig)
    return root
