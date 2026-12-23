# The kit of car-places with this folder's own picture: one material for everything. Metres, Z up, -Y forward, 30 frames a second.
import os
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE)); _t = open(ART + '/car-places/source/kit.py', encoding='utf8').read(); exec(compile(_t, __file__, 'exec'))
def materials():
    m = bpy.data.materials.new('M_EffectCharms'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; a = t.nodes.new('ShaderNodeTexImage'); a.image = bpy.data.images.load(HERE + '/maps/EffectCharms.png', check_existing=True); a.image.pack(); a.location = (-400, 300)
    t.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42; MAT['paint'] = m; m.use_backface_culling = True
def start(): begin(); bpy.context.scene.render.fps = 30
