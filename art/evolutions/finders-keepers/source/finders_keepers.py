"""Finders Keepers, the evolved seagull swarm: python finders_keepers.py -> finders-keepers.blend and three .glb files

The finished gull of more-weapons turns burglar. It gets a mask, a wool hat and a striped jersey, and carries off the surfers' own boards.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
KIT = os.path.join(HOME, '..', 'tools', 'gulls-crabs', 'kit.py')
exec(open(KIT, encoding='utf8').read())
_reg = REG
exec(open(os.path.join(WEAPONS, 'source', 'gulls.py'), encoding='utf8').read())      # its skeleton and its way of moving
REG = _reg
SMALL = .055
LOOKS = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')
HEAD = V((0, -.36, .34))                       # middle of the gull's head
GRIP = V((0, .05, -.485))                      # where the claws close around the edge of the board
EXTRA = {                                      # bones on top of the twelve of the finished gull
    'mask.L': ((.03, -.13, .40), (.12, .20, .42), 'head'),
    'mask.R': ((-.03, -.13, .40), (-.12, .20, .42), 'head'),
    'cargo': (GRIP, GRIP - Z * .3, 'body'),
}


def disguise(b, tails=True):
    """What a burglar wears. Everything sits on the finished gull, so it needs no change."""
    b.bone = 'head'
    # the mask: a band all the way round, and a wide patch behind each eye
    rows = []
    for z, k in ((-.035, 1.0), (-.030, 1.035), (.050, 1.045), (.130, 1.040), (.138, 1.0)):
        q = sqrt(1 - (z / .235) ** 2) * k
        rows.append((HEAD + V((0, 0, z)), X * .240 * q, Y * .236 * q))
    b.loft(rows, 'ink', 20, cap=False)
    for s in (-1, 1):
        d = V((s * .36, -1, .10)).normalized(); c = HEAD + V((s * .098, -.150, .075))
        with b.on(aim(c - d * .022 + V((s * .018, 0, .002)), d)):
            b.ball((0, 0, 0), (.158, .160, .058), 'ink', 18, 7)
    b.ball((0, -.125, .392), (.060, .050, .055), 'ink', 9, 6)
    if tails:
        for s, n in ((1, 'mask.L'), (-1, 'mask.R')):
            b.bone = n; G = []
            for i in range(6):
                t = i / 5; m = V((s * (.02 + .15 * t), -.12 + .40 * t, .395 + .05 * sin(t * 4) - .02 * t)); w = .030 + .045 * t
                G.append((m, V((s * .35, 0, 1)).normalized() * w))
            for side in (1, -1):
                v0, f0 = len(b.v), len(b.f); I = [[b.vt(m + u * q + V((side * .007, 0, 0))) for q in (-1, 0, 1)] for m, u in G]
                for i in range(5):
                    for j in range(2): b.fc([I[i][j], I[i][j + 1], I[i + 1][j + 1], I[i + 1][j]], 'ink')
                b.close(v0, f0, X * side)
    # the wool hat, pulled down in the neck. The tuft still finds a way out
    b.bone = 'head'
    with b.on(T((0, -.318, .455), (-20, 0, 0))):
        b.ball((0, 0, 0), (.212, .222, .185), 'knit', 20, 7, z0=.5, uv=lambda u, v: (u, v))
        b.tube([V((.214 * sin(tau * i / 22), -.224 * cos(tau * i / 22), .008)) for i in range(22)], (.028, .038), 'red', 7, up=Z, closed=True)
    # the jersey: stripes round the belly, as every burglar wears them
    b.bone = 'body'
    rings = [(.335, .055, .24, .20), (.16, .01, .355, .315), (-.04, -.01, .390, .350), (-.155, .008, .365, .335)]
    P = catmull([V(r[:3]) for r in rings], 4); Q = catmull([V((r[3], 0, 0)) for r in rings], 4)
    ring = [((0, p.x, p.y), X * (p.z + .016), Z * (q.x + .016)) for p, q in zip(P, Q)]
    ring = [(ring[0][0], ring[0][1] * .93, ring[0][2] * .93)] + ring + [(ring[-1][0], ring[-1][1] * .93, ring[-1][2] * .93)]
    b.loft(ring, lambda i, j: 'ink' if (i // 2) % 2 == 0 else 'white', 24, cap=False)


def talons(b):
    """Long toes that close around the edge of a board."""
    b.bone = 'feet'
    for s in (-1, 1):
        x = s * .125
        b.tube([(s * .122, .06, -.40), (x, .055, -.455)], [.036, .042], 'beak', 7, ends=True)
        for dx in (-.055, 0, .055):
            b.tube([(x + dx * .4, .03, -.455), (x + dx, -.040, -.485), (x + dx * 1.15, -.062, -.545), (x + dx * 1.15, -.040, -.592)], [.024, .023, .017, .004], 'beak', 6, sm=2)
        b.tube([(x, .08, -.455), (x, .142, -.490), (x, .160, -.545), (x, .138, -.590)], [.024, .023, .017, .004], 'beak', 6, sm=2)


def thief():
    root = empty('Thief')
    with D.libraries.load(os.path.join(WEAPONS, 'seagull-swarm.blend')) as (a, b_): b_.objects = ['Gull_Rig']
    old = b_.objects[0].data
    bones = {b.name: (b.head_local.copy(), b.tail_local.copy(), b.parent.name if b.parent else None) for b in old.bones}
    rig = armature('Thief_Rig', {**bones, **EXTRA}, root); D.objects.remove(b_.objects[0])
    b = B(); disguise(b); talons(b); new = b.make('new', None, rig=rig, sharp=60)
    got = borrow('more-weapons/seagull-swarm.blend', 'Gull_Mesh', 'Gull_XP')
    # his own flat feet are gone, long toes hold more
    body = got['Gull_Mesh']; g = body.vertex_groups['feet'].index; bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[v.index] for v in body.data.vertices if v.co.z < -.445 and any(w.group == g and w.weight > .5 for w in v.groups)], context='VERTS')
    bm.to_mesh(body.data); bm.free()
    join('Thief_Mesh', [body, new], rig); join('Thief_XP', [got['Gull_XP']], rig)
    return rig


def hold(me):
    """The other maps' boards are narrower in the middle, where the hand goes. So measure the edge right under the claws and move it into them."""
    cut = [a.lerp(b, (x - a.x) / (b.x - a.x)) for a, b in ([me.vertices[i].co for i in e.vertices] for e in me.edges) for x in (-.13, .13) if (a.x - x) * (b.x - x) < 0]
    top = max(p.z for p in cut); y = [p.y for p in cut if p.z > top - .05]
    return V((0, .010 - (min(y) + max(y)) / 2, -.520 - top))


def boards(rig, crowd='crowd/surfer-crowd'):
    """The surfers' own boards, cut out of a finished crowd. One per look, at three distances."""
    names = ['surfer-%s_LOD%d' % (l, n) for l in LOOKS for n in range(3)]
    with D.libraries.load(os.path.join(ART, 'surfers', crowd + '.blend')) as (a, b_): b_.objects = list(names)
    out = []
    for name, o in zip(names, b_.objects):
        look, n = name[7:-5], int(name[-1]); COL.objects.link(o); o.parent = None; o.matrix_world = I4.copy(); me = o.data; g = o.vertex_groups['board'].index
        for m in list(o.modifiers): o.modifiers.remove(m)
        keep = {v.index for v in me.vertices if any(w.group == g and w.weight > .5 for w in v.groups)}
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS'); bm.to_mesh(me); bm.free()
        P = [v.co for v in me.vertices]; x0, x1 = min(p.x for p in P), max(p.x for p in P); ys = sorted(p.y for p in P); y = ys[len(ys) // 3]
        # lengthwise becomes sideways, and the upper edge lies in the claws
        me.transform(Matrix.Translation(GRIP - Z * (.012 + (x1 - x0) / 2)) @ Euler((0, pi / 2, 0)).to_matrix().to_4x4() @ Matrix.Translation(-V(((x0 + x1) / 2, y + .02, 1.085))))
        if crowd != 'crowd/surfer-crowd': me.transform(Matrix.Translation(hold(me)))
        me.uv_layers[0].name = 'UVMap'; o.vertex_groups.clear(); o.vertex_groups.new(name='cargo').add(range(len(me.vertices)), 1, 'REPLACE')
        o.shape_key_clear() if me.shape_keys else None
        o.name = me.name = 'Loot_%s' % look.title() + ('_LOD%d' % n if n else ''); o.parent = rig; o.modifiers.new('Rig', 'ARMATURE').object = rig
        o.hide_viewport = False; o.hide_render = bool(n) or look != 'kip'; out.append(o)
    return out


def pose(cargo=I4, mask=(0, 0), look=0., **k):
    """A pose of the finished gull, plus the board and the ends of the mask."""
    d = gp(**k); d['cargo'] = d['body'] @ cargo
    for s, n in ((1, 'mask.L'), (-1, 'mask.R')): d[n] = d['head'] @ about((s * .03, -.13, .40), E3(mask[0], 0, s * mask[1]))
    return d


def hang(rx=0, ry=0, rz=0, off=(0, 0, 0)): return about(GRIP, E3(rx, ry, rz), off)


def clips(rig):
    def flap(f, n, k=1.): return fly_(1 + 12 * ((f - 1) / n % 1), 12, k)

    def fly(f):      # on the way to work, head low, looking left and right
        a = tau * (f - 1) / 24; d = flap(f, 12); d.update(head=(-6 + 3 * sin(2 * a), 0, 26 * sin(a)), jaw=-13, feet=20 + 6 * sin(2 * a))
        return pose(mask=(10 * sin(2 * a - 1), 8 + 9 * sin(2 * a)), **d)

    def dive(f):     # like an eagle, claws first
        a = tau * (f - 1) / 12
        return pose(mask=(16 + 9 * sin(2 * a), 5 * sin(3 * a)), M=about((0, 0, 0), E3(-20, 4 * sin(a), 0)), w1=34 + 5 * sin(2 * a), w2=16 + 7 * sin(2 * a), sweep=22, head=(34, 0, 5 * sin(a)), jaw=22 + 5 * sin(2 * a), tail=-24, feet=-46 + 6 * sin(2 * a), bib=20 + 8 * sin(3 * a), knot=24 + 12 * sin(3 * a + 1))

    haul0 = lambda f, n=24: haul(1 + (f - 1) % n)

    def haul(f):     # a board weighs more than a gull. Two beats, and a look back at the owner
        a = tau * (f - 1) / 24; q = sin(2 * a); back = smoothstep(.15, .6, sin(a))
        M = about((0, 0, 0), E3(-13 + 3 * q, 3 * sin(a), 0), Z * (-.13 * sin(2 * a)))
        return pose(cargo=hang(10 + 7 * sin(2 * a - 1.2), 7 * sin(a - .6), 13 * sin(a)), mask=(12 * sin(2 * a - 1), 8 + 10 * sin(2 * a)),
                    M=M, w1=52 * q + 12, w2=38 * sin(2 * a - .9) - 6, sweep=-6, head=(14 - 4 * q, 0, 78 * back), jaw=12 + 13 * back + 5 * q, tail=16 * sin(2 * a - 1), feet=12, bib=8 * sin(2 * a - .8), knot=10 + 14 * sin(2 * a - 1.2))

    def grab(f):     # brakes, closes the claws on frame 7, pulls twice, and is off
        t = f - 1; u = smoothstep(9, 18, t); end = haul0(1); tug = sin((t - 6) * 1.5) * max(0, 1 - abs(t - 10) / 5)
        d = pose(cargo=hang(ease([(0, 0), (6, 0), (10, 16), (18, 10 + 7 * sin(-1.2))], t), 0, 0), mask=(16 - 14 * u, 8 * u),
                 M=about((0, 0, 0), E3(ease([(0, -20), (6, -34), (11, -4), (18, -13)], t), 7 * tug, 0), Z * (ease([(0, .18), (6, 0), (11, .10), (18, 0)], t) + .05 * tug)),
                 w1=ease([(0, 34), (4, 62), (18, 12)], t) + 46 * sin(t * 1.3) * smoothstep(4, 7, t) * (1 - u), w2=ease([(0, 16), (4, 30), (18, -6 - 38 * sin(.9))], t) + 30 * sin(t * 1.3 - .9) * smoothstep(4, 7, t) * (1 - u),
                 sweep=22 * (1 - u) - 6 * u, head=(ease([(0, 34), (6, 40), (11, -8), (18, 14)], t), 8 * tug, 0), jaw=ease([(0, 22), (6, 38), (8, -8), (18, 12)], t), tail=-24 + 24 * u + 16 * sin(-1) * u,
                 feet=ease([(0, -46), (5, -34), (7, 12), (18, 12)], t), bib=ease([(0, 20), (18, 8 * sin(-.8))], t), knot=ease([(0, 24), (18, 10 + 14 * sin(-1.2))], t))
        return {k: mix(d[k], end[k], smoothstep(15, 18, t)) if t < 18 else end[k] for k in d}

    def drop(f):     # lets go on frame 6, sees it fall, laughs, and is off for the next one
        t = f - 1; a = haul0(1); z = fly(1); fall = max(0, t - 5) / 24; lol = smoothstep(7, 10, t) * (1 - smoothstep(20, 24, t)); h = sin(t * 2.1) * lol
        d = pose(mask=(8 + 12 * h, 10), M=about((0, 0, 0), E3(-24 + 9 * h, 0, 0), Z * (.16 * smoothstep(5, 9, t) + .05 * h)), w1=22 + 34 * sin(t * 1.35), w2=8 + 26 * sin(t * 1.35 - .9), sweep=4, head=(-20 + 16 * h, 10 * sin(t * .8) * lol, 0), jaw=16 + 26 * abs(h), tail=12 * h, feet=ease([(0, 12), (5, -30), (10, 8), (24, 20)], t), bib=14 * h, knot=12 + 14 * h)
        p, q = smoothstep(0, 5, t), smoothstep(19, 24, t); r = {k: mix(mix(a[k], d[k], p), z[k], q) for k in d}
        r['cargo'] = a['cargo'] if t <= 5 else Matrix.Translation(Z * (.25 * fall - 9.81 / 2 * fall * fall * 3.2)) @ a['body'] @ hang(10 + 620 * fall, 0, 60 * fall)
        return r
    for name, n, fn in (('Thief_Drop', 25, drop), ('Thief_Grab', 19, grab), ('Thief_Dive', 13, dive), ('Thief_Fly', 25, fly), ('Thief_Haul', 25, haul)): absclip(rig, name, n, fn)


def fury():
    """What is left of a robbed surfer's good mood. Goes on his head bone: a shouting mouth over the grin, and steam out of both ears."""
    root = empty('Fury'); o0 = V((0, -.09, 1.31)); bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'mouth': ((0, -.24, .045), (0, -.40, .045), 'root')}
    for s, n in ((1, 'L'), (-1, 'R')):
        for i in range(3): bones['puff%d.%s' % (i + 1, n)] = ((s * .33, .06, .22), (s * .45, .06, .30), 'root')
    rig = armature('Fury_Rig', bones, root); b = B(); b.bone = 'mouth'; c = V((0, -.330, 1.372)) - o0
    # widest at the bottom, so it is a shout and not a smile
    out = [(.0, .056), (.080, .056), (.148, .046), (.168, .010), (.146, -.052), (.080, -.094), (0, -.104), (-.080, -.094), (-.146, -.052), (-.168, .010), (-.148, .046), (-.080, .056)]
    out = [(p.x, p.y) for p in catmull([V((x, y)) for x, y in out], 2, True)]
    def plate(pts, sw, y):
        # a thin bent disc that follows the round face, so it needs points in the middle too
        n = len(pts); m = V((sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n)); v0, f0 = len(b.v), len(b.f)
        at = lambda x, z, d: b.vt(c + V((x, y + d - .031 + .066 * (x / .15) ** 2, z)))
        G = [[at(m.x + (p[0] - m.x) * k, m.y + (p[1] - m.y) * k, d) for p in pts] for k, d in ((1, .05), (1, .006), (.94, 0), (.62, 0), (.3, 0))]; e = at(m.x, m.y, 0)
        for A, C in zip(G, G[1:]):
            for q in range(n): b.fc([A[q], A[(q + 1) % n], C[(q + 1) % n], C[q]], sw)
        for q in range(n): b.fc([G[-1][q], G[-1][(q + 1) % n], e], sw)
        b.close(v0, f0, -Y)
    plate([(x * 1.13, y * 1.15) for x, y in out], 'maroon', .0)
    plate(out, 'mouth', -.012)
    plate([(-.140, .038), (-.07, .048), (0, .048), (.07, .048), (.140, .038), (.134, .002), (.06, .006), (0, .007), (-.06, .006), (-.134, .002)], 'tooth', -.026)
    plate([(-.082, -.086), (0, -.094), (.082, -.086), (.070, -.050), (.022, -.036), (0, -.042), (-.022, -.036), (-.070, -.050)], 'tongue', -.024)
    b.mat = 'glow'
    for s, n in ((1, 'L'), (-1, 'R')):
        for i in range(3):
            b.bone = 'puff%d.%s' % (i + 1, n); p = V((s * .33, .06, .22))
            for q, r in (((0, 0, 0), .115), ((s * .10, .02, .05), .092), ((s * .03, -.05, .09), .085), ((s * .06, .07, -.03), .075)): b.ball(p + V(q), r, 'white', 9, 6)
    b.make('Fury_Mesh', None, rig=rig, sharp=60)

    def steam(f):
        d = {'root': I4}; a = tau * (f - 1) / 24
        d['mouth'] = about(c, E3(), k=1) @ Matrix.Translation(c) @ Matrix.Diagonal((1 + .05 * sin(4 * a), 1, 1 + .20 * sin(4 * a), 1)) @ Matrix.Translation(-c)
        for s, n in ((1, 'L'), (-1, 'R')):
            for i in range(3):
                t = ((f - 1) / 24 + i / 3 + (.16 if s < 0 else 0)) % 1; k = max(.004, 1.25 * smoothstep(0, .35, t) * (1 - smoothstep(.62, .97, t)))
                d['puff%d.%s' % (i + 1, n)] = about((s * .33, .06, .22), E3(0, 60 * t, 0), (s * .46 * t ** .7, .10 * t, .50 * t * t + .10 * t), k)
        return d
    absclip(rig, 'Fury_Steam', 25, steam)
    return rig


def fry_box():
    """On the car: the finished fry box, whose guard has turned burglar too, and what he has for sale."""
    names = ('FryBox', 'FryBox_Base', 'FryBox_Carton', 'FryBox_Carton_Mesh', 'FryBox_Gull', 'FryBox_HitchArms', 'FryBox_Spoon', 'FryBox_SpoonPost', 'Guard_Beak', 'Guard_Mesh', 'Guard_Rig')
    got = borrow('more-weapons/seagull-swarm.blend', *names)
    for n, o in got.items(): COL.objects.link(o); o.name = n
    b = B(); disguise(b, False)
    for i, v in enumerate(b.v): b.v[i] = v * .36
    m = b.make('Guard_Disguise', None, rig=got['Guard_Rig'], sharp=60)
    # two boards among the fries, and the price
    ct = got['FryBox_Carton']; loot = []
    for look, x, z, ry, rz in (('kip', .100, .585, -9, 8), ('luna', -.100, .565, 10, -10)):
        o = D.objects['Loot_%s_LOD1' % look.title()].copy(); o.data = o.data.copy(); COL.objects.link(o); o.vertex_groups.clear()
        for k in list(o.modifiers): o.modifiers.remove(k)
        P = [v.co for v in o.data.vertices]; mid = V([(min(p[i] for p in P) + max(p[i] for p in P)) / 2 for i in range(3)])
        o.data.transform(T((x, -.070, z), (0, 0, 0)) @ E3(6, ry, 180 + rz).to_4x4() @ Matrix.Scale(.34, 4) @ E3(0, -90, 0).to_4x4() @ Matrix.Translation(-mid)); o.parent = None; o.matrix_basis = I4.copy(); loot.append(o)
    b = B(); p = V((.105, -.020, .635)); b.tube([p + V((-.05, .0, .085)), p + V((-.02, .012, .07)), p + V((0, .012, .05))], .004, 'cream', 5)
    b.prism([(-.075, -.075), (.075, -.075), (.075, .050), (.050, .075), (-.050, .075), (-.075, .050)], .010, 'cream', 'red', .002, BACK(p) @ T((0, 0, .008), (0, 0, 7)), art=('tag', -.076, -.076, .076, .076))
    loot.append(b.make('tag')); join('FryBox_Loot', loot, par=ct); D.objects['FryBox_Loot'].matrix_basis = I4.copy()
    return got


def build():
    collection('Finders Keepers'); rig = thief(); clips(rig); loot = boards(rig); fury(); fry_box()
    D.objects['Fury'].location = (3, 0, 0); D.objects['FryBox'].location = (5, 0, 0)
    return loot


if __name__ == '__main__':
    begin(); loot = build(); low = {1: [], 2: []}
    for name, shares in (('Thief_Mesh', (.36, .11)), ('Thief_XP', (.6, .4)), ('Fury_Mesh', (.30, .10)), ('Guard_Disguise', (.4, .15))):
        for n in (1, 2): low[n].append(lighter(D.objects[name], n, shares[n - 1]))
    full = [o for o in D.objects if o.type == 'MESH' and '_LOD' not in o.name]
    for n in (1, 2): low[n] += [o for o in loot if o.name.endswith('_LOD%d' % n)]
    for o in D.objects:
        if o.type == 'MESH': print('OUT', o.name, tris(o), [round(x, 2) for x in o.dimensions], [m.name for m in o.data.materials])
    save('finders-keepers', {'': full, '-lod1': low[1], '-lod2': low[2]})
