"""Do the moves jump anywhere, do the loops close, and do moves that follow each other fit? The wheel looks the same after every fifth of a turn. python smooth.py"""
import json
from math import *
M = json.load(open('../moves.json')); C = M['clips']; bad = 0


def angle(p, q):
    k = 1 if sum(a * b for a, b in zip(p, q)) > 0 else -1; return degrees(4 * asin(min(1, sqrt(sum((a - k * b) ** 2 for a, b in zip(p, q))) / 2)))


for c, v in C.items():
    turns, slides = [], []
    for n, e in v['parts'].items():
        r, l = e['rot'], e['loc']; step = lambda f, x: max(((f(a, b), n, round(i / M['fps'], 2)) for i, (a, b) in enumerate(zip(x, x[1:]))), default=(0, n, 0)); turns.append(step(angle, r)); slides.append(step(dist, l))
        if v['loop'] and (angle(r[0], r[-1]) > 1.5 or dist(l[0], l[-1]) > .05): bad += 1; print('LOOP OPEN', c, n, round(angle(r[0], r[-1]), 1), round(dist(l[0], l[-1]), 2))
    a, b = max(turns), max(slides); bad += a[0] > 120; print(f'{c:12} fastest turn in 1/15 s: {a[0]:.0f} degrees, {a[1]} at {a[2]} s. Longest slide {b[0]:.2f} m, {b[1]} at {b[2]} s')
for a, b in (('Idle', 'Collect'), ('Collect', 'Idle'), ('Snap', 'Idle'), ('PayOut', 'Idle'), ('Idle', 'Shut'), ('Shut', 'Closed'), ('Closed', 'Open'), ('Open', 'Idle'), ('Idle', 'KnockedOut'), ('KnockedOut', 'Revive'), ('Revive', 'Idle')):
    g = max((angle(C[a]['parts'][n]['rot'][-1], C[b]['parts'][n]['rot'][0]), n) for n in C[a]['parts'] if n in C[b]['parts'] and n != 'S2_Wheel'); bad += g[0] > 40; print(f'{a} -> {b}: biggest step {g[0]:.0f} degrees ({g[1]})')
print('SMOOTH' if not bad else f'{bad} PROBLEMS')
