"""Closes the gap between a map's ground and the land around it: python Game/Tools/close_seam.py <folder with the map's .glb files> [--ground Dam_ground] [--around Far_mountains]

The land around starts a little lower than the ground ends, and has far fewer corners, so water and sky showed through. This adds a strip to the land around it.
It starts at the ground's own edge, corner for corner, and goes down below the land outside. Neither has collision, so nothing drives differently.
Run by Import-Art.ps1 after a fresh export of the Dam. A file that already has its strip stays as it is.
"""
import argparse, json, os, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stretch_race as sr
from settle_race import Surface

OUT, UNDER, NEAR = 3., .35, 7.   # metres: how far the strip reaches outward, how deep it ends below the land there, and how near that land has to begin
colors = lambda c: c.astype(float)[:, :3] / (1. if c.dtype.kind == 'f' else np.iinfo(c.dtype).max)


def parts(g):
    for m in g.doc['meshes']:
        for q in m['primitives']: yield q, g.list(q['attributes']['POSITION']) @ sr.OURS.T, colors(g.list(q['attributes']['COLOR_0'])), g.list(q['indices']).reshape(-1, 3).astype(np.int64)


def strip(ground, around):
    """Corners, colors and faces of the strip, in Blender's axes."""
    P = [(v, c, t) for _, v, c, t in parts(ground)]; at = np.cumsum([0] + [len(v) for v, _, _ in P[:-1]])
    v, c = np.concatenate([p[0] for p in P]).astype(float), np.concatenate([p[1] for p in P]); t = np.concatenate([p[2] + o for p, o in zip(P, at)])
    _, first, same = np.unique(v.round(3), axis=0, return_index=True, return_inverse=True); t = same.reshape(-1)[t]; v, c = v[first], c[first]
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); key, n = np.unique(np.sort(e, 1), axis=0, return_counts=True); rim = key[n == 1]
    lo, hi = v[:, :2].min(0), v[:, :2].max(0); on = lambda p: (abs(p[:, :2] - lo) < .02) | (abs(p[:, :2] - hi) < .02)   # only the map's outer edge, not holes for water or tunnels
    A, B = on(v[rim[:, 0]]), on(v[rim[:, 1]]); rim = rim[(A & B).any(1)]
    q = next(parts(around)); land, paint = q[1].astype(float), q[2]; surface = Surface(land[q[3]]); tree = cKDTree(land[:, :2])
    use = np.unique(rim); side = np.where(abs(v[use, :2] - lo) < .02, -1., 0.) + np.where(abs(v[use, :2] - hi) < .02, 1., 0.); far = v[use, :2] + side * OUT
    d, near = tree.query(v[use, :2]); z = np.full(len(use), np.nan)
    for i, p in enumerate(far):
        h = surface.heights(np.r_[p, 0.])
        if len(h) and d[i] < NEAR: z[i] = min(h.max(), v[use[i], 2] + .3) - UNDER   # never up like a wall
    have = np.isfinite(z); new = np.full(len(v), -1); new[use[have]] = np.arange(have.sum()); k = have.sum()
    top = v[use[have]] - [0, 0, .01]; low = np.c_[far[have], z[have]]; e = new[rim]; e = e[(e >= 0).all(1)]
    f = np.concatenate([np.c_[e[:, 0], e[:, 1], e[:, 1] + k], np.c_[e[:, 0], e[:, 1] + k, e[:, 0] + k]]); w = np.r_[top, low]
    up = np.cross(w[f[:, 1]] - w[f[:, 0]], w[f[:, 2]] - w[f[:, 0]])[:, 2] < 0; f[up] = f[up][:, [0, 2, 1]]
    return w, np.r_[c[use[have]], paint[near[have]]], f, len(rim)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('folder'); ap.add_argument('--ground', default='Dam_ground'); ap.add_argument('--around', default='Far_mountains'); o = ap.parse_args()
    path = os.path.join(o.folder, o.around + '.glb'); a = sr.Glb(path)
    if a.doc['asset'].get('extras', {}).get('seam'): print('the strip is there already'); return
    w, c, f, rim = strip(sr.Glb(os.path.join(o.folder, o.ground + '.glb')), a)
    q, v, _, t = next(parts(a)); at = q['attributes']; n = np.zeros_like(w); face = np.cross(w[f[:, 1]] - w[f[:, 0]], w[f[:, 2]] - w[f[:, 0]])
    for i in range(3): np.add.at(n, f[:, i], face)
    n /= np.linalg.norm(n, axis=1)[:, None].clip(1e-9)
    old = {k: a.list(at[k]) for k in at}; add = {'POSITION': w @ sr.OURS, 'NORMAL': n @ sr.OURS, 'COLOR_0': np.c_[c, np.ones(len(c))][:, :old['COLOR_0'].shape[1]]}; assert set(old) == set(add), list(old)
    for k, x in old.items():
        y = add[k] if x.dtype.kind == 'f' else np.rint(add[k] * np.iinfo(x.dtype).max); at[k] = a.add(np.r_[x, y.astype(x.dtype)], f'VEC{x.shape[1]}')
    p = a.doc['accessors'][at['POSITION']]; x = a.list(at['POSITION']); p['min'], p['max'] = x.min(0).tolist(), x.max(0).tolist()
    q['indices'] = a.add(np.r_[t, f + len(v)].astype('u4').ravel(), 'SCALAR'); a.doc['asset'].setdefault('extras', {})['seam'] = True; a.save(path)
    print(f'closed {o.around}: {len(f)} faces along {len(w) // 2} of the edge\'s corners, {rim} edges')


if __name__ == '__main__': main()
