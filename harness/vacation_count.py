#!/usr/bin/env python3
"""Lets a robot drive whole vacations of Road Trip and says how many came home, and which stops cost the most wrecks.

    python3 harness/vacation_count.py [driver] [count] [vacation or all] [stamps=0] [at=4]
"""
import csv, json, os, pathlib, subprocess, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent
plain = [a for a in sys.argv[1:] if '=' not in a]; more = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
who, count, which = (plain + ['player', '8', 'all'][len(plain):])[:3]
names = [r['Name'] for r in csv.DictReader(open(HERE.parent / 'data/trip_vacations.csv'))] if which == 'all' else [which]
def one(job):
    name, seed = job
    env = {**os.environ, 'TRIP_VACATION': name, 'TRIP_WHO': who, 'TRIP_FIRST_SEED': str(seed), 'TRIP_STAMPS': more.get('stamps', '0')}
    out = subprocess.run([HERE / 'build/play', 'tripmore', HERE.parent, 'vacations'], env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True).stdout
    return next((json.loads(l) for l in out.splitlines() if l.startswith('{"vacation"')), None)
stops = defaultdict(lambda: [0, 0, 0])
with ThreadPoolExecutor(int(more.get('at', os.cpu_count() or 4))) as pool:
    for name in names:
        rows = [r for r in pool.map(one, [(name, s) for s in range(1, int(count) + 1)]) if r]
        if not rows: print(name, 'nothing came back'); continue
        for r in rows:
            for title, won, took in r['stops']: s = stops[title]; s[0] += 1; s[1] += won; s[2] += took
        print(f"{name:14} home {sum(r['done'] for r in rows):2} of {len(rows)}, wrecks {sum(r['wrecks'] for r in rows) / len(rows):.1f}, {sum(r['seconds'] for r in rows) / len(rows) / 60:.0f} minutes", flush=True)
for title, (n, won, took) in sorted(stops.items(), key=lambda x: x[1][1] / x[1][0]): print(f'  {title:18} {won:3} of {n:3} done, {took / n:4.0f} s')
