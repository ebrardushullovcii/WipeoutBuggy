"""Quick check pictures. blender -b -P view.py -- clip frame view,view [lod] [height px] [looks]   views: front back left right face board"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ship_stage import *
a = sys.argv[sys.argv.index('--') + 1:] + [''] * 6; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; plain(); arm, O = load(); pose(arm, a[0], a[1]); lods = [int(q) for q in (a[3] or '0')]; looks = a[5].split(',') if a[5] else LOOKS; px = int(a[4] or 420); W = 1.75
bpy.data.materials['sand'].node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.42, .22, .10, 1)      # teak
n = len(looks) * len(lods); obs = [put(freeze(O[k, l]), ((i * len(lods) + e - (n - 1) / 2) * W, 0, 0)) for i, k in enumerate(looks) for e, l in enumerate(lods)]; gpu(bpy.context.scene, 24)
if os.getenv('DEV') == 'CPU': bpy.context.scene.cycles.device = 'CPU'; bpy.context.scene.cycles.samples = 10
for v in a[2].split(','):
    for o in obs: o.rotation_euler.z = -{'front': 0, 'back': pi, 'left': pi / 2 * 1.1, 'right': -.7, 'face': -.12, 'board': .35}[v]
    if v == 'face': c = aim((0, -14, 2.2), (0, 0, 1.72), 85); c.data.type = 'ORTHO'; c.data.ortho_scale = n * W * .93
    else: c = aim((0, -14, 2.6), (0, 0, 1.06), 85); c.data.type = 'ORTHO'; c.data.ortho_scale = n * W * 1.06; c.location.x += {'front': .22, 'back': -.22}.get(v, 0)
    r = n * W / {'face': 1.25}.get(v, 2.45); shoot(ROOT + '/work/v-%s%s.png' % (v, a[3]), (int(px * r), px))
