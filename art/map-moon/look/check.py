"""Proves that the finished look changes nothing you drive on, build on or aim for. Compares moon-look.blend with map-moon.blend.

  python look/check.py        stops with an error at the first difference"""
import sys
from pathlib import Path
import bpy, numpy as np


def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(Path(path).resolve())); bpy.context.view_layer.update(); solid, marks, extra = {}, {}, []
    for o in bpy.context.scene.objects:
        c = o.users_collection[0].name[:2]
        if o.type == 'MESH':
            me = o.data; v = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', v); m = np.array(o.matrix_world); w = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; k = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', k)
            if c in ('01', '12') or o.get('solid'): solid[(c, tuple(m[:3, 3].round(2)), len(k), round(float(w[:, 2].max()), 2))] = (w, k, o.name)
            else: extra.append((o.name, c, w))
            if c == '01':
                layer = me.color_attributes.get('Kind') or me.color_attributes['Dye']; q = np.empty(len(layer.data) * 4, 'f'); layer.data.foreach_get('color', q); solid['what the car drives on'] = (q, k, 'ground')
        elif c == '11': marks[o.name] = (np.array(o.matrix_world), {a: b for a, b in o.items() if isinstance(b, (int, float, str))}, np.array([p.co[:] for s in o.data.splines for p in s.points]) if o.type == 'CURVE' else np.zeros(0))
    return solid, marks, extra


a, am, _ = read('map-moon.blend'); b, bm, extra = read('moon-look.blend')
assert a.keys() == b.keys(), ('solid shapes differ', set(a) ^ set(b))
for k in a: assert np.array_equal(a[k][1], b[k][1]) and a[k][0].shape == b[k][0].shape and abs(a[k][0] - b[k][0]).max() < 1e-4, ('changed', a[k][2], b[k][2])
assert am.keys() == bm.keys(), set(am) ^ set(bm)
for k in am: assert np.allclose(am[k][0], bm[k][0], atol=1e-5) and am[k][1] == bm[k][1] and np.allclose(am[k][2], bm[k][2], atol=1e-4), ('marker', k)
print('SAME', len(a) - 2, 'solid shapes and the ground,', len(am), 'markers')
# Nothing that looks solid may stand in the way: whatever is new and higher than a bumper has to be thin, on a solid shape, or outside
import json; from math import hypot
plan = json.loads(Path('work/map.json').read_text()); A, B = plan['oval']; free = [(q[0], q[1], 14) for q in plan['gates']] + [(*plan['lever'][:2], 11), (*plan['jumper'][:2], 6), (*plan['race_in'][:2], 16)]; road = np.vstack([np.array(r)[:, :2] for r in plan['roads']])
for n, c, w in extra:
    x, y = w[:, 0].mean(), w[:, 1].mean()
    if n.startswith(('Berth', 'Foundation', 'Wayfinder', 'Cache', 'Burp', 'Stars', 'Rest')) or hypot(x / (A + 4), y / (B + 4)) > 1 or any(hypot(x - p, y - q) < r for p, q, r in free): continue
    if c == '09': sys.exit(f'{n} stands inside the edge')
    d = np.hypot(*(road[None] - w[:, None, :2]).reshape(-1, 2).T).min() if len(w) < 4000 else np.hypot(road[:, 0] - x, road[:, 1] - y).min()
    if d < 6: sys.exit(f'{n} at {x:.0f}, {y:.0f} is {d:.1f} m from a road')
print('CLEAR', len(extra), 'things to look at, none of them on a road or in the way')
# The game's material draws the sharp edges from its own numbers. They have to be this layout's
m = json.loads(Path('../../Game/Tools/maps/Moon.json').read_text(encoding='utf8'))['moon']
assert np.allclose(m['eyes'], [q[:3] for q in plan['bowls'][:2]]) and np.allclose(m['ramp'], plan['ramp'][:2]) and np.allclose([t[:2] for t in m['teeth']], [t[:2] for t in plan['teeth']], atol=1e-3), 'look/build.py prints new numbers for Moon.json'
assert [q.name for q in bpy.data.objects['Moon • ground'].data.uv_layers] == ['Lines', 'Spots']; print('SHARP', 'the edges in the game belong to this layout')
