"""Writes the seamless noise texture the painted materials share. Usage: blender -b -P make_noise.py -- <out.png>"""
import bpy, sys
import numpy as np

out, N, CELLS = sys.argv[-1], 1024, 8
rng = np.random.default_rng(5)


def perlin(cells):
    a = rng.uniform(0, 2 * np.pi, (cells, cells)); gx, gy = np.cos(a), np.sin(a)
    t = (np.arange(N) + .5) / N * cells; i = t.astype(int); f = t - i
    X, Y = np.meshgrid(f, f); IX, IY = np.meshgrid(i, i)
    d = lambda ox, oy: gx[(IY + oy) % cells, (IX + ox) % cells] * (X - ox) + gy[(IY + oy) % cells, (IX + ox) % cells] * (Y - oy)
    u, v = X ** 3 * (X * (X * 6 - 15) + 10), Y ** 3 * (Y * (Y * 6 - 15) + 10)
    return (d(0, 0) * (1 - u) + d(1, 0) * u) * (1 - v) + (d(0, 1) * (1 - u) + d(1, 1) * u) * v


# Same recipe as the Blender materials: about three octaves with 0.68 falloff.
h = sum(perlin(CELLS * 2 ** o) * .68 ** o for o in range(4))
h = .5 + h / h.std() * .115
dy, dx = (np.roll(h, -1, 0) - np.roll(h, 1, 0)), (np.roll(h, -1, 1) - np.roll(h, 1, 1))
px = np.ones((N, N, 4), np.float32)
px[..., 0], px[..., 1], px[..., 2] = h, .5 + dx * 6, .5 + dy * 6
img = bpy.data.images.new('noise', N, N); img.colorspace_settings.name = 'Non-Color'
img.pixels.foreach_set(np.clip(px, 0, 1).ravel()); img.filepath_raw = out; img.file_format = 'PNG'; img.save()
