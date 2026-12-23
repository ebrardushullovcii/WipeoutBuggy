"""Frozen poses for the pictures: any of the six surfers in the ice pop, and the bursting pop. Run after kit.py."""

LOD_ = os.getenv('LOD', '0')
_lab, _have = None, {}


def figures_reset():
    global _lab
    _have.clear(); _lab = bpy.data.scenes.new('lab')


def _load(path):
    if path not in _have:
        with bpy.data.libraries.load(path) as (x, y): y.objects, y.actions = x.objects, x.actions
        c = bpy.data.collections.new('lib'); _lab.collection.children.link(c)
        for o in y.objects:
            if o: c.objects.link(o)
        _have[path] = ({o.name.split('.')[0]: o for o in y.objects if o}, {a.name.split('.')[0]: a for a in y.actions if a})
    return _have[path]


def _still(o, arm, action, f):
    arm.animation_data_create(); arm.animation_data.use_nla = False; arm.animation_data.action = action; arm.animation_data.action_slot = action.slots[0]
    for b in arm.pose.bones: b.matrix_basis = I4.copy()
    _lab.frame_set(f); dg = _lab.view_layers[0].depsgraph
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world); return me


def cold_faces():
    """The crowd's picture with the finished frozen face from art/surfers/faces, made there by its own swap.py. Falls back to the usual grin."""
    path = HOME + '/work/coast-1.png'
    return path if os.path.exists(path) else None


def frozen(who, flavour_, clip_, f):
    """One surfer without his board, and the pop round him."""
    pops, acts = _load(HOME + '/surfer-ice-pop.blend'); crowd, _ = _load(ART + '/surfers/crowd/surfer-crowd.blend')
    o = crowd['surfer-%s_LOD%s' % (who, LOD_)]; me = _still(o, o.find_armature(), acts[clip_], f)
    g = o.vertex_groups['board'].index; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[v.index] for v in o.data.vertices if any(w.group == g and w.weight > .5 for w in v.groups)], context='VERTS'); bm.to_mesh(me); bm.free()
    if cold_faces():
        for m in me.materials:
            for t in m.node_tree.nodes:
                if t.type == 'TEX_IMAGE' and t.image and t.image.size[0] == 4096 and t.image.colorspace_settings.name == 'sRGB':
                    t.image = bpy.data.images.load(cold_faces(), check_existing=True)
    p = pops['Extra_IcePop_' + flavour_ + ('_LOD' + LOD_ if LOD_ != '0' else '')]
    return [me, _still(p, p.find_armature(), acts[clip_], f)]


def bits(flavour_, clip_, f):
    have, acts = _load(HOME + '/ice-pop.blend'); o = have['IcePopBits_' + flavour_ + ('_LOD' + LOD_ if LOD_ != '0' else '')]
    return _still(o, o.find_armature(), acts[clip_], f)
