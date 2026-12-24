"""Two lighter versions of every part, for when the swan is far away: lods.py -> ../swan-boat-lods.blend. Names like the parts, with _LOD1 and _LOD2. Same pivots, UVs and material names, so the game uses the textures of swan-boat.blend."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import export
SHARE = {1: .34, 2: .10}; SMALL = {1: .030, 2: .075}         # how many triangles stay, and which loose bits go first, in metres
KEEP = {'Neck_3': (.55, .22), 'Lid_L': (.5, .25), 'Lid_R': (.5, .25), 'Neck_1': (.5, .2), 'Neck_2': (.5, .2), 'Crown': (.4, .16), 'Sign': (1, .5), 'Beak': (.5, .2)}


def lighter(o, n):
    me = o.data.copy(); q = bpy.data.objects.new('%s_LOD%d' % (o.name, n), me); bm = bmesh.new(); bm.from_mesh(me); want = int(tri_count(o) * (KEEP[o.name][n - 1] if o.name in KEEP else SHARE[n])); seen = set(); gone = []
    for v in bm.verts:
        if v in seen: continue
        st, isl = [v], []; seen.add(v)
        while st: a = st.pop(); isl.append(a); st += [e.other_vert(a) for e in a.link_edges if e.other_vert(a) not in seen and not seen.add(e.other_vert(a))]
        size = max(max(p.co[i] for p in isl) - min(p.co[i] for p in isl) for i in range(3))
        if size < SMALL[n] and o.name not in ('Sign',): gone += isl
    if len(gone) < len(bm.verts) * .7: bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); now = len(bm.faces); bm.to_mesh(me); bm.free(); bpy.context.scene.collection.objects.link(q)
    if want < now: m = q.modifiers.new('d', 'DECIMATE'); m.ratio = want / now; m.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = q; bpy.ops.object.modifier_apply(modifier='d')
    me = q.data; me.validate(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=radians(50)); q.matrix_world = o.matrix_world.copy(); return q


if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=ROOT + '/swan-boat.blend'); bpy.context.preferences.filepaths.save_version = 0; s = bpy.context.scene; src = [o for o in bpy.data.collections['SWAN BOAT'].all_objects if o.type == 'MESH' and not o.name.startswith('Rack_')]; made = {}; shared = {}; bpy.context.view_layer.update()
    for n in (1, 2):
        c = bpy.data.collections.new('SWAN BOAT LOD%d' % n); s.collection.children.link(c); root = bpy.data.objects.new('Swan_LOD%d' % n, None); c.objects.link(root); new = {}
        for o in src:
            k = (o.data.name, n)
            if k in shared: q = bpy.data.objects.new('%s_LOD%d' % (o.name, n), shared[k])
            else: q = lighter(o, n); shared[k] = q.data; q.data.name = '%s_LOD%d' % (o.data.name, n)
            for u in list(q.users_collection): u.objects.unlink(q)
            c.objects.link(q); new[o.name] = q
        for o in src: q = new[o.name]; q.parent = new[o.parent.name] if o.parent and o.parent.name in new else root; q.matrix_parent_inverse = Matrix(); q.matrix_basis = o.matrix_basis.copy()
        made[n] = sum(tri_count(q) for q in new.values()); root.location.x = 3.6 * (n - 1)
    [bpy.data.objects.remove(o) for o in list(bpy.data.collections['SWAN BOAT'].all_objects)]; bpy.data.collections.remove(bpy.data.collections['SWAN BOAT']); bpy.data.orphans_purge(do_recursive=True)
    for i in bpy.data.images: k = 512 if 'color' in i.name else 256; i.scale(k, k); i.pack()
    s['note'] = 'The textures in here are small copies for a look. In the game the lighter parts use the ones of swan-boat.blend: same names, same UVs'
    export.no_paths(); s.render.filepath = '//'; bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/swan-boat-lods.blend', compress=True); print('RESULT triangles', made)
