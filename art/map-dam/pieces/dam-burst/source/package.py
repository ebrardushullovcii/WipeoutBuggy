"""Builds dam-burst.blend: both pieces, each in full and in two lighter versions, with their clips. Also dam-burst.glb and the two lighter ones, which are not in Git.
python package.py [fast]      fast leaves out the lighter versions and the GLBs"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for part in ('kit', 'critters', 'leak', 'burst'): exec(compile(open(HERE + '/%s.py' % part, encoding='utf8').read(), part + '.py', 'exec'))
FAST = 'fast' in sys.argv; SHARE = {1: .38, 2: .15}


def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


def lighter(make, arm, col, n, whole):
    """Built again with fewer points in the water, so its stripes stay clean. Of the rest, loose bits nobody misses go first, then it is thinned. Same skeleton."""
    import bmesh
    global LEVEL
    LEVEL = n; o = make(col, arm); LEVEL = 0; me = o.data; names = [m.name for m in me.materials]; water = {names.index(n) for n in RUNNING if n in names}; rest = o.copy(); rest.data = me.copy(); col.objects.link(rest); small = (.95, 1.9)[n - 1]
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in water], context='FACES'); bm.to_mesh(me); bm.free(); bm = bmesh.new(); bm.from_mesh(rest.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in water], context='FACES'); seen = set(); gone = []
    for v in bm.verts:
        if v in seen: continue
        todo = [v]; seen.add(v); part = []
        while todo:
            a = todo.pop(); part.append(a)
            for e in a.link_edges:
                w = e.other_vert(a)
                if w not in seen: seen.add(w); todo.append(w)
        size = max(max(p.co[i] for p in part) - min(p.co[i] for p in part) for i in range(3)); paint = names[part[0].link_faces[0].material_index] == 'Burst paint'
        if size < small * (.22 if paint else 1): gone += part
    bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(rest.data); bm.free(); rest.modifiers.clear(); bpy.context.view_layer.objects.active = rest; m = rest.modifiers.new('thin', 'DECIMATE'); m.ratio = max(.05, min(1, (whole * SHARE[n] - tris(o)) / tris(rest))); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='thin')
    bpy.ops.object.select_all(action='DESELECT'); rest.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); me = o.data
    for v in me.vertices:                                      # thinning mixes weights: four at most, adding up to one
        g = sorted(((a.weight, a.group) for a in v.groups), reverse=True); k = g[:4]; t = sum(w for w, _ in k) or 1
        for _, i in g[4:]: o.vertex_groups[i].remove([v.index])
        for w, i in k: o.vertex_groups[i].add([v.index], w / t, 'REPLACE')
    o.hide_render = True; return o


bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.render.fps = FPS; s.name = 'Bursting dam'; full = []; low = {1: [], 2: []}
for title, make in (('01 The wall leaks', leak), ('02 The wall bursts', burst)):
    c = bpy.data.collections.new(title); s.collection.children.link(c); arm, o = make(c); full.append(o)
    if not FAST: [low[n].append(lighter(make, arm, c, n, tris(o))) for n in (1, 2)]; [q.hide_set(True) for n in (1, 2) for q in low[n]]
    print('OUT', o.name, '|', tris(o), '|', *[tris(low[n][-1]) for n in (1, 2) if not FAST], '|', len(arm.data.bones), 'bones |', [round(x, 1) for x in o.dimensions], [m.name for m in o.data.materials], flush=True)
s.frame_start, s.frame_end = 1, 109; s.frame_set(1); s.render.filepath = '//'
for i in bpy.data.images: i.pack(); i.filepath = i.filepath_raw = '//source/maps/' + i.name
for f in bpy.data.fonts: bpy.data.fonts.remove(f)               # the letters are shapes, so no font travels along
bpy.ops.outliner.orphans_purge(do_recursive=True)
if not FAST:
    for o in bpy.data.objects:
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = False
    for name, meshes, clips in (('dam-burst', full, True), ('dam-burst-lod1', low[1], False), ('dam-burst-lod2', low[2], False)):
        for o in bpy.data.objects: o.hide_set(False); o.select_set(o.type == 'ARMATURE' or o in meshes)
        bpy.ops.export_scene.gltf(filepath=ROOT + '/%s.glb' % name, export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_vertex_color='NAME', export_vertex_color_name='Dye')
    for o in bpy.data.objects:
        o.hide_set('_LOD' in o.name)
        if o.animation_data:
            for i, t in enumerate(o.animation_data.nla_tracks): t.mute = i > 0
path = '/tmp/dam-burst.blend'; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=False, copy=True); shutil.move(path, ROOT + '/dam-burst.blend'); print('OUT saved', os.path.getsize(ROOT + '/dam-burst.blend') // 1024, 'KB')
