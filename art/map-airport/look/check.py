"""Does the finished map drive exactly like the plain one? Compares two exports of Game/Tools/export_art.py, the plain map's and this one's.

  python look/check.py <plain export>/map <finished export>/map

Every solid triangle, the ground and the kind of ground under every triangle have to be the same."""
import json, struct, sys
from pathlib import Path
import numpy as np


def load(base, file):
    raw = (base / (file + '.glb')).read_bytes(); size = struct.unpack_from('<I', raw, 12)[0]; g = json.loads(raw[20:20 + size]); data = memoryview(raw)[28 + size:]; out = []

    def array(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; w = 3 if a['type'] == 'VEC3' else 1; return np.frombuffer(data, dtype={5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']], count=w * a['count'], offset=v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1)
    for p in g['meshes'][0]['primitives']: q = array(p['attributes']['POSITION']); out.append((g['materials'][p['material']]['name'].split('.')[0] if 'material' in p else '', np.c_[q[:, 0], -q[:, 2], q[:, 1]][array(p['indices']).reshape(-1, 3).astype(int)].astype(float)))
    return out


def solids(base):
    doc = json.loads((base / 'layout.json').read_text()); out = {}
    for p in doc['places']:
        if p['role'] not in ('solid', 'gate', 'tank', 'solid_far', 'knock'): continue
        m = np.array(p['matrix']); t = np.concatenate([q for _, q in load(base, p['mesh'])]) @ m[:3, :3].T + m[:3, 3]; out.setdefault(p['mesh'], []).append(t)
    return doc, out


area = lambda t: np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
A, B = [Path(p) for p in sys.argv[1:3]]; (da, a), (db, b) = solids(A), solids(B); assert a.keys() == b.keys(), a.keys() ^ b.keys(); worst = 0
key = lambda t: tuple(t.reshape(-1, 3).mean(0).round(1))
for n in a:
    assert len(a[n]) == len(b[n]), n
    for p, q in zip(sorted(a[n], key=lambda t: tuple(np.r_[t.min((0, 1)), t.max((0, 1))].round(1))), sorted(b[n], key=lambda t: tuple(np.r_[t.min((0, 1)), t.max((0, 1))].round(1)))):
        assert np.allclose(np.r_[p.min((0, 1)), p.max((0, 1))], np.r_[q.min((0, 1)), q.max((0, 1))], atol=2e-3), n; assert abs(area(p).sum() - area(q).sum()) < .002 * area(p).sum(), (n, area(p).sum(), area(q).sum())
        nrm = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); L = np.linalg.norm(nrm, axis=1); ok = L > 1e-6; nrm = nrm[ok] / L[ok, None]; off = (nrm * p[ok, 0]).sum(1); planes = np.unique(np.c_[nrm, off].round(5), axis=0)      # every new corner lies on one of the old faces, and faces the same way
        m = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); l = np.linalg.norm(m, axis=1); g = l > 1e-5; m = m[g] / l[g, None]; c = q[g].mean(1)
        d = np.min(np.abs(c @ planes[:, :3].T - planes[:, 3]) + 5 * (1 - m @ planes[:, :3].T), axis=1); worst = max(worst, float(d.max())); assert d.max() < .01, (n, d.max())
ga, gb = [{k: t for k, t in load(p, next(m['file'] for m in d['meshes'].values() if m['role'] == 'ground'))} for p, d in ((A, da), (B, db))]; assert ga.keys() == gb.keys()
for k in ga: assert ga[k].shape == gb[k].shape and np.array_equal(*[np.sort(np.ascontiguousarray(t[k].reshape(-1, 9)).view('V72').ravel()) for t in (ga, gb)]), k
assert da['markers'] == db['markers'], 'a marker moved'
print('SAME DRIVE:', sum(map(len, a.values())), 'solid shapes of', len(a), 'kinds, no surface moved more than %.1f mm;' % (worst * 1000), ', '.join('%s %d' % (k, len(t)) for k, t in ga.items()), 'triangles of ground, all alike;', len(da['markers']), 'markers')
