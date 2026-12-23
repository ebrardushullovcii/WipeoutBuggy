"""Everything solid at the airport, as plain points and faces. No Blender needed, so the test car drives on exactly the same shapes.

  python source/shapes.py      writes work/collision.npz for the checks, and collision-9.npz with Flight 9 on the ground

The terminal, suitcases, parked planes and boarding stairs aren't here. They're part of the ground, so nothing about them can catch a car."""
import json, sys
from math import *
from pathlib import Path
import numpy as np
import design
LIGHT, MID, DARK, JUMP, RED = 'd9dad8', 'a3a6a8', '6b7076', 'e8b27c', 'd2453f'          # plain grays. Whatever throws you up gets a warm edge, and buttons are red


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


def ring(r, n=12): return [(r * cos(tau * i / n), r * sin(tau * i / n)) for i in range(n)]


def kicker():
    """24 m across and 2.3 m high. Throws you up whichever way you come. The profile of Redwater's cones."""
    s = Shape(); prof = [(13.5, -.75), (12, -.02), (10.9, .2), (9.8, .5), (8.7, .88), (7.6, 1.33), (6.5, 1.84), (5.6, 2.28), (4.2, 2.28)]; n = 36; p = lambda r, z, i: (r * cos(tau * i / n), r * sin(tau * i / n), z)
    for i in range(n):
        for j, ((r, z), (q, w)) in enumerate(zip(prof, prof[1:])): s.face([p(r, z, i), p(r, z, i + 1), p(q, w, i + 1), p(q, w, i)], JUMP if j >= 6 else (LIGHT, MID)[i // 3 % 2])
    return s.face([p(4.2, 2.28, i) for i in range(n)], LIGHT)


def matrix(t, up=None):
    c, s = cos(t), sin(t); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
    if up == 'lying': return M @ np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]])                              # its own upward axis points along the turn
    if up is not None: w = np.array(up); x = np.cross([0, 1, 0], w); x /= np.linalg.norm(x); M = np.c_[x, np.cross(w, x), w] @ M
    return M


def pad():
    """The big red button: a flat plate you drive through, not over. The game makes nothing solid that's lower than 0.55 m."""
    s = Shape(); prof = [(4.6, -.1), (4.4, .1), (3.4, .14), (3., .2)]; n = 24; p = lambda r, z, i: (r * cos(tau * i / n), r * sin(tau * i / n), z)
    for i in range(n):
        for (r, z), (q, w) in zip(prof, prof[1:]): s.face([p(r, z, i), p(r, z, i + 1), p(q, w, i + 1), p(q, w, i)], MID if r > 3.5 else RED)
    return s.face([p(3., .2, i) for i in range(n)], RED)


def fin(h, l=design.PLANE[0], s=None):
    s = s or Shape(); q = [(-.27 * l, .8 * h), (-.4 * l, 2.5 * h), (-.5 * l, 2.5 * h), (-.46 * l, .2 * h)]; a, b = [(x, -.35, z) for x, z in q], [(x, .35, z) for x, z in q]; s.face(a[::-1], JUMP); s.face(b, JUMP)
    for i in range(4): j = (i + 1) % 4; s.face([a[i], a[j], b[j], b[i]], MID)
    return s


def sunk(l, span, h, step=1., tail=True):
    """Flight 9 as a skin over the ground: both checks and pictures use the same shape as the ground with the plane on it."""
    s = Shape(); u = np.arange(-l / 2 - 6, l / 2 + 6.1, step); v = np.arange(-span / 2 - 1, span / 2 + 1.1, step); U, V = np.meshgrid(u, v); F = np.maximum(design.plane(U, V, l, span, h), -1.6)
    for j in range(len(v) - 1):
        for i in range(len(u) - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]; z = [F[k] for k in q]
            if max(z) > -1.4: m = (U[j, i] + step / 2, abs(V[j, i] + step / 2)); s.face([(U[k], V[k], F[k]) for k in q], LIGHT if m[1] < h / .45 and design.plane(m[0], m[1], l, span, h) > .74 * h - .03 * h * m[1] else JUMP)
    return fin(h, l, s) if tail else s


def lay(plan):
    """Shapes by name, and where they stand: (name, x, y, z, turn, up or None). Kind of thing: solid, or only to look at."""
    S = {'Kicker': kicker(), 'Button plate • float': pad()}; put = []; T = plan['tank']
    for x, y, z, a, b in plan['kickers']: n = np.array([-a, -b, 1.]); put.append(('Kicker', x, y, z, 0., tuple(n / np.linalg.norm(n)), True))
    # ---- Baggage halls: a roof on two round posts, open at both ends, with a curtain nobody bumps into
    L, B = design.HALL; S['Hall post'] = Shape().prism(ring(1.3), -4, 9.6, MID); S['Hall roof • float'] = Shape().box(-L / 2, L / 2, -B / 2 - 3, B / 2 + 3, 9.5, 11.5, LIGHT).box(L / 2 - .4, L / 2 + .6, -8, 8, 11.5, 15, DARK)
    S['Curtain • float'] = Shape()
    for k in range(-6, 7): S['Curtain • float'].box(-.1, .1, 1.5 * k - .6, 1.5 * k + .6, 3.6, 9.5, DARK)
    for x, y, t, z in plan['halls']:
        a = radians(t); put.append(('Hall roof • float', x, y, z, a, None, False)); u = L / 2 - 1; put.append(('Curtain • float', x + u * cos(a), y + u * sin(a), z, a, None, False))
        for k in (-B / 2 - 1, B / 2 + 1): put.append(('Hall post', x - k * sin(a), y + k * cos(a), z, a, None, True))
    # ---- Buttons, with a sign over each that you see from far away
    S['Button sign • float'] = Shape().prism([(1.1 * p, 1.1 * q) for p, q in ring(1., 10)], 8.6, 10.8, RED).prism([(.01, 0), (-.8, 1.4), (-.8, -1.4)][::-1], 6.2, 8.4, RED)
    for b in plan['belts']: x, y, z = b['button']; put += [('Button plate • float', x, y, z, 0., None, False), ('Button sign • float', x, y, z, 0., None, False)]
    x, y, t, z = plan['race_out']; S['Race post'] = Shape().prism(ring(1.5), -4, 15, DARK); S['Arch • gate'] = Shape().box(-1.5, 1.5, -13.5, 13.5, 15, 16.4, DARK); S['LOCK • rising barrier'] = Shape().box(-.5, .5, -10.5, 10.5, 0, 4.5, JUMP)
    for k in (-12, 12): put.append(('Race post', x, y + k, z, 0., None, True))
    put += [('Arch • gate', x, y, z, 0., None, True), ('LOCK • rising barrier', x, y, z, 0., None, True)]
    # ---- Landmarks: the control tower with its suitcase, and the departure board
    x, y, z = plan['tower']; S['Control tower'] = Shape().prism(ring(4., 16), -4, 30, LIGHT); S['Tower top • float'] = Shape().prism(ring(7., 16), 30, 36, DARK, .08).box(-9, 9, -3, 3, 36, 47, JUMP).box(-3, 3, -1, 1, 47, 49, DARK)
    put += [('Control tower', x, y, z, 0., None, True), ('Tower top • float', x, y, z, radians(-35), None, False)]
    x, y, t, z = plan['board']; a = radians(t); S['Board post'] = Shape().prism(ring(1.1), -4, 7, MID); S['Departure board • float'] = Shape().box(-1.4, 1.4, -15, 15, 7, 16, DARK)
    for k in range(4): S['Departure board • float'].box(-1.6, 1.6, -13.5, 13.5, 8 + 2 * k, 9 + 2 * k, JUMP if k == 3 else MID)
    put.append(('Departure board • float', x, y, z, a, None, False))
    for k in (-13, 13): put.append(('Board post', x - k * sin(a), y + k * cos(a), z, a, None, True))
    # ---- Tail fins, so you recognise a plane from far away. Nobody bumps into them
    S['Plane fin • float'] = fin(design.PLANE[2])
    for x, y, t, top in plan['planes']: put.append(('Plane fin • float', x, y, top - design.PLANE[2], radians(t), None, False))
    # ---- The engine you park in front of. It blows you across the map
    x, y, z = plan['engine']; way = atan2(plan['catch'][1] - y, plan['catch'][0] - x); S['Test engine'] = Shape().prism(ring(5.5, 20), 0, 12, LIGHT).prism(ring(4.2, 20), 12, 12.6, DARK); S['Engine post'] = Shape().box(-2, 2, -2.4, 2.4, -3, 4, MID)
    put.append(('Test engine', x - 24 * cos(way), y - 24 * sin(way), z + 6.8, way, 'lying', True)); put.append(('Engine post', x - 18 * cos(way), y - 18 * sin(way), z, way, None, True))
    S['Garage wall'] = Shape().box(-2.5, 2.5, -14, 14, -2, 11, MID); S['Garage frame'] = Shape().box(-10.5, 10.5, -14, 14, 9, 11, MID); S['Tank base'] = Shape().prism(ring(11.8, 20), 11, 29, LIGHT).prism(ring(12, 20), 29, 32, DARK)
    for k in (-8, 8): put.append(('Garage wall', k, 0, T, 0., None, True))
    put += [('Garage frame', 0, 0, T, 0., None, True), ('Tank base', 0, 0, T, 0., None, True)]
    return S, put


def triangles(shape): return np.array([(q[0], q[i], q[i + 1]) for q in shape.f for i in range(1, len(q) - 1)])


def collision(plan, Z, path):
    S, put = lay(plan); T = []; I = []; N = []
    for n, x, y, z, t, up, solid in put:
        if not solid: continue
        v = np.array(S[n].v) @ matrix(t, up).T + [x, y, z]; q = v[triangles(S[n])]; T.append(q.astype('f4')); I.append(np.full(len(q), len(N), 'i4')); N.append(n)
    X0, X1, Y0, Y1 = plan['extent']; np.savez(path, tri=np.vstack(T), id=np.concatenate(I), names=np.array(N), gx=np.arange(X0, X1 + 1.), gy=np.arange(Y0, Y1 + 1.), H=Z, water=-50.); return N


if __name__ == '__main__':
    plan = json.loads(Path('work/map.json').read_text()); land = np.load('work/map.npz'); N = collision(plan, land['z'], 'work/collision.npz'); collision(plan, land['with_plane'], 'work/collision-9.npz'); print('solid things:', {n: N.count(n) for n in dict.fromkeys(N)})
