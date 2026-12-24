"""How much of the playground a player can build on, by the game's own rules for free places (Game/Source/WipeoutBuggy/BuildRules.cpp).

  python source/towers.py [Coast Redwater Dam]        after ground.py. With names it measures those maps the same way, from data/ground-*.bin.gz"""
import design, csv, gzip, struct, sys
import numpy as np
from math import *
FROM_ROADS, FROM_TANK, FROM_SHIPS, UNEVEN = 12., 26., 25., 2.5
ROOT = design.HERE.parents[2]


def measure(name, folder, grid):
    b = gzip.open(grid).read(); _, _, w, h, cell, x0, y0, stages = struct.unpack('<4s7i', b[:32]); n = w * h
    Z = np.frombuffer(b, '<i2', n, 32).reshape(h, w) / 100; shut = np.frombuffer(b, 'u1', n, 32 + 2 * n).reshape(h, w) > 0; at = 32 + 3 * n; stage = []
    for _ in range(stages): first, water = struct.unpack('<2i', b[at:at + 8]); stage.append((np.frombuffer(b, '<u2', n, at + 8).reshape(h, w) < 65535, water / 100)); at += 8 + 2 * n
    reach, water = stage[-1]                                      # the last water level, when the most ground is dry
    rows = lambda t: [r for r in csv.DictReader(open(folder / t, encoding='utf8')) if r['Map'] == name]
    road = {}; [road.setdefault(r['Road'], []).append((float(r['X']), float(r['Y']))) for r in rows('map_road_points.csv')]; road = [np.array(q) for q in road.values()]
    tank = np.array([[float(r['TankX']), float(r['TankY'])] for r in csv.DictReader(open(folder / 'maps.csv', encoding='utf8')) if r['Name'] == name][0])
    fine = np.vstack([np.vstack([np.linspace(a, c, 1 + int(hypot(*(c - a)))) for a, c in zip(q, q[1:])]) for q in road]); from scipy.spatial import cKDTree
    X, Y = np.meshgrid(np.arange(x0 / 100 + 6.5, x0 / 100 + w - 6, 3.), np.arange(y0 / 100 + 6.5, y0 / 100 + h - 6, 3.)); P = np.stack((X[..., None], Y[..., None]), -1).reshape(-1, 2)
    val = lambda F, q: F[np.clip(np.floor(q[..., 1] - y0 / 100).astype(int), 0, h - 1), np.clip(np.floor(q[..., 0] - x0 / 100).astype(int), 0, w - 1)]
    P = P[val(reach, P)]                                          # ground that people can stand on
    P = P[np.hypot(*((P - tank) / (300, 255)).T) <= 1]            # and the same oval round the tank on every map
    o = np.stack(np.meshgrid(np.arange(-4, 5), np.arange(-4, 5)), -1).reshape(-1, 2).astype(float); free = ~shut & reach; q = P[:, None] + o; z = val(Z, q); step = z.max(1) - z.min(1); clear = val(free, q).all(1) & (z.min(1) >= water)
    d = P - tank; a = np.arange(16) * pi / 8; way = val(free, P[:, None] + 8 * np.stack((np.cos(a), np.sin(a)), -1)).sum(1) >= 11
    far = (np.hypot(*d.T) >= FROM_TANK) & ~((abs(d[:, 0]) < 10) & (abs(d[:, 1]) < 40)) & (cKDTree(fine).query(P)[0] >= FROM_ROADS) & (np.min([np.hypot(*(P - r[0]).T) for r in road], 0) >= FROM_SHIPS)
    ok = far & clear & way; u = [round(100 * (ok & (step <= s)).mean(), 1) for s in (1.5, UNEVEN, 3.5)]; steep = 100 * (far & clear & way & (step > UNEVEN)).mean()
    print('%-9s room for a tower on %4.1f%% of the ground (%4.1f%% if it may be 1.5 m uneven, %4.1f%% at 3.5 m). Only too steep: %4.1f%%. %d places tried' % (name, u[1], u[0], u[2], steep, len(P)))
    return u[1]


measure('Ski', design.HERE.parent / 'data', design.HERE.parent / 'data/ground-ski.bin.gz')
for k in sys.argv[1:]: measure(k, ROOT / 'data', ROOT / ('data/ground-%s.bin.gz' % k.lower()))
