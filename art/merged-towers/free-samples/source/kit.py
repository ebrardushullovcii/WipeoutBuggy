"""Shared set-up of Free Samples: the mesh kit of the lifeguard tower with this tower's own paint, plus clear ice and thick letters.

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
PARTS = {}                 # name: (object, bone)
_paint_face = mesh.face


def face(ids, m, uv=None, smooth=True):
    """The face of the kit. Clear ice doesn't live on the painted map."""
    if m != CLEAR: return _paint_face(ids, m, uv, smooth)
    G.fs.append(list(ids)); G.sm.append(smooth); G.mi.append(2)
    G.uvs.extend([(.5, .5)] * len(ids))


mesh.face = face


def materials():
    """M_Free_Paint and _Glow share one colour and one roughness/metal map. _Ice is see-through."""
    mesh.MATS.clear()
    images = {}
    for name in ('Paint', 'ORM'):
        i = bpy.data.images.load('%s/maps/Free_%s.png' % (HERE, name), check_existing=True)
        i.pack()
        images[name] = i
    images['ORM'].colorspace_settings.name = 'Non-Color'
    for name in ('Paint', 'Glow', 'Ice'):
        m = bpy.data.materials.new('M_Free_' + name)
        m.use_nodes = True
        nodes, link = m.node_tree.nodes, m.node_tree.links.new
        shader = nodes['Principled BSDF']
        mesh.MATS.append(m)
        if name == 'Ice':
            shader.inputs['Base Color'].default_value = (.42, .83, 1, 1)
            shader.inputs['Roughness'].default_value = .08
            shader.inputs['Alpha'].default_value = .38
            m.surface_render_method = 'BLENDED'
            continue
        colour = nodes.new('ShaderNodeTexImage')
        colour.image = images['Paint']
        colour.location = (-700, 300)
        link(colour.outputs[0], shader.inputs['Base Color'])
        if name == 'Glow':
            link(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = 1.1
            shader.inputs['Roughness'].default_value = .4
        if name == 'Paint':
            orm = nodes.new('ShaderNodeTexImage')
            orm.image = images['ORM']
            orm.location = (-700, -50)
            split = nodes.new('ShaderNodeSeparateColor')
            split.location = (-380, -50)
            link(orm.outputs[0], split.inputs[0])
            link(split.outputs[1], shader.inputs['Roughness'])
            link(split.outputs[2], shader.inputs['Metallic'])


def part(name, bone, pivot=(0, 0, 0), angle=45):
    """Closes the piece that was just built. It follows one bone."""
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


def letters(words, height, depth, tile, place, width=None):
    """Thick letters from the game's own font, as a mesh. place(x, z, out) says where a point of the flat word goes."""
    font = bpy.data.fonts.load(ART + '/screens/fonts/BowlbyOne-Regular.ttf')
    curve_ = bpy.data.curves.new('letters', 'FONT')
    curve_.body, curve_.font = words, font
    curve_.align_x, curve_.align_y = 'CENTER', 'CENTER'
    curve_.extrude, curve_.resolution_u = .10, 2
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
        side = abs(f.normal.z) < .5
        if f.normal.z < -.5: continue                           # nobody sees the back of a letter
        uv = [(.5 + .45 * sin(flat[i][0]), .5 + .45 * flat[i][1] / height * 1.9) for i in f.vertices]
        face([base + i for i in f.vertices], tile[1] if side else tile[0], uv, False)
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(m)
    bpy.data.curves.remove(curve_)
    bpy.data.fonts.remove(font)


def flat_word(middle, facing=-1):
    """Letters on a flat wall. facing: -1 to the front, 1 to the back."""
    middle = V(middle)
    return lambda x, z, out: middle + V((-facing * x, facing * out, z))


def picture(middle, right, up, w, h, tile):
    """One flat picture. right and up are directions as the viewer sees them."""
    p, u, v = V(middle), V(right).normalized(), V(up).normalized()
    i = len(G.vs)
    G.vs.extend([p - u * w / 2 - v * h / 2, p + u * w / 2 - v * h / 2, p + u * w / 2 + v * h / 2, p - u * w / 2 + v * h / 2])
    face([i, i + 1, i + 2, i + 3], tile, [(0, 0), (1, 0), (1, 1), (0, 1)], False)


def crystal(p, d, h, r, tile=None, n=6):
    """An ice crystal: slim foot, fat middle, sharp tip."""
    u, v, w = frame(d)
    p = V(p)
    rows = [[p + w * h * f + g * r * (u * cos(i * tau / n) + v * sin(i * tau / n)) + u * r * .2 * f for i in range(n)] for f, g in ((0, .5), (.21, 1), (.72, .84), (1, .04))]
    join(rows, tile or ice, n, False, colors=lambda i, j: tile or ((ice, frost, ice, snow, ice, frost)[(i + j) % 6]))


def icicles(a, b, count, seed, longest=.9, r=.13):
    """A row of icicles hanging between two points, under a lip of snow."""
    a, b, R = V(a), V(b), random.Random(seed)
    for k in range(count):
        p = a.lerp(b, (k + R.uniform(.25, .75)) / count)
        crystal(p + Z * .06, -Z, longest * R.uniform(.35, 1), r * R.uniform(.7, 1.15), None, 5)
