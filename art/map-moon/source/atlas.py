"""Writes the names over the picture from above.   python source/atlas.py work/photo/plan.jpg renders/plan.jpg"""
import json, sys
from math import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patheffects as fx, numpy as np
p = json.load(open('work/map.json')); im = plt.imread(sys.argv[1]); h, w = im.shape[:2]; W = 340.; T = W * h / w; ink = '#2b2f36'; halo = [fx.withStroke(linewidth=3.2, foreground='white')]
f = plt.figure(figsize=(w / 100, h / 100), dpi=100); a = f.add_axes([0, 0, 1, 1]); a.imshow(im, extent=(-W, W, -T, T)); a.set_xlim(-W, W); a.set_ylim(-T, T); a.axis('off')
say = lambda x, y, t, c=ink, s=13, **k: a.text(x, y, t, color=c, fontsize=s * w / 1360, ha=k.pop('ha', 'center'), va='center', weight='bold', path_effects=halo, **k)
q = np.array(p['grin']); t = np.linspace(0, 2 * pi, 300); a.plot(294 * np.cos(t), 249 * np.sin(t), color='#7a3fa0', lw=2, ls=(0, (5, 4)))
for q, n, k in zip(p['roads'], p['names'], range(1, 5)):
    q = np.array(q); a.plot(*q[:, :2].T, color='#1f5fa8', lw=3); a.annotate('', q[-1][:2], q[-24][:2], arrowprops=dict(arrowstyle='-|>', color='#1f5fa8', lw=3, mutation_scale=22)); a.plot(*q[0][:2], 'o', color='#1f5fa8', ms=20); a.text(*q[0][:2], str(k), color='white', fontsize=13 * w / 1360, ha='center', va='center', weight='bold')
for _, x, y, *_ in p['loot']: a.plot(x, y, '*', color='#ffd23f', mec=ink, ms=15)
x, y = p['burp'][:2]; tx, ty = p['catch'][:2]; a.annotate('', (tx, ty), (x, y), arrowprops=dict(arrowstyle='-|>', color='#7a3fa0', lw=2.4, ls='--', connectionstyle='arc3,rad=-.22', mutation_scale=22))
for n, x, y in p['chests']: a.plot(x, y, 'P', color='#ff8f3f', mec=ink, ms=13)
for x, y, t in [(0, -30, 'Tank'), (-108, 74, 'Left eye'), (108, 74, 'Right eye'), (-112, 203, 'Eyebrow'), (112, 203, 'Eyebrow'), (-104, -152, 'The grin'), (17, -181, 'Three teeth'), (142, -186, 'Ski jump'), (190, -46, 'Lever'), (-196, -112, 'Burp hole'), (92, 122, 'You land here'), (-20, -247, 'Ski jumper'), (-192, 196, 'In from\nthe race'),
                *[(x + dx, y + dy, n) for (x, y, *_), n, dx, dy in zip(p['roads'][0][:1] + p['roads'][1][:1] + p['roads'][2][:1] + p['roads'][3][:1], p['names'], (6, -10, -34, 48), (24, 26, -14, 10))]]: say(x, y, t)
x, y = -W + 14, -T + 13
for m, c, t, d in (('o', '#1f5fa8', 'Entrance and road', 86), ('*', '#ffd23f', 'Loot', 34), ('P', '#ff8f3f', 'Loose chest after WHY', 104), ('s', '#8fc7c4', 'Merging tower squares', 104), ('s', '#d9dad8', 'Single square', 66), ('o', '#e8b27c', 'Kicker', 0)): a.plot(x, y, m, color=c, mec=ink, ms=13); say(x + 8, y, t, s=10.5, ha='left'); x += d + 22
a.plot([W - 114, W - 14], [T - 12] * 2, color=ink, lw=4); say(W - 64, T - 21, '100 m', s=11)
f.savefig(sys.argv[2], pil_kwargs=dict(quality=88)); print(sys.argv[2])
