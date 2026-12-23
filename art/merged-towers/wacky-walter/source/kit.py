"""Shared set-up of Wacky Walter: the mesh kit of the lifeguard tower with this tower's own paint, plus tubes of cloth, flaps and thick letters.

Only reads the other folders. Metres, Z up, fronts face -Y.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
sys.dont_write_bytecode = True


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# the kit asks for "tiles". It gets the ones of this folder
_load('tiles', HERE + '/tiles.py')
mesh = _load('lifeguard_kit', ART + '/lifeguard-tower/source/kit.py')
globals().update({k: v for k, v in vars(mesh).items() if not k.startswith('__')})
SRC, D = HERE, HOME
PARTS = {}                 # name: (object, bone). A bone with a star is a chain: the piece bends along it


def materials():
    """M_Walter_Paint and M_Walter_Glow share one colour map. The paint also has a roughness/metal map."""
    mesh.MATS.clear()
    images = {}
    for name in ('Paint', 'ORM'):
        i = bpy.data.images.load('%s/maps/Walter_%s.png' % (HERE, name), check_existing=True)
        i.pack()
        images[name] = i
    images['ORM'].colorspace_settings.name = 'Non-Color'
    for name in ('Paint', 'Glow'):
        m = bpy.data.materials.new('M_Walter_' + name)
        m.use_nodes = True
        nodes, link = m.node_tree.nodes, m.node_tree.links.new
        shader = nodes['Principled BSDF']
        mesh.MATS.append(m)
        colour = nodes.new('ShaderNodeTexImage')
        colour.image = images['Paint']
        colour.location = (-700, 300)
        link(colour.outputs[0], shader.inputs['Base Color'])
        if name == 'Glow':
            link(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = 1.1
            shader.inputs['Roughness'].default_value = .4
        else:
            orm = nodes.new('ShaderNodeTexImage')
            orm.image = images['ORM']
            orm.location = (-700, -50)
            split = nodes.new('ShaderNodeSeparateColor')
            split.location = (-380, -50)
            link(orm.outputs[0], split.inputs[0])
            link(split.outputs[1], shader.inputs['Roughness'])
            link(split.outputs[2], shader.inputs['Metallic'])


def part(name, bone, pivot=(0, 0, 0), angle=45):
    """Closes the piece that was just built. It follows one bone, or a chain of them."""
    mesh.P.clear()
    o = done(name, pivot, None, angle)
    del o['pivot']
    PARTS[name] = (o, bone)
    return o


def box(p, size, tile, bevel=0, ax=(X, Y, Z), radius=0):
    """The box of the kit with one cut instead of three on every plain corner."""
    a, c, h = size
    slab(p, *ax, rect(a, c, radius or bevel, 3 if radius else 1), h, tile, bevel, radius > 0)


def beam(a, b, size, tile, bevel=.04):
    a, b = V(a), V(b)
    box((a + b) * .5, (size[0], size[1], (b - a).length), tile, bevel, frame(b - a))


def wide_face(ids, m, uv, smooth=False):
    """A face with a picture that covers two spaces of the map."""
    x, y = m % GRID, GRID - 1 - m // GRID
    G.fs.append(list(ids)); G.sm.append(smooth); G.mi.append(0)
    G.uvs.extend([((x + .006 + (WIDE[NAMES[m]] - .012) * u) / GRID, (y + .006 + .988 * v) / GRID) for u, v in uv])


def sheet(at, nu, nv, tile, uv=None, colors=None, back=None):
    """A surface from at(u, v), both from 0 to 1. back: paint of the other side, for loose cloth."""
    for side in ((1,) if back is None else (1, -1)):
        b = len(G.vs)
        G.vs.extend([V(at(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)])
        for j in range(nv):
            for i in range(nu):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)][::side]
                m = back if side < 0 else colors(i, j) if colors else tile
                face([b + y * (nu + 1) + x for x, y in q], m, [uv(x / nu, y / nv) if uv else (x / nu, y / nv) for x, y in q])


def letters(words, height, depth, tile, place, width=None):
    """Thick letters from the game's own font, as a mesh. place(x, z, out) says where a point of the flat word goes."""
    font = bpy.data.fonts.load(ART + '/screens/fonts/BowlbyOne-Regular.ttf')
    curve_ = bpy.data.curves.new('letters', 'FONT')
    curve_.body, curve_.font = words, font
    curve_.align_x, curve_.align_y = 'CENTER', 'CENTER'
    curve_.extrude, curve_.resolution_u = .10, 3
    curve_.space_character = 1.05
    o = bpy.data.objects.new('letters', curve_)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    xs, ys = [v.co.x for v in m.vertices], [v.co.y for v in m.vertices]
    sy = height / (max(ys) - min(ys))
    sx = width / (max(xs) - min(xs)) if width else sy
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    base = len(G.vs)
    flat = [((v.co.x - cx) * sx, (v.co.y - cy) * sy, (v.co.z / .10 + 1) * depth / 2) for v in m.vertices]
    G.vs.extend([V(place(*p)) for p in flat])
    for f in m.polygons:
        if f.normal.z < -.5: continue                           # nobody sees the back of a letter
        uv = [(.5 + .45 * sin(flat[i][0]), .5 + .45 * flat[i][1] / height * 1.9) for i in f.vertices]
        face([base + i for i in f.vertices], tile[1] if abs(f.normal.z) < .5 else tile[0], uv, False)
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(m)
    bpy.data.curves.remove(curve_)
    bpy.data.fonts.remove(font)


def picture(middle, right, up, w, h, tile):
    """One flat picture. right and up are directions as the viewer sees them."""
    p, u, v = V(middle), V(right).normalized(), V(up).normalized()
    i = len(G.vs)
    G.vs.extend([p - u * w / 2 - v * h / 2, p + u * w / 2 - v * h / 2, p + u * w / 2 + v * h / 2, p - u * w / 2 + v * h / 2])
    (wide_face if NAMES[tile] in WIDE else face)([i, i + 1, i + 2, i + 3], tile, [(0, 0), (1, 0), (1, 1), (0, 1)], False)


# ---------------------------------------------------------------- tubes full of air

class Line:
    """A curve you can walk along in metres. Each point has a frame that never twists around the curve."""

    def __init__(self, points, front=F):
        self.p = [V(q) for q in points]
        self.run = [0]
        for a, b in zip(self.p, self.p[1:]): self.run.append(self.run[-1] + (b - a).length)
        self.long = self.run[-1]
        n = len(self.p)
        w = [(self.p[min(i + 1, n - 1)] - self.p[max(i - 1, 0)]).normalized() for i in range(n)]
        v = (V(front) - w[0] * w[0].dot(front)).normalized()
        self.q = [Matrix((v.cross(w[0]) * -1, v * -1, w[0])).transposed().to_quaternion()]     # X to the side, -Y to the front, Z along
        for a, b in zip(w, w[1:]): self.q.append(a.rotation_difference(b) @ self.q[-1])

    def at(self, s):
        """Point and turn, s metres from the start. Goes straight on past both ends."""
        i = max(0, min(len(self.p) - 2, sum(r <= s for r in self.run) - 1))
        t = (s - self.run[i]) / (self.run[i + 1] - self.run[i])
        p = self.p[i].lerp(self.p[i + 1], t)
        return p, self.q[i].slerp(self.q[i + 1], max(0, min(1, t)))

    def on(self, s, angle, r):
        """A point r metres from the middle. Angle 0 is the front, + goes to the side of +X."""
        p, q = self.at(s)
        return p + q @ V((r * sin(angle), -r * cos(angle), 0))


def bezier(a, b, c, d, n=24):
    return curve(a, b, c, d, n)


def sock(line, radius, a, b, tile, n=48, step=.22, seams=(), colors=None, wide=1, tall=2.2, puff=.05):
    """A tube of cloth around a line, from a to b. It is pulled in at the seams and crumples a bit there."""
    k = max(2, int((b - a) / step))
    rows = []
    for j in range(k + 1):
        s = a + (b - a) * j / k
        near = min([abs(s - q) for q in seams] + [9])
        pinch = max(0, 1 - near / .55)
        row = []
        for i in range(n):
            t = tau * i / n
            r = radius(s) * (1 - puff * pinch ** 2 + pinch * .012 * sin(13 * t + 2.1 * s) + .010 * sin(3 * t + 1.7 * s) * sin(1.1 * s))
            row.append(line.on(s, t, r))
        rows.append(row)
    base = len(G.vs)
    G.vs.extend(sum(rows, []))
    fold = lambda x: abs((x + 1) % 2 - 1)                       # the cloth is mirrored where a picture ends
    for j in range(k):
        s0, s1 = a + (b - a) * j / k, a + (b - a) * (j + 1) / k
        band = int((s0 + s1) / 2 / tall)
        v0, v1 = (s0 / tall - band, s1 / tall - band) if band % 2 == 0 else (band + 1 - s0 / tall, band + 1 - s1 / tall)
        for i in range(n):
            half = int((i + .5) / n * 2 * wide)
            u0, u1 = ((x / n * 2 * wide - half) if half % 2 == 0 else (half + 1 - x / n * 2 * wide) for x in (i, i + 1))
            q = (i + 1) % n
            face([base + j * n + i, base + j * n + q, base + (j + 1) * n + q, base + (j + 1) * n + i], colors(i, (s0 + s1) / 2) if colors else tile, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def hem(line, radius, s, tile, thick=.09, n=48):
    """A rolled edge around a tube."""
    pts = [line.on(s, tau * i / n, radius + thick * .4) for i in range(n)]
    pipe(pts, thick, tile, 7, True)
