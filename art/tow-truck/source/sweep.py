"""Measures what the truck must leave room for: every weapon part through all its clips, and all ten drivers through both cockpit clips. Saves to ../work/sweeps."""
import sys, os, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
P = {}; exec(open(ART + '/more-weapons/source/place_list.py').read(), P); PARTS, FILES = P['PARTS'], P['FILES']; MEM = ROOT + '/work/sweeps'; os.makedirs(MEM, exist_ok=True)
DRIVERS = ('nana-nitro', 'captain-crumbs', 'big-tuna', 'dj-coconut', 'pinchy', 'professor-puddle', 'tina-torque', 'lucky-lou', 'sir-floats', 'kevin-the-intern')
ARMS = ('RoofArms', 'BumperArms', 'HitchArms'); box = lambda v: ' '.join('%s %.2f..%.2f' % (c, min(p[i] for p in v), max(p[i] for p in v)) for i, c in enumerate('xyz'))


def clean():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)


def tris(obs, inv):
    dg = bpy.context.evaluated_depsgraph_get(); v, f = [], []
    for o in obs:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); m = e.to_mesh(); M = inv @ e.matrix_world; k = len(v); v += [tuple(M @ p.co) for p in m.vertices]; f += [[k + i for i in p.vertices] for p in m.polygons]; e.to_mesh_clear()
    return v, f


def sweep(root, obs, step, aim=None, skip=()):
    S = bpy.context.scene; clips = sorted({t.name for o in obs if o.animation_data for t in o.animation_data.nla_tracks if t.name not in skip}) or ['']; V_, F_ = [], []
    for c in clips:
        end = 1
        for o in obs:
            if o.animation_data:
                for t in o.animation_data.nla_tracks:
                    t.mute = t.name != c
                    if t.name == c: end = max(end, int(t.strips[0].frame_end))
        for f in range(1, end + 1, step):
            S.frame_set(f)
            for a in (range(0, 360, 30) if aim else (0,)):
                if aim: aim.rotation_euler.z = radians(a); bpy.context.view_layer.update()
                v, g = tris(obs, root.matrix_world.inverted()); k = len(V_); V_ += v; F_ += [[k + i for i in x] for x in g]
    return V_, F_


def driver(d):
    """The skinned mesh of a driver in every frame of both cockpit clips, seat at the origin."""
    S = bpy.context.scene
    with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if 'Seated' in n or n.endswith('Drive')]
    for o in y.objects: S.collection.objects.link(o)
    rig = next(o for o in y.objects if o.type == 'ARMATURE'); sk = next(o for o in y.objects if o.type == 'MESH' and o.find_armature() == rig); rig.animation_data.use_nla = False; rig.location = (0, 0, 0); V_ = []
    for act in y.actions:
        rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
        for f in range(1, int(act.frame_range[1]) + 1, 3 if act.frame_range[1] > 3 else 1): S.frame_set(f); V_.append(tris([sk], Matrix())[0])
    return V_, [p.vertices[:] for p in sk.data.polygons]


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; reset(); S = bpy.context.scene
    for path, names in FILES.items():
        if a and not set(a) & set(names): continue
        with bpy.data.libraries.load(ART + '/' + path) as (x, y): y.objects = x.objects
        for o in y.objects: S.collection.objects.link(o)
        bpy.context.view_layer.update()
        for n in names:
            Q = PARTS[n]; r = bpy.data.objects[Q['root']]; obs = [r] + [o for o in r.children_recursive if not any(k in o.name for k in (*ARMS, 'Beam', '_LOD'))]
            v, f = sweep(r, obs, Q.get('step', 4), bpy.data.objects.get(Q.get('aim', '')), Q.get('skip', ()))
            if Q.get('root2'): r2 = bpy.data.objects[Q['root2']]; pickle.dump(sweep(r2, list(r2.children_recursive), 4), open(MEM + '/%s_R.pickle' % n, 'wb'))
            pickle.dump((v, f), open(MEM + '/%s.pickle' % n, 'wb')); S.frame_set(1); print('RESULT', n, box(v), 'faces', len(f), '| arms', [o.name for o in r.children_recursive if any(k in o.name for k in ARMS)], flush=True)
        clean()
    if not a or 'drivers' in a:
        for d in DRIVERS: v, f = driver(d); pickle.dump((v, f), open(MEM + '/driver-%s.pickle' % d, 'wb')); print('RESULT', d, len(v), 'frames', box([p for q in v for p in q]), flush=True); clean()
        with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (x, y): y.objects = ['Flight deck', 'Cage', 'Wheel_FL', 'Wheel_RL', 'Tub and rails', 'Motor | Flat four', 'Transom']
        for o in y.objects: S.collection.objects.link(o)
        bpy.context.view_layer.update()
        for o in y.objects: print('RESULT buggy', o.name, box(tris([o], Matrix())[0]))
