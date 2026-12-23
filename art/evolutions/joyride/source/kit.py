"""Shared set-up of Joyride and Walkabout: the modelling kit of the super weapons, with each evolution's own paint.

Set WEAPON ('joyride' or 'walkabout') before running this. Only reads super-weapons/source. Metres, Z up, fronts face -Y, 30 fps.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EVOLUTIONS = os.path.dirname(os.path.dirname(HERE))
HOME = os.path.join(EVOLUTIONS, WEAPON)
ART = os.path.dirname(EVOLUTIONS)
SUPER = os.path.join(ART, 'super-weapons', 'source')
SHEET_SIZE = 2048                               # the maps of both evolutions. The super weapons use 4096
sys.dont_write_bytecode = True

# The mesh builder B, clip() and the maths helpers. pinball.py also holds the rig helpers move(), about(), rot() and keys().
__file__ = os.path.join(SUPER, 'kit.py')
exec(open(__file__, encoding='utf8').read().replace('4096', str(SHEET_SIZE)))
_rig = open(os.path.join(SUPER, 'pinball.py'), encoding='utf8').read()
exec(_rig[_rig.index('def P(az,el'):_rig.index("STRIPE=((")])

_spec = importlib.util.spec_from_file_location(WEAPON + '_regions', os.path.join(HOME, 'source', 'regions.py'))
_regions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_regions)
REG = _regions.R
ROOT = HOME
SRC = os.path.join(HOME, 'source')
NAME = WEAPON.capitalize()


def materials():
    """M_<Weapon>_Paint, _Glow and _Glass share one colour and one roughness/metal map."""
    def image(name, space='sRGB'):
        i = bpy.data.images.load(os.path.join(SRC, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space
        i.pack()
        return i
    paint, orm = image(NAME + '_Paint'), image(NAME + '_ORM', 'Non-Color')
    for key in ('paint', 'glow', 'glass'):
        m = bpy.data.materials.new('M_%s_%s' % (NAME, key.capitalize()))
        m.use_nodes = True
        tree = m.node_tree
        shader = tree.nodes['Principled BSDF']
        colour = tree.nodes.new('ShaderNodeTexImage')
        colour.image = paint
        colour.location = (-700, 300)
        tree.links.new(colour.outputs[0], shader.inputs['Base Color'])
        rough = tree.nodes.new('ShaderNodeTexImage')
        rough.image = orm
        rough.location = (-700, -50)
        split = tree.nodes.new('ShaderNodeSeparateColor')
        split.location = (-380, -50)
        tree.links.new(rough.outputs[0], split.inputs[0])
        tree.links.new(split.outputs[1], shader.inputs['Roughness'])
        tree.links.new(split.outputs[2], shader.inputs['Metallic'])
        glow = {'glow': 1.0, 'glass': .3}.get(key)
        if glow:
            tree.links.new(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = glow
        if key == 'glass':
            shader.inputs['Alpha'].default_value = .16
            m.surface_render_method = 'BLENDED'
        MAT[key] = m


def turned(b, profile, region, n, M=None, u=1, phase=0, weights=None, cap=False):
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
        return b.loft([((0, 0, z), X * r, Y * r) for r, z in profile], region, n, cap, uv=uv, phase=phase, ws=weights)


def tidy_tiles(b, f0):
    """After a tiled picture: a face that crosses the edge of the tile ends at 1 instead of jumping back to 0."""
    for k in range(f0, len(b.f)):
        uv = b.uv[k][1]
        if uv and max(p[0] for p in uv) - min(p[0] for p in uv) > .5:
            b.uv[k][1] = [(1 if p[0] < .5 else p[0], p[1]) for p in uv]


def rounded(w, h, r, n=4):
    """Outline of a rectangle with round corners."""
    return [(sx * (w / 2 - r) + r * cos(a), sy * (h / 2 - r) + r * sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [radians(a0 + 90 * k / n) for k in range(n + 1)]]


def stops(t, table):
    """Bone weights that fade from one bone to the next. table: (bone, place) in rising order."""
    for (a, ta), (c, tc) in zip(table, table[1:]):
        if t <= tc:
            k = smoothstep(ta, tc, t)
            return {a: 1} if k <= 0 else {c: 1} if k >= 1 else {a: 1 - k, c: k}
    return {table[-1][0]: 1}


def scale_at(p, x, y=None, z=None):
    """Scales round a point. One number for an even size, three for a squash."""
    y = x if y is None else y
    z = x if z is None else z
    return about(p, scl(*(max(.004, k) for k in (x, y, z))))


def turn(rx=0, ry=0, rz=0):
    return rot('Z', rz) @ rot('Y', ry) @ rot('X', rx)


def smooth_clip(rig, name, frames, fn, step=1):
    """fn(f) -> bone: movement from rest in model space. Straight keys on every frame, so the game shows exactly this."""
    clip(rig, name, frames, lambda f: move(rig, fn(f)), step)
    rest(rig)
