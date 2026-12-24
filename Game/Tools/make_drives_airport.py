"""Writes Tests/drives-Airport.json from the tables in data/ and the airport's plan. Run: python make_drives_airport.py
Then: .\\Test-Drive.ps1 -Map Airport"""
import csv, json, math, os
here = os.path.dirname(os.path.abspath(__file__)); runs = []
table = lambda n: [r for r in csv.DictReader(open(os.path.join(here, '..', '..', 'data', n + '.csv'), encoding='utf8')) if r['Map'] == 'Airport']
turn = lambda d: (math.cos(math.radians(d)), math.sin(math.radians(d)))
NEW, FAST = 16.7, 21  # m/s: a new car, and one with good upgrades


def run(name, path, **k): runs.append(dict(name=name, path=[[round(float(v), 2) for v in p[:2]] for p in path], **k))


def line(x, y, deg, *at, aside=0):
    c, s = turn(deg); return [[x + c * a - s * aside, y + s * a + c * aside] for a in at]


def road(n, back=False):
    pts = [(float(r['X']), float(r['Y'])) for r in table('map_road_points') if int(r['Road']) == n]; out = [pts[0]]
    for p in pts:
        if math.dist(p, out[-1]) > 7: out.append(p)
    out = [p for p in out if math.hypot(*p) > 24]
    return out[::-1] if back else out


both = (('new', NEW), ('fast', FAST))
# The four roads both ways over their belts, and through the garage
for n in range(1, 5): run(f'road_{n}_in', road(n), speed=16, time=45); run(f'road_{n}_out', road(n, True), speed=FAST, time=45)
run('garage', [[0, -52], [0, -24], [0, 6], [0, 40]], speed=14, time=14); run('garage_fast', [[0, -66], [0, -20], [0, 10], [0, 50]], speed=20, v0=14, time=9)
# The runway with its six humps, both ways
for label, a in (('west', (250, 150, 50, -50, -150, -225)), ('east', (-225, -150, -50, 50, 150, 250))):
    for who, v in both: run(f'runway_{label}_{who}', [(x, -132) for x in a], speed=v, v0=10, time=40)
# Across the three terminal roofs, and over each from the side
for who, v in both: run(f'terminal_{who}', [(-100, 160), (-54, 168), (0, 174), (54, 168), (100, 160)], speed=v, v0=12, time=16)
for i, (x, y) in enumerate([(-54, 168), (0, 174), (54, 168)], 1):
    for k in range(2): run(f'roof_{i}_{k}', line(x, y, 90 + 180 * k, -42, -14, 0, 14, 42), speed=NEW, v0=10, time=9)
# The parked planes, the boarding stairs and the suitcases from several sides
for i, (x, y) in enumerate([(104, -16), (-206, 8), (-96, -206), (12, -208)], 1):
    for k in range(4): run(f'plane_{i}_{k}', line(x, y, 20 + 90 * k, -40, -14, 0, 14, 40), speed=NEW, v0=10, time=9)
for k in range(4): run(f'stairs_{k}', line(228, -10, 90 * k, -46, -16, 0, 16, 46), speed=FAST, v0=12, time=9)
for i, (x, y) in enumerate([(-200, 176), (-160, 188), (-120, 200), (126, 200), (166, 188)], 1):
    for k in range(3): run(f'suitcase_{i}_{k}', line(x, y, 15 + 120 * k, -30, -10, 0, 10, 30), speed=NEW, v0=10, time=7)
# Into the engine test. It shoots the car across the map
for k in range(3): run(f'engine_{k}', line(-250, -132, 120 * k, -40, -20, 0) + [[160, 4], [180, 10]], speed=15, v0=9, time=17)
# Straight across every belt, over its button
for r in table('map_zones'):
    if r['Kind'] != 'BeltButton': continue
    x, y = float(r['X']), float(r['Y']); n = int(r['Name'][-1]); inward = math.degrees(math.atan2(-y, -x))
    for k in range(2): run(f'button_{n}_{k}', line(x, y, inward + 90 * k, -34, -12, 0, 12, 34), speed=NEW, v0=10, time=8)
# On and off every linked group of squares
groups = {}
for r in table('map_sites'):
    if r['Group'] != '0': groups.setdefault(int(r['Group']), []).append((float(r['X']), float(r['Y'])))
for g, q in sorted(groups.items()):
    x, y = (sum(p[i] for p in q) / len(q) for i in (0, 1))
    for k in range(2): run(f'square_{g:02}_{k}', line(x, y, 20 + 90 * k, -19, 0, 17), speed=13, v0=9, time=6)
for s in range(1, 9): run(f'wild_{s}', [[0, -60], [0, -40]] if s % 2 else [[-60, 40], [-60, 60]], random=s, v0=5, time=60)
json.dump(dict(note='Points are [east, north] in metres. Speeds are m/s.', runs=runs), open(os.path.join(here, '..', 'Tests', 'drives-Airport.json'), 'w'), separators=(',', ':'))
print(len(runs), 'runs,', round(sum(r['time'] for r in runs)), 'seconds of driving')
