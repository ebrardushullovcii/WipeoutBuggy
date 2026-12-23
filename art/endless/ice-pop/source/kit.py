"""Shared set-up of the ice pop: the modelling kit of the super weapons with this folder's own paint. Only reads super-weapons/source. Metres, Z up, front is -Y."""
import importlib.util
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
_spec = importlib.util.spec_from_file_location('ice_pop_regions', os.path.join(HERE, 'regions.py'))
_regions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_regions)
REG, FLAVOURS = _regions.R, _regions.FLAVOURS
ROOT, SRC = HOME, HERE


def materials():
    """M_IcePop: one colour and one roughness map for everything."""
    def image(name, space):
        i = bpy.data.images.load(os.path.join(HERE, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space
        i.pack()
        return i
    m = bpy.data.materials.new('M_IcePop')
    m.use_nodes = True
    tree = m.node_tree
    shader = tree.nodes['Principled BSDF']
    for k, (name, space) in enumerate((('IcePop_Paint', 'sRGB'), ('IcePop_ORM', 'Non-Color'))):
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


def tidy_file(path):
    """Packs the pictures and saves without private paths."""
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    tidy = {'__name__': 'tidy', '__file__': 'x'}
    exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
    tidy['tidy_save'](path)
