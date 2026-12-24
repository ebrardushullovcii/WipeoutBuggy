"""The walking grid for this map, with the same rules as art/map-coast/source/grid.py, but nothing in data/ changes.

  python source/ground.py [out.png]      writes data/ground-airport.bin.gz in this folder, and ground-airport-flight9.bin.gz
                                         for the time after Flight 9 has landed, when people walk over it

Checks that a surfer gets to the tank from every entrance and from every other place on the ground, and that there's no hole."""
import design, csv, json, shutil, sys
from math import *
from pathlib import Path
import numpy as np, grid, roam, steep
ROOT = design.HERE.parent; fake = ROOT / 'work/fake'; real = ROOT.parents[1] / 'data/maps.csv'
ROW = 'Airport,Lost Luggage International,KiteCaptain,BoardGiant,0,0,Normal,False'


def on_fake_data():
    """grid.py looks for data/ three folders up from itself. Here that's a copy of maps.csv with one more row."""
    (fake / 'a/b/c').mkdir(parents=True, exist_ok=True); (fake / 'data').mkdir(exist_ok=True); rows = real.read_text(encoding='utf8').rstrip('\n').split('\n')
    (fake / 'data/maps.csv').write_text('\n'.join([r for r in rows if not r.startswith('Airport,')] + [ROW]) + '\n', encoding='utf8')
    grid.HERE = str(fake / 'a/b/c'); grid.STAGES['Airport'] = [(1, -50.)]; grid.MAPS['Airport'] = 'map-airport/map-airport.blend'; grid.remember = lambda *a: None

    def drivable(name, npz):
        if steep.check(npz, None): sys.exit('%s has ground that is too steep' % name)
        return []
    grid.drivable = drivable


if __name__ == '__main__':
    on_fake_data(); grid.make('Airport', str(ROOT / 'work/collision-9.npz'), str(ROOT / 'work/map.json')); shutil.copy(fake / 'data/ground-airport.bin.gz', ROOT / 'data/ground-airport-flight9.bin.gz'); grid.make('Airport', str(ROOT / 'work/collision.npz'), str(ROOT / 'work/map.json'), *sys.argv[1:]); shutil.copy(fake / 'data/ground-airport.bin.gz', ROOT / 'data/ground-airport.bin.gz')
    import gzip, struct
    b = gzip.decompress((ROOT / 'data/ground-airport.bin.gz').read_bytes()); _, _, nx, ny, _, x0, y0, stages = struct.unpack('<4s7i', b[:32]); H = np.frombuffer(b, '<i2', nx * ny, 32).reshape(ny, nx) / 100; shut = np.frombuffer(b, 'u1', nx * ny, 32 + 2 * nx * ny).reshape(ny, nx) > 0; D = np.frombuffer(b, '<u2', nx * ny, 40 + 3 * nx * ny).reshape(ny, nx) / 10.
    p = json.load(open(ROOT / 'work/map.json')); far = lambda x, y: D[int(y - y0 / 100), int(x - x0 / 100)]; bad = 0
    y, x = np.mgrid[0:ny, 0:nx]; x = x + .5 + x0 / 100; y = y + .5 + y0 / 100; R = np.hypot(x, y); free = ~shut; inside = np.hypot(x / design.OVAL[0], y / design.OVAL[1]) < 1
    print('blocked cells inside the playground: %d of %d. All stand at:' % ((shut & inside).sum(), inside.sum()))
    w = roam.load(ROOT / 'work/collision.npz'); solid = w['T'][:, :, :2].mean(1); from_solid = design.cKDTree(np.vstack([solid, w['T'][:, 0, :2]])).query(np.c_[x[shut], y[shut]])[0]
    lost = from_solid > 14; bad += int(lost.sum()); print('  solid things: %d, on open ground: %d' % ((~lost).sum(), lost.sum()))
    print('longest way round compared with a straight line, from anywhere over 40 m out: %.2f times' % (D[free & (R > 40)] / (R[free & (R > 40)] - 12)).max())
    for (a, b_, t, z), n in zip(p['halls'], p['names']): d = far(a, b_); bad += d > 6000; print('  %-13s %.0f m on foot, %.0f m in a straight line' % (n, d, hypot(a, b_) - 12))
    edge = [(design.OVAL[0] * cos(k), design.OVAL[1] * sin(k)) for k in np.linspace(0, tau, 720, endpoint=False)]; c = [far(*q) for q in edge if not shut[int(q[1] - y0 / 100), int(q[0] - x0 / 100)]]; bad += int((np.array(c) > 6000).sum()); print('  from %d places all round the edge: %d arrive, %.0f to %.0f m' % (len(c), (np.array(c) < 6000).sum(), min(c), max(c)))
    Z = np.load(ROOT / 'work/map.npz')['z']; g = np.isfinite(Z); step = max(abs(np.diff(Z, axis=0)).max(), abs(np.diff(Z, axis=1)).max()); bad += int((~g).sum()) + (step > .85); print('ground: %d x %d points, %d missing, biggest step between two of them %.2f m, lowest %.1f m' % (*Z.shape[::-1], (~g).sum(), step, Z.min()))
    print('PROBLEMS', bad); sys.exit(bool(bad))
