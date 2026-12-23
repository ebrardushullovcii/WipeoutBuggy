"""Shared set-up for King Kelvin. Sculpting, paint and baking come from the other bosses (../../source/kit.py), clips and export from ../../../more-enemies/source/kit.py."""
import sys, os, time, random, math, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); BOSS = os.path.join(os.path.dirname(ROOT), 'source'); ART = os.path.dirname(os.path.dirname(ROOT)); WORK = os.path.join(ROOT, 'work'); os.makedirs(WORK, exist_ok=True)
def module(name, path):
    q = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(q); sys.modules[name] = m; q.loader.exec_module(m); return m
sys.path.insert(0, BOSS)
import kit
from kit import *
import giant as TINY
from giant import put, coords, soft, tint, st
import time, random, math
kit.MAPS = os.path.join(HERE, 'maps'); ROOT = os.path.dirname(HERE)      # the kit has a ROOT of its own
my = module('mykit', os.path.join(ART, 'more-enemies', 'source', 'kit.py'))
kit.gpu = lambda s, n: device(s, n)
FINE = float(os.getenv('FINE', '1'))      # below 1 is a quick, coarse build


def device(s, samples):
    """Graphics card if it is allowed (DEV=GPU), otherwise the processor."""
    if os.getenv('DEV', 'CPU') == 'GPU': my.gpu(s, samples)
    else: s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples
    s.cycles.use_denoising = False


def solid_(name, prims, tris, mat, h=.06, pad=.15, **k): return solid(name, prims, int(tris * (1 if FINE >= 1 else .5)), mat, h / FINE, pad, **k)
def cr(pts, n=4): return curve(pts, n)


def sheet(m, fn, nu, nv, outer, inner, thick, wrap=False, hole=None):
    """Cloth: fn(u, v) gives points, both sides are closed by a rim. Returns the rim points of the lower edge."""
    P = [[V(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    def nor(j, i):
        a = P[j][min(i + 1, nu)] - P[j][max(i - 1, 0)]; b = P[min(j + 1, nv)][i] - P[max(j - 1, 0)][i]; return a.cross(b).normalized()
    N = [[nor(j, i) for i in range(nu + 1)] for j in range(nv + 1)]; ids = []
    for s in (1, -1):
        base = len(m.v); ids.append(base)
        for j in range(nv + 1):
            for i in range(nu + 1): m.v.append(P[j][i] + N[j][i] * thick * s * .5)
    at = lambda k, j, i: ids[k] + j * (nu + 1) + i; dead = set()
    for j in range(nv):
        for i in range(nu):
            if hole and hole((i + .5) / nu, (j + .5) / nv): dead.add((j, i)); continue
            m.face((at(0, j, i), at(0, j, i + 1), at(0, j + 1, i + 1), at(0, j + 1, i)), outer); m.face((at(1, j, i), at(1, j + 1, i), at(1, j + 1, i + 1), at(1, j, i + 1)), inner)
    live = lambda j, i: 0 <= j < nv and 0 <= i < nu and (j, i) not in dead
    for j in range(nv):
        for i in range(nu):
            if not live(j, i): continue
            for dj, di, a, b in ((-1, 0, (j, i + 1), (j, i)), (1, 0, (j + 1, i), (j + 1, i + 1)), (0, -1, (j, i), (j + 1, i)), (0, 1, (j + 1, i + 1), (j, i + 1))):
                if not live(j + dj, i + di): m.face((at(0, *a), at(0, *b), at(1, *b), at(1, *a)), inner)
    return P


def scroll(m, c, r, turns, half, mat, u=X, v=Z, w=Y, thick=.3, n=10, taper=.55, start=0., k=.7, steps=11, tail=None):
    """A rolled-up strip, like a snail seen from w. c centre, r outer radius, half its half width along w. tail: points the outer end grows out of."""
    c, u, v, w = V(c), V(u), V(v), V(w); q = []; N = max(6, int(turns * steps))
    for i in range(N + 1):
        t = i / N; a = start + tau * turns * t; rr = r * (1 - .86 * t ** .9); q.append((c + u * cos(a) * rr + v * sin(a) * rr, half * (1 - (1 - taper) * t), r * thick * (1 - .55 * t)))
    if tail: q = [(V(p), half * s, r * thick * s) for p, s in tail] + q
    rows = []
    for i, (p, h, th) in enumerate(q):
        d = (q[min(i + 1, len(q) - 1)][0] - q[max(i - 1, 0)][0]).normalized(); s = d.cross(w).normalized(); rows.append((p, w * h, s * th))
    m.loft(rows, mat, n, k=k); return q
