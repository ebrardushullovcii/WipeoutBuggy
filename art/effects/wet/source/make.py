"""Draws the strips. Needs NumPy, SciPy, Numba and Pillow, no Blender.

  python make.py                 all of them, about 5 minutes on 4 cores
  python make.py Water_Splash    only these
  python make.py --table         only strips.csv
"""
import csv, os, sys, time
import numpy as np
from PIL import Image
from scipy import ndimage
import strips as X

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'strips')


TILES = 'Water_Jet', 'Foam_Front'   # these meet themselves at the edges


def clean(a):
    """Nothing may touch the edge, or it shows in the neighbor frame: drops that fly out are left away."""
    b = 6 if a.shape[1] > 200 else 3; edge = np.ones(a.shape[:2], bool); edge[b:-b, b:-b] = False
    part, n = ndimage.label(a[..., 3] > .02, np.ones((3, 3))); out = np.unique(part[edge & (part > 0)])
    for i in out:
        if (part == i).sum() < .01 * part.size: a[part == i] = 0
    a[edge & (part == 0), 3] = 0; return a


def sheet(name):
    s = X.STRIPS[name]; w, h = s['cell']; im = np.zeros((h * s['rows'], w * s['cols'], 4), np.float32)
    for look in range(s['looks']):
        for f in range(s['frames']):
            n = look * s['frames'] + f; y, x = n // s['cols'] * h, n % s['cols'] * w
            im[y:y + h, x:x + w] = X.cell(name, look, f) if name in TILES else clean(X.cell(name, look, f))
    # The color runs on under the transparent part, so smaller mips get no dark edges.
    empty = im[..., 3] < .02
    if empty.any() and not empty.all():
        near = ndimage.distance_transform_edt(empty, return_distances=False, return_indices=True); im[..., :3] = im[..., :3][tuple(near)]
    return Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')


def table():
    with open(os.path.join(OUT, '..', 'strips.csv'), 'w', newline='\n') as f:
        c = csv.writer(f, lineterminator='\n'); c.writerow('Name,Columns,Rows,FramesPerLook,Looks,Fps,Loop,CellWidthM,CellHeightM,PivotU,PivotV,Blend,Facing'.split(','))
        for n, s in X.STRIPS.items():
            w, h = s['cell']; mid = s['middle']; mid = mid if isinstance(mid, tuple) else (mid,) * s['looks']
            face = 'Ground' if s['pitch'] == 90 else 'Along' if n == 'Water_Jet' else 'Upright' if s['foot'] not in (.5, 0.) else 'Camera'
            c.writerow([n, s['cols'], s['rows'], s['frames'], s['looks'], s['fps'], s['loop'], s['meters'], round(s['meters'] * h / w, 3),
                        '|'.join(f'{.5 - m / s["meters"]:.3f}' for m in mid), round(1 - s['foot'], 3), s['blend'], face])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:]; table()
    for n in ([] if '--table' in a else a or X.STRIPS):
        t = time.time(); im = sheet(n); im.save(os.path.join(OUT, n + '.png')); print(n, im.size, f'{time.time() - t:.0f} s', flush=True)
