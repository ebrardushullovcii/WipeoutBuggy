"""Writes Tests/drives.json from the map's own markers and the jumps listed in its notes. Run: python make_drives.py"""
import json, os, math
here = os.path.dirname(os.path.abspath(__file__))
marks = json.load(open(os.path.join(here, '..', 'ArtCache', 'map', 'layout.json'), encoding='utf8'))['markers']
runs = []


def run(name, path, **k): runs.append(dict(name=name, path=[[round(v, 2) for v in p] for p in path], **k))


def road(n, back=False):
    pts = marks[f'SurferPath_0{n}']['points']; out = [pts[0]]
    for p in pts:
        if math.dist(p[:2], out[-1][:2]) > 7: out.append(p)
    out = [p[:2] for p in out if math.dist(p[:2], (32, 104)) > 24]
    return out[::-1] if back else out


# Jumps from the map notes
gorge = [[-39, -44], [-9, -44], [36, -44], [43, -38], [45, -22]]
for v in (14, 17, 20, 22): run(f'gorge_{v}', gorge, speed=v, v0=min(v, 9), time=14, boost=1)
run('gorge_boost', gorge, speed=28, v0=8, time=14, boost=1)
trick = lambda *t: [dict(trick=list(t))]  # gas or reverse, steering, delay after takeoff, how long it is held
run('trick_backflip', gorge, speed=21, v0=9, time=14, do=trick(-1, 0, .12, 1.0))
run('trick_double', gorge, speed=21, v0=9, time=14, do=trick(-1, 0, .1, 1.75))
run('trick_steer', gorge, speed=21, v0=9, time=14, do=trick(0, 1, .1, 2.0))
run('trick_too_late', gorge, speed=20, v0=9, time=14, do=trick(1, 0, .9, 3))
run('trick_triple', gorge, speed=21, v0=9, time=14, do=trick(1, 0, .05, 2.05))
run('trick_tap_on_hop', road(2, True), speed=20, v0=8, time=9, do=trick(1, 0, .02, 1))
for v in (11, 13, 16, 20): run(f'meadow_{v}', [[-31, -30], [-31, 37]], speed=v, v0=8, time=14)
run('trick_meadow_flip', [[-31, -30], [-31, 37]], speed=17, v0=8, time=14, do=trick(1, 0, .08, .75))
for v in (14, 17, 20): run(f'north_cut_{v}', [[-25, 33], [-25, 49], [-25, 76]], speed=v, v0=11, time=12)
for n, a, b, c, v in (('pearl_key', (131, 8), (131, -20), (131, -54), 18), ('gull_key', (-126, 189), (-126, 217), (-126, 251), 18),
                      ('net_loft', (-167, 66), (-139, 66), (-109, 66), 17), ('sun_loft', (72, 191), (100, 191), (130, 191), 17),
                      ('windmill', (66, 168), (66, 191), (66, 208), 18)):
    run(n, [a, b, c], speed=v, v0=8, time=12)
run('geyser', [[2, -34], [6, -15], [6, -7], [24, -10], [38, -13]], speed=9, v0=5, z=3, time=16)
# Ways out of the gorge, each from a standstill in the water
for n, a, b in (('falls', (-3, -3), (-31, -3)), ('bridge', (4, -32), (37, -32)), ('west_beach', (-6, -62), (-29, -62)), ('east_beach', (7, -62), (28, -62))):
    run('exit_' + n, [a, b], speed=14, z=3, time=16)
# Roads, both ways at an easy pace and flat out
for n in range(1, 5):
    run(f'road_{n}_in', road(n), speed=16, time=45)
    run(f'road_{n}_out', road(n, True), speed=21, time=45)
run('garage', [[32, 62], [32, 88], [32, 120], [32, 146]], speed=14, time=14)
run('race_road', [[32, 150], [60, 160], [90, 146], [110, 136], [135, 138], [160, 146], [188, 146]], speed=20, time=20)
drift = road(2)
run('drift_road_2', drift, speed=20, v0=10, time=40, drift=True)
run('drift_road_3', road(3), speed=20, v0=10, time=40, drift=True)
run('drift_race_road', [[32, 150], [60, 160], [90, 146], [110, 136], [135, 138], [160, 146], [188, 146]], speed=20, v0=10, time=20, drift=True)
run('circle_drift', [[-196, 40], [-196, -400]], speed=18, v0=14, time=9, do=[dict(drift=True, steer=1)])
# Drift held all the way, steering flipped every so often: keyboard, a softer stick, and quick bends
for n, every, stick in (('keys', 1.3, 1), ('stick', 1.3, .7), ('quick', .8, 1)): run('weave_' + n, [[-196, 60], [-196, 40]], weave=every, stick=stick, v0=16, time=9)
# Space as a brake: straight on, and as a slide into a bend with the gas held or let go. Every half second of speed is in the trace.
for n, gas, steer in (('straight', 1, 0), ('slide', 1, 1), ('slide_no_gas', 0, 1)): run('brake_' + n, [[-196, 60], [-196, -400]], hold=[gas, steer], v0=21, time=4)
# A flip stopped half way with the other key, then let go: the car has to land on its wheels
run('trick_stop', gorge, speed=21, v0=9, time=14, do=[dict(trick=[1, 0, .1, .7]), dict(trick=[-1, 0, .8, .25])])
# Banks and bumps under the wheels of one side only, at 60, 76 and 95 km/h
for kind in ('bank', 'bump'):
    for side, name in ((-1, 'left'), (1, 'right')):
        for v in (16.7, 21, 26.4):
            for turn in (0, 14, 28): run(f'tip_{kind}_{name}_{round(v * 3.6)}_{turn}', [[-196, 60], [-196, -40]], speed=v if v < 22 else 28, v0=v, boost=1, time=3.5, props=[[kind, 24, side, -side * turn]])
# Across and onto every linked foundation, from four sides
for name, m in sorted(marks.items()):
    if not name.startswith('TowerGroup'): continue
    x, y = m['matrix'][0][3], m['matrix'][1][3]; n = name[-2:]
    for k in range(4):
        a = math.radians(45 * k + 20); c, d = math.cos(a), math.sin(a)
        run(f'square_{n}_over_{k}', [[x - 19 * c, y - 19 * d], [x, y], [x + 17 * c, y + 17 * d]], speed=13, v0=9, z=m['matrix'][2][3] + 3, time=6)
        run(f'square_{n}_land_{k}', [[x - 9 * c, y - 9 * d], [x, y], [x + 17 * c, y + 17 * d]], speed=12, v0=7, toss=6.5, z=m['matrix'][2][3] + 3, time=7)
# Under things: the garage both ways, slowly and fast, and under the bridge
run('garage_back', [[32, 146], [32, 120], [32, 88], [32, 62]], speed=9, time=16)
run('garage_fast', [[32, 40], [32, 88], [32, 120], [32, 150]], speed=20, v0=14, time=9)
run('under_bridge', [[1, -66], [1, -40], [1, -8]], speed=12, v0=8, z=3, time=9)
run('beach', [[-196, 60], [-196, -10]], speed=21, time=14)
run('meadow_cross', [[-60, 90], [-150, 20]], speed=21, time=14)
# Clips for the gameplay video. Left out of 'all'.
out = [p for p in road(1, True) if p[0] > -40]
run('show_1_open', [[p[0], p[1], 13 if p[1] < -4 and p[0] > 30 else 18] for p in out], speed=18, v0=6, time=14, show=True)
run('show_2_drift', road(3)[5:], speed=20, v0=14, time=12, show=True, drift=True)
run('show_3_gorge', [[-62, -44]] + gorge, speed=24, v0=12, boost=1, time=6.5, show=True, do=trick(-1, 0, .12, 1.75))
run('show_4_out', [[1, -66], [1, -40], [1, -18], [-1, -9, 12], [-8, -3, 11], [-31, -3], [-34, 6, 12], [-31, 15], [-31, 42]], speed=15, v0=10, z=3, time=12, show=True)
run('show_5_geyser', [[2, -34], [6, -15], [6, -7], [24, -10], [38, -13]], speed=11, v0=9, z=3, time=6.5, show=True, do=trick(-1, 0, .5, 1.05))
run('show_6_island', [[131, 8], [131, -20], [131, -54], [131, -66]], speed=20, v0=12, time=5, show=True, do=trick(1, 0, .1, .95))
for s in range(1, 9): run(f'wild_{s}', [[32, 60], [32, 80]] if s % 2 else [[-60, 30], [-60, 60]], random=s, v0=5, time=60)
json.dump(dict(note='Points are [east, north] in metres, as in the map notes. Speeds are m/s.', runs=runs), open(os.path.join(here, '..', 'Tests', 'drives.json'), 'w'), indent=None, separators=(',', ':'))
print(len(runs), 'runs')
