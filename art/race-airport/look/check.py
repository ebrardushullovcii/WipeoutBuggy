"""Does the finished race drive exactly like the plain one? Compares two exports of Game/Tools/export_race.py, one with the "pieces" line in races/FinalBoardingCall.json and one without.

  python look/check.py <plain export>/race_FinalBoardingCall <finished export>/race_FinalBoardingCall

The driving surface, every solid thing, the ground and its kind under every triangle, the route, all markers and the places of everything that moves have to be the same. New things have to be without collision."""
import json, struct, sys
from pathlib import Path
import numpy as np
A, B = [Path(p) for p in sys.argv[1:3]]; da, db = [json.loads((p / 'layout.json').read_text()) for p in (A, B)]


def load(base, file):
    raw = (base / (file + '.glb')).read_bytes(); size = struct.unpack_from('<I', raw, 12)[0]; g = json.loads(raw[20:20 + size]); data = memoryview(raw)[28 + size:]; out = {}

    def array(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; w = 3 if a['type'] == 'VEC3' else 1; return np.frombuffer(data, dtype={5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']], count=w * a['count'], offset=v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for p in g['meshes'][0]['primitives']: q = array(p['attributes']['POSITION']); k = g['materials'][p['material']]['name'].split('.')[0] if 'material' in p else ''; out[k] = np.concatenate([out.get(k, np.empty((0, 3, 3), 'f4')), q[array(p['indices']).reshape(-1, 3).astype(int)]])
    return out


rows = lambda t: np.sort(np.ascontiguousarray(np.asarray(t, '<f4').reshape(-1, 9)).view('V36').ravel())
def world(d, base, role):
    out = {}
    for p in d['places']:
        if p['role'] != role: continue
        name = p['mesh'].removesuffix('_Solid') if role == 'solid' else p['mesh']; t = np.concatenate(list(load(base, p['mesh']).values())); out.setdefault(name, []).append((np.round(p['matrix'], 6).tolist(), rows(t)))
    return {k: sorted(v, key=lambda q: str(q[0])) for k, v in out.items()}


for role in ('solid', 'track_solid'):
    a, b = world(da, A, role), world(db, B, role); assert a.keys() == b.keys(), a.keys() ^ b.keys()
    for n in a: assert len(a[n]) == len(b[n]) and all(p[0] == q[0] and np.array_equal(p[1], q[1]) for p, q in zip(a[n], b[n])), n
    print(role, {n: len(v) for n, v in a.items()})
ground = lambda d: sorted(p['mesh'] for p in d['places'] if p['role'] == 'ground'); assert ground(da) == ground(db); n = 0
for m in ground(da):
    p, q = load(A, m), load(B, m); assert p.keys() == q.keys(), m
    for k in p: assert np.array_equal(rows(p[k]), rows(q[k])), (m, k); n += len(p[k])
assert da['markers'] == db['markers'], 'a marker moved'; assert da['route'] == db['route'], 'the route changed'
moves = lambda d: sorted((p['name'], p['mesh'], p['matrix']) for p in d['places'] if p['role'] == 'drop'); a, b = moves(da), moves(db); assert [(p[0], p[2]) for p in a] == [(p[0], p[2]) for p in b], 'something that moves has another place'
roles = {p['role'] for p in db['places']}; assert roles <= {'ground', 'road', 'track_solid', 'solid', 'prop', 'plant', 'drop', 'far'}, roles; assert all(p['mesh'].endswith('_Solid') for p in db['places'] if p['role'] == 'solid')
box = lambda base, m: (lambda t: (t.min((0, 1)), t.max((0, 1))))(np.concatenate(list(load(base, m).values())))
print('SAME DRIVE:', n, 'triangles of ground alike,', len(da['markers']), 'markers,', len(a), 'things that move, in the same places;', {r: sum(p['role'] == r for p in db['places']) for r in sorted(roles)})
for p, q in zip(a, b): 'cargo' in p[0] and np.testing.assert_allclose([v[0] for v in box(A, p[1])], [v[0] for v in box(B, q[1])], atol=.011, err_msg='the game takes the width a container crushes from its model')
for p, q in zip(a, b): print('   ', p[0], 'was', *[np.round(v, 1).tolist() for v in box(A, p[1])], 'is', *[np.round(v, 1).tolist() for v in box(B, q[1])])
