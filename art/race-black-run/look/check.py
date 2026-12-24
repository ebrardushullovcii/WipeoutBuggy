"""Proves that the finished look changed nothing you drive on, and that nothing new stands in the way.   python look/check.py"""
import hashlib, json, re, sys
from pathlib import Path
import bpy, numpy as np
sys.path[:0] = [str(Path('look').resolve()), str(Path('source').resolve())]
from route import *
OWN = json.loads(Path('../../Game/Tools/races/BlackRun.json').read_text(encoding='utf8'))
def raw(col, what, size, kind='f'): q = np.empty(len(col) * size, kind); col.foreach_get(what, q); return q
def solid(o):
    c, n = o.users_collection[0].name[:2], o.data.name.lower()
    return c != '12' and (n.endswith('_solid') or c == '04' or (c == '07' and (bool(o['solid']) if 'solid' in o else bool(re.search(OWN['solid'], n)))))
def grass(me): c = raw((me.color_attributes.get('Kind') or me.color_attributes['Dye']).data, 'color', 4).reshape(-1, 4)[raw(me.loops, 'vertex_index', 1, 'i')].reshape(-1, 3, 4).mean(1); return c[:, 1] > c[:, 0] * .95
def state():
    bpy.context.view_layer.update(); out = {}
    for o in bpy.context.scene.objects:
        c = o.users_collection[0].name[:2]; m = np.round(np.array(o.matrix_world), 4).tobytes()
        if c == '10': out['marker ' + o.name] = hashlib.md5(m + json.dumps({k: v for k, v in o.items()}, sort_keys=True, default=str).encode()).hexdigest()
        elif o.type == 'MESH' and (c == '01' or solid(o)): me = o.data; out[('ground ' if c == '01' else 'solid ') + o.name.replace('_Solid', '')] = hashlib.md5(m + raw(me.vertices, 'co', 3).tobytes() + raw(me.loops, 'vertex_index', 1, 'i').tobytes() + (grass(me).tobytes() if c == '01' else b'')).hexdigest()
        elif o.type == 'MESH' and c in ('02', '09'): out[('road ' if c == '02' else 'drop ') + o.name] = hashlib.md5(m + (raw(o.data.vertices, 'co', 3).tobytes() if c == '02' else b'')).hexdigest()
    return out
bpy.ops.wm.open_mainfile(filepath=str(Path('race-black-run.blend').resolve())); before = state(); old = {o.name for o in bpy.context.scene.objects}; import place; place.place(); after = state(); bad = [k for k in before if after.get(k) != before[k]] + [k for k in after if k not in before]
print('ground, solid shapes, road, drops and markers:', len(before), 'the same' if not bad else 'DIFFERENT: ' + ', '.join(bad[:12]))
# Nothing between the kerbs, or up to 5 m above the road and the shortcuts. What the plain race hangs there already (drops, rings, gates' beams) keeps its place
from scipy.spatial import cKDTree
a = np.arange(-40, L + 50, 1.); lx, ly, lt = line(a); tree = cKDTree(np.c_[lx, ly]); r = np.asarray(racing(a)) + .3; low = {}
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or o.hide_render or o.users_collection[0].name[:2] in ('01', '02', '10', '11') or o.data.name.startswith(('Ice bridge', 'Line • arrows', 'Line • START', 'Line • FINISH', 'Moon • belly', 'Chalet')): continue
    me = o.data; M = np.array(o.matrix_world); q = raw(me.vertices, 'co', 3).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; e = raw(me.edges, 'vertices', 2, 'i').reshape(-1, 2); q = np.concatenate([q] + [q[e[:, 0]] * (1 - t) + q[e[:, 1]] * t for t in (.25, .5, .75)])
    d, j = tree.query(q[:, :2], 70, distance_upper_bound=17.); hit = np.isfinite(d); i = np.broadcast_to(np.arange(len(q))[:, None], d.shape)[hit]; j = j[hit]; dx, dy = q[i, 0] - lx[j], q[i, 1] - ly[j]; u, v = dx * np.sin(lt[j]) - dy * np.cos(lt[j]), dx * np.cos(lt[j]) + dy * np.sin(lt[j]); on = (abs(v) < .6) & (abs(u) < r[j])
    if on.any():
        h = q[i[on], 2] - surface(a[j[on]], u[on]); h = h[(h > .1) & (h < 5.)]
        if len(h): low[o.data.name] = min(low.get(o.data.name, 99), float(h.min()))
print('in the way on the road:', {k: round(v, 1) for k, v in low.items()} or 'nothing')
n = {}
for o in bpy.context.scene.objects:
    if o.type == 'MESH' and not o.hide_render: k = o.users_collection[0].name[:2]; t = len(o.data.loops) - 2 * len(o.data.polygons); c = n.setdefault(k, [0, 0]); c[0] += 1; c[1] += t
print('pieces and triangles by collection:', n, '| meshes', len({o.data.name for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render})); sys.exit(bool(bad))
