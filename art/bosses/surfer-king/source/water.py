"""The ultimate wave: a throne of water. Its own material, so the game can let the pattern run up the face (V counts upwards along the flow, one repeat is 6 m)."""
from base import *
import king as KK
SIZE = {0: 1., 1: .82, 2: .64}      # how much of the wall is left in each damage step


def water_material():
    m = bpy.data.materials.new('King water'); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; f = os.path.join(kit.MAPS, 'king-water.png')
    t = nt.nodes.new('ShaderNodeTexImage'); t.location = (-700, 200); t.image = bpy.data.images.load(f) if os.path.exists(f) else bpy.data.images.new('king-water', 8, 8); c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Depth'; c.location = (-700, -100); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.location = (-350, 150)
    nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(c.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .16; m.diffuse_color = rgb('2f9bef'); m['glow'] = 1; m['water'] = 1; return m      # 'glow' keeps it out of the shared atlas


class Water:
    """Grid pieces with their own flow coordinates and depth colours."""
    def __init__(s): s.v, s.f, s.uv, s.c = [], [], [], []
    def grid(s, fn, nu, nv, col, flip=False, u0=0, v0=0):
        P = [[V(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]; b = len(s.v); al = [[0] * (nu + 1) for _ in range(nv + 1)]; ac = [[0] * (nu + 1) for _ in range(nv + 1)]
        for j in range(nv + 1):
            for i in range(nu + 1):
                if j: al[j][i] = al[j - 1][i] + (P[j][i] - P[j - 1][i]).length
                if i: ac[j][i] = ac[j][i - 1] + (P[j][i] - P[j][i - 1]).length
        mid = [max(a[-1] for a in ac)] * (nv + 1)
        for j in range(nv + 1):
            for i in range(nu + 1): s.v.append(P[j][i]); s.uv.append((u0 + (i / nu - .5) * mid[j] / 6, v0 + sum(al[j]) / (nu + 1) / 6)); s.c.append(col(P[j][i], i / nu, j / nv))
        for j in range(nv):
            for i in range(nu): q = (b + j * (nu + 1) + i, b + j * (nu + 1) + i + 1, b + (j + 1) * (nu + 1) + i + 1, b + (j + 1) * (nu + 1) + i); s.f.append(q[::-1] if flip else q)
        return P
    def build(s, name, mat):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update(); me.materials.append(mat); me.shade_smooth(); me.uv_layers.new(name='UV').data.foreach_set('uv', [q for f in s.f for i in f for q in s.uv[i]]); a = me.color_attributes.new('Depth', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [q for c in s.c for q in (*c, 1)]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); assert not me.validate(verbose=True), name; return o


DEEP, MID, LIGHT = [np.array(rgb(c)[:3]) for c in ('2a6fc9', 'a9d6ff', 'ffffff')]
def shade(z, top=9): t = min(1, max(0, z / top)); a = DEEP + (MID - DEEP) * min(1, t * 2); return tuple(float(q) for q in a + (LIGHT - a) * max(0, t * 2 - 1))


def section(x, k):
    """Outline of the wave at x (-1..1), from the toe in front over the platform and the wall to the ground at the back."""
    a = abs(x); w = 8.3; X_ = x * w; edge = max(0, 1 - a ** 2.6) ** .5; H = (np.interp(a, [0, .3, .55, .74, .86, .94, 1], [9.4, 9.9, 11.4, 12.2, 9.0, 4.6, .3])) * k + (1 - k) * 4.0 * edge; H = max(H, .25); pl = 4.55 * edge ** .7 * np.interp(a, [0, .5, .8, 1], [1, .98, .85, .3]); pl = min(pl, H * .9); f = -8.3 * edge; b = 7.6 * (.62 + .38 * edge); y0 = .25 * a
    pts = [(f, -1.1), (f * .96, .55 * edge), (f * .86, pl * .42), (f * .7, pl * .78), (f * .5, pl * .97), (f * .2, pl), (1.6 + y0, pl * 1.02), (2.9, pl + (H - pl) * .16), (3.35, pl + (H - pl) * .45), (3.05, pl + (H - pl) * .76), (2.0 - .5 * k, H * .93), (1.35 - .6 * k, H * .985), (1.6, H + .3 * edge), (2.9, H + .12), (3.95, H * .86), (4.7, H * .58), (5.6, H * .32), (6.7, H * .12), (b + .1, -1.1)]      # the rim goes deep, so it stays in the ground when the wave rocks
    return [(X_ * (1 + .02 * sin(q * 1.3)), y, z - 1.1 * (a > .9985)) for q, (y, z) in enumerate(pts)]


def flow_weights(o):
    c = coords(o); x, y, z = c.T; ax = np.abs(x); wall = st(y, 1.6, 3.0)[:, 0] * st(z, 4.4, 7.0)[:, 0]; h1 = wall * st(ax, 3.2, 5.6)[:, 0]; h2 = np.zeros(len(c)); top = st(z, 9.2, 10.6)[:, 0] * h1; L = (x > 0).astype(float); side = st(ax, 3.6, 6.2)[:, 0] * (1 - wall) * st(z, .3, 2.0)[:, 0]; fr = st(-y, 4.8, 7.0)[:, 0] * (1 - st(ax, 2.5, 5.0)[:, 0]) * st(z, .15, 1.2)[:, 0]; cr = (wall - h1)
    q = {'crest': cr, 'horn_1.L': (h1 - top) * L, 'horn_1.R': (h1 - top) * (1 - L), 'horn_2.L': top * L, 'horn_2.R': top * (1 - L), 'side.L': side * L, 'side.R': side * (1 - L), 'front': fr * (1 - side)}; q['wave'] = np.clip(1 - sum(q.values()), 0, 1); return put(o, q)


def horn(s, k, M):
    """The wall bends over at the sides and rolls in, like the back of a throne."""
    c = V((s * 5.6, 1.45, 5.6 + 6.6 * k)); r = 2.5 * (.55 + .45 * k); N = 34; turns = 1.4; low = 5.6 + 6.6 * k
    path = [(V((s * 5.6, 3.5, -.5)), 3.0, 2.5), (V((s * 6.3, 3.3, low * .3)), 2.75, 2.1), (V((s * 7.0, 2.8, low * .58)), 2.4, 1.6), (V((s * 7.75, 2.2, low * .82)), 2.05, 1.12)]
    for i in range(N + 1): t = i / N; a = -.12 + tau * turns * t; rr = r * (1 - .82 * t ** .85); path.append((c + V((s * cos(a) * rr, -.7 * t, sin(a) * rr)), 1.8 - .95 * t, .82 - .6 * t))
    q = cr([(*p, w, h) for p, w, h in path], 2); w = Water(); C = [(V(a[:3]), a[3], a[4]) for a in q]
    def ring(i):
        p, hw, th = C[i]; d = (C[min(i + 1, len(C) - 1)][0] - C[max(i - 1, 0)][0]).normalized(); n = d.cross(Y).normalized(); return p, n.cross(d).normalized() * hw * (1 if n.cross(d).y > 0 else -1), n * th
    R = [ring(i) for i in range(len(C))]; n = 14
    def fn(u, v): i = min(len(R) - 1, int(round(v * (len(R) - 1)))); p, a, b = R[i]; e = tau * u; return p + a * math.copysign(abs(sin(e)) ** .85, sin(e)) - b * cos(e) * (1 if i < len(R) - 1 else .5)
    w.grid(fn, n, len(R) - 1, lambda p, u, v: shade(p.z + 1.5 * v, 11.5), flip=s > 0); return w, C, c


def foam_line(m, pts, r, M, seed=1, jag=.25):
    """Clumps of very different bubbles, so it never looks like a string of pearls."""
    rnd = random.Random(seed); pts = [V(p) for p in pts]
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); L = d.length * .5
        for big, n in ((1, 1), (.52, 1 + (i % 2)), (.3, 1)):
            for _ in range(n): q = r * big * rnd.uniform(.72, 1.3); m.ball(p + d.normalized() * rnd.uniform(-.5, .5) * L + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.3, .9) * (big < 1))) * r * (jag if big == 1 else .95), (q * 1.12, q, q * .84), M['foam'] if rnd.random() < .74 else M['foam2'], 7 if big == 1 else 5, 4 if big == 1 else 3)


def fingers(m, roots, M, seed=1):
    """Claws of foam where the crest breaks. roots: (point, outward direction, length)."""
    rnd = random.Random(seed)
    for i, (p, d, L) in enumerate(roots): p, d = V(p), V(d).normalized(); L *= rnd.uniform(.7, 1.25); side = V((rnd.uniform(-.25, .25), 0, 0)); lock(m, [p - d * .25, p + d * L * .35 + Z * .1 * L, p + d * L * .75 + side * L - Z * .16 * L, p + d * L * .92 + side * 1.4 * L - Z * .62 * L], [.36 * L ** .5, .33 * L ** .5, .2 * L ** .5, .02], M['foam' if i % 3 else 'foam2'], 6, 2, X)


def wave(M):
    out = []
    for step, k in SIZE.items():
        w = Water(); xs = [sin(pi / 2 * q) for q in np.linspace(-1, 1, 41)]; S = [cr(section(x, k), 2) for x in xs]; nv = len(S[0]) - 1
        P = w.grid(lambda u, v: S[int(round(u * 40))][int(round(v * nv))], 40, nv, lambda p, u, v: shade(p.z)); L = [w.build('b', M['water'])]; m = Mesh()
        for s in (1, -1):
            h, C, mid = horn(s, k, M); L.append(h.build('h', M['water'])); T = 'L' if s > 0 else 'R'; tip = [C[i] for i in range(9, len(C), 3)]; f = Mesh(); out_ = lambda p: (p - V((mid.x, p.y, mid.z))).normalized(); foam_line(f, [p - Y * hw * .75 + out_(p) * th * .8 for p, hw, th in tip], .44, M, 11 + s); foam_line(f, [p + Y * hw * .55 + out_(p) * th * .9 for p, hw, th in tip[:-3]], .4, M, 13 + s); fingers(f, [(p - Y * hw * .8 + out_(p) * th * .6, out_(p) * .5 - Y * .8, 1.25) for p, hw, th in tip[1:-4]], M, 15 + s)
            L.append(('foam', f.build('f'), T))
        lip = 2 * 12; crest = [P[lip][i] for i in range(3, 38) if abs(P[lip][i].x) < 5.2]; foam_line(m, [p + V((0, -.1, .15)) for p in crest], .5, M, 2); fingers(m, [(p + V((0, -.2, 0)), (0, -1, .1), 1.5) for p in crest[1:-1] if abs(p.x) > 3.7], M, 9); foam_line(m, [p + V((0, 1.1, .3)) for p in crest[::2]], .42, M, 10)
        toe = [P[2][i] + V((0, -.15, -.1)) for i in range(0, 41)]; foam_line(m, toe, .6, M, 3, .4); foam_line(m, [p + V((0, -.8, -.25)) for p in toe[4:-4:2]], .4, M, 4, .8); foam_line(m, [V((P[nv - 1][i].x, P[nv - 1][i].y + .1, .15)) for i in range(1, 40, 2)], .5, M, 5)
        on = lambda x, y: (lambda c: V((x, y, float(np.interp(y, [q.y for q in c], [q.z for q in c])))))([q for q in [P[j][min(range(41), key=lambda i: abs(P[4][i].x - x))] for j in range(0, 14)]])
        for s in (-1, 1):       # his wake spreads over the slope
            for a, b, g in ((1.9, -4.6, 1), (3.6, -3.2, .8)): foam_line(m, [on(s * (a + g * 3.4 * q ** .8), b - .6 + 4.6 * q) + Z * .1 for q in np.linspace(0, 1, 11)], .3 * g + .06, M, 21 + int(a), .5)
        for s in (-1, 1): foam_line(m, [V((s * (1.9 + .25 * abs(sin(t * 5))), -5.2 + 9.0 * t, D_ + .05 * sin(t * 9))) for t in np.linspace(0, 1, 13)], .34, M, 6)      # the board cuts through
        foam_line(m, [V((x, -6.0 - .5 * cos(x), 3.95 - .1 * x * x)) for x in np.linspace(-1.9, 1.9, 9)], .42, M, 7); fo = m.build('KK_S%d_Foam' % step); flow_weights(fo); H = [fo]; W_ = []
        for q in L:
            if isinstance(q, tuple): put(q[1], {'horn_2.' + q[2]: (lambda z: st(z, 7.5, 9.5)[:, 0])(coords(q[1])[:, 2]), 'horn_1.' + q[2]: (lambda z: 1 - st(z, 7.5, 9.5)[:, 0])(coords(q[1])[:, 2])}); H.append(q[1])
            elif q.name.startswith('b'): W_.append(flow_weights(q))
            else: c = coords(q); T = 'L' if c[:, 0].mean() > 0 else 'R'; a = st(c[:, 2], 7.0, 9.8)[:, 0]; g = 1 - st(c[:, 2], 3.8, 5.6)[:, 0]; W_.append(put(q, {'horn_2.' + T: a, 'horn_1.' + T: (1 - a) * (1 - g), 'wave': g}))
        out += [join('KK_S%d_Wave' % step, W_), join('KK_S%d_Foam' % step, H)]
    # bath plug with chain, the only pink thing on him
    m = Mesh(); c, n = KK.PLUG, KK.PN; m.lathe(c, n, [(-.5, .8), (-.1, .95), (-.05, 1.3), (.12, 1.38), (.26, 1.3), (.3, 1.0), (.42, .92), (.46, .3), (.4, .001)], M['plug'], 26); u = n.cross(X).normalized(); q = c + n * .62; m.tube([q + (X * cos(e) + n * sin(e)) * .36 for e in np.linspace(0, tau, 15)[:-1]], .09, M['steel'], 7, axis=u, closed=True)
    for i in range(9): p = q + n * .3 + V((0, .25 + .05 * i, -.12 - .3 * i)); a = V((0, .2, -1)).normalized(); b = X if i % 2 else V((0, 1, .2)).normalized(); m.tube([p + a * cos(e) * .24 + b * sin(e) * .14 for e in np.linspace(0, tau, 11)[:-1]], .055, M['steel'], 5, axis=a.cross(b), closed=True)
    out.append(put(m.build('KK_S0123_Plug'), 'plug')); w = Water()      # what is left: a puddle, ankle deep
    f = lambda u, v: (lambda e, r: V((cos(e) * 6.2 * r * (1 + .09 * sin(3 * e) + .06 * sin(5 * e + 1)), .5 + sin(e) * 5.4 * r * (1 + .09 * sin(3 * e) + .06 * sin(5 * e + 1)), .34 * max(0, 1 - r ** 6) ** .5 + .02 + .04 * sin(9 * r) * (1 - r))))(tau * u, 1 - v * .98)
    w.grid(f, 44, 8, lambda p, u, v: shade(5 + 3 * v)); a = put(w.build('KK_S3_Puddle', M['water']), 'puddle'); m = Mesh(); foam_line(m, [V(f(u, .0)) + Z * .05 for u in np.linspace(0, 1, 45)[:-1]], .36, M, 8); return out + [a, put(m.build('KK_S3_Foam'), 'puddle')]
D_ = KK.D - .25
