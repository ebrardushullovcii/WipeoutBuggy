"""Does the ground poke through a roof, a ramp or a mat?  python look/cover.py, from art/map-corn. Lists every skin with places where the ground is higher."""
import os
import bpy, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('corn-look.blend')); s = bpy.context.scene; bpy.context.view_layer.update(); g = s.objects['Corn field • ground'].data; P = np.empty(len(g.vertices) * 3, 'f'); g.vertices.foreach_get('co', P); P = P.reshape(-1, 3); E = np.empty(len(g.edges) * 2, 'i'); g.edges.foreach_get('vertices', E); Q = np.vstack([P, P[E.reshape(-1, 2)].mean(1)]); bad = 0
for o in s.objects:
    if o.type != 'MESH' or not o.name.startswith(('Barn roof', 'Greenhouse', 'Long jump', 'Cherry', 'Berry', 'Pumpkin pie', 'Doormat', 'Foundation', 'Berth', 'Popcorn kettle', 'Butter')): continue
    v = [o.matrix_world @ p.co for p in o.data.vertices]; tree = BVHTree.FromPolygons(v, [tuple(p.vertices) for p in o.data.polygons]); a = np.array(v); lo, hi = a.min(0), a.max(0); near = Q[(Q[:, 0] > lo[0]) & (Q[:, 0] < hi[0]) & (Q[:, 1] > lo[1]) & (Q[:, 1] < hi[1])]; under = over = 0; worst = 0.
    for p in near:
        hit = tree.ray_cast(V(p) + V((0, 0, 3)), V((0, 0, -1)), 6)[0]
        if hit is None: continue
        d = hit.z - p[2]; over += 1; under += d < .004; worst = min(worst, d)
    if under and worst > -1: print('%-28s %4d of %5d places, up to %.0f cm' % (o.name, under, over, -100 * worst)); bad += 1
print('Skins the ground pokes through:', bad)
