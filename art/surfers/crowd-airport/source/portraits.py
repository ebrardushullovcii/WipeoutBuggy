"""Large close-ups on a plain background: each surfer from the front, from behind, and the head. blender -b -P portraits.py -- [looks] [samples]   DEV=CPU leaves the graphics card alone."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from airport_stage import *
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; plain(); arm, O = load(); pose(arm, 'Idle', 1)
bpy.data.materials['sand'].node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.30, .33, .27, 1)      # between tarmac and grass
for k in (a[0].split(',') if a else LOOKS):
    me = freeze(O[k, 0]); obs = [put(me, (-1.42, 0, 0), radians(-14)), put(me, (.98, 0, 0), radians(-14) + pi)]; gpu(S, int(a[1]) if len(a) > 1 else 48)
    if os.getenv('DEV') == 'CPU': S.cycles.device = 'CPU'
    c = aim((-.1, -14, 3.0), (-.1, 0, 1.17), 85); c.data.type = 'ORTHO'; c.data.ortho_scale = 4.8; shoot(ROOT + '/work/' + k + '-figure.png', (1800, 1020))
    [bpy.data.objects.remove(o) for o in obs]; top = max(v.co.z for v in me.vertices if v.co.x < .25); o = put(me, (0, 0, 0), radians(-20)); z = (1.17 + top) / 2 + .02; c = aim((0, -14, z + 1.6), (0, 0, z), 85); c.data.ortho_scale = max(1.08, (top - 1.12) * 1.08); shoot(ROOT + '/work/' + k + '-head.png', (1200, 1200)); bpy.data.objects.remove(o)
