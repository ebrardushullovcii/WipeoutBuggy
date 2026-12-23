"""The way every surfer takes: up the tongue, through Gurgle, out at his back and up the slide to the lip at 25 metres.
Metres, seen from the middle between the two squares. Gurgle stands at x = -9 and Kicker at x = +9. Used by the model, the clips and the checks."""
from math import *

import bpy                                  # brings mathutils
from mathutils import Vector as V

SIDE = 9.                                   # half the distance between two linked squares
R, WALL = 1.62, .12                         # inside radius of the trough and its thickness
TONGUE = [(-9, y, z) for y, z in ((-8.05, .30), (-7.2, .34), (-6.35, .78), (-5.75, 1.9), (-5.42, 3.4), (-5.2, 5.0), (-4.95, 6.45), (-4.3, 7.22), (-3.3, 7.28), (-1.6, 6.85), (.2, 5.9))]
TUBE = [(-9, 1.6, 3.1), (-9, 3.1, 2.98), (-9, 4.6, 3.35), (-8.35, 6.15, 4.2), (-6.8, 6.85, 4.85)]
SLIDE = [(-4.6, 6.95, 5.9), (-1.6, 6.95, 7.5), (1.8, 6.95, 9.4), (5.2, 6.95, 11.3), (8.6, 6.95, 13.1), (11.2, 6.95, 14.4),
         (13.2, 6.95, 15.2), (15.0, 6.2, 15.9), (15.75, 4.4, 16.6), (15.0, 2.6, 17.25), (13.2, 1.85, 17.8),      # both bends are wider than the trough, or its inside would fold
         (10.4, 2.4, 18.35), (6.5, 3.6, 18.75), (2.6, 4.2, 19.05), (-1.6, 3.95, 19.3), (-5.6, 3.65, 19.6), (-9.4, 3.55, 19.95),
         (-12.4, 3.45, 20.25), (-14.6, 2.6, 20.5), (-15.5, .45, 20.8), (-14.6, -1.7, 21.15), (-12.4, -2.6, 21.55),
         (-9.8, -2.7, 22.05), (-7.2, -2.4, 22.65), (-4.7, -2.1, 23.25), (-2.75, -2.75, 23.85), (-1.75, -4.3, 24.45), (-1.6, -6.1, 25.0)]
LIP = V(SLIDE[-1])


def catmull(p, k=8):
    q = [V(a) for a in p]; n = len(q); o = []; g = lambda j: q[max(0, min(n - 1, j))]
    for i in range(n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        if i == 0: a = b * 2 - c
        if i == n - 2: d = c * 2 - b
        for j in range(k): t = j / k; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [q[-1]]


class Line:
    """A smooth line that can be asked for the point and the three directions at any distance from its start."""
    def __init__(self, points, step=.25, bank=0.):
        p = catmull(points, 24); d = [0.]
        for a, b in zip(p, p[1:]): d.append(d[-1] + (b - a).length)
        self.length = d[-1]; n = max(2, round(self.length / step)); self.step = self.length / n; self.p = []; j = 0
        for i in range(n + 1):
            s = min(self.length, i * self.step)
            while j < len(d) - 2 and d[j + 1] < s: j += 1
            self.p.append(p[j].lerp(p[j + 1], (s - d[j]) / max(1e-9, d[j + 1] - d[j])))
        n = len(self.p); self.w = [(self.p[min(n - 1, i + 1)] - self.p[max(0, i - 1)]).normalized() for i in range(n)]
        # the trough leans into its bends like a bob run, but never more than `bank` degrees
        turn = [0.] * n
        for i in range(1, n - 1): a, b = self.w[i - 1], self.w[i + 1]; turn[i] = asin(max(-1, min(1, V((a.x, a.y, 0)).normalized().cross(V((b.x, b.y, 0)).normalized()).z))) / (2 * self.step)
        k = max(1, int(1.6 / self.step))
        for _ in range(3): turn = [sum(turn[max(0, i - k):i + k + 1]) / len(turn[max(0, i - k):i + k + 1]) for i in range(n)]
        self.u, self.v = [], []
        for w, t in zip(self.w, turn):
            side = w.cross(V((0, 0, 1))).normalized(); up = side.cross(w); a = -max(-1, min(1, t * 2.6)) * radians(bank)      # side points to the right of travel
            self.u.append(side * cos(a) - up * sin(a)); self.v.append(up * cos(a) + side * sin(a))

    def at(self, s):
        """point, right, up, forward"""
        x = max(0, min(len(self.p) - 1.0001, s / self.step)); i = int(x); f = x - i; g = lambda q: q[i].lerp(q[i + 1], f)
        return g(self.p), g(self.u).normalized(), g(self.v).normalized(), g(self.w).normalized()


SLIDE_LINE = Line(TUBE[-1:] + SLIDE, bank=24)
RIDE = Line(TONGUE + TUBE + SLIDE + [tuple(LIP + V((0, -3.6, 1.25)))], bank=24)
