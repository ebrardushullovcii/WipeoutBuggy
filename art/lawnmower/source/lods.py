"""Lighter copies of every part for far away: _LOD1 from about 20 m, _LOD2 from about 45 m. Same pictures, same origins, same shape key."""
from place import *
SHARE = {1: dict(Body=.42, Cockpit=.38, GrassBag=.36, Gnome=.34, Deck=.38, ChuteFlap=.8, Blades=.45, Wheel=.36, Caliper=.35, Axle=.6), 2: dict(Body=.115, Cockpit=.10, GrassBag=.10, Gnome=.12, Deck=.12, ChuteFlap=.4, Blades=.16, Wheel=.10, Caliper=.09, Axle=.25)}


def lighter(o, level, cache):
    key = (o.data.name, level)
    if key not in cache:
        me = o.data.copy(); q = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(q); q.shape_key_clear() if me.shape_keys else None
        m = q.modifiers.new('d', 'DECIMATE'); m.ratio = SHARE[level][o.name.split('_')[0]]; m.use_collapse_triangulate = True
        new = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); new.name = '%s_LOD%d' % (o.data.name, level); bpy.data.objects.remove(q); cache[key] = new
    q = bpy.data.objects.new('%s_LOD%d' % (o.name, level), cache[key]); return q


def make(O, link, root):
    """O: name -> finished part. link(o) puts a new object into its collection. Returns the triangles per level."""
    out = {}
    for level in SHARE:
        cache = {}; out[level] = 0
        for n, o in O.items():
            q = lighter(o, level, cache); link(q); q.parent = root; q.matrix_world = o.matrix_world
            if o.data.shape_keys: full_bag(q)
            out[level] += tri_count(q)
    return out
