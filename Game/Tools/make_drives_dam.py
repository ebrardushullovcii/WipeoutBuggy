"""Writes Tests/drives-Dam.json from the tables in data/ and the dam's plan. Run: python make_drives_dam.py
Then: .\\Test-Drive.ps1 -Map Dam -Water -50     over the dry floor of the lake, everything but the lake_ routes
      .\\Test-Drive.ps1 -Map Dam -Runs 'lake_*'  with the full lake, as in wave 1"""
import csv, json, math, os
here = os.path.dirname(os.path.abspath(__file__)); runs = []
table = lambda n: [r for r in csv.DictReader(open(os.path.join(here, '..', '..', 'data', n + '.csv'), encoding='utf8')) if r['Map'] == 'Dam']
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
# The four roads both ways, the way in from the race, and through the garage
for n in range(1, 5): run(f'road_{n}_in', road(n), speed=16, time=45); run(f'road_{n}_out', road(n, True), speed=FAST, time=45)
run('garage', [[0, -52], [0, -24], [0, 6], [0, 40]], speed=14, time=14); run('garage_fast', [[0, -66], [0, -20], [0, 10], [0, 50]], speed=20, v0=14, time=9)
come = [(-376, -250), (-345, -250), (-300, -248), (-240, -246), (-186, -238)]
for who, v in both: run(f'arrival_{who}', come, speed=v, v0=10, time=18)
# The road on top of the dam is part of a circle around 0, 260. Along it both ways, and under and over every bridge
at = lambda d, r=460: (r * math.cos(math.radians(d)), 260 + r * math.sin(math.radians(d)))
top = [at(d) for d in range(-142, -37, 2)]
for label, p in (('east', top), ('west', top[::-1])):
    for who, v in both: run(f'crest_{label}_{who}', p, speed=v, v0=10, z=48, time=62)
GATES = [(-319.5, -70.9), (-157.3, -172.3), (157.3, -172.3), (319.5, -70.9)]
for i, (x, y) in enumerate(GATES, 1):
    out = math.degrees(math.atan2(y - 260, x))
    for who, v in both: run(f'gate_{i}_out_{who}', line(x, y, out, -58, -30, 0, 26, 44), speed=v, v0=10, time=10); run(f'gate_{i}_in_{who}', line(x, y, out + 180, -44, -26, 0, 30, 58), speed=v, v0=10, time=10)
# Straight up the wall from the lake side, and off the top
for i, d in enumerate((-134.5, -124, -113, -96, -84, -67, -56, -45.5), 1):
    p = [at(d, r) for r in (372, 410, 440, 460, 478, 500)]
    if min(math.dist(at(d), g) for g in GATES) > 42: run(f'wall_{i}', p, speed=FAST, v0=14, time=11)
# The sunken town: over the rows from south and north, west and east half, and along the streets
town = dict(west=[(-64, 44), (-64, 84), (-64, 98), (-64, 122), (-64, 146), (-64, 186)], east=[(0, 50), (0, 90), (0, 104), (0, 128), (0, 152), (0, 192)], boat=[(-46, 84), (-46, 98), (-46, 122), (-46, 146), (-46, 184)],
            square=[(-28, 74), (-28, 104), (-28, 125), (-28, 150), (-28, 186)], street=[(-92, 110), (-64, 110), (-44, 111), (-20, 115), (4, 116), (30, 116)], street_north=[(-92, 134), (-64, 134), (-44, 135), (-20, 139), (4, 140), (30, 140)])
for n, p in town.items():
    for who, v in both: run(f'town_{n}_{who}', p, speed=v, v0=10, time=13)
# Every stranded ferry and every kicker from three sides
for i, (x, y) in enumerate([(-172, 258), (-116, 306), (-206, 169), (152, 118)], 1):
    for k in range(3): run(f'ferry_{i}_{k}', line(x, y, 15 + 120 * k, -40, -14, 0, 14, 40), speed=18, v0=11, time=8)
for i, (x, y) in enumerate([(-271, -17), (273, -29), (133, -115), (164, -27)], 1):
    for k in range(3): run(f'kicker_{i}_{k}', line(x, y, 35 + 120 * k, -34, 0, 40, aside=(0, 5, 9)[k]), speed=20, v0=13, time=6)
# The round humps in the ring around the tank
for i, (x, y) in enumerate([(-66, -27), (76, 13), (0, 78), (-20, 49)], 1): run(f'hump_{i}', line(x, y, math.degrees(math.atan2(y, x)) + 90, -30, -10, 0, 10, 34), speed=18, v0=12, time=6)
# Up every lookout from four sides, and off the other edge
for i, (x, y, r) in enumerate([(-325, 165, 18), (-236, 232, 17), (-38, 238, 15), (290, 62, 17), (302, 205, 17), (-172, -74, 17)], 1):
    for k in range(4):
        p = line(x, y, 25 + 90 * k, -(r + 42), -(r + 10), 0, r + 6, r + 36)
        if all(-384 < q[0] < 384 and -328 < q[1] < 336 for q in p): run(f'hill_{i}_{k}', p, speed=NEW, v0=10, time=13)
# Into the Plughole from three sides. It shoots the car across the map
for k in range(3): run(f'plughole_{k}', line(188, 238, 200 + 120 * k, -58, -30, 0) + [[108, -96], [96, -120]], speed=15, v0=9, time=17)
# On and off every linked group of squares
groups = {}
for r in table('map_sites'):
    if r['Group'] != '0': groups.setdefault(int(r['Group']), []).append((float(r['X']), float(r['Y'])))
for g, q in sorted(groups.items()):
    x, y = (sum(p[i] for p in q) / len(q) for i in (0, 1))
    for k in range(2): run(f'square_{g:02}_{k}', line(x, y, 20 + 90 * k, -19, 0, 17), speed=13, v0=9, time=6)
for s in range(1, 9): run(f'wild_{s}', [[0, -60], [0, -40]] if s % 2 else [[-60, 40], [-60, 60]], random=s, v0=5, time=60)
# With the full lake: the first road, the shore, and out onto the water at two speeds
run('lake_road_in', road(1), speed=16, time=45); run('lake_arrival', come, speed=FAST, v0=10, time=18); run('lake_town', town['west'], speed=FAST, v0=12, time=12)
for who, v in both: run(f'lake_out_{who}', [(60, 40), (100, 90), (150, 150), (200, 200)], speed=v, v0=10, time=16)
for s in range(1, 5): run(f'lake_wild_{s}', [[0, -60], [0, -40]], random=s, v0=5, time=60)
# Clips and pictures from the driver's seat. Left out of 'all'
names = {r['name']: r for r in runs}
for n, src, secs in (('show_1_town', 'town_west_fast', 9), ('show_2_crest', 'crest_east_fast', 25), ('show_3_gate', 'gate_2_out_fast', 7), ('show_4_plughole', 'plughole_0', 15), ('show_5_road', 'road_4_in', 24), ('show_6_wall', 'wall_4', 9), ('show_7_hill', 'hill_1_0', 10), ('show_8_arrival', 'arrival_fast', 12)):
    if src in names: runs.append(dict(names[src], name=n, time=secs, show=True))
for n, src, secs in (('showlake_1_road', 'lake_road_in', 24), ('showlake_2_out', 'lake_out_fast', 14)): runs.append(dict(names[src], name=n, time=secs, show=True))
json.dump(dict(note='Points are [east, north] in metres. Speeds are m/s.', runs=runs), open(os.path.join(here, '..', 'Tests', 'drives-Dam.json'), 'w'), separators=(',', ':'))
print(len(runs), 'runs,', round(sum(r['time'] for r in runs)), 'seconds of driving')
