"""Makes the sweeps of sweep.py small, once, in plain Python: every triangle that stands still is kept once instead of once per frame, and neighbours are stored together."""
import os, pickle, sys, time
from multiprocessing import Pool
import numpy as np
MEM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', 'sweeps')


def slim(n):
    v, f = pickle.load(open(os.path.join(MEM, n + '.pickle'), 'rb'))
    if n.startswith('driver-'): v, f = [p for one in v[::3] for p in one], [[k * len(one) + i for i in q] for k, one in enumerate(v[::3]) for q in f]
    v = np.array(v, np.float32); t = np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)], np.int64)
    _, first, same = np.unique(np.round(v * 1000).astype(np.int32), axis=0, return_index=True, return_inverse=True); t = same.reshape(-1)[t]; v = v[first]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; _, keep = np.unique(np.sort(t, 1), axis=0, return_index=True); was = len(t); t = t[keep]
    c = np.floor(v[t].mean(1) / .2).astype(np.int64); t = t[np.lexsort((c[:, 2], c[:, 1], c[:, 0]))]; np.savez(os.path.join(MEM, n + '.npz'), v=v, t=t); return '%s %d -> %d' % (n, was, len(t))


if __name__ == '__main__':
    t0 = time.time(); names = [f[:-7] for f in os.listdir(MEM) if f.endswith('.pickle')]
    with Pool(3) as p: print('RESULT', ', '.join(p.map(slim, names, 1)), '| %.0f s' % (time.time() - t0))
