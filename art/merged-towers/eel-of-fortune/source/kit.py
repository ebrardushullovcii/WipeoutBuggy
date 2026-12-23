"""Shared set-up of the Eel of Fortune: the mesh kit of the lifeguard tower with this tower's own paint, and the finished parts of both old towers.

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
PARTS = {}                 # name: (object, bone)
BULBS = {}                 # A and B: two glowing materials, so the game can let them blink in turns
RIPTIDE = {'01 • Dock and accumulator': 'RT_Dock', '02 • Slew carriage [Z]': 'RT_Carriage', '03 • Riptide nozzle [X]': 'RT_Gun'}


def materials():
    """M_Eel_Paint has the colour and the roughness/metal map. The bulbs use the colour map only."""
    images = []
    for name in ('Eel_Paint', 'Eel_ORM'):
        i = bpy.data.images.load('%s/maps/%s.png' % (HERE, name), check_existing=True)
        i.pack()
        images.append(i)
    images[1].colorspace_settings.name = 'Non-Color'
    for name in ('M_Eel_Paint', 'M_Eel_Bulbs_A', 'M_Eel_Bulbs_B'):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nodes, link = m.node_tree.nodes, m.node_tree.links.new
        shader = nodes['Principled BSDF']
        colour = nodes.new('ShaderNodeTexImage')
        colour.image = images[0]
        colour.location = (-700, 300)
        link(colour.outputs[0], shader.inputs['Base Color'])
        if 'Bulbs' in name:
            link(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = .8
            shader.inputs['Roughness'].default_value = .3
            BULBS[name[-1]] = m
            continue
        orm = nodes.new('ShaderNodeTexImage')
        orm.image = images[1]
        orm.location = (-700, -50)
        split = nodes.new('ShaderNodeSeparateColor')
        split.location = (-380, -50)
        link(orm.outputs[0], split.inputs[0])
        link(split.outputs[1], shader.inputs['Roughness'])
        link(split.outputs[2], shader.inputs['Metallic'])
        mesh.MATS.append(m)
    mesh.MATS.append(BULBS['A'])


def space(matrix=None):
    """Everything until the next space() is written in the axes of one of the old towers."""
    mesh.G.XF = matrix


def part(name, bone, pivot=(0, 0, 0), angle=45, bulbs=None):
    """Closes the piece that was just built. It follows one bone."""
    mesh.P.clear()
    o = done(name, pivot, None, angle)
    del o['pivot']
    if bulbs:
        for k, m in enumerate(o.data.materials):
            if 'Bulbs' in m.name: o.data.materials[k] = BULBS[bulbs]
    PARTS[name] = (o, bone)
    return o


def borrow(folder, names, matrix):
    """Finished parts of a tower, with their own paint, moved to their new place. names: part -> bone."""
    with bpy.data.libraries.load('%s/%s/%s.blend' % (ART, folder, folder)) as (there, here):
        here.objects = list(names)
    for o in bpy.data.objects:                              # the parents came along
        if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    got = dict(zip(names, here.objects))
    world = {n: o.matrix_world.copy() for n, o in got.items()}
    for n, o in got.items():
        o.parent = None
        o.animation_data_clear()
        for k in list(o.keys()): del o[k]
        at = Matrix.Translation(matrix @ world[n].translation)
        o.data.transform(at.inverted() @ matrix @ world[n])
        o.matrix_world = at
        o.data.uv_layers[0].name = 'UVMap'                  # one name everywhere, or joining makes two maps
        o.hide_render = o.hide_viewport = False
        o.name = o.data.name = RIPTIDE.get(n, n)
        PARTS[o.name] = (o, names[n])
    keep = {o for o, _ in PARTS.values()}
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o)


def box(p, size, tile, bevel=0, ax=(X, Y, Z), radius=0):
    """The box of the kit with one cut instead of three on every plain corner."""
    a, c, h = size
    slab(p, *ax, rect(a, c, radius or bevel, 3 if radius else 1), h, tile, bevel, radius > 0)


def beam(a, b, size, tile, bevel=.04):
    """A straight painted beam, size = (across, deep)."""
    a, b = V(a), V(b)
    box((a + b) * .5, (size[0], size[1], (b - a).length), tile, bevel, frame(b - a))


def raw(ids, uv, smooth=False):
    """A face that is placed on the whole map by hand, 0 to 1, for the wheel and the sash."""
    G.fs.append(list(ids))
    G.sm.append(smooth)
    G.mi.append(0)
    G.uvs.extend(uv)


def skin(rows, tile, uv, wrap=True):
    """A grid of points. uv(row, column) gives the place on the tile."""
    base, n = len(G.vs), len(rows[0])
    G.vs.extend(sum(rows, []))
    for j in range(len(rows) - 1):
        for i in range(n if wrap else n - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            face([base + r * n + c % n for r, c in q], tile, [uv(r, c) for r, c in q])


def letters(words, middle, height, depth, tile, facing=-1, width=None, up=0):
    """Thick letters from the game's own font, as a mesh. facing: -1 to the front, 1 to the back. up bends the line into an arch."""
    font = bpy.data.fonts.load(ART + '/screens/fonts/BowlbyOne-Regular.ttf')
    curve = bpy.data.curves.new('letters', 'FONT')
    curve.body, curve.font = words, font
    curve.align_x, curve.align_y = 'CENTER', 'CENTER'
    curve.extrude, curve.resolution_u = .10, 3
    curve.space_character = 1.04
    o = bpy.data.objects.new('letters', curve)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    xs, ys = [v.co.x for v in m.vertices], [v.co.y for v in m.vertices]
    sy = height / (max(ys) - min(ys))
    sx = width / (max(xs) - min(xs)) if width else sy
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    base, middle = len(G.vs), V(middle)
    flat = [((v.co.x - cx) * sx, (v.co.y - cy) * sy, v.co.z / .10 * depth / 2) for v in m.vertices]
    G.vs.extend([middle + V((-facing * x, facing * z, y + up * (1 - (2 * x / (width or 1)) ** 2))) for x, y, z in flat])
    for f in m.polygons:
        side = abs(f.normal.z) < .5
        uv = [(.5 + .45 * sin(flat[i][0]), .5 + .9 * flat[i][1] / height) for i in f.vertices]
        face([base + i for i in f.vertices], tile[1] if side else tile[0], uv, False)
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(m)
    bpy.data.curves.remove(curve)
    bpy.data.fonts.remove(font)


def picture(middle, right, up, w, h, tile, sub=None):
    """One flat picture. right and up are directions as the viewer sees them."""
    p, u, v = V(middle), V(right).normalized(), V(up).normalized()
    i = len(G.vs)
    G.vs.extend([p - u * w / 2 - v * h / 2, p + u * w / 2 - v * h / 2, p + u * w / 2 + v * h / 2, p - u * w / 2 + v * h / 2])
    G.sub = sub
    face([i, i + 1, i + 2, i + 3], tile, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    G.sub = None


def lamp(p, d, r, n=10):
    """A light bulb. Its holder belongs to the part it sits on, see socket_()."""
    lat(V(p) + V(d) * r * .1, d, [(0, r * .60), (r * .45, r), (r * 1.0, r * .92), (r * 1.42, r * .58), (r * 1.6, r * .06)], bulb, n, False)


def socket_(p, d, r, n=8):
    lat(p, d, [(-r * .3, r * .95), (r * .12, r * .95), (r * .3, r * .72)], socket, n)
