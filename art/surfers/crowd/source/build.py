"""Builds surfer-crowd.blend from ../animated/surfer.blend: six looks, four distances each, one skeleton, one material, the same 11 clips.
blender -b -P build.py"""
import bpy, bmesh, os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SURF = os.path.dirname(ROOT); sys.path[:0] = [HERE, os.path.join(SURF, 'animated', 'tools')]
from shapes import *
import atlas, people; from distance import shells
T0 = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.join(SURF, 'animated', 'surfer.blend')); S = bpy.context.scene; arm = bpy.data.objects['surfer']; KIP = [bpy.data.objects['surfer_LOD%d' % i] for i in range(4)]
# approved mesh, split into its separate pieces
me = KIP[0].data; par = list(range(len(me.vertices)))
def root(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for e in me.edges: par[root(e.vertices[0])] = root(e.vertices[1])
C = {}
for q in me.polygons: C.setdefault(root(q.vertices[0]), []).append(q)
C = list(C.values()); assert len(C) == 117, len(C); gname = [g.name for g in KIP[0].vertex_groups]; UV = me.uv_layers.active.data
MAT = {'Salt tan': 'skin', 'Sunburn': 'blush', 'Brow': 'brow', 'Freckles': 'face', 'Lashes': 'lash', 'Porcelain': 'white', 'Lagoon iris': 'eye', 'Aloha': 'bottom', 'Neoprene': 'sole', 'Aqua': 'trim', 'Tangerine': 'strap', 'Pollen': 'flower', 'Brass': 'metal', 'Canvas': 'trim2'}
BODY = [0, 1] + [19, 23, 24, 25, 26, 27, 28, 29, 30, 31] + [33, 36, 37, 38, 39, 40, 41] + [42, 46, 47, 48, 49, 50, 51, 52, 53, 54] + [56, 59, 60, 61, 62, 63, 64] + [65, 66, 67, 69, 70, 71, 73, 74, 75, 76, 77, 79, 80, 81]
PLUS = {'coco': [13, 32, 55, 57, 58], 'finn': [13, 20, 43, 34, 35, 68], 'luna': [13, 57], 'bo': [13, 20, 43, 57, 58, 21, 22, 44, 45], 'june': [13, 32, 55, 34, 35]}
def key_of(i, mat, look):
    if i == 1: return 'torso'
    if i in (33, 56): return 'arm'
    if i in (57, 34): return 'trim'
    return MAT[mat]


def keep(s, look):
    for i in BODY + PLUS[look]:
        ids = {}; s.part = 'body%d' % i
        for q in C[i]:
            k = key_of(i, me.materials[q.material_index].name, look); idx = []
            for v in q.vertices:
                if v not in ids: ids[v] = s.vert(me.vertices[v].co, {gname[g.group]: g.weight for g in me.vertices[v].groups if g.weight > 0})
                idx.append(ids[v])
            c = [tuple(UV[l].uv) for l in q.loop_indices]; s.face(idx, k, [(a, 1 - b) for a, b in c] if k == 'arm' else c)
def low(s, look, mid):
    """Body from the approved far versions, without his hair and board."""
    P_, W_, F_, M_, U_ = shells(False, {b.name: b.head_local[:] for b in arm.data.bones}, mid); n = 0; ids = {}; s.part = 'body'
    for f, m in zip(F_, M_):
        c = [(float(a), float(b)) for a, b in U_[n:n + len(f)]]; n += len(f); b = {W_[v] if isinstance(W_[v], str) else '+' for v in f}
        if b == {'board'} or (b == {'head'} and m in ('Aqua', 'Sunlit locks')): continue
        k = MAT[m]
        if k == 'skin' and b <= {'pelvis', 'spine', 'chest', 'neck'}: k = 'torso'
        if k == 'skin' and any(q.startswith(('upperarm', '+')) for q in b) and all(P_[v][2] > .8 for v in f) and b != {'+'} or (k == 'skin' and mid and any(q.startswith('upperarm') for q in b)): k = 'arm'; c = [(a, .55 if e < .5 else 1.0) for a, e in c]
        if k == 'strap': k = {'finn': 'trim2', 'bo': 'flower'}.get(look, 'bottom')
        for v in f:
            if v not in ids: ids[v] = s.vert(P_[v], W_[v])
        s.face([ids[v] for v in f], k, c)


def mesh(name, s, look):
    m = bpy.data.meshes.new(name); m.from_pydata(s.v, [], s.f); m.update(); m.materials.append(MATERIAL); m.polygons.foreach_set('use_smooth', [True] * len(s.f)); m.uv_layers.new(name='UV').data.foreach_set('uv', [x for k, f in zip(s.key, s.uv) for c in f for x in atlas.uv(look, k, min(1, max(0, c[0])), min(1, max(0, c[1])))])
    o = bpy.data.objects.new(name, m); S.collection.objects.link(o); o.parent = arm; G = {}
    for i, w in enumerate(s.w):
        t = sum(w.values())
        for b, a in w.items():
            if a > 0: G.setdefault(b, o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i], a / t, 'REPLACE')
    assert not set(G) - {b.name for b in arm.data.bones}; assert not m.validate(verbose=True), name; o.modifiers.new('Rig', 'ARMATURE').object = arm; m.set_sharp_from_angle(angle=radians(80)); return o


def lighter(o, keys, name, want):
    """4,000 triangles: drop small ornaments, then collapse edges."""
    q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = name; S.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); bm.faces.ensure_lookup_table(); seen = set(); drop = []
    for v in bm.verts:
        if v in seen: continue
        part = [v]; seen.add(v)
        for a in part:
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); part.append(b)
        if keys[next(iter(v.link_faces)).index] in ('eye', 'white', 'brow', 'face', 'deck'): continue
        if max(max(c) - min(c) for c in zip(*(x.co for x in part))) < .052: drop += part
    bmesh.ops.delete(bm, geom=drop, context='VERTS'); bm.to_mesh(q.data); bm.free(); bpy.context.view_layer.objects.active = q; bpy.ops.object.select_all(action='DESELECT'); q.select_set(True)
    for _ in range(3):
        n = sum(len(f.vertices) - 2 for f in q.data.polygons)
        if n <= want * 1.01: break
        d = q.modifiers.new('D', 'DECIMATE'); bpy.ops.object.modifier_move_to_index(modifier='D', index=0); d.ratio = want / n; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='D')
    q.data.validate(); bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False); return q


# one material for everybody
MATERIAL = bpy.data.materials.new('surfer-crowd'); MATERIAL.use_nodes = True; MATERIAL.use_backface_culling = True; nt = MATERIAL.node_tree; bs = nt.nodes['Principled BSDF']
def pic(n, xy, data=False):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(HERE, 'maps', n)); t.image.pack(); t.location = xy
    if data: t.image.colorspace_settings.name = 'Non-Color'
    return t
c, o_ = pic('surfer-crowd-color.png', (-700, 300)), pic('surfer-crowd-orm.png', (-900, -50), True); sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-450, -50); nt.links.new(c.outputs[0], bs.inputs['Base Color']); nt.links.new(o_.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], bs.inputs['Roughness']); nt.links.new(sp.outputs[2], bs.inputs['Metallic'])
ALL = {}
for look in atlas.NEW:
    s = Shape(); keep(s, look); s.part = 'hair'; people.HAIR[look](s, 0); s.part = 'brow'; people.brows(s, *people.BROW[look]); look in ('coco', 'luna', 'june') and people.lashes(s); s.part = 'wear'; people.swimwear(s, look); people.board(s, look, 0); n = {}
    for f, q in zip(s.f, s.parts): k = q if not q.startswith('body') else 'body'; n[k] = n.get(k, 0) + len(f) - 2
    L = [mesh('surfer-%s_LOD0' % look, s, look)]; L.append(lighter(L[0], s.key, 'surfer-%s_LOD1' % look, 4000)); L[0]['part'] = json.dumps([[k, s.parts.count(k)] for k in dict.fromkeys(s.parts)])
    for d in (2, 3): s = Shape(); low(s, look, d == 2); s.part = 'hair'; people.HAIR[look](s, d); people.board(s, look, d); L.append(mesh('surfer-%s_LOD%d' % (look, d), s, look))
    ALL[look] = L; print('LOOK', look, [sum(len(f.vertices) - 2 for f in q.data.polygons) for q in L], n, flush=True)
# the approved surfer: same meshes, his picture now sits in a corner of the shared one
R = json.load(open(os.path.join(SURF, 'source', 'maps', 'surfer-uv.json')))
for i, o in enumerate(KIP):
    m = o.data; a = np.empty(len(m.loops) * 2); m.uv_layers.active.data.foreach_get('uv', a); a = a.reshape(-1, 2)
    for q in m.polygons: x, y, w, h = R[m.materials[q.material_index].name]; r = slice(q.loop_start, q.loop_start + q.loop_total); a[r] = (np.array([x, y]) + a[r] * [w, h]) * .5 + [0, .5]
    m.uv_layers.active.data.foreach_set('uv', a.ravel()); m.uv_layers.active.name = 'UV'; m.polygons.foreach_set('material_index', [0] * len(m.polygons)); m.materials.clear(); m.materials.append(MATERIAL); o.name = m.name = 'surfer-kip_LOD%d' % i
ALL['kip'] = KIP; arm.name = arm.data.name = 'surfer-crowd'
for k, L in ALL.items():
    c = bpy.data.collections.new(k); S.collection.children.link(c)
    for i, o in enumerate(L):
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o); o.hide_render = i > 0; o.hide_set(i > 0)
bpy.data.orphans_purge(do_recursive=True); S.frame_set(1); bpy.context.preferences.filepaths.save_version = 0
for area in (a for w in bpy.context.window_manager.windows for a in w.screen.areas if a.type == 'VIEW_3D'): area.spaces.active.shading.type = 'MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'surfer-crowd.blend'), compress=True); print('DONE', round(time.time() - T0, 1), 's')
