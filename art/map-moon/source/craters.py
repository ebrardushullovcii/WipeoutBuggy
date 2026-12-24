"""How steep may the edge of a crater be? One crater on flat ground, driven with the game's own car (source/car) from every side, and not only through the middle.

  python source/craters.py      a new car and today's car, moon gravity, walls from 20 to 50 degrees, plus a bowl with a sharp foot

fail: it stops, or lies on its side. slow: it loses more than half its speed in one landing. over: it lands more than 60 degrees over. parked: gets out from a standstill at the bottom, 12 directions."""
import design, sys
from concurrent.futures import ProcessPoolExecutor
from math import *
import numpy as np, car


def bowl(r, deg, soft=True, half=120, cell=.5):
    y, x = np.mgrid[-half:half + .1:cell, -half:half + .1:cell]; d = np.hypot(x, y); wall = tan(radians(deg)); floor = .28 * r; turn = min(10., .36 * r) if soft else .5; depth = wall * (r - floor - turn / 2); lip = .24 * depth; out = 1.05 * r if r < 30 else .7 * r
    s = np.clip(d - floor, 0, None); Z = np.where(d <= r, lip - depth + np.where(s < turn, wall * s * s / (2 * turn), wall * (s - turn / 2)), lip * np.clip(1 - (d - r) / (out * .85), 0, 1) ** 1.5); return Z.astype('f4'), depth


def one(job):
    r, deg, soft = job; Z, depth = bowl(r, deg, soft); car.use(Z, -120., -120., .5); n = fail = slow = over = 0; far = []; g = design.GRAVITY; get = 0; keep = []
    for kind, v in ((0, 16.7), (1, 21.), (1, 26.4)):
        for off in np.linspace(-.95, .95, 13) * r:
            for gas in (1., 0.):                       # holding the gas, and letting go of it
                o = car.go(-r - 45, off, 0., v, seconds=7., gravity=g, flip_min_air=design.FLIP_AIR, car=kind, throttle=gas, boost_from=0. if v > 25 else 99., fill=1. if v > 25 else 0.)
                n += 1; fail += o['why'] == 2 or o['slowest'] < 1.5 and gas > 0 or o['lying'] > .5; slow += bool((o['land'][:, 6] < .5).any()); over += bool((o['land'][:, 5] < .5).any()); far.append(o['longest'] if gas else np.nan); keep += o['land'][:, 6].tolist()
    for kind in (0,):
        for a in np.arange(12) * pi / 6:
            for dx in (0., .3 * r): o = car.go(dx, 0., a, 0., seconds=8., gravity=g, car=kind); get += hypot(o['x'], o['y']) > r + 4
    return '%2d m to the rim, %2d degrees%s, %4.1f m deep: fail %4.1f%%, slow %4.1f%%, over %4.1f%%, speed kept %.2f, middle jump %3.0f m, longest %3.0f m, parked %d of 24 get out' % (r, deg, '' if soft else ' sharp foot', depth, 100 * fail / n, 100 * slow / n, 100 * over / n, np.mean(keep), np.nanmedian(far), np.nanmax(far), get)


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        for t in pool.map(one, [(r, d, s) for r in (13, 24, 44) for d, s in [(20, True), (27, True), (32, True), (36, True), (40, True), (45, True), (50, True), (27, False), (36, False), (45, False)]]): print(t)
