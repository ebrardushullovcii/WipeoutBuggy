"""Paints maps/burst-flow.png, the picture that runs over all the water: python flow.py
Three patterns, one per channel. V runs with the water, and it repeats both ways. Every channel is spread evenly from 0 to 1, so 'brighter than 0.7' always covers 30% of the picture.
Red: broad bands, for the blues and greens. Green: long flakes and lace, for the foam. Blue: lumps, for the holes where a jet tears."""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); N = 1024; rng = np.random.default_rng(1974)
fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.rfftfreq(N) * N, indexing='ij')


def noise(across, along):
    """Smooth random hills that repeat. across, along: how many fit into the picture."""
    f = np.fft.rfft2(rng.standard_normal((N, N))) * np.exp(-(fx / across) ** 2 - (fy / along) ** 2); f[0, 0] = 0; n = np.fft.irfft2(f, (N, N)); return n / n.std()


def even(a): r = np.empty(N * N); r[np.argsort(a, None)] = np.linspace(0, 1, N * N); return r.reshape(N, N)


def lace(count, long_, bend):
    """Walls between stretched cells: 1 on a wall, 0 in the middle of a cell."""
    p = rng.random((count, 2)); y, x = np.mgrid[0:N, 0:N] / N; x = x + bend * noise(5, 3); y = y + bend * noise(5, 3); near = np.full((N, N), 9.); next_ = near.copy()
    for a, b in p:
        dx = (x - a + .5) % 1 - .5; dy = ((y - b + .5) % 1 - .5) / long_; d = np.sqrt(dx * dx + dy * dy); next_ = np.minimum(next_, np.maximum(near, d)); near = np.minimum(near, d)
    return np.exp(-((next_ - near) * count ** .5 * long_ ** .5 / .22) ** 2)


bands = even(noise(5, 1.3) + .25 * noise(14, 3))
foam = even(1.1 * lace(46, 3.2, .012) + .75 * noise(9, 2.6) + .35 * noise(26, 7))
holes = even(noise(9, 3.2) + .5 * noise(20, 7))
os.makedirs(HERE + '/maps', exist_ok=True); Image.fromarray((np.stack([bands, foam, holes], -1) * 255).round().astype('uint8')).save(HERE + '/maps/burst-flow.png', optimize=True)
