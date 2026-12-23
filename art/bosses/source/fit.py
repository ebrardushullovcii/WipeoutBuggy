"""Road check: python fit.py. Drives both bosses down all four roads against the real map geometry.
Needs work/obst.npz (map points near the roads) and work/hull.npz (every boss vertex over its clips)."""
import numpy as np, os, json, time
from scipy.spatial import ConvexHull, cKDTree
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work'); T = time.time()
O = np.load(W + '/obst.npz'); H = np.load(W + '/hull.npz'); names, pts, idx = O['names'], O['pts'], O['idx']; tree = cKDTree(pts[:, :2]); BAND = .5
SOFT = ('Regatta', 'Port flag', 'Coconut', 'Sail')     # bunting, flags and palms (crowns and trunks listed apart below)


def bands(P):
    out = []
    for k in range(int(np.ceil(P[:, 2].max() / BAND))):
        q = P[(P[:, 2] >= k * BAND - .05) & (P[:, 2] < (k + 1) * BAND + .05)][:, :2]; out.append(ConvexHull(q).equations if len(q) > 8 else None)
    return out


def signed(eq, q): return (q @ eq[:, :2].T + eq[:, 2]).max(1)      # outside distance to a convex outline (never overstated inside corners)


rep = {}
for key, span in (('surf-van|Drive', 3.43), ('board-giant|Walk', 0)):
    B = bands(H[key]); R = np.hypot(H[key][:, 0], H[key][:, 1]).max() + 1.5
    for road in (1, 2, 3, 4):
        p = O['p%d' % road]; h = O['h%d' % road]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]
        d = np.gradient(p[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nr = np.stack([d[:, 1], -d[:, 0]], 1)
        _, jn = cKDTree(p[:, :2]).query(pts[:, :2]); la = ((pts[:, :2] - p[jn, :2]) * nr[jn]).sum(1); mid = np.nanmedian(h[jn][:, 6:11], axis=1); g_ = h[jn, np.clip(np.round(la / .75).astype(int) + 8, 0, 16)]
        up = pts[:, 2] - np.where(np.isfinite(g_) & (np.abs(g_ - mid) < .6), g_, mid)     # height above the ground right below
        stops = np.arange(14, s[-1] - 24, 1.0); offs = np.arange(-1.5, 1.51, .25); table = np.full((len(stops), len(offs)), 9.); who = {}
        for a, st in enumerate(stops):
            for b, of in enumerate(offs):
                at = lambda t: np.array([np.interp(t, s, p[:, i] + nr[:, i] * of) for i in (0, 1)]); ht = lambda t: np.interp(t, s, np.nan_to_num(h[:, 8], nan=0))
                if span: r, f = at(st - span), at(st + span); c = (r + f) / 2; fw = (f - r) / np.linalg.norm(f - r); z0 = (ht(st - span) + ht(st + span)) / 2; sl = (ht(st + span) - ht(st - span)) / (2 * span)
                else: c = at(st); q = at(st + 1) - at(st - 1); fw = q / np.linalg.norm(q); z0 = ht(st); sl = 0
                if a == 0 or True:
                    I = tree.query_ball_point(c, R); Q = pts[I]; v = Q[:, :2] - c; loc = np.stack([v @ np.array([-fw[1], fw[0]]), -(v @ fw)], 1); z = up[I]
                best = 9.; w_ = None
                for k, eq in enumerate(B):
                    if eq is None: continue
                    m = (z > max(k * BAND, .25)) & (z <= (k + 1) * BAND)
                    if not m.any(): continue
                    g = signed(eq, loc[m]); n = names[idx[np.array(I)[m]]]; hard = ~np.array([str(x).startswith(SOFT) for x in n])
                    for flag, sel in (('hard', hard), ('soft', ~hard)):
                        if sel.any():
                            j = g[sel].argmin(); e = g[sel][j]; nm = str(n[sel][j]).split('.')[0]
                            if flag == 'hard' and e < best: best, w_ = e, (nm, round((k + .5) * BAND, 1))
                            if flag == 'soft' and e < 0 and of == 0: who[nm] = min(who.get(nm, (9,)), (round(float(e), 2), round((k + .5) * BAND, 1), int(st)))
                table[a, b] = best
                if of == 0 and best < rep.get((key, road), (9,))[0]: rep[key, road] = (round(float(best), 2), w_, int(st))
        # smoothest lane that keeps the most room: widest path over offsets, one step of 0.25 m per metre
        lane = table[0].copy()
        for a in range(1, len(stops)):
            prev = np.maximum(lane, np.maximum(np.r_[-9, lane[:-1]], np.r_[lane[1:], -9])); lane = np.minimum(prev, table[a])
        print(key, 'road', road, '| on the path centre', rep.get((key, road)), '| best lane %.2f m' % lane.max(), '| brushes', {k: v for k, v in sorted(who.items(), key=lambda q: q[1])[:4]}, flush=True)
print('time', round(time.time() - T, 1))
