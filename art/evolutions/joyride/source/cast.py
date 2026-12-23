"""Frozen copies of finished pieces and surfers for the pictures on a plain background. Used by studio.py, reads only."""
LOOKS = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')
CROWD = ART + '/surfers/crowd/surfer-crowd.blend'


def begin_cast():
    global _files, _clips
    _files, _clips = {}, {}


def _load(path):
    if path not in _files:
        with bpy.data.libraries.load(path) as (x, y): y.objects = [n for n in x.objects if n not in ('Key', 'Rim', 'Fill') and not n.startswith(('Spot_', 'CarSpots'))]
        c = bpy.data.collections.new('source'); S.collection.children.link(c); c.hide_render = True
        for o in y.objects: c.objects.link(o)
        _files[path] = {o.name.split('.')[0]: o for o in y.objects}
    return _files[path]


def put(path, meshes, action, frame_, M=I4):
    """Pieces of a .blend, frozen at one frame of a clip. Placed relative to their root."""
    L = _load(path); out = []
    for o in L.values():
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = t.name != action
    S.frame_set(frame_ + 1); S.frame_set(frame_); dg = bpy.context.evaluated_depsgraph_get()
    for n in meshes:
        o = L[n]; r = o
        while r.parent: r = r.parent
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(r.matrix_world.inverted() @ o.evaluated_get(dg).matrix_world)
        q = bpy.data.objects.new('v ' + n, me); S.collection.objects.link(q); q.matrix_world = M; out.append(q)
    return out


def surfer(who, action, frame_, M=I4, lod=0):
    """One of the six looks without his board, frozen in any clip made for the shared skeleton."""
    L = _load(CROWD); o = L['surfer-%s_LOD%d' % (who, lod)]; a = o.find_armature()
    if not _clips:
        for f in (CROWD, ART + '/more-weapons/surfer-actions.blend', EVOLUTIONS + '/joyride/surfer-netted.blend'):
            with bpy.data.libraries.load(f) as (x, y): y.actions = x.actions
            for q in y.actions: _clips.setdefault(q.name.split('.')[0], q)
    a.animation_data_create(); a.animation_data.use_nla = False; q = _clips[action]; a.animation_data.action = q; a.animation_data.action_slot = q.slots[0]
    for b in a.pose.bones: b.matrix_basis = Matrix()
    S.frame_set(frame_ + 1); S.frame_set(frame_); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
    import bmesh
    g = o.vertex_groups['board'].index; b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[v.index] for v in o.data.vertices if any(w.group == g and w.weight > .5 for w in v.groups)], context='VERTS'); b.to_mesh(me); b.free()
    n = bpy.data.objects.new('v ' + who, me); S.collection.objects.link(n); n.matrix_world = M; return n


def bone(path, rig, action, frame_, name):
    """Where a bone has carried its surroundings, relative to the root, and where its joint is at rest."""
    a = _load(path)[rig]
    for t in a.animation_data.nla_tracks: t.mute = t.name != action
    S.frame_set(frame_ + 1); S.frame_set(frame_); e = a.evaluated_get(bpy.context.evaluated_depsgraph_get()); r = e.data.bones[name]
    return e.pose.bones[name].matrix @ r.matrix_local.inverted(), r.head_local.copy()
