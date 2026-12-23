"""Writes the names over the picture from above.   python source/atlas.py work/photo/plan.jpg renders/plan.jpg"""
import json, sys
from math import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patheffects as fx, numpy as np
p = json.load(open('work/map.json')); im = plt.imread(sys.argv[1]); h, w = im.shape[:2]; W = 340.; T = W * h / w; ink = '#2b2f36'; halo = [fx.withStroke(linewidth=3.2, foreground='white')]
f = plt.figure(figsize=(w / 100, h / 100), dpi=100); a = f.add_axes([0, 0, 1, 1]); a.imshow(im, extent=(-W, W, -T, T)); a.set_xlim(-W, W); a.set_ylim(-T, T); a.axis('off')
say = lambda x, y, t, c=ink, s=13, **k: a.text(x, y, t, color=c, fontsize=s * w / 1360, ha=k.pop('ha', 'center'), va='center', weight='bold', path_effects=halo, **k)
for q in p['harvest']: q = np.array(q); a.plot(*q[:, :2].T, color='#c23b4a', lw=2.4, ls=(0, (6, 4)))
for q, n, k in zip(p['roads'], p['names'], range(1, 5)):
    q = np.array(q); a.plot(*q[:, :2].T, color='#1f5fa8', lw=3); a.annotate('', q[-1][:2], q[-24][:2], arrowprops=dict(arrowstyle='-|>', color='#1f5fa8', lw=3, mutation_scale=22)); a.plot(*q[0][:2], 'o', color='#1f5fa8', ms=20); a.text(*q[0][:2], str(k), color='white', fontsize=13 * w / 1360, ha='center', va='center', weight='bold')
for _, x, y, *_ in p['loot']: a.plot(x, y, '*', color='#ffd23f', mec=ink, ms=15)
x, y = p['silo'][:2]; tx, ty = p['catch'][:2]; a.annotate('', (tx, ty), (x, y), arrowprops=dict(arrowstyle='-|>', color='#7a3fa0', lw=2.4, ls='--', connectionstyle='arc3,rad=-.22', mutation_scale=22))
B = p['barns']; g = p['greenhouses']
for x, y, t in [(-262, 24, 'Stranded Bow'), (214, -168, 'Bus Stop'), (-100, 252, 'County Fair'), (238, 184, 'Barn Dance'), (0, -26, 'Tank'), *[(b[0], b[1] - 19, 'Sunken barn') for b in B], (g['x'], g['y'] + 27, 'Four greenhouses'), (0, 238, 'Big ramp'), (-60, -98, 'Dry ditch'), (112, -184, 'Scarecrow'), (-196, -116, 'Popcorn silo'), (166, 44, 'You land here'), (300, -14, 'Out to\nthe race'), (-300, -18, 'In from\nthe race'), (-134, 226, 'Crop circle'), (-206, -204, 'Crop circle')]: say(x, y, t)
say(-196, 116, 'The Harvest, there', '#c23b4a', 12); say(20, -224, 'The Harvest, back', '#c23b4a', 12)
x, y = -W + 14, -T + 13
for m, c, t, d in (('o', '#1f5fa8', 'Entrance and road', 92), ('*', '#ffd23f', 'Loot', 42), ('s', '#8fc7c4', 'Tower squares that can merge', 130), ('s', '#d9dad8', 'Single tower square', 96), ('o', '#e8b27c', 'Kicker, a ramp from every side', 0)): a.plot(x, y, m, color=c, mec=ink, ms=13); say(x + 8, y, t, s=10.5, ha='left'); x += d + 22
a.plot([W - 114, W - 14], [T - 12] * 2, color=ink, lw=4); say(W - 64, T - 21, '100 m', s=11)
f.savefig(sys.argv[2], pil_kwargs=dict(quality=88)); print(sys.argv[2])
