"""Shared set-up of the goat: the modelling kit of the road items with this folder's own paint. Only reads the folders beside it.

Metres, Z up, fronts face -Y.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(HOME)
_mine = HERE, HOME, ART
sys.dont_write_bytecode = True
__file__ = os.path.join(ART, 'road-items', 'source', 'kit.py')
exec(open(__file__, encoding='utf8').read())
HERE, HOME, ART = _mine
_spec = importlib.util.spec_from_file_location('goat_regions', os.path.join(HERE, 'regions.py'))
_regions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_regions)
REG = _regions.R
ROOT, SRC = HOME, HERE


def materials():
    """M_Goat_Paint and M_Goat_Glow share one colour and one roughness/metal map."""
    def image(name, space='sRGB'):
        i = bpy.data.images.load(os.path.join(HERE, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space
        i.pack()
        return i
    paint, orm = image('Goat_Paint'), image('Goat_ORM', 'Non-Color')
    for key, name in (('paint', 'M_Goat_Paint'), ('glow', 'M_Goat_Glow')):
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
