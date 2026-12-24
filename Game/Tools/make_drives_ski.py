"""Writes Tests/drives-Ski.json from the tables in data/ and the ski valley's slopes. Run: python make_drives_ski.py
Then: .\\Test-Drive.ps1 -Map Ski"""
import csv, json, math, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); runs = []
table = lambda n: [r for r in csv.DictReader(open(os.path.join(root, 'data', n + '.csv'), encoding='utf8')) if r['Map'] == 'Ski']
turn = lambda d: (math.cos(math.radians(d)), math.sin(math.radians(d)))
NEW, FAST = 16.7, 21  # m/s: a new car, and one with good upgrades
both = (('new', NEW), ('fast', FAST))


def run(name, path, **k): runs.append(dict(name=name, path=[[round(float(v), 2) for v in p] for p in path], z=58, **k))  # the rim is up to 50 m high, and a car set down from lower starts under the ground


def line(x, y, deg, *at, aside=0):
    c, s = turn(deg); return [[x + c * a - s * aside, y + s * a + c * aside] for a in at]


def road(n, back=False):
    pts = [(float(r['X']), float(r['Y'])) for r in table('map_road_points') if int(r['Road']) == n]; out = [pts[0]]
    for p in pts:
        if math.dist(p, out[-1]) > 7: out.append(p)
    out = [p for p in out if math.hypot(*p) > 24]
    return out[::-1] if back else out


# The four roads both ways, and through the garage
for n in range(1, 5): run(f'road_{n}_in', road(n), speed=16, time=45); run(f'road_{n}_out', road(n, True), speed=FAST, time=45)
run('garage', [[0, -52], [0, -24], [0, 6], [0, 40]], speed=14, time=14); run('garage_fast', [[0, -66], [0, -20], [0, 10], [0, 50]], speed=20, v0=14, time=9)
# In from the race, and up behind the ski jump to the gate of the next one
run('arrival', line(-290.9, 91.7, 342.5, 0, 30, 60, 90), speed=NEW, v0=8, time=12)
run('race_gate', [(140, 104), (150, 160), (188, 214), (166, 262)], speed=NEW, v0=8, time=20)
# Over the lip of every slope, in the middle and on both sides, onto the loaded snow
for i, s in enumerate(json.load(open(os.path.join(root, 'art', 'map-ski', 'data', 'slopes.json'), encoding='utf8')), 1):
    x, y, _ = s['lip']; d = s['towards']; far = s['stops_after_m']
    for who, v in both:
        for part, aside in (('mid', 0), ('left', 12), ('right', -12)): run(f'slope_{i}_{part}_{who}', line(x, y, d, -30, -12, 0, 30, 60, far - 20, aside=aside), speed=v, v0=v * .75, time=13)
    run(f'slope_{i}_up', line(x, y, d, far - 25, 70, 40, 12), speed=FAST, v0=8, time=16)  # back up the same slope
# Straight up from the tank to the rim, all around
for d in range(0, 360, 45): run(f'rim_{d:03}', line(0, 0, d + 11, 26, 70, 120, 170, 215), speed=NEW, v0=5, time=24)
# The ice, the igloos, and the snow cannon from twelve sides. It drops the car on the Red run. Then it brakes, rolls out or stays on the gas, and nobody may leave the map
for who, v in both: run(f'rink_{who}', [(-150, -22), (-127, -22), (-92, -22), (-57, -22), (-30, -22)], speed=v, v0=10, time=11); run(f'igloos_{who}', [(178, 40), (178, 0), (178, -30), (178, -62), (178, -90)], speed=v, v0=10, time=11)
gun, drop = (-186, -14), (75, 36); way = math.degrees(math.atan2(drop[1] - gun[1], drop[0] - gun[0]))
for k in range(12):
    for how, v in (('brake', 2), ('roll', 12), ('gas', FAST)): run(f'cannon_{k:02}_{how}', [[*p, 16] for p in line(*gun, 30 * k + 15, 42, 20, 0)] + [[*p, v] for p in line(*drop, way, 80, 200)], v0=14, time=20)
# On and off every linked group of squares
groups = {}
for r in table('map_sites'):
    if r['Group'] != '0': groups.setdefault(int(r['Group']), []).append((float(r['X']), float(r['Y'])))
for g, q in sorted(groups.items()):
    x, y = (sum(p[i] for p in q) / len(q) for i in (0, 1))
    for k in range(2): run(f'square_{g:02}_{k}', line(x, y, 20 + 90 * k, -19, 0, 17), speed=13, v0=9, time=6)
for s in range(1, 13): run(f'wild_{s:02}', [[0, -60], [0, -40]] if s % 2 else [[-60, 40], [-60, 60]], random=s, v0=5, time=60)
json.dump(dict(note='Points are [east, north] in metres. Speeds are m/s.', runs=runs), open(os.path.join(here, '..', 'Tests', 'drives-Ski.json'), 'w'), separators=(',', ':'))
print(len(runs), 'runs,', round(sum(r['time'] for r in runs)), 'seconds of driving')
