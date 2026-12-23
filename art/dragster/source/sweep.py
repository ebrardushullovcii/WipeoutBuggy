"""Measures what the car has to leave room for: all 41 weapon parts through all their clips, and all ten drivers through both cockpit clips. Same shapes as car-places/source/shapes.py, but it needs no other work folders.
sweep.py k n: the k-th of n shares, so several can run side by side. Writes ../work/part_<name>.npz and driver_<name>.npz"""
import bpy, os, sys
import numpy as np
from math import radians, cos, sin
SRC = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SRC); ART = os.path.dirname(ROOT); W = ROOT + '/work/'; os.makedirs(W, exist_ok=True); sys.path.insert(0, ART + '/car-places/source'); sys.dont_write_bytecode = True
from parts import PARTS as ALL, NEW
L = {}; exec(open(ART + '/more-weapons/source/place_list.py').read(), L)
SKIP = ('RoofArms', 'BumperArms', 'HitchArms', 'Beam', '_LOD')


def thin(P, F, cell=.015):
    t = P[F]; c = np.round(t.mean(1) / cell).astype(int); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(n, axis=1); k = np.column_stack((c, np.abs(n).argmax(1), a > .0015)); _, i = np.unique(k, axis=0, return_index=True)
    F = F[np.sort(i)]; u, inv = np.unique(F, return_inverse=True); return P[u].astype(np.float32), inv.reshape(-1, 3).astype(np.int32)


def tris(obs, inv):
    dg = bpy.context.evaluated_depsgraph_get(); P, F, k = [np.empty((0, 3))], [np.empty((0, 3), np.int64)], 0
    for o in obs:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); p = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', p); q = np.empty(len(m.loop_triangles) * 3, np.int64); m.loop_triangles.foreach_get('vertices', q); M = np.array(inv @ e.matrix_world); P.append(p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); F.append(q.reshape(-1, 3) + k); k += len(P[-1]); e.to_mesh_clear()
    return np.concatenate(P), np.concatenate(F)


def both(a, b): return np.concatenate((a[0], b[0])), np.concatenate((a[1], b[1] + len(a[0])))


def sweep(r, obs, step, aim=None, skip=()):
    S = bpy.context.scene; tracks = [t for o in obs if o.animation_data for t in o.animation_data.nla_tracks]; clips = sorted({t.name for t in tracks if t.name not in skip}) or ['']; out = None
    for c in clips:
        end = 1
        for t in tracks:
            t.mute = t.name != c
            if t.name == c: end = max(end, int(t.strips[0].frame_end))
        P, F, k = [], [], 0
        for f in range(1, end + 1, step):
            S.frame_set(f)
            for a in (range(0, 360, 30) if aim else (0,)):
                if aim: aim.rotation_euler.z = radians(a); bpy.context.view_layer.update()
                p, q = tris(obs, r.matrix_world.inverted()); P.append(p); F.append(q + k); k += len(p)
        q = thin(np.concatenate(P), np.concatenate(F)); out = thin(*both(out, q)) if out else q
    return out


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(path) as (a, b): b.objects = a.objects
    for o in b.objects:
        if o: bpy.context.scene.collection.objects.link(o); o.hide_viewport = False; o.hide_set(False)
    bpy.context.view_layer.update()


def save(n, q, kind='part'): np.savez_compressed(W + '%s_%s.npz' % (kind, n), v=q[0].astype(np.float32), f=q[1].astype(np.int32)); print('RESULT', kind, n, ' '.join('%s %.2f..%.2f' % (c, q[0][:, i].min(), q[0][:, i].max()) for i, c in enumerate('xyz')), len(q[1]), flush=True)


def weapon(path, names):
    load(ART + '/' + path); kids = lambda r: [r] + [o for o in r.children_recursive if not any(k in o.name for k in SKIP)]
    for n in names:
        Q = L['PARTS'].get(n, dict(root=n, step=3)); r = bpy.data.objects[Q['root']]; q = sweep(r, kids(r), Q.get('step', 4), bpy.data.objects.get(Q.get('aim', '')), Q.get('skip', ()))
        if Q.get('copies'):
            one, q = q, None
            for (x, y, z), a in Q['copies']: c, s = cos(radians(a)), sin(radians(a)); w = one[0] @ np.array(((c, s, 0), (-s, c, 0), (0, 0, 1))) + (x, y, z); q = both(q, (w, one[1])) if q else (w, one[1])
        if Q.get('root2'): r = bpy.data.objects[Q['root2']]; w = sweep(r, kids(r)[1:], 4); q = both(q, (w[0] + np.array(Q['shift2']), w[1]))
        save(n, q)


def driver(d):
    path = ART + '/drivers/%s/%s.blend' % (d, d); load(path)
    with bpy.data.libraries.load(path) as (a, b): b.actions = [n for n in a.actions if 'Seated' in n or n.endswith('Drive')]
    S = bpy.context.scene; rig = next(o for o in S.objects if o.type == 'ARMATURE'); sk = [o for o in S.objects if o.type == 'MESH' and o.find_armature() == rig]; rig.animation_data.use_nla = False; P, F, k = [], [], 0
    for act in b.actions:
        rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
        for f in range(1, int(act.frame_range[1]) + 1, 6): S.frame_set(f); p, q = tris(sk, rig.matrix_world.inverted()); P.append(p); F.append(q + k); k += len(p)
    save(d, thin(np.concatenate(P), np.concatenate(F), .02), 'driver')


LAST = {'last-weapons/%s.blend' % f: n for f, n in {'sunscreen-slick': ['Coffin'], 'lightning-link': ['Cat'], 'ghost-cars': ['IroningBoard'], 'roof-tower': ['BabySeat']}.items()}
if __name__ == '__main__':
    a = [int(q) for q in sys.argv[1:] if q != '--'] or [0, 1]; jobs = [(weapon, p, n) for p, n in {**L['FILES'], **LAST}.items()] + [(weapon, p + '.blend', [n]) for n, p in NEW.items()] + [(driver, d) for d in sorted(os.listdir(ART + '/drivers')) if os.path.exists(ART + '/drivers/%s/%s.blend' % (d, d))]
    for i, (f, *q) in enumerate(jobs):
        if i % a[1] == a[0] and not (f is weapon and all(os.path.exists(W + 'part_%s.npz' % n) for n in q[1])) and not (f is driver and os.path.exists(W + 'driver_%s.npz' % q[0])): f(*q)
