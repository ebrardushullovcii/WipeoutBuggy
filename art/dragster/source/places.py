"""Finds a place for every weapon on the dragster and tries every set of six. It runs the test from art/car-places on this car without changing anything there.
places.py car|look k n|fit|write|play. car measures the car from work/draft.blend, look needs that and sweep.py and searches the k-th of n shares, fit tries all sets, write makes ../places.json, play picks random sets like the game does."""
import json, os, random, subprocess, sys
import numpy as np
SRC = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SRC); ART = os.path.dirname(ROOT); W = ROOT + '/work/'; CP = ART + '/car-places/source/'; what = sys.argv[1]; sys.dont_write_bytecode = True
s2 = (1, -1); SD = {1: ('left', '_L'), -1: ('right', '_R')}
grid = lambda xs, ys, zs: [((x, y, z), 0) for x in xs for y in ys for z in zs]


def config():
    sys.path.insert(0, SRC); from dragster import RACK, FY, FX, FR, RY, RX, RR
    at = lambda k, s=1: (s * round(RACK[k][0].x, 3), round(RACK[k][0].y, 3), round(RACK[k][0].z, 3)); flat = {'Nose': (at('Nose'), 180), 'Cowl': (at('Cowl'), 180)}; rack = {'Nose': ('Nose',), 'Cowl': ('Cowl',), 'Whole left side': ('Front_L', 'Side_L'), 'Whole right side': ('Front_R', 'Side_R')}
    for k, n in (('Rear', 'Behind the %s back wheel'), ('Side', 'Next to the driver, %s'), ('Pipe', 'Next to the engine, %s'), ('Front', 'Behind the %s front wheel')):
        for s in s2: q = n % SD[s][0] if '%s' in n else n; flat[q] = (at(k, s), 180); rack[q] = (k + SD[s][1],)
    for s in s2: q = 'Next to the engine, %s, further back' % SD[s][0]; flat[q] = ((s * 1.12, .58, .42), 180); rack[q] = ('Pipe' + SD[s][1],)       # leaves room for the pinball table
    plain = tuple(flat)
    for k, n in (('Side', 'Next to the driver, %s, facing out'), ('Front', 'Behind the %s front wheel, facing out'), ('Pipe', 'Next to the engine, %s, facing out')):
        for s in s2: q = n % SD[s][0]; flat[q] = (at(k, s), s * 90); rack[q] = (k + SD[s][1],)
    sys.path.insert(0, CP); from parts import PARTS; only = {n: plain for n in PARTS if n not in ('Flamingo', 'Coffin', 'Washer', 'RexMortar', 'LaserCat')}        # the long ones save room sideways
    x, y, z = at('Side'); fx, fy, fz = at('Front'); both = lambda k: (k + '_L', k + '_R')
    rack.update({'Both sides of the driver': both('Side'), 'Both sides of the nose': both('Front'), 'Both sides of the engine': both('Pipe'), 'Both back wheels': both('Rear')}); rx, ry, rz = at('Rear'); px, py, pz = at('Pipe')
    tap = lambda a, b, c: grid((a - .16, a - .22, a - .10), (b, b + .05, b - .05, b - .1, b - .15, b - .2, b - .25), (c + .15, c + .19)); flip = lambda a, b, c: grid((a - 1.31, a - 1.25, a - 1.37, a - 1.19), (b, b + .06, b - .06, b + .12, b - .12), (c - .57, c - .53)); wave = [('Both sides of the driver', x, y, z), ('Both sides of the nose', fx, fy, fz), ('Both sides of the engine', px, py, pz), ('Both back wheels', rx, ry, rz)]
    return dict(list=None, size=1, eye=(-.035, -.57, 1.38), cam=(0, 7.2, 3.8), hubs=[((s * a, b, c), 0 if s > 0 else 180) for a, b, c in ((FX + .085, FY, FR), (RX + .26, RY, RR)) for s in s2], flat=flat, rack=rack, only=only, special={
        'SawFish': [('All four hubs', [((0, 0, 0), 0)])], 'Ant_L': [('Both headlights', grid((.27, .30, .24), (-2.95, -2.98, -2.90), (.74, .78, .82, .88)))],
        'WaveTaps': [(n, tap(*q)) for n, *q in wave], 'TsunamiFlippers': [(n, flip(*q) if q[1] < 1 else flip(q[0] + .25, *q[1:])) for n, *q in wave],        # further out at the back, or they hide the road
        'PinballMachine': [('Whole %s side' % SD[s][0], [((s * a, b, z_), 0) for a in (1.25, 1.31, 1.37, 1.43) for b in (-1.21, -1.18, -1.15, -1.12, -1.06) for z_ in (fz + .13, fz + .17)]) for s in s2]})


if what == 'car':
    sys.argv = ['x', 'none']; sys.path.insert(0, SRC); import test as t; from place import *; bpy = t.bpy
    reset(); O = t.load(ROOT + '/work/draft.blend'); OUT = {}

    def thin(P_, F_, c):
        q = P_[F_]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); k = np.column_stack((np.round(q.mean(1) / c).astype(int), np.abs(n).argmax(1), np.linalg.norm(n, axis=1) > .0015)); _, i = np.unique(k, axis=0, return_index=True); u, inv = np.unique(F_[np.sort(i)], return_inverse=True); return P_[u].astype(np.float32), inv.reshape(-1, 3).astype(np.int32)

    def grab(names, poses, c):
        P_, F_, k = [], [], 0
        for kw in poses:
            pose(O, **kw)
            for n in names: v, f = t.shape(O[n]); P_.append(np.array([tuple(p) for p in v])); F_.append(np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]) + k); k += len(v)
        return thin(np.concatenate(P_), np.concatenate(F_), c)
    A = dict(aerial=None); M = [n for n in O if O[n].type == 'MESH']; OUT['body car'] = grab(['Body', 'Cockpit'], [{}], .01)
    OUT['moving wheels'] = grab([n for n in M if n.startswith(('Wheel', 'Caliper', 'Axle', 'Spring', 'Shock', 'Link'))], [dict(lift=l, steer=st, spin=sp) for l in ((-DN,) * 4, (0,) * 4, (UP,) * 4, (UP, -DN, UP, -DN), (-DN, UP, -DN, UP)) for st, sp in ((-LOCK, 0), (0, 9), (LOCK, 18))], .02)
    OUT['moving engine'] = grab(['Engine', 'Blower', 'SunHat'], [dict(shake=(a, b, 0), blower=q, hat=.05 * (q > 20)) for a in (-1.5, 1.5) for b in (-1.5, 1.5) for q in (0, 14, 28)], .02)
    OUT['moving umbrella'] = grab(['Umbrella'], [dict(umbrella=i / 8) for i in range(9)] + [dict(umbrella=1, inside=i / 3) for i in range(1, 4)], .02); m = Mesh(); m.tube([AERIAL, AERIAL + Z * .6], .07, None, 8); OUT['moving aerial'] = np.array([tuple(p) for p in m.v], np.float32), np.array([(i, (i + 1) % 8, 8 + (i + 1) % 8) for i in range(8)] + [(i, 8 + (i + 1) % 8, 8 + i) for i in range(8)], np.int32)
    for q in sorted(os.listdir(W)):
        if q.startswith('driver_'): z = np.load(W + q); OUT['driver ' + q[7:-4]] = (z['v'] + np.array(tuple(C), np.float32), z['f'])
        if q.startswith(('pairs_', 'found_', 'share_')): os.remove(W + q)
    pose(O)
    for n in M:
        if n.startswith('Rack_'): v, f = grab([n], [{}], .001); np.savez_compressed(W + 'rack_%s.npz' % n[5:], v=v, f=f)
    for n, (v, f) in OUT.items(): print('RESULT', n, ' '.join('%s %.2f..%.2f' % (c, v[:, i].min(), v[:, i].max()) for i, c in enumerate('xyz')), len(f))
    np.savez_compressed(W + 'car_dragster.npz', **{'%s|%s' % (n, k): x for n, q in OUT.items() for k, x in zip('vf', q)})
def run(look, share=None, new=False):
    sys.path.insert(0, CP); import spots; q = config(); q['look'] = look; spots.CARS['dragster'] = q; t = open(CP + 'fit.py', encoding='utf8').read(); a = "W = ROOT + '/work/'"; b = "for n, rows in Q.get('special'"; assert a in t and b in t; t = t.replace(a, "W = %r" % W); sys.argv = ['x', '--', 'dragster'] + ['new'] * new
    if share is not None: t = t.replace(b, "json.dump(FOUND, open(W + 'share_%d.json', 'w')); print('RESULT share done %%.0f s' %% (time.time() - T0), flush=True); sys.exit()\n" % share + b)
    exec(compile(t, CP + 'fit.py', 'exec'), {'__file__': CP + 'fit.py', '__name__': 'fit'})


if what == 'look':       # look k n: the k-th of n shares, they run side by side
    sys.path.insert(0, CP); from parts import PARTS; k, n = int(sys.argv[2]), int(sys.argv[3]); run([p for p in PARTS if p not in config()['special']][k::n], k)
if what == 'fit':
    sys.path.insert(0, CP); from parts import PARTS; found = json.load(open(W + 'found_dragster.json')) if os.path.exists(W + 'found_dragster.json') else {}
    for f in os.listdir(W):
        if f.startswith('share_'): found.update(json.load(open(W + f)))
    json.dump(found, open(W + 'found_dragster.json', 'w')); subprocess.run(['cc', '-O2', '-o', W + 'sets', CP + 'sets.c'], check=True); run(tuple(n for n in PARTS if n not in config()['special']))
if what == 'write':
    sys.path.insert(0, CP); from parts import PARTS, gone; Q = config(); d = json.load(open(W + 'fit_dragster.json')); P = d['places']; assert not d['fails'] and all(P[n] for n in PARTS), d['fails'][:3]
    note = "Blender axes, dragster space, metres and degrees about Z. Use the first place that is not blocked by a part already on the car. If that fails, move the others: there is always an answer for any six weapons. needs: show these racks while a part stands there, and hide the others. TsunamiFlippers: the first number of at is how far each half moves outwards. All parts except SawFish on the back wheels hang on Nose. Made by dragster/source/places.py with the test from car-places."
    parts = {n: {'weapon': PARTS[n][0], 'replaces': list(gone(n)), 'places': [dict({'name': p['name'], 'at': [round(x, 3) for x in p['at']], 'turn_z': p['turn'], 'blocked_by': ['%s %d' % (b.split('|')[0], int(b.split('|')[1]) + 1) for b in p['blocked']]}, **({'needs': p['racks']} if p.get('racks') else {})) for p in P[n]]} for n in PARTS}
    parts['SawFish']['each'] = [{'at': [round(x, 3) for x in h], 'turn_z': a} for h, a in Q['hubs']]
    for k in ('Ant_L', 'WaveTaps'): x, y, z = parts[k]['places'][0]['at']; parts[k]['each'] = [{'at': [s * x, y, z], 'turn_z': 0} for s in s2]
    for n in PARTS:
        for i, p in enumerate(parts[n]['places']):
            for b in p['blocked_by']: m, j = b.rsplit(' ', 1); assert '%s %d' % (n, i + 1) in parts[m]['places'][int(j) - 1]['blocked_by'], (n, i, b)
    json.dump({'note': note, 'parts': parts}, open(ROOT + '/places.json', 'w'), indent=1); print('RESULT', sum(len(q['places']) for q in parts.values()), 'places')
if what == 'play':
    P = json.load(open(ROOT + '/places.json'))['parts']; random.seed(4); n = bad = moved = 0; assert len(P) == 41

    def solve(L, got=()):
        k = len(got)
        if k == len(L): return got
        for i, p in enumerate(P[L[k]]['places']):
            if not any('%s %d' % (L[j], got[j] + 1) in p['blocked_by'] for j in range(k)):
                r = solve(L, got + (i,))
                if r is not None: return r
    while n < 20000:
        L = random.sample(list(P), 6)
        if any(g in L for x in L for g in P[x]['replaces']): continue
        n += 1; r = solve(L); bad += r is None; moved += r is not None and any(r)
    print('RESULT random sets', n, 'without a place', bad, 'not all in their first place %d%%' % (100 * moved / n))
