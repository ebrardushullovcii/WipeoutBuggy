"""The team shirts: one that fits nobody, for each of the six enemies, on the enemy's own skeleton.
python shirts.py            counts triangles and looks for skin that pokes through, in every clip
python shirts.py save       writes team-shirts.blend and .glb
The enemies come from art/surfers/animated and art/more-enemies and are only read. Everything is measured on their full mesh."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion
ART = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = TN
lerp = lambda a, b, t: a + (b - a) * t
smooth = lambda t: t * t * (3 - 2 * t)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))

# body: bones that count as torso. z: hem and the top of the straps. neck: how far the front and the back are cut out below that. off: how far it stands off at the hem and at the neck
# arms: bone, from, to (metres along the bone), extra room, more room at the cuff. flag: bone, foot, tip, size of the flag. print_: height of the lettering, bottom and top
ENEMIES = dict(
    surfer=dict(file='surfers/animated/surfer.blend', body='pelvis spine chest clavicle.L clavicle.R', z=(.67, 1.235), neck=(.09, .03), off=(.055, .022), arms=(('upperarm.L', 'chest', -.05, .20, .022, .05), ('upperarm.R', 'chest', -.05, .20, .022, .05)), flag=('chest', (0, .115, 1.16), (0, .30, 2.42), .62), print_=(.66, 1.27), head=('head', (0, -.02, 1.93), .34), pads=(.150, (.27, -.05, 1.235)), band=('upperarm.L', .15, .10)),
    small=dict(file='more-enemies/small-surfer.blend', body='body leg.L leg.R', z=(.10, .445), neck=(.05, .0), off=(.055, .02), arms=(('arm.L', 'body', -.03, .13, .02, .035), ('arm.R', 'body', -.03, .13, .02, .035)), flag=('body', (0, .13, .40), (0, .42, 1.62), .50), print_=(.09, .50), head=('head', (0, .02, 1.02), .28), pads=(.095, (.185, 0, .43)), band=('arm.L', .13, .085)),
    hunter=dict(file='more-enemies/car-hunter.blend', body='body', tube=1, z=(-.74, .80), neck=(.0, .0), off=(.05, .035), arms=(('thigh.L', 'body', -.02, .26, .03, .05), ('thigh.R', 'body', -.02, .26, .03, .05)), flag=('body', (0, .66, 1.55), (0, 1.02, 3.35), .80), print_=(-.80, .86), head=('rider_head', (0, .25, 2.82), .38), pads=(.27, (.56, -.52, 1.60)), band=('thigh.L', .30, .12)),
    kite=dict(file='more-enemies/kite-surfer.blend', body='hips chest head', z=(1.00, 2.27), neck=(.0, .0), off=(.06, .03), arms=(('arm_1.L', 'chest', -.02, .33, .04, .05), ('arm_1.R', 'chest', -.02, .33, .04, .05)), flag=None, print_=(.98, 2.05), hood=.19, head=('head', (0, 0, 2.28), .38), pads=None, band=None),
    breaker=dict(file='surfers/animated/tower-breaker.blend', body='pelvis spine chest clavicle.L clavicle.R', z=(1.23, 2.02), neck=(.17, .04), off=(.050, .035), arms=(('upperarm.L', 'chest', .02, .33, .03, .035), ('upperarm.R', 'chest', .02, .33, .03, .035)), flag=('chest', (0, .34, 1.80), (0, .62, 3.55), .95), print_=(1.10, 1.97), head=('head', (0, -.12, 2.84), .52), pads=(.36, (.72, -.06, 2.10)), band=('upperarm.L', .27, .29)),
    carrier=dict(file='more-enemies/crowd-carrier.blend', body='base mid top kid_3', z=(1.42, 3.06), neck=(.66, .0), off=(.06, .03), arms=(('arm.L', 'top', .02, .55, .035, .05), ('arm.R', 'top', .02, .55, .035, .05)), flag=('top', (0, .62, 2.75), (0, .98, 5.05), 1.25), print_=(1.34, 3.05), head=('hat', (.03, -.05, 4.0), .60), pads=(.40, (.82, 0, 2.98)), band=('arm.L', .45, .36)))


def load(f, scene_col):
    'the armature and the full mesh of an enemy, standing in rest pose, with its clips'
    with bpy.data.libraries.load(os.path.join(ART, f), link=False) as (a, b): b.objects = [n for n in a.objects if n.endswith('_LOD0')]; b.actions = list(a.actions)
    o = b.objects[0]; arm = o.parent; acts = {x.name.split('.')[0]: x for x in b.actions}
    for q in (arm, o): scene_col.objects.link(q)
    if arm.animation_data: arm.animation_data_clear()
    return arm, o, acts


class Body:
    """Measures an enemy: how far his skin is from the middle, all around"""
    def __init__(s, arm, o, bones, tube):
        me = o.data; gn = [g.name for g in o.vertex_groups]; s.co = [o.matrix_world @ v.co for v in me.vertices]; s.w = [{gn[g.group]: g.weight for g in v.groups if g.weight > .01} for v in me.vertices]; s.main = [max(w, key=w.get) if w else '' for w in s.w]; s.arm = arm; s.o = o; s.tube = tube; s.pts = []
        me.calc_loop_triangles(); s.tris = [t.vertices[:] for t in me.loop_triangles]
        for t in s.tris:
            if sum(s.main[i] in bones for i in t) >= 2:
                a, b, c = (s.co[i] for i in t)
                for i, j in ((1, 0), (0, 1), (0, 0), (.5, .5), (.5, 0), (0, .5), (.33, .33)): s.pts.append(s.flat(a * i + b * j + c * (1 - i - j)))
        s.own = [i for i in range(len(s.co)) if s.main[i] in bones]; s.memo = {}

    def flat(s, p):                                # height along the shirt, and the two directions across: front and +X
        return (p.y, -p.z, p.x) if s.tube else (p.z, -p.y, p.x)

    def solid(s, h, f, x): return V((x, h, -f)) if s.tube else V((x, -f, h))

    def mid(s, h, dh):
        L = [p for p in s.pts if abs(p[0] - h) < dh] or [min(s.pts, key=lambda p: abs(p[0] - h))]; return (max(p[1] for p in L) + min(p[1] for p in L)) / 2

    def far(s, a, h, dh):
        key = (round(a, 3), round(h, 3))
        if key in s.memo: return s.memo[key]
        m = s.mid(h, dh); c, si = cos(a), sin(a); best = 0
        for q, f, x in s.pts:
            if abs(q - h) > dh: continue
            f -= m; along = f * c + x * si; side = abs(x * c - f * si)
            if along > 0 and side < .13 * along + .03: best = max(best, along)
        s.memo[key] = best; return best


def fit(cfg, body, lod):
    'the mesh of a shirt and the weight of each point'
    start(); W = []; z0, z1 = cfg['z']; H_ = z1 - z0; nu, nz = ((28, 9), (16, 5), (10, 3))[lod]; dh = H_ * .10 + .012; tube = body.tube; o0, o1 = cfg['off']; fn, bnk = cfg['neck']; na = 24; nh = 10; R = []
    for j in range(nh + 1):                        # his outline, smoothed, so the cloth hangs over the hollows
        row = [body.far(tau * i / na - pi, z0 + H_ * j / nh, dh) for i in range(na)]
        for _ in range(3): row = [max(row[i], (row[i - 1] + row[(i + 1) % na]) / 2) for i in range(na)]
        R.append(row)
    for j in range(nh - 1, -1, -1): R[j] = [max(r, q * (.0 if tube else .97)) for r, q in zip(R[j], R[j + 1])]            # it falls straight down from his chest
    mids = [body.mid(z0 + H_ * j / nh, dh) for j in range(nh + 1)]

    def bil(a, h):
        y = clamp((h - z0) / H_) * nh; j = min(nh - 1, int(y)); f = y - j; x = ((a + pi) / tau * na) % na; i = int(x); g = x - i; q = lambda jj: R[jj][i % na] * (1 - g) + R[jj][(i + 1) % na] * g
        return q(j) * (1 - f) + q(j + 1) * f, mids[j] * (1 - f) + mids[j + 1] * f

    def top(a): b = abs(a) / pi; return z1 - (fn * (1 - smooth(clamp((b - .10) / .22))) + bnk * smooth(clamp((b - .78) / .2)))

    def surf(u, v, inn=0.):
        a = tau * (u - .5); h = lerp(z0 + H_ * .035 * cos(2 * a + .6), top(a), v); r, m = bil(a, h); k = 1 - v; fold = (.016 * sin(a * 7 + 1) + .010 * sin(a * 11 + v * 4)) * H_ * 1.6 * k ** 1.4; r += lerp(o0, o1, v ** .7) + fold - inn
        return body.solid(h, m + r * cos(a), r * sin(a))
    p0, p1 = cfg['print_']

    def uv(u, v):
        a = tau * (u - .5); h = body.flat(surf(u, v))[0]; y = (h - p0) / (p1 - p0)
        if tube:                                   # a gull: the back of the shirt once on each side, from his chest to his tail
            s = 1 if a > 0 else -1; q = clamp(.5 + s * ((h - p0) / (p1 - p0) - .5)); k = abs(a) / radians(118); return (.5 + .5 * q, k if k < 1 else 1 - (k - 1) * .25)
        return (.25 + .245 * sin(a), y) if abs(a) <= pi / 2 + 1e-6 else (.75 - .245 * sin(a), y)

    def panel(half, nn, flip=False, v0=0., v1=1., nv=nz, m=T['team'], inn=0.):       # front and back get their own points, so the pictures don't run into each other
        lo, hi = ((.25, .75), (.75, 1.25))[half] if not tube else ((0, .5), (.5, 1))[half]
        f = lambda u, v: surf((lerp(lo, hi, u)) % 1.0 if not tube else lerp(lo, hi, u), lerp(v0, v1, v), inn)

        def g(u, v):
            q = lerp(lo, hi, u); q2 = q if q <= 1 else q - 1; e = 1e-4
            return uv(clamp(q if tube else q2, lo + e if tube or half == 0 else 0, hi - e if tube or half == 0 else 1), lerp(v0, v1, v)) if half == 0 or tube else (.75 - .245 * sin(tau * (q2 - .5)), uv(q2, lerp(v0, v1, v))[1])
        grid(f, nn, nv, m, g, flip=flip)
    for half in (0, 1): panel(half, nu // 2)
    if lod == 0:
        for half in (0, 1): panel(half, nu // 2, True, 0, .16, 1, T['dye'], .012 * (1 + H_))
        th = .011 + .008 * H_
        for v in (0, 1): pipe([surf(i / nu, v) for i in range(nu)], th, T['orange'], 5, True)
    if 'hood' in cfg:                              # stuck: his head did not make it through the neck
        e = [surf(i / nu, 1) for i in range(nu)]; c = sum(e, O) / nu; q = [[c + (p - c) * k + Z * (p.z * 0 + d) for p in e] for k, d in ((1, 0), (.86, .055), (.62, .085), (.46, .13))]; join(q, T['dye'], nu, True, False, rep=2)
        if lod == 0: pipe(q[-1], .022, T['orange'], 5, True)
    n_body = len(G.vs); G.cloth = n_body
    for i in range(n_body): W.append(None)
    for bone, parent, a, b, room, flare in cfg['arms']:                                 # sleeves
        B = body.arm.data.bones[bone]; h, t = B.head_local.copy(), B.tail_local.copy(); d = (t - h).normalized(); L = (t - h).length; x, y, _ = frame(d); own = [i for i in range(len(body.co)) if body.w[i].get(bone, 0) > .45]; n = (12, 8, 6)[lod]; k = (4, 2, 1)[lod]; rows = []

        def rr(s, e):
            best = .02
            for i in own:
                q = body.co[i] - h; z = q.dot(d)
                if abs(z - s) < min(.06 + .1 * L, .35 * (b - a)): q -= d * z; along = q.dot(e); best = max(best, along) if q.length and along > .7 * q.length else best
            return best
        for j in range(k + 1):
            s = lerp(a, b, j / k); es = [x * cos(tau * i / n) + y * sin(tau * i / n) for i in range(n)]; r = [rr(max(s, .02), e) for e in es]; r = [max(r[i], (r[i - 1] + r[(i + 1) % n]) / 2, .8 * max(r)) for i in range(n)]; rows.append([h + d * s + e * (q + lerp(room, flare, j / k)) for e, q in zip(es, r)])
        if lod == 0: rows += [[p + (h + d * b - p) * .10 - d * .0 for p in rows[-1]], [p + (h + d * b - p) * .10 - d * (b - a) * .3 for p in rows[-1]]]
        i0 = mark(); join(rows, T['dye'], n, True, False, rep=2); i1 = mark()
        if (rows[1][0] - rows[0][0]).cross(rows[0][1] - rows[0][0]).dot(rows[0][0] - h - d * a) > 0:                    # inside out
            for f in range(len(G.fs)):
                if G.fs[f][0] >= i0: s_ = sum(len(q) for q in G.fs[:f]); m_ = len(G.fs[f]); G.fs[f] = list(G.fs[f])[::-1]; G.uvs[s_:s_ + m_] = G.uvs[s_:s_ + m_][::-1]
        if lod == 0: pipe(rows[k], .010 + .007 * H_, T['orange'], 5, True)
        for i in range(i0, len(G.vs)): s = clamp(((G.vs[i] - h).dot(d) - a) / (b - a) * 1.6); W.append({bone: .55 + .45 * s, parent: .45 - .45 * s} if s < 1 else {bone: 1.})
    for i in range(n_body):                        # cloth goes where the skin under it goes
        p = V(G.vs[i]); near = sorted(((p - body.co[j]).length, j) for j in body.own)[:6]; w = {}
        for d, j in near:
            for b, k in body.w[j].items(): w[b] = w.get(b, 0) + k / (d + .01)
        w = dict(sorted(w.items(), key=lambda q: -q[1])[:4]); s = sum(w.values()); W[i] = {b: k / s for b, k in w.items()}
    if cfg['flag']:
        bone, a, b, sz = cfg['flag']; a, b = V(a), V(b); i0 = mark(); d = (b - a).normalized(); rod(a - d * .06, b, .010 + sz * .010, T['ivory'], (6, 4, 3)[lod]); flagcloth(b - d * sz * .04, d, sz, lod)
        if lod == 0: ball(b + d * .02, .022 + sz * .022, T['gold'], 7, 5)
        W += [{bone: 1.}] * (len(G.vs) - i0)
    return W


def flagcloth(p, d, sz, lod):
    'a small flag, blowing back and a little to the side'
    u_ = (Y * .55 + X * .84).normalized(); f = lambda u, v: p + u_ * sz * u + d * sz * (.62 * (v - 1) - .05 * u) + u_.cross(d).normalized() * sz * .10 * sin(u * 5.2) * u ** .5
    n = ((6, 3), (3, 1), (2, 1))[lod]; grid(f, *n, T['dye']); grid(f, *n, T['dye'], flip=True)


def captain(cfg, body):
    'armband, shoulder pads and the big flag'
    start(); W = []; bone, at, r = cfg['band']; B = body.arm.data.bones[bone]; d = (B.tail_local - B.head_local).normalized(); c = B.head_local + d * at; own = [body.co[i] for i in range(len(body.co)) if body.w[i].get(bone, 0) > .5 and abs((body.co[i] - c).dot(d)) < .05 + r * .3]
    q = [p - c - d * (p - c).dot(d) for p in own]; mid = sum(q, O) / max(1, len(q)); c += mid; r = max(max(((p - mid).length for p in q), default=r) + .055 + .02 * r, r)
    x, y, _ = frame(d); lat(c - d * r * .30, d, [(0, r), (.02, r * 1.08), (r * .30, r * 1.10), (r * .60 - .02, r * 1.08), (r * .60, r)], T['ivory'], 16, False, lambda i, j: T['orange'] if j in (0, 3) else T['ivory']); o_ = V((1 if c.x > 0 else -1, -.55, .1)); o_ = (o_ - d * o_.dot(d)).normalized(); up = Z - d * Z.dot(d); up = (up - o_ * up.dot(o_)).normalized() if up.length > .2 else d.cross(o_).normalized(); slab(c + o_ * r * 1.12, up.cross(o_), up, o_, star(r * .42, r * .19), .012 + r * .05, T['orange']); W += [{bone: 1.}] * len(G.vs)
    r, sp = cfg['pads']; hb = cfg['arms'][0][1]
    for s in (-1, 1):                              # as wide as a door
        i0 = mark(); c = V((s * sp[0], sp[1], sp[2] + r * .30)); ax = V((s * .55, 0, 1)).normalized(); u, v, _ = frame(ax)
        lat(c - ax * r * .30, ax, [(0, r * 1.18), (r * .16, r * 1.22), (r * .5, r * 1.05), (r * .85, r * .62), (r * 1.0, .003)], T['blue'], 14, False, lambda i, j: T['orange'] if j == 0 else T['blue']); lat(c - ax * r * .30, ax, [(r * .02, r * .2), (0, r * 1.18)], T['rub'], 14, False)
        slab(c + ax * r * .62 + V((s, 0, .1)) * r * .30 - Z * 0, Y, ax.cross(Y) * 1, (ax + V((s * .5, 0, 0))).normalized(), star(r * .34, r * .15), r * .10, T['gold']); W += [{hb: 1.}] * (len(G.vs) - i0)
    bone, a, b, sz = cfg['flag']; a, b = V(a), V(b); d = (b - a).normalized(); i0 = mark(); e = b + d * (b - a).length * .62; rod(b - d * .05, e, .012 + sz * .012, T['gold'], 6); flagcloth(e - d * sz * .05, d, sz * 1.55, 0); lat(e, d, [(0, .02), (sz * .10, sz * .09), (sz * .2, .003)], T['gold'], 8, False); W += [{bone: 1.}] * (len(G.vs) - i0)
    return W


def hang(name, W, arm, mats, col):
    'G becomes a skinned mesh on that armature'
    n = len(G.vs); assert n == len(W), (name, n, len(W)); me = finish(name, mats); assert len(me.vertices) == n; o = bpy.data.objects.new(name, me); col.objects.link(o); vg = {}
    for i, w in enumerate(W):
        for b, k in w.items():
            if b not in vg: vg[b] = o.vertex_groups.new(name=b)
            vg[b].add([i], k, 'REPLACE')
    o.parent = arm; m = o.modifiers.new('Armature', 'ARMATURE'); m.object = arm; return o


def ntri(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


def everything(names=None, lods=(0, 1, 2)):
    mats = materials(); out = {}
    for n, cfg in ENEMIES.items():
        if names and n not in names: continue
        col = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(col); arm, o, acts = load(cfg['file'], col); arm.name = 'rig_' + n; arm.data.pose_position = 'REST'; bpy.context.view_layer.update(); b = Body(arm, o, cfg['body'].split(), cfg.get('tube')); e = dict(arm=arm, body=o, acts=acts, col=col, B=b, cfg=cfg)
        for l in lods: e[l] = hang(f'Team_Shirt_{n}_LOD{l}', fit(cfg, b, l), arm, mats, col); e.setdefault('n0', G.cloth)
        if cfg['pads']: e['captain'] = hang(f'Captain_Set_{n}', captain(cfg, b), arm, mats, col)
        arm.data.pose_position = 'POSE'; out[n] = e; print('SHIRT', n, 'triangles', [ntri(e[l]) for l in lods], 'captain', ntri(e['captain']) if 'captain' in e else '-', flush=True)
    return out, mats


def poke(e, step=3):
    'how much skin comes through the cloth, in every clip: share of the covered points, and the deepest'
    arm, o, sh, b = e['arm'], e['body'], e[0], e['B']; dg = bpy.context.evaluated_depsgraph_get; sc = bpy.context.scene; arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
    def tree(): m = sh.evaluated_get(dg()).to_mesh(); m.calc_loop_triangles(); L = [t.vertices[:] for t in m.loop_triangles if max(t.vertices) < e['n0']]; return BVHTree.FromPolygons([v.co.copy() for v in m.vertices], L)
    t = tree(); cov = []
    for i in b.own:                                # points with cloth in front of them in rest pose
        p = b.co[i]; q, n, _, d = t.find_nearest(p)
        if q and d < .30 and (p - q).dot(n) < 0: cov.append(i)
    arm.data.pose_position = 'POSE'; worst = {}
    for c, act in e['acts'].items():
        arm.animation_data_create(); arm.animation_data.action = act
        if act.slots: arm.animation_data.action_slot = act.slots[0]
        bad = 0; deep = 0; n_ = 0
        for f in range(1, int(act.frame_range[1]) + 1, step):
            sc.frame_set(f); m = o.evaluated_get(dg()).to_mesh(); t = tree()
            for i in cov:
                q, n, _, d = t.find_nearest(m.vertices[i].co); n_ += 1; s = (m.vertices[i].co - q).dot(n)
                if s > .008 and d < .3: bad += 1; deep = max(deep, s)
        worst[c] = (round(100 * bad / max(1, n_), 1), round(100 * deep, 1))
    arm.animation_data.action = None; return len(cov), worst



# ───────── loose pieces ─────────
def loose(mats, col):
    'the shrunk shirt, and the one that nearly fits a boss'
    g = globals(); q = {'__name__': 'critters'}; q.update(g); q.update({n: TN[n] for n in NAMES}); exec(compile(open(os.path.join(SRC, 'critters.py'), encoding='utf8').read(), 'critters.py', 'exec'), q); out = {}
    start(); q['bigshirt'](1.0, .92, .22, .17, 8, 4, 4); moved(0, shift(0, 0, .90)); me = finish('Shirt_Shrunk', mats); o = bpy.data.objects.new('Shirt_Shrunk', me); col.objects.link(o); out['Shirt_Shrunk'] = o
    start(); n = 26; tie = [V((sin(a) * 1.10, -cos(a) * 1.10, .10 * cos(a) * -1 + .04 * sin(a * 5))) for a in [tau * i / n for i in range(n)]]; pipe(tie, [.20 + .03 * sin(i * 2.1) for i in range(n)], TN['dye'], 9, True, flat=.8, vrep=6); k = V((0, -1.24, -.12)); ball(k, (.27, .20, .24), TN['dye'], 10, 7)
    for s, l in ((-1, 1.25), (1, .95)): p = [k, k + V((s * .25, -.10, -.22)), k + V((s * .42, -.10, -l * .7)), k + V((s * .52, -.06, -l * 1.1))]; pipe(p, [.12, .17, .22, .27], TN['dye'], 9, flat=.5, vrep=2); e = (p[3] - p[2]).normalized(); ring(p[3], e, .20, .045, TN['orange'], 12, 5)
    i0 = mark(); q['bigshirt'](2.5, 2.7, .02, .12, 16, 9, 5); moved(i0, shift(0, 1.18, .12) @ turn(9, 'X')); me = finish('Shirt_Boss', mats); o = bpy.data.objects.new('Shirt_Boss', me); col.objects.link(o); out['Shirt_Boss'] = o
    return out


# ───────── putting it on, and looking at it ─────────
def K(t, *keys):
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: k = smooth(clamp((t - a) / (b - a))); return u.lerp(v, k) if isinstance(u, V) else u + (v - u) * k
    return keys[-1][1]


def human(big):
    'surfer and breaker share the names of their bones. big: the breaker, who hardly gets into it'
    w = .46 if big else .30
    def on(t):                                     # 0.8 s: arms up, dive in, pull down, there he is
        up = K(t, (0, 0), (.20, 1), (.34, 1), (.60, 0)); hem = K(t, (.30, 0), (.58, 1), (.68, 1), (.8, .55)); wr = K(t, (.18, 0), (.30, 1), (.52, 1), (.62, 0)) * sin(tau * 5 * t); sq = K(t, (0, 0), (.22, .4), (.42, 1), (.60, .2), (.68, -.25), (.8, 0)); duck = K(t, (.12, 0), (.30, 1), (.46, 1), (.58, -.5), (.8, 0)); out = {}
        for s, n in ((-1, 'R'), (1, 'L')):
            down = V((s * .55, -.15, -.85)).lerp(V((s * .62, -.45, -.62)), hem); fo = V((s * .3, -.6, .5)).lerp(V((-s * .15, -.62, -.75)), hem); out['upperarm.' + n] = down.lerp(V((s * .28, -.10, 1)), up); out['forearm.' + n] = fo.lerp(V((-s * .10, -.12, 1)), up); out['hand.' + n] = fo.lerp(V((-s * .2, -.1, 1)), up)
            out['thigh.' + n] = V((s * .30, -.62 * max(0, sq) * .8 - .10, -1)); out['calf.' + n] = V((s * .10, .60 * max(0, sq) * .8 + .06, -1))
        return dict(aim=out, turn=dict(spine=(10 * sq - 6 * hem, 0, 9 * wr), chest=(8 * duck - 6 * hem, 7 * wr, 0), neck=(16 * duck, 0, 0), head=(14 * duck, 10 * wr, 0)), drop=(.13 if big else .10) * max(0, sq))
    def proud(t):                                  # 1.2 s: tug, tug, look down at it, chin up
        tug = max(0, sin(tau * 2.5 * t)) * K(t, (0, 1), (.62, 1), (.72, 0)); look = K(t, (0, 0), (.18, 1), (.66, 1), (.84, -.6), (1.05, -.5), (1.2, 0)); fist = K(t, (.62, 0), (.82, 1), (1.02, 1), (1.2, 0)); out = {}
        for s, n in ((-1, 'R'), (1, 'L')):
            ua = V((s * .70, -.36, -.62)).lerp(V((s * .95, -.05, -.25)), fist); fo = V((-s * .42, -.72 - .25 * tug, -.10 + .25 * tug)).lerp(V((-s * .25, -.25, 1)), fist); out['upperarm.' + n] = ua; out['forearm.' + n] = fo; out['hand.' + n] = fo; out['thigh.' + n] = V((s * .30, -.10, -1)); out['calf.' + n] = V((s * .10, .10, -1))
        return dict(aim=out, turn=dict(spine=(-5 * fist, 0, 0), chest=(-7 * fist - 3 * tug, 5 * sin(tau * 1.25 * t) * look, 0), neck=(16 * look, 0, 0), head=(18 * look, 0, 12 * sin(tau * 1.6 * t) * max(0, look))), drop=0, hop=.10 * max(0, sin(pi * clamp((t - .72) / .26))))
    return on, proud


def small():
    def on(t):
        up = K(t, (0, 0), (.18, 1), (.36, 1), (.60, 0), (.8, 0)); wr = K(t, (.15, 0), (.3, 1), (.5, 1), (.6, 0)) * sin(tau * 5 * t); d = K(t, (0, 0), (.36, 1), (.58, -.5), (.8, 0)); return dict(aim={'arm.' + n: V((s * 1.3, -.3, -.55)).lerp(V((s * .15, 0, 1)), max(up, K(t, (0, 1), (.05, 1), (.6, 0), (.8, 1)))) for s, n in ((-1, 'R'), (1, 'L'))}, turn=dict(body=(8 * d, 10 * wr, 14 * wr), head=(18 * d, 12 * wr, 0)), hop=.09 * K(t, (.5, 0), (.62, 1), (.76, 0)))
    def proud(t):
        w = sin(tau * 2.5 * t); k = K(t, (0, 0), (.15, 1), (1.0, 1), (1.2, 0)); return dict(aim={'arm.' + n: V((s * .15, 0, 1)).lerp(V((s * 1.3, .1, -.25 + .25 * w)), k) for s, n in ((-1, 'R'), (1, 'L'))}, turn=dict(body=(0, 7 * w * k, 0), head=(20 * k * max(0, sin(tau * .8 * t)), -9 * w * k, 0)), hop=.07 * abs(w) * k)
    return on, proud


def hunter():
    def on(t): wr = K(t, (0, 0), (.15, 1), (.55, 1), (.7, 0)) * sin(tau * 5 * t); d = K(t, (0, 0), (.3, 1), (.5, 1), (.62, -.7), (.8, 0)); return dict(aim={}, turn={'body': (4 * d, 6 * wr, 5 * wr), 'neck_1': (-22 * d, 0, 0), 'neck_2': (-20 * d, 0, 8 * wr), 'beak': (24 * d, 0, 8 * wr), 'wing_1.L': (0, -30 * abs(d), 0), 'wing_1.R': (0, 30 * abs(d), 0), 'rider': (0, 9 * wr, 0), 'rider_head': (10 * d, -9 * wr, 0)}, hop=.10 * K(t, (.52, 0), (.62, 1), (.76, 0)))
    def proud(t): w = sin(tau * 2.5 * t); k = K(t, (0, 0), (.2, 1), (1.0, 1), (1.2, 0)); return dict(aim={}, turn={'neck_1': (-20 * k, 0, 24 * k), 'neck_2': (6 * k, 0, 30 * k), 'beak': (10 * k, 0, 32 * k + 5 * w * k), 'jaw': (10 * k * max(0, w), 0, 0), 'wing_1.L': (0, -16 * k - 12 * w * k, 0), 'wing_1.R': (0, 16 * k + 12 * w * k, 0), 'tail': (0, 0, 12 * w * k), 'rider_head': (12 * k, 0, -14 * k)}, hop=.05 * abs(w) * k)
    return on, proud


def carrier():
    def on(t): wr = K(t, (0, 0), (.15, 1), (.55, 1), (.7, 0)) * sin(tau * 5 * t); up = K(t, (0, 0), (.2, 1), (.4, 1), (.62, 0)); d = K(t, (0, 0), (.3, 1), (.62, -.5), (.8, 0)); return dict(aim={}, turn={'base': (0, 3 * wr, 0), 'mid': (3 * d, -5 * wr, 0), 'top': (5 * d, 6 * wr, 5 * wr), 'head': (12 * d, -8 * wr, 0), 'arm.L': (0, -78 * up, 0), 'arm.R': (0, 78 * up, 0), 'kid_4': (0, 9 * wr, 0)}, hop=.12 * K(t, (.5, 0), (.62, 1), (.78, 0)))
    def proud(t): w = sin(tau * 2.5 * t); k = K(t, (0, 0), (.2, 1), (1.0, 1), (1.2, 0)); return dict(aim={}, turn={'mid': (-3 * k, 2 * w * k, 0), 'top': (-5 * k, 3 * w * k, 0), 'head': (18 * k * max(0, sin(tau * .8 * t)), 0, 10 * w * k), 'arm.L': (0, -24 * k - 8 * w * k, 0), 'arm.R': (0, 24 * k + 8 * w * k, 0), 'kid_4': (14 * k, 0, 0), 'kid_3': (-10 * k, 0, 0)}, hop=.05 * abs(w) * k)
    return on, proud


CREW = dict(surfer=human(0), breaker=human(1), small=small(), hunter=hunter(), carrier=carrier())
CLIPS = (('ShirtOn', 24, 'puts it on in 0.8 s. Show Team_Shirt from frame 11 on, the sleeves are up in the air there'), ('ShirtProud', 36, 'tugs at it twice, looks down at it, fists up'))


def posed(arm, q):
    'local matrices of all bones. aim: where a bone points, turn: degrees about X (forward), Y (to the side), Z (left)'
    M = {}; out = {}; tr = lambda a, ax: Matrix.Rotation(radians(a), 4, ax)
    for b in arm.data.bones:
        rest = b.matrix_local; par = M[b.parent.name] @ b.parent.matrix_local.inverted() @ rest if b.parent else rest.copy(); m = par.copy(); h = m.translation.copy()
        if b.name in q['turn']: x, y, z = q['turn'][b.name]; m = shift(h) @ tr(z, 'Z') @ tr(y, 'Y') @ tr(x, 'X') @ shift(-h) @ m
        if b.name in q['aim']: d = (m.to_3x3() @ Y).normalized(); m = shift(h) @ d.rotation_difference(q['aim'][b.name].normalized()).to_matrix().to_4x4() @ shift(-h) @ m
        if b.parent and b.parent.name == 'root' and b.name != 'board': m = shift(0, 0, q.get('hop', 0) - q.get('drop', 0)) @ m
        M[b.name] = m; out[b.name] = par.inverted() @ m
    return out


def act(n, arm):
    'the two new moves as muted NLA tracks'
    for (name, frames, _), f in zip(CLIPS, CREW[n]):
        a = bpy.data.actions.new(f'{n}_{name}'); a.use_fake_user = True; ad = arm.animation_data or arm.animation_data_create(); ad.action = a; last = {}
        for i in range(frames + 1):
            for b, m in posed(arm, f(i / 30)).items():
                pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; l, r_, _ = m.decompose(); r_ = -r_ if b in last and last[b].dot(r_) < 0 else r_; last[b] = r_; pb.location = l; pb.rotation_quaternion = r_; pb.keyframe_insert('location', frame=i + 1); pb.keyframe_insert('rotation_quaternion', frame=i + 1)
        slot = ad.action_slot; ad.action = None; t = ad.nla_tracks.new(); t.name = name; s = t.strips.new(name, 1, a); s.action_slot = slot; t.mute = True
        for pb in arm.pose.bones: pb.matrix_basis = Matrix()


def save():
    import json
    D = os.path.dirname(SRC); E, mats = everything(); col = bpy.data.collections.new('loose'); bpy.context.scene.collection.children.link(col); L = loose(mats, col); J = dict(about='Which bone carries the shrunk shirt, where (rest pose, metres) and how wide it is. rest is the same for the captain set and the team shirt: they hang on the skeleton', shrunk={n: dict(bone=c['head'][0], at=c['head'][1], width=c['head'][2]) for n, c in ENEMIES.items()}, triangles={})
    for n, e in E.items():
        bpy.data.objects.remove(e['body'], do_unlink=True)
        for k in (0, 1, 2, 'captain'):
            if k in e: J['triangles'][e[k].name] = ntri(e[k]); e[k].hide_render = e[k].hide_viewport = k in (1, 2)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    for n, e in E.items():
        if n in CREW: act(n, e['arm'])
    for i, (n, e) in enumerate(E.items()): e['arm'].name = 'rig_' + n
    for k, o in L.items(): J['triangles'][k] = ntri(o)
    J['clips'] = {c: dict(frames=f, fps=30, about=t) for c, f, t in CLIPS}; json.dump(J, open(D + '/team-shirts.json', 'w'), indent=1); bpy.ops.outliner.orphans_purge(do_recursive=True)
    for o in bpy.data.objects: o.hide_viewport = False
    bpy.ops.export_scene.gltf(filepath=D + '/team-shirts.glb', export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=True, use_visible=False)
    for i in bpy.data.images:                      # the pictures are shared with the tower
        if i.packed_file: i.filepath = '//source/' + i.name.split('.')[0] + '.png'; i.unpack(method='REMOVE')
    for o in bpy.data.objects: o.hide_viewport = '_LOD1' in o.name or '_LOD2' in o.name
    bpy.ops.wm.save_as_mainfile(filepath=D + '/team-shirts.blend', compress=True); print('SAVED', J['triangles'])


if __name__ == '__main__':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    if 'save' in sys.argv: save(); sys.exit()
    names = [a for a in sys.argv[1:] if a in ENEMIES]
    E, mats = everything(names)
    for n, e in E.items(): print('POKE', n, 'covered points, then % and cm:', *poke(e), flush=True)
