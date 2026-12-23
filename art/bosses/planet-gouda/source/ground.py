"""How deep does anything stick in the ground, and which part? python ground.py [every nth frame]"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from base import *
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'planet-gouda.blend')); A = bpy.data.objects['PG_Rig']; n = int(ARGS[0]) if ARGS else 3
for t in A.animation_data.nla_tracks:
    c = t.name; step = '3' if c.startswith('Tiny') else '0'; low = (9, 0, ''); hi = -9
    if c == 'Entrance': continue
    M = [o for o in bpy.data.objects if o.name.startswith('PG_S') and step in o.name.split('_')[1] and o.name.endswith('LOD1')]
    for o in bpy.data.objects:
        if o.name.startswith('PG_S'): o.hide_set(o not in M); o.hide_viewport = o not in M
    for f in range(1, int(t.strips[0].frame_end) + 1, n):
        my.use(A, c, f); dg = bpy.context.evaluated_depsgraph_get(); zz = 9
        for o in M:
            e = o.evaluated_get(dg); a = np.empty(len(e.data.vertices) * 3, F); e.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); i = int(a[:, 2].argmin()); v = o.data.vertices[i]; zz = min(zz, a[i, 2])
            if a[i, 2] < low[0]: low = (round(float(a[i, 2]), 2), f, o.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name)
        hi = max(hi, zz)
    print('%-12s deepest %.2f at frame %d (%s), highest %.2f' % (c, *low, hi), flush=True)
