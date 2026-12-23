"""Shared by enemy.py and scene_effects.py: a crowd surfer in one moment of a clip, wearing what the new effects put on it."""
import os
ART = ART if 'ART' in globals() else os.path.dirname(os.path.dirname(HERE)) if os.path.basename(HERE) == 'source' else HERE
PLACE = {               # what hangs on which bone, and where, in the pose the surfer was built in (metres, from between its feet)
    'note 1': ('Note_KickMe', 'chest', ((0, .112, 1.17), (-4, 7, 0), 1)),
    'note 2': ('Note_KickMe', 'pelvis', ((.05, .165, .86), (4, -12, 0), .8)),
    'note 3': ('Note_KickMe', 'board', ((.60, -.222, 1.42), (0, 9, 0), 1)),
    'spines': ('Spines', 'pelvis', ((.04, .12, .70), (8, 0, 0), 1.5)),
}
_L = {}
def _load(f):
    if f not in _L:
        with bpy.data.libraries.load(f) as (x, y): y.objects = x.objects; y.actions = x.actions
        S_ = bpy.data.scenes.get('wear') or bpy.data.scenes.new('wear'); [S_.collection.objects.link(o) for o in y.objects if o and o.name not in S_.collection.objects]; _L[f] = ({o.name.split('.')[0]: o for o in y.objects if o}, {a.name.split('.')[0]: a for a in y.actions if a})
    return _L[f]
def worn(look_, clip_, frame_, socks=True, things=(), lod=0, board=True, scale=(1, 1)):
    """Meshes around the surfer's own origin. things: names from PLACE."""
    O, A = _load(ART + '/surfers/crowd/surfer-crowd.blend'); E, _ = _load(ART + '/effect-charms/effect-charms.blend'); S_ = bpy.data.scenes['wear']; out = []; low = '_LOD1' if lod else ''; a = A[clip_]; s = O['surfer-%s_LOD%d' % (look_, lod)]; r1, r2 = s.find_armature(), E['Sock_Rig']
    for r in (r1, r2):
        r.animation_data_create(); r.animation_data.use_nla = False; r.animation_data.action = a; r.animation_data.action_slot = a.slots[0]
        for q in r.pose.bones: q.matrix_basis = Matrix()
    S_.frame_set(int(frame_)); dg = S_.view_layers[0].depsgraph; dg.update()
    for o, r in [(s, r1)] + ([(E['Sock_L' + low], r2), (E['Sock_R' + low], r2)] if socks else []):
        m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); m.transform(r.matrix_world.inverted() @ o.matrix_world)
        if o is s and not board:
            import bmesh
            g = o.vertex_groups['board'].index; b = bmesh.new(); b.from_mesh(m); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[v.index] for v in o.data.vertices if any(w.group == g and w.weight > .5 for w in v.groups)], context='VERTS'); b.to_mesh(m); b.free()
        out.append(m)
    R = r1.evaluated_get(dg)
    for n in things:
        o, bone, (p, t, k) = PLACE[n]; m = E[o + (low if o != 'Spines' else '')].data.copy(); m.transform(R.pose.bones[bone].matrix @ R.data.bones[bone].matrix_local.inverted() @ Matrix.Translation(p) @ Matrix.Rotation(radians(t[1]), 4, 'Y') @ Matrix.Rotation(radians(t[0]), 4, 'X') @ Matrix.Scale(k, 4)); out.append(m)
    return out
def ground(n): return _load(ART + '/effect-charms/effect-charms.blend')[0][n].data
