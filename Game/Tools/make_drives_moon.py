"""Writes Tests/drives-Moon.json from the map's markers. Run: python make_drives_moon.py
Then: .\\Test-Drive.ps1 -Map Moon"""
import json, math, os
here = os.path.dirname(os.path.abspath(__file__))
layout = json.load(open(os.path.join(here, '..', 'ArtCache', 'map-Moon', 'layout.json'), encoding='utf8'))
marks, places, runs = layout['markers'], layout['places'], []
turn = lambda d: (math.cos(math.radians(d)), math.sin(math.radians(d)))
NEW, FAST = 16.7, 21  # m/s: a new car, and one with good upgrades
WHO = (('new', NEW), ('fast', FAST))


def run(name, path, **k): runs.append(dict(name=name, path=[[round(float(v), 2) for v in p] for p in path], **k))


def line(x, y, deg, *at, aside=0):
    c, s = turn(deg); return [[x + c * a - s * aside, y + s * a + c * aside] for a in at]


def road(n, back=False):
    pts = marks[f'SurferPath_0{n}']['points']; out = [pts[0]]
    for p in pts:
        if math.dist(p[:2], out[-1][:2]) > 7: out.append(p)
    out = [p[:2] for p in out if math.hypot(*p[:2]) > 24]
    return out[::-1] if back else out


# Roads both ways, and the way through the garage
for n in range(1, 5):
    run(f'road_{n}_in', road(n), speed=16, time=45); run(f'road_{n}_out', road(n, True), speed=FAST, time=45)
run('garage', [[0, -52], [0, -24], [0, 6], [0, 40]], speed=14, time=14, z=40); run('garage_back', [[0, 52], [0, 24], [0, -6], [0, -40]], speed=9, time=16, z=40); run('garage_fast', [[0, -66], [0, -20], [0, 10], [0, 50]], speed=20, v0=14, time=9, z=40)
# The big eyes and the craters: across from four sides
for i, (x, y, r) in enumerate([(-108, 100, 44), (108, 100, 44), (-172, -150, 24), (162, -140, 22), (-60, 212, 22), (214, -94, 27), (-212, 130, 22), (206, 134, 25)], 1):
    for k in range(4):
        path = line(x, y, 20 + 90 * k, -(r + 22), -r, 0, r, r + 26)
        if all((p[0] / 280) ** 2 + (p[1] / 235) ** 2 < 1 for p in path): run(f'crater_{i}_{k}', path, speed=(NEW, FAST)[k % 2], v0=10, time=14, z=60)
# Round and round in an eye
run('eye_round', [[-108 + 33 * turn(a)[0], 100 + 33 * turn(a)[1]] for a in range(0, 1080, 20)], speed=FAST, v0=8, time=60, z=60)
# Every kicker, straight on
for i, p in enumerate((p for p in places if p['mesh'].startswith('Kicker')), 1):
    m = p['matrix']; deg = math.degrees(math.atan2(m[1][1], m[0][1]))
    run(f'kicker_{i}', line(m[0][3], m[1][3], deg, -34, 0, 45), speed=FAST, v0=13, time=9, z=60)
# The ski jump, off its end to the west
for who, v in (*WHO, ('boost', 28)): run(f'ski_jump_{who}', [[190, -206], [150, -206], [104, -206], [60, -206], [-10, -200]], speed=v, v0=10, time=16, z=60, **(dict(boost=1) if v > 25 else {}))
# The burp hole, from three sides, and the grin
hole = next([p['matrix'][0][3], p['matrix'][1][3]] for p in places if p['role'] == 'geyser')
for i, (dx, dy) in enumerate(((0, -22), (0, 22), (20, 14)), 1): run(f'burp_{i}', [[hole[0] + dx, hole[1] + dy], hole, [108, 100], [140, 112]], speed=9, v0=5, time=24, z=40)
# Over the edge in six places
for i, (a, v) in enumerate([(5, FAST), (62, NEW), (120, FAST), (175, NEW), (250, FAST), (310, NEW)], 1):
    c, s = turn(a); run(f'edge_{i}', [[240 * c, 200 * s], [270 * c, 226 * s], [330 * c, 280 * s]], speed=v, v0=12, time=9, z=60)
run('gate', [[-150, 154], [-176, 176], [-187, 185]], speed=14, time=8, z=40)
# On and off every linked group of squares
for name, m in sorted(marks.items()):
    if name.startswith('TowerGroup'):
        x, y, z = (m['matrix'][i][3] for i in range(3))
        for k in range(2): run(f'square_{name[-2:]}_{k}', line(x, y, 20 + 90 * k, -19, 0, 17), speed=13, v0=9, z=z + 5, time=8)
for s in range(1, 9): run(f'wild_{s}', [[0, -60], [0, -40]] if s % 2 else [[-60, 40], [-60, 60]], random=s, v0=5, time=60)
json.dump(dict(note='Points are [east, north] in metres. Speeds are m/s.', runs=runs), open(os.path.join(here, '..', 'Tests', 'drives-Moon.json'), 'w'), separators=(',', ':'))
print(len(runs), 'runs')
