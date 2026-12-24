"""Reads the game's own export back: are the markers, the ground and every solid shape exactly where the plan and the checks had them?

  blender -b map-airport.blend --python-exit-code 1 -P ../../Game/Tools/export_art.py -- map work      then   python source/verify.py"""
import json, re, struct
from pathlib import Path
import numpy as np
base = Path('work/map'); doc = json.loads((base / 'layout.json').read_text()); plan = json.loads(Path('work/map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; M = doc['markers']; land = np.load('work/map.npz'); z = land['z']; pos = lambda n: np.array(M[n]['matrix'])[:3, 3]


def load(file):
    """Points in map axes and triangles of one exported mesh, and the name of each part's material."""
    raw = (base / (file + '.glb')).read_bytes(); size = struct.unpack_from('<I', raw, 12)[0]; g = json.loads(raw[20:20 + size]); data = memoryview(raw)[28 + size:]; P = []; F = []; mats = []

    def array(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; w = 3 if a['type'] == 'VEC3' else 1; return np.frombuffer(data, dtype={5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']], count=w * a['count'], offset=v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for p in g['meshes'][0]['primitives']: q = array(p['attributes']['POSITION']); F.append(array(p['indices']).reshape(-1, 3).astype(int) + sum(map(len, P))); P.append(np.c_[q[:, 0], -q[:, 2], q[:, 1]]); mats.append(g['materials'][p['material']]['name'] if 'material' in p else '')
    return np.vstack(P), F, mats


new = [n for n in M if n.startswith(('RaceArrival', 'Belt', 'Flight9', 'BaggageHall', 'DepartureBoard'))]; assert len(M) - len(new) == 121 and len(new) == 20, (len(M), new)
for i, q in enumerate(plan['roads'], 1): assert np.allclose(M['SurferPath_%02d' % i]['points'], q, atol=1e-3) and np.allclose(pos('Spawn_%02d' % i), q[0], atol=1e-3) and np.allclose(pos('Attack_%02d' % i), q[-1], atol=1e-3)
for j, (r, x, y, t, g) in enumerate(plan['sites'], 1): m = M['TowerSquare_%02d' % j]['props']; assert (m['route'], m['group'], m['side_m']) == (r, g, 8) and np.allclose(pos('TowerSquare_%02d' % j)[:2], [x, y], atol=1e-3)
for j, (_, *q) in enumerate(plan['loot'], 1): assert np.allclose(pos('Loot_%02d' % j), q, atol=1e-3)
for i, q in enumerate(plan['belts'], 1): assert np.allclose(M['BeltPath_%02d' % i]['points'], q['line'][::4], atol=1e-3) and np.allclose(pos('BeltButton_%02d' % i)[:2], q['button'][:2], atol=1e-3)
roles = {r: sum(p['role'] == r for p in doc['places']) for r in sorted({p['role'] for p in doc['places']})}; assert roles['geyser'] == roles['gate'] == 1, roles
ground = next(m['file'] for m in doc['meshes'].values() if m['role'] == 'ground'); v, F, mats = load(ground); x, y = np.rint(v[:, 0] - X0).astype(int), np.rint(v[:, 1] - Y0).astype(int); assert abs(z[y, x] - v[:, 2]).max() < 2e-3
covered = np.zeros((Y1 - Y0, X1 - X0), int)
for f in F: c = v[f].mean(1); np.add.at(covered, (np.floor(c[:, 1] - Y0).astype(int), np.floor(c[:, 0] - X0).astype(int)), 1)
assert (covered == 2).all(), 'a hole or a doubled square in the ground'
kinds = np.full(covered.shape, -1)
for k, f in enumerate(F): c = v[f].mean(1); kinds[np.floor(c[:, 1] - Y0).astype(int), np.floor(c[:, 0] - X0).astype(int)] = k
for n, q in zip(plan['names'], plan['roads']): q = np.array(q); k = kinds[(q[:, 1] - Y0).astype(int), (q[:, 0] - X0).astype(int)]; assert (np.array([m.endswith('Dirt') for m in mats])[k]).mean() > .97, n
# every solid shape: same name, same place, same size as the one the test car drove on
ours = np.load('work/collision.npz'); title = {m['file']: n for n, m in doc['meshes'].items()}; cache = {}


def boxes(tri, ids, names):
    out = {}
    for k, n in enumerate(names):
        if not str(n).startswith(('Garage', 'Tank', 'Water_tank', 'Guide')): t = tri[ids == k].reshape(-1, 3); out.setdefault(re.sub(r'\.\d+$', '', str(n)), []).append(np.round((*t.min(0), *t.max(0)), 1).tolist())
    return {n: np.array(sorted(q)) for n, q in out.items()}


T, I, N = [], [], []
for p in doc['places']:
    if p['role'] not in ('solid', 'gate', 'tank') or p['mesh'] == 'Flight_9_Solid': continue
    if p['mesh'] not in cache: a, b, _ = load(p['mesh']); cache[p['mesh']] = a[np.vstack(b)]
    m = np.array(p['matrix']); t = cache[p['mesh']] @ m[:3, :3].T + m[:3, 3]; T.append(t); I.append(np.full(len(t), len(N))); N.append(title[p['mesh']])
A, B = boxes(ours['tri'], ours['id'], ours['names']), boxes(np.vstack(T), np.concatenate(I), N); assert A.keys() == B.keys(), A.keys() ^ B.keys()
for n in A: assert A[n].shape == B[n].shape and abs(A[n] - B[n]).max() < .25, n
for q, n in zip([ours['tri'][ours['id'] == k].reshape(-1, 3) for k in range(len(ours['names']))], ours['names']):      # nothing solid floats, except what hangs over the garage and the gate, and the engine on its post
    if str(n).startswith(('Garage frame', 'Tank', 'Arch • gate', 'Test engine')): continue
    foot = q[q[:, 2] < q[:, 2].min() + .3]; g = z[(foot[:, 1] - Y0).round().astype(int), (foot[:, 0] - X0).round().astype(int)]; assert (foot[:, 2] < g + .06).all(), 'air under ' + str(n)
# Flight 9's solid shape waits outside the playground. Moved to its stop, it has to be the ground the test car drove on after the landing
p, = [p for p in doc['places'] if p['mesh'] == 'Flight_9_Solid']; assert p['role'] == 'solid' and p['matrix'][0][3] > X1 + 60; a, _, _ = load(p['mesh']); F9 = plan['flight9']; a = a @ np.array(p['matrix'])[:3, :3].T + [F9[0], F9[1], F9[6]]; after = land['with_plane']
on = (abs(a[:, 0]) < 300) & (a[:, 2] > F9[6] + .3); q = a[on]; assert len(q) > 1000 and abs(after[(q[:, 1] - Y0).round().astype(int), (q[:, 0] - X0).round().astype(int)] - q[:, 2]).max() < .02
print('Export checked:', len(M), 'markers,', len(new), 'of them new;', len(doc['meshes']), 'meshes; roles', roles); print('Solid shapes in place:', sum(map(len, A.values())), 'of', len(A), 'kinds; nothing floats; no hole in the ground. Ground kinds:', doc['ground'][ground])
