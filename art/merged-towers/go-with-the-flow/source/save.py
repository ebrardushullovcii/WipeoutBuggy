"""Writes go-with-the-flow.blend, parts.json and moves.json: python save.py. The GLB files come from export.py."""
import json

from build import *

HOME = os.path.dirname(HERE)
LIGHTER = {'LOD1': (.42, 45), 'LOD2': (.13, 110)}             # share of the triangles, and the metres from which it is good enough
M = model(); P = M['P']; rest = {n: o.matrix_basis.decompose() for n, o in P.items()}; scene = bpy.context.scene
seen = [n for n in P if not solid(n)]; shapes = [n for n in P if solid(n)]
for n in shapes: P[n].data.materials.clear()


def lighter(ratio, tag):
    """the same parts with fewer triangles. Parts that share a mesh go on sharing it"""
    new, mesh = {}, {}
    for n in seen:
        c = P[n].copy(); scene.collection.objects.link(c); c.name = n + '_' + tag; new[n] = c; me = c.data; t = tris(c)
        if t <= 60: continue
        if me not in mesh:
            m = c.modifiers.new('d', 'DECIMATE'); m.ratio = max(ratio, min(1, (200 if ratio < .3 else 60) / t)); m.use_collapse_triangulate = True
            mesh[me] = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); mesh[me].name = me.name + '_' + tag; c.modifiers.clear()
        c.data = mesh[me]
    for n, c in new.items(): c.parent = new[P[n].parent.name] if P[n].parent else None; c.matrix_parent_inverse = P[n].matrix_parent_inverse
    return new


def record(moves):
    """one action per clip with one slot per part, on muted NLA tracks, so the file opens in the pose it was built in"""
    scene.render.fps = 30
    for clip, c in moves['clips'].items():
        act = bpy.data.actions.new(clip); act.use_fake_user = True; step = 30 / c['fps']
        for n, e in c['parts'].items():
            o = P[n]; ad = o.animation_data or o.animation_data_create(); slot = act.slots.new('OBJECT', n); ad.action = act; ad.action_slot = slot
            rows = [('location', i, [v[i] for v in e['loc']]) for i in range(3)] + [('rotation_quaternion', i, [v[(3, 0, 1, 2)[i]] for v in e['rot']]) for i in range(4)] + [('scale', i, [v[i] for v in e.get('size', [[1, 1, 1]])]) for i in range(3)]
            for path_, i, v in rows:
                f = act.fcurve_ensure_for_datablock(o, path_, index=i); x = [1, 1 + c['seconds'] * 30] if len(v) == 1 else [1 + k * step for k in range(len(v))]; v = v * 2 if len(v) == 1 else v
                f.keyframe_points.add(len(v)); f.keyframe_points.foreach_set('co', [q for p in zip(x, v) for q in p])
                for k in f.keyframe_points: k.interpolation = 'LINEAR'
                f.update()
            ad.action = None; track = ad.nla_tracks.new(); track.name = clip; strip = track.strips.new(clip, 1, act); strip.action_slot = slot; track.mute = True


def collection(name, objects, hide=False):
    c = bpy.data.collections.new(name); scene.collection.children.link(c)
    for o in objects:
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)
    c.hide_viewport = c.hide_render = hide


LOD = {tag: lighter(r, tag) for tag, (r, _) in LIGHTER.items()}
moves = clips.export(); json.dump(moves, open(HOME + '/moves.json', 'w'), separators=(',', ':')); record(moves)
for n, (l, q, s) in rest.items(): P[n].location, P[n].rotation_quaternion, P[n].scale = l, q, s
bpy.context.view_layer.update(); num = lambda v, k=4: [round(x, k) + 0. for x in v]
count = lambda S, a=lambda n: True: sum(tris(o) for n, o in S.items() if a(n) and not solid(n))
tower = [n for n in seen if n not in ROAD]; small = {n for n in tower if P[n].scale.x < .01}
info = dict(units='metres, Z up, front -Y, origin on the ground in the middle between the two squares', gurgle_stands_at=list(towers.GURGLE_AT), gurgle_size=towers.BIG, max_stands_at=list(towers.MAX_AT), max_turned_degrees=towers.MAX_TURN, ground='28 x 10 m, the foundation of a linked pair',
    triangles={k: dict(tower=count(S, lambda n: n in tower and n not in small), whirlpool=count(S, lambda n: n.startswith('GF_Pool')), ring=tris(S['GF_Ring']), slices=tris(S['GF_Surfer_Slices'])) for k, S in (('full', P), *LOD.items())}, good_from_metres={'full': 0, **{k: d for k, (_, d) in LIGHTER.items()}},
    whirlpool=dict(radius=10, drift_seconds_per_turn=8, fast_seconds_per_turn=4, clockwise_from_above=True), surfer_slices=dict(bone='head', bone_at=[0, -.09, 1.313]),
    parts={n: dict(parent=P[n].parent.name if P[n].parent else None, position=num(P[n].location), rotation_xyzw=num([P[n].rotation_quaternion[i] for i in (1, 2, 3, 0)], 5), pivot_in_the_tower=num(P[n].matrix_world.translation), triangles=tris(P[n]),
        **({'size': num(P[n].scale)} if (P[n].scale - V((1, 1, 1))).length > .001 else {}), **({'own_root': True} if n in ROAD else {})) for n in seen},
    cord=dict(length=round(P['GF_Cord']['length'], 4), plugged_in=num(M['cord'][0]), end_on='GU_Lid', end_in_the_lid=num(M['cord_end'])),
    collision={n: dict(shape=P[n].get('collision', 'mesh'), triangles=tris(P[n])) for n in shapes})
json.dump(info, open(HOME + '/parts.json', 'w'), indent=1)

collection('Gurgle', [P[n] for n in seen if n.startswith('GU_')]); collection('Max', [P[n] for n in seen if n.startswith('MV_')]); collection('Spa', [P[n] for n in tower if n.startswith('GF_')]); collection('Road', [P[n] for n in ROAD], True)
collection('Collision', [P[n] for n in shapes], True)
for k, S in LOD.items(): collection('Lighter ' + k, S.values(), True)
for S in (P, *LOD.values()):
    for n, o in S.items():
        for k in ('pivot', 'rest', 'shown', 'length', 'collision'):
            if k in o: del o[k]
for o in P.values():
    if o.data: o.data.name = o.name
text = bpy.data.texts.new('play_clip.py'); text.write('''# Watch a clip: set the name, press Run (Alt+P), then Space. NAME = '' goes back to standing still
NAME = 'Flow'          # %s
import bpy
for o in bpy.data.objects:
    for t in o.animation_data.nla_tracks if o.animation_data else ():
        t.mute = t.name != NAME
        if not t.mute: bpy.context.scene.frame_end = round(t.strips[0].frame_end)
bpy.data.collections['Road'].hide_viewport = not NAME.startswith('Pool')
bpy.context.scene.frame_start = 1; bpy.context.scene.frame_set(1)
''' % ', '.join([*clips.CLIPS, *clips.POOL]))
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type == 'VIEW_3D': v = a.spaces.active; v.shading.type = 'MATERIAL'; v.overlay.show_relationship_lines = False; v.region_3d.view_distance = 60; v.region_3d.view_location = (0, 0, 13); v.region_3d.view_rotation = V((9, -30, 6)).to_track_quat('Z', 'Y')
for i in bpy.data.images:                                     # no folder names of this computer in a public file
    if i.name.startswith('Gurgle_'):                          # his two pictures are already in the repo, so this file only points at them
        i.filepath = '//../../whirlpool-tower/source/' + i.name; i.unpack(method='REMOVE')
    elif i.packed_file:
        i.filepath = i.filepath_raw = '//' + i.name
        for q in i.packed_files: q.filepath = '//' + i.name
for _ in range(3): bpy.data.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=HOME + '/go-with-the-flow.blend', compress=True)
print('OUT', info['triangles'], len(P), 'parts', {i.name: (tuple(i.size), i.packed_file.size if i.packed_file else 0) for i in bpy.data.images}, round(os.path.getsize(HOME + '/go-with-the-flow.blend') / 1e6, 1), 'MB')
