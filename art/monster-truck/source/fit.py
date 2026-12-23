"""fit.py [file.blend] [size]: puts every weapon part on the truck, plays all their clips and tests real triangles against the truck, the four drivers and each other."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import weapons, spots
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; path = os.path.join(ROOT, a[0] if a else 'monster-truck.blend'); reset(); S = bpy.context.scene; box = lambda v: ' '.join('%s %.2f..%.2f' % (c, min(p[i] for p in v), max(p[i] for p in v)) for i, c in enumerate('xyz'))
with bpy.data.libraries.load(path) as (x, y): y.objects = x.objects
T_ = {}
for o in y.objects:
    if o and o.type == 'MESH' and not o.name.startswith('QL'): S.collection.objects.link(o); T_[o.name] = o
bpy.context.view_layer.update(); mesh = lambda o: ([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]); CAR = {n: BVHTree.FromPolygons(*mesh(o)) for n, o in T_.items()}
W = weapons.load(); TR = {}; swept = {}
for n, r in W.items():
    p, rz = spots.SPOTS[n]; M = Matrix.Translation(p) @ Matrix.Rotation(radians(rz), 4, 'Z'); vs, fs = [], []
    for c in weapons.clips(r) or ['']:
        weapons.play(r, c)
        for f in range(1, 50, 6): S.frame_set(f); v, g = weapons.snapshot(r); k = len(vs); vs += v; fs += [[k + i for i in q] for q in g]
    swept[n] = [M @ v for v in vs]; TR[n] = BVHTree.FromPolygons(swept[n], fs)
    if 'size' in a: print('RESULT size', n, box(vs))
for d in ('nana-nitro', 'captain-crumbs', 'big-tuna', 'dj-coconut'):
    with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if n.endswith('Drive')]
    for o in y.objects: S.collection.objects.link(o)
    rig = next(o for o in y.objects if o.type == 'ARMATURE'); sk = next(o for o in y.objects if o.type == 'MESH' and o.find_armature() == rig); rig.animation_data.use_nla = False; rig.location = C; rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; v, g = [], []
    for f in range(1, 49, 6): S.frame_set(f); e = sk.evaluated_get(bpy.context.evaluated_depsgraph_get()); k = len(v); v += [e.matrix_world @ q.co for q in e.data.vertices]; g += [[k + i for i in q.vertices] for q in e.data.polygons]
    CAR[d] = BVHTree.FromPolygons(v, g)
swing = {}
for i, (up, st) in enumerate(((UP, 1), (UP, -1), (UP, 0), (-DN, 1), (-DN, -1), (0, 1), (0, -1))):
    pose(T_, (up,) * 4, st * LOCK, -st * REAR_LOCK, jaw=16, ten=.12)
    for n in T_:
        if n.startswith(('Wheel', 'Jaw', 'TenTon')): v, g = mesh(T_[n]); V0, G0 = swing.setdefault(n.split('_')[0], ([], [])); k = len(V0); V0 += v; G0 += [[k + q for q in p] for p in g]
for n, (v, g) in swing.items(): CAR[n + ' moving'] = BVHTree.FromPolygons(v, g)
fail = 0; PIN = {'BeachBlaster', 'Catcher'}         # Pinball is made from these two weapons, so they are gone when it appears
for n in TR:
    P2 = [m for m in TR if m != n and TR[n].overlap(TR[m]) and not ('PinballMachine' in (n, m) and PIN & {n, m})]; car = {k: len(TR[n].overlap(t)) for k, t in CAR.items() if TR[n].overlap(t)}
    dr = [k for k in car if k in ('nana-nitro', 'captain-crumbs', 'big-tuna', 'dj-coconut') or 'moving' in k]; fail += len(P2) + len(dr); print('RESULT', n, box(swept[n]), '| parts:', P2 or '-', '| touches:', car)
allv = [p for v in swept.values() for p in v]; print('RESULT everything on:', box(allv)); print('RESULT fit', 'FAILED' if fail else 'PASSED')
