"""The two of them and their shirt. Needs base.py.
Everything about the shirt is worked out in the PAIR's space: the middle between them is x = 0, the left twin stands at x = +0.5, the right one at x = -0.5, both look along -Y.
The left twin is the tall one with the snorkel and the board. The right one is the short one with the ice cream on the head."""
import numpy as np
from regions import PRINT
HALF = .5                                   # half the distance between the two
SIDE = {'left': 1, 'right': -1}
INNER = {'left': 'R', 'right': 'L'}         # the arm inside the shirt. It has no mesh, its three bones move the edge in the middle
TOP, MID, HEM = 1.13, .78, .42              # heights of the edge in the middle where these three bones hold it
SEAM = (('upperarm.', TOP), ('forearm.', MID), ('hand.', HEM))


# ------------------------------------------------------------------ bodies
def head_map(who):
    """Same head, pulled long or pressed wide. Skull is 1.235 to 1.77 high."""
    if who == 'left': return lambda p: V((p.x * .93, (p.y + .095) * .95 - .095, 1.235 + (p.z - 1.235) * 1.12 + .155))
    return lambda p: V((p.x * 1.17, (p.y + .095) * 1.06 - .095, 1.235 + (p.z - 1.235) * .95 - .045))



IRIS = {}
def far_bits(b, who, where, d):
    """What thinning would lose, but what you still see from far away: where they look, the nose, and the end of the snorkel."""
    b.bone = 'head'
    for c, n, r in IRIS[who][:2]: b.disc(c + n.normalized() * (.012 if d == 2 else .03), n, r * 1.05, 'ink', 7 - d)
    if d == 2: b.ball(head_map(who)(V((0, -.415, 1.475))), .045, 'tip' if where == 'Coast' else 'skin', 4, 3)
    if who == 'left' and where != 'Dam': b.tube([(.337, -.095, 2.37), (.309, -.075, 2.64)], .085, 'tip', 4, ends=True)


def person(who, where):
    """Body from the crowd without hair, without what the shirt hides, with half-shut eyes that look away from the other one."""
    ob = body('finn', 'look1', ('deck', 'rail', 'fin', 'hair', 'metal', 'band'), 0); me = ob.data; names = [g.name for g in ob.vertex_groups]
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active; uv = bm.loops.layers.uv.active; s = SIDE[who]; inner = INNER[who]; outer = 'L' if inner == 'R' else 'R'; hm = head_map(who); gone = []; cut = []
    for g in islands(bm):
        w = {}
        for v in g:
            for i, q in v[dl].items(): w[names[i]] = w.get(names[i], 0) + q
        main = max(w, key=w.get); lo = V([min(v.co[k] for v in g) for k in range(3)]); hi = V([max(v.co[k] for v in g) for k in range(3)]); c = (lo + hi) / 2; loop = g[0].link_loops[0][uv].uv; tx, ty = loop.x * 2048, (1 - loop.y) * 2048
        if main.endswith('.' + inner) and main.split('.')[0] in ('clavicle', 'upperarm', 'forearm', 'hand'): gone += g; continue
        if main in ('chest', 'spine') or (main == 'pelvis' and hi.z - lo.z < .12): gone += g; continue           # chest and the cord of the shorts
        if main == 'head' and lo.z > 1.85: gone += g; continue                                                     # what held the top knot
        if main == 'head' and len(g) == 34 and hi.z - lo.z < .05: gone += g; continue                              # ear ring
        if where == 'Dam' and main.startswith('foot'): gone += g; continue                                         # boots instead
        if main == 'head':
            iris = len(g) == 64; brow = len(g) == 40 and lo.z > 1.55
            if iris:                                                                                              # look away from the other one, a bit up: hmpf
                e = V((copysign(.105, c.x), -.285, 1.54)); M = Matrix.Translation(e) @ E3(-3, 0, s * 17).to_4x4() @ Matrix.Translation(-e)
                for v in g: v.co = M @ v.co
                m = sum((v.co for v in g), V((0, 0, 0))) / len(g); IRIS.setdefault(who, []).append((hm(m), hm(m + (m - e).normalized() * .05) - hm(m), (hi.z - lo.z) / 2))
            if brow:                                                                                              # inner ends down
                q = 1 if c.x > 0 else -1; M = Matrix.Translation(c + V((0, 0, -.012))) @ E3(0, -q * 13, 0).to_4x4() @ Matrix.Translation(-c)
                for v in g: v.co = M @ v.co
        if main.startswith(('upperarm', 'forearm')) and len(g) > 60:
            cut += [v for v in g if s * v.co.x < (.33 if who == 'left' else .30) and v.co.z > 1.0]; continue                                # shoulder, under the cloth
        if main == 'hand.R' and who == 'right' and c.z > 1.2:
            # one finger to point with. The little finger goes in, the first one comes out
            if hi.z > 1.34: gone += g; continue
            if len(g) == 48 and c.x > -.45: gone += g; continue
        if main.startswith(('calf', 'thigh')):
            k = .86 if who == 'left' else 1.22; b = ARM.data.bones
            for v in g:
                n = names[max(v[dl].items(), key=lambda a: a[1])[0]]
                if n not in b or not n.startswith(('calf', 'thigh')): continue
                h, t = b[n].head_local, b[n].tail_local; d = (t - h).normalized(); p = h + d * (v.co - h).dot(d); v.co = p + (v.co - p) * k
    rim = {e.other_vert(v) for v in cut for e in v.link_edges} - set(cut)
    bmesh.ops.delete(bm, geom=gone + cut, context='VERTS')
    for f in bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and e.verts[0] in rim and e.verts[1] in rim], sides=40)['faces']:      # and closed again, because a wide sleeve shows it
        f.smooth = True; f.normal_update()
        if f.normal.x * s > 0: f.normal_flip()
        for l in f.loops: l[uv].uv = next(q[uv].uv.copy() for q in l.vert.link_loops if q.face is not f)
    for v in bm.verts:
        w = {names[i]: q for i, q in v[dl].items()}; k = w.get('head', 0); n = w.get('neck', 0)
        if k > .5: v.co = hm(v.co)
        elif n + k > 0 or v.co.z > 1.2 and abs(v.co.x) < .135 and abs(v.co.y) < .25 and not any(q.startswith(('upper', 'fore', 'hand', 'clav')) for q in w):
            t = smoothstep(1.14, 1.33, v.co.z); q = hm(v.co); q.x = v.co.x * (.9 if who == 'left' else 1.1); q.y = v.co.y; v.co = v.co.lerp(q, t)
    bm.to_mesh(me); bm.free(); return ob


def lids(b, who):
    """Half-shut, unimpressed."""
    b.bone = 'head'
    for s in (-1, 1): b.lid(V((s * .1055, -.302, 1.541)), .078, (s * .13, -1, .02), Z, 'skin', .36, s * 9, .95, 14)


CROWN = V((0, -.092, 1.50))
def bowl(b, d, hm):
    """The same haircut for both. Somebody at home owns a bowl."""
    b.bone = 'head'; v0 = len(b.v); n = 22
    # helmet under the strands
    b.ball(CROWN, (.292, .264, .300), 'hairdk', 20, 9, z0=.55)
    for i in range(v0, len(b.v)):      # behind the forehead, otherwise its rim is a dark stripe above the eyes
        p = b.v[i]; k = smoothstep(-.02, -.12, p.y - CROWN.y) * smoothstep(1.76, 1.70, p.z); b.v[i] = V((p.x * (1 - .16 * k), CROWN.y + (p.y - CROWN.y) * (1 - .16 * k), p.z))
    for i in range(n):
        a = tau * i / n; f = cos(a); low = 1.40 + .05 * smoothstep(-.9, -.1, f) + .265 * smoothstep(.30, .62, f) + .010 * (i % 3)      # short above the brows, long at the back
        c, q = sin(a), -cos(a); rim = low; P = []
        for t in (.0, .30, .62, .86, 1.0):
            z = 1.812 - (1.812 - rim) * t ** 1.45; h = min(1, max(0, (z - CROWN.z) / .312)); r = sqrt(max(0, 1 - h * h)); r = max(r, .06 + .16 * t); P.append(V((c * .300 * r, CROWN.y + q * .276 * r, z)))
        P[-1] += V((c, q, 0)) * .004
        wide = tau * .30 / n * .74; b.tube(P, [(wide * .42, .030), (wide * .92, .030), (wide * 1.02, .028), (wide * .95, .024), (wide * .45, .010)], 'hairlt' if i % 2 else 'hairdk', 6, up=V((c, q, .4)), sm=2, cap=True)
    # the one strand no comb has ever beaten
    b.tube([(0, -.06, 1.79), (.015, -.05, 1.87), (.055, -.055, 1.925), (.10, -.07, 1.915)], [(.030, .024), (.028, .022), (.018, .015), (.003, .003)], 'hairlt', 6, sm=2)
    for i in range(v0, len(b.v)): b.v[i] = hm(b.v[i])


def snorkel(b, where):
    """The tall one is ready to dive. There is no water anywhere near him."""
    b.bone = 'head'; hm = head_map('left'); v0 = len(b.v)
    # mask, pushed up on the forehead
    M = aim((0, -.345, 1.775), (0, -1, .42), Z); b.on(M @ T(s=(1.0, 1, 1)))
    P = [(.200 * copysign(abs(cos(a)) ** .62, cos(a)), .088 * copysign(abs(sin(a)) ** .7, sin(a)) - .022 * exp(-(cos(a) / .22) ** 2) * (sin(a) < 0) * -1, 0) for a in (tau * (i + .5) / 24 for i in range(24))]
    b.tube([V(p) + Z * -.035 for p in P], .024, 'mask', 6, closed=True, up=Z); b.tube([V(p) + Z * .012 for p in P], .027, 'mask', 7, closed=True, up=Z)
    b.prism([(p[0] * .96, p[1] * .96) for p in P], .02, 'glass', 'mask', 0, T((0, 0, .008)))
    b.box((.09, .012, .010), 'white', 0, T((-.10, .025, .024), (0, 0, 28)), 1); b.M = b.stack.pop()
    # strap around the head
    b.tube([(.306 * sin(t), -.095 - .290 * cos(t), 1.735 - .10 * (1 - cos(t)) / 2) for t in [radians(38 + 284 * i / 16) for i in range(17)]], [(.008, .026)] * 17, 'tipdk', 5, up=Z)
    for i in range(v0, len(b.v)): b.v[i] = hm(b.v[i])
    # the tube: from the side of the mask far up, with a cap that floats. It is the longest thing in the crowd's hair
    s = 1; P = [(s * .06, -.395, 1.560), (s * .20, -.40, 1.545), (s * .315, -.33, 1.60), (s * .345, -.20, 1.78), (s * .350, -.13, 2.05), (s * .345, -.10, 2.36), (s * .315, -.08, 2.56)]
    b.tube(P, [.026, .033, .044, .050, .054, .054, .054], ['tipdk', 'tipdk', 'tube', 'tube', 'tube', 'tube', 'tube'], 12, sm=3)
    M = aim(P[-1], V((-.12, .10, 1)), X); b.lathe([(.060, -.17), (.066, -.16), (.066, -.06), (.058, -.05)], 'tip', 16, M, cap=False)
    b.lathe([(.070, -.03), (.088, -.01), (.092, .09), (.074, .13), (.0, .135)], 'tip', 16, M)
    b.box((.07, .05, .07), 'tipdk', .01, T((.330, -.215, 1.86)), 1)
    if where == 'Dam':      # out of the lake, and it came with a passenger
        b.on(aim(V(P[-1]) + V((-.012, .01, .165)), (-.05, .05, 1), Y) @ T(r=(0, 0, 18), s=1.18)); b.ball((0, .015, .060), (.105, .135, .078), 'tube', 14, 8); b.tube([(0, .12, .085), (0, .17, .135), (0, .185, .165)], [.045, .028, .004], 'tube', 7, sm=2)
        b.ball((0, -.070, .165), .078, 'tube', 14, 8); b.ball((0, -.155, .152), (.038, .045, .015), 'beak', 9, 5)
        for q in (-1, 1): b.ball((q * .034, -.132, .190), (.013, .010, .017), 'ink', 7, 5); b.ball((q * .098, .035, .065), (.022, .070, .042), 'tube', 9, 6, rot=(-12, 0, q * 8))
        b.M = b.stack.pop()


def ice_cream(b, where):
    """The short one had an ice cream. The other one says it was an accident."""
    b.bone = 'head'; hm = head_map('right'); C = V((0, -.09, 1.50)); v0 = len(b.v)
    # it runs down over the hair in uneven drips
    n = 11; q = random.Random(3)
    b.ball((0, -.085, 1.735), (.262, .245, .150), 'scoop', 20, 8, z0=.42)
    for i in range(n):
        a = tau * i / n + .1; c, e = sin(a), -cos(a); low = (1.60, 1.72, 1.55, 1.66, 1.58, 1.70, 1.52, 1.64, 1.72, 1.57, 1.69)[i]; P = []
        if e < -.75: low = max(low, 1.70)
        for t in (0, .5, .85, 1.0): z = 1.80 - (1.80 - low) * t; r = sqrt(max(.05, 1 - ((z - 1.50) / .335) ** 2)) if z > 1.5 else 1; P.append(V((c * .325 * r, -.092 + e * .300 * r, z)))
        w = q.uniform(.040, .058); b.tube(P, [(w * 1.3, .030), (w, .036), (w * .95, .042), (w * 1.1, .050)], 'scoop', 7, up=V((c, e, .3)), sm=2, ends=True)
    for i in range(v0, len(b.v)): b.v[i] = hm(b.v[i])
    top = hm(V((0, -.085, 1.80)))
    if where != 'Dam':
        # the scoop is still round on top, then the wafer, upside down like a party hat
        b.on(T(top, (6, -11, 0))); b.ball((0, 0, .03), (.245, .235, .185), 'scoop', 20, 10); b.tube([(.222 * cos(t), .215 * sin(t), .055 + .012 * sin(5 * t)) for t in (tau * i / 24 for i in range(24))], .034, 'scoopdk', 6, closed=True, up=Z)
        b.lathe([(.205, .115), (.222, .125), (.222, .165), (.196, .180)], 'cone', 18, cap=False); b.lathe([(.200, .17), (.150, .34), (.085, .54), (.018, .72), (0, .728)], 'waffle', 18, uv=lambda u, v: (u * 1.0, v))
        r = random.Random(9)
        for i in range(16):
            a, z = r.uniform(0, tau), r.uniform(-.02, .10); k = sqrt(1 - ((z - .03) / .2) ** 2); p = V((.243 * k * cos(a), .233 * k * sin(a), z)); t = V((-sin(a), cos(a), r.uniform(-1, 1))).normalized() * .026; b.tube([p - t, p + t], .011, ('sprinkA', 'sprinkB', 'sprinkC')[i % 3], 5, ends=True)
        b.M = b.stack.pop()
    else:
        # at the dam it was his lunch: spaghetti, a bowl for a hat, and one meatball that made it
        b.on(T(top, (6, -10, 0)))
        for i in range(7): z = -.02 + .022 * (i % 3); b.tube([((.235 - .012 * (i % 4)) * cos(t) + .01 * sin(3 * t + i), (.225 - .012 * (i % 4)) * sin(t), z + .022 * sin(2 * t + i * 1.9)) for t in (tau * k / 18 for k in range(18))], .024, 'scoop' if i % 2 else 'scoopdk', 5, closed=True, up=Z)
        b.lathe([(.265, .03), (.285, .035), (.280, .055), (.262, .16), (.205, .255), (.115, .300), (.110, .325), (.085, .325), (.08, .305), (0, .305)], 'waffle', 22, uv=lambda u, v: (u, 1 - v)); b.lathe([(.262, .035), (.20, .12), (0, .13)], 'sauce', 18, cap=False)
        b.ball((.03, -.255, -.015), .070, 'meat', 11, 8); b.ball((.03, -.262, .018), (.060, .055, .048), 'sauce', 11, 6); b.tube([(.07, -.27, .03), (.085, -.30, -.05), (.08, -.295, -.10)], [.022, .018, .020], 'sauce', 6, sm=2, ends=True); b.M = b.stack.pop()


def boots(b, who):
    for s, n in ((-1, 'R'), (1, 'L')):
        f = ARM.data.bones['foot.' + n]; h, t = f.head_local, f.tail_local; dr = V((t.x - h.x, t.y - h.y, 0)).normalized(); up = h + V((0, 0, .24)); knee = (ARM.data.bones['calf.' + n].head_local - h).normalized(); k = .92 if who == 'left' else 1.10
        b.tube([h + V((0, .012, .02)), h + knee * .07, h + knee * .17, h + knee * .205], [.092 * k, .090 * k, .106 * k, .112 * k], 'boot', 12, ws=[{'foot.' + n: 1}, {'foot.' + n: .4, 'calf.' + n: .6}, 'calf.' + n, 'calf.' + n], cap=False)
        b.bone = 'calf.' + n; b.tube([h + knee * .195 + (q := knee.orthogonal().normalized() * .112 * k * 0) + (Matrix.Rotation(a, 3, knee) @ knee.orthogonal().normalized()) * .112 * k for a in (tau * i / 14 for i in range(14))], .016, 'bootsole', 5, closed=True, up=knee)
        b.disc(h + knee * .180, knee, .108 * k, 'inside', 12)
        b.bone = 'foot.' + n; c = h + dr * .10; c.z = .088; M = aim(c, Z, dr); b.on(M); b.ball((0, 0, 0), (.100 * k, .185, .085), 'boot', 14, 8, k=.8); b.prism([(.104 * k * copysign(abs(cos(a)) ** .75, cos(a)), .194 * sin(a)) for a in (tau * i / 16 for i in range(16))], .034, 'bootsole', 'bootsole', .006, T((0, 0, -.071))); b.M = b.stack.pop()


def finger(b):
    b.bone = 'hand.R'; b.tube([(-.440, -.405, 1.235), (-.437, -.425, 1.315), (-.434, -.418, 1.405), (-.434, -.402, 1.465)], [.038, .036, .034, .031], 'skin', 9, sm=2, ends=True); b.tube([(-.560, -.405, 1.235), (-.557, -.470, 1.262), (-.548, -.490, 1.215), (-.540, -.455, 1.185)], [.030, .031, .030, .026], 'skin', 8, sm=2, ends=True)


# ------------------------------------------------------------------ the shirt
NECK = {1: (.50, .185, .155), -1: (-.50, .200, .160)}             # middle, half width, half depth of each neck hole
def outer_x(s, z):  return s * ((.905 if s > 0 else .955) + (.045 if s > 0 else .06) * smoothstep(.95, .42, z) - .115 * smoothstep(.98, 1.24, z))
def ridge(x):
    """Height of the shoulder line. It hangs through between them."""
    a = abs(x); up = 1.245 if x > 0 else 1.215; return TOP + (up - TOP) * smoothstep(.02, .37, a) - (up - 1.165) * smoothstep(.62, .92, a)
def depth(x, z, front):
    """How far the cloth stands away from the middle plane."""
    s = 1 if x > 0 else -1; a = abs(x); near = exp(-((a - .5) / .235) ** 2); low = smoothstep(1.0, .45, z)
    d = .125 + near * (.115 + (.03 if front else .02)) + .035 * low
    if s < 0: d += near * (.145 if front else .06) * exp(-((z - .77) / .20) ** 2)                   # the short one likes ice cream
    if front: d += BELL * smoothstep(.85, .45, z) * exp(-((a - .5) / .30) ** 2)                      # room for the knees
    d += .011 * sin(a * 30 + 1.0) * low + .012 * (1 - near) * sin((z + .9 * a * a) * 30) * smoothstep(.65, .85, z)
    return d
FRONT, BELL = .60, .06                  # how much the front follows the knees, and how far it stands away from them. More of the first folds the cloth up
GRID = ((13, 12, 14, 7), (8, 7, 9, 4), (5, 4, 6, 0), (3, 2, 4, 0))   # columns, rows below the ridge, points around a sleeve, rows of the inside
def cloth_half(s, d):
    """One half in pair space. Returns points, faces with their picture, and for each point its weights. The points at x = 0 only depend on height and side, so both halves get the same ones."""
    nx, nz, ns, ni = GRID[d]; P, F, W = [], [], []; bn = lambda n, k: n + ('L' if s > 0 else 'R') if k else n + ('R' if s > 0 else 'L')     # k: outer
    legs = lambda x: smoothstep(-.13, .13, s * x - HALF)                                             # 0 inner leg, 1 outer leg
    def weights(x, y, z, seam):
        e = smoothstep(.36 - .10 * smoothstep(.90, .60, z), .0, abs(x)) if not seam else 1; w = {}
        if e > 0:
            q = (z - MID) / (TOP - MID) if z > MID else (z - MID) / (HEM - MID); q = max(0, min(1, q)); a, c = ('forearm.', 'upperarm.') if z > MID else ('forearm.', 'hand.'); i = 'R' if s > 0 else 'L'
            w[a + i] = e * (1 - q); w[c + i] = e * q
        r = 1 - e
        if r > 0:
            if z > 1.0: t = smoothstep(1.0, 1.10, z); w['chest'] = r * t; w['spine'] = r * (1 - t)
            elif z > .80: t = smoothstep(.80, .98, z); w['spine'] = r * t; w['pelvis'] = r * (1 - t)
            else:
                t = smoothstep(.90, .55, z) * (FRONT if y < 0 else .50); g = legs(x); g = 0 if g < .12 else 1 if g > .88 else g      # in front the cloth lies on the knees
                w['pelvis'] = r * (1 - t); w[bn('thigh.', 0)] = r * t * (1 - g); w[bn('thigh.', 1)] = r * t * g
        return {k: v for k, v in w.items() if v > .004}
    def add(x, y, z, seam=False, w=None): P.append(V((x, y, z))); W.append(w or weights(x, y, z, seam)); return len(P) - 1
    c, rx, ry = NECK[s]; pu = lambda p, f: ((p.x - PRINT[0]) / 2 if f else (PRINT[2] - p.x) / 2, (p.z - PRINT[1]))
    # columns run from the middle to the outside. Two of them stand exactly at the edges of the neck hole
    U = [0, .16, .26, .315, .37, .435, .50, .565, .63, .69, .77, .845, .90, 1.0] if d == 0 else [0, .17, .315, .41, .50, .59, .685, .80, 1.0] if d == 1 else [0, .315, .50, .685, .82, 1] if d == 2 else [0, .315, .685, 1]
    neck = [i for i, u in enumerate(U) if .3 < u < .7]; i0, i1 = neck[0], neck[-1]
    if d == 0: i0, i1 = 3, 9
    H = {}
    for f in (1, 0):
        sg = -1 if f else 1
        for i, u in enumerate(U):
            for j in range(nz + 1):
                t = j / nz; z1 = ridge(s * u if u < 1 else s * .9); zz = HEM + (z1 - HEM) * t; edge = min(1, sqrt(max(0, 1 - max(0, (u - .60) / .40) ** 2.6)))
                x = 0 if i == 0 else (s * u if u <= .69 else s * (.69 + (abs(outer_x(s, zz)) - .69) * (u - .69) / .31)); k = max(0, (zz - (z1 - .16)) / .16); over = sqrt(max(0, 1 - k ** 2.2)); y = sg * depth(x if i else s * 1e-6, zz, f) * over * edge
                if i == 0: y = sg * (.125 + .035 * smoothstep(1.0, .45, zz) + .010 * sin(zz * 30) * smoothstep(.65, .85, zz)) * over
                y -= .035 + .03 * smoothstep(1.0, 1.2, zz)
                if i0 < i < i1 and j == nz:                                                        # rim of the neck hole
                    a = pi * (i - i0) / (i1 - i0); x = s * (abs(c) - rx * cos(a)); y = -.075 + sg * ry * sin(a); zz = 1.235 - .035 * (f == 1) * sin(a) + .02 * (f == 0) * sin(a) - (.0 if s > 0 else .02)
                key = (i, j, f)
                if j == nz and not i0 < i < i1 and not f: H[key] = H[i, j, 1]; continue             # front and back meet on the shoulder
                if i == len(U) - 1 and not f: H[key] = H[i, j, 1]; continue                         # and at the side
                H[key] = add(x, y, zz, i == 0)
        for i in range(len(U) - 1):
            for j in range(nz):
                q = [H[i, j, f], H[i + 1, j, f], H[i + 1, j + 1, f], H[i, j + 1, f]]; q2 = []
                for v in q:
                    if v not in q2: q2.append(v)
                if len(q2) < 3: continue
                flip = (s > 0) != bool(f); q2 = q2 if not flip else q2[::-1]
                F.append((q2, 'print', [pu(P[v], f) for v in q2]))
    # inside: a dark lining and a ceiling, so nobody looks through the shirt from below when a knee lifts it
    if d < 3:
        J = {0: (0, 1, 2, 3, 4), 1: (0, 1, 2, 3), 2: (0, 1, 2)}[d]; rows = []; inset = (.032, .040, .060)[d]
        for j in J:
            loop = [H[i, j, 1] for i in range(len(U))] + [H[i, j, 0] for i in range(len(U) - 2, -1, -1)]
            if j == 0: rows.append(loop); continue
            A = []
            for v in loop: p = P[v]; A.append(add(p.x * (1 if p.x == 0 else .965), p.y + (inset if p.y < -.035 else -inset), p.z, p.x == 0, W[v]))
            rows.append(A)
        def face(q): q = [v for k, v in enumerate(q) if v not in q[:k]]; len(q) > 2 and F.append((q if s > 0 else q[::-1], 'inside', None))
        n = len(U)
        for A, C in zip(rows, rows[1:]):
            for a in range(len(A) - 1): face([A[a], C[a], C[a + 1], A[a + 1]])
        A = rows[-1]
        for a in range(n - 1): face([A[a], A[2 * n - 2 - a], A[2 * n - 3 - a], A[a + 1]])
    else:      # far away the inside of the back is enough
        for i in range(len(U) - 1):
            for j in (0,):                                                     # only the lowest row
                q = list(dict.fromkeys((H[i, j, 0], H[i + 1, j, 0], H[i + 1, j + 1, 0], H[i, j + 1, 0])))
                if len(q) > 2: q = [add(P[v].x * .97, P[v].y - (.03 if P[v].x else 0), P[v].z, P[v].x == 0, W[v]) for v in q]; F.append((q if s > 0 else q[::-1], 'inside', None))
    return P, F, W


def collar(b, s, d):
    c, rx, ry = NECK[s]; n = (24, 16, 8, 6)[d]; b.bone = 'chest'; o = 0 if s > 0 else -.02; q = []
    for i in range(n): a = tau * i / n; q.append(V((c - s * rx * cos(a) * 1.0, -.075 - ry * sin(a), 1.240 + o - (.035 * max(0, sin(a)) - .02 * max(0, -sin(a))))))
    b.tube(q, [(.036, .024)] * n if d < 2 else [.034] * n, 'rib' if d < 2 else 'cloth', (8, 5, 4, 3)[d], up=Z, closed=True, uv=(lambda u, v: (1 - abs(v * 4 % 2 - 1), u)) if d < 2 else None)
    # dark inside the neck hole
    if d < 3: b.disc((c, -.075, 1.226 + o), (0, 0, 1), (rx * 1.03, ry * 1.03), 'inside', n)


def sleeve(b, s, d):
    """Far too big, and only on the outside."""
    n = GRID[d][2]; o = 'L' if s > 0 else 'R'; bo = ARM.data.bones; S = bo['upperarm.' + o].head_local + V((s * HALF, 0, 0)); E = bo['upperarm.' + o].tail_local + V((s * HALF, 0, 0)); dr = (E - S).normalized()
    out = (dr + V((s * .55, 0, 0))).normalized(); a0 = V((s * .725, -.055, 1.085)); L = [a0 - V((s * .06, 0, -.02)), a0 + out * .06, a0 + out * .15, a0 + out * .240, a0 + out * .255]; r = [(.095, .085), (.150, .135), (.180, .170), (.200, .194), (.182, .176)]
    ws = [{'chest': .7, 'clavicle.' + o: .3}, {'clavicle.' + o: .45, 'upperarm.' + o: .55}, 'upperarm.' + o, 'upperarm.' + o, 'upperarm.' + o]; sw = ['sleeve', 'sleeve', 'sleeve', 'inside']
    if d == 0: L.append(a0 + out * .18); r.append((.160, .155)); ws.append('upperarm.' + o); sw.append('inside')
    if d >= 2: L, r, ws, sw = [L[k] for k in (0, 2, 3)], [r[k] for k in (0, 2, 3)], [ws[k] for k in (0, 2, 3)], ['sleeve', 'sleeve']
    L.append(a0 + out * .125); r.append((.02, .02)); ws.append('upperarm.' + o); sw.append('inside')
    N = len(L) - 1; rows = []
    y = V((0, 1, 0)); w_ = y - out * y.dot(out); w_.normalize(); u = w_.cross(out)
    for p, (a, c) in zip(L, r): rows.append((p, u * a, w_ * c))
    b.loft(rows, sw, n, False, 1, ws, (lambda u_, v_: (u_, min(1, v_ * N / 3) if d < 2 else v_)) if d < 3 else None)


def shirt_parts(where, d):
    """Both halves of the shirt at one distance, in the space of each twin, with the smooth normals of the whole shirt along the edge."""
    out = {}; norm = {}
    for who, s in SIDE.items():
        P, F, W = cloth_half(s, d); b = B(); b.v = P; b.w = W
        for i, reg, uv in F: b.fc(i, reg, uv)
        for k, (reg, uv) in enumerate(b.uv):
            if uv is None: b.uv[k][1] = [(.1 + .8 * (P[i].x * s), .5 + P[i].y) for i in b.f[k]]
        # the edge: add up what the faces of both halves say
        for f, (reg, _) in zip(b.f, b.uv):
            q = [P[i] for i in f]; n = sum(((q[k] - q[0]).cross(q[k + 1] - q[0]) for k in range(1, len(q) - 1)), V((0, 0, 0)))
            for i in f:
                if P[i].x == 0: k = (round(P[i].y, 5), round(P[i].z, 5), reg == 'inside'); norm[k] = norm.get(k, V((0, 0, 0))) + n
        collar(b, s, d); sleeve(b, s, d)
        off = V((-s * HALF, 0, 0)); b.v = [p + off for p in b.v]; out[who] = b
    return out, {k: v.normalized() for k, v in norm.items() if v.length > 0}


def fix_edge(ob, who, norm):
    """Gives the points on the edge the normals of the whole shirt, so that no line shows in the middle."""
    me = ob.data; x = -SIDE[who] * HALF; N = [V(c.vector) for c in me.corner_normals]; hit = 0; reg = REG['inside']; U = me.uv_layers[0].data
    for l in me.loops:
        p = me.vertices[l.vertex_index].co
        if abs(p.x - x) > 1e-4: continue
        u, v = U[l.index].uv.x * 2048, (1 - U[l.index].uv.y) * 2048; dark = reg[0] <= u <= reg[0] + reg[2] and reg[1] <= v <= reg[1] + reg[3]; k = (round(p.y, 5), round(p.z, 5), dark)
        q = norm.get(k) or min(((V((0, a[0] - p.y, a[1] - p.z)).length, n) for a, n in norm.items() if a[2] == dark), key=lambda a: a[0], default=(9, None))[1]
        if q: N[l.index] = q; hit += 1
    me.normals_split_custom_set(N); return hit


# ------------------------------------------------------------------ everything together
SHARE = (None, 3900, 1330, 500)       # triangles for everything that is not shirt, per distance
def crowd_board(d):
    """body() drops the board on purpose, so fetch it here."""
    src = bpy.data.objects['surfer-finn_LOD%d' % d]; me = src.data.copy(); ob = bpy.data.objects.new('board', me); COL.objects.link(ob); ob.parent = ARM
    for g in src.vertex_groups: ob.vertex_groups.new(name=g.name)
    gi = ob.vertex_groups['board'].index; TX, TY = TILE['finn']; X0, Y0, _, _ = REG['look1']; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active; dl = bm.verts.layers.deform.active
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v[dl].get(gi, 0) > .5 for v in f.verts)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for f in bm.faces:
        for l in f.loops: l[uv].uv = ((X0 + (l[uv].uv.x * 4096 - TX) / 2) / 2048, 1 - (Y0 + ((1 - l[uv].uv.y) * 4096 - TY) / 2) / 2048)
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(MAT['paint']); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.uv_layers[0].name = 'UVMap'; m = ob.modifiers.new('Rig', 'ARMATURE'); m.object = ARM; return ob


def twins(where='Coast', levels=(0, 1, 2, 3)):
    """All meshes: twin-left_LOD0 to 3 and twin-right_LOD0 to 3."""
    near = {}; out = []
    for who in SIDE:
        p = person(who, where); b = B(); lids_ = B(); lids(lids_, who); hm = head_map(who); lids_.v = [hm(v) for v in lids_.v]
        for q in (lids_,):
            n = len(b.v); b.v += q.v; b.w += q.w; b.f += [[i + n for i in f] for f in q.f]; b.uv += q.uv; b.mi += q.mi
        bowl(b, 0, hm); (snorkel if who == 'left' else ice_cream)(b, where)
        if where == 'Dam': boots(b, who)
        if who == 'right': finger(b)
        near[who] = one('near', [p, b.make('gear', None, rig=ARM, sharp=50)])
    for d in levels:
        parts, norm = shirt_parts(where, d)
        for who in SIDE:
            if d == 0: base_ = near[who].copy(); base_.data = near[who].data.copy(); COL.objects.link(base_)
            else:
                extra = tris(crowd_board(d)) if who == 'left' else 0; bpy.data.objects.remove(bpy.data.objects['board'], do_unlink=True) if who == 'left' else None
                base_ = lighter(near[who], d, SHARE[d]); base_.hide_set(False)
                if d > 1: far = B(); far_bits(far, who, where, d); base_ = one('far', [base_, far.make('far', None, rig=ARM, sharp=50)])
            bits = [base_, parts[who].make('shirt', None, rig=ARM, sharp=180)] + ([crowd_board(d)] if who == 'left' else [])
            name = 'twin-%s_LOD%d' % (who, d); o = one(name, bits)
            for v in o.data.vertices:
                g = sorted(((a.weight, a.group) for a in v.groups if a.weight > 0), reverse=True); t = sum(w for w, _ in g[:4]) or 1
                for w, i in g[4:]: o.vertex_groups[i].remove([v.index])
                for w, i in g[:4]: o.vertex_groups[i].add([v.index], w / t, 'REPLACE')
            fix_edge(o, who, norm); out.append(o)
    for o in near.values(): bpy.data.objects.remove(o)
    return out
