"""Places for all 41 weapon parts on the swan, on racks, 0.62 times as big, like on the motorcycle. The judging is the one of ../../car-places (fit.py, sets.c), only the car is new.
python3 places.py shapes <file>    the swan with everything that moves, the racks and all ten drivers -> work/places/
python3 places.py look k n         looks for places for every n-th part, starting with k (several can run side by side)
python3 places.py fit              judges all places and tries every set of six
python3 places.py write            -> ../places.json
Needs work/places/part_<name>.npz, made by car-places/source/shapes.py, and for shapes the drivers from ../../drivers."""
import bpy, sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); ART = os.path.dirname(ROOT); PLACES = ART + '/car-places/source'; W = ROOT + '/work/places/'; os.makedirs(W, exist_ok=True); what = sys.argv[1]; SIZE = .62; H = .30
TRAYS = {'Roof': (0, 1.16, 2.33), 'Perch': (0, 1.96, 2.02), 'Seat': (.30, .24, 1.02), 'Nose': (0, -2.86, .56), 'Nose_L': (-.74, -2.62, .56), 'Nose_R': (.74, -2.62, .56), 'Cheek_L': (-.74, -1.36, 1.24), 'Cheek_R': (.74, -1.36, 1.24), 'Hip_L': (-.98, 1.76, 1.24), 'Hip_R': (.98, 1.76, 1.24), 'Stern_L': (-.74, 2.60, .66), 'Stern_R': (.74, 2.60, .66)}
SAY = {'Roof': 'Roof rack', 'Perch': 'Shelf above the tail', 'Seat': 'Passenger seat', 'Nose': 'In front of the bow', 'Nose_L': 'Bow, one side', 'Nose_R': 'Bow, other side', 'Cheek_L': 'Beside the neck, one side', 'Cheek_R': 'Beside the neck, other side', 'Hip_L': 'Beside the tail, one side', 'Hip_R': 'Beside the tail, other side', 'Stern_L': 'Behind the stern, one side', 'Stern_R': 'Behind the stern, other side'}
SAY = {k: v.replace('one side', 'right').replace('other side', 'left') for k, v in SAY.items()}          # the driver's own right is at -X


def shapes(path):
    from load import P, V, T, load, raw, pose, takeoff, WINGS, RANGE, UP, DN, LOCK, C, tri_count, bpy, reset, paints
    import numpy as np
    from racks import RACKS, rack
    from mathutils.bvhtree import BVHTree
    assert {k: tuple(v[0]) for k, v in RACKS.items()} == TRAYS, 'racks.py and places.py disagree'
    O = load(path); G = raw(O); OUT = {}; F = {n: np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]) for n, (v, f) in G.items()}; VV = {n: np.array([p[:] for p in v]) for n, (v, f) in G.items()}
    def thin(p, f, c):
        t = p[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); k = np.column_stack((np.round(t.mean(1) / c).astype(int), np.abs(n).argmax(1), np.linalg.norm(n, axis=1) > .0015)); _, i = np.unique(k, axis=0, return_index=True); u, inv = np.unique(f[np.sort(i)], return_inverse=True); return p[u].astype(np.float32), inv.reshape(-1, 3).astype(np.int32)
    def now(names): k = 0; A, B = [], []; [(A.append(VV[n] @ np.array(O[n].matrix_world)[:3, :3].T + np.array(O[n].matrix_world)[:3, 3]), B.append(F[n] + k), k := k + len(VV[n])) for n in names]; return np.concatenate(A), np.concatenate(B)
    def sweep(name, names, poses, c=.02):
        A, B, k = [], [], 0
        for q in poses: pose(O, **q); p, f = now(names); p, f = thin(p, f, c); A.append(p); B.append(f + k); k += len(p)
        OUT[name] = thin(np.concatenate(A), np.concatenate(B), c); print('RESULT', name, [(round(float(OUT[name][0][:, i].min()), 2), round(float(OUT[name][0][:, i].max()), 2)) for i in range(3)], len(OUT[name][1]), flush=True)
    sweep('body boat', ['Body', 'Cockpit', 'Pedals'], [{}], .01); sweep('moving wheels', [n for n in O if n.startswith(('Wheel', 'Caliper'))], [dict(lift=(l,) * 4, steer=s * LOCK) for l in (-DN, 0, UP) for s in (-1, -.5, 0, .5, 1)])
    sweep('moving wings', ['Wing_L', 'Wing_R', 'WingTip_L', 'WingTip_R'], [dict(out=(a,) * 2, flat=(b,) * 2, flap=(c_,) * 2, bend=(d,) * 2) for a, b, c_, d in WINGS] + [takeoff(i / 60) for i in range(61)])
    lo, hi = RANGE['neck']; q = [{}] + [dict(neck=[((hi if k & 1 else lo)[j][0], (hi if k & 2 else lo)[j][1]) for j in range(3)], beak=RANGE['beak']) for k in range(4)] + [dict(neck=((0, y), (0, y), (0, y)), beak=20) for y in (-9, 9)] + [dict(neck=((x, 0), (x, 0), (x, 0)), beak=20) for x in (-16, 16)] + [takeoff(i / 30) for i in range(31)]
    sweep('moving neck', ['Neck_1', 'Neck_2', 'Neck_3', 'Beak', 'Crown', 'Lid_L', 'Lid_R'], q); a, b = RANGE['tail']; sweep('moving tail', ['Tail'], [dict(tail=(x, y)) for x in (-a, -a / 2, 0, a / 2, a) for y in (0, b / 2, b)]); s = RANGE['sign']; sweep('moving sign and rope', ['Sign', 'Rope'], [dict(sign=(x * s, 0), rope=x * 10) for x in (-1, 0, 1)])
    pose(O); body = BVHTree.FromPolygons([O['Body'].matrix_world @ p for p in G['Body'][0]], G['Body'][1])
    if not P: paints()
    for k in RACKS:
        o = rack(k, body); o.data.calc_loop_triangles(); np.savez_compressed(W + 'rack_%s.npz' % k, v=np.array([v.co[:] for v in o.data.vertices], np.float32), f=np.array([t.vertices[:] for t in o.data.loop_triangles], np.int32)); print('RESULT rack', k, len(o.data.loop_triangles))
    for d in ('nana-nitro', 'captain-crumbs', 'big-tuna', 'dj-coconut', 'kevin-the-intern', 'lucky-lou', 'professor-puddle', 'sir-floats', 'tina-torque', 'pinchy'):
        with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if n.endswith('Drive')]
        for o in y.objects: bpy.context.scene.collection.objects.link(o)
        rig = next(o for o in y.objects if o.type == 'ARMATURE'); sk = next(o for o in y.objects if o.type == 'MESH' and o.find_armature() == rig); rig.animation_data.use_nla = False; rig.location = C; A, B, k = [], [], 0; sk.data.calc_loop_triangles(); f0 = np.array([t.vertices[:] for t in sk.data.loop_triangles])
        for act in y.actions:
            rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
            for f in range(1, int(act.frame_range[1]) + 1, 6): bpy.context.scene.frame_set(f); e = sk.evaluated_get(bpy.context.evaluated_depsgraph_get()); p = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get('co', p); M = np.array(e.matrix_world); p, q = thin(p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], f0, .02); A.append(p); B.append(q + k); k += len(p)
        OUT['driver ' + d] = thin(np.concatenate(A), np.concatenate(B), .02); print('RESULT driver', d, len(OUT['driver ' + d][1]), flush=True)
        for o in y.objects: bpy.data.objects.remove(o)
    np.savez_compressed(W + 'car_swan-boat.npz', **{'%s|%s' % (n, k): x for n, q in OUT.items() for k, x in zip('vf', q)})


def spots():
    sys.path.insert(0, PLACES); import spots, parts; r = range; A = lambda xs, ys, zs: [((x, y, z), 0) for z in zs for x in xs for y in ys]
    OWN = ('WaveTaps', 'SawFish', 'Ant_L', 'TsunamiFlippers', 'PinballMachine'); flat = {SAY[k]: (p, 0 if k.startswith(('Nose', 'Cheek')) else 180) for k, p in TRAYS.items()}; rk = {SAY[k]: (k,) for k in TRAYS}; rk.update({'Roof rack, whole': ('Roof',), 'In front of the bow, whole': ('Nose',), 'Shelf above the tail, whole': ('Perch',)})
    x, y, z = (.72 + .08 + .068, 1.32, .26); lx, ly, lz = .70, -2.15, .955
    spots.CARS['swan-boat'] = dict(list=None, size=SIZE, reach=.15, eye=(-.33, .20, 1.86), cam=(0, 6.6, 3.45), hubs=[((s * x, w * y, z), 0 if s > 0 else 180) for w in (-1, 1) for s in (1, -1)], rides={'SawFish': 'wheels'}, look=tuple(n for n in parts.PARTS if n not in OWN), flat=flat, rack=rk, special={
        'WaveTaps': [('Both sides of the bow', A((.98, 1.02, 1.06), (-1.35, -1.25, -1.45, -1.15), (.83, .87, .92))), ('Both sides of the stern', A((.96, 1.0, 1.05), (1.55, 1.65, 1.45, 1.8), (.80, .86, .92, .74)))], 'SawFish': [('All four wheels', [((0, 0, 0), 0)])], 'Ant_L': [('Both headlights', A((lx, lx + .02), (ly, ly - .04, ly - .08, ly - .12), (lz, lz + .05, lz + .1, lz + .15)))],
        'TsunamiFlippers': [('Both sides of the bow', A((.30, .36, .24, .42), (-1.45, -1.6, -1.3, -1.75), (.35, .45, .55, .25))), ('Both sides of the stern', A((.24, .30, .36, .42, .5), (1.75, 1.6, 1.9, 2.0), (.30, .45, .60, .75)))],
        'PinballMachine': [('Roof rack, whole', A((0,), (1.16, 1.25, 1.35, 1.05), (2.38, 2.42, 2.48, 2.55))), ('Shelf above the tail, whole', A((0,), (2.0, 2.1, 2.2, 2.3), (2.06, 2.12))), ('In front of the bow, whole', A((0,), (-3.0, -3.1, -3.2), (.60, .64)))]}); return spots


def fit(stop=None, pick=None):
    """Runs car-places/source/fit.py with our folder for its working files."""
    s = spots(); Q = s.CARS['swan-boat']; t = open(PLACES + '/fit.py', encoding='utf8').read(); a = "W = ROOT + '/work/'"; assert a in t; t = t.replace(a, 'W = %r' % W).replace("print('RESULT %-15s' % n", "print('RESULT %-15s' % n", 1)
    if pick: Q['look'] = Q['look'][pick[0]::pick[1]]; Q['special'] = {}; b = "json.dump(FOUND, open(W + 'found_%s.json' % car, 'w'))"; assert b in t; t = t[:t.index(b)] + "json.dump(FOUND, open(W + 'found_swan-boat_%d.json', 'w')); print('RESULT looked %%.0f s' %% (time.time() - T0))\n" % pick[0]
    else: got = {}; [got.update(json.load(open(W + f))) for f in sorted(os.listdir(W)) if f.startswith('found_swan-boat_')]; json.dump(got, open(W + 'found_swan-boat.json', 'w'))
    if not os.path.exists(W + 'sets'): subprocess.run(['cc', '-O2', '-o', W + 'sets', PLACES + '/sets.c'], check=True)
    sys.argv = ['fit.py', '--', 'swan-boat']; exec(compile(t, PLACES + '/fit.py', 'exec'), {'__file__': PLACES + '/fit.py', '__name__': 'fit'})


def write():
    s = spots(); from parts import PARTS, gone
    Q = s.CARS['swan-boat']; d = json.load(open(W + 'fit_swan-boat.json')); assert not d['fails'], d['fails'][:3]; P = d['places']; assert all(P[n] for n in PARTS), [n for n in PARTS if not P[n]]
    note = 'Blender axes, swan boat space, metres and degrees about Z. Use the first place that is not blocked by a part already on the car. If that fails, move the others: there is always an answer for any six weapons. Made by swan-boat/source/places.py. The parts are drawn 0.62 times as big here. needs: these racks from swan-boat.blend have to be shown while a part stands there.'
    parts = {n: {'weapon': PARTS[n][0], 'replaces': list(gone(n)), 'places': [dict({'name': p['name'], 'at': [round(x, 3) for x in p['at']], 'turn_z': p['turn'], 'blocked_by': ['%s %d' % (b.split('|')[0], int(b.split('|')[1]) + 1) for b in p['blocked']]}, **({'needs': p['racks']} if p.get('racks') else {})) for p in P[n]]} for n in PARTS}
    parts['SawFish']['each'] = [{'at': [round(x, 3) for x in h], 'turn_z': a} for h, a in Q['hubs']]
    for n in ('Ant_L', 'WaveTaps'): x, y, z = parts[n]['places'][0]['at']; parts[n]['each'] = [{'at': [s * x, y, z], 'turn_z': 0} for s in (1, -1)]
    for n in PARTS:          # both sides have to know: the game only asks the part that is placed later
        for i, p in enumerate(parts[n]['places']):
            for b in p['blocked_by']: m, j = b.rsplit(' ', 1); assert '%s %d' % (n, i + 1) in parts[m]['places'][int(j) - 1]['blocked_by'], (n, i, b)
    json.dump({'note': note, 'parts': parts}, open(ROOT + '/places.json', 'w'), indent=1); print('RESULT', sum(len(q['places']) for q in parts.values()), 'places')


if what == 'shapes': sys.path.insert(0, HERE); shapes(sys.argv[2])
if what == 'look': fit(pick=(int(sys.argv[2]), int(sys.argv[3])))
if what == 'fit': fit()
if what == 'write': write()
