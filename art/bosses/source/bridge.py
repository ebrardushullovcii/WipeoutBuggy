"""Bridge check: finds a smooth driving line over the road 1 bridge for each boss and reports the room left.
Obstacle heights are measured from the ground right below them, so slopes and the deck itself don't count as hits."""
import numpy as np, os, time
from scipy.spatial import ConvexHull, cKDTree
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work'); T = time.time()
O = np.load(W + '/obst.npz'); H = np.load(W + '/hull.npz'); p, h = O['p1'], O['h1']; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]
S0, S1 = 125., 222.; m = (s > S0 - 25) & (s < S1 + 25); lo, hi = p[m][:, :2].min(0) - 8, p[m][:, :2].max(0) + 8
P = O['pts']; k = ((P[:, :2] > lo) & (P[:, :2] < hi)).all(1); P = P[k]; N = O['names'][O['idx'][k]]
hard = ~np.array([str(n).startswith(('Regatta', 'Port flag', 'Coconut', 'Sail')) for n in N]); P = P[hard]; N = N[hard]
d = np.gradient(p[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nr = np.stack([d[:, 1], -d[:, 0]], 1)
_, j = cKDTree(p[:, :2]).query(P[:, :2]); lat = ((P[:, :2] - p[j, :2]) * nr[j]).sum(1); col = np.clip(np.round(lat / .75).astype(int) + 8, 0, 16)
g = h[j, col]; near = np.nanmedian(h[j][:, 6:11], axis=1); g = np.where(np.isfinite(g) & (np.abs(g - near) < .6), g, near); up = P[:, 2] - g
k = up > .3; P, N, up = P[k], N[k], up[k]; tree = cKDTree(P[:, :2]); knots = np.linspace(S0, S1, 9)
for key, span in (('surf-van|Drive', 3.43), ('board-giant|Walk', 0)):
    V = H[key]; B = []
    for b in range(int(up.max() / .5) + 1):
        q = V[(V[:, 2] >= b * .5 - .1) & (V[:, 2] < b * .5 + .6)][:, :2]; B.append(ConvexHull(q).equations if len(q) > 8 else None)
    R = np.hypot(V[:, 0], V[:, 1]).max() + 1
    def run(o, full=False, step=2.):
        f = CubicSpline(knots, np.r_[0, o, 0], bc_type='clamped'); pos = lambda t: np.array([np.interp(t, s, p[:, i]) + np.interp(t, s, nr[:, i]) * (f(t) if S0 < t < S1 else 0) for i in (0, 1)]); out = []
        for st in np.arange(S0, S1, step):
            a, b = (pos(st - span), pos(st + span)) if span else (pos(st - .7), pos(st + .7)); c = (a + b) / 2; w = (b - a) / np.linalg.norm(b - a); I = np.array(tree.query_ball_point(c, R)); best = (9., '', 0)
            if len(I):
                v = P[I][:, :2] - c; L = np.stack([v @ np.array([-w[1], w[0]]), -(v @ w)], 1); z = up[I]
                for q, eq in enumerate(B):
                    sel = (z > q * .5) & (z <= q * .5 + .5)
                    if eq is None or not sel.any(): continue
                    e = (L[sel] @ eq[:, :2].T + eq[:, 2]).max(1); i = e.argmin()
                    if e[i] < best[0]: best = (float(e[i]), str(N[I[sel]][i]), round(float(z[sel][i]), 1))
            out.append((*best, st))
        r = min(out); return r if full else -r[0] + .004 * float(np.sum(np.diff(np.r_[0, o, 0], 2) ** 2))
    r0 = run(np.zeros(7), True); b = minimize(run, np.zeros(7), method='Powell', options=dict(maxfev=260, xtol=.05, ftol=.01), bounds=[(-2, 2)] * 7).x; r = run(b, True, 1.)
    print(key, '| crowd path', r0, '| driving line %.2f m to' % r[0], r[1:], '| sideways shift', b.round(2), flush=True)
low = {}; V = H['surf-van|Drive']; rep = {}
for y in np.arange(-6.65, 6.1, .5): q = V[(np.abs(V[:, 1] - y) < .3) & (np.abs(V[:, 0]) < 3.2)]; low[y] = q[:, 2].min() + .09
for road in (1, 2, 3, 4):
    q, hh = O['p%d' % road], O['h%d' % road]; ss = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]; gz = np.nanmedian(hh[:, 5:12], axis=1); G = lambda t: np.interp(t, ss, gz); L = []
    for st in np.arange(14, ss[-1] - 24, .5):
        zf, zr = G(st + 3.43), G(st - 3.43)
        for y, l in low.items():
            if abs(abs(y) - 3.43) > 1.6: L.append((round(float((zf + zr) / 2 - y / 3.43 * (zf - zr) / 2 + l - G(st - y)), 2), round(float(y), 2), float(st)))
    print('van underside, road', road, 'least gap', min(L)); 
print('time', round(time.time() - T, 1))
