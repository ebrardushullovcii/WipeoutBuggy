"""Finds a place for every weapon on the five cars and tries every set of six. The test itself is the one from art/car-places, this only tells it about these cars.

Needs the shapes of the parts and drivers first: python ../../dragster/source/sweep.py
weapons.py <car> car     measures the car: body, everything that moves, all drivers, and the flat spots on it
weapons.py <car> fit     looks for places and tries all sets of six
weapons.py <car> write   makes art/<car>/places.json
weapons.py <car> play    picks random sets like the game does
"""
import json, os, random, subprocess, sys
import numpy as np

SRC = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(SRC))
W = os.path.join(os.path.dirname(SRC), 'work', ''); SWEPT = ART + '/dragster/work/'; PLACES = ART + '/car-places/source/'
sys.path.insert(0, PLACES); sys.dont_write_bytecode = True
from parts import PARTS, gone

SIZE = .62      # as big as the game draws the parts on these cars (PartSize)
SPOTS = 18      # flat spots to try on each car
# racks: shelves from racks.py and the spots on them. A shelf only shows while something stands on it.
# more: spots by hand, on top of the ones that are found.
# rough: how uneven a spot may be. up: how far the wheels rise, less for the harvester, where they'd come through the fenders. wheels: outer side, y and hub height, front and back. lamps: how far out and how far in front the two ants may sit
CARS = {
    'snow-cat': dict(wheels=((1.12, -1.05, .50), (1.12, 1.12, .50)), up=.16, lamps=((.35, .5), (-1.5, -1.15)), sides=((.5, .8), (-.7, 1.4))),
    'popcorn-harvester': dict(rough=.3, wheels=((1.10, -.82, .56), (.97, 1.32, .38)), up=.05, lamps=((.6, 1.0), (-1.2, -.6)), sides=((.4, 1.0), (-.9, 1.4))),
    'runaway-piano': dict(more={'Next to the driver, left 3': (.60, -.20, .999), 'Front, left corner': (.45, -1.14, .998), 'Back, right corner': (-.36, 1.50, .997), 'Back, right 2': (-.46, 1.26, .997)}, wheels=((1.10, -1.12, .37), (1.10, 1.12, .37)), up=.09, lamps=((.4, .8), (-1.4, -1.0)), sides=((.5, .8), (-1.0, .2)),
                          racks={'Back': {'Shelf at the back, right': (-.40, 2.14, .835), 'Shelf at the back, left': (.24, 2.14, .835), 'Shelf at the back, middle': (-.09, 2.14, .835), 'Shelf at the back, corner': (-.56, 2.28, .835), 'Shelf at the back, other corner': (.36, 2.28, .835)}, 'Side': {'Shelf at the side': (.80, 1.10, 1.0), 'Shelf at the side, front': (.88, .92, 1.0), 'Shelf at the side, back': (.88, 1.28, 1.0)}}),
    'lost-luggage': dict(more={'Front, left 6': (.62, -1.0, 1.316), 'Front, right 6': (-.62, -1.0, 1.312), 'Next to the driver, right 3': (-.62, .32, 1.316)}, wheels=((1.04, -1.10, .35), (1.04, 1.12, .35)), up=.08, lamps=((.4, .8), (-1.5, -1.0)), sides=((.6, .9), (-1.2, 1.3))),
    'flying-saucer': dict(wheels=((1.05, -.98, .40), (1.05, .98, .40)), up=.12, lamps=((.3, .7), (-1.35, -1.0)), sides=((.8, 1.1), (-.7, .7))),
}
# pieces that move: axis and how far they turn, in degrees
MOVES = {'Reel': ('X', range(0, 60, 10)), 'Tail': ('Z', (-14, 0, 14)), 'Lid': ('X', (0, 8, 16)), 'Pendulum': ('Y', (-20, 0, 20)), 'Tag': ('X', (-25, 0, 25)), 'TeaTag': ('X', (-25, 0, 25)), 'Spoon': ('Z', (-10, 0, 10)), 'Popcorn': ('Z', (0,)), 'Head': ('Z', (-6, 0, 6))}
STANDS = ('Popcorn', 'Head')        # weapons may stand on these, they hardly move


def thin(P, F, cell):
    q = P[F]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    k = np.column_stack((np.round(q.mean(1) / cell).astype(int), np.abs(n).argmax(1), np.linalg.norm(n, axis=1) > .0015))
    _, i = np.unique(k, axis=0, return_index=True); u, inv = np.unique(F[np.sort(i)], return_inverse=True)
    return P[u].astype(np.float32), inv.reshape(-1, 3).astype(np.int32)


def measure(car):
    import bpy
    from math import radians
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
    bpy.ops.wm.open_mainfile(filepath='%s/%s/%s.blend' % (ART, car, car))
    O = {o.name: o for o in bpy.context.scene.objects if 'LOD' not in o.name}; C = np.array(O['Spot_Driver'].matrix_world.translation)

    def shape(o, turns=(Matrix.Identity(3),), lifts=(0,)):
        o.data.calc_loop_triangles(); M = np.array(o.matrix_world); at = M[:3, 3]; P, F, k = [], [], 0
        v = np.array([p.co for p in o.data.vertices]) @ M[:3, :3].T; f = np.array([t.vertices for t in o.data.loop_triangles])
        for t in turns:
            for z in lifts: P.append(v @ np.array(t).T + at + (0, 0, z)); F.append(f + k); k += len(v)
        return np.concatenate(P), np.concatenate(F)
    OUT = {}; up = CARS[car]['up']
    for k in CARS[car].get('racks', ()): v, f = shape(O.pop('Rack_' + k)); np.savez_compressed(W + 'rack_%s-%s.npz' % (car, k), v=v, f=f)
    for n, o in O.items():
        if o.type != 'MESH': continue
        if n.startswith('Wheel'): turns = [Matrix.Rotation(radians(a), 3, 'Z') for a in ((-32, 0, 32) if n[6] == 'F' else (0,))]; OUT['moving ' + n] = thin(*shape(o, turns, (-up, 0, up)), .02)
        elif n == 'Body': OUT['body ' + n] = thin(*shape(o), .01)
        else: axis, turns = MOVES[n]; OUT[('body ' if n in STANDS else 'moving ') + n] = thin(*shape(o, [Matrix.Rotation(radians(a), 3, axis) for a in turns]), .015)
    for q in sorted(os.listdir(SWEPT)):
        if q.startswith('driver_'): z = np.load(SWEPT + q); OUT['driver ' + q[7:-4]] = z['v'] + C.astype(np.float32), z['f']
    np.savez_compressed(W + 'car_%s.npz' % car, **{'%s|%s' % (n, k): x for n, q in OUT.items() for k, x in zip('vf', q)})

    # The flat spots: a foot of 20 cm stands level enough, nothing hangs above, and the driver sits somewhere else.
    trees = {k: BVHTree.FromPolygons(np.concatenate([OUT[n][0] for n in N]).tolist(), np.concatenate([OUT[n][1] + sum(len(OUT[m][0]) for m in N[:i]) for i, n in enumerate(N)]).tolist())
             for k, N in (('stand', [n for n in OUT if n.startswith('body')]), ('all', [n for n in OUT if not n.startswith('driver')]))}

    def top(x, y, k='stand'): h = trees[k].ray_cast(Vector((x, y, 6)), Vector((0, 0, -1)))[0]; return h.z if h else -9
    ring = [(0, 0)] + [(r * np.cos(a), r * np.sin(a)) for r in (.11, .2) for a in np.arange(0, 6.28, .785)]; good = []
    for x in np.arange(0, 1.21, .1):
        for y in np.arange(-2.3, 2.01, .1):
            for s in (1, -1):
                if s < 0 and x == 0 or np.hypot(x, y - C[1]) < .5: continue
                h = np.array([top(s * x + a, y + b) for a, b in ring])
                if h.min() < .3 or abs(max(top(s * x + a, y + b, 'all') for a, b in ring) - h.max()) > .01: continue
                rough = h.max() - np.median(h) + .5 * (np.median(h) - h.min())
                if rough < CARS[car].get('rough', .17): good.append((s * x, y, round(float(np.median(h) + .3 * (h.max() - np.median(h))), 3), rough))
    good.sort(key=lambda q: q[3]); pick = [good[0]]
    while len(pick) < SPOTS:
        q = max(good, key=lambda q: min(np.hypot(np.hypot(q[0] - p[0], q[1] - p[1]), q[2] - p[2]) for p in pick) - 1.2 * q[3])
        if min(np.hypot(q[0] - p[0], q[1] - p[1]) for p in pick) < .22: break
        pick.append(q)
    side = lambda x: 'middle' if abs(x) < .15 else 'left' if x > 0 else 'right'; flat = {}
    for x, y, z, _ in sorted(pick, key=lambda q: -q[1]):
        n = ('Back' if y > C[1] + .45 else 'Front' if y < C[1] - .45 else 'Next to the driver') + ', ' + side(x); i = 1
        while (n if i == 1 else '%s %d' % (n, i)) in flat: i += 1
        flat[n if i == 1 else '%s %d' % (n, i)] = [round(float(x), 3), round(float(y), 3), z]
    grid = lambda r, k: [round(float(v), 3) for v in np.linspace(*r, k)]; tops = lambda xs, ys: [(x, y, round(min(top(x, y), top(-x, y)), 3)) for x in xs for y in ys if min(top(x, y), top(-x, y)) > .3 and abs(top(x, y) - top(-x, y)) < .08]
    (lx, ly), (sx, sy) = CARS[car]['lamps'], CARS[car]['sides']
    json.dump(dict(seat=C.tolist(), flat=flat, lamps=tops(grid(lx, 5), grid(ly, 6)), sides=tops(grid(sx, 5), grid(sy, 14))), open(W + 'spots_%s.json' % car, 'w'))
    print('RESULT', car, len(good), 'level spots,', len(flat), 'picked', flat)


def fit(car):
    import bpy      # brings mathutils, which the test needs
    import spots
    S = json.load(open(W + 'spots_%s.json' % car)); c = S['seat']; sides = S['sides']; third = lambda k: [q for q in sides if (q[1] < c[1] - .3, abs(q[1] - c[1]) <= .3, q[1] > c[1] + .3)[k]]
    where = [(n, third(k)) for k, n in enumerate(('Both sides, front', 'Both sides of the driver', 'Both sides, back')) if third(k)]
    racks = CARS[car].get('racks', {}); flat = {**S['flat'], **CARS[car].get('more', {}), **{n: p for q in racks.values() for n, p in q.items()}}
    spots.CARS[car] = dict(racks=car + '-', rack={n: (k,) for k, q in racks.items() for n in q}, list=None, size=SIZE, reach=.18, eye=(c[0] - .33, c[1] - .02, c[2] + 1.62), cam=(0, 6.9, 3.6), hubs=[((s * x, y, z), 0 if s > 0 else 180) for x, y, z in CARS[car]['wheels'] for s in (1, -1)],
        flat={n: (tuple(p), 180) for n, p in flat.items()}, look=[n for n in PARTS if n not in ('SawFish', 'Ant_L', 'WaveTaps', 'TsunamiFlippers')], special={
            'SawFish': [('All four hubs', [((0, 0, 0), 0)])],
            'Ant_L': [('Both sides of the nose', [((x, y, z + d), 0) for d in (0, .04) for x, y, z in S['lamps']])] + [(n, [((x, y, z + d), 0) for d in (0, .04) for x, y, z in q]) for n, q in where],
            'WaveTaps': [(n, [((x, y, round(z + .17 * SIZE, 3)), 0) for x, y, z in q]) for n, q in where + [('Both sides of the nose', S['lamps'])]],
            'TsunamiFlippers': [(n, [((round(x - 1.31 * SIZE + o, 3), y, round(z - .55 * SIZE, 3)), 0) for o in (0, .1, .2) for x, y, z in q]) for n, q in where]})
    t = open(PLACES + 'fit.py', encoding='utf8').read()
    for a, b in (("W = ROOT + '/work/'", 'W = %r' % W), ("np.load(W + 'part_%s.npz' % n)", "np.load(%r + 'part_%%s.npz' %% n)" % SWEPT)): assert a in t, a; t = t.replace(a, b)
    subprocess.run(['cc', '-O2', '-o', W + 'sets', PLACES + 'sets.c'], check=True); sys.argv = ['x', '--', car]
    exec(compile(t, PLACES + 'fit.py', 'exec'), {'__file__': PLACES + 'fit.py', '__name__': 'fit'})


def write(car):
    d = json.load(open(W + 'fit_%s.json' % car)); P = d['places']; assert not d['fails'] and all(P[n] for n in PARTS), d['fails'][:3]
    note = 'Blender axes, %s space, metres and degrees about Z. Use the first place that is not blocked by a part already on the car. If that fails, move the others: there is always an answer for any six weapons. The parts are drawn %.2f times as big here. TsunamiFlippers: the first number of at is how far each half moves outwards.%s Made by five-more-cars/source/weapons.py with the test from car-places.' % (car.replace('-', ' '), SIZE, ' needs: show this shelf while a part stands there, and hide it otherwise.' if CARS[car].get('racks') else '')
    parts = {n: {'weapon': PARTS[n][0], 'replaces': list(gone(n)), 'places': [dict({'name': p['name'], 'at': [round(x, 3) for x in p['at']], 'turn_z': p['turn'], 'blocked_by': ['%s %d' % (b.split('|')[0], int(b.split('|')[1]) + 1) for b in p['blocked']]}, **({'needs': p['racks']} if p.get('racks') else {})) for p in P[n]]} for n in PARTS}
    parts['SawFish']['each'] = [{'at': [s * x, y, z], 'turn_z': 0 if s > 0 else 180} for x, y, z in CARS[car]['wheels'] for s in (1, -1)]
    for k in ('Ant_L', 'WaveTaps'): x, y, z = parts[k]['places'][0]['at']; parts[k]['each'] = [{'at': [s * x, y, z], 'turn_z': 0} for s in (1, -1)]
    json.dump({'note': note, 'parts': parts}, open('%s/%s/places.json' % (ART, car), 'w'), separators=(',', ':')); print('RESULT', car, sum(len(q['places']) for q in parts.values()), 'places')


def play(car):
    P = json.load(open('%s/%s/places.json' % (ART, car)))['parts']; random.seed(4); n = bad = moved = 0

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
    print('RESULT', car, 'random sets', n, 'without a place', bad, 'not all in their first place %d%%' % (100 * moved / n))


if __name__ == '__main__': {'car': measure, 'fit': fit, 'write': write, 'play': play}[sys.argv[2]](sys.argv[1])
