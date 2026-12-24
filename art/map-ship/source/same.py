"""Did the look change anything a car can touch?  python source/same.py <export of the plain ship> <export of the dressed ship>
Both are folders export_art.py has written. Compares every solid piece, the ground with its grip, and all markers, point by point."""
import json, struct, sys, numpy as np
from pathlib import Path
SOLID = ('ground', 'solid', 'gate', 'tank', 'tank_trim', 'pool', 'geyser')
def load(raw):
    n = struct.unpack_from('<I', raw, 12)[0]; g = json.loads(raw[20:20 + n]); data = raw[28 + n:]; out = {}
    def array(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; w = 3 if a['type'] == 'VEC3' else 1
        return np.frombuffer(data, {5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']], a['count'] * w, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for p in g['meshes'][0]['primitives']:
        t = array(p['attributes']['POSITION'])[array(p['indices']).ravel()].reshape(-1, 9); k = g['materials'][p['material']]['name'] if 'material' in p else ''; out.setdefault(k, []).append(t)
    return {k: np.vstack(v) for k, v in out.items()}
def read(folder):
    d = json.loads((Path(folder) / 'layout.json').read_text()); made = {}; world = {}
    for p in d['places']:
        if p['role'] not in SOLID: continue
        f = p['mesh']
        if not f: world.setdefault(p['role'], []).append(np.round(np.array(p['matrix'], float).reshape(1, 16), 3)); continue          # a spring is only a place
        if f not in made: made[f] = load((Path(folder) / (f + '.glb')).read_bytes())
        M = np.array(p['matrix']); parts = made[f]
        for i, t in enumerate(parts.values()):          # the ground has one part for each kind of grip
            v = t.reshape(-1, 3); v = np.c_[v[:, 0], -v[:, 2], v[:, 1]] @ M[:3, :3].T + M[:3, 3]; t = np.round(v, 3).reshape(-1, 9) + 0.; t = t[np.lexsort(t.T)]; world.setdefault(p['role'], []).append(t)
    return {r: sorted(v, key=lambda t: (len(t), t.sum())) for r, v in world.items()}, d['markers']
(a, ma), (b, mb) = read(sys.argv[1]), read(sys.argv[2]); fine = True
for r in SOLID:
    x, y = a.get(r, []), list(b.get(r, [])); alike = lambda p, q: p.shape == q.shape and np.abs(p - q).max() < .0021; moved = []
    for p in x:
        k = next((k for k, q in enumerate(y) if alike(p, q)), None)
        if k is None: moved.append(p)
        else: y.pop(k)
    same = not moved and not y; fine &= same; y = b.get(r, [])
    print('%-10s %3d and %3d pieces, %d and %d triangles: %s' % (r, len(x), len(y), sum(map(len, x)), sum(map(len, y)), 'the same' if same else 'DIFFERENT'))
    for p in moved: v = p.reshape(-1, 3) if p.shape[1] == 9 else p[:, 3:12:4]; print('   only in the first:', len(p), 'triangles from', v.min(0), 'to', v.max(0))
other = [k for k in ma.keys() | mb.keys() if ma.get(k) != mb.get(k)]; print(len(ma), 'and', len(mb), 'markers, different:', other or 'none'); sys.exit(not fine)
