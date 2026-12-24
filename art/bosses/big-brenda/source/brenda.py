"""BIG BRENDA, the prize hen, with her husband Keith. Forward is -Y, metres, origin on the ground between the boots. +X is her left."""
from base import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

N0 = V((0, -1.9, 6.7)); NECK = [V((0, -2.55, 7.75)), V((0, -3.1, 8.6)), V((0, -3.42, 9.3)), V((0, -3.6, 9.9)), V((0, -3.7, 10.45))]
HC = V((0, -3.95, 10.95))                                    # middle of the skull
EYE = lambda s: V((s * .74, -4.72, 11.3)); EA = 24            # eyes look a little outwards
SEAT = V((0, 1.0, 8.98)); CLING = V((0, -1.72, 9.55))         # Keith in his saddle, and Keith when it gets serious
HIP = V((2.72, -2.95, 4.85)); ROS = V((1.95, -3.75, 5.55))    # end of the sash, rosette
FEET = lambda s: V((s * 1.62, -.1, .62))
EGG = V((0, 4.6, 1.0))
BONES = {}


def bones():
    def b(n, p, q, par=None): BONES[n] = (tuple(V(p)), tuple(V(q)), par)
    BONES.clear(); b('root', (0, 0, 0), (0, 0, 1)); b('body', (0, .5, 5.8), (0, .5, 7.3), 'root'); par = 'body'
    for i in range(4): b('neck_%d' % (i + 1), NECK[i], NECK[i + 1], par); par = 'neck_%d' % (i + 1)
    b('head', NECK[4], NECK[4] + Z * 1.4, 'neck_4'); b('beak', (0, -4.75, 10.62), (0, -5.7, 10.4), 'head')
    for s, t in ((1, '_L'), (-1, '_R')):
        o = V((s * sin(radians(EA)), -cos(radians(EA)), 0)); b('eye' + t, EYE(s), EYE(s) + o, 'head'); b('lid' + t, EYE(s), EYE(s) + Z * .7, 'head')
    b('comb', (0, -3.95, 12.0), (0, -3.9, 12.9), 'head'); b('wattles', (0, -4.75, 10.3), (0, -4.8, 9.3), 'beak')
    for s, t in ((1, '_L'), (-1, '_R')):
        W = wing_pts(s); b('wing_1' + t, W[0], W[1], 'body'); b('wing_2' + t, W[1], W[2], 'wing_1' + t); b('wing_3' + t, W[2], W[3], 'wing_2' + t)
    for s, t in ((1, '_L'), (-1, '_R')):
        L = leg_pts(s); b('leg' + t, L[0], L[1], 'body'); b('shin' + t, L[1], L[2], 'leg' + t); b('foot' + t, L[2], L[2] + V((0, -1.2, -.3)), 'shin' + t)
    b('tail_1', (0, 3.2, 7.8), (0, 4.1, 9.0), 'body'); b('tail_2', (0, 4.1, 9.0), (0, 4.9, 10.4), 'tail_1'); b('sash_end', HIP, HIP - Z * 1.6, 'body'); b('rosette', ROS, ROS + V((.35, -.9, .1)), 'body')
    keith_bones(b, 'keith', SEAT, 'body'); b('umbrella', SEAT + V((.42, -.1, .75)), SEAT + V((.42, -.1, 1.75)), 'keith'); b('egg', EGG, EGG + Z, 'root'); b('egg_top', EGG + Z * .15, EGG + Z * 1.0, 'egg'); b('drop', (0, -6.42, 10.3), (0, -6.42, 9.9), 'head'); b('chicks', (0, -3.95, 12.2), (0, -3.95, 13.0), 'head')


def keith_bones(b, n, S, par):
    q = lambda x, y, z: S + V((x, y, z)); b(n, q(0, 0, .3), q(0, 0, .8), par); b('k_head', q(0, -.2, .95), q(0, -.24, 1.5), n); b('k_beak', q(0, -.5, 1.17), q(0, -.8, 1.12), 'k_head')
    for s, t in ((1, '_L'), (-1, '_R')): b('k_wing' + t, q(s * .36, -.05, .72), q(s * .5, .25, .35), n)
    b('k_tail', q(0, .4, .66), q(0, .8, 1.1), n)


def wing_pts(s): return [V((s * 2.45, -1.25, 7.55)), V((s * 3.72, .75, 6.95)), V((s * 3.42, -.95, 5.35)), V((s * 2.95, -2.0, 4.85))]
def leg_pts(s): return [V((s * 1.45, .35, 4.7)), V((s * 1.55, .75, 2.75)), FEET(s)]


# ------------------------------------------------------------------ paint
def egg_paint(name, base, *images, **q):
    """Paint for an egg that stands on base: the pictures wrap around it once."""
    p = Paint(name, 'fff8ea', .28, wear=0, grain=.1, ao=.2, **q); s = p.n('ShaderNodeSeparateXYZ'); d = p.n('ShaderNodeVectorMath'); d.operation = 'SUBTRACT'; p.L(p.pos, d.inputs[0]); d.inputs[1].default_value = tuple(base); p.L(d.outputs[0], s.inputs[0])
    u = p.math('ADD', p.math('DIVIDE', p.math('ARCTAN2', s.outputs[0], p.math('MULTIPLY', s.outputs[1], -1)), tau), .5); v = p.math('DIVIDE', s.outputs[2], 1.8); c = p.n('ShaderNodeCombineXYZ'); p.L(u, c.inputs[0]); p.L(v, c.inputs[1])
    for i in images: t = p.n('ShaderNodeTexImage'); t.image = p.img(i); t.extension = 'EXTEND'; p.L(c.outputs[0], t.inputs[0]); p.color = p.mix(t.outputs[1], p.color, t.outputs[0])
    return p


def paints():
    p = {}
    def add(k, *a, **q): p[k] = Paint('BB ' + k, *a, **q); return p[k]
    sk = add('skin', 'ffffff', .5, wear=0, grain=.22, ao=.45, attr=True, bump=.22, bump_scale=7)
    sk.decal('behind', projector('behind', (0, 5.4, 6.15), -X, Z, 4.3, 4.3, 5), .02); sk.decal('tattoo', projector('tattoo', (-2.9, 2.55, 6.0), V((-.35, -1, 0)), Z, 1.75, 1.6, 2.4), .2)
    dn = add('down', 'ffffff', .6, wear=0, grain=.22, ao=.45, attr=True, bump=.22, bump_scale=7); dn.decal('behind', projector('behind2', (0, 5.4, 6.15), -X, Z, 4.3, 4.3, 5), .02)
    add('white', 'ffffff', .62, wear=0, grain=.18, ao=.45, attr=True, bump=.1, bump_scale=5)
    f = add('feather', 'ffffff', .6, wear=.25, wear_col='ffffff', grain=.16, ao=.3, attr=True)
    add('comb', 'e0302a', .38, wear=.4, wear_col='ff7a5e', grain=.5, ao=.6, bump=.25, bump_scale=8); add('beak', 'ffae1f', .28, wear=.45, wear_col='ffd97a', grain=.45, ao=.6); add('claw', 'e88a10', .4, wear=.5, wear_col='ffc658', grain=.7, ao=.7, bump=.2, bump_scale=5)
    add('nail', 'e0302a', .15, wear=.1); add('mouth', '6a1420', .5, wear=0, grain=.3, ao=.3); add('tongue', 'f0705f', .4, wear=0, grain=.3); add('nostril', '9c4c08', .6, wear=0, grain=.2, ao=0)
    e = add('eye', 'fffdf5', .1, wear=0, grain=.03, ao=.15)
    for s in (-1, 1): o = V((s * sin(radians(EA)), -cos(radians(EA)), 0)); e.decal('iris', projector('ir%d' % s, EYE(s) + o * .6, V((cos(radians(EA)), s * sin(radians(EA)), 0)), Z, .84, .84, 1), .1)
    add('shadow', '3f8ff0', .3, wear=0, grain=.3, ao=.15); add('lash', '14182c', .35, wear=0, grain=.1, ao=0)
    r, u = sash_axes(); add('sash', '2459c9', .3, wear=.15, wear_col='6d9bf5', grain=.45, ao=.55, bump=.1, bump_scale=2.2).decal('sash', projector('sash', (-.52, -4.7, 7.02), r, u, 4.05, .9, 3.4), .05)
    add('gold', 'ffb52a', .26, .35, wear=.45, wear_col='ffe9a8'); add('navy', '14305a', .2, wear=.35, wear_col='5f86b8', grain=.4); add('sole', '0d2140', .6, wear=.6, wear_col='5f7fa6'); tread = add('tread', '0d2140', .6, wear=.3, wear_col='5f7fa6')
    for q in (1, -1): T = Matrix.Rotation(-q * .13, 3, 'Z'); f = FEET(q); tread.decal('sole', projector('sole%d' % q, V((f.x, f.y, 0)) + T @ V((0, -.66, .05)), T @ X, T @ -Y, 1.78, 3.16, .4), .01)
    add('cream', 'fff0d2', .5, wear=.25, wear_col='d8b98a', grain=.4); add('red', 'e0302a', .4, wear=.35, grain=.4)
    n = ros_n(); a = Z.cross(n).normalized(); add('medal', 'fff4e0', .35, wear=0, grain=.1, ao=.2).decal('rosette', projector('ros', ROS + n * .36, a, n.cross(a), 1.16, 1.16, .7), .3)
    pn = V((0, -1, .12)).normalized(); add('prize', 'fff4e0', .35, wear=0, grain=.1, ao=.1).decal('rosette', projector('prz', SEAT + V((0, -.66, .62)) + pn * .1, X, Z, .35, .35, .4), .3)
    add('vest', 'ffffff', .85, wear=0, grain=.35, ao=.7, image='vest', image_scale=1.15, bump=.0); add('rib', '0c7f86', .85, wear=.3, wear_col='3fcaca', grain=.5, ao=.7); add('patch', 'ffb52a', .8, wear=.3, grain=.5, ao=.4)
    add('plaster', 'f2b98a', .7, wear=0, grain=.3, ao=.3); add('pad', 'ffdcb8', .8, wear=0, grain=.2, ao=.2); add('quill', 'fff0d2', .5, wear=0, grain=.3)
    add('kbrown', 'a8521f', .5, wear=.35, wear_col='e39045', grain=.8, ao=.6); add('kneck', 'ff9a26', .45, wear=.4, wear_col='ffd57a', grain=.8, ao=.6); add('kteal', '0f8f95', .3, wear=.5, wear_col='4fe0d0', grain=.9, ao=.6); add('kdark', '6d2f16', .5, wear=.3, wear_col='c26a2e', grain=.7)
    e = add('keye', 'fffdf5', .1, wear=0, grain=.02, ao=.1)
    for S, tg in ((SEAT, 'a'), (CLING, 'b')):
        for s in (-1, 1): e.decal('iris', projector('k%s%d' % (tg, s), S + V((s * .17, -.56, 1.3)), X, Z, .19, .19, .5), .05)
    add('leather', '8a4420', .45, wear=.6, wear_col='d98d4e', grain=.7, ao=.6); add('dark', '1a1a2a', .5, wear=0, grain=.2, ao=0); add('chick', 'ffd23c', .6, wear=.2, grain=.4, ao=.5)
    p['eggwhite'] = egg_paint('BB eggwhite', EGG - Z * .9, 'eggflowers'); p['egginside'] = Paint('BB egginside', 'ffe9c0', .5, wear=0, grain=.2, ao=.5); add('water', '7fd6f5', .06, wear=0, grain=.2, ao=0)
    return {k: v.finish() for k, v in p.items()}


def tint(o, fn):
    c = coords(o) + np.array(o.location, F); n = np.empty(len(c) * 3, F); o.data.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); col = np.ones((len(c), 4), F); col[:, :3] = fn(c, n)
    a = o.data.color_attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', col.ravel()); return o


lin = lambda h: np.array(rgb(h)[:3], F)
SKIN, ROSE, DEEP, WHITE, SHADE, BLUSH = [lin(c) for c in ('ffc79a', 'f79d78', 'e59a6c', 'fff4e0', 'e8cfa4', 'ffb28c')]


# ------------------------------------------------------------------ weights
PATH = [N0] + NECK
def along(c):
    """Metres along the neck for every point, 0 where it leaves the body."""
    best = np.full(len(c), 1e9); out = np.zeros(len(c)); L = 0
    for a, b in zip(PATH[:-1], PATH[1:]):
        a_, d = np.array(a, F), np.array(b - a, F); l = float(np.linalg.norm(d)); t = np.clip((c - a_) @ d / (l * l), 0, 1); q = np.linalg.norm(c - a_ - t[:, None] * d, axis=1); k = q < best; best[k] = q[k]; out[k] = (L + t * l)[k]; L += l
    return out


ARC = np.cumsum([0] + [(b - a).length for a, b in zip(PATH[:-1], PATH[1:])])      # N0, neck_1 .. neck_4, head


def neckw(c):
    s = along(c); names = ['body', 'neck_1', 'neck_2', 'neck_3', 'neck_4', 'head']; mid = [(ARC[i] + ARC[i + 1]) / 2 for i in range(1, 5)]; k = [st(s, ARC[1] + .05, ARC[1] + .75)] + [st(s, ARC[2] + .05, ARC[2] + .6)] + [st(s, ARC[i] - .32, ARC[i] + .32) for i in (3, 4, 5)]
    W = {}; left = np.ones(len(c))
    for i in range(5, 0, -1): W[names[i]] = left * k[i - 1]; left = left * (1 - k[i - 1])
    W['body'] = left; return three(W)


# ------------------------------------------------------------------ feathers
ROWS = [(0, .62), (.3, .93), (.6, 1), (.83, .8), (.96, .42)]; COLS = (-1, -.52, 0, .52, 1)


def template(name, M, L, Wd, cup=.13, curl=.1, notch=0, tone=0.):
    """One feather standing upright: root at z 0, tip at z L, its good side faces -Y."""
    v, f, col = [], [], []; top = WHITE + (SHADE - WHITE) * tone
    for i, (t, w) in enumerate(ROWS):
        for c in COLS:
            y = t + .04 * (1 - c * c) * t ** 4 + (notch * .1 * (abs(c) < .1) * (t == 1)); z = cup * (1 - c * c) * (.45 + .55 * sin(pi * min(1, t * 1.1))) - curl * t * t * .6 - .05 * abs(c)
            v.append((c * w * Wd * .5, -z * Wd, y * L)); k = st(np.array([t]), .0, .5)[0] * (1 - .14 * (c == 0) * (t < .9)); col.append(tuple(SHADE + (top - SHADE) * k) + (1,))
    for i in range(4):
        for j in range(4): a = i * 5 + j; f.append((a, a + 1, a + 6, a + 5))
    n = len(v)
    for t, w in (ROWS[0], ROWS[2], ROWS[4]): v.append((0, .05 * Wd + curl * t * t * .6 * Wd, t * L * .97)); col.append(tuple(SHADE * .5 + top * .5) + (1,))
    for i in range(2): a, b, c = i * 10, i * 10 + 5, i * 10 + 10; f += [(a, b, c, n + i + 1, n + i), (n + i, n + i + 1, c + 4, b + 4, a + 4)]
    f += [(20, 21, 22, 23, 24, n + 2)]
    me = D.meshes.new(name); me.from_pydata(v, [], f); me.update(); me.materials.append(M['feather']); me.shade_smooth(); a = me.color_attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array(col, F).ravel())
    if tuple(me.polygons[0].normal)[1] > 0: me.flip_normals()
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o['L'], o['W'] = L, Wd; return o


def templates(M):
    T = [template('TPL_body%d' % i, M, 1.45, 1.2, (.15, .12, .17, .14)[i], (.1, .16, .06, .12)[i], (0, 1, 0, 0)[i], (0, .3, 0, .1)[i]) for i in range(4)]
    T += [template('TPL_flight%d' % i, M, 2.5, .95, .12, (.25, .1)[i], 0, (0, .55)[i]) for i in range(2)] + [template('TPL_tail%d' % i, M, 3.2, 1.3, .13, (.35, .2)[i], 0, (0, .7)[i]) for i in range(2)]
    for i, o in enumerate(T): o.location = (30 + i * 3, 0, 1)
    return T


class Tiles:
    def __init__(s): s.q = []
    def add(s, p, d, n, L, Wd, tpl, w, steps, lift=.0, sink=.06):
        """p root on the surface, d direction of growth, n outwards. w: bone weights. lift: degrees away from the surface."""
        n = V(n).normalized(); d = V(d); d = (d - n * d.dot(n)).normalized(); R = Matrix.Rotation(radians(lift), 3, d.cross(n)) if lift else Matrix.Identity(3); d = R @ d; n = (n - d * n.dot(d)).normalized(); s.q.append((V(p) - n * sink, d, n, L, Wd, tpl, w, steps))
    def build(s, T, name, M):
        """One object for every set of damage steps."""
        out = []; geo = []
        for t in T: me = t.data; c = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('co', c); a = np.empty(len(me.vertices) * 4, F); me.color_attributes['Tint'].data.foreach_get('color', a); geo.append((c.reshape(-1, 3), [tuple(p.vertices) for p in me.polygons], a.reshape(-1, 4), t['L'], t['W']))
        for steps in sorted({q[7] for q in s.q}):
            v, f, col, W, tp = [], [], [], {}, []; k = 0
            for p, d, n, L, Wd, tpl, w, stp in s.q:
                if stp != steps: continue
                c, fs, a, L0, W0 = geo[tpl]; x = d.cross(n); y = -n; R = np.array((x, y, d), F); q = c * np.array((Wd / W0, Wd / W0, L / L0), F); v.append(q @ R + np.array(p, F)); f += [tuple(i + k for i in g) for g in fs]; col.append(a); tp.append(tpl)
                for b, val in w.items(): W.setdefault(b, []).append((k, len(c), val))
                k += len(c)
            me = D.meshes.new('x'); me.from_pydata(np.concatenate(v), [], f); me.update(); me.materials.append(M['feather']); me.shade_smooth(); a = me.color_attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate(col).ravel())
            o = D.objects.new('BB_%s_Feathers_%s' % (steps, name), me); me.name = o.name; bpy.context.scene.collection.objects.link(o); o['tpl'] = tp; w = {}
            for b, l in W.items():
                q = np.zeros(k)
                for i, m, val in l: q[i:i + m] = val
                w[b] = q
            put(o, w); out.append(o)
        return out


def isolines(ob, src, step, first=0., stop=99.):
    """Rows for roof tiles: rings of equal distance from the vertices src, measured on the surface. Yields (distance, [(point, normal, downhill)])."""
    me = ob.data; me.calc_loop_triangles(); c = coords(ob); tri = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3); nn = len(c)
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); g = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (nn, nn)).tocsr(); g = ((g + g.T) > 0).astype(np.int8); g = ((g @ g @ g) > 0).tocoo(); w = np.linalg.norm(c[g.row] - c[g.col], axis=1); g = coo_matrix((w, (g.row, g.col)), (nn, nn)).tocsr()
    d = dijkstra(g, indices=src, min_only=True); no = np.empty(nn * 3, F); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
    p = c[tri]; dv = d[tri]; N = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); A = np.linalg.norm(N, axis=1, keepdims=True); N /= np.maximum(A, 1e-9); gr = sum(dv[:, [i]] * np.cross(N, p[:, (i + 2) % 3] - p[:, (i + 1) % 3]) for i in range(3)) / np.maximum(A, 1e-9)
    G = np.zeros((nn, 3)); [np.add.at(G, tri[:, i], gr * A) for i in range(3)]; G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9)
    L = first; k = 0; top = min(stop, float(np.nanmax(d[np.isfinite(d)])) - .25)
    while L < top:
        seg = {}
        for a, b, q in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            pass
        s = dv > L; m = np.nonzero(s.any(1) & ~s.all(1))[0]; link = {}; pos = {}
        for i in m:
            ends = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                if s[i, a] != s[i, b]:
                    u, w_ = sorted((tri[i, a], tri[i, b])); t = (L - d[u]) / (d[w_] - d[u]); key = (u, w_); pos[key] = (c[u] * (1 - t) + c[w_] * t, no[u] * (1 - t) + no[w_] * t, G[u] * (1 - t) + G[w_] * t); ends.append(key)
            link.setdefault(ends[0], []).append(ends[1]); link.setdefault(ends[1], []).append(ends[0])
        rings = []
        while link:
            a = next(iter(link)); loop = [a]; cur = a
            while True:
                nx = [q for q in link.get(cur, []) if q in link and q != cur and (len(loop) < 2 or q != loop[-2])]; link.pop(cur, None)
                if not nx or nx[0] in loop[:1]: break
                cur = nx[0]; loop.append(cur)
            if len(loop) > 6: rings.append([pos[q] for q in loop])
        yield k, L, rings
        h = step(L); L += h; k += 1


# ------------------------------------------------------------------ body
def body_prims(g=0.):
    """g makes everything fatter, for the vest."""
    P = [('+', ell((0, .55, 5.95), (2.95 + g, 3.7 + g, 2.68 + g)), 0), ('+', ell((0, -1.75, 6.35), (2.62 + g, 2.35 + g, 2.45 + g)), .9), ('+', ell((0, 2.7, 6.75), (2.1 + g, 1.9 + g, 1.75 + g)), .8)]
    P += [('+', chain([(0, -1.7, 7.0), (0, -2.5, 8.0), (0, -3.15, 8.95), (0, -3.5, 9.7), (0, -3.68, 10.3)], [2.0 + g, 1.62 + g, 1.24 + g, 1.08 + g, 1.0 + g], .25), .8)]
    return P


def skin_tint(c, n):
    x, y, z = c.T; col = np.tile(SKIN, (len(c), 1)); r = st(n[:, 2], .5, .95) * st(z, 7, 8.4) * .5 + st(-n[:, 1], .5, .95) * .25; col += (ROSE - col) * r[:, None]; low = st(-n[:, 2], .2, .9)[:, None]; col += (DEEP - col) * low * .5
    return col


def body(M, T):
    """The plucked hen, her feathers in rows and what she wears underneath."""
    P = body_prims()
    for s in (-1, 1):
        P += [('+', ell((s * .95, 3.8, 6.4), (1.2, 1.2, 1.3), (0, s * .2, 0)), .2), ('+', cone((s * 1.42, .3, 4.9), (s * 1.55, .62, 3.05), 1.22, .52), .4)]
    P += [('-', chain([(0, 5.0, 7.7), (0, 4.95, 6.6), (0, 4.75, 5.3)], [.2, .22, .06]), .3), ('+', ell((0, 3.2, 7.9), (.95, 1.0, .8), (-.5, 0, 0)), .5)]
    ax, d = sculpt(P, (-4.2, -5.2, 2.2), (4.2, 5.4, 11.0), .075); fine = field_mesh('fine', *sculpt(P, (-4.2, -5.2, 2.2), (4.2, 5.4, 11.0), .15), 0, M['skin'], normals=False); o = field_mesh('BB_S3_Body', ax, d, 5200, M['skin']); tint(o, skin_tint); o2 = field_mesh('BB_S012_Body', ax, d, 3400, M['down'])
    c = coords(o); W = neckw(c)
    def legw(c, W):
        out = {k: v.copy() for k, v in W.items()}
        for s, t in ((1, '_L'), (-1, '_R')):
            k = (1 - st(c[:, 2], 3.7, 4.75)) * st(s * c[:, 0], .35, .95) * (1 - st(np.abs(c[:, 1] - .5), 1.5, 2.3))
            for b in list(W): out[b] = out[b] * (1 - k)
            out['leg' + t] = k
        return out
    put(o, three(legw(c, W))); c2 = coords(o2); put(o2, three(legw(c2, neckw(c2))))
    # rows of feathers from the neck down to the tail
    c = coords(fine); s = along(c); src = np.nonzero(c[:, 2] - .35 * (c[:, 1] + 3.7) > 10.1)[0]; ti = Tiles(); rnd = random.Random(7); stubs = []
    size = lambda L: .72 + .28 * min(1, max(0, (L - 1.0) / 2.6)); step = lambda L: .36 + .3 * min(1, max(0, (L - .8) / 2.8))
    patches = [((-1.5, -3.75, 5.5), 1.15), ((.75, -4.15, 9.1), .72), ((2.6, 2.3, 7.2), 1.0), ((-2.5, 2.5, 6.6), 1.15), ((-1.1, 2.2, 8.3), .8), ((2.1, -2.9, 7.9), .8), ((-2.9, -1.3, 4.7), .9)]
    def down(c, n):
        k = np.zeros(len(c))
        for a, r in patches: k = np.maximum(k, 1 - st(np.linalg.norm(c - np.array(a, F), axis=1), r * .95, r * 1.25))
        k = np.maximum(k, st(c[:, 1], 3.5, 4.1) * (1 - st(np.sqrt((c[:, 0] / 2.1) ** 2 + ((c[:, 2] - 6.5) / 2.0) ** 2), .85, 1.05))); w = SHADE * .35 + WHITE * .65; return w + (skin_tint(c, n) - w) * k[:, None]
    tint(o2, down)
    clumps = [(V((rnd.uniform(-2.5, 2.5), rnd.uniform(2.2, 4.4), rnd.uniform(4.8, 8.4))), rnd.uniform(.7, 1.0)) for _ in range(5)]
    n_all = 0
    for k, L, rings in isolines(fine, src, step, .02):
        for ring in rings:
            q = np.array([r[0] for r in ring]); seg = np.linalg.norm(np.roll(q, -1, 0) - q, axis=1); ln = seg.sum(); wd = 1.12 * size(L); n = max(3, round(ln / (wd * .74))); cum = np.concatenate([[0], np.cumsum(seg)])
            i0 = int(np.argmin(q[:, 1] if L < 5 else q[:, 2])); start = cum[i0]
            for j in range(n):
                at = (start + ln * (j + .5 * (k % 2)) / n) % ln; i = min(int(np.searchsorted(cum, at, 'right')) - 1, len(ring) - 1); p, no, g = [np.array(v, float) for v in ring[i]]
                x, y, z = p
                heart = ((x / 1.95) ** 2 + ((z - 6.25) / 1.75) ** 2) < 1 and y > 3.0
                tailspot = abs(x) < .75 and y > 2.9 and z > 7.6
                thigh = z < 4.15 and .5 < abs(x) and abs(y - .5) < 1.5
                if heart or tailspot or thigh or (z < 3.62): continue
                sn = along(np.array([p], F))[0]; w = {b: float(v[0]) for b, v in three(legw(np.array([p], F), neckw(np.array([p], F)))).items()}; gone = any((V(p) - V(a)).length < r for a, r in patches)
                if sn > 1.55: steps = 'S0' if gone else 'S012' if rnd.random() < .82 or sn > 2.8 else 'S01'
                elif y < 2.5: steps = 'S0' if gone else 'S01'
                else: steps = 'S0' if gone else 'S01' if any((V(p) - a).length < r for a, r in clumps) else 'S012'
                if gone: stubs.append((V(p), V(no), V(g), w, 'S1' if y < 2.5 and sn < 1.55 else 'S123'))
                elif rnd.random() < .16: stubs.append((V(p), V(no), V(g), w, 'S3'))
                Lf = 1.36 * size(L) * rnd.uniform(.94, 1.06); jit = V((rnd.uniform(-.04, .04), rnd.uniform(-.04, .04), rnd.uniform(-.04, .04))); g = V(g) + jit
                if sn > 2.2: g = g + V((0, 0, -.35))
                ti.add(p, g, no, Lf, wd * rnd.uniform(.96, 1.06), rnd.randrange(4), w, steps, 5 + 4 * rnd.random(), .05); n_all += 1
    # bloomers
    for s, t in ((1, '_L'), (-1, '_R')):
        on = caster([fine]); a, b = V((s * 1.43, .33, 4.75)), V((s * 1.55, .62, 3.0))
        for k, (u, n) in enumerate(((.05, 11), (.3, 10), (.56, 9), (.78, 8))):
            for j in range(n):
                e = tau * (j + .5 * (k % 2)) / n; r = V((cos(e), sin(e), 0)); q = a.lerp(b, u); h = on(q, r, 0, 2.6)
                if h is None or (h - q).length > 1.75: continue
                f = min(1, max(0, (u + .05) / .4)); w = {'leg' + t: .35 + .65 * f, 'body': .65 * (1 - f)} if f < 1 else {'leg' + t: 1.}
                ti.add(h, V((0, .05, -1)) + r * .1, r + Z * .15, 1.12 - .2 * u, 1.0 - .15 * u, rnd.randrange(4), w, 'S01' if (j * 7 + k * 3) % 5 == 0 else 'S012', 8, .04)
    fl = ti.build(T, 'Body', M)
    # stubble
    by = {}
    for p, n, g, w, steps in stubs:
        m, W = by.setdefault(steps, (Mesh(), {})); k = len(m.v); h = .16 + .1 * rnd.random(); q = (n + g * .5 + V((rnd.uniform(-.3, .3), 0, rnd.uniform(-.3, .3)))).normalized(); m.tube([p - q * .05, p + q * h], [.045, .032], M['quill'], 4)
        for b, v in w.items(): W.setdefault(b, []).append((k, len(m.v), v))
    for steps, (m, W) in by.items():
        s_ = m.build('BB_%s_Stubble' % steps); w = {}
        for b, l in W.items():
            q = np.zeros(len(m.v))
            for i, j, v in l: q[i:j] = v
            w[b] = q
        fl.append(put(s_, w))
    # three stubborn little ones
    m = Mesh()
    for x, h, r in ((-.45, .85, -.55), (.04, 1.2, .12), (.5, .75, .6)):
        p = caster([fine])(V((x, 4.2, 7.35)), V((0, 1, .35)), 0, 3); q = V((r * .45, .85, .7)).normalized(); lock(m, [p - q * .1, p + q * h * .45, p + q * h * .8 + Z * .16, p + q * h * .95 + Z * .5 - Y * .1, p + q * h * .72 + Z * .72 + X * r * .2], [.07, .1, .13, .13, .03], M['cream'], 6, 3, X, .5)
    fl.append(put(m.build('BB_S0123_Three_Hairs'), 'body')); print('FEATHERS', n_all, flush=True)
    # the vest nobody was meant to see
    zc = lambda P: F(.0)
    q = body_prims(.13); nk = lambda P: (P[2] - F(8.75)) - (P[1] + F(3.0)) * F(.55)
    q += [('&', nk, .05), ('&', lambda P: P[1] - F(2.45) - (P[2] - F(6)) * F(.1), .05)]
    for s in (-1, 1): q.append(('-', cone((s * 1.42, .3, 5.0), (s * 1.6, .62, 2.6), 1.12, 1.35), .05)); q.append(('-', ell((s * 3.0, -.7, 7.2), (.9, 1.0, .85)), .05))
    v = solid('BB_S2_Vest', q, 2300, M['vest'], .08, .2, box=((-4, -5.2, 2.8), (4, 3.4, 10.4))); on = caster([v]); m = Mesh()
    ring = []
    for e in np.linspace(0, tau, 29)[:-1]:
        h = on(V((0, -2.95, 8.62)) + V((0, 0, .0)), V((cos(e), sin(e) * .88, sin(e) * .48)), .03, 4); ring.append(h)
    m.tube([r for r in ring if r], (.2, .27), M['rib'], 7, closed=True); ring = [on((0, 2.22, 6.05), V((cos(e), 0, sin(e))), .02, 5) for e in np.linspace(0, tau, 33)[:-1]]; m.tube([r for r in ring if r], (.17, .3), M['rib'], 7, closed=True)
    for z in (7.9, 7.15, 6.4, 5.65, 4.9): h = on((-.62, -3, z), (0, -1, 0), .02, 5); m.lathe(h, (0, -1, .12), [(-.05, .2), (.07, .2), (.1, .14), (.07, .09), (.07, 0)], M['gold'], 12)
    h = on((-1.6, -2.6, 5.0), V((-.45, -1, -.1)), .03, 5); R = V((-.45, -1, -.1)).to_track_quat('-Y', 'Z').to_matrix(); m.box(h, (.42, .05, .42), M['patch'], .04, R @ Matrix.Rotation(.2, 3, 'Y'))
    for a in range(4): 
        for b in (-.2, .2): e = Matrix.Rotation(.2 + a * pi / 2, 3, 'Y'); m.box(h + R @ (e @ V((b, -.03, .42))), (.035, .05, .1), M['navy'], .01, R @ e)
    r = m.build('r'); v = join('BB_S2_Vest', [v, r]); fl.append(put(v, three(neckw(coords(v)))))
    return fine, [o, o2] + fl


# ------------------------------------------------------------------ wings and tail
def wings(M, T):
    out = []; ti = Tiles(); rnd = random.Random(3)
    for s, t in ((1, '_L'), (-1, '_R')):
        a, b, c, e = wing_pts(s); up = V((s * 1, 0, .25)).normalized()
        o = solid('BB_S0123_Wing' + t, [('+', cone(a - X * s * .35, b, .72, .5, ((s, 0, .2), .62)), 0), ('+', cone(b, c, .5, .42, ((s, 0, 0), .6)), .25), ('+', cone(c, e, .42, .22, ((s, 0, 0), .6)), .2)], 620, M['white'], .08, .2); tint(o, lambda c, n: np.tile(SHADE * .92, (len(c), 1)))
        def bw(p):
            q = [np.array(v, F) for v in (a, b, c, e)]; d = []
            for i in range(3): u = q[i + 1] - q[i]; k = np.clip((p - q[i]) @ u / (u @ u), 0, 1); d.append(np.linalg.norm(p - q[i] - k[:, None] * u, axis=1))
            d = np.stack(d, 1); w = np.exp(-(d - d.min(1, keepdims=True)) / .16); w /= w.sum(1, keepdims=True); return three({'wing_%d' % (i + 1) + t: w[:, i] for i in range(3)})
        put(o, bw(coords(o))); out.append(o); on = caster([o])
        # long ones: along the forearm and the hand, pointing back and down like a hand on a hip
        for i in range(6):
            u = (i + .3) / 6; p = b.lerp(c, u); d = V((s * (.16 - .1 * u), .95 - .25 * u, -.55 - .5 * u)); ti.add(p + X * s * (.02 - .05 * i), d, X * s + V((0, 0, .1)), 2.5 - .12 * i, .98, 4 + i % 2, {'wing_2' + t: 1.}, 'S0123', 4 + i, 0)
        for i in range(4):      # the hand, four chunky fingers
            u = i / 3; p = c.lerp(e, .25 + .55 * u); d = V((-s * (.1 + .12 * u), .45 - .62 * u, -1)); ti.add(p + X * s * (-.12 + .05 * i), d, X * s + V((0, -.1 * i, .1)), 1.75 - .16 * i, .84, 4 + i % 2, {'wing_3' + t: 1.}, 'S0123', 3, 0)
        # coverts: three rows on the forearm and four around the upper arm, so nothing of the arm shows
        wb = lambda h: {k: float(v[0]) for k, v in bw(np.array([h], F)).items()}
        for row, (sh, L, n) in enumerate(((.16, 1.45, 7), (-.14, 1.25, 7), (-.42, 1.1, 7))):
            for i in range(n):
                u = min(1.12, (i + .5 * (row % 2) - .25) / (n - 1.4)); back = V((0, .95 - .25 * u, -.4 - .4 * u)).normalized(); p = b.lerp(c, u) + back * sh; no = (X * s - back * (.1 + .45 * row)).normalized(); h = on(p, no, 0, 2) or p + no * .26
                ti.add(h, back + V((0, 0, .1 * row)), no, L, .88, rnd.randrange(4), wb(h), 'S0123', 8 - 2 * row, .05)
        for j, an in enumerate((-62, -22, 22, 66)):
            for i in range(6):
                u = (i + .5 * (j % 2) - .35) / 5.2; p = a.lerp(b, u); ax_ = (b - a).normalized(); o1 = (X * s - ax_ * ax_.dot(X * s)).normalized(); o2 = ax_.cross(o1) * s * -1; o2 = o2 if o2.z > 0 else -o2; no = (o1 * cos(radians(an)) + o2 * sin(radians(an))).normalized(); h = on(p, no, 0, 2)
                if h: ti.add(h, ax_ * .8 + V((0, .35, -.5)) * (1 if an < 30 else .5), no, 1.2, .95, rnd.randrange(4), wb(h), 'S0123', 8, .05)
        ax_ = (b - a).normalized(); ar = (c - b).normalized()
        for j, an in enumerate((118, 170)):
            for i in range(4):
                u = (i + .5 * j) / 3.6; p = a.lerp(b, .12 + .85 * min(1, u)); o1 = (X * s - ax_ * ax_.dot(X * s)).normalized(); o2 = ax_.cross(o1); o2 = o2 if o2.z > 0 else -o2; no = (o1 * cos(radians(an)) + o2 * sin(radians(an))).normalized(); h = on(p, no, 0, 2)
                if h: ti.add(h, ax_ * .7 + V((0, .2, .5)), no, 1.25, 1.0, rnd.randrange(4), wb(h), 'S0123', 5, .05)
        for i in range(5):
            u = (i + .2) / 5; back = V((0, .95 - .25 * u, -.4 - .4 * u)).normalized(); p = b.lerp(c, u) - back * .25; h = on(p, -X * s, 0, 2)
            if h: ti.add(h, back, -X * s, 1.2, .95, rnd.randrange(4), wb(h), 'S0123', 5, .05)
    out += ti.build(T, 'Wings', M); ti = Tiles()
    # tail: a proud fan with a fluffy base
    for row, (n, L, wd, sp, y, z, lean, bone) in enumerate(((7, 3.15, 1.3, 62, 3.75, 8.45, 24, 'tail_2'), (6, 2.5, 1.25, 50, 3.5, 8.4, 12, 'tail_2'), (7, 1.6, 1.05, 68, 3.3, 8.15, 2, 'tail_1'))):
        for i in range(n):
            a = radians(-sp + 2 * sp * i / (n - 1)); up = Matrix.Rotation(radians(-lean), 3, 'X') @ V((sin(a), .12, cos(a))); no = Matrix.Rotation(radians(-lean), 3, 'X') @ V((sin(a) * .25, -1, .1)); w = {'tail_2': 1.} if bone == 'tail_2' else {'tail_1': 1.}
            p = V((sin(a) * .55, y - .05 * abs(i - (n - 1) / 2), z + cos(a) * .3)); ti.add(p + V((0, .03 * (i % 2), 0)), up, no, L * (1 - .1 * abs(sin(a))), wd, 6 + i % 2 if row < 2 else rnd.randrange(4), w, 'S0123', -6 + 6 * row, 0)
            if row != 1: ti.add(p + V((0, .16 + .03 * (i % 2), 0)), up, -no, L * (.96 - .1 * abs(sin(a))), wd, 6 + i % 2 if row < 2 else rnd.randrange(4), w, 'S0123', -4 if row == 0 else 14, 0)
    return out + ti.build(T, 'Tail', M)


# ------------------------------------------------------------------ head
def head(M):
    out = []; pr = [('+', ell(HC, (1.22, 1.3, 1.2)), 0), ('+', ell(HC + V((0, -.35, -.55)), (1.05, .95, .75)), .4), ('+', cone(NECK[3], NECK[4], 1.08, 1.05), .3)]
    for s in (-1, 1): pr += [('+', ell(HC + V((s * .72, -.62, -.5)), (.55, .5, .45)), .25), ('-', ell(EYE(s) + V((0, -.12, 0)), (.7, .55, .72)), .12)]
    o = solid('BB_S0123_Head', pr, 1900, M['white'], .06, .2)
    def ht(c, n):
        x, y, z = c.T; col = np.tile(WHITE, (len(c), 1)); d = np.sqrt((np.abs(x) - .98) ** 2 + (y + 4.75) ** 2 + (z - 10.55) ** 2); col += (BLUSH - col) * ((1 - st(d, .12, .52)) * .95)[:, None]; col += (SHADE - col) * ((1 - st(z, 9.9, 10.5)) * .8)[:, None]; return col
    tint(o, ht); out.append(put(o, 'head'))
    # beak: chunky and hooked, very pleased with itself
    up = [('+', cone((0, -4.75, 10.96), (0, -5.75, 10.9), .78, .54, ((0, 0, 1), .74)), 0), ('+', cone((0, -5.75, 10.92), (0, -6.38, 10.44), .5, .15), .3), ('+', cone((0, -4.6, 11.3), (0, -5.6, 11.2), .34, .26), .25), ('&', lambda P: F(10.62) - P[2] + (P[1] + F(4.7)) * F(.13) - F(.10) * (np.abs(P[0]) > 9), .06)]
    for s in (-1, 1): up += [('+', ell((s * .66, -4.72, 10.74), (.3, .4, .2), (0, 0, s * .4)), .12), ('-', ell((s * .3, -5.45, 11.3), (.1, .2, .13), (.2, 0, s * .3)), .05)]
    b = solid('up', up, 900, M['beak'], .04); out.append(put(tag_(b, 'BB_S0123_Beak_Up'), 'head'))
    lo = [('+', cone((0, -4.65, 10.4), (0, -5.8, 10.38), .62, .3, ((0, 0, 1), .62)), 0), ('-', ell((0, -5.15, 10.68), (.46, .74, .18)), .05)]
    b = solid('lo', lo, 420, M['beak'], .04); m = Mesh(); m.ball((0, -5.1, 10.56), (.4, .66, .08), M['mouth'], 10, 5); m.ball((0, -5.25, 10.6), (.26, .46, .08), M['tongue'], 10, 5); out.append(put(join('BB_S0123_Beak_Low', [b, m.build('t')]), 'beak'))
    w = solid('BB_S0123_Wattles', [q for s in (-1, 1) for q in (('+', chain([(s * .3, -4.86, 10.35), (s * .42, -4.98, 9.9), (s * .46, -5.0, 9.4), (s * .45, -4.98, 8.95)], [.15, .19, .28, .33], .08), .02),)], 560, M['comb'], .045); out.append(put(w, 'wattles'))
    # eyes, lids with blue eye shadow, lashes for days
    for s, t in ((1, '_L'), (-1, '_R')):
        e = EYE(s); R = Matrix.Rotation(radians(EA) * s, 3, 'Z'); m = Mesh(); m.ball(e, (.68, .66, .68), M['eye'], 20, 12, R @ Matrix.Rotation(pi / 2, 3, 'X')); out.append(put(m.build('BB_S0123_Eye' + t), 'eye' + t))
        n = R @ V((0, .22, 1)).normalized()
        l = solid('l', [('+', ell(e, (.755,) * 3), 0), ('&', lambda P, n=n, e=e: -((P[0] - F(e.x)) * F(n.x) + (P[1] - F(e.y)) * F(n.y) + (P[2] - F(e.z)) * F(n.z)) + F(.14), .07)], 420, M['shadow'], .045); m = Mesh(); m2 = Mesh(); rim = []
        for i in range(13):
            a = radians(-88 + 176 * i / 12); q = V((sin(a), -cos(a), 0)); q = R @ V((q.x, q.y, 0)); q = (q - n * q.dot(n)).normalized(); rim.append(e + q * .735 + n * .135)
        m.tube(rim, [.03 + .035 * sin(pi * i / 12) for i in range(13)], M['lash'], 6)
        for k, a in enumerate((-20, 14, 44, 72)):
            a = radians(a * s); q = R @ V((sin(a), -cos(a), 0)); q = (q - n * q.dot(n)).normalized(); p = e + q * .73 + n * .14; L = .42 + .11 * k; mm = m2 if (k == 2 and s > 0) else m
            sd = R @ V((s, 0, 0)); lock(mm, [p, p + q * L * .5 + n * .02, p + q * L * .85 + n * L * .32 + sd * L * .12, p + q * L * .95 + n * L * .85 + sd * L * .3], [.075, .075, .055, .008], M['lash'], 6, 2, n, .8)
        out.append(put(join('BB_S0123_Lid' + t, [l, m.build('x')]), 'lid' + t))
        if m2.v: out.append(put(m2.build('BB_S0_Lash'), 'lid' + t))
    # comb
    def comb(bend):
        lobes = [(-4.8, 12.0, 12.45, .25), (-4.42, 12.05, 12.85, .31), (-3.9, 12.1, 13.05, .35), (-3.35, 12.0, 12.8, .32), (-2.88, 11.75, 12.35, .27)]
        def B(p):
            x, y, z = p; h = max(0, z - 12.02); a = bend * min(1, h / .55); return (x + sin(a) * h * 1.05, y, 12.02 + cos(a) * h if h else z)
        q = [('+', chain([(0, -4.72, 11.95), (0, -4.3, 12.12), (0, -3.6, 12.08), (0, -2.95, 11.72)], [.3, .34, .34, .3], .1), 0)]
        for y, z0, z1, r in lobes: q.append(('+', chain([B((0, y, z0)), B((0, y + .02, (z0 + z1) / 2)), B((0, y + .1, z1 - r))], [r * 1.05, r * 1.05, r], .06), .1))
        return q
    out.append(put(solid('BB_S01_Comb', comb(0), 900, M['comb'], .045), 'comb')); out.append(put(solid('BB_S23_Comb', comb(1.75), 900, M['comb'], .045), 'comb'))
    def plaster(name, c, n, r, sc=1.):
        m = Mesh(); n = V(n).normalized(); u = n.cross(Z).normalized(); v = u.cross(n); u, v = u * cos(r) + v * sin(r), v * cos(r) - u * sin(r)
        for a, b, k in ((u, v, 0), (v, u, 1)):
            rows = []
            for i in range(7): x = (-1 + i / 3) * .42 * sc; rows.append((V(c) + a * x - n * x * x * .55 / sc + n * .012 * k, b * .14 * sc * (1 - .25 * (i in (0, 6))), n * .025))
            m.loft(rows, M['plaster'], 8, k=.5)
        m.box(V(c) + n * .03, (.12 * sc, .03, .12 * sc), M['pad'], .02, Matrix((u, -n, v)).transposed()); return m.build(name)
    out.append(put(plaster('BB_S1_Plaster_Comb', (-.36, -4.15, 12.45), (-1, -.15, .05), .75, 1.0), 'comb')); out.append(put(plaster('BB_S23_Plaster_Comb', (.12, -4.1, 12.52), (.1, -.3, 1), .4, .95), 'comb')); out.append(put(plaster('BB_S23_Plaster_Head', (-1.02, -3.75, 11.62), (-1, -.1, .45), .3, 1.0), 'head'))
    # a lump and gold earrings
    m = Mesh()
    for s in (-1, 1):
        p = V((s * 1.2, -3.95, 10.42)); m.ball(p, (.13, .2, .26), M['comb'], 10, 6); c = p + V((s * .1, 0, -.52)); m.tube([c + V((s * .04 * sin(a), cos(a) * .36, sin(a) * .36)) for a in np.linspace(0, tau, 14)[:-1]], .075, M['gold'], 5, closed=True)
    out.append(put(m.build('BB_S0123_Earrings'), 'head'))
    m = Mesh(); m.lathe((0, -6.42, 10.34), (0, 0, -1), [(0, 0), (.1, .05), (.25, .13), (.38, .16), (.48, .12), (.53, 0)], M['water'], 10, cap=False); out.append(put(m.build('BB_S0123_Drop'), 'drop'))
    m = Mesh()
    for i in range(3): chick(m, M, V((0, -3.95, 12.75)) + V((sin(tau * i / 3) * 1.75, -cos(tau * i / 3) * 1.75, 0)), tau * i / 3 + pi / 2)
    out.append(put(m.build('BB_S0123_Chicks'), 'chicks'))
    return out


def tag_(o, n): o.name = o.data.name = n; return o


def chick(m, M, c, a, k=1.):
    """A fluffy ball with a beak, flying in direction a (0 is towards -Y)."""
    R = Matrix.Rotation(a, 3, 'Z'); f = lambda x, y, z: c + R @ V((x, y, z)) * k; m.ball(f(0, 0, 0), (.27 * k, .32 * k, .27 * k), M['chick'], 8, 5, R); m.ball(f(0, -.2, .26), (.21 * k, .21 * k, .2 * k), M['chick'], 8, 4, R)
    lock(m, [f(0, -.36, .26), f(0, -.52, .22)], [.075 * k, .01], M['beak'], 5, 1)
    for s in (-1, 1): m.ball(f(s * .12, -.35, .33), (.05 * k,) * 3, M['dark'], 5, 3); lock(m, [f(s * .2, 0, .05), f(s * .42, .04, .2), f(s * .6, .1, .3)], [.1 * k, .13 * k, .02], M['chick'], 6, 1, Z, .4)
    lock(m, [f(0, -.2, .43), f(.03, -.16, .58)], [.05 * k, .008], M['chick'], 4, 1)


# ------------------------------------------------------------------ legs, boots
def legs(M):
    out = []
    for s, t in ((1, '_L'), (-1, '_R')):
        h, k, a = leg_pts(s); m = Mesh(); q = [h.lerp(k, .55), h.lerp(k, .8), k + V((0, .03, 0)), k.lerp(a, .15), k.lerp(a, .5), a]; r = [.36, .31, .36, .3, .27, .28]; m.tube(q, r, M['claw'], 12, X)
        for u in (.62, .72, .82): p = h.lerp(k, u); m.tube([p + V((cos(e) * .335, sin(e) * .335, 0)) for e in np.linspace(0, tau, 13)[:-1]], .05, M['claw'], 5, closed=True)
        for u in (.1, .19, .28): p = k.lerp(a, u); m.tube([p + V((cos(e) * .315, sin(e) * .315, 0)) for e in np.linspace(0, tau, 13)[:-1]], .05, M['claw'], 5, closed=True)
        o = m.build('BB_S0123_Leg' + t); c = coords(o); w = st(-(c[:, 2] - k.z), -.18, .18); out.append(put(o, {'leg' + t: 1 - w, 'shin' + t: w}))
        # rubber boot: a proper farm one
        y0 = a.y; T = Matrix.Rotation(-s * .13, 3, 'Z'); g = lambda x, y, z: V((a.x, y0, 0)) + T @ V((s * x, y, z)); C = lambda p, q, ra, rb, fl=None: cone(g(*p), g(*q), ra, rb, fl)
        P = [('+', C((-.03, .55, 2.05), (0, .12, .75), .66, .56), 0), ('+', C((0, .15, .62), (0, -.95, .5), .6, .5), .3), ('+', ell(g(0, -1.15, .58), (.8, .78, .52), (0, 0, -s * .13)), .3), ('+', ell(g(0, .32, .5), (.58, .52, .45)), .2)]
        P += [('+', C((x, -1.5, .52), (x * 1.12, -1.86, .5), .3, .27), .1) for x in (-.5, 0, .5)] + [('&', lambda P: F(.2) - P[2], .04), ('&', lambda P: P[2] - F(2.12), .03), ('-', C((-.03, .56, 2.7), (-.03, .42, 1.95), .55, .52), .04)]
        b = solid('b', P, 950, M['navy'], .06, .15); m = Mesh()
        c0 = g(-.03, .555, 2.08); m.tube([c0 + V((cos(e) * .64, sin(e) * .64, -.08 * sin(e) * 0)) for e in np.linspace(0, tau, 21)[:-1]], (.1, .14), M['gold'], 7, closed=True)
        out_ = curve([(-.62, .78), (0, .92), (.62, .78), (.66, .2), (.74, -.75), (.86, -1.45), (.72, -2.02), (.42, -2.12), (.25, -1.98), (0, -2.24), (-.25, -1.98), (-.42, -2.12), (-.72, -2.02), (-.86, -1.45), (-.74, -.75), (-.66, .2)], 2, True)
        n0 = len(m.v); n = len(out_)
        for z, e in ((.0, .96), (.06, 1.0), (.2, 1.0), (.27, .95)): m.v += [g(x * e, (y + .6) * e - .6, z) for x, y in out_]
        for i in range(3):
            for j in range(n): q = (n0 + i * n + j, n0 + i * n + (j + 1) % n, n0 + (i + 1) * n + (j + 1) % n, n0 + (i + 1) * n + j); m.face(q if s < 0 else q[::-1], M['sole'] if i != 1 else M['gold'], True)
        q = [n0 + j for j in range(n)]; m.face(q[::-1] if s < 0 else q, M['tread'], True); q = [n0 + 3 * n + j for j in range(n)]; m.face(q if s < 0 else q[::-1], M['sole'], True)
        # ankle strap with a gold buckle, pull loops, a gold egg on the shaft
        c1 = g(-.01, .24, 1.12); m.tube([c1 + V((cos(e) * .64, sin(e) * .67 - .02, .1 * -sin(e))) for e in np.linspace(0, tau, 17)[:-1]], (.05, .11), M['sole'], 6, closed=True); p = c1 + V((0, -.72, .1)); m.box(p, (.2, .05, .17), M['gold'], .03, (.35, 0, 0)); m.box(p + V((0, -.03, .01)), (.1, .05, .08), M['navy'], .02, (.35, 0, 0))
        p = g(-.03, -.1, 1.62); m.ball(p, (.21, .09, .27), M['gold'], 12, 6, (.18, 0, 0))
        for q_ in (-1, 1): p = g(-.03 + q_ * .62, .55, 2.05); m.tube(curve([p + V((0, -.16, -.12)), p + V((q_ * .06, -.13, .28)), p + V((q_ * .06, .13, .28)), p + V((0, .16, -.12))], 2), (.05, .07), M['gold'], 5)
        o = join('BB_%s_Boot%s' % ('S0123' if s > 0 else 'S01', t), [b, m.build('g')]); c = coords(o); w = st(c[:, 2], .75, 1.2); out.append(put(o, {'foot' + t: 1 - w, 'shin' + t: w}))
        if s < 0:      # the bare foot, freshly painted nails
            P = [('+', ell(g(0, 0, .42), (.42, .46, .34)), 0), ('+', cone(a, a - Z * .1, .3, .34), .15)]; m = Mesh()
            for ang, L in ((-34, 1.45), (0, 1.75), (34, 1.45), (180, .85)):
                d = V((sin(radians(ang)), -cos(radians(ang)), 0)); f = lambda u, z: g(*(d * u)) + Z * z; P.append(('+', chain([f(.1, .4), f(L * .45, .42), f(L * .78, .26), f(L, .22)], [.27, .23, .23, .2], .05), .1)); m.lathe(f(L + .02, .24), T @ V((s * d.x, d.y, 0)) - Z * .25, [(-.12, .16), (.05, .175), (.22, .12), (.4, 0)], M['nail'], 8, cap=False)
            P.append(('&', lambda P: F(.0) - P[2], .02)); o = solid('f', P, 900, M['claw'], .05); out.append(put(join('BB_S23_Bare_Foot', [o, m.build('n')]), 'foot' + t))
    return out


# ------------------------------------------------------------------ sash and rosette
def sash_axes(): r = V((4.0, 0, -2.75)).normalized(); return r, V((2.75, 0, 4.0)).normalized()
def ros_n(): return V((.42, -1, .12)).normalized()


def sash(M, on):
    C = V((0, -1.5, 6.6)); key = [(-2.1, -3.0, 8.05), (-1.15, -4.2, 7.3), (0, -4.4, 6.55), (1.15, -4.1, 5.8), (2.1, -3.45, 5.12), (2.75, -2.1, 5.0), (2.9, -.9, 5.7), (2.5, -.1, 7.2), (1.3, .1, 8.4), (-.2, -.45, 8.8), (-1.5, -1.3, 8.6)]; pts = []
    for p in curve(key, 4, True): p = V(p); d = (p - C).normalized(); h = on(C, d, 0, 6) or p; pts.append((h, d))
    L = len(pts); r = [(p - C).length for p, d in pts]
    for _ in range(3): r = [(r[i - 1] + 2 * r[i] + r[(i + 1) % L]) / 4 for i in range(L)]
    pts = [C + d * (q + .13) for (p, d), q in zip(pts, r)]; out = []
    rows = []
    for i, p in enumerate(pts):
        t = (pts[(i + 1) % L] - pts[i - 1]).normalized(); n = (p - C); n = (n - t * n.dot(t)).normalized(); rows.append((p, t.cross(n).normalized(), n))
    for i, (p, u, n) in enumerate(rows):      # let the band lie flat on the breast instead of cutting into it
        a, b = [(on(p + u * k * .62 - n * .4, n, 0, 3) or p) for k in (-1, 1)]; k = ((b - a).dot(n)) / 1.24; u = (u + n * max(-.6, min(.6, k)) * .9).normalized(); rows[i] = (p, u, u.cross((pts[(i + 1) % L] - pts[i - 1]).normalized()) * (1 if u.cross((pts[(i + 1) % L] - pts[i - 1])).dot(n) > 0 else -1))
    m = Mesh(); n0 = len(m.v); K = 5
    for p, u, n in rows: m.v += [p + u * (-.64 + 1.28 * j / (K - 1)) + n * (.07 * sin(pi * j / (K - 1)) + .02) for j in range(K)] + [p + u * .64 - n * .03, p - u * .64 - n * .03]
    w = K + 2; test = None
    for i in range(L):
        for j in range(w):
            q = [n0 + i * w + j, n0 + i * w + (j + 1) % w, n0 + ((i + 1) % L) * w + (j + 1) % w, n0 + ((i + 1) % L) * w + j]
            if test is None: a, b, c = [m.v[k] for k in q[:3]]; test = (b - a).cross(c - a).dot(rows[0][2]) > 0
            m.face(q if test else q[::-1], M['sash'])
    for s in (-1, 1): m.tube([p + u * s * .64 + n * .03 for p, u, n in rows], .055, M['gold'], 5, closed=True)
    out.append(put(m.build('BB_S0123_Sash'), 'body'))
    # the loose end, whole and torn
    p, u_, n_ = min(rows, key=lambda q: (q[0] - HIP).length); H = p - (u_ if u_.z > 0 else -u_) * .42
    n = V((.8, -1, 0)).normalized(); H = H - n * .12; u = Z.cross(n).normalized() * -1
    for name, tn in (('S0', False), ('S123', True)):
        m = Mesh(); q = [H + n * .3 + Z * .2, H + n * .42 - Z * .3, H + n * .3 - Z * .95, H + n * .36 - Z * 1.55] if not tn else [H + n * .3 + Z * .2, H + n * .42 - Z * .3, H + n * .3 - Z * .85]
        q = [V(p) for p in curve(q, 4)]; N = len(q); K = 7; n0 = 0
        for i, p in enumerate(q):
            wd = .3 + .32 * st(np.array([i / (N - 1)]), 0, .6)[0]
            for sd in (1, -1):
                for j in range(K): x = -1 + 2 * j / (K - 1); jag = (-.34 * (j % 2) - .12 * j / K) if tn and i == N - 1 else 0; m.v.append(p + u * x * wd + n * (.05 * sin(i * 1.1 + j) + sd * .035) + Z * jag)
        for i in range(N - 1):
            for j in range(K - 1):
                a = i * 2 * K + j; f = (a, a + 1, a + 2 * K + 1, a + 2 * K); m.face(f, M['sash']); m.face(tuple(k + K for k in f)[::-1], M['sash'])
        for i in range(N - 1): a = i * 2 * K; m.face((a, a + 2 * K, a + 3 * K, a + K), M['gold']); a += K - 1; m.face((a, a + K, a + 3 * K, a + 2 * K), M['gold'])
        a = (N - 1) * 2 * K; [m.face((a + j, a + j + 1, a + K + j + 1, a + K + j), M['gold']) for j in range(K - 1)]
        if (m.v[1] - m.v[0]).cross(m.v[2 * K + 1] - m.v[0]).dot(n) < 0: m.f = [f[::-1] for f in m.f]
        if not tn:
            for j in range(9): x = -1 + 2 * j / 8; p = q[-1] + u * x * .58; m.tube([p + Z * .05, p - Z * .3 - n * .02], [.06, .075], M['gold'], 5)
        m.ball(H + n * .33 + Z * .2, (.36, .28, .32), M['sash'], 12, 7); out.append(put(m.build('BB_%s_Sash_End' % name), 'sash_end'))
    # rosette of 1.6 m with two pleated rings
    m = Mesh(); n = ros_n(); a = Z.cross(n).normalized(); b = n.cross(a); c = ROS + n * .2
    for R, r0, d, mt, N in ((.95, .3, .0, 'gold', 20), (.74, .25, .14, 'red', 18)):
        base = len(m.v)
        for j in range(2 * N):
            e = tau * j / (2 * N); q = a * cos(e) + b * sin(e); h = .075 * (1 if j % 2 else -1); m.v += [c + n * (d + .06) + q * r0, c + n * (d + h) + q * R * (1 if j % 2 else .955), c + n * (d - .12 + h * .3) + q * R * .9]
        for j in range(2 * N): i, k = base + 3 * j, base + 3 * ((j + 1) % (2 * N)); m.face((i, i + 1, k + 1, k), M[mt], True); m.face((i + 1, i + 2, k + 2, k + 1), M[mt], True)
        if (m.v[base + 1] - m.v[base]).cross(m.v[base + 4] - m.v[base]).dot(n) < 0: m.f[-4 * N:] = [f[::-1] for f in m.f[-4 * N:]]
    m.lathe(c, n, [(-.05, .5), (.2, .59), (.27, .59), (.3, .55)], M['gold'], 24, cap=False); m.lathe(c, n, [(.26, .59), (.29, .56), (.29, .0)], M['medal'], 24, cap=False)
    for x, L, mt in ((-.3, 1.35, 'red'), (.3, 1.55, 'gold')):
        rows = [(c + a * (x * (.5 + t * .9)) - Z * (.45 + L * t) - n * (.05 - .06 * sin(5 * t + x)), a * (.2 + .06 * t), n * .025) for t in np.linspace(0, .86, 6)]; m.loft(rows, M[mt], 6, k=.4)
        p = rows[-1][0]
        for q in (-1, 1): m.loft([(p, a * .26, n * .025), (p + a * q * .15 - Z * .2, a * .1, n * .02)], M[mt], 6, k=.4)
    out.append(put(m.build('BB_S012_Rosette'), 'rosette')); return out


# ------------------------------------------------------------------ Keith
def keith(M, S, steps, cling=False):
    """1.6 m of rooster, all of it opinion."""
    f = lambda x, y, z: S + V((x, y, z)); out = []; bone = (lambda b: b) if not cling else (lambda b: 'neck_2' if b == 'keith' or b.startswith('k_wing') else 'neck_2')
    nm = lambda n: 'BB_%s_Keith_%s' % (steps, n)
    b = solid('b', [('+', ell(f(0, .08, .52), (.4, .52, .38)), 0), ('+', ell(f(0, -.2, .66), (.36, .34, .4)), .2), ('+', cone(f(0, -.18, .8), f(0, -.24, 1.1), .3, .24), .15)], 520, M['kbrown'], .05); m = Mesh()
    for row, (z, r, L, n) in enumerate(((1.08, .22, .4, 10), (.94, .27, .42, 11), (.78, .32, .42, 12))):      # hackles
        for i in range(n):
            a = tau * (i + .5 * (row % 2)) / n; q = V((sin(a), -cos(a), 0)); p = f(0, -.22 + .05 * row, z) + q * r * 1.02; lock(m, [p, p + q * .11 - Z * L * .5, p + q * .2 - Z * L], [.07, .11, .02], M['kneck'], 5, 1, Z.cross(q), .45)
    for s in (-1, 1): m.ball(f(s * .3, .1, .2), (.17, .25, .2), M['kdark'], 9, 6); m.tube([f(s * .36, -.05, .24), f(s * .47, -.3, .3), f(s * .47, -.42, .12)], [.07, .055, .05], M['beak'], 6); [m.tube([f(s * .47, -.42, .13), f(s * (.47 + k * .1), -.66, .08)], [.05, .025], M['beak'], 5) for k in (-1, 0, 1)]
    out.append(put(join(nm('Body'), [b, m.build('h')]), bone('keith')))
    h = solid('h', [('+', ell(f(0, -.26, 1.24), (.27, .28, .28)), 0)], 220, M['kneck'], .045); m = Mesh()
    for y, z, r in ((-.42, 1.55, .07), (-.32, 1.63, .085), (-.2, 1.64, .085), (-.08, 1.57, .07)): lock(m, [f(0, y, 1.44), f(0, y + .01, z - .04), f(0, y + .03, z + .03)], [.07, r, r * .55], M['comb'], 7, 2, X, 1)
    lock(m, [f(0, -.46, 1.24), f(0, -.66, 1.23), f(0, -.84, 1.13)], [.12, .09, .015], M['beak'], 8, 3, X, .8)
    for s in (-1, 1):
        m.ball(f(s * .16, -.41, 1.31), (.15, .15, .16), M['keye'], 10, 6, (pi / 2, 0, 0)); lock(m, [f(s * .03, -.53, 1.42), f(s * .17, -.55, 1.5), f(s * .33, -.42, 1.5)], [.035, .045, .012], M['kdark'], 6, 2)
    out.append(put(join(nm('Head'), [h, m.build('x')]), bone('k_head')))
    m = Mesh(); lock(m, [f(0, -.44, 1.13), f(0, -.6, 1.1), f(0, -.74, 1.06)], [.1, .075, .012], M['beak'], 8, 3, X, .6); [lock(m, [f(s * .06, -.48, 1.08), f(s * .08, -.52, .93), f(s * .08, -.5, .82)], [.05, .08, .05], M['comb'], 6, 2) for s in (-1, 1)]; out.append(put(m.build(nm('Beak')), bone('k_beak')))
    for s, t in ((1, '_L'), (-1, '_R')):
        m = Mesh(); p = f(s * .37, -.08, .74)
        if not cling:
            for i, mt in enumerate(('kdark', 'kbrown', 'kteal', 'kdark')): lock(m, [p + V((s * .02, .05 * i, -.02 * i)), p + V((s * .13, .2 + .06 * i, -.2)), p + V((s * .1, .42 + .07 * i, -.42 + .06 * i))], [.12, .16, .02], M[mt], 6, 2, V((0, .5, 1)), .35)
        else:
            for i, mt in enumerate(('kdark', 'kbrown', 'kteal', 'kdark')): lock(m, [p + V((0, .08, -.05 * i)), p + V((s * .5, -.35, .12 - .12 * i)), p + V((s * .72, -.95, .16 - .16 * i)), p + V((s * .5, -1.5, .16 - .17 * i))], [.12, .15, .16, .03], M[mt], 6, 2, Z, .4)
        out.append(put(m.build(nm('Wing' + t)), bone('k_wing' + t)))
    m = Mesh()
    for x, L, w, mt in ((0, 1.25, .13, 'kteal'), (-.12, 1.1, .12, 'kteal'), (.12, 1.1, .12, 'kteal'), (-.24, .9, .11, 'kdark'), (.24, .9, .11, 'kdark'), (-.07, .8, .1, 'kneck'), (.07, .8, .1, 'kneck')): p = f(x * .5, .46, .66); lock(m, [p, p + V((x * .6, .12 * L, .5 * L)), p + V((x * 1.4, .5 * L, .72 * L)), p + V((x * 2.0, .82 * L, .5 * L))], [.07, w, w * 1.05, .015], M[mt], 6, 3, X, .4)
    out.append(put(m.build(nm('Tail')), bone('k_tail'))); return out


def extras(M):
    """The umbrella for the car wash, and the prize he always wanted."""
    m = Mesh(); f = lambda x, y, z: SEAT + V((x, y, z)); c = f(.2, -.05, 2.15); m.tube([f(.42, -.1, .5), f(.42, -.1, .8), c + Z * .1], .03, M['leather'], 6); N = 16; n0 = len(m.v)
    for r, z in ((.05, .12), (.55, .0), (.98, -.3)): m.v += [c + V((sin(tau * j / N) * r * (1 if j % 2 or r < .9 else .93), -cos(tau * j / N) * r * (1 if j % 2 or r < .9 else .93), z + (.07 if r > .9 and j % 2 == 0 else 0))) for j in range(N)]
    m.v += [v - Z * .025 for v in m.v[n0:]]       # the inside, a second skin just below
    for i in range(2):
        for j in range(N): q = (n0 + i * N + j, n0 + (i + 1) * N + j, n0 + (i + 1) * N + (j + 1) % N, n0 + i * N + (j + 1) % N); mt = M[('kteal', 'cream')[((j + 1) // 2) % 2]]; m.face(q, mt); m.face([k + 3 * N for k in q[::-1]], mt)
    m.face([n0 + j for j in range(N)], M['gold']); m.lathe(c + Z * .1, Z, [(0, .06), (.12, .05), (.2, 0)], M['gold'], 6, cap=False); out = [put(m.build('BB_S0123_Umbrella'), 'umbrella')]
    m = Mesh(); n = V((0, -1, .12)).normalized(); a, b = X, n.cross(X) * -1; c = f(0, -.66, .62); n0 = len(m.v); N = 14
    for j in range(2 * N): e = tau * j / (2 * N); q = X * cos(e) + Z * sin(e); h = .03 * (1 if j % 2 else -1); m.v += [c + n * .05 + q * .12, c + n * h + q * .31]
    m.v += [v - n * .025 for v in m.v[n0:]]
    for j in range(2 * N): i, k = n0 + 2 * j, n0 + 2 * ((j + 1) % (2 * N)); m.face((i, i + 1, k + 1, k), M['gold'], True); d = 4 * N; m.face((i + d, k + d, k + d + 1, i + d + 1), M['gold'], True)
    m.lathe(c, n, [(0, .2), (.09, .2), (.11, .17)], M['red'], 16, cap=False); m.lathe(c, n, [(.1, .18), (.105, 0)], M['prize'], 16, cap=False)
    for x in (-.1, .1): m.loft([(c + V((x, -.02, -.15)), X * .08, n * .02), (c + V((x * 1.9, -.06, -.52)), X * .1, n * .02)], M['red'], 6, k=.4)
    out.append(put(m.build('BB_S3_Keith_Prize'), 'keith')); return out


def saddle(M):
    """Built around the seat: leather, gold nails, girth, and the megaphone on a swivel."""
    m = Mesh(); f = lambda x, y, z: SEAT + V((x, y, z)); rows = []
    b = solid('s', [('+', ell(f(0, .1, .0), (.62, .82, .16)), 0), ('+', cone(f(-.3, .72, .16), f(.3, .72, .16), .2, .2), .25), ('+', cone(f(0, -.6, .02), f(0, -.66, .34), .12, .1), .15), ('+', ell(f(0, -.67, .38), (.16, .15, .1)), .05), ('+', ell(f(0, .12, -.18), (.95, .95, .12)), .1)], 520, M['leather'], .05)
    m.tube([f(cos(e) * .93, .12 + sin(e) * .93, -.19 - .08 * cos(e) ** 2) for e in np.linspace(0, tau, 25)[:-1]], .06, M['gold'], 5, closed=True)
    for s in (-1, 1): m.tube(curve([f(s * .8, .05, -.2), f(s * 1.35, 0, -.42), f(s * 1.9, -.05, -.85)], 3), (.05, .17), M['leather'], 6, Y); m.tube([f(s * .56, -.1 + cos(e) * .15, -.32 + sin(e) * .15) for e in np.linspace(0, tau, 11)[:-1]], .035, M['gold'], 5, closed=True)
    p = f(.5, -.78, .55); m.tube([f(.28, -.6, -.1), f(.45, -.72, .2), p], .055, M['gold'], 6); d = V((-.12, -1, .22)).normalized(); c = f(.36, -.95, 1.12); m.tube([p, c - Z * .1], .05, M['gold'], 6)
    m.lathe(c, d, [(-.18, .07), (-.05, .09), (.1, .12), (.5, .24), (.8, .43), (.86, .46), (.84, .4), (.5, .2), (.1, .06)], M['red'], 16, cap=False); m.lathe(c, d, [(.81, .44), (.86, .49), (.9, .47), (.87, .42)], M['cream'], 16, cap=False, closed=True); m.lathe(c, d, [(.28, .175), (.31, .205), (.4, .225), (.42, .21)], M['cream'], 16, cap=False)
    return [put(join('BB_S0123_Saddle', [b, m.build('g')]), 'body')]


# ------------------------------------------------------------------ the last egg, only at the very end
ZIG = 7
def egg_r(z): t = (z - .9) / .9; return .66 * sqrt(max(0, 1 - t * t)) * (1 - .17 * t)


def egg(M, base, names, bn=('egg', 'egg_top')):
    """1.8 m tall, white with teal and orange flowers, in two halves with a zigzag. base is the point it stands on."""
    N = 20; out = []; cut = lambda j: 1.0 + (.13 if j % 4 in (1, 2) else -.08)
    for half in (0, 1):
        m = Mesh(); zs = [np.linspace(.0, 1, 7), np.linspace(0, 1, 6)][half]
        for shell in (1, .93):
            n0 = len(m.v)
            for u in zs:
                for j in range(N): c = cut(j); z = (c * sin(u * pi / 2) ** 1.0 * 1 if half == 0 else c + (1.8 - c) * sin(u * pi / 2)); z = max(.004, min(1.796, z)) if shell == 1 else max(.06, min(1.74, z)); r = egg_r(z) * shell; a = tau * j / N; m.v.append(V(base) + V((sin(a) * r, -cos(a) * r, z)))
            K = len(zs)
            for i in range(K - 1):
                for j in range(N): q = (n0 + i * N + j, n0 + i * N + (j + 1) % N, n0 + (i + 1) * N + (j + 1) % N, n0 + (i + 1) * N + j); m.face(q if shell == 1 else q[::-1], M['eggwhite' if shell == 1 else 'egginside'])
            e = 0 if half == 0 else K - 1; q = [n0 + e * N + j for j in range(N)]; m.face(q if (half == 1) == (shell == 1) else q[::-1], M['eggwhite' if shell == 1 else 'egginside'])
            if shell != 1:
                e = (K - 1) if half == 0 else 0; a0 = n0 - K * N + e * N; b0 = n0 + e * N
                for j in range(N): q = (a0 + j, a0 + (j + 1) % N, b0 + (j + 1) % N, b0 + j); m.face(q if half == 0 else q[::-1], M['egginside'], True)
        o = m.build(names[half]); out.append(put(o, bn[half]))
    return out


# ------------------------------------------------------------------ everything
def make():
    bones(); M = paints(); T = templates(M); fine, obs = body(M, T); T0 = time.time(); obs += wings(M, T); obs += head(M); obs += legs(M)
    feath = [o for o in obs if 'Feathers_Body' in o.name and '0' in o.name.split('_')[1]]; on = caster([fine] + feath); obs += sash(M, on)
    obs += saddle(M) + extras(M) + keith(M, SEAT, 'S013') + keith(M, CLING, 'S2', True) + egg(M, EGG - Z * .9, ('BB_S3_Egg', 'BB_S3_Egg_Top')); D.objects.remove(fine)
    return M, T, obs
