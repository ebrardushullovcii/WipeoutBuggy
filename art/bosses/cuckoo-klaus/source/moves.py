"""Skeleton and clips for Cuckoo Klaus. Frame 1 is the first, 30 a second, everything in place.

A clip is a set of tracks for the parameters in STAND. What a clip doesn't mention stays as it is there, and STAND is frame 1 of Tick."""
from base import *
import klaus
from klaus import HIP, KNEE, ANKLE, CHAIN, BIRD, GLOVE, ARM0, FOLD, DZ, SIDE
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def over(t, k=1.9): t = min(1, max(0, t)) - 1; return t * t * ((k + 1) * t + k) + 1
def hop(t, a, b): return sin(pi * (t - a) / (b - a)) if a < t < b else 0
def ring(t, a, size, fade, speed=1.): return size * math.exp(-(t - a) / fade) * sin((t - a) * speed) if t > a else 0
MODE = {'s': ease, 'l': lambda t: t, 'in': lambda t: t * t * t, 'out': lambda t: 1 - (1 - t) ** 3, 'o': over}
def key(q, f):
    """[(frame, value, how it gets there)]"""
    if f <= q[0][0]: return q[0][1]
    for a, b in zip(q, q[1:]):
        if f <= b[0]:
            t = MODE[b[2] if len(b) > 2 else 's']((f - a[0]) / (b[0] - a[0])); A, B = a[1], b[1]
            return tuple(x + (y - x) * t for x, y in zip(A, B)) if isinstance(A, tuple) else A + (B - A) * t
    return q[-1][1]


def skeleton(name):
    d = D.armatures.new(name); A = D.objects.new(name, d); bpy.context.scene.collection.objects.link(A); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = A; A.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, q, par) in klaus.BONES.items(): b = d.edit_bones.new(n); b.head = V(p); b.tail = V(q); b.roll = 0
    for n, (p, q, par) in klaus.BONES.items():
        if par: d.edit_bones[n].parent = d.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT'); A.select_set(False); d.display_type = 'STICK'; return A


# ------------------------------------------------------------------ one pose
DOWN = ((0, 0, -1),) * 3
STAND = dict(turn=0., root=(0., 0., 0.), case=(0., 0., -.27), tilt=(0., 4., 0.),                   # tilt: forward, to his left, round
             footL=(-1.3, 0., 0., 0.), footR=(1.3, 0., 13., 0.), spread=0.,                          # along y, up, heel up in degrees, turned out
             angry=13., brow=0., worry=0., lid=8., wink=0., look=(0., 8.), roll=None, jaw=0., pend=14.,
             armL=DOWN, armR=DOWN, sway=(0., 0.), door=0., back=0., gates=0., stage=0., spin=0., key=0., puff=0., lidroof=0., rooflift=0., chim=0.,
             reach=.88, path='front', ready=0., glove=1., bird=1., birdat=None, birdturn=0., birdlean=0., nod=0., flap=(0., 0.), snow=0., legs=1., springs=(0., 0., 0.), pop=0.)
PATHS = {'front': [(-1.2, 12.1), (-3.8, 12.2), (-8.6, 11.0), (-13.6, 7.6), (-18.6, 2.75)], 'back': [(1.0, 12.1), (4.2, 12.4), (6.3, 14.6), (5.4, 18.4), (1.6, 20.0), (-1.2, 18.0), (-1.75, 15.95)]}
CURVES = {k: [V((0, y, z)) for y, z in curve(p, 16)] for k, p in PATHS.items()}; LENGTH = {k: sum((b - a).length for a, b in zip(c, c[1:])) for k, c in CURVES.items()}
def along(path, l):
    c = CURVES[path]
    for a, b in zip(c, c[1:]):
        d = (b - a).length
        if l <= d: return a.lerp(b, l / d)
        l -= d
    return c[-1] + (c[-1] - c[-2]).normalized() * l


def about(p, R=None, off=(0, 0, 0), s=1): p = V(p); S = Matrix.Diagonal((*((s,) * 3 if isinstance(s, (int, float)) else s), 1)); return Matrix.Translation(p + V(off)) @ (R.to_4x4() if R is not None else Matrix()) @ S @ Matrix.Translation(-p)
def turn_to(a, b):
    """Shortest turn from direction a to b."""
    return V(a).rotation_difference(V(b)).to_matrix()


def pose(k):
    """Parameters -> {bone: world matrix relative to the rest pose}."""
    g = dict(STAND); g.update(k); H = {n: V(b[0]) for n, b in klaus.BONES.items()}; W = {}; par = {n: b[2] for n, b in klaus.BONES.items()}
    def put(n, R=None, off=(0, 0, 0), s=1): W[n] = W[par[n]] @ about(H[n], R, off, s) if par[n] else about(H[n], R, off, s)
    put('root', R3(0, 0, g['turn']), g['root']); t = g['tilt']; put('case', R3(0, t[1], 0) @ R3(t[0], 0, 0) @ R3(0, 0, t[2]), g['case']); C = W['case']; TINY = .001
    put('roof', R3(-g['lidroof'], 0, 0), (0, 0, g['rooflift']))
    for s, n in SIDE:
        yaw, pitch = g['look']; put('eye' + n, R3(pitch, 0, yaw) if g['roll'] is None else R3(0, g['roll'] * (1 if s > 0 else 1), 0) @ R3(27, 0, 0)); put('lid' + n, R3(g['lid'] + (g['wink'] if s > 0 else 0), 0, 0)); a = g['angry'] - g['worry']; put('brow' + n, R3(0, -s * a, 0), (-s * .05 * (a > 0) * a / 13, 0, g['brow'] - .06 * max(0, a) / 13))
    j = g['jaw']; put('jaw', R3(-7 * j, 0, 0), (0, -.07 * j, -.36 * j)); put('door_small', R3(0, 0, -128 * g['door'])); put('door_back', R3(0, 0, 118 * g['back']))
    put('door_big.L', R3(0, 0, 116 * g['gates'])); put('door_big.R', R3(0, 0, -116 * g['gates'])); put('stage', R3(0, 0, g['spin']), (0, -1.62 * g['stage'], 0)); put('key', R3(0, g['key'], 0)); put('chimney', R3(0, g['chim'], 0), s=1 + .14 * g['puff']); put('pendulum', R3(0, g['pend'], 0) @ R3(0, 0, 0))
    for i in (1, 2, 3): put('spring_%d' % i, R3(0, g['springs'][i - 1], g['springs'][i - 1] * .6), s=1 + .7 * g['pop'])
    put('snow', s=max(TINY, g['snow']))
    # arms: three directions in the space of the ground, so they hang straight down when he leans
    back = W['root'].to_3x3() @ R3(0, 0, t[2])
    for s, n in SIDE:
        ds = g['arm' + n[1]]; p = C @ H['chain_1' + n]; sw = R3(-g['sway'][1], g['sway'][0], 0)
        for b, d, l, m in zip(('chain_1', 'chain_2', 'cone'), ds, (1.2, 1.2, 0), (1, 1.25, 1.5)): sw = R3(-g['sway'][1] * m, g['sway'][0] * m, 0); d = back @ (sw @ V(d).normalized()); W[b + n] = Matrix.Translation(p) @ (turn_to(-Z, back.transposed() @ d).to_4x4() if 0 else (back @ turn_to(-Z, back.transposed() @ d)).to_4x4()) @ Matrix.Translation(-H[b + n]); p = p + d * l
    # legs: the boot is where it should be, thigh and calf follow
    for s, n in SIDE:
        y, up, heel, out = g['foot' + n[1]]; a = ANKLE(s); toe = V((a.x, a.y - 2.16, 0)); hl = V((a.x, a.y + 1.14, 0)); B = W['root'] @ Matrix.Translation(V((s * g['spread'], y, up))) @ about(a, R3(0, 0, s * out)) @ about(toe if heel > 0 else hl, R3(heel, 0, 0)); W['boot' + n] = B
        h, k0 = H['thigh' + n], H['calf' + n]; hw = C @ h; aw = B @ a; la, lb = (k0 - h).length, (a - k0).length; d = aw - hw; L = min(d.length, (la + lb) * .9995); d.normalize(); L = max(L, abs(la - lb) + .05); x = (la * la - lb * lb + L * L) / (2 * L); hgt = max(0, la * la - x * x) ** .5
        fwd = B.to_3x3() @ -Y; q = (fwd - d * fwd.dot(d)).normalized(); kw = hw + d * x + q * hgt
        def seg(p0, p1, w0, w1): r0 = (p1 - p0).normalized(); f0 = (-Y - r0 * (-Y).dot(r0)).normalized(); r1 = (w1 - w0).normalized(); f1 = (fwd - r1 * fwd.dot(r1)).normalized(); return Matrix.Translation(w0) @ (Matrix((r0.cross(f0), f0, r0)).transposed().inverted() if 0 else Matrix((r1.cross(f1), f1, r1)).transposed() @ Matrix((r0.cross(f0), f0, r0))).to_4x4() @ Matrix.Translation(-p0)
        W['thigh' + n] = seg(h, k0, hw, kw); W['calf' + n] = seg(k0, a, kw, aw)
        if g['legs'] < 1: W['thigh' + n] = W['thigh' + n] @ about(h, None, s=max(TINY, g['legs'])); W['calf' + n] = Matrix.Translation(aw - (W['calf' + n] @ a)) @ W['calf' + n] @ about(a, None, s=max(TINY, g['legs']))
    # the folding arm lies along its path, in four pieces
    l = g['reach']; J = [along(g['path'], l * i / 4) for i in range(5)]; J = [p if g['path'] == 'back' else p for p in J]
    for i in range(4):
        d = J[i + 1] - J[i]; q = V((0, -d.y, -d.z)); ang = math.atan2(-d.z, -d.y); b = V((0, ARM0 - FOLD * i, 12.1)); tall = (1 + .5 * max(0, 1 - (l / 18) ** 2) ** .5) / 1.5; W['arm_%d' % (i + 1)] = C @ Matrix.Translation(J[i]) @ Matrix.Rotation(ang, 4, 'X') @ Matrix.Diagonal((1, d.length / FOLD, tall, 1)) @ Matrix.Translation(-b)
    d = (J[4] - J[3]).normalized(); ang = math.atan2(-d.z, -d.y); sg, sb = g['glove'], g['bird']
    if l <= .9 and not g['ready']: W['glove'] = C.copy(); W['cuckoo'] = C.copy()
    else:
        r = 1 if l > .9 else g['ready']; G = Matrix.Translation(J[4] + d * .9 * sg) @ Matrix.Rotation(ang, 4, 'X') @ Matrix.Diagonal((sg, sg, sg, 1)) @ Matrix.Translation(-GLOVE)
        if r < 1: G = Matrix.Translation((J[4] + d * .9 * sg).lerp(GLOVE, 1 - r)) @ Matrix.Diagonal((sg, sg, sg, 1)) @ Matrix.Translation(-GLOVE)
        W['glove'] = C @ G; seat = C @ G @ (GLOVE + V((0, .74, .31))); tip = (ang if abs(ang) < 1.2 else ang * .5) * .55; U = C.to_3x3() @ Matrix.Rotation(tip, 3, 'X'); 
        Bm = Matrix.Translation(seat) @ U.to_4x4() @ Matrix.Diagonal((sb, sb, sb, 1)) @ Matrix.Translation(-(BIRD + V((0, 0, .0)))); W['cuckoo'] = Bm if r >= 1 else Matrix.Translation(seat.lerp(C @ BIRD, 1 - r)) @ C.to_3x3().to_4x4() @ Matrix.Diagonal((sb, sb, sb, 1)) @ Matrix.Translation(-BIRD)
    if g['birdat'] is not None: W['cuckoo'] = W['root'] @ Matrix.Translation(V(g['birdat'])) @ R3(g['birdlean'], 0, g['birdturn']).to_4x4() @ Matrix.Diagonal((sb, sb, sb, 1)) @ Matrix.Translation(-BIRD)
    put('cuckoo_head', R3(g['nod'], 0, 0)); u, w = g['flap']; put('wing.L', R3(0, -u, 0) @ R3(w, 0, 0)); put('wing.R', R3(0, u, 0) @ R3(-w if 0 else w, 0, 0)); return W


# ------------------------------------------------------------------ writing clips
MADE = []; BACK = ('Door_Shut', 'Backfire', 'Boot', 'Midnight', 'Attack', 'Refuse', 'Wrestled')
def clip(A, name, frames, loop, tracks, more=None, after=None):
    """tracks: parameter -> keys. more(f, k) may change the parameters, after(f, W) the finished matrices. A loop gets one more frame, a copy of the first."""
    act = D.actions.new(name); A.animation_data_create(); A.animation_data.action = act; n = frames + (1 if loop else 0); rest = {b.name: b.matrix_local.copy() for b in A.data.bones}; par = {b.name: b.parent.name if b.parent else None for b in A.data.bones}; data = {b: np.zeros((n, 10)) for b in rest}; last = {}
    for i in range(n):
        f = i + 1 if not (loop and i == n - 1) else 1; k = dict(STAND); k.update({p: key(q, f) if isinstance(q, list) else q for p, q in tracks.items()})
        if more: more(f, k)
        W = pose(k)
        if after: after(f, W)
        if f == n and name in BACK: W = pose(dict(STAND))      # hands over to Tick without a jump
        for b in rest:
            L = (W[par[b]].inverted_safe() if par[b] else Matrix()) @ W[b]; M = rest[b].inverted() @ L @ rest[b] if not par[b] else (rest[par[b]].inverted() @ rest[b]).inverted() @ rest[par[b]].inverted() @ L @ rest[b]
            p, q, s = M.decompose()
            if b in last and last[b].dot(q) < 0: q.negate()
            last[b] = q; data[b][i] = (*p, *q, *s)
    for b, v in data.items():
        A.pose.bones[b].rotation_mode = 'QUATERNION'
        for path, c0, c1 in (('location', 0, 3), ('rotation_quaternion', 3, 7), ('scale', 7, 10)):
            for c in range(c0, c1):
                still = np.ptp(v[:, c]) < 1e-6; fr = [1, n] if still else range(1, n + 1); co = np.empty(2 * len(fr), F); co[0::2] = fr; co[1::2] = v[[0, -1], c] if still else v[:, c]
                fc = act.fcurve_ensure_for_datablock(A, 'pose.bones["%s"].%s' % (b, path), index=c - c0, group_name=b); fc.keyframe_points.add(len(fr)); fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', np.full(len(fr), 1, np.int32)); fc.update()
    act.use_fake_user = True; act.use_cyclic = loop; act.use_frame_range = True; act.frame_range = (1, n); A.animation_data.action = None; t = A.animation_data.nla_tracks.new(); t.name = name; s = t.strips.new(name, 1, act); s.name = name; t.mute = True
    MADE.append((name, frames, loop)); print('CLIP', name, n, flush=True)


def use(A, name, f):
    A.animation_data.action = None
    for t in A.animation_data.nla_tracks: t.mute = t.name != name
    A.update_tag(); bpy.context.scene.frame_set(int(f)); bpy.context.view_layer.update()


# ------------------------------------------------------------------ the clips
def share(f):
    """How much of a step he has done, 0 to 1, on frame f of the 30 of one tick. The game moves him by the same curve."""
    return ease((f - 1) / 11)


def tick(f, k):
    f = (f - 1) % 60 + 1; one = f <= 30; v = f if one else f - 30; s = share(v); sg = 1 if one else -1; settle = ring(v, 12, 1, 3.2, .9); swing, stand = ('footR', 'footL') if one else ('footL', 'footR')
    k['tilt'] = (-2.2 * sin(pi * s), sg * (4 * (1 - 2 * s) - 1.5 * settle), 0.); k['case'] = (0., 0., -.27 + .24 * sin(pi * s) - .10 * settle); k[swing] = (1.3 - 2.6 * s, 1.0 * sin(pi * s) ** .8, 13 * (1 - s) - 24 * sin(pi * s) * s, 0.); k[stand] = (-1.3 + 2.6 * s, 0., 13. * s, 0.)
    p = ease((v - 2) / 12); k['pend'] = sg * (14 * (1 - 2 * p) - 3 * ring(v, 13, 1, 4, .8)); k['sway'] = (sg * (-10 * sin(pi * s) + 6 * ring(v, 10, 1, 5, .75)), 14 * sin(pi * s) - 5 * ring(v, 11, 1, 5, .8)); k['jaw'] = .55 * hop(v, 1, 13) ** 2; k['key'] = (0 if one else 180) + 180 * ease((v - 1) / 10); k['puff'] = hop(v, 2, 12); k['chim'] = sg * 3 * ring(v, 10, 1, 4, .9); k['rooflift'] = .06 * hop(v, 9, 14); k['brow'] = .05 * hop(v, 1, 12); k['springs'] = tuple(9 * hop(v, 1, 12) * q + 16 * ring(v, 11, 1, 5, .9) * q for q in (1, -1, .8))


def clips(A):
    MADE.clear(); C = lambda *a, **k: clip(A, *a, **k)
    C('Tick', 60, True, {}, tick)
    B = STAND; L0, R0, T0, C0 = B['footL'], B['footR'], B['tilt'], B['case']; rest = lambda f, k: (f, k)

    # ---- he stands in the snow like a chalet, back to you
    def entrance(f, k):
        if 8 < f < 32: q = 1 if f % 2 else -1; j = 1.6 * hop(f, 8, 32) ** .5; k['tilt'] = (0, q * j, q * j * .5); k['rooflift'] = .12 * abs(sin(f * 1.6)) * (f > 14)
        for a, b in ((44, 52), (52, 60), (60, 68)):
            if a <= f <= b: k['case'] = (0, 0, k['case'][2] + .28 * hop(f, a, b)); k['footL' if a != 52 else 'footR'] = (0., .55 * hop(f, a, b), 0., 0.); k['tilt'] = (0, (4 if a != 52 else -4) * -hop(f, a, b), 0); k['sway'] = (0, 12 * hop(f, a, b))
        k['pend'] += 9 * sin(f * .35) * (1 - ease((f - 90) / 25)) * (f > 40)
        for a, ft in ((101, 'footR'), (109, 'footL')):
            if a - 7 < f < a + 1: k[ft] = (k[ft][0], 1.1 * hop(f, a - 7, a + 1), k[ft][2], 0.)
            k['case'] = (*k['case'][:2], k['case'][2] - .16 * abs(ring(f, a, 1, 3, 1.1))); k['rooflift'] += .1 * hop(f, a, a + 4)
    C('Entrance', 120, False, dict(turn=[(1, 180.), (44, 180.), (51, 120.), (52, 120.), (59, 60.), (60, 60.), (67, 0.)], root=[(1, (0, 0, -4.3)), (24, (0, 0, -4.3)), (34, (0, 0, .35), 'out'), (39, (0, 0, 0), 'in')], case=[(1, (0, 0, 0.)), (39, (0, 0, 0.)), (42, (0, 0, -.35)), (46, (0, 0, -.05)), (110, (0, 0, -.1)), (118, C0)], tilt=[(1, (0, 0, 0)), (72, (0, 0, 0)), (86, (-9, 0, 0)), (96, (-9, 0, 0)), (104, (2, 0, 0)), (112, (0, 0, 0)), (120, T0)],
        footL=[(1, (0., 0., 0., 0.)), (106, (0., 0., 0., 0.)), (116, L0)], footR=[(1, (0., 0., 0., 0.)), (106, (0., 0., 0., 0.)), (116, R0)], pend=[(1, 0.), (106, 0.), (120, B['pend'])], lid=[(1, 62.), (72, 55.), (80, 40.), (88, 66.), (98, 60.), (102, 8.)], look=[(1, (0, 14)), (90, (0, 14)), (104, B['look'])], angry=[(1, 0.), (74, -8.), (90, -14.), (98, -6.), (104, 13., 'o')], brow=[(1, 0.), (74, 0.), (86, .2), (98, .1), (104, 0.)], jaw=[(1, 0.), (73, 0.), (86, 1.55), (95, 1.5), (101, 0., 'in')],
        key=[(1, 0.), (40, 0.), (68, 180.), (120, 360.)], puff=[(1, 0.), (24, 0.), (30, 1.), (38, 0.)]), lambda f, k: (entrance(f, k), arms(f, k, [(1, DOWN), (74, DOWN), (87, 'up'), (95, 'up'), (104, DOWN)])))

    # ---- the cuckoo
    READY = dict(door=1., reach=2.15, ready=1., glove=1.15, bird=1.12, lid=0., angry=16., look=(0, 8), jaw=.25)
    def box(f, k): k['flap'] = (14 * sin(f * 1.1), 20 * sin(f * 1.1)); k['nod'] = 6 * sin(f * 1.1)
    def d(a, b, f0, f1, how='s'): return {p: [(f0, STAND[p] if a is None else a[p]), (f1, STAND[p] if b is None else b[p], how)] for p in READY}
    t = d(None, READY, 5, 16, 'o'); t.update(door=[(1, 0.), (3, .06), (8, 1.12, 'out'), (12, .96), (15, 1.)], ready=[(1, 0.), (6, 0.), (13, 1.)], reach=[(1, .88), (7, .88), (13, 2.35, 'out'), (17, 2.05), (21, 2.15)], rooflift=[(1, 0.), (5, 0.), (8, .12), (12, 0.)])
    C('Door', 21, False, t, lambda f, k: (box(f, k), k.update(flap=tuple(x * ease((21 - f) / 6) * ease((f - 8) / 4) for x in k['flap']), nod=k['nod'] * ease((21 - f) / 6))))
    full = LENGTH['front']; t = dict(READY); t.update(reach=[(1, 2.15), (4, 1.35), (7, full, 'out'), (10, full - .1), (20, 1.9, 's'), (22, 2.3), (25, 2.15)], glove=[(1, 1.15), (4, 1.0), (7, 2.0, 'out'), (10, 1.95), (20, 1.1), (25, 1.15)], bird=[(1, 1.12), (7, 1.35), (10, 1.35), (20, 1.12)], tilt=[(1, T0), (4, (4, 4, 0)), (8, (-6, 4, 0), 'out'), (18, (1.5, 4, 0)), (25, T0)], jaw=[(1, .25), (4, .1), (7, 1.3, 'out'), (13, 1.1), (21, .25)], brow=[(1, 0.), (4, -.05), (7, .12), (18, 0.)], flap=[(1, (0., 0.)), (4, (-30., 25.)), (7, (22., -30.), 'out'), (12, (22., -30.)), (21, (0., 0.))], nod=[(1, 0.), (4, 14.), (7, -16.), (20, 0.)], rooflift=[(1, 0.), (6, 0.), (8, .14, 'out'), (12, 0.)])
    C('Cuckoo', 24, True, t, lambda f, k: k.update(sway=(0, -7 * ring(f, 4, 1, 6, .7) * ease((25 - f) / 6)), pend=B['pend'] + 6 * ring(f, 6, 1, 6, .6) * ease((25 - f) / 6), chim=5 * ring(f, 7, 1, 4, 1.1) * ease((25 - f) / 6)))
    t = d(READY, None, 1, 9); t.update(door=[(1, 1.), (6, 1.), (11, -.02, 'in'), (13, .05), (15, 0.)], ready=[(1, 1.), (7, 0.)], reach=[(1, 2.15), (7, .88)]); C('Door_Shut', 15, False, t, lambda f, k: k.update(rooflift=.08 * hop(f, 10, 14)))

    # ---- it goes wrong: out at the back, round, and down on his own head
    full = LENGTH['back']; t = dict(path='back', reach=[(1, .88), (12, .88), (22, 6., 'out'), (29, full - 3.2, 'l'), (34, full - .55, 'in'), (39, full - .9), (52, .88)], glove=[(1, 1.), (13, 1.), (20, 1.7), (40, 1.8), (51, 1.)], bird=[(1, 1.), (16, 1.), (24, 1.3), (42, 1.3), (51, 1.)], ready=0., door=[(1, 0.), (6, 1.05, 'out'), (9, 1.), (17, 1.), (23, 0., 'in')], back=[(1, 0.), (10, 0.), (13, 1.15, 'out'), (18, 1.), (50, 1.), (55, 0., 'in')],
        look=[(1, B['look']), (6, (0, -16)), (18, (0, -18)), (22, (24, -10)), (26, (-24, -14)), (31, (0, -26)), (34, (0, -26)), (38, (0, 6)), (60, B['look'])], angry=[(1, 13.), (6, 4.), (14, -4.), (24, -16.), (34, -18.), (46, -12.), (60, 13.)], brow=[(1, 0.), (8, .12), (30, .24), (35, -.05, 'in'), (60, 0.)], lid=[(1, 8.), (6, -4.), (32, -8.), (35, 60., 'in'), (41, 58.), (48, 20.), (60, 8.)], jaw=[(1, 0.), (6, .3), (14, .1), (30, .9), (34, .2, 'in'), (37, 1.3, 'out'), (50, .5), (60, 0.)],
        tilt=[(1, T0), (8, (-3, 2, 0)), (31, (-7, 0, 0)), (35, (9, 0, 0), 'in'), (42, (4, -4, 0)), (50, (1, 6, 0)), (60, T0)], case=[(1, C0), (32, C0), (36, (0, 0, -.85), 'in'), (46, (0, 0, -.2)), (60, C0)], rooflift=[(1, 0.), (33, 0.), (35, -.22, 'in'), (40, .12), (45, 0.)])
    def backfire(f, k): k['sway'] = (6 * ring(f, 34, 1, 8, .7), 9 * ring(f, 34, 1, 8, .6)); k['pend'] = B['pend'] + 10 * ring(f, 34, 1, 7, .6) * ease((60 - f) / 10); k['chim'] = 9 * ring(f, 34, 1, 6, 1.); k['springs'] = (30 * ring(f, 34, 1, 6, 1.2),) * 3; k['sway'] = tuple(x * ease((60 - f) / 10) for x in k['sway'])
    C('Backfire', 60, False, t, backfire)

    # ---- one boot goes up and stays up
    def boot(f, k): w = ease((f - 10) / 6) * (f < 33); k['footR'] = (k['footR'][0], k['footR'][1] + .05 * w * sin(f * 1.7), k['footR'][2] + 3 * w * sin(f * .9), 0.); r_ = ring(f, 34, 1, 4, 1.); k['case'] = (*k['case'][:2], k['case'][2] - .22 * r_); k['rooflift'] = .14 * hop(f, 34, 40); k['sway'] = (0, 12 * r_); k['chim'] = 6 * r_; k['pend'] += 5 * r_
    C('Boot', 54, False, dict(footR=[(1, R0), (12, (-.7, 1.9, -16., 0.), 'o'), (30, (-.8, 2.15, -20., 0.)), (34, (-1.5, 0., 0., 0.), 'in'), (42, (-1.5, 0., 0., 0.)), (48, (.2, .5, 0., 0.)), (54, R0)], footL=[(1, L0), (10, (.1, 0., 0., 0.)), (42, (.1, 0., 0., 0.)), (54, L0)], tilt=[(1, T0), (12, (-6, 11, 0)), (30, (-8, 12, 0)), (34, (7, 1, 0), 'in'), (42, (3, 1, 0)), (54, T0)], case=[(1, C0), (12, (.35, .1, -.2)), (30, (.4, .15, -.15)), (34, (0, -.3, -.5), 'in'), (44, (0, -.1, -.2)), (54, C0)], look=[(1, B['look']), (10, (-10, 30)), (34, (-10, 34)), (46, B['look'])], angry=[(1, 13.), (12, 20.), (40, 20.), (54, 13.)], lid=[(1, 8.), (12, 24.), (30, 26.), (34, 4.), (54, 8.)], jaw=[(1, 0.), (12, .15), (31, .2), (35, 1.1, 'out'), (46, 0.)]),
        lambda f, k: (boot(f, k), arms(f, k, [(1, DOWN), (13, 'out'), (31, 'out'), (35, 'low'), (50, DOWN)])))

    # ---- midnight
    def midnight(f, k):
        if f >= 62: q = ring(f, 61, 1, 9, 2.4); k['tilt'] = (k['tilt'][0], k['tilt'][1] + 5 * q, 1.5 * q); k['rooflift'] += .3 * abs(q); k['sway'] = (14 * ring(f, 61, 1, 12, .9), 0); k['pend'] += 9 * ring(f, 61, 1, 14, .5) * ease((150 - f) / 20); k['chim'] = 7 * q; k['brow'] += .06 * q; k['springs'] = (22 * q, -22 * q, 22 * q)
        k['spin'] = 360 * ease((f - 84) / 56) if f < 140 else 360.
        if 84 < f < 140: k['tilt'] = (k['tilt'][0], k['tilt'][1] + 3 * sin((f - 84) / 56 * tau * 3), 0); k['look'] = (k['look'][0], k['look'][1])
    C('Midnight', 150, False, dict(tilt=[(1, T0), (40, (-10, 1, 0)), (58, (-13, 0, 0)), (62, (7, 0, 0), 'in'), (76, (0, 0, 0)), (138, (0, 0, 0)), (150, T0)], case=[(1, C0), (56, (0, .25, .02)), (62, (0, -.2, -.45), 'in'), (74, C0)], rooflift=[(1, 0.), (20, .1), (56, .55), (61, .6), (62, 0., 'in')], jaw=[(1, 0.), (12, .5), (54, .8), (58, .2), (62, 1.75, 'in'), (72, 1.6), (84, .5), (136, .4), (146, 0.)], lid=[(1, 8.), (30, 50.), (58, 66.), (61, 62.), (64, -8., 'out'), (84, 10.), (150, 8.)], angry=[(1, 13.), (40, -10.), (58, 6.), (62, 22., 'in'), (84, 2.), (138, 2.), (150, 13.)], brow=[(1, 0.), (56, .2), (62, -.05), (84, .1), (150, 0.)], look=[(1, B['look']), (62, (0, 0)), (78, (0, 0)), (90, (0, 26)), (134, (0, 26)), (146, B['look'])], gates=[(1, 0.), (74, 0.), (79, 1.1, 'out'), (84, 1.), (142, 1.), (148, 0., 'in')], stage=[(1, 0.), (78, 0.), (88, 1., 'o'), (133, 1.), (142, 0.)], puff=[(1, 0.), (58, .2), (62, 2.6, 'out'), (72, 0.)], pend=[(1, B['pend']), (58, 0.), (84, 0.), (150, B['pend'])]),
        lambda f, k: (midnight(f, k), arms(f, k, [(1, DOWN), (50, 'out'), (59, 'out'), (63, 'low'), (80, DOWN)])))

    # ---- headbutt with the roof
    def attack(f, k): q = ring(f, 32, 1, 5, 1.1); k['case'] = (k['case'][0], k['case'][1] + .25 * q, k['case'][2]); k['rooflift'] = -.12 * hop(f, 32, 37) + .1 * hop(f, 37, 42); k['chim'] = -10 * q; k['sway'] = (k['sway'][0] if 'sway' in k else 0, k.get('sway', (0, 0))[1] + 10 * q)
    C('Attack', 60, False, dict(tilt=[(1, T0), (16, (-15, 1, 0)), (25, (-17, 0, 0)), (32, (40, 0, 0), 'in'), (37, (34, 0, 0)), (44, (30, 0, 0)), (56, (-3, 2, 0)), (60, T0)], case=[(1, C0), (16, (0, .7, -.35)), (25, (0, .85, -.45)), (32, (0, -.9, -.55), 'in'), (44, (0, -.6, -.5)), (60, C0)], footL=[(1, L0), (14, L0), (24, (-1.0, 0., -14., 0.)), (31, (-1.5, 0., 0., 0.), 'in'), (46, (-1.5, 0., 0., 0.)), (60, L0)], pend=[(1, 14.), (25, 0.), (44, 0.), (60, 14.)], lid=[(1, 8.), (25, 20.), (31, 64., 'in'), (40, 60.), (48, 8.)], angry=[(1, 13.), (22, 22.), (44, 22.), (60, 13.)], jaw=[(1, 0.), (25, .35), (32, .05, 'in'), (38, .8), (52, 0.)], look=[(1, B['look']), (24, (0, 24)), (40, (0, -10)), (60, B['look'])]),
        lambda f, k: (attack(f, k), arms(f, k, [(1, DOWN), (24, 'behind'), (32, 'behind'), (38, 'low'), (54, DOWN)])))

    # ---- full of snow: nothing moves but the eyes
    C('Stopped', 60, True, dict(snow=1., gates=.78, door=.95, jaw=.42, angry=-9., brow=.1, lid=0., tilt=T0, look=[(1, (0, 0)), (8, (0, 0)), (12, (26, -4)), (24, (26, -4)), (29, (-26, -4)), (42, (-26, -4)), (47, (0, -24)), (55, (0, -24)), (61, (0, 0))]), lambda f, k: k.update(lid=62 * (hop(f, 25, 30) + hop(f, 56, 61)), jaw=.42 + .06 * sin(tau * f / 15)))

    # ---- both eyes go round like clock hands
    def stunned(f, k): e = tau * (f - 1) / 60; k['roll'] = 720. * (f - 1) / 60; k['tilt'] = (5 * cos(e), 7 * sin(e), 3 * sin(e)); k['case'] = (.18 * sin(e), .1, -.42 + .05 * cos(2 * e)); k['pend'] = 10 * sin(e - 1.2); k['sway'] = (-9 * sin(e - .8), 7 * cos(e - .8)); k['jaw'] = .75 + .12 * sin(2 * e); k['rooflift'] = .04 + .04 * sin(2 * e); k['chim'] = 4 * sin(2 * e); k['key'] = 0.; k['springs'] = (10 * sin(2 * e), -10 * sin(2 * e), 9 * cos(2 * e))
    C('Stunned', 60, True, dict(angry=-12., brow=.12, lid=-6., footL=(-.5, 0., 0., 12.), footR=(.35, 0., 0., 12.)), stunned)
    end(C); towers(C)


POSES = {'up': lambda s: ((s * .8, -.25, .75), (s * .35, -.1, 1), (s * .05, 0, 1)), 'out': lambda s: ((s * 1, -.2, .1), (s * 1, -.1, .25), (s * .9, 0, -.45)), 'low': lambda s: ((s * .45, -.1, -1), (s * .3, 0, -1), (0, 0, -1)), 'behind': lambda s: ((s * .4, .9, -.35), (s * .3, 1, -.1), (s * .2, 1, .1)), 'push': lambda s: ((s * .25, -1, -.05), (s * -.1, -1, .05), (s * -.15, -1, .1)), 'point': lambda s: ((s * .35, -1, .25), (s * -.45, -.75, .1), (s * -1, .12, .05)), 'shrug': lambda s: ((s * .9, -.4, -.25), (s * .8, -.5, .35), (s * .5, -.2, .9))}
def arms(f, k, L=None, R=None):
    """Sets both arms from the same list of poses, mirrored, or each from its own."""
    for s, n, q in ((1, 'armL', L), (-1, 'armR', R or L)):
        def val(p): return tuple(x for d in (POSES[p](s) if isinstance(p, str) else p) for x in d)
        v = key([(e[0], val(e[1]), *e[2:]) for e in q], f); k[n] = (v[0:3], v[3:6], v[6:9])


FACE = dict(at=(0, -1.35, 2.75), tilt=-58)       # where his face ends up on the pile
def end(C):
    """He strikes thirteen, the springs come out, the roof opens like a lid and the house folds itself up. Step 3 from frame 96."""
    GO = 96
    def pre(f, k):
        q = 1 if f % 2 else -1; a = min(1, f / 40) * (f < 70); k['tilt'] = (k['tilt'][0], k['tilt'][1] + q * 2.2 * a, q * 1.2 * a); n = (f - 1) % 5 / 5
        if f < 44: k['jaw'] = .4 + 1.0 * sin(pi * n); k['door'] = .5 + .5 * sin(pi * n + .6)
        k['key'] = 24 * f; k['sway'] = (12 * sin(f * .9) * a, 8 * cos(f * .8) * a); k['pend'] = 15 * sin(f * .8) * min(1, f / 10) * (1 - ease((f - 66) / 14)) + B14 * (1 - min(1, f / 10)); k['springs'] = tuple(40 * sin(f * 1.2 + i) * a + 34 * ring(f, 46, 1, 12, .9) for i in range(3)); k['chim'] = 6 * sin(f * 1.1) * a
    B14 = STAND['pend']
    t = dict(tilt=[(1, STAND['tilt']), (12, (0, 0, 0)), (44, (0, 0, 0)), (48, (-6, 0, 0), 'out'), (62, (0, 0, 0))], case=[(1, STAND['case']), (44, (0, 0, -.3)), (48, (0, 0, 0.)), (62, (0, 0, -.2)), (66, (0, 0, -.1)), (76, (0, 0, -4.12), 'in'), (79, (0, 0, -3.85), 'out'), (82, (0, 0, -4.12), 'in'), (200, (0, 0, -4.12))], footL=[(1, STAND['footL']), (10, (0., 0., 0., 0.)), (66, (0., 0., 0., 10.)), (76, (-.3, 0., 0., 25.), 'in')], footR=[(1, STAND['footR']), (10, (0., 0., 0., 0.)), (66, (0., 0., 0., 10.)), (76, (-.3, 0., 0., 25.), 'in')], spread=[(1, 0.), (64, 0.), (76, 1.75, 'in')], legs=[(1, 1.), (66, 1.), (75, .3, 'l'), (76, 0., 'l')], lidroof=[(1, 0.), (45, 0.), (54, 82., 'o'), (60, 74.), (64, 78.)], pop=[(1, 0.), (44, 0.), (48, 1.2, 'o'), (56, .8), (90, .6)], gates=[(1, 0.), (45, 0.), (50, 1.1, 'out'), (54, 1.)], back=[(1, 0.), (45, 0.), (50, 1.1, 'out')], door=[(1, 0.), (44, .5), (48, 1.15, 'out')], angry=[(1, 13.), (10, -10.), (44, -16.), (95, -18.)], brow=[(1, 0.), (20, .2), (48, .32), (95, .2)], lid=[(1, 8.), (8, -10.), (64, -10.), (76, 45., 'in'), (80, 10.), (95, 0.)], look=[(1, STAND['look']), (30, (0, 0)), (50, (0, -24)), (64, (0, -20)), (72, (0, 26)), (95, (0, 14))], jaw=[(1, 0.), (44, .4), (48, 1.6, 'out'), (64, 1.1), (76, .1, 'in'), (80, .9), (95, .6)], puff=[(1, 0.), (44, 1.), (48, 3., 'out'), (60, 0.)])
    H = {n: V(b[0]) for n, b in klaus.BONES.items()}
    def after(f, W):
        if 45 <= f < GO:      # the biggest spring jumps out of the open roof
            h = H['spring_2']; g = max(.001, 2.7 * over((f - 45) / 8, 2.4)); W['spring_2'] = W['case'] @ Matrix.Translation(V((.1, .6, 9.6 + .5 * hop(f, 76, 82)))) @ R3(0, 27 + 26 * ring(f, 50, 1, 14, .55), 0).to_4x4() @ Matrix.Scale(g, 4) @ Matrix.Translation(-h)
        if f < GO: return
        for b in W:      # everything loose starts from its place in the pile
            if b not in ('root', 'case', 'eye.L', 'eye.R', 'lid.L', 'lid.R', 'brow.L', 'brow.R', 'jaw'): W[b] = Matrix()
        # the face stood on the front wall. It leans back and ends up on top of the boards
        mid = V((0, -2.55, DZ)); a, b = ease((f - 104) / 14), over((f - 118) / 8, 1.4) if f > 118 else 0; g = (f - 104) / 14; q = key([(96, 0.), (104, 4.), (118, FACE['tilt'] - 6, 'in'), (123, FACE['tilt'] + 5), (128, FACE['tilt'])], f); p = V((0, *key([(96, (-2.55, DZ - 4.12)), (104, (-2.6, DZ - 4.12)), (118, (FACE['at'][1], FACE['at'][2]), 'in'), (121, (FACE['at'][1], FACE['at'][2] + .22), 'out'), (125, (FACE['at'][1], FACE['at'][2]), 'in')], f)))
        old = W['case'].copy(); W['case'] = Matrix.Translation(p) @ R3(q, 0, 0).to_4x4() @ Matrix.Translation(-mid); go = W['case'] @ old.inverted()
        for n in ('eye', 'lid', 'brow', 'jaw'):
            for s in ('.L', '.R') if n != 'jaw' else ('',): W[n + s] = go @ W[n + s]
        # boards: the walls of the house first, then clap, clap, clap
        for i, (bn, far, lean, t0) in enumerate(BOARDS):
            u = max(0, min(1, (f - t0) / 9)); v = u ** 2.2; land = .16 * hop(f, t0 + 9, t0 + 14); c = V((0, 0, .17 + .33 * (i // 2))); W[bn] = Matrix.Translation(V(far) * (1 - v) + Z * land) @ about(c, R3(*[x * (1 - v) for x in lean])); 
        for bn, side, t0 in (('spring_1', 1, 97),): W[bn] = about((0, 0, .2), None, (0, 0, 0), max(.001, over((f - t0) / 12)) + .05 * ring(f, t0 + 12, 1, 10, 1.))
        for s, n in SIDE:      # boots stand beside it, neat as in a hall. The cones roll away
            w = over((f - 98) / 16, 1.1) if f > 98 else 0; a = ANKLE(s); W['boot' + n] = Matrix.Translation(V((s * (1.75 + w * .1), -.3 - 1.6 * w, .5 * hop(f, 98, 110)))) @ about(a, R3(0, 0, s * (25 - 8 * w)))
            c = V((s * 3.46, -.5, 6.3)); u = max(0, min(1, (f - 96) / 12)); r = ease((f - 106) / 26); W['cone' + n] = Matrix.Translation(V((s * (3.7 + .5 * r), 1.9 + .3 * r, .52 + 2.4 * (1 - u ** 2)))) @ R3(0, 0, s * 35).to_4x4() @ R3(0, 0, 0).to_4x4() @ R3(90, 0, 0).to_4x4() @ R3(0, 0, 260 * r).to_4x4() @ Matrix.Translation(-c)
            for b in ('chain_1', 'chain_2'):
                if W[b + n] == Matrix() and (b + n) not in [q[0] for q in BOARDS]: W[b + n] = about(H[b + n], None, (0, 0, -20))
        W['pendulum'] = Matrix.Translation(V((.35, -4.1, .42 + .25 * hop(f, 112, 118)))) @ R3(0, 0, 14).to_4x4() @ R3(key([(96, -20.), (112, -78., 'in'), (118, -74.), (122, -78.)], f), 0, 0).to_4x4() @ Matrix.Translation(-klaus.HEART)
        # the cuckoo climbs out, sits on the rim and waves the smallest flag in the valley
        top = W['case'] @ (mid + V((0, .2, 2.28))); w = over((f - 124) / 12, 1.6) if f > 124 else 0; cu = hop(f, 170, 175) + .8 * hop(f, 178, 183); sit = top + V((0, .05, -.05 - 1.7 * (1 - w))); W['cuckoo'] = Matrix.Translation(sit) @ R3(6 * cu, 0, 0).to_4x4() @ Matrix.Scale(1.35 if f > 122 else .001, 4) @ Matrix.Translation(-(BIRD + Z * .02)); look_ = key([(136, 0.), (143, 38.), (150, 38.), (157, -38.), (163, -38.), (168, 0.)], f)
        W['cuckoo_head'] = W['cuckoo'] @ about(H['cuckoo_head'], R3(-4 + 16 * cu, 0, look_)); fl = key([(136, 0.), (142, 1., 'o')], f); wv = 14 * sin((f - 140) * .42) * fl * (1 - ease((f - 184) / 16))
        W['wing.L'] = W['cuckoo'] @ about(H['wing.L'], R3(0, 70 * (1 - fl) * .0 + 55, 0)); W['wing.R'] = W['cuckoo'] @ about(H['wing.R'], R3(0, 6 + wv, 0)); hand = W['wing.R'] @ (BIRD + V((-.59, -.1, 1.0))); W['glove'] = Matrix.Translation(hand) @ R3(0, 8 + wv * 1.4, 0).to_4x4() @ Matrix.Scale(max(.001, fl) * 1.1, 4) @ Matrix.Translation(-(GLOVE - Z * .3))
        for n in ('arm_1', 'arm_2', 'arm_3', 'arm_4', 'snow', 'roof'):
            W[n] = about(H[n], None, (0, 0, -20)) if n not in [q[0] for q in BOARDS] else W[n]
    C('Wipeout', 200, False, t, lambda f, k: (pre(f, k) if f < GO else k.update(roll=720. * (f - 96) / 60 if f < 126 else None, look=(key([(126, 0.), (138, -6.), (200, -6.)], f), key([(126, 20.), (138, -9.), (200, -9.)], f)), lid=key([(96, 0.), (126, 0.), (132, 10.), (170, 10.), (174, 45.), (178, 8.), (200, 12.)], f), angry=-14., brow=.1, jaw=key([(96, .6), (118, .2, 'in'), (123, 1.1), (150, .5), (200, .45)], f)), arms(f, k, [(1, DOWN), (14, 'shrug'), (44, 'up'), (66, 'up'), (76, 'out', 'in')])), after)
BOARDS = [('door_big.L', (0, -1.2, 2.2), (88, 0, 0), 104), ('door_big.R', (0, 1.2, 2.2), (-88, 0, 0), 106), ('door_small', (-1.6, 0, 2.6), (0, -88, 0), 108), ('door_back', (1.6, 0, 2.6), (0, 88, 0), 110), ('chain_1.L', (0, -1.6, 4.2), (80, 6, 0), 103), ('chain_1.R', (0, 1.6, 4.2), (-80, -6, 0), 107), ('stage', (-1.7, .2, 4.6), (0, -80, 8), 109), ('key', (1.7, .2, 4.6), (0, 80, -8), 111), ('spring_3', (0, -1.2, 6.4), (50, 20, 30), 106), ('chimney', (0, 1.2, 6.4), (-50, -20, -30), 112)]


def towers(C):
    """What he does at the merged towers. Everything starts and ends on frame 1 of Tick."""
    B = STAND; T0, C0 = B['tilt'], B['case']; out = dict(door=1., reach=1.5, ready=1.)
    # the cuckoo has a snow globe. Klaus wants to see it too
    def globe(f, k): s = hop(f, 34, 62); k['flap'] = (-22 + 26 * sin(f * 1.25) * s, -34.) if 16 < f < 106 else (0, 0); w = ease((f - 14) / 8) * ease((112 - f) / 8); k['flap'] = tuple(x * w for x in ((-26 + 26 * sin(f * 1.25) * s), -36.)); k['nod'] = 16 * w - 8 * hop(f, 64, 84)
    C('Souvenir', 120, True, dict(door=[(1, 0.), (4, 0.), (11, 1.08, 'out'), (15, 1.), (108, 1.), (116, 0., 'in')], ready=[(1, 0.), (9, 0.), (18, 1.), (102, 1.), (110, 0.)], reach=[(1, .88), (9, .88), (18, 2.05), (102, 2.05), (110, .88)], glove=[(1, 1.), (12, .55), (106, .55), (112, 1.)], birdat=None, look=[(1, B['look']), (14, (0, -14)), (26, (0, -34)), (62, (0, -34)), (68, (16, -34)), (76, (-16, -34)), (84, (0, -34)), (96, (0, -34)), (110, B['look'])], angry=[(1, 13.), (16, -4.), (30, -14.), (92, -14.), (98, 10.), (121, 13.)], brow=[(1, 0.), (28, .24), (92, .24), (110, 0.)], tilt=[(1, T0), (24, (-9, 3, 0)), (56, (-12, 1, 0)), (66, (-8, 8, 0)), (78, (-8, -6, 0)), (90, (-11, 0, 0)), (121, T0)], jaw=[(1, 0.), (28, .5), (90, .6), (98, .1), (121, 0.)], lid=[(1, 8.), (20, -8.), (92, -8.), (112, 8.)]), globe)
    # everything open, let it run through
    def wash(f, k): w = ease((f - 6) / 8) * ease((60 - f) / 8); k['tilt'] = (4 * (1 - w) * 0 + 3 * w * sin(f * .39 * 2), T0[1] * (1 - w) + 7 * w * sin(f * .39), 9 * w * sin(f * .39 + 1)); k['sway'] = (-16 * w * sin(f * .39 - .8), 0); k['pend'] = B['pend'] * (1 - w) + 13 * w * sin(f * .39 + 2); k['flap'] = (24 * w * sin(f * 1.1), 26 * w * cos(f * 1.1)); k['nod'] = 10 * w * sin(f * .8); k['rooflift'] = w * (.3 + .1 * sin(f * .8)); k['chim'] = 6 * w * sin(f * .8)
    C('Wash', 64, True, dict(door=[(1, 0.), (8, 1., 'o'), (54, 1.), (62, 0.)], gates=[(1, 0.), (10, 1., 'o'), (54, 1.), (62, 0.)], back=[(1, 0.), (9, 1., 'o'), (54, 1.), (62, 0.)], ready=[(1, 0.), (7, 0.), (14, 1.), (52, 1.), (59, 0.)], reach=[(1, .88), (7, .88), (14, 1.95), (52, 1.95), (59, .88)], glove=[(1, 1.), (12, .55), (55, .55), (60, 1.)], lid=[(1, 8.), (12, 64.), (52, 64.), (62, 8.)], angry=[(1, 13.), (12, -14.), (52, -14.), (64, 13.)], brow=[(1, 0.), (12, .16), (52, .16), (64, 0.)], jaw=[(1, 0.), (14, .8), (30, .4), (44, .9), (62, 0.)]), wash)
    # points at his own face: it isn't time for that
    def refuse(f, k): w = ease((f - 48) / 6) * ease((82 - f) / 8); k['tilt'] = (k['tilt'][0], k['tilt'][1], 13 * w * sin((f - 48) * .5)); tap = hop(f, 26, 32) + hop(f, 34, 40) + hop(f, 42, 48); arms(f, k, [(1, DOWN), (20, 'point', 's'), (74, 'point'), (88, DOWN)], [(1, DOWN), (90, DOWN)]); k['armL'] = (k['armL'][0], k['armL'][1], tuple(a + b for a, b in zip(k['armL'][2], (0, .28 * tap, 0)))); k['sway'] = (0, 0)
    C('Refuse', 90, False, dict(tilt=[(1, T0), (18, (-4, 5, 0)), (80, (-2, 4, 0)), (90, T0)], look=[(1, B['look']), (10, (0, 24)), (18, (0, 24)), (26, (16, 6)), (46, (16, 6)), (54, (0, 14)), (90, B['look'])], angry=[(1, 13.), (12, -4.), (24, 4.), (50, 18.), (90, 13.)], brow=[(1, 0.), (14, .18), (44, .14), (54, 0.)], lid=[(1, 8.), (50, 10.), (58, 50.), (74, 50.), (84, 8.)], jaw=[(1, 0.), (26, .3), (34, .1), (42, .35), (50, 0.), (58, .3), (66, 0.), (90, 0.)]), refuse)
    # he pushes only on a tick. Frames 18 to 108 can repeat
    def wrestle(f, k):
        w = ease((f - 6) / 12) * (1 if f < 109 else ease((116 - f) / 7)); v = (f - 18) % 30 + 1 if f >= 18 else 30; s = hop(v, 1, 16) if 18 <= f < 109 else 0
        k['tilt'] = (k['tilt'][0] + 9 * s * w, k['tilt'][1], k['tilt'][2]); k['case'] = (0, k['case'][1] - .45 * s * w, k['case'][2] - .1 * s * w); k['jaw'] += .8 * s; k['key'] = 180 * ease((v - 1) / 10) * (18 <= f < 109); k['puff'] = 1.6 * s; k['rooflift'] = .12 * hop(v, 3, 9) * (18 <= f < 109)
        if f > 115: k['tilt'] = (k['tilt'][0], k['tilt'][1] + 5 * ring(f, 116, 1, 9, .5), 0)
    C('Wrestled', 150, False, dict(tilt=[(1, T0), (12, (4, 0, 0)), (18, (13, 0, 0)), (108, (13, 0, 0)), (114, (16, 0, 0)), (120, (-18, 0, 0), 'out'), (130, (-6, 3, 0)), (138, (3, 0, 0)), (150, T0)], case=[(1, C0), (18, (0, -.35, -.35)), (108, (0, -.35, -.35)), (118, (0, .9, -.35), 'out'), (134, (0, .3, -.3)), (150, C0)], footL=[(1, B['footL']), (108, B['footL']), (114, B['footL']), (119, (-.6, .6, -16., 0.)), (126, (.3, 0., 0., 0.)), (138, (.3, 0., 0., 0.)), (142, (-.6, .4, 0., 0.)), (147, B['footL'])], angry=[(1, 13.), (18, 21.), (108, 21.), (118, -14.), (136, -6.), (150, 13.)], lid=[(1, 8.), (18, 26.), (108, 26.), (117, -8.), (150, 8.)], jaw=[(1, 0.), (18, .15), (108, .15), (118, 1.3, 'out'), (134, .4), (150, 0.)], look=[(1, B['look']), (18, (0, 14)), (108, (0, 14)), (118, (0, -16)), (150, B['look'])], pend=[(1, B['pend']), (18, 0.), (118, 0.), (150, B['pend'])]), lambda f, k: (wrestle(f, k), arms(f, k, [(1, DOWN), (16, 'push'), (110, 'push'), (118, 'up', 'out'), (128, 'out'), (144, DOWN)])))
