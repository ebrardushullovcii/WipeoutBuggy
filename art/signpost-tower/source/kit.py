"""Shared set-up of Norbert: the mesh kit of the lifeguard tower with his own paint, plus glass, long signs and the arrows.

Only reads the other folders. Metres, Z up, front is -Y. L is his left, at +X.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(HOME)
sys.dont_write_bytecode = True


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# the kit asks for "tiles". It gets the ones of this folder
tiles = _load('tiles', HERE + '/tiles.py')
mesh = _load('lifeguard_kit', ART + '/lifeguard-tower/source/kit.py')
globals().update({k: v for k, v in vars(mesh).items() if not k.startswith('__')})
from mathutils.bvhtree import BVHTree                                                # noqa: E402
SRC, D = HERE, HOME
SIGN, GLASS = tiles.SIGN, tiles.GLASS
_places = {SIGN[n]: tuple(q / 4096 for q in r) for n, r in tiles.SIGNS.items()}
_paint_face = mesh.face


def face(ids, m, uv=None, smooth=True):
    """The face of the kit. Glass has no picture, and signs have a map of their own."""
    if m < GLASS: return _paint_face(ids, m, uv, smooth)
    if uv is None: uv = [(.5 + .46 * cos(tau * i / len(ids)), .5 + .46 * sin(tau * i / len(ids))) for i in range(len(ids))]
    G.fs.append(list(ids)); G.sm.append(smooth); G.mi.append(2 if m == GLASS else 3)
    if m == GLASS:
        G.uvs.extend([(.5, .5)] * len(ids))
        return
    x0, y0, x1, y1 = _places[m]
    G.uvs.extend([(x0 + (x1 - x0) * (.003 + .994 * min(1, max(0, u))), 1 - y1 + (y1 - y0) * (.006 + .988 * min(1, max(0, v)))) for u, v in uv])


mesh.face = face


def materials():
    """M_Norbert_Paint and _Glow share one colour and one roughness/metal map. _Signs has a colour map. _Glass has none."""
    mesh.MATS.clear()
    images = {}
    for name in ('Paint', 'ORM', 'Signs'):
        i = bpy.data.images.load('%s/maps/Norbert_%s.png' % (HERE, name), check_existing=True)
        i.pack()
        images[name] = i
    images['ORM'].colorspace_settings.name = 'Non-Color'
    for name in ('Paint', 'Glow', 'Glass', 'Signs'):
        m = bpy.data.materials.new('M_Norbert_' + name)
        m.use_nodes = True
        nodes, link = m.node_tree.nodes, m.node_tree.links.new
        shader = nodes['Principled BSDF']
        mesh.MATS.append(m)
        if name == 'Glass':
            shader.inputs['Base Color'].default_value = (.55, .80, .80, 1)
            shader.inputs['Roughness'].default_value = .12
            shader.inputs['Alpha'].default_value = .24
            m.surface_render_method = 'BLENDED'
            continue
        colour = nodes.new('ShaderNodeTexImage')
        colour.image = images['Signs' if name == 'Signs' else 'Paint']
        colour.location = (-700, 300)
        if name == 'Glow':
            link(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Base Color'].default_value = (0, 0, 0, 1)
            shader.inputs['Emission Strength'].default_value = 1.3
            shader.inputs['Roughness'].default_value = .5
            continue
        link(colour.outputs[0], shader.inputs['Base Color'])
        if name == 'Signs':
            shader.inputs['Roughness'].default_value = .62
            continue
        orm = nodes.new('ShaderNodeTexImage')
        orm.image = images['ORM']
        orm.location = (-700, -50)
        split = nodes.new('ShaderNodeSeparateColor')
        split.location = (-380, -50)
        link(orm.outputs[0], split.inputs[0])
        link(split.outputs[1], shader.inputs['Roughness'])
        link(split.outputs[2], shader.inputs['Metallic'])


# ---------------------------------------------------------------- simple shapes

def box(p, size, tile, bevel=0, ax=(X, Y, Z), radius=0):
    """The box of the kit with one cut instead of three on every plain corner."""
    a, c, h = size
    slab(p, *ax, rect(a, c, radius or bevel, 3 if radius else 1), h, tile, bevel, radius > 0)


def beam(a, b, size, tile, bevel=.03):
    a, b = V(a), V(b)
    size = size if isinstance(size, tuple) else (size, size)
    box((a + b) * .5, (size[0], size[1], (b - a).length), tile, bevel, frame(b - a))


def picture(middle, right, up, w, h, tile, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    """One flat picture. right and up are directions as the viewer sees them."""
    p, u, v = V(middle), V(right).normalized(), V(up).normalized()
    i = len(G.vs)
    G.vs.extend([p - u * w / 2 - v * h / 2, p + u * w / 2 - v * h / 2, p + u * w / 2 + v * h / 2, p - u * w / 2 + v * h / 2])
    face([i, i + 1, i + 2, i + 3], tile, list(uv), False)


def disc(middle, right, up, r, tile, n=28):
    """A round flat picture."""
    p, u, v = V(middle), V(right).normalized(), V(up).normalized()
    i = len(G.vs)
    G.vs.extend([p + u * r * cos(tau * k / n) + v * r * sin(tau * k / n) for k in range(n)])
    face(list(range(i, i + n)), tile, [(.5 + .5 * cos(tau * k / n), .5 + .5 * sin(tau * k / n)) for k in range(n)], False)


def grid(rows, tile, uv, smooth=True):
    """A sheet through rows of points. tile may be a function(row, column)."""
    b, n = len(G.vs), len(rows[0])
    G.vs.extend([V(p) for r in rows for p in r])
    for j in range(len(rows) - 1):
        for i in range(n - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            face([b + a * n + c for a, c in q], tile(j, i) if callable(tile) else tile, [uv(a, c) for a, c in q], smooth)


def plate(points, at, u, v, thick, tile, side, back=None):
    """A flat cut-out in the plane of u and v, centred on its thickness. points run anticlockwise seen from u x v."""
    p, u, v = V(at), V(u).normalized(), V(v).normalized()
    w = u.cross(v)
    x0, x1, y0, y1 = min(q[0] for q in points), max(q[0] for q in points), min(q[1] for q in points), max(q[1] for q in points)
    uv = [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in points]
    n, i = len(points), len(G.vs)
    G.vs.extend([p + u * x + v * y + w * thick / 2 for x, y in points] + [p + u * x + v * y - w * thick / 2 for x, y in points])
    face(list(range(i, i + n)), tile, uv, False)
    face(list(range(i + n, i + 2 * n))[::-1], tile if back is None else back, uv[::-1], False)
    for k in range(n):
        q = (k + 1) % n
        face([i + k, i + n + k, i + n + q, i + q], side, [(uv[k][0], .1), (uv[k][0], .3), (uv[q][0], .3), (uv[q][0], .1)], False)


# ---------------------------------------------------------------- arrows

def arrow(at, turn, tail, start, end, tip, height, thick, tile, sign, edge, lean=0., head=None, frame_=0., iron=False):
    """A wooden arrow through the tusk. It points along local +X, turned about Z by turn degrees and leaning by lean degrees.

    tail, start, end, tip: metres from the tusk. The words sit between start and end, on both sides, and read the right way round on each.
    head: height of the pointed end, if it is wider. frame_: width of a white edge around it.
    """
    a, l = radians(turn), radians(lean)
    u = polar(a) * cos(l) + Z * sin(l)
    v = -polar(a) * sin(l) + Z * cos(l)
    w = u.cross(v)
    h, k = height / 2, (head or height) / 2
    neck = [(end, -k), (tip, 0), (end, k)] if head else [(end, -h), (tip, 0), (end, h)]
    notch = height * .28
    points = [(-tail, -h), (end, -h)] * bool(head) + ([(-tail, -h)] if not head else []) + neck + ([(end, h)] if head else []) + [(-tail, h), (-tail + notch, 0)]
    if frame_:
        f = frame_
        big = [(-tail - f, -h - f), (end - f, -h - f), (end - f, -k - f * 2.0), (tip + f * 1.7, 0), (end - f, k + f * 2.0), (end - f, h + f), (-tail - f, h + f), (-tail + notch - f, 0)]
        plate(big, at, u, v, thick * .8, white, white)
    p = V(at)
    for s in (1, -1):                                                                # one side at a time: tail, words, point
        i = len(G.vs)
        put = lambda x, y: p + u * x + v * y + w * s * thick / 2
        shape = [(-tail, -h), (start, -h), (start, h), (-tail, h), (-tail + notch, 0), (end, -h), (end, h)] + neck
        G.vs.extend([put(*q) for q in shape])
        full = tip + tail
        flat = lambda ids: [((shape[j][0] + tail) / full, .5 + shape[j][1] / height * .8) for j in ids]
        def add(ids, m, uv):
            face([i + j for j in (ids if s > 0 else ids[::-1])], m, uv if s > 0 else uv[::-1], False)
        add([0, 1, 2, 3, 4], tile, flat([0, 1, 2, 3, 4]))
        add([1, 5, 6, 2], SIGN[sign], [(0, 0), (1, 0), (1, 1), (0, 1)] if s > 0 else [(1, 0), (0, 0), (0, 1), (1, 1)])
        add([7, 8, 9], tile, flat([7, 8, 9]))
    outline = points
    n, i = len(outline), len(G.vs)
    G.vs.extend([p + u * x + v * y + w * thick / 2 for x, y in outline] + [p + u * x + v * y - w * thick / 2 for x, y in outline])
    for j in range(n):
        q = (j + 1) % n
        L = (V((*outline[j], 0)) - V((*outline[q], 0))).length
        face([i + j, i + n + j, i + n + q, i + q], edge, [(0, .1), (0, .25), (min(1, L / 3), .25), (min(1, L / 3), .1)], False)
    if iron:                                                                         # a raised rim and big bolts on both sides
        t = height * .10
        for s in (1, -1):
            o = w * s * (thick / 2 + .015)
            for y in (-h + t * .6, h - t * .6): beam(p + o + u * (-tail + .05) + v * y, p + o + u * end + v * y, (t, .07) if abs(u.x) > .93 else (t, .07), iron_, 0)
            for x in (-tail + .18, start - .02, end - .06):
                for y in (-h + t * 1.0, h - t * 1.0): bolt(p + o + u * x + v * y + w * s * .03, w * s, height * .10, steel)
    return u, v, w


iron_, plate_paint = iron, T['plate']           # 'plate' is a function here, and 'iron' an option


def clamp(z, r, tile=None):
    """The steel band that holds an arrow on the tusk."""
    lat((0, 0, z), Z, [(-.05, r), (-.05, r + .07), (.05, r + .07), (.05, r)], steel if tile is None else tile, 14, False)


def flowers(p, r, m, n=6):
    """A chunky flower that looks up."""
    p = V(p)
    rod(p - Z * r * 1.6, p, r * .16, leaf, 5)
    for k in range(n): ball(p + polar(tau * k / n) * r * .62 + Z * .02, (r * .42, r * .42, r * .16), m, 6, 3)
    ball(p + Z * r * .08, (r * .34, r * .34, r * .2), gold if m != gold else white, 7, 3)


# ---------------------------------------------------------------- things that come back

def moved(matrix, build, *args, **options):
    """Builds something at the origin and moves what came out of it."""
    i = len(G.vs)
    out = build(*args, **options)
    G.vs[i:] = [matrix @ p for p in G.vs[i:]]
    return out


def place(x, y, z=0., turn=0., size=1.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, 'Z') @ Matrix.Scale(size, 4)


def rod_(a, b, r, m, n=5): rod(a, b, r, m, n)


def fish(m=fishorange, camera=True, blink=False):
    """A tourist. Stands upright, looks to -Y, 1 m tall, its middle at the origin. The camera is always on."""
    join([[V((.27 * w * cos(tau * i / 12), -.02 + .34 * w * sin(tau * i / 12), z)) for i in range(12)] for z, w in ((-.50, .12), (-.40, .42), (-.22, .80), (.02, 1), (.24, .92), (.40, .62), (.49, .18))], m, 12)
    for s in (1, -1):
        ball((s * .17, -.22, .26), .115, white2, 8, 4); ball((s * .175, -.315, .265), .055, rub, 6, 3)
        slab((s * .33, -.02, -.02), Y, Z, X, [(-.10, -.16), (.08, -.10), (.12, .10), (-.06, .12)], .04, orange if m != fishorange else yellow)
    slab((0, .33, .10), Y, Z, X, [(-.05, -.28), (.20, -.10), (.16, .22), (-.05, .30)], .05, orange if m != fishorange else yellow)
    ball((0, -.335, .06), (.10, .05, .06), mouth, 7, 3)
    if camera:
        box((0, -.44, -.12), (.34, .16, .22), rub, 0); rod((0, -.50, -.12), (0, -.64, -.12), .085, steel, 8); disc((0, -.645, -.12), X, Z, .07, lens, 10); box((.09, -.44, .02), (.09, .10, .07), amber, 0)
        for s in (1, -1): rod((s * .16, -.42, -.04), (s * .20, -.10, .22), .018, red, 4)


def brolly_open(r, colours=(orange, cream), n=8, shaft=1.5):
    """An open umbrella. Its tip is up, the middle of the canopy at the origin."""
    rows = []
    for t, z in ((0, .42), (.35, .37), (.70, .20), (1, -.08)):
        rows.append([V((r * t * (1 - .07 * t * (k % 2)) * cos(tau * k / (2 * n)), r * t * (1 - .07 * t * (k % 2)) * sin(tau * k / (2 * n)), r * (z - .03 * t * (k % 2)))) for k in range(2 * n + 1)])
    paint_ = lambda j, i: colours[(i // 2) % len(colours)]
    grid(rows, paint_, lambda j, i: (tw(i / 2), j / 3))
    grid([[p - Z * .02 * r for p in q[::-1]] for q in rows], lambda j, i: colours[((2 * n - 1 - i) // 2) % len(colours)], lambda j, i: (tw(i / 2), j / 3))
    lat((0, 0, .40 * r), Z, [(0, .05 * r), (.10 * r, .03 * r), (.16 * r, .01)], wood, 8)
    rod((0, 0, .36 * r), (0, 0, -shaft * r), .035 * r, wood, 8)
    c = V((.12 * r, 0, -shaft * r))
    pipe([c + V((-.12 * r * cos(t), 0, -.12 * r * sin(t))) for t in [pi * k / 7 for k in range(8)]], .045 * r, wood, 6)


def brolly_closed(a, b, m, m2):
    a, b = V(a), V(b)
    L, d = (b - a).length, (b - a).normalized()
    lat(a, d, [(0, .05), (.04 * L, .10), (.30 * L, .24), (.62 * L, .20), (.80 * L, .06), (L, .02)], m, 10, colors=lambda i, j: m if i % 2 else m2)
