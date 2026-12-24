"""Writes Tests/drives-Ship.json from the tables in data/ and the ship's plan in art/map-ship/source/design.py. Run: python make_drives_ship.py
Then: .\\Test-Drive.ps1 -Map Ship
Test drives run without a round, and without one the ship neither leans nor bounces nor throws. So this is about its ground and shapes alone."""
import csv, json, math, os
here = os.path.dirname(os.path.abspath(__file__)); runs = []
table = lambda n: [r for r in csv.DictReader(open(os.path.join(here, '..', '..', 'data', n + '.csv'), encoding='utf8')) if r['Map'] == 'Ship']
NEW, FAST = 16.7, 21  # m/s: a new car, and one with good upgrades


def run(name, path, **k): runs.append(dict(name=name, path=[[round(float(v), 2) for v in p[:2]] for p in path], **k))


def line(x, y, deg, *at, aside=0):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return [[x + c * a - s * aside, y + s * a + c * aside] for a in at]


def road(n, back=False):
    pts = [(float(r['X']), float(r['Y'])) for r in table('map_road_points') if int(r['Road']) == n]; out = [pts[0]]
    for p in pts:
        if math.dist(p, out[-1]) > 7: out.append(p)
    out = [p for p in out if math.hypot(*p) > 24]
    return out[::-1] if back else out


def edge(x, off=0.):
    """A point on the port edge of the deck, off metres outside it. The same line as half_width() in design.py."""
    half = lambda q: 150 * math.sqrt(max(1 - min(max((q - 150) / 162, 0), 1) ** 2.6, 0)) * math.sqrt(max(1 - min(max((-262 - q) / 44, 0), 1) ** 3, 0))
    h = .5; a, b = half(max(x - h, -306)), half(min(x + h, 312)); nx, ny = a - b, 2 * h; n = math.hypot(nx, ny); return x + nx / n * off, half(x) + ny / n * off


both = (('new', NEW), ('fast', FAST))
# The four roads both ways, up and down the gangways, and through the garage
for n in range(1, 5): run(f'road_{n}_in', road(n), speed=16, time=45); run(f'road_{n}_out', road(n, True), speed=FAST, time=45)
run('garage', [[0, -40], [0, -24], [0, 6], [0, 40]], speed=14, time=14); run('garage_fast', [[0, -46], [0, -20], [0, 10], [0, 50]], speed=20, v0=14, time=9)
# In from the race, out over the bow, and the length of the ship over its waves
for who, v in both:
    run(f'arrival_{who}', [(-284, 0), (-262, 0), (-222, -30), (-190, -48)], speed=v, v0=10, time=14); run(f'exit_{who}', line(300, 0, 0, -44, -20, 0, 9), speed=v, v0=10, time=7)
    run(f'waves_{who}', [(-230, 40), (-150, 118), (-40, 104), (60, 104), (150, 112)], speed=v, v0=10, time=34)
# Along the net on each side
for side, name in ((1, 'port'), (-1, 'starboard')): run(f'net_{name}', [(x, side * y) for x, y in (edge(x, 12) for x in range(-170, 166, 14))], speed=12, v0=8, time=45)
# Straight at the rail and at a slant. Without a round it is a plain low wall
for i, (x, side) in enumerate(((-85, 1), (50, 1), (150, 1), (-90, -1), (20, -1), (150, -1)), 1):
    for who, v in both:
        for slant in (0, 45):
            d = 90 * side - side * slant; run(f'rail_{i}_{slant}_{who}', line(x, 147 * side, d, -34, -16, 0, 14), speed=v, v0=v * .8, time=7)
# Up the cake, over the helipad, through the dry pool and off the high dive, along the cabins and down the slide
for k in range(4): run(f'cake_{k}', line(126, 0, 45 + 90 * k, -62, -30, 0, 34, 62), speed=NEW, v0=10, time=14); run(f'helipad_{k}', line(246, 0, 45 + 90 * k, -40, -14, 0, 30), speed=NEW, v0=10, time=9)
for k in range(3): run(f'pool_{k}', line(-92, -62, 10 + 60 * k, -46, -16, 0, 16, 40), speed=NEW, v0=10, time=9)
for who, v in both: run(f'high_dive_{who}', line(-92, -96, 90, -36, -12, 0, 60), speed=v, v0=10, time=8)
# Along the cabin roofs from the middle of the stern, each a bit lower, and from the stern deck up over every roof
for side, name in ((1, 'port'), (-1, 'starboard')):
    roofs = [(-330 + 92 * math.cos(math.radians(a)), side * 92 * math.sin(math.radians(a))) for a in (15.5, 28, 40.5, 53)]
    for who, v in both: run(f'cabins_{name}_{who}', roofs, speed=v, v0=v, z=26, time=8)
    for i, a in enumerate((15.5, 28, 40.5, 53), 1): run(f'cabin_{name}_{i}', line(-330, 0, side * a, 50, 70, 92, 112, 130), speed=NEW, v0=10, time=9)
# Every lifeboat and kicker, from three sides
for i, (x, y) in enumerate([(-34, 124), (24, 126), (78, 128), (238, 98), (-46, -126), (62, -126), (112, -132), (238, -98)], 1):
    for k in range(3): run(f'boat_{i}_{k}', line(x, y, (100 if y > 0 else 260) + (0, 90, 180)[k], -26, -10, 0, 12, 34), speed=18, v0=11, time=7)
for i, (x, y) in enumerate([(-55, 30), (56, 8), (-214, -8), (188, 34), (188, -34), (-128, 20), (110, 62), (12, -112)], 1):
    for k in range(3): run(f'kicker_{i}_{k}', line(x, y, 35 + 120 * k, -30, 0, 36, aside=(0, 4, 7)[k]), speed=20, v0=13, time=6)
# Into the champagne bottle. It shoots the car across the ship
for k in range(3): run(f'bottle_{k}', line(-254, -114, 60 + 40 * k, -30, -12, 0) + [(92, -66), (120, -60)], speed=13, v0=8, time=15)
# On and off every linked group of squares
groups = {}
for r in table('map_sites'):
    if r['Group'] != '0': groups.setdefault(int(r['Group']), []).append((float(r['X']), float(r['Y'])))
for g, q in sorted(groups.items()):
    x, y = (sum(p[i] for p in q) / len(q) for i in (0, 1))
    for k in range(2): run(f'square_{g:02}_{k}', line(x, y, 20 + 90 * k, -19, 0, 17), speed=13, v0=9, time=6)
for s in range(1, 13): run(f'wild_{s}', [[0, -60], [0, -40]] if s % 2 else [[60, 74], [60, 90]], random=s, v0=5, time=60)
json.dump(dict(note='Points are [east, north] in metres. Speeds are m/s.', runs=runs), open(os.path.join(here, '..', 'Tests', 'drives-Ship.json'), 'w'), separators=(',', ':'))
print(len(runs), 'runs,', round(sum(r['time'] for r in runs)), 'seconds of driving')
