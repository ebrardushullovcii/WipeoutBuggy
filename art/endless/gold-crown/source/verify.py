"""Loads gold-crown.blend, then the .glb files, and compares pieces, triangles, places and clips. Also checks places.json against places.py: python verify.py"""
import json
import os
from math import radians

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
bad = []
REST = {n: Matrix.Translation((0, 0, z)) for n, z in (('GC_Crown', 0), ('GC_Cushion', 0), ('GC_Leg_L', 1.44), ('GC_Leg_R', 1.44))}


def need(ok, what):
    if not ok: bad.append(what)


def points(names):
    bpy.context.view_layer.update()
    out = {}
    for n in names:
        o = bpy.data.objects[n]
        p = [o.matrix_world @ v.co for v in o.data.vertices]
        out[n] = [f(q[i] for q in p) for i in range(3) for f in (min, max)]
    return out


def play(clip, frame):
    for o in bpy.data.objects:
        if o.name in REST: o.matrix_basis = REST[o.name]             # a clip leaves out what doesn't move
        if not o.animation_data: continue
        o.animation_data.action = None
        for t in o.animation_data.nla_tracks: t.mute = t.name != clip
    bpy.context.scene.frame_set(frame)


def count(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


far = lambda a, b: max(abs(x - y) for n in a for x, y in zip(a[n], b[n]))
CLIPS = {'GC_Land': (1, 7, 13, 20, 51), 'GC_Hover': (1, 19, 40, 73), 'GC_Kick': (1, 8, 17, 25)}
bpy.ops.wm.open_mainfile(filepath=HOME + '/gold-crown.blend')
for i in bpy.data.images: need(i.packed_file or i.source != 'FILE', 'not packed ' + i.name)
tri = {o.name: count(o) for o in bpy.data.objects if o.type == 'MESH'}
full = [n for n in tri if '_LOD' not in n]
want = {}
for n in tri: need((bpy.data.objects[n].matrix_world.translation - REST[n.split('_LOD')[0]].translation).length < .001, n + ' is not at rest in the .blend')
for clip, frames in CLIPS.items():
    for f in frames: play(clip, f); want[clip, f] = points(full)
need(far(want['GC_Hover', 1], want['GC_Hover', 73]) < .002, 'GC_Hover does not close')
need(far(want['GC_Kick', 1], want['GC_Kick', 25]) < .002, 'GC_Kick does not close')
print('OUT landing ends %.4f m from the rest' % abs(want['GC_Land', 51]['GC_Crown'][5] - max(v.co.z for v in bpy.data.objects['GC_Crown'].data.vertices)))
for file, names in (('gold-crown', full), ('gold-crown-lod1', [n for n in tri if n.endswith('_LOD1')]), ('gold-crown-lod2', [n for n in tri if n.endswith('_LOD2')])):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath='%s/%s.glb' % (HOME, file))
    there = {o.name: count(o) for o in bpy.data.objects if o.type == 'MESH'}
    need(there == {n: tri[n] for n in names}, '%s: %s' % (file, there))
    print('OUT', file, there)
    data = open('%s/%s.glb' % (HOME, file), 'rb').read()
    for node in json.loads(data[20:20 + int.from_bytes(data[12:16], 'little')])['nodes']:
        need((Vector(node.get('translation', (0, 0, 0))) - Vector((0, REST[node['name'].split('_LOD')[0]].translation.z, 0))).length < .001, '%s is not at rest in %s' % (node['name'], file))
    if file == 'gold-crown':
        first = {}
        for o in bpy.data.objects:
            for t in (o.animation_data.nla_tracks if o.animation_data else ()): first[t.name] = t.strips[0].frame_start
        need(set(first) == set(CLIPS), 'clips %s' % sorted(first))
        for (clip, f), p in want.items():
            play(clip, int(round(f - 1 + first[clip])))
            d = far(p, points(full))
            need(d < .01, '%s %d differs by %.3f m' % (clip, f, d))
spots = {}
exec(open(HERE + '/places.py', encoding='utf8').read(), spots)
__file__ = HERE + '/towers.py'
exec(open(__file__, encoding='utf8').read())
rows = json.load(open(HOME + '/places.json'))['places']
need(len(rows) == 18, '%d places' % len(rows))
for key in TOWERS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = load(key)
    for a, b in ((6, 2), (2, 6)):
        dress(key, obs, a, b)
        r = next(r for r in rows if r['tower'] == TOWERS[key][1] and r['show_tiers'] == [a, b])
        got = obs[r['parent']].matrix_world @ Matrix.LocRotScale(Vector(r['loc']), Quaternion([r['rot'][i] for i in (3, 0, 1, 2)]), Vector((r['scale'],) * 3))
        _, place, tilt, size, _ = spots['PLACES'][key, a, b]
        plan = Matrix.LocRotScale(Vector(place), Euler([radians(t) for t in tilt]), Vector((size,) * 3))
        need(max((got @ Vector(p) - plan @ Vector(p)).length for p in ((0, 0, 0), (2, 0, 0), (0, 2, 3))) < .01, 'place %s %d+%d' % (key, a, b))
        need(r['parent'] in {n for n, o in obs.items() if o.type == 'EMPTY' or not o.hide_render}, '%s hangs on a hidden part' % key)
print('OUT PROBLEMS', bad)
