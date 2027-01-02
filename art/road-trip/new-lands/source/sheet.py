"""Pictures of models beside each other: python3 sheet.py park out.jpg Name[@lift][+Name@lift] ... Each group stands on its own spot."""
import importlib, sys
from kit import *
land, to, *names = sys.argv[1:]; L = importlib.import_module(land); studio(getattr(L, 'NIGHT', True)); x = 0.; tops = []; wide = 0.
for g in names:
    parts = [p.split('@') for p in g.split('+')]; ms = [(L.MODELS[p[0]](), float(p[1]) if len(p) > 1 else 0.) for p in parts]; lo = min(min(v[0] for v in m.v) for m, _ in ms); hi = max(max(v[0] for v in m.v) for m, _ in ms)
    for m, z in ms: obj(m, (x - lo, 0, z))
    tops.append(max(max(v[2] for v in m.v) + z for m, z in ms)); x += hi - lo + max(.6, (hi - lo) * .1)
h = max(tops); w = max(x, h * 1.6); far = w * 1.42 + 4
shoot(to, (x / 2 - w * .12, -far, h * .5 + far * .2), (x / 2, 0, h * .46), 50, (1100, min(800, int(1100 * min(max(h * 1.3 / w, .36), .75)))))
