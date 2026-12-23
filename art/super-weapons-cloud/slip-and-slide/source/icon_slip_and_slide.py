# the coffin with three screaming surfers, coming at you. Much shorter than the real one, with everybody lifted into view, so it still reads at 64 pixels
src = O['CoffinBob_Mesh']; gn = [g.name for g in src.vertex_groups]; f = still('CoffinBob_Mesh', 'Bob_Ride', 4, I4); dom = [gn[max(v.groups, key=lambda a: a.weight).group] for v in src.data.vertices]
bm = bmesh.new(); bm.from_mesh(f.data); bm.verts.ensure_lookup_table(); squeeze = lambda y: y if y < -1.6 else -1.6 + (y + 1.6) * .42
for v in bm.verts:
    v.co.y = squeeze(v.co.y)
    if dom[v.index][:4] == 'wing': s = 1 if v.co.x > 0 else -1; c = V((s * .95, -.4, 1.3)); v.co = c + (v.co - c) * 1.25 + V((s * .10, 0, .35))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if dom[v.index] in ('pile', 'card', 'can_1', 'can_2', 'can_3', 'spray')], context='VERTS'); bm.to_mesh(f.data); bm.free(); obs = [f]
AR = os.path.dirname(os.path.dirname(ROOT))
with D.libraries.load(AR + '/surfers/crowd/surfer-crowd.blend') as (x, y): y.objects = [n for n in x.objects if n in ('surfer-crowd', 'surfer-kip_LOD0', 'surfer-coco_LOD0', 'surfer-june_LOD0', 'surfer-bo_LOD0')]
crew = {o.name.split('.')[0]: o for o in y.objects}; [S.collection.objects.link(o) for o in y.objects]; [setattr(o, 'hide_render', True) for o in y.objects]; rig = crew['surfer-crowd']
with D.libraries.load(ROOT + '/surfer-bob.blend') as (x, y): y.actions = ['Surfer_BobRide']; y.objects = ['Extra_Bib']
ride, bib_ = y.actions[0], y.objects[0]; S.collection.objects.link(bib_); bib_.hide_render = True; rig.animation_data_create(); rig.animation_data.action = ride; rig.animation_data.action_slot = ride.slots[0]
for m in bib_.modifiers: m.object = rig
bib_.parent = None
for name, fr, M in (('surfer-coco_LOD0', 3, T((-.62, -.30, 1.42), (4, -14, 10), 1.12)), ('surfer-june_LOD0', 15, T((.66, -.28, 1.40), (4, 14, -8), 1.12)), ('surfer-kip_LOD0', 7, T((.02, .30, 2.00), (6, 0, 2), 1.22))):
    S.frame_set(fr); bpy.context.view_layer.update()
    for o in (crew[name], bib_):
        me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); n = D.objects.new('icon ' + o.name, me); S.collection.objects.link(n); n.matrix_world = M; g = o.vertex_groups.get('board')
        if g: b2 = bmesh.new(); b2.from_mesh(me); b2.verts.ensure_lookup_table(); bmesh.ops.delete(b2, geom=[b2.verts[v.index] for v in o.data.vertices if any(k.group == g.index and k.weight > .5 for k in v.groups)], context='VERTS'); b2.to_mesh(me); b2.free()
        obs.append(n)
az, el = 16, 9
