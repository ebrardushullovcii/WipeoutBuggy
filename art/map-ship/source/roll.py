"""Free driving with the coast's test car, flat out from 4,000 random open spots and never steering, once level and once on the leaning ship.
python source/roll.py [speeds in m/s]"""
import sys, json; import numpy as np, numba
from pathlib import Path
HERE = Path(__file__).resolve().parent; WORK = HERE / '..' / 'work'; sys.path[:0] = [str(HERE)]
import lean; roam = lean.roam
def starts(w, n=4000, seed=5):
    r = np.random.default_rng(seed); G = w['G']; gy, gx = np.gradient(G, .5); k = n * 8; S = np.c_[r.uniform(-300, 306, k), r.uniform(-146, 146, k), r.uniform(0, 2 * np.pi, k)]
    i = np.round((S[:, 0] - w['lo'][0]) * 2).astype(int); j = np.round((S[:, 1] - w['lo'][1]) * 2).astype(int); S = S[(G[j, i] > 11) & (np.hypot(gx[j, i], gy[j, i]) < .45)]; return S[roam.clear(*roam.args(w), S)][:n]
if __name__ == '__main__':
    w = roam.load(str(WORK / 'collision.npz')); S = starts(w); d = np.load(WORK / 'map.npz')['d']
    for v in [float(a) for a in sys.argv[1:]] or [16.7, 21., 26.4]:
        for label, how in (('level', None), ('leaning', lean.CYCLE)):
            q = lean.batch(w, S, v, 25, how); D = q[:, 1]; stop = q[:, 0] == 2; names = [w['names'][int(i)] if i >= 0 else 'ground' for i in q[stop, 6]]; top = {n: names.count(n) for n in sorted(set(names), key=names.count, reverse=True)[:7]}
            print('%3.0f km/h %-8s stopped %4.1f%%, a jump every %3.0f m, %2.0f%% of the time in the air, longest jump %3.0f m, end in the sea %2.0f%%, still on board after 25 s %2.0f%%' % (v * 3.6, label, 100 * stop.mean(), D.sum() / q[:, 9].sum(), 100 * q[:, 2].sum() / (D.sum() / v), q[:, 7].max(), 100 * np.isin(q[:, 0], (1, 3)).mean(), 100 * (q[:, 0] == 0).mean()), top)
