"""Is the dressed valley still the same to drive in? Compares two exports of Game/Tools/export_art.py: the plain one and the one with the look.

  python check.py <folder with the plain layout.json> <folder with the new one>"""
import json, sys
from pathlib import Path
import numpy as np
import bpy
P, L = [Path(a) for a in sys.argv[1:3]]; A, B = [json.loads((d / 'layout.json').read_text()) for d in (P, L)]


def triangles(folder, file):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(folder / (file + '.glb'))); out = {}
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        me = o.data; me.calc_loop_triangles(); co = np.array([v.co[:] for v in me.vertices]) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; t = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', t); k = np.empty(len(me.loop_triangles), 'i'); me.loop_triangles.foreach_get('material_index', k)
        out['tri'] = co[t.reshape(-1, 3)]; out['kind'] = np.array([me.materials[i].name.split('.')[0] if me.materials else '' for i in range(max(len(me.materials), 1))])[k]
    return out


def solid(folder, d, roles):
    made = {}; all_ = []; kinds = []
    for p in d['places']:
        if p['role'] not in roles or p['mesh'].startswith(('Water_tank', 'Guide')): continue
        if p['mesh'] not in made: made[p['mesh']] = triangles(folder, p['mesh'])
        m = np.array(p['matrix']); q = made[p['mesh']]; all_.append(q['tri'] @ m[:3, :3].T + m[:3, 3]); kinds.append(q['kind'])
    t = np.concatenate(all_); k = np.concatenate(kinds); mid = np.round(t.reshape(-1, 9), 2); o = np.lexsort(np.round(np.sort(t, 1).reshape(len(t), 9), 2).T); return np.sort(t, 1)[o], k[o]


bad = 0
for what, roles in (('ground', ('ground',)), ('solid things', ('solid',)), ('moving gates', ('gate',))):
    (a, ka), (b, kb) = solid(P, A, roles), solid(L, B, roles); same = len(a) == len(b) and abs(a - b).max() < 6e-3
    if what == 'moving gates': same = abs(a.min((0, 1)) - b.min((0, 1))).max() < 2e-3 and abs(a.max((0, 1)) - b.max((0, 1))).max() < 2e-3      # new paint, same box
    grip = what != 'ground' or (ka == kb).all(); print('%-13s %6d triangles, now %6d: %s%s' % (what, len(a), len(b), 'same place' if same else 'MOVED', '' if what != 'ground' else ', same grip' if grip else ', GRIP CHANGED on %d' % (ka != kb).sum())); bad += not same or not grip
ma, mb = A['markers'], B['markers']; same = ma.keys() == mb.keys() and all(np.allclose(ma[k]['matrix'], mb[k]['matrix'], atol=1e-4) and ma[k]['props'] == mb[k]['props'] and np.allclose(ma[k].get('points', 0), mb[k].get('points', 0), atol=1e-3) for k in ma); print('%d markers: %s' % (len(ma), 'same' if same else 'CHANGED')); bad += not same
seats = lambda d: np.array(sorted([np.round(np.array(p['matrix']), 3).ravel().tolist() for p in d['places'] if p['mesh'] == 'Chair_float'])); a, b = seats(A), seats(B); same = a.shape == b.shape and np.allclose(a, b, atol=2e-3); print('%d chairs: %s' % (len(b), 'same' if same else 'CHANGED')); bad += not same
squares = lambda d: np.array(sorted([np.round([r[3] for r in p['matrix'][:3]], 3).tolist() for p in d['places'] if p['mesh'].startswith('Berth')])); a, b = squares(A), squares(B); same = a.shape == b.shape and np.allclose(a, b, atol=2e-3); print('%d tower squares: %s' % (len(b), 'same' if same else 'CHANGED')); bad += not same
role = {}
for p in B['places']: role[p['role']] = role.get(p['role'], 0) + 1
print('parts:', role, '| different meshes', len({p['mesh'] for p in B['places']})); sys.exit(bad)
