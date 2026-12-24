"""Everything solid on the moon, as plain points and faces. No Blender needed, so the test car drives on exactly the same shapes.

  python source/shapes.py      writes work/collision.npz for the checks

Craters, eyebrows, teeth and the ski jump aren't here. They're part of the ground, so nothing about them can catch a car."""
import json, sys
from math import *
from pathlib import Path
import numpy as np
LIGHT, MID, DARK, JUMP = 'd9dad8', 'a3a6a8', '6b7076', 'e8b27c'          # plain grays. Whatever throws you up gets a warm edge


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


PROFILE = [(13.5, -.75), (12, -.02), (10.9, .2), (9.8, .5), (8.7, .88), (7.6, 1.33), (6.5, 1.84), (5.6, 2.28), (4.2, 2.28)]        # a kicker from its foot to its top: metres from the middle, height


def kicker():
    """24 m across and 2.3 m high. Throws you up whichever way you come. The profile of Redwater's cones."""
    s = Shape(); prof = PROFILE; n = 36; p = lambda r, z, i: (r * cos(tau * i / n), r * sin(tau * i / n), z)
    for i in range(n):
        for j, ((r, z), (q, w)) in enumerate(zip(prof, prof[1:])): s.face([p(r, z, i), p(r, z, i + 1), p(q, w, i + 1), p(q, w, i)], JUMP if j >= 6 else (LIGHT, MID)[i // 3 % 2])
    return s.face([p(4.2, 2.28, i) for i in range(n)], LIGHT)


def matrix(t, up=None):
    c, s = cos(t), sin(t); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
    if up is not None: w = np.array(up); x = np.cross([0, 1, 0], w); x /= np.linalg.norm(x); M = np.c_[x, np.cross(w, x), w] @ M
    return M


def lay(plan):
    """Shapes by name, and where they stand: (name, x, y, z, turn, up or None). Kind of thing: solid, or only to look at."""
    S = {'Kicker': kicker()}; put = []; T = plan['tank']
    for x, y, z, a, b in plan['kickers']: n = np.array([-a, -b, 1.]); put.append(('Kicker', x, y, z, 0., tuple(n / np.linalg.norm(n)), True))
    S['Rocket leg'] = Shape().prism(ring(1.4), -4, 9, MID); S['Pedal boat rocket'] = Shape().box(-2.4, 2.4, -12.5, 12.5, 8.4, 10.8, LIGHT).prism(ring(3.2), 10.8, 19, LIGHT, -.35)      # round legs, so a car slides past. 19 m between them
    for x, y, t, z in plan['gates']:
        a = radians(t); put.append(('Pedal boat rocket', x, y, z, a, None, False))
        for k in (-11, 11): put.append(('Rocket leg', x - k * sin(a), y + k * cos(a), z, a, None, True))
    x, y, t, z = plan['race_in']; a = radians(t); S['Race post'] = Shape().prism(ring(1.5), -4, 15, DARK); S['Arch • gate'] = Shape().box(-1.5, 1.5, -13.5, 13.5, 15, 16.4, DARK); S['LOCK • rising barrier'] = Shape().box(-.5, .5, -10.5, 10.5, 11.6, 14.1, JUMP)      # open, because nothing follows this map
    for k in (-12, 12): put.append(('Race post', x - k * sin(a), y + k * cos(a), z, a, None, True))
    put += [('Arch • gate', x, y, z, a, None, True), ('LOCK • rising barrier', x, y, z, a, None, True)]
    x, y, z = plan['lever']; S['Lever post'] = Shape().prism(ring(2.2), -4, 30, DARK); S['Lever handle'] = Shape().prism(ring(1.4, 8), 28, 37, JUMP).box(-7, 7, -1, 1, 15, 23, LIGHT).box(-6, 6, -1.3, -1, 20.6, 22, MID).box(-6, 6, -1.3, -1, 18.2, 19.6, MID).box(-6, 6, -1.3, -1, 15.8, 17.2, JUMP)
    put += [('Lever post', x, y, z, 0., None, True), ('Lever handle', x, y, z, radians(-60), None, False)]
    x, y, z = plan['jumper']; S['Ski jumper'] = Shape().prism(ring(1.3, 10), -2, 6.5, LIGHT).prism(ring(1.5, 10), 6.5, 9, DARK); S['Ski jumper score'] = Shape().box(-4, 4, -.3, .3, 10, 15, JUMP)
    put += [('Ski jumper', x, y, z, 0., None, True), ('Ski jumper score', x, y, z, radians(120), None, False)]
    S['Garage wall'] = Shape().box(-2.5, 2.5, -14, 14, -2, 11, MID); S['Garage frame'] = Shape().box(-10.5, 10.5, -14, 14, 9, 11, MID); S['Tank base'] = Shape().prism(ring(11.8, 20), 11, 29, LIGHT).prism(ring(12, 20), 29, 32, DARK)
    for k in (-8, 8): put.append(('Garage wall', k, 0, T, 0., None, True))
    put += [('Garage frame', 0, 0, T, 0., None, True), ('Tank base', 0, 0, T, 0., None, True)]
    return S, put


def surface(plan, Z):
    """Ground and kickers together as one height per half metre, for source/car. Posts and walls are missing there: roll.py and ways.py check those."""
    from scipy.ndimage import map_coordinates
    X0, X1, Y0, Y1 = plan['extent']; y, x = np.mgrid[Y0:Y1 + .1:.5, X0:X1 + .1:.5]; H = map_coordinates(Z.astype(float), [y - Y0, x - X0], order=1); r_, h_ = np.array([(q[0], q[1]) for q in PROFILE]).T
    for a, b, z, u, v in plan['kickers']: d = np.hypot(x - a, y - b); m = d < 13.4; H[m] = np.maximum(H[m], z + u * (x[m] - a) + v * (y[m] - b) + np.interp(-d[m], -r_, h_))
    return H.astype('f4')


def triangles(shape): return np.array([(q[0], q[i], q[i + 1]) for q in shape.f for i in range(1, len(q) - 1)])


def collision(plan, Z, path):
    S, put = lay(plan); T = []; I = []; N = []
    for n, x, y, z, t, up, solid in put:
        if not solid: continue
        v = np.array(S[n].v) @ matrix(t, up).T + [x, y, z]; q = v[triangles(S[n])]; T.append(q.astype('f4')); I.append(np.full(len(q), len(N), 'i4')); N.append(n)
    X0, X1, Y0, Y1 = plan['extent']; np.savez(path, tri=np.vstack(T), id=np.concatenate(I), names=np.array(N), gx=np.arange(X0, X1 + 1.), gy=np.arange(Y0, Y1 + 1.), H=Z, water=-50.); return N


if __name__ == '__main__':
    N = collision(json.loads(Path('work/map.json').read_text()), np.load('work/map.npz')['z'], 'work/collision.npz'); np.save('work/surface.npy', surface(json.loads(Path('work/map.json').read_text()), np.load('work/map.npz')['z'])); print('solid things:', {n: N.count(n) for n in dict.fromkeys(N)})
