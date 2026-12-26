"""The six side by side on a plain background, from the front and from behind. python lineup.py [samples]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corn_stage import *
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; plain(); arm, O = load(); pose(arm, 'Idle', 1); W = 1.75
bpy.data.materials['sand'].node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .40, .10, 1)
obs = [put(freeze(O[k, 0]), ((i - 2.5) * W, 0, 0)) for i, k in enumerate(LOOKS)]; gpu(S, 24); S.cycles.device = 'CPU'; S.cycles.samples = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 24
c = aim((.25, -14, 3.0), (.25, 0, 1.38), 85); c.data.type = 'ORTHO'; c.data.ortho_scale = 6 * W + .2
for name, turn in (('lineup', -.12), ('backs', pi - .12)):
    for o in obs: o.rotation_euler.z = turn
    shoot(ROOT + '/work/' + name + '.png', (1600, 460))
