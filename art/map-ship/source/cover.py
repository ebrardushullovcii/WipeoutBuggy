"""Does the deck poke through the paint, the words or the tower squares?  python source/cover.py, from this folder's parent. Lists every flat piece with places where the ground is higher."""
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=str(Path(__file__).resolve().parents[1] / 'map-ship.blend')); s = bpy.context.scene; bpy.context.view_layer.update()
g = s.objects['Ship • ground'].data; P = np.empty(len(g.vertices) * 3, 'f'); g.vertices.foreach_get('co', P); P = P.reshape(-1, 3); E = np.empty(len(g.edges) * 2, 'i'); g.edges.foreach_get('vertices', E); Q = np.vstack([P, P[E.reshape(-1, 2)].mean(1)]); bad = 0
for o in s.objects:
    if o.type != 'MESH' or not (o.name.lower().endswith('paint') or o.name.startswith('Tower squares')): continue
    v = [o.matrix_world @ p.co for p in o.data.vertices]; tree = BVHTree.FromPolygons(v, [tuple(p.vertices) for p in o.data.polygons]); under = over = 0; worst, where = 0., None
    for p in Q:
        hit = tree.ray_cast(V(p) + V((0, 0, 1)), V((0, 0, -1)), 2)[0]
        if hit is None: continue
        d = hit.z - p[2]; over += 1; under += d < .004
        if d < worst: worst, where = d, p
    print('%-28s %5d of %6d places too low, worst %.1f cm' % (o.name, under, over, -100 * worst), None if where is None else where.round(1)); bad += under > 0
print('Flat pieces the deck pokes through:', bad)
