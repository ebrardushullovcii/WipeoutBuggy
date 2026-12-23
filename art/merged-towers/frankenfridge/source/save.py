"""Writes frankenfridge.blend, parts.json and moves.json: python save.py. The GLB files come from export.py. Run snowman.py and surfers.py for the other two files."""
import json

from kit import *
import clips
import tower as T

HOME = os.path.dirname(HERE); solid = T.solid; LIGHTER = {'LOD1': (.42, 45), 'LOD2': (.13, 110)}             # share of the triangles, and the metres from which it is good enough
WHY = {'FF_FX_Strike': 'Attack, three flashes', 'FF_FX_Shock': 'Attack, while he shakes', 'FF_FX_Fog': 'Attack, while the door is open', **{'FF_Snowman_%d' % i: 'Attack, from door_open until this one lands' for i in (1, 2, 3)}}

T.model(); scene = bpy.context.scene; bpy.context.view_layer.update()
for n, m in clips.pose('Idle', 0).items(): P[n].matrix_basis = m
for n in clips.FLASHES: P[n].matrix_basis = clips.pose('Attack', dict(FF_FX_Strike=.6, FF_FX_Shock=.6, FF_FX_Fog=2.2).get(n, 1.3))[n]
bpy.context.view_layer.update(); rest = {n: o.matrix_basis.decompose() for n, o in P.items()}; seen = [n for n in P if not solid(n)]; shapes = [n for n in P if solid(n)]
for n in shapes: P[n].data.materials.clear()


def lighter(ratio, tag):
    """the same parts with fewer triangles"""
    new = {}
    for n in seen:
        c = P[n].copy(); scene.collection.objects.link(c); c.name = n + '_' + tag; new[n] = c; t = tris(c)
        if t <= 60: continue
        m = c.modifiers.new('d', 'DECIMATE'); m.ratio = max(ratio, min(1, (200 if ratio < .3 else 60) / t)); m.use_collapse_triangulate = True; me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = c.name; c.modifiers.clear(); c.data = me
    for n, c in new.items(): c.parent = new[P[n].parent.name] if P[n].parent else None
    return new


def record(moves):
    """one action per clip with one slot per part, on muted NLA tracks, so the file opens standing still"""
    scene.render.fps = 30
    for clip, c in moves['clips'].items():
        act = bpy.data.actions.new(clip); act.use_fake_user = True; step = 30 / c['fps']
        for n, e in c['parts'].items():
            o = P[n]; ad = o.animation_data or o.animation_data_create(); slot = act.slots.new('OBJECT', n); ad.action = act; ad.action_slot = slot
            rows = [('location', i, [v[i] for v in e['loc']]) for i in range(3)] + [('rotation_quaternion', i, [v[(3, 0, 1, 2)[i]] for v in e['rot']]) for i in range(4)] + [('scale', i, [v[i] for v in e.get('size', [[1, 1, 1]])]) for i in range(3)]
            for path_, i, v in rows:
                f = act.fcurve_ensure_for_datablock(o, path_, index=i); x = [1, 1 + c['seconds'] * 30] if len(v) == 1 else [1 + k * step for k in range(len(v))]; v = v * 2 if len(v) == 1 else v; f.keyframe_points.add(len(v)); f.keyframe_points.foreach_set('co', [q for p in zip(x, v) for q in p])
                for k in f.keyframe_points: k.interpolation = 'LINEAR'
                f.update()
            ad.action = None; track = ad.nla_tracks.new(); track.name = clip; strip = track.strips.new(clip, 1, act); strip.action_slot = slot; track.mute = True


def collection(name, objects, hide=False):
    c = bpy.data.collections.new(name); scene.collection.children.link(c)
    for o in objects:
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)
    c.hide_viewport = c.hide_render = hide


LOD = {tag: lighter(r, tag) for tag, (r, _) in LIGHTER.items()}; moves = clips.export(); json.dump(moves, open(HOME + '/moves.json', 'w'), separators=(',', ':')); record(moves)
for n, (l, q, s) in rest.items(): P[n].location, P[n].rotation_quaternion, P[n].scale = l, q, s
bpy.context.view_layer.update(); num = lambda v, k=4: [round(x, k) + 0. for x in v]; count = lambda S, a=lambda n: True: sum(tris(o) for n, o in S.items() if a(n) and not solid(n))
info = dict(units='metres, Z up, front -Y, origin on the ground in the middle between the two squares', feet_stand_at=[[-T.SIDE, 0, 0], [T.SIDE, 0, 0]], ground='28 x 10 m, the foundation of a linked pair',
    legs={s: dict(ankle_in_the_tower=num(T.ANKLE[s]), hip_in_the_body=num(T.HIPS[s]), length=round(T.leg_length(s), 4)) for s in T.ANKLE},
    snowmen_land_at=[num(v) for v in clips.LAND], snowmen_jump_at=clips.OUT, seconds_in_the_air=clips.FALL,
    triangles={k: dict(all_the_time=count(S, lambda n: n not in clips.FLASHES), during_the_attack=count(S)) for k, S in (('full', P), *LOD.items())}, good_from_metres={'full': 0, **{k: d for k, (_, d) in LIGHTER.items()}},
    parts={n: dict(parent=P[n].parent.name if P[n].parent else None, position=num(P[n].location), rotation_xyzw=num([P[n].rotation_quaternion[i] for i in (1, 2, 3, 0)], 5), pivot_in_the_tower=num(P[n].matrix_world.translation), triangles=tris(P[n]), **({'hidden_except': WHY[n]} if n in WHY else {}), **({} if max(abs(x - 1) for x in P[n].scale) < 1e-4 else {'size': num(P[n].scale)})) for n in seen},
    collision={n: dict(shape='convex', triangles=tris(P[n])) for n in shapes})
json.dump(info, open(HOME + '/parts.json', 'w'), indent=1)
collection('Frankenfridge', [P[n] for n in seen if n not in clips.FLASHES]); collection('Only in the attack', [P[n] for n in clips.FLASHES]); collection('Collision', [P[n] for n in shapes], True)
for k, S in LOD.items(): collection('Lighter ' + k, S.values(), True)
for S in (P, *LOD.values()):
    for n, o in S.items(): o.hide_viewport = o.hide_render = n in clips.FLASHES
text = bpy.data.texts.new('play_clip.py'); text.write('''# Watch a clip: set the name, press Run (Alt+P), then Space. NAME = '' goes back to standing still
NAME = 'Attack'          # %s
import bpy
hidden = %r
for o in bpy.data.objects:
    for t in o.animation_data.nla_tracks if o.animation_data else ():
        t.mute = t.name != NAME
        if not t.mute: bpy.context.scene.frame_end = round(t.strips[0].frame_end)
for n in hidden: bpy.data.objects[n].hide_viewport = NAME != 'Attack'
bpy.context.scene.frame_start = 1; bpy.context.scene.frame_set(1)
''' % (', '.join(clips.CLIPS), clips.FLASHES))
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type == 'VIEW_3D': v = a.spaces.active; v.shading.type = 'MATERIAL'; v.overlay.show_relationship_lines = False; v.region_3d.view_distance = 60; v.region_3d.view_location = (0, 0, 14); v.region_3d.view_rotation = V((-9, -30, 6)).to_track_quat('Z', 'Y')
for i in bpy.data.images:                                     # no folder names of this computer in a public file
    if i.packed_file:
        i.filepath = i.filepath_raw = '//' + i.name
        for q in i.packed_files: q.filepath = '//' + i.name
for _ in range(3): bpy.data.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=HOME + '/frankenfridge.blend', compress=True)
a = [P[n].matrix_world @ v.co for n in seen if n not in clips.FLASHES and P[n].data for v in P[n].data.vertices]; print('OUT size', ['%.1f..%.1f' % (min(p[i] for p in a), max(p[i] for p in a)) for i in range(3)], 'below 3 m', ['%.1f..%.1f' % (min(p[i] for p in a if p.z < 3), max(p[i] for p in a if p.z < 3)) for i in (0, 1)])
print('OUT', info['triangles'], round(os.path.getsize(HOME + '/frankenfridge.blend') / 1e6, 1), 'MB')
