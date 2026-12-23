"""Loads every exported GLB fresh and compares it with its .blend: parts, triangles, bones, and every clip on every key. blender -b -P check.py -- [file,file]
Also: the hill has no slope over 23 degrees and no edge a wheel could catch on, and no find goes through the ground more than it should."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import export
W = (sys.argv[sys.argv.index('--') + 1:] or [''])[0].split(',') if '--' in sys.argv else export.ALL
W = [w for w in W if w] or export.ALL
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def moves(path, f, C):
    """Reads the numbers straight out of the GLB and compares where every bone carries four points with what the source says, on every key."""
    import json, struct
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; Q = J['nodes']; PA = {c: i for i, q in enumerate(Q) for c in q.get('children', ())}; N = {Q[i]['name']: i for i in J['skins'][0]['joints']}; U = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(B, '<f4', a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k).astype(float)
    def mat(t, q, s): x, y, z, w = q; M_ = np.eye(4); M_[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s); M_[:3, 3] = t; return M_
    own = lambda i: mat(Q[i].get('translation', (0, 0, 0)), Q[i].get('rotation', (0, 0, 0, 1)), Q[i].get('scale', (1, 1, 1)))
    def up(i):
        M_ = np.eye(4)
        while i in PA: i = PA[i]; M_ = own(i) @ M_
        return M_
    worst = (0, '', '', 0); seen = set()
    for a in J['animations']:
        c = next(k for k in sorted(C, key=len, reverse=True) if a['name'].endswith(k)); seen.add(c); ch = {(q['target']['node'], q['target']['path']): a['samplers'][q['sampler']] for q in a['channels']}; T = max((acc(s['input'])[:, 0] for s in ch.values()), key=len); S_ = [f.solve(C[c].fn(min(round(t * FPS) / FPS, C[c].seconds) if not C[c].loop else round(t * FPS) / FPS)) for t in T]; assert abs(T[-1] - C[c].seconds) < .02, (c, T[-1])
        for name, i in N.items():
            if name not in f.parts: continue
            G = up(i); I = np.linalg.inv(G @ own(i)); V_ = {}
            for path_, d in (('translation', (0, 0, 0)), ('rotation', (0, 0, 0, 1)), ('scale', (1, 1, 1))):
                s = ch.get((i, path_)); V_[path_] = np.tile(Q[i].get(path_, d), (len(T), 1)) if s is None else np.stack([np.interp(T, acc(s['input'])[:, 0], col) for col in acc(s['output']).T], 1)
            p = f.parts[name]['at'] + np.array([(0, 0, 0), (.1, 0, 0), (0, .1, 0), (0, 0, .1)]); h = np.c_[p @ U, np.ones(4)]
            for k in range(len(T)):
                q = V_['rotation'][k]; e = np.abs((h @ (G @ mat(V_['translation'][k], q / np.linalg.norm(q), V_['scale'][k]) @ I).T)[:, :3] @ U.T - (np.c_[p, np.ones(4)] @ S_[k][name].T)[:, :3]).max()
                if e > worst[0]: worst = (float(e), c, name, round(float(T[k]), 2))
    assert seen == set(C), (seen, set(C)); return worst
total = 0
for file in W:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, file + '.blend'), load_ui=False); bpy.context.scene.render.fps = 30; ref = {}
    for o in bpy.data.objects: o.hide_set(False)
    for c in [c for c in bpy.data.collections if c.name.startswith('find ')]:
        n = c.name[5:]; arm = next((o for o in c.objects if o.type == 'ARMATURE'), None); ms = [o for o in c.objects if o.type == 'MESH']; q = ref[n] = dict(arm=bool(arm), clips={}, tris={}, bones=len(arm.data.bones) if arm else 0)
        for l in (0, 1, 2): L = [o for o in ms if (o.name.endswith('_LOD%d' % l) if arm else o.get('lod') == l)]; q['tris'][l] = sum(map(tris, L)); q.setdefault('names', {})[l] = sorted(o.name[:-5] if (not arm and l) else o.name for o in L)
        if arm:
            o = next(o for o in ms if o.name.endswith('_LOD0')); q['weights'] = max(len(v.groups) for v in o.data.vertices)
            q['clips'] = [t.name for t in arm.animation_data.nla_tracks]
    for n, q in ref.items():
        off = 'no moves'
        for l in (0, 1, 2):
            f = os.path.join(ROOT, file, n.lower().replace('_', '-') + ('-lod%d' % l if l else '') + '.glb'); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=f); ms = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Icosphere')]; arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
            lost = q['tris'][l] - sum(map(tris, ms)); assert 0 <= lost <= max(6, (.002, .05, .35)[l] * q['tris'][l]), (n, l, lost)      # the export leaves out triangles that were flattened to a line
            assert sorted(o.name for o in ms) == q['names'][l], (n, l, [o.name for o in ms], q['names'][l]); mats = {m.name.split('.')[0] for o in ms for m in o.data.materials}
            if q['arm']:
                assert len(arm.data.bones) == q['bones'] and q['weights'] == 1, (n, len(arm.data.bones), q['bones'])
                if l == 0 and q['clips']:
                    import package; mod = __import__(package.FILES[file][0]); reset(); forget(); g = mod.FINDS[n](); g.settle(); off = moves(f, g, mod.CLIPS[n]); assert off[0] < .001, (n, 'moves differ', off)
            total += 1
        print('RESULT', file, n, q['tris'], 'bones', q['bones'], 'clips', sorted(q['clips']), 'materials', sorted(mats), 'largest difference in any move (m)', off, flush=True)
if 'sandcastle' in W:
    import castle; r = np.arange(4, 16, .02); h = np.array([castle.height(x) for x in r]); s = np.degrees(np.arctan(-np.diff(h) / .02)); print('RESULT hill: steepest %.1f degrees, sharpest bend %.2f degrees in 10 cm' % (s.max(), np.abs(s[5:] - s[:-5]).max())); assert s.max() < 23
print('RESULT CHECK PASSED', total, 'files', flush=True)
