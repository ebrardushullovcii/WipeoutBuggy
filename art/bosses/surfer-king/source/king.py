"""King Kelvin. Forward is -Y, metres, +X is his left. The wave stands on the ground, the board's deck is at z = D."""
from base import *
D = 5.2                        # deck
Q = V((0, .3, D))              # where he stands
BONES = {}
def K(x, y, z): return Q + V((x, y, z))


def hand_frame(s, w=None):
    w = V(w or (s * .35, -.55, -.75)).normalized(); v = V((0, -1, 0)); v = (v - w * w.dot(v)).normalized(); u = v.cross(w); u = -u if u.x < 0 else u; return Matrix((u, v, w)).transposed()
SHO, ELB, WRI = (2.35, .1, 6.35), (3.55, .25, 4.85), (4.1, -.75, 3.65)
SEATS = [(5.3, -4.2, 3.35), (-5.3, -4.2, 3.35), (6.9, -1.7, 4.2), (-6.9, -1.7, 4.2), (0, -7.3, 1.75)]
PLUG = V((0, 6.05, 3.9)); PN = V((0, .86, .5)).normalized()
HIP = Matrix.Translation(K(0, -.1, 0)) @ Matrix.Rotation(radians(50), 4, 'Z') @ Matrix.Translation(-K(0, -.1, 0))      # the seahorse looks out over his left hip
def grip(s): return K(s * WRI[0], WRI[1], WRI[2]) + hand_frame(s) @ V((0, .62, .95))


def bones():
    def b(n, p, q, par): BONES[n] = (tuple(V(p)), tuple(V(q)), par)
    b('root', (0, 0, 0), (0, 0, 1), None); b('puddle', (0, .5, 0), (0, .5, 1), 'root'); b('wave', (0, 0, .2), (0, 0, 2), 'root'); b('crest', (0, 3.6, 5.2), (0, 4.2, 8.5), 'wave'); b('board', (0, 0, D - .2), (0, -2, D - .2), 'wave')
    for s, t in ((1, '.L'), (-1, '.R')): b('horn_1' + t, (s * 5.6, 3.2, 5.0), (s * 6.6, 2.6, 8.6), 'wave'); b('horn_2' + t, (s * 6.6, 2.4, 9.4), (s * 5.4, 1.6, 11.4), 'horn_1' + t); b('side' + t, (s * 6.0, -1.0, 1.0), (s * 6.0, -1.0, 3.5), 'wave')
    b('front', (0, -6.2, .8), (0, -7.4, 1.8), 'wave'); b('plug', PLUG, PLUG + PN, 'wave')
    for i, p in enumerate(SEATS): b('seat_%d' % (i + 1), p, V(p) + Z * .6, 'front' if i == 4 else 'side.L' if p[0] > 0 else 'side.R')
    b('pelvis', K(0, 0, 2.55), K(0, 0, 3.4), 'board'); b('spine', K(0, 0, 3.4), K(0, .05, 5.0), 'pelvis'); b('chest', K(0, .05, 5.0), K(0, .05, 6.7), 'spine'); b('neck', K(0, 0, 6.75), K(0, -.15, 7.3), 'chest'); b('head', K(0, -.15, 7.3), K(0, -.15, 9.8), 'neck')
    b('jaw', K(0, -.5, 7.85), K(0, -1.6, 7.4), 'head'); b('belly', K(0, -.6, 3.7), K(0, -2.2, 3.7), 'spine')
    for s, t in ((1, '.L'), (-1, '.R')):
        b('clavicle' + t, K(s * .5, .1, 6.5), K(s * 2.2, .1, 6.45), 'chest'); b('upperarm' + t, K(s * SHO[0], SHO[1], SHO[2]), K(s * ELB[0], ELB[1], ELB[2]), 'clavicle' + t); b('forearm' + t, K(s * ELB[0], ELB[1], ELB[2]), K(s * WRI[0], WRI[1], WRI[2]), 'upperarm' + t)
        w = K(s * WRI[0], WRI[1], WRI[2]); H = hand_frame(s); b('hand' + t, w, w + H @ V((0, 0, 1)), 'forearm' + t); b('fingers' + t, w + H @ V((0, .1, 1.15)), w + H @ V((0, .7, 1.1)), 'hand' + t); b('thumb' + t, w + H @ V((-s * .55, .2, .4)), w + H @ V((-s * .7, .7, .8)), 'hand' + t)
        b('thigh' + t, K(s * .95, 0, 2.5), K(s * 1.3, -.25, 1.45), 'pelvis'); b('calf' + t, K(s * 1.3, -.25, 1.45), K(s * 1.45, .1, .5), 'thigh' + t); b('foot' + t, K(s * 1.45, .1, .5), K(s * 1.6, -1.1, .2), 'calf' + t)
        b('eye' + t, K(s * .62, -1.2, 8.75), K(s * .62, -1.8, 8.75), 'head'); b('lid' + t, K(s * .62, -1.2, 8.75), K(s * .62, -1.7, 9.1), 'head'); b('brow' + t, K(s * .62, -1.6, 9.4), K(s * 1.2, -1.5, 9.5), 'head')
        b('wig' + t, K(s * 1.45, .1, 8.7), K(s * 1.75, .1, 6.6), 'wig'); b('cape_side' + t, K(s * 2.3, -.2, 5.4), K(s * 3.0, -.6, 2.4), 'chest')
    b('wig', K(0, .1, 9.0), K(0, .1, 10.6), 'head'); b('crown', K(0, .05, 10.35), K(0, .05, 12.2), 'head'); b('dizzy', K(0, -.95, 8.75), K(0, -1.5, 8.75), 'head')
    b('cape_1', K(0, 1.3, 6.3), K(0, 2.5, 3.6), 'chest'); b('cape_2', K(0, 2.6, 3.5), K(0, 3.5, 1.2), 'cape_1'); b('ring', K(0, -.1, 3.75), K(0, -1, 3.75), 'spine'); b('horse', HIP @ K(0, -2.8, 4.1), HIP @ K(0, -3.2, 5.6), 'ring')
    g = grip(-1); b('scepter', g, g + Z * 2, 'hand.R')
    todo = dict(BONES); BONES.clear()      # parents first
    while todo:
        for n in [n for n, q in todo.items() if q[2] is None or q[2] in BONES]: BONES[n] = todo.pop(n)


C_ = lambda h: np.array(rgb(h)[:3], F)
TAN, TAN_D, ROSE, PALE, PALE_D, BLUSH = C_('e2873f'), C_('b85d28'), C_('ea5f4a'), C_('ffd0b4'), C_('f2a98d'), C_('ff7d78')


def paints():
    p = {}
    def add(k, *a, **q): p[k] = Paint('KK ' + k, *a, **q); return p[k]
    add('skin', 'ffffff', .48, wear=0, grain=.3, ao=.6, attr=True); add('lipskin', 'c4553f', .42, wear=0, grain=.3, ao=.5)
    add('foam', 'ffffff', .55, wear=0, grain=.35, ao=.85); add('foam2', 'c9f1f6', .5, wear=0, grain=.5, ao=.85)
    add('robe', 'c31329', .62, wear=.2, wear_col='ff6a55', grain=.7, ao=.85, image='brocade', image_scale=3.4); add('lining', 'ffb52a', .6, wear=.15, grain=.5, ao=.8); add('carpet', 'b80f26', .85, wear=.15, wear_col='ff6a55', grain=.8)
    add('gold', 'ffb01e', .24, .5, wear=.4, wear_col='fff0b0', grain=.5, ao=.8); add('gold2', 'e07f10', .32, .4, wear=.4, wear_col='ffd060', grain=.6); add('velvet', '8f0b22', .85, wear=.1, grain=.8)
    add('gem', '12c7bd', .1, wear=0, grain=.3, ao=.3); add('rubber', 'ee4a1d', .35, wear=.3, wear_col='ff9a60', grain=.5); add('wood', 'a45a25', .5, wear=.5, wear_col='e2a662', grain=1)
    e = add('eye', 'fffaf0', .16, wear=0, grain=.05, ao=.3)
    for s in (-1, 1): c = K(s * .59, -1.8, 8.72); e.decal('iris', projector('ir%d' % s, c, X, Z, .56, .56, 1), .2)
    d = add('dizzy', 'fffaf0', .3, wear=0, grain=.05, ao=0)
    for s in (-1, 1): d.decal('dizzy', projector('dz%d' % s, K(s * .62, -1.3, 8.75), X, Z, .92, .92, 1), .1)
    add('lid', '5fb3e0', .45, wear=0, grain=.3); add('brow', 'f4f1ea', .5, wear=0, grain=.4); add('tooth', 'fff6e0', .25, wear=0, grain=.2, ao=.5); add('mouth', '4f1024', .5, wear=0, grain=.2); add('tongue', 'ee6a72', .4, wear=0, grain=.3); add('mole', '3a1620', .5, wear=0)
    add('sock', 'fffaf2', .8, wear=0, grain=.4, ao=.8); add('trunks', 'fff6e4', .75, wear=.1, grain=.3, image='dots', image_scale=1.5)
    add('ring', 'ffd21c', .28, wear=.2, grain=.4, ao=.7); add('ring2', '19bfc4', .28, wear=.2, grain=.4, ao=.7); add('horse', 'ff8f2a', .3, wear=.2, grain=.4, ao=.7); add('ink', '1c1a2c', .4, wear=0)
    add('plug', 'ff2f88', .4, wear=.25, wear_col='ff9cc8', grain=.4); add('steel', 'c3ced6', .28, .8, wear=.4); add('plaster', 'f7c79c', .7, wear=.2, grain=.4); add('bruise', '8a5a86', .5, wear=0); add('weed', '3f8f3a', .45, wear=.4, wear_col='8fce4a', grain=.9)
    nt = bpy.data.materials['KK robe'].node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); t.projection = 'FLAT'; q = nt.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'Cloth'; nt.links.new(q.outputs['Vector'], t.inputs[0])      # the pattern runs round the robe
    b = add('board', 'ffb01e', .25, .35, wear=.5, wear_col='fff0b0', grain=.5)
    w = {k: v.finish() for k, v in p.items()}
    import water; w["water"] = water.water_material(); return w


# ------------------------------------------------------------------ body
def tan_tint(c, n):
    """Spray tan: only what sticks out of the robe is brown."""
    x, y, z = (c - np.array(Q, F)).T; col = np.tile(PALE, (len(c), 1)); ax = np.abs(x)
    col += (PALE_D - col) * (st(-n[:, 2], .2, .9) * .5); col += (BLUSH - col) * (1 - st(np.sqrt((ax - 1.0) ** 2 + (y + 2.0) ** 2 + (z - 5.35) ** 2), .08, .34)) * .75
    kn = 1 - st(np.sqrt((ax - 1.3) ** 2 + (y + .8) ** 2 + (z - 1.45) ** 2), .15, .5); col += (BLUSH - col) * kn * .5
    neck = st(z + .12 * np.sin(x * 5 + y * 3), 6.62, 6.72) * (1 - st(ax, 1.3, 1.6)); col += (TAN - col) * neck; return col


def body(M):
    pr = []; wt = []
    def a(bone, f, k=.35): pr.append(('+', f, k)); wt.append((bone, f))
    a('pelvis', ell(K(0, .05, 2.75), (1.75, 1.45, .95))); a('belly', ell(K(0, -.55, 3.75), (2.2, 1.95, 1.6)), .5); a('spine', ell(K(0, .35, 4.1), (1.85, 1.35, 1.5)), .5); a('chest', ell(K(0, .1, 5.7), (2.0, 1.3, 1.25)), .6)
    for s, t in ((1, '.L'), (-1, '.R')):
        a('chest', ell(K(s * .92, -.95, 5.45), (1.0, .72, .72), (.15, 0, s * .15)), .25); a('clavicle' + t, cone(K(s * .45, .1, 6.65), K(s * 1.95, .1, 6.35), .6, .72), .4)
        S, E, W = [K(s * q[0], q[1], q[2]) for q in (SHO, ELB, WRI)]; a('upperarm' + t, ell(S, (.9, .88, .9)), .3); a('upperarm' + t, cone(S, E, .8, .62), .25); a('upperarm' + t, ell(S.lerp(E, .55) + V((0, .3, -.25)), (.5, .5, .7)), .3)
        a('forearm' + t, cone(E, E.lerp(W, .4), .62, .7), .25); a('forearm' + t, cone(E.lerp(W, .4), W, .7, .5), .2)
        a('thigh' + t, cone(K(s * .9, .05, 2.6), K(s * 1.28, -.2, 1.5), 1.0, .7), .3); a('calf' + t, cone(K(s * 1.3, -.2, 1.5), K(s * 1.45, .1, .55), .66, .46), .25); a('calf' + t, ell(K(s * 1.4, .25, 1.15), (.5, .48, .55)), .25)
    pr.append(('-', ell(K(0, -2.5, 3.65), (.14, .3, .17)), .14)); pr.append(('+', cone(K(0, 0, 6.5), K(0, -.12, 7.3), .95, .88), .3)); wt.append(('neck', pr[-1][1]))
    o = solid_('KK_S0123_Body', pr, 9000, M['skin'], .07, .2); soft(o, wt, .2); tint(o, tan_tint); out = [o]
    # spotted trunks
    ps = [('+', ell(K(0, .02, 2.75), (1.95, 1.66, .95)), 0)]; ws = [('pelvis', ell(K(0, .02, 2.95), (1.95, 1.65, .8)))]
    for s, t in ((1, '.L'), (-1, '.R')): f = cone(K(s * .95, .02, 2.4), K(s * 1.25, -.18, 1.75), 1.12, .98); ps.append(('+', f, .2)); ws.append(('thigh' + t, f))
    ps.append(('&', lambda P: np.maximum(F(Q.z + 1.62) - P[2], P[2] - F(Q.z + 3.2)), .1)); sh = solid_('KK_S0123_Trunks', ps, 2200, M['trunks'], .07, .2); soft(sh, ws, .35); out.append(sh)
    # stockings and golden flip-flops with a heel
    for s, t in ((1, '.L'), (-1, '.R')):
        f = [('calf' + t, cone(K(s * 1.33, -.17, 1.32), K(s * 1.45, .1, .5), .72, .52)), ('calf' + t, ell(K(s * 1.4, .26, 1.1), (.55, .53, .55))), ('foot' + t, ell(K(s * 1.5, -.4, .42), (.6, .98, .36), (0, 0, s * .12)))]; ps = [('+', q, .2) for _, q in f] + [('+', ell(K(s * 1.56, -1.1, .4), (.5, .5, .3)), .12), ('&', lambda P: P[2] - F(Q.z + 1.3), .06)]
        o = solid_('KK_S0123_Stocking' + t, ps, 1100, M['sock'], .055); soft(o, f, .2); out.append(o); m = Mesh(); R = Matrix.Rotation(s * .12, 3, 'Z'); q = lambda x, y, z: K(s * 1.5, -.42, 0) + R @ V((x, y, z))
        m.loft([(q(0, 0, z), R @ X * w, R @ Y * l) for z, w, l in ((.02, .68, 1.2), (.05, .72, 1.25), (.16, .72, 1.25), (.19, .68, 1.2))], M['gold'], 20, k=.8); m.tube([q(x, -.35, z) for x, z in ((-.68, .18), (-.62, .55), (-.3, .8), (0, .86), (.3, .8), (.62, .55), (.68, .18))], (.05, .2), M['velvet'], 8, axis=X); m.ball(q(0, -.42, .92), (.26, .2, .22), M['gem'], 10, 6); m.lathe(K(s * 1.36, -.12, 1.42), V((s * .1, .3, -1)), [(-.1, .72), (-.06, .82), (.1, .8), (.14, .7)], M['robe'], 16)
        out.append(put(m.build('KK_S0123_Shoe' + t), {'foot' + t: np.ones(len(m.v)) * (1 - np.arange(len(m.v)) // (len(m.v) - 64)).clip(0, 1), 'calf' + t: np.ones(len(m.v)) * (np.arange(len(m.v)) // (len(m.v) - 64)).clip(0, 1)}))
    # hands: plump, tanned to the wrist
    for s, t in ((1, '.L'), (-1, '.R')):
        c = K(s * WRI[0], WRI[1], WRI[2]); H = hand_frame(s); at = lambda u, v, w, c=c, H=H: c + H @ V((u, v, w)); pr = [('+', cone(at(0, 0, -.15), at(0, 0, .45), .5, .55), 0), ('+', rbox(at(0, .08, .82), (.68, .42, .6), .34, H), .2)]; ws = [('hand' + t, pr[0][1]), ('hand' + t, pr[1][1])]
        for i in range(4): u = -.5 + .335 * i; L = 1 - .08 * abs(i - 1.4); f = chain([at(u, .1, 1.18), at(u, .52, 1.24 + .06 * L), at(u, .86, .95), at(u, .76, .6), at(u, .5, .56)], [.23, .24, .22, .2, .16], .04); pr.append(('+', f, .04)); ws.append(('fingers' + t, chain([at(u, .35, 1.25), at(u, .86, .95), at(u, .62, .57)], [.22, .22, .19])))
        f = chain([at(-s * .46, .15, .38), at(-s * .74, .48, .55), at(-s * .64, .84, .66), at(-s * .32, 1.04, .7)], [.3, .26, .24, .18], .05); pr.append(('+', f, .08)); ws.append(('thumb' + t, chain([at(-s * .7, .42, .53), at(-s * .32, 1.04, .7)], [.25, .2])))
        o = solid_('KK_S0123_Hand' + t, pr, 1700, M['skin'], .042); soft(o, ws, .12)
        def ht(p, n, c=c, H=H, at=at):
            l = (p - np.array(c, F)) @ np.array(H, F); k = st(l[:, 2] + .07 * np.sin(l[:, 0] * 9), -.02, .08); col = np.tile(PALE, (len(p), 1)); col += (TAN - col) * k
            for i in range(4): d = 1 - st(np.linalg.norm(p - np.array(at(-.5 + .335 * i, .6, 1.42), F), axis=1), .08, .34); col += (ROSE - col) * d * .5
            return col
        tint(o, ht); out.append(o); m = Mesh(); u, v = H.col[0], H.col[1]; cc = at(-.5 + .335 * (2 if s > 0 else 1), .62, 1.27); m.tube([cc + u * 0 + (H.col[1] * cos(e) + H.col[2] * sin(e)) * .25 for e in np.linspace(0, tau, 13)[:-1]], .07, M['gold'], 6, axis=u, closed=True); m.ball(cc + (H.col[1] * .3 + H.col[2]).normalized() * .33, .17, M['rubber' if s > 0 else 'gem'], 10, 6); out.append(put(m.build('KK_S0123_Ring_Hand' + t), 'fingers' + t))
    return out


def head_tint(c, n):
    x, y, z = (c - np.array(Q, F)).T; ax = np.abs(x); col = np.tile(TAN, (len(c), 1)); spot = lambda px, py, pz, a, b: 1 - st(np.sqrt((ax - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2), a, b)
    for q, w, k in ((spot(0, -2.2, 8.42, .1, .5), ROSE, .5), (spot(.98, -1.35, 8.12, .28, .46), C_('ff5f5a'), .85), (spot(1.62, -.1, 8.5, .1, .5), ROSE, .6)): col += (w - col) * q * k
    col += (PALE - col) * st(z + .06 * np.sin(x * 4), 9.32, 9.42)      # where the wig always sits
    col += (TAN_D - col) * st(-n[:, 2], .3, .95) * .35
    mz = 7.72 + .2 * x + .16 * x * x; h = .22 * np.sqrt(np.clip(1 - (ax / .72) ** 2.2, 0, 1)); dz = np.abs(z - mz); front = st(-y, .9, 1.1); lip = (1 - st(dz - h, np.where(z < mz, .13, .05), np.where(z < mz, .2, .11))) * (1 - st(ax, .66, .8)) * front; col += (C_('c4553f') - col) * lip * .85
    gone = (1 - st(dz - h, .0, .03)) * (1 - st(ax, .68, .74)) * st(y, -1.72 + .3 * x * x, -1.62 + .3 * x * x) * front; col += (C_('4f1024') - col) * gone; return col


def head(M):
    out = []; line = lambda x: 7.72 + .2 * x + .16 * x * x       # a crooked, satisfied smile
    pr = [('+', ell(K(0, -.1, 8.85), (1.5, 1.4, 1.3)), 0), ('+', rbox(K(0, -.3, 7.9), (1.48, 1.18, .85), .75), .5), ('+', ell(K(0, -1.05, 7.2), (.62, .55, .42)), .25), ('+', ell(K(0, -.55, 6.95), (1.12, .8, .45)), .3)]
    for s in (-1, 1): pr += [('+', ell(K(s * .98, -.95, 8.05), (.55, .52, .5)), .3), ('-', ell(K(s * .62, -1.55, 8.75), (.5, .34, .5)), .16), ('+', ell(K(s * 1.55, .0, 8.45), (.2, .36, .5), (0, s * .2, -s * .3)), .1), ('-', ell(K(s * 1.72, -.14, 8.46), (.13, .19, .3), (0, s * .2, -s * .3)), .08)]
    pr += [('+', cone(K(0, -1.35, 8.95), K(0, -1.75, 8.45), .16, .24), .22), ('+', ell(K(0, -1.95, 8.42), (.34, .42, .3), (-.35, 0, 0)), .12)]      # nose in the air
    for s in (-1, 1): pr += [('+', ell(K(s * .27, -1.72, 8.32), (.19, .22, .17)), .08), ('-', ell(K(s * .15, -2.05, 8.16), (.085, .13, .08)), .05)]
    g = [(x, -1.62 + .3 * x * x, line(x)) for x in (-.72, -.4, 0, .4, .72)]; pr += [('+', chain([K(x, y + .02, z + .24) for x, y, z in g], [.02, .06, .08, .06, .02], .03), .12), ('+', chain([K(x * .95, y - .02, z - .29 + .1 * x * x) for x, y, z in g], [.05, .11, .15, .11, .05], .03), .1)]
    def slot(P):
        x, y, z = P[0] - F(Q.x), P[1] - F(Q.y), P[2] - F(Q.z); ax = np.abs(x); c = F(7.72) + F(.2) * x + F(.16) * x * x; h = F(.22) * np.sqrt(np.clip(1 - (ax / F(.72)) ** 2.2, 0, 1)) + F(.01); return np.maximum(np.maximum(np.abs(z - c) - h, ax - F(.72)) * F(.8), y + F(.95))
    slot.box = (np.array(K(-.9, -2.2, 7.3)), np.array(K(.9, -.9, 8.2))); pr.append(('-', slot, .04))
    o = solid_('KK_S0123_Head', pr, 6400, M['skin'], .04, .15); c = coords(o) - np.array(Q, F); x, y, z = c.T; low = np.clip((line(x) - z) / .08 + .5, 0, 1) * st(-y, .3, 1.1)[:, 0]; nk = 1 - st(z, 6.75, 7.15)[:, 0]; low *= 1 - nk
    put(o, {'jaw': low, 'neck': nk, 'head': (1 - low) * (1 - nk)}); tint(o, head_tint); out.append(o)
    m = Mesh()
    for i in range(-3, 4): px = i * .175; m.box(K(px, -1.42 + .3 * px * px, line(px) + .13), (.086, .07, .13), M['gold' if i == 2 else 'tooth'], .035, (0, -.2, .5 * px))
    out.append(put(m.build('KK_S0123_Teeth'), 'head')); m = Mesh(); m.ball(K(.03, -1.05, 7.5), (.45, .4, .1), M['tongue'], 14, 7); out.append(put(m.build('KK_S0123_Tongue'), 'jaw')); m = Mesh(); m.ball(K(-1.02, -1.42, 7.86), .065, M['mole'], 8, 5); out.append(put(m.build('KK_S0123_Mole'), 'head'))
    for s, t in ((1, '.L'), (-1, '.R')):
        e = K(s * .62, -1.2, 8.75); m = Mesh(); m.ball(e, (.5, .48, .5), M['eye'], 22, 14, (pi / 2, 0, 0)); out.append(put(m.build('KK_S0123_Eye' + t), 'eye' + t)); f = ell(e, (.555, .555, .555)); zc = e.z + .14
        l = solid_('KK_S0123_Lid' + t, [('+', f, 0), ('&', lambda P, zc=zc, e=e: F(zc) - P[2] - (P[1] - F(e.y)) * F(.02), .05)], 260, M['lid'], .045); out.append(put(l, 'lid' + t))
        m = Mesh(); lock(m, [K(s * .1, -1.66, 9.2), K(s * .42, -1.74, 9.46), K(s * .85, -1.6, 9.58), K(s * 1.22, -1.28, 9.36)], [.05, .12, .11, .01], M['brow'], 10, 3, Z, .8); out.append(put(m.build('KK_S0123_Brow' + t), 'brow' + t))
    m = Mesh(); [m.ball(K(s * .62, -.98, 8.75), (.5, .1, .5), M['dizzy'], 20, 8, (0, 0, s * .08)) for s in (-1, 1)]; out.append(put(m.build('KK_S0123_Dizzy'), 'dizzy'))
    m = Mesh()      # his own three hairs
    for i in (-1, 0, 1): lock(m, [K(i * .1, .1, 10.05), K(i * .2, .0, 10.45), K(i * .42 + .1, -.2, 10.6)], [.035, .03, .005], M['mole'], 5)
    out.append(put(m.build('KK_S23_Three_Hairs'), 'head'))
    m = Mesh(); e = K(-.62, -1.2, 8.75); lock(m, [K(-.12, -1.56, 8.42), K(-.62, -1.68, 8.2), K(-1.12, -1.42, 8.5)], [.06, .13, .05], M['bruise'], 8, 3, Z, .5); out.append(put(m.build('KK_S23_Black_Eye'), 'head')); return out


# ------------------------------------------------------------------ wig, crown
def wig(M):
    out = []; W_, W2 = M['foam'], M['foam2']
    def side(m, s, n, first=0, tone=0):
        for i in range(first, n):
            z = 8.95 - .92 * i; x = 1.72 + .2 * sin(i * .9) + .12 * i; r = .66 - .03 * i
            for y, k in ((-.35, 1), (.75, .94)): scroll(m, K(s * x, y - .1 * i, z - .06 * (y > 0)), r * k, 1.9, .62, W2 if (i + (y > 0) + tone) % 3 == 1 else W_, X * -s, Z, Y, .34, 6, .7, start=pi * .5 + .5 * i, steps=11)
    def top(m, skew=0):
        # two high rolls, parted in the middle, and a cascade of level curls at the back
        for s in (-1, 1): scroll(m, K(s * .78, -.35, 10.0), .82, 2.0, .95, W_, X * -s, Z, Y, .32, 8, .75, start=pi * .15, steps=12); scroll(m, K(s * .66, .85, 10.05), .72, 1.9, .5, W2, X * -s, Z, Y, .32, 6, .75, start=pi * .2, steps=10)
        for s in (-1, 1): lock(m, [K(s * .08, -1.32, 9.7), K(s * .55, -1.6, 9.95), K(s * 1.15, -1.32, 9.75), K(s * 1.5, -.75, 9.35)], [.16, .3, .28, .2], W_, 9, 3, Z)
        m.ball(K(0, -.62, 9.95), (1.15, .78, .62), W_, 16, 8); [lock(m, [K(s * .1, -1.25, 9.72), K(s * .3, -1.42, 10.05), K(s * .75, -1.2, 10.35)], [.2, .27, .1], W2 if s > 0 else W_, 9, 3, Z) for s in (-1, 1)]
        for j in range(5):
            z = 9.55 - .78 * j; w = 1.25 + .12 * j
            for i in (-1, 0, 1): scroll(m, K(i * w * .72, 1.42 + .07 * j - .12 * abs(i), z - .1 * abs(i)), .5, 1.6, w * .37, W2 if (i + j) % 3 == 0 else W_, Y, Z, X, .36, 6, .92, start=pi * .5, steps=8)
    cap = lambda n, cut=None: solid_(n, [('+', ell(K(0, .12, 9.05), (1.62, 1.5, 1.32)), 0), ('&', lambda P: F(Q.z + 9.25) - P[2] - (P[1] - F(Q.y) + F(.75)) * F(1.1), .1)] + ([('-', cut, .1)] if cut else []), 700, W2, .08)
    a = put(cap('c'), 'wig'); m = Mesh(); top(m); b = put(m.build('t'), 'wig'); L = [a, b]
    for s, t in ((1, '.L'), (-1, '.R')): m = Mesh(); side(m, s, 4); L.append(put(m.build('s'), 'wig' + t))
    out.append(join('KK_S0_Wig', L))
    # slipped to one side, curls missing
    a = put(cap('c'), 'wig'); m = Mesh(); top(m); b = put(m.build('t'), 'wig'); L = [a, b]
    for s, t, n in ((1, '.L', 4), (-1, '.R', 2)): m = Mesh(); side(m, s, n, 0, 1); L.append(put(m.build('s'), 'wig' + t))
    o = join('KK_S1_Wig', L); T = Matrix.Translation(K(0, 0, 8.9)) @ Matrix.Rotation(radians(17), 4, 'Y') @ Matrix.Rotation(radians(6), 4, 'X') @ Matrix.Translation(-K(0, 0, 8.9) + V((.18, .05, -.1))); o.data.transform(T); out.append(o)
    # one sad half
    m = Mesh(); side(m, 1, 4, 0); a = put(m.build('s'), 'wig.L'); m = Mesh(); scroll(m, K(.95, .15, 9.95), .66, 1.9, .8, W_, -X, Z, Y, .32, 9, .75, start=.5, steps=9); scroll(m, K(.8, 1.2, 9.3), .5, 1.5, .5, W2, Y, Z, X, .36, 8, .9, start=pi * .5, steps=8); lock(m, [K(1.5, -.9, 9.4), K(1.0, -1.3, 9.75), K(.35, -1.25, 9.98), K(-.2, -.95, 10.1)], [.2, .2, .13, .01], W_, 8, 3, Z); b = put(m.build('t'), 'wig'); o = join('KK_S2_Wig', [a, b]); o.data.transform(Matrix.Translation(V((.12, 0, -.35)))); out.append(o)
    # what floats in the puddle at the end
    g = K(0, .1, 8.5); P_ = lambda e, r, z: g + V((sin(e) * r, -cos(e) * r, z)); m = Mesh(); m.ball(g + Z * .7, (1.5, 1.4, 1.05), W2, 18, 9)
    for i in range(8): e = tau * (i + .5) / 8; d = V((sin(e), -cos(e), 0)); scroll(m, P_(e, 1.42, .6), .64, 1.8, .42, W2 if i % 3 == 1 else W_, d.cross(Z), Z, d, .33, 7, .8, start=pi * .5, steps=11)
    for i in range(5): e = tau * (i + (.5 if i else .62)) / 5; e += .25 * (i == 0); d = V((sin(e), -cos(e), 0)); scroll(m, P_(e, .98, 1.42), .5, 1.7, .4, W_ if i % 2 else W2, d.cross(Z), Z, d, .34, 7, .8, start=pi * .4, steps=10)
    for s in (-1, 1): scroll(m, g + V((s * .58, .25, 1.95)), .6, 1.9, .8, W_, X * -s, Z, Y, .32, 8, .78, start=pi * .15, steps=11)
    for i, e in enumerate((-.75, .7, 1.75, -1.8, 2.7)): d = V((sin(e), -cos(e), 0)); u = d.cross(Z); q = 1 if i % 2 else -1; scroll(m, P_(e, 2.75, .2), .62, 1.9, .24, W2 if i % 2 else W_, u * q, d, Z, .34, 7, .8, start=pi * 1.15, steps=11); lock(m, [P_(e, 1.3, .75), P_(e, 1.75, .5), P_(e, 2.15, .24) + u * q * .3], [.36, .32, .2], W2 if i % 2 else W_, 9, 3)      # long curls lie on the ground
    a = put(m.build('w'), 'wig'); m = Mesh(); c = g + V((-.1, -.98, 1.78)); R_ = M['rubber']; m.ball(c, (.5, .36, .34), R_, 16, 9)      # a crab has moved in. It hangs on the bone wig.L
    for s in (-1, 1):
        lock(m, [c + V((s * .17, -.1, .2)), c + V((s * .19, -.16, .5))], [.07, .06], R_, 7, 1); m.ball(c + V((s * .19, -.18, .62)), (.17, .17, .19), M['sock'], 12, 7); m.ball(c + V((s * .18, -.32, .63)), (.08, .06, .1), M['ink'], 9, 5)
        lock(m, [c + V((s * .42, -.05, .05)), c + V((s * .72, -.12, .12)), c + V((s * .78, -.16, .42))], [.11, .1, .1], R_, 8, 3); h = c + V((s * .78, -.17, .6)); m.ball(h, (.2, .15, .2), R_, 11, 7)
        for k in (-1, 1): lock(m, [h + V((k * .1, 0, .08)), h + V((k * .2, 0, .28)), h + V((k * .06, 0, .46))], [.11, .1, .02], R_, 7, 3)
    b = put(m.build('crab'), 'wig.L'); out.append(join('KK_S3_Wig', [a, b])); return out


def crown(M):
    """A ring of golden surfboards."""
    out = []
    def one(name, bent, low=0):
        m = Mesh(); c = K(0, .05, 10.35); G, G2 = M['gold'], M['gold2']; m.lathe(c, Z, [(0, 1.18), (0, 1.36), (.1, 1.42), (.18, 1.36), (.55, 1.38), (.62, 1.45), (.72, 1.38), (.72, 1.2), (.0, 1.18)], G, 32, cap=False)
        m.ball(c + Z * .55, (1.2, 1.2, .95), M['velvet'], 20, 8)
        for i in range(12): e = tau * (i + .5) / 12; m.ball(c + V((sin(e) * 1.38, -cos(e) * 1.38, .36)), (.15, .15, .15) if i % 2 else (.2, .2, .2), M['foam'] if i % 2 else M['gem'], 8, 5)
        for i in range(7):
            e = tau * i / 7; d = V((sin(e), -cos(e), 0)); u = V((cos(e), sin(e), 0)); L = 2.0 if i == 0 else 1.55; lean = .22; ax = (Z + d * lean).normalized(); base = c + d * 1.3 + Z * .6
            if bent and i == 1: ax = (Z * .25 + d + u * .3).normalized(); L = 1.2
            if bent and i == 6: L = .75
            nrm = ax.cross(u).normalized(); prof = [(0, .2), (.12, .29), (.35, .38), (.6, .37), (.8, .27), (.93, .14), (1, .02)]; prof = prof[:5] if bent and i == 6 else prof
            m.loft([(base + ax * L * t, u * w, nrm * .085) for t, w in prof], G, 10, k=.8); m.tube([base + ax * L * t - nrm * .085 * (1 if nrm.dot(d) < 0 else -1) for t in (.1, .5, .86 if not (bent and i == 6) else .6)], .035, M['rubber'], 5); m.ball(base + ax * L * .45 + d * .1, (.13, .13, .13), M['gem'] if i % 2 == 0 else M['rubber'], 8, 5)
            if not (bent and i in (1, 6)): m.ball(base + ax * (L + .1), .13, G2, 8, 5)
        o = m.build(name); o.data.transform(Matrix.Translation((0, 0, -low))); return put(o, 'crown')
    out.append(one('KK_S0_Crown', False)); out.append(one('KK_S13_Crown', True)); out.append(one('KK_S2_Crown', True, .8)); return out      # no wig, so it slides down to his brows


# ------------------------------------------------------------------ robe, ring, scepter, board
def cloth(o):
    """Where the pattern sits: six repeats round the body, a lily on each side of the chest."""
    c = coords(o) - np.array(Q, F); x, y, z = c.T; zs = np.array([1, 2.2, 3.2, 4.2, 5.4, 6.18, 6.75]); L = np.array([5.95, 4.72, 3.7, 2.7, 1.5, .85, 0]); k = 6 / tau; q = np.zeros((len(c), 3), F); q[:, 0] = np.arctan2(x, y) * k + .25; q[:, 1] = .25 + (1.75 - np.interp(z, zs, L)) / 3.08
    o.data.attributes.new('Cloth', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', q.ravel()); return o


def robe(M):
    out = []; R0, L_ = M['robe'], M['lining']
    def shape(gap, wild=0, hem0=1.05):
        def f(u, v):
            """u from his right front edge round the back to the left front edge, v from the collar to the hem"""
            e = -pi + gap + (tau - 2 * gap) * u; back = .5 + .5 * cos(e); x_, y_ = sin(e), cos(e); z = 6.75 - (6.75 - (hem0 - .5 * back ** 2)) * v
            rx = np.interp(v, [0, .1, .24, .45, .62, .8, 1], [1.05, 2.0, 2.95, 3.05, 3.2, 3.15, 3.35]); ry = np.interp(v, [0, .1, .24, .45, .62, .8, 1], [1.0, 1.62, 2.12, 2.55, 2.85, 2.75, 2.8]); f_ = max(0, v - .25); w = 1 + f_ * .09 * sin(e * 11 + 1) + wild * .05 * sin(e * 23) * v
            if abs(x_) > .55 and v < .5: rx *= 1 - .0 * v
            yy = y_ * ry * w + .05; yy = yy if yy < 1.7 else 1.7 + .55 * (1 - math.exp(-(yy - 1.7) / .55)); return K(x_ * rx * w, yy, z - wild * .55 * max(0, v - .9) * 10 * abs(sin(e * 9)) * .12)
        return f
    def weights(o, soft_=1):
        c = coords(o) - np.array(Q, F); x, y, z = c.T; up = st(z, 4.6, 6.1)[:, 0]; back = st(y, .2, 1.4)[:, 0]; low = 1 - st(z, 2.2, 3.9)[:, 0]; L = st(x, -.3, .3)[:, 0]; d = 1 - up; put(o, {'chest': up, 'cape_1': d * back * (1 - low), 'cape_2': d * back * low, 'cape_side.L': d * (1 - back) * L, 'cape_side.R': d * (1 - back) * (1 - L)}); return o
    def trim(m, f, gap, foamy=True, hem=True):
        pts = [f(0, v) for v in np.linspace(.03, 1, 13)] + ([f(u, 1) for u in np.linspace(.03, .97, 34)] if hem else []) + [f(1, v) for v in np.linspace(1, .03, 13)]; rnd = random.Random(3)
        for i, p in enumerate(pts): r = .34 + .06 * sin(i * 2.4); m.ball(V(p), (r * 1.12, r * 1.05, r), M['foam'] if i % 4 else M['foam2'], 7, 5)
        for i in range(0, len(pts), 3): p = V(pts[i]); n = V((p.x - Q.x, p.y - Q.y, 0)).normalized(); lock(m, [p + n * .3, p + n * .42 - Z * .22, p + n * .4 - Z * .44], [.07, .08, .01], M['ink'], 5, 1)
    f = shape(.1); m = Mesh(); sheet(m, f, 46, 13, R0, L_, .1); trim(m, f, .1); a = cloth(m.build('a')); weights(a); m = Mesh()      # collar and clasp
    for i in range(22): e = tau * i / 22; r = .42 + .05 * sin(i * 2.1); m.ball(K(sin(e) * 1.45, .05 - cos(e) * 1.2, 6.72 + .18 * cos(e) * -1), (r, r, r * .9), M['foam'] if i % 3 else M['foam2'], 10, 6)
    m.lathe(K(0, -2.0, 6.1), V((0, -1, .15)), [(-.1, .5), (.02, .52), (.12, .42), (.16, .001)], M['gold'], 20, cap=False); m.ball(K(0, -2.2, 6.13), (.24, .16, .24), M['gem'], 12, 7); b = put(m.build('b'), 'chest'); out.append(join('KK_S0_Robe', [a, b]))
    f = shape(.62, 1, 1.5); rnd = random.Random(5); H = {(rnd.randrange(8, 56), rnd.randrange(12, 20)) for _ in range(9)}; m = Mesh()
    def hole(u, v):
        i, j = int(u * 64), int(v * 22); return any(abs(i - a) <= 1 and abs(j - b) <= (1 if a % 2 else 0) for a, b in H) or (v > .8 and (sin(u * 71) + .6 * sin(u * 131 + 2)) > .75 - (v - .8) * 3.4)
    sheet(m, f, 52, 18, R0, L_, .1, hole=hole); trim(m, f, .62, hem=False); a = cloth(m.build('a')); weights(a); m = Mesh()
    for i in range(19): e = tau * (i + 1.6) / 22; r = .42 + .05 * sin(i * 2.1); m.ball(K(sin(e) * 1.45, .05 - cos(e) * 1.2, 6.72 - .18 * cos(e)), (r, r, r * .9), M['foam'] if i % 3 else M['foam2'], 10, 6)
    b = put(m.build('b'), 'chest'); out.append(join('KK_S1_Robe', [a, b])); m = Mesh()      # a scrap of collar is all that stays
    for i in range(15): e = tau * (i + 4) / 24; r = .36 + .06 * sin(i * 2.1); m.ball(K(sin(e) * 1.42, .05 - cos(e) * 1.18, 6.68), (r, r, r * .85), M['foam'] if i % 3 else M['foam2'], 9, 6)
    g = lambda u, v: K(-1.6 + 2.6 * u, 1.35 + .25 * v + .1 * sin(u * 9), 6.5 - (1.5 + .5 * sin(u * 14)) * v); sheet(m, g, 14, 5, R0, L_, .09); out.append(put(cloth(m.build('KK_S23_Scrap')), 'chest')); return out


def swim_ring(M):
    m = Mesh(); c = K(0, -.1, 3.75); N = 40; q = [c + V((sin(e) * 2.5, -cos(e) * 2.3, 0)) for e in np.linspace(0, tau, N + 1)[:-1]]; rows = []
    for i in range(10):
        a = [c + V((sin(e) * 2.5, -cos(e) * 2.3, 0)) for e in np.linspace(tau * i / 10 - .02, tau * (i + 1) / 10 + .02, 6)]; m.tube(a, .74, M['ring' if i % 2 else 'ring2'], 16, axis=Z)
    m.ball(c + V((-1.5, -2.0, .62)), (.14, .14, .16), M['sock'], 9, 5); a = put(m.build('r'), 'ring'); m = Mesh(); h = c + V((0, -2.75, .4)); O, O2 = M['horse'], M['ring']      # the royal steed
    W_ = lambda y, z: h + V((0, y, z)); lock(m, [W_(.1, -.1), W_(-.5, .3), W_(-.62, .75), W_(-.3, 1.2), W_(-.25, 1.55)], [.6, .62, .5, .4, .42], O, 14, 4); m.ball(W_(-.5, 1.75), (.62, .74, .6), O, 18, 10)
    lock(m, [W_(-1.0, 1.66), W_(-1.5, 1.45), W_(-1.92, 1.42)], [.36, .24, .34], O, 14, 3); m.ball(W_(-1.98, 1.42), (.3, .1, .3), O2, 12, 6)
    for i, (y, z) in enumerate([(-.55, 2.38), (-.1, 2.3), (.2, 1.98), (.22, 1.55), (.1, 1.15), (-.1, .8)]): m.ball(W_(y, z), (.13, .27, .27), O2, 10, 6)
    for s in (-1, 1):
        m.ball(h + V((s * .46, -.82, 1.95)), (.24, .27, .3), M['sock'], 12, 7); m.ball(h + V((s * .57, -.98, 1.97)), (.13, .15, .18), M['ink'], 9, 6); m.ball(h + V((s * .5, -.62, 1.5)), (.14, .16, .12), M['ring2'], 8, 5)
        lock(m, [h + V((s * .35, -.05, .7)), h + V((s * .85, .15, .95)), h + V((s * 1.05, .3, .75))], [.2, .26, .04], O2, 8, 3, Z, .4)
    b = m.build('h'); b.data.transform(HIP); b = put(b, 'horse'); return [join('KK_S123_Swim_Ring', [a, b])]


def scepter(M):
    """A golden plunger. Rubber cup up, like an orb."""
    m = Mesh(); g = grip(-1); T, B = g + Z * 4.1, g - Z * 3.3; m.tube([B, g - Z * 1.2, g + Z * 1.2, T], [.15, .17, .17, .16], M['gold'], 12); m.ball(B - Z * .1, .3, M['gem'], 12, 7)
    for z in (-2.6, -1.0, 1.0, 2.4, 3.6): m.lathe(g + Z * z, Z, [(-.14, .17), (-.1, .26), (.1, .26), (.14, .17)], M['gold2'], 14)
    m.lathe(T, Z, [(-.15, .2), (.0, .42), (.25, .52), (.45, .75), (.85, 1.05), (1.2, 1.2), (1.28, 1.26), (1.42, 1.26), (1.46, 1.18), (1.38, 1.06), (.95, .9), (.6, .6), (.5, .001)], M['rubber'], 26, cap=False)
    for i in range(6): e = tau * i / 6; m.ball(T + V((cos(e) * .5, sin(e) * .5, .12)), .13, M['foam'], 7, 4)
    return [put(m.build('KK_S0123_Scepter'), 'scepter')]


def board(M):
    m = Mesh(); BL, BW = 5.3, 1.95; w = lambda t: BW * max(0, 1 - abs(t) ** 3) ** .62 * (1 - .06 * t); rk = lambda t: (.75 * max(0, -t) ** 2.6 + .3 * max(0, t) ** 3); ts = [sin(pi / 2 * q) * .9995 for q in np.linspace(-1, 1, 27)]; P = lambda x, t, z: V((x, -1.45 + t * BL, D - .24 + rk(t) + z))
    m.loft([(P(0, t, 0), X * max(w(t), .03), Z * (.2 if abs(t) < .97 else .1)) for t in ts], M['board'], 18, k=.55)
    for s in (-1, 1): m.tube([P(s * w(t) * .985, t, 0) for t in ts], (.13, .15), M['velvet'], 7, axis=Z)
    a = put(m.build('KK_S0123_Board'), 'board'); m = Mesh(); cw = 1.32       # red carpet, rolled over the nose
    f = lambda u, v: (lambda t: P((u - .5) * 2 * min(cw, w(t) * .82), t, .235 + .02 * sin(v * 40)))(-.93 + 1.75 * v); sheet(m, f, 6, 26, M['carpet'], M['lining'], .06)
    for s in (-1, 1): m.tube([V(f(.5 + s * .46, v)) + Z * .05 for v in np.linspace(0, 1, 20)], (.09, .035), M['gold'], 6, axis=X)
    e0 = V(f(.5, 0)); scroll(m, e0 + V((0, -.22, -.02)), .3, 1.4, 1.05, M['carpet'], Y, Z, X, .25, 8, .98, start=pi * .5, steps=9)
    for i in range(9): x = (i - 4) * .27; q = V(f(.5, 1)) + X * x; lock(m, [q, q + V((0, .28, .02)), q + V((0, .5, -.02))], [.06, .07, .03], M['gold'], 5)
    # medal on the nose: K, first of his name
    c = P(0, -.62, .3); m.lathe(c, Z, [(0, .92), (.08, .95), (.16, .86), (.13, .76), (.1, .001)], M['gold'], 28, cap=False); k = lambda x, y: c + V((x, -y, .17))
    for q in ([(-.32, .45), (-.32, -.45)], [(.34, .45), (-.26, -.02)], [(-.12, .1), (.36, -.45)]): m.tube([k(*p) for p in q], (.1, .06), M['velvet'], 6, axis=Z.cross(k(*q[1]) - k(*q[0])))
    b = put(m.build('KK_S0123_Carpet'), 'board'); m = Mesh()
    for x in (-.95, 0, .95): p = P(x, .8 - .05 * abs(x), -.15); m.loft([(p, (0, .6, 0), (.09, 0, 0)), (p + V((0, .25, -.6)), (0, .42, 0), (.07, 0, 0)), (p + V((0, .6, -1.1)), (0, .14, 0), (.04, 0, 0))], M['velvet'], 9)
    return [a, b, put(m.build('KK_S0123_Fins'), 'board')]


def damage(M):
    out = []
    def plaster(m, c, n, L, W, r):
        n = V(n).normalized(); u = (Z.cross(n) if abs(n.z) < .9 else X).normalized(); v = n.cross(u); R = Matrix((u, v, n)).transposed() @ Matrix.Rotation(r, 3, 'Z')
        for a, w, h, k in ((L, W, 0, 'plaster'), (L * .33, W * .8, .035, 'sock')): m.box(V(c) + n * h, (a, w, .04), M[k], .03, R)
    m = Mesh(); plaster(m, K(.78, -1.5, 7.55), (.45, -1, 0), .32, .12, .5); plaster(m, K(.78, -1.53, 7.56), (.45, -1, 0), .32, .12, -.9); out.append(put(m.build('KK_S123_Plaster_Chin'), 'head'))
    m = Mesh(); plaster(m, K(-.75, -1.05, 9.72), (-.5, -1, .8), .4, .14, .3); plaster(m, K(-.75, -1.08, 9.74), (-.5, -1, .8), .4, .14, -1.1); out.append(put(m.build('KK_S23_Plaster_Head'), 'head'))
    m = Mesh()
    for i in range(3): e = 1.9 + 1.1 * i; r = 1.35; lock(m, [K(sin(e) * .6, -cos(e) * .6, 10.1), K(sin(e) * 1.25, -cos(e) * 1.2, 9.6), K(sin(e) * r * 1.12, -cos(e) * r * 1.1, 8.7 - .25 * i), K(sin(e) * r * 1.2, -cos(e) * r * 1.1, 7.9)], [.14, .22, .18, .02], M['weed'], 7, 3, Y, .35)
    out.append(put(m.build('KK_S3_Seaweed'), 'head')); return out


def make(only=None, loose=False):
    reset(); bones(); M = paints(); obs = []; import water
    for f in (body, head, wig, crown, robe, swim_ring, scepter, board, damage, water.wave):
        if only and f.__name__ not in only: continue
        t = time.time()
        try: r = f(M)
        except Exception:
            if not loose: raise
            import traceback; traceback.print_exc(); print('PART FAILED', f.__name__, flush=True); continue
        obs += r; print('PART', f.__name__, sum(tri_count(o) for o in r), '%.1fs' % (time.time() - t), flush=True)
    for k in range(4): print('STATE', k, sum(tri_count(o) for o in obs if str(k) in o.name.split('_')[1]))
    return M, obs
