"""The giant ice pop and its pieces. Run after kit.py.

The outline is seen from the front, x and z in metres. One set of points carries the whole pop, the crack lines and the hole for the face,
so the pop that bursts is exactly the pop that stood there.
"""
W_, FOOT, TOP = .66, .92, 3.18                       # half the width, the lower edge and the tip
MID = (0, 2.05)                                      # the outline is measured from here
HOLE = (0, 2.215, .325, .365)                         # where the face looks out: middle and half axes
BITE = ((.64, 2.66, .15), (.60, 2.87, .16), (.44, 3.05, .16))      # somebody was quick
DEEP, ROUND = .34, .34                               # half the thickness, and how far the rounding reaches in
SEEDS = ((-.40, 2.84), (.12, 2.96), (-.55, 2.20), (.55, 2.20), (-.34, 1.66), (.34, 1.62), (0, 1.36), (-.44, 1.14), (.42, 1.14))      # middles of the broken pieces


def whole(x, z):
    """Inside the pop, before the bite."""
    if z > 2.52: return (abs(x) / W_) ** 2.3 + ((z - 2.52) / (TOP - 2.52)) ** 2.3 < 1
    if z < FOOT: return False
    dx, dz = abs(x) - (W_ - .16), FOOT + .16 - z
    return abs(x) < W_ if dx < 0 or dz < 0 else dx * dx + dz * dz < .16 ** 2


def bitten(x, z): return whole(x, z) and all(hypot(x - a, z - b) > r for a, b, r in BITE)


def ray(t, test):
    """How far it is from MID to the edge in direction t. 0 is up, clockwise."""
    s, c = sin(t), cos(t)
    r = .3
    while test(MID[0] + s * r, MID[1] + c * r): r += .01
    lo, hi = r - .01, r
    for _ in range(18):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if test(MID[0] + s * m, MID[1] + c * m) else (lo, m)
    return V((MID[0] + s * lo, MID[1] + c * lo))


EDGE = [ray(tau * i / 720, whole) for i in range(720)]


def rim(x, z):
    """Distance to the edge of the whole pop."""
    p = V((x, z)); best = 9
    for a, b in zip(EDGE, EDGE[1:] + EDGE[:1]):
        e = b - a; t = max(0, min(1, (p - a).dot(e) / e.dot(e))); best = min(best, (p - a - e * t).length)
    return best


def depth(x, z):
    """Half the thickness here, with the two grooves every ice pop has."""
    q = rim(x, z) / ROUND
    if q < .012: return 0.
    q = min(1, q)
    d = DEEP * max(0, 1 - (1 - q) ** 2.5) ** (1 / 2.5)
    return d - .055 * exp(-((abs(x) - .27) / .055) ** 2) * smoothstep(1.02, 1.16, z) * (1 - smoothstep(2.82, 2.98, z)) * min(1, q * 1.5)


def spread(test, n):
    """n directions for ray(), closer together where the edge bends."""
    m = 480; p = [ray(tau * i / m, test) for i in range(m)]; total = [0]
    for i in range(m):
        a, b, c = p[i - 1], p[i], p[(i + 1) % m]; turn_ = (b - a).angle(c - b) if (b - a).length > 1e-6 and (c - b).length > 1e-6 else 0
        total.append(total[-1] + (c - b).length + .32 * min(turn_, .25))
    out, k = [], 0
    for j in range(n):
        want = total[-1] * j / n
        while total[k + 1] < want: k += 1
        out.append(tau * (k + (want - total[k]) / (total[k + 1] - total[k])) / m)
    return out


def net(bits=False):
    """Points, triangles and for each triangle: is it in the hole, which piece is it."""
    rows = spread(whole, 58)
    more = [t for t in spread(bitten, 60) if (ray(t, whole) - ray(t, bitten)).length > .01 and min(abs(t - q) for q in rows) > .02]
    out = [ray(t, bitten) for t in rows + more]
    for (a, b, r), (c, e, q) in zip(BITE, BITE[1:]):  # the sharp corners between two teeth
        k = V((c - a, e - b)); l = k.length; h = (l * l + r * r - q * q) / (2 * l); u = k / l; o = sqrt(max(0, r * r - h * h))
        for s in (-1, 1):
            p = V((a, b)) + u * h + V((-u.y, u.x)) * o * s
            if whole(*p) and (p - V(MID)).length < 1.1: out.append(p)
    out.sort(key=lambda p: atan2(p.x - MID[0], p.y - MID[1]) % tau)
    m = 30
    hole = [V((HOLE[0] + HOLE[2] * sin(tau * i / m), HOLE[1] + HOLE[3] * cos(tau * i / m))) for i in range(m)]
    pts, lines = list(out), [(i, (i + 1) % len(out)) for i in range(len(out))]
    k0 = len(pts); k2 = k0 + m; pts += hole; lines += [(k0 + i, k0 + (i + 1) % m) for i in range(m)]
    keep = lambda p, d: bitten(*p) and hypot((p.x - HOLE[0]) / (HOLE[2] + d), (p.y - HOLE[1]) / (HOLE[3] + d)) > 1 and min((p - q).length for q in out) > d * .3
    for inset, step in ((.010, 1), (.045, 1), (.11, 1), (.21, 2)):                     # rows that follow the edge, close together where it is round
        for t in rows[::step]:
            p, e = ray(t, whole), ray(t + .01, whole) - ray(t - .01, whole); q = p + V((e.y, -e.x)).normalized() * inset
            if keep(q, .03) and rim(*q) > inset * .8 and all(hypot(q.x - a, q.y - b) > c + .02 for a, b, c in BITE): pts.append(q)
    for x in (-.36, -.315, -.27, -.225, -.18, .18, .225, .27, .315, .36):  # columns that follow the grooves
        for j in range(17):
            p = V((x, 1.0 + j * .125))
            if keep(p, .05) and rim(*p) > .24: pts.append(p)
    for x in (-.06, .06):
        for j in range(9):
            p = V((x, 1.02 + j * .25))
            if keep(p, .06) and rim(*p) > .2: pts.append(p)
    if bits:                                                               # the crack lines: half-way between the middles of two pieces
        k1, split = len(pts), []
        for i, a in enumerate(SEEDS):
            for b in SEEDS[i + 1:]:
                a_, b_ = V(a), V(b); mid = (a_ + b_) / 2; u = V((-(b_ - a_).y, (b_ - a_).x)).normalized(); lo, hi = -4., 4.
                for c in SEEDS:
                    if c in (a, b): continue
                    w = V(c) - a_; k = 2 * u.dot(w); h = V(c).dot(V(c)) - a_.dot(a_) - 2 * mid.dot(w)       # closer to a than to c
                    if abs(k) < 1e-9:
                        if h < 0: hi = lo
                    elif k > 0: hi = min(hi, h / k)
                    else: lo = max(lo, h / k)
                if hi - lo < .01: continue
                steps = max(1, round((hi - lo) / .13)); row = [mid + u * (lo + (hi - lo) * j / steps) for j in range(steps + 1)]
                row = [p for p in row if (p - V(MID)).length < 1.6]
                k0 = len(pts); pts += row; split += [(k0 + j, k0 + j + 1) for j in range(len(row) - 1)]
        cracks = pts[k1:]; loops, grid = pts[:k2], [p for p in pts[k2:k1] if min((p - q).length for q in cracks) > .035]
        pts, lines, shift = loops + grid, [l for l in lines if l[0] < k1], len(loops) + len(grid)
        where = []
        for p in cracks:                                                   # cracks that meet share their point
            k = next((i for i in range(shift, len(pts)) if (pts[i] - p).length < .012), None)
            if k is None: k = len(pts); pts.append(p)
            where.append(k)
        lines += [(where[a - k1], where[b - k1]) for a, b in split if where[a - k1] != where[b - k1]]
    vs, _, fs, *_ = geometry.delaunay_2d_cdt(pts, lines, [], 0, 1e-4)
    tri = []
    for f in fs:
        c = sum((vs[i] for i in f), V((0, 0))) / 3
        if not whole(*c) or any(hypot(c.x - a, c.y - b) < r * .985 for a, b, r in BITE): continue
        f = list(f)
        if (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]]) < 0: f.reverse()
        if abs((vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]])) < 1e-7 or max(depth(*vs[i]) for i in f) < .004: continue      # flat flaps on the very edge
        tri.append((f, hypot((c.x - HOLE[0]) / HOLE[2], (c.y - HOLE[1]) / HOLE[3]) < 1, min(range(len(SEEDS)), key=lambda s: (c - V(SEEDS[s])).length)))
    return vs, tri


exec(open(HERE + '/unroll.py', encoding='utf8').read())
def paint_at(x, z): return unroll_x(x) / SHEET_X + .5, (unroll_z(z) - LOW_Z) / SHEET_Z


def ice(b, bits=False):
    """Front, back and every wall between them. With bits, each piece is closed and hangs on its own bone."""
    vs, tri = net(bits); D = [depth(*v) for v in vs]
    groups = sorted({t[2] for t in tri}) if bits else [None]
    for g in groups:
        mine = [t for t in tri if g is None or t[2] == g]; bone = 'root' if g is None else 'bit_%d' % (g + 1)
        F, K = {}, {}
        def front(i):
            if i not in F: F[i] = b.vt((vs[i].x, -D[i], vs[i].y), bone)
            return F[i]
        def back(i):
            if D[i] < .004: return front(i)
            if i not in K: K[i] = b.vt((vs[i].x, D[i], vs[i].y), bone)
            return K[i]
        edges = {}                                                         # edge -> (hole on this side?, on the other side?)
        for f, hole, _ in mine:
            uv = [paint_at(*vs[i]) for i in f]
            if not hole: b.fc([front(i) for i in f], 'pop0', uv)
            b.fc([back(i) for i in f[::-1]], 'pop0', uv[::-1])
            for i, j in zip(f, f[1:] + f[:1]): edges[i, j] = hole
        for (i, j), hole in edges.items():
            other = edges.get((j, i))
            if other is None and max(D[i], D[j]) > .02:                    # the bite or a broken edge
                q = [(front(i), i, 0), (back(i), i, 1), (back(j), j, 1), (front(j), j, 0)]
                if hole: q = [(b.vt((vs[i].x, D[i] - .05, vs[i].y), bone), i, .8), (back(i), i, 1), (back(j), j, 1), (b.vt((vs[j].x, D[j] - .05, vs[j].y), bone), j, .8)]
                along = lambda k: (vs[k].x - vs[i].x if abs(vs[i].x - vs[j].x) > abs(vs[i].y - vs[j].y) else 0)
                seen = []; q = [a for a in q if not (a[0] in seen or seen.append(a[0]))]
                if len(q) > 2: b.fc([a[0] for a in q], 'cut0', [(.12 + .7 * (a[2] * .55 + abs(along(a[1]))), (vs[a[1]].y - .88) / 2.34) for a in q])
            elif bits and other and not hole:                              # the wall round the face
                b.fc([front(i), back(i), back(j), front(j)], 'cut0', [(.1, (vs[i].y - .88) / 2.34), (.5, (vs[i].y - .88) / 2.34), (.5, (vs[j].y - .88) / 2.34), (.1, (vs[j].y - .88) / 2.34)])


def seat(b):
    """The dent the head sits in, and a soft rim of frost round the face. The rim stays below the chin."""
    b.bone = 'root'; n = 30; v0, f0 = len(b.v), len(b.f); G = []
    for k, y in ((1, None), (.94, -.06), (.70, .10), (0, .16)):
        if not k: G.append([b.vt((HOLE[0], y, HOLE[1]))]); continue
        row = []
        for i in range(n):
            x, z = HOLE[0] + HOLE[2] * k * sin(tau * i / n), HOLE[1] + HOLE[3] * k * cos(tau * i / n)
            row.append(b.vt((x, -depth(x, z) if y is None else y, z)))
        G.append(row)
    for p, q in zip(G, G[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = [p[i], p[j], q[j], q[i]] if len(q) > 1 else [p[i], p[j], q[0]]
            b.fc(f, 'cut0', [(.5, (b.v[k].z - .88) / 2.34) for k in f])
    b.close(v0, f0, -Y)
    collar(b)


def collar(b, ws=None):
    path = []; n = 30
    for i in range(n):
        x, z = HOLE[0] + (HOLE[2] + .022) * sin(tau * i / n), HOLE[1] + (HOLE[3] + .022) * cos(tau * i / n)
        path.append(V((x, -min(DEEP, max(depth(x, z), depth(x * .8, z))) - .008, z)))
    for _ in range(3): path = [V((p.x, (path[i - 1].y + 2 * p.y + path[(i + 1) % n].y) / 4, p.z)) for i, p in enumerate(path)]      # over the grooves, not into them
    b.tube(path, [(.062 + .014 * sin(tau * 5 * i / n), .060 + .012 * sin(tau * 5 * i / n + .4)) for i in range(n)], 'frost', 8, up=Y, closed=True)


ARM = ((-.635, -.10, 1.90), (.635, -.10, 1.90))      # where the arms come out


def cuffs(b):
    b.bone = 'root'
    for p in ARM: b.tube([V(p) + V((0, .125 * cos(tau * i / 12), .125 * sin(tau * i / 12))) for i in range(12)], [(.045 + .008 * sin(i * 2.6),) * 2 for i in range(12)], 'frost', 8, up=X, closed=True)


DRIPS = ((-.50, .15, .062), (-.06, .10, .045), (.24, .13, .050), (.50, .12, .055))


def drips(b, bone=lambda x: 'root'):
    for x, l, r in DRIPS:
        b.bone = bone(x); u = x + .5; z = FOOT + (.045 if abs(x) > .44 else .01)
        rows = [((x, 0, z + .08), r * 2.1), ((x, 0, z + .01), r * 1.5), ((x, 0, z - l * .45), r * .80), ((x, 0, z - l * .82), r * .92), ((x, 0, z - l - r * .6), r * .62), ((x, 0, z - l - r), 0)]
        b.loft([(c, X * q, Y * q) for c, q in rows], 'pop0', 8, False, uv=lambda s, t, u=u: (.45 + .1 * u, .24 - .10 * t))


STICK = (.165, .052, 2.28)                           # half the width, half the thickness, length


def stick(b, bone='root', up_to=None):
    """Flat, with round ends. up_to: the standing pop only needs the part you can see."""
    b.bone = bone; w, t, l = STICK; m = 7
    end = up_to or l
    o = [V((w * cos(a), w + w * sin(a) * 1)) for a in [pi + pi * i / m for i in range(m + 1)]]
    o += [V((w, end)), V((-w, end))] if up_to else [V((w * cos(a), l - w + w * sin(a))) for a in [pi * i / m for i in range(m + 1)]]
    n = len(o); mid = sum(o, V((0, 0))) / n
    lay = [[b.vt((mid.x + (p.x - mid.x) * k, y, p.y + (.012 if k < 1 and p.y < .2 else -.012 if k < 1 and p.y > end - .2 else 0))) for p in o] for y, k in ((-t, .94), (-t * .55, 1), (t * .55, 1), (t, .94))]
    for p, q in zip(lay, lay[1:]):
        for i in range(n): j = (i + 1) % n; b.fc([p[i], p[j], q[j], q[i]], 'woodlt', [(.5, .3), (.5, .7), (.6, .7), (.6, .3)])
    uv = lambda p, s: (p.y / l, .5 - s * p.x / (2 * w) * .96)
    b.fc(lay[0], 'stick', [uv(p, 1) for p in o])
    b.fc(lay[3][::-1], 'stickb', [uv(p, -1) for p in o[::-1]])


def splash(b, bone='root'):
    """The puddle froze as well, while it was still splashing."""
    b.bone = bone; rs = random.Random(4); n = 26
    wob = [1 + .10 * sin(3 * t + 1) + .05 * sin(5 * t) for t in [tau * i / n for i in range(n)]]
    rows = [(.50, 0), (.49, .035), (.42, .055), (.18, .075), (0, .08)]
    v0, f0 = len(b.v), len(b.f)
    G = [[b.vt((r * wob[i] * sin(tau * i / n), -r * wob[i] * cos(tau * i / n), z)) for i in range(n)] if r else [b.vt((0, 0, z))] for r, z in rows]
    for p, q in zip(G, G[1:]):
        for i in range(n):
            j = (i + 1) % n; b.fc([p[i], p[j], q[j], q[i]] if len(q) > 1 else [p[i], p[j], q[0]], 'ice')
    b.close(v0, f0, Z)
    for i in range(9):
        t = tau * (i + .25 * rs.random()) / 9; h = (.34, .20, .28)[i % 3] * rs.uniform(.9, 1.1); r = .40; o = V((sin(t), -cos(t), 0)); s = o.cross(Z)
        c = [o * r + Z * .01, o * (r + .05) + Z * h * .45, o * (r + .13) + Z * h * .82, o * (r + .21) + Z * h]
        b.tube(c, [(.105, .055), (.072, .045), (.040, .036), (.044, .044)], 'ice', 7, up=o, ends=True)
        if i % 3 == 0: b.ball(o * (r + .29) + Z * (h + .13), .040, 'ice', 7, 5)


def whole_pop(b):
    ice(b); seat(b); cuffs(b); drips(b); stick(b, up_to=1.02); splash(b)


def flavour(o, k):
    """The same mesh one flavour further: only the picture moves to the right."""
    me = o.data.copy(); uv = me.uv_layers[0].data
    for l in uv:
        y = (1 - l.uv.y) * 4096
        if 200 < y < 3430: l.uv.x += k * 1300 / 4096
    return me
