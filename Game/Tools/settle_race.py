"""After stretch_race.py: sets everything beside a longer track onto the surface that is really there. python Game/Tools/settle_race.py <race_Track folder> <race_TrackLong folder> [--check]

stretch_race.py works out heights from the land's corners. Beside bridges, in channels and where roads cross, that can be metres off. Here the surface comes from the meshes
themselves: land, water, road, decks. Each thing gets as high above it as the one it was copied from. An added thing with no such surface within REACH is left out.
So are added parts of a ski lift: the lift gets longer in one piece, with its own chairs on its rope, and copies would hang in the air beside it.
Flags beside the piers sometimes start well above the sand. Lower those and their copies to the ground.
--check only counts what is more than half a metre off and changes nothing. It ends with an error if something added is.
"""
import argparse, collections, json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stretch_race as sr

CELL, REACH, OFF, HANGS = 8., 3., .5, 1.   # metres. What hangs higher than HANGS, like clouds and rings, stays where it is
FLAG_REACH = 12.       # a flag beside a high pier can be nearly eight metres above the sand


def triangles(folder, layout):
    own = {p['mesh'] for p in layout['places'] if np.allclose(p['matrix'], np.eye(4))}; out = []
    for f in sorted(os.listdir(folder)):
        if not f.endswith('.glb') or re.search(r'_LOD[1-9]\.glb$', f) or re.sub(r'_LOD\d$', '', f[:-4]) not in own: continue
        g = sr.Glb(os.path.join(folder, f))
        for m in g.doc['meshes']:
            for q in m['primitives']: v = g.list(q['attributes']['POSITION']) @ sr.OURS.T; out.append(v[g.list(q['indices']).reshape(-1, 3).astype(np.int64)])
    return np.concatenate(out)


class Surface:
    def __init__(self, tri):
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); self.t = tri[abs(n[:, 2]) > .25 * np.linalg.norm(n, axis=1).clip(1e-9)].astype(float)   # nothing stands on a wall
        lo, hi = (np.floor(f(self.t[:, :, :2], 1) / CELL).astype(np.int64) for f in (np.min, np.max)); w = hi - lo + 1; big = w.prod(1) > 40000; self.big = np.flatnonzero(big)
        i = np.flatnonzero(~big); c = w[i].prod(1); r = np.repeat(i, c); o = np.arange(len(r)) - np.repeat(np.cumsum(c) - c, c)
        key = (lo[r, 0] + o % w[r, 0] + 50000) * 200000 + lo[r, 1] + o // w[r, 0] + 50000; s = np.argsort(key, kind='stable'); self.key, self.tri = key[s], r[s]

    def heights(self, p):
        k = (int(np.floor(p[0] / CELL)) + 50000) * 200000 + int(np.floor(p[1] / CELL)) + 50000; a, b = np.searchsorted(self.key, [k, k + 1]); i = np.r_[self.tri[a:b], self.big]
        A, B, C = self.t[i, 0], self.t[i, 1], self.t[i, 2]; d = (B[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 1] - C[:, 1]); d = np.where(abs(d) < 1e-9, np.nan, d)
        u = ((B[:, 1] - C[:, 1]) * (p[0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (p[1] - C[:, 1])) / d; v = ((C[:, 1] - A[:, 1]) * (p[0] - C[:, 0]) + (A[:, 0] - C[:, 0]) * (p[1] - C[:, 1])) / d
        return (u * A[:, 2] + v * B[:, 2] + (1 - u - v) * C[:, 2])[(u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('source'); ap.add_argument('target'); ap.add_argument('--check', action='store_true'); o = ap.parse_args()
    A, B = (json.load(open(os.path.join(f, 'layout.json'), encoding='utf8')) for f in (o.source, o.target)); a, b = Surface(triangles(o.source, A)), Surface(triangles(o.target, B))
    base = {p['name']: np.array(p['matrix'])[:3, 3] for p in A['places']}; keep, off, gone, n, stood = [], [], [], 0, {}; ropes = any('lift_ropes' in p['mesh'].lower() for p in B['places'])
    for p in B['places']:
        m = re.match(r'(.*) more \d+$', p['name']); name = m[1] if m else p['name']; q = np.array(p['matrix'])[:3, 3]; keep.append(p)
        if name not in base or np.allclose(p['matrix'], np.eye(4)): continue
        if m and p['mesh'].startswith('Lift_') and ropes: n += 1; off.append((True, p['mesh'], 99.)); keep.pop(); gone.append(p['mesh']); continue
        if name not in stood: h = base[name][2] - a.heights(base[name]); stood[name] = h[abs(h).argmin()] if len(h) else None
        high = stood[name]
        flag = re.fullmatch(r'Sail_\d+', p['mesh']) and high is not None and high > OFF
        if flag: high = 0.
        if high is None or abs(high) > HANGS: continue
        n += 1; h = q[2] - b.heights(q) - high; by = h[abs(h).argmin()] if len(h) else 99.
        if abs(by) <= .05: continue
        if abs(by) > OFF: off.append((bool(m), p['mesh'], round(float(by), 2)))
        if o.check: continue
        if abs(by) <= (FLAG_REACH if flag else REACH): p['matrix'][2][3] = float(q[2] - by)
        elif m: keep.pop(); gone.append(p['mesh'])
    count = lambda l: dict(collections.Counter(re.sub(r'_?\d+$', '', x) for x in l).most_common(6)); added = [x[1] for x in off if x[0]]
    print(f'{n} things looked at, more than {OFF} m off: {len(added)} added {count(added)}, {len(off) - len(added)} from the track {count([x[1] for x in off if not x[0]])}')
    if o.check: sys.exit(1 if added else 0)
    B['places'] = keep; json.dump(B, open(os.path.join(o.target, 'layout.json'), 'w')); print(f'all set onto their surface, {len(gone)} left out {count(gone)}')


if __name__ == '__main__': main()
