#!/usr/bin/env python3
"""Measures Endless Laps distribution in batches so long counts never time out.

    python3 harness/lap_count.py [driver] [count] [level] [route=CoastRoad] [car=Buggy] [shop] [from=1] [batch=20] [seconds=4800] [out=/tmp/lap-count.jsonl] [Key=Val ...]
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
driver = args[0] if len(args) > 0 else 'good'
total = int(args[1]) if len(args) > 1 else 24
level = args[2] if len(args) > 2 else 'Medium'
rest = args[3:]

env = {**os.environ, 'TRIP_LEVEL': level, 'HARNESS_AT_ONCE': str(os.cpu_count() or 4)}
start_seed, batch_size, seconds, out_path, extra = 1, 20, '4800', '/tmp/lap-count.jsonl', []
for r in rest:
    k, sep, v = r.partition('=')
    if k == 'route': env['TRIP_ROUTE'] = v
    elif k == 'car': env['TRIP_CAR'] = v
    elif k == 'shop': env['TRIP_SHOP'] = '1'
    elif k == 'at': env['HARNESS_AT_ONCE'] = v
    elif k == 'from': start_seed = int(v)
    elif k == 'batch': batch_size = int(v)
    elif k == 'seconds': seconds = v
    elif k == 'out': out_path = v
    else: extra.append(r)

rows = []
with open(out_path, 'w') as out_f:
    done = 0
    while done < total:
        n = min(batch_size, total - done)
        b_env = {**env, 'TRIP_SEED_FROM': str(start_seed + done)}
        proc = subprocess.run(
            [os.path.join(HERE, 'build', 'play'), 'trips', os.path.join(HERE, '..'), driver, str(n), seconds, *extra],
            env=b_env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
        )
        for line in proc.stdout.splitlines():
            if line.startswith('{'):
                out_f.write(line + '\n')
                rows.append(json.loads(line))
        out_f.flush()
        done += n
        print(f"batch done: {len(rows)}/{total} rows", flush=True)

if not rows:
    sys.exit('No trips returned.')

won = sum(1 for r in rows if r['won'])
wrecked = sum(1 for r in rows if r['wrecked'])
laps = [r.get('lap', 0 if not r['won'] else 1 + int(max(0, r['seconds'] - 1200) // 300)) for r in rows]
laps_sorted = sorted(laps)
won_laps = sorted(l for r, l in zip(rows, laps) if r['won'])
hist = {}
for l in laps:
    hist[l] = hist.get(l, 0) + 1
in_3_8 = sum(1 for l in won_laps if 3 <= l <= 8)
ge_12 = sum(1 for l in laps if l >= 12)
max_peak = max(r['peak'] for r in rows)
mean_sec = sum(r['seconds'] for r in rows) / len(rows)

print(f"{driver} {len(rows)} {level} ({' '.join(rest)}): won {won}/{len(rows)} ({100*won/len(rows):.1f}%), wrecked {wrecked}/{len(rows)}, mean {mean_sec:.0f}s, max_peak={max_peak}")
if won_laps:
    p10 = won_laps[len(won_laps) // 10]
    med = won_laps[len(won_laps) // 2]
    p90 = won_laps[(len(won_laps) * 9) // 10]
    print(f"  laps (won={len(won_laps)}): min={won_laps[0]}, p10={p10}, median={med}, p90={p90}, max={won_laps[-1]}, in [3..8]={in_3_8}/{len(won_laps)} ({100*in_3_8/len(won_laps):.1f}%), >=12: {ge_12}/{len(rows)}")
print("  lap histogram:", dict(sorted(hist.items())))
