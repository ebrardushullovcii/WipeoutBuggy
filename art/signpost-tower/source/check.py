"""Does everything fit? python check.py turn | mix | room | moves

turn: what the game turns, against everything that can be there at the same time. mix: parts of different paths that run into each other.
room: how high and how far out every mix reaches. moves: what bumps into what during a move, more than at rest.
"""
import os
import sys

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/build.py', encoding='utf8').read())
import moves                                                                         # noqa: E402

moves.setup(globals())
WHAT = sys.argv[-1]


def world(name=None, t=0, extra=None):
    """Where every part is at one moment."""
    keys, M = moves.pose(name, t) if name else {}, {}

    def w(n):
        if n not in M:
            l0, q0 = moves.REST[n]; l, q, s = keys.get(n, (None, None, None))
            m = Matrix.LocRotScale(l0 if l is None else l, q0 if q is None else q, V(s) if s is not None else V((1, 1, 1)))
            if extra and n in extra: m = m @ extra[n].to_matrix().to_4x4()
            M[n] = w(P[n].parent.name) @ m if P[n].parent else m
        return M[n]
    for n in P: w(n)
    return M


def tree(n, M): return BVHTree.FromPolygons([M[n] @ v.co for v in P[n].data.vertices], [p.vertices[:] for p in P[n].data.polygons])
def family(n): return [n] + [k for c in P[n].children for k in family(c.name)]


ON = {m: set(tiers.visible(*m)) for m in tiers.MIXES}
def together(a, b): return any(a in v and b in v and bool(tiers.lift(*m)) == 0 for m, v in ON.items())


M0 = world()
if WHAT == 'turn':
    T = {n: tree(n, M0) for n in P}
    for n, steps in (('NB_Big', range(0, 360, 10)), ('S3_Ring', range(5, 45, 10)), ('S3_Carousel', range(5, 45, 10)), ('S2_Cards', range(15, 90, 25))):
        group, bad = family(n), {}
        for d in steps:
            M = world(extra={n: Quaternion(Z, radians(d))})
            for k in group:
                t = tree(k, M)
                for o in P:
                    if o in group or not together(k, o) or o in tiers.LOOSE: continue
                    c, c0 = len(t.overlap(T[o])), len(T[k].overlap(T[o])) if n != 'NB_Big' else 0
                    if o == 'NB_Tusk': continue
                    if c > c0 * 1.5 + 4 and c > bad.get((k, o), (0, 0))[0]: bad[k, o] = (c, d)
        print('OUT', n, 'free' if not bad else sorted(((v, k) for k, v in bad.items()), reverse=True)[:8])
elif WHAT == 'mix':
    T, seen = {n: tree(n, M0) for n in P}, []
    names = [n for n in P if n not in tiers.LOOSE]
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a[:2] == b[:2] or not together(a, b): continue
            c = len(T[a].overlap(T[b]))
            if c > 12: seen.append((c, a, b))
    for q in sorted(seen, reverse=True)[:40]: print('OUT %5d faces  %s x %s' % q)
elif WHAT == 'room':
    C = {n: [M0[n] @ v.co for v in P[n].data.vertices] for n in P}
    for m in tiers.MIXES:
        up = tiers.lift(*m); top = far = low = 0; who = lo = ''
        for n in ON[m]:
            r = n
            while P[r].parent and r not in tiers.LIFTED: r = P[r].parent.name
            u = up if r in tiers.LIFTED else 0
            top = max(top, max(p.z for p in C[n]) + u)
            f = max((p.x ** 2 + p.y ** 2) ** .5 for p in C[n])
            if n not in ('NB_Big', 'R1_Rim') and f > far: far, who = f, n
            g = [max(abs(p.x), abs(p.y)) for p in C[n] if p.z + u < 3 and p.z + u > .06]
            if g and max(g) > low: low, lo = max(g), n
        if max(m) in (0, 1, 2, 3, 4, 5, 6) and min(m) in (0, 2): print('OUT', m, 'top %.1f  furthest %.1f %s  under 3 m: %.2f %s' % (top, far, who, low, lo))
else:
    names = [n for n in P if n not in ('NB_KO_Sign', 'NB_Mouth_Talk')]
    T0 = {n: tree(n, M0) for n in names}; base = {}
    for name in ('Idle', 'Point', 'Explain', 'Hail', 'KnockedOut_Big'):
        T_, bad = moves.MOVES[name]['keys'][-1][0], {}
        for t in [T_ * k / 9 for k in range(1, 10 if name[0] == 'K' else 9)]:
            M = world(name, t); moved_ = [n for n in names if (M[n] - M0[n]).to_3x3().median_scale > 1e-3 or max(abs(a - b) for r, s in zip(M[n], M0[n]) for a, b in zip(r, s)) > 1e-3]
            Tn = {n: tree(n, M) for n in moved_}
            for a in moved_:
                for b in names:
                    if a == b or (b in moved_ and b < a) or not together(a, b) or P[a].parent == P[b] or P[b].parent == P[a] or (a[:3] in ('S6_', 'S3_') and b[:3] == a[:3]): continue
                    c = len(Tn[a].overlap(Tn.get(b, T0[b])))
                    if c < 14: continue
                    if (a, b) not in base: base[a, b] = len(T0[a].overlap(T0[b]))
                    if c > base[a, b] * 1.5 + 14 and c > bad.get((a, b), (0, 0))[0]: bad[a, b] = (c, round(t, 2))
        print('OUT', name, sorted(((v, k) for k, v in bad.items()), reverse=True)[:12])
