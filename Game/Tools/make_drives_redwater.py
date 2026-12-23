"""Writes Tests/drives-Redwater.json from the map's markers and its plan. Run: python make_drives_redwater.py
Then: .\\Test-Drive.ps1 -Map Redwater"""
import json, math, os
here = os.path.dirname(os.path.abspath(__file__))
layout = json.load(open(os.path.join(here, '..', 'ArtCache', 'map-Redwater', 'layout.json'), encoding='utf8'))
marks, runs = layout['markers'], []
spot = lambda n: [marks[n]['matrix'][i][3] for i in range(3)]
turn = lambda d: (math.cos(math.radians(d)), math.sin(math.radians(d)))
NEW, FAST = 16.7, 21  # m/s: a new car, and one with good upgrades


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
run('garage', [[0, -52], [0, -24], [0, 6], [0, 40]], speed=14, time=14); run('garage_back', [[0, 52], [0, 24], [0, -6], [0, -40]], speed=9, time=16); run('garage_fast', [[0, -66], [0, -20], [0, 10], [0, 50]], speed=20, v0=14, time=9)
# One lap of the racetrack in each direction
lap = [(-207, 0), (-184, -93), (-88, -163), (-20, -178), (50, -174), (152, -119), (200, -30), (182, 72), (113, 132), (4, 156), (-100, 147), (-202, 91)]
def smooth(p, k=8):
    out = []; n = len(p)
    for i in range(n):
        a, b, c, d = (p[(i + j) % n] for j in (-1, 0, 1, 2))
        for t in (j / k for j in range(k)): out.append([.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)])
    return out
ring = smooth(lap)
for label, p in (('round', ring), ('back', ring[::-1])):
    for who, v in (('new', NEW), ('fast', FAST)): run(f'lap_{label}_{who}', p + [p[0]], speed=v, v0=10, time=100)
# The town: over both rows from north and south, along each row, through the street
town = dict(down=[[-48, -60], [-48, -100], [-48, -131], [-48, -168]], down_east=[[12, -66], [12, -100], [12, -131], [12, -168]], up=[[-48, -186], [-48, -150], [-48, -131], [-48, -107], [-48, -70]], up_middle=[[-16, -186], [-16, -150], [-16, -131], [-16, -107], [-16, -70]], up_east=[[12, -186], [12, -150], [12, -131], [12, -107], [12, -70]],
            along=[[-96, -107], [-60, -107], [-16, -107], [28, -107], [60, -107]], along_south=[[-100, -131], [-60, -131], [-16, -131], [24, -131], [46, -131]], street=[[-84, -119], [-60, -119], [30, -119], [36, -118]])
for n, p in town.items():
    for who, v in (('new', NEW), ('fast', FAST)): run(f'town_{n}_{who}', p, speed=v, v0=10, time=13)
run('pier_new', line(35, -117.6, 12, -14, 4, 20, 34, 70), speed=NEW, v0=10, time=10); run('pier_fast', line(35, -117.6, 12, -14, 4, 20, 34, 80), speed=FAST, v0=12, time=10)
# The mine: through it and over its roof, the long swimming lane
for who, v in (('new', NEW), ('fast', FAST)):
    run(f'mine_through_{who}', [[-196, 67], [-171, 67], [-103, 67], [-84, 60]], speed=v, v0=10, time=13)
    run(f'mine_over_{who}', [[-137, 20], [-137, 50], [-137, 67], [-137, 84], [-137, 112]], speed=v, v0=10, time=9)
# Every arch, through and over
for i, (x, y, d, w) in enumerate([(-7, 156, 0, 46), (190, 45, 105, 46), (-222, -192, 20, 42), (222, -200, -50, 42), (-272, 178, 65, 42), (296, 112, 100, 42), (-92, -221, 88, 42)], 1):
    for who, v in (('new', NEW), ('fast', FAST)):
        run(f'arch_{i}_through_{who}', line(x, y, d, -38, -14, 0, 14, 38), speed=v, v0=10, time=8); run(f'arch_{i}_over_{who}', line(x, y, d + 90, -(w / 2 + 28), -(w / 2 + 6), 0, w / 2 + 6, w / 2 + 28), speed=v, v0=10, time=11)
# Up every mesa from four sides, and off the other edge
for i, (x, y, r) in enumerate([(-117, 10, 18), (111, 54, 19), (168, 176, 18), (-72, 198, 19), (-256, -38, 15), (92, -205, 16), (262, -92, 13)], 1):
    for k in range(4):
        path = line(x, y, 25 + 90 * k, -(r + 42), -(r + 10), 0, r + 6, r + 40)
        if all(-340 < p[0] < 340 and -256 < p[1] < 280 for p in path): run(f'mesa_{i}_{k}', path, speed=NEW, v0=10, time=13)
# Kickers and the humps on the plaza, from three sides
for i, (x, y) in enumerate([(53, -12), (-65, -10), (31, 69), (64, 36), (55, -138), (-93, -125)], 1):
    for k in range(3): run(f'plug_{i}_{k}', line(x, y, 35 + 120 * k, -34, 0, 40, aside=(0, 5, 9)[k]), speed=20, v0=13, time=6)
# Surfing the dunes in every direction
for i, (x, y, d) in enumerate([(-300, 40, 90), (-300, -200, 40), (300, -200, 100), (300, 200, 200), (0, 250, 0), (0, 250, 180), (160, -230, 20), (-150, -230, 170), (-60, 100, 45), (74, -92, 130)], 1): run(f'dunes_{i}', line(x, y, d, 0, 40, 90, 140) if i < 9 else line(x, y, d, -28, 0, 28), speed=(NEW, FAST)[i % 2], v0=8, time=14)
# The Express Ferry: roll in and fly. The long jump, and the way through the lock
cannon = next([p['matrix'][0][3], p['matrix'][1][3]] for p in layout['places'] if p['role'] == 'geyser')
for i, (dx, dy) in enumerate(((0, -22), (0, 22), (20, 14)), 1): run(f'ferry_{i}', [[cannon[0] + dx, cannon[1] + dy], cannon, [141, 24], [170, 24]], speed=9, v0=5, time=14)
run('long_jump', [[-98, -203], [-60, -203], [-43, -203], [-12, -203], [40, -203]], speed=28, v0=14, boost=1, time=9)
run('gate', [[170, 14], [200, 14], [214, 14]], speed=14, time=8)
# On and off every linked group of squares
for name, m in sorted(marks.items()):
    if name.startswith('TowerGroup'):
        x, y, z = spot(name)
        for k in range(2): run(f'square_{name[-2:]}_{k}', line(x, y, 20 + 90 * k, -19, 0, 17), speed=13, v0=9, z=z + 3, time=6)
for s in range(1, 9): run(f'wild_{s}', [[0, -60], [0, -40]] if s % 2 else [[-60, 40], [-60, 60]], random=s, v0=5, time=60)
# Clips and pictures from the driver's seat. Left out of 'all'.
for n, src, secs in (('show_1_roofs', 'town_up_fast', 9), ('show_2_pier', 'pier_fast', 7), ('show_3_plug', 'plug_2_0', 6), ('show_4_ferry', 'ferry_1', 12), ('show_5_dunes', 'dunes_3', 10), ('show_6_lap', 'lap_round_fast', 25), ('show_7_mine', 'mine_over_fast', 7), ('show_8_street', 'town_street_new', 8), ('show_9_mesa', 'mesa_6_0', 10)):
    r = dict(next(q for q in runs if q['name'] == src)); r.update(name=n, time=secs, show=True); runs.append(r)
run('show_whale', line(300, -44, 60, -34, -18, 0, 18, 34), speed=12, v0=8, time=7, show=True)
json.dump(dict(note='Points are [east, north] in metres. Speeds are m/s.', runs=runs), open(os.path.join(here, '..', 'Tests', 'drives-Redwater.json'), 'w'), separators=(',', ':'))
print(len(runs), 'runs')
