"""Shared set-up of Juggling Act, Gift Wrap and Synchronised Sharks: the modelling kit of more-weapons with the paint of the finished weapon
and one new map for the new parts. Only reads the folders of the finished weapons. Metres, Z up, fronts face -Y, 24 fps like the parents.

A script sets PARENT to 'weapons3' (octopus, harpoon) or 'arsenal' (sharks) and HOME to its own folder, then runs this file.
"""
import importlib.util
import os
import sys

ACTS = os.path.normpath(os.path.join(HOME, '..', 'juggling-act', 'source')) if 'HOME' in globals() else os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(ACTS, '..', '..', '..'))
MORE = os.path.join(ART, 'more-weapons', 'source')
ITEMS = os.path.join(ART, 'weapons-and-items', 'source')
SUPER = os.path.join(ART, 'super-weapons', 'source')
PARENT = globals().get('PARENT', 'weapons3')
HOME = globals().get('HOME', os.path.dirname(ACTS))
sys.dont_write_bytecode = True


def regions_of(path):
    spec = importlib.util.spec_from_file_location('regions_' + os.path.basename(os.path.dirname(path)), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.R


# The mesh builder B, clip(), absclip() and the maths helpers
__file__ = os.path.join(MORE, 'kit.py')
_kit = open(__file__, encoding='utf8').read()
exec(_kit.replace("WORK=ROOT+'/work';os.makedirs(WORK,exist_ok=True)", "WORK=HOME+'/work';os.makedirs(WORK,exist_ok=True)"))
ROOT, SRC = HOME, os.path.join(HOME, 'source')
ACT = regions_of(os.path.join(ACTS, 'regions.py'))
REG = {**regions_of(os.path.join(ITEMS, 'regions.py') if PARENT == 'arsenal' else os.path.join(MORE, 'regions3.py')), **ACT}
MATS[:] = ['paint', 'glow', 'glass', 'water', 'act', 'film']


def materials():
    """The parent's own materials under their own names, so the game has them already, plus M_Acts_Paint and the see-through M_Acts_Film."""
    def image(folder, name, space='sRGB'):
        i = bpy.data.images.load(os.path.join(folder, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space
        i.pack()
        return i
    MAT.clear()
    old = (ITEMS, 'Arsenal', 'M_Arsenal') if PARENT == 'arsenal' else (MORE, 'Weapons3', 'M_Weapons3')
    paint, orm = image(old[0], old[1] + '_Paint'), image(old[0], old[1] + '_ORM', 'Non-Color')
    new, new_orm = image(ACTS, 'Acts_Paint'), image(ACTS, 'Acts_ORM', 'Non-Color')
    kinds = {'paint': (old[2] + '_Paint', paint, orm), 'glow': (old[2] + '_Glow', paint, orm), 'act': ('M_Acts_Paint', new, new_orm), 'film': ('M_Acts_Film', new, new_orm)}
    if PARENT == 'arsenal':
        kinds['water'] = ('M_Arsenal_Water', image(ITEMS, 'Arsenal_Water'), None)
    for key, (name, colour, rough) in kinds.items():
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        tree, shader = m.node_tree, m.node_tree.nodes['Principled BSDF']
        a = tree.nodes.new('ShaderNodeTexImage'); a.image = colour; a.location = (-700, 300)
        tree.links.new(a.outputs[0], shader.inputs['Base Color'])
        if rough:
            o = tree.nodes.new('ShaderNodeTexImage'); o.image = rough; o.location = (-700, -50)
            split = tree.nodes.new('ShaderNodeSeparateColor'); split.location = (-380, -50)
            tree.links.new(o.outputs[0], split.inputs[0])
            tree.links.new(split.outputs[1], shader.inputs['Roughness']); tree.links.new(split.outputs[2], shader.inputs['Metallic'])
        else:
            shader.inputs['Roughness'].default_value = .13
        if key in ('glow', 'water'):
            tree.links.new(a.outputs[0], shader.inputs['Emission Color']); shader.inputs['Emission Strength'].default_value = .55 if key == 'glow' else .06
        if key == 'film':
            shader.inputs['Alpha'].default_value = .35; m.surface_render_method = 'BLENDED'
        MAT[key] = m


_face = B.fc


def _with_new_paint(s, i, sw, uv=None):
    """New regions start with a_ and bring their own material, so nobody has to switch by hand."""
    if sw in ACT and s.mat != 'film':
        old, s.mat = s.mat, 'act'
        _face(s, i, sw, uv)
        s.mat = old
    else:
        _face(s, i, sw, uv)


B.fc = _with_new_paint


def finished(file, names):
    """Objects of a finished weapon, read-only, with their own mesh, material and clips."""
    with bpy.data.libraries.load(os.path.join(ART, file)) as (a, b):
        b.objects = [n for n in a.objects if n in names]
    known = {m.name: m for m in MAT.values()}
    out = {}
    for o in b.objects:
        COL.objects.link(o)
        out[o.name.split('.')[0]] = o
        if o.type == 'MESH':
            for slot in o.material_slots:
                slot.material = known.get(slot.material.name.split('.')[0], slot.material)
    return out


def tapered(path, r0, r1, sm=3):
    """A smooth path and radii that shrink evenly, for arms and tails."""
    p = catmull(path, sm)
    return p, [r0 + (r1 - r0) * i / (len(p) - 1) for i in range(len(p))]


def along(p0, d0, p1, d1, n, length=None, lift=Z):
    """n + 1 points on a soft curve from p0 (leaving along d0) to p1 (arriving along d1). With a length, the curve bows towards lift until it is that long."""
    p0, p1, d0, d1 = V(p0), V(p1), V(d0).normalized(), V(d1).normalized()

    def points(k, m=64):
        s = (p1 - p0).length
        a, b_ = p0 + d0 * s * (.33 + .5 * k) + lift * s * k * 1.2, p1 - d1 * s * (.33 + .5 * k)
        return [p0 * (1 - t) ** 3 + a * 3 * t * (1 - t) ** 2 + b_ * 3 * t * t * (1 - t) + p1 * t ** 3 for t in (i / m for i in range(m + 1))]

    def size(q):
        return sum((b_ - a).length for a, b_ in zip(q, q[1:]))
    k = 0
    if length:
        low, high = -.2, 3.
        for _ in range(26):
            k = (low + high) / 2
            low, high = (k, high) if size(points(k)) < length else (low, k)
    q = points(k)
    total, out, run, j = size(q), [q[0]], 0, 0
    for i in range(1, n):
        want = total * i / n
        while run + (q[j + 1] - q[j]).length < want:
            run += (q[j + 1] - q[j]).length; j += 1
        out.append(q[j].lerp(q[j + 1], (want - run) / max(1e-9, (q[j + 1] - q[j]).length)))
    return out + [q[-1]], total


def bow(b, w, h, sw, inner, knot, tails=1., thick=.10, at=I4, bones=None, drop=.9, n=9):
    """A tied ribbon bow in the XZ plane, front towards -Y, knot at the origin. w is half the width, h the height of a loop, thick the depth of the ribbon.
    bones: (left loop, right loop, knot, left tail, right tail)."""
    bones = bones or (None,) * 5
    with b.on(at):
        for s in (-1, 1):
            b.bone = bones[0 if s > 0 else 1]
            # one closed loop: out on the lower side, round, and back over the top. Broad ribbon, so the loop stays open and you see the darker inside
            path = catmull([(.04, 0, -.02), (.42, -.05, -.30), (.86, -.02, -.34), (1.04, .02, .05), (.88, .02, .50), (.46, -.02, .42), (.05, 0, .06)], n // 3 + 1)
            wide = [w * (.13 + .30 * sin(pi * min(1, max(0, i / (len(path) - 1)))) ** .7) for i in range(len(path))]
            P = [V((s * p.x * w, p.y * w, p.z * h)) for p in path]
            ribbon(b, P, wide, Y, sw, inner, thick * .5)
            b.bone = bones[3 if s > 0 else 4]
            if tails:
                L = tails
                P = catmull([(s * .06 * w, -.03 * w, -.04 * h), (s * .30 * w, -.20 * w, -.34 * h * L * drop), (s * .52 * w, -.16 * w, -.78 * h * L * drop), (s * .74 * w, -.30 * w, -1.18 * h * L * drop)], 4)
                ribbon(b, P, [w * (.12 + .15 * i / (len(P) - 1)) for i in range(len(P))], V((s * .85, 0, .52)), sw, inner, thick * .5, notch=.18 * w)
        b.bone = bones[2]
        b.ball((0, -.03 * w, 0), (.19 * w, .20 * w, .23 * h), knot, 12, 8, k=.8)
        for x in (-.09, 0, .09):
            b.tube([(x * w, -.02 * w - .185 * w * (1 - 6 * abs(x)), z * h) for z in (.17, .09, 0, -.09, -.17)], [.004, .020 * w, .026 * w, .020 * w, .004], inner, 5)


def ribbon(b, path, half, across, sw, inner, thick, notch=0):
    """A flat band along a path. half: half width per point, across: direction of the width. The two sides have their own colour."""
    n = len(path); v0, f0 = len(b.v), len(b.f); top, low = [], []
    for i, p in enumerate(path):
        t = (path[min(n - 1, i + 1)] - path[max(0, i - 1)]).normalized(); u = V(across); u = (u - t * u.dot(t)).normalized(); m = t.cross(u)
        for rows, side in ((top, 1), (low, -1)):
            r = []
            for j in range(5):
                q = (j - 2) / 2; edge = abs(q)
                e = t * notch * edge if i == n - 1 else V((0, 0, 0))
                r.append(b.vt(p + u * half[i] * q + m * side * thick * (.5 if edge < 1 else .25) + e))
            rows.append(r)
    length = [0]
    for a, c in zip(path, path[1:]):
        length.append(length[-1] + (c - a).length)
    U = [l / length[-1] for l in length]
    for i in range(n - 1):
        for j in range(4):
            uv = [(U[i], j / 4), (U[i + 1], j / 4), (U[i + 1], (j + 1) / 4), (U[i], (j + 1) / 4)]
            b.fc([top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]], sw, uv)
            b.fc([low[i][j + 1], low[i + 1][j + 1], low[i + 1][j], low[i][j]], inner, uv[::-1])
        for j, flip in ((0, 1), (4, 0)):
            q = [top[i][j], low[i][j], low[i + 1][j], top[i + 1][j]]
            b.fc(q if flip else q[::-1], sw, [(U[i], .04), (U[i], .06), (U[i + 1], .06), (U[i + 1], .04)][::1 if flip else -1])
    for i, flip in ((0, 0), (n - 1, 1)):
        for j in range(4):
            q = [top[i][j], top[i][j + 1], low[i][j + 1], low[i][j]]
            b.fc(q[::-1] if flip else q, inner, [(U[i], .5)] * 4)
    b.close(v0, f0)
