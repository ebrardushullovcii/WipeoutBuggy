"""The modelling kit of the super weapons, set up for one mini evolution. Only reads the finished folders. Metres, Z up, fronts face -Y.

The file is the same in sticky-ball and dizzy-board, so either folder works without the other. regions.py names the maps.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
SUPER = os.path.join(ART, 'super-weapons', 'source')
sys.dont_write_bytecode = True


def part_of(path, start, end=None):
    text = open(path, encoding='utf8').read()
    return text[text.index(start):text.index(end) if end else None]


# The mesh builder B, clip() and the maths helpers. pinball.py also holds the rig helpers move(), about(), rot() and keys().
__file__ = os.path.join(SUPER, 'kit.py')
exec(open(__file__, encoding='utf8').read())
exec(part_of(os.path.join(SUPER, 'pinball.py'), 'def P(az,el', 'STRIPE=(('))

_spec = importlib.util.spec_from_file_location('evolution_regions', os.path.join(HERE, 'regions.py'))
_regions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_regions)
REG, MAPS = _regions.R, _regions.MAPS
ROOT, SRC = HOME, HERE
MATS = ['paint', 'glow', 'glass', 'water']       # the builder's own list. Only paint and glow are used here


def materials():
    """M_<Maps>_Paint and M_<Maps>_Glow share one colour map and one roughness/metal map."""
    def image(name, space='sRGB'):
        i = bpy.data.images.load(os.path.join(HERE, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space
        i.pack()
        return i
    paint, orm = image(MAPS + '_Paint'), image(MAPS + '_ORM', 'Non-Color')
    for key in MATS:
        m = bpy.data.materials.new('M_%s_%s' % (MAPS, key.capitalize()))
        m.use_nodes = True
        tree = m.node_tree
        shader = tree.nodes['Principled BSDF']
        colour, rough, split = (tree.nodes.new(n) for n in ('ShaderNodeTexImage', 'ShaderNodeTexImage', 'ShaderNodeSeparateColor'))
        colour.image, rough.image = paint, orm
        colour.location, rough.location, split.location = (-700, 300), (-700, -50), (-380, -50)
        tree.links.new(colour.outputs[0], shader.inputs['Base Color'])
        tree.links.new(rough.outputs[0], split.inputs[0])
        tree.links.new(split.outputs[1], shader.inputs['Roughness'])
        tree.links.new(split.outputs[2], shader.inputs['Metallic'])
        if key == 'glow':
            tree.links.new(colour.outputs[0], shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = .55
        MAT[key] = m


def scale_at(p, x, y=None, z=None):
    """Scales round a point. One number for an even size, three for a squash."""
    y = x if y is None else y
    z = x if z is None else z
    return about(p, scl(*(max(.004, k) for k in (x, y, z))))


def outward(d):
    """Stands on a surface that looks along d: local +Z is d, and local -Y, a surfer's front, is as close to 'up' as it gets."""
    d = V(d).normalized()
    y = -(Z - d * d.z) if abs(d.z) < .97 else Y - d * d.y
    y.normalize()
    return Matrix((y.cross(d), y, d)).transposed().to_4x4()
