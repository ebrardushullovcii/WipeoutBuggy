"""PONY JOANIE, the rider. Everything is drawn around her seat at (0, 0, 0) and moved to the saddle."""
from tools import *
HEAD = V((0, -.08, 1.98)); HR = (.76, .70, .74)
HAND_R = lambda S: S + V((-.42, -1.0, .92))
JOINT = dict(r_hips=((0, 0, 0), (0, 0, .5), 'saddle'), r_chest=((0, 0, .55), (0, 0, 1.15), 'r_hips'), r_head=((0, 0, 1.3), (0, 0, 2.2), 'r_chest'), r_hat=((0, 0, 2.5), (0, 0, 3.4), 'r_head'))
for s, t in ((1, '_L'), (-1, '_R')):
    JOINT['r_puff' + t] = ((s * .62, .12, 2.0), (s * 1.1, .2, 2.0), 'r_head'); JOINT['r_leg' + t] = ((s * .3, -.08, .22), (s * 1.0, -.4, .3), 'r_hips'); JOINT['r_shin' + t] = ((s * 1.0, -.4, .3), (s * 1.42, -.6, -.4), 'r_leg' + t)
JOINT.update(r_arm_L=((.42, 0, 1.12), (.98, .02, 1.42), 'r_chest'), r_fore_L=((.98, .02, 1.42), (1.28, -.1, 2.1), 'r_arm_L'), r_arm_R=((-.42, 0, 1.12), (-.86, -.3, .78), 'r_chest'), r_fore_R=((-.86, -.3, .78), (-.42, -1.0, .92), 'r_arm_R'))


def bones(B, S):
    for n, (p, q, par) in JOINT.items(): B[n] = (tuple(S + V(p)), tuple(S + V(q)), par)


def paints(S):
    p = {}
    def add(k, *a, **q): p[k] = Paint('SR ' + k, *a, **q); return p[k]
    k = add('jskin', '8a5033', .45, wear=0, grain=.35, ao=.55); m = k.math
    for s in (-1, 1):
        d = k.n('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; k.L(k.pos, d.inputs[0]); d.inputs[1].default_value = tuple(S + HEAD + V((s * .46, -.52, -.14))); r = k.n('ShaderNodeMapRange'); r.inputs[1].default_value = .2; r.inputs[2].default_value = .06; k.L(d.outputs['Value'], r.inputs[0]); k.color = k.mix(m('MULTIPLY', r.outputs[0], .6), k.color, rgb('c8553f'))
    add('jlip', '6a3323', .4, wear=0, grain=.2, ao=.3); add('jhair', '2a1a22', .8, wear=.5, wear_col='5b3a45', grain=1, ao=.8, bump=.3, bump_scale=9); add('jacket', 'ff4f2e', .5, wear=.3, grain=.5); add('jeans', '1c4d74', .7, wear=.6, wear_col='7fb0d4', grain=.7)
    h = add('hat', 'fff0d2', .6, wear=.35, wear_col='d8b88a', grain=.5); add('jshadow', '26a6b0', .4, wear=0, grain=.2, ao=.2)
    b = add('hatband', '12a5a8', .5, wear=.3); b.decal('star', projector('st', S + V((0, -.62, 2.9)), X, Z, .46, .46, 1), .2)
    e = add('jeye', 'fffaf0', .14, wear=0, grain=.02, ao=.15)
    for s in (-1, 1): e.decal('iris', projector('ji%d' % s, S + HEAD + V((s * .27, -.72, .06)), X, Z, .3, .3, .8), .1)
    e = add('jeye3', 'fffaf0', .14, wear=0, grain=.02, ao=.15)
    for s in (-1, 1): e.decal('iris', projector('jk%d' % s, S + HEAD + V((s * .3, -.74, .1)), X, Z, .17, .17, .8), .1)
    return p


def make(M, S):
    T = lambda p: S + V(p); out = []; seg = {n: (T(a), T(b)) for n, (a, b, _) in JOINT.items()}
    def limb(name, prims, tris, mt, bs, k=.09, h=.045):
        o = solid(name, prims, tris, M[mt], h); c = coords(o); D_ = []
        for b in bs: a, q = [np.array(v, F) for v in seg[b]]; d = q - a; t = np.clip(((c - a) @ d) / (d @ d), 0, 1); D_.append(np.linalg.norm(c - a - t[:, None] * d, axis=1))
        A = np.exp(-(np.stack(D_, 1) - np.min(D_, 0)[:, None]) / k); A /= A.sum(1, keepdims=True); return put(o, four({b: A[:, i] for i, b in enumerate(bs)}))
    C = lambda a, b, ra, rb, k=.12, f=None: ('+', cone(T(a), T(b), ra, rb, f), k)
    J = {n: (v[0], v[1]) for n, v in JOINT.items()}
    # jacket with sleeves, jeans, bare shins
    out.append(limb('SR_S0123_J_Jacket', [('+', ell(T((0, 0, .92)), (.5, .4, .55)), 0), C((0, 0, .5), (0, 0, .3), .42, .4), C(J['r_arm_L'][0], J['r_arm_L'][1], .23, .2), C((.98, .02, 1.42), (1.2, -.07, 1.92), .2, .23), C(J['r_arm_R'][0], J['r_arm_R'][1], .23, .2), C((-.86, -.3, .78), (-.53, -.83, .88), .2, .23)], 2000, 'jacket', ('r_hips', 'r_chest', 'r_arm_L', 'r_fore_L', 'r_arm_R', 'r_fore_R')))
    out.append(limb('SR_S0123_J_Jeans', [('+', ell(T((0, 0, .2)), (.5, .42, .32)), 0)] + [q for s, t in ((1, '_L'), (-1, '_R')) for q in (C((s * .28, -.06, .22), (s * 1.0, -.4, .3), .27, .23), C((s * 1.0, -.4, .3), (s * 1.12, -.46, .1), .24, .27))], 1000, 'jeans', ('r_hips', 'r_leg_L', 'r_leg_R', 'r_shin_L', 'r_shin_R')))
    sk = [('+', cone(T((0, 0, 1.2)), T((0, -.02, 1.55)), .2, .2), 0)]; out.append(put(solid('SR_S0123_J_Neck', sk, 120, M['jskin'], .05), 'r_chest'))
    for s, t in ((1, '_L'), (-1, '_R')):
        a, b = V((s * 1.0, -.4, .3)), V((s * 1.42, -.6, -.4)); f = V((s * .25, -1, .22)).normalized(); o = solid('shin', [C(a, b, .15, .13), ('+', ell(T(b + f * .22 + V((0, 0, -.06))), (.17, .36, .12), (.22, 0, s * .25)), .08)], 500, M['jskin'], .045); m = Mesh()
        q = T(b + f * .22 + V((0, 0, -.19))); m.loft([(q + f * k, V((1, s * .25, 0)).normalized() * w, V((0, .22, 1)).normalized() * .055) for k, w in ((-.36, .12), (-.2, .19), (.1, .22), (.32, .2), (.42, .1))], M['coral'], 12); m.tube([T(b + f * .1 + V((-.19, 0, -.1))), T(b + f * .2 + V((0, 0, .1))), T(b + f * .1 + V((.19, 0, -.1)))], .04, M['teal'], 6)
        h = T(b - f * .16); m.tube([h, h - f * .22 + Z * .03], .045, M['gold'], 6); c = h - f * .3 + Z * .03; ring = [c + (f * cos(e) + Z * sin(e)) * r for i, e in enumerate(np.linspace(0, tau, 17)[:-1]) for r in ((.16, .075)[i % 2],)]; k = len(m.v); m.v += [p + X * .03 for p in ring] + [p - X * .03 for p in ring]; n = len(ring); m.face(range(k, k + n), M['gold'], True); m.face(list(range(k + n, k + 2 * n))[::-1], M['gold'], True); [m.face((k + i, k + n + i, k + n + (i + 1) % n, k + (i + 1) % n), M['gold'], True) for i in range(n)]      # spurs on flip-flops
        out.append(put(join('SR_S0123_J_Foot' + t, [o, m.build('s')]), 'r_shin' + t))
    # hands: one holds the reins, the other waves
    c = V((-.42, -1.0, .92)); o = solid('SR_S0123_J_Hand_R', [('+', ell(T(c), (.17, .2, .19)), 0)] + [('+', ell(T(c + V((-.02 + .0 * i, -.1, .1 - .075 * i))), (.16, .13, .055)), .02) for i in range(4)] + [C(c + V((.08, .05, .12)), c + V((.1, -.1, .2)), .06, .055, .03)], 380, M['jskin'], .035); out.append(put(o, 'r_fore_R'))
    c = V((1.29, -.11, 2.14)); u = V((.94, .1, -.33)).normalized(); w = V((.36, -.12, .93)).normalized(); o = solid('SR_S0123_J_Hand_L', [('+', ell(T(c + w * .06), (.19, .12, .2), (0, .36, 0)), 0)] + [C(c + w * .12 + u * a, c + w * L + u * a * 1.75, .065, .055, .03) for a, L in ((-.15, .4), (-.05, .47), (.06, .46), (.16, .38))] + [C(c - u * .12, c - u * .33 + w * .16, .065, .055, .03)], 480, M['jskin'], .035); out.append(put(o, 'r_fore_L'))
    # fringe on the sleeves and chest, buckle, scarf
    m = Mesh(); W_ = []
    for a, b, bn in (((.5, .05, 1.0), (.98, .1, 1.25), 'r_arm_L'), ((.98, .08, 1.25), (1.2, .0, 1.75), 'r_fore_L'), ((-.5, .05, .95), (-.86, -.2, .62), 'r_arm_R'), ((-.86, -.24, .62), (-.55, -.75, .7), 'r_fore_R')):
        for i in range(6): p = T(V(a).lerp(V(b), (i + .5) / 6)); n0 = len(m.v); m.tube([p, p - Z * .16 + V((.02, .03, 0)), p - Z * .32], [.028, .034, .012], M['cream'], 4); W_ += [bn] * (len(m.v) - n0)
    n0 = len(m.v); m.tube([T((cos(e) * .3, sin(e) * .27 - .02, 1.4 - .05 * sin(e))) for e in np.linspace(0, tau, 15)[:-1]], .085, M['teal'], 6, closed=True)
    for q in (-.16, .16): lock(m, [T((0, -.3, 1.36)), T((q, -.42, 1.2)), T((q * 1.5, -.44, .98))], [.05, .1, .03], M['teal'], 6, 2)
    W_ += ['r_chest'] * (len(m.v) - n0); n0 = len(m.v); m.lathe(T((0, -.36, .52)), (0, -1, .1), [(0, .2), (.08, .19), (.1, 0)], M['gold'], 12); W_ += ['r_hips'] * (len(m.v) - n0)
    o = m.build('SR_S0123_J_Trim'); w = np.array(W_); out.append(put(o, {b: (w == b).astype(float) for b in dict.fromkeys(W_)}))
    # head
    he = [('+', ell(T(HEAD), HR), 0), ('+', ell(T(HEAD + V((0, -.1, -.34))), (.52, .5, .36)), .25)] + [('+', ell(T(HEAD + V((s * .74, .02, -.05))), (.1, .15, .19)), .06) for s in (-1, 1)] + [('+', ell(T(HEAD + V((0, -.72, -.1))), (.13, .13, .11)), .05)]
    head = solid('SR_S0123_J_Head', he, 1500, M['jskin'], .045); on = caster([head]); out.append(put(head, 'r_head')); F_ = lambda x, z, l: on(T((x, -.4, HEAD.z + z)), -Y, l, 3)
    def plate(m, rim, mt, l, rows=4):        # a flat shape lying on the face
        c0 = V((sum(p[0] for p in rim) / len(rim), sum(p[1] for p in rim) / len(rim), 0)); k0 = len(m.v); m.v.append(F_(c0.x, c0.y, l)); n = len(rim)
        for r in range(1, rows + 1): m.v += [F_(c0.x + (x - c0.x) * r / rows, c0.y + (z - c0.y) * r / rows, l) for x, z in rim]
        for i in range(n): m.face((k0, k0 + 1 + i, k0 + 1 + (i + 1) % n), mt)
        for r in range(rows - 1):
            for i in range(n): a, b = k0 + 1 + r * n + i, k0 + 1 + r * n + (i + 1) % n; m.face((a, a + n, b + n, b), mt)
    def orient(o):
        b = bmesh.new(); b.from_mesh(o.data)
        for f in b.faces:
            if f.normal.y > .2 and f.calc_center_median().y < S.y - .45 and len(f.verts) < 5 and f.calc_area() < .01: pass
        bmesh.ops.recalc_face_normals(b, faces=b.faces); [f.normal_flip() for f in b.faces if not f.is_boundary and False]; b.to_mesh(o.data); b.free(); return o
    # her grin, well below the nose, with a gap between the front teeth
    def mouth(w, z0, up, low):
        a = np.linspace(-1, 1, 13); top = [(x * w, z0 + up * x * x) for x in a]; bot = [(x * w, z0 + up * x * x - low * (1 - x * x) ** .7) for x in a[::-1]][1:-1]; return top + bot
    m = Mesh(); r = mouth(.36, -.40, .13, .25); plate(m, r, M['mouth'], .012); top_ = lambda X: -.424 + .13 * (X / .36) ** 2; plate(m, [(x * .325, top_(x * .325)) for x in np.linspace(-1, 1, 11)] + [(x * .325, top_(x * .325) - .078 * (1 - x * x) ** .4) for x in np.linspace(.96, -.96, 11)], M['tooth'], .02, 2)       # the teeth stay under the lip; plate(m, [(cos(e) * .16, -.6 + sin(e) * .055) for e in np.linspace(0, tau, 13)[:-1]], M['tongue'], .02, 2); g = [F_(x, z, .03) for x, z in ((0, -.41), (0, -.49))]; m.tube(g, (.018, .012), M['mouth'], 5)
    m.tube([F_(x, z, .012) for x, z in r], .026, M['jlip'], 6, closed=True); out.append(put(m.build('SR_S012_J_Grin'), 'r_head'))
    m = Mesh(); r = [(cos(e) * .2, -.55 + sin(e) * .2) for e in np.linspace(0, tau, 19)[:-1]]; plate(m, r, M['mouth'], .012); plate(m, [(cos(e) * .12, -.66 + sin(e) * .06) for e in np.linspace(0, tau, 13)[:-1]], M['tongue'], .02, 2); m.tube([F_(x, z, .012) for x, z in r], .03, M['jlip'], 6, closed=True); out.append(put(m.build('SR_S3_J_Gasp'), 'r_head'))
    for st_, R, dx, dz, mt in (('012', .235, .27, .06, 'jeye'), ('3', .31, .3, .1, 'jeye3')):
        m = Mesh()
        for s in (-1, 1): m.ball(T(HEAD + V((s * dx, -.52, dz))), (R, R, R * 1.12), M[mt], 16, 9, (pi / 2, 0, 0))
        out.append(put(m.build('SR_S%s_J_Eyes' % st_), 'r_head')); m = Mesh()
        for s in (-1, 1):
            c = T(HEAD + V((s * dx, -.52, dz))); z0 = .42 if st_ == '012' else .92; ang = asin_(z0); rows = [(c + Z * (sin(a) * R * 1.12 * 1.05), X * cos(a) * R * 1.06, Y * cos(a) * R * 1.06) for a in np.linspace(ang, pi / 2 - .02, 5)]; m.loft(rows, M['jshadow'], 16, False); m.tube([rows[0][0] + rows[0][1] * cos(a) + rows[0][2] * sin(a) for a in np.linspace(pi, tau, 11)], .022, M['lash'], 5)
            for a in (-.5, -.85, -1.2): q = rows[0][0] + rows[0][1] * cos(a) * s + rows[0][2] * sin(a) * 1.0; d = V((s * cos(a), sin(a), .5)); m.tube([q, q + d * .07, q + d * .12 + Z * .05], [.022, .016, .004], M['lash'], 4)
            zb = .4 if st_ == '012' else .5; lock(m, [T(HEAD + V((s * .1, -.66, zb - .03))), T(HEAD + V((s * .3, -.68, zb + .07))), T(HEAD + V((s * .52, -.55, zb - .02)))], [.03, .055, .02], M['jhair'], 7, 3, Z)
        out.append(put(m.build('SR_S%s_J_Lids' % st_), 'r_head'))
    # hair puffs, earrings
    for s, t in ((1, '_L'), (-1, '_R')):
        c = T((s * 1.02, .2, 1.98)); r = random.Random(5); o = solid('puff', [('+', ell(c, (.42, .42, .44)), 0)] + [('+', ell(c + V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * .33, .2), .08) for _ in range(16)], 700, M['jhair'], .05); m = Mesh(); q = T((s * .68, .13, 2.0)); m.tube([q + V((0, cos(e) * .17, sin(e) * .17)) for e in np.linspace(0, tau, 13)[:-1]], .06, M['yarn'], 6, closed=True); out.append(put(join('SR_S0123_J_Puff' + t, [o, m.build('b')]), 'r_puff' + t))
    out.append(put(solid('SR_S0123_J_Hair', [('+', ell(T(HEAD + V((0, .06, .05))), (.79, .72, .76)), 0), ('-', rbox(T(HEAD + V((0, -.62, -.25))), (1.2, .62, .72), .1), .05), ('-', rbox(T(HEAD + V((0, 0, -.95))), (1.2, 1.2, .5), .05), .05)], 500, M['jhair'], .05), 'r_head'))
    # the hat: enormous, cream, with a star and a snorkel
    m = Mesh(); B_ = []; n = 28; rad = [(.5, 0), (.8, .0), (1.12, .03), (1.4, .1), (1.5, .16)]
    for layer, dz in ((0, .05), (1, -.02)):
        for r, z in rad: B_.append([T((sin(a) * r * 1.04, .02 - cos(a) * r * .98, 2.5 + dz + z + .3 * (r / 1.5) ** 3 * abs(sin(a)) ** 3 - .16 * (r / 1.5) ** 2 * abs(cos(a)) ** 3)) for a in np.linspace(0, tau, n + 1)[:-1]])
    k0 = len(m.v); [m.v.extend(r) for r in B_]; R_ = len(rad)
    for l in range(2):
        for i in range(R_ - 1):
            for j in range(n): a, b = k0 + (l * R_ + i) * n + j, k0 + (l * R_ + i) * n + (j + 1) % n; q = (a, a + n, b + n, b); m.face(q if l == 0 else q[::-1], M['hat'])
    for j in range(n): a, b = k0 + (R_ - 1) * n + j, k0 + (R_ - 1) * n + (j + 1) % n; m.face((a, a + R_ * n, b + R_ * n, b), M['hat'])
    m.tube([p for p in B_[R_ - 1]], .045, M['coral'], 5, closed=True); o1 = m.build('brim')
    o2 = solid('crown', [('+', cone(T((0, .02, 2.55)), T((0, .02, 3.12)), .66, .56), 0), ('+', ell(T((0, .02, 3.3)), (.54, .5, .3)), .15), ('-', ell(T((0, .0, 3.72)), (.16, .5, .3)), .2), ('&', lambda P: F(S.z + 2.52) - P[2], .02)] + [('-', ell(T((s * .5, -.42, 3.32)), (.16, .22, .26)), .15) for s in (-1, 1)], 900, M['hat'], .05)
    m = Mesh(); m.lathe(T((0, .02, 2.56)), Z, [(0, .67), (.02, .7), (.28, .685), (.3, .65)], M['hatband'], 24, False); m.ball(T((0, -.66, 2.9)), (.26, .05, .26), M['hatband'], 14, 7); m.tube([T(q) for q in ((.68, -.25, 2.62), (.74, -.1, 2.7), (.78, .1, 3.0), (.8, .14, 3.6), (.8, .14, 4.05))], .075, M['teal'], 8); m.lathe(T((.8, .14, 3.78)), Z, [(-.12, .1), (-.1, .13), (.24, .13), (.26, .1), (.26, 0)], M['coral'], 10); o3 = m.build('band')
    out.append(put(join('SR_S0123_J_Hat', [o1, o2, o3]), 'r_hat')); return out


def asin_(v): return math.asin(min(1, max(-1, v)))


def tuck_teeth(o, head, S, im):
    """For a model that was baked before the teeth were moved under the lip: finds the white parts of the grin and pulls whatever is above the lip line below it. Safe to run on a new model too."""
    me = o.data; n = len(me.vertices); up = list(range(n))
    def root(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for e in me.edges: a, b = e.vertices; up[root(a)] = root(b)
    w, h = im.size; px = np.empty(w * h * 4, F); im.pixels.foreach_get(px); px = px.reshape(h, w, 4); uv = me.uv_layers[0].data; col = {}
    for l in me.loops: u, v = uv[l.index].uv; col.setdefault(root(l.vertex_index), []).append(px[min(h - 1, max(0, int(v * h))), min(w - 1, max(0, int(u * w))), :3])
    white = {r for r, c in col.items() if np.median(np.array(c), 0).min() > .55}; on = caster([head]); old = lambda x: -.405 + .13 * (x / .3312) ** 2; new = lambda x: -.424 + .13 * (x / .36) ** 2; c = coords(o); before = c.copy(); k = 0
    for i in range(n):
        if root(i) not in white: continue
        x, z = float(c[i, 0] - S.x), float(c[i, 2] - S.z - HEAD.z); X_ = x * .98; Z_ = min(z, new(X_) - .5 * max(0, z - old(x))); q = on(S + V((X_, -.4, HEAD.z + Z_)), -Y, .02, 3); assert q, (x, z); c[i] = tuple(q); k += 1
    assert 20 < k < n * .6, (k, n, [(len(v), np.median(np.array(v), 0).round(2).tolist()) for v in col.values()])
    P = [(float(c[a, 0] * (1 - t) + c[b, 0] * t - S.x), float(c[a, 2] * (1 - t) + c[b, 2] * t - S.z - HEAD.z)) for e in me.edges for a, b in [e.vertices] if root(a) in white for t in (0, .25, .5, .75, 1)]; top = max(z - (-.40 + .13 * (x / .36) ** 2) for x, z in P)      # also between the points
    me.vertices.foreach_set('co', c.ravel()); me.update(); print('REFIT teeth', k, 'of', n, 'points, moved up to %.3f m, highest place %.3f m from the middle of the lip' % (np.abs(c - before).max(), top)); assert top < -.005
