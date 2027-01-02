"""The workshop for Road Trip's own lands: chunky shapes with painted corners, bevels and soft shade, out as small GLB files.

Runs with plain Python and the bpy module, no Blender window. 1 unit is 1 m, Z is up and a thing looks towards -Y.

  m = Model('Booth'); m.box((4, 3, 3), at=(0, 0, 1.5), col='e9485d'); m.text('TICKETS', .8, at=(0, -1.6, 3)); save(m)

Every face belongs to one of four surfaces: matt, shine, metal and glow. Each becomes a material slot, which Tools/build_trip_lands.py gives its own paint."""
import json, math, os, random
from math import cos, sin, pi, tau, radians, degrees
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Vector, Euler
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'glb'
FONT = HERE.parents[2] / 'screens' / 'fonts' / 'BowlbyOne-Regular.ttf'
SURFACES = ('matt', 'shine', 'metal', 'glow', 'neon')  # neon: letters that shine a little but stay easy to read
_font = None


def rgb(c):
    """From a hex colour, as it looks on a screen, to linear light."""
    if not isinstance(c, str): return tuple(c)
    s = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in s)


def mixed(a, b, t): a, b = rgb(a), rgb(b); return tuple(x + (y - x) * t for x, y in zip(a, b))


def spin(x=0, y=0, z=0): return Euler((radians(x), radians(y), radians(z))).to_matrix().to_4x4()


class Model:
    """Points, faces, colours and surfaces of one piece. Groups can be moved by pushing a matrix."""
    def __init__(s, name, sharp=38., shade=True):
        s.name, s.sharp, s.shade = name, sharp, shade
        s.v, s.f, s.c, s.m, s.stack = [], [], [], [], [Matrix.Identity(4)]

    # ---- where things go
    def push(s, at=(0, 0, 0), rot=(0, 0, 0), scale=1.):
        sc = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
        s.stack.append(s.stack[-1] @ Matrix.Translation(at) @ spin(*rot) @ Matrix.Diagonal((*sc, 1))); return s

    def pop(s): s.stack.pop(); return s
    def __enter__(s): return s
    def __exit__(s, *_): s.pop()

    def add(s, pts, faces, col, mat='matt', at=(0, 0, 0), rot=(0, 0, 0)):
        """col is one colour, or a function of a face's number and middle."""
        M = s.stack[-1] @ Matrix.Translation(at) @ spin(*rot); k = len(s.v); flip = M.determinant() < 0
        new = [M @ Vector(p) for p in pts]; s.v += [tuple(p) for p in new]
        for i, f in enumerate(faces):
            s.f.append(tuple(k + j for j in (f[::-1] if flip else f)))
            c = col(i, tuple(sum(pts[j][a] for j in f) / len(f) for a in range(3))) if callable(col) else col
            s.c.append(rgb(c)); s.m.append(SURFACES.index(mat))
        return s

    def join(s, other, **how):
        s.push(**how); M = s.stack[-1]; k = len(s.v); s.v += [tuple(M @ Vector(p)) for p in other.v]; s.f += [tuple(k + j for j in f) for f in other.f]; s.c += other.c; s.m += other.m; return s.pop()

    # ---- shapes
    def box(s, size, at=(0, 0, 0), rot=(0, 0, 0), col='ffffff', mat='matt', bevel=None, taper=1.):
        """Its edges are cut, because nothing in this game is sharp."""
        x, y, z = (v / 2 for v in size); b = min(bevel if bevel is not None else min(size) * .14, min(size) * .48); P, F = [], []; at3 = {}
        def p(*q):
            if q not in at3: at3[q] = len(P); t = 1 + (taper - 1) * (q[2] + z) / (2 * z); P.append((q[0] * t, q[1] * t, q[2]))
            return at3[q]
        if b <= 1e-5:
            c = [p(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
            return s.add(P, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], col, mat, at, rot)
        X = lambda i, j, k: p(i * x, j * (y - b), k * (z - b)); Y = lambda i, j, k: p(i * (x - b), j * y, k * (z - b)); Z = lambda i, j, k: p(i * (x - b), j * (y - b), k * z)
        for g, turn in ((X, lambda a, u, v: (a, u, v)), (Y, lambda a, u, v: (v, a, u)), (Z, lambda a, u, v: (u, v, a))):
            for a in (-1, 1): q = [g(*turn(a, u, v)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F.append(tuple(q if a > 0 else q[::-1]))
        for i in (-1, 1):
            for j in (-1, 1):
                q = (X(i, j, -1), X(i, j, 1), Y(i, j, 1), Y(i, j, -1)); F.append(q if i * j < 0 else q[::-1])
                q = (X(i, -1, j), X(i, 1, j), Z(i, 1, j), Z(i, -1, j)); F.append(q if i * j > 0 else q[::-1])
                q = (Y(-1, i, j), Y(1, i, j), Z(1, i, j), Z(-1, i, j)); F.append(q if i * j < 0 else q[::-1])
                for k in (-1, 1): q = (X(i, j, k), Y(i, j, k), Z(i, j, k)); F.append(q if i * j * k > 0 else q[::-1])
        return s.add(P, F, col, mat, at, rot)

    def lathe(s, prof, col='ffffff', mat='matt', seg=20, at=(0, 0, 0), rot=(0, 0, 0), turn=360., squash=1.):
        """(radius, height) pairs from the bottom up, turned about Z. col may be a function of (ring, wedge)."""
        whole = turn >= 359.9; n = seg if whole else seg + 1; P, F, C = [], [], []; rows = []
        for r, z in prof:
            if r < 1e-4: rows.append([len(P)] * n); P.append((0, 0, z)); continue
            rows.append(list(range(len(P), len(P) + n))); P += [(r * cos(radians(turn) * i / seg), r * sin(radians(turn) * i / seg) * squash, z) for i in range(n)]
        for j, (a, b) in enumerate(zip(rows, rows[1:])):
            for i in range(seg):
                k = (i + 1) % n; q = []
                for t in (a[i], a[k], b[k], b[i]):
                    if t not in q: q.append(t)
                if len(q) > 2: F.append(tuple(q)); C.append(col(j, i) if callable(col) else col)
        return s.add(P, F, lambda i, _: C[i], mat, at, rot)

    def cyl(s, r, h, at=(0, 0, 0), rot=(0, 0, 0), col='ffffff', mat='matt', seg=16, r2=None, bevel=None, cap=None):
        """Stands on `at`. bevel rounds both rims, cap is another colour for the top."""
        r2 = r if r2 is None else r2; b = min(r, r2, h) * .12 if bevel is None else bevel; slope = (r2 - r) / h
        prof = [(0, 0), (r - b, 0), (r + slope * b, b), (r2 - slope * b, h - b), (max(r2 - b, 0), h), (0, h)] if b > 0 else [(0, 0), (r, 0), (r2, h), (0, h)]
        c = col if cap is None else (lambda j, i: cap if j == len(prof) - 2 else (col(j, i) if callable(col) else col))
        return s.lathe(prof, c, mat, seg, at, rot)

    def ball(s, r, at=(0, 0, 0), col='ffffff', mat='matt', seg=16, rings=10, scale=(1, 1, 1), rot=(0, 0, 0), cut=0.):
        """cut above 0 leaves only the part above that share of the radius."""
        lo = -pi / 2 if cut <= -1 or cut == 0. else math.asin(cut); s.push(at, rot, scale)
        prof = [(r * cos(a), r * sin(a)) for a in (lo + (pi / 2 - lo) * i / rings for i in range(rings + 1))]
        if prof[0][0] > 1e-4: prof = [(0, prof[0][1])] + prof
        s.lathe(prof, col, mat, seg); return s.pop()

    def tube(s, pts, r, col='ffffff', mat='matt', seg=8, closed=False, ends=True):
        """Along points. r may be a list. col may be a function of the segment."""
        P = [Vector(p) for p in pts]; n = len(P); R = r if isinstance(r, (list, tuple)) else [r] * n; V, F, C = [], [], []; up = None
        for i, p in enumerate(P):
            d = (P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); d = d.normalized() if d.length else Vector((0, 0, 1))
            if up is None: up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))
            x = d.cross(up).normalized(); up = x.cross(d).normalized(); V += [tuple(p + (x * cos(tau * k / seg) + up * sin(tau * k / seg)) * R[i]) for k in range(seg)]
        for i in range(n if closed else n - 1):
            a, b = i * seg, ((i + 1) % n) * seg
            for k in range(seg): l = (k + 1) % seg; F.append((a + k, b + k, b + l, a + l)); C.append(col(i) if callable(col) else col)
        if not closed and ends: F += [tuple(range(seg)), tuple(range((n - 1) * seg, n * seg))[::-1]]; C += [col(0) if callable(col) else col, col(n - 2) if callable(col) else col]
        # Which way round depends on the path, so let the middle say it.
        a, b, c = (Vector(V[j]) for j in F[0][:3]); out = (a + c) / 2 - (P[0] + P[1 % n]) / 2
        if (b - a).cross(c - a).dot(out) < 0: F = [f[::-1] for f in F]
        return s.add(V, F, lambda i, _: C[i], mat)

    def ring(s, R, r, at=(0, 0, 0), rot=(0, 0, 0), col='ffffff', mat='matt', seg=28, sides=8, turn=360.):
        s.push(at, rot); whole = turn >= 359.9; s.tube([(R * cos(radians(turn) * i / seg), R * sin(radians(turn) * i / seg), 0) for i in range(seg if whole else seg + 1)], r, col, mat, sides, closed=whole); return s.pop()

    def flat(s, outline, depth, at=(0, 0, 0), rot=(0, 0, 0), col='ffffff', mat='matt', side=None, bevel=0.):
        """A board with this outline in X and Z, its front at -depth/2. Counter-clockwise seen from the front."""
        n = len(outline); d = depth / 2; cx, cz = sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n
        inner = [(cx + (x - cx) * (1 - bevel), cz + (z - cz) * (1 - bevel)) for x, z in outline]
        P = [(x, -d, z) for x, z in inner] + [(x, -d * (1 - 2 * bevel) if bevel else -d, z) for x, z in outline] + [(x, d, z) for x, z in outline]; F = [tuple(range(n))]
        for i in range(n): j = (i + 1) % n; F += [(i, i + n, j + n, j), (i + n, i + 2 * n, j + 2 * n, j + n)]
        F.append(tuple(range(3 * n - 1, 2 * n - 1, -1)))
        if not bevel: F = [f for f in F if not (f[0] < n and len(f) == 4 and f[1] == f[0] + n)]; F = [tuple(j + n if j < n and len(f) != n else j for j in f) for f in F]
        return s.add(P, F, (lambda i, _: col if i == 0 else side) if side else col, mat, at, rot)

    def disc(s, r, depth=.1, at=(0, 0, 0), rot=(0, 0, 0), col='ffffff', mat='matt', seg=24, side=None, squash=1., bevel=.06):
        return s.flat([(r * cos(tau * i / seg), r * squash * sin(tau * i / seg)) for i in range(seg)], depth, at, rot, col, mat, side, bevel)

    def star(s, r, depth=.2, at=(0, 0, 0), rot=(0, 0, 0), col='ffc933', mat='shine', points=5, inner=.5):
        """Puffed up, like a pillow."""
        o = [((r if i % 2 == 0 else r * inner) * sin(tau * i / points / 2), (r if i % 2 == 0 else r * inner) * cos(tau * i / points / 2)) for i in range(points * 2)][::-1]; n = len(o); d = depth / 2
        P = [(x, 0, z) for x, z in o] + [(0, -d, 0), (0, d, 0)]
        return s.add(P, [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)], col, mat, at, rot)

    def text(s, words, size, at=(0, 0, 0), rot=(0, 0, 0), col='ffffff', mat='matt', depth=.12, wide=None, space=1.):
        """Standing letters that are read from the front. wide shrinks them to fit."""
        global _font
        if _font is None: _font = bpy.data.fonts.load(str(FONT))
        c = bpy.data.curves.new('t', 'FONT'); c.body = words; c.font = _font; c.size = size; c.extrude = depth / 2; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 2; c.space_character = space; c.space_line = .82
        o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.to_mesh(); P = [tuple(v.co) for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]
        o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
        if not P: return s
        w = max(p[0] for p in P) - min(p[0] for p in P); k = min(1., wide / w) if wide else 1.
        return s.add([(x * k, -z, y * k) for x, y, z in P], F, col, mat, at, rot)

    # ---- what several things have
    def bulbs(s, pts, r=.12, cols=('ffd76a',), seg=6):
        """Little lamps. They light up by themselves."""
        for i, p in enumerate(pts): s.ball(r, p, cols[i % len(cols)], 'glow', seg, 4)
        return s

    def eye(s, r, at, rot=(0, 0, 0), look=(0, 0), iris='3a2a55', lid=None, lidded=.0, mat='shine'):
        """A round eye that looks to the front: white, a dark pupil and a spark. lidded above 0 makes it tired."""
        s.push(at, rot); s.ball(r, col='fff8ea', mat=mat, seg=16, rings=10)
        s.push(rot=(90 - look[1] * 34, 0, 0)); s.push(rot=(0, look[0] * 34, 0)); s.ball(r * 1.025, col=iris, mat=mat, seg=16, rings=4, cut=.8); s.ball(r * 1.045, (r * .02, 0, 0), '120d1e', mat, 14, 3, cut=.91); s.pop(); s.pop(); s.ball(r * .15, (-r * .26, -r * .97, r * .3), 'ffffff', 'glow', 8, 5)
        if lid: s.push(rot=(-90 + 90 * (1 - lidded) - 28, 0, 0)); s.ball(r * 1.07, col=lid, seg=16, rings=6, cut=.0001); s.pop()
        return s.pop()

    def faces(s): return sum(len(f) - 2 for f in s.f)


def wedges(cols, each): return lambda j, i: cols[i // each % len(cols)]


def arc(a, b, n, r, z=0., y=0.): return [(r * cos(radians(a + (b - a) * i / (n - 1))), y, z + r * sin(radians(a + (b - a) * i / (n - 1)))) for i in range(n)]


# ---------------------------------------------------------------- shade and files
def occlude(verts, tris, normals, reach, rays=40, ground=True):
    """How open each corner is to the sky and the sides, from 0 to 1."""
    tree = BVHTree.FromPolygons(verts, tris); rnd = random.Random(7); dirs = []
    while len(dirs) < rays:
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if .05 < d.length < 1: dirs.append(d.normalized())
    out = np.ones(len(verts))
    for i, (v, n) in enumerate(zip(verts, normals)):
        o = Vector(v) + n * .02 * max(reach, .5); hit = 0.; all_ = 0.
        for d in dirs:
            w = d.dot(n)
            if w < .05: d, w = -d, -w
            if w < .05: continue
            all_ += w; _, _, _, far = tree.ray_cast(o, d, reach)
            if far is None and ground and d.z < 0 and o.z / -d.z < reach: far = o.z / -d.z
            if far is not None: hit += w * (1 - far / reach) ** .7
        out[i] = min(max(1 - hit / max(all_, 1e-6), 0.), 1.)
    return out


def mesh(m, name=None):
    """A Blender mesh with its corners painted and shaded."""
    me = bpy.data.meshes.new(name or m.name); me.from_pydata(m.v, [], m.f); me.validate(clean_customdata=False)
    if len(me.polygons) != len(m.f): raise SystemExit(f'{m.name}: {len(m.f) - len(me.polygons)} broken faces')
    for k in SURFACES: me.materials.append(bpy.data.materials.get(k) or surface(k))
    me.polygons.foreach_set('material_index', m.m); me.polygons.foreach_set('use_smooth', [True] * len(m.f)); me.set_sharp_from_angle(angle=radians(m.sharp)); me.update()
    size = max(max(v[a] for v in m.v) - min(v[a] for v in m.v) for a in range(3))
    ao = occlude(m.v, [tuple(p.vertices) for p in me.polygons], [v.normal for v in me.vertices], min(max(size * .16, .5), 5.)) if m.shade else np.ones(len(m.v))
    col = me.color_attributes.new('Dye', 'FLOAT_COLOR', 'CORNER'); data = np.ones((len(me.loops), 4), np.float32)
    for p, c, k in zip(me.polygons, m.c, m.m):
        for l in p.loop_indices:
            a = 1. if SURFACES[k] in ('glow', 'neon') else .42 + .58 * ao[me.loops[l].vertex_index]
            data[l, :3] = [c[0] * a, c[1] * a ** 1.12, c[2] * a ** .96]     # shade is a little warm in the light and cool in the dark
    col.data.foreach_set('color', data.ravel()); me.color_attributes.active_color = col; return me


def surface(k):
    mat = bpy.data.materials.new(k); mat.use_nodes = True; n = mat.node_tree.nodes; b = n['Principled BSDF']; a = n.new('ShaderNodeVertexColor'); a.layer_name = 'Dye'; mat.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = dict(matt=.68, shine=.22, metal=.3, glow=.5, neon=.5)[k]; b.inputs['Metallic'].default_value = .0
    if k in ('glow', 'neon'): mat.node_tree.links.new(a.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 4. if k == 'glow' else .55
    return mat


def obj(m, at=(0, 0, 0), rot=0., scale=1.):
    o = bpy.data.objects.new(m.name, mesh(m)); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = (0, 0, radians(rot)); o.scale = (scale,) * 3; return o


def save(m, land):
    """One GLB in its own metres, and a note of its size."""
    bpy.ops.object.select_all(action='DESELECT'); o = obj(m); o.select_set(True); bpy.context.view_layer.objects.active = o; to = OUT / land; to.mkdir(parents=True, exist_ok=True)
    used = sorted(set(m.m)); 
    if len(used) < len(SURFACES):                                           # only the slots it needs
        new = {k: i for i, k in enumerate(used)}; idx = [new[k] for k in m.m]; me = o.data
        for i in range(len(SURFACES) - 1, -1, -1):
            if i not in new: me.materials.pop(index=i)
        me.polygons.foreach_set('material_index', idx); me.update()
    bpy.ops.export_scene.gltf(filepath=str(to / f'{m.name}.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_normals=True, export_tangents=False, export_texcoords=False, export_cameras=False, export_lights=False, export_extras=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT')
    lo, hi = np.min(m.v, 0), np.max(m.v, 0); bpy.data.objects.remove(o)
    return dict(name=m.name, tris=m.faces(), size=[round(float(v), 2) for v in hi - lo], low=round(float(lo[2]), 2), kb=(to / f'{m.name}.glb').stat().st_size // 1024)


# ---------------------------------------------------------------- pictures
def studio(night=True, keep=()):
    """A plain floor and the land's own light, to look at models before they go into Unreal."""
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 10; s.cycles.use_denoising = True; s.cycles.max_bounces = 2; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.24, .17, .42, 1) if night else (.55, .7, .95, 1); bg.inputs[1].default_value = .9
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 2.6 if night else 3.2; l.angle = .03; l.color = (1, .72, .62) if night else (1, .93, .82); o = bpy.data.objects.new('sun', l); s.collection.objects.link(o); o.rotation_euler = (radians(52), radians(12), radians(-32))
    me = bpy.data.meshes.new('floor'); me.from_pydata([(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)]); f = bpy.data.objects.new('floor', me); s.collection.objects.link(f); mat = bpy.data.materials.get('floor') or bpy.data.materials.new('floor'); mat.use_nodes = True; mat.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.03, .1, .1, 1) if night else (.3, .35, .2, 1); mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(mat)


def shoot(path, eye, at, lens=40, size=(1280, 720)):
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_end = 2000; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = eye; o.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
    s.render.resolution_x, s.render.resolution_y = size; s.render.filepath = str(path); s.render.image_settings.file_format = 'PNG' if str(path).endswith('.png') else 'JPEG'; s.render.image_settings.quality = 88; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
