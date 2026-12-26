"""Builds one enemy with the desert's make.py: shapes, one baked picture, distance versions, and the coast's own skeleton with its clips.
blender -b -P make.py -- small|kite|carrier [raw]      raw skips the bake and saves work/<name>-raw.blend"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow


def lighter(o, name, tris):
    """kit.simpler, but what has to be seen from far away keeps its shape: the words on the captain's back, the small surfer's cocktail umbrella."""
    if name.startswith('kite'): return simpler(o, name, tris)
    q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = name; bpy.context.scene.collection.objects.link(q); q.modifiers.clear(); bpy.context.view_layer.objects.active = q; [k.select_set(k is q) for k in bpy.context.scene.objects]
    words = [v.index for v in q.data.vertices if (v.co.y > .45 and abs(v.co.x) < .95 and 1.45 < v.co.z < 2.32 if name.startswith('crowd') else v.co.z > 1.42)]; k = q.vertex_groups.new(name='calm'); k.add(list({v.index for v in q.data.vertices} - set(words)), 1, 'REPLACE'); k.add(words, .3 if name == 'small-surfer_LOD2' else .12, 'REPLACE')
    if name == 'small-surfer_LOD2':      # nobody sees the dizzy eyes from there, and they shine through
        import bmesh; g = q.vertex_groups['dizzy'].index; bm = bmesh.new(); bm.from_mesh(q.data); d = bm.verts.layers.deform.active; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[d].get(g, 0) > .5], context='VERTS'); bm.to_mesh(q.data); bm.free()
    for _ in range(5):
        n = tri_count(q)
        if n <= tris * 1.02: break
        d = q.modifiers.new('D', 'DECIMATE'); d.ratio = tris / n; d.use_collapse_triangulate = True; d.vertex_group = 'calm'; d.vertex_group_factor = 1; bpy.ops.object.modifier_apply(modifier='D')
    q.vertex_groups.remove(q.vertex_groups['calm']); q.data.validate(); bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False); print('LOD', name, tri_count(q), flush=True); return q


borrow.run('make', borrow.OURS + [('-desert', '-ship'), ("[simpler(ob, '%s_LOD%d'", "[lighter(ob, '%s_LOD%d'")], globals())
