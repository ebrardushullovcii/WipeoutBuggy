"""table.py places.json: prints the README table of weapon places. Plain Python."""
import json, sys
f = lambda v: ('%.2f' % v).replace('-', '−') if abs(v) > .004 else '0'
print('| Part | First place | X | Y | Z | Turn | Others |\n|---|---|---:|---:|---:|---:|---|')
for n, q in json.load(open(sys.argv[1]))['parts'].items():
    a, *b = q['places']; print('| `%s` | %s | %s | %s | %s | %d° | %s |' % (n.replace('Ant_L', 'Ant_L`, `Ant_R'), a['name'], *map(f, a['at']), a['turn_z'], ', '.join(p['name'][0].lower() + p['name'][1:] for p in b) or '–'))
