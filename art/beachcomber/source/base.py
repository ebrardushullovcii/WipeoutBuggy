# Reads the tools of ../../new-enemies/source and never changes them. exec this file: it needs the caller's globals.
import os, sys
SRC = os.path.dirname(os.path.abspath(__file__)); THEIRS = os.path.normpath(os.path.join(SRC, '../../new-enemies/source'))
def borrow(name): return compile(open(os.path.join(THEIRS, name), encoding='utf8').read(), name, 'exec')
exec(borrow('kit.py')); exec(borrow('people.py'))
def materials(where='Coast'):
    """One material for everything. The second picture holds glow, roughness and metal in red, green and blue."""
    def img(n, cs): i = bpy.data.images.load(SRC + '/maps/' + n + '.png', check_existing=True); i.colorspace_settings.name = cs; i.pack(); return i
    m = bpy.data.materials.new('M_Beachcomber'); m.use_nodes = True; m.use_backface_culling = True; t = m.node_tree; b = t.nodes['Principled BSDF']; MAT['paint'] = m; L = t.links.new
    a = t.nodes.new('ShaderNodeTexImage'); a.image = img('Beachcomber_' + where, 'sRGB'); a.location = (-700, 300); L(a.outputs[0], b.inputs['Base Color'])
    o = t.nodes.new('ShaderNodeTexImage'); o.image = img('Beachcomber_%s_ORM' % where, 'Non-Color'); o.location = (-900, -50); s = t.nodes.new('ShaderNodeSeparateColor'); s.location = (-600, -50); L(o.outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic'])
    g = t.nodes.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = 1.6; g.location = (-400, -200); L(s.outputs[0], g.inputs[0]); L(a.outputs[0], b.inputs['Emission Color']); L(g.outputs[0], b.inputs['Emission Strength'])
exec(open(os.path.join(SRC, 'figure.py'), encoding='utf8').read())
