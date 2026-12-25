"""Makes the two lighter versions of every piece of the tow truck or the ice cream truck, for further away. Reads the finished car and never saves it:
the lighter meshes go into a small file of their own beside it, with the same pivots, texture coordinates and material names.

  blender -b --factory-startup --python-exit-code 1 -P lighter.py -- tow-truck          also: ice-cream-truck
"""
import os, sys
from math import radians
import bpy, bmesh
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ART, 'lawnmower', 'source'))
from export import no_paths
which = sys.argv[-1]; TITLE = which.replace('-', ' ').upper()
SHARE = {1: (.34, .035), 2: (.09, .09)}          # share of the triangles, and the smallest loose bit that stays, in metres. The same as for the five home cars
tris = lambda me: sum(len(p.vertices) - 2 for p in me.polygons)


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


def lighter(old, n):
    """Bits too small to see are gone, the rest is thinned."""
    share, small = SHARE[n]; me = old.copy(); bm = bmesh.new(); bm.from_mesh(me)
    # The finished meshes are split along their texture seams, so pieces are found by where their corners are.
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    gone = [v for g in islands(bm) if max(max(v.co[i] for v in g) - min(v.co[i] for v in g) for i in range(3)) < small for v in g]
    if len(gone) < len(bm.verts) * .7: bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bm.to_mesh(me); bm.free()
    q = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(q)
    d = q.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, max(40, tris(old) * share) / max(1, tris(me))); d.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); new = bpy.data.meshes.new_from_object(q.evaluated_get(dg), depsgraph=dg); bpy.data.objects.remove(q); bpy.data.meshes.remove(me)
    new.name = '%s_LOD%d' % (old.name, n); new.polygons.foreach_set('use_smooth', [True] * len(new.polygons)); new.set_sharp_from_angle(angle=radians(50)); return new


bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.open_mainfile(filepath=os.path.join(ART, which, which + '.blend')); bpy.context.view_layer.update()
car = [o for o in bpy.data.collections[TITLE].all_objects if o.type == 'MESH' and not o.name.startswith('Count_')]          # the counter is two flat digits
count = {0: sum(tris(o.data) for o in car)}; far = {}
for n in SHARE:
    c = far[n] = bpy.data.collections.new('%s LOD%d' % (TITLE, n)); made = {}
    for o in car:
        if o.data.name not in made: made[o.data.name] = lighter(o.data, n)
        q = bpy.data.objects.new('%s_LOD%d' % (o.name, n), made[o.data.name]); c.objects.link(q); q.matrix_world = o.matrix_world
    count[n] = sum(tris(o.data) for o in c.objects)
# Only what is new stays, and the materials keep nothing but their names: the pictures are in the car's own file.
s = bpy.context.scene
for c in list(s.collection.children): s.collection.children.unlink(c)
for c in far.values(): s.collection.children.link(c)
keep = {o for c in far.values() for o in c.objects}
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o)
for m in bpy.data.materials:
    if m.node_tree: m.node_tree.nodes.clear()
for _ in range(4): bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
for i in list(bpy.data.images): bpy.data.images.remove(i)
no_paths(); f = os.path.join(ART, which, which + '-lighter.blend'); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('RESULT', which, 'triangles', count, 'meshes', len(bpy.data.meshes), 'materials', sorted(m.name for m in bpy.data.materials), '%.2f MB' % (os.path.getsize(f) / 1e6))
