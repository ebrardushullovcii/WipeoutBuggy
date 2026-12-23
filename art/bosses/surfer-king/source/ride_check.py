"""Does the ride wave stay under the golden board, in every frame? And how does every car stand on that board?

python ride_check.py            kings-wave is measured too, to show what was wrong"""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART = os.path.dirname(os.path.dirname(ROOT)); LIFT = .9; bad = 0
sys.path.insert(0, os.path.join(ART, 'car-boards', 'source'))
import cars


def bring(file):
    with bpy.data.libraries.load(os.path.join(ROOT, file)) as (a, b): b.objects = a.objects
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    return b.objects
def shape(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); P = [e.matrix_world @ v.co for v in m.vertices]; F = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return P, F


bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
board = next(o for o in bring('kings-board.blend') if o.type == 'MESH'); P, F = shape(board); T = BVHTree.FromPolygons(P, F)
for file, prefix, y in (('kings-wave.blend', 'KW', -3.), ('kings-ride-wave.blend', 'KR', 0.)):
    obs = bring(file); rig = next(o for o in obs if o.type == 'ARMATURE'); rig.location = (0, y, -LIFT); most = 0; tall = 0
    for t in rig.animation_data.nla_tracks: t.mute = t.name != 'Roll'
    for f in range(1, 25):
        s.frame_set(f); bpy.context.view_layer.update()
        for o in obs:
            if o.type != 'MESH': continue
            for p in shape(o)[0]:
                h = T.ray_cast(p, V((0, 0, -1)))        # a point with the board below it stands on the deck
                if h[0] is not None and h[1].z > .3 and p.z > h[0].z: most += 1; tall = max(tall, p.z - h[0].z)
    print('OUT', file, 'points above the deck in 24 frames:', most, 'highest %.2f m' % tall)
    if prefix == 'KR': bad += most > 0
    for o in obs: bpy.data.objects.remove(o)
for n in cars.FILES:
    root, parts = cars.load(n); bpy.context.view_layer.update(); feet = {}
    for o in parts:
        if 'Wheel' not in o.name: continue
        Q = shape(o)[0]; low = min(p.z for p in Q); G = []
        for p in Q:
            if p.z < low + .06: h = T.ray_cast(V((p.x, p.y, 5)), V((0, 0, -1))); G.append(h[0].z - p.z if h[0] is not None else None)
        feet[o.name] = G
    ok = [g for G in feet.values() for g in G if g is not None]; off = sum(g is None for G in feet.values() for g in G) / sum(len(G) for G in feet.values()); up = max(ok); print('OUT', n, 'on the golden board: lift %.2f m,' % up, 'tyre prints past the edge %d%%,' % round(off * 100), 'largest gap under a wheel %.2f m' % max(up - max([g for g in G if g is not None], default=-9) for G in feet.values()))
    for o in parts + [root]: bpy.data.objects.remove(o)
sys.exit(bad)
