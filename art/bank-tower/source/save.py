"""Writes bank-tower.blend and .glb with all moves, two lighter versions, moves.json and parts.json. Called by: python build.py save"""
import json
import os
import sys
import bmesh
import bpy
from mathutils import Matrix, Vector as V
import moves
from tiers import PARTS, legal, place, visible
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUPS = {'CL': 'Base tower', 'X_': 'Loose pieces', 'S': 'Savings', 'L': 'Loan shark'}
MIXES = [(s, l) for s in range(7) for l in range(7) if legal(s, l)]
SHOW = '''# Show any tier: set the two numbers and press Run
SAVINGS, LOAN_SHARK = 0, 0
import bpy
import json
from mathutils import Matrix
WHEN = json.loads("""%s""")
PLACE = json.loads("""%s""")
mix = f'{SAVINGS}{LOAN_SHARK}'
for name, mixes in WHEN.items():
    o = bpy.data.objects[name]; o.hide_viewport = o.hide_render = mix not in mixes
head = bpy.data.objects['CL_Head']; p = PLACE[mix]; head.location = [a + b for a, b in zip(%s, p['move'])]; head.scale = [p['size']] * 3
'''


def triangles(o): return sum(len(p.vertices) - 2 for p in o.data.polygons) if o.data else 0


def collections(P):
    for n, o in P.items():
        k = GROUPS.get(n[:2]) or GROUPS[n[0]]; c = bpy.data.collections.get(k) or bpy.data.collections.new(k)
        if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)


def show(P, s, l):
    on = set(visible(s, l))
    for n, o in P.items(): o.hide_viewport = o.hide_render = n not in on


def record(P, data):
    'one action for each move, one slot for each part, on muted NLA tracks, so the file opens in the pose it was built in'
    for clip, c in data['clips'].items():
        act = bpy.data.actions.new(clip); act.use_fake_user = True; n = round(c['seconds'] * data['fps']) + 1; fr = [1 + i * moves.FPS / data['fps'] for i in range(n)]
        for k, e in c['parts'].items():
            o = P[k]; ad = o.animation_data or o.animation_data_create(); slot = act.slots.new('OBJECT', k); ad.action = act; ad.action_slot = slot
            channels = [('location', i, [v[i] for v in e['loc']]) for i in range(3)] + [('rotation_quaternion', i, [v[(3, 0, 1, 2)[i]] for v in e['rot']]) for i in range(4)]
            if 'size' in e: channels += [('scale', i, [v[i] for v in e['size']]) for i in range(3)]
            for path, i, values in channels:
                f = fr
                if len(values) == 1: values, f = values * 2, [fr[0], fr[-1]]
                fc = act.fcurve_ensure_for_datablock(o, path, index=i); fc.keyframe_points.add(len(values)); fc.keyframe_points.foreach_set('co', [x for p in zip(f, values) for x in p]); fc.update()
            ad.action = None; t = ad.nla_tracks.new(); t.name = clip; strip = t.strips.new(clip, 1, act); strip.action_slot = slot; t.mute = True


def lighter(P, ratio, crumbs, loose):
    'the same parts with fewer triangles. Buttons and other crumbs go first'
    for me in {o.data for o in P.values() if o.data}:
        users = [o for o in P.values() if o.data is me]; k = loose if any(o.name.startswith('X_') for o in users) else ratio; small = crumbs * (.4 if k == loose else 1)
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
            lo, hi = (V([f(q.co[i] for q in isl) for i in range(3)]) for f in (min, max))
            if (hi - lo).length < small: gone += isl
        if len(gone) < len(bm.verts) * .6: bmesh.ops.delete(bm, geom=gone, context='VERTS')
        bmesh.ops.triangulate(bm, faces=bm.faces); t1 = len(bm.faces); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, max(k * t0, 40) / t1); m.use_collapse_triangulate = True; bpy.context.view_layer.update()
        new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); name = me.name
        for q in users: q.data = new
        bpy.data.meshes.remove(me); new.name = name


def glb(path, anim):
    for o in bpy.data.objects: o.hide_viewport = o.hide_render = False
    kw = dict(export_animations=anim)
    if anim: kw.update(export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=False, export_image_format='AUTO', use_visible=False, **kw)


def save(g):
    P, WM = g['P'], g['WM']; R = {n: (o.location.copy(), o.rotation_quaternion.copy(), o.scale.copy()) for n, o in P.items()}
    def rest():
        for n, o in P.items(): o.location, o.rotation_quaternion, o.scale = R[n]
    for n, _, text in PARTS: P[n]['about'] = text
    collections(P); data = moves.table(g); json.dump(data, open(D + '/moves.json', 'w'), separators=(',', ':')); record(P, data); rest()
    J = dict(about='When each part is visible: pairs of Savings tier and Loan shark tier. An empty list means the game shows it for a moment (see moves.json), or that it is a loose piece. "place" says how far CL_Head moves from its place in the file, in meters, and its size',
             when={n: [f'{s}{l}' for s, l in MIXES if n in visible(s, l)] for n, _, _ in PARTS}, place={f'{s}{l}': dict(move=place(s, l)[0], size=place(s, l)[1]) for s, l in MIXES},
             pivots={n: dict(parent=o.parent.name if o.parent else None, at=[round(v, 3) for v in WM[n].translation]) for n, o in P.items()})
    count = {'full': {n: triangles(o) for n, o in P.items()}}
    bpy.data.texts.new('show_tier.py').write(SHOW % (json.dumps(J['when']), json.dumps(J['place']), [round(v, 4) for v in R['CL_Head'][0]]))
    for i in bpy.data.images:
        if i.packed_file: i.filepath = '//source/' + i.name.split('.')[0] + '.png'          # no folders of this computer in the file
    glb(D + '/bank-tower.glb', True); rest(); show(P, 0, 0); bpy.ops.wm.save_as_mainfile(filepath=D + '/bank-tower.blend', compress=True)
    for o in P.values(): o.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest()
    for i in bpy.data.images:                   # the lighter files share the pictures next to the scripts
        if i.packed_file: i.filepath = '//source/' + i.name.split('.')[0] + '.png'; i.unpack(method='REMOVE')
    for k, (ratio, crumbs, loose) in enumerate(((.45, .20, .33), (.36, .50, .33)), 1):
        lighter(P, ratio, crumbs, loose); count[f'lod{k}'] = {n: triangles(o) for n, o in P.items()}
        glb(D + f'/bank-tower-lod{k}.glb', False); show(P, 0, 0); bpy.ops.wm.save_as_mainfile(filepath=D + f'/bank-tower-lod{k}.blend', compress=True)
    J['triangles'] = count; json.dump(J, open(D + '/parts.json', 'w'), indent=1)
    for k in count:
        t = {m: sum(count[k][n] for n in visible(*m)) for m in MIXES}; m = max(t, key=t.get); print('TRI', k, 'base', t[0, 0], 'heaviest', m, t[m], 'shark', sum(v for n, v in count[k].items() if n.startswith('X_Shark')))
