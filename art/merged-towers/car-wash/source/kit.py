"""Shared set-up of the Car Wash: the mesh kit of the lifeguard tower with this tower's own paint, and the finished parts of both towers.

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
BUBBLE = []                # the see-through material


def materials():
    """M_CarWash_Paint and _Glow share one colour and one roughness/metal map. _Bubble is see-through."""
    images = []
    for name in ('CarWash_Paint.jpg', 'CarWash_ORM.png'):
        i = bpy.data.images.load('%s/maps/%s' % (HERE, name), check_existing=True)
        i.pack()
        images.append(i)
    images[1].colorspace_settings.name = 'Non-Color'
    for name in ('M_CarWash_Paint', 'M_CarWash_Glow', 'M_CarWash_Bubble'):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nodes, link = m.node_tree.nodes, m.node_tree.links.new
        shader = nodes['Principled BSDF']
        if name.endswith('Bubble'):
            shader.inputs['Base Color'].default_value = (.72, .90, 1, 1)
            shader.inputs['Roughness'].default_value = .04
            shader.inputs['Alpha'].default_value = .26
            m.surface_render_method = 'BLENDED'
            BUBBLE.append(m)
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


def islands(bm):
    seen, out = set(), []
    for first in bm.verts:
        if first in seen: continue
        seen.add(first)
        todo, group = [first], []
        while todo:
            v = todo.pop()
            group.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
        out.append(group)
    return out


def borrow(folder, names, matrix, drop=None):
    """Finished parts of a tower, with their own paint, moved to their new place.

    names: object in the file -> (new name, bone). drop(name, low, high) throws loose pieces away, sizes in the old tower's axes.
    """
    with bpy.data.libraries.load('%s/%s/%s.blend' % (ART, folder, folder)) as (there, here):
        here.objects = list(names)
    got = dict(zip(names, here.objects))
    for o in bpy.data.objects:                              # the parents came along
        if o.name not in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    world = {n: o.matrix_world.copy() for n, o in got.items()}
    for n, o in got.items():
        o.parent = None
        o.animation_data_clear()
        for k in list(o.keys()): del o[k]
        o.data.transform(world[n])
        if drop:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            gone = [g for g in islands(bm) if drop(n, *[V([f(v.co[k] for v in g) for k in range(3)]) for f in (min, max)])]
            bmesh.ops.delete(bm, geom=sum(gone, []), context='VERTS')
            bm.to_mesh(o.data)
            bm.free()
        at = matrix @ world[n].translation
        o.data.transform(Matrix.Translation(-at) @ matrix)
        o.matrix_world = Matrix.Translation(at)
        o.hide_render = o.hide_viewport = False
        o.name = o.data.name = names[n][0]
        o.data.uv_layers[0].name = 'UVMap'                    # joining only keeps maps with the same name
        PARTS[names[n][0]] = (o, names[n][1])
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


def letters(words, middle, height, depth, tile, width=None):
    """Thick letters from the game's own font, as a mesh, readable from the front."""
    font = bpy.data.fonts.load(ART + '/screens/fonts/BowlbyOne-Regular.ttf')
    text = bpy.data.curves.new('letters', 'FONT')
    text.body, text.font = words, font
    text.align_x, text.align_y = 'CENTER', 'CENTER'
    text.extrude, text.resolution_u = .10, 2
    text.space_character = 1.04
    o = bpy.data.objects.new('letters', text)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    xs, ys = [v.co.x for v in m.vertices], [v.co.y for v in m.vertices]
    sy = height / (max(ys) - min(ys))
    sx = width / (max(xs) - min(xs)) if width else sy
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    base, middle = len(G.vs), V(middle)
    flat = [((v.co.x - cx) * sx, (v.co.y - cy) * sy, v.co.z / .10 * depth / 2) for v in m.vertices]
    G.vs.extend([middle + V((x, -z, y)) for x, y, z in flat])
    for f in m.polygons:
        side = abs(f.normal.z) < .5
        face([base + i for i in f.vertices], tile[1] if side else tile[0], [(.5 + .45 * sin(flat[i][0]), .5 + .45 * flat[i][1] / height * 1.9) for i in f.vertices], False)
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(m)
    bpy.data.curves.remove(text)
    bpy.data.fonts.remove(font)


def picture(middle, right, up, w, h, tile, sub=None):
    """One flat picture. right and up are directions as the viewer sees them."""
    p, u, v = V(middle), V(right).normalized(), V(up).normalized()
    i = len(G.vs)
    G.vs.extend([p - u * w / 2 - v * h / 2, p + u * w / 2 - v * h / 2, p + u * w / 2 + v * h / 2, p - u * w / 2 + v * h / 2])
    G.sub = sub
    face([i, i + 1, i + 2, i + 3], tile, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    G.sub = None


def brush(a, b, core, radius, layers, around, paints, seed, hub=None, turns=1.4, droop=0.):
    """A car wash brush from a to b: layers of cloth strips on a core. The colours run around it like on a barber's pole.

    Every strip is thicker than paper and has a round end, so the brush is shaggy against the sky. droop lets the ends hang along the axis.
    """
    r = __import__('random').Random(seed)
    a, b = V(a), V(b)
    u, v, w = frame(b - a)
    long = (b - a).length
    lat(a, w, [(0, core), (long, core)], hub if hub is not None else navy, 14)
    step = long / layers
    wide = tau * radius / around * .60
    for j in range(layers):
        for i in range(around):
            q = tau * (i + .5 * (j % 2) + r.uniform(-.16, .16)) / around
            d, side = u * cos(q) + v * sin(q), v * cos(q) - u * sin(q)
            at = a + w * step * (j + .5 + r.uniform(-.2, .2))
            tile = paints[int((q / tau + turns * (j + .5) / layers) * len(paints) * 1.0001) % len(paints)]
            tip = radius * r.uniform(.93, 1.05)
            bend = r.uniform(.16, .34) * (radius - core)                      # they all lag behind the turn
            sag = droop * r.uniform(.7, 1.3)
            tilt = w * step * r.uniform(-.25, .25)
            rows = []
            for t, wd, _ in ((0, .5, 0), (.62, 1, 0), (1, .55, 0)):
                c = at + d * (core * .9 + (tip - core * .9) * t) - side * bend * t * t + (tilt - w * sag * t) * t
                h = step * .62 * wd
                rows.append([c - side * wide / 2 * wd + w * h * .27, c + w * h * .62, c + side * wide / 2 * wd, c - w * h * .62])
            join(rows, tile, 4, True, False)
            k = len(G.vs)
            face([k - 4, k - 3, k - 2, k - 1], tile, smooth=False)


def bubbles(name, bone, pivot, spots):
    """See-through balls with a painted shine. spots: (x, y, z, radius)"""
    pivot = V(pivot)
    me = bpy.data.meshes.new(name)
    for x, y, z, r in spots:                                 # the shine, turned to the front
        c = V((x, y, z))
        for az, el, w, h in ((-34, 42, .52, .24), (28, -38, .20, .12)):
            d = V((sin(radians(az)) * cos(radians(el)), -cos(radians(az)) * cos(radians(el)), sin(radians(el))))
            up = (Z - d * d.z).normalized()
            s = up.cross(d).normalized() * -1
            n, base = 8, len(G.vs)
            G.vs.extend([c + (d + s * w * .5 * cos(tau * i / n) + up * h * .5 * sin(tau * i / n)).normalized() * r * 1.004 for i in range(n)])
            face(list(range(base, base + n))[::1], white, smooth=False)
    o = part(name, bone, pivot)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    layer = bm.loops.layers.uv.active
    o.data.materials.append(BUBBLE[0])
    for x, y, z, r in spots:
        made = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=11, radius=r, matrix=Matrix.Translation(V((x, y, z)) - pivot))
        for f in {f for q in made['verts'] for f in q.link_faces}:
            f.material_index, f.smooth = 1, True
            for l in f.loops: l[layer].uv = (.5, .5)
    bm.to_mesh(o.data)
    bm.free()
    return o


def _collapse(o, ratio):
    m = o.modifiers.new('d', 'DECIMATE')
    m.ratio = ratio
    m.use_collapse_triangulate = True
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    return me


def lighten(name, share):
    """A finished part with fewer triangles: its many small bolts and planks are never seen from close by here."""
    o = PARTS[name][0]
    old = o.data
    o.data = _collapse(o, share)
    bpy.data.meshes.remove(old)
    o.data.name = name


THINNER = []


def thinner(count):
    """The piece that is being built may keep this many triangles. Soft shapes come out of soft() with far too many."""
    THINNER[:] = [count]


def part(name, bone, pivot=(0, 0, 0), angle=45):
    """Closes the piece that was just built. It follows one bone."""
    mesh.P.clear()
    o = done(name, pivot, None, angle)
    del o['pivot']
    if THINNER:
        want = THINNER.pop()
        if tris(o) > want:
            o.data = _collapse(o, want / tris(o))
            o.data.name = name
    PARTS[name] = (o, bone)
    return o
