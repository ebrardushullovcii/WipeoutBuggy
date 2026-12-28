"""Generate and score -RoundTest=drives runs. See docs/bouncing.md."""
import csv
import json
import itertools
import math
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / 'data'
SIZES = (1, 1.25, 1.5, 1.8)
SPEEDS = (5, 10, 15, 20, 25, 30)


def table(name):
    with (DATA / (name + '.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def spots(level):
    if level == 'Dam':  # marked in the level, art/map-dam/source/design.py
        return dict(Sandcastle=(-172, -74), Wheel=(-66, -116), GoldenDuck=(-296, 112))
    return {r['Kind']: (float(r['X']), float(r['Y'])) for r in table('find_spots') if r['Map'] == level}


def crossing(name, centre, radius, angle, speed=15, size=1.8, offset=0, **extra):
    x, y = centre
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    path = [[x + c * r - s * offset, y + s * r + c * offset] for r in (radius, -8)]
    return dict(name=name, path=path, v0=speed, size=size, gas=1, z=90,
                time=round(radius / min(12, speed) + .55, 2), **extra)


def runs(level):
    if level == 'DamDry':
        yield from (run for run in runs('Dam') if run['name'].startswith('platform_'))
        return
    places = spots(level)
    hill = places['Sandcastle']
    if level == 'Coast':
        for size in SIZES:
            for v in SPEEDS:
                for route, angle, side in [('stairs', 0, 0), ('sand', 45, 0), ('angle', 20, -4)]:
                    for fit in (False, True):
                        yield crossing(f'{route}_{size}_{v}_{int(fit)}', hill, 21, angle, v, size, side,
                                       fit=fit, calm=int(fit))
            for v in (0, *SPEEDS):
                for calm in (0, 1):
                    yield dict(name=f'drop_{size}_{v}_{calm}', path=[[-80, 0], [90, 0]], z=151, v0=v,
                               gas=0, toss=8.5, size=size, props=[['plate', 0, 0]], time=4.5, calm=calm)
        for car in [r['Name'] for r in table('cars')] + ['ShoppingCart']:
            for size in SIZES:
                yield crossing(f'car_{car}_{size}', hill, 21, 0, size=size, car=car, fit=True, calm=1)
    for deg in range(0, 360, 30):
        yield crossing(f'hill_{deg}', hill, 29 if level == 'Dam' else 20, deg, car='Buggy', fit=True, calm=1)
    for key in ('GoldenDuck', 'Wheel'):
        for deg in range(0, 360, 90):
            yield crossing(f'{key}_{deg}', places[key], 9, deg)
    for site in table('map_sites'):
        if site['Map'] == level:
            yield crossing('platform_' + site['Site'], (float(site['X']), float(site['Y'])), 10, 0)
    for label, cm, pitch in [('kerb', 12, 0), ('step', 25, 0), ('ramp', 165, 20)]:
        yield dict(name=label, path=[[-80, 0], [90, 0]], z=151, v0=15, gas=1, size=1.8,
                   props=[['plate', cm, pitch]], time=1.45)


def rebounds(trace):
    # DriveTest's summary skips hops shorter than .25 s. Use the wheel
    # contacts instead, measuring peaks above the buggy's resting height.
    flights = []
    for up, rows in itertools.groupby(trace, lambda r: r['wheels'] == 0):
        if up:
            samples = list(rows)
            if samples[-1]['t'] - samples[0]['t'] >= .08:
                flights.append(round(max(p['z'] for p in samples) - 150.82, 2))
    return flights[1:]  # leave out the launch


def read_result(base):
    rows = {}
    with base.with_suffix('.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            rows.setdefault(r.pop('run'), []).append({k: float(v) for k, v in r.items()})
    reports = {r['name']: r for r in json.loads(base.with_suffix('.json').read_text(encoding='utf-8-sig'))['runs']}
    return rows, reports


def score(level, base, dry=None):
    places = spots(level)
    rows, reports = read_result(base)
    if level == 'Dam' and dry:
        dry_rows, dry_reports = read_result(dry)
        for name, report in reports.items():
            if name.startswith('platform_') and any(t.startswith('deep water') for t in report['troubles']):
                print(name, 'flooded at the start, using the drained approach')
                rows[name], reports[name] = dry_rows[name], dry_reports[name]
    bad = []
    counts = {}
    for run in runs(level):
        name = run['name']
        trace, report = rows[name], reports[name]
        group = name.split('_')[0]
        counts[group] = counts.get(group, 0) + 1
        if group == 'drop':
            jumps = report['jumps']
            if not jumps or report['recoveries']:
                bad.append(name)
                continue
            again = rebounds(trace)
            print(name, len(again), again)
            if run['calm']:
                v = run['v0']
                before = rebounds(rows[name[:-1] + '0'])
                if v <= 5 and (again or not before or (v == 0 and jumps[0]['big_air'])):
                    bad.append(name)
                if v == 10 and not (before and len(again) == 1 and 0 < again[0] < before[0]):
                    bad.append(name)
                if v >= 15 and (len(again) != len(before) or not again or abs(again[0] - before[0]) > .08):
                    bad.append(name)
            continue
        (x, y), (tx, ty) = run['path']
        dx, dy = tx - x, ty - y
        along = [((p['x'] - x) * dx + (p['y'] - y) * dy) / math.hypot(dx, dy) for p in trace]
        reached = max(along)
        if group in ('stairs', 'sand', 'angle', 'car'):
            # From 3 m before the toe through the first 3 m on the hill.
            samples = [math.sqrt(max(0, p['speed'] ** 2 - p['vz'] ** 2))
                       for p, a in zip(trace, along) if 3 <= a <= 9]
            kept = min(samples, default=0) / max(.01, samples[0] if samples else 0)
            print(name, round(kept, 3), round(reached, 2), report['contact'])
            if not run['fit']:
                continue
            cx, cy = places['Sandcastle']
            near = min(math.hypot(p['x'] - cx, p['y'] - cy) for p in trace)
            if kept < .75 or near > 5.6 or report['recoveries']:
                bad.append(name)
        elif reached < (15 if group == 'hill' else 8) or report['recoveries']:
            print('Inspect', name, round(reached, 2), report['contact'])
            bad.append(name)
    print(level, counts, 'check', bad)
    return bool(bad)


if __name__ == '__main__':
    if len(sys.argv) == 2:
        print(json.dumps(dict(runs=list(runs(sys.argv[1]))), indent=1))
    else:
        sys.exit(score(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv) > 3 else None))
