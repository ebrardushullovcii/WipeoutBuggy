"""Builds gold-crown.blend, places.json and three .glb files: python package.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
for name in ('kit', 'crown', 'places', 'towers'):
    __file__ = os.path.join(HERE, name + '.py')
    exec(open(__file__, encoding='utf8').read())

# ---- where it goes: measured on the real towers
rows = []
for key in TOWERS:
    begin()
    obs = load(key)
    for a, b in ((6, 2), (2, 6)):
        dress(key, obs, a, b)
        part, place, tilt, size, pieces = PLACES[key, a, b]
        m = obs[part].matrix_world.inverted() @ T(place, tilt, size)
        loc, rot, scale = m.decompose()
        folder, table_name, *paths = TOWERS[key]
        rows.append({'tower': table_name, 'first': 'A' if a == 6 else 'B', 'path': paths[a != 6], 'show_tiers': [a, b], 'parent': part,
                     'loc': [round(v, 3) for v in loc], 'rot': [round(rot[i], 4) for i in (1, 2, 3, 0)], 'scale': round(scale.x, 3),
                     'hide': [] if 's' in pieces else ['GC_Leg_L', 'GC_Leg_R'], 'hover': 'h' in pieces, 'on_the_tower': list(place)})
note = 'Place of GC_Crown inside the part it hangs on, in metres and Blender axes. rot is x y z w. first: the path that was finished first, so the tower keeps ShowTiers(show_tiers).'
with open(HOME + '/places.json', 'w', newline='\n') as f:
    f.write('{\n "note": %s,\n "places": [\n%s\n ]\n}\n' % (json.dumps(note), ',\n'.join('  ' + json.dumps(r) for r in rows)))

# ---- the model
begin(); collection('Gold Crown')
made = build()
gold, legs = made['GC_Crown'], (made['GC_Leg_L'], made['GC_Leg_R'])


def pose(z=0, tilt=(0, 0), spin=0, squash=1, kick=((0, 0), (0, 0))):
    """z in metres at size 1, tilt and spin in degrees. kick: swing and spread of the left and the right leg."""
    gold.location = (0, 0, z)
    gold.rotation_euler = (radians(tilt[0]), radians(tilt[1]), radians(spin))
    gold.scale = (squash ** -.5, squash ** -.5, squash)
    for o, (swing, spread) in zip(legs, kick): o.rotation_euler = (radians(swing), radians(spread), 0)


def land(f):
    """Drops out of the sky, hits on frame 13, bounces twice and rolls to a stop like a coin."""
    t = f - 1
    if t <= 12: return pose(9 * (1 - (t / 12) ** 2), spin=-420 * (1 - t / 12), squash=1 + .10 * t / 12, kick=((-8 * t / 12, 8 * t / 12), (8 * t / 12, -8 * t / 12)))
    z = 4 * .95 * (t - 12) * (23 - t) / 121 if t < 23 else 4 * .26 * (t - 23) * (30 - t) / 49 if t < 30 else 0
    fade = max(0, 1 - (t - 12) / 38)
    roll = radians(38 * (t - 12))
    s = ease([(12, .66), (15, 1.12), (19, 1), (23, .88), (26, 1.04), (30, .97), (34, 1)], t)
    swing = 34 * fade * sin((t - 12) * .75)
    pose(z, (12 * fade ** 1.5 * sin(roll), 12 * fade ** 1.5 * cos(roll)), 0, s, ((swing, 16 * fade), (-swing, -16 * fade)))
    if t == 50: pose()


def hover(f):
    t = tau * (f - 1) / 72
    pose(.16 * sin(t), (2.5 * sin(t + 1), 2.5 * cos(t)), kick=wriggle(t * 3))


def wriggle(t): return ((15 * sin(t), 3 * cos(t)), (-17 * sin(t + .4), 3 * sin(t)))


clips = [('GC_Land', 51, land), ('GC_Hover', 73, hover), ('GC_Kick', 25, lambda f: pose(kick=wriggle(tau * (f - 1) / 24)))]
for name, frames, f in clips: clip([gold, *legs], name, frames, f, 1)
for t in [t for o in (gold, *legs) for t in o.animation_data.nla_tracks]: t.mute = t.name != 'GC_Kick'
pose()
bpy.context.scene.frame_set(1)                                   # everything is saved and exported at rest, not up in the air


def thinner(o, n, share, small):
    """Lighter version for far away: small loose parts go first, the rest is thinned."""
    me = o.data.copy()
    q = bpy.data.objects.new('%s_LOD%d' % (o.name, n), me)
    COL.objects.link(q)
    bm = bmesh.new(); bm.from_mesh(me)
    seen, gone = set(), []
    for v in bm.verts:
        if v in seen: continue
        stack, part = [v], []
        seen.add(v)
        while stack:
            a = stack.pop(); part.append(a)
            for e in a.link_edges:
                w = e.other_vert(a)
                if w not in seen: seen.add(w); stack.append(w)
        if max(max(v.co[k] for v in part) - min(v.co[k] for v in part) for k in range(3)) < small: gone += part
    bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(me); bm.free()
    m = q.modifiers.new('d', 'DECIMATE')
    m.ratio = min(1, tris(o) * share / max(1, tris(q)))
    m.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = q
    bpy.ops.object.modifier_apply(modifier='d')
    me.set_sharp_from_angle(angle=radians(60))
    return q


light = {}
for n, share, small in ((1, .42, .25), (2, .17, .45)):
    for name, o in made.items():
        q = light[name, n] = thinner(o, n, share, small)
        q.parent = light.get(('GC_Crown', n)) if name != 'GC_Crown' else None
        q.location = o.location
for name, o in made.items(): print('OUT', name, [tris(q) for q in (o, light[name, 1], light[name, 2])], [round(x, 2) for x in o.dimensions], flush=True)
print('OUT all', [sum(tris(q) for q in x) for x in (made.values(), [q for (_, n), q in light.items() if n == 1], [q for (_, n), q in light.items() if n == 2])])
for a in bpy.data.actions: a.use_fake_user = True


def export(name, meshes, animated):
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_animations=animated, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')


export('gold-crown', list(made.values()), True)
for n in (1, 2): export('gold-crown-lod%d' % n, [q for (_, k), q in light.items() if k == n], False)
for q in light.values(): q.hide_set(True); q.hide_render = True
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 24
s.frame_set(1)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/gold-crown.blend')
print('OUT saved')
