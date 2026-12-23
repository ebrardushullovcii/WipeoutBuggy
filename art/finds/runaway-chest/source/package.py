"""Builds, paints and saves the runaway chest: python package.py [picture size]   ->   ../runaway-chest.blend. export.py writes the GLBs and checks them.

Three things in the file, each on a skeleton of its own: RunawayChest, Spill (what falls out) and Sand. Clips that belong together have the same name and length."""
import os, time; os.environ.setdefault('QUIET', '1')
from moves import *
LIGHT = {'RunawayChest': (3950, 1290), 'Spill': (1100, 380), 'Sand': (330, 110)}


def thin(o, k):
    if o.data.has_custom_normals: bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = k; d.use_collapse_triangulate = True; bake_mods(o)
def unique(o):
    """Heavy thinning can fold a flat piece onto itself. One of the two faces goes, as every importer would drop it anyway."""
    import bmesh
    m = bmesh.new(); m.from_mesh(o.data); seen = set(); twice = []
    for f in m.faces:
        k = frozenset(tuple(round(c, 5) for c in v.co) for v in f.verts); twice.append(f) if len(k) < 3 or k in seen else seen.add(k)
    if twice: bmesh.ops.delete(m, geom=twice, context='FACES'); m.to_mesh(o.data)
    m.free(); return o
def copy(o, name): q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = name; bpy.context.scene.collection.objects.link(q); return q
def groups(o, w):
    """w: function from the places of all points to {bone: weights}, or None to keep the groups it has."""
    if w is None: return o
    co = np.empty(len(o.data.vertices) * 3, F); o.data.vertices.foreach_get('co', co); o.vertex_groups.clear()
    for b, k in w(co.reshape(-1, 3)).items():
        g = o.vertex_groups.new(name=b)
        for i in np.nonzero(k > .004)[0]: g.add([int(i)], float(k[i]), 'REPLACE')
    return o
def skeleton(name, bones):
    d = bpy.data.armatures.new(name + '_Rig'); a = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
    for b, (h, p) in bones.items():
        e = d.edit_bones.new(b); e.head = h; e.tail = V(h) + Y * .12; e.roll = 0
        if p: e.parent = d.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); d.display_type = 'STICK'
    for b in a.pose.bones: b.rotation_mode = 'QUATERNION'
    a.animation_data_create(); return a
def animate(arm, sums, name, frames, fn, loop):
    """One key a frame. Frame 1 is the first, a loop ends on a copy of it."""
    act = bpy.data.actions.new(name if arm.name == 'RunawayChest' else '%s | %s' % (name, arm.name)); arm.animation_data.action = act; keys = {}; last = {}
    for i in range(frames + 1):
        for b, (t, q, z) in sums.solve(fn(0 if loop and i == frames else i))[1].items():
            if b in last and last[b].dot(q) < 0: q = -q
            last[b] = q.copy(); keys.setdefault(b, []).append((*t, *q, *z))
    for b in keys:
        for path in ('location', 'rotation_quaternion', 'scale'): arm.pose.bones[b].keyframe_insert(path, frame=1, group=b)
    cv = {(q.data_path, q.array_index): q for l in act.layers for s in l.strips for cb in s.channelbags for q in cb.fcurves}
    for b, k in keys.items():
        k = np.array(k, F)
        for path, o, w in (('location', 0, 3), ('rotation_quaternion', 3, 4), ('scale', 7, 3)):
            for j in range(w): c = cv['pose.bones["%s"].%s' % (b, path), j]; v = k[:, o + j]; x = np.arange(1, len(v) + 1, dtype=F); c.keyframe_points.add(len(v) - 1); c.keyframe_points.foreach_set('co', np.stack([x, v], 1).ravel()); c.keyframe_points.foreach_set('interpolation', [1] * len(v)); c.update()
    act.use_frame_range = True; act.frame_start, act.frame_end = 1, frames + 1; act.use_cyclic = loop; act.use_fake_user = True; arm.animation_data.action = None; t = arm.animation_data.nla_tracks.new(); t.name = name; t.strips.new(name, 1, act); t.mute = True
    for b in arm.pose.bones: b.matrix_basis = Matrix.Identity(4)


def brows(o):
    """The two eyebrows get a bone, so they can fly up. They are the two loose pieces above the eyes."""
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); n = 0; hit = []
    for v0 in bm.verts:
        if v0.index in seen: continue
        isl, st = [], [v0]; seen.add(v0.index)
        while st:
            v = st.pop(); isl.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in seen: seen.add(w.index); st.append(w)
        if all(1.26 < v.co.z < 1.48 and v.co.y < -.48 and .04 < abs(v.co.x) < .58 for v in isl) and len(isl) > 12: hit += [v.index for v in isl]; n += 1
    bm.free(); assert n == 2, n; o.vertex_groups['lid'].remove(hit); o.vertex_groups['brows'].add(hit, 1, 'REPLACE')


def main(px=2048):
    t0 = time.time(); s = reset(); forget(); s.render.fps = 30
    with bpy.data.libraries.load(os.path.join(ART, 'weapons-and-items', 'items.blend')) as (a, b): b.objects = ['LootBox_Mesh', 'LootBox_Shades']
    box = list(b.objects); old = {o.parent for o in box if o.parent}
    for o in box:
        s.collection.objects.link(o); o.parent = None; o.matrix_world = Matrix.Identity(4); o.modifiers.clear()
        for g in list(o.vertex_groups):
            if g.name.startswith('prize'): o.vertex_groups.remove(g)
        g2, g3 = o.vertex_groups.get('tongue2'), o.vertex_groups.get('tongue3')      # its tongue has one joint less here
        for v in o.data.vertices:
            for g in v.groups:
                if g3 and g.group == g3.index: g2.add([v.index], g.weight, 'ADD')
        if g3: o.vertex_groups.remove(g3)
        for n in ('root', 'brows'): o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
        for v in o.data.vertices:
            for g in v.groups:
                if g.group == o.vertex_groups['root'].index: o.vertex_groups['body'].add([v.index], g.weight, 'ADD')
        o.vertex_groups.remove(o.vertex_groups['root'])
    brows(box[0])
    L = legs(); fall_ = spill(); sand_ = sand(); room = dict(skin=1.5, toe=1.5, dressed=1.7, sock=1.3, hair=.5)
    for o, _ in L: o['texel'] = room[o.name.split('_')[0]]
    for n, o in fall_.items(): o['texel'] = dict(EscapePlan=1.9, Sunscreen=1.5, Shorts=1.2).get(n, .9)
    for n, o in sand_.items(): o['texel'] = .33
    new = [o for o, _ in L] + list(fall_.values()) + list(sand_.values()); print('RESULT built', sum(tri_count(o) for o in box) + sum(tri_count(o) for o, _ in L), {n: sum(tri_count(o) for o in d.values()) for n, d in (('spill', fall_), ('sand', sand_))}, flush=True)
    bake_atlas('runaway-chest', new, px, 12); print('RESULT baked', round(time.time() - t0), 's', flush=True)
    for m in bpy.data.materials:
        if m.name == 'runaway-chest | atlas': m.name = 'M_RunawayChest'; m.use_backface_culling = False
    for o in [o for o in bpy.data.objects if o.name.startswith('PROJ_')]: bpy.data.objects.remove(o)
    for o in new:
        o.data.uv_layers[0].name = 'UVMap'
        if 'Tint' in o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes['Tint'])
    flat = lambda d: {'root': ((0, 0, 0), None), **{n: ((0, 0, 0), 'root') for n in d}}
    sets = {'RunawayChest': (BONES, [(o, None) for o in box] + L, CLIPS), 'Spill': (flat(fall_), [(o, one(n)) for n, o in fall_.items()], [('Chest_Trip', TRIP, fall, False, ''), ('Chest_Spilled', SPILLED, lambda t: fall(TRIP), True, '')]), 'Sand': (flat(sand_), [(o, one(n)) for n, o in sand_.items()], [('Chest_Dig', DIG, dust, False, '')])}
    for name, (bones, parts, clips) in sets.items():
        col = bpy.data.collections.new('find ' + name); s.collection.children.link(col); arm = skeleton(name, bones); sums = Bare(bones); made = [arm]; full = sum(tri_count(o) for o, _ in parts)
        for lod in (0, 1, 2):
            obs = []; want = LIGHT[name][lod - 1] / full if lod else 1
            for o, w in parts:
                h = o.get('hair')
                if lod == 2 and h: continue
                q = copy(o, 'tmp')
                if lod: k = want * (1.06 if lod == 2 else .94); k *= {'heap': .9 if lod == 1 else .5, 'LootBox_Mesh': 1.0, 'LootBox_Shades': 1.5}.get(o.name.split('.')[0], 1) ; tri_count(q) * k > 5 and thin(q, k) if not h else thin(q, .6)
                obs.append(groups(q, w))
            o = join('%s_LOD%d' % (name, lod), [unique(q) for q in obs] if lod else obs); o.parent = arm; o.modifiers.new('Rig', 'ARMATURE').object = arm; o.hide_render = lod > 0; made.append(o); print('RESULT', o.name, tri_count(o), [m.name for m in o.data.materials], flush=True)
        for c in clips: animate(arm, sums, *c[:4])
        for o in made:
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
        for o, _ in parts: bpy.data.objects.remove(o)
        print('RESULT animated', name, round(time.time() - t0), 's', flush=True)
    for a in old:
        try: bpy.data.objects.remove(a)
        except ReferenceError: pass
    for o in bpy.data.objects:
        if '_LOD1' in o.name or '_LOD2' in o.name: o.hide_set(True)
    for a in list(bpy.data.actions):
        if not a.name.startswith('Chest_'): bpy.data.actions.remove(a)
    bpy.ops.outliner.orphans_purge(do_recursive=True) if bpy.context.area else bpy.data.orphans_purge(do_recursive=True)
    for im in bpy.data.images:
        if im.packed_file: im.filepath_raw = '//' + im.name.split('.')[0] + '.png'; [setattr(q, 'filepath', im.filepath_raw) for q in im.packed_files]
    s.frame_start, s.frame_end = 1, DIG + 1; s.frame_set(1); bpy.context.preferences.filepaths.save_version = 0; f = os.path.join(HOME, 'runaway-chest.blend'); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print('RESULT saved', round(os.path.getsize(f) / 1e6, 1), 'MB', round(time.time() - t0), 's', [o.name for o in bpy.data.objects], flush=True)


if __name__ == '__main__': a = [x for x in sys.argv[1:] if x.isdigit()]; main(int(a[0]) if a else 2048)
