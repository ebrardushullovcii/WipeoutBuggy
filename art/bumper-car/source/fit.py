"""Where weapons can stand, tested with the tools in art/car-places/source on real triangles: against the tub, the wheels, the ring in all its shapes, the bending pole, all ten drivers and each other, then every set of six.
fit.py car      the car as four shapes, from work/raw.blend or, with 'done', from bumper-car.blend  -> art/car-places/work/car_bumper-car.npz
fit.py places   tests all places -> art/car-places/work/fit_bumper-car.json. Nothing in car-places itself changes
fit.py write    writes ../places.json, and plays the game's own way of choosing with random sets
First, in car-places/source: shapes.py, and cc -O2 -o ../work/sets sets.c"""
import json, os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; ART = os.path.dirname(os.path.dirname(HERE)); SRC = ART + '/car-places/source'; WORK = ART + '/car-places/work'; A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
CAR = 'bumper-car'; HAT = (.49, .21, 2.318); AERIAL = (-.735, .66)
flat = lambda *q: {n: (p, 180) for n, p in q}
tries = lambda xs, ys, zs: [((x, y, z), 0) for x in xs for z in zs for y in ys]
SPOTS = dict(list=None, size=.62, reach=.13, eye=(-.33, -.02, 1.46), cam=(0, 6.0, 3.2), hubs=[((s * 1.32, y, .28), 0 if s > 0 else 180) for y in (-.76, .76) for s in (1, -1)], rides={},
    look=tuple(n for n in ('ChumBucket BeachBlaster Mortar DuckDispenser Catcher WhaleSignal Washer Tuba Rex Speakers Podium Kennel Octopus Arcade Tub FryBox Toolbox Flamingo Snowman Coffin Cat IroningBoard BabySeat SharkWasher BathTub RexMortar KrakenKennel DJBooth NightShift LaserCat MumPhone CrabTower JudgeDesk MusicBlender HotSauce SauceDancer').split()),
    flat=flat(('Canopy', HAT), ('Rear deck', (-.05, .90, 1.185)), ('Behind, left', (.46, 1.62, 1.00)), ('Behind, right', (-.46, 1.62, 1.00)), ('Left side', (1.16, .20, .98)), ('Right side', (-1.16, .20, .98)), ('Left rear', (1.14, .82, .98)), ('Right rear', (-1.14, .82, .98)), ('Left front', (1.10, -.86, .98)), ('Right front', (-1.10, -.86, .98)), ('Hood', (0, -.80, 1.235))),
    rack={'Rear deck': ('Deck',), 'Behind, left': ('Back_L',), 'Behind, right': ('Back_R',), 'Left side': ('Side_L',), 'Right side': ('Side_R',), 'Left rear': ('Rear_L',), 'Right rear': ('Rear_R',), 'Left front': ('Front_L',), 'Right front': ('Front_R',), 'Hood': ('Hood',), 'Behind, whole': ('Back_L', 'Back_R'), 'Both sides': ('Side_L', 'Side_R'), 'Both sides, front': ('Front_L', 'Front_R'), 'Both sides, back': ('Rear_L', 'Rear_R')},
    special={'WaveTaps': [('Both sides', tries((1.16, 1.22), (.20, .12, .28), (1.04, 1.08))), ('Both sides, front', tries((1.10, 1.16), (-.86, -.80, -.92), (1.04, 1.08))), ('Both sides, back', tries((1.14, 1.20), (.82, .76, .88), (1.04, 1.08)))],
             'SawFish': [('All four hubs', [((0, 0, 0), 0)])], 'Ant_L': [('Both small lamps', tries((.545, .56, .53, .58), (-1.20, -1.16, -1.24), (.96, .99, 1.02)))],
             'TsunamiFlippers': [('Both sides, back', tries((.30, .40, .50, .60), (.8, .95, .65), (0, .15, .3))), ('Both sides, front', tries((.30, .40, .50, .60), (-.8, -.95, -.65), (0, .15, .3))), ('Both sides, middle', tries((.30, .40, .50, .60), (.05, .2), (0, .15, .3)))],
             'PinballMachine': [('Behind, whole', tries((0,), (1.72, 1.80, 1.90, 2.0), (1.045, 1.07, 1.12)))]})


def car(done):
    from place import bpy, reset, pose, SHAPES, C, ROOT, UP, DN, LOCK, bend, V, np
    t = open(SRC + '/cars.py', encoding='utf8').read(); g = {'__file__': SRC + '/cars.py', '__name__': 'cars'}; sys.argv = ['x', '--', CAR]; exec(compile(t[:t.index("if car in ('monster-truck'")], 'cars.py', 'exec'), g); mesh, add, OUT = g['mesh'], g['add'], g['OUT']
    bpy.ops.wm.open_mainfile(filepath=ROOT + ('/bumper-car.blend' if done else '/work/raw.blend')); O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and 'LOD' not in o.name}; [o.hide_set(False) for o in O.values()]

    def swept(names, poses):
        P, F, k = [], [], 0
        for q in poses: pose(O, **q); p, f = mesh([O[n] for n in names]); P.append(p); F.append(f + k); k += len(p)
        return np.concatenate(P), np.concatenate(F)
    pose(O); add('body tub', *mesh([O['Body'], O['Cockpit']])); add('body mast', *mesh([O['Pole'], O['PoleTop']])); add('body canopy', *mesh([O['Canopy'], O['Bell']]))
    add('moving wheels', *swept([n for n in O if n.startswith(('Wheel', 'Caliper'))], [dict(lift=(u,) * 4, steer=s * LOCK) for u in (UP, 0, -DN) for s in (-1, 0, 1)])); add('moving ring', *swept(['Ring'], [{}] + [dict(ring={k: 1}) for k in SHAPES]))
    add('moving mast', *swept(['Pole', 'PoleTop', 'Canopy', 'Bell'], [dict(pole=(w, b), bell=(w, 30 if b else 0)) for b in (6, 12) for w in range(0, 360, 60)])); pose(O)
    x, y = AERIAL; n = 10; from math import cos, sin, tau; ring = [(x + .10 * cos(tau * i / n), y + .10 * sin(tau * i / n)) for i in range(n)]; add('moving aerial', np.array([(a, b, z) for z in np.linspace(1.06, 2.06, 9) for a, b in ring]), np.array([t for r in range(8) for i in range(n) for a, b in ((r * n + i, r * n + (i + 1) % n),) for t in ((a, b, b + n), (a, b + n, a + n))]))
    d = pickle.load(open(ART + '/monster-truck/work/drivers.pickle', 'rb'))
    for k, (v, f) in d.items(): add('driver ' + k, np.array(v) + np.array(C), f)
    np.savez_compressed(WORK + '/car_%s.npz' % CAR, **{'%s|%s' % (n, k): a for n, q in OUT.items() for k, a in zip('vf', q)})
    for n, o in O.items():
        if n.startswith('Rack_'): p, f = mesh([o]); np.savez_compressed(WORK + '/rack_Bumper_%s.npz' % n[5:], v=p.astype(np.float32), f=f.astype(np.int32))
    for n, (v, f) in OUT.items(): print('RESULT', n, ' '.join('%.2f..%.2f' % (v[:, i].min(), v[:, i].max()) for i in range(3)), len(f))


def places():
    import bpy; sys.path.insert(0, SRC); import spots
    spots.CARS[CAR] = dict(SPOTS, racks='Bumper_'); t = open(SRC + '/fit.py', encoding='utf8').read(); mark = 'def inside(n, p, a):'; assert t.count(mark) == 1
    # what stands on the canopy bends along with the pole, so only there the moving pole doesn't count
    t = t.replace(mark, '''_judge = judge
def judge(n, p, a):
    q, bad = _judge(n, p, a); top = abs(p[0] - %r) < .35 and abs(p[1] - %r) < .35 and p[2] > 2.2; return q, [m for m in bad if not (top and 'mast' in m)]
''' % HAT[:2] + mark); sys.argv = ['x', '--', CAR] + A[1:]; exec(compile(t, SRC + '/fit.py', 'exec'), {'__file__': SRC + '/fit.py', '__name__': 'fit'})


def first(P, n, name):
    """Puts one place at the front of a part's list: babies belong on the canopy, that's what it is for."""
    old = list(range(len(P[n]))); i = next(k for k in old if P[n][k]['name'] == name); new = [i] + [k for k in old if k != i]; P[n] = [P[n][k] for k in new]
    for q in P.values():
        for p in q: p['blocked'] = sorted('%s|%d' % (n, new.index(int(b.split('|')[1]))) if b.split('|')[0] == n else b for b in p['blocked'])


def write():
    import random
    sys.path.insert(0, SRC); from parts import PARTS, gone
    d = json.load(open(WORK + '/fit_%s.json' % CAR)); P = d['places']; first(P, 'BabySeat', 'Canopy'); assert not d['fails'], d['fails'][:3]; assert all(P[n] for n in PARTS)
    note = 'Blender axes, bumper car space, metres and degrees about Z. Use the first place that is not blocked by a part already on the car. If that fails, move the others: there is always an answer for any six weapons. Made by bumper-car/source/fit.py. The parts are drawn 0.62 times as big here. needs: these racks have to be switched on while a part stands there. rides: this part hangs on that moving piece of the car, so it moves with it.'
    row = lambda p: dict({'name': p['name'], 'at': [round(x, 3) for x in p['at']], 'turn_z': p['turn'], 'blocked_by': ['%s %d' % (b.split('|')[0], int(b.split('|')[1]) + 1) for b in p['blocked']]}, **({'needs': p['racks']} if p.get('racks') else {}), **({'rides': 'Canopy'} if p['name'] == 'Canopy' else {}))
    parts = {n: {'weapon': PARTS[n][0], 'replaces': list(gone(n)), 'places': [row(p) for p in P[n]]} for n in PARTS}; parts['SawFish']['each'] = [{'at': list(h), 'turn_z': a} for h, a in SPOTS['hubs']]
    for n in ('Ant_L', 'WaveTaps'): x, y, z = parts[n]['places'][0]['at']; parts[n]['each'] = [{'at': [s * x, y, z], 'turn_z': 0} for s in (1, -1)]
    for n in PARTS:
        for i, p in enumerate(parts[n]['places']):
            for b in p['blocked_by']: m, j = b.rsplit(' ', 1); assert '%s %d' % (n, i + 1) in parts[m]['places'][int(j) - 1]['blocked_by'], (n, i, b)
    json.dump({'note': note, 'parts': parts}, open(os.path.join(os.path.dirname(HERE), 'places.json'), 'w'), indent=1); print('RESULT', sum(len(q['places']) for q in parts.values()), 'places')

    def solve(L, got=()):
        k = len(got)
        if k == len(L): return got
        for i, p in enumerate(parts[L[k]]['places']):
            if not any('%s %d' % (L[j], got[j] + 1) in p['blocked_by'] for j in range(k)):
                r = solve(L, got + (i,))
                if r is not None: return r
    random.seed(4); n = bad = 0
    while n < 20000:
        L = random.sample(list(parts), 6)
        if any(g in L for x in L for g in parts[x]['replaces']): continue
        n += 1; bad += solve(L) is None
    print('RESULT random sets', n, 'without a place', bad)


if A[0] == 'car': car('done' in A)
if A[0] == 'places': places()
if A[0] == 'write': write()
