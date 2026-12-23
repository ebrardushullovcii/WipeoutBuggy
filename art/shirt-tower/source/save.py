"""Writes shirt-tower.blend and .glb with all moves, the two lighter versions, moves.json and parts.json. Called by build.py save"""
import bpy, bmesh, os, json, sys
from mathutils import Vector as V
import moves
from tiers import PARTS, visible, legal
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUP = lambda n: 'Base tower' if n.startswith('TT_') else 'Team spirit' if n[0] == 'T' else 'Star signing' if n[0] == 'S' else 'Extras'


def collections(P):
    for n, o in P.items():
        c = bpy.data.collections.get(GROUP(n)) or bpy.data.collections.new(GROUP(n))
        if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)


def show(P, t, s):
    on = set(visible(t, s))
    for n, o in P.items(): o.hide_viewport = o.hide_render = n not in on


def record(P, data):
    'one action per move, one slot per part, on muted NLA tracks, so the file opens in the pose it was built in'
    for clip, c in data['clips'].items():
        act = bpy.data.actions.new(clip); act.use_fake_user = True; n = round(c['seconds'] * c['fps']) + 1; fr = [1 + i * moves.FPS / c['fps'] for i in range(n)]
        for k, e in c['parts'].items():
            o = P[k]; ad = o.animation_data or o.animation_data_create(); slot = act.slots.new('OBJECT', k); ad.action = act; ad.action_slot = slot
            ch = [('location', i, [v[i] for v in e['loc']]) for i in range(3)] + [('rotation_quaternion', i, [v[(3, 0, 1, 2)[i]] for v in e['rot']]) for i in range(4)]
            if 'scale' in e: ch += [('scale', i, [v[i] for v in e['scale']]) for i in range(3)]
            for path, i, vals in ch:
                f = fr
                if len(vals) == 1: vals = vals * 2; f = [fr[0], fr[-1]]
                fc = act.fcurve_ensure_for_datablock(o, path, index=i); fc.keyframe_points.add(len(vals)); fc.keyframe_points.foreach_set('co', [x for p in zip(f, vals) for x in p]); fc.keyframe_points.foreach_set('interpolation', [1] * len(vals)); fc.update()
            ad.action = None; t = ad.nla_tracks.new(); t.name = clip; s = t.strips.new(clip, 1, act); s.action_slot = slot; t.mute = True


def rest(P, R):
    for n, o in P.items(): o.location, o.rotation_quaternion, o.scale = R[n]


def lighter(P, ratio, crumbs):
    'the same parts with fewer triangles. Bolts and other crumbs go first'
    for me in {o.data for o in P.values()}:
        t0 = sum(len(p.vertices) - 2 for p in me.polygons)
        if t0 < 60: continue
        bm = bmesh.new(); bm.from_mesh(me); seen = set(); gone = []
        for v in bm.verts:
            if v in seen: continue
            isl = [v]; seen.add(v)
            for w in isl:
                for e in w.link_edges:
                    u = e.other_vert(w)
                    if u not in seen: seen.add(u); isl.append(u)
            lo = [min(q.co[i] for q in isl) for i in range(3)]; hi = [max(q.co[i] for q in isl) for i in range(3)]
            if (V(hi) - V(lo)).length < crumbs: gone += isl
        if len(gone) < len(bm.verts) * .6: bmesh.ops.delete(bm, geom=gone, context='VERTS')
        bmesh.ops.triangulate(bm, faces=bm.faces); t1 = len(bm.faces); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, max((ratio if not me.name.startswith('T6_Stands') else .85) * t0, 40) / t1); m.use_collapse_triangulate = True; bpy.context.view_layer.update()
        new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); name = me.name
        for q in P.values():
            if q.data is me: q.data = new
        bpy.data.meshes.remove(me); new.name = name


def glb(path, anim):
    for o in bpy.data.objects: o.hide_viewport = False; o.hide_render = False
    kw = dict(export_animations=anim)
    if anim: kw.update(export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=False, export_image_format='AUTO', use_visible=False, **kw)


def tri(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


def save(g):
    P = g['P']; R = {n: (o.location.copy(), o.rotation_quaternion.copy(), o.scale.copy()) for n, o in P.items()}
    for n, _, t in PARTS: P[n]['about'] = t
    collections(P); data = moves.write(g, D + '/moves.json'); record(P, data); rest(P, R)
    mixes = [(t, s) for t in range(7) for s in range(7) if legal(t, s)]
    J = dict(about='When each part is visible: pairs of Team spirit tier and Star signing tier. An empty list means the game shows it for a moment, see moves.json', when={n: [f'{t}{s}' for t, s in mixes if n in visible(t, s)] for n, _, _ in PARTS})
    T = {'full': {n: tri(P[n]) for n in P}}
    tx = bpy.data.texts.new('show_tier.py'); tx.write("# Show any tier: set the two numbers and press Run\nTEAM_SPIRIT, STAR_SIGNING = 0, 0\nimport bpy, json\nWHEN = json.loads('''" + json.dumps(J['when']) + "''')\nfor n, w in WHEN.items():\n    o = bpy.data.objects[n]; o.hide_viewport = o.hide_render = f'{TEAM_SPIRIT}{STAR_SIGNING}' not in w\n")
    glb(D + '/shirt-tower.glb', True); rest(P, R); show(P, 0, 0); bpy.ops.wm.save_as_mainfile(filepath=D + '/shirt-tower.blend', compress=True); print('SAVED full', flush=True)
    for o in P.values(): o.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest(P, R)
    for i in bpy.data.images:                      # the lighter files share the pictures next to the scripts
        if i.packed_file: n = i.name.split('.')[0]; i.filepath = '//source/' + n + '.png'; i.unpack(method='REMOVE')
    for k, (ratio, crumbs) in enumerate(((.45, .22), (.42, .5)), 1):
        lighter(P, ratio, crumbs); T[f'lod{k}'] = {n: tri(P[n]) for n in P}; show(P, 0, 0); bpy.ops.wm.save_as_mainfile(filepath=D + f'/shirt-tower-lod{k}.blend', compress=True); glb(D + f'/shirt-tower-lod{k}.glb', False); show(P, 0, 0); print('SAVED lod', k, flush=True)
    J['triangles'] = T; json.dump(J, open(D + '/parts.json', 'w'), indent=1)
    for k in T:
        t = {m: sum(T[k][n] for n in visible(*m)) for m in mixes}; m = max(t, key=t.get); print('TRI', k, 'base', t[0, 0], 'heaviest', m, t[m])
