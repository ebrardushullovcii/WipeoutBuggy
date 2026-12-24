"""The space that every weapon part needs, through all its clips, as small cubes of 2 cm. The aerial has to stay clear of all of it.

python space.py part ...    -> ../work/space/<part>.npz    (no names: all 41 and the two extra babies)
python space.py duck        -> ../work/space/duck.npz, the Golden Duck on its throne
python space.py car <car>   -> ../work/space/car-<car>.npz with the body, everything that moves and all ten drivers
Reads the finished models of the other folders and changes nothing there."""
import json, os, sys, time, types
import bpy
import numpy as np
from math import radians
from mathutils import Matrix
SRC = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(SRC)); W = os.path.dirname(SRC) + '/work/space/'; os.makedirs(W, exist_ok=True); sys.dont_write_bytecode = True
PLACES = ART + '/car-places/source/'; sys.path.insert(0, PLACES); from parts import PARTS, NEW
CELL = .02
_p = {}; exec(open(ART + '/more-weapons/source/place_list.py').read(), _p)
FILE = {n: f for f, q in _p['FILES'].items() for n in q}; FILE.update({n: f + '.blend' for n, f in NEW.items()}); FILE.update({'Coffin': 'last-weapons/sunscreen-slick.blend', 'Cat': 'last-weapons/lightning-link.blend', 'IroningBoard': 'last-weapons/ghost-cars.blend', 'BabySeat': 'last-weapons/roof-tower.blend', 'TowerBabies': 'tower-babies/tower-babies.blend'})
LEAVE = ('RoofArms', 'BumperArms', 'HitchArms', 'Beam', '_LOD1', '_LOD2')


def cells(P, F):
    """Every cube that the triangles touch, from points on them no more than one cube apart."""
    t = P[F]; e = np.max([np.linalg.norm(t[:, i] - t[:, i - 1], axis=1) for i in range(3)], 0); n = np.maximum(1, np.ceil(e / (CELL * .8))).astype(int); out = []
    for k in np.unique(np.minimum(n, 200)):
        q = t[np.minimum(n, 200) == k]; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing='ij'); m = i + j <= k; a, b = i[m] / k, j[m] / k
        for s in range(0, len(q), max(1, 4000000 // len(a))): g = q[s:s + max(1, 4000000 // len(a))]; out.append(np.unique(np.floor((g[:, None, 0] * (1 - a - b)[:, None] + g[:, None, 1] * a[:, None] + g[:, None, 2] * b[:, None]).reshape(-1, 3) / CELL).astype(np.int32), axis=0))
    return np.unique(np.concatenate(out), axis=0)


def mesh(obs, inv):
    dg = bpy.context.evaluated_depsgraph_get(); P, F, k = [], [], 0
    for o in obs:
        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); p = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', p); q = np.empty(len(m.loop_triangles) * 3, np.int64); m.loop_triangles.foreach_get('vertices', q); M = np.array(inv @ e.matrix_world); P.append(p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); F.append(q.reshape(-1, 3) + k); k += len(P[-1]); e.to_mesh_clear()
    return np.concatenate(P), np.concatenate(F)


def sweep(root, skip=(), aim=None, frames=26):
    S = bpy.context.scene; tree = [root, *root.children_recursive]; obs = [o for o in tree if o.type == 'MESH' and not any(k in o.name for k in LEAVE)]; act = [o for o in tree if o.animation_data]
    for o in obs: o.hide_viewport = False; o.hide_set(False)
    clips = sorted({t.name for o in act for t in o.animation_data.nla_tracks if t.name not in skip}) or ['']; C = None
    for c in clips:
        end = 1
        for o in act:
            for t in o.animation_data.nla_tracks:
                t.mute = t.name != c
                if t.name == c: end = max(end, int(t.strips[0].frame_end))
        for f in range(1, end + 1, max(2, end // frames)):
            S.frame_set(f)
            for a in (range(0, 360, 30) if aim else (0,)):
                if aim: aim.rotation_euler.z = radians(a); bpy.context.view_layer.update()
                q = cells(*mesh(obs, root.matrix_world.inverted())); C = q if C is None else np.unique(np.concatenate((C, q)), axis=0)
    return C, clips


def part(n):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    with bpy.data.libraries.load(ART + '/' + FILE[n]) as (a, b): b.objects = a.objects
    for o in b.objects:
        if o and o.name not in S.collection.objects: S.collection.objects.link(o)
    bpy.context.view_layer.update(); O = bpy.data.objects
    if n == 'TowerBabies': C = np.concatenate([sweep(O[k])[0] for k in ('Baby_Glare_Rig', 'Baby_Gurgle_Rig')]); np.savez_compressed(W + n, a=np.unique(C, axis=0)); print('RESULT', n, len(C), flush=True); return
    q = _p['PARTS'].get(n, {}); r = O[q.get('root', n)]; aim = O.get(q.get('aim', '-')); A, clips = sweep(r, q.get('skip', ()), aim); d = dict(a=A)
    if q.get('root2'): d['b'] = sweep(O[q['root2']])[0]          # the right one of a pair
    np.savez_compressed(W + n, **d); print('RESULT', n, 'cubes', len(A), 'from', (A.min(0) * CELL).round(2), 'to', (A.max(0) * CELL + CELL).round(2), clips, '%.0f s' % (time.time() - t0), flush=True)


def car(name):
    """The shapes come from car-places/source/cars.py, which also swings the wheels, the steering, the doors and the crane."""
    if name == 'racks':
        bpy.ops.wm.open_mainfile(filepath=ART + '/car-places/motorcycle-racks.blend'); d = {}
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.name.startswith('Rack_'): d[o.name] = cells(*mesh([o], Matrix.Identity(4)))
        np.savez_compressed(W + 'racks', **d); print('RESULT racks', list(d)); return
    try: import openvdb
    except ImportError: sys.modules['openvdb'] = types.ModuleType('openvdb')
    t = open(PLACES + 'cars.py', encoding='utf8').read(); a = "W = ROOT + '/work/'"; assert a in t; keep = sys.argv; sys.argv = ['x', '--', name]
    for f in ('monster-truck', 'ice-cream-truck', 'tow-truck'): os.makedirs(ART + '/%s/work' % f, exist_ok=True)
    exec(compile(t.replace(a, 'W = %r' % W), PLACES + 'cars.py', 'exec'), {'__file__': PLACES + 'cars.py', '__name__': '__main__'}); sys.argv = keep
    z = np.load(W + 'car_%s.npz' % name); np.savez_compressed(W + 'car-' + name, **{k[:-2]: cells(z[k].astype(float), z[k[:-1] + 'f']) for k in z.files if k.endswith('|v')}); print('RESULT car', name)


def duck():
    bpy.ops.wm.open_mainfile(filepath=ART + '/finds/golden-duck.blend'); O = bpy.data.objects
    np.savez_compressed(W + 'duck', throne=sweep(O['Throne'])[0], duck=sweep(O['Duck'], ('Leap', 'Swim'))[0]); print('RESULT duck')


A = sys.argv[1:]
if A == ['duck']: duck()
elif A and A[0] == 'car': car(A[1])
else:
    for n in A or [*PARTS, 'TowerBabies']: part(n)
