"""memory.py <growth.json> <laps>: what each map had in memory on its second visit and on its last, and whether it climbs.

The first visit doesn't count, because much is loaded once and kept on purpose. Exit code 1 when visits are missing,
the counts of objects or components are higher at the end than on lap 2, or the memory in use climbs by more than 20 MB a lap.
"""
import json, sys

laps = int(sys.argv[2])
try:
    visits = json.load(open(sys.argv[1], encoding='utf-8-sig'))['maps']
except Exception as e:
    print("the report can't be read, " + type(e).__name__)
    sys.exit(1)
by_map = {}
for v in visits:
    by_map.setdefault(v.get('map', '?'), []).append(v)
bad = 0
print(f"{len(visits)} visits, {len(by_map)} maps")
for name, seen in by_map.items():
    if len(seen) != laps:
        print(f"{name}: {len(seen)} visits instead of {laps}")
        bad = 1
    if len(seen) < 3:
        continue
    second, last, n = seen[1], seen[-1], len(seen) - 2
    line = f"{name:14}"
    for key, unit in (('objects', ''), ('components', ''), ('used_mb', ' MB')):
        a, b = second.get(key, 0), last.get(key, 0)
        line += f"  {key.replace('_mb', '')} {a:,.0f} -> {b:,.0f}{unit} ({(b - a) / n:+,.1f} a lap)"
    print(line)
    for key in ('objects', 'components'):
        row = [v.get(key, 0) for v in seen[1:]]
        if row[-1] > row[0]:
            steady = all(y >= x for x, y in zip(row, row[1:]))
            print(f"   {key.upper()} ARE LEFT BEHIND on {name}: " + ' '.join(f'{x:,.0f}' for x in row) + ('   (more on every lap)' if steady else '   (up and down)'))
            bad = 1
    used = [v.get('used_mb', 0) for v in seen[1:]]
    if (used[-1] - used[0]) / n > 20:
        print(f"   MEMORY CLIMBS on {name} by more than 20 MB a lap: " + ' '.join(f'{x:,.0f}' for x in used))
        bad = 1
if not bad:
    print('nothing is left behind by a change of level: the counts are no higher at the end than on lap 2, and memory climbs by less than 20 MB a lap')
sys.exit(bad)
