#!/usr/bin/env python3
"""Plays Road Trip many times and says in two lines how it went.

    make -C harness GAME=../Game/Source/WipeoutBuggy OUT=build          builds it once
    python3 harness/trip_count.py <driver> <how many> <level> [route=LastCall] [car=Dragster] [shop] [at=4] [Name=value]

Drivers: new (beginner), player (average), good, ram, shy, worker (does every job),
         evening (first evening at the keyboard), regular (human regular), fan (genre fan).
Levels: Easy, Medium, Hard, Wipeout.
Routes, cars: the names in data/trip_routes.csv and data/trip_cars.csv. shop: everything bought. at: trips at the same time.
The rows per trip stay in /tmp/trip-count.txt: what did the damage, the bosses' seconds and every minute are in there.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 4: sys.exit(__doc__)
driver, count, level, rest = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
env, lines = {**os.environ, 'TRIP_LEVEL': level, 'HARNESS_AT_ONCE': str(os.cpu_count() or 4)}, []
for r in rest:
    k, _, v = r.partition('=')
    if k == 'route': env['TRIP_ROUTE'] = v
    elif k == 'car': env['TRIP_CAR'] = v
    elif k == 'at': env['HARNESS_AT_ONCE'] = v
    elif k == 'shop': env['TRIP_SHOP'] = '1'
    else: lines.append(r)
text = subprocess.run([os.path.join(HERE, 'build', 'play'), 'trips', os.path.join(HERE, '..'), driver, count, '1340', *lines], env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True).stdout
open('/tmp/trip-count.txt', 'w').write(text)
R = [json.loads(l) for l in text.splitlines() if l.startswith('{')]
if not R: sys.exit(text or 'Nothing came back. Is harness/build/play there?')
mean = lambda k: sum(r[k] for r in R) / len(R)
print(f"{' '.join(sys.argv[1:])}: won {sum(r['won'] for r in R)} of {len(R)}, wrecked {sum(r['wrecked'] for r in R)}, {mean('seconds'):.0f} s, level {mean('level'):.0f}, {mean('bosses'):.1f} bosses")
long = max(len(r['minutes']) for r in R); at = lambda i, k: [r['minutes'][i][k] for r in R if len(r['minutes']) > i]
print('   health by minute', [round(sum(at(i, 'health')) / len(at(i, 'health'))) for i in range(long)])
