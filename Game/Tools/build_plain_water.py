"""Builds M_PlainWater: Unreal's water with nothing of ours in it. Runs in the Unreal editor like build_content.py.

It's for measuring only, nothing in the game wears it. -SpeedSwap=M_Sea:/Game/Art/Materials/M_PlainWater puts it on the sea, and what the
graphics card then saves is what our own waves, foam and glints cost. See docs/speed-materials.md.
"""
import os
import unreal as ue
os.environ['WB_STAGES'] = 'none'  # only its helpers
exec(compile(open(os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools', 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

m = fresh('M_PlainWater', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
color = lambda *c: g.node('Constant3Vector', constant=ue.LinearColor(*c))
g.out(color(.90, .965, 1.0), 'BASE_COLOR'); g.out(g.num(.12), 'ROUGHNESS'); g.out(g.num(SETTINGS['water']['shine']), 'SPECULAR')
w = g.node('SingleLayerWaterMaterialOutput'); pins = [str(x) for x in MEL.get_material_expression_input_names(w)]
# The sea's own numbers for clear, shallow water, so the passes behind it have the same work
for pin, src in zip(pins, (color(.00002, .00150, .00150), color(.0062, .00060, .00055), g.num(SETTINGS['water']['towards_sun']))): g.link(src, w, pin)
MEL.recompile_material(m)
EAL.save_asset(MATS + '/M_PlainWater', False)
s = MEL.get_statistics(m)
say('M_PlainWater is built:', s.num_pixel_shader_instructions, 'steps for a pixel and', s.num_vertex_shader_instructions, 'for a point')
