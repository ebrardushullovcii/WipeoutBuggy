"""Has the look changed anything you can drive on, bump into or fall through? Compares the game's own export of the layout with that of the finished map.

  blender -b map-corn.blend  --python-exit-code 1 -P ../../Game/Tools/export_art.py -- map work/before
  blender -b corn-look.blend --python-exit-code 1 -P ../../Game/Tools/export_art.py -- map work/after        then   python look/verify.py"""
import json, re, struct
from collections import Counter
from pathlib import Path
import numpy as np


def load(base, file):
    raw = (base / (file + '.glb')).read_bytes(); size = struct.unpack_from('<I', raw, 12)[0]; g = json.loads(raw[20:20 + size]); data = memoryview(raw)[28 + size:]; out = []

    def array(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; w = 3 if a['type'] == 'VEC3' else 1; return np.frombuffer(data, dtype={5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']], count=w * a['count'], offset=v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for p in g['meshes'][0]['primitives']: out.append((g['materials'][p['material']]['name'] if 'material' in p else '', array(p['attributes']['POSITION'])[array(p['indices']).ravel()].reshape(-1, 3, 3)))
    return out


def read(folder):
    base = Path(folder) / 'map'; doc = json.loads((base / 'layout.json').read_text()); name = {m['file']: n for n, m in doc['meshes'].items()}; cache = {}; solid = []; tris = {}
    for p in doc['places']:
        if p['role'] == 'plant' or not p['mesh']: continue
        q = cache.setdefault(p['mesh'], np.vstack([t for _, t in load(base, p['mesh'])])); tris[p['mesh']] = len(q)
        if p['role'] in ('solid', 'gate', 'tank'): solid.append((p['role'], name[p['mesh']], q[:, :, [0, 2, 1]] * (1, -1, 1) @ np.array(p['matrix'])[:3, :3].T + np.array(p['matrix'])[:3, 3]))
    g = next(m['file'] for m in doc['meshes'].values() if m['role'] == 'ground'); return doc, solid, {n.split('_')[-1]: np.unique(np.round(t.reshape(-1, 9), 3), axis=0) for n, t in load(base, g)}, tris


(A, sa, ga, _), (B, sb, gb, tris) = read('work/before'), read('work/after')
assert A['markers'] == B['markers'], 'a marker moved'
assert ga.keys() == gb.keys() and all(np.array_equal(ga[k], gb[k]) for k in ga), 'the ground or its grip changed'
box = lambda role, n, t: (role, *np.round((*t.reshape(-1, 3).min(0), *t.reshape(-1, 3).max(0)), 1).tolist()); plain = lambda q: sorted(box(*s) for s in q)
a, b = plain(sa), plain(sb); assert len(a) == len(b) and all(x[0] == y[0] and np.allclose(x[1:], y[1:], atol=.11) for x, y in zip(a, b)), 'something solid changed: ' + str([q for q in zip(a, b) if q[0] != q[1]][:3])
shape = lambda q: sorted((len(t), round(float(abs(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])).sum()), 1)) for r, _, t in q if r != 'gate'); assert shape(sa) == shape(sb), 'a solid shape has other triangles'
assert [p['matrix'] for p in A['places'] if p['role'] == 'geyser'] == [p['matrix'] for p in B['places'] if p['role'] == 'geyser']
roles = Counter(p['role'] for p in B['places']); seen = Counter(p['mesh'] for p in B['places'] if p['role'] not in ('plant',) and p['mesh'] and not p['mesh'].endswith('_Solid')); mats = {m['material'] for m in B['meshes'].values()}
print('Same markers (%d), same ground and grip (%d triangles), same %d solid shapes.' % (len(A['markers']), sum(map(len, ga.values())), len(sa)))
print('Drawn:', len(seen), 'different meshes in', sum(seen.values()), 'places,', sum(tris[n] * k for n, k in seen.items()), 'triangles;', roles['plant'], 'plants of', len({p['mesh'] for p in B['places'] if p['role'] == 'plant'}), 'kinds;', len(mats), 'materials; roles', dict(roles))
