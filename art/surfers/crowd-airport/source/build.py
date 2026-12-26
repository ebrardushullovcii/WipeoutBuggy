"""Builds ../surfer-airport.blend: the six coast surfers in what they bought, found or stole at the airport. Same body, skeleton, clips, four distances and one shared material.
The body comes from ../../crowd/source/build.py, everything new from gear.py. blender -b -P build.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout
t = open(os.path.join(layout.CROWD, 'build.py'), encoding='utf8').read(); t = t[:t.index("ALL = {}\nfor look")]; q = "os.path.join(HERE, 'maps', n)"; assert q in t; t = t.replace(q, "os.path.join(layout.HERE, 'maps', n)").replace('surfer-crowd-', 'surfer-airport-').replace("'surfer-crowd'", "'surfer-airport'")
__file__ = os.path.join(layout.CROWD, 'build.py'); exec(compile(t, 'crowd build', 'exec')); import gear; ROOT = os.path.dirname(layout.HERE); ALL = {}
def report(look, L, s): n = {}; [n.__setitem__(k if not k.startswith('body') else 'body', n.get(k if not k.startswith('body') else 'body', 0) + len(f) - 2) for f, k in zip(s.f, s.parts)]; ALL[look] = L; print('LOOK', look, [sum(len(f.vertices) - 2 for f in o.data.polygons) for o in L], n, flush=True)
for look in atlas.NEW:
    s = Shape(); keep(s, look); s.part = 'hair'; gear.HAIR[look](s, 0); s.part = 'gear'; gear.GEAR[look](s, 0); s.part = 'brow'; people.brows(s, *people.BROW[look]); look in ('coco', 'luna', 'june') and people.lashes(s); s.part = 'wear'; people.swimwear(s, look); gear.board(s, look, 0)
    L = [mesh('surfer-%s_LOD0' % look, s, look)]; L.append(lighter(L[0], s.key, 'surfer-%s_LOD1' % look, 4000)); L[0]['part'] = json.dumps([[k, s.parts.count(k)] for k in dict.fromkeys(s.parts)])
    for d in (2, 3): f = Shape(); low(f, look, d == 2); f.part = 'hair'; gear.HAIR[look](f, d); gear.GEAR[look](f, d); gear.board(f, look, d); L.append(mesh('surfer-%s_LOD%d' % (look, d), f, look))
    report(look, L, s)
# the original surfer: his own meshes without the surfboard, his own picture in its corner, new gear from the free space
R = json.load(open(os.path.join(SURF, 'source', 'maps', 'surfer-uv.json'))); L = []
for d, o in enumerate(KIP):
    m = o.data; names = [g.name for g in o.vertex_groups]; W = [{names[g.group]: g.weight for g in v.groups if g.weight > 0} for v in m.vertices]; s = Shape(); s.part = 'body'; ids = {}; at = []; U = m.uv_layers.active.data
    for q in m.polygons:
        if all(W[v].get('board', 0) > .5 for v in q.vertices): continue
        for v in q.vertices:
            if v not in ids: ids[v] = s.vert(m.vertices[v].co, W[v])
        x, y, w, h = R[m.materials[q.material_index].name]; at.append([((x + U[l].uv[0] * w) * .5, .5 + (y + U[l].uv[1] * h) * .5) for l in q.loop_indices]); s.face([ids[v] for v in q.vertices], 'white', [(0, 0)] * len(q.vertices))
    hair = {'Roots', 'Sunlit locks', 'Sun gloss'}; n = len(s.f); s.parts = ['hair' if m.materials[q.material_index].name in hair else 'body' for q in m.polygons if not all(W[v].get('board', 0) > .5 for v in q.vertices)]
    s.part = 'gear'; gear.GEAR['kip'](s, d); gear.board(s, 'kip', d); k = mesh('surfer-kip_LOD%d' % d, s, 'kip'); u = k.data.uv_layers.active.data; i = 0
    for c in at:
        for e in c: u[i].uv = e; i += 1
    d or k.__setitem__('part', json.dumps([[a, len(list(b))] for a, b in __import__('itertools').groupby(s.parts)])); L.append(k); d or globals().__setitem__('S0', s)
report('kip', L, S0); [bpy.data.objects.remove(o) for o in KIP]; arm.name = arm.data.name = 'surfer-airport'
for k in atlas.LOOKS:
    c = bpy.data.collections.new(k); S.collection.children.link(c)
    for i, o in enumerate(ALL[k]):
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o); o.hide_render = i > 0; o.hide_set(i > 0)
bpy.data.orphans_purge(do_recursive=True); S.frame_set(1); bpy.context.preferences.filepaths.save_version = 0
for i in bpy.data.images: i.filepath_raw = '//source/maps/' + i.name; [q.__setattr__('filepath', i.filepath_raw) for q in i.packed_files]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'surfer-airport.blend'), compress=True); print('DONE', round(time.time() - T0, 1), 's')
