"""Shared set-up of the Speed Trap: the mesh kit of the lifeguard tower with this tower's own paint, and the finished parts of both towers.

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
FLASH = []                 # the see-through material


def materials():
    """M_SpeedTrap_Paint and _Glow share one colour and one roughness/metal map. _Flash is the see-through burst."""
    images = []
    for name in ('SpeedTrap_Paint', 'SpeedTrap_ORM'):
        i = bpy.data.images.load('%s/maps/%s.png' % (HERE, name), check_existing=True)
        i.pack()
        images.append(i)
    images[1].colorspace_settings.name = 'Non-Color'
    for name in ('M_SpeedTrap_Paint', 'M_SpeedTrap_Glow', 'M_SpeedTrap_Flash'):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nodes, link = m.node_tree.nodes, m.node_tree.links.new
        shader = nodes['Principled BSDF']
        if name.endswith('Flash'):
            shader.inputs['Base Color'].default_value = (1, .96, .80, 1)
            shader.inputs['Emission Color'].default_value = (1, .95, .78, 1)
            shader.inputs['Emission Strength'].default_value = 2.2
            shader.inputs['Alpha'].default_value = .55
            m.surface_render_method = 'BLENDED'
            FLASH.append(m)
            continue
        colour = nodes.new('ShaderNodeTexImage')
        colour.image = images[0]
        colour.location = (-700, 300)
        link(colour.outputs[0], shader.inputs['Base Color'])
        if name.endswith('Glow'):
            link(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = 1.1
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
    """Everything until the next space() is written in the axes of one of the old towers."""
    mesh.G.XF = matrix


def part(name, bone, pivot=(0, 0, 0), angle=45):
    """Closes the piece that was just built. It follows one bone."""
    mesh.P.clear()
    o = done(name, pivot, None, angle)
    del o['pivot']
    PARTS[name] = (o, bone)
    return o


def borrow(folder, names, matrix):
    """Finished parts of a tower, with their own paint, moved to their new place. names: part -> bone."""
    path = '%s/%s/%s.blend' % (ART, folder, folder)
    with bpy.data.libraries.load(path) as (there, here):
        here.objects = list(names)
        extra = [n for n in there.objects if n in ('GL_Root', 'GL_Sway', 'GL_Crane', 'GL_Yaw', 'GL_Pitch')]
    got = {o.name.split('.')[0]: o for o in here.objects}
    for o in bpy.data.objects:                              # the parents came along
        if o.name not in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    world = {n: o.matrix_world.copy() for n, o in got.items()}
    if 'GL_KO_Counter' in world:                            # the sign that is swapped in takes the same place
        world['GL_KO_Counter'] = world['GL_Counter'].copy()
    for n, o in got.items():
        o.parent = None
        o.animation_data_clear()
        for k in list(o.keys()):
            del o[k]
        o.data.transform(Matrix.Translation(-(matrix @ world[n].translation)) @ matrix @ world[n])
        o.matrix_world = Matrix.Translation(matrix @ world[n].translation)
        o.hide_render = o.hide_viewport = False
        PARTS[n] = (o, names[n])
    keep = {o for o, _ in PARTS.values()}
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o)
    return got


def box(p, size, tile, bevel=0, ax=(X, Y, Z), radius=0):
    """The box of the kit with one cut instead of three on every plain corner."""
    a, c, h = size
    slab(p, *ax, rect(a, c, radius or bevel, 3 if radius else 1), h, tile, bevel, radius > 0)


def letters(words, middle, height, depth, tile, facing=-1, width=None):
    """Thick letters from the game's own font, as a mesh. facing: -1 to the front, 1 to the back."""
    font = bpy.data.fonts.load(ART + '/screens/fonts/BowlbyOne-Regular.ttf')
    curve = bpy.data.curves.new('letters', 'FONT')
    curve.body, curve.font = words, font
    curve.align_x, curve.align_y = 'CENTER', 'CENTER'
    curve.extrude, curve.resolution_u = .10, 3               # no bevel: it grows spikes on the sharp corners of an N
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
    G.vs.extend([middle + V((-facing * x, facing * z, y)) for x, y, z in flat])
    for f in m.polygons:
        side = abs(f.normal.z) < .5
        uv = [(.5 + .45 * sin(flat[i][0]), .5 + .45 * flat[i][1] / height * 1.9) for i in f.vertices]
        face([base + i for i in f.vertices], tile[1] if side else tile[0], uv, False)
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(m)
    bpy.data.curves.remove(curve)
    bpy.data.fonts.remove(font)


def picture(middle, right, up, w, h, tile, sub=None, back=None):
    """One flat picture. right and up are directions as the viewer sees them."""
    p, u, v = V(middle), V(right).normalized(), V(up).normalized()
    i = len(G.vs)
    G.vs.extend([p - u * w / 2 - v * h / 2, p + u * w / 2 - v * h / 2, p + u * w / 2 + v * h / 2, p - u * w / 2 + v * h / 2])
    G.sub = sub
    face([i, i + 1, i + 2, i + 3], tile, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    G.sub = None
    if back is not None:
        face([i + 3, i + 2, i + 1, i], back, [(0, 0), (1, 0), (1, 1), (0, 1)], False)


def beam(a, b, size, tile, bevel=.04):
    """A straight painted beam, size = (across, deep)."""
    a, b = V(a), V(b)
    box((a + b) * .5, (size[0], size[1], (b - a).length), tile, bevel, frame(b - a))
