"""Shared set-up of the springboard and the aim marks: the modelling kit of the super weapons with this folder's own paint.

Only reads super-weapons/source. Metres, Z up, the car's front is -Y, its right is -X.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(HOME)
SUPER = os.path.join(ART, 'super-weapons', 'source')
sys.dont_write_bytecode = True

# The mesh builder B, clip() and the maths helpers. pinball.py also holds the rig helpers move(), about() and rot().
__file__ = os.path.join(SUPER, 'kit.py')
exec(open(__file__, encoding='utf8').read())
_rig = open(os.path.join(SUPER, 'pinball.py'), encoding='utf8').read()
exec(_rig[_rig.index('def P(az,el'):_rig.index("STRIPE=((")])

import importlib.util
_spec = importlib.util.spec_from_file_location('springboard_regions', os.path.join(HERE, 'regions.py'))
_regions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_regions)
REG = _regions.R
ROOT = HOME
SRC = HERE


def materials():
    """M_Springboard_Paint and _Glow share one colour and one roughness/metal map. M_Aim_Column is see-through."""
    def image(name, space='sRGB'):
        i = bpy.data.images.load(os.path.join(HERE, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space
        i.pack()
        return i
    paint, orm = image('Springboard_Paint'), image('Springboard_ORM', 'Non-Color')
    for key, name in (('paint', 'M_Springboard_Paint'), ('glow', 'M_Aim_Glow')):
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
    m = bpy.data.materials.new('M_Aim_Column')
    m.use_nodes = True
    m.surface_render_method = 'BLENDED'
    m.use_backface_culling = False
    tree, picture = m.node_tree, m.node_tree.nodes.new('ShaderNodeTexImage')
    shader = tree.nodes['Principled BSDF']
    picture.image = image('Aim_Column')
    picture.location = (-500, 200)
    tree.links.new(picture.outputs[0], shader.inputs['Base Color'])
    tree.links.new(picture.outputs[0], shader.inputs['Emission Color'])
    tree.links.new(picture.outputs[1], shader.inputs['Alpha'])
    shader.inputs['Emission Strength'].default_value = 1.2
    MAT['water'] = m                    # the kit's slot for a material with a picture of its own
