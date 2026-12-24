"""Builds, paints and saves Dustin: python package.py [picture size]   ->   ../dustin.blend. export.py writes the GLBs and checks them."""
import os, time; os.environ.setdefault('QUIET', '1')
from moves import *
LIGHT = (4300, 1350)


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
    act = bpy.data.actions.new(name); arm.animation_data.action = act; keys = {}; last = {}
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


def main(px=2048):
    t0 = time.time(); s = reset(); forget(); s.render.fps = 30; P = parts()
    for o, _, room in P: o['texel'] = room
    print('RESULT built', sum(tri_count(o) for o, *_ in P), {o.name: tri_count(o) for o, *_ in P}, flush=True)
    bake_atlas('dustin', [o for o, *_ in P], px, 12); print('RESULT baked', round(time.time() - t0), 's', flush=True)
    for m in bpy.data.materials:
        if m.name == 'dustin | atlas': m.name = 'M_Dustin'; m.use_backface_culling = False
    for o in [o for o in bpy.data.objects if o.name.startswith('PROJ_')]: bpy.data.objects.remove(o)
    for o, *_ in P: o.data.uv_layers[0].name = 'UVMap'
    col = bpy.data.collections.new('find Dustin'); s.collection.children.link(col); arm = skeleton('Dustin', BONES); sums = Bare(BONES); made = [arm]; whole = sum(tri_count(o) for o, *_ in P)
    for lod in (0, 1, 2):
        obs = []
        for o, w, _ in P:
            q = copy(o, 'tmp')
            if lod:      # the big shapes keep a little more, small hardware goes first
                k = LIGHT[lod - 1] / whole * {'tub': 1.15, 'ring': 1.25, 'nozzle': 1.3, 'hose': 1.15, 'trim': .85, 'gauge': .8, 'cord': .7}.get(o.name.split('.')[0], 1); tri_count(q) * k > 5 and thin(q, min(1, k))
            obs.append(groups(q, w))
        o = join('Dustin_LOD%d' % lod, [unique(q) for q in obs] if lod else obs); o.parent = arm; o.modifiers.new('Rig', 'ARMATURE').object = arm; o.hide_render = lod > 0; made.append(o); print('RESULT', o.name, tri_count(o), [m.name for m in o.data.materials], flush=True)
    for c in CLIPS: animate(arm, sums, *c)
    for o in made:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    for o, *_ in P: bpy.data.objects.remove(o)
    for n in (1, 2): bpy.data.objects['Dustin_LOD%d' % n].hide_set(True)
    for a in list(bpy.data.actions):
        if not a.name.startswith('Dustin_'): bpy.data.actions.remove(a)
    bpy.data.orphans_purge(do_recursive=True)
    for im in bpy.data.images:
        if im.packed_file: im.filepath_raw = '//' + im.name.split('.')[0] + '.png'; [setattr(q, 'filepath', im.filepath_raw) for q in im.packed_files]
    s.frame_start, s.frame_end = 1, IDLE + 1; s.frame_set(1); bpy.context.preferences.filepaths.save_version = 0; f = os.path.join(HOME, 'dustin.blend'); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print('RESULT saved', round(os.path.getsize(f) / 1e6, 1), 'MB', round(time.time() - t0), 's', flush=True)


if __name__ == '__main__': a = [x for x in sys.argv[1:] if x.isdigit()]; main(int(a[0]) if a else 2048)
