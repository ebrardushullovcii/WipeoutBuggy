"""Shared set-up of Auntie Ouch: the mesh kit of the lifeguard tower with her own paint, plus glass, spines, letters and small urchins.

Only reads the other folders. Metres, Z up, fronts face -Y.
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
_load('tiles', HERE + '/tiles.py')
mesh = _load('lifeguard_kit', ART + '/lifeguard-tower/source/kit.py')
globals().update({k: v for k, v in vars(mesh).items() if not k.startswith('__')})
SRC, D = HERE, HOME
_paint_face = mesh.face


def face(ids, m, uv=None, smooth=True):
    """The face of the kit. Glass has no picture."""
    if m != GLASS: return _paint_face(ids, m, uv, smooth)
    G.fs.append(list(ids)); G.sm.append(smooth); G.mi.append(2)
    G.uvs.extend([(.5, .5)] * len(ids))


mesh.face = face
G.spines = []                                                              # where every spine of the part in work is, for the lighter versions
SPINES = {}                                                                # part: those of a finished part
_start, _done = mesh.start, mesh.done


def start():
    G.spines = []
    _start()


def done(name, *a, **k):
    if G.spines: SPINES[name] = G.spines
    G.spines = []
    return _done(name, *a, **k)


def simple_spines(m, spines, level):
    """The same spines with far fewer triangles, but still with their light tips: a mesh in the space of the part."""
    G.vs, G.fs, G.uvs, G.sm, G.mi, keep = [], [], [], [], [], G.spines
    at = [v.co.copy() for v in m.vertices]
    sides = 4 if level == 1 else 3
    for first, n, rows, apex, _, body, end, limp in spines:
        b, use = len(G.vs), [0, 2, 3] if limp and level == 1 else [0, 3]
        for r in use: G.vs.extend([at[first + r * n + int(j * n / sides)] for j in range(sides)])
        G.vs.append(at[apex])
        for k in range(len(use)):
            for j in range(sides):
                q = (j + 1) % sides
                if k < len(use) - 1: face([b + k * sides + j, b + k * sides + q, b + (k + 1) * sides + q, b + (k + 1) * sides + j], body, [(.3, .3), (.6, .3), (.6, .7), (.3, .7)])
                else: face([b + k * sides + j, b + k * sides + q, len(G.vs) - 1], end, [(.3, .4), (.6, .4), (.45, .6)])
    o = _done('simple', O)
    G.spines = keep
    me = o.data
    del P['simple']
    bpy.data.objects.remove(o)
    return me


def materials():
    """M_Ouch_Paint and M_Ouch_Glow share one colour and one roughness/metal map. M_Ouch_Glass is see-through and has no map."""
    mesh.MATS.clear()
    images = {}
    for name in ('Paint', 'ORM'):
        i = bpy.data.images.load('%s/maps/Ouch_%s.png' % (HERE, name), check_existing=True)
        i.pack()
        images[name] = i
    images['ORM'].colorspace_settings.name = 'Non-Color'
    for name in ('Paint', 'Glow', 'Glass'):
        m = bpy.data.materials.new('M_Ouch_' + name)
        m.use_nodes = True
        nodes, link = m.node_tree.nodes, m.node_tree.links.new
        shader = nodes['Principled BSDF']
        mesh.MATS.append(m)
        if name == 'Glass':
            shader.inputs['Base Color'].default_value = (.62, .86, .90, 1)
            shader.inputs['Roughness'].default_value = .06
            shader.inputs['Alpha'].default_value = .22
            m.surface_render_method = 'BLENDED'
            continue
        colour = nodes.new('ShaderNodeTexImage')
        colour.image = images['Paint']
        colour.location = (-700, 300)
        if name == 'Glow':
            link(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Base Color'].default_value = (0, 0, 0, 1)
            shader.inputs['Emission Strength'].default_value = 1.1
            shader.inputs['Roughness'].default_value = .5
        else:
            link(colour.outputs[0], shader.inputs['Base Color'])
            orm = nodes.new('ShaderNodeTexImage')
            orm.image = images['ORM']
            orm.location = (-700, -50)
            split = nodes.new('ShaderNodeSeparateColor')
            split.location = (-380, -50)
            link(orm.outputs[0], split.inputs[0])
            link(split.outputs[1], shader.inputs['Roughness'])
            link(split.outputs[2], shader.inputs['Metallic'])


def pivot(name, at=(0, 0, 0), parent=None):
    """A part without a mesh that others hang on."""
    at = V(at)
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = .6
    bpy.context.scene.collection.objects.link(o)
    o['pivot'] = tuple(at)
    if parent:
        o.parent = P[parent]
        o.location = at - V(P[parent]['pivot'])
    else:
        o.location = at
    P[name] = o
    return o


def box(p, size, tile, bevel=0, ax=(X, Y, Z), radius=0):
    """The box of the kit with one cut instead of three on every plain corner."""
    a, c, h = size
    slab(p, *ax, rect(a, c, radius or bevel, 3 if radius else 1), h, tile, bevel, radius > 0)


def beam(a, b, size, tile, bevel=.04):
    a, b = V(a), V(b)
    box((a + b) * .5, (size[0], size[1], (b - a).length), tile, bevel, frame(b - a))


def turned(z=0., x=0., y=0.):
    """Three axes for box() and friends, turned by degrees."""
    m = Matrix.Rotation(radians(z), 3, 'Z') @ Matrix.Rotation(radians(y), 3, 'Y') @ Matrix.Rotation(radians(x), 3, 'X')
    return m @ X, m @ Y, m @ Z


def board(p, w, h, d, tile, rim, facing=0., lean=0., bevel=.05):
    """A sign: a flat box with a picture on its front. facing 0 looks to -Y, lean tips it back."""
    u, v, n = turned(facing, lean)
    p = V(p)
    box(p, (w, d, h), rim, bevel, (u, v, n))
    q = p - v * (d / 2 + .012)
    i = len(G.vs)
    w, h = w - bevel * 2.6, h - bevel * 2.6
    G.vs.extend([q - u * w / 2 - n * h / 2, q + u * w / 2 - n * h / 2, q + u * w / 2 + n * h / 2, q - u * w / 2 + n * h / 2])
    face([i, i + 1, i + 2, i + 3], tile, [(0, 0), (1, 0), (1, 1), (0, 1)], False)


def sheet(rows, m, uv=None, smooth=True, thick=0.):
    """A cloth out of rows of points. thick gives it a second side, set back along its normals."""
    n, k = len(rows[0]), len(rows)
    rows = [[V(p) for p in r] for r in rows]
    uv = uv or (lambda j, i: (i / (n - 1), j / (k - 1)))
    pick = m if callable(m) else (lambda j, i: m)

    def lay(rs, flip):
        b = len(G.vs)
        G.vs.extend([p for r in rs for p in r])
        for j in range(k - 1):
            for i in range(n - 1):
                q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                if flip: q = q[::-1]
                face([b + a * n + c for a, c in q], pick(j, i), [uv(a, c) for a, c in q], smooth)
        return b
    a = lay(rows, False)
    if not thick: return
    back = []
    for j in range(k):
        r = []
        for i in range(n):
            du = rows[j][min(n - 1, i + 1)] - rows[j][max(0, i - 1)]
            dv = rows[min(k - 1, j + 1)][i] - rows[max(0, j - 1)][i]
            r.append(rows[j][i] - du.cross(dv).normalized() * thick)
        back.append(r)
    b = lay(back, True)
    edge = [(0, i) for i in range(n)] + [(j, n - 1) for j in range(1, k)] + [(k - 1, i) for i in range(n - 2, -1, -1)] + [(j, 0) for j in range(k - 2, 0, -1)]
    for (j, i), (l, h) in zip(edge, edge[1:] + edge[:1]):
        face([a + l * n + h, a + j * n + i, b + j * n + i, b + l * n + h], pick(min(j, k - 2), min(i, n - 2)), [(.1, .1), (.12, .1), (.12, .12), (.1, .12)], False)


def letters(words, height, depth, tiles_, place, width=None):
    """Thick letters from the game's own font, as a mesh. place(x, z, out) says where a point of the flat word goes."""
    font = bpy.data.fonts.load(ART + '/screens/fonts/BowlbyOne-Regular.ttf')
    c = bpy.data.curves.new('letters', 'FONT')
    c.body, c.font = words, font
    c.align_x, c.align_y = 'CENTER', 'CENTER'
    c.extrude, c.resolution_u = .10, 2
    c.space_character = 1.05
    o = bpy.data.objects.new('letters', c)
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
        face([base + i for i in f.vertices], tiles_[1] if side else tiles_[0], [(.5 + .4 * sin(flat[i][0]), .5 + .45 * flat[i][1] / height) for i in f.vertices], False)
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(m)
    bpy.data.curves.remove(c)
    bpy.data.fonts.remove(font)


def spine(a, d, length, r, kind='plain', limp=0., n=8, bend=0.):
    """One spine from a, in direction d. kind: plain (white tip), pencil, iron. limp 0 to 1 lets it hang."""
    a, d = V(a), V(d).normalized()
    body = {'plain': ink, 'pencil': ink, 'iron': iron}[kind]
    # the line bends towards the ground
    steps = [0, .22, .5, .76, .80, .97] if kind == 'plain' else [0, .22, .5, .74, .745, 1.] if kind == 'pencil' else [0, .25, .55, .80, .805, 1.]
    size = [1, .92, .78, .64, .63, .42] if kind == 'plain' else [1, .92, .82, .74, .80, .10] if kind == 'pencil' else [1, .92, .82, .72, .92, .16]
    # rows of a limp spine need more even steps, or it breaks at the root
    p, t, pts, last = a.copy(), d.copy(), [], 0.
    down = V((0, 0, -1))
    fine = 12
    line = [(0, a.copy())]
    for k in range(1, fine + 1):
        s = k / fine
        t = (d.lerp(down, min(1, (limp * 1.35 * s ** .55 + bend * s)))).normalized()
        p = p + t * length / fine
        line.append((s, p.copy()))

    def at(s):
        k = min(fine - 1, int(s * fine))
        return line[k][1].lerp(line[k + 1][1], s * fine - k)
    pts = [at(s) for s in steps]
    col = (lambda i, j: [body, body, body, body, tip][j]) if kind == 'plain' else (lambda i, j: [body, body, body, woodtip, woodtip][j]) if kind == 'pencil' else (lambda i, j: [body, body, body, steel, steel][j])
    rad = [r * q for q in size]
    # the kit's pipe closes both ends. The root sits in the body, so a blunt cap only at the tip
    u, v, w = frame(pts[1] - pts[0])
    rows = []
    for i, q in enumerate(pts):
        w = (pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        if i:
            v = w.cross(u).normalized()
            u = v.cross(w)
        rows.append([q + rad[i] * (u * cos(tau * j / n) + v * sin(tau * j / n)) for j in range(n)])
    b = len(G.vs)
    join(rows, body, n, True, False, False, col)
    end = {'plain': tip, 'pencil': lead, 'iron': steel}[kind]
    G.vs.append(pts[-1] + w * r * (.30 if kind == 'plain' else .16))
    c, m = len(G.vs) - 1, b + (len(pts) - 1) * n
    for j in range(n): face([m + j, m + (j + 1) % n, c], end, [(.3, .4), (.6, .4), (.45, .6)])
    if kind == 'pencil':                                       # a little lead
        q, w2 = at(.90), (pts[-1] - pts[-2]).normalized()
        lat(at(.86), w2, [(0, r * .42), (length * .15, r * .12)], lead, n, True)
    G.spines.append((b, n, len(pts), c, len(G.vs), body, {'plain': tip, 'pencil': woodtip, 'iron': steel}[kind], limp > .2))


def fan(n, front=None, wide=0., low=-.35):
    """Directions evenly over a ball, without a cone around the front and without the bottom."""
    out = []
    for i in range(n):
        z = 1 - (2 * i + 1) / n
        a = i * 2.399963
        d = V((sqrt(1 - z * z) * cos(a), sqrt(1 - z * z) * sin(a), z))
        if d.z < low or front is not None and d.angle(front) < radians(wide): continue
        out.append(d)
    return out


def urchin(at=O, size=1., cap='night', mood='nap', turn=0., lean=(0, 0), n=26, fine=1., parts=None):
    """A small one, 0.9 m across with its spines. at is the middle of its belly on the ground.

    parts gives every piece to a bone: called with a name before the piece is built."""
    say = parts or (lambda name: None)
    m = Matrix.Translation(V(at)) @ Matrix.Rotation(radians(turn), 4, 'Z') @ Matrix.Rotation(radians(lean[0]), 4, 'X') @ Matrix.Rotation(radians(lean[1]), 4, 'Y') @ Matrix.Scale(size, 4)
    first = len(G.vs)
    c, r = V((0, 0, .33)), .265
    say('body')
    ball(c, (r, r * .97, r * .94), ink, 10 if fine >= 1 else 7, 6 if fine >= 1 else 4)
    front = V((0, -1, .12)).normalized()
    for d in fan(n + 12, front, 58, -.55):
        q = c + d * r * .9
        k = 4 if fine > .7 else 3
        u, v, w = frame(d)
        l = .20 + .05 * max(0, d.z)
        rows = [[q + w * l * h + .052 * f * (u * cos(tau * j / k) + v * sin(tau * j / k)) for j in range(k)] for h, f in (((0, 1), (.58, .66), (.60, .64), (1, .20)) if fine > .7 else ((0, 1.1), (.56, .7), (1, .22)))]
        join(rows, ink, k, True, False, False, lambda i, j: tip if j else ink)
    b = len(G.vs)
    moods = [('peepface', 'awake'), ('napface', 'nap'), ('crossface', 'cross')] if mood == 'all' else [(dict(nap='napface', awake='peepface', cross='crossface')[mood], mood)]
    for k, (tile_, bone) in enumerate(moods):                   # the face is a little shell in front of the ball
        say('face_' + bone)
        wid, hei = .36, .30
        rows = []
        nx, ny = (4, 3) if fine >= 1 else (2, 2)
        for j in range(ny + 1):
            row = []
            for i in range(nx + 1):
                x, z = (i / nx - .5) * wid, (j / ny - .5) * hei
                q = 1 - (x / (r * 1.0)) ** 2 - (z / (r * .96)) ** 2
                row.append(c + V((x, -r * .98 * sqrt(max(.05, q)) - .014, z + .015)))
            rows.append(row)
        sheet(rows, T[tile_])
    say('feet')
    if fine >= 1:
        for s in (1, -1):
            say('foot.L' if s > 0 else 'foot.R')
            ball((s * .13, -.06, .045), (.075, .11, .05), orange, 6, 4)
    say('cap')
    if cap == 'night':                                          # a stocking cap that hangs to one side
        top = c + V((0, .02, r * .70))
        pts = [top + V(q) for q in ((0, 0, -.01), (.01, .01, .09), (.07, .03, .19), (.18, .04, .22), (.27, .04, .15), (.31, .04, .05))]
        cols = lambda i, j: [cream, orange, cream, orange, cream][j]
        pipe(pts, [.175, .150, .105, .072, .045, .02], orange, 8 if fine >= 1 else 5, colors=cols)
        ball(pts[-1] + V((.01, 0, -.03)), .05, cream, 6, 4)
    if cap == 'school':
        top = c + V((0, .0, r * .55))
        shell(top, (.20, .20, .20), yellow, 8, 89, *((10, 4) if fine >= 1 else (7, 2)), thick=.01)
        sheet([[top + V((x * .19, -.12 - .16 * sqrt(max(0, 1 - x * x)) * k, .035 - .03 * k)) for x in (-1, -.6, 0, .6, 1)] for k in (0, 1)], yellow, thick=.012)
        ball(top + V((0, 0, .205)), .032, orange, 6, 4)
    if mood in ('nap', 'all') and fine > .6:                                   # the pacifier
        say('dummy')
        q = c + V((0, -r - .03, -.075))
        rod(q + Y * .02, q - Y * .025, .062, orange, 8)
        ring(q - Y * .05, X + Z * .4, .036, .011, cream, 8, 4)
    for i in range(first, len(G.vs)): G.vs[i] = m @ V(G.vs[i])


def hidden(o):
    """This part only shows while a move needs it."""
    o['rest_scale'] = .001
    return o
