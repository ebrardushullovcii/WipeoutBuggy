"""Writes Tests/drives-Corn.json from the tables in data/ and the corn field's plan. Run: python make_drives_corn.py
Then: .\\Test-Drive.ps1 -Map Corn"""
import csv, json, math, os
here = os.path.dirname(os.path.abspath(__file__)); runs = []
table = lambda n: [r for r in csv.DictReader(open(os.path.join(here, '..', '..', 'data', n + '.csv'), encoding='utf8')) if r['Map'] == 'Corn']
turn = lambda d: (math.cos(math.radians(d)), math.sin(math.radians(d)))
NEW, FAST = 16.7, 21  # m/s: a new car, and one with good upgrades
both = (('new', NEW), ('fast', FAST))


def run(name, path, **k): runs.append(dict(name=name, path=[[round(float(v), 2) for v in p[:2]] for p in path], **k))


def line(x, y, deg, *at, aside=0):
    c, s = turn(deg); return [[x + c * a - s * aside, y + s * a + c * aside] for a in at]


def spaced(pts, gap=7):
    out = [pts[0]]
    for p in pts:
        if math.dist(p, out[-1]) > gap: out.append(p)
    return out


def road(n, back=False):
    out = [p for p in spaced([(float(r['X']), float(r['Y'])) for r in table('map_road_points') if int(r['Road']) == n]) if math.hypot(*p) > 24]
    return out[::-1] if back else out


# The four roads both ways, the way in from the race, and through the garage
for n in range(1, 5): run(f'road_{n}_in', road(n), speed=16, time=45); run(f'road_{n}_out', road(n, True), speed=FAST, time=45)
run('garage', [[0, -52], [0, -24], [0, 6], [0, 40]], speed=14, time=14); run('garage_fast', [[0, -66], [0, -20], [0, 10], [0, 50]], speed=20, v0=14, time=9)
for who, v in both: run(f'arrival_{who}', [(-300, 2), (-270, 2), (-230, 2), (-190, 2)], speed=v, v0=10, time=14)
# Over the three sunken barns from four sides, and the four greenhouses along and across
for i, (x, y) in enumerate([(-146, 8), (62, -76), (-46, -164)], 1):
    for k in range(4): run(f'barn_{i}_{k}', line(x, y, 90 * k + 10, -46, -18, 0, 18, 46), speed=18, v0=12, time=9)
for who, v in both: run(f'greenhouses_{who}', line(22, 138, 0, -80, -45, 0, 45, 80), speed=v, v0=10, time=14); run(f'greenhouses_across_{who}', line(22, 138, 90, -50, -20, 0, 20, 50), speed=v, v0=10, time=9)
# The big ramp both ways, at both speeds and with boost
for k, deg in (('east', 0), ('west', 180)):
    for who, v in both: run(f'ramp_{k}_{who}', line(4, 214, deg, -70, -35, 0, 40, 75), speed=v, v0=12, time=11)
    run(f'ramp_{k}_boost', line(4, 214, deg, -70, -35, 0, 50, 90), speed=26, v0=16, boost=1, time=11)
# Along the ditch, and across it
ditch = [(-300, -54), (-255, -74), (-176, -46), (-92, -86), (0, -120), (92, -126), (176, -74), (250, -100), (300, -72)]
run('ditch_east', ditch, speed=FAST, v0=10, time=40); run('ditch_west', ditch[::-1], speed=NEW, v0=10, time=50)
for i, (x, y) in enumerate(((-215, -60), (-130, -66), (46, -123), (215, -87)), 1):
    for who, v in both: run(f'ditch_across_{i}_{who}', line(x, y, 90, -45, -20, 0, 20, 45), speed=v, v0=12, time=8)
# Into the silo from three sides. It shoots the car into the crop circle in the east
for k in range(3): run(f'silo_{k}', line(-196, -92, 30 + 120 * k, -50, -20, 0) + [[166, 20], [200, 24]], speed=14, v0=9, time=20)
# Every kicker from three sides
for i, (x, y) in enumerate([(-56, 32), (62, -12), (27, -66), (124, 24), (-206, 136), (232, 52), (-214, -140), (150, -178), (-120, -132), (-156, 150), (110, 206), (-236, -14), (252, -40), (24, -176), (236, 142)], 1):
    for k in range(3): run(f'kicker_{i:02}_{k}', line(x, y, 35 + 120 * k, -34, 0, 36), speed=20, v0=13, time=6)
# On and off every linked group of squares
groups = {}
for r in table('map_sites'):
    if r['Group'] != '0': groups.setdefault(int(r['Group']), []).append((float(r['X']), float(r['Y'])))
for g, q in sorted(groups.items()):
    x, y = (sum(p[i] for p in q) / len(q) for i in (0, 1))
    for k in range(2): run(f'square_{g:02}_{k}', line(x, y, 20 + 90 * k, -19, 0, 17), speed=13, v0=9, time=6)
# A careless driver, a minute at a time
for s in range(1, 9): run(f'wild_{s}', [[0, -60], [0, -40]] if s % 2 else [[-60, 40], [-60, 60]], random=s, v0=5, time=60)
json.dump(dict(note='Points are [east, north] in metres. Speeds are m/s.', runs=runs), open(os.path.join(here, '..', 'Tests', 'drives-Corn.json'), 'w'), separators=(',', ':'))
print(len(runs), 'runs,', round(sum(r['time'] for r in runs)), 'seconds of driving')
