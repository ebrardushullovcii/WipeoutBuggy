"""The Beachcomber on the crowd's own body: 21 bones, one picture per map. d is the distance, 0 near to 3 far. Run through base.py."""
from mathutils.bvhtree import BVHTree
RECT = {'face': (0, 0, 1024, 512), 'torso': (0, 512, 512, 256), 'bottom': (512, 512, 512, 256), 'arm': (0, 768, 256, 256), 'skin': (256, 768, 256, 256), 'eye': (768, 768, 256, 256)}; RECT.update({k: v for k, v in KEYS.items() if k not in RECT})
SWAP = {'face': 'face', 'torso': 'torso', 'bottom': 'bottom', 'arm': 'arm', 'skin': 'skin', 'eye': 'eye', 'blush': 'nose', 'brow': 'nostril', 'lash': 'lash', 'white': 'white', 'sole': 'sole', 'trim': 'sole', 'trim2': 'belt'}      # the crowd's paint -> ours. Everything else is left out: hair, board, wristbands
SIDES = ((-1, 'R'), (1, 'L'))
def bone(n): return ARM.data.bones[n]
def crowd_faces(d):
    """The faces of a surfer without his things: (points, weights, key, picture coordinates), one list per loose piece."""
    ob = bpy.data.objects['surfer-finn_LOD%d' % d]; me = ob.data; uv = me.uv_layers.active.data; TX, TY = TILE['finn']; name = {g.index: g.name for g in ob.vertex_groups}; up = list(range(len(me.vertices)))
    def top(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for e in me.edges: up[top(e.vertices[0])] = top(e.vertices[1])
    W = [{name[g.group]: g.weight for g in v.groups if g.weight > .001} for v in me.vertices]; out = {}
    for f in me.polygons:
        L = [(uv[i].uv.x * 4096 - TX, (1 - uv[i].uv.y) * 4096 - TY) for i in f.loop_indices]; cx, cy = (sum(q[i] for q in L) / len(L) for i in (0, 1)); key = next((k for k, (x, y, w, h) in RECT.items() if x <= cx < x + w and y <= cy < y + h), '')
        x, y, w, h = RECT.get(key, (0, 0, 1, 1)); out.setdefault(top(f.vertices[0]), []).append((list(f.vertices), key, [((a - x) / w, (c - y) / h) for a, c in L]))
    return [v.co.copy() for v in me.vertices], W, list(out.values())
def hand_map():
    """His right hand is the left fist in a mirror, so it can hold things. The crowd's right hand only waves."""
    def frame_(s): h = bone('hand.' + s); a = (h.tail_local - h.head_local).normalized(); f = bone('forearm.' + s); u = f.head_local - f.tail_local; u = (u - a * u.dot(a)).normalized(); return h.head_local.copy(), a, u, a.cross(u)
    p, a, u, n = frame_('L'); q, a2, u2, n2 = frame_('R'); to = lambda v: a2 * a.dot(v) + u2 * u.dot(v) - n2 * n.dot(v); return (lambda v: q + to(V(v) - p)), to
def person(b, d, legs='leg', arms='arm', feet=True, hidden=None, torso=None):
    P, W, parts = crowd_faces(d); at, _ = hand_map()
    for part in parts:
        bones = {}
        for f, k, _u in part:
            for i in f:
                for n, w in W[i].items(): bones[n] = bones.get(n, 0) + w
        main = max(bones, key=bones.get); keys = {k for _f, k, _u in part}; mirror = main == 'hand.L'
        if main == 'hand.R' or main == 'board' or (main.startswith('foot') and (keys <= {'skin'} or keys <= {'strap'}) and d < 2 and not feet): continue
        lo = min(P[i].z for f, _k, _u in part for i in f); hi = max(P[i].z for f, _k, _u in part for i in f)
        if main == 'head' and d < 2 and keys <= {'brow'} and hi > 1.55: continue      # Finn's brows
        if main == 'head' and lo > 1.35 and hi < 1.56 and min(abs(P[i].x) for f, _k, _u in part for i in f) > .19: continue      # ears, under the headphones
        if main == 'head' and d > 1 and keys <= {'brow'}: SW = 'brow'
        else: SW = None
        for flip in ((False, True) if mirror else (False,)):
            ids = {}
            for f, k, uv in part:
                r = SW or SWAP.get(k)
                if k == 'torso' and torso: r = torso
                if k == 'skin' and main.startswith(('thigh', 'calf')): r = legs
                if k == 'skin' and main.startswith('foot'): r = 'sock'
                if k == 'skin' and main.startswith(('hand', 'forearm', 'upperarm')): r = 'skin' if main.startswith('hand') else arms
                if k == 'trim' and main.startswith('forearm'): r = arms if d > 1 else None
                if r is None or (hidden and hidden(k, main, [P[i] for i in f])): continue
                for i in f:
                    if i not in ids: ids[i] = b.vt(at(P[i]) if flip else P[i], {n.replace('hand.L', 'hand.R').replace('forearm.L', 'forearm.R'): w for n, w in W[i].items()} if flip else W[i])
                X, Y_, w, h = REG[r]; q = [((X + 2 + max(.012, min(.988, u)) * (w - 4)) / 2048, 1 - (Y_ + 2 + max(.012, min(.988, v)) * (h - 4)) / 2048) for u, v in uv]; f = [ids[i] for i in f]
                if flip: f.reverse(); q.reverse()
                b.fc(f, 'RAW', q)


# ---------------------------------------------------------------- his skin as a surface, to lay clothes on
class Skin:
    def __init__(s):
        P, W, parts = crowd_faces(0); F = [f for part in parts for f, k, _ in part if k in ('torso', 'bottom') and all('thigh' not in n for i in f for n in W[i])]; s.P, s.W = P, W; s.F = F; s.t = BVHTree.FromPolygons([tuple(p) for p in P], F)
    def at(s, turn, z, out=0):
        """turn in degrees, 0 in front, 90 on his left. Point, direction and bones."""
        a = radians(turn); c = V((0, interp([(.6, 0), (1.0, -.02), (1.3, -.06)], z), z)); u = V((sin(a), -cos(a), 0)); hit = s.t.ray_cast(c + u * 1.0, -u); p, n, i, _ = hit
        if p is None: p, n, i, _ = s.t.find_nearest(c + u * .1)
        v = min(s.F[i], key=lambda j: (s.P[j] - p).length); return p + u * out, u, s.W[v]
SKIN = None
def cloak(b, sw, rows, d, out, n, edge=None, inner='lining', r=.012):
    """Cloth around the body, open in front. rows: (height, half the opening in degrees, how far from the skin). uv runs once around."""
    G = []; N = n + 1; v0, f0 = len(b.v), len(b.f)
    for z, gap, o in rows:
        r_ = []
        for i in range(N): t = gap + (360 - 2 * gap) * i / n; p, u, w = SKIN.at(t, z, out + o); r_.append((b.vt(p, w), t / 360))
        G.append(r_)
    m = len(rows) - 1
    for j in range(m):
        for i in range(n): q = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]; b.fc([k[0] for k in q], sw, [(G[j][i][1], j / m), (G[j][i + 1][1], j / m), (G[j + 1][i + 1][1], (j + 1) / m), (G[j + 1][i][1], (j + 1) / m)])
    if d == 0:      # the inside, a finger's width further in, where you can look into the opening
        for f, (_s, u) in [q for i, q in enumerate(zip(b.f[f0:], b.uv[f0:])) if i % n in (0, 1, 2, n - 3, n - 2, n - 1)]: b.f.append(None); b.f[-1] = [b.vt(b.v[i] - (b.v[i] * 1 - V((0, -.02, b.v[i].z))).normalized() * .008, b.w[i]) for i in f][::-1]; b.uv.append([inner, [(.5, .5)] * len(f)]); b.mi.append(b.mi[f0])
    if edge and d < 1:
        E = [G[j][0][0] for j in range(m, -1, -1)] + [q[0] for q in G[0][1:-1]] + [G[j][-1][0] for j in range(m + 1)] + [q[0] for q in G[m][-2:0:-1]]; b.tube([b.v[i].copy() for i in E], r, edge, 4, closed=True, ws=[b.w[i] for i in E])
    return G


# ---------------------------------------------------------------- head
def tufts(b, L, sw, d, k=1):
    for x, y, v, r in L: b.ball(hp(x, y, v), (r * k, r * k, r * k * 1.1), sw, (8, 5, 5)[min(d, 2)], (4, 4, 3)[min(d, 2)])
def old_face(b, d):
    """Bushy brows and a mustache in two halves, with clear skin under the nose."""
    b.bone = 'head'
    if d < 3:
        for s in (-1, 1):
            if d < 2: b.tube([hp(s * x, y, v) for x, y, v in ((.07, -1.0, .70), (.25, -1.07, .775 + .015 * s), (.50, -1.0, .80 + .02 * s), (.74, -.80, .755), (.86, -.66, .70))], [(.020, .016), (.044, .030), (.046, .032), (.034, .024), (.004, .004)], 'brow', (6, 4)[d], up=Z, sm=2 - d)
            b.tube([hp(s * x, y, v) for x, y, v in ((.155, -1.02, .285), (.30, -1.07, .255), (.52, -1.0, .215), (.74, -.86, .235), (.86, -.76, .33))], [(.016, .014), (.040, .034), (.046, .036), (.032, .026), (.005, .005)], 'hair', (6, 5, 3)[d], up=Z, sm=(2, 1, 0)[d])
        if d == 0:      # sun cream, one blob on the nose. Rubbing it in is for beginners
            b.ball((.004, -.372, 1.490), (.043, .032, .026), 'zinc', 12, 6, rot=(-24, 0, 6)); b.ball((-.030, -.368, 1.474), (.014, .018, .022), 'zinc', 7, 5)
        elif d == 1: b.ball((.004, -.372, 1.488), (.044, .032, .028), 'zinc', 7, 4, rot=(-24, 0, 6))
    else: b.box((.34, .05, .055), 'hair', 0, T(hp(0, -1.03, .235)), 1)
def side_hair(b, d, sw='hair'):
    b.bone = 'head'
    if d == 0: tufts(b, [(s * x, y, v, r) for s in (-1, 1) for x, y, v, r in ((.95, .40, .46, .074), (.80, .66, .40, .078), (.45, .84, .42, .080))] + [(0, .90, .48, .082)], sw, 0)
    elif d == 1: tufts(b, [(s * .92, .45, .48, .085) for s in (-1, 1)] + [(s * .40, .84, .46, .092) for s in (-1, 1)], sw, 1)
    elif d == 2: b.ball(hp(0, .45, .50), (.29, .20, .115), sw, 7, 4)
def headphones(b, d, top=2.035, wide=.392, lean=0):
    b.bone = 'head'; y = -.090
    for s in (-1, 1):
        M = aim((s * .300, y, 1.468), (s, .02, .06), Z)
        if d < 2:
            b.lathe([(.075, -.030), (.140, -.030), (.166, .004), (.150, .040), (.110, .046)], 'cushion', (13, 8)[d], M, cap=False)
            b.lathe([(.120, .034), (.162, .042), (.172, .072), (.164, .112), (.132, .134)], 'phone', (13, 8)[d], M); b.disc(M @ V((0, 0, .1355)), (s, .02, .06), .124, 'cup', (13, 8)[d], bulge=.010)
        else: b.lathe([(.150, -.03), (.172, .05), (.120, .135)], 'phone', (7, 5)[d - 2], M)
    arc = [(.372, 1.625)] + [(wide * cos(radians(a)) ** .85 + .004, 1.72 + (top - 1.72) * sin(radians(a))) for a in (8, 36, 64)]; P = [(-x, y + .02 * (z - 1.6), z) for x, z in arc] + [(0, y + .022, top)] + [(x, y + .02 * (z - 1.6), z) for x, z in arc[::-1]]
    b.tube(P, [(.058, .020)] * 9, 'band', (8, 4, 4, 3)[d], up=Y, sm=(2, 1, 0, 0)[d], k=.7 if d == 0 else 1)
    if d < 2:
        for s in (-1, 1): b.box((.062, .130, .085), 'joint', .012 if d == 0 else 0, T((s * .374, y, 1.640), (0, s * 8, 0)), 1)
def fishing_hat(b, d):
    b.bone = 'head'; k = .277; M = T(hp(0, .10, .86), (-11, 0, 3)); prof = [(1.20, -.10), (1.40, -.23), (1.42, -.17), (1.16, .10), (1.07, .30), (1.00, .82), (.90, 1.02), (.66, 1.12), (0, 1.15)]
    if d == 2: prof = [prof[i] for i in (1, 3, 5, 8)]
    if d == 3: prof = [prof[i] for i in (1, 3, 6, 8)]
    n = (22, 12, 8, 6)[d]; wave = lambda j: .055 * sin(3 * tau * j / n + .6)
    with b.on(M):
        v0, f0 = len(b.v), len(b.f); b.loft([((0, 0, z * k), X * r * k, Y * r * k * .96) for r, z in prof], 'hat', n, True, uv=lambda u, v: (u, v))
        if d < 2:      # the brim has been sat on
            for i in range(v0, len(b.v)):
                q = b.M.inverted() @ b.v[i]; r = q.xy.length / k
                if r > 1.10: a = atan2(q.y, q.x); q.z += .030 * (r - 1.1) / .3 * sin(3 * a + .8); b.v[i] = b.M @ q
        if d < 3: b.lathe([(1.115 * k, .13 * k), (1.10 * k, .33 * k)] if d == 2 else [(1.10 * k, .12 * k), (1.135 * k, .15 * k), (1.105 * k, .34 * k), (1.06 * k, .36 * k)], 'hatband', n, cap=False)
        if d == 0:      # his lures. No fish has ever fallen for them
            for t, c, tilt in ((-36, 'lure', 16), (40, 'lure', -14)):
                a = radians(t); p = V((sin(a) * 1.135 * k, -cos(a) * 1.10 * k, .24 * k)); u = V((sin(a), -cos(a), .1))
                with b.on(aim(p, u, Z) @ T(r=(0, 0, tilt))): b.ball((0, 0, .016), (.046, .024, .016), c, 8, 4); b.prism([(.034, 0), (.074, .026), (.064, 0), (.074, -.026)], .010, c, None, 0, T((0, 0, .014))); b.ball((-.026, .006, .030), .0075, 'white', 6, 4); b.ball((-.027, .006, .0365), .004, 'ink', 5, 3); b.tube([(-.046, 0, .014), (-.066, -.010, .012), (-.062, -.032, .012), (-.044, -.030, .012)], .0032, 'steel', 4, sm=1)


# ---------------------------------------------------------------- clothes
def strap_pair(b, d, out=.034):
    """What holds the sack. It is part of the body, so all four sacks hang on it."""
    if d > 2: return
    for s, _n in SIDES:
        L = [(28, .86), (38, .98), (40, 1.09), (44, 1.17)] if s > 0 else [(332, .86), (322, .98), (320, 1.09), (316, 1.17)]; P, W = [], []
        for t, z in L: p, u, w = SKIN.at(t, z, out); P.append(p); W.append(w)
        P += [V((s * .150, -.075, 1.292)), V((s * .150, .055, 1.285)), V((s * .165, .175, 1.200))]; W += [{'chest': 1}] * 3; t0 = (68, 292)[s < 0]; p, u, w = SKIN.at(t0, .845, out); P.insert(0, p); W.insert(0, w)
        if d == 2: P, W = P[1:-1:2], W[1:-1:2]
        else: t0 = (125, 235)[s < 0]; p, u, w = SKIN.at(t0, .90, out); P.insert(0, p); W.insert(0, w)
        b.tube(P, [(.030, .010)] * len(P), 'strap', (4, 4, 3)[d], up=Y, sm=(2, 1, 0)[d], ws=W)
        if d == 0: p, u, w = SKIN.at((39, 321)[s < 0], 1.045, out + .013); b.bone = 'chest'; b.box((.082, .016, .040), 'brass', .006, aim(p, u, Z) @ T(r=(90, 0, 0)), 1)
def pocket(b, turn, z, w, h, d, out=.030, flap=True):
    p, u, bw = SKIN.at(turn, z, out); b.bone = bw; M = aim(p, u, Z)
    with b.on(M):
        b.box((w, h, .034), 'pocket', .010 if d == 0 else 0, None, 1) if d < 2 else 0
        if flap: b.box((w * 1.10, h * .36, .012), 'flap', 0, T((0, h * .37, .020), (-8, 0, 0)), 1); d == 0 and b.ball((0, h * .27, .030), (.011, .011, .007), 'brass', 6, 3)
    return M
def fishing_vest(b, d):
    if d > 2: return
    n = (24, 14, 8)[d]; Z_ = [(.775, 52, .016), (.86, 47, .010), (.95, 41, .008), (1.04, 35, .006), (1.13, 29, .004), (1.20, 25, .002), (1.245, 26, 0)]; Z_ = [Z_[i] for i in ((0, 1, 2, 4, 5, 6), (0, 2, 4, 6), (0, 3, 6))[d]]
    cloak(b, 'coat', Z_, d, .018 if d < 2 else .026, n, 'seam')
    if d < 2:
        for t, z, w, h in ((62, .865, .125, .115), (298, .865, .125, .115), (51, 1.035, .092, .092), (309, 1.035, .092, .092), (104, .875, .115, .110), (256, .875, .115, .110)): pocket(b, t, z, w, h, d)
    if d == 0:      # sunscreen, treasure map and a rolled up plan of the whole beach
        p, u, w = SKIN.at(51, 1.105, .046); b.bone = w
        with b.on(T(p, (6, 10, 0))): b.lathe([(.026, -.05), (.030, -.045), (.030, .040), (.018, .055), (.018, .060)], 'bottle', 12, T(s=(1, .72, 1))); b.lathe([(.017, .058), (.019, .062), (.016, .092), (0, .094)], 'cap', 10); b.disc((0, -.0225, -.002), (0, -1, 0), (.022, .034), 'label', 10)
        p, u, w = SKIN.at(302, .945, .046); b.bone = w
        with b.on(T(p, (4, -16, 0))): b.lathe([(.024, -.06), (.024, .075), (.017, .076), (.017, .05)], 'map', 12, cap=False); b.lathe([(.026, .012), (.026, .026)], 'hatband', 12, cap=False)
def trowel(b, d):
    """On his right hip, for the scooping."""
    if d > 1: return
    p, u, w = SKIN.at(268, .77, .045); b.bone = 'pelvis'
    with b.on(aim(p, (-.10, -.05, -1), -X)):
        b.tube([(0, 0, -.12), (0, 0, -.02)], .017, 'handle', (8, 5)[d], ends=d == 0); b.tube([(0, 0, -.02), (0, .012, .02), (0, 0, .05)], .008, 'steel', 5)
        b.prism([(-.040, .04), (.040, .04), (.043, .10), (.026, .16), (0, .19), (-.026, .16), (-.043, .10)], .010, 'blade', None, 0, frame(X, Z, -Y))
def socks_sandals(b, d):
    for s, n in SIDES:
        K, F = bone('calf.' + n).head_local, bone('calf.' + n).tail_local; b.bone = 'calf.' + n; c = lambda t: K.lerp(F, t)
        if d < 3:
            R_ = [(.40, .070), (.42, .083), (.50, .083), (.53, .073), (.80, .064), (1.02, .066)] if d < 1 else [(.40, .080), (.52, .080), (1.0, .066)] if d == 1 else [(.42, .085), (1.0, .070)]
            b.tube([c(t) for t, r in R_], [r for t, r in R_], ['sock', 'sockband', 'sock', 'sockband' if 0 else 'sock', 'sock'] if d < 1 else 'sock', (10, 6, 5)[d], up=X, cap=True)
            if d == 0: b.tube([c(.60), c(.65)], [.0735, .0715], 'sockband', 12, up=X, cap=False)
        b.bone = 'foot.' + n; yaw = s * 11
        if d < 2:
            with b.on(T((s * .222, -.052, .088), (0, 0, yaw))):
                b.ball((0, 0, 0), (.094, .186, .074), 'sock', (12, 8)[d], (6, 4)[d], k=.86)
                for y, w_, h in ((-.085, .030, .068), (.015, .028, .078)):      # two straps and one around the heel
                    q = sqrt(max(.05, 1 - (y / .186) ** 2)); b.tube([(.104 * q * sin(t), y, -.030 + (h * q + .036) * max(0, cos(t)) ** .8 + .004) for t in (radians(a) for a in range(-90, 91, (30, 60)[d]))], [(w_, .009)] * len(range(-90, 91, (30, 60)[d])), 'sandal', 4, up=Y, cap=False)
                    if d == 0: b.box((.012, .036, .030), 'steel', .003, T((s * .100 * q, y, .010)), 1)
                b.tube([(sin(a) * .100, .070 + cos(a) * .118, .006) for a in (radians(t) for t in range(-80, 81, (32, 53)[d]))], [(.009, .020)] * len(range(-80, 81, (32, 53)[d])), 'sandal', 4, up=Z, cap=False)


# ---------------------------------------------------------------- the detector, which is really a vacuum cleaner
DM = None; TILT = 40; SHAFT = .78      # the disc lies flat on the ground when the shaft leans TILT degrees forward
def detector_frame(): return aim(GRIP, LEAN, Y)
def disc_place(): n = V((0, -sin(radians(TILT)), cos(radians(TILT)))); return V((0, 0, -SHAFT)) - n * .055, n
def detector(b, d, where):
    b.bone = 'board'; c, n = disc_place(); k = (18, 12, 8, 6)[d]
    with b.on(detector_frame()):
        if where == 'desert': b.tube([(0, 0, -SHAFT), (0, -.010, -.40), (0, .006, 0), (0, 0, .30)], [.028, .024, .024, .030], 'shaft', (8, 6, 4, 3)[d], sm=1 if d == 0 else 0, ends=d == 0)
        else: b.tube([(0, 0, -SHAFT), (0, 0, -.42), (0, 0, .30)], [.023, .023, .021] if d < 2 else .030, 'shaft', (9, 6, 4, 3)[d])
        if d < 2:
            b.lathe([(.027, -.44), (.034, -.43), (.034, -.37), (.027, -.36)], 'joint', (10, 6)[d]); b.lathe([(.030, -.10), (.034, -.095), (.034, .095), (.030, .10)], 'joint', (10, 6)[d])
            M = T((0, 0, .215)); b.box((.115, .095, .150), 'joint', .018 if d == 0 else 0, M, 1); b.disc((0, -.0485, .215), (0, -1, 0), .038, 'cup', (12, 7)[d]); b.disc((0, .0485, .215), (0, 1, 0), .038, 'cup', (12, 7)[d])
            b.tube([(.036, 0, .28), (.044, 0, .44)], .006, 'steel', 4); b.ball((.046, 0, .452), .016, 'lamp', *((7, 4), (4, 3))[d])
        if d == 0:      # the cable, wound around the shaft
            m = 22; b.tube([(.031 * cos(q), .031 * sin(q), -.36 - .36 * i / m) for i in range(m + 1) for q in (i / m * tau * 4,)], .0085, 'hosedk', 3)
        if d < 2:
            for s in (-1, 1): b.box((.018, .075, .090), 'joint', .006 if d == 0 else 0, T((s * .036, 0, 0)) @ aim(V((0, 0, -SHAFT + .02)), n, Z), 1)
            b.tube([(-.05, 0, -SHAFT + .012), (.05, 0, -SHAFT + .012)], .014, 'steel', 6)
        HEAD_[where](b, d, c, n, k)
def head_coast(b, d, c, n, k):
    with b.on(aim(c, n, Z)):
        if d < 3: b.lathe([(.235, -.040), (.275, -.040), (.300, -.022), (.300, .004), (.282, .018)], 'rim', k, cap=False)
        if d != 2: b.lathe([(.278, .012), (.272, .034), (.250, .046)] if d < 2 else [(.30, -.04), (.25, .04)], 'phone', k, cap=False)
        b.disc((0, 0, .045 if d < 2 else .02), Z, .252 if d < 2 else .27, 'disc', k, bulge=.020); b.disc((0, 0, -.036), -Z, .262, 'magenta', k, bulge=-.030 if d < 2 else 0)
        if d < 2: b.lathe([(.066, .058), (.066, .074), (.054, .080)], 'joint', (14, 8)[d]); lamp_(b, d, 'lamp', 1)
def lamp_(b, d, sw, k): b.ball((0, 0, .076), (.050 * k, .050 * k, .046 * k), sw, (10, 6, 4, 4)[d], (5, 4, 2, 2)[d], z0=.5)
def head_desert(b, d, c, n, k):
    """A gold pan, upside down. What it was made to wash out, it now sucks in."""
    with b.on(aim(c, n, Z)):
        if d < 3: b.lathe([(.246, -.052), (.300, -.052), (.312, -.040), (.300, -.030), (.262, .008), (.246, .034)] if d < 2 else [(.30, -.05), (.25, .03)], 'rim', k, cap=False)
        else: b.lathe([(.30, -.05), (.25, .03)], 'rim', k, cap=False)
        b.disc((0, 0, .033), Z, .248, 'disc', k, bulge=.022); b.disc((0, 0, -.050), -Z, .262, 'magenta', k, bulge=-.030 if d < 2 else 0)
        if d == 0: b.ring((0, 0, -.012), .286, .007, 'brass', k, 4)
        if d < 2: b.lathe([(.066, .046), (.066, .074), (.054, .080)], 'joint', (14, 8)[d]); lamp_(b, d, 'lamp', 1)
def horn_(m):
    """The middle line of the horn: up from the ground, then bent into the shaft."""
    c, n = disc_place(); q = [c - n * .052, c + n * .17, V((0, 0, .21 - SHAFT)), V((0, 0, .36 - SHAFT))]; L = []
    for i in range(m):
        s = i / (m - 1); p = q[0] * (1 - s) ** 3 + q[1] * 3 * s * (1 - s) ** 2 + q[2] * 3 * s * s * (1 - s) + q[3] * s ** 3; g = ((q[1] - q[0]) * (1 - s) ** 2 + (q[2] - q[1]) * 2 * s * (1 - s) + (q[3] - q[2]) * s * s).normalized(); L.append((p, X, g.cross(X).normalized(), interp([(0, .305), (.06, .283), (.18, .200), (.34, .128), (.55, .084), (.8, .056), (1, .042)], s)))
    return L
def horn_lamp():
    p, x, y, r = horn_(12)[3]; w = min((y, -y), key=lambda q: q.z); return aim(p + w * (r - .062), w * .8 + disc_place()[1], X)
def head_dam(b, d, c, n, k):
    """The horn of the drowned town's only gramophone. It used to blow music out."""
    m = (24, 12, 8, 6)[d]; L = horn_((11, 6, 4, 3)[d]); w = lambda i, a, q: 1 + (.060, .050, .030, .012, 0)[min(i, 4)] * cos(6 * atan2(a, -q)) if d == 0 else 1
    b.loft([(p, x * r, y * r) for p, x, y, r in L], 'horn', m, False, ring=lambda i, a, q: (a * w(i, a, q), q * w(i, a, q)), uv=lambda u, v: (u, v)); b.disc(c - n * .047, -n, .276, 'magenta', m if d else 16, bulge=-.045 if d < 2 else 0)
    if d < 2:
        b.ring(L[-1][0], .046, .013, 'joint', (12, 7)[d], 4)
        with b.on(horn_lamp()): b.lathe([(.066, .046), (.066, .074), (.054, .080)], 'joint', (14, 8)[d]); lamp_(b, d, 'lamp', 1)
HEAD_ = {'coast': head_coast, 'desert': head_desert, 'dam': head_dam}
def lamp_on(d, where):
    b = B(); b.bone = 'board'; c, n = disc_place()
    with b.on(detector_frame()):
        with b.on(horn_lamp() if where == 'dam' else aim(c, n, Z)): lamp_(b, d, 'lampon', 1.16 if d < 2 else 1.7)
        if d < 2: b.ball((.046, 0, .452), .020, 'lampon', *((7, 4), (4, 3))[d])
    return b.make('lamp_on_LOD%d' % d, None, rig=ARM, sharp=50)
HOSE = [((.215, .270, 1.120), {'chest': 1}), ((.235, .200, 1.270), {'chest': 1}), ((.300, .080, 1.345), {'chest': .7, 'clavicle.L': .3}), ((.395, .010, 1.270), {'clavicle.L': .5, 'upperarm.L': .5}), ((.445, .030, 1.120), {'upperarm.L': 1}), ((.455, .035, .975), {'upperarm.L': .8, 'forearm.L': .2}), ((.470, -.050, .905), {'upperarm.L': .3, 'forearm.L': .7}), ((.490, -.170, .945), {'forearm.L': 1}), ((.500, -.255, 1.030), {'forearm.L': .35, 'hand.L': .65}), ((.470, -.300, 1.110), {'hand.L': 1})]
def hose(b, d):
    """From the sack over his shoulder and along the arm to the hand. It hangs on the arm and not on the detector, so it stays when somebody takes that away."""
    if d > 2: return
    m = (4, 2, 1)[d]; P = catmull([V(p) for p, w in HOSE], m); r = []; W = []
    for i in range(len(P)):
        a = i / m; j = min(int(a), len(HOSE) - 2); t = a - j; w = {}
        for q, z in ((HOSE[j][1], 1 - t), (HOSE[j + 1][1], t)):
            for n, v in q.items(): w[n] = w.get(n, 0) + v * z
        W.append({n: v for n, v in w.items() if v > .001}); r.append(.043 if i % 2 else .034)
    if d == 2: P, W = P[::3], W[::3]
    b.tube(P, r if d == 0 else .040, ['hose' if i % 2 else 'hosedk' for i in range(len(P))] if d == 0 else 'hose', (6, 4, 3)[d], ws=W)
    if d < 2: b.bone = 'hand.L'; e = (P[-1] - P[-2]).normalized(); b.lathe([(.046, -.02), (.052, -.01), (.052, .035), (.042, .045)], 'joint', (8, 5)[d], aim(P[-1], e)); b.bone = 'chest'; e = (P[0] - P[1]).normalized(); b.lathe([(.046, -.04), (.056, -.03), (.056, .03), (.070, .034)], 'joint', (8, 5)[d], aim(P[0], e))


# ---------------------------------------------------------------- the spoon: thirty years, one find
def spoon_(b, d, k=1):
    """Along +Z, bowl at the top, hollow side to -Y."""
    n = (6, 4)[min(d, 1)]; b.tube([(0, 0, -.13 * k), (0, .004, -.06 * k), (0, .006, .03 * k), (0, 0, .075 * k)], [(.018 * k, .006), (.012 * k, .006), (.009 * k, .006), (.014 * k, .006)], 'spoon', n, up=Y, sm=(2, 0)[min(d, 1)], ends=False)
    b.ball((0, .004, .125 * k), (.045 * k, .020 * k, .062 * k), 'spoon', (10, 6)[min(d, 1)], (6, 4)[min(d, 1)]); b.disc((0, -.0165 * k, .125 * k), (0, -1, 0), (.032 * k, .046 * k), 'steel', (10, 6)[min(d, 1)], bulge=-.006)
def spoon_neck(d, where):
    b = B(); b.bone = 'chest'; P = [(-.115, -.03, 1.292), (-.112, -.130, 1.245), (-.060, -.205, 1.165), (0, -.232, 1.118), (.060, -.205, 1.165), (.112, -.130, 1.245), (.115, -.03, 1.292), (0, .055, 1.285)]; o = V((0, 0, 0))
    if where == 'desert': o = V((0, -.186, -.020)); P = [(-.125, -.03, 1.292), (-.215, -.225, 1.225), (-.150, -.388, 1.165), (0, -.422, 1.105), (.150, -.388, 1.165), (.215, -.225, 1.225), (.125, -.03, 1.292), (0, .055, 1.285)]      # over the beard
    b.tube(P, .009, 'cord', (4, 3)[min(d, 1)], sm=(2, 1)[min(d, 1)], closed=True)
    with b.on(T(V((0, -.236, 1.005)) + o, (187, 0, 0), .92)): spoon_(b, d); d == 0 and b.ring((0, 0, -.135), .016, .005, 'brass', 8, 4)
    return b.make('spoon_neck_LOD%d' % d, None, rig=ARM, sharp=50)
def spoon_hand(d):
    b = B(); b.bone = 'hand.R'; at, to = hand_map(); g, u = at(GRIP), to(LEAN).normalized(); f = to(V((-.4, -1, 0)))
    with b.on(aim(g + u * .16, u, -f)): spoon_(b, d, 1.45)
    return b.make('spoon_hand_LOD%d' % d, None, rig=ARM, sharp=50)


# ---------------------------------------------------------------- the sack
SACK = {1: dict(w=.27, h=.34, d=.085, z=1.02, neck=.105, frill=.165), 2: dict(w=.43, h=.42, d=.33, z=1.10, neck=.135, frill=.23), 3: dict(w=.70, h=.66, d=.54, z=1.17, neck=.19, frill=.33), 4: dict(w=1.00, h=.88, d=.74, z=1.27, neck=.27, frill=.46)}
FRONT_Y = .135
def star_(b, M, r, th, d, sw=('violet', 'magenta', 'lilac')):
    """An XP star, like XP_Small of ../../weapons-and-items."""
    P = [V((p[0], p[1], 0)) for p in star(r, .56)]
    with b.on(M):
        v0, f0 = len(b.v), len(b.f); rim = [b.vt(p) for p in P]
        for s in (-1, 1):
            C = b.vt((0, 0, s * th))
            if d == 0:
                A = [b.vt(p * .52 + Z * s * th * .84) for p in P]
                for i in range(10): j = (i + 1) % 10; b.fc([rim[i], rim[j], A[j], A[i]][::s], sw[0] if i % 2 else sw[1], [(.2, .3), (.8, .3), (.8, .8), (.2, .8)]); b.fc([A[i], A[j], C][::s], sw[2], [(.2, .4), (.8, .4), (.5, .9)])
            else:
                for i in range(10 if d < 3 else 0): b.fc([rim[i], rim[(i + 1) % 10], C][::s], sw[1] if i % 2 else sw[2], [(.2, .3), (.8, .3), (.5, .8)])
                if d == 3: [b.fc([rim[i], rim[i + 2 if i < 8 else 0], C][::s], sw[1], [(.2, .3), (.8, .3), (.5, .8)]) for i in range(0, 10, 2)]
def sack_shape(b, size, d, where):
    """The cloth. Returns its surface for patches and the middle of the opening."""
    s = SACK[size]; n = (28, 14, 10, 7)[d]; flat = size == 1; yc = FRONT_Y + s['d'] * .90; k = (10, 5, 4, 2)[d]; rows, sw = [], []; r_ = random.Random(size)
    for i in range(k + 1): a = radians(-84 + 146 * i / k); rows.append((V((0, yc, s['z'] + s['h'] * sin(a) * (1 if a < 0 else .94))), X * s['w'] * cos(a) ** .82, Y * s['d'] * cos(a) ** .82)); sw.append('cloth')
    top = s['z'] + s['h'] * .90; back = .10 * s['h']; N, F = s['neck'], s['frill']; q = .55 if flat else 1; m = len(rows)
    rows += [(V((0, yc + back * .5, top + .02)), X * N * 1.15, Y * N * 1.15 * q), (V((0, yc + back, top + .07)), X * N, Y * N * q)]
    rows += [(V((0, yc + back * 1.3, top + .07 + F * .28)), X * F * .86, Y * F * .86 * q), (V((0, yc + back * 1.5, top + .07 + F * .42)), X * F, Y * F * q)] if d < 3 else [(V((0, yc + back * 1.4, top + .07 + F * .4)), X * F, Y * F * q)]
    T_ = len(rows); mouth = V((0, yc + back * 1.3, top + .07 + F * .20)); rows += [(V((0, yc + back * 1.3, top + .07 + F * .20)), X * F * .70, Y * F * .70 * q)]; pl = 11 if d < 2 else 0
    def ring(i, a, c):
        if i == T_: return a, c
        t = atan2(a, -c); f = max(0, i - m + 2.5) / 3.5 if i >= m - 2 else 0; g = 1 + (.075 if i > m else .035) * min(1, f) * sin(pl * t) + (.020 * sin(3 * t + i * .9 + size) + .016 * sin(5 * t - i * 1.3)) * (1 if i < m else .3); return a * g, c * g
    v0, f0 = len(b.v), len(b.f); V_ = [0]; [V_.append(V_[-1] + ((rows[i][0] - rows[i - 1][0]).length + abs(rows[i][1].x - rows[i - 1][1].x)) if i < T_ else V_[-1]) for i in range(1, T_ + 1)]
    b.loft(rows, lambda i, j: 'cloth' if i < T_ - 1 else 'inside', n, True, ring=ring, uv=lambda u, v: (u, V_[min(T_, round(v * T_))] / V_[T_ - 1]))
    lo = FRONT_Y; soft = s['d'] * .5
    for i in range(v0, len(b.v)):      # flat where it leans on his back
        p = b.v[i]
        if p.y < lo + soft and p.z < top: t = (p.y - lo) / soft; b.v[i] = V((p.x, lo + soft * (t * t * .25 + .5 * t + .25 if t > -1 else 0), p.z))
    if d == 0 and size > 1:      # stuffed with things that have points
        for i in range(v0, len(b.v)):
            p = b.v[i]
            if p.z < top and p.y > lo + .1: a = atan2(p.x, p.y - yc); b.v[i] = p + (p - V((0, yc, s['z']))).normalized() * s['w'] * .022 * (sin(4.1 * a + p.z * 9) + sin(6.7 * a - p.z * 7))
    surf = BVHTree.FromPolygons([tuple(p) for p in b.v[v0:]], [[j - v0 for j in f] for f in b.f[f0:]]); return surf, V((0, yc, s['z'])), mouth
def patch_(b, surf, mid, turn, up_, w, h, art, d, roll=0, lift=.022):
    """A piece of cloth sewn onto the sack. turn 0 is straight behind him."""
    a, e = radians(turn), radians(up_); u = V((sin(a) * cos(e), cos(a) * cos(e), sin(e))); x = Z.cross(u).normalized(); y = u.cross(x); R_ = Matrix.Rotation(radians(roll), 3, u); x, y = R_ @ x, R_ @ y; nx, ny = ((7, 5) if w > .35 else (3, 3), (4, 3) if w > .35 else (2, 2), (2, 2), (1, 1))[d]; v0, f0 = len(b.v), len(b.f); G = []; hit = surf.ray_cast(mid + u * 3, -u)[0] or mid + u * .4
    for j in range(ny + 1):
        r = []
        for i in range(nx + 1): p = hit + x * w * (i / nx - .5) + y * h * (j / ny - .5) + u * .5; q = surf.ray_cast(p, -u); r.append(b.vt((q[0] if q[0] and (q[0] - hit).length < max(w, h) else p - u * .5) + u * lift))
        G.append(r)
    for j in range(ny):
        for i in range(nx): b.fc([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], art, [(i / nx, j / ny), ((i + 1) / nx, j / ny), ((i + 1) / nx, (j + 1) / ny), (i / nx, (j + 1) / ny)])
    b.close(v0, f0, u)
PILE = {1: [], 2: [(-.06, .02, .05, .115), (.08, -.02, .07, .12), (0, .05, .13, .11)], 3: [(-.17, .02, .04, .15), (.16, .05, .05, .15), (0, -.10, .08, .15), (.02, .12, .12, .14), (-.09, .0, .20, .15), (.11, -.02, .20, .14), (.0, .03, .31, .15)],
        4: [(-.30, .05, .05, .19), (.30, .02, .06, .19), (-.10, -.20, .06, .18), (.15, -.18, .10, .18), (.02, .22, .08, .19), (-.20, .16, .18, .18), (.22, .14, .19, .18), (-.17, -.06, .28, .19), (.12, -.04, .30, .19), (-.05, -.02, .52, .19)]}
def sack(size, d, where):
    b = B(); b.bone = 'chest'; s = SACK[size]; surf, mid, mouth = sack_shape(b, size, d, where); F = s['frill']; q = .55 if size == 1 else 1
    b.disc(mouth + V((0, 0, .004)), Z, (F * .70, F * .70 * q), 'glow' if size > 1 else 'inside', (18, 10, 7, 5)[d], bulge=.05 * (size > 1))
    if d < 3:
        neck = V((0, mid.y + .10 * s['h'], s['z'] + s['h'] * .90 + .07)); M = Matrix.Translation(neck); b.ring((0, 0, 0), (s['neck'] * 1.06, s['neck'] * 1.06 * q), .016 + .006 * size if d < 2 else .03, 'rope', (18, 10, 7)[d], (5, 4, 3)[d], M=M)
        if d == 0:
            b.ring((0, 0, -.034 - .008 * size), (s['neck'] * 1.10, s['neck'] * 1.10 * q), .015 + .005 * size, 'rope', 18, 5, M=M); e = V((0, s['neck'] * 1.10 * q, 0)); k = .7 + .22 * size
            for g in (-1, 1): b.tube([neck + e, neck + e + V((g * .07, .05, .03)) * k, neck + e + V((g * .13, .05, -.02)) * k, neck + e + V((g * .08, .045, -.06)) * k, neck + e], .012 * k, 'rope', 4, sm=2); b.tube([neck + e, neck + e + V((g * .05, .055, -.08)) * k, neck + e + V((g * .07, .06, -.17)) * k], .012 * k, 'rope', 4, sm=1)
    rr = random.Random(size * 7); L = PILE[size]; L = L[1 + (where == 'dam'):] if size > 2 else L; L = L if d < 1 else L[-5:] if d < 2 else L[-3:]; g = 1 if d < 2 else 1.35 if d == 2 else 1.7
    for i, (x, y, z, r) in enumerate(L): star_(b, T(mouth + V((x, y, z + .02)), (90 + rr.uniform(-28, 28), rr.uniform(-30, 30), rr.uniform(-55, 55))), r * g, r * g * .40, d)
    if where == 'dam' and size > 1 and d < 3:
        sheet_ears(b, neck, size, d)
        for kind, x, y, lean, L in CUTLERY[:(size + 1, 2, 1)[d]]:
            with b.on(T(mouth + V((x, y, -.10)) * (.35 + .20 * size), (lean * -.25, lean, 0), L * (.42 + .22 * size))): cutlery(b, kind, d)
    if size == 1: patch_(b, surf, mid, 0, -8, .30, .20, 'mine', d, -5)
    else:
        w = s['w']; patch_(b, surf, mid, 0, 4, w * .98, w * .655, 'mine', d, -5, .016 + .004 * size if d < 2 else .05)
        if d < 2 and size > 1:
            patch_(b, surf, mid, 72, -14, w * .34, w * .34, 'patch1', d, 14); patch_(b, surf, mid, -78, 16, w * .36, w * .36, 'patch2', d, -11)
            if size > 2: patch_(b, surf, mid, -58, -30, w * .28, w * .28, 'patch3', d, 20); patch_(b, surf, mid, 100, 26, w * .26, w * .26, 'patch2', d, 9)
    if size == 4 and d < 3:      # one is already on its way out
        for turn, e, r in ((118, 6, .20), (-112, -20, .17), (52, 34, .17))[:2 if where == 'dam' or d == 1 else 3 if d == 0 else 1]:
            a, c = radians(turn), radians(e); u = V((sin(a) * cos(c), cos(a) * cos(c), sin(c))); h = surf.ray_cast(mid + u * 3, -u)[0]; star_(b, aim(h + u * r * .10, u.cross(Z).normalized(), u), r, r * .36, d)
    return b.make('sack_%d_LOD%d' % (size, d), None, rig=ARM, sharp=55)


CUTLERY = [('fork', -.13, -.05, -14, .62), ('knife', .15, .02, 16, .60), ('fork', .02, .16, 4, .68), ('knife', -.20, .12, -26, .56), ('fork', .24, .14, 27, .58)]      # and still only one spoon
def cutlery(b, kind, d):
    """Along +Z, 1 m long, the end that people eat with on top."""
    if d > 0:
        b.box((.05, .02, .55), 'steel', 0, T((0, 0, .28)), 1); b.box((.16 if kind == 'fork' else .11, .025, .42), 'blade', 0, T((0, 0, .76)), 1); return
    b.tube([(0, 0, 0), (0, 0, .30), (0, 0, .58)], [(.040, .018), (.026, .014), (.020, .014)], 'steel', 6, up=Y)
    if kind == 'fork':
        b.prism([(-.02, .55), (.02, .55), (.085, .66), (.085, .74), (-.085, .74), (-.085, .66)], .026, 'blade', None, 0, frame(X, Z, -Y)); [b.box((.030, .024, .28), 'blade', 0, T((x, 0, .86)), 1) for x in (-.070, 0, .070)]
    else: b.prism([(-.02, .55), (.055, .58), (.070, .80), (.045, .96), (-.02, 1.0)], .022, 'blade', None, 0, frame(X, Z, -Y))
def sheet_ears(b, neck, size, d):
    """The corners of the bed sheet, sticking out of the knot like the ears of a rabbit."""
    k = .55 + .32 * size
    for s in (-1, 1):
        P = [neck + V(q) * k for q in ((0, .02, 0), (s * .15, .05, .06), (s * .33, .07, .02), (s * .46, .08, -.10))]; b.tube(P, [(.03 * k, .025 * k), (.095 * k, .035 * k), (.105 * k, .028 * k), (.012 * k, .010 * k)], 'cloth', (7, 5, 3)[d], up=Y, sm=(2, 0, 0)[d], uv=lambda u, v: (u * .16, .9 - v * .3))
def sack_burst(d, where):
    """What is left of it: one flat side, the knot, and a crown of torn cloth. The game shows it from the frame where the sack bursts."""
    b = B(); b.bone = 'chest'; r_ = random.Random(3); mid = V((0, FRONT_Y + .05, 1.04)); n = (7, 7, 5, 4)[d]
    b.ball(mid, (.40, .055, .36), 'cloth', (16, 10, 7, 5)[d], (6, 4, 3, 2)[d], uv=lambda u, v: (u, .2 + .6 * v))
    for i in range(n):
        a = tau * (i + .5) / n + r_.uniform(-.12, .12); u = V((sin(a), 0, cos(a))); L = r_.uniform(.40, .62) * (.62 if u.z < -.3 else .95); p = mid + V((u.x * .33, .02, u.z * .29)); w = r_.uniform(.17, .22)
        P = [p, p + u * L * .40 + Y * .10, p + u * L * .72 + Y * .26 + Z * -.05, p + u * L * .86 + Y * .44 + Z * -.17]; v0 = len(b.v); f0 = len(b.f)
        b.tube(P, [(w, .010), (w * 1.05, .010), (w * .72, .009), (w * .06, .006)], 'cloth', 4, up=u.cross(Y), sm=(2, 1, 0, 0)[d], uv=lambda q, v, i=i: ((i + .1 + .8 * abs(2 * q - 1)) / n, .75 - .5 * v))
    if d < 3:
        k = V((.24, FRONT_Y + .16, 1.50)); b.ring(k, .085, .026, 'rope', (12, 7, 5)[d], (5, 4, 3)[d], M=None); b.loft([(k + V((0, 0, z)), X * q, Y * q) for z, q in ((-.10, .10), (0, .072), (.09, .13), (.15, .19))], 'cloth', (14, 8, 6)[d], False, uv=lambda u, v: (u * .5, .6 + .4 * v))
    with b.on(Matrix.Translation(mid + V((-.03, .068, .01))) @ T(r=(-6, 0, 0)) @ T(r=(0, 21, 0))):
        G = [((-.21, -.14), (.21, -.14), (.21, .14), (-.21, .14))][0]; v0, f0 = len(b.v), len(b.f); q = [b.vt((x, 0, z)) for x, z in G]; b.fc(q, 'mine', [(1, 0), (0, 0), (0, 1), (1, 1)]); b.close(v0, f0, Y)
    return b.make('sack_burst_LOD%d' % d, None, rig=ARM, sharp=55)


# ---------------------------------------------------------------- desert: he heard there was gold
def boots(b, d, wide=.088, top=.36, cuff=True, toe=.0):
    for s, n in SIDES:
        K, F = bone('calf.' + n).head_local, bone('calf.' + n).tail_local; c = lambda t: K.lerp(F, t); b.bone = 'calf.' + n
        R_ = [(top + .015, wide - .016), (top, wide), (top + .10, wide - .002), (top + .115, wide - .012), (.80, wide - .018), (1.04, wide - .012)] if d == 0 else [(top, wide), (1.04, wide - .014)]
        b.tube([c(t) for t, r in R_], [r for t, r in R_], (['sockband', 'sockband', 'sockband', 'sock', 'sock'] if cuff else 'sock') if d == 0 else 'sock', (12, 7, 5, 4)[d], up=X)
        b.bone = 'foot.' + n
        if d < 3:
            with b.on(T((s * .222, -.058, .088), (0, 0, s * 11))): b.ball((0, 0, 0), (.104, .196, .084), 'sock', (11, 8, 6)[d], (5, 4, 3)[d], k=.84); d < 2 and b.ball((0, -.118, .012), (.096, .082, .070), 'sandal', (10, 6)[d], (5, 3)[d], k=.9)
def beard(b, d, sw='hair'):
    """Long and gray, from the cheeks down to his belt."""
    if d < 2:
        for s in (-1, 1): b.bone = 'head'; b.tube([hp(s * x, y, v) for x, y, v in ((1.0, -.28, .52), (1.0, -.42, .28), (.84, -.62, .07), (.50, -.80, -.04))], [(.018, .022), (.040, .042), (.056, .050), (.058, .050)], sw, (6, 5)[d], up=Y, sm=(2, 1)[d])
    H, M, C = {'head': 1}, {'head': .5, 'chest': .5}, {'chest': 1}
    P = [(0, -.250, 1.270), (0, -.310, 1.205), (.004, -.318, 1.080), (-.006, -.306, .940), (.012, -.290, .800)]; R_ = [(.120, .055), (.195, .085), (.170, .075), (.115, .056), (.010, .008)]; W = [H, H, M, C, {'chest': .5, 'spine': .5}]
    if d < 3: b.tube(P, R_, sw, (12, 7, 5)[d], up=Y, sm=(2, 1, 0)[d], ws=W)
    else: b.tube([P[0], P[2], P[4]], [R_[0], R_[1], R_[4]], sw, 4, up=Y, ws=[H, C, C])
    if d == 0:
        for x, z, L in ((-.120, 1.13, .22), (.120, 1.11, .24), (-.070, .98, .19), (.066, .95, .18)): b.tube([(x, -.345, z), (x * 1.02, -.385 + abs(x) * .3, z - L * .45), (x * .55, -.325, z - L)], [(.040, .022), (.042, .022), (.004, .004)], sw, 5, up=Y, sm=1, ws=[M, C, C])
def floppy_hat(b, d):
    b.bone = 'head'; k = .277; M = T(hp(0, .10, .86), (-9, 0, -3)); prof = [(1.18, -.02), (1.80, -.10), (1.84, -.04), (1.16, .12), (1.07, .34), (.98, .86), (.84, 1.10), (.46, 1.00), (0, .90)]; side = lambda a: 1 - .27 * abs(sin(a)) ** 6
    if d == 2: prof = [prof[i] for i in (1, 3, 5, 8)]
    if d == 3: prof = [prof[i] for i in (1, 3, 6, 8)]
    n = (24, 14, 8, 6)[d]
    with b.on(M):
        v0 = len(b.v); b.loft([((0, 0, z * k), X * r * k, Y * r * k * .98) for r, z in prof], 'hat', n, True, ring=lambda i, a, c: (a * side(atan2(a, -c)), c * side(atan2(a, -c))) if i in ((1, 2) if d < 2 else (0,)) else (a, c), uv=lambda u, v: (u, v))
        for i in range(v0, len(b.v)):      # the brim is turned up in front, hangs behind and is chewed at the edge
            q = b.M.inverted() @ b.v[i]; a = atan2(q.x, -q.y); r = q.xy.length / k / side(a)
            if r > 1.3: q.z += .105 * max(0, cos(a)) ** 1.5 - .055 * max(0, -cos(a)) + (.014 * sin(5 * a + .7) if d < 2 else 0); b.v[i] = b.M @ q
        if d < 3: b.lathe([(1.15 * k, .12 * k), (1.19 * k, .14 * k), (1.115 * k, .36 * k), (1.05 * k, .38 * k)] if d < 2 else [(1.20 * k, .13 * k), (1.10 * k, .35 * k)], 'hatband', n, cap=False)
        if d < 2:      # a miner's lamp, for searching at night
            with b.on(aim((0, -1.02 * k, .55 * k), (0, -1, .10), Z)):
                b.lathe([(.050, -.03), (.052, .030), (.088, .062), (.094, .070), (.084, .068)], 'brass', (14, 8)[d]); b.disc((0, 0, .064), Z, .082, 'cap2', (14, 8)[d], bulge=.016)
def pan_on_belt(b, d):
    if d > 2: return
    p, u, w = SKIN.at(262, .74, .060); b.bone = 'pelvis'
    with b.on(aim(p, u + V((0, 0, .15)), Z)): b.lathe([(0, .004), (.095, .002), (.145, .046), (.156, .046), (.104, -.010), (0, -.012)] if d < 2 else [(0, -.01), (.15, .04), (0, .01)], 'brass', (16, 9, 6)[d], cap=False); d == 0 and [b.ball((x, y, .014), r, 'lure', 6, 4) for x, y, r in ((.02, -.05, .016), (-.03, -.06, .012), (.05, -.035, .010))]
def braces(b, d):
    """Trouser braces, a neckerchief and a belt."""
    b.bone = 'pelvis'
    if d < 3: b.loft([((0, 0, z), X * r, Y * q) for z, r, q in ((.785, .200, .163), (.840, .200, .163))], 'belt', (16, 10, 7)[d], False); 
    if d < 2: b.box((.075, .020, .062), 'brass', .008 if d == 0 else 0, T((0, -.168, .812)), 1)
    b.bone = 'chest'
    if d < 2:
        b.loft([((0, y, z), X * r, Y * q) for z, y, r, q in ((1.222, -.060, .165, .150), (1.250, -.062, .172, .158), (1.285, -.062, .150, .142), (1.300, -.064, .126, .124))], 'flap', (16, 9)[d], False); b.tube([(-.06, .10, 1.265), (-.09, .165, 1.20), (-.11, .17, 1.10)], [(.03, .02), (.045, .012), (.005, .005)], 'flap', 5, up=X)


# ---------------------------------------------------------------- dam: straight out of somebody's bathroom
def turban(b, d):
    b.bone = 'head'; k = .277; c = hp(0, .10, .92)
    if d > 1: b.ball(c + Z * .03, (1.10 * k, 1.06 * k, .92 * k), 'hat', (8, 6)[d - 2], (5, 3)[d - 2], uv=lambda u, v: (u, v)); return
    b.ball(c, (1.07 * k, 1.03 * k, .98 * k), 'hat', (16, 9)[d], (7, 5)[d], uv=lambda u, v: (u, v), z0=.28)
    for (z, R_, r, tx, ty), (u0, u1) in list(zip(((-.07, 1.03, .072, -10, 7), (.055, .98, .070, 9, -9), (.165, .74, .066, 4, 12)), ((0, .45), (.3, .8), (.5, 1))))[:3 - d]:
        n = (15, 9)[d]; b.on(T(c + Z * z, (tx, ty, 0))); b.tube([(R_ * k * cos(tau * i / n), R_ * k * .97 * sin(tau * i / n), 0) for i in range(n)], [(r * (1 + .12 * sin(3 * tau * i / n)), r * .82) for i in range(n)], 'hat', (5, 4)[d], up=Z, closed=True, uv=lambda u, v, u0=u0, u1=u1: (min(1, v), u0 + (u1 - u0) * abs(2 * u - 1))); b.M = b.stack.pop()
    b.tube([c + V(q) for q in ((.02, -.10, .24), (.05, -.16, .33), (.12, -.13, .40), (.20, -.05, .38))], [(.05, .045), (.075, .06), (.065, .045), (.008, .006)], 'hat', (7, 5)[d], up=X, sm=(2, 1)[d], uv=lambda u, v: (v * .3, .2 + .6 * abs(2 * u - 1)))
def bathrobe(b, d):
    if d > 2: b.loft([((0, 0, .82), X * .21, Y * .18), ((0, .01, .46), X * .27, Y * .24)], 'coat', 6, False, ws=[{'pelvis': 1}, {'pelvis': 1}], uv=lambda u, v: (u, .4 * v)); return
    n = (20, 12, 8)[d]; Z_ = [(.800, 9, .020), (.90, 9, .016), (1.02, 14, .012), (1.13, 21, .008), (1.21, 27, .004), (1.250, 29, .002)]; Z_ = [Z_[i] for i in ((0, 1, 2, 3, 4, 5), (0, 2, 4, 5), (0, 3, 5))[d]]; cloak(b, 'coat', Z_, d, .020, n, None)
    # the skirt swings with the legs
    m = (18, 10, 8)[d]; rows = [(.835, .208, .176, 10), (.70, .236, .212, 13), (.56, .262, .240, 17), (.45, .285, .262, 21)]; rows = rows if d < 1 else rows[::3] if d > 1 else [rows[0], rows[2], rows[3]]; G = []
    def leg(p): t = max(0, min(1, (.82 - p.z) / .34)) * .72; s = smoothstep(-.12, .12, p.x); return {k: v for k, v in {'pelvis': 1 - t, 'thigh.L': t * s, 'thigh.R': t * (1 - s)}.items() if v > .01}
    for side in ((0, 1) if d < 1 else (0,)):
        H = []
        for z, rx, ry, gap in rows: r_ = []; [r_.append((lambda p: b.vt(p, leg(p)))(V((sin(a) * (rx - .010 * side), .012 - cos(a) * (ry - .010 * side), z)))) for a in (radians(gap + (360 - 2 * gap) * i / m) for i in range(m + 1))]; H.append(r_)
        for j in range(len(rows) - 1):
            for i in range(m): q = [H[j][i], H[j + 1][i], H[j + 1][i + 1], H[j][i + 1]]; v = [(i / m, 1 - j / (len(rows) - 1)), (i / m, 1 - (j + 1) / (len(rows) - 1)), ((i + 1) / m, 1 - (j + 1) / (len(rows) - 1)), ((i + 1) / m, 1 - j / (len(rows) - 1))]; b.fc((q if side == 0 else q[::-1]), 'coat' if side == 0 else 'lining', v if side == 0 else [(.5, .5)] * 4)
        G.append(H)
    if d < 2:      # cream edges: hem, shawl collar and cuffs
        H = G[0]; E = [r[0] for r in H] + H[-1][1:-1:2] + [r[-1] for r in H[::-1]]; b.tube([b.v[i].copy() for i in E], .013, 'trim', 4, ws=[b.w[i] for i in E], cap=False)
        for s in (-1, 1): L = [SKIN.at(s * t if s > 0 else 360 - t, z, .036) for t, z in ((6, .84), (12, .95), (18, 1.06), (25, 1.16), (31, 1.235))]; b.tube([p for p, u, w in L] + [V((s * .125, .00, 1.300)), V((s * .07, .080, 1.300)), V((0, .098, 1.300))], [(.022, .016), (.036, .018), (.048, .020), (.054, .022), (.050, .024), (.040, .030), (.040, .030), (.040, .030)], 'trim', (6, 4)[d], up=X, sm=(2, 1)[d], ws=[w for p, u, w in L] + [{'chest': 1}] * 3)
        for s, q in SIDES: E_, F_ = bone('forearm.' + q).head_local, bone('forearm.' + q).tail_local; b.bone = 'forearm.' + q; P = [E_.lerp(F_, t) for t in (.34, .50, .52, .80, .82)]; b.tube(P, [.072, .092, .102, .104, .080], ['coat', 'trim', 'trim', 'trim'], (9, 6)[d], up=X, uv=lambda u, v: (u * .3, v * .4))
    b.bone = 'pelvis'
    if d < 3: b.loft([((0, .004, z), X * r, Y * q) for z, r, q in ((.795, .222, .190), (.815, .230, .198), (.850, .228, .196), (.866, .216, .184))] if d < 2 else [((0, 0, .80), X * .235, Y * .2), ((0, 0, .86), X * .235, Y * .2)], 'belt', (18, 11, 7)[d], False)
    if d < 2:
        b.ball((.02, -.205, .832), (.036, .026, .032), 'belt', 7, 4)
        for s, L in ((-1, .22), (1, .27)): b.tube([(.02, -.215, .825), (.02 + s * .055, -.245, .76), (.02 + s * .075, -.250, .83 - L)], [(.012, .010), (.017, .010), (.024, .010)], 'belt', 4, up=X, sm=1)
    if d == 0:      # there is somebody in his pocket
        M = pocket(b, 302, .925, .125, .095, d, .040, False)
        with b.on(M @ T((0, .072, .004), (0, 0, 0))): b.ball((0, 0, 0), (.036, .034, .032), 'lure', 9, 6); b.ball((0, -.040, .000), (.044, .026, .030), 'lure', 8, 4); b.ball((0, -.004, .036), (.020, .008, .014), 'phone2', 6, 4); [(b.ball((s * .016, .012, .026), .006, 'ink', 5, 3)) for s in (-1, 1)]


# ---------------------------------------------------------------- the whole man
def under_robe(k, main, q):
    """What the bathrobe and the towel hide, so nothing can poke through them."""
    if k == 'torso': return max(p.z for p in q) < 1.27 and min(abs(atan2(p.x, -(p.y + .02))) for p in q) > radians(38)
    if k == 'bottom': return min(p.z for p in q) > .78
    if k == 'trim2': return main == 'pelvis'
    if k == 'trim': return main.startswith('forearm')
    return main == 'head' and k in ('face', 'skin', 'root', 'hair') and min(p.z + .35 * p.y for p in q) > (1.56 if min(abs(p.x) for p in q) > .16 else 1.63)


def comber(where, d):
    global SKIN
    SKIN = SKIN or Skin(); b = B()
    hid = lambda k, main, q: (k in ('white', 'lash') and min(p.y for p in q) > -.315 and d < 2) or (k == 'trim' and main.startswith('foot') and d < 2) or (k == 'face' and min(p.z + .35 * p.y for p in q) > 1.635 and d < 2) or (k == 'skin' and main.startswith(('thigh', 'calf')) and (max(p.z for p in q) < .285 or min(p.z for p in q) > .56) and d < 2) or (where == 'coast' and k == 'torso' and d < 2 and min(p.y for p in q) > -.03 and max(p.z for p in q) < 1.22 and min(p.z for p in q) > .80) or (where == 'desert' and k == 'trim2') or (where == 'dam' and under_robe(k, main, q))
    person(b, d, feet=False, hidden=hid, torso='coat' if d == 3 and where != 'desert' else None)      # far away the vest and the robe are only a colour
    old_face(b, d)
    if where == 'coast': side_hair(b, d); fishing_hat(b, d); headphones(b, d); fishing_vest(b, d); socks_sandals(b, d); trowel(b, d)
    if where == 'desert': beard(b, d); floppy_hat(b, d); headphones(b, d); braces(b, d); boots(b, d); pan_on_belt(b, d)
    if where == 'dam': side_hair(b, d); turban(b, d); headphones(b, d, 2.120, .385); bathrobe(b, d); boots(b, d, .094, .42, True)
    strap_pair(b, d, .060 if where == 'dam' else .034); hose(b, d); detector(b, d, where)
    return b.make('surfer-beachcomber_LOD%d' % d, None, rig=ARM, sharp=62)
