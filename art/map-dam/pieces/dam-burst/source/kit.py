"""Shared tools: where the dam is, a mesh collector with painted corners and bone weights, water, concrete, cracks and clips."""
import os
import random
from math import *

import bpy
from mathutils import Matrix, Quaternion, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ART = os.path.normpath(os.path.join(ROOT, '..', '..', '..'))
FONT = ART + '/screens/fonts/BowlbyOne-Regular.ttf'
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); I4 = Matrix.Identity(4)
FPS = 30
LEVEL = 0                                   # 1 and 2 build the water and the balls with fewer points along the way, for the lighter versions
def along(n): return n if not LEVEL else max(3, round(n * (.5, .27)[LEVEL - 1]))

# ---- the dam. v: metres along it, east is plus. s: metres past the middle of the road, towards the valley is plus. h: metres off the wall
RADIUS, HALF, CREST = 460., 12., 44.
ORIGIN = V((0, -200, CREST))                # every piece stands here on the map, without a turn
WATER = 26.5 - CREST                        # the flood of the last ride, seen from the origin


def wall(s):
    """Height of the wall over the origin, as land.py shapes it."""
    return -.5 * max(0, -s - HALF) - .53 * max(0, s - HALF) + .5 * exp(-((abs(s) - HALF + 1.2) / 1.6) ** 2)


def on(v, s, h=0.):
    a = v / RADIUS; r = RADIUS + s; up = V((0, 0, 1))
    return V((r * sin(a), RADIUS - r * cos(a), wall(s))) + up * h


def frame(v, s):
    """Columns of a matrix: east along the dam, across it towards the lake, and away from the wall."""
    a = v / RADIUS; e = .4; along = V((cos(a), sin(a), 0)); out = V((sin(a), -cos(a), 0)); slope = (wall(s + e) - wall(s - e)) / (2 * e)
    if abs(abs(s) - HALF) < 2.5: slope = -.25 if s > 0 else .25
    lake = -(out + Z * slope).normalized(); return Matrix((along, lake, along.cross(lake))).transposed()


# ---- colour
def rgb(c):
    if not isinstance(c, str): return tuple(c)
    return tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def mix(a, b, t):
    a, b = rgb(a), rgb(b); t = max(0, min(1, t)); return tuple(x + (y - x) * t for x, y in zip(a, b))


def shade(c, k): return tuple(min(1, x * k) for x in rgb(c))


class Noise:
    """Smooth random numbers along a line."""
    def __init__(self, seed, step): r = random.Random(seed); self.v = [r.random() for _ in range(997)]; self.k = step
    def __call__(self, x): u = x / self.k; i = floor(u); f = u - i; f = f * f * (3 - 2 * f); return self.v[i % 997] * (1 - f) + self.v[(i + 1) % 997] * f


streak, stain, tone = Noise(1, .55), Noise(2, 3.1), Noise(3, 8.)
DEEP, JADE, MINT, PALE, SHADE, FOAM = '05616e', '0a8683', '1fb39d', '8fe6d2', 'c3f0e6', 'f8fffd'


def concrete(x, y, k=.5, moss=.3):
    """The map's concrete: blue-grey panels, dark water streaks, a little rust, moss from below."""
    c = mix('9db1bb', 'c9d5d6', k); w = max(0, streak(x * 1.0 + 31 * k) - .5) * 1.6; c = mix(c, '5b737d', w)
    c = mix(c, 'bf6a35', max(0, streak(x * .7 + 77) - .8) * 2.2)
    return mix(c, mix('4f9a3f', '86b84a', stain(x * 2 + 9)), max(0, stain(x + 3 * y) - 1 + moss) * 1.7)


def smooth(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def keys(table, f):
    """Smooth values between (frame, value) pairs."""
    if f <= table[0][0]: return table[0][1]
    for (a, p), (b, q) in zip(table, table[1:]):
        if f <= b: return p + (q - p) * smooth(a, b, f)
    return table[-1][1]


# ---- materials, all of them read the painted colour 'Dye'
LOOK = {'Concrete • wet': (.62, 0, .35), 'Burst water': (.17, .08, 0), 'Burst jet': (.20, .10, 0), 'Burst foam': (.55, .10, 0), 'Burst paint': (.36, 0, 0)}
RUNNING = {'Burst water': 2, 'Burst jet': 3}    # the two that run: maps/burst-flow.png slides over them, by this many pictures in 48 frames, so every clip that long closes. The second one also has holes
BEAT = 48


def running(t, b, tiles, torn):
    """The water that runs. The same sums are in water.hlsl, for Unreal: change both together."""
    def node(kind, x, y, **more):
        n = t.nodes.new('ShaderNode' + kind); n.location = (x, y)
        for k, v in more.items(): setattr(n, k, v)
        return n
    def sums(what, *given):
        n = node('Math', -900, 0, operation=what)
        for i, v in enumerate(given): t.links.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    def step(v, edge, soft): n = node('MapRange', -500, 0, interpolation_type='SMOOTHSTEP'); t.links.new(v, n.inputs[0]); t.links.new(sums('SUBTRACT', edge, soft), n.inputs[1]); t.links.new(sums('ADD', edge, soft), n.inputs[2]); return n.outputs[0]
    def blend(share, a, c):
        n = node('Mix', -200, 0, data_type='RGBA')
        for i, v in ((0, share), (6, a), (7, c)): t.links.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', (*rgb(v), 1) if i else v)
        return n.outputs[2]
    now = node('Value', -1800, 300); now.outputs[0].driver_add('default_value').driver.expression = 'frame / %d' % BEAT; picture = bpy.data.images.load(HERE + '/maps/burst-flow.png', check_existing=True); picture.colorspace_settings.name = 'Non-Color'
    flow, foam = [t.nodes.new('ShaderNodeSeparateXYZ') for _ in (0, 1)]
    for n, name in ((flow, 'Flow'), (foam, 'Foam')): t.links.new(node('UVMap', -1900, 0, uv_map=name).outputs[0], n.inputs[0])
    def look(u, v): c = node('CombineXYZ', -1300, 0); t.links.new(u, c.inputs[0]); t.links.new(v, c.inputs[1]); i = node('TexImage', -1200, 0, image=picture); t.links.new(c.outputs[0], i.inputs[0]); r = node('SeparateColor', -1000, 0); t.links.new(i.outputs[0], r.inputs[0]); return r.outputs
    u, v = flow.outputs[0], flow.outputs[1]; one = look(u, sums('SUBTRACT', v, sums('MULTIPLY', now.outputs[0], tiles))); two = look(sums('ADD', u, .37), sums('SUBTRACT', v, sums('MULTIPLY', now.outputs[0], tiles + 1)))      # a second, faster layer, so the foam boils and doesn't just slide
    both = lambda c, k: sums('ADD', sums('MULTIPLY', one[c], k), sums('MULTIPLY', two[c], 1 - k)); white, hole = both(1, .66), both(2, .6)
    colour = blend(step(one[0], .30, .02), DEEP, JADE); colour = blend(step(one[0], .62, .02), colour, MINT); dye = t.nodes['Color Attribute'].outputs[0]; colour = blend(.35, colour, dye)
    edge = sums('SUBTRACT', 1.02, foam.outputs[0])
    if torn: rim = sums('SUBTRACT', 1, step(hole, sums('ADD', foam.outputs[1], .10), .02))
    colour = blend(step(white, sums('SUBTRACT', edge, .09), .015), colour, PALE); foamy = step(white, edge, .015)
    if torn: foamy = sums('MAXIMUM', foamy, sums('MULTIPLY', rim, sums('GREATER_THAN', foam.outputs[1], .02))); t.links.new(sums('GREATER_THAN', hole, foam.outputs[1]), b.inputs['Alpha'])
    return blend(foamy, colour, blend(step(sums('ADD', sums('MULTIPLY', one[2], .5), sums('MULTIPLY', two[0], .5)), .42, .02), SHADE, FOAM))


def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    rough, glow, grain = LOOK[name]; m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Dye'; a.location = (-600, 300); t.links.new(a.outputs[0], b.inputs['Base Color'])
    if name in RUNNING: a.name = 'Color Attribute'; out = running(t, b, RUNNING[name], name == 'Burst jet'); t.links.new(out, b.inputs['Base Color']); t.links.new(out, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow; b.inputs['Specular IOR Level'].default_value = .28; return m
    if grain:                                   # the map's own concrete: two sizes of grain and a little bump, the same nodes as in map-dam.blend
        out = a.outputs[0]; at = t.nodes.new('ShaderNodeTexCoord')
        for f, low in ((grain, .55), (grain * 16, .71)):
            n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = f; n.inputs['Detail'].default_value = 3.3; n.inputs['Roughness'].default_value = .68; t.links.new(at.outputs['Object'], n.inputs[0]); r = t.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .31, .69; e[0].color = (low, low, low, 1)
            m2 = t.nodes.new('ShaderNodeMixRGB'); m2.blend_type = 'MULTIPLY'; m2.inputs[0].default_value = 1; t.links.new(n.outputs[0], r.inputs[0]); t.links.new(out, m2.inputs[1]); t.links.new(r.outputs[0], m2.inputs[2]); out = m2.outputs[0]
        q = t.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = .32; q.inputs['Distance'].default_value = .03; t.links.new(n.outputs[0], q.inputs['Height']); t.links.new(q.outputs[0], b.inputs['Normal']); t.links.new(out, b.inputs['Base Color'])
    if glow: t.links.new(a.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    return m


class Mesh:
    """Collects points, faces, a colour for every corner, weights, and for water how it runs. Closed shapes are turned right side out."""
    def __init__(self): self.v = []; self.w = []; self.f = []; self.c = []; self.uv = []; self.m = []; self.sm = []; self.bone = 'root'; self.mat = 'Concrete • wet'; self.M = I4

    def add(self, pts, faces, colour, sm=False, weight=None, closed=True, run=None):
        """colour: one, one per face, or one per point (in a dict under 'points'). weight: a bone, or one {bone: share} per point.
        run: for each face, four numbers per corner: across, along, how white (0 to 1), how torn (0 to 1)."""
        k = len(self.v); pts = [self.M @ V(p) for p in pts]; faces = given = [tuple(f) for f in faces]; n = len(pts)
        points = colour.get('points') if isinstance(colour, dict) else None; per_face = isinstance(colour, list)
        if closed:
            mid = sum(pts, V((0, 0, 0))) / n; vol = 0
            for f in faces:
                for i in range(1, len(f) - 1): vol += (pts[f[0]] - mid).dot((pts[f[i]] - mid).cross(pts[f[i + 1]] - mid))
            if vol < 0: faces = [f[::-1] for f in faces]
        self.v += pts; w = weight or self.bone; self.w += [({w: 1.} if isinstance(w, str) else w[i]) for i in range(n)]
        for i, f in enumerate(faces):
            self.f.append(tuple(k + j for j in f)); self.m.append(self.mat); self.sm.append(sm)
            e = run[i] if run else [(0., 0., 0., 0.)] * len(f); self.uv.append(e[::-1] if f != given[i] else e)
            q = colour[i] if per_face else colour              # a list in place of a colour holds one for every corner
            if isinstance(q, list): self.c.append([rgb(x) for x in (q[::-1] if f != given[i] else q)])
            else: self.c.append([rgb(points[j]) for j in f] if points else [rgb(q)] * len(f))

    def grid(self, rows, colour, sm=True, loop=False, caps=False, weight=None, closed=True):
        """rows of points. colour: one, or f(row, column)."""
        n = len(rows[0]); f = []; c = []
        for i in range(len(rows) - 1):
            for j in range(n if loop else n - 1):
                a, b = i * n + j, i * n + (j + 1) % n; f.append((a, b, b + n, a + n)); c.append(colour(i, j) if callable(colour) else colour)
        if caps: f += [tuple(range(n))[::-1], tuple(range((len(rows) - 1) * n, len(rows) * n))]; ends = [colour(i, 0) if callable(colour) else colour for i in (0, len(rows) - 2)]; c += [e[-i] if isinstance(e, list) else e for i, e in enumerate(ends)]
        self.add([p for r in rows for p in r], f, c, sm, weight, closed)

    def ball(self, p, r, colour=None, n=8, m=5, rot=None, sm=True):
        """An egg. Without a colour it is foam: white on top, a little green below."""
        if LEVEL: n, m = max(5, n - 2 * LEVEL), max(3, m - LEVEL)
        r = r if isinstance(r, tuple) else (r,) * 3; R = rot or Matrix.Identity(3); p = V(p); v = [p + R @ V((0, 0, -r[2]))]; f = []; c = []
        for i in range(1, m):
            t = -pi / 2 + pi * i / m; v += [p + R @ V((r[0] * cos(t) * cos(tau * (j + .5 * (i % 2)) / n), r[1] * cos(t) * sin(tau * (j + .5 * (i % 2)) / n), r[2] * sin(t))) for j in range(n)]
        v.append(p + R @ V((0, 0, r[2]))); tint = lambda i: colour or mix('9fe3d6', FOAM, (i + .6) / (m * .55))
        for j in range(n): f.append((0, 1 + (j + 1) % n, 1 + j)); c.append(tint(0))
        for i in range(m - 2):
            a = 1 + i * n
            for j in range(n):
                k = (j + 1) % n; q = (a + j, a + k, a + n + k, a + n + j)
                f += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if i % 2 else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]; c += [tint(i + 1)] * 2
        a = 1 + (m - 2) * n
        for j in range(n): f.append((a + j, a + (j + 1) % n, len(v) - 1)); c.append(tint(m))
        self.add(v, f, c, sm)

    def water(self, rows, run, colour, weight=None, loop=False):
        """A thin skin of water, seen from both sides. rows of points along the way, run(row, column) gives the four numbers, colour(row, column) the paint. In a loop the last column is the first one again, one picture further."""
        n = len(rows[0]); f = []; e = []; c = []
        for i in range(len(rows) - 1):
            for j in range(n if loop else n - 1): q = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)); f.append(tuple(a * n + b % n for a, b in q)); e.append([run(a, b) for a, b in q]); c.append([colour(a, b) for a, b in q])
        self.add([p for r in rows for p in r], f, c, True, weight, False, e)

    def drop(self, p, r, way, long_=1.7, n=6):
        """A drop in flight: round in front, longer and narrower behind."""
        p = V(p); d = V(way).normalized(); x = d.cross(Z if abs(d.z) < .9 else X).normalized(); y = d.cross(x); n = max(5, n - 2 * LEVEL); prof = ((.58, .80), (-.25, 1.), (-long_ * .78, .62)) if not LEVEL else ((.45, .9), (-long_ * .5, .75)); v = [p + d * r]; f = []
        for q, w in prof: v += [p + (d * q + (x * cos(tau * j / n) + y * sin(tau * j / n)) * w) * r for j in range(n)]
        v.append(p - d * r * long_ * 1.12); f += [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
        for i in range(len(prof) - 1): f += [(1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + (j + 1) % n, 1 + i * n + (j + 1) % n) for j in range(n)]
        k = 1 + (len(prof) - 1) * n; f += [(k + j, len(v) - 1, k + (j + 1) % n) for j in range(n)]; mid = p.z; self.add(v, f, {'points': [mix('9fe3d6', FOAM, .55 + .6 * (q.z - mid) / r) for q in v]}, True)

    def tube(self, path, r, colour, n=7, sm=True, flat=1., weight=None, round_ends=False):
        path = [V(p) for p in path]; r = list(r) if isinstance(r, (list, tuple)) else [r] * len(path)
        if round_ends:
            a, b = (path[0] - path[1]).normalized(), (path[-1] - path[-2]).normalized()
            path = [path[0] + a * r[0] * .9, path[0] + a * r[0] * .6] + path + [path[-1] + b * r[-1] * .6, path[-1] + b * r[-1] * .9]; r = [r[0] * .25, r[0] * .78] + r + [r[-1] * .78, r[-1] * .25]
            if weight and not isinstance(weight, str): weight = [weight[0]] * 2 + list(weight) + [weight[-1]] * 2
        t = [(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized() for i in range(len(path))]; u = t[0].cross(Z if abs(t[0].z) < .9 else X).normalized(); rows = []; w = []
        for i, p in enumerate(path):
            u = (u - t[i] * u.dot(t[i])).normalized(); k = t[i].cross(u); rows.append([p + (u * cos(tau * j / n) + k * flat * sin(tau * j / n)) * r[i] for j in range(n)])
            if weight and not isinstance(weight, str): w += [weight[i]] * n
        self.grid(rows, colour, sm, True, True, w or weight)

    def box(self, p, size, colour, rot=None, bevel=.06):
        a, b, c = [k / 2 for k in size]; e = min(bevel, a * .4, b * .4, c * .4); R = rot or Matrix.Identity(3); p = V(p)
        rows = [[p + R @ V((x, y, z)) for x, y in ((a - k, -b + e), (a - k, b - e), (a - e, b - k), (-a + e, b - k), (-a + k, b - e), (-a + k, -b + e), (-a + e, -b + k), (a - e, -b + k))] for z, k in ((-c, e), (-c + e, 0), (c - e, 0), (c, e))]
        self.grid(rows, colour, False, True, True)

    def text(self, words, place, size, colour, deep=.05, gap=1.05):
        """Letters of the game's own font as real shapes. place(u, w, d) sets a point: right, up, out."""
        c = bpy.data.curves.new('t', 'FONT'); c.font = bpy.data.fonts.load(FONT, check_existing=True); c.body = words; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.size = size; c.extrude = deep; c.resolution_u = 2; c.space_character = gap
        o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        pts = [place(*v.co) for v in me.vertices]; f = [tuple(p.vertices) for p in me.polygons]
        # the back is never seen
        keep = [k for k, p in zip(f, me.polygons) if p.normal.z > -.5]; self.add(pts, keep, colour, False, None, False)
        bpy.data.objects.remove(o); bpy.data.curves.remove(c)

    def make(self, name, rig, col):
        used = sorted({i for f in self.f for i in f}); new = {i: k for k, i in enumerate(used)}; self.v = [self.v[i] for i in used]; self.w = [self.w[i] for i in used]; self.f = [tuple(new[i] for i in f) for f in self.f]      # points without a face
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); o = bpy.data.objects.new(name, me); col.objects.link(o)
        used = sorted(set(self.m)); [me.materials.append(material(m)) for m in used]; me.polygons.foreach_set('material_index', [used.index(m) for m in self.m]); me.polygons.foreach_set('use_smooth', [True] * len(self.f))
        a = me.color_attributes.new('Dye', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', [q for f in self.c for c in f for q in (*c, 1.)])
        for name, k in (('Flow', 0), ('Foam', 2)): me.uv_layers.new(name=name).data.foreach_set('uv', [x for f in self.uv for e in f for x in e[k:k + 2]])
        groups = {b.name: o.vertex_groups.new(name=b.name) for b in rig.data.bones}
        for i, w in enumerate(self.w):
            t = sum(w.values())
            for b, k in w.items():
                if k > .001: groups[b].add([i], k / t, 'REPLACE')
        flat = {tuple(sorted(e)) for f, s in zip(self.f, self.sm) if not s for e in zip(f, f[1:] + f[:1])}
        me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE').data.foreach_set('value', [tuple(sorted(e.vertices)) in flat for e in me.edges])
        o.parent = rig; m = o.modifiers.new('Rig', 'ARMATURE'); m.object = rig; return o


# ---- bones: each one stands free in the piece and is moved in the piece's own axes, which keeps the motion easy to read
class Rig:
    def __init__(self): self.rest = {'root': I4.copy()}; self.move = {}

    def bone(self, name, at, axes=None, move=None):
        self.rest[name] = Matrix.Translation(V(at)) @ (axes or Matrix.Identity(3)).to_4x4(); self.move[name] = move; return name

    def build(self, name, col):
        d = bpy.data.armatures.new(name); o = bpy.data.objects.new(name, d); col.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
        for k, m in self.rest.items():
            b = d.edit_bones.new(k); b.head = (0, 0, 0); b.tail = (0, 1.5, 0); b.matrix = m
            if k != 'root': b.parent = d.edit_bones['root']
        bpy.ops.object.mode_set(mode='OBJECT'); d.display_type = 'STICK'; self.o = o; return o

    def clip(self, name, frames, shift=0):
        """move(frame) gives a place, a turn and a size for the bone, or None to rest."""
        o = self.o; a = bpy.data.actions.new(name); o.animation_data_create(); o.animation_data.action = a; fr = list(range(1, frames + 1))
        for k, move in self.move.items():
            if not move: continue
            inv = self.rest[k].inverted(); L = []; Q = []; S = []; last = None
            for f in fr:
                m = move(f + shift); m = (self.rest[k].translation, Matrix.Identity(3), (1, 1, 1)) if m is None else m; p, r, s = m; s = (s,) * 3 if isinstance(s, (int, float)) else s
                # r turns the piece in its own axes; size is along the axes of the bone
                R = r.to_3x3() if hasattr(r, 'to_3x3') else r; q = (self.rest[k].to_3x3().inverted() @ R @ self.rest[k].to_3x3()).to_quaternion()
                if last and q.dot(last) < 0: q.negate()
                last = q; L.append(inv @ V(p)); Q.append(q); S.append([max(1e-3, x) for x in s])
            for path, rows, n in (('location', L, 3), ('rotation_quaternion', Q, 4), ('scale', S, 3)):
                for i in range(n):
                    y = [r[i] for r in rows]; still = max(y) - min(y) < 1e-6
                    c = a.fcurve_ensure_for_datablock(o, 'pose.bones["%s"].%s' % (k, path), index=i, group_name=k); x = fr[:1] if still else fr; c.keyframe_points.add(len(x))
                    c.keyframe_points.foreach_set('co', [z for p in zip(x, y) for z in p]); c.keyframe_points.foreach_set('interpolation', [1] * len(x)); c.update()
        o.animation_data.action = None; t = o.animation_data.nla_tracks.new(); t.name = name; q = t.strips.new(name, 1, a); t.mute = len(o.animation_data.nla_tracks) > 1; a.use_fake_user = True


# ---- broken concrete
def slab(b, w, l, t, seed, top=None, broken='NESW', moss=.35, bars=4):
    """A chunk of the wall, lying flat with its painted side up, the middle at 0. top(x, y) can colour it."""
    r = random.Random(seed); k = r.random(); out = []; b.mat = 'Concrete • wet'
    corner = [(-w / 2, -l / 2, 'S'), (w / 2, -l / 2, 'E'), (w / 2, l / 2, 'N'), (-w / 2, l / 2, 'W')]
    for i, (x, y, side) in enumerate(corner):
        u, v, _ = corner[(i + 1) % 4]; cut = r.uniform(.80, .97); out.append((x * cut + r.uniform(-.04, .04) * w, y * cut + r.uniform(-.04, .04) * l)); n = 4 if side in broken else 1; nx, ny = (v - y) / hypot(u - x, v - y), -(u - x) / hypot(u - x, v - y)
        for j in range(1, n): d = r.uniform(-.06, .085) * min(w, l); f = (j + r.uniform(-.25, .25)) / n; out.append((x + (u - x) * f + nx * d, y + (v - y) * f + ny * d))
    n = len(out); base = mix('a6b7bf', 'c6d2d4', k); green = r.uniform(0, tau); top = top or (lambda x, y: mix(mix(base, concrete(x + seed * 7, y, k, 0), .35), '6fa04c', .75 * smooth(.62, .85, (x * cos(green) / w + y * sin(green) / l) * 2) * (moss > 0))); e = min(.16, t * .2)
    ring = lambda f, z, j=0.: [V((x * f * (1 + r.uniform(-j, j)), y * f * (1 + r.uniform(-j, j)), z + r.uniform(-j, j) * t)) for x, y in out]
    rows = [ring(.45, -t / 2 - t * .12, .05), ring(.92, -t / 2, .06), ring(1.0, -t * .18, .035), ring(.965, t * .2, .035), ring(1., t / 2 - e), ring(1 - 2 * e / min(w, l), t / 2), ring(.55, t / 2)]
    def paint(i, j):
        if i >= 4: p = (rows[i][j] + rows[i + 1][(j + 1) % n]) / 2; return shade(top(p.x, p.y), 1.12 if i == 4 else 1)
        return mix(('6f7f86', '8b9aa0', 'a9b5b8', '98a7ac')[i], '5a6a70', r.random() * .5)
    pts = [p for q in rows for p in q]; f = []; c = []
    for i in range(len(rows) - 1):
        for j in range(n): a, d = i * n + j, i * n + (j + 1) % n; f.append((a, d, d + n, a + n)); c.append(paint(i, j))
    lo, hi = len(pts), len(pts) + 1; pts += [V((0, 0, -t * .6)), V((0, 0, t / 2))]; m = (len(rows) - 1) * n
    for j in range(n): f += [(lo, (j + 1) % n, j), (hi, m + j, m + (j + 1) % n)]; c += ['5f6f76', top(*((pts[m + j] * .5).xy))]
    b.add(pts, f, c, False)
    for i in range(bars):                      # bent steel sticks out of the broken sides
        j = r.randrange(n); p = (rows[2][j] + rows[2][(j + 1) % n]) / 2; d = V((p.x, p.y, 0)).normalized(); q = p - d * .3; path = [q]; d.z = r.uniform(-.3, .3); turn = V((r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(-.5, .7)))
        for _ in range(4): d = (d + turn * .35).normalized(); q = q + d * r.uniform(.22, .40) * min(1.8, t * 1.1); path.append(q)
        b.tube(path, .085 * min(1.6, max(1, t)), 'a9522b' if i % 2 else '7d3d24', 5)


# ---- water
def tongue(b, rig, name, base, out, height, width, curl, seed, life, fingers=3, sink=3.6, drops=3):
    """A sheet of water that shoots up, bends over and ends in fingers of foam. life(frame) gives length, curl and width, 1 is the full splash."""
    r = random.Random(seed); base = V(base); out = V(out).normalized(); side = Z.cross(out); L = height * 1.22 + sink - 1.5; nu, nv = along(14), 4 * fingers; ph = r.uniform(-.5, .5)
    def spine(u, g=1., c=1.):
        """The line in the middle: place and lean at u."""
        p = base - Z * sink; n = 16; du = u / n
        for i in range(n): a = radians(6 + curl * c * ((i + .5) * du) ** 1.7); p = p + (Z * cos(a) + out * sin(a)) * L * g * du
        return p, radians(6 + curl * c * u ** 1.7)
    at = [0, .36, .7, 1.]; B = [name + '_%d' % (i + 1) for i in range(4)]
    for u, n in zip(at, B):
        p0, a0 = spine(u)
        def move(f, u=u, a0=a0, p0=p0):
            g, c, w = life(f); p, a = spine(u, g, c); return p, Matrix.Rotation(a - a0, 3, side), (w if g > .02 else .001,) * 3
        rig.bone(n, p0, None, move)
    def share(u):
        for i in range(3):
            if u <= at[i + 1] or i == 2: t = min(1, (u - at[i]) / (at[i + 1] - at[i])); return {B[i]: 1 - t, B[i + 1]: t}
    long_ = []
    for j in range(nv + 1): x = 2 * j / nv - 1; long_.append((.66 + .34 * (.5 + .5 * cos(tau * (fingers * (x + 1) / 2 + .5))) ** .8) * (1 - .16 * x * x + .05 * sin(5 * x + ph)))
    rows = [[], []]; W = [[], []]
    for i in range(nu + 1):
        for k in (0, 1):
            row = []; ws = []
            for j in range(nv + 1):
                u = i / nu * long_[j]; x = 2 * j / nv - 1; p, a = spine(u); normal = out * cos(a) - Z * sin(a); half = width / 2 * (1 - .22 * u + .34 * (1 - u) ** 3); th = width * (.105 * (1 - u) + .022) * (1 - .55 * x * x)
                ridge = .035 * width * cos(tau * fingers * (x + 1) / 2 + pi) * u
                row.append(p + side * x * half - normal * (.42 * x * x * half * (1 - .3 * u) + ridge) + normal * (th if k else -th)); ws.append(share(u))
            rows[k].append(row); W[k].append(ws)
    b.mat = 'Burst jet'; cut = V((r.random(), r.random()))
    def run(k):
        def at_(i, j): u = i / nu * long_[j]; x = 2 * j / nv - 1; return (cut.x + .5 * k + (x + 1) / 2 * width / 17, cut.y + u * L / 13, .16 + .30 * k + .72 * smooth(.35, .95, u), max(0, .74 * smooth(.52, 1.02, u) + .34 * smooth(.80, 1., abs(x)) * smooth(.1, .4, u)))
        return at_
    for k in (0, 1): b.water(rows[k], run(k), lambda i, j: mix(mix(DEEP, JADE, i / nu * 2), PALE, i / nu * 1.4 - .4), [w for q in W[k] for w in q])
    b.mat = 'Burst foam'
    for g in range(fingers):                    # drops tear off at the end of every finger
        j = min(nv, int(round((g + .5) * nv / fingers))); p = (rows[0][nu][j] + rows[1][nu][j]) / 2; d = (p - (rows[0][nu - 1][j] + rows[1][nu - 1][j]) / 2).normalized(); q = width * r.uniform(.032, .048); b.bone = B[3]
        for i in range(drops + 3): z = q * r.uniform(.45, 1.) * (1 - .1 * i); b.drop(p + d * q * (i * 1.5 - 2) + side * r.uniform(-2.6, 2.6) * q - Z * i * q * .35 + Z * r.uniform(-1, 1) * q, z, d - Z * .12 * i, r.uniform(1.2, 2.2))
    b.bone = 'root'


# ---- cracks
def hurry(t): return t if t < 85 else 85 + 16 * (1 - exp(-(t - 85) / 16))        # the last ones get faster and faster, so all are open by frame 109


def crack(b, rig, name, start, heading, length, width, seed, begin, speed, limit=None, turn=26, taper=True, forks=True, h=.30, unit=11.):
    """A jagged crack that runs over the wall from start (v, s). heading 0 is east, 90 is down the valley side. It opens from its beginning, speed is metres a frame.
    Returns its corner points with the frame when the crack gets there."""
    r = random.Random(seed); pts = [V(start)]; a = heading; side = 1; walked = 0; log = [(V(start), begin)]
    while walked < length:
        step = r.uniform(1.5, 3.1) * (.7 + .3 * width); side = -side; q = radians(a + side * r.uniform(turn * .5, turn * 1.5)); p = pts[-1] + V((cos(q), sin(q))) * step
        if limit and not limit(*p): break
        pts.append(p); walked += step; a = heading + (a - heading) * .8 + r.uniform(-7, 7); log.append((p.copy(), begin + walked / speed))
    if len(pts) < 3: return log
    total = walked; run = 0; i = 0; piece = 0; wide = lambda q: width * ((1 - .86 * q / total) if taper else 1) * (.35 + .65 * min(1, q / 1.2 + .4))
    dist = [0]
    for p, q in zip(pts, pts[1:]): dist.append(dist[-1] + (q - p).length)
    def side_of(j):
        d = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]).normalized(); return V((-d.y, d.x))
    while i < len(pts) - 1:
        j = i + 1
        while j < len(pts) - 1 and dist[j] - dist[i] < unit: j += 1
        bone = '%s_%d' % (name, piece + 1); p, q = on(*pts[i], h), on(*pts[j], h); x = (q - p).normalized(); up = frame(*pts[i]).col[2]; y = up.cross(x).normalized(); t0 = hurry(begin + dist[i] / speed); t1 = hurry(begin + dist[j] / speed)
        def move(f, p=p, t0=t0, t1=t1):
            g = max(0, min(1, (f - t0) / max(1.5, t1 - t0))); o_ = smooth(t0, t1 + 7, f); return (p - Z * (1.5 if g <= 0 else 0), Matrix.Identity(3), (max(.001, g), .25 + .75 * o_ if g > 0 else .001, .2 + .8 * o_))
        rig.bone(bone, p, Matrix((x, y, x.cross(y))).transposed(), move); b.bone = bone; b.mat = 'Concrete • wet'; rows = []; n0 = 2
        for k in range(i, j + 1):              # both edges are torn on their own, with a point more between two corners
            for q in range(n0 if k < j else 1):
                t = q / n0; c = pts[k].lerp(pts[min(k + 1, j)], t); n = (side_of(k) * (1 - t) + side_of(min(k + 1, len(pts) - 1)) * t).normalized(); w = wide(dist[k] + (dist[min(k + 1, j)] - dist[k]) * t) / 2; fixed = k == j or (k == i and not q)
                g = [1. if fixed else r.uniform(.62, 1.5) for _ in (0, 1)]; e = [(.5 if fixed else r.uniform(.25, .75)) * (.25 + .35 * w) for _ in (0, 1)]; up = frame(*c).col[2]; at = lambda o_, z: on(*(c + n * o_), 0) + up * z
                rows.append([at(-w * g[0] - e[0], h - .13), at(-w * g[0], h + .07), at(-w * g[0] * .80, h), at(0, h - .02), at(w * g[1] * .80, h), at(w * g[1], h + .07), at(w * g[1] + e[1], h - .13)])
        tint = [r.random() for _ in range(99)]
        b.grid(rows, lambda u, k: (mix('9fb0b8', 'd3dddd', tint[u]), '3b4c56', '101c26', '0a141c', '4a5c66', mix('879aa3', 'b4c2c7', tint[u + 30]))[k], False, weight=bone, closed=False)
        for k in range(i, j):                  # loose crumbs along the edge
            if r.random() < .55 and wide(dist[k]) > .5 and abs(pts[k].x) > 12.5:      # none where the ride comes through
                n = side_of(k) * r.choice((-1, 1)); c = pts[k] + n * (wide(dist[k]) * .5 + r.uniform(.5, 1.3)); z = r.uniform(.22, .5); R = Matrix.Rotation(r.uniform(0, 3), 3, 'Z') @ Matrix.Rotation(r.uniform(-.5, .5), 3, 'X'); b.box(on(*c, h + z * .2), (z * 2.2, z * 1.6, z * 1.2), mix('93a5ad', 'c6d1d3', r.random()), R, .05)
        i = j; piece += 1
    b.bone = 'root'
    if forks:
        for k in range(3, len(pts) - 2, 3):
            if r.random() < .8: crack(b, rig, '%s_f%d' % (name, k), pts[k], heading + r.choice((-1, 1)) * r.uniform(38, 74), min(length * .32, r.uniform(4, 13)), wide(dist[k]) * .62, seed * 31 + k, begin + dist[k] / speed + 2, speed * .8, limit, turn, True, False, h - .02, 14.)
    return log
