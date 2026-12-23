"""Shared set-up of the crown: the modelling kit of the super weapons with this folder's own paint. Only reads super-weapons/source. Metres, Z up, front is -Y."""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
SUPER = os.path.join(ART, 'super-weapons', 'source')
sys.dont_write_bytecode = True

# The mesh builder B and the maths helpers
__file__ = os.path.join(SUPER, 'kit.py')
exec(open(__file__, encoding='utf8').read())
_spec = importlib.util.spec_from_file_location('crown_regions', os.path.join(HERE, 'regions.py'))
_regions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_regions)
REG, WORDS = _regions.R, _regions.WORDS


def materials():
    """M_GoldCrown: one colour and one roughness/metal map for everything."""
    def image(name, space):
        i = bpy.data.images.load(os.path.join(HERE, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space
        i.pack()
        return i
    m = bpy.data.materials.new('M_GoldCrown')
    m.use_nodes = True
    tree = m.node_tree
    shader = tree.nodes['Principled BSDF']
    for k, (name, space) in enumerate((('GoldCrown_Paint', 'sRGB'), ('GoldCrown_ORM', 'Non-Color'))):
        t = tree.nodes.new('ShaderNodeTexImage')
        t.image, t.location = image(name, space), (-700, 300 - 350 * k)
        if not k:
            tree.links.new(t.outputs[0], shader.inputs['Base Color'])
            continue
        split = tree.nodes.new('ShaderNodeSeparateColor')
        split.location = (-380, -50)
        tree.links.new(t.outputs[0], split.inputs[0])
        tree.links.new(split.outputs[1], shader.inputs['Roughness'])
        tree.links.new(split.outputs[2], shader.inputs['Metallic'])
    MAT['paint'] = m
