"""Read-only placement review of the eight rounds and seven original races.

python Game/Tools/check_places.py [Corn AbandonShip ...] [--blender blender] [--out notes/places]
Uses Blender's Python (including the same scipy and scikit-image as the race
export). Results are candidates in metres, not instructions to move things.
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
import itertools
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / 'data'


def rows(table, name=None):
    with (DATA / (table + '.csv')).open(encoding='utf-8-sig') as f:
        return [r for r in csv.DictReader(f) if name is None or r['Map'] == name]


TRACKS = {r['Name']: r['Art'] for r in rows('race_tracks')}
MAPS = {r['Name']: ('map-coast/map-coast.blend' if r['Name'] == 'Coast' else
                    json.loads((HERE / 'maps' / (r['Name'] + '.json')).read_text(encoding='utf8'))['art'])
        for r in rows('maps')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('levels', nargs='*')
    parser.add_argument('--out', type=Path, default=ROOT / 'notes/places')
    parser.add_argument('--blender', default='blender')
    parser.add_argument('--modules', help='Additional Python packages built for Blender’s Python')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.modules:
        os.environ['WB_CHECK_MODULES'] = str(Path(args.modules).resolve())
    levels = {**MAPS, **TRACKS}
    for name in args.levels or levels:
        if name not in levels:
            parser.error(f'Unknown level {name}. Choose from {", ".join(levels)}')
        subprocess.run([args.blender, '-b', '-noaudio', '-t', '1', '--factory-startup',
                        ROOT / 'art' / levels[name], '--python-exit-code', '1', '-P', __file__,
                        '--', name, args.out.resolve()], check=True)


def export(name, directory):
    """Run the importer's actual placement pass, including finished art, like sim/drive/export_world.py."""
    race = name in TRACKS
    script = HERE / ('export_race.py' if race else 'export_art.py')
    args = ['race_' + name, directory] if race else ['map', directory] + ([] if name == 'Coast' else [name])
    sys.argv = [str(script), '--', *args]
    code = script.read_text(encoding='utf8')
    code = code[:code.rindex("\n{'race_rivals'" if race else "\n{'map': do_map")]
    scope = {'__name__': 'exporter', '__file__': str(script)}
    exec(compile(code, str(script), 'exec'), scope)
    meshes = {}

    def keep(objects, key, **kwargs):
        meshes[key] = objects[0].data

    scope['bare'] = scope['export'] = keep
    scope['do_track' if race else 'do_map']()
    layout = json.loads((Path(scope['out']) / 'layout.json').read_text(encoding='utf8'))
    if race and (HERE / 'original_scenery.py').is_file():
        sys.path.insert(0, str(HERE))
        import original_scenery
        original_scenery.place(name, layout['places'])
    for p in layout['places']:
        if p['role'] == 'plant':
            meshes[p['mesh']] = bpy.data.meshes[p['mesh'] + '_LOD0']
    return layout, meshes


class Shape:
    def __init__(self, mesh):
        self.v = np.empty((len(mesh.vertices), 3), np.float32)
        mesh.vertices.foreach_get('co', self.v.ravel())
        self.f = np.empty((len(mesh.loop_triangles), 3), np.int32)
        mesh.loop_triangles.foreach_get('vertices', self.f.ravel())
        self.tree = None

    def bvh(self):
        if self.tree is None:
            self.tree = BVHTree.FromPolygons(self.v.tolist(), self.f.tolist(), all_triangles=True)
        return self.tree


class Piece:
    def __init__(self, p, shape):
        self.mesh, self.role = p['mesh'], p['role']
        self.name = p.get('name', self.mesh)
        self.shape = shape
        self.mat = Matrix(p['matrix'])
        self.inv = self.mat.inverted_safe()
        self.rot = self.inv.to_3x3()
        v = self.world()
        self.lo, self.hi = v.min(0), v.max(0)
        self.size = self.hi - self.lo
        self.centre = (self.lo + self.hi) * .5
        self.floor = self.role in ('ground', 'skin', 'road', 'pool') or bool(re.search(
            'Far_land|Far_snow|Far_lake_floor|Far_mountains|Rest_of_the_moon|_floor|Cloud_road', self.mesh, re.I))
        self.base = v[v[:, 2] < self.lo[2] + .08].mean(0)
        self.base[2] = self.lo[2]

    def world(self):
        m = np.asarray(self.mat)
        return self.shape.v @ m[:3, :3].T + m[:3, 3]

    def ray(self, pos, direction, length):
        """Distance in world metres, even for non-uniform scales."""
        ray = self.rot @ Vector(direction)
        scale = ray.length
        hit = self.shape.bvh().ray_cast(self.inv @ Vector(pos), ray, length * scale)
        return None if hit[0] is None else hit[3] / scale

    def feet(self):
        v = self.world()
        low = v[v[:, 2] < self.lo[2] + min(.45, self.size[2] * .22 + .025)]
        # Sample the actual rim, including feet either side of a hollow centre.
        t = np.arange(8) * math.pi / 4
        rim = low[(low[:, :2] @ np.array([np.sin(t), np.cos(t)])).argmax(0)]
        bottom = low[low[:, 2] < self.lo[2] + .06]
        return np.vstack((rim, bottom[::max(1, len(bottom)//24)]))


class Scene:
    def __init__(self, layout, meshes):
        self.cells = {}
        self.large = []
        self.pieces = []
        self.results = []
        self.on_road = set()
        shapes = {k: Shape(m) for k, m in meshes.items()}
        for p in layout['places']:
            if p['role'] in ('track_solid', 'geyser') or p['mesh'].endswith('_Solid'):
                continue
            shape = shapes[p['mesh']]
            if not len(shape.f):
                continue
            obj = Piece(p, shape)
            self.pieces.append(obj)
            a, b = np.floor(obj.lo[:2] / 10).astype(int)
            c, d = np.floor(obj.hi[:2] / 10).astype(int)
            if (c - a + 1) * (d - b + 1) > 900:
                self.large.append(obj)
            else:
                for x in range(a, c + 1):
                    for y in range(b, d + 1):
                        self.cells.setdefault((x, y), []).append(obj)

    def nearby(self, x, y):
        return self.cells.get((math.floor(x / 10), math.floor(y / 10)), []) + self.large

    def vertical(self, at, ignore=None, floor=False, limit=200):
        """Nearest material below a point. Includes decks, roof edges and planters."""
        x, y, z = at
        best = None
        for obj in self.nearby(x, y):
            if obj is ignore or (floor and not obj.floor and not obj.mesh.startswith(('Tuff', 'Ironstone'))):
                continue
            if not (obj.lo[0] <= x <= obj.hi[0] and obj.lo[1] <= y <= obj.hi[1]
                    and obj.lo[2] <= z and obj.hi[2] >= z - limit):
                continue
            distance = obj.ray(at, (0, 0, -1), limit)
            if distance is not None:
                best, limit = obj, distance
        return (z - limit, best) if best else (None, None)

    def flag(self, kind, obj, pos, value=None, other=''):
        self.results.append([kind, obj if isinstance(obj, str) else obj.name,
                             *[round(float(x), 3) for x in pos],
                             '' if value is None else round(float(value), 3), other])

    def support(self, obj):
        if obj.floor or obj.role in ('tank', 'tank_trim', 'gate', 'falls', 'drop', 'effect'):
            return
        if re.search(r'cloud|cumulus|balloon|buoy|rope|lift_chair|chair_float|gondola_cabin|dust_puff|^Stars|^Earth|^Ring|^Link_lamp', obj.mesh, re.I):
            return
        if re.search('^Cabin_door_|^Portrait|^Deck_sign|^Kitchen_menu|^Sign_surf_school|^Sign_boat_hire', obj.mesh):
            return  # measured against the wall below
        p = obj.base
        if obj.role == 'backdrop' and obj.mesh.startswith(('Coconut', 'Wax_myrtle')):
            p = np.array(obj.mat.translation)  # trunks and leaves lean over the edges of the rocks
        ground, _ = self.vertical(p + (0, 0, .18), obj)
        if ground is not None and p[2] - ground < .18:
            return
        # A root under a hill can also have a lower surface beneath it.
        top, land = self.vertical(p + (0, 0, max(25, obj.size[2])), obj, True)
        if land and top > p[2]:
            if top - p[2] > max(.35, obj.size[2] * .55):
                tips = obj.world()
                tips = tips[tips[:, 2] > obj.hi[2] - .1]
                high = tips.mean(0)
                z, _ = self.vertical(high + (0, 0, 5), obj, True)
                if z is not None and z > obj.hi[2] - .25 * obj.size[2]:
                    self.flag('buried', obj, p, top - p[2], land.name)
            return
        heights = []
        for foot in obj.feet():
            z, base = self.vertical(foot + (0, 0, .5), obj)
            if z is not None:
                if foot[2] - z < .17:
                    return
                heights.append((foot[2] - z, base.name))
        if heights:
            gap, under = min(heights)
            self.flag('gap', obj, p, gap, under)
        else:
            self.flag('no floor', obj, p)

    def overlaps(self):
        # For neighbouring bulky objects, require actual intersecting faces.
        # Ground cover deliberately clusters. Ignore crowns touching above the road.
        seen = set()
        trees = {}
        for group in self.cells.values():
            group = [o for o in group if not o.floor and o.role in ('solid', 'knock', 'prop', 'plant', 'backdrop', 'far')
                     and o.size[2] > .75 and max(o.size[:2]) < 60 and min(o.size[:2]) > .25]
            for a, b in itertools.combinations(group, 2):
                if (a, b) in seen or (a.role == b.role == 'plant' and
                                       np.linalg.norm(a.base[:2]-b.base[:2]) > .25):
                    continue
                # Interlocking boulders make cliffs. Windows and trim belong
                # to their building even if its paint uses another mesh.
                if all(o.mesh.startswith(('Tuff', 'Ironstone', 'Rim_')) for o in (a, b)):
                    continue
                if any(o.mesh.startswith(other.mesh + '_') and o.mesh.endswith(('windows', 'trim', 'lamps'))
                       for o, other in ((a, b), (b, a))):
                    continue
                if abs(a.lo[2] - b.lo[2]) > max(a.size[2], b.size[2]):
                    continue
                inter = np.minimum(a.hi, b.hi) - np.maximum(a.lo, b.lo)
                if min(inter) < .25 or (inter / np.minimum(a.size, b.size)).min() < .3:
                    continue
                seen.add((a, b))
                for o in (a, b):
                    if o not in trees:
                        trees[o] = BVHTree.FromPolygons(o.world().tolist(), o.shape.f.tolist(), all_triangles=True)
                if trees[a].overlap(trees[b]):
                    self.flag('intersection', a, a.base, min(inter), b.name)

    def road(self, samples):
        for x, y, z in samples:
            height, obj = self.vertical((x, y, z + 3), limit=2.8)
            if obj and not obj.floor and obj.role not in ('drop', 'gate', 'tank', 'tank_trim'):
                if obj not in self.on_road:
                    self.on_road.add(obj)
                    self.flag('road', obj, (x, y, z), height - z)

    def walls(self):
        walls = [o for o in self.pieces if re.search('wall|hall|terminal|cabin|house|station|hangar|shop|tower', o.mesh, re.I)]
        for obj in self.pieces:
            if not re.search('^Cabin_door_|^Portrait|^Deck_sign|^Kitchen_menu|^Sign_surf_school|^Sign_boat_hire|Picture|Wall_sign|Menu_board', obj.mesh, re.I):
                continue
            # Check the span of the frame, including narrow wall uprights.
            # The open cabin door has a projecting leaf and water on the floor.
            v = obj.shape.v
            lo, hi = v.min(0), v.max(0)
            thin = int(np.argmin((hi - lo)[:2]))
            if obj.mesh.startswith('Cabin_door_'):
                thin = 1
                lo[0], hi[0] = -1.95, 1.95
            gaps = []
            for side in (-1, 1):
                distances = []
                for u in np.linspace(.03, .97, 17):
                    p = (lo + hi) * .5
                    p[1-thin] = lo[1-thin] * (1-u) + hi[1-thin] * u
                    p[thin] = hi[thin] if side == 1 else lo[thin]
                    d = (obj.mat.to_3x3() @ Vector((1-thin, thin, 0))).normalized() * side
                    start = obj.mat @ Vector(p) - d * .4
                    hits = [w.ray(start, d, 4) for w in walls if w is not obj]
                    distances.append(min((h - .4 for h in hits if h is not None), default=4))
                gaps.append(distances)
            best = min(gaps, key=lambda g: abs(g[len(g)//2]))
            if max(best) > .16 or min(best) < -.13 or min(best) > .04:
                detail = (min(best), best[len(best)//2], max(best))
                self.flag('wall', obj, obj.centre, max(best, key=abs), str([round(v, 2) for v in detail]))


def grid(name):
    raw = gzip.decompress((DATA / ('ground-' + name.lower() + '.bin.gz')).read_bytes())
    magic, _, w, h, cell, x0, y0, stages = struct.unpack_from('<4s7i', raw)
    assert magic == b'WBGR'
    n = w*h
    z = np.frombuffer(raw, '<i2', n, 32).reshape(h, w) / 100
    blocked = np.frombuffer(raw, 'u1', n, 32 + 2*n).reshape(h, w)
    at = 32 + 3*n
    for _ in range(stages):
        wave, water = struct.unpack_from('<ii', raw, at)
        far = np.frombuffer(raw, '<u2', n, at + 8).reshape(h, w)
        at += 8 + 2*n
        good = (blocked == 0) & (z > (water - 90)/100) & (far != 65535)
        yield wave, z, good, np.array([x0, y0])/100, cell/100


def from_start(dry, start, reach):
    """Flood dry cells with room to either side. A blocked outer rim keeps neighbour indices safe."""
    room = np.zeros_like(dry)
    room[1:-1, 1:-1] = (dry[1:-1, 1:-1] & dry[:-2, 1:-1] & dry[2:, 1:-1]
                         & dry[1:-1, :-2] & dry[1:-1, 2:])
    a, b = start
    seeds = np.zeros_like(room)
    seeds[max(0, b-reach):b+reach+1, max(0, a-reach):a+reach+1] = True
    # The start can be inside the garage. Take the largest connected area
    # touching the start region rather than jumping across a wall elsewhere.
    remaining = bytearray(room.tobytes())
    w = room.shape[1]
    largest = []
    for seed in np.flatnonzero(room & seeds).tolist():
        if not remaining[seed]:
            continue
        remaining[seed] = 0
        found = [seed]
        for i in found:
            for j in (i-1, i+1, i-w, i+w):
                if remaining[j]:
                    remaining[j] = 0
                    found.append(j)
        if len(found) > len(largest):
            largest = found
    home = np.zeros_like(room)
    home.flat[largest] = True
    return home


def tower_approaches(name, markers, stages, sites):
    """Keep a cell of clearance around a route from the start region.
    This is a grid screen for pinch points, not a substitute for a drive."""
    spawn = np.array(markers['PlayerStart']['matrix'])[:2, 3]
    for wave, height, dry, origin, cell in stages:
        start = np.floor((spawn - origin)/cell).astype(int)
        home = from_start(dry, start, math.ceil(10/cell))
        for row in sites:
            if wave < int(row['FromWave']):
                continue
            key = 'TowerSquare_%02d' % int(row['Site'])
            p = np.array(markers[key]['matrix'])[:3, 3]
            i, j = np.floor((p[:2] - origin)/cell).astype(int)
            if not (0 <= i < height.shape[1] and 0 <= j < height.shape[0]):
                yield name, row['Name'], p, wave
                continue
            r = math.ceil(5/cell)
            region = np.s_[max(0, j-r):j+r+1, max(0, i-r):i+r+1]
            y, x = np.ogrid[max(0, j-r):min(height.shape[0], j+r+1),
                            max(0, i-r):min(height.shape[1], i+r+1)]
            close = ((x-i)**2 + (y-j)**2)*cell**2 <= 25
            if not (close & home[region] & (abs(height[region]-p[2]) < 2)).any():
                yield name, row['Name'], p, wave


def round_checks(scene, name, markers):
    stages = list(grid(name))
    _, height, dry, origin, step = stages[-1]
    sites = rows('map_sites', name)
    routes = [(name, stages)]
    if name == 'Airport':
        routes.append(('airport-flight9', list(grid('airport-flight9'))))
    for level, layers in routes:
        for level_name, key, pos, wave in tower_approaches(level, markers, layers, sites):
            scene.flag('narrow approach', key, pos, wave, level_name)
    checked = json.loads((DATA / 'loot-checked.json').read_text())[name]
    digest = hashlib.sha256((DATA / ('ground-' + name.lower() + '.bin.gz')).read_bytes()).hexdigest()
    for table in ('map_sites', 'map_loot_spots', 'find_spots'):
        for i, row in enumerate(rows(table, name)):
            key = row['Name']
            x, y = float(row['X']), float(row['Y'])
            a, b = np.floor(([x, y] - origin) / step).astype(int)
            if not (0 <= a < dry.shape[1] and 0 <= b < dry.shape[0]):
                scene.flag('outside grid', key, (x, y, 0))
                continue
            z = height[b, a]
            if table == 'map_sites':
                mark = markers['TowerSquare_%02d' % int(row['Site'])]
                xyz = np.array(mark['matrix'])[:3, 3]
                if np.linalg.norm(xyz[:2] - [x, y]) > .2:
                    scene.flag('site moved', key, xyz)
                z = xyz[2]
            if table == 'map_loot_spots':
                z = float(row['Z'])
                old = checked['spots'][i] if i < len(checked['spots']) else {}
                if (digest != checked['grid'] or [old.get(k) for k in 'xyz'] != [x, y, z]
                        or old.get('border', 0) < 60 or old['starts'] < 8 or old['reached'] < 6
                        or 4*old['reached'] < old['starts'] or 10*old['stayed'] < 9*old['reached']):
                    scene.flag('drive again', key, (x, y, z))
            # A tower is used from beside the square. Test the approach, too.
            rr = math.ceil(4 / step)
            region = np.s_[max(0, b-rr):b+rr+1, max(0, a-rr):a+rr+1]
            access = [wave for wave, _, good, _, _ in stages if (good[region] & (abs(height[region] - z) < 2)).any()]
            if not access:
                scene.flag('no grid approach', key, (x, y, z))
            elif access[0] > int(row.get('FromWave', 1)):
                scene.flag('opens later', key, (x, y, z), access[0])
            floor, obj = scene.vertical((x, y, z + .3))
            if floor is None or z - floor > (2 if table == 'map_loot_spots' else .5):
                scene.flag('marker height', key, (x, y, z), z - floor if obj else None)
            ceiling, obj = scene.vertical((x, y, z + 2.5), limit=2)
            if obj:
                scene.flag('occupied', key, (x, y, z), ceiling - z, obj.name)
    if name == 'Airport':
        _, after, open_cells, _, _ = routes[-1][1][-1]
        for table in ('map_sites', 'map_loot_spots', 'find_spots'):
            for row in rows(table, name):
                x, y = float(row['X']), float(row['Y'])
                a, b = np.floor(([x, y] - origin)/step).astype(int)
                if 0 <= b < dry.shape[0] and 0 <= a < dry.shape[1] and dry[b, a] and not open_cells[b, a]:
                    scene.flag('flight 9 blocks cell', row['Name'], (x, y, after[b, a]))
    for road in rows('map_roads', name):
        route = np.array([[float(r['X']), float(r['Y'])] for r in rows('map_road_points', name) if r['Road'] == road['Road']])
        points = []
        for a, b in zip(route, route[1:]):
            length = np.linalg.norm(b-a)
            if not length:
                continue
            normal = np.array([a[1]-b[1], b[0]-a[0]]) / length
            for p in np.linspace(a, b, math.ceil(length*2), endpoint=False):
                for offset in np.arange(-2, 2.1, .5):
                    x, y = p + normal*offset
                    i, j = np.floor(([x, y] - origin) / step).astype(int)
                    if 0 <= j < dry.shape[0] and 0 <= i < dry.shape[1]:
                        points.append((x, y, height[j, i]))
        scene.road(points)


def box_surface(route, position):
    """RaceTrack::Around and At on the exported two-metre samples.
    The marker picks the lane. Its Z is discarded by RaceDirector."""
    line = np.asarray(route['points'])
    delta = np.diff(line[:, :2], axis=0)
    off = position[:2] - line[:-1, :2]
    t = np.clip((off * delta).sum(1) / (delta ** 2).sum(1).clip(1e-9), 0, 1)
    side = off - t[:, None] * delta
    k = np.argmin((side ** 2).sum(1))
    u = np.linalg.norm(side[k]) * (1 if delta[k, 1]*off[k, 0] >= delta[k, 0]*off[k, 1] else -1)
    def at(values):
        return values[k] + t[k] * (values[k+1] - values[k])
    half = at(route['half'])
    z = at(line[:, 2]) + u*at(route['bank']) - .095*(u/half)**2
    return z, u, half


def race_checks(scene, layout):
    import route as r
    s = np.arange(0, r.L, .5)
    x, y, t = r.line(s)
    widths = r.racing(s)
    for u in np.arange(-math.ceil(max(widths)), max(widths)+.1, .5):
        on = abs(u) < widths - .25
        z = r.surface(s[on], u)
        for i, (lip, *_) in enumerate(r.jumps):
            ramp = (s[on] > lip-20) & (s[on] <= lip)
            z[ramp] = r.ramp_z(i, s[on][ramp], u)
        scene.road(zip(x[on]+np.sin(t[on])*u, y[on]-np.cos(t[on])*u, z))
    for i in range(len(r.cuts)):
        length = r.cut_end(i) if hasattr(r, 'cut_end') else r.cutlen(i)
        d = np.arange(0, length, .5)
        widths = r.shortcut_width(i, d)
        for u in np.arange(-math.ceil(max(widths)), max(widths)+.1, .5):
            on = abs(u) < widths - .25
            scene.road(zip(*r.short(i, d[on], u)))
    items = []
    for key, mark in layout['markers'].items():
        if not key.startswith('Item'):
            continue
        position = np.array(mark['matrix'])[:3, 3]
        px, py = position[:2]
        z, u, half = box_surface(layout['route'], position)
        if abs(u) > half:
            scene.flag('item off road', key, (px, py, z), u)
        h, o = scene.vertical((px, py, z+1.85), limit=1.55)
        if o:
            # Compare the actual collection position. The original Down the Drain
            # can separately lift the drawing above its roof ramps at runtime.
            tag = 'pickup on roof ramp' if o.mesh.startswith('Floating_roof') else 'item obstructed'
            scene.flag(tag, key, (px, py, z+1.05), h-z, o.name)
        if any(math.dist((px, py, z), p) < 1.5 for p in items):
            scene.flag('items overlap', key, (px, py, z))
        items.append((px, py, z))


def report(path, rows):
    """Keep a complete review list and highlight only new or changed measurements on reruns."""
    header = ['check', 'object', 'x', 'y', 'z', 'metres_or_wave', 'other']
    current = sorted({tuple(map(str, row)) for row in rows})
    def write(target, records):
        temporary = target.with_suffix('.tmp')
        with temporary.open('w', encoding='utf8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(records)
        temporary.replace(target)
    if path.exists():
        with path.open(encoding='utf8', newline='') as f:
            reader = csv.reader(f)
            if next(reader, []) != header:
                raise ValueError(f'Unexpected report format in {path}. Choose another --out directory.')
            old = set(map(tuple, reader))
        added = [row for row in current if row not in old]
        write(path.with_name(path.stem + '-new.csv'), added)
        print(path.stem, len(added), 'new or changed observations')
    write(path, current)
    return len(current)


def inspect(name, output):
    with tempfile.TemporaryDirectory() as folder:
        layout, meshes = export(name, folder)
        scene = Scene(layout, meshes)
        for obj in scene.pieces:
            scene.support(obj)
        scene.overlaps()
        scene.walls()
        if name in MAPS:
            round_checks(scene, name, layout['markers'])
        else:
            race_checks(scene, layout)
        total = report(Path(output) / (name + '.csv'), scene.results)
        print(name, len(scene.pieces), 'placements, review', total, 'observations')


if __name__ == '__main__':
    if '--' in sys.argv:
        import bpy
        import numpy as np
        from mathutils import Matrix, Vector
        from mathutils.bvhtree import BVHTree
        if os.environ.get('WB_CHECK_MODULES'):
            sys.path.append(os.environ['WB_CHECK_MODULES'])
        sys.dont_write_bytecode = True
        inspect(*sys.argv[sys.argv.index('--') + 1:])
    else:
        main()
