"""Shared set-up of Alien abduction: the modelling kit of the super weapons with this weapon's own paint.

Only reads super-weapons/source. Metres, Z up, fronts face -Y.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
SUPER = os.path.join(ART, 'super-weapons', 'source')
sys.dont_write_bytecode = True

# The mesh builder B, clip() and the maths helpers. pinball.py also holds the rig helpers move(), about(), rot() and keys().
__file__ = os.path.join(SUPER, 'kit.py')
exec(open(__file__, encoding='utf8').read())
_rig = open(os.path.join(SUPER, 'pinball.py'), encoding='utf8').read()
exec(_rig[_rig.index('def P(az,el'):_rig.index("STRIPE=((")])

import importlib.util
_spec = importlib.util.spec_from_file_location('abduction_regions', os.path.join(HERE, 'regions.py'))
_regions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_regions)
REG = _regions.R
ROOT = HOME
SRC = HERE


def materials():
    """M_Abduction_Paint, _Glow and _Glass share one colour and one roughness/metal map. M_Super_Water is the water of the other super weapons."""
    def image(folder, name, space='sRGB'):
        i = bpy.data.images.load(os.path.join(folder, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space
        i.pack()
        return i
    paint, orm, water = image(HERE, 'Abduction_Paint'), image(HERE, 'Abduction_ORM', 'Non-Color'), image(SUPER, 'Super_Water')
    for key, name in zip(MATS, ('M_Abduction_Paint', 'M_Abduction_Glow', 'M_Abduction_Glass', 'M_Super_Water')):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        tree = m.node_tree
        shader = tree.nodes['Principled BSDF']
        colour = tree.nodes.new('ShaderNodeTexImage')
        colour.image = water if key == 'water' else paint
        colour.location = (-700, 300)
        tree.links.new(colour.outputs[0], shader.inputs['Base Color'])
        if key == 'water':
            shader.inputs['Roughness'].default_value = .13
        else:
            rough = tree.nodes.new('ShaderNodeTexImage')
            rough.image = orm
            rough.location = (-700, -50)
            split = tree.nodes.new('ShaderNodeSeparateColor')
            split.location = (-380, -50)
            tree.links.new(rough.outputs[0], split.inputs[0])
            tree.links.new(split.outputs[1], shader.inputs['Roughness'])
            tree.links.new(split.outputs[2], shader.inputs['Metallic'])
        glow = {'glow': 1.1, 'water': .06, 'glass': .5}.get(key)
        if glow:
            tree.links.new(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = glow
        if key == 'glass':
            shader.inputs['Alpha'].default_value = .15
            m.surface_render_method = 'BLENDED'
        MAT[key] = m


def turned(b, profile, region, n, M=None, u=1, phase=0, weights=None):
    """A lathe whose painted strip follows the length of the profile. profile: (radius, height) from v = 0 to v = 1."""
    length = [0]
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        length.append(length[-1] + sqrt((r1 - r0) ** 2 + (z1 - z0) ** 2))
    along = [l / length[-1] for l in length]
    last = len(profile) - 1

    def uv(a, v):
        i = min(last, int(v * last + 1e-6))
        f = v * last - i
        w = along[i] + (along[min(last, i + 1)] - along[i]) * f
        return a * u, w
    with b.on(M or I4):
        return b.loft([((0, 0, z), X * r, Y * r) for r, z in profile], region, n, False, uv=uv, phase=phase, ws=weights)


def blend(z, stops):
    """Bone weights that fade from one bone to the next. stops: (bone, height)."""
    for (a, za), (c, zc) in zip(stops, stops[1:]):
        if z <= zc:
            t = smoothstep(za, zc, z)
            return {a: 1} if t <= 0 else {c: 1} if t >= 1 else {a: 1 - t, c: t}
    return {stops[-1][0]: 1}


def scale_at(p, x, y=None, z=None):
    """Scales round a point. One number for an even size, three for a squash."""
    y = x if y is None else y
    z = x if z is None else z
    return about(p, scl(*(max(.004, k) for k in (x, y, z))))


def tidy_tiles(b, f0):
    """After a tiled picture: a face that crosses the edge of the tile ends at 1 instead of jumping back to 0."""
    for k in range(f0, len(b.f)):
        uv = b.uv[k][1]
        if uv and max(p[0] for p in uv) - min(p[0] for p in uv) > .5:
            b.uv[k][1] = [(1 if p[0] < .5 else p[0], p[1]) for p in uv]
