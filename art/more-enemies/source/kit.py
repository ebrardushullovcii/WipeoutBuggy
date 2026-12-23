"""Shared kit for the four enemies: lofted shapes with bones and UVs built in, paint, baking, clips, export.
Metres, Z up, facing -Y, so .L is +X. Works on the Mac (Metal) and the PC (OptiX)."""
import bpy, math, os, sys, random, time
import numpy as np
from math import pi, tau, sin, cos, radians, degrees, sqrt, atan2, hypot
from mathutils import Vector as V, Matrix, Euler, Quaternion

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.dirname(ROOT)
MAPS = os.path.join(ROOT, 'source', 'maps')
WORK = os.path.join(ROOT, 'work')
os.makedirs(WORK, exist_ok=True)
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
I3 = Matrix.Identity(3)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.render.fps = 30
    return s


def rgb(h):
    h = h.lstrip('#'); out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255; out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return tuple(out) + (1,)


def rot(rx=0, ry=0, rz=0): return Euler((radians(rx), radians(ry), radians(rz))).to_matrix()
def at(p, R=None, s=1): return Matrix.Translation(V(p)) @ (R or I3).to_4x4() @ Matrix.Diagonal((*((s,) * 3 if isinstance(s, (int, float)) else s), 1))
def lerp(a, b, t): return a + (b - a) * t
def mixw(a, b, t): return {a: 1 - t, b: t}


def curve(pts, n=4):
    """Catmull-Rom through points of any dimension."""
    P = [np.array(p, float) for p in pts]; L = len(P); out = []
    for i in range(L - 1):
        a, b, c, d = [P[min(max(j, 0), L - 1)] for j in (i - 1, i, i + 1, i + 2)]
        for t in np.arange(n) / n: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(float(x) for x in p) for p in out + [P[-1]]]


# ---------------------------------------------------------------- shapes
class Mesh:
    """Every piece is a loft. Each corner gets a real-size UV island ('UV') and an art coordinate ('Art'):
    u runs around the piece with 0.5 at the front (-v side), v runs along it. Set .bone, .M and .tx (texel share) first."""

    def __init__(s):
        s.v, s.f, s.mi, s.uv, s.art, s.w, s.flat, s.mats = [], [], [], [], [], [], [], []
        s.bone = 'root'; s.M = Matrix(); s.tx = 1; s.count = {}; s.part = '?'

    def vert(s, p, w=None):
        s.v.append(s.M @ V(p)); w = w if w is not None else s.bone; s.w.append(w if isinstance(w, dict) else {w: 1}); return len(s.v) - 1

    def face(s, idx, m, uv, art, flat=False):
        if m not in s.mats: s.mats.append(m)
        s.f.append(tuple(idx)); s.mi.append(s.mats.index(m)); s.uv.append([(a * s.tx, b * s.tx) for a, b in uv]); s.art.append(art); s.flat.append(flat)
        s.count[s.part] = s.count.get(s.part, 0) + len(idx) - 2

    def loft(s, rows, m, n=12, cap=3, k=1, w=None, art=None, vs=None, fn=None, closed=False):
        """rows of (centre, u, v). cap: 1 start, 2 end, 3 both. k<1 is boxier (or one k per row). w: one weight per row.
        m may be a list, one material per span. art(point, j/n, middle of this face) replaces the art coordinate. fn(point, row) moves vertices."""
        pw = lambda a, e: math.copysign(abs(a) ** e, a); R = []; L0 = len(s.f)
        for i, (c, u, v) in enumerate(rows):
            c, u, v = V(c), V(u), V(v); kk = k[i] if isinstance(k, (list, tuple)) else k; ww = w[i] if w else None
            q = [c] if u.length < 1e-5 else [c + u * pw(sin(tau * j / n - pi), kk) - v * pw(cos(tau * j / n - pi), kk) for j in range(n)]
            if fn: q = [V(fn(p, i)) for p in q]
            R.append(([s.vert(p, ww) for p in q], q))
        if closed: R.append(R[0])
        N = len(R); per = [sum((q[j] - q[j - 1]).length for j in range(len(q))) if len(q) > 1 else 0 for _, q in R]; pm = max(per)
        along = [0]
        for (_, a), (_, b) in zip(R[:-1], R[1:]): along.append(along[-1] + sum((b[j % len(b)] - a[j % len(a)]).length for j in range(n)) / n)
        T = max(along[-1], 1e-6); vs = vs or [a / T for a in along]
        def corner(i, j, mid):
            ids, q = R[i]; jj = j % len(ids); wd = max(per[i], pm * .3)
            if len(ids) == 1: return ids[0], (0, along[i]), (art(q[0], .5, mid) if art else (.5, vs[i]))
            return ids[jj], ((j / n - .5) * wd, along[i]), (art(q[jj], j / n, mid) if art else (j / n, vs[i]))
        for i in range(N - 1):
            mm = m[i] if isinstance(m, list) else m
            for j in range(n):
                c_ = (j + .5) / n; q = [corner(i, j, c_), corner(i, j + 1, c_), corner(i + 1, j + 1, c_), corner(i + 1, j, c_)]; seen = []; q = [c for c in q if not (c[0] in seen or seen.append(c[0]))]
                if len(q) < 3: continue
                if len(R[i][0]) == 1 or len(R[i + 1][0]) == 1:       # centre the art on each pole triangle
                    mid = (j + .5) / n; q = [(a, ((mid - .5) * pm * .3, b[1]) if len(R[i][0] if a in R[i][0] else R[i + 1][0]) == 1 else b, (mid, c[1]) if not art and len(R[i][0] if a in R[i][0] else R[i + 1][0]) == 1 else c) for a, b, c in q]
                s.face([c[0] for c in q], mm, [c[1] for c in q], [c[2] for c in q])
        if not closed:
            for e, bit in ((0, 1), (N - 1, 2)):
                ids, q = R[e]
                if len(ids) > 1 and cap & bit:
                    c, u, v = [V(a) for a in rows[e]]; uu, vv = u.normalized(), v.normalized(); mm = m[min(e, N - 2)] if isinstance(m, list) else m
                    uv = [((p - c).dot(uu), (p - c).dot(vv)) for p in q]; o = list(range(n)) if e else list(range(n))[::-1]
                    s.face([ids[j] for j in o], mm, [uv[j] for j in o], [art(q[j], j / n, .5) if art else (j / n, vs[e]) for j in o])
        # turn the piece outwards
        o = s.v[R[0][0][0]]; vol = 0
        for q in s.f[L0:]:
            for i in range(1, len(q) - 1): vol += (s.v[q[0]] - o).dot((s.v[q[i]] - o).cross(s.v[q[i + 1]] - o))
        if vol < 0:
            for i in range(L0, len(s.f)): s.f[i] = s.f[i][::-1]; s.uv[i] = s.uv[i][::-1]; s.art[i] = s.art[i][::-1]
        return s

    def body(s, rows, m, n=12, **k):
        """Upright shape: rows of (z, half width, half depth, centre y, centre x)."""
        return s.loft([((r[4] if len(r) > 4 else 0, r[3] if len(r) > 3 else 0, r[0]), X * r[1], Y * r[2]) for r in rows], m, n, **k)

    def tube(s, pts, r, m, n=8, axis=None, sub=0, closed=False, w=None, **k):
        """Radius per point, or (across axis, other way). sub smooths the path and radii."""
        pts = [tuple(p) for p in pts]; r = [r] * len(pts) if isinstance(r, (int, float, tuple)) else r; r = [a if isinstance(a, tuple) else (a, a) for a in r]
        if sub:
            q = curve([(*p, *a) for p, a in zip(pts, r)], sub); pts, r = [a[:3] for a in q], [(max(a[3], 0), max(a[4], 0)) for a in q]
            if w: w = [blend(w, i / sub) for i in range(len(pts))]
        P = [V(p) for p in pts]; L = len(P); rows = []; u = None
        for i, p in enumerate(P):
            a, b = (P[i - 1], P[(i + 1) % L]) if closed else (P[max(i - 1, 0)], P[min(i + 1, L - 1)]); d = (b - a).normalized()
            if u is None: u = V(axis) if axis is not None else (X if abs(d.x) < .8 else Y)
            v = d.cross(u).normalized(); u = v.cross(d).normalized(); rows.append((p, u * r[i][0], v * r[i][1]))
        return s.loft(rows, m, n, closed=closed, w=w, **k)

    def ball(s, c, r, m, n=12, l=7, R=None, k=1, **kw):
        r = (r,) * 3 if isinstance(r, (int, float)) else r; R = R or I3; a, b, h = [R.col[i] * v for i, v in enumerate(r)]; pw = lambda q, e: math.copysign(abs(q) ** e, q); rows = []
        for i in range(l + 1):
            t = pi * i / l - pi / 2; q = 0 if i in (0, l) else pw(cos(t), k); rows.append((V(c) + h * pw(sin(t), k), a * q, b * q))
        return s.loft(rows, m, n, k=k, **kw)

    def lathe(s, c, axis, prof, m, n=16, **k):
        """prof: (distance along axis, radius)."""
        d = V(axis).normalized(); u = X if abs(d.x) < .8 else Y; v = d.cross(u).normalized(); u = v.cross(d)
        return s.loft([(V(c) + d * a, u * r, v * r) for a, r in prof], m, n, **k)

    def plate(s, pts, th, m, R=None, c=(0, 0, 0), puff=0, side=None, w=None, inset=.9):
        """Flat outline (local x, z) pushed out to thickness th along local -y, with a soft edge. puff raises the middle."""
        R = R or I3; c = V(c); n = len(pts); mid = V((sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n)); L0 = len(s.f); xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
        W, H = max(xs) - min(xs), max(zs) - min(zs); a = lambda p: ((p[0] - min(xs)) / W, (p[1] - min(zs)) / H); ring = []
        for y, k in ((-th / 2, inset), (0, 1), (th / 2, inset)):
            ring.append([])
            for p in pts: q = mid + (V(p) - mid) * k; ring[-1].append((s.vert(c + R @ V((q.x, y, q.y)), w(V((q.x, y, q.y))) if callable(w) else w), tuple(q), a(q)))
        front = (s.vert(c + R @ V((mid.x, -th / 2 - puff, mid.y)), w(V((mid.x, 0, mid.y))) if callable(w) else w), tuple(mid), a(mid)); back = (s.vert(c + R @ V((mid.x, th / 2 + puff, mid.y)), w(V((mid.x, 0, mid.y))) if callable(w) else w), tuple(mid), a(mid))
        area = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(n)); f = 1 if area > 0 else -1; f *= 1 if s.M.determinant() * R.determinant() > 0 else -1
        def put(q, off, mm): q = q[::f]; s.face([a[0] for a in q], mm, [(a[1][0] + off, a[1][1]) for a in q], [a[2] for a in q])
        for i in range(n):
            j = (i + 1) % n; put([front, ring[0][i], ring[0][j]], 0, m); put([ring[0][i], ring[1][i], ring[1][j], ring[0][j]], 0, side or m)
            put([ring[1][i], ring[2][i], ring[2][j], ring[1][j]], W * 1.3, side or m); put([back, ring[2][j], ring[2][i]], W * 1.3, m)
        return s

    def tris(s): return sum(len(f) - 2 for f in s.f)

    def build(s, name, bones=None):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update()
        for m in s.mats: me.materials.append(m.finish() if isinstance(m, Paint) else m)
        me.polygons.foreach_set('material_index', s.mi); me.polygons.foreach_set('use_smooth', [True] * len(s.f))
        for layer, data in (('UV', s.uv), ('Art', s.art)): me.uv_layers.new(name=layer).data.foreach_set('uv', [c for f in data for p in f for c in p])
        me.uv_layers.active_index = 0; ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        G = {}
        for i, w in enumerate(s.w):
            t = sum(w.values())
            for b, a in w.items():
                if a <= 0: continue
                if b not in G: G[b] = ob.vertex_groups.new(name=b)
                G[b].add([i], a / t, 'REPLACE')
        if bones: assert not set(G) - set(bones), set(G) - set(bones)
        assert not me.validate(verbose=True), name
        me.set_sharp_from_angle(angle=radians(58))
        print('MESH', name, s.tris(), 'tris', {k: v for k, v in sorted(s.count.items(), key=lambda a: -a[1])}, flush=True)
        return ob


def blend(w, t):
    """Weight list sampled between rows."""
    i = min(int(t), len(w) - 1); j = min(i + 1, len(w) - 1); f = t - i; out = {}
    for q, a in ((w[i], 1 - f), (w[j], f)):
        for b, x in (q if isinstance(q, dict) else {q: 1}).items(): out[b] = out.get(b, 0) + x * a
    return {b: x for b, x in out.items() if x > .001}


# ---------------------------------------------------------------- paint
class Paint:
    """Hand-painted look that previews as it is and bakes to one atlas.
    art: picture in source/maps laid over the colour through the Art coordinates. cloth: repeating picture projected from all sides."""

    def __init__(s, name, color, rough=.5, metal=0, wear=.35, grain=1, ao=.75, art=None, cloth=None, cloth_size=.6, shade=None, spec=None):
        s.__dict__.update(name=name, color=color, rough=rough, metal=metal, wear=wear, grain=grain, ao=ao, art=art, cloth=cloth, cloth_size=cloth_size, shade=shade); s.m = None

    flat = False     # plain colours for outline checks

    def finish(s):
        if s.m: return s.m
        s.m = m = bpy.data.materials.new(s.name); m.use_nodes = True; m.diffuse_color = rgb(s.color); m.roughness = s.rough
        if Paint.flat: return m
        nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
        def math_(op, a, b=None, c=None, clamp=False):
            q = N('ShaderNodeMath'); q.operation = op; q.use_clamp = clamp
            for i, v in enumerate((a, b, c)):
                if isinstance(v, (int, float)): q.inputs[i].default_value = v
                elif v is not None: L(v, q.inputs[i])
            return q.outputs[0]
        def mix(f, a, b, mode='MIX'):
            q = N('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = mode
            for i, v in zip((0, 6, 7), (f, a, b)):
                if isinstance(v, (int, float, tuple)): q.inputs[i].default_value = v
                else: L(v, q.inputs[i])
            return q.outputs[2]
        geo = N('ShaderNodeNewGeometry'); pos = geo.outputs['Position']; c = N('ShaderNodeRGB'); c.name = 'BASE'; c.outputs[0].default_value = rgb(s.color); c = c.outputs[0]
        def noise(scale, detail=4):
            q = N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = detail; L(pos, q.inputs['Vector']); return q.outputs[0]
        img = lambda n: bpy.data.images.get(n + '.png') or bpy.data.images.load(os.path.join(MAPS, n + '.png'))
        if s.cloth:
            mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / s.cloth_size,) * 3; L(pos, mp.inputs[0]); t = N('ShaderNodeTexImage'); t.image = img(s.cloth); t.projection = 'BOX'; t.projection_blend = .2; L(mp.outputs[0], t.inputs[0]); c = mix(t.outputs[1], c, t.outputs[0])
        if s.shade:      # (low z, high z, colour, strength)
            sp = N('ShaderNodeSeparateXYZ'); L(pos, sp.inputs[0]); r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = s.shade[0], s.shade[1], s.shade[3] if len(s.shade) > 3 else .7, 0; L(sp.outputs[2], r.inputs[0]); c = mix(r.outputs[0], c, rgb(s.shade[2]))
        h = N('ShaderNodeHueSaturation'); nz = noise(3.2); L(math_('MULTIPLY_ADD', nz, .5 * s.grain, 1 - .25 * s.grain), h.inputs['Value']); L(math_('MULTIPLY_ADD', nz, .04 * s.grain, .5 - .02 * s.grain), h.inputs['Hue']); L(c, h.inputs['Color']); c = h.outputs[0]
        fine = noise(38, 3); c = mix(1, c, math_('MULTIPLY_ADD', fine, .24 * s.grain, 1 - .12 * s.grain), 'MULTIPLY')
        if s.art:
            uv = N('ShaderNodeUVMap'); uv.uv_map = 'Art'; t = N('ShaderNodeTexImage'); t.name = 'ART'; t.image = img(s.art); t.extension = 'REPEAT' if s.art == 'undies' else 'EXTEND'; L(uv.outputs[0], t.inputs[0]); c = mix(t.outputs[1], c, t.outputs[0])
        r = math_('MULTIPLY_ADD', noise(14), .2, s.rough - .1)
        if s.wear:
            b = N('ShaderNodeBevel'); b.samples = 6; b.inputs[0].default_value = .02; d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(b.outputs[0], d.inputs[0]); L(geo.outputs['Normal'], d.inputs[1])
            e = math_('MULTIPLY', math_('MULTIPLY', math_('SUBTRACT', 1, d.outputs['Value']), 5), math_('MULTIPLY_ADD', noise(22, 6), 2.4, -.7), clamp=True); e = math_('MULTIPLY', e, s.wear, clamp=True)
            c = mix(e, c, mix(.55, c, (1, .92, .76, 1))); r = math_('ADD', r, math_('MULTIPLY', e, .15), clamp=True)
        if s.ao:
            a = N('ShaderNodeAmbientOcclusion'); a.samples = 8; a.only_local = True; a.inputs['Distance'].default_value = .28
            c = mix(math_('MULTIPLY', math_('POWER', math_('SUBTRACT', 1, a.outputs['AO']), 1.2), s.ao, clamp=True), c, mix(1, c, (.36, .2, .3, 1), 'MULTIPLY'))
        p = N('ShaderNodeBsdfPrincipled'); L(c, p.inputs['Base Color']); L(r, p.inputs['Roughness']); p.inputs['Metallic'].default_value = s.metal; p.name = 'SHADE'
        e1 = N('ShaderNodeEmission'); L(c, e1.inputs[0]); e1.name = 'COLOR'; cb = N('ShaderNodeCombineColor'); cb.inputs[0].default_value = 1; L(r, cb.inputs[1]); cb.inputs[2].default_value = s.metal
        e2 = N('ShaderNodeEmission'); L(cb.outputs[0], e2.inputs[0]); e2.name = 'ORM'; o = N('ShaderNodeOutputMaterial'); o.name = 'OUT'; L(p.outputs[0], o.inputs[0])
        return m


# ---------------------------------------------------------------- render devices
def gpu(s, samples):
    s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; s.cycles.samples = samples; s.cycles.device = 'CPU'
    for kind in (('METAL',) if sys.platform == 'darwin' else ('OPTIX', 'CUDA', 'HIP')):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices(); on = [d for d in p.devices if d.type == kind]
        if on:
            for d in p.devices: d.use = d.type == kind
            s.cycles.device = 'GPU'; return
    s.render.threads_mode = 'FIXED'; s.render.threads = 3


def pack(ob, margin):
    bpy.context.view_layer.objects.active = ob; ob.select_set(True); ob.data.uv_layers.active_index = 0
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=margin, shape_method='CONCAVE', scale=True); bpy.ops.object.mode_set(mode='OBJECT')


def bake(ob, name, size, samples=16, looks=None):
    """One colour and one roughness/metal picture. looks: {suffix: function that recolours} bakes extra colour pictures."""
    s = bpy.context.scene; gpu(s, samples); s.cycles.use_denoising = False; pack(ob, 3.5 / size); mats = [m for m in ob.data.materials]; out = {}
    hidden = [o for o in s.objects if o.type == 'MESH' and o is not ob]
    for o in hidden: o.hide_render = True
    for o in s.objects: o.select_set(o is ob)
    jobs = [('color', 'COLOR', None), ('orm', 'ORM', None)] + [('color-' + k, 'COLOR', f) for k, f in (looks or {}).items()]
    for tag, node, fn in jobs:
        px = size if tag != 'orm' else size // 2; im = bpy.data.images.new('%s-%s' % (name, tag), px, px, alpha=False)
        if tag == 'orm': im.colorspace_settings.name = 'Non-Color'
        if fn: fn()
        for m in mats:
            nt = m.node_tree; t = nt.nodes.get('TARGET') or nt.nodes.new('ShaderNodeTexImage'); t.name = 'TARGET'; t.image = im; nt.nodes.active = t; nt.links.new(nt.nodes[node].outputs[0], nt.nodes['OUT'].inputs[0])
        for dev in (s.cycles.device, 'CPU'):      # a busy GPU can fail silently and leave the picture black
            s.cycles.device = dev
            try: bpy.ops.object.bake(type='EMIT', margin=8, use_clear=False)
            except RuntimeError as e: print('GPU gave up, trying the CPU'); continue
            px_ = np.empty(px * px * 4, np.float32); im.pixels.foreach_get(px_); ok = [bool((px_.reshape(-1, 4)[:, :3].max(1) > .01).mean() > .45)]
            print('FILLED', tag, dev, ok[0], flush=True)
            if ok[0]: break
        assert ok[0], 'empty bake'; s.cycles.device = 'GPU'
        im.filepath_raw = os.path.join(MAPS, im.name + '.png'); im.file_format = 'PNG'; im.save(); im.pack(); out[tag] = im; print('BAKED', im.name, flush=True)
    for o in hidden: o.hide_render = False
    made = [atlas(name + ('' if t == 'color' else t[5:]), out[t], out['orm']) for t in out if t != 'orm']
    ob.data.materials.clear(); ob.data.materials.append(made[0]); ob.data.polygons.foreach_set('material_index', [0] * len(ob.data.polygons)); ob.data.uv_layers.remove(ob.data.uv_layers['Art'])
    for m in mats: bpy.data.materials.remove(m)
    for i in list(bpy.data.images):
        if not i.users: bpy.data.images.remove(i)
    return made


def atlas(name, color, orm):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeTexImage'); a.image = color; a.location = (-700, 300); nt.links.new(a.outputs[0], p.inputs['Base Color'])
    b = nt.nodes.new('ShaderNodeTexImage'); b.image = orm; b.location = (-900, -50); sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-500, -50); nt.links.new(b.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], p.inputs['Roughness']); nt.links.new(sp.outputs[2], p.inputs['Metallic']); m.use_fake_user = True; return m


# ---------------------------------------------------------------- skeleton and clips
def skeleton(name, bones):
    """bones: {name: (head, tail, parent)}"""
    d = bpy.data.armatures.new(name); a = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(a); bpy.context.view_layer.objects.active = a
    for o in bpy.context.scene.objects: o.select_set(o is a)
    bpy.ops.object.mode_set(mode='EDIT')
    for n, (h, t, p) in bones.items(): b = d.edit_bones.new(n); b.head, b.tail = V(h), V(t); b.parent = d.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); d.display_type = 'STICK'; a['forward'] = '-Y'; a['scale'] = '1 unit = 1 m'; return a


def bind(ob, arm): m = ob.modifiers.new('Rig', 'ARMATURE'); m.object = arm; ob.parent = arm


def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def over(t, k=1.9): t = min(1, max(0, t)) - 1; return t * t * ((k + 1) * t + k) + 1
def bump(t, a, b): return sin(pi * (t - a) / (b - a)) if a < t < b else 0


def track(f, *q):
    """Value at frame f from (frame, value, easing) keys. Easing: s smooth, l linear, in, out, o overshoot."""
    if f <= q[0][0]: return V(q[0][1]) if isinstance(q[0][1], tuple) else q[0][1]
    for a, b in zip(q[:-1], q[1:]):
        if f <= b[0]:
            t = (f - a[0]) / (b[0] - a[0]); t = {'s': ease, 'l': lambda t: t, 'in': lambda t: t * t, 'out': lambda t: 1 - (1 - t) ** 2, 'o': over}[b[2] if len(b) > 2 else 's'](t)
            return V(a[1]) * (1 - t) + V(b[1]) * t if isinstance(a[1], tuple) else a[1] * (1 - t) + b[1] * t
    return V(q[-1][1]) if isinstance(q[-1][1], tuple) else q[-1][1]


def frame3(d, p): d = V(d).normalized(); p = V(p); p = (p - d * d.dot(p)).normalized(); return Matrix((d, p, d.cross(p))).transposed()


class Pose:
    """Bones turn about their heads in world axes as seen at rest, and carry their children."""
    def __init__(s, bones): s.B = bones; s.L = {}; s.scale = {}

    def set(s, b, x=0, y=0, z=0, off=(0, 0, 0), sc=1, R=None):
        h = V(s.B[b][0]); s.L[b] = Matrix.Translation(h + V(off)) @ (R or rot(x, y, z)).to_4x4() @ Matrix.Scale(sc, 4) @ Matrix.Translation(-h); s.scale[b] = sc; return s

    def world(s, b):
        if b is None: return Matrix()
        return s.world(s.B[b][2]) @ s.L.get(b, Matrix())

    def pos(s, b, p=None): return s.world(b) @ V(p if p is not None else s.B[b][0])

    def place(s, b, M):
        """Set where a bone ends up in the world, as a move from its rest place, whatever its parent does."""
        s.L[b] = s.world(s.B[b][2]).inverted() @ M; return s

    def reach(s, up, lo, end, target, pole, R=None):
        """Bend two bones so the end bone's head lands on target. pole: where the knee points. R: world turn of the end bone from rest."""
        a, b, c = [V(s.B[n][0]) for n in (up, lo, end)]; W = s.world(s.B[up][2]); A = W @ a; T = V(target); d = T - A; k = W.to_scale().x; l1, l2 = (b - a).length * k, (c - b).length * k; L = min(d.length, (l1 + l2) * .998); L = max(L, abs(l1 - l2) + .001); d.normalize(); T = A + d * L
        p = V(pole); p = (p - d * d.dot(p)).normalized(); ca = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); K = A + d * l1 * ca + p * l1 * sqrt(max(0, 1 - ca * ca)); r0 = (c - a).normalized(); bend = (b - a) - r0 * r0.dot(b - a)
        if bend.length < 1e-4: bend = V(pole)
        R1 = frame3(K - A, p) @ frame3(b - a, bend).transposed(); R2 = frame3(T - K, p) @ frame3(c - b, bend).transposed(); S = Matrix.Scale(k, 4)
        W1 = Matrix.Translation(A) @ R1.to_4x4() @ S @ Matrix.Translation(-a); W2 = Matrix.Translation(K) @ R2.to_4x4() @ S @ Matrix.Translation(-b); s.L[up] = W.inverted() @ W1; s.L[lo] = W1.inverted() @ W2
        if R is not None: s.L[end] = W2.inverted() @ (Matrix.Translation(T) @ R.to_4x4() @ S @ Matrix.Translation(-c))
        return s


SKIN = {}


def skin_from(ob):
    """Remember the mesh, so clips can keep it out of the ground."""
    me = ob.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = np.c_[v.reshape(-1, 3), np.ones(len(me.vertices))]; names = [g.name for g in ob.vertex_groups]; W = np.zeros((len(v), len(names)))
    for q in me.vertices:
        for g in q.groups: W[q.index, g.group] = g.weight
    SKIN.update(v=v, W=W / W.sum(1, keepdims=True), names=names)


def lowest(p, skip=()):
    z = sum(SKIN['W'][:, i] * (SKIN['v'] @ np.array(p.world(n))[2]) for i, n in enumerate(SKIN['names'])); hide = [i for i, n in enumerate(SKIN['names']) if n in skip]
    return float(z[SKIN['W'][:, hide].sum(1) < .01].min()) if hide else float(z.min())


def clip(arm, name, frames, loop, setter, markers=None, floor=True, skip=()):
    """setter(frame from 0) returns a Pose. Clips live as muted NLA tracks, 30 fps, frame 1 is the first.
    floor lifts the whole pose when anything would sink into the ground (except bones in skip)."""
    act = bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action = act; last = {}; P = [setter(f % frames if loop else f) for f in range(frames + 1)]
    if floor and SKIN:
        for p in P:
            z = lowest(p, skip)
            if z < 0:
                for b, q in p.B.items():
                    if q[2] == 'root' and b not in skip: p.L[b] = Matrix.Translation((0, 0, -z)) @ p.L.get(b, Matrix())
    sized = {b for p in P for b, k in p.scale.items() if abs(k - 1) > 1e-6}
    for f, p in enumerate(P):
        for pb in arm.pose.bones:
            B = pb.bone.matrix_local; M = B.inverted() @ p.L.get(pb.name, Matrix()) @ B; q = M.to_quaternion()
            if pb.name in last and last[pb.name].dot(q) < 0: q.negate()
            last[pb.name] = q; pb.rotation_mode = 'QUATERNION'; pb.location = M.to_translation(); pb.rotation_quaternion = q; pb.scale = (p.scale.get(pb.name, 1),) * 3
            for c in ('location', 'rotation_quaternion') + (('scale',) if pb.name in sized else ()): pb.keyframe_insert(c, frame=f + 1, group=pb.name)
    act.use_fake_user = True; act.use_cyclic = loop; act.frame_range = (1, frames + 1); act.use_frame_range = True
    for f, n in (markers or {}).items(): m = act.pose_markers.new(n); m.frame = f + 1
    arm.animation_data.action = None; t = arm.animation_data.nla_tracks.new(); t.name = name; q = t.strips.new(name, 1, act); q.name = name; t.mute = True
    for pb in arm.pose.bones: pb.matrix_basis = Matrix()
    print('CLIP', name, frames, 'loop' if loop else '', flush=True)


def use(arm, name, frame):
    """Show a clip at a frame counted from 1."""
    arm.animation_data.action = None
    for t in arm.animation_data.nla_tracks: t.mute = t.name != name
    arm.update_tag(); bpy.context.scene.frame_set(int(frame), subframe=frame % 1); bpy.context.view_layer.update()


def tri_count(ob): return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def simpler(ob, name, tris):
    """Distance version: same UVs, picture and bones, fewer triangles."""
    o = ob.copy(); o.data = ob.data.copy(); o.name = o.data.name = name; bpy.context.scene.collection.objects.link(o); mods = [m for m in o.modifiers]
    for m in mods: o.modifiers.remove(m)
    bpy.context.view_layer.objects.active = o
    for q in bpy.context.scene.objects: q.select_set(q is o)
    for _ in range(4):
        n = tri_count(o)
        if n <= tris * 1.02: break
        d = o.modifiers.new('D', 'DECIMATE'); d.ratio = tris / n; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='D')
    o.data.validate(); bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False); print('LOD', name, tri_count(o), flush=True); return o


# ---------------------------------------------------------------- quick looks without heat
def look(path, loc, target, lens=50, size=(1000, 700), color='MATERIAL', ortho=0, bg=(.62, .78, .9)):
    """Workbench picture: near instant, no Cycles."""
    s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = color; sh.show_cavity = color == 'MATERIAL'; sh.cavity_type = 'BOTH'; sh.show_shadows = False; sh.show_backface_culling = False; s.display.render_aa = '8'
    s.view_settings.view_transform = 'Standard'; s.world = s.world or bpy.data.worlds.new('W'); s.world.color = bg; sh.background_type = 'WORLD'; c = bpy.data.objects.get('LOOK') or bpy.data.objects.new('LOOK', bpy.data.cameras.new('LOOK'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    c.location = loc; c.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 900; c.data.type = 'ORTHO' if ortho else 'PERSP'; c.data.ortho_scale = ortho or 1; s.camera = c
    s.render.resolution_x, s.render.resolution_y = size; s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True)
