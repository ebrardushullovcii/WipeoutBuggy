"""The space every part needs, through all its clips, one triangle per 1.5 cm cell. shapes.py [part ...] -> ../work/part_<name>.npz
The first 33 come from the sweeps that more-weapons and last-weapons have left in their work folders, the newest super weapons are measured here."""
import bpy, glob, os, pickle, sys
import numpy as np
SRC = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SRC); sys.dont_write_bytecode = True
from parts import PARTS, NEW
ROOT = os.path.dirname(SRC); ART = os.path.dirname(ROOT); W = ROOT + '/work/'; want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def thin(P, F):
    """P points, F triangles. Same cell, same main direction, about the same size: one is enough."""
    t = P[F]; c = np.round(t.mean(1) / .015).astype(int); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(n, axis=1); k = np.column_stack((c, np.abs(n).argmax(1), a > .0015)); _, i = np.unique(k, axis=0, return_index=True)
    F = F[np.sort(i)]; u, inv = np.unique(F, return_inverse=True); return P[u].astype(np.float32), inv.reshape(-1, 3).astype(np.int32)
def fan(f): return np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)], np.int64)
def save(n, P, F): P, F = thin(np.asarray(P, float), F); np.savez_compressed(W + 'part_%s.npz' % n, v=P, f=F); print('RESULT', n, 'size', ' '.join('%s %.2f..%.2f' % (c, P[:, i].min(), P[:, i].max()) for i, c in enumerate('xyz')), len(F), flush=True)


for n in PARTS:
    if n in NEW or want and n not in want: continue
    g = [ART + '/last-weapons/work/sweep_%s.pickle' % n]; g = [x for x in g if os.path.exists(x)] or sorted(glob.glob(ART + '/more-weapons/work/sweeps/%s-*.pickle' % n), key=os.path.getmtime)
    v, f = pickle.load(open(g[-1], 'rb')); save(n, v, fan(f))
for n, file in NEW.items():
    if want and n not in want: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    with bpy.data.libraries.load(ART + '/' + file + '.blend') as (a, b): b.objects = a.objects
    for o in b.objects:
        if o: S.collection.objects.link(o)
    bpy.context.view_layer.update(); r = bpy.data.objects[n]; obs = [o for o in r.children_recursive if o.type == 'MESH' and not any(k in o.name for k in ('_LOD', 'HitchArms', 'BumperArms', 'RoofArms', 'Beam'))]; rigs = [o for o in [r, *r.children_recursive] if o.animation_data]
    for o in obs: o.hide_viewport = False; o.hide_set(False)
    clips = sorted({t.name for o in rigs for t in o.animation_data.nla_tracks}); P, F, k = [], [], 0
    for c in clips:
        end = 1
        for o in rigs:
            for t in o.animation_data.nla_tracks:
                t.mute = t.name != c
                if t.name == c: end = max(end, int(t.strips[0].frame_end))
        for fr in range(1, end + 1, 4 if end > 30 else 2):
            S.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); inv = r.matrix_world.inverted()
            for o in obs:
                e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); p = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', p); q = np.empty(len(m.loop_triangles) * 3, np.int64); m.loop_triangles.foreach_get('vertices', q); M = np.array(inv @ e.matrix_world); P.append(p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); F.append(q.reshape(-1, 3) + k); k += len(P[-1]); e.to_mesh_clear()
        a, b = thin(np.concatenate(P), np.concatenate(F)); P, F, k = [a], [b], len(a)
    print('RESULT', n, 'clips', clips, 'meshes', [o.name for o in obs]); save(n, P[0], F[0])
