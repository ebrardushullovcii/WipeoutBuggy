"""Quick check pictures. blender -b -P view.py -- clip frame view,view [lod] [height px] [looks]   views: front back top left right face"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
a = sys.argv[sys.argv.index('--') + 1:] + [''] * 6; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; sun = plain(); arm, O = load(); pose(arm, a[0], a[1]); lods = [int(q) for q in (a[3] or '0')]; looks = a[5].split(',') if a[5] else LOOKS; px = int(a[4] or 420); n = len(looks); W = 1.75
n *= len(lods); obs = [put(freeze(O[k, l]), ((i * len(lods) + e - (n - 1) / 2) * W, 0, 0)) for i, k in enumerate(looks) for e, l in enumerate(lods)]; gpu(bpy.context.scene, 32)
for v in a[2].split(','):
    ang = {'front': 0, 'back': pi, 'left': pi / 2 * 1.1, 'right': -.7, 'face': -.12, 'top': 0}[v]
    for o in obs: o.rotation_euler.z = -ang
    if v == 'top': c = aim((0, -.01, 40), (0, 0, 0), 120); c.data.type = 'ORTHO'; c.data.ortho_scale = n * W
    elif v == 'face': c = aim((0, -14, 2.0), (0, 0, 1.62), 85); c.data.type = 'ORTHO'; c.data.ortho_scale = n * W * .93
    else: c = aim((0, -14, 2.6), (0, 0, .98), 85); c.data.type = 'ORTHO'; c.data.ortho_scale = n * W
    r = n * W / {'face': 1.05, 'top': 1.8}.get(v, 2.25); shoot(ROOT + '/work/v-%s.png' % v, (int(px * r), px))
