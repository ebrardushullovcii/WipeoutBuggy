# The tire roller: his body, his three wheels, the flag. d is the distance, 0 near to 3 far. where is Coast, Desert or Dam.
# "Tire space" has its origin in the middle of the wheel: x to his left, y to his back, z towards his head. At rest the wheel stands around him on the ground.
RAD, HALF = 1.20, .40                     # the wheel: 2.4 m across, 0.8 m wide
HUB = V((0, 0, RAD))                      # its middle, when nothing moves
SPOT = {'hair', 'root', 'gloss', 'metal', 'band', 'flower', 'deck', 'rail', 'fin', 'hat', 'brow'}       # what he does not get from Finn
AREA = {'face': (0, 0, 1024, 512), 'torso': (0, 512, 512, 256), 'shorts': (512, 512, 512, 256), 'arm': (0, 768, 256, 256), 'leg': (256, 768, 256, 256), 'eye': (768, 768, 256, 256), 'hair': (512, 768, 256, 256), 'hat': (1536, 0, 512, 512), 'deck': (1024, 0, 512, 1024)}
for i_, k_ in enumerate(SWA): AREA[k_] = (1536 + 128 * (i_ % 4), 512 + 128 * (i_ // 4), 128, 128)
def seg_near(p, a, b): d = b - a; t = max(0, min(1, (p - a).dot(d) / d.length_squared)); return a + d * t
THIN = {'upperarm': .80, 'forearm': .82, 'thigh': .78, 'calf': .80, 'spine': .86, 'chest': .92}
def person(d):
    """Finn from the crowd without beard, hair and board: thin limbs, full cheeks, and a head with a green face"""
    src = bpy.data.objects['surfer-finn_LOD%d' % d]; me = src.data.copy(); ob = bpy.data.objects.new('body', me); COL.objects.link(ob); ob.parent = ARM; names = [g.name for g in src.vertex_groups]
    for n in names: ob.vertex_groups.new(name=n)
    TX, TY = TILE['finn']; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active; dl = bm.verts.layers.deform.active; out = []; gb, gh = names.index('board'), names.index('head')
    for f in bm.faces:
        L = [(l[uv].uv.x * 4096 - TX, (1 - l[uv].uv.y) * 4096 - TY) for l in f.loops]; cx, cy = sum(a for a, _ in L) / len(L), sum(b for _, b in L) / len(L); key = next((k for k, (x, y, w, h) in AREA.items() if x <= cx < x + w and y <= cy < y + h), '')
        if key in SPOT or all(v[dl].get(gb, 0) > .5 for v in f.verts): out.append(f); continue
        x, y, w, h = AREA[key]
        if key == 'leg' and all(v[dl].get(gh, 0) > .5 for v in f.verts): key = 'sick'       # ears
        X_, Y_, W_, H_ = REG[key]; e = 3
        for l, (a, b) in zip(f.loops, L): l[uv].uv = ((X_ + e + (a - x) / w * (W_ - 2 * e)) / 2048, 1 - (Y_ + e + (b - y) / h * (H_ - 2 * e)) / 2048)
    bmesh.ops.delete(bm, geom=out, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bones = ARM.data.bones
    for v in bm.verts:
        w = v[dl]; p = v.co.copy(); o = V((0, 0, 0))
        for g, t in w.items():
            n = names[g]; k = THIN.get(n.split('.')[0])
            if k: q = seg_near(p, bones[n].head_local, bones[n].tail_local); o += (q - p) * (1 - k) * t
        if w.get(gh, 0) > .5:         # cheeks: full, and he is trying to keep it that way
            for s in (-1, 1):
                c = V((s * .165, -.285, 1.452)); r = (p - c).length / .150
                if r < 1 and p.y < -.10 and abs(p.x) > .035: k = (1 - r * r) ** 2; o += V((s * .72, -.62, -.10)) * (.040 if d == 0 else .100) * k
        v.co = p + o
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(MAT['paint']); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.uv_layers[0].name = 'UVMap'; m = ob.modifiers.new('Rig', 'ARMATURE'); m.object = ARM; return ob
# ---------------------------------------------------------------- wheels
def turned(b, prof, n, M=I4, phase=0, closed=True):
    """A ring around the y axis. prof: (radius, y, region, v at this point, v at the next) going around the cross-section"""
    with b.on(M):
        v0, f0 = len(b.v), len(b.f); m = len(prof); G = [[b.vt((r * sin(tau * (j + phase) / n), y, r * cos(tau * (j + phase) / n))) for j in range(n)] for r, y, *_ in prof]
        for i in range(m if closed else m - 1):
            reg, va, vb = prof[i][2:5]; A_, B_ = G[i], G[(i + 1) % m]
            for j in range(n):
                k = (j + 1) % n; u, w = (j + phase) / n, (j + 1 + phase) / n
                back_ = reg == 'side' and prof[i][1] > 0      # so that it reads the right way around on both sides
                uv = lambda s, t: ((1 - s if back_ else s), 1 - t if reg == 'side' else t) if reg in STRIPS else (abs(s * 12 % 2 - 1), t)
                b.fc([A_[j], A_[k], B_[k], B_[j]], reg, [uv(u, va), uv(w, va), uv(w, vb), uv(u, vb)])
        b.close(v0, f0)
STRIPS = ('side', 'tread', 'inner')
def round_uv(b, f0, reg='tread'):
    """paints faces added since f0 from the strip that goes around the wheel, looked at from outside"""
    inv = b.M.inverted()
    for k in range(f0, len(b.f)):
        q = [inv @ b.v[i] for i in b.f[k]]; a = [atan2(p.x, p.z) / tau % 1 for p in q]
        if max(a) - min(a) > .5: a = [t + 1 if t < .5 else t for t in a]
        if max(a) > 1: s = max(a) - 1; a = [min(1, t) for t in a]
        b.uv[k] = [reg, [(t, max(0, min(1, (HALF - p.y) / (2 * HALF)))) for t, p in zip(a, q)]]
def tire(b, d):
    """a fat tractor tire"""
    n = (44, 28, 16, 10)[d]; t = lambda y: (HALF - y) / (2 * HALF)
    if d < 2:
        P = [(1.095, -.335, 'tread', t(-.335), t(0)), (1.115, 0, 'tread', t(0), t(.335)), (1.095, .335, 'rubberdk', .1, .5), (1.05, .388, 'side', 0, .22), (.985, .400, 'side', .22, .92), (.875, .368, 'side', .92, 1), (.832, .315, 'rubberlt', .2, .8), (.835, .245, 'rubberdk', .8, .4), (.965, .275, 'inner', 0, .2), (1.03, .18, 'inner', .2, .8), (1.03, -.18, 'inner', .8, 1), (.965, -.275, 'rubberdk', .4, .8), (.835, -.245, 'rubberlt', .8, .2), (.832, -.315, 'side', 1, .92), (.875, -.368, 'side', .92, .22), (.985, -.400, 'side', .22, 0), (1.05, -.388, 'rubberdk', .5, .1)]
        if d == 1: P = [p for i, p in enumerate(P) if i not in (3, 16)]; P[2] = (1.095, .335, 'rubberdk', .1, .5); P[-1] = (.985, -.400, 'side', .22, 0)
    elif d == 2: P = [(1.18, -.35, 'tread', t(-.35), t(.35)), (1.18, .35, 'side', 0, .8), (.92, .40, 'side', .8, 1), (.84, .30, 'inner', 0, .5), (1.02, 0, 'inner', .5, 1), (.84, -.30, 'side', 1, .8), (.92, -.40, 'side', .8, 0)]
    else: P = [(1.19, -.38, 'tread', t(-.38), t(.38)), (1.19, .38, 'side', 0, 1), (.85, .36, 'inner', 0, 1), (.85, -.36, 'side', 1, 0)]
    turned(b, P, n)
    if d < 2:      # deep lugs in a V, 20 on each side
        for s in (-1, 1):
            for k in range(20):
                a = tau * (k + (.5 if s > 0 else 0)) / 20; f0 = len(b.f); v0 = len(b.v); w = .066; q = []
                # rows from the shoulder to the middle: angle, y, foot radius, top radius
                for y, sk, r0, r1 in ((.392, 0, 1.02, 1.145), (.345, 0, 1.06, RAD), (-.010, -.165, 1.09, RAD)) if d == 0 else ((.385, 0, 1.02, 1.17), (-.010, -.165, 1.09, RAD)):
                    c = a + sk; row = []
                    for r, e in ((r0, -w * 1.25), (r1, -w), (r1, w), (r0, w * 1.25)): row.append(b.vt((r * sin(c + e), s * y, r * cos(c + e))))
                    q.append(row)
                for A_, B_ in zip(q, q[1:]):
                    for j in range(3): b.fc([A_[j], A_[j + 1], B_[j + 1], B_[j]], 'tread')
                b.fc(q[0][::-1], 'tread'); b.fc(q[-1], 'tread'); b.close(v0, f0)
                top = {q[i][j] for i in range(len(q)) for j in (1, 2)}; keep = [i for i in range(f0, len(b.f)) if not all(v in top for v in b.f[i])]
                round_uv(b, f0)
                if d == 0:
                    for i in keep: b.uv[i] = ['rubberdk', [(.5, .5)] * len(b.f[i])]
        # what he has rolled over so far
        def on_tread(a, y, r=1.215): return Matrix.Rotation(a, 4, 'Y') @ T((0, y, r))
        with b.on(on_tread(.62, .13) @ T(r=(0, 0, 25))): b.prism([(r * cos(tau * i / 10), r * sin(tau * i / 10)) for i in range(10) for r in [(.165, .075)[i % 2]]], .040, 'coral', 'coral', .010 if d == 0 else 0)
        with b.on(on_tread(3.55, -.12) @ T(r=(0, 0, -38))):
            b.prism([(.075 * sin(t) * (1.08 if cos(t) > 0 else .85), .155 * cos(t)) for t in (tau * i / 12 for i in range(12))], .034, 'pink', 'pink', .008 if d == 0 else 0)
            if d == 0: [b.tube([(0, .085, .02), (s * .035, .03, .045), (s * .066, -.035, .02)], .010, 'capwhite', 5, sm=2) for s in (-1, 1)]
def wagon(b, d):
    """a wagon wheel. He is tied to the spokes. Its back is where the tire's back is, so it lies on the ground at the same height"""
    n = (40, 24, 16, 10)[d]; y0, y1 = -.20, .40; t = lambda y: (y1 - y) / (y1 - y0)
    if d < 2:
        P = [(1.17, y0, 'tread', 0, .32), (1.17, .02, 'iron', .3, .6), (RAD, .03, 'tread', .36, .64), (RAD, .17, 'iron', .6, .3), (1.17, .18, 'tread', .68, 1), (1.17, y1 - .02, 'side', 0, .1), (1.15, y1, 'side', .1, 1), (.99, y1, 'inner', 0, .1), (.97, y1 - .02, 'inner', .1, .9), (.97, y0 + .02, 'inner', .9, 1), (.99, y0, 'side', 1, .1), (1.15, y0, 'side', .1, 0)]
        if d == 1: P = [p for i, p in enumerate(P) if i not in (5, 8)]; P[4] = (1.17, .18, 'tread', .68, 1)
    else: P = [(1.19, y0, 'tread', 0, 1), (1.19, y1, 'side', 0, 1), (.97, y1, 'inner', 0, 1), (.97, y0, 'side', 1, 0)]
    turned(b, P, n)
    m = 10; ys = .245
    for k in range(m if d < 3 else 5):
        a = tau * (k + .5) / (m if d < 3 else 5); e = V((sin(a), 0, cos(a)))
        if d < 2: b.tube([e * .13 + Y * ys, e * .40 + Y * ys, e * .78 + Y * ys, e * .985 + Y * ys], [(.050, .044), (.040, .036), (.040, .036), (.056, .046)], 'capwhite' if 0 else 'woodlt', n_(9, d, 5), up=Y)
        else: b.tube([e * .1 + Y * ys, e * .98 + Y * ys], .05 if d == 2 else .07, 'woodlt', 3, up=Y, cap=False)
    b.lathe([(.0, .118), (.085, .120), (.10, .14), (.175, .150), (.190, .20), (.190, .30), (.150, .335), (.120, .385), (.075, .400), (0, .400)] if d < 2 else [(0, .13), (.18, .15), (.17, .33), (0, .40)], ['wood', 'iron', 'wood', 'wood', 'iron', 'wood', 'wood', 'iron', 'iron'] if d < 2 else 'wood', n_(18, d, 5), Matrix.Rotation(-pi / 2, 4, 'X'))
def bubbles(b, pts, d, sw='foam'):
    for i, (p, r) in enumerate(pts): b.ball(p, (r, r * .92, r), sw if i % 5 else 'foamblue', n_(8, d, 5), n_(5, d, 3))
def drum(b, d):
    """the drum of the town's biggest washing machine. The programme is still running"""
    n = (44, 28, 16, 10)[d]; t = lambda y: (HALF - y) / (2 * HALF)
    if d < 2:
        P = [(1.185, -.37, 'tread', t(-.37), t(.37)), (1.185, .33, 'metaldk', .2, .8), (RAD, .345, 'metal', .3, .8), (RAD, .385, 'metal', .8, .3), (1.17, HALF, 'metal', .8, .4), (.62, .365, 'metal', .4, .4), (.62, .325, 'metal', .3, .8), (1.14, .32, 'inner', 0, 1), (1.14, -.34, 'metaldk', .5, .5), (.965, -.35, 'metal', .3, .9), (.955, -.385, 'side', 1, 0), (1.165, -.400, 'metal', .9, .3), (RAD, -.385, 'metal', .3, .9), (RAD, -.355, 'metaldk', .8, .2)]
        if d == 1: P = [p for i, p in enumerate(P) if i not in (3, 13)]
    else: P = [(1.19, -.39, 'tread', t(-.39), t(.39)), (1.19, .39, 'metal', .8, .4), (.62, .37, 'metaldk', .4, .6), (1.12, .30, 'inner', 0, 1), (.96, -.34, 'side', 1, 0)]
    turned(b, P, n)
    # the back plate, closed, with the maker's star on it
    for s, y in ((1, .366), (-1, .324)):
        m = n; v0, f0 = len(b.v), len(b.f); c = b.vt((0, y, 0)); e = [b.vt((.63 * sin(tau * i / m), y, .63 * cos(tau * i / m))) for i in range(m)]; U = lambda i: (.5 - .49 * sin(tau * i / m) * s, .5 + .49 * cos(tau * i / m))
        for i in range(m): b.fc([c, e[i], e[(i + 1) % m]], 'plate', [(.5, .5), U(i), U(i + 1)])
        b.close(v0, f0, b.M.to_3x3() @ (Y * s))
    if d < 2:       # three paddles inside
        for k in range(3):
            a = tau * (k + .34) / 3; b.on(Matrix.Rotation(a, 4, 'Y')); b.loft([((0, y, 1.13), X * .10, Z * .005) if i == 0 else ((0, y, 1.08), X * .085 * q, Z * .085 * q) for i, (y, q) in enumerate(((-.30, 0), (-.27, .8), (.0, 1), (.29, .9)))][1:], 'metal', n_(8, d, 5)); b.M = b.stack.pop()
    # foam everywhere it should not be
    q = random.Random(4); F_ = []
    for a0, m, big in ((.55, 9, 1.), (2.35, 11, 1.15), (4.6, 8, .95)):
        for i in range(m):
            a = a0 + (i / (m - 1) - .5) * .95; s = 1 - abs(i / (m - 1) - .5) * 1.1; r = big * s * q.uniform(.105, .165); F_.append((V((sin(a) * (1.02 + q.uniform(-.07, .05)), -.40 - .035 * q.random(), cos(a) * (1.02 + q.uniform(-.07, .05)))), r * .82))
            if i % 2: F_.append((V((sin(a) * 1.0, -.29, cos(a) * 1.0)) * 1, r * .9))
    F_ = [(V((p.x, max(p.y, -.43), p.z)), r) for p, r in F_]
    F_ = [(p * 1 if (V((p.x, 0, p.z)).length + r) < RAD - .005 else V((p.x, 0, p.z)).normalized() * (RAD - .005 - r) + Y * p.y, r) for p, r in F_]
    if d == 0: bubbles(b, F_, d)
    elif d == 1: bubbles(b, F_[::2], d)
    elif d == 2: bubbles(b, [(p, r * 1.4) for p, r in F_[::5]], 2)
WHEEL = {'Coast': tire, 'Desert': wagon, 'Dam': drum}
def wheel(b, where, d, M): b.on(M); WHEEL[where](b, d); b.M = b.stack.pop()
# ---------------------------------------------------------------- what he wears, and the flag on his cap
CAPC = V((0, -.055, 1.575)); POLE0 = V((.02, .035, 1.865)); POLED = V((0, -.88, .47)).normalized()
def helix(b, p, dr, r, h, turns, wire, sw, seg=9, sides=5):
    M = aim(p, dr); n = int(turns * seg); b.on(M); b.tube([(r * cos(tau * i / seg), r * sin(tau * i / seg), h * i / n) for i in range(n + 1)], wire, sw, sides); b.M = b.stack.pop()
def flag(b, where, d):
    p = POLE0; q = POLED; top = p + q * .20
    if d < 2:
        b.lathe([(.075, -.02), (.070, .012), (.045, .022), (0, .024)], 'capdk', n_(12, d, 6), aim(p, q)); helix(b, p + q * .01, q, .040, .19, 4.5 if d == 0 else 3, .010 if d == 0 else .013, 'steel', 9 if d == 0 else 5, 4 if d == 0 else 3)
    else: b.tube([p - q * .03, top], .03, 'steel', 3, cap=False)
    end = top + q * .50; b.tube([top - q * .01, end], .016 if d < 2 else .024, 'capwhite', n_(7, d, 3)); d < 2 and b.ball(end + q * .02, .030, 'flagred', n_(9, d, 5), n_(6, d, 3))
    # the cloth, half towards his side and half against the wind, so that some of it shows from everywhere
    side = (X * .80 + q.cross(X) * -.60).normalized(); nrm = side.cross(q)
    if where == 'Dam':      # the one sock that every machine keeps, hung up to dry
        O = [(-.01, .02), (.155, .02), (.160, -.24), (.20, -.300), (.33, -.330), (.385, -.385), (.375, -.450), (.30, -.480), (.12, -.470), (.02, -.420), (-.015, -.330)] if d < 2 else [(-.01, .02), (.16, .02), (.17, -.28), (.38, -.36), (.32, -.48), (.02, -.44)]
        S2 = V((.02, 0, 0)); M = frame(-q, -side, -nrm, end - q * .02 + side * .01); b.prism(O, .075 if d < 2 else .06, 'flagA', 'sockA', .022 if d == 0 else 0, M, art=('flagA', -.02, -.49, .40, .03)); d < 2 and b.box((.035, .11, .10), 'woodlt', .006 if d == 0 else 0, M @ T((.03, .02, 0)), 1); return
    w, h = .50, .36; nu, nv = ((9, 3), (5, 1), (2, 1), (1, 1))[d]; lo = end - q * (h + .02)
    for s, art in ((1, 'flagA'), (-1, 'flagB')):
        v0, f0 = len(b.v), len(b.f); G = [[b.vt(lo + q * (h * j / nv) + side * (w * i / nu) + nrm * (.040 * sin(i / nu * 6.2 + j * .5) * (i / nu) ** .6 + s * .004) - q * .05 * (i / nu) ** 2) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv):
            for i in range(nu):
                u0, u1 = i / nu, (i + 1) / nu; u0, u1 = (u0, u1) if s > 0 else (1 - u0, 1 - u1); b.fc([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], art, [(u0, j / nv), (u1, j / nv), (u1, (j + 1) / nv), (u0, (j + 1) / nv)])
        b.close(v0, f0, nrm * -s if (side.cross(q)).dot(nrm) < 0 else nrm * s)
def clothes(b, where, d):
    b.bone = 'head'
    # swimming cap: tight, over the ears, with a strap under the chin
    pic = {'Coast': 'cap', 'Desert': 'cappic', 'Dam': 'cappic'}[where]; R3 = ((.309, .303, .300), (.312, .306, .303), (.342, .336, .325), (.362, .356, .335))[d]
    if where == 'Coast' and d < 2: k_ = lambda i, j: 'capwhite' if j in STRIPE[d] else 'cap'
    else: k_ = pic
    b.ball(CAPC + V((0, .008, .055)), R3, k_, n_(24, d, 6), n_(12, d, 4), rot=(-6 if d < 2 else 0, 0, 0), z0=.46, uv=(lambda u, v: (u, v)) if pic == 'cappic' else None)
    if d < 2: b.tube([(.306 * sin(t), -.047 - .300 * cos(t), 1.598 + .030 * cos(t)) for t in (tau * i / n_(24, d) for i in range(n_(24, d)))], .017, 'capdk', n_(6, d, 4), up=Z, closed=True)
    if where == 'Desert' and d < 3:       # a rodeo needs horns
        for s in (-1, 1): b.tube([(s * .235, -.03, 1.735), (s * .375, -.045, 1.765), (s * .455, -.09, 1.89)], [.066, .055, .008], ['paintwhite', 'capdk'] if d else ['paintwhite', 'paintwhite'], n_(9, d, 4), sm=3 if d == 0 else 0, up=Y)
    # eyebrows that ask for help
    if d < 3:
        for s in (-1, 1): b.tube([hp(s * x, y_, v) for x, y_, v in ((.13, -1.05, .815), (.30, -1.02, .845), (.52, -.93, .790), (.68, -.80, .700))], [(.018, .014), (.028, .020), (.026, .018), (.010, .008)], 'brow', n_(8, d, 4), up=Z, sm=2 if d == 0 else 0)
    # full cheeks, and he is trying to keep it that way
    if d == 0:
        for s in (-1, 1): b.ball((s * .176, -.262, 1.452), (.108, .100, .098), 'cheek', 16, 9)
    # heavy eyelids, not equally heavy
    if d < 2:
        for s, o_ in ((-1, .30), (1, .52)): b.lid(V((s * .100, -.288, 1.555)), (.088, .100), V((s * .26, -1, .06)), Z, 'sickdk', o_, 0, .78, n_(14, d, 8))
    # his number
    b.bone = 'chest'
    if d < 3: b.prism([(-.105, -.095), (.105, -.095), (.105, .095), (-.105, .095)], .008, 'bib', 'white', 0, frame(X, V((0, .20, .98)), V((0, -.98, -.10)), (0, -.183, 1.035)), art=('bib', -.105, -.095, .105, .095), back=d < 2)
    # knee pads
    for s, n in ((-1, 'R'), (1, 'L')):
        k = ARM.data.bones['calf.' + n].head_local; M = aim(k + V((s * .012, -.052, -.005)), (s * .16, -1, .05), Z); b.bone = 'calf.' + n
        if where == 'Dam' and d < 3:
            b.box((.150, .185, .050), 'pad', .012 if d == 0 else 0, M @ T((0, 0, .018)), 1); b.box((.150, .185, .022), 'paddk', .005 if d == 0 else 0, M @ T((0, 0, .052)), 1)
        elif d < 3:
            b.lathe([(.098, -.030), (.102, .005), (.080, .038), (.040, .055), (0, .058)] if d < 2 else [(.10, -.02), (.06, .05), (0, .055)], ['paddk', 'pad', 'pad', 'pad'] if d < 2 else 'pad', n_(14, d, 5), M @ T(s=(.88, 1.12, 1)), cap=False)
            if d == 0: b.lathe([(.040, .050), (.034, .062), (0, .064)], 'paddk', 10, M)
        else: b.box((.17, .19, .07), 'pad', 0, M, 1)
        if d < 2:
            for z in (-.052, .052): c = k + V((0, .004, z)); b.tube([c + V((.058 * cos(t), .060 * sin(t), 0)) for t in (tau * i / n_(12, d) for i in range(n_(12, d)))], [(.012, .007)] * n_(12, d), 'elastic', 4, up=Z, closed=True)
    if where == 'Desert' and d < 2:       # tied on, with what looked like enough rope
        for n in ('forearm.R', 'forearm.L', 'calf.R', 'calf.L'):
            q = ARM.data.bones[n]; v = (q.tail_local - q.head_local).normalized(); b.bone = n
            for t_ in (.66, .76, .86) if d == 0 else (.74,): b.ring((0, 0, 0), .062 if n[0] == 'c' else .053, .015 if d == 0 else .03, 'rope', n_(12, d, 6), 5 if d == 0 else 4, M=aim(q.head_local.lerp(q.tail_local, t_ - (.12 if n[0] == 'c' else 0)), v))
        b.bone = 'spine'
        for k, z in enumerate((.848, .884, .918) if d == 0 else (.884,)): b.tube([(.182 * sin(t), -.012 - .172 * cos(t), z + .012 * sin(t * 2 + k)) for t in (tau * i / n_(20, d) for i in range(n_(20, d)))], .018 if d == 0 else .045, 'rope', 6 if d == 0 else 4, up=Z, closed=True)
STRIPE = ((23, 0, 11, 12), (13, 0, 6, 7))
def dizzy(d):
    """spirals that the game shows over his eyes while he lies there"""
    b = B(); b.bone = 'head'
    for s in (-1, 1): b.eye(V((s * .104, -.336, 1.545)), (.104, .122), V((s * .24, -1, .04)), art='dizzy', n=(14, 10, 6)[d], flat=.42, rim='ink' if d == 0 else None, span=1.0 * s if 0 else 1.0)
    return b.make('surfer-tire-dizzy_LOD%d' % d, None, rig=ARM, sharp=60)
def roller(where, d):
    b = B(); clothes(b, where, d); b.bone = 'head'; flag(b, where, d); b.bone = 'board'; wheel(b, where, d, Matrix.Translation(HUB)); g = b.make('g', None, rig=ARM, sharp=48)
    return one('surfer-tire_LOD%d' % d, [person(d), g])
def loose_wheel(where, d):
    """the wheel alone, without a skeleton. Its origin is its middle, and it rolls towards -Y like he does"""
    b = B(); wheel(b, where, d, Matrix.Rotation(pi / 2, 4, 'Z')); return b.make('tire_loose_LOD%d' % d, None, sharp=48)
