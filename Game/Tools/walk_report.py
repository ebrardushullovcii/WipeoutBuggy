"""Says how surfers walk, from what the game writes with -WalkTape: who hangs somewhere, goes through walls, floats, sinks, piles up or never arrives, and which sides they come from.

  python walk_report.py <Map>-<anything>.tape [more tapes]     needs numpy

Record one like this, without pictures. On a map's own waves it plays about 6 times as fast as real:
  UnrealEditor-Cmd WipeoutBuggy.uproject /Game/Maps/Corn -game -nullrhi -unattended -nosound -benchmark -UseFixedTimeStep -FPS=30
    -RoundTest=idle -Waves=Corn -WalkArrive -WalkShare=75 -WalkTape=<full path>/Corn-first.tape
All switches are in WalkTape.h. Places are in the axes of data/map_*.csv, in metres."""
import collections, csv, gzip, os, struct, sys
import numpy as np

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data')
ROW = np.dtype([('id', '<i4'), ('kind', 'u1'), ('mood', 'u1'), ('road', 'u1'), ('bits', 'u1'), ('x', '<i2'), ('y', '<i2'), ('z', '<i2'), ('floor', '<i2'), ('left', '<u2'), ('sec', '<u2')])
MOODS = 'Walk Chase GoHome HitTank HitTower Ride Slide GetUp Fly Cheer Held Gather Roam'.split()  # ESurferMood
WALK, CHASE, HOME, TANK, ROAM = 0, 1, 2, 3, 12
AIR, WALL, BUSY = 8, 16, 32
SIDES = 'E NE N NW W SW S SE'.split()
BOSSES = {'SurfVan', 'BoardGiant', 'KiteCaptain', 'SharkRider', 'SurferKing'}
STANDS = {'MelonDad'}  # throws from 52 m on purpose


def rows(name):
    with open(os.path.join(DATA, name), encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def ground(name):
    """Where people can walk at any height of the water, see "Walking grids" in data/README.md."""
    raw = gzip.open(os.path.join(DATA, f'ground-{name.lower()}.bin.gz')).read()
    _, w, h, cell, x0, y0, stages = struct.unpack('<7i', raw[4:32])
    n, at = w * h, 32
    z = np.frombuffer(raw, '<i2', n, at); at += 2 * n
    solid = np.frombuffer(raw, 'u1', n, at); at += n
    dry = np.zeros(n, bool)
    for _ in range(stages):
        water = struct.unpack('<2i', raw[at:at + 8])[1]; at += 8
        far = np.frombuffer(raw, '<u2', n, at); at += 2 * n
        dry |= (far != 65535) & ((far == 0) | ((solid == 0) & (z > water - 90)))
    return dry.reshape(h, w), x0 / 100, y0 / 100, cell / 100


def places(x, y, size=4, top=6):
    c = collections.Counter(zip((np.round(x / size) * size).astype(int).tolist(), (np.round(y / size) * size).astype(int).tolist()))
    return ', '.join(f'{x} {y}: {n}' for (x, y), n in c.most_common(top)) or '-'


def report(file):
    name = os.path.basename(file).split('-')[0]
    a = np.fromfile(file, ROW, count=os.path.getsize(file) // ROW.itemsize)
    kinds = open(file + '.txt', encoding='utf-8-sig').read().split('\n')[0].split(',')[1:]
    car, a = a[a['id'] == -1], a[a['id'] != -1]
    a = a[np.argsort(a['id'], kind='stable')]
    row = next(r for r in rows('maps.csv') if r['Name'] == name)
    tx, ty = float(row['TankX']), float(row['TankY'])
    x, y, z, floor, sec, mood = a['x'] / 50, a['y'] / 50, a['z'] / 100, a['floor'] / 100, a['sec'].astype(int), a['mood']
    ids, first, n = np.unique(a['id'], return_index=True, return_counts=True)
    last, kind = first + n - 1, np.array([kinds[k] for k in a['kind'][first]])
    foot, r = (a['bits'] & AIR) == 0, np.hypot(x - tx, y - ty)
    arrived, left_road = np.logical_or.reduceat(mood == TANK, first), np.logical_or.reduceat(mood == ROAM, first)
    lived, there = sec[last] - sec[first], sec[last] < sec.max() - 1
    walker = kind != 'CarHunter'
    print(f'\n=== {os.path.basename(file)}: {len(ids)} people in {sec.max() / 60:.0f} minutes')
    print(f'  reached the tank: {100 * arrived[walker].mean():.1f}%, left the road: {100 * left_road[walker].mean():.0f}%')
    if arrived.any(): print(f'  seconds until they are gone again: {np.median(lived[arrived]):.0f} in the middle, {np.percentile(lived[arrived], 95):.0f} for the slowest twentieth, {lived[arrived].max()} at most')

    def sides(which):
        """From which side each of them comes within 40 m of the tank for the first time."""
        near = np.where(which & (r < 40))[0]
        k = near[np.unique(a['id'][near], return_index=True)[1]]
        p = np.bincount((np.degrees(np.arctan2(y[k] - ty, x[k] - tx)) % 360 / 45).astype(int) % 8, minlength=8)
        return p, len(k)
    for title, which in [('all', np.ones(len(a), bool)), ('last third of the time', sec > sec.max() * 2 / 3)] + [(f'road {q + 1}', a['road'] == q) for q in range(4)]:
        p, many = sides(which)
        if many >= 50: print(f"  sides, {title}: " + ' '.join(f'{s} {100 * v / many:.0f}' for s, v in zip(SIDES, p)) + f'% of {many}, the busiest two {100 * np.sort(p)[-2:].sum() / many:.0f}%')

    # Six seconds on the spot although they want to walk and nobody holds them. Whoever waits beside the car or throws from there does it on purpose.
    walks = np.isin(mood, (WALK, HOME, ROAM)) & foot & ((a['bits'] & BUSY) == 0) & ~np.isin(a['kind'], [i for i, k in enumerate(kinds) if k in STANDS])
    if len(car): walks &= np.hypot(x - np.interp(sec, car['sec'], car['x'] / 50), y - np.interp(sec, car['sec'], car['y'] / 50)) > 12
    s = 12
    sums = np.r_[0, np.cumsum(walks)]
    i = np.where(a['id'][:-s] == a['id'][s:])[0]
    i = i[sums[i + s + 1] - sums[i] == s + 1]
    i = i[np.hypot(x[i + s] - x[i], y[i + s] - y[i]) < 4]
    print(f"  hung for 6 s: {len(np.unique(a['id'][i]))} people, half seconds by place: {places(x[i], y[i])}")
    b = ((a['bits'] & WALL) > 0) & (r > 18)
    print(f"  through something upright, away from the tank: {b.sum()} times, {places(x[b], y[b])}")
    ground_ok = foot & (floor > -300) & (r > 18) & np.isin(mood, (WALK, CHASE, HOME, TANK, 4, 11, ROAM))
    for title, q in (('floated more than 0.6 m', ground_ok & (z - floor > .6)), ('sank more than 0.6 m', ground_ok & (floor - z > .6)), ('nothing below them', foot & (floor < -300))):
        print(f'  {title}: {q.sum()} of {ground_ok.sum()} moments, {places(x[q], y[q])}')
    dry, x0, y0, cell = ground(name)
    u, v = ((x - x0) / cell).astype(int), ((y - y0) / cell).astype(int)
    inside = (u >= 0) & (v >= 0) & (u < dry.shape[1]) & (v < dry.shape[0])
    off = foot & (r > 18) & ~(inside & dry[np.clip(v, 0, dry.shape[0] - 1), np.clip(u, 0, dry.shape[1] - 1)])
    print(f'  where nobody should walk: {100 * off.sum() / max(foot.sum(), 1):.2f}% of the time, {places(x[off], y[off])}')
    q = foot & (r > 25)
    spots, many = np.unique(np.c_[sec[q], np.floor(x[q]), np.floor(y[q])].astype(int), axis=0, return_counts=True)
    k = np.argsort(-many)[:5]
    print('  most in one square metre: ' + ', '.join(f'{spots[j][1]} {spots[j][2]}: {many[j] / 2:.0f}' for j in k))
    for k in np.where(np.isin(kind, list(BOSSES)))[0]: print(f"  {kind[k]}: road {a['road'][first[k]] + 1}, " + (f'at the tank, {lived[k]} s in all' if arrived[k] else f'NOT at the tank after {lived[k]} s, last seen {r[last[k]]:.0f} m away at {x[last[k]]:.0f} {y[last[k]]:.0f}'))
    lost = np.where(walker & ~arrived & there & (lived > 390) & ~np.isin(kind, list(STANDS)))[0]
    if len(lost): print(f'  after 390 s still not there: {len(lost)}, last seen {places(x[last[lost]], y[last[lost]])}')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    for tape in sys.argv[1:]: report(tape)
