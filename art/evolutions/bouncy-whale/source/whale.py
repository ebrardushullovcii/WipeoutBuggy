"""Belly Flo stays for a nap: her finished model with a sleep mask, a soap bubble and four new clips. Run by package.py after kit.py.

Her mesh, paint and poses come from whale-drop and stay as they are there. New bones: mask, bubble, bubble_top and duck.
"""
import numpy as np

flo = belly_flo()
from anim import Track
HIT, CROUCH, END = flo.HIT, flo.CROUCH, flo.END                  # her own timeline: lands, crouches for the jump, gone
C = flo.C                                                        # the middle she turns about
LIPS = V((0, -5.95, 2.02))                                       # where the bubble comes out
BIG = 1.9                                                        # radius of the bubble, so it is as wide as the buggy is long
BALL = LIPS + V((0, -1.05, -1.72))                               # she lies on her back, so this is above her mouth
DUCK = V((0, 4.35, 3.35)); DUCK_AX = V((0, .93, .28)).normalized()
MASK = V((0, -4.4, 4.05)); LID = 1.0
BONES = dict(flo.BONES)
BONES['mask'] = (tuple(MASK), tuple(MASK + Z), 'whale'); BONES['duck'] = (tuple(DUCK), tuple(DUCK + Z), 'tail1')
BONES['bubble'] = (tuple(LIPS), tuple(LIPS - Z), 'whale'); BONES['bubble_top'] = (tuple(BALL), tuple(BALL - Z), 'bubble')


def load_flo():
    with bpy.data.libraries.load(ART + '/whale-drop/whale.blend') as (x, y): y.objects = [n for n in x.objects if n in ('Whale', 'Whale_Mesh')]
    arm = next(o for o in y.objects if o.type == 'ARMATURE'); ob = next(o for o in y.objects if o.type == 'MESH')
    for o in (arm, ob): COL.objects.link(o)
    for group in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images):      # Blender notes the full path each piece came from, and a copy does not have that note
        for old in [d for d in group if d.library_weak_reference]: name = old.name; new = old.copy(); old.user_remap(new); group.remove(old); new.name = name
    arm.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    arm.name = arm.data.name = 'BouncyWhale_Rig'; ob.name = ob.data.name = 'BouncyWhale_Mesh'
    bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n in ('mask', 'duck', 'bubble', 'bubble_top'):
        h, t, p = BONES[n]; e = arm.data.edit_bones.new(n); e.head = h; e.tail = t; e.roll = 0; e.parent = arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    # the duck ring is a loose part of her mesh that hangs on one bone, so it can turn round her tail on its own
    me = ob.data; n = len(me.vertices); link = [[] for _ in range(n)]
    for e in me.edges: a, b = e.vertices; link[a].append(b); link[b].append(a)
    parts = []; tail = ob.vertex_groups['tail1']; own = [max((g.weight for g in v.groups if g.group == tail.index), default=0) > .99 for v in me.vertices]; seen = [False] * n; duck = []
    for i in range(n):
        if seen[i]: continue
        st, part = [i], []; seen[i] = True
        while st:
            a = st.pop(); part.append(a)
            for b in link[a]:
                if not seen[b]: seen[b] = True; st.append(b)
        parts.append(part)
        if all(own[a] for a in part): duck += part
    ob.vertex_groups.new(name='duck').add(duck, 1, 'REPLACE'); tail.remove(duck); print('OUT duck ring', len(duck), 'points')
    # the plasters under her chin follow the skin below them, or they show inside the mouth when she yawns
    from mathutils.kdtree import KDTree
    skin = max(parts, key=len); smooth_cheeks(ob, skin); kd = KDTree(len(skin)); [kd.insert(me.vertices[i].co, i) for i in skin]; kd.balance(); n = 0
    for part in parts:
        m = sum((me.vertices[i].co for i in part), V((0, 0, 0))) / len(part)
        if part is skin or (m - V((.1, -3.9, m.z))).length > .45 or m.z > 1.4 or len(part) > 200: continue
        for i in part:
            w = [(g.group, g.weight) for g in me.vertices[kd.find(me.vertices[i].co)[1]].groups]
            for g in list(me.vertices[i].groups): ob.vertex_groups[g.group].remove([i])
            for g, x in w: ob.vertex_groups[g].add([i], x, 'REPLACE')
        n += 1
    print('OUT plasters', n)
    return arm, ob


def smooth_cheeks(ob, skin):
    """Six bones meet at the corners of her mouth, but a point may follow only four. Her own model drops the weakest two, which jump from
    point to point there and crease when she is squashed on her back. Here they fade out instead. The formulas are those of whale-drop/source/whale.py.
    """
    me = ob.data; c = np.array([me.vertices[i].co for i in skin]); x, y, z = c.T; ramp = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
    t = np.clip((z - .2) / 5.4, 0, 1); low = 1 - .55 * t; a = np.clip(np.abs(x) / 3.4, 0, 1) * low * .3; e = np.clip(np.abs(y + 1.2) / 4.8, 0, 1) * low * .3
    W = {'back': t * .4, 'belly_L': a * (x > 0), 'belly_R': a * (x <= 0), 'belly_F': e * (y < -1.2)}
    jaw = np.clip((2.12 + .125 * x * x - z) / .12 + .5, 0, 1) * ramp(-y, 2.9, 4.6) * (1 - ramp(np.abs(x), 2.6, 3.0)) * ramp(z, .35, 1.1)
    cheek = {n: np.exp(-(((x - s * 2.6) / .85) ** 2 + ((y + 4.5) / .95) ** 2 + ((z - 2.75) / .6) ** 2)) * .8 * (1 - jaw * .5) for n, s in (('cheek_L', 1), ('cheek_R', -1))}
    rest = np.clip(1 - jaw - cheek['cheek_L'] - cheek['cheek_R'], 0, 1); W = {**{n: w * rest for n, w in W.items()}, 'jaw': jaw, **cheek}
    names = list(W); A = np.stack([W[n] for n in names], 1)
    A /= np.maximum(1, A.sum(1))[:, None]      # jaw and cheek overlap at the lip
    soft = np.clip(A - np.sort(A, 1)[:, -4][:, None], 0, None); soft[soft < .004] = 0; whole = np.clip(1 - soft.sum(1), 0, 1)       # three bones and her body are left
    done = 0
    for k, i in enumerate(skin):
        if y[k] > -1.2 or jaw[k] + cheek['cheek_L'][k] + cheek['cheek_R'][k] < .002: continue
        for g in list(me.vertices[i].groups): ob.vertex_groups[g.group].remove([i])
        for n, w in zip(names + ['whale'], (*soft[k], whole[k])):
            if w > 0: ob.vertex_groups[n].add([i], float(w), 'REPLACE')
        done += 1
    print('OUT cheeks', done, 'points')


def tree_of(ob, names=None):
    from mathutils.bvhtree import BVHTree
    skip = {ob.vertex_groups[n].index for n in ('peg', 'spout', 'spout_top', 'brow_L', 'brow_R', 'stuck_1', 'stuck_2', 'stuck_3', 'stuck_4', 'duck')}
    out = {v.index for v in ob.data.vertices if any(g.group in skip and g.weight > .5 for g in v.groups)}
    return BVHTree.FromPolygons([v.co.copy() for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons if not out & set(p.vertices)])


def mask(b, tree):
    """Quilted satin that lies over both eyes like a blanket, with piping and a strap to the ear guards."""
    n, m = 44, 14; W, H = 3.02, 1.02; z0 = 4.06
    def outline(u):         # half height above and below the middle, for u from -1 to 1
        a = abs(u); end = max(0., 1 - a ** 5.5) ** .5; return (H * (.90 + .10 * cos(pi * a)) * end, H * (1.0 - .46 * exp(-(a / .16) ** 2) + .02 * sin(pi * a)) * end)
    P = np.zeros((n + 1, m + 1, 3)); us = [-1 + 2 * i / n for i in range(n + 1)]
    for i, u in enumerate(us):
        u = copysign(abs(u) ** .92, u); up, dn = outline(u)
        for j in range(m + 1):
            v = -1 + 2 * j / m; x = W * u; z = z0 + v * (up if v > 0 else dn); h = tree.ray_cast(V((x, -12, z)), Y); front = h[0].y if h[0] else -3.0
            for s in (-1, 1):       # room for the closed lids
                e = flo.E(s); d = LID ** 2 - (x - e.x) ** 2 - (z - e.z) ** 2
                if d > 0: front = min(front, e.y - sqrt(d))
            P[i, j] = (x, front, z)
    raw = P[:, :, 1].copy(); y = raw.copy()
    for _ in range(14):     # pull it tight over the bumps
        q = np.pad(y, 1, 'edge'); y = np.minimum(raw, (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)
    v0, f0 = len(b.v), len(b.f); G = []; b.bone = 'mask'
    for i in range(n + 1):
        row = []
        for j in range(m + 1):
            e = max(abs(us[i]), abs(-1 + 2 * j / m)); row.append(b.vt((P[i, j, 0], y[i, j] - .07 - .13 * (1 - e ** 6), P[i, j, 2])))
        G.append(row)
    uv = lambda i, j: (.5 + .5 * P[i, j, 0] / W, .5 + .5 * (P[i, j, 2] - z0) / H)
    for i in range(n):
        for j in range(m): b.fc([G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], 'mask', [uv(i, j), uv(i + 1, j), uv(i + 1, j + 1), uv(i, j + 1)])
    b.close(v0, f0, -Y)
    edge = [G[i][0] for i in range(n + 1)] + [G[n][j] for j in range(1, m + 1)] + [G[i][m] for i in range(n - 1, -1, -1)] + [G[0][j] for j in range(m - 1, 0, -1)]; pts = []
    for k in edge:
        p = b.v[k] + Y * .03
        if not pts or (p - pts[-1]).length > .10: pts.append(p.copy())
    if (pts[0] - pts[-1]).length < .10: pts.pop()
    b.tube(pts, .125, 'cream', 8, up=-Y, closed=True)
    for s in (-1, 1):       # the strap
        a = pts[min(range(len(pts)), key=lambda k: -s * pts[k].x)]; path = []
        for t in np.linspace(0, 1, 8):
            q = a.lerp(V((s * 3.3, -2.75, 3.75)), t); h = tree.ray_cast(V((s * 9, q.y, q.z)), V((-s, 0, 0))); path.append(V((max(abs(q.x), abs(h[0].x) + .05 if h[0] else 0) * s, q.y, q.z)))
        b.tube(path, [(.06, .24)] * 8, 'lining', 8, up=Z, k=.7)


def bubble(b):
    b.mat = 'bubble'; ax = (BALL - LIPS).normalized(); M = aim(BALL, ax); v0 = len(b.v)
    neck = [(0, -BIG * 1.07), (.20, -BIG * 1.06), (.27, -BIG * 1.01), (.40, -BIG * .965), (.62, -BIG * .945)]
    prof = neck + [(BIG * cos(t), BIG * sin(t)) for t in np.linspace(-1.18, pi / 2 - .001, 17)]; prof[-1] = (0, BIG)
    b.lathe(prof, 'bubble', 32, M, uv=lambda u, v: (u, v), cap=False)
    # painted light: a curved window, a dot and a soft crescent opposite
    b.mat = 'shine'
    def dirv(az, el): return V((sin(radians(az)) * cos(radians(el)), -cos(radians(az)) * cos(radians(el)), sin(radians(el))))
    def patch_(c, wide, high, r, bend=0, n=22):
        v1, f1 = len(b.v), len(b.f); G = []
        for q in (0, .55, 1):
            row = []
            for i in range(n if q else 1):
                t = tau * i / n; u = q * copysign(abs(cos(t)) ** .72, cos(t)); v = q * copysign(abs(sin(t)) ** .72, sin(t)); d = dirv(c[0] + wide * u * (1 + .25 * v), c[1] + high * v + bend * u * u)
                row.append(b.vt(BALL + V((-d.x, d.y, -d.z)) * r))
            G.append(row)
        for i in range(n):
            k = (i + 1) % n; b.fc([G[0][0], G[1][i], G[1][k]], 'white'); b.fc([G[1][i], G[2][i], G[2][k], G[1][k]], 'white')
        d = dirv(*c); b.close(v1, f1, V((-d.x, d.y, -d.z)))
    for az, el, w, h, bend in ((-34, 44, 21, 9, -7), (-62, 22, 5, 5, 0), (48, -26, 24, 3.2, 11), (150, 40, 20, 8, -7), (118, 20, 5, 5, 0)): patch_((az, el), w, h, BIG + .012, bend)
    for i in range(v0, len(b.v)):
        t = smoothstep(-.9 * BIG, .7 * BIG, (b.v[i] - BALL).dot(ax)); b.w[i] = {'bubble': 1 - t, 'bubble_top': t}


# ------------------------------------------------------------------ movement
ROT = lambda *a: flo.rot(*a); AB = flo.about


def body(p, f=0.):
    """One pose from a table of numbers: roll about her length, height, squash, face, flippers, tail, mask and bubble."""
    g = lambda k, d=0.: p.get(k, d); w = {'root': Matrix()}; q = g('q'); dz, dx, dy = -2.3 * q, 1.55 * q, 1.25 * q
    # on her back the squash brings the floor side up to her, so she stays on the ground
    down = (1 - cos(radians(g('roll')))) / 2; lift = down * (.40 - 2.3 * q - .10) + g('up')
    W = Matrix.Translation(Z * lift) @ AB(C, ROT(g('rx'), g('roll'), g('rz'))); w['whale'] = W
    def shift(v):
        t = min(1, max(0, (v.z - .2) / 5.4)); low = 1 - .55 * t; return V((dx * v.x / 3.4 * low, dy * (v.y + 1.2) / 4.8 * low, dz * t)) if abs(v.y) < 6.5 else V((0, dy, dz * .5))
    jelly = lambda ph: g('jelly') * sin(f * 1.25 + ph)
    for n, o in (('back', V((0, 0, dz)) / .4), ('belly_L', V((dx, 0, jelly(0))) / .3), ('belly_R', V((-dx, 0, jelly(2.4))) / .3), ('belly_F', V((0, -dy, jelly(1.2))) / .3), ('belly_B', V((0, dy, jelly(3.4))) / .3)): w[n] = W @ Matrix.Translation(o)
    at = lambda n: V(BONES[n][0]); base = lambda n: W @ Matrix.Translation(shift(at(n)))
    w['jaw'] = base('jaw') @ AB(at('jaw'), ROT(g('jaw')))
    for n, s in (('L', 1), ('R', -1)):
        w['cheek_' + n] = base('cheek_' + n) @ Matrix.Translation(V((s * .95, -.5, .12)) * g('puff'))
        w['eye_' + n] = base('eye_' + n) @ AB(at('eye_' + n), ROT(g('ex'), 0, 0)); w['lid_' + n] = base('lid_' + n) @ AB(at('lid_' + n), ROT(g('lid')), (0, 0, 0), 1 - .45 * min(1, max(0, (g('lid') - 45) / 11)) * min(1, max(0, (g('mask') - .8) / .2)))
        w['brow_' + n] = base('brow_' + n) @ AB(at('brow_' + n), ROT(0, -s * g('bt'), 0), (0, 0, g('bz')))
        k = g('fl', 1.) if s > 0 else g('fr', 1.)
        w['flip1_' + n] = base('flip1_' + n) @ AB(at('flip1_' + n), ROT(0, -s * g('arm') * k, -s * g('sweep'))); w['flip2_' + n] = w['flip1_' + n] @ AB(at('flip2_' + n), ROT(0, -s * g('arm2') * k, -s * g('sweep2')))
    w['tail1'] = base('tail1') @ AB(at('tail1'), ROT(g('tail'))); w['tail2'] = w['tail1'] @ AB(at('tail2'), ROT(g('fk') * .5)); w['fluke'] = w['tail2'] @ AB(at('fluke'), ROT(g('fk') * .7))
    w['duck'] = w['tail1'] @ AB(DUCK, Matrix.Rotation(radians(g('duck')), 3, DUCK_AX))
    hole = W @ Matrix.Translation(Z * dz); w['spout'] = hole @ AB(flo.PEG, None, (0, 0, 0), .001); w['spout_top'] = w['spout'].copy(); w['peg'] = hole @ AB(flo.PEG, None, (0, 0, 0), max(.001, g('peg')))
    w['mask'] = base('mask') @ AB(MASK, ROT(0, g('mr'), 0), (0, -.38 * max(0, q), g('mz')), max(.001, g('mask') * (1 + .24 * max(0, q))))      # it stretches with her cheeks
    w['bubble'] = base('mask') @ AB(LIPS, ROT(g('br'), 0, g('bs')), (0, 0, 0), max(.001, g('bubble'))); w['bubble_top'] = w['bubble'] @ Matrix.Translation(-Z * g('bt2') + X * g('bx') + Y * g('by'))
    for i, (x, y, a) in enumerate(flo.STUCK):
        n = 'stuck_%d' % (i + 1); v = at(n); w[n] = W @ Matrix.Translation(shift(v)) @ AB(v, ROT(g('flap') * sin(f * .9 + i * 1.7), g('flap') * cos(f * 1.05 + i), 0), (0, 0, 0), max(.001, g('stuck')))
    return w


NAP = dict(roll=180., q=.30, jaw=-1., lid=56., puff=.12, bz=.04, bt=-7., arm=33., arm2=14., sweep=-12., sweep2=-10., tail=-2., fk=9., duck=180., peg=0., mask=1., bubble=1., stuck=1., ex=0.)


def nap(f):
    """Two seconds of snoring. Breathing in lifts the belly and shrinks the bubble, breathing out blows it up."""
    a = tau * f / 60; i = .5 - .5 * cos(a); p = dict(NAP); s = sin(a)
    p.update(q=.36 - .17 * i, bubble=1.0 - .20 * i + .015 * sin(3 * a), bt2=.10 * sin(2 * a), bx=.10 * sin(2 * a + 1), br=2.5 * s, bs=3 * sin(a + .8), jaw=-1 + 5 * i, puff=.12 + .35 * (1 - i), bz=.04 + .08 * i, bt=-7 + 5 * i, mr=1.2 * s,
             arm=33 - 3 * i, arm2=14 + 5 * sin(a - .7), fk=9 + 6 * sin(a - .9), tail=-2 + 2 * i, flap=2.2, duck=180 + 5 * s, fl=1 + .02 * s)
    return p


def mix(a, b, t):
    """Between two poses, bone by bone, inside her body."""
    out = {}; r = {}
    A, B_ = a['whale'], b['whale']
    def lerp_(m, n): p, q, s = m.decompose(); u, v, w_ = n.decompose(); return Matrix.LocRotScale(p.lerp(u, t), q.slerp(v, t), s.lerp(w_, t))
    W = lerp_(A, B_)
    for n in b: out[n] = W.copy() if n == 'whale' else Matrix() if n == 'root' else W @ lerp_(A.inverted() @ a[n], B_.inverted() @ b[n])
    return out


def full(w):
    """Her old poses do not know the new bones."""
    for n, p in (('mask', MASK), ('bubble', LIPS), ('bubble_top', LIPS)): w[n] = w['whale'] @ AB(p, None, (0, 0, 0), .001)
    w['duck'] = w['tail1'].copy(); return w


def pick(p, T_, f): return {**p, **{k: T_(k, f) for k in T_.k}}


LIE = 100           # the frame of Bouncy_Drop that is frame 1 of the loop
def drop(f):
    """Falls and flops as always, then rolls over, pulls the mask down, yawns and blows the first bubble."""
    if f <= 50:
        w = full(flo.pose(f))
        if f > 44: w['peg'] = w['peg'] @ AB(flo.PEG, None, (0, 0, 0), max(.001, 1 - (f - 44) / 6)); w['spout'] = w['spout'] @ AB(flo.PEG, None, (0, 0, 0), max(.01, 1 - (f - 44) / 6)); w['spout_top'] = w['spout'].copy()
        return w
    n0 = nap(0); K = Track(roll=[(54, 0.), (69, 180., 's')], up=[(57, 0), (63, 2.5, 'out'), (69, 0, 'in'), (72, 0), (76, .35, 'out'), (80, 0, 'in')], q=[(50, 0), (56, .55), (59, -.25, 'out'), (68, -.1), (71, .80, 'out'), (76, .02), (81, .50), (87, .28), (LIE, n0['q'])],
        jaw=[(50, 10), (56, -3), (62, 20), (71, 24), (76, 4), (79, 4), (84, 27, 'out'), (90, 25), (94, -2), (LIE, n0['jaw'])], lid=[(50, -14), (56, 10), (62, -40, 'out'), (72, -44), (76, 0), (79, 56), (LIE, 56.)], ex=[(50, 0), (LIE, 0)],
        puff=[(50, 0), (56, .5), (60, 0), (92, 0), (95, .8), (LIE, n0['puff'])], bz=[(50, .1), (56, -.15), (60, .30), (66, .06), (84, .16), (LIE, n0['bz'])], bt=[(50, 0), (62, -10), (LIE, n0['bt'])],
        arm=[(50, 0), (56, 24), (62, -30, 'out'), (69, 8), (72, 42, 'out'), (77, 12), (84, 20), (92, 34), (LIE, n0['arm'])], arm2=[(50, 0), (57, 10), (63, -25), (72, 30), (78, -12), (86, -20), (93, 12), (LIE, n0['arm2'])], sweep=[(54, 0), (69, -12.), (LIE, -12.)], sweep2=[(54, 0), (69, -10.), (LIE, -10.)],
        tail=[(50, 0), (56, 10), (62, -12), (71, 8), (77, -10), (83, 2), (LIE, n0['tail'])], fk=[(50, 0), (57, 12), (64, -20), (72, 18), (79, -8), (LIE, n0['fk'])], duck=[(56, 0.), (70, 180.), (74, 196., 'out'), (79, 172.), (84, 180.), (LIE, 180.)],
        mask=[(72, 0), (74, .55, 'l'), (76, 1.16, 'l'), (79, .95), (82, 1), (LIE, 1)], mz=[(72, 1.2), (77, -.12, 'in'), (81, 0)], mr=[(72, 14), (77, -5), (82, 0), (LIE, 0)], bubble=[(90, 0), (92, .10, 'l'), (LIE, n0['bubble'], 'out')], peg=[(50, 0), (LIE, 0)], stuck=[(50, 1), (LIE, 1)], flap=[(50, 0), (62, 9), (74, 9), (LIE, 2.2)], jelly=[(68, 0), (71, .22), (84, 0)])
    p = pick(NAP, K, f)
    if f > LIE - 8: k = smoothstep(LIE - 8, LIE, f); m = nap(f - LIE); p = {**p, **{q: p.get(q, 0.) * (1 - k) + m.get(q, 0.) * k for q in set(p) | set(m)}}
    w = body(p, f)
    return mix(full(flo.pose(f)), w, smoothstep(50, 55, f)) if f < 55 else w


def boing(f):
    """Someone landed on her: the belly gives way, throws them up and wobbles out. She sleeps on."""
    n0 = nap(0); K = Track(q=[(0, n0['q']), (3, .92, 'out'), (8, -.18, 'out'), (13, .55), (18, .26), (24, n0['q'])], arm=[(0, n0['arm']), (4, 40), (9, 6, 'out'), (15, 38), (24, n0['arm'])], arm2=[(0, n0['arm2']), (4, 26), (10, -24, 'out'), (16, 24), (24, n0['arm2'])],
        fk=[(0, n0['fk']), (4, 22), (10, -16, 'out'), (16, 16), (24, n0['fk'])], tail=[(0, n0['tail']), (4, 6), (10, -9, 'out'), (24, n0['tail'])], bubble=[(0, n0['bubble']), (3, 1.12, 'out'), (9, .86), (15, 1.05), (24, n0['bubble'])], bt2=[(0, 0), (4, -.30), (9, .38), (14, -.16), (19, .08), (24, 0)],
        jaw=[(0, n0['jaw']), (4, 8, 'out'), (12, 1), (24, n0['jaw'])], puff=[(0, n0['puff']), (3, .9, 'out'), (9, 0), (24, n0['puff'])], bz=[(0, n0['bz']), (5, .14, 'out'), (24, n0['bz'])], jelly=[(0, 0), (3, .20), (18, .05), (24, 0)], flap=[(0, 2.2), (5, 13, 'out'), (24, 2.2)], duck=[(0, 180.), (6, 168.), (12, 190.), (24, 180.)], up=[(0, 0), (5, 0), (9, .45, 'out'), (13, 0, 'in'), (24, 0)])
    return body(pick(n0, K, f), f)


AWAKE = 42          # from here on she crouches and leaves as she always did
def wake(f):
    """The bubble grows, grows and bursts. She sits up with a fright, and leaves."""
    if f >= AWAKE + 5: return full(flo.pose(CROUCH + f - AWAKE))
    n0 = nap(0); K = Track(roll=[(15, 180.), (29, 360., 's')], up=[(17, 0), (22, 2.7, 'out'), (29, 0, 'in'), (33, .3, 'out'), (36, 0, 'in')], q=[(0, n0['q']), (8, .26), (10, .7, 'out'), (13, .2), (16, .65), (19, -.25, 'out'), (28, -.1), (31, .85, 'out'), (35, .05), (39, .2), (AWAKE, 0)],
        bubble=[(0, n0['bubble']), (4, 1.12), (6, 1.08), (9, 1.36, 'in'), (9.9, 1.40), (10, 0)], bt2=[(0, 0), (9, .25), (10, 0)], lid=[(0, 56.), (9, 56), (12, -52, 'out'), (30, -48), (AWAKE, -14)], jaw=[(0, n0['jaw']), (9, -4), (12, 25, 'out'), (24, 22), (30, 6), (AWAKE, 14)],
        puff=[(0, n0['puff']), (9, 1.0), (11, 0)], bz=[(0, n0['bz']), (9, .04), (12, .15, 'out'), (18, .12), (28, .4), (AWAKE, .1)], bt=[(0, n0['bt']), (12, -14), (AWAKE, -4)], mask=[(0, 1), (10, 1), (13, 1.12), (16, .7), (18, 0)], mz=[(10, 0), (14, .9, 'out'), (18, 1.6)], mr=[(0, 0), (10, 0), (18, 25)],
        arm=[(0, n0['arm']), (9, n0['arm']), (13, -28, 'out'), (18, 30), (23, -32), (30, 22), (35, -6), (AWAKE, 36)], arm2=[(0, n0['arm2']), (10, 14), (14, -26), (19, 24), (24, -24), (31, 18), (AWAKE, 20)], sweep=[(0, -12.), (15, -12), (29, 0)], sweep2=[(0, -10.), (15, -10), (29, 0)],
        tail=[(0, n0['tail']), (12, -10), (18, 8), (24, -12), (31, 14), (AWAKE, 0)], fk=[(0, n0['fk']), (13, -18), (19, 14), (25, -20), (32, 18), (AWAKE, 0)], duck=[(0, 180.), (15, 180.), (29, 360.)], flap=[(0, 2.2), (14, 12), (30, 8), (AWAKE, 0)], ex=[(0, 0), (AWAKE, 0)], jelly=[(9, 0), (11, .2), (17, 0), (29, 0), (31, .2), (AWAKE, 0)])
    p = pick(n0, K, f); w = body(p, f)
    return mix(w, full(flo.pose(CROUCH + f - AWAKE)), smoothstep(AWAKE - 3, AWAKE + 5, f)) if f > AWAKE - 3 else w


def build_whale():
    root = empty('BouncyWhale'); arm, ob = load_flo(); arm.parent = root; t = tree_of(ob)
    b = B(); mask(b, t); m = b.make('mask', None, rig=arm, sharp=60); print('OUT mask', tris(m))
    b = B(); bubble(b); s = b.make('BouncyWhale_Bubble', None, rig=arm, sharp=180); print('OUT bubble', tris(s))
    for g in [g for g in m.vertex_groups if g.name != 'mask']: m.vertex_groups.remove(g)
    m.modifiers.clear(); m.data.uv_layers[0].name = ob.data.uv_layers[0].name
    bpy.ops.object.select_all(action='DESELECT'); m.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.join(); ob.parent = arm
    for g in [g for g in s.vertex_groups if g.name not in ('bubble', 'bubble_top')]: s.vertex_groups.remove(g)
    from common import world_clip
    small = ('spout', 'spout_top', 'peg', 'mask', 'bubble', 'bubble_top', 'stuck_1', 'stuck_2', 'stuck_3', 'stuck_4')
    world_clip(arm, BONES, 'Bouncy_Drop', LIE, False, drop, small)
    world_clip(arm, BONES, 'Bouncy_Nap_Loop', 60, True, lambda f: body(nap(f), 0), small)
    world_clip(arm, BONES, 'Bouncy_Boing', 24, False, boing, small)
    world_clip(arm, BONES, 'Bouncy_WakeUp', AWAKE + END - CROUCH, False, wake, small)
    return root
