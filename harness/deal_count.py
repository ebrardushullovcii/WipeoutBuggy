#!/usr/bin/env python3
"""Compares roadside deal policies (off, never, always, clever, default) on identical Road Trip seeds.

    python3 harness/deal_count.py <policy> <count> <level> [route=CoastRoad] [only=BloodChest] [from=1] [out=/tmp/deals.jsonl] [driver=player]
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 4:
    sys.exit(__doc__)

policy, count, level, rest = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4:]
env = {**os.environ, 'TRIP_LEVEL': level, 'HARNESS_AT_ONCE': str(os.cpu_count() or 4)}
route, only, first_seed, out_path, driver = 'CoastRoad', '', 1, '', 'player'
extra = []
for item in rest:
    k, _, v = item.partition('=')
    if k == 'route': route = v
    elif k == 'only': only = v
    elif k == 'from': first_seed = int(v)
    elif k == 'out': out_path = v
    elif k == 'driver': driver = v
    elif k == 'at': env['HARNESS_AT_ONCE'] = v
    elif k == 'shop': env['TRIP_SHOP'] = '1'
    else: extra.append(item)

env['TRIP_ROUTE'] = route
env['TRIP_FIRST_SEED'] = str(first_seed)
if only:
    env['TRIP_DEAL_ONLY'] = only
if policy == 'off':
    extra.append('Deals=0')
elif policy in ('never', 'always', 'clever'):
    env['TRIP_DEALS'] = policy
elif policy != 'default':
    sys.exit(f'Unknown policy: {policy}')

cmd = [os.path.join(HERE, 'build', 'play'), 'trips', os.path.join(HERE, '..'), driver, str(count), '1340', *extra]
proc = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
rows = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith('{')]
if not rows:
    sys.exit(proc.stdout or 'No trip JSON rows returned.')
if out_path:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, 'a', encoding='utf-8') as f:
        for line in proc.stdout.splitlines():
            if line.startswith('{'):
                f.write(line + '\n')

n = len(rows)
won = sum(1 for r in rows if r.get('won'))
wrecked = sum(1 for r in rows if r.get('wrecked'))
mean = lambda key: sum(r.get(key, 0) for r in rows) / n
tag = f'{policy}' + (f'({only})' if only else '')
print(
    f'{tag} {driver} {route} {level} seeds {first_seed}..{first_seed + count - 1}: '
    f'won {won}/{n} ({100.0 * won / n:.1f}%), wrecked {wrecked}/{n}, '
    f'{mean("seconds"):.0f}s, lvl {mean("level"):.1f}, bosses {mean("bosses"):.1f}, '
    f'taken {mean("dealsTaken"):.2f}, skipped {mean("dealsSkipped"):.2f}'
)
