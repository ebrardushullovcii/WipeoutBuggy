"""One car as four shapes: body (what parts stand on), moving (wheels, bumper, crane ...), and all ten drivers in their driving loops. cars.py <car> -> ../work/car_<car>.npz
The trucks come from their own tests in places.py and fit.py, up to the point where they place weapons."""
import bpy, os, pickle, sys
import numpy as np
from math import radians, sin, cos, pi
from mathutils import Matrix, Vector
SRC = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SRC); sys.dont_write_bytecode = True
ROOT = os.path.dirname(SRC); ART = os.path.dirname(ROOT); W = ROOT + '/work/'; car = sys.argv[sys.argv.index('--') + 1]
def thin(P, F, cell=.02):
    t = P[F]; c = np.round(t.mean(1) / cell).astype(int); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); k = np.column_stack((c, np.abs(n).argmax(1), np.linalg.norm(n, axis=1) > .0015)); _, i = np.unique(k, axis=0, return_index=True); F = F[np.sort(i)]; u, inv = np.unique(F, return_inverse=True); return P[u].astype(np.float32), inv.reshape(-1, 3).astype(np.int32)
def fan(f): return np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)], np.int64)
OUT = {}
def add(name, v, f):
    v, f = thin(np.asarray([tuple(p) for p in v] if not isinstance(v, np.ndarray) else v, float), f if isinstance(f, np.ndarray) else fan(f), .01 if name.startswith('body') else .02); OUT[name] = v, f
def mesh(obs):
    dg = bpy.context.evaluated_depsgraph_get(); P, F, k = [], [], 0
    for o in obs:
        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); p = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', p); q = np.empty(len(m.loop_triangles) * 3, np.int64); m.loop_triangles.foreach_get('vertices', q); M = np.array(e.matrix_world); P.append(p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); F.append(q.reshape(-1, 3) + k); k += len(P[-1]); e.to_mesh_clear()
    return np.concatenate(P), np.concatenate(F)
def seated(C):
    for d, (v, f) in pickle.load(open(ART + '/monster-truck/work/drivers.pickle', 'rb')).items(): add('driver ' + d, np.array(v) + np.array(C), f)
def other(path, stop, change=()):
    """Runs the first part of a car's own test."""
    t = open(path, encoding='utf8').read(); t = t[:t.index(stop)]
    for a, b in change: assert a in t, a; t = t.replace(a, b)
    sys.path.insert(0, os.path.dirname(path)); keep = sys.argv; sys.argv = ['x', '--'] + (['tow-truck.blend'] if 'tow' in path else []); g = {'__file__': path, '__name__': 'test'}; exec(compile(t, path, 'exec'), g); sys.argv = keep; return g


if car in ('monster-truck', 'ice-cream-truck'):
    g = other(ART + '/%s/source/places.py' % car, 'NODE = {}')
    for n, q in g['CAR'].items(): add(('moving ' if n.startswith('MOVING') else 'driver ' if n.startswith('DRIVER') else 'body ') + n.split(' ', 1)[-1], q.v, q.f)
elif car == 'tow-truck':
    g = other(ART + '/tow-truck/source/fit.py', 'for q in os.listdir(MEM)', [('\n\n\ndef near(', '\n\n\ndef node(v, f, step=0): return [tuple(p) for p in v], [tuple(q) for q in f]\n\n\ndef near(')])
    for n, q in g['CAR'].items(): add('body ' + n, *q)
    for n, q in g['MOVE'].items(): add('moving ' + n, *q)
    seated(g['C'])
elif car == 'hero-buggy':
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    c = b.collections[0]; S.collection.children.link(c); bpy.context.view_layer.update(); obs = [o for o in c.all_objects if o.type == 'MESH']; wheel = [o for o in obs if o.name.startswith(('Wheel', 'Caliper'))]; add('body car', *mesh([o for o in obs if o not in wheel])); add('moving wheels', *mesh(wheel)); seated((0, 0, 0))
elif car == 'motorcycle':
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    with bpy.data.libraries.load(ART + '/motorcycle/motorcycle.blend') as (a, b): b.objects = a.objects
    for o in b.objects:
        if o: S.collection.objects.link(o)
    bpy.context.view_layer.update(); O = {o.name: o for o in b.objects if o}; under = lambda n: [o for o in [O[n], *O[n].children_recursive] if o.type == 'MESH']; steer = under('Steer'); swing = under('Swingarm')
    add('body bike', *mesh([o for o in O.values() if o.type == 'MESH' and o not in steer and o not in swing])); ax = Vector((0, .445, .896)).normalized(); at = Vector((0, -.66029, 1.06381)); P, F = mesh(steer); V_, F_, k = [], [], 0
    for a in (-32, -16, 0, 16, 32): R = np.array(Matrix.Rotation(radians(a), 3, ax)); V_.append((P - np.array(at)) @ R.T + np.array(at)); F_.append(F + k); k += len(P)
    add('moving fork and bars', np.concatenate(V_), np.concatenate(F_)); P, F = mesh(swing); V_, F_, k = [], [], 0; at = np.array((0, .178, .548))
    for a in (-9, 0, 9): R = np.array(Matrix.Rotation(radians(a), 3, 'X')); V_.append((P - at) @ R.T + at); F_.append(F + k); k += len(P)
    add('moving rear wheel', np.concatenate(V_), np.concatenate(F_)); acts = {}
    for f in ('motorcycle', 'motorcycle-riders'):
        with bpy.data.libraries.load(ART + '/%s/riding-actions.blend' % f) as (a, b): b.actions = [n for n in a.actions if n.endswith('_Ride')]
        acts.update({x.name.split('_')[0]: x for x in b.actions})
    WHO = {'Nana': 'nana-nitro', 'Crumbs': 'captain-crumbs', 'Tuna': 'big-tuna', 'Coconut': 'dj-coconut', 'Kevin': 'kevin-the-intern', 'Lou': 'lucky-lou', 'Puddle': 'professor-puddle', 'Floats': 'sir-floats', 'Torque': 'tina-torque', 'Pinchy': 'pinchy'}
    for nick, d in WHO.items():
        with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (a, b): b.objects = a.objects
        for o in b.objects: S.collection.objects.link(o)
        rig = next(o for o in b.objects if o.type == 'ARMATURE'); sk = [o for o in b.objects if o.type == 'MESH' and o.find_armature() == rig]; rig.animation_data.use_nla = False; rig.animation_data.action = acts[nick]; rig.animation_data.action_slot = acts[nick].slots[0]; V_, F_, k = [], [], 0
        for fr in range(1, 49, 6): S.frame_set(fr); P, F = mesh(sk); V_.append(P); F_.append(F + k); k += len(P)
        add('driver ' + d, np.concatenate(V_), np.concatenate(F_))
        for o in b.objects: o.hide_viewport = True
elif car == 'shopping-cart':
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    with bpy.data.libraries.load(ART + '/finds/shopping-cart.blend') as (a, b): b.objects = [n for n in a.objects if 'LOD' not in n]
    O = {o.name: o for o in b.objects if o}; [S.collection.objects.link(o) for o in O.values()]; bpy.context.view_layer.update()
    for n in ('Body', 'Cockpit', 'Engine', 'Face', 'Handle', 'Flyer', 'Shopping'): add('body ' + n, *mesh([O[n]]))
    V_, F_, k = [], [], 0
    for e in ('FL', 'FR', 'RL', 'RR'):
        P, F = mesh([O['Wheel_' + e], O['Fork_' + e]]); at = np.array(O['Fork_' + e].matrix_world.translation)
        for st in ((-25, 0, 25) if e[0] == 'F' else (-12, 0, 12)):
            for up in (-.10, 0, .12): R = np.array(Matrix.Rotation(radians(st), 3, 'Z')); V_.append((P - at) @ R.T + at + (0, 0, up)); F_.append(F + k); k += len(P)
    add('moving wheels', np.concatenate(V_), np.concatenate(F_)); seated((0, .10, .62))
    for n, o in O.items():
        if n.startswith('Rack_'): P, F = mesh([o]); np.savez_compressed(W + 'rack_%s.npz' % ('Cart_' + n[5:]), v=P.astype(np.float32), f=F.astype(np.int32))
dr = [n for n in OUT if n.startswith('driver')]; assert len(dr) == 10, dr
for n, (v, f) in OUT.items(): print('RESULT', car, n, ' '.join('%s %.2f..%.2f' % (c, v[:, i].min(), v[:, i].max()) for i, c in enumerate('xyz')), len(f))
np.savez_compressed(W + 'car_%s.npz' % car, **{'%s|%s' % (n, k): x for n, q in OUT.items() for k, x in zip('vf', q)}); print('RESULT saved', car)
