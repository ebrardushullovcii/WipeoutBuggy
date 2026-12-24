"""Everything solid in the ski valley, as plain points and faces. No Blender needed, so the test car drives on exactly the same shapes.

  python source/shapes.py      writes work/collision.npz for the checks

Slopes, igloos, kickers and the ski jump aren't here. They're part of the ground, so nothing about them can catch a car."""
import json
from math import *
from pathlib import Path
import numpy as np
LIGHT, MID, DARK, JUMP, SNOW = 'd9dad8', 'a3a6a8', '6b7076', 'e8b27c', 'f0f2f3'      # plain grays. Whatever throws you up gets a warm edge


class Shape:
    """Faces with their own points, so every face keeps one flat colour. Front faces point out."""
    def __init__(s): s.v = []; s.f = []; s.c = []

    def face(s, pts, col): k = len(s.v); s.v += [tuple(map(float, p)) for p in pts]; s.f.append(tuple(range(k, k + len(pts)))); s.c.append(col); return s

    def box(s, x0, x1, y0, y1, z0, z1, col):
        p = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k])
        for q in ([(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)], [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)], [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]): s.face([p(*k) for k in q], col)
        return s

    def prism(s, outline, z0, z1, col, lean=0.):
        """Upright walls round an outline, counter-clockwise from above. lean pushes the top out."""
        n = len(outline); up = [(x * (1 + lean), y * (1 + lean)) for x, y in outline]
        for i in range(n): a, b, c, d = outline[i], outline[(i + 1) % n], up[(i + 1) % n], up[i]; s.face([(*a, z0), (*b, z0), (*c, z1), (*d, z1)], col)
        s.face([(*q, z1) for q in up], col); s.face([(*q, z0) for q in outline[::-1]], col); return s

    def ball(s, z, r, col, n=16, m=8):
        p = lambda i, j: (r * sin(pi * j / m) * cos(tau * i / n), r * sin(pi * j / m) * sin(tau * i / n), z - r * cos(pi * j / m))
        for j in range(m):
            for i in range(n): s.face([p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)][(j == 0):4 - (j == m - 1)] if j else [p(i, 0), p(i + 1, 1), p(i, 1)], col)
        return s


def ring(r, n=12): return [(r * cos(tau * i / n), r * sin(tau * i / n)) for i in range(n)]


def matrix(t):
    c, s = cos(t), sin(t); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def lay(plan):
    """Shapes by name, and where they stand: (name, x, y, z, turn, solid or only to look at)."""
    S = {}; put = []; T = plan['tank']
    # Four gondola stations: two round posts far apart and a roof high up, so surfers and cars go through underneath
    S['Station post'] = Shape().prism(ring(1.3), -4, 9, MID); S['Station roof'] = Shape().box(-7, 7, -13.5, 13.5, 8.6, 13.5, LIGHT).box(-8, 8, -14.5, 14.5, 13.5, 14.5, SNOW); S['Cabin float'] = Shape().box(-2, 2, -1.6, 1.6, -1.7, 1.7, JUMP).box(-.15, .15, -.15, .15, 1.7, 4, DARK)
    for x, y, t, z in plan['stations']:
        a = radians(t); put.append(('Station roof', x, y, z, a, False))
        for v in (-11, 11): put.append(('Station post', x - v * sin(a), y + v * cos(a), z, a, True))
        for k in range(3): u = -14 - 16 * k; put.append(('Cabin float', x + u * cos(a) + 5 * sin(a), y + u * sin(a) - 5 * cos(a), z + 9 + 3 * k, a, False))
    # Two chairlifts: only the masts are solid. A chair every 15 m
    S['Lift mast'] = Shape().prism(ring(1.), -4, 12.5, DARK); S['Lift stake'] = Shape().box(-.5, .5, -3.4, 3.4, 11.8, 12.9, DARK); S['Chair float'] = Shape().box(-.9, .9, -1.7, 1.7, -.2, .2, JUMP).box(-1., -.7, -1.7, 1.7, .2, 1.6, JUMP).box(-.1, .1, -.1, .1, .2, 4.6, DARK)
    for rope in plan['ropes']:
        a = atan2(rope[-1][1] - rope[0][1], rope[-1][0] - rope[0][0])
        for x, y, z in rope: put += [('Lift mast', x, y, z - 12.5, a, True), ('Lift stake', x, y, z - 12.5, a, False)]
        for side in (-3, 3): put += [('Chair float', x, y, z, a + (pi if side > 0 else 0), False) for x, y, z in chairs(rope, side)]
    x, y, t, z = plan['race_out']; a = radians(t); S['Race post'] = Shape().prism(ring(1.5), -4, 15, DARK); S['Arch • gate'] = Shape().box(-1.5, 1.5, -13.5, 13.5, 15, 16.4, DARK); S['LOCK • rising barrier'] = Shape().box(-.5, .5, -10.5, 10.5, 0, 4.5, JUMP)
    for k in (-12, 12): put.append(('Race post', x - k * sin(a), y + k * cos(a), z, a, True))
    put += [('Arch • gate', x, y, z, a, True), ('LOCK • rising barrier', x, y, z, a, True)]
    x, y, r, h, z = plan['snowman']; S['Snowman body'] = Shape().prism(ring(r, 20), -8, 12, LIGHT).prism(ring(r * .8, 20), 12, 22, SNOW).prism(ring(r * .55, 20), 22, h - 11, LIGHT); S['Snowman head float'] = Shape().ball(h - 6, 6, SNOW).box(-.6, .6, -8, -5.4, h - 6.6, h - 5.4, JUMP)
    put += [('Snowman body', x, y, z, 0., True), ('Snowman head float', x, y, z, radians(25), False)]
    # The launcher: a tube on three legs, you drive in underneath
    x, y, z = plan['cannon']; way = atan2(plan['catch'][1] - y, plan['catch'][0] - x); S['Cannon leg'] = Shape().prism(ring(.7, 8), -3, 10, DARK); S['Cannon float'] = Shape().prism(ring(9.5, 20), 9.5, 12, DARK).prism(ring(7, 20), 12, 22, LIGHT, .15); put.append(('Cannon float', x, y, z, 0., False))
    for k in range(3): a = way + pi / 3 + k * tau / 3; put.append(('Cannon leg', x + 9 * cos(a), y + 9 * sin(a), z, a, True))
    S['Garage wall'] = Shape().box(-2.5, 2.5, -14, 14, -2, 11, MID); S['Garage frame'] = Shape().box(-10.5, 10.5, -14, 14, 9, 11, MID); S['Tank base'] = Shape().prism(ring(11.8, 20), 11, 29, LIGHT).prism(ring(12, 20), 29, 32, DARK)
    for k in (-8, 8): put.append(('Garage wall', k, 0, T, 0., True))
    put += [('Garage frame', 0, 0, T, 0., True), ('Tank base', 0, 0, T, 0., True)]
    return S, put


def chairs(rope, side=0., gap=15.):
    """Where the seats hang, side metres beside the middle of the lift. A seat hangs 4.6 m under the rope."""
    q = np.array(rope); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; d = (q[-1, :2] - q[0, :2]) / s[-1]; at = np.arange(gap / 2 + (gap / 2 if side > 0 else 0), s[-1], gap)
    return [(float(np.interp(k, s, q[:, 0]) - side * d[1]), float(np.interp(k, s, q[:, 1]) + side * d[0]), float(np.interp(k, s, q[:, 2])) - 4.6) for k in at]


def triangles(shape): return np.array([(q[0], q[i], q[i + 1]) for q in shape.f for i in range(1, len(q) - 1)])


def collision(plan, Z, path):
    S, put = lay(plan); T = []; I = []; N = []
    for n, x, y, z, t, solid in put:
        if not solid: continue
        v = np.array(S[n].v) @ matrix(t).T + [x, y, z]; q = v[triangles(S[n])]; T.append(q.astype('f4')); I.append(np.full(len(q), len(N), 'i4')); N.append(n)
    X0, X1, Y0, Y1 = plan['extent']; np.savez(path, tri=np.vstack(T), id=np.concatenate(I), names=np.array(N), gx=np.arange(X0, X1 + 1.), gy=np.arange(Y0, Y1 + 1.), H=Z, water=-50.); return N


if __name__ == '__main__':
    plan = json.loads(Path('work/map.json').read_text()); Z = np.load('work/map.npz')['z']; N = collision(plan, Z, 'work/collision.npz'); print('solid things:', {n: N.count(n) for n in dict.fromkeys(N)})
    for i, rope in enumerate(plan['ropes'], 1): h = [z - .2 - Z[round(y) - plan['extent'][2], round(x) - plan['extent'][0]] for k in (-3, 3) for x, y, z in chairs(rope, k)]; print('lift %d: %d chairs, their seats %.1f to %.1f m over the snow, middle %.1f' % (i, len(h), min(h), max(h), np.median(h)))
