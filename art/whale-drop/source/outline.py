"""Whale outline from above and from the side, for the mark, puddle and lamp. Writes work/outline.npz."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
bpy.ops.wm.open_mainfile(filepath=WORK + '/whale-raw.blend'); T = []
for o in D.objects:
    if o.type != 'MESH' or 'Spout' in o.name or 'Stuck' in o.name: continue
    o.data.calc_loop_triangles(); c = coords(o); i = np.array([t.vertices[:] for t in o.data.loop_triangles]); T.append(c[i])
np.savez(WORK + '/outline.npz', t=np.concatenate(T)); print('OUTLINE', np.concatenate(T).reshape(-1, 3).min(0), np.concatenate(T).reshape(-1, 3).max(0))
# how high the buggy is under the front wings
with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
bpy.context.scene.collection.children.link(b.collections[0]); [setattr(o, 'hide_viewport', True) for o in D.objects if o.name.startswith('BF_')]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
for y in (-1.9, -1.7, -1.5, -1.3, -1.1, -.9, -.7): print(y, [(x, round(h[1].z, 2), h[4].name[:14]) for x in (0, .3, .5, .7, .85, 1.0, 1.15) if (h := bpy.context.scene.ray_cast(dg, V((x, y, 4)), -Z))[0]])
