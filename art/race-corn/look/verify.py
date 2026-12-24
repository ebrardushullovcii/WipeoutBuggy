"""Has the look changed anything you can drive on, bump into or fall through? Compares the game's own export of the plain race with that of the finished one.

  blender -b race-corn.blend      --python-exit-code 1 -P ../../Game/Tools/export_race.py -- race_ShortCut work/before
  blender -b race-corn-look.blend --python-exit-code 1 -P ../../Game/Tools/export_race.py -- race_ShortCut work/after       then   python look/verify.py"""
import json, struct
from collections import Counter
from pathlib import Path
import numpy as np


def load(file):
    raw = file.read_bytes(); size = struct.unpack_from('<I', raw, 12)[0]; g = json.loads(raw[20:20 + size]); data = memoryview(raw)[28 + size:]; out = []

    def array(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; w = 3 if a['type'] == 'VEC3' else 1; return np.frombuffer(data, dtype={5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']], count=w * a['count'], offset=v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for p in g['meshes'][0]['primitives']: out.append((g['materials'][p['material']]['name'] if 'material' in p else '', array(p['attributes']['POSITION'])[array(p['indices']).ravel()].reshape(-1, 3, 3)))
    return out


def read(folder):
    base = Path(folder) / 'race_ShortCut'; doc = json.loads((base / 'layout.json').read_text()); seen = {}; solid = []; ground = {}; info = {m['file']: m for m in doc['meshes'].values()}
    for p in doc['places']:
        if p['role'] == 'plant': continue
        parts = seen.setdefault(p['mesh'], load(base / (p['mesh'] + '.glb'))); M = np.array(p['matrix'])
        for mat, t in parts:
            t = t[:, :, [0, 2, 1]] * (1, -1, 1) @ M[:3, :3].T + M[:3, 3]
            if p['role'] == 'ground': ground.setdefault(mat.split('_')[1].split('.')[0], []).append(t)
            elif p['role'] in ('solid', 'track_solid'): solid.append((p['role'], mat.split('.')[0] if p['role'] == 'track_solid' else '', t))
    order = lambda t: np.unique(np.round(t.reshape(-1, 9), 2), axis=0)
    return doc, sorted(((r, m, order(t)) for r, m, t in solid), key=lambda k: (k[0], k[1], k[2][0].tolist())), {k: order(np.concatenate(v)) for k, v in ground.items()}, {k: sum(len(t) for _, t in v) for k, v in seen.items()}, info


(A, sa, ga, _, _), (B, sb, gb, tris, info) = read('work/before'), read('work/after')
assert A['markers'] == B['markers'], 'a marker changed'
assert A['route'] == B['route'], 'the line, a jump, a shortcut or a width changed'
assert ga.keys() == gb.keys() and all(len(ga[k]) == len(gb[k]) and np.allclose(ga[k], gb[k], atol=.011) for k in ga), 'the ground or its grip changed'
assert len(sa) == len(sb) and all(a[:2] == b[:2] and len(a[2]) == len(b[2]) and np.allclose(a[2], b[2], atol=.011) for a, b in zip(sa, sb)), 'something solid changed'
spans = lambda d: sorted((p['name'], np.round(p['matrix'], 3).tolist()) for p in d['places'] if p['role'] == 'drop'); assert spans(A) == spans(B), 'a hay drop moved'
lap = lambda d: [np.round(p['matrix'], 3).tolist() for p in d['places'] if p['name'].startswith('Lap 1 ')]; assert lap(A) == lap(B) and len(lap(A)) == 1, 'the block on the way out changed'
used = Counter(p['mesh'] for p in B['places'] if p['role'] not in ('plant', 'track_solid') and not p['mesh'].endswith('_Solid')); shade = sum(k for n, k in used.items() if info[n].get('shadow', True)); batch = {(p['mesh']) for p in B['places'] if p['role'] not in ('plant', 'ground', 'road', 'track_solid', 'drop') and not p['mesh'].endswith('_Solid')}
print('Same %d markers, same line and jumps, same ground and grip (%s triangles), same %d solid shapes.' % (len(A['markers']), {k: len(v) for k, v in ga.items()}, len(sa)))
print('Drawn:', len(used), 'different meshes in', sum(used.values()), 'places,', sum(tris[n] * k for n, k in used.items()), 'triangles,', sum(tris[n] for n in used if info[n]['role'] == 'ground'), 'of them ground;', shade, 'cast a shadow;', len(batch), 'batches;', sum(p['role'] == 'plant' for p in B['places']), 'plants of', len({p['mesh'] for p in B['places'] if p['role'] == 'plant'}), 'kinds;', 'roles', dict(Counter(p['role'] for p in B['places'])))
