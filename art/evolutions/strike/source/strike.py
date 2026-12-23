# Strike!, the evolved sunscreen slick. The trail is a polished bowling lane, and whoever slips on it slides off with a bowling ball for a head.
# Pieces: Lane (a tile of 2 m, plain and with arrows) with its rounded end, StrikeBall, Pin, StrikeSign, and CountBall, the bat on the vampire's coffin.
ATLAS = 'Strike'; from mathutils.bvhtree import BVHTree
import os; D_ = os.path.dirname(os.path.abspath(__file__)); exec(open(D_ + '/kit.py', encoding='utf8').read())

# ------------------------------------------------------------------ the lane. One tile: 2 m long, 8.3 m wide, both ends match
HALF, PLANK, TOP = 3.2, .8, .12
def plank(x): return 'plank_%d' % (min(7, max(0, int((x + HALF) // PLANK))) + 1)
def kerb(b, path, fine=True, seg=6, ws=None, puffs=2, skirt=True):
    # a roll of sunscreen, piped like the edge of a cake. path: (point, direction outwards); u runs along with 2 m to a picture
    A = [-58, -30, 0, 30, 60, 90, 120, 150, 180, 215] if fine else [-40, 20, 90, 160, 200]; L = [0]; n = len(path)
    for (p, _), (q, _) in zip(path, path[1:]): L.append(L[-1] + (q - p).length)
    G = []
    for (p, o), l in zip(path, L):
        r = .205 + .075 * abs(sin(pi * puffs * l)) if fine else .255; row = []
        for a in A: t = radians(a); row.append(p + (-o) * (r * cos(t) * -1 if 0 else r * cos(t)) + Z * (.17 + r * 1.08 * sin(t)))
        if skirt: row.append(p + o * .20 - Z * .5)
        G.append(row)
    grid(b, G, 'curb', lambda i, j, c: (L[i] / 2 % 1 if i == 0 or L[i] / 2 % 1 > 1e-6 else 1, min(1, j / (len(A) - 1))), None if 0 else Z, ws)
def tile(name, rig, art, ny=4, nk=24, fine=True, simple=False):
    b = B()
    for k in range(8):
        x0 = -HALF + PLANK * k; b.bone = 'plank_%d' % (k + 1)
        prof = [(x0, TOP), (x0 + PLANK, TOP)] if simple else [(x0 + .006, -.20), (x0 + .006, TOP - .018), (x0 + .024, TOP), (x0 + PLANK - .024, TOP), (x0 + PLANK - .006, TOP - .018), (x0 + PLANK - .006, -.20)]
        grid(b, [[(x, -1 + 2 * i / ny, z) for x, z in prof] for i in range(ny + 1)], art, lambda i, j, c: ((prof[j][0] + HALF) / (2 * HALF), 1 - i / ny), Z)
    for s, n in ((1, 'curb_L'), (-1, 'curb_R')):
        b.bone = n; g = 2 if simple else 6; grid(b, [[(s * (HALF + .27 * (1 - cos(pi * j / g))), y, TOP - .09 * sin(pi * j / g)) for j in range(g + 1)] for y in ((-1, 1) if simple else (-1, 0, 1))], 'gutter', None, Z)
        kerb(b, [(V((s * 3.92, -1 + 2 * i / nk, 0)), X * s) for i in range(nk + 1)], fine)
    return b.make(name, rig=rig, sharp=60)
def lane():
    root = empty('Lane'); T_ = {'root': ((0, 0, 0), None), 'curb_L': ((3.92, 0, .1), 'root'), 'curb_R': ((-3.92, 0, .1), 'root')}; T_.update({'plank_%d' % (k + 1): ((-2.8 + .8 * k, 0, .1), 'root') for k in range(8)}); rig = armature('Lane_Rig', bone_table(T_), root)
    tile('Lane_Mesh', rig, 'lane'); tile('Lane_Arrows', rig, 'arrows'); J = {k: V(v[0]) for k, v in T_.items()}
    def land(f):        # the kerbs squirt out, and the boards drop into place from the middle outwards
        t = f - 1; D = {'root': I4}
        for s, n in ((1, 'curb_L'), (-1, 'curb_R')): g = keys(t, [(0, .05), (4, 1.3), (7, .9), (10, 1)]); D[n] = TR(-s * 3.2 * (1 - smoothstep(0, 5, t)), 0, 0) @ about(V((J[n].x, 0, 0)), scl(g, 1, g))
        for k in range(8):
            n = 'plank_%d' % (k + 1); s = 1 if k > 3 else -1; w = int(abs(k - 3.5)) * 2.2; u = t - w - 1; z = keys(u, [(0, 1.5), (5, 0), (7, .13), (9, 0)]); a = keys(u, [(0, 55), (5, -5), (7, 4), (9, 0)])
            D[n] = TR(0, 0, z) @ about(J[n], E_(0, s * a, 0)) @ about(J[n], I4 if u > 0 else tiny)
        return D
    def dry(f):         # the boards sink one after the other and the sunscreen melts away
        t = f - 1; D = {'root': I4}
        for s, n in ((1, 'curb_L'), (-1, 'curb_R')): D[n] = about(V((J[n].x, 0, 0)), scl(keys(t, [(0, 1), (12, 1.25), (24, .5)]), 1, keys(t, [(0, 1), (12, .45), (24, .03)])))
        for k in range(8): n = 'plank_%d' % (k + 1); w = (3.5 - abs(k - 3.5)) * 2; g = smoothstep(4 + w, 13 + w, t); D[n] = TR(0, 0, -.20 * g) @ about(J[n], E_(0, (10 if k % 2 else -10) * sin(pi * g), 0))
        return D
    clip(rig, 'Lane_Land', 17, lambda f: move(rig, land(f)), 1); clip(rig, 'Lane_Dry', 25, lambda f: move(rig, dry(f)), 1); rest(rig); return root
def edge(x): return -1.15 * max(0, 1 - (abs(x) / 3.92) ** 2.8) ** .55
def end_mesh(name, rig, fine=True):
    # where the lane stops: boards behind a black foul line, and the kerb goes round. Joins a tile at its origin and points along -Y
    b = B(); b.bone = 'root'; n = 16 if fine else 6; xs = [-3.92 + 7.84 * i / n for i in range(n + 1)]
    floor = [[(x, edge(x) * j / 3, TOP) for x in xs] for j in range(4)]; grid(b, floor, 'lane', lambda i, j, c: (min(1, max(0, (xs[j] + HALF) / (2 * HALF))), 1 + floor[i][j][1] / 2), Z)
    b.box((2 * HALF, .13, .012), 'ink', .003, T((0, -.16, TOP + .004)), 1)
    m = 44 if fine else 10; P = [V((-3.92 * cos(pi * i / m), edge(3.92 * cos(pi * i / m)), 0)) for i in range(m + 1)]; out = []
    for i, p in enumerate(P): d = (P[min(m, i + 1)] - P[max(0, i - 1)]).normalized(); out.append((p, V((d.y, -d.x, 0)) if 0 < i < m else X * (1 if i else -1)))
    kerb(b, out, fine)
    if fine:
        for x, y, r in ((-3.1, -1.12, .13), (1.9, -1.55, .16), (2.35, -1.62, .08), (-.6, -1.58, .10), (4.35, -.3, .09)): b.ball((x, y, .02), (r * 1.5, r * 1.3, r * .6), 'lotion', 10, 4, z0=.4)
    return b.make(name, rig=rig, sharp=60)
def lane_end():
    root = empty('Lane_End'); rig = armature('Lane_End_Rig', bone_table({'root': ((0, 0, 0), None)}), root); end_mesh('Lane_End_Mesh', rig)
    clip(rig, 'Lane_End_Land', 17, lambda f: move(rig, {'root': scl(keys(f - 1, [(0, .05), (6, 1.04), (10, 1)]), keys(f - 1, [(0, .05), (8, 1.25), (12, .94), (16, 1)]), keys(f - 1, [(0, .05), (6, 1.4), (10, .9), (14, 1)]))}), 1)
    clip(rig, 'Lane_End_Dry', 25, lambda f: move(rig, {'root': TR(0, 0, keys(f - 1, [(0, 0), (12, 0), (24, -.2)])) @ scl(1, 1, keys(f - 1, [(0, 1), (12, .6), (24, .05)]))}), 1); rest(rig); return root
def by_hand(art):       # lighter tiles are built, not thinned, so the edges of two neighbours still meet
    def make(o, n):
        global COL
        COL = o.users_collection[0]; t_ = tile(o.name.replace('_Mesh', '') + '_LOD%d' % n, o.find_armature(), art, 2 if n == 1 else 1, 2 if n == 1 else 1, False, n == 2); t_.hide_render = True; t_.hide_set(True); return t_
    return make
def end_by_hand(o, n):
    global COL
    COL = o.users_collection[0]; t_ = end_mesh('Lane_End_LOD%d' % n, o.find_armature(), False); t_.hide_render = True; t_.hide_set(True); return t_
HAND = {'Lane_Mesh': by_hand('lane'), 'Lane_Arrows': by_hand('arrows'), 'Lane_End_Mesh': end_by_hand}; KEEP = ('mouth',)
LODS = {'StrikeSign_Mesh': (.45, .16), 'StrikeBall_Mesh': (.40, .13), 'Pin_Mesh': (.40, .14)}

# ------------------------------------------------------------------ a bowling ball has three holes: two eyes and a mouth
def marble(b, c, r, n=28, l=16):
    b.ball(c, r, 'ball', n, l, uv=lambda u, v: (u, v))
def hole(b, c, r, d, h, sw='hole', tall=1):
    # a dark hole with a thick rim, on the ball round c. d: direction, h: how wide
    d = V(d).normalized(); up = Z - d * d.z; M = aim(V(c) + d * r, d, up) @ T(s=(1, tall, 1)); s = r - sqrt(max(0, r * r - (h * 1.25) ** 2)); z = r * .012
    b.lathe([(h * 1.30, -s - z), (h * 1.24, z * 1.2), (h * 1.10, z * 2.4), (h * .96, z * 1.6), (h * .90, z * .6)], 'rim', 20, M, cap=False); b.lathe([(h * .94, z * .7), (0, z * .7)], sw, 20, M, cap=False); return M
def strike_ball():
    # rolls round its middle, and that is where its origin is
    R0 = .42; root = empty('StrikeBall'); de, dm = {1: P(27, 24), -1: P(-27, 24)}, P(0, -23); T_ = {'root': ((0, 0, 0), None), 'ball': ((0, 0, 0), 'root'), 'eye_L': (de[1] * R0, 'ball'), 'eye_R': (de[-1] * R0, 'ball'), 'mouth': (dm * R0, 'ball')}
    rig = armature('StrikeBall_Rig', bone_table(T_), root); b = B(); b.bone = 'ball'; marble(b, (0, 0, 0), R0)
    for s in (1, -1):
        b.bone = 'ball'; hole(b, (0, 0, 0), R0, de[s], .118 if s > 0 else .104); b.bone = 'eye_L' if s > 0 else 'eye_R'; r = .108 if s > 0 else .090; eyeball(b, de[s] * (R0 - .022), r, de[s] + V((-s * .16, 0, -.05)), 'eyebig', 18)
    b.bone = 'ball'; M = hole(b, (0, 0, 0), R0, dm, .108, 'mouth', 1.16); b.bone = 'mouth'
    with b.on(M): b.ball((0, -.062, .006), (.062, .046, .022), 'tongue', 10, 5); [b.box((.044, .040, .022), 'white', .008, T((x, .088, .008)), 1) for x in (-.024, .024)]
    b.make('StrikeBall_Mesh', rig=rig, sharp=60); J = {k: V(v[0]) for k, v in T_.items()}
    def face(D, l=1., r=1., m=1.): D['eye_L'] = D['ball'] @ about(J['eye_L'], scl(l, l, l)); D['eye_R'] = D['ball'] @ about(J['eye_R'], scl(r, r, r)); D['mouth'] = D['ball'] @ about(J['mouth'], scl(1, 1, m)); return D
    def roll(f): t = (f - 1) / 12; return face({'root': I4, 'ball': E_(360 * t, 0, 0)}, 1.06 + .08 * sin(tau * t), 1.06 - .08 * sin(tau * t), 1 + .1 * sin(tau * 2 * t))
    def pop(f):         # drops on his head, and only then the eyes open
        t = f - 1; z = keys(t, [(0, 1.1), (5, 0), (7, .07), (9, 0)]); q = keys(t, [(0, 1.12), (4, 1.12), (6, .84), (9, 1.05), (12, 1)]); return face({'root': I4, 'ball': TR(0, 0, z - R0 * (1 - q)) @ scl(1 / q ** .5, 1 / q ** .5, q)}, keys(t, [(0, .02), (7, .02), (10, 1.35), (14, 1)]), keys(t, [(0, .02), (8, .02), (11, 1.35), (15, 1)]), keys(t, [(0, .3), (7, .3), (10, 1.3), (14, 1)]))
    def dizzy(f): t = tau * (f - 1) / 24; return face({'root': I4, 'ball': E_(9 * sin(t), 11 * cos(t), 8 * sin(t + 1))}, 1 + .14 * sin(2 * t), 1 - .14 * sin(2 * t))
    clip(rig, 'Ball_Roll', 13, lambda f: move(rig, roll(f)), 1); clip(rig, 'Ball_Pop', 16, lambda f: move(rig, pop(f)), 1); clip(rig, 'Ball_Dizzy', 25, lambda f: move(rig, dizzy(f)), 1); rest(rig); return root
PIN = [(.0, 0), (.095, .0), (.112, .02), (.168, .20), (.180, .32), (.150, .47), (.092, .60), (.078, .665), (.092, .74), (.118, .82), (.108, .90), (.060, .955), (0, .97)]
def pin(b, M=I4, seg=14, face=True, k=1.):
    with b.on(M @ Matrix.Scale(k, 4)):
        sw = ['white'] * 6 + ['red', 'red'] + ['white'] * 4; b.lathe(PIN, sw, seg)
        if face:        # he sees it coming
            for s in (-1, 1): b.ball((s * .046, -.092, .838), (.036, .020, .042), 'white', 10, 6); b.ball((s * .044, -.111, .834), (.013, .008, .015), 'ink', 7, 4); b.tube([(s * .018, -.104, .902), (s * .070, -.078, .888)], [.009, .006], 'ink', 6, ends=True)
            b.ball((0, -.150, .425), (.036, .022, .048), 'mouth', 10, 6); b.ball((0, -.162, .402), (.022, .014, .018), 'tongue', 8, 4)
def one_pin():
    root = empty('Pin'); C = V((0, 0, .45)); rig = armature('Pin_Rig', bone_table({'root': ((0, 0, 0), None), 'body': ((0, 0, .45), 'root')}), root); b = B(); b.bone = 'body'; pin(b); b.make('Pin_Mesh', rig=rig, sharp=50)
    def wobble(f): t = tau * (f - 1) / 24; return {'root': I4, 'body': E_(8 * sin(t), 8 * cos(t), 14 * sin(2 * t))}
    clip(rig, 'Pin_Wobble', 25, lambda f: move(rig, wobble(f)), 1); clip(rig, 'Pin_Spin', 13, lambda f: move(rig, {'root': I4, 'body': about(C, E_(360 * (f - 1) / 12, 0, 25 * sin(tau * (f - 1) / 12)))}), 1); rest(rig); return root

# ------------------------------------------------------------------ STRIKE! It always faces the camera, 7 m wide
WORD = 'STRIKE!'
def glyph(b, ch, size, grow, depth, y, faces, x0=0, z0=0, res=4):
    # one letter of the game's font as a solid. grow makes it fatter, for the outlines behind it. faces: front, side
    c = bpy.data.curves.new('g', 'FONT'); c.font = bpy.data.fonts.load(os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf'), check_existing=True); c.body = ch; c.size = size; c.offset = grow; c.extrude = depth / 2; c.bevel_depth = min(.02, depth / 4); c.resolution_u = res; c.bevel_resolution = 0; o = bpy.data.objects.new('g', c); COL.objects.link(o); bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0005); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); lo, hi = [f(v.co.y for v in bm.verts) for f in (min, max)]
    if grow:        # the fatter outline throws long spikes at sharp corners, so no point goes farther from the letter than a normal corner does
        c.offset = 0; bpy.context.view_layer.update(); thin = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); tree = BVHTree.FromPolygons([(q.co.x, q.co.y, 0) for q in thin.vertices], [p.vertices[:] for p in thin.polygons]); bpy.data.meshes.remove(thin)
        for v in bm.verts:
            p = V((v.co.x, v.co.y, 0)); near = tree.find_nearest(p)[0]; d = (p - near).length
            if d > grow * 1.3: p = near + (p - near) * (grow * 1.3 / d); v.co.x, v.co.y = p.x, p.y
    I = [b.vt((v.co.x + x0, y - v.co.z, v.co.y + z0)) for v in bm.verts]
    for f in bm.faces: b.fc([I[v.index] for v in f.verts], faces[0] if f.normal.z > .8 else faces[1], [(.5, min(1, max(0, (v.co.y - lo) / (hi - lo)))) for v in f.verts])
    w = [f(v.co.x for v in bm.verts) for f in (min, max)]; bm.free(); bpy.data.objects.remove(o); bpy.data.curves.remove(c); bpy.data.meshes.remove(m); return w
FLY = ((-3.5, 1.6, -40), (-2.0, 2.7, -18), (.1, 3.1, 8), (2.1, 2.7, 24), (3.5, 1.5, 46), (-3.2, -.6, -80), (3.3, -.7, 95))
def strike_sign():
    root = empty('StrikeSign'); b = B(); S_ = 1.95; b_ = B(); W = [glyph(b_, ch, S_, 0, .3, 0, ('letter', 'red')) for ch in WORD]; gap = .13; total = sum(w[1] - w[0] for w in W) + gap * (len(WORD) - 1); x = -total / 2; mid = []
    for w in W: mid.append(x + (w[1] - w[0]) / 2); x += w[1] - w[0] + gap
    up = lambda x: .62 * (1 - (x / (total / 2)) ** 2); lean = lambda x: 9 * x / (total / 2); JL = [V((x, 0, up(x))) for x in mid]
    T_ = {'root': ((0, 0, 0), None), 'burst': ((0, .3, .9), 'root')}; T_.update({'letter_%d' % (i + 1): (p, 'root') for i, p in enumerate(JL)}); T_.update({'pin_%d' % (i + 1): ((x * .72, .45, .8 + z * .45), 'root') for i, (x, z, _) in enumerate(FLY)}); rig = armature('StrikeSign_Rig', bone_table(T_), root)
    for i, (ch, w, p) in enumerate(zip(WORD, W, JL)):
        b.bone = 'letter_%d' % (i + 1); k = 1.12 if ch == '!' else 1
        with b.on(T(p, (0, lean(p.x), 0), k)): c = -(w[0] + w[1]) / 2; glyph(b, ch, S_, 0, .22, -.13, ('letter', 'letterside'), c); glyph(b, ch, S_, .055, .16, .04, ('white', 'white'), c, res=2); glyph(b, ch, S_, .115, .16, .17, ('navy', 'navy'), c, res=2)
    # a splash of sunscreen behind it, in two layers
    b.bone = 'burst'
    for g, y, sw, q in ((1, .42, 'lotion', 0), (.84, .33, 'red', .1)):
        n = 15; pts = []
        for i in range(2 * n): a = pi * i / n + q; r = (1 + .10 * sin(i * 2.4)) if i % 2 == 0 else .74; pts.append((4.35 * g * r * sin(a), 2.05 * g * r * cos(a) + .95))
        b.prism(pts, .07, sw, None, .02, FRONT((0, y, 0)))
    for i, (x, z, a) in enumerate(FLY): b.bone = 'pin_%d' % (i + 1); pin(b, T((x * .72, .45, .8 + z * .45), (0, a, 0)) @ T((0, 0, -.55)), 10, False, 1.15)
    b.make('StrikeSign_Mesh', rig=rig, sharp=40); J = {k: V(v[0]) for k, v in T_.items()}
    def pop(f):         # one letter after the other, a wave through all of them, and gone
        t = f - 1; D = {'root': I4}; out = 1 - smoothstep(41, 47, t); g = keys(t, [(0, .02), (5, 1.18), (8, .95), (11, 1)]) * max(.002, out); D['burst'] = about(J['burst'], E_(0, 4 * sin(t * .4), 0) @ scl(g, 1, g * (1 + .03 * sin(t * .8))))
        for i in range(len(WORD)):
            n = 'letter_%d' % (i + 1); u = t - 1.6 * i; g = keys(u, [(0, .002), (4, 1.45), (7, .88), (10, 1)]) * max(.002, 1 - smoothstep(40 + i * .5, 45 + i * .5, t)); h = .22 * max(0, sin(pi * (t - 18 - 1.6 * i) / 8)) if 18 + 1.6 * i < t < 26 + 1.6 * i else 0; D[n] = TR(0, -.25 * max(0, g - 1), h) @ about(J[n] + V((0, 0, .7)), E_(0, 5 * sin(t * .5 + i) * smoothstep(8, 14, u), 0) @ scl(g, g, g))
        for i, (x, z, a) in enumerate(FLY): n = 'pin_%d' % (i + 1); e = 1 - (1 - min(1, max(0, (t - 3) / 38))) ** 3; D[n] = TR(x * .62 * e, 0, z * .62 * e - 1.6 * (t / 48) ** 2) @ about(J[n], E_(0, (1 if x > 0 else -1) * 430 * e, 0) @ scl(*[max(.002, min(1, t / 5) * out)] * 3))
        return D
    clip(rig, 'Strike_Pop', 49, lambda f: move(rig, pop(f)), 1); rest(rig); return root

# ------------------------------------------------------------------ on the car: a bowling ball with bat wings perches on his coffin lid. No higher than the parasol was, so the player sees the road
GROW, LIFT = 1.24, .40      # as in last-weapons/source/sunscreen.py: size of the part, and how much higher he stands on the giant bottle
def count_ball():
    # sits at the origin of the vampire's part, and his parasol goes. Drawn with radius R0 around C, then made K times as big and moved to AT
    R0 = .335; C = V((0, .07, 1.255)); K = .60; AT = V((0, .30, .990)); put = Matrix.Translation(AT) @ Matrix.Scale(K, 4) @ Matrix.Translation(-C); G = Matrix.Scale(GROW, 4); root = empty('CountBall'); T_ = {'root': ((0, 0, 0), None), 'ball': (C - Z * R0, 'root'), 'lid_L': (C + P(27, 25) * R0, 'ball'), 'lid_R': (C + P(-27, 25) * R0, 'ball'), 'mouth': (C + P(0, -20) * R0, 'ball'), 'wing_L': (C + V((.30, .10, -.02)), 'ball'), 'wing_R': (C + V((-.30, .10, -.02)), 'ball')}
    J = {k: put @ V(v[0]) * GROW if k != 'root' else V((0, 0, 0)) for k, v in T_.items()}; rig = armature('CountBall_Rig', {k: (J[k], J[k] + Z * .2, p) for k, (h, p) in T_.items()}, root); b = B(); b.on(G); b.bone = 'root'
    b.lathe([(.095, -.045), (.150, -.030), (.165, .0), (.150, .018), (.120, .010)], 'gold', 18, T(AT - Z * R0 * K * .82)); b.on(put)       # a gold ring on the lid holds the ball
    b.bone = 'ball'; marble(b, C, R0, 26, 15)
    for s in (1, -1):
        d = P(s * 27, 25); hole(b, C, R0, d, .098); b.bone = 'ball'; eyeball(b, C + d * (R0 - .020), .090, d + V((0, -.2, -.25)), 'eyevamp', 18); b.bone = 'lid_L' if s > 0 else 'lid_R'; b.lid(C + d * (R0 - .020), .092, d, Z, 'lid', .42, roll=-s * 14, flat=1.0); b.bone = 'ball'
    M = hole(b, C, R0, P(0, -20), .105, 'mouth', .92); b.bone = 'mouth'
    with b.on(M):       # two bowling pins make fine fangs
        b.ball((0, -.055, .004), (.060, .036, .018), 'tongue', 10, 5)
        for s in (-1, 1): pin(b, T((s * .052, .092, .024), (90, 0, 0)), 9, False, .17)
    for s, n in ((1, 'wing_L'), (-1, 'wing_R')):
        b.bone = n; p = V(T_[n][0]); m = lambda q: p + V((s * q[0], q[2] if len(q) > 2 else .02, q[1])); TIPS = [(.50, .10), (.42, -.10), (.27, -.17), (.11, -.15)]; W_ = V((.20, .20)); pts = [(0, .03), (.20, .20)] + [TIPS[0], (.42, .005), TIPS[1], (.32, -.07), TIPS[2], (.17, -.09), TIPS[3], (0, -.08)]
        b.prism([(s * x, z) for x, z in pts], .016, 'membrane', 'bat', .003, FRONT(p + V((0, .02, 0))))
        for q in TIPS: b.tube([m((.20, .20)), m(((.20 + q[0]) / 2 + .012, (.20 + q[1]) / 2 + .02)), m(q)], [.017, .013, .005], 'bat', 6, sm=2, ends=True)
        b.tube([m((-.05, -.02)), m((.08, .11)), m((.20, .20))], [.028, .024, .020], 'bat', 7, sm=2, ends=True); b.tube([m((.20, .20)), m((.205, .255))], [.014, .003], 'white', 6)
    b.make('CountBall_Mesh', rig=rig, sharp=55)
    def pose_(sway=(0, 0, 0), lid=0, jaw=1, flap=0, spin=0, up=0):
        D = {'root': I4}; H = TR(0, 0, up) @ about(J['ball'], E_(*sway)) @ about(AT * GROW, E_(0, 0, spin)); D['ball'] = H
        for s, n in ((1, 'L'), (-1, 'R')): D['lid_' + n] = H @ about((AT + P(s * 27, 25) * (R0 - .02) * K) * GROW, rot('X', lid)); D['wing_' + n] = H @ about(J['wing_' + n], E_(0, -s * flap, s * flap * .35))
        D['mouth'] = H @ about(J['mouth'], scl(1, 1, jaw)); return D
    def idle(f):        # as long as Count_Idle. Swings a little and blinks twice
        t = f - 1; a = tau * t / 96; blink = max(0, 1 - abs(t - 30) / 3) + max(0, 1 - abs(t - 72) / 3); return pose_((2 * sin(a), 3 * sin(2 * a), 5 * sin(a + 1)), 75 * min(1, blink), 1 + .05 * sin(3 * a), 12 * sin(4 * a))
    def pump(f):        # as long as Count_Pump, with three flaps to his three pushes
        t = f - 1; a = tau * t / 8; return pose_((4 * sin(a), 3 * sin(tau * t / 24), 0), -8, 1 + .12 * max(0, sin(a)), 26 * sin(a), 0, .012 * sin(a + 1))
    def strike(f):      # whenever somebody bowls the others over: up, once round, and a big laugh
        t = f - 1; j = max(0, sin(tau * t / 7)) * (12 < t < 28); return pose_((keys(t, [(0, 0), (4, 6), (9, -8), (15, 0)]), 0, 0), keys(t, [(0, 0), (6, -22), (22, 26), (32, 0)]), 1 + .30 * j + .15 * (6 < t < 28), keys(t, [(0, 0), (4, -30), (8, 38), (14, -10), (32, 0)]) + 20 * j, 360 * smoothstep(3, 14, t), .05 * max(0, sin(pi * (t - 2) / 14)) * (2 < t < 16) + .02 * j)
    clip(rig, 'CountBall_Idle', 97, lambda f: move(rig, idle(f)), 1); clip(rig, 'CountBall_Pump', 25, lambda f: move(rig, pump(f)), 1); clip(rig, 'CountBall_Strike', 33, lambda f: move(rig, strike(f)), 1); rest(rig); return root
def build_strike():
    collection('Strike!'); r = [lane(), lane_end(), strike_ball(), one_pin(), strike_sign(), count_ball()]
    for o, p in zip(r, ((0, 0, 0), (0, -3, 0), (6, 0, .42), (7.5, 0, 0), (14, 0, 1), (9, 0, 0))): o.location = p
