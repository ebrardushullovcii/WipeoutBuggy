"""Writes the names over the picture from above.   python source/atlas.py work/photo/plan.jpg renders/plan.jpg"""
import json, sys
from math import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patheffects as fx, numpy as np
p = json.load(open('work/map.json')); im = plt.imread(sys.argv[1]); h, w = im.shape[:2]; W = 340.; T = W * h / w; ink = '#2b2f36'; halo = [fx.withStroke(linewidth=3.2, foreground='white')]
f = plt.figure(figsize=(w / 100, h / 100), dpi=100); a = f.add_axes([0, 0, 1, 1]); a.imshow(im, extent=(-W, W, -T, T)); a.set_xlim(-W, W); a.set_ylim(-T, T); a.axis('off')
say = lambda x, y, t, c=ink, s=13, **k: a.text(x, y, t, color=c, fontsize=s * w / 1360, ha=k.pop('ha', 'center'), va='center', weight='bold', path_effects=halo, **k)
r = p['runway']; x, y, _, l, s, _, _ = p['flight9']; red = '#c23b4a'
a.annotate('', (x + 26, y), (318, y), arrowprops=dict(arrowstyle='-|>', color=red, lw=2.6, ls=(0, (6, 4)), mutation_scale=24)); a.add_patch(plt.Circle((x, y), 5, color=red)); a.plot([x - l / 2, x + l / 2], [y, y], color=red, lw=3); a.plot([x + 10, x - 4, x + 10], [y - s / 2, y, y + s / 2], color=red, lw=3)
for q, n, k in zip(p['roads'], p['names'], range(1, 5)):
    q = np.array(q); a.plot(*q[:, :2].T, color='#1f5fa8', lw=3); a.annotate('', q[-1][:2], q[-24][:2], arrowprops=dict(arrowstyle='-|>', color='#1f5fa8', lw=3, mutation_scale=22)); a.plot(*q[0][:2], 'o', color='#1f5fa8', ms=20); a.text(*q[0][:2], str(k), color='white', fontsize=13 * w / 1360, ha='center', va='center', weight='bold')
for _, x, y, *_ in p['loot']: a.plot(x, y, '*', color='#ffd23f', mec=ink, ms=15)
x, y = p['engine'][:2]; tx, ty = p['catch'][:2]; a.annotate('', (tx, ty), (x, y), arrowprops=dict(arrowstyle='-|>', color='#7a3fa0', lw=2.4, ls='--', connectionstyle='arc3,rad=-.16', mutation_scale=22))
for b in p['belts']: a.plot(*b['button'][:2], 'o', color='#d2453f', mec='white', mew=2, ms=17)
for x, y, t in [(-246, 148, 'Hall A'), (252, 126, 'Hall B'), (-226, -208, 'Hall C'), (160, -246, 'Hall D'), (0, -24, 'Tank'), (0, 236, 'Terminal: three roofs to jump between'), (-160, 218, 'Giant suitcases'), (150, 224, 'Giant suitcases'), (88, 112, 'Control tower'), (-10, 107, 'Departure board'), (228, -46, 'Boarding stairs'), (-256, -156, 'Engine test'), (160, -14, 'You land here'), (-300, -22, 'Out to\nthe race'), (300, 8, 'In from\nthe race'), *[(q[0], q[1] - 28, 'Parked plane') for q in p['planes']], (-104, 14, 'Belt')]: say(x, y, t)
say(214, -120, 'Flight 9 lands', red, 12); say(-46, -112, 'and stops here', red, 12)
x, y = -W + 14, -T + 13
for m, c, t, d in (('o', '#1f5fa8', 'Entrance and road', 78), ('*', '#ffd23f', 'Loot', 26), ('s', '#8fc7c4', 'Tower squares that can merge', 112), ('s', '#d9dad8', 'Single tower square', 78), ('o', '#e8b27c', 'Kicker, a ramp from every side', 110), ('o', '#d2453f', 'Button that turns a belt round', 0)): a.plot(x, y, m, color=c, mec=ink, ms=13); say(x + 8, y, t, s=10.5, ha='left'); x += d + 22
a.plot([W - 114, W - 14], [T - 12] * 2, color=ink, lw=4); say(W - 64, T - 21, '100 m', s=11)
f.savefig(sys.argv[2], pil_kwargs=dict(quality=88)); print(sys.argv[2])
