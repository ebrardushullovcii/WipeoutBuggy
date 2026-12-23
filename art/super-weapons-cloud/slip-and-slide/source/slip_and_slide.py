# Slip and slide: neither the vampire nor the snowman can stand the sun. One pumps sunscreen on the road, the other sneezes on it, and it freezes into a bob run.
# Pieces: JudgeDesk on the car, IceRun (a tile of 2 m) with its rounded end, and CoffinBob, a coffin on runners for three surfers.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
at = lambda c, M, o=(0, 0, 0): Matrix.Translation(V(c) + V(o)) @ M @ Matrix.Translation(-V(c))
ev = lambda k: Matrix.Scale(max(.002, k), 4)
RX, RY, RZ = (lambda d: rot('X', d)), (lambda d: rot('Y', d)), (lambda d: rot('Z', d))
def grid(b, G, sw, uv, out, ws=None, closed=False):
    # a sheet of points. uv(i, j) in the region sw, or None for a plain swatch
    # uv may take a third argument, the column of the face, where two regions meet
    uv_ = uv and (uv if uv.__code__.co_argcount == 3 else lambda i, j, c: uv(i, j)); v0, f0 = len(b.v), len(b.f); I = [[b.vt(p, ws(i, j) if ws else None) for j, p in enumerate(r)] for i, r in enumerate(G)]; n = len(G[0])
    for i in range(len(G) - 1):
        for j in range(n if closed else n - 1): k = (j + 1) % n; b.fc([I[i][j], I[i][k], I[i + 1][k], I[i + 1][j]], sw(i, j) if callable(sw) else sw, [uv_(i, j, j), uv_(i, j + 1, j), uv_(i + 1, j + 1, j), uv_(i + 1, j, j)] if uv else None)
    b.close(v0, f0, out)

# ------------------------------------------------------------------ the ice run. One tile: 2 m long, 10 m wide, both ends match
# half of the cross-section, from the middle outwards: x, height. The wall is a wave of cream that froze while it was breaking
FLOOR = [(0, .16), (1.3, .165), (2.4, .185), (3.2, .235), (3.70, .33)]
WAVE = [(3.70, .33), (4.12, .47), (4.36, .64), (4.42, .80), (4.30, .90), (4.10, .87), (3.98, .78), (3.93, .84), (3.99, .97), (4.18, 1.07), (4.48, 1.07), (4.78, .92), (4.95, .66), (5.02, .30), (5.02, -.70)]
TIP = {4: .5, 5: .8, 6: 1, 7: 1, 8: .8, 9: .4}
DOWN = (0, .13, .27, .41, .57, 1)      # how far down the outside each of the last points is
def crest(i, y):
    # the crest swells and leans once per tile, so two metres of run have one breaking wave on each side
    x, z = WAVE[i]; w = .5 + .5 * cos(pi * y + .5 * sin(pi * y)); k = TIP.get(i, 0); return x - .26 * k * w, z * (1 + (.13 * w - .06) * min(1, max(0, z - .33) * 2)) - .10 * k * w
def run_weight(x):
    k = smoothstep(3.3, 4.0, abs(x)); return {'floor': 1} if k <= 0 else {'wall_L' if x > 0 else 'wall_R': 1} if k >= 1 else {'floor': 1 - k, 'wall_L' if x > 0 else 'wall_R': k}
def tile(name, rig, art, ny=10, floor=FLOOR, wave=range(len(WAVE)), fine=True):
    b = B(); ys = [-1 + 2 * i / ny for i in range(ny + 1)]; fx = [(-x, z) for x, z in floor[::-1]] + list(floor[1:]); wave = list(wave)
    grid(b, [[(x, y, z) for x, z in fx] for y in ys], art, lambda i, j: (.5 + fx[j][0] / 10, i / ny), Z, lambda i, j: run_weight(fx[j][0]))
    for s in (-1, 1):
        G = [[(s * crest(k, y)[0], y, crest(k, y)[1]) for k in wave] for y in ys]
        grid(b, G, lambda i, j: 'wall' if wave[j] < 9 else 'outer', lambda i, j, c: (i / ny if s > 0 else 1 - i / ny, wave[j] / 9 if wave[c] < 9 else 1 - DOWN[wave[j] - 9]), V((s * .4, 0, 1)), lambda i, j: run_weight(s * (WAVE[wave[j]][0] if wave[j] < 2 else 9)))
        if fine:
            b.bone = 'wall_L' if s > 0 else 'wall_R'
            for y, l, r in ((-.62, .16, .035), (-.34, .30, .055), (.04, .40, .065), (.33, .24, .045), (.60, .14, .035)): x, z = crest(6, y); b.tube([(s * (x + .03), y, z + .06), (s * (x + .02), y, z - l * .45), (s * (x + .02), y, z - l)], [r, r * .7, .004], 'frostdk', 5)
            for x, y, z, r in ((4.62, -.70, 1.02, .15), (4.40, .55, 1.12, .11), (4.95, .35, .64, .16)): b.ball((s * x, y, z), (r, r * 1.1, r * .8), 'lotion', 7, 4)
    return b.make(name, rig=rig, sharp=60)
def ice_run():
    root = empty('IceRun'); rig = armature('IceRun_Rig', bone_table({'root': ((0, 0, 0), None), 'floor': ((0, 0, .1), 'root'), 'wall_L': ((3.6, 0, .25), 'root'), 'wall_R': ((-3.6, 0, .25), 'root')}), root)
    tile('IceRun_Mesh', rig, 'run'); tile('IceRun_Frozen', rig, 'run2')
    def bones(sx, sz, wx, wz, lean=0, z=0):
        D = {'root': I4, 'floor': Matrix.Translation((0, 0, z)) @ scl(sx, 1, sz)}
        for s, n in ((1, 'wall_L'), (-1, 'wall_R')): D[n] = Matrix.Translation((s * 3.6 * (sx - 1), 0, z + .25 * (sz - 1))) @ at((s * 3.6, 0, .25), RY(s * lean) @ scl(wx, 1, wz))
        return D
    def freeze(f):      # a flat splat of sunscreen, a sneeze on frame 9, and it stands
        t = f - 1; s = keys(t, [(0, .06), (5, 1.05), (8, 1)]); w = keys(t, [(0, .1), (8, .12), (13, 1.28), (16, .90), (19, 1.05), (21, 1)]); return bones(s, keys(t, [(0, .3), (6, .5), (10, 1.35), (14, 1)]), keys(t, [(0, .3), (8, 1.15), (13, .92), (21, 1)]), w, keys(t, [(0, 0), (13, -9), (17, 5), (21, 0)]))
    def melt(f):        # the walls sag first, then all of it sinks into the road
        t = f - 1; return bones(keys(t, [(0, 1), (12, 1.0), (30, .86)]), keys(t, [(0, 1), (14, .9), (30, .05)]), keys(t, [(0, 1), (16, 1.18), (30, .8)]), keys(t, [(0, 1), (5, .93), (18, .22), (30, .03)]), keys(t, [(0, 0), (12, 12), (22, 0)]), keys(t, [(0, 0), (16, 0), (30, -.12)]))
    clip(rig, 'IceRun_Freeze', 22, lambda f: move(rig, freeze(f)), 1); clip(rig, 'IceRun_Melt', 31, lambda f: move(rig, melt(f)), 1); rest(rig); return root
def run_end(name='IceRun_End_Mesh', rig=None, l=5, fine=True):
    # the lip where the run stops: everything rounds off and drips down. Joins a tile at its origin and points along -Y
    b = B(); P = [(-x, z) for x, z in FLOOR[::-1]] + FLOOR[1:]; Wv = list(range(len(WAVE))) if fine else [0, 2, 3, 6, 8, 10, 12, 14]; rows = []
    prof = [(-crest(k, 1)[0], crest(k, 1)[1]) for k in Wv[::-1]] + P[1:-1] + [crest(k, 1) for k in Wv]
    for i in range(l + 1):
        a = pi / 2 * i / l; rows.append([(x * (1 - .05 * (1 - cos(a)) * (abs(x) > 3.3)), -(1.0 + .28 * sin(x * 2.1 + 1) + .14 * sin(x * 5.3)) * sin(a), -.70 + (z + .70) * cos(a) ** .8 if i < l else -.70) for x, z in prof])
    grid(b, rows, 'wall', lambda i, j: ((abs(prof[j][0]) / 5.1) if j < len(prof) else 1, .30 + .6 * i / l), V((0, -1, .6)), lambda i, j: {'root': 1})
    if fine:
        b.bone = 'root'; q = random.Random(6)
        for i in range(17):
            x = -4.6 + 9.2 * i / 16 + q.uniform(-.12, .12); y = -(1.0 + .28 * sin(x * 2.1 + 1) + .14 * sin(x * 5.3)) * .93; L_ = q.uniform(.30, .62); r = q.uniform(.07, .12); b.tube([(x, y, -.02), (x, y - .04, -.02 - L_ * .5), (x, y - .04, -.02 - L_)], [r, r * .75, .008], 'frostdk' if i % 3 else 'lotion', 6)
    return b.make(name, rig=rig, sharp=60)
def ice_run_end():
    root = empty('IceRun_End'); rig = armature('IceRun_End_Rig', bone_table({'root': ((0, 0, 0), None)}), root); run_end(rig=rig); clip(rig, 'IceRun_End_Freeze', 22, lambda f: move(rig, {'root': scl(keys(f - 1, [(0, .06), (5, 1.05), (8, 1)]), keys(f - 1, [(0, .1), (9, .5), (14, 1.12), (21, 1)]), keys(f - 1, [(0, .1), (8, .2), (13, 1.2), (17, .95), (21, 1)]))}), 1)
    clip(rig, 'IceRun_End_Melt', 31, lambda f: move(rig, {'root': Matrix.Translation(Z * keys(f - 1, [(0, 0), (16, 0), (30, -.12)])) @ scl(keys(f - 1, [(0, 1), (30, .86)]), 1, keys(f - 1, [(0, 1), (8, .9), (30, .03)]))}), 1); rest(rig); return root

def by_hand(art):       # lighter tiles are built, not thinned, so the edges of two neighbours still meet
    def make(o, n):
        global COL
        COL = o.users_collection[0]; k = [0, 2, 3, 5, 7, 9, 11, 12, 14] if n == 1 else [0, 3, 5, 9, 12, 14]
        t_ = tile(o.name.replace('_Mesh', '') + '_LOD%d' % n, o.find_armature(), art, 4 if n == 1 else 1, FLOOR[::2] if n == 1 else [FLOOR[0], FLOOR[-1]], k, False); t_.hide_render = True; t_.hide_set(True); return t_
    return make
HAND = {'IceRun_Mesh': by_hand('run'), 'IceRun_Frozen': by_hand('run2')}

# ------------------------------------------------------------------ the coffin bobsleigh: 5.4 m of polished vampire bed, with the snowman's nose as its nose cone
OL = [(-.60, -2.50), (.60, -2.50), (1.08, -1.25), (.74, 2.50), (-.74, 2.50), (-1.08, -1.25)]      # seen from above, x and y
SEATS = ((0, -.58, .80), (0, .55, .90), (0, 1.68, 1.00)); EYES = {1: V((.375, -2.04, 1.68)), -1: V((-.375, -2.04, 1.68))}; NOSE = V((0, -2.50, 1.13)); CANS = ((-.50, 2.52, .62), (.02, 2.52, .56), (.52, 2.52, .62)); WINGS = {'L': V((.90, 1.25, 1.22)), 'R': V((-.90, 1.25, 1.22))}
BOB = {'root': ((0, 0, 0), None), 'body': ((0, 0, .42), 'root'), 'lids': ((0, -2.04, 1.68), 'body'), 'nose': (NOSE, 'body'), **{'wing_' + n: (p, 'body') for n, p in WINGS.items()}, **{'can_%d' % (i + 1): (p, 'body') for i, p in enumerate(CANS)},
       'spray': ((0, .2, .05), 'root'), 'pile': ((0, -1.9, 0), 'root'), 'card': ((1.55, -1.5, .1), 'root'), **{'seat_%d' % (i + 1): (p, 'root') for i, p in enumerate(SEATS)}}
def inset(pts, k):
    # an outline moved inwards by k metres, corners stay corners
    p = [V((x, y)) for x, y in pts]; o = []
    for i in range(len(p)): a, b_, c = p[i - 1], p[i], p[(i + 1) % len(p)]; e, f = (b_ - a).normalized(), (c - b_).normalized(); m = V((-e.y - f.y, e.x + f.x)).normalized(); o.append(b_ + m * k / max(.35, m.dot(V((-e.y, e.x)))))
    return o
def hull(b):
    # a box shaped like a coffin, open at the top. Levels: inset, height, paint
    LV = [(.30, .40, 'coffindk'), (.10, .44, 'coffindk'), (.02, .56, 'lid'), (-.06, 1.18, 'gold'), (-.13, 1.20, 'gold'), (-.13, 1.31, 'gold'), (-.05, 1.36, 'gold'), (.10, 1.34, 'gold'), (.13, 1.24, 'quilt'), (.22, .74, 'quilt')]
    R_ = [inset(OL, k) for k, _, _ in LV]; n = len(OL); v0, f0 = len(b.v), len(b.f); I = [[b.vt((p.x, p.y, LV[i][1])) for p in r] for i, r in enumerate(R_)]
    for i in range(len(LV) - 1):
        for j in range(n):
            k = (j + 1) % n; sw = LV[i][2]; L_ = (R_[i][k] - R_[i][j]).length / 3.9; q = [I[i][j], I[i][k], I[i + 1][k], I[i + 1][j]]
            b.fc(q, sw, [(0, .03), (L_, .03), (L_, .47), (0, .47)] if sw == 'lid' else [(0, 0), (min(1, L_ * 1.6), 0), (min(1, L_ * 1.6), .35), (0, .35)] if sw == 'quilt' else None)
    b.fc(I[0][::-1], 'coffindk'); b.fc(I[-1], 'quilt', [(.5 + p.x / 5, .5 + p.y / 5) for p in R_[-1]]); b.close(v0, f0)
def cowl(b, n=14, m=8):
    # the front part of the lid is still on, arched like the nose of a racing bob. Returns its height
    def wd(y): return interp([(-2.58, .56), (-2.50, .62), (-1.25, 1.12), (-1.10, 1.10)], y)
    def hg(y): return interp([(-2.58, .02), (-2.50, .16), (-2.25, .33), (-1.8, .45), (-1.35, .54), (-1.10, .56)], y)
    top = lambda x, y: 1.32 + hg(y) * (1 - min(1, abs(x) / wd(y)) ** 2.6); ys = [-2.58, -2.54, -2.46, -2.30, -2.05, -1.75, -1.42, -1.12]; ss = [-1 + 2 * i / n for i in range(n + 1)]
    grid(b, [[(s * wd(y), y, top(s * wd(y), y)) for s in ss] for y in ys], 'lid', lambda i, j: (.04 + .92 * (ys[i] + 2.6) / 1.6 * .5, .02 + .96 * j / n), Z)
    e = [(s * wd(-1.12) * 1.0, -1.10, top(s * wd(-1.12), -1.12) + .01) for s in ss]; b.tube(e, .075, 'gold', 7, ends=True); grid(b, [[(x * .97, -1.10, z - .02) for x, _, z in e], [(x * .97, -1.10, 1.20) for x, _, z in e]], 'coffindk', None, Y); return top
def batwing(b, s, n, S0):
    # stubby wings. They do not help, but he feels better with them. Local x points outwards
    P = [(0, .10), (.36, .52), (.62, .72), (1.02, .60), (1.36, .30), (1.12, .16), (.98, -.10), (.72, .06), (.52, -.24), (.28, -.02), (0, -.22)]; M = Matrix.Translation(S0) @ rot('Z', s * 16) @ frame(X * s, Z, Y * -s)
    b.bone = 'wing_' + n
    with b.on(M):
        b.prism([(x * 1.15, y * 1.15) for x, y in P], .05, 'wing', 'maroon', .012, art=('wing', 0, -.3, 1.6, .85)); q = lambda i: V((P[i][0] * 1.15, P[i][1] * 1.15, 0))
        b.tube([q(0), q(1), q(2)], [.085, .070, .060], 'bat', 7, ends=True); b.ball(q(2), .085, 'bat', 8, 5)
        for i in (4, 6, 8): b.tube([q(2), q(2).lerp(q(i), .55) + V((.03, .05, 0)), q(i)], [.050, .038, .014], 'bat', 6)
        b.tube([q(2), q(2) + V((.02, .20, 0))], [.045, .004], 'tooth', 6)
def spf(b, c, d, r, l, label):
    # an empty sunscreen bottle on a string. d: where its neck points
    b.lathe([(r * .86, 0), (r, .05 * l), (r, .72 * l), (r * .72, .82 * l), (r * .42, .86 * l), (r * .42, .90 * l), (r * .56, .905 * l), (r * .56, l), (0, l)], ['white', 'white', 'lotion', 'lotion', 'orange', 'orange', 'orange', 'orange'], 14, aim(V(c) + V(d) * l, -V(d))); M = aim(V(c) + V(d) * l, -V(d))
    with b.on(M):
        for a0 in (0, pi): grid(b, [[(r * 1.02 * sin(a), r * 1.02 * cos(a), z) for a in [a0 - 1.15 + 2.3 * j / 6 for j in range(7)]] for z in (.12 * l, .66 * l)], label, lambda i, j: (1 - j / 6, i), (0, cos(a0), 0))
DRIPS = ((.04, .30, .020), (.115, .50, .024), (.19, .24, .018), (.27, .12, .02), (.47, .16, .02), (.545, .40, .023), (.62, .22, .018), (.70, .56, .026), (.775, .28, .018), (.85, .44, .024), (.93, .24, .02))
def icing(b, at_, s, n=66):
    # frozen sunscreen: a thick coat over the edge of the coffin that ran down in tongues before it froze
    rows = []
    for i in range(n + 1):
        t = .012 + .976 * i / n; l = .10 + max(d * max(0, 1 - ((t - c) / (w * 1.25)) ** 2) ** .6 for c, d, w in DRIPS); f = min(1, i / 1.5, (n - i) / 1.5); k = .035 + .055 * f; g = 1.41 + .03 * sin(t * 40) * f
        rows.append([at_(t, -.175, 1.30), at_(t, -.13, g + .01), at_(t, .02, g + .04 * f), at_(t, .16 + k * .5, 1.35), at_(t, .125 + k, 1.24), at_(t, .02 + k, 1.17 - l * .5), at_(t, .02 + k * 1.15, 1.20 - l), at_(t, .02 + k * .5, 1.145 - l), at_(t, -.02, 1.15 - l)])
    grid(b, rows, 'lotion', lambda i, j: (.1 + .8 * (i % 7) / 7, .95 - .1 * j), (s, 0, .6))
def coffin_bob():
    root = empty('CoffinBob'); rig = armature('CoffinBob_Rig', bone_table(BOB), root); b = B(); b.bone = 'body'; hull(b); top = cowl(b)
    # seats: a pillow and a red cushion for each. The stand gets higher towards the back
    for i, (x, y, z) in enumerate(SEATS): b.box((1.24 - .10 * i, .66, z - .72), 'membrane', .06, T((0, y + .02, (z + .72) / 2)), 2); b.ball((0, y + .43, z + .30), (.52 - .04 * i, .15, .34), 'cream', 16, 8, k=.75, rot=(-8, 0, 0))
    # face: tired red eyes, a carrot for a nose cone, and a grin with two proud fangs
    for s, e in EYES.items():
        d = V((s * .10, -1, .10)).normalized(); b.ring((0, 0, 0), (.345, .365), .075, 'gold', 24, 7, M=aim(e - d * .04, d)); b.lathe([(.36, -.42), (.36, 0)], 'coffin', 22, aim(e - d * .02, d), cap=False); b.eye(e, (.330, .350), d, look=(-.10 * s, -.06), n=26, flat=.60, rim=None)
        b.bone = 'lids'; b.lid(e + d * .012, (.330, .350), d, Z, 'coffin', .40, roll=13 * s, flat=.66, n=18); b.bone = 'body'
        b.tube([e + V((-s * .27, -.18, .33)), e + V((s * .04, -.22, .47)), e + V((s * .38, -.08, .42))], [(.045, .075), (.075, .11), (.022, .03)], 'bat', 8, sm=3, ends=True)
    b.bone = 'nose'; k = lambda t: .200 * (1 - t) ** .75 + .022; b.tube([NOSE + V((0, .12 - 1.02 * t, .05 * t - .06 * t * t)) for t in [i / 9 for i in range(10)]], [k(i / 9) * (1.05 if i % 3 == 1 else 1) for i in range(10)], ['carrot'] * 8 + ['red'], 14, ends=True); b.ball(NOSE + V((0, -.92, -.01)), .085, 'red', 10, 6); b.bone = 'body'
    b.ring((0, 0, 0), .225, .055, 'gold', 20, 6, M=aim(NOSE + V((0, -.05, 0)), -Y))
    lip = [(-.52, .20), (-.26, .145), (0, .13), (.26, .145), (.52, .20), (.47, .02), (.34, -.13), (.16, -.20), (0, -.215), (-.16, -.20), (-.34, -.13), (-.47, .02)]; M = FRONT((0, -2.50, .74)) @ T(r=(-3, 0, 0)); b.prism(lip, .10, 'mouth', 'maroon', .02, M); b.tube([M @ V((x, y, .05)) for x, y in lip], .036, 'coffindk', 6, closed=True, up=-Y)
    b.ball(M @ V((0, -.13, .045)), (.20, .05, .07), 'tongue', 12, 6)
    for s in (-1, 1): b.tube([M @ V((s * .33, .165, .06)), M @ V((s * .325, -.04, .09)), M @ V((s * .30, -.22, .08))], [(.080, .055), (.062, .045), .005], 'tooth', 9, up=-Y); b.tube([M @ V((s * .13, .13, .06)), M @ V((s * .13, .03, .075))], [(.095, .045), (.085, .035)], 'tooth', 8, up=-Y, ends=True, k=.6)
    # start number, also for whoever drives behind
    c = V((0, -1.50, top(0, -1.50) + .012)); nr = V((0, -.20, 1)).normalized(); b.disc(c, nr, .36, 'n13', 26, up=-Y, bulge=.02); b.ring((0, 0, 0), .37, .035, 'gold', 26, 6, M=aim(c, nr))
    for s in (-1, 1):
        b.bone = 'body'; a, e = V((1.08 * s, -1.25, 0)), V((.74 * s, 2.50, 0)); o = V((s * 3.75, .34, 0)).normalized(); p = lambda t, z: a.lerp(e, t) + o * (.03 + .05 * (z - .6)) + Z * z
        b.disc(p(.37, .87) + o * .045, o + Z * -.06, .30, 'n13', 22, bulge=.02); b.ring((0, 0, 0), .305, .035, 'gold', 22, 6, M=aim(p(.37, .87) + o * .03, o))
        for t in (.12, .80): b.tube([p(t - .055, .98), p(t - .055, .98) + o * .13, p(t + .055, .98) + o * .13, p(t + .055, .98)], .042, 'brass', 7, sm=3); [b.lathe([(.075, 0), (.07, .03), (.03, .05)], 'gold', 10, aim(p(t + q, .98), o)) for q in (-.055, .055)]
        # frozen sunscreen runs over the edge
        icing(b, lambda t, q, z: a.lerp(e, t) + o * q + Z * z, s)
        for t, l in ((.06, .20), (.28, .28), (.46, .17), (.70, .26), (.88, .18)): q = a.lerp(e, t) - o * .10; b.tube([q + Z * .46, q + Z * (.40 - l)], [.055, .004], 'frost', 6)
        # runners
        b.tube([(s * .70, 2.62, .16), (s * .70, 2.35, .075), (s * .72, 0, .070), (s * .72, -1.9, .075), (s * .72, -2.60, .20), (s * .72, -2.96, .60), (s * .70, -2.86, 1.0), (s * .69, -2.66, 1.06)], [(.045, .075)] * 8, 'chrome', 8, sm=3, up=X, ends=True)
        for y in (-1.75, .1, 1.95): b.tube([(s * .72, y, .10), (s * .62, y + .02, .50)], [.075, .10], 'gold', 8); b.ball((s * .72, y, .12), (.10, .16, .075), 'gold', 8, 5)
        batwing(b, s, 'L' if s > 0 else 'R', WINGS['L' if s > 0 else 'R'])
    # the sign on the back, tilted up a little so it can be read from the car behind
    b.bone = 'body'; M = BACK((0, 2.62, 1.02)) @ T(r=(-12, 0, 0)); b.box((1.86, .52, .07), 'gold', .03, M, 2); b.prism([(-.875, -.215), (.875, -.215), (.875, .215), (-.875, .215)], .03, 'buried', 'cream', .004, M @ T((0, 0, .035)), art=('buried', -.875, -.215, .875, .215)); [b.ball(M @ V((x, y, .04)), .035, 'brass', 7, 4) for x in (-.89, .89) for y in (-.22, .22)]
    for i, (x, y, z) in enumerate(CANS):
        b.bone = 'can_%d' % (i + 1); l = (.85, 1.25, .95)[i]; e = V((x * 1.25, y + l, .22)); b.tube([(x, y, z), V((x, y, z)).lerp(e, .5) - Z * .10, e], .022, 'string', 5, sm=2); spf(b, e, V((x * .25, 1, -.02)).normalized(), .175, .56, ('spf4', 'spf5', 'spf2')[i])
    # snow thrown up by the runners, one long cloud on each side
    b.bone = 'spray'; b.mat = 'glow'; q = random.Random(2)
    for s in (-1, 1):
        for i in range(11):
            t = i / 10; r = .13 + .30 * sin(pi * min(1, t * 1.05)) ** .8 * (1 - .25 * t); b.ball((s * (.95 + .95 * t ** .8 + (.12 if i % 2 else -.10)), -1.55 + 3.9 * t, .10 + .62 * sin(pi * t * .8)), (r, r * 1.2, r * .92), 'spray', 10, 6)
        for i in range(8): t = .15 + .11 * i; r = q.uniform(.05, .11); b.ball((s * (1.25 + 1.0 * t + q.uniform(-.1, .3)), -1.4 + 3.9 * t, .62 + .65 * sin(pi * t * .8) + q.uniform(0, .25)), r, 'spray', 8, 5)
    b.mat = 'paint'; b.bone = 'pile'     # only for the crash and for climbing out of the ice
    b.lathe([(2.15, -.10), (1.95, .16), (1.55, .42), (1.05, .74), (.70, .92), (.35, .84)], 'snow', 18, T((0, -1.9, 0)), cap=False)
    for i in range(13): a = tau * i / 13 + q.uniform(-.2, .2); r = q.uniform(1.2, 2.0); s = q.uniform(.22, .46); b.ball((r * cos(a), -1.9 + r * sin(a), .95 - r * .40), (s, s, s * .8), ('snow', 'lotion', 'frost')[i % 3], 7, 5)
    b.bone = 'card'; M = BACK((1.55, -1.5, 1.75)); b.tube([(1.55, -1.5, -.1), (1.55, -1.5, 1.35)], .055, 'wood', 7); b.prism([(-.52, -.50), (.52, -.50), (.52, .50), (-.52, .50)], .07, 'c13', 'navy', .012, M, art=('c13', -.53, -.51, .53, .51))
    b.make('CoffinBob_Mesh', rig=rig, sharp=50); bob_clips(rig); return root

def bob(body=I4, lids=0, nose=0, flap=(0, 0), cans=((0, 0),) * 3, spray=1, pile=0, card=0, seats=(I4,) * 3, k=1):
    # one pose. body moves everything that is nailed on, seats are relative to it
    D = {'root': I4, 'body': body @ (ev(k) if k != 1 else I4)}; D['lids'] = D['body'] @ at(BOB['lids'][0], RX(lids)); D['nose'] = D['body'] @ at(NOSE, RX(nose))
    for s, n, a in ((1, 'L', flap[0]), (-1, 'R', flap[-1])): D['wing_' + n] = D['body'] @ at(WINGS[n], RY(-s * a))
    for i, (u, v) in enumerate(cans): D['can_%d' % (i + 1)] = D['body'] @ at(CANS[i], RX(u) @ RZ(v))
    D['spray'] = at((0, -1.7, .05), scl(max(.002, spray), max(.002, spray), max(.002, spray))); D['pile'] = at((0, -1.9, 0), ev(pile)); D['card'] = at((1.55, -1.5, -.1), ev(card))
    for i in range(3): D['seat_%d' % (i + 1)] = D['body'] @ seats[i]
    return D
def bob_clips(rig):
    s_ = sin
    def ride(f):        # rattles down the ice, leaning from one side to the other
        w = tau * (f - 1) / 24; b_ = Matrix.Translation((.10 * s_(w), 0, .035 * abs(s_(3 * w)))) @ at((0, 0, .1), RZ(3 * s_(w + .6)) @ RY(5.5 * s_(w)) @ RX(1.2 * s_(4 * w)))
        return bob(b_, 6 * s_(2 * w), 5 * s_(4 * w), (8 + 9 * s_(2 * w), 8 - 9 * s_(2 * w)), [(12 * abs(s_(2 * w + i * 1.1)), 14 * s_(w * (1, 2, 1)[i] + i)) for i in range(3)], .92 + .10 * s_(3 * w))
    def jump(f):        # off the edge: nose up, the seats empty for a moment, wings going like mad, and down
        t = f - 1; u = max(0, min(1, (t - 5) / 23)); air = 11.2 * u * (1 - u); p = keys(t, [(0, 0), (4, 5), (9, -20), (17, -6), (27, 13), (31, -4), (36, 0)]); sq = keys(t, [(0, 0), (4, -.05), (6, 0), (28, 0), (30, -.10), (36, 0)]); fl = keys(t, [(0, 0), (7, 1), (26, 1), (31, 0)]); hop = 3.4 * max(0, (t - 9) / 19) * max(0, 1 - (t - 9) / 19) if t > 9 else 0
        en = min(1, t / 5, (36 - t) / 5); b_ = Matrix.Translation((0, 0, air + sq)) @ at((0, 0, .5), RX(p) @ RY(9 * s_(pi * u) * s_(pi * u * 2)))
        return bob(b_, -26 * fl, -8 * fl + 10 * keys(t, [(0, 0), (27, 0), (30, 1), (35, 0)]), (8 + fl * (18 + 42 * s_(t * 1.75)),) * 2, [((-34 + 9 * i) * -fl + 8 * en * s_(t * .9 + i), 9 * en * s_(t * .7 + 2 * i)) for i in range(3)], keys(t, [(0, 1), (5, 1.25), (7, 0), (27, 0), (29, 1.55), (36, 1)]), seats=[Matrix.Translation((0, 0, hop * (.7 + .25 * i))) for i in range(3)])
    def appear(f):      # climbs out of the ice like its owner out of bed, nose first
        t = f - 1; p = keys(t, [(0, -86), (6, -80), (14, 6), (17, -4), (22, 0)]); z = keys(t, [(0, -3.4), (6, 1.3), (9, 1.9), (14, 0), (22, 0)]); b_ = Matrix.Translation((0, keys(t, [(0, -1.9), (7, -1.9), (14, 0), (22, 0)]), z)) @ at((0, 0, .5), RX(p))
        return bob(b_, keys(t, [(0, 46), (9, 46), (15, -24), (22, 0)]), 0, (keys(t, [(0, -60), (8, -60), (13, 52), (17, 0), (22, 8)]),) * 2, [(30 * max(0, 1 - t / 20), 0)] * 3, keys(t, [(0, 0), (12, 0), (15, 1.5), (22, 1)]), keys(t, [(0, .1), (3, .95), (9, 1.05), (14, 0)]))
    def crash(f):       # digs its nose into the snow, throws all three out, turns to the audience and stays there like a tombstone. The jury has seen enough
        t = f - 1; p = keys(t, [(0, 0), (3, 7), (11, 97), (15, 74), (19, 85), (24, 80), (60, 82)]) + 3.0 * s_(t * 1.15) * max(0, 1 - abs(t - 24) / 14) * (t > 14); dn = keys(t, [(0, 0), (4, -.10), (11, -.75), (44, -.75), (60, -7.5)]); b_ = Matrix.Translation((0, 0, dn)) @ at((0, -2.25, .55), RZ(keys(t, [(0, 0), (4, 0), (17, 192), (22, 178), (26, 180)])) @ RX(p)); S = []
        for i in range(3):
            u = max(0, min(1, (t - 4 - 1.2 * i) / 21)); g = V(((-3.4, 3.1, .1)[i], (-5.6, -6.6, -8.6)[i], .15)); c = V(SEATS[i]); m = at(c, RZ((160, -190, 30)[i] * u) @ RX(360 * u)); hp = Matrix.Translation((g - c) * u + Z * (4 * (3.2, 3.8, 4.6)[i] * u * (1 - u)))
            S.append(b_.inverted() @ hp @ m if u > 0 else I4)
        k = keys(t, [(0, 0), (3, .05), (9, 1.16), (13, .95), (17, 1), (46, 1), (60, 0)]); wd = keys(t, [(0, 8), (6, 60), (12, 10), (20, -46), (60, -58)])
        return bob(b_, keys(t, [(0, 0), (4, -30), (14, 40), (60, 60)]), 12 * s_(t * 2) * max(0, 1 - t / 20), (wd, wd), [(keys(t, [(0, 0), (8, 40), (16, -88), (22, -70), (60, -78)]) + 10 * s_(t * .6 + i) * max(0, 1 - t / 44), 0) for i in range(3)], keys(t, [(0, 1), (4, 1.7), (9, 0)]), k, keys(t, [(0, 0), (13, 0), (17, 1.18), (20, .95), (23, 1), (50, 1), (56, 0)]), S)
    for n, k, fn in (('Bob_Ride', 25, ride), ('Bob_Jump', 37, jump), ('Bob_Appear', 23, appear), ('Bob_Crash', 61, crash)): clip(rig, n, k, lambda f, fn=fn: move(rig, fn(f)), 1)
    rest(rig)

# ------------------------------------------------------------------ car part: the jury. The vampire gives 13 for everything, the snowman's cards fly off whenever he sneezes
CV, CS = V((.245, .02, .06)), .90; cp = lambda *p: CV + V(p) * CS         # the vampire, slightly smaller than on his own weapon
SV, SS = V((-.235, .02, .115)), 1.0; sp = lambda x, y, z: SV + V((-x, -y, z)) * SS   # the snowman, turned round
PUMP = V((.035, -.215, .60)); DESK = .375
SHO = {s: cp(s * .124, -.0186, .521) for s in (1, -1)}; ELB = {s: cp(s * .2046, -.155, .465) for s in (1, -1)}; HAN = {s: cp(s * .0496, -.304, .601) for s in (1, -1)}
GRIP = V((.445, -.265, .500))                                           # where he holds the 13
FAN = V((-.345, -.262, .468)); TWIG = V((-.405, -.105, .50))
JUDGE = {'root': ((0, 0, 0), None), 'shade': ((0, .30, .07), 'root'), 'pump': (PUMP, 'root'), 'body': (cp(0, .02, .21), 'root'), 'head': (cp(0, 0, .58), 'body'), 'ears': (cp(0, .02, .77), 'head'), 'jaw': (cp(0, -.12, .66), 'head'), 'lids': (cp(0, -.11, .79), 'head'), 'brows': (cp(0, -.14, .87), 'head'), 'cape': (cp(0, .07, .55), 'body'),
         'up.L': (SHO[1], 'body'), 'lo.L': (ELB[1], 'up.L'), 'up.R': (SHO[-1], 'body'), 'lo.R': (ELB[-1], 'up.R'), 'card': (GRIP, 'root'),
         'snow': (sp(0, -.10, .14), 'root'), 'snowhead': (sp(0, -.09, .46), 'snow'), 'bag': (sp(0, -.10, .76), 'snowhead'), 'carrot': (sp(0, .07, .60), 'snowhead'), 'twig_L': (sp(-.17, -.06, .38), 'snow'), 'twig_R': (sp(.17, -.06, .38), 'snow'), 'scarf': (sp(.10, .05, .45), 'snow'), **{'fly_%d' % i: (FAN, 'root') for i in (1, 2, 3)}}
def paddle(b, art, M, w, h, stick):
    b.tube([M @ V((0, -h * .5 - stick, 0)), M @ V((0, -h * .2, 0))], .011, 'wood', 6, ends=True); b.prism([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], .016, art, 'navy', .003, M, art=(art, -w / 2 - .002, -h / 2 - .002, w / 2 + .002, h / 2 + .002))
def judge_desk():
    root = empty('JudgeDesk'); root['socket'] = 'flat'; rig = armature('JudgeDesk_Rig', bone_table(JUDGE), root); b = B(); b.bone = 'root'
    b.box((.98, .60, .030), 'navy', .010, T((0, -.02, .015))); [b.ball((x, y, .031), .017, 'gold', 6, 3) for x in (-.455, .455) for y in (-.285, .245)]
    b.box((.40, .34, .045), 'wood', .010, T((CV.x, .05, .045)), 1); b.box((.36, .36, .150), 'frost', .035, T((SV.x, .10, .110)), 2)      # a crate for one, a block of ice for the other
    # the desk: a slab of ice with frosting
    b.box((.90, .150, .300), 'frostdk', .022, T((0, -.215, .175)), 2); b.box((.99, .235, .050), 'lotion', .022, T((0, -.215, DESK - .025)), 2)
    M = FRONT((0, -.296, .196)) @ T(r=(-3, 0, 0)); b.box((.930, .250, .018), 'gold', .008, M, 1); b.prism([(-.448, -.112), (.448, -.112), (.448, .112), (-.448, .112)], .012, 'games', 'navy', .002, M @ T((0, 0, .010)), art=('games', -.448, -.112, .448, .112))
    for x, l, r in ((-.455, .10, .026), (-.36, .055, .022), (-.27, .035, .02), (-.10, .030, .02), (.06, .038, .022), (.25, .032, .02), (.37, .060, .023), (.462, .115, .026)): b.tube([(x, -.325, DESK - .010), (x, -.334, DESK - .030), (x, -.326, DESK - .036 - l)], [r * .8, r, r * .55], 'lotion', 7, ends=True)
    for x, l in ((-.415, .07), (-.32, .05), (.32, .05), (.42, .08)): b.tube([(x, -.300, .058), (x, -.300, .058 - min(.045, l))], [.014, .002], 'frost', 5)
    # sunscreen on tap in the middle, tissues for the other one
    r = .066; b.lathe([(r * .92, 0), (r, .008), (r, .165), (r * .80, .185), (r * .5, .195), (r * .5, .200)], ['white', 'white', 'lotion', 'lotion', 'lotion'], 18, T((PUMP.x, PUMP.y, DESK - .002))); grid(b, [[(PUMP.x + r * 1.015 * sin(a), PUMP.y - r * 1.015 * cos(a), z) for a in [-1.25 + 2.5 * j / 9 for j in range(10)]] for z in (DESK + .015, DESK + .150)], 'spf5', lambda i, j: (j / 9, i), -Y)
    b.lathe([(.036, -.034), (.038, -.030), (.038, -.008), (.018, -.004)], 'teal', 14, T(PUMP)); b.bone = 'pump'; p = PUMP; b.tube([p - Z * .02, p + Z * .035], .010, 'chrome', 7); b.lathe([(0, .032), (.030, .032), (.035, .040), (.035, .056), (.026, .062), (0, .062)], 'teal', 14, T(p)); b.tube([p + V((0, -.015, .046)), p + V((0, -.075, .046)), p + V((0, -.100, .030))], [(.018, .013), (.014, .011), (.010, .009)], 'teal', 7, sm=2, ends=True); b.ball(p + V((0, -.105, .022)), (.013, .013, .017), 'lotion', 7, 4)
    # the cards
    b.bone = 'card'; paddle(b, 'c13', FRONT(GRIP + V((.0, -.010, .105))) @ T(r=(0, 0, -5)), .205, .190, .05)
    for i, (a, dx, art) in enumerate(((24, -.115, 'c1'), (3, .0, 'c99'), (-20, .115, 'c10'))): b.bone = 'fly_%d' % (i + 1); paddle(b, art, FRONT(FAN + V((dx, -.012 * i, .050 + .035 * (i == 1)))) @ T(r=(0, 0, a)), .138, .130, .045)
    mine = b.make('JudgeDesk_Mesh', rig=rig, sharp=52); obs = [mine]
    # both of them come from their own weapons, without what they do not need here
    for file, folder, name, quad, M, names, drop in (('sunscreen-slick.blend', 'last-weapons', 'Count_Mesh', 'W6', Matrix.Translation(CV) @ ev(CS), {}, lambda n, c: n in ('coffin', 'pump') or n == 'root' and (c.y < -.20 and c.z > .10 or c.y > .22)),
                                                     ('frost-exhaust.blend', 'more-weapons', 'Snowman_Mesh', 'W5', Matrix.Translation(SV) @ RZ(180) @ ev(SS), {'body': 'snow', 'head': 'snowhead', 'nose': 'carrot', 'arm.L': 'twig_L', 'arm.R': 'twig_R'}, lambda n, c: n == 'root')):
        o = borrow(folder, file, [name], quad)[name]; g = [k.name for k in o.vertex_groups]; dom = [g[max(v.groups, key=lambda a: a.weight).group] for v in o.data.vertices]; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
        gone = [v for v in bm.verts if drop(dom[v.index], v.co)]
        for v in bm.verts: v.co = (M @ v.co) if dom[v.index] != 'shade' else v.co + V((0, -.105, 0))
        bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(o.data); bm.free(); [setattr(k, 'name', names.get(k.name, k.name)) for k in o.vertex_groups]; [o.modifiers.remove(k) for k in list(o.modifiers)]; o['M'] = 0; obs.append(o)
    me = join(obs, 'JudgeDesk_Mesh'); me.data.polygons.foreach_set('use_smooth', [True] * len(me.data.polygons))
    b = B()     # only for its place on the rear bumper
    for x in (-.15, .15): b.tube([(x, -.20, -.013), (x, .42, -.013), (x, .765, -.020)], .024, 'steel', 8, ends=True); b.ring((0, 0, 0), .066, .020, 'chrome', 14, 6, M=frame(Y, Z, X, (x, .82, -.020)))
    b.make('JudgeDesk_HitchArms', root)
    empty('Lotion_Spot', root, PUMP + V((0, -.105, .02))); empty('Sneeze_Spot', root, sp(0, .24, .57)); judge_clips(rig); return root
def arm(D, s, target, pole):
    # rigid two-bone arm: the target is pulled in if it is out of reach, so nothing stretches
    n = 'L' if s > 0 else 'R'; S1 = D['body'] @ SHO[s]; d = V(target) - S1; m = ((ELB[s] - SHO[s]).length + (HAN[s] - ELB[s]).length) * .995; d = d if d.length < m else d * m / d.length; D['up.' + n], D['lo.' + n] = reach(SHO[s], ELB[s], HAN[s], S1, S1 + d, pole)
def jury(count=(0, 0, 0), cz=0, head_=(0, 0, 0), jaw=0, lids=0, brow=0, ears=0, cape=0, pump=0, card=(0, 0, 0), cr=0, snow=(0, 0, 0), sq=1, sh=(0, 0, 0), off=(0, 0, 0), bag=0, carrot=0, tl=(0, 0, 0), tr=(0, 0, 0), fly=None, shade=(0, 0, 0)):
    E = lambda r: Euler([radians(a) for a in r]).to_matrix().to_4x4(); J = lambda n: JUDGE[n][0]; D = {'root': I4, 'shade': at(J('shade'), E(shade)), 'pump': Matrix.Translation((0, 0, -.038 * pump))}
    B_ = Matrix.Translation((0, 0, cz)) @ at(J('body'), E(count)); D['body'] = B_; H = B_ @ at(J('head'), E(head_)); D['head'] = H; D['jaw'] = H @ at(J('jaw'), RX(jaw)); D['ears'] = H @ at(J('ears'), RX(ears)); D['lids'] = H @ at(J('lids'), RX(lids)); D['brows'] = H @ Matrix.Translation((0, 0, brow)); D['cape'] = B_ @ at(J('cape'), RX(cape))
    C_ = at(GRIP, RY(cr), card); D['card'] = C_; arm(D, 1, C_ @ (GRIP + V((0, .012, -.02))), (.7, .3, -.6)); arm(D, -1, PUMP + V((-.012, .02, .070 - .038 * pump)), (-.5, .2, -.8))
    P_ = at(J('snow'), E(snow)); D['snow'] = P_ @ at(J('snow'), scl(1 / sq ** .5, 1 / sq ** .5, sq)); up = (D['snow'] @ J('snowhead')) - J('snowhead'); K = Matrix.Translation(up + V(off)) @ at(J('snowhead'), E([a + c * .8 for a, c in zip(sh, snow)])); D['snowhead'] = K; D['bag'] = K @ at(J('bag'), RX(bag) @ RY(bag * .5)); D['carrot'] = K @ at(J('carrot'), RX(carrot))
    for n, r in (('twig_L', tl), ('twig_R', tr)): D[n] = P_ @ at(J(n), E(r))
    D['scarf'] = P_ @ at(J('scarf'), RX(snow[0] * .8))
    for i in (1, 2, 3): D['fly_%d' % i] = fly[i - 1] if fly else I4
    return D
HOLD = (10, 0, 34)      # the snowman's arm round his cards
def judge_clips(rig):
    s_ = sin
    def score(f):       # three pumps for the road, then the 13 goes up. As always
        t = f - 1; w = tau * t / 72; pu = max(0, s_(tau * t / 12)) if t < 36 else 0; up = keys(t, [(0, 0), (37, 0), (43, 1.12), (47, 1), (62, 1), (68, 0), (72, 0)]); wag = up * s_(t * .9); sn = max(0, s_(6 * w)) ** 3 * (t < 36)
        return jury((8 * pu + 3 * (1 - up) - 4 * up, 3 * s_(w), 0), -.012 * pu + .02 * up, (-8 * pu + 2 * s_(2 * w) - 4 * up, 5 * wag * .6, -12 * (1 - up) + 9 * up + 4 * s_(w)), 6 * pu + 12 * up, -8 + 14 * pu - 14 * up, .010 * up + .006 * pu, 5 * s_(3 * w) + 12 * up, 8 * pu, pu, (.065 * up, .075 * up, .31 * up), 7 * wag,
                    (2 * s_(2 * w), 3 * s_(w + 1), 0), 1 + .014 * s_(2 * w), (3 * s_(2 * w) + 6 * sn, 4 * s_(w), 10 * s_(w + 2.4) + 14 * up), (0, 0, .008 * sn), 5 * s_(2 * w), -12 * sn, (0, 6 * s_(2 * w), 0), HOLD, None, (1.2 * s_(w), 1.5 * s_(w + 1), 0))
    def sneeze(f):      # aah... aaaah... frame 17: CHOO. His cards go up, and he gets hit by all three. The 13 stays
        t = f - 1; ln = keys(t, [(0, 0), (5, 9), (8, 6), (15, 25), (17, -34), (21, -24), (30, 5), (40, 0)]); q = keys(t, [(0, 1), (6, 1.04), (15, 1.13), (17, .80), (22, 1.07), (28, .98), (34, 1)]); o = keys(t, [(0, 0), (16, 0), (18, 1), (22, .7), (27, -.05), (31, 0)]); w = s_(t * 2.6) * max(0, 1 - abs(t - 22) / 7); a0 = smoothstep(2, 14, t) * (1 - smoothstep(16, 24, t)); duck = keys(t, [(0, 0), (12, 0), (17, 1), (27, 1), (36, 0)]); F = []
        for i in range(3):
            u = max(0, min(1, (t - 16) / (24 + 2 * i))); h = (.62, .80, .56)[i] * 4 * u * (1 - u); side = (-.10, .02, .12)[i] * sin(pi * u); F.append(at(FAN, RX(-360 * (1, 2, 1)[i] * smoothstep(0, 1, u)) @ RZ((30, -24, 40)[i] * sin(pi * u)), (side, -.06 * sin(pi * u), h)))
        return jury((-3 * duck, 7 * duck, 0), -.03 * duck, (-6 * duck, 9 * duck, -12 - 16 * duck), 14 * duck, -8 - 16 * duck, .014 * duck, -26 * duck, 14 * duck, 0, (0, 0, .03 * duck), 5 * w * duck,
                    (-ln * .45, -2 * w, 0), q, (-ln * .75, -10 * w, 14 * w), (0, -.15 * o, .03 * o), -ln * .35 + 10 * w, -16 * w, (-40 * a0, 0, 24 * a0), (HOLD[0] - 30 * a0, 0, HOLD[2] - 10 * a0), F, (-5 * keys(t, [(0, 0), (16, 0), (19, 1), (27, 0)]), 2 * w, 0))
    clip(rig, 'Judges_Score', 73, lambda f: move(rig, score(f)), 1); clip(rig, 'Judges_Sneeze', 49, lambda f: move(rig, sneeze(f)), 1); rest(rig)

def build_slip_and_slide():
    collection('Slip and slide'); r = [judge_desk(), coffin_bob(), ice_run(), ice_run_end()]
    for o, x in zip(r, (-4, 0, 9, 9)): o.location = (x, 0 if o.name != 'IceRun_End' else -4, 0)
