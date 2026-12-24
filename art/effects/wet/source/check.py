"""Checks the finished strips: nothing cut off at the cell edges, loops that close, tiles that meet, endings that are empty.

  python check.py
Needs NumPy and Pillow."""
import os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); bad = 0
sys.path.insert(0, os.path.join(HERE, '..', '..')); import table


def seen(c): return np.dstack([c[..., :3] * c[..., 3:], c[..., 3:]])   # what a pixel adds, so hidden colors don't count
def far(a, b): return float(np.abs(a - b).mean())


for r in table.rows('wet').values():
    a = np.asarray(Image.open(os.path.join(HERE, '..', 'strips', r['Name'] + '.png')), np.float32) / 255; cols, rows, n, looks = (int(r[k]) for k in ('Columns', 'Rows', 'FramesPerLook', 'Looks'))
    h, w = a.shape[0] // rows, a.shape[1] // cols; say = []; tiles = {'Water_Jet': 'up', 'Foam_Front': 'side'}.get(r['Name'])
    for look in range(looks):
        f = [seen(a[k // cols * h:k // cols * h + h, k % cols * w:k % cols * w + w]) for k in range(look * n, look * n + n)]; step = max(far(p, q) for p, q in zip(f, f[1:]))
        if r['Loop'] == 'True':
            if far(f[-1], f[0]) > 1.3 * step: say.append(f'look {look}: the loop jumps')
        elif f[-1][..., 3].max() > .02 and f[-1][..., 3].mean() > .006: say.append(f"look {look}: {f[-1][..., 3].mean():.3f} left in the last frame")
        for i, c in enumerate(f):
            m = c[..., 3]; edge = max(m[:, 0].max(), m[:, -1].max()) if tiles != 'side' else 0; edge = max(edge, m[0].max(), m[-1].max()) if tiles != 'up' else edge
            if edge > .02: say.append(f'look {look} frame {i}: touches the edge')
            if tiles:
                x = c if tiles == 'up' else c.transpose(1, 0, 2); near = np.abs(x[1:] - x[:-1]).mean((1, 2)).max()
                if np.abs(x[0] - x[-1]).mean() > 1.3 * near: say.append(f'look {look} frame {i}: the ends do not meet')
    bad += len(say); print(r['Name'], 'fine' if not say else '; '.join(say))
sys.exit(bool(bad))
