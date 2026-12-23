"""Adds two lighter versions of every part for the distance, on the same places, names and shape keys. Run by package.py, before it saves.
LOD1 is for about 25 m and more, LOD2 for about 60 m and more."""
from place import *
LEVELS = ((1, .27, .030, 160), (2, .055, .11, 24))        # share of the triangles, smallest loose piece that stays in metres, and fewest triangles of a part
MORE = {'Wheel_F': (1.0, 1.5), 'SunHat': (1.1, 1.8), 'Blower': (1.1, 1.8), 'Umbrella': (1.5, 2.4), 'Spring': (.8, .8), 'Cockpit': (.8, .7), 'Body': (1.1, 1.6), 'Rack': (.8, .7)}


def islands(bm):
    seen = set()
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); g = []
        while st:
            a = st.pop(); g.append(a)
            for e in a.link_edges:
                w = e.other_vert(a)
                if w not in seen: seen.add(w); st.append(w)
        yield g


def lighter(o, n, share, small, least):
    old = o.data; me = old.copy(); q = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(q); keys_ = {}
    if old.shape_keys:                       # thin the open umbrella, then give every point the way of the nearest old one
        for k in old.shape_keys.key_blocks: a = np.empty(len(old.vertices) * 3, F); k.data.foreach_get('co', a); keys_[k.name] = a.reshape(-1, 3)
        q.shape_key_clear(); me = q.data; me.vertices.foreach_set('co', keys_['Open'].ravel()); me.update()
    bm = bmesh.new(); bm.from_mesh(me); gone = [v for g in islands(bm) if max(max(v.co[k] for v in g) - min(v.co[k] for v in g) for k in range(3)) < small for v in g]
    if len(gone) < len(bm.verts) * .8: bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bm.to_mesh(me); bm.free(); f = next((v[n - 1] for k, v in MORE.items() if o.name.startswith(k)), 1); want = max(least, tri_count(o) * share * f); m = q.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, want / max(1, tri_count(q))); m.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = q; q.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); me = q.data; me.name = old.name + '_LOD%d' % n
    if keys_:
        from mathutils.kdtree import KDTree
        t = KDTree(len(old.vertices)); [t.insert(p, i) for i, p in enumerate(keys_['Open'])]; t.balance(); P_ = np.array([v.co[:] for v in me.vertices], F); near = np.array([t.find(p)[1] for p in P_]); base = P_ + keys_['Closed'][near] - keys_['Open'][near]; me.vertices.foreach_set('co', base.ravel()); q.shape_key_add(name='Closed')
        for k in ('Open', 'Halfway', 'InsideOut'): b = q.shape_key_add(name=k); b.data.foreach_set('co', (base + keys_[k][near] - keys_['Closed'][near]).astype(F).ravel()); b.value = 0
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=radians(50)); d = q.data; bpy.data.objects.remove(q); return d


def add(O):
    """Gives {level: triangles without racks}."""
    c = bpy.data.collections.new('DRAGSTER lighter versions'); bpy.context.scene.collection.children.link(c); out = {}
    for n, share, small, least in LEVELS:
        made = {}; tail = '_LOD%d' % n
        for k, o in O.items():
            if o.type != 'MESH': continue
            if o.data.name not in made: made[o.data.name] = lighter(o, n, share, small, least)
            q = bpy.data.objects.new(k + tail, made[o.data.name]); c.objects.link(q); q.parent = o.parent; q.matrix_parent_inverse = Matrix(); q.rotation_mode = o.rotation_mode; q.matrix_basis = o.matrix_basis.copy(); q.hide_render = True; q.hide_set(True)
            if not k.startswith('Rack'): out[n] = out.get(n, 0) + tri_count(q)
    return out
