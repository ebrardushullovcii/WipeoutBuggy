"""Bakes one car's paint into a single set of pictures and writes art/<car>/<car>.blend, with two lighter versions of every piece.   package.py <car> [draft]"""
import importlib, sys, time
from base import *
sys.path.insert(1, os.path.join(ART, 'lawnmower', 'source')); from export import no_paths
which = sys.argv[1]; car = importlib.import_module(which); k = 4 if 'draft' in sys.argv else 1; t0 = time.time(); bpy.context.preferences.filepaths.save_version = 0
SHARE = {1: (.34, .035), 2: (.09, .09)}          # share of the triangles, and the smallest loose bit that stays, in metres


def islands(bm):
    seen = set()
    for v in bm.verts:
        if v in seen: continue
        st, g = [v], []; seen.add(v)
        while st:
            a = st.pop(); g.append(a)
            for e in a.link_edges:
                w = e.other_vert(a)
                if w not in seen: seen.add(w); st.append(w)
        yield g


def lighter(o, n):
    """The same piece for farther away: bits too small to see are gone, the rest is thinned."""
    share, small = SHARE[n]; me = o.data.copy(); me.name = o.data.name + '_LOD%d' % n; bm = bmesh.new(); bm.from_mesh(me); gone = [v for g in islands(bm) if max(max(v.co[i] for v in g) - min(v.co[i] for v in g) for i in range(3)) < small for v in g]
    if len(gone) < len(bm.verts) * .7: bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bm.to_mesh(me); bm.free(); q = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(q); d = q.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, max(60, tri_count(o) * share) / max(1, tri_count(q))); d.use_collapse_triangulate = True; bake_mods(q); me = q.data; bpy.data.objects.remove(q)
    me.name = o.data.name + '_LOD%d' % n; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=radians(50)); return me


s = reset(); A = car.parts(); bake_atlas(car.NAME, list(A.values()), 4096 // k, 12, 9 if k == 1 else 1); print('RESULT baked %ds' % (time.time() - t0), flush=True)
for q in bpy.data.materials: q.name = q.name.replace(' | atlas', '')
for o in list(bpy.data.objects):
    if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
O = car.place(A); c = bpy.data.collections.new(car.TITLE); s.collection.children.link(c); root = bpy.data.objects.new(car.NAME, None); root.empty_display_size = .5; c.objects.link(root)
for n, p in car.PIVOT.items(): pivot(O[n], p)
for n, o in O.items():
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); o.name = n; o.parent = root
    if n.startswith('Wheel'): o['radius_m'] = car.F_[2] if n[6] == 'F' else car.R_[2]
for n, p in dict(Driver=car.C, **getattr(car, 'SPOTS', {})).items(): e = bpy.data.objects.new('Spot_' + n, None); c.objects.link(e); e.parent = root; e.location = p; e.empty_display_size = .2
tris = {0: sum(tri_count(o) for o in O.values())}
for n in SHARE:
    far = bpy.data.collections.new('%s LOD%d' % (car.TITLE, n)); s.collection.children.link(far); made = {}; tris[n] = 0
    for k_, o in O.items():
        if o.data.name not in made: made[o.data.name] = lighter(o, n)
        q = bpy.data.objects.new(k_ + '_LOD%d' % n, made[o.data.name]); far.objects.link(q); q.parent = root; q.location = o.location; tris[n] += tri_count(q)
    far.hide_render = far.hide_viewport = True
for me in bpy.data.meshes: me.name = me.name.split('.')[0]
for _ in range(2):
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
        for q in list(block):
            if q.users == 0: block.remove(q)
for i in bpy.data.images:
    if not i.packed_file: i.pack()
assert len(bpy.data.materials) == 1, [q.name for q in bpy.data.materials]
print('RESULT', car.NAME, 'triangles', tris, 'pieces', len(O), 'materials', len(bpy.data.materials), 'images', [(i.name, i.size[0]) for i in bpy.data.images])
no_paths(); kebab = which.replace('_', '-'); os.makedirs(os.path.join(ART, kebab), exist_ok=True); f = WORK + '/draft-%s.blend' % kebab if k > 1 else os.path.join(ART, kebab, kebab + '.blend'); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print('RESULT saved %ds, %.1f MB' % (time.time() - t0, os.path.getsize(f) / 1e6))
