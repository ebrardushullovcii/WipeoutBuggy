"""Where the springboard sits on each car: python places.py [car ...] [find]

Moves the whole springboard, with everything it needs through all its clips, next to each car, and compares it with
- the car itself, its wheels in every position, its other moving parts and all ten drivers,
- the surfboard that flips out from under it on water,
- every weapon part in every place it can have, through all its clips and at every level, and the racks those places need.
`find` looks for the closest free spot. Without it, the spots below are tested on real triangles. Writes ../places.json.
Needs shapes.py and car-places/source/cars.py first. The spots of the weapons come from the lists the game reads.
"""
import json
import os
import sys

import numpy as np
from math import cos, radians, sin

HERE = os.path.dirname(os.path.abspath(__file__))
__file__ = os.path.join(HERE, 'kit.py')
exec(open(__file__, encoding='utf8').read())
exec(open(os.path.join(HERE, 'springboard.py'), encoding='utf8').read())
WORK = os.path.join(ART, 'car-places', 'work')
sys.path.insert(0, os.path.join(ART, 'car-places', 'source'))
import spots
from mathutils.bvhtree import BVHTree

LIST = {'hero-buggy': 'more-weapons/places.json', 'shopping-cart': 'finds/cart-places.json'}
# where the front end of the hinge goes, and how far the bars have to reach to end inside the car
PLACES = {
    'hero-buggy': ((-1.475, 1.55, .50), .87), 'monster-truck': ((-1.775, 2.525, .75), .94), 'ice-cream-truck': ((-2.05, 2.20, .625), 1.09),
    'tow-truck': ((-2.15, 2.15, .775), .59), 'motorcycle': ((-.65, 1.80, .42), None), 'shopping-cart': ((-1.60, 1.95, .75), 1.14),
}
# mini evolutions that stand where the weapon stands: name of the shape, how far it is raised
ON_TOP = {'Coffin': ('CountBall', .496), 'Snowman': ('Passenger', 0), 'Podium': ('CongaDrum', 0), 'FryBox': ('LootBox', 0),
          'Octopus': ('Juggler', 0), 'IroningBoard': ('SheetStack', 0), 'ChumBucket': ('ChumBucket_Flowers', 0), 'Kennel': ('Kennel_Bow', 0)}
CELL = .025
LOW, HIGH = np.array((-3.8, -.2, -.6)), np.array((.6, 5.4, 3.4))
SHAPE = tuple(np.round((HIGH - LOW) / CELL).astype(int))


def load(name, light=False):
    """A measured shape. light: only dots on its surface, each written as a triangle with three equal corners."""
    z = np.load(os.path.join(WORK, name + '.npz'))
    v, f = z['v'].astype(float), z['f']
    if light:
        v = dots(v, f)
        f = np.repeat(np.arange(len(v))[:, None], 3, 1)
    return v, f


def turned(v, a):
    c, s = cos(radians(a)), sin(radians(a))
    return v @ np.array(((c, s, 0), (-s, c, 0), (0, 0, 1)))


def merge(pieces):
    P, F, k = [], [], 0
    for p, f in pieces: P.append(p); F.append(f + k); k += len(p)
    return np.concatenate(P), np.concatenate(F)


def dots(v, f):
    """Points all over a surface, never more than one cell apart."""
    t = v[f]
    e = np.sqrt(np.maximum.reduce([((t[:, i] - t[:, (i + 1) % 3]) ** 2).sum(1) for i in range(3)]))
    need, out = np.ceil(e / (CELL * .9)).astype(int).clip(1), []
    for n in np.unique(need):
        q = t[need == n]
        for i in range(n + 1):
            for j in range(n + 1 - i): out.append(q[:, 0] * (i / n) + q[:, 1] * (j / n) + q[:, 2] * ((n - i - j) / n))
    p = np.concatenate(out)
    k = np.floor(p / (CELL * .7)).astype(np.int64) + 1000
    return p[np.unique(k[:, 0] * 4000000 + k[:, 1] * 2000 + k[:, 2], return_index=True)[1]]


def fill(grid, p):
    k = np.floor((p - LOW) / CELL).astype(np.int32)
    grid[tuple(k[((k >= 0) & (k < SHAPE)).all(1)].T)] = True


def parts_of(car, light=False):
    """Everything that can stand on this car: name of the part, name of its place, points, triangles."""
    q = spots.CARS[car]
    size = q['size']
    table = json.load(open(os.path.join(ART, LIST.get(car, car + '/places.json'))))['parts']
    out, racks = [], set()
    for name, part in table.items():
        v, f = load('part_' + name, light)
        for i, p in enumerate(part['places']):
            at = np.array(p['at'], float)
            racks |= set(p.get('needs', ()))
            if name == 'SawFish':
                hub = (v[:, 0] > 0) & (v[:, 1] < 0)
                g = f[hub[f].all(1)]
                hubs = p.get('each') or [dict(at=h, turn_z=r) for h, r in q['hubs']]
                one = v - (1.19, -1.045, .493)
                w = merge([(turned(one * size, h['turn_z']) + np.array(h['at']), g) for h in hubs])
                hub_v, hub_f = load('part_SawHub', light)
                out.append(('Loose Screws', p['name'], *merge([(turned(hub_v * size, h['turn_z']) + np.array(h['at']), hub_f) for h in hubs])))
            elif name in ('Ant_L', 'WaveTaps'):                    # a left and a right one, mirrored
                middle = -.493 if name == 'Ant_L' else -1.12
                left, right = v[f][:, :, 0].min(1) > middle, v[f][:, :, 0].min(1) <= middle
                w = merge([(v * size + at, f[left]), ((v + (.986 if name == 'Ant_L' else 2.24, 0, 0)) * size + at * (-1, 1, 1), f[right])])
            elif name == 'TsunamiFlippers':
                w = v * size + np.where(v[:, :1] > 0, at, at * (-1, 1, 1)), f
            else:
                w = turned(v * size, p['turn_z']) + at, f
            out.append((name, p['name'], *w))
            if name == 'Flamingo':                                 # his evolution takes his places and looks at the player
                g, h = load('part_Gulp', light)
                out.append(('Gulp', p['name'], turned(g * size, 180) + at, h))
            # the other mini evolutions that change something on the car
            if name in ON_TOP:
                g, h = load('part_' + ON_TOP[name][0], light)
                out.append((ON_TOP[name][0], p['name'], turned((g + (0, 0, ON_TOP[name][1])) * size, p['turn_z']) + at, h))
    for file, name in (('nest-egg', 'BroodNest'), ('static-cling', 'FluffCat')):      # these two have lists of their own
        table = json.load(open(os.path.join(ART, 'evolutions', file, 'places.json')))
        table = table.get('cars', table)
        for p in table.get(car, table.get(car.removeprefix('hero-'), ())):
            g, h = load('part_' + name, light)
            out.append((name, p['name'], turned(g * p['size'], p['turn_z']) + np.array(p['at'], float), h))
    if car == 'hero-buggy':                                    # its-catching has two more places here
        for x in (.56, -.56):
            for n in ('Snowman', 'Passenger'):
                g, h = load('part_' + n, light)
                out.append((n, 'Exhaust, further back', g + (x, 1.995, .78), h))
    for r in sorted(racks):
        out.append((r, 'rack', *load('rack_' + (r[5:] if car == 'motorcycle' else 'Cart_' + r[5:]), light)))
    return out


def car_of(car):
    z = np.load(os.path.join(WORK, 'car_%s.npz' % car))
    return [(k[:-2], 'car', z[k].astype(float), z[k[:-2] + '|f']) for k in z.files if k.endswith('|v')] + [('surfboard', 'car', *load('board_' + car))]


def board_in_motion():
    """The hinge, the stand and the board in every frame of every clip. Only the bars are left out, because they have to touch the car."""
    begin(); collection('springboard')
    o = springboard()[0][0]
    rig = o.find_armature()
    s, frames = bpy.context.scene, {}
    for t in rig.animation_data.nla_tracks:
        for u in rig.animation_data.nla_tracks: u.mute = u != t
        for f in range(1, int(t.strips[0].frame_end) + 1, 3 if 'Hold' in t.name else 1):
            s.frame_set(f)
            e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); m.calc_loop_triangles()
            v = np.array([p.co[:] for p in m.vertices])
            g = np.array([q.vertices[:] for q in m.loop_triangles])
            frames[t.name, f] = v, g
            e.to_mesh_clear()
            M = bpy.data.objects['Item_Spot'].matrix_world
            SPOT[t.name, f] = M.translation[:], [r[:3] for r in M.to_3x3()]
    return frames


SPOT = {}
FRAMES = board_in_motion()
BIKE = [(np.array([v.co[:] for v in o.data.vertices]), np.array([t.vertices[:] for t in o.data.loop_triangles])) for o in [bpy.data.objects['Springboard_BikeBars']] if o.data.calc_loop_triangles() is None][0]
MOVING = merge(list(FRAMES.values()))
print('OUT space it needs, from the hinge:', MOVING[0].min(0).round(2), MOVING[0].max(0).round(2), '| folded:', FRAMES['Board_Out', 1][0].min(0).round(2), FRAMES['Board_Out', 1][0].max(0).round(2), flush=True)


def box(size, at, turn):
    """An item on the board, as a box that stands on Item_Spot."""
    w, l, h = size
    v = np.array([(x * w / 2, y * l / 2, z * h) for z in (.02, 1) for y in (-1, 1) for x in (-1, 1)])
    f = np.array([(0, 1, 3), (0, 3, 2), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 3, 7), (1, 7, 5)])
    return v @ np.array(turn).T + np.array(at), f


ITEMS = {'Grandpa': (1.05, 1.08, 1.30), 'goat': (.33, .70, .65)}               # a quarter of their size
HOLD = [SPOT[k] for k in SPOT if 'Hold' in k[0]] + [SPOT['Board_Fling', f] for f in (1, 2, 3, 4)]


def grown(g):
    for axis in range(3): g = g | np.roll(g, 1, axis) | np.roll(g, -1, axis)
    return g


def find(car):
    """All free spots on a grid of one cell, with a cell of air around everything. One Fourier transform tries them all at once."""
    size = spots.CARS[car]['size']
    grid, body = np.zeros(SHAPE, bool), np.zeros(SHAPE, bool)
    for n, _, v, f in car_of(car): fill(body if n.startswith('body') else grid, dots(v, f))
    for n, _, v, f in parts_of(car, True): fill(grid, v[f[:, 0]])
    parts = grown(grid); grid = parts | grown(body)
    v, f = MOVING
    middle = LOW + np.array(SHAPE) // 2 * CELL
    around = np.fft.rfftn(grid.astype(np.float32))

    def hits(v, f):
        mine = np.zeros(SHAPE, bool)
        fill(mine, dots(v * size, f) + middle)
        return np.fft.fftshift(np.fft.irfftn(around * np.conj(np.fft.rfftn(mine.astype(np.float32))), SHAPE))
    free = hits(v, f) < .5
    item = hits(*merge([box(ITEMS['Grandpa'], *h) for h in HOLD]))
    k = np.argwhere(free)
    at = LOW + k * CELL
    low, high = v.min(0) * size, v.max(0) * size
    ok = (at[:, 2] + low[2] > .22) & (at[:, 2] + high[2] < 2.3) & (at[:, 0] < -.2) & (at[:, 0] > -2.3) & (at[:, 1] > -.1) & (at[:, 1] + high[1] < HIGH[1] - .1)
    at = at[ok]
    # how far each bar reaches until it meets the car, without a part in its way
    k = k[ok]
    lines = np.stack([k + np.round(np.array((0, y * size, 0)) / CELL).astype(int) for y in (.115, .205)])
    reach = np.full(lines.shape[:2], 9.)
    for i in range(1, int(1.6 * size / CELL)):
        q = lines + (i, 0, 0)
        inside = (q < SHAPE).all(-1)
        q = np.minimum(q, np.array(SHAPE) - 1)
        on_car, on_part = (g[q[..., 0], q[..., 1], q[..., 2]] for g in (body, parts))
        reach[(reach == 9) & inside & on_car] = i * CELL
        reach[(reach == 9) & on_part] = 99
    reach = reach.max(0)
    ok = (reach < 9) | (car == 'motorcycle')               # nothing on the bike is wide enough, so it gets bars of its own
    k = k[ok]
    return np.column_stack((at[ok], reach[ok], item[k[:, 0], k[:, 1], k[:, 2]].round()))


if 'find' in sys.argv:
    for car in [c for c in sys.argv[1:] if c in spots.CARS] or spots.CARS:
        q = find(car)
        np.save(os.path.join(WORK, 'springboard_%s.npy' % car), q)
        print('OUT', car, len(q), 'free spots with the car in reach. They are in work/springboard_%s.npy: x, y, z, how far the bars reach, how much Grandpa brushes' % car, flush=True)
    raise SystemExit


def tree(v, f): return BVHTree.FromPolygons(v.tolist(), f.tolist())


def near(v, f, low, high):
    """Only the triangles inside a box."""
    t = v[f]
    f = f[(t.max(1) > low).all(1) & (t.min(1) < high).all(1)]
    used, new = np.unique(f, return_inverse=True)
    return v[used], new.reshape(-1, 3)


out, bad = {}, 0
for car, (at, reach) in PLACES.items():
    if [c for c in sys.argv[1:] if c in PLACES] and car not in sys.argv: continue
    size, at = spots.CARS[car]['size'], np.array(at)
    v, f = MOVING[0] * size + at, MOVING[1]
    shapes = {'springboard': (v, f)}
    if reach: b_ = np.array([(x, y + r * c, r * s) for x in (.02, 1) for y in (.115, .205) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)) for r in (.033,)]); b_ = b_ * (reach / size, 1, 1) * size + at; shapes['bars'] = b_, np.array([(k, (k + 1) % 4 + k // 4 * 4, k + 8) for k in range(8)])
    else: shapes['bars'] = BIKE[0] * size + at, BIKE[1]
    for n, box_ in ITEMS.items(): shapes[n] = merge([(q[0] * size + at, q[1]) for q in (box(box_, *h) for h in HOLD)])
    low, high = np.min([s[0].min(0) for s in shapes.values()], 0), np.max([s[0].max(0) for s in shapes.values()], 0)
    trees, touch = {n: tree(*s) for n, s in shapes.items()}, {n: set() for n in shapes}
    count = 0
    for n, place, w, g in car_of(car) + parts_of(car):
        count += place not in ('car', 'rack')
        w, g = near(w, g, low, high)
        if not len(g): continue
        other = tree(w, g)
        for s, mine in trees.items():
            if mine.overlap(other): touch[s].add(n if place == 'car' else '%s @ %s' % (n, place))
    ends = any(n.startswith('body') for n in touch['bars'])
    touch['bars'] = {n for n in touch['bars'] if not n.startswith('body')}
    wrong = bool(touch['springboard'] or touch['bars'] or not ends)
    bad += wrong
    # how much of the road ahead the game's camera loses to it, with the same rays as car-places
    cam, held_ = np.array(spots.CARS[car]['cam'], float), tree(FRAMES['Board_Hold', 1][0] * size + at, FRAMES['Board_Hold', 1][1])
    rays = [(sin(radians(a)) * cos(radians(e)), -cos(radians(a)) * cos(radians(e)), sin(radians(e))) for a in np.linspace(-13, 13, 14) for e in np.linspace(-10, -1.5, 8)]
    lost = sum(held_.ray_cast(V(cam), V(r), 40)[0] is not None for r in rays) / len(rays)
    print('OUT', car, 'WRONG' if wrong else 'free', '| %d weapon places compared' % count, '| springboard touches', sorted(touch['springboard']) or 'nothing', '| bars', sorted(touch['bars']) or 'nothing', 'and end in the car' if ends else 'AND MISS THE CAR',
          '| lowest %.2f m, highest %.2f m, out to %.2f m' % (v[:, 2].min(), v[:, 2].max(), -v[:, 0].min()), '| hides %d%% of the road' % (100 * lost), '| Grandpa brushes', sorted(touch['Grandpa']) or 'nothing', '| goat', sorted(touch['goat']) or 'nothing', flush=True)
    out[car] = dict(at=[round(float(x), 3) for x in at], turn_z=0, scale=size, bars='Springboard_Bars' if reach else 'Springboard_BikeBars', bars_scale_x=round(reach / size, 3) if reach else 1)
if len(out) == len(PLACES) and not bad:
    json.dump(dict(note='Blender axes, car space, metres. The root of Springboard goes to `at` on each car, with `scale`. Stretch Springboard_Bars along its own X by bars_scale_x. The motorcycle shows Springboard_BikeBars instead. No weapon part in any of its places ever touches it.', cars=out), open(os.path.join(HOME, 'places.json'), 'w'), indent=1)
    print('OUT wrote places.json')
