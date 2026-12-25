"""The ground of the race as height fields: the mountain from the ski valley down to the last jump, and the moon at the end.
python source/land.py       writes work/land.npz (needs data/neighbours.npz)"""
import sys; sys.path.insert(0, 'source')
from route import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
STEP = 1.5
N = np.load('data/neighbours.npz'); LOW = 3.                            # height of the valley under the climb
SKIZ = float(grade(-62.)) - float(N['ski_gate'][2]) + .08; MOONZ = FINISH - float(N['moon_gate'][2]) + .08
def sample(k, x, y, off, z): return map_coordinates(N[k + '_z'].astype(float), [(y - off[1] - N[k + '_y'][0]) / 2, (x - off[0] - N[k + '_x'][0]) / 2], order=1, mode='nearest') + z
_a = np.arange(-60, UP + 40, 6.); _x, _y, _ = line(_a); _g = grade(_a)
def mountain(x, y):
    """A slope that is as high everywhere as the road near it, falling to the valley in the south."""
    x, y = np.asarray(x, float), np.asarray(y, float); q = np.c_[x.ravel(), y.ravel()]; out = np.empty(len(q))
    for i in range(0, len(q), 20000): p = q[i:i + 20000]; w = 1 / ((p[:, :1] - _x) ** 2 + (p[:, 1:] - _y) ** 2 + 500.) ** 2; out[i:i + 20000] = (w @ _g) / w.sum(1)
    z = out.reshape(x.shape); d = cKDTree(np.c_[_x, _y]).query(q)[0].reshape(x.shape)
    return z + ease(60, 500, d) * (LOW + 26 - z) * .9
def build():
    a = np.arange(-60, SKY, .5); x, y, t = line(a); X0_, Y0_ = np.floor((x.min() - 105) / 3) * 3, np.floor((y.min() - 90) / 3) * 3; nx, ny = int((x.max() + 105 - X0_) / STEP) + 1, int((y.max() + 90 - Y0_) / STEP) + 1
    xx, yy = np.meshgrid(X0_ + np.arange(nx) * STEP, Y0_ + np.arange(ny) * STEP); pts = np.stack([xx, yy], -1)
    free = abs(a - over) > ARCH - 2; a_, x_, y_, t_ = a[free], x[free], y[free], t[free]; dist, ii = cKDTree(np.c_[x_, y_]).query(pts, workers=4)      # under the bridge the ground follows the lower road
    S = a_[ii]; U = (xx - x_[ii]) * np.sin(t_[ii]) - (yy - y_[ii]) * np.cos(t_[ii]); w = shoulder(S); e = dist - w
    rng = np.random.default_rng(8)
    def noise(n): return zoom(rng.normal(0, .62, (int(n * ny / nx) + 1, n)), (ny / (int(n * ny / nx) + 1), nx / n), order=3)[:ny, :nx]
    M, Q = noise(9), noise(40); pad = lambda v: np.pad(v, ((0, ny - v.shape[0]), (0, nx - v.shape[1])), mode='edge'); M, Q = pad(M), pad(Q)
    z = mountain(xx, yy) + ease(4, 60, e) * (3.5 + 6 * M) + 1. * Q * ease(4, 30, e)
    # ---- the ski valley behind the start
    f0 = radians(START); ahead = xx * cos(f0) + yy * sin(f0); ws = ease(10, -52, ahead + 6 * M); z += ws * (sample('ski', xx, yy, SKI, SKIZ) - z)
    # ---- the valley under the climb
    xs, ys, ts = line(np.arange(SKY, L, 4.)); far = cKDTree(np.c_[xs, ys]).query(pts)[0]; past = (xx - x[-1]) * cos(t[-1]) + (yy - y[-1]) * sin(t[-1])
    z += ease(70, 20, far) * ease(-60, 20, past) * (LOW + .8 * Q - z); z = np.maximum(z, LOW - 1.5)
    # ---- the road and its shoulders
    surf = surface(S, np.clip(U, -w - 4, w + 4)); inner = np.maximum(ease(-56, -62, ahead) * (dist < 60), ease(-3, 9, past)); f = np.maximum(ease(2, 34, e), inner)
    z = surf * (1 - f) + f * z; z += ease(6, 1, e) * (1 - inner) * np.minimum(0, surf - .18 - z)
    # ---- under the shortcuts
    for i in (0, 1):
        x0, y0, t0 = line(cuts[i][0]); l = (xx - x0) * cos(t0) + (yy - y0) * sin(t0); u = (xx - x0) * sin(t0) - (yy - y0) * cos(t0); d = cutlen(i); end = np.minimum(l, d - l); q = np.clip(l, 0, d); half = shortcut_width(i, q); base = deck(i, q, np.clip(u, -half, half), 0.); on = (l > -1) & (l < d + 1)   # across too: at the forks a shortcut leans
        if i == 0: z += window(46, d - 46, l, 14) * ease(34, 16, abs(u)) * (base - 4.3 - z)                                          # a street for the chalets
        else: top = deck(i, q, np.clip(u, -half, half)); z += on * window(20, d - 20, l, 14) * ease(half + 22, half + 1, abs(u)) * (top - .12 - z)      # the bob run lies in the ground: no walls
        z += ease(-6, 10, end) * ease(half + 14, half + 1, abs(u)) * ease(58, 42, end) * (base - .11 - z); z += on * ease(-1, 4, end) * ease(half + 5, half + 1.5, abs(u)) * np.minimum(0, deck(i, q, np.clip(u, -half, half)) - .15 - z)
    z += ease(4, 1.5, e) * (1 - inner) * np.minimum(0, surf - .18 - z)                                                              # their mouths never lift the main road
    # ---- the three jumps
    for i, ((p, g, m, h_, gap), (d0, s1, u1, run)) in enumerate(zip(jumps, fall)):
        x0, y0, t0 = line(p); l = (xx - x0) * cos(t0) + (yy - y0) * sin(t0); u = (xx - x0) * sin(t0) - (yy - y0) * cos(t0)
        side = ramp_z(i, np.minimum(p + l, p), u) - .082 + np.maximum(l, 0) * (m - .083 * ease(20, 27, abs(u))); z += ease(-25, -18, l) * ease(4, 2.05, l) * ease(37, 28.5, abs(u)) * (side - z); z -= .37 * ease(.04, 1.85, l) * ease(5, 3, l) * ease(32, 27, abs(u))
        bed = float(grade(p + gap)) - (8., 11., 9.)[i]; reach = (85., 80., 90.)[i]; c = l - gap / 2; half = gap / 2 - 2. + ease(40, 90, abs(u)) * 5
        cut = ease(half + .05, half - 3.3, abs(c)) * ease(reach, reach - 40, abs(u)) * ease(4, 12, np.where((S > p - 60) & (S < p + run), 99, e)); z += cut * (np.minimum(bed + .4 * Q, z) - z)
        z += ease(gap - 2, gap + 1, l) * ease(gap + 12, gap + 7, l) * ease(40, 34, abs(u)) * np.minimum(0, surface(p + np.maximum(l, gap), u) - .16 - z)
    # ---- air below the bridge
    x0, y0, t0 = line(over); l = (xx - x0) * cos(t0) + (yy - y0) * sin(t0); u = (xx - x0) * sin(t0) - (yy - y0) * cos(t0)
    z += (abs(l) < ARCH + 1) * ease(24, 18.5, abs(u)) * np.minimum(0, surface(over + l, np.clip(u, -17, 17)) - .25 - 3. * ease(ARCH - 2, ARCH - 14, abs(l)) - z)
    out = dict(x=xx, y=yy, z=z, S=S, D=dist, E=e)
    # ---- the moon, every 2 m, level under the road. It ends at its own round edge
    mx, my = np.meshgrid(N['moon_x'] + MOON[0], N['moon_y'] + MOON[1]); mz = N['moon_z'].astype(float) + MOONZ; b = np.arange(EDGE - 30, L + 62, .5); bx, by, bt = line(b); d, j = cKDTree(np.c_[bx, by]).query(np.stack([mx, my], -1)); u = (mx - bx[j]) * np.sin(bt[j]) - (my - by[j]) * np.cos(bt[j]); w = shoulder(b[j])
    s = surface(b[j], np.clip(u, -w - 2, w + 2)); f = np.maximum(ease(1, 26, d - w), ease(L + 30, L + 60, b[j])); under_ = ease(L + 34, L + 26, b[j]); mz = s * (1 - f) + f * mz; mz += ease(4, 1, d - w) * under_ * np.minimum(0, s - .2 - mz)
    oval = np.hypot((mx - MOON[0]) / 294, (my - MOON[1]) / 249); out.update(mx=mx, my=my, mz=mz, oval=oval); return out
if __name__ == '__main__':
    q = build(); np.savez('work/land.npz', **{k: v.astype('f4') for k, v in q.items()}); z = q['z']; gy, gx = np.gradient(z, STEP); s = np.degrees(np.arctan(np.hypot(gx, gy))); near = (q['E'] < 25) & (q['S'] < UP)
    print('grid', z.shape, 'heights', round(float(z.min()), 1), round(float(z.max()), 1), '| from the road to 25 m beside it: steeper than 40 degrees on %.1f%%, than 55 on %.1f%%' % (100 * (s[near] > 40).mean(), 100 * (s[near] > 55).mean()), '| ski', round(SKIZ, 2), 'moon', round(MOONZ, 2))
    from PIL import Image
    nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); im = np.clip((-gx * -.55 - gy * .5 + .67) * nz, 0, 1) * .8 + .2; im = np.repeat(im[..., None], 3, -1); im[s > 40] = (.9, .3, .2); im[q['D'] < racing(q['S'])] *= (.6, .75, 1.); Image.fromarray((im[::-1] * 255).astype('u1')).save('work/land.png')
