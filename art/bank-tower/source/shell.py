"""The two halves of the shell, for any size, and the lip that sits on their edge. Everything starts at the hinge, 0, 0, 0, and opens to the front."""
from kit import *
RIBS = 13
WIDE, LONG = 5.35, 3.95                       # half the width, half the length from the hinge to the front


def edge(phi):
    'a point on the outline, seen from above. phi 0 is the front, +-pi is the hinge'
    back = abs(phi) / pi; w = 1 + .022 * cos(phi * RIBS) * (1 - back ** 4)
    return V((WIDE * sin(phi) * w * (1 - .10 * back ** 3), -LONG * (1 + cos(phi)) * w, 0))


def wave(phi, s): return .13 * cos(phi * RIBS) * s ** 1.2 * (1 - (abs(phi) / pi) ** 6)      # both halves share it, so they close


def dome(phi, s, high):
    p = edge(phi) * s; x, y = p.x / WIDE, (p.y + LONG) / LONG
    return p, high * max(0, 1 - min(1, hypot(x, y)) ** 2.3) ** .60 * (1 + .32 * max(0, y))   # fuller toward the hinge


def half(high, up, outside='shellout', inside='pearl', rim='cream', nu=78, nv=12, thick=.26):
    'one half. up=1 is the upper one, up=-1 the lower one'
    lim = pi * .955; phi = lambda u: lim * (2 * u - 1); far = lambda v: .012 + .988 * v ** .85

    def outer(u, v): p, h = dome(phi(u), far(v), high); return V((p.x, p.y, up * (h + thick / 2) + wave(phi(u), far(v))))
    def inner(u, v): p, h = dome(phi(u), far(v), high); return V((p.x * .985, p.y * .985, up * max(0, h - thick / 2) + wave(phi(u), far(v))))
    def planar(u, v): p = inner(u, v); return .5 + p.x / 11.4, .02 - p.y / 8.4
    grid(outer, nu, nv, outside, lambda u, v: (u, far(v)), flip=up > 0)
    cut = .80 if rim == 'gold' else 1.                                          # the golden shell has a golden border inside
    grid(lambda u, v: inner(u, v * cut), nu, nv - 3, inside, lambda u, v: planar(u, v * cut), flip=up < 0)
    if cut < 1: grid(lambda u, v: inner(u, cut + (1 - cut) * v), nu, 2, 'goldout', lambda u, v: (u, .8 + .2 * v), flip=up < 0)
    grid(lambda u, v: outer(u, 1).lerp(inner(u, 1), v), nu, 1, rim, flip=up > 0)
    for k in (0, 1): grid(lambda u, v: outer(k, u).lerp(inner(k, u), v), nv, 1, rim, flip=(up > 0) == (k == 1))


def lip(up, r=.30, tile='red', wide=1.25, n=8):
    'a lipstick lip on the front part of the edge, thickest in the middle'
    pts, rs = [], []
    for i in range(41):
        t = i / 20 - 1; phi = t * wide; bow = 1 - .22 * exp(-(t / .10) ** 2) if up > 0 else 1 + .10 * exp(-(t / .3) ** 2)
        pts.append(edge(phi) + Z * (wave(phi, 1) + up * .10)); rs.append(max(.02, r * (1 - abs(t) ** 2.4) ** .7 * bow))
    pipe(pts, rs, tile, n)
