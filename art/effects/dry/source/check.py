"""Checks the finished strips: cells empty at the edges, loops without a jump, endings nearly empty.   python check.py"""
import os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); bad = 0
sys.path.insert(0, os.path.join(HERE, '..', '..')); import table
for r in table.rows('dry').values():
    s = np.asarray(Image.open(os.path.join(HERE, '..', 'strips', r['Name'] + '.png'))).astype(np.float32); s = np.maximum(s[..., 3], s[..., 2])        # shape or glow
    cols, rows, n = int(r['Columns']), int(r['Rows']), int(r['FramesPerLook']); h, w = s.shape[0] // rows, s.shape[1] // cols; f = s.reshape(rows, h, cols, w).swapaxes(1, 2).reshape(rows * cols, h, w)
    wrong = [] if cols * rows == n * int(r['Looks']) else ['grid']
    if max(f[:, :2].max(), f[:, -2:].max()) > 0: wrong.append('touches top or bottom')
    if r['Name'] != 'Bolt_Link' and max(f[..., :2].max(), f[..., -2:].max()) > 0: wrong.append('touches a side')
    for k in range(int(r['Looks'])):
        g = f[k * n:k * n + n]; step = [np.abs(g[i] - g[(i + 1) % n]).mean() for i in range(n)]
        if r['Loop'] == 'True' and step[-1] > max(step[:-1]) * 1.05: wrong.append(f'look {k} jumps when it starts again')
        if r['Loop'] == 'False' and g[-1].mean() > .35 * g.mean((1, 2)).max(): wrong.append(f'look {k} ends too full')
    print(f"{r['Name']:13} {'; '.join(wrong) or 'ok'}"); bad += len(wrong)
sys.exit(bad > 0)
