#!/usr/bin/env python3
"""Drives trips of the day (or week, or surprises) with nothing bought and says which medals came.

    python3 harness/day_count.py [driver] [times] [Day|Week|Mix] [how many] [first]
"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
who, times, kind, many = (sys.argv[1:] + ['player', '8', 'Day', '24'][len(sys.argv) - 1:])[:4]
today = int(time.time() // 86400); first = int(sys.argv[5]) if len(sys.argv) > 5 else {'Day': today, 'Week': (today + 3) // 7, 'Mix': 1}[kind]
total = [0] * 4
for i in range(int(many)):
    name = f'{kind}@{first + i}'
    out = subprocess.run([os.path.join(HERE, 'build/play'), 'trips', os.path.join(HERE, '..'), who, times, '1500'], env={**os.environ, 'TRIP_DARE': name}, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True).stdout
    R = [json.loads(l) for l in out.splitlines() if l.startswith('{"dare"')]
    if not R: print(name, 'nothing came back'); continue
    m = [sum(r['medal'] >= k for r in R) for k in (1, 2, 3)]
    for r in R: total[r['medal']] += 1
    print(f"{name:10} {R[0]['title'][:38]:38} {R[0]['car']:16} bronze {m[0]:2}, silver {m[1]:2}, gold {m[2]:2} of {len(R)}, {sum(r['seconds'] for r in R) / len(R):4.0f} s", flush=True)
n = sum(total) or 1
print(f'all: none {total[0] / n:.0%}, bronze {total[1] / n:.0%}, silver {total[2] / n:.0%}, gold {total[3] / n:.0%}')
