"""Builds plughole-whirlpool.blend: the water and the toys, each in full and in two lighter versions, with their clips. Also three .glb files, which are not in Git.
python package.py"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
for part in ('whirl', 'toys'): exec(compile(open(HERE + '/%s.py' % part, encoding='utf8').read(), part + '.py', 'exec'))


def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


def thinner(o, n, share):
    """The toys, thinned. Points keep one bone each, so nothing tears."""
    q = o.copy(); q.data = o.data.copy(); q.name = 'PlugholeToys_LOD%d' % n; o.users_collection[0].objects.link(q); q.modifiers.clear(); bpy.context.view_layer.objects.active = q; m = q.modifiers.new('thin', 'DECIMATE'); m.ratio = share; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='thin')
    for v in q.data.vertices:
        g = max(v.groups, key=lambda a: a.weight).group
        for a in [a.group for a in v.groups if a.group != g]: q.vertex_groups[a].remove([v.index])
        q.vertex_groups[g].add([v.index], 1., 'REPLACE')
    q.data.validate(); m = q.modifiers.new('Rig', 'ARMATURE'); m.object = q.parent; return q


bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.render.fps = FPS; s.name = 'Plughole whirlpool'; full = []; low = {1: [], 2: []}
c = bpy.data.collections.new('01 The whirlpool'); s.collection.children.link(c); arm, o = whirl(c); full.append(o)
for LEVEL in (1, 2): low[LEVEL].append(whirl(c, arm))
LEVEL = 0; c = bpy.data.collections.new('02 What it swallows'); s.collection.children.link(c); arm, o = toys(c); full.append(o)
for n, share in ((1, .45), (2, .16)): low[n].append(thinner(o, n, share))
for k, o in enumerate(full): print('OUT', o.name, '|', tris(o), *[tris(low[n][k]) for n in (1, 2)], '|', len(o.parent.data.bones), 'bones |', [round(x, 1) for x in o.dimensions], [m.name for m in o.data.materials])
s.frame_start, s.frame_end = 1, TOYS; s.frame_set(1); s.render.filepath = '//'
for f in bpy.data.fonts: bpy.data.fonts.remove(f)               # the letters are shapes, so no font travels along
bpy.ops.outliner.orphans_purge(do_recursive=True); rigs = [o.parent for o in full]
for r in rigs:
    for t in r.animation_data.nla_tracks: t.mute = False
for name, meshes, clips in (('plughole-whirlpool', full, True), ('plughole-whirlpool-lod1', low[1], False), ('plughole-whirlpool-lod2', low[2], False)):
    for o in bpy.data.objects: o.select_set(o.type == 'ARMATURE' or o in meshes)
    bpy.ops.export_scene.gltf(filepath=ROOT + '/%s.glb' % name, export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_vertex_color='NAME', export_vertex_color_name='Dye')
for r in rigs:
    for i, t in enumerate(r.animation_data.nla_tracks): t.mute = i > 0
for n in low:
    for o in low[n]: o.hide_render = True; o.hide_set(True)
path = '/tmp/plughole-whirlpool.blend'; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=False, copy=True); shutil.move(path, ROOT + '/plughole-whirlpool.blend'); print('OUT saved', os.path.getsize(ROOT + '/plughole-whirlpool.blend') // 1024, 'KB')
