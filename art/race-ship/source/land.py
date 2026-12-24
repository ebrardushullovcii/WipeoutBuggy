"""The sea floor, the beach the ship has run onto, and the first corn, as one height field. Fine where you drive, coarse where you only look.
python source/land.py   writes work/land.npz"""
from route import *
from pathlib import Path
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent; WORK = HERE.parent / 'work'
MID = float(line(J[3])[1]); LIP = float(line(J[3])[0])                     # the middle line of the ship, and where you leave it
FLOOR = -8.; SHORE = LIP + 2.


def axis(*parts): return np.unique(np.concatenate([np.arange(a, b + .01, s) for a, b, s in parts]).round(3))


GX = axis((-420, 540, 20), (540, 576, 6), (576, 1056, 1.5), (1056, 1300, 20)); GY = axis((-520, MID - 129, 14), (MID - 120, MID + 120, 1.5), (MID + 129, 330, 14))


def build():
    X, Y = np.meshgrid(GX, GY); g = np.random.default_rng(2212)
    def noise(size):                                                       # soft hills, `size` metres from one to the next
        q = g.normal(0, .62, (int(900 / size) + 4, int(1800 / size) + 4)); return map_coordinates(q, [(Y + 540) / size + 1, (X + 440) / size + 1], order=3)
    big, small = noise(120.), noise(34.)
    a = np.arange(J[3] - 6, L + 62, .5); x, y, t = line(a); d, i = cKDTree(np.c_[x, y]).query(np.stack([X, Y], -1), workers=4); S, T = a[i], t[i]; U = (X - x[i]) * np.sin(T) - (Y - y[i]) * np.cos(T)
    w = shoulder(S); e = d - w; corn = ease(LIP + 120, LIP + 200, X)
    # Dunes beside the beach, then level fields with long waves
    wild = (1 - corn) * (5.5 + 3.2 * big + 1.6 * small) + corn * (7.2 + 2.4 * big + .9 * small); wild = np.maximum(wild, 1.2 + .5 * small)
    shore = SHORE + 10 * small + 16 * big * ease(40, 110, abs(Y - MID)) + ease(40, 260, abs(Y - MID)) * 60; dry = ease(-34, 26, X - shore); z = FLOOR + (wild - FLOOR) * dry
    edge = np.maximum(ease(1040, 1180, X), ease(170, 300, abs(Y - MID)) * dry); z = z + edge * (22 + 12 * big)          # hills behind which you can't see
    k = surface(S, np.clip(U, -w - 3, w + 3)); near = ease(44, 4, e) * (S > J[3] + jumps[3][4] - .1); bank_ = 1.6 * ease(3, 15, e); z = z + near * (k + bank_ - z)      # the road, with low banks
    z = z + ease(2.1, 1., e) * near * -.18
    # The gap at the bow: surf between the ship and the wall of sand it has pushed up
    l = (X - LIP); gap = jumps[3][4]; side = abs(Y - MID); face = float(grade(J[3] + gap)) - .4 - .012 * np.maximum(side - 40, 0) ** 1.5
    z = np.where((l > gap - 6) & (l < gap) & (side < 90), np.minimum(z, FLOOR + (np.maximum(face, 1) - FLOOR) * ease(gap - 6, gap - .2, l)), z); z = np.where((l > -40) & (l <= gap - 6) & (side < 110), np.minimum(z, FLOOR + 3 * ease(-10, gap, l)), z); z = np.where(l <= -6, np.minimum(z, FLOOR), z)
    gy, gx = np.gradient(z, GY, GX); slope = np.hypot(gx, gy); C = np.zeros((*z.shape, 3)); col = lambda c: np.array(list(bytes.fromhex(c))) / 255.
    def dye(c, k): C[:] += np.clip(np.broadcast_to(np.asarray(k, float), z.shape), 0, 1)[..., None] * (col(c) - C)
    dye('b9b9b6', 1); dye('9a9b98', ease(.3, .7, slope)); dye('a9aa9f', corn); dye('8f908a', corn * ease(.3, .7, slope)); dye('7f8689', ease(.6, -.6, z)); return dict(x=GX, y=GY, z=z, rgb=C, slope=slope, e=e, s=S)


if __name__ == '__main__':
    q = build(); WORK.mkdir(exist_ok=True); np.savez(WORK / 'land.npz', **{k: v.astype('f4') for k, v in q.items()}); z = q['z']
    ok = (q['e'] < 12) & (q['s'] > J[3] + jumps[3][4] + 2); j, i = np.unravel_index(np.where(ok, q['slope'], 0).argmax(), z.shape); print('grid', z.shape, 'heights', round(float(z.min()), 1), round(float(z.max()), 1), '| steepest beside the road %.0f degrees at x %.0f y %.0f' % (degrees(atan(q['slope'][j, i])), GX[i], GY[j]))
