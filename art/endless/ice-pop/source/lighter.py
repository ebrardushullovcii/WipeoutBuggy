"""Lighter meshes for far away: small loose parts go first, the rest is thinned. Same bones and material."""


def no_loose(o):
    """Points without a face would only exist in Blender, not in the game."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); return o


def thinner(o, n, share):
    me = o.data.copy(); q = bpy.data.objects.new(o.name.replace('_Mesh', '') + '_LOD%d' % n, me); o.users_collection[0].objects.link(q)
    q.parent = o.parent; q.matrix_local = o.matrix_local.copy()
    for g in o.vertex_groups:
        if g.name not in q.vertex_groups: q.vertex_groups.new(name=g.name)
    bm = bmesh.new(); bm.from_mesh(me); seen = set(); gone = []
    for v in bm.verts:
        if v in seen: continue
        stack, part = [v], []; seen.add(v)
        while stack:
            a = stack.pop(); part.append(a)
            for e in a.link_edges:
                w = e.other_vert(a)
                if w not in seen: seen.add(w); stack.append(w)
        if max(max(v.co[k] for v in part) - min(v.co[k] for v in part) for k in range(3)) < (.10, .30)[n - 1]: gone += part
    bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(me); bm.free()
    m = q.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris(o) * share / max(1, tris(q))); m.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = q; bpy.ops.object.modifier_apply(modifier='d')
    for v in me.vertices:                            # one bone per point stays one bone per point
        k = max(v.groups, key=lambda g: g.weight).group
        for g in [g.group for g in v.groups]: q.vertex_groups[g].remove([v.index])
        q.vertex_groups[k].add([v.index], 1, 'REPLACE')
    me.set_sharp_from_angle(angle=radians(60)); q.modifiers.new('Rig', 'ARMATURE').object = o.find_armature()
    return q
