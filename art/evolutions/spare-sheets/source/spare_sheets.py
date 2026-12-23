"""Spare Sheets: whoever the ghosts scare gets a sheet too. A sheet for any surfer, what is left of him afterwards, and a stack of clean ones for the car."""
FILE = 'spare-sheets'
SIGNS = fields('take')
REG.update(SIGNS)
KEEP = ('head',)
HEM = .34                                                       # the sheet is too short, like those of the cars
EYES = ((-1, .185, 1.470, .125, .160), (1, .190, 1.490, .142, .180))   # side, x and z of the middle, half width and height. Cut by hand
BONES = ('body', 'chest', 'head', 'arm.R', 'arm.L')
FROM = {'body': 'pelvis', 'chest': 'chest', 'head': 'head', 'arm.R': 'hand.R', 'arm.L': 'hand.L'}


def sheet_materials():
    """The same three sheets as on the ghosts of the car."""
    MAT['sheet'].name = 'M_SpareSheets_White'
    for n in ('Roses', 'Picnic'):
        m = MAT['sheet'].copy()
        m.name = 'M_SpareSheets_' + n
        i = bpy.data.images.load(os.path.join(LAST, 'maps', 'Sheet_%s.png' % n), check_existing=True)
        i.pack()
        for x in m.node_tree.nodes:
            if x.type == 'TEX_IMAGE': x.image = i
        MAT[n.lower()] = m
        if n.lower() not in MATS: MATS.append(n.lower())


def sample():
    """Where the bones of the surfer go in every frame, measured from the pose in which the sheet was laid over him."""
    arm, ms = surfer(('kip',), 0)
    set_pose(arm, **STILL)
    ground(arm, 0)
    M0 = {k: arm.pose.bones[v].matrix.inverted() for k, v in FROM.items()}
    rest_ = {k: (arm.pose.bones[v].tail if v.startswith('hand') else arm.pose.bones[v].head).copy() for k, v in FROM.items()}
    out = {}
    for c, (n, _) in CLIPS.items():
        out[c] = []
        for f in range(1, n + 1):
            put_pose(arm, c, f)
            out[c].append({k: arm.pose.bones[v].matrix @ M0[k] for k, v in FROM.items()})
    for o in [arm] + ms: bpy.data.objects.remove(o)
    return rest_, out


FACE = {}


def face_plane(bm):
    """Smooths the cloth where the eyes go: each hole gets a gently curved spot that lies in front of all folds."""
    front = [v for v in bm.verts if v.co.y < -.1]
    for s, x, z, rx, rz in EYES:
        near = [v for v in front if ((v.co.x - s * x) / rx) ** 2 + ((v.co.z - z) / rz) ** 2 < 1.7]
        # y = a + b x + c z + d (x x + z z), fitted and then moved to the front until nothing sticks out
        A = [(1, v.co.x - s * x, v.co.z - z, (v.co.x - s * x) ** 2 + (v.co.z - z) ** 2) for v in near]
        k = np.linalg.lstsq(np.array(A), np.array([v.co.y for v in near]), rcond=None)[0]
        k[3] = max(.15, min(1.2, k[3]))
        k[0] -= max(0, max(float(np.dot(a, k)) - v.co.y for a, v in zip(A, near))) * .6
        FACE[s] = k
        for v in front:
            r = sqrt(((v.co.x - s * x) / rx) ** 2 + ((v.co.z - z) / rz) ** 2)
            if r < 2: v.co.y += (spot(s, v.co.x, v.co.z) - v.co.y) * (1 - smoothstep(1.2, 2, r))


def spot(s, x, z):
    _, cx, cz, _, _ = next(e for e in EYES if e[0] == s)
    a, b_ = x - s * cx, z - cz
    return float(np.dot(FACE[s], (1, a, b_, a * a + b_ * b_)))


def small_ghost():
    from mathutils.bvhtree import BVHTree
    joints, moves = sample()
    with bpy.data.libraries.load(WORK + '/drape.blend') as (a, b): b.objects = a.objects
    src = b.objects[0]
    bm = bmesh.new()
    bm.from_mesh(src.data)
    bpy.data.objects.remove(src)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, HEM + .06), plane_no=(0, 0, 1), clear_inner=True)
    for v in bm.verts:
        if v.co.z < HEM + .085: a = atan2(v.co.x, -v.co.y); v.co.z += .028 * sin(a * 9) + .018 * sin(a * 4 + 1) - .02
    for _ in range(5): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * .022
    face_plane(bm)
    me = bpy.data.meshes.new('SpareSheet')
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(MAT['sheet'])
    me.polygons.foreach_set('material_index', [0] * len(me.polygons))
    me.uv_layers[0].name = 'UVMap'
    root = empty('SpareGhost')
    ob = bpy.data.objects.new('SpareSheet', me)
    COL.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new('d', 'DECIMATE')
    m.ratio = min(1, 2900 / tris(ob))
    m.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier='d')
    me = ob.data
    P = [v.co.copy() for v in me.vertices]
    lo, hi = [V([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]
    B0 = {'root': ((0, 0, 0), (0, 0, .3), None)}
    for k, up in (('body', 'root'), ('chest', 'body'), ('head', 'chest'), ('arm.R', 'chest'), ('arm.L', 'chest')): B0[k] = (joints[k], joints[k] + Z * .15, up)
    for k, (x, y) in {'front': (0, lo.y), 'back': (0, hi.y), 'left': (hi.x, 0), 'right': (lo.x, 0)}.items(): B0[k] = ((x * .6, y * .6, .75), (x, y, HEM), 'body')
    rig = armature('Spare_Rig', B0, root)

    def weights(p):
        w = {}
        t = 1 - smoothstep(.40, 1.00, p.z)
        x, y = p.x / hi.x, p.y / (hi.y if p.y > 0 else -lo.y)
        q = x * x + y * y or 1
        w['left' if x > 0 else 'right'] = t * x * x / q
        w['back' if y > 0 else 'front'] = t * y * y / q
        r = 1 - t
        h = joints['arm.L' if p.x > 0 else 'arm.R']
        a = r * (1 - smoothstep(.24, .56, (p - h).length)) * smoothstep(.22, .50, abs(p.x))
        w['arm.L' if p.x > 0 else 'arm.R'] = a
        r -= a
        k = r * smoothstep(1.12, 1.42, p.z) * (1 - smoothstep(.42, .62, abs(p.x)))
        w['head'] = k
        r -= k
        c = r * smoothstep(.80, 1.15, p.z)
        w['chest'] = c
        w['body'] = r - c
        top = sorted(w.items(), key=lambda i: -i[1])[:4]
        s = sum(v for _, v in top)
        return {n: v / s for n, v in top if v > .003}

    def skin(o):
        o.parent = rig
        g = {q.name: o.vertex_groups.new(name=q.name) for q in rig.data.bones}
        for v in o.data.vertices:
            w = weights(v.co)
            s = sum(w.values())
            for n, x in w.items(): g[n].add([v.index], x / s, 'REPLACE')
        o.modifiers.new('Rig', 'ARMATURE').object = rig
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))

    # two holes, cut in a hurry. He looks out, and he doesn't like what he sees
    tree = BVHTree.FromPolygons(P, [list(f.vertices) for f in me.polygons])

    def on(x, z, out=0.):
        return V((x, spot(1 if x > 0 else -1, x, z) - out, z))
    b = B()

    def oval(x, z, rx, rz, colour, out, n=20, jag=0, lift=0.):
        v0, f0 = len(b.v), len(b.f)
        G = [[b.vt(on(x, z, out + lift))]]
        for t in (.35, .7, 1): G.append([b.vt(on(x + rx * t * (1 + jag * (k % 2) * (t == 1)) * cos(tau * k / n), z + rz * t * (1 + jag * (k % 2) * (t == 1)) * sin(tau * k / n), out + lift * sqrt(1 - t * t))) for k in range(n)])
        for k in range(n):
            j = (k + 1) % n
            b.fc([G[0][0], G[1][k], G[1][j]], colour)
            for i in (1, 2): b.fc([G[i][k], G[i + 1][k], G[i + 1][j], G[i][j]], colour)
        b.close(v0, f0, -Y)
    for s, x, z, rx, rz in EYES:
        oval(s * x, z, rx, rz, 'xblack', .014, 22, .07)
        c = on(s * x, z, .012)
        b.eye(V((s * (x - .004), c.y, z + .004)), (rx * .72, rz * .72), (s * .10, -1, .04), look=(-s * .10, -.05 if s < 0 else .06), art='eye', n=16, flat=.42, rim=None, z=1.12)
    eyes = b.make('SpareEyes', None, sharp=60)
    skin(eyes)
    skin(ob)

    # the washing instructions, still on their pegs
    b = B()
    size, tz = .30, 1.02

    # it hangs from the pegs, in front of the folds
    behind = [p.y for p in P if abs(p.x) < size * .6 and abs(p.z - tz) < size * .6 and p.y > 0]
    flat = max(behind) + .012

    def back(x, z, out=0.): return V((x, flat + out - .25 * x * x, z))
    n = 4
    v0, f0 = len(b.v), len(b.f)
    G = [[b.vt(back(size * (i / n - .5), tz + size * (j / n - .5), .022 + .02 * (1 - j / n))) for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n): b.fc([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], 'wash', [(1 - i / n, j / n), (1 - (i + 1) / n, j / n), (1 - (i + 1) / n, (j + 1) / n), (1 - i / n, (j + 1) / n)])
    b.close(v0, f0, Y)
    for s in (-1, 1):
        p = back(s * size * .38, tz + size * .5, .038)
        for q in (-1, 1): b.box((.015, .022, .080), 'wood', .003, T(p + V((q * .010, 0, .012)), (0, q * 7, 0)), 1)
    tag = b.make('SpareTag', None)
    skin(tag)

    # the sheet follows the surfer of the same frame, and its hem follows a little later
    def follow(clip_, t, late=1.):
        n = CLIPS[clip_][0]
        M = moves[clip_]
        D = dict(M[min(n - 1, max(0, t))])
        D['root'] = I4
        body = D['body']
        calm = body.lerp(Matrix.Translation(body.translation), .5)
        for k in ('front', 'back', 'left', 'right'): D[k] = calm
        return D

    def swing(D, **k):
        for n, (x, y, z) in k.items(): D[n] = Matrix.Translation((x, y, z)) @ D[n]
        return D

    def run_(f):
        t = f - 1
        a = tau * t / 12
        D = follow('Spare_Run', t)
        w = lambda k, p, s: s * sin(k * a + p)
        return swing(D, front=(0, .02 + w(2, .5, .03), .03 + w(2, 1, .02)), back=(w(1, 0, .05), .17 + w(2, 0, .05), .10 + w(2, 1.4, .05)), left=(.05 + w(2, 2, .035), .07 + w(1, 0, .03), .04 + w(2, 3, .03)), right=(-.05 - w(2, 2.6, .035), .07 - w(1, 0, .03), .04 + w(2, 3.6, .03)))

    def boo_(f):
        t = f - 1
        k = ease([(0, 0), (3, -.3), (5, 1), (10, .8), (18, 0)], t)
        u = max(0, k)
        j = sin(t * 2.3) * u * .03
        a = 1 - smoothstep(0, 4, t) + smoothstep(14, 18, t)
        D = follow('Spare_Boo', t)
        w = lambda q, p, s: a * s * sin(p)
        return swing(D, front=(0, -.16 * u + a * .02 + w(2, .5, .03), .16 * u + j + a * .03 + w(2, 1, .02)), back=(0, .16 * u + a * .17, .12 * u - j + a * .10 + w(2, 1.4, .05)), left=(.18 * u + a * .05 + w(2, 2, .035), a * .07, .14 * u + j + a * .04 + w(2, 3, .03)), right=(-.18 * u - a * .05 - w(2, 2.6, .035), a * .07, .14 * u - j + a * .04 + w(2, 3.6, .03)))

    def catch_(f):
        """Comes down from above like a sheet that somebody shakes out, and lands on him on frame 12."""
        t = f - 1
        D = follow('Spare_Catch', t)
        high = ease([(0, 2.3), (3, 2.1), (11, 0), (24, 0)], t) if t < 11 else 0
        flat = ease([(0, .10), (3, .16), (9, .80), (11, 1.06), (13, .97), (15, 1), (24, 1)], t)
        w = 1 - smoothstep(8, 13, t)
        if t < 11:
            M = D['body'].lerp(I4, .4)
            F = Matrix.Translation((0, 0, high + 1.9 * (1 - flat) * .9)) @ E3(4 * sin(t), 6 * sin(t * .9), 0).to_4x4() @ Matrix.Diagonal((1 + .15 * w, 1 + .15 * w, flat, 1))
            for k in D:
                if k != 'root': D[k] = F.lerp(D[k], smoothstep(8, 11, t))
        a = smoothstep(20, 24, t)                       # already the first frame of the run
        r = run_(1)
        D = swing(D, front=(0, -.18 * w, .26 * w), back=(0, .18 * w, .26 * w), left=(.22 * w, 0, .24 * w), right=(-.22 * w, 0, .24 * w))
        if a: D = {k: D[k].lerp(r[k], a) for k in D}
        return D

    def vanish_(f):
        """Nobody home: the sheet falls flat, and a pair of flip-flops is all that is left. Hide the surfer on frame 1."""
        t = f - 1
        s_ = ease([(0, 1), (3, 1.08), (11, .12), (14, .05), (20, .03)], t)
        w = smoothstep(3, 12, t)
        F = Matrix.Translation((0, 0, .02 - HEM * s_ * w)) @ E3(0, 3 * sin(t * .8) * (1 - w), 0).to_4x4() @ Matrix.Diagonal((1 + .16 * w, 1 + .16 * w, s_, 1))
        D = {k: F for k in B0}
        D['root'] = I4
        return swing(D, front=(0, -.10 * w, 0), back=(0, .10 * w, 0), left=(.12 * w, 0, 0), right=(-.12 * w, 0, 0))
    for n, k, fn in (('Spare_Catch', 25, catch_), ('Spare_Boo', 19, boo_), ('Spare_Vanish', 21, vanish_), ('Spare_Run', 13, run_)): absclip(rig, n, k, fn)
    return root


def flip_flops():
    """One on its feet, one on its back. He left in a hurry."""
    root = empty('FlipFlops')
    b = B()
    for s, M in ((-1, T((-.17, -.02, .022), (0, 0, 14))), (1, T((.19, .06, .040), (4, 16, -38)))):
        with b.on(M):
            out = [(.062 * sin(a) * (1.18 if cos(a) > 0 else .92) + s * .012 * cos(a), .150 * cos(a)) for a in (tau * k / 18 for k in range(18))]
            out = [(x, -y) for x, y in out]
            b.prism(out, .036, 'aqua', 'navy', .006)
            b.prism([(x * .86, y * .90) for x, y in out], .008, 'teal', None, 0, T((0, 0, .019)))
            for q in (-1, 1): b.tube([(0, -.082, .022), (q * .030, -.040, .062), (q * .060, .020, .050), (q * .062, .046, .016)], [(.012, .007)] * 4, 'coral', 7, up=Z, sm=2, ends=True)
            b.ball((0, -.082, .030), (.011, .011, .014), 'coral', 7, 4)
    b.make('FlipFlops_Mesh', root)
    return root


def stack():
    """Far too many clean sheets on the free end of the ironing board, and a piece of cardboard. Same origin as `IroningBoard`, clips with the same names as his."""
    root = empty('SheetStack')
    q = random.Random(5)
    floors = []
    z = .502
    for i in range(9):
        b = B()
        h = q.uniform(.046, .058)
        kind = ('sheet', 'roses', 'picnic')[i % 3]
        x, y = -.335 + q.uniform(-.012, .012), -.050 + q.uniform(-.010, .010)
        o = empty('Stack_%d' % (i + 1), root, (x, y, z), (0, 0, q.uniform(-9, 9)), .05)
        first = len(b.f)
        # folded: a stack of soft layers with the fold in front
        for k in range(3):
            b.box((.150 - .006 * k, .190 - .008 * k, h / 3 * .98), 'RAW', h / 7, T((0, 0, h * (k + .5) / 3)), 2)
        for f, uv in zip(b.f[first:], b.uv[first:]): uv[1] = [(b.v[i_].x * 2.2 + .3 + .31 * i, (b.v[i_].y + b.v[i_].z) * 2.2 + .2) for i_ in f]
        b.mi = [MATS.index(kind)] * len(b.f)
        b.make('Stack_%d_Mesh' % (i + 1), o, sharp=50)
        floors.append((o, x, y, z))
        z += h * .96
    b = B()
    s = empty('Stack_Sign', root, (-.335, -.05, z))
    b.tube([(0, 0, -.02), (.004, 0, .11)], .0075, 'wood', 6, ends=True)
    sign(b, [(-.128, -.092), (.120, -.100), (.130, .088), (-.118, .100)], .010, 'take', 'ink', T((.004, -.010, .185), (0, -5, 0)) @ frame(X, Z, -Y), .128)
    b.make('Stack_Sign_Mesh', s)
    floors.append((s, -.335, -.05, z))
    N = len(floors)

    def sway(amount, turn):
        """The higher up, the more it leans. Never falls."""
        for i, (o, x, y, h) in enumerate(floors):
            k = (i / (N - 1)) ** 1.6
            o.location = (x + amount[0] * k, y + amount[1] * k, h)
            o.rotation_euler = (radians(-amount[1] * 90 * k), radians(amount[0] * 90 * k), o['turn'] + radians(turn * k))
    for o, *_ in floors: o['turn'] = o.rotation_euler.z
    obs = [o for o, *_ in floors]
    clip(obs, 'Ironing_Boo', 25, lambda f: sway((-.012 * sin((f - 1) * .9) * sin(pi * (f - 1) / 24), .055 * sin(tau * (f - 1) / 12) * sin(pi * (f - 1) / 24)), 0), 1)
    clip(obs, 'Ironing_Loop', 73, lambda f: sway((-.004 - .012 * sin(tau * (f - 1) / 36), .022 * sin(tau * (f - 1) / 72)), 4 * sin(tau * (f - 1) / 72)), 2)
    return root


def build(only=None):
    collection('Spare Sheets')
    sheet_materials()
    small_ghost()
    flip_flops()
    stack()
    bpy.data.objects['FlipFlops'].location = (1.6, 0, 0)
    bpy.data.objects['SheetStack'].location = (2.8, 0, 0)


LOOPS = ('Spare_Run', 'Ironing_Loop')
