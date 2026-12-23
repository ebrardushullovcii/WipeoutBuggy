"""Draws soft, melted-together 3D shapes on a transparent cell. Everything wet in this folder is made of them.

A shape is a row of 12 numbers: x0 y0 z0 r0  x1 y1 z1 r1  soft white rough kind
  from point 0 with radius r0 to point 1 with radius r1 (a drop, a finger, a sheet of fingers), in meters, Z up, camera at -Y
  soft   how far it melts into its neighbors
  white  how much foam it carries, 0 to 1
  rough  0 smooth like water, 1 matte like foam (no small highlight)
  kind   0 round, 1 a cube of ice (point 1 then holds three angles, r1 is not used)
"""
import numpy as np
from numba import njit, prange

FAST = {'reassoc', 'contract', 'arcp', 'nsz'}
SS = 3   # each pixel is the average of 3 x 3


@njit(fastmath=FAST, cache=True)
def _dist(s, px, py, pz):
    if s[11] > .5:
        x, y, z = px - s[0], py - s[1], pz - s[2]
        c, n = np.cos(s[4]), np.sin(s[4]); x, y = c * x + n * y, -n * x + c * y
        c, n = np.cos(s[5]), np.sin(s[5]); y, z = c * y + n * z, -n * y + c * z
        c, n = np.cos(s[6]), np.sin(s[6]); x, z = c * x + n * z, -n * x + c * z
        r = s[3]; h = r * .62
        qx, qy, qz = abs(x) - h, abs(y) - h, abs(z) - h
        ox, oy, oz = max(qx, 0.), max(qy, 0.), max(qz, 0.)
        return np.sqrt(ox * ox + oy * oy + oz * oz) + min(max(qx, max(qy, qz)), 0.) - r * .16
    bx, by, bz = s[4] - s[0], s[5] - s[1], s[6] - s[2]
    ax, ay, az = px - s[0], py - s[1], pz - s[2]
    bb = bx * bx + by * by + bz * bz
    t = 0. if bb < 1e-12 else min(1., max(0., (ax * bx + ay * by + az * bz) / bb))
    dx, dy, dz = ax - t * bx, ay - t * by, az - t * bz
    return np.sqrt(dx * dx + dy * dy + dz * dz) - (s[3] + t * (s[7] - s[3]))


@njit(fastmath=FAST, cache=True)
def _field(S, near, n, px, py, pz):
    """Distance to all shapes melted together, and how white and rough it is there."""
    lo = 1e9
    for i in range(n):
        d = _dist(S[near[i]], px, py, pz)
        if d < lo: lo = d
    total = 0.; k = 0.; white = 0.; rough = 0.
    for i in range(n):
        s = S[near[i]]
        w = np.exp(-(_dist(s, px, py, pz) - lo) / s[8])
        total += w; k += w * s[8]; white += w * s[9]; rough += w * s[10]
    return lo - k / total * np.log(total), white / total, rough / total


@njit(fastmath=FAST, cache=True)
def _ray(S, near, n, u, v, cp, sp, m, back, end):
    """How far the ray (0, cp, -sp) gets before it touches something, or 1e9."""
    t = -back
    for _ in range(120):
        d = _field(S, near, n, u, v * sp + t * cp, v * cp - t * sp)[0]
        if d < m * .3: return t
        t += max(d * .9, m * .3)
        if t > end: break
    return 1e9


@njit(parallel=True, fastmath=FAST, cache=True)
def _march(S, W, H, x0, zt, m, pitch, back, floor):
    """One look per sub-pixel: normal (3), white, rough, thickness, height, how open, hit.

    Nothing below `floor` is drawn, so a splash stands on the ground with a clean edge."""
    out = np.zeros((H, W, 9), np.float32)
    cp, sp = np.cos(pitch), np.sin(pitch)
    N = S.shape[0]
    # Every shape's place on the picture, to skip the ones that are far from a pixel.
    U = np.zeros((N, 5))
    for i in range(N):
        s = S[i]
        U[i, 0] = s[0]; U[i, 1] = s[2] * cp + s[1] * sp
        if s[11] > .5: U[i, 2] = U[i, 0]; U[i, 3] = U[i, 1]; U[i, 4] = s[3] * 1.3
        else: U[i, 2] = s[4]; U[i, 3] = s[6] * cp + s[5] * sp; U[i, 4] = max(s[3], s[7])
        U[i, 4] += s[8] * 5
    for j in prange(H):
        near = np.zeros(N, np.int64)
        v = zt - (j + .5) * m
        for i in range(W):
            u = x0 + (i + .5) * m; n = 0; thick = 0.
            for q in range(N):
                bx, by = U[q, 2] - U[q, 0], U[q, 3] - U[q, 1]; ax, ay = u - U[q, 0], v - U[q, 1]
                bb = bx * bx + by * by
                t = 0. if bb < 1e-12 else min(1., max(0., (ax * bx + ay * by) / bb))
                d2 = (ax - t * bx) ** 2 + (ay - t * by) ** 2
                if d2 < U[q, 4] ** 2:
                    near[n] = q; n += 1
                    r = U[q, 4] - S[q, 8] * 5
                    if d2 < r * r: thick += 2 * np.sqrt(r * r - d2)
            if n == 0: continue
            end = min(back, (v * cp - floor) / sp) if sp > .01 else back
            t = _ray(S, near, n, u, v, cp, sp, m, back, end)
            if t > end: continue
            px, py, pz = u, v * sp + t * cp, v * cp - t * sp
            _, w, ro = _field(S, near, n, px, py, pz)
            e = m * 1.2
            nx = _field(S, near, n, px + e, py, pz)[0] - _field(S, near, n, px - e, py, pz)[0]
            ny = _field(S, near, n, px, py + e, pz)[0] - _field(S, near, n, px, py - e, pz)[0]
            nz = _field(S, near, n, px, py, pz + e)[0] - _field(S, near, n, px, py, pz - e)[0]
            l = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12
            o = out[j, i]
            o[0], o[1], o[2] = nx / l, ny / l, nz / l
            # Creases are darker: how much room is there a little way out?
            g = m * 14
            room = _field(S, near, n, px + o[0] * g, py + o[1] * g, pz + o[2] * g)[0] / g
            o[3], o[4], o[5], o[6], o[7], o[8] = w, ro, thick, pz, min(max(room, 0.), 1.), 1.
    return out


def _smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


SUN = np.array([-.42, -.55, .72]); SUN = SUN / np.linalg.norm(SUN)


def draw(shapes, w, h, meters, foot=.08, pitch=14., middle=0., tall=1., see=0., thin=.22, floor=0., flat=1.):
    """One cell of w x h pixels. `meters` is how wide it is, `foot` how far up in the cell the ground (0, 0, 0) lies.

    floor: no drawing below this height. flat: above 1, the top of a shape is lit more evenly.
    Returns light, white, thickness and opacity, 0 to 1."""
    m = meters / w / SS; W, H = w * SS, h * SS
    S = np.asarray(shapes, np.float64).reshape(-1, 12)
    S = S[(S[:, 3] > m * .5) | (S[:, 7] > m * .5)] if len(S) else S
    if not len(S): return np.zeros((h, w, 4), np.float32)
    p = np.radians(pitch); high = meters * h / w
    o = _march(S, W, H, middle - meters / 2, high * (1 - foot), m, p, meters * 1.5 + 2, floor)
    n, white, rough, thick, up, room, hit = o[..., :3].copy(), o[..., 3], o[..., 4], o[..., 5], o[..., 6], o[..., 7], o[..., 8]
    eye = np.array([0, -np.cos(p), np.sin(p)]); half = SUN + eye; shiny = n @ (half / np.linalg.norm(half))
    if flat != 1: n[..., 2] *= flat; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    facing = np.clip(n @ eye, 0, 1)
    # Soft steps, like the painted models: a dark side, a main tone, a lit top.
    k = .5 + .5 * (n @ SUN)
    light = .06 + .50 * _smooth(.25, .68, k) + .34 * _smooth(.70, .96, k)
    light = light * (.45 + .55 * _smooth(.1, .85, room)) + .10 * np.clip(up / tall, 0, 1)
    shine = _smooth(.955, .985, np.clip(shiny, 0, 1)) * (1 - rough)
    rim = (1 - _smooth(.18, .52, facing)) * _smooth(-.25, .35, n[..., 2])
    foam = np.clip(_smooth(.38, .66, white) + shine + .55 * rim * (1 - rough), 0, 1)
    body = 1 - np.exp(-thick / thin / meters * 3)
    a = hit * (1 - see * (1 - body) * (1 - foam))
    px = np.stack([light * hit, foam * hit, body * hit, a], -1)
    px = px.reshape(h, SS, w, SS, 4).mean((1, 3)); cover = hit.reshape(h, SS, w, SS).mean((1, 3))
    px[..., :3] /= np.maximum(cover, 1e-4)[..., None]
    px[..., :3][cover < 1e-3] = 0
    return px.astype(np.float32)


def ball(p, r, soft=.05, white=0., rough=0.): return [*p, r, *p, r, soft, white, rough, 0]


def rod(a, ra, b, rb, soft=.05, white=0., rough=0.): return [*a, ra, *b, rb, soft, white, rough, 0]


def cube(p, r, turn, soft=.01, white=0., rough=0.): return [*p, r, *turn, 0, soft, white, rough, 1]
