"""The two pens that draw every dry strip: soft clay balls, and chunky bolts.

Each frame comes out as four pictures between 0 and 1, the same four as in the wet strips (see ../../strip.hlsl):
  light   0 in the shade, 1 lit
  bright  0 the main colour, 1 the bright colour: the white middle of a bolt, the heart of a flame
  glow    light that is only added and covers nothing
  cover   how much of the background it hides
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

SS = 2                                             # blobs are drawn this much bigger, then shrunk
LIGHT = np.array([-.42, .62, .66], np.float32); LIGHT /= np.linalg.norm(LIGHT)      # from the upper left, like the pictures of the models


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def shrink(a, n):
    h, w = a.shape[0] // n, a.shape[1] // n
    return a[:h * n, :w * n].reshape(h, n, w, n).mean((1, 3))


def noise1(seed, n=8):
    """A smooth random curve that repeats after 1."""
    r = np.random.default_rng(seed); a = r.normal(size=n) / (1 + np.arange(n)); p = r.uniform(0, 2 * np.pi, n)
    s = np.sqrt((a * a).sum() / 2) or 1
    return lambda t: sum(a[k] * np.sin(2 * np.pi * (k + 1) * t + p[k]) for k in range(n)) / s


class Clay:
    """Balls that melt into each other. Places in cell units: x 0 to wide, y 0 (bottom) to high, one unit is `px` pixels."""

    def __init__(self, w, h, px, melt=26.):
        self.w, self.h, self.px, self.melt = w * SS, h * SS, px * SS, melt
        z = lambda: np.zeros((self.h, self.w), np.float32)
        self.sum, self.nx, self.ny, self.nz, self.heat, self.thick, self.edge = z(), z(), z(), z(), z(), z(), z()

    def ball(self, x, y, z, r, heat=0., bite=0., side=-.9):
        """bite: 0 is whole, at 1 nothing is left. It's eaten from `side` (an angle) and leaves a crescent, like smoke in cartoons."""
        if r * self.px < .6 or bite >= 1: return
        cx, cy, R = x * self.px, self.h - y * self.px, r * self.px
        x0, x1, y0, y1 = max(int(cx - R) - 1, 0), min(int(cx + R) + 2, self.w), max(int(cy - R) - 1, 0), min(int(cy + R) + 2, self.h)
        if x0 >= x1 or y0 >= y1: return
        s = np.s_[y0:y1, x0:x1]
        dx = (np.arange(x0, x1, dtype=np.float32) + .5 - cx)[None] / R; dy = (np.arange(y0, y1, dtype=np.float32) + .5 - cy)[:, None] / R
        d2 = dx * dx + dy * dy; up = np.sqrt(np.clip(1 - d2, 0, 1)); inside = d2 < 1
        if bite > 0:
            o = 1.35 - 1.15 * bite; inside &= (dx - o * np.cos(side)) ** 2 + (dy + o * np.sin(side)) ** 2 > (.3 + 1.0 * bite) ** 2
        w = np.where(inside, np.exp(np.clip(self.melt * (z + r * up), -60, 60)), 0).astype(np.float32)
        self.sum[s] += w; self.nx[s] += w * dx; self.ny[s] -= w * dy; self.nz[s] += w * up; self.heat[s] += w * heat
        self.thick[s] += up * r * inside
        self.edge[s] = np.maximum(self.edge[s], np.clip((1 - np.sqrt(d2)) * R / SS, 0, 1) * inside)

    def light(self):
        """(how lit 0..1, how much it looks at us 0..1, heat)"""
        w = np.maximum(self.sum, 1e-20); nx, ny, nz = self.nx / w, self.ny / w, self.nz / w
        n = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
        return np.clip((nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) / n * .5 + .5, 0, 1), nz / n, self.heat / w


def bend(points, seed, amount, n):
    """Breaks a line into n crooked pieces. The ends stay where they are."""
    r = np.random.default_rng(seed); a, b = np.array(points[0], float), np.array(points[1], float); d = b - a; L = np.hypot(*d); side = np.array([-d[1], d[0]]) / L
    t = np.linspace(0, 1, n + 1); t[1:-1] += r.uniform(-.28, .28, n - 1) / n
    sign = np.where(np.arange(n + 1) % 2 == 0, 1, -1) * (1 if r.random() < .5 else -1)       # zigzag, or it looks like a worm
    off = sign * r.uniform(.45, 1., n + 1) * amount * L; off[0] = off[-1] = 0
    return a + d * t[:, None] + side * off[:, None]


def ribbon(line, width):
    """Both edges of a crooked line with sharp corners. width: one number per point."""
    P = np.asarray(line, float); d = np.diff(P, axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1)
    N = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]); N /= np.hypot(N[:, 0], N[:, 1])[:, None] + 1e-9
    fit = np.concatenate([[1], np.clip((N[1:-1] * n[1:]).sum(1), .5, 1), [1]])
    o = N * (np.asarray(width, float) / 2 / fit)[:, None]
    return P + o, P - o


class Bolts:
    """Lightning: flat, sharp and chunky, with one side in shadow and a white middle."""
    S = 4

    def __init__(self, w, h, px):
        self.w, self.h, self.px = w, h, px; size = (w * self.S, h * self.S)
        self.im = {k: Image.new('L', size, 0) for k in ('body', 'core', 'dark')}; self.pen = {k: ImageDraw.Draw(v) for k, v in self.im.items()}

    def shape(self, name, pts, v=255):
        k = self.px * self.S; self.pen[name].polygon([(float(x) * k, self.h * self.S - float(y) * k) for x, y in pts], fill=v)

    def line(self, line, width, core=.5):
        a, b = ribbon(line, width); m = np.asarray(line, float)
        for i in range(len(m) - 1):          # piece by piece, or crossing edges leave holes
            self.shape('body', [a[i], a[i + 1], b[i + 1], b[i]])
            low = b if (a[i] + a[i + 1])[1] > (b[i] + b[i + 1])[1] else a
            self.shape('dark', [m[i], m[i + 1], low[i + 1], low[i]])
        if core:
            a, b = ribbon(line, np.asarray(width) * core)
            for i in range(len(m) - 1): self.shape('core', [a[i], a[i + 1], b[i + 1], b[i]])

    def done(self, halo=.05, power=.75):
        """halo: how far the glow reaches, in cell units."""
        g = {k: np.asarray(v, np.float32) / 255 for k, v in self.im.items()}; g = {k: shrink(v, self.S) for k, v in g.items()}
        body = g['body']; glow = gaussian_filter(body, halo * self.px * .45) * .8 + gaussian_filter(body, halo * self.px * 1.3) * .9
        full = np.maximum(body, 1e-3)
        return dict(light=1 - .8 * np.clip((g['dark'] - g['core']) / full, 0, 1), bright=np.clip(g['core'] / full, 0, 1), glow=np.clip(glow, 0, 1) * power, cover=body)


def down(**k): return {n: shrink(np.clip(v, 0, 1), SS) for n, v in k.items()}
