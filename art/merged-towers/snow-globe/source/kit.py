"""Shared set-up of the Snow Globe: the mesh kit of the lifeguard tower with this tower's own paint, and the finished parts of the freezer and the fan.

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


_load('tiles', HERE + '/tiles.py')                       # the kit asks for "tiles". It gets the ones of this folder
from tiles import SMALL                                  # noqa: E402
mesh = _load('lifeguard_kit', ART + '/lifeguard-tower/source/kit.py')
globals().update({k: v for k, v in vars(mesh).items() if not k.startswith('__')})
moves = _load('snow_globe_moves', HERE + '/moves.py')
SRC, D = HERE, HOME
PARTS = {}                                               # name: (object, bone). A bone of None means weights are already there
SOFT = {}                                                # the see-through materials, and ice


def materials():
    """M_SnowGlobe_Paint and _Glow share one colour map. _Glass is the globe, _Air the wind and the shine on the glass."""
    images = []
    for name in ('SnowGlobe_Paint', 'SnowGlobe_ORM'):
        i = bpy.data.images.load('%s/maps/%s.png' % (HERE, name), check_existing=True)
        i.pack()
        images.append(i)
    images[1].colorspace_settings.name = 'Non-Color'
    ice = SOFT['frozen'] = bpy.data.materials.new('M_SnowGlobe_Frozen')          # the three regulars in the globe
    ice.use_nodes = True
    skin_ = ice.node_tree.nodes.new('ShaderNodeTexImage')
    skin_.image = bpy.data.images.load(HERE + '/maps/SnowGlobe_Frozen.png', check_existing=True)
    skin_.image.pack()
    skin_.location = (-700, 300)
    ice.node_tree.links.new(skin_.outputs[0], ice.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    ice.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .22
    for name in ('M_SnowGlobe_Paint', 'M_SnowGlobe_Glow', 'M_SnowGlobe_Glass', 'M_SnowGlobe_Air'):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nodes, link = m.node_tree.nodes, m.node_tree.links.new
        shader = nodes['Principled BSDF']
        if name.endswith(('Glass', 'Air')):
            glass = name.endswith('Glass')
            shader.inputs['Base Color'].default_value = (.62, .90, 1, 1) if glass else (.86, .95, 1, 1)
            shader.inputs['Alpha'].default_value = .24 if glass else .46
            shader.inputs['Roughness'].default_value = .04 if glass else .55
            if not glass:
                shader.inputs['Emission Color'].default_value = (.85, .95, 1, 1)
                shader.inputs['Emission Strength'].default_value = .25
            m.surface_render_method = 'BLENDED'
            if glass:                                       # clear in the middle, milky at the edge
                edge, scale = nodes.new('ShaderNodeLayerWeight'), nodes.new('ShaderNodeMapRange')
                edge.inputs['Blend'].default_value = .32
                scale.inputs['To Min'].default_value, scale.inputs['To Max'].default_value = .09, .72
                link(edge.outputs['Facing'], scale.inputs['Value'])
                link(scale.outputs['Result'], shader.inputs['Alpha'])
            SOFT['glass' if glass else 'air'] = m
            continue
        colour = nodes.new('ShaderNodeTexImage')
        colour.image = images[0]
        colour.location = (-700, 300)
        link(colour.outputs[0], shader.inputs['Base Color'])
        if name.endswith('Glow'):
            link(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = 1.6
            shader.inputs['Roughness'].default_value = .4
        else:
            orm = nodes.new('ShaderNodeTexImage')
            orm.image = images[1]
            orm.location = (-700, -50)
            split = nodes.new('ShaderNodeSeparateColor')
            split.location = (-380, -50)
            link(orm.outputs[0], split.inputs[0])
            link(split.outputs[1], shader.inputs['Roughness'])
            link(split.outputs[2], shader.inputs['Metallic'])
        mesh.MATS.append(m)


def space(matrix=None):
    """Everything until the next space() is written in the axes of this matrix."""
    mesh.G.XF = matrix


def part(name, bone, pivot=(0, 0, 0), angle=45, soft=None):
    """Closes the piece that was just built. It follows one bone. soft: 'glass' or 'air'."""
    mesh.P.clear()
    o = done(name, pivot, None, angle)
    del o['pivot']
    if soft:
        o.data.materials.clear()
        o.data.materials.append(SOFT[soft])
        o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    PARTS[name] = (o, bone)
    return o


def adopt(name, o, bone):
    o.name = o.data.name = name
    PARTS[name] = (o, bone)


def borrow(file, names, matrix, state=None):
    """Finished parts of a tower with their own paint, moved to their new place. names: part -> bone."""
    with bpy.data.libraries.load('%s/%s/%s.blend' % (ART, file, file)) as (there, here): here.objects = list(names)
    got = {o.name.split('.')[0]: o for o in here.objects}
    for o in bpy.data.objects:                              # the parents came along
        if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    place = {n: o.matrix_world.copy() for n, o in got.items()}
    for n, o in got.items():
        o.parent = None
        o.animation_data_clear()
        for k in list(o.keys()): del o[k]
        o.data = o.data.copy()
        o.data.uv_layers[0].name = 'UVMap'
        o.data.transform(matrix @ place[n])
        o.matrix_world = Matrix.Identity(4)
        o.hide_render = o.hide_viewport = False
        PARTS[n] = (o, names[n])
    keep = {o for o, _ in PARTS.values()}
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o)
    return got


def loose(me):
    """Loose bits of a mesh: lists of vertex numbers."""
    top = list(range(len(me.vertices)))

    def find(a):
        while top[a] != a:
            top[a] = top[top[a]]
            a = top[a]
        return a
    for e in me.edges:
        a, b = find(e.vertices[0]), find(e.vertices[1])
        if a != b: top[a] = b
    out = {}
    for v in range(len(me.vertices)): out.setdefault(find(v), []).append(v)
    return list(out.values())


def cut(name, pieces, bone):
    """Takes loose bits out of a borrowed part, so that they can move on their own. pieces(middle, count) says which."""
    o = PARTS[name][0]
    chosen = set()
    for bit in loose(o.data):
        middle = sum((o.data.vertices[i].co for i in bit), V((0, 0, 0))) / len(bit)
        if pieces(middle, len(bit)): chosen |= set(bit)
    assert chosen, (name, bone)
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    for q, inside in ((c, True), (o, False)):
        bm = bmesh.new()
        bm.from_mesh(q.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.index in chosen) != inside], context='VERTS')
        bm.to_mesh(q.data)
        bm.free()
    adopt('%s_%s' % (name, bone), c, bone)
    return c


def box(p, size, tile, bevel=0, ax=(X, Y, Z), radius=0):
    """The box of the kit with one cut instead of three on every plain corner."""
    a, c, h = size
    slab(p, *ax, rect(a, c, radius or bevel, 3 if radius else 1), h, tile, bevel, radius > 0)


def picture(middle, right, up, w, h, tile, sub=None, back=None):
    """One flat picture. right and up are directions as the viewer sees them."""
    p, u, v = V(middle), V(right).normalized(), V(up).normalized()
    i = len(G.vs)
    G.vs.extend([p - u * w / 2 - v * h / 2, p + u * w / 2 - v * h / 2, p + u * w / 2 + v * h / 2, p - u * w / 2 + v * h / 2])
    G.sub = sub
    face([i, i + 1, i + 2, i + 3], tile, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    G.sub = None
    if back is not None: face([i + 3, i + 2, i + 1, i], back, [(0, 0), (1, 0), (1, 1), (0, 1)], False)


def bent(z, h, r, a0, a1, tile, n=10, sub=None, lean=0):
    """A picture bent around the middle axis. Angles in degrees from the front, + to the right. lean: how much further in its upper edge is."""
    i = len(G.vs)
    G.sub = sub
    for k in range(n + 1):
        a = radians(a0 + (a1 - a0) * k / n)
        for dz, q in ((-h / 2, r), (h / 2, r - lean)): G.vs.append(V((q * sin(a), -q * cos(a), z + dz)))
    for k in range(n): face([i + 2 * k, i + 2 * k + 2, i + 2 * k + 3, i + 2 * k + 1], tile, [(k / n, 0), ((k + 1) / n, 0), ((k + 1) / n, 1), (k / n, 1)])
    G.sub = None
