"""Draws the dry strips and strips.csv. Needs NumPy, SciPy and Pillow, no Blender and no graphics card.

  python make.py                 all of them, a few seconds each
  python make.py Boom Flame      only these
  python make.py --table         only strips.csv
"""
import csv, os, sys, time
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from strips import STRIPS

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'strips'); EMPTY = 4        # pixels that stay empty around each cell


def cell(name, look, i):
    s = STRIPS[name]; n = s['grid'][0] * s['grid'][1] // s['looks']; f = s['draw'](i / n, look); a = np.stack([f[k] for k in ('light', 'bright', 'glow', 'cover')], 2)
    h, w = a.shape[:2]; y, x = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None], np.minimum(np.arange(w), np.arange(w)[::-1])[None]; k = np.clip((y - EMPTY + 1.) / 5, 0, 1)
    if not s['open_ends']: k = k * np.clip((x - EMPTY + 1.) / 5, 0, 1)
    a[..., 2:] *= k[..., None]; return np.clip(a, 0, 1)


def sheet(name):
    t = time.time(); s = STRIPS[name]; (w, h), (cols, rows) = s['cell'], s['grid']; n = cols * rows // s['looks']; im = np.zeros((h * rows, w * cols, 4), np.float32)
    for i in range(cols * rows): im[i // cols * h:(i // cols + 1) * h, i % cols * w:(i % cols + 1) * w] = cell(name, i // n, i % n)
    empty = im[..., 3] < .02                        # colour runs on under the see-through part, so small mips get no dark edges
    if empty.any() and not empty.all(): im[..., :2] = im[..., :2][tuple(distance_transform_edt(empty, return_distances=False, return_indices=True))]
    Image.fromarray((im * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, name + '.png')); return f'{name:13} {w * cols} x {h * rows}  {time.time() - t:.0f} s'


def table():
    with open(os.path.join(HERE, '..', 'strips.csv'), 'w', newline='\n') as f:
        c = csv.writer(f, lineterminator='\n'); c.writerow('Name,Columns,Rows,FramesPerLook,Looks,Fps,Loop,CellWidthM,CellHeightM,PivotU,PivotV,Blend,Facing'.split(','))
        for n, s in STRIPS.items():
            (w, h), (cols, rows), (u, v) = s['cell'], s['grid'], s['pivot']; high = h / w * s['metres']
            c.writerow([n, cols, rows, cols * rows // s['looks'], s['looks'], s['fps'], s['loop'], s['metres'], round(high, 3), f'{u:.3f}', round(1 - v / (h / w if h > w else 1), 3), s['blend'], s['facing']])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:]; table()
    if '--table' not in a:
        with Pool() as p:
            for line in p.imap_unordered(sheet, a or list(STRIPS)): print(line, flush=True)
