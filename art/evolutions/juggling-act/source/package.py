"""Builds one evolution: <folder>.blend with the full and two lighter meshes, plus <folder>.glb, -lod1.glb and -lod2.glb.

python package.py juggling-act juggler        folder and script. The other two evolutions are packed by the same file.
"""
import os
import sys

FOLDER, SCRIPT = (sys.argv[1:] + ['juggling-act', 'juggler'][len(sys.argv) - 1:])[:2]
HOME = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', FOLDER))
exec(open(os.path.join(HOME, 'source', SCRIPT + '.py'), encoding='utf8').read())

LODS = globals().get('LODS', {})                # mesh: (share of the triangles for LOD1, LOD2)
LETTERS = [k for k in ('eye', 'eyemad', 'five', 'news', 'a_band', 'a_tri', 'a_tag', 'a_sign', 'a_rules', 'a_pool') if k in REG]
KEEP = globals().get('KEEP', ())                # bones whose surroundings stay finer
SMALL = globals().get('SMALL', {})              # mesh: loose bits smaller than this share of the whole are left out in LOD1, LOD2


def lettered(me, island, uv):
    """Eyes and lettering are never thinned."""
    for f in {f for v in island for f in v.link_faces}:
        act = 'Acts' in me.materials[f.material_index].name
        x = sum(l[uv].uv.x for l in f.loops) / len(f.loops) * 2048; y = (1 - sum(l[uv].uv.y for l in f.loops) / len(f.loops)) * 2048
        for k in LETTERS:
            a, b_, w, h = REG[k]
            if (k in ACT) == act and a < x < a + w and b_ < y < b_ + h: return True
    return False


def islands(bm):
    seen = set()
    for v in bm.verts:
        if v in seen: continue
        todo, out = [v], []; seen.add(v)
        while todo:
            q = todo.pop(); out.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen: seen.add(w); todo.append(w)
        yield out


def lighter(o, n, share):
    """Small loose bits go first, then the rest is thinned. Same skeleton, weights and materials."""
    me = o.data.copy(); ob = bpy.data.objects.new(o.name.replace('_Mesh', '') + '_LOD%d' % n, me); o.users_collection[0].objects.link(ob); ob.parent = o.parent; ob.matrix_local = o.matrix_local.copy()
    want, small = tris(o) * share, max(o.dimensions) * SMALL.get(o.name, (.028, .055))[n - 1]
    bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv[0]; mark = bm.verts.layers.int.new('keep'); gone = []
    for g in islands(bm):
        size = max(max(v.co[k] for v in g) - min(v.co[k] for v in g) for k in range(3))
        if lettered(me, g, uv):
            for v in g: v[mark] = 1
        elif size < small: gone += g
    if len(gone) < len(bm.verts) * .7: bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()
    ratio = want / max(1, tris(ob)); bpy.context.view_layer.objects.active = ob
    if ratio < 1:
        names = [g.name for g in ob.vertex_groups]; thin = ob.vertex_groups.new(name='thin'); kept = [a.value for a in me.attributes['keep'].data]
        for v in me.vertices:
            main = names[max((a for a in v.groups if a.group < len(names)), key=lambda a: a.weight).group] if len(v.groups) else ''
            thin.add([v.index], .02 if kept[v.index] else .15 if main in KEEP else 1, 'REPLACE')
        m = ob.modifiers.new('d', 'DECIMATE'); m.vertex_group = 'thin'; m.ratio = ratio; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); ob.vertex_groups.remove(ob.vertex_groups['thin'])
    me.attributes.remove(me.attributes['keep'])
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context='FACES_ONLY'); bm.to_mesh(me); bm.free(); me.validate(clean_customdata=False)
    clean_weights(ob)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=radians(55))
    if o.find_armature(): ob.modifiers.new('Rig', 'ARMATURE').object = o.find_armature()
    ob.hide_render = True; ob.hide_set(True)
    return ob


def clean_weights(ob):
    """Four bones at most, adding up to one."""
    for v in ob.data.vertices:
        g = sorted(((a.weight, a.group) for a in v.groups), reverse=True); keep = g[:4]; total = sum(w for w, _ in keep) or 1
        for w, i in g[4:]: ob.vertex_groups[i].remove([v.index])
        for w, i in keep: ob.vertex_groups[i].add([v.index], w / total, 'REPLACE')


begin(); roots = build(); s = bpy.context.scene
s.frame_start, s.frame_end = 1, 72; s.frame_set(1)
x = 0
for r in roots:                 # side by side, so the file is easy to look through
    r.location.x = x; x += 6
mine = list(s.collection.children)
full = [o for c in mine for o in c.objects if o.type == 'MESH']
for o in full:
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
    if o.find_armature(): clean_weights(o)
low = {n: [lighter(o, n, LODS.get(o.name, (.34, .11))[n - 1]) for o in full] for n in (1, 2)}
for a in bpy.data.actions: a.use_fake_user = True
studio()
bpy.ops.outliner.orphans_purge(do_recursive=True)
for m in list(bpy.data.materials):
    if not m.users: bpy.data.materials.remove(m)
for o, a, b_ in zip(full, low[1], low[2]):
    print('OUT', o.name, '|', tris(o), '|', tris(a), '|', tris(b_), '|', len(o.find_armature().data.bones) if o.find_armature() else 0, 'bones |', [round(q, 2) for q in o.dimensions], [m.name for m in o.data.materials], flush=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/%s.blend' % FOLDER)
for o in bpy.data.objects:
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = False


def export(name, meshes, clips):
    for o in low[1] + low[2]: o.hide_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    for c in mine:
        for o in c.objects:
            if o.type != 'MESH' or o in meshes: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=HOME + '/%s.glb' % name, export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_extras=True, export_image_format='AUTO')


export(FOLDER, full, True); export(FOLDER + '-lod1', low[1], False); export(FOLDER + '-lod2', low[2], False)
print('OUT saved', FOLDER)
