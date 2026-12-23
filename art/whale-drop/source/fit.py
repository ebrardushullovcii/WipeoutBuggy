"""The whale signal on the buggy with all six other parts. blender -b -P fit.py -- [x y z]   Writes work/fit_*.png and prints overlaps."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import anim
SPOT = tuple(float(a) for a in ARGS[:3]) or (.86, -1.2, 1.14)
reset(); S = bpy.context.scene
with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
S.collection.children.link(b.collections[0])
with D.libraries.load(ART + '/weapons-and-items/weapons.blend') as (a, b): b.objects = a.objects
CAR = {'WaveTap_L': 0, 'WaveTap_R': 0, 'ChumBucket': pi, 'BeachBlaster': 0, 'Mortar': 0, 'DuckDispenser': 0, 'Catcher': 0}; have = {o.name: o for o in b.objects if o}
def tree(o): return [o] + [k for c in o.children for k in tree(c)]
bpy.context.view_layer.update(); parts = []
for n, r in CAR.items():
    o = have[n]; s = have['Spot_' + n].location.copy(); o.parent = None
    for q in tree(o):
        if q.name not in S.collection.objects: S.collection.objects.link(q)
        if q.type == 'MESH': parts.append(q)
    o.location = s; o.rotation_euler = (0, 0, r)
with D.libraries.load(ROOT + '/whale-signal.blend') as (a, b): b.objects = a.objects
for o in b.objects: S.collection.objects.link(o)
arm = next(o for o in b.objects if o.type == 'ARMATURE'); arm.location = SPOT; me = [o for o in b.objects if o.type == 'MESH']; bpy.context.view_layer.update()
from mathutils.bvhtree import BVHTree
def bvh(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t
drum = next(o for o in me if 'Mesh' in o.name); PT = [(o.name, bvh(o)) for o in parts]
for f in (1, 9, 13, 16, 31): anim.use(arm, 'Signal_Call', f); t = bvh(drum); print('OVERLAP', f, [n for n, q in PT if t.overlap(q)] or 'none')
for f, tag, A, L in ((1, 'a', (3.4, -5.2, 2.6), 42), (16, 'b', (3.2, -5.6, 3.0), 34), (16, 'c', (.6, 7.6, 3.9), 34), (1, 'd', (4.6, .4, 2.2), 50)): anim.use(arm, 'Signal_Call', f); quick(WORK + '/fit_%s.png' % tag, A, (.15, -.3, 1.35), L, (640, 480), 12, -.1)
