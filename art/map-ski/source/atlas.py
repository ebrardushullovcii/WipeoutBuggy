"""Writes the names over the picture from above.   python source/atlas.py work/photo/plan.jpg renders/plan.jpg"""
import json, sys
from math import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patheffects as fx, numpy as np
p = json.load(open('work/map.json')); im = plt.imread(sys.argv[1]); h, w = im.shape[:2]; W = 340.; T = W * h / w; ink = '#2b2f36'; halo = [fx.withStroke(linewidth=3.2, foreground='white')]; k_ = w / 1360
f = plt.figure(figsize=(w / 100, h / 100), dpi=100); a = f.add_axes([0, 0, 1, 1]); a.imshow(im, extent=(-W, W, -T, T)); a.set_xlim(-W, W); a.set_ylim(-T, T); a.axis('off')
say = lambda x, y, t, c=ink, s=13, **k: a.text(x, y, t, color=c, fontsize=s * k_, ha=k.pop('ha', 'center'), va='center', weight='bold', path_effects=halo, **k)
q = np.array(p['ring'] + p['ring'][:1]); a.plot(*q[:, :2].T, color='#c23b8a', lw=2.4, ls=(0, (6, 4)))
for q in p['slopes']:
    c, s = cos(radians(q['deg'])), sin(radians(q['deg'])); h2 = q['wide'] / 2; at = lambda u, v: ((q['lip'] - u) * c - v * s, (q['lip'] - u) * s + v * c); (u0, u1), u2 = q['snow'], q['foot']
    a.fill(*zip(at(u0, -h2), at(u0, h2), at(u1, h2), at(u1, -h2)), fc='#e8902c55', ec='#d9771a', lw=2.4); a.plot(*zip(at(u1, -h2), at(u2, -h2), at(u2, h2), at(u1, h2)), color='#d9771a', lw=1.6, ls=':'); a.annotate('', at(u2 - 3, 0), at(u1 + 3, 0), arrowprops=dict(arrowstyle='-|>', color='#d9771a', lw=4, mutation_scale=26))
for q in p['ropes']: q = np.array(q); a.plot(*q[:, :2].T, 'o-', color=ink, lw=2, ms=6); a.annotate('', q[-1, :2], q[-2, :2], arrowprops=dict(arrowstyle='-|>', color=ink, lw=2, mutation_scale=20))
for q, n, k in zip(p['roads'], p['names'], range(1, 5)):
    q = np.array(q); a.plot(*q[:, :2].T, color='#1f5fa8', lw=3); a.annotate('', q[-1][:2], q[-24][:2], arrowprops=dict(arrowstyle='-|>', color='#1f5fa8', lw=3, mutation_scale=22)); a.plot(*q[0][:2], 'o', color='#1f5fa8', ms=20); a.text(*q[0][:2], str(k), color='white', fontsize=13 * k_, ha='center', va='center', weight='bold')
for _, x, y, *_ in p['loot']: a.plot(x, y, '*', color='#ffd23f', mec=ink, ms=15)
x, y = p['cannon'][:2]; tx, ty = p['catch'][:2]; a.annotate('', (tx, ty), (x, y), arrowprops=dict(arrowstyle='-|>', color='#7a3fa0', lw=2.4, ls='--', connectionstyle='arc3,rad=.12', mutation_scale=22))
for x, y, t in [(-222, 170, 'Blue run'), (218, 170, 'Red run'), (-196, -188, 'Black run'), (212, -182, 'The run nobody\nhas named'), (0, -24, 'Tank'), (178, 24, 'Hotel Igloo'), (-92, -40, 'Rink'), (154, 228, 'Ski jump'), (-60, 280, 'Snowman'), (-186, -36, 'Snow cannon'), (232, -116, 'You land here'), (-118, 232, 'Chairlift'), (26, -244, 'Chairlift'), (178, 268, 'Out to\nthe race'), (-306, 74, 'In from\nthe race'), (-154, 206, 'Moguls'), (44, -190, 'Moguls')]: say(x, y, t)
say(104, 158, 'Ski jump\nslope', '#a9550c', 11); say(-190, 58, 'West\nslope', '#a9550c', 11); say(0, 180, 'North\nslope', '#a9550c', 11); say(202, 58, 'East\nslope', '#a9550c', 11); say(80, -172, 'South-east\nslope', '#a9550c', 11); say(-52, -172, 'South-west\nslope', '#a9550c', 11); say(-126, -98, 'The way of the head', '#a02a70', 11)
x, y = -W + 12, -T + 12
for m, c, t, d in (('o', '#1f5fa8', 'Entrance and road', 84), ('s', '#e8902c', 'Snow that slides', 78), ('*', '#ffd23f', 'Loot', 32), ('s', '#8fc7c4', 'Tower squares that can merge', 122), ('s', '#d9dad8', 'Single tower square', 90), ('o', '#e8b27c', 'Jump, from every side', 0)): a.plot(x, y, m, color=c, mec=ink, ms=13); say(x + 8, y, t, s=10.5, ha='left'); x += d + 20
a.plot([W - 114, W - 14], [T - 12] * 2, color=ink, lw=4); say(W - 64, T - 21, '100 m', s=11)
f.savefig(sys.argv[2], pil_kwargs=dict(quality=86)); print(sys.argv[2])
