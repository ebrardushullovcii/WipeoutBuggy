"""Free driving with the coast's test car: how often it gets stopped, how often it jumps, and what stops it.

  python source/roll.py [collision.npz]      4,000 random open spots and directions, at three speeds"""
import design, json, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, moonroam as roam


def one(job):
    path, v, n = job; w = roam.load(path); g = np.random.default_rng(5); G = w['G']; gy, gx = np.gradient(G, .5); S = np.c_[g.uniform(w['ax'][0] + 25, w['ax'][-1] - 25, n * 9), g.uniform(w['ay'][0] + 25, w['ay'][-1] - 25, n * 9), g.uniform(0, 2 * np.pi, n * 9)]
    S = S[np.hypot(S[:, 0] / design.OVAL[0], S[:, 1] / design.OVAL[1]) < 1]; i = np.round((S[:, 0] - w['lo'][0]) * 2).astype(int); j = np.round((S[:, 1] - w['lo'][1]) * 2).astype(int); S = S[np.hypot(gx[j, i], gy[j, i]) < .45]; S = S[roam.clear(*roam.args(w), S)][:n]
    o, q = roam.report('moon', w, S, v); d = q[:, 1]; a, b = design.CLOUD[:2]; stop = (q[:, 0] == 2) & (np.hypot(q[:, 4] / a, q[:, 5] / b) < 1)          # past that the cloud has already thrown the car back; np.save('work/roll-%d.npy' % round(v), np.c_[S, q])
    return dict(kmh=o['kmh'], drives=len(S), stopped_pct=round(100 * float(stop.mean()), 1), air_pct=o['air_pct'], one_jump_every_m=round(float(d.sum() / max(1, q[:, 9].sum()))), longest_jump_middle_m=round(float(np.median(q[:, 7])), 1), what={k: n for k, n in sorted({k: int(sum(stop & (q[:, 6] == i))) for i, k in [(-1, 'steep ground')] + [(i, '%s %d' % (k, i)) for i, k in enumerate(w['names'])]}.items(), key=lambda t: -t[1]) if n})


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else 'work/collision.npz'
    with ProcessPoolExecutor(3) as pool:
        for o in pool.map(one, [(path, v, 4000) for v in (16.7, 21., 26.4)]): print(json.dumps(o))
