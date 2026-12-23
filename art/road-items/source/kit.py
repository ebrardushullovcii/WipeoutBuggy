"""Shared set-up of the road items: the modelling kit of the super weapons with this folder's own paint.

Only reads super-weapons/source. Metres, Z up, fronts face -Y.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(HOME)
SUPER = os.path.join(ART, 'super-weapons', 'source')
sys.dont_write_bytecode = True

# The mesh builder B, clip() and the maths helpers. pinball.py also holds the rig helpers move(), about(), rot() and keys().
__file__ = os.path.join(SUPER, 'kit.py')
exec(open(__file__, encoding='utf8').read())
_rig = open(os.path.join(SUPER, 'pinball.py'), encoding='utf8').read()
exec(_rig[_rig.index('def P(az,el'):_rig.index("STRIPE=((")])

import importlib.util
_spec = importlib.util.spec_from_file_location('road_regions', os.path.join(HERE, 'regions.py'))
_regions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_regions)
REG = _regions.R
ROOT = HOME
SRC = HERE


def materials():
    """M_RoadItems_Paint and _Glow share one colour and one roughness/metal map."""
    def image(name, space='sRGB'):
        i = bpy.data.images.load(os.path.join(HERE, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space
        i.pack()
        return i
    paint, orm = image('RoadItems_Paint'), image('RoadItems_ORM', 'Non-Color')
    for key, name in (('paint', 'M_RoadItems_Paint'), ('glow', 'M_RoadItems_Glow')):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        tree = m.node_tree
        shader = tree.nodes['Principled BSDF']
        colour, rough = tree.nodes.new('ShaderNodeTexImage'), tree.nodes.new('ShaderNodeTexImage')
        colour.image, rough.image = paint, orm
        colour.location, rough.location = (-700, 300), (-700, -50)
        split = tree.nodes.new('ShaderNodeSeparateColor')
        split.location = (-380, -50)
        tree.links.new(colour.outputs[0], shader.inputs['Base Color'])
        tree.links.new(rough.outputs[0], split.inputs[0])
        tree.links.new(split.outputs[1], shader.inputs['Roughness'])
        tree.links.new(split.outputs[2], shader.inputs['Metallic'])
        if key == 'glow':
            tree.links.new(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = .45
        MAT[key] = m


HIDDEN = .004                       # bones cannot be scaled to nothing, so hidden things shrink to a speck


def scale_at(p, x, y=None, z=None):
    """Scales round a point. One number for an even size, three for a squash."""
    y = x if y is None else y
    z = x if z is None else z
    return about(p, scl(*(max(HIDDEN, k) for k in (x, y, z))))


def blend(z, stops):
    """Bone weights that fade from one bone to the next. stops: (bone, height)."""
    for (a, za), (c, zc) in zip(stops, stops[1:]):
        if z <= zc:
            t = smoothstep(za, zc, z)
            return {a: 1} if t <= 0 else {c: 1} if t >= 1 else {a: 1 - t, c: t}
    return {stops[-1][0]: 1}


def sheet(b, G, region, out, uv=None, W=None):
    """A grid of points as a skin. G[j][i], out is roughly where it looks. uv(u, v) and W[j][i] are optional."""
    v0, f0 = len(b.v), len(b.f)
    nj, ni = len(G) - 1, len(G[0]) - 1
    I = [[b.vt(G[j][i], W[j][i] if W else None) for i in range(ni + 1)] for j in range(nj + 1)]
    uv = uv or (lambda u, v: (u, v))
    for j in range(nj):
        for i in range(ni):
            corners = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            b.fc([I[q][p] for p, q in corners], region, [uv(p / ni, q / nj) for p, q in corners])
    b.close(v0, f0, b.M.to_3x3() @ V(out))


def tidy_tiles(b, f0):
    """After a tiled picture: a face that crosses the edge of the tile ends at 1 instead of jumping back to 0."""
    for k in range(f0, len(b.f)):
        uv = b.uv[k][1]
        if uv and max(p[0] for p in uv) - min(p[0] for p in uv) > .5:
            b.uv[k][1] = [(1 if p[0] < .5 else p[0], p[1]) for p in uv]


def rounded(w, h, r, n=4):
    return [(sx * (w / 2 - r) + r * cos(a), sy * (h / 2 - r) + r * sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [radians(a0 + 90 * k / n) for k in range(n + 1)]]


BOLT = ((-.04, .93), (-.8, -.14), (-.09, -.11), (-.42, -.98), (.79, .21), (.12, .14), (.64, .93))


def fall(t, start, speed, ground, g=13., bounce=.38):
    """Where a thrown thing is after t seconds. It bounces once or twice and stays on the ground."""
    p, v = V(start), V(speed)
    for _ in range(3):
        # time until it touches the ground
        q = v.z * v.z + 2 * g * max(0, p.z - ground)
        hit = (v.z + sqrt(q)) / g
        if t <= hit:
            return V((p.x + v.x * t, p.y + v.y * t, p.z + v.z * t - g * t * t / 2))
        t -= hit
        p = V((p.x + v.x * hit, p.y + v.y * hit, ground))
        v = V((v.x * .45, v.y * .45, (g * hit - v.z) * bounce))
    return p
