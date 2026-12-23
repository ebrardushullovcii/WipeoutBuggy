# The shared kit of the super weapons with this evolution's own 2048 atlas, the pose helpers from Pinball and a skin that melts simple shapes into one. Metres, Z up, -Y forward.
import os
_SRC = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(_SRC, '..', '..', '..')); SUPER = os.path.join(ART, 'super-weapons', 'source'); ATLAS = open(os.path.join(_SRC, 'maps', 'name.txt')).read().strip()
def _shared(name, start='', end=''):
    t = open(os.path.join(SUPER, name), encoding='utf8').read(); return t[t.index(start):t.index(end) if end else None]
def _swap(t, *pairs):
    for a, b in pairs:
        assert a in t, 'the shared kit has changed: ' + a
        t = t.replace(a, b)
    return t
exec(_swap(_shared('kit.py'),
    ("'Super':'regions',", "'Super':'regions',ATLAS:'regions',"),
    ("MATS=['paint','glow','glass','water']", "MATS=['paint','glow','glass']"),
    ("P,O,W=img(ATLAS+'_Paint'),img(ATLAS+'_ORM','Non-Color'),img(SHEET)", "P,O,W=img(ATLAS+'_Paint'),img(ATLAS+'_ORM','Non-Color'),None"),
    ("+['M_Super_Water']", ""), ("/4096", "/2048"),
    ("os.path.join(os.path.dirname(ROOT),folder,file)", "os.path.join(ART,folder,file)"),
    ("os.path.join(os.path.dirname(ROOT),'surfers'", "os.path.join(ART,'surfers'")))
exec(_shared('pinball.py', '# ------------------------------------------------------------------ helpers', 'STRIPE=(('))
_t = open(os.path.join(ART, 'last-weapons', 'source', 'kit.py'), encoding='utf8').read(); exec(_t[_t.index('def reach('):_t.index('def walls(')])     # two-bone arms

def melt(shapes, voxel, faces, smooth=4, floor=None):
    # simple overlapping shapes become one smooth skin. shapes(b) fills a mesh builder. Returns points and faces
    q = B(); shapes(q); o = q.make('melt'); bpy.context.view_layer.objects.active = o
    for kind, sets in (('REMESH', dict(mode='VOXEL', voxel_size=voxel)), ('SMOOTH', dict(factor=.5, iterations=smooth)), ('DECIMATE', None)):
        m = o.modifiers.new(kind, kind)
        if sets is None: sets = dict(ratio=min(1, faces / max(1, tris(o))), use_collapse_triangulate=True)
        for k, v in sets.items(): setattr(m, k, v)
        bpy.ops.object.modifier_apply(modifier=m.name)
    P = [v.co.copy() for v in o.data.vertices]; F = [tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o, do_unlink=True)
    if floor is not None:
        for p in P: p.z = max(p.z, floor)
    return P, F
def tree(P, F): return __import__('mathutils.bvhtree', fromlist=['BVHTree']).BVHTree.FromPolygons(P, F)
def coat(b, P, F, paint, weight, keep=None):
    # adds a melted skin to a builder. paint(points of a face, middle, normal) -> region, uvs. weight(point) -> bones
    ix = {}
    for f in F:
        q = [P[i] for i in f]; n = (q[1] - q[0]).cross(q[2] - q[0])
        if n.length < 1e-9: continue
        n.normalize(); c = sum(q, V()) / len(q)
        if keep and not keep(c, n): continue
        for i in f:
            if i not in ix: ix[i] = b.vt(P[i], weight(P[i]))
        b.fc([ix[i] for i in f], *paint(q, c, n))
def joint(h, p, R=I4, S=I4): return Matrix.Translation(V(p)) @ R @ S @ Matrix.Translation(-V(h))     # a bone with its head at rest in h, now at p
def inward(b, rows, sw, n=24, ws=None):     # the inside of something hollow: a loft that is seen from within
    f0 = len(b.f); b.loft(rows, sw, n, False, ws=ws)
    for k in range(f0, len(b.f)): b.f[k].reverse(); b.uv[k][1] = b.uv[k][1][::-1]
