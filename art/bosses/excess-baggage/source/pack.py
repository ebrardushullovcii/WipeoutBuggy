"""Packs texture patches by their real outline. Blender's packer leaves half the picture empty with thousands of thin strips.
patches: list of (n, 3, 2) triangle arrays in metres. Returns the scale and, for each patch, (turned, x, y) in 0..1."""
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from scipy import fft
G = 1024


def shape(t, k, turned):
    t = t[..., ::-1] * (1, -1) if turned else t; t = (t - t.reshape(-1, 2).min(0)) * k * G; w, h = np.ceil(t.reshape(-1, 2).max(0)).astype(int) + 3; im = Image.new('L', (int(w), int(h))); d = ImageDraw.Draw(im)
    for q in t + 1: d.polygon([tuple(p) for p in q.tolist()], fill=1, outline=1)
    m = np.array(im, bool); p = np.pad(m, 1); m |= p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]; return m


def attempt(job):
    patches, k = job; full = np.zeros((G, G), np.float32); size = [np.prod(np.ptp(t.reshape(-1, 2), axis=0) * k * G + 3) for t in patches]; out = [None] * len(patches); seen = None; start = {}
    for i in np.argsort(size)[::-1]:
        best = None; big = size[i] > 260
        if big: seen = fft.rfft2(full, workers=1)
        else: total = np.pad(full.cumsum(0, dtype=np.float64).cumsum(1), ((1, 0), (1, 0)))
        for turned in (0, 1):
            m = shape(patches[i], k, turned); h, w = m.shape
            if h >= G or w >= G: continue
            if big: q = np.zeros((G, G), np.float32); q[:h, :w] = m; c = fft.irfft2(seen * np.conj(fft.rfft2(q, workers=1)), (G, G), workers=1)[:G - h, :G - w]; free = c < .5
            else: free = total[h:, w:] - total[:-h, w:] - total[h:, :-w] + total[:-h, :-w] < .5
            row = free.any(1)
            if row.any():
                y = int(row.argmax()); x = int(free[y].argmax()); cost = y + h
                if best is None or cost < best[0]: best = (cost, turned, x, y, m)
        if best is None: return k, None, i
        _, turned, x, y, m = best; full[y:y + m.shape[0], x:x + m.shape[1]] = np.maximum(full[y:y + m.shape[0], x:x + m.shape[1]], m); out[i] = (turned, (x + 1) / G, (y + 1) / G)
    return k, out, float(full.mean())


def pack(patches):
    area = sum(np.abs(np.linalg.det(np.stack([t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]], 1))).sum() / 2 for t in patches); top = area ** -.5; lo, hi, best = .62, .86, None
    with ProcessPoolExecutor(4) as ex:
        for _ in range(2):
            ks = np.linspace(lo, hi, 4 if best is None else 6)[0 if best is None else 1:][:4]
            for k, out, info in ex.map(attempt, [(patches, top * q) for q in ks]):
                print('  scale %.3f' % (k / top), 'fits' if out else 'too big at patch %d' % info, flush=True)
                if out and (best is None or k > best[0]): best = (k, out)
            if best is None: raise RuntimeError('nothing fits')
            lo = best[0] / top; hi = lo + .08
    return best
