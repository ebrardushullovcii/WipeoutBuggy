"""Three hats for the water tank that are won at the airport: a captain's cap, a windsock and a control tower.

  blender -b --factory-startup -P art/map-airport/airport-hats/build.py

Writes airport-hats.blend, .glb and their one picture. Metres, Z up, front is -Y. A hat's origin is the middle of its opening, and the places on the tank are the ones in art/tank-hats/places.json.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "small-surprises" / "new-maps" / "source"))
import workshop
from workshop import *

workshop.HOME = HERE.parent
navy, cloth, gild, cream, shadow = "1c2f66", "f6f3ea", "f5b51e", "fff2da", "141a33"
concrete, glass, slate, tired = "e4ddca", "4cc3e8", "8698b4", "56678a"


def star(b, p, r, h, a=I, deep=0.3):
    ring = [((r if i % 2 == 0 else r * 0.45) * sin(tau * i / 10), (r if i % 2 == 0 else r * 0.45) * cos(tau * i / 10)) for i in range(10)]
    with b.group(p, a):
        b.bands([[(x, y, z) for x, y in reversed(ring)] for z in (deep / 2, -deep / 2)], h, smooth=False)


def captain(b):
    """Far more gold than any captain needs."""
    N = 36
    oval = lambda r, z, up=0, k=1.0: [(r * cos(tau * i / N), k * r * sin(tau * i / N), z - up * sin(tau * i / N)) for i in range(N)]
    b.bands([oval(5.7, -0.6), oval(5.95, -0.3), oval(6.0, 2.3), oval(5.8, 2.5)], navy)
    # The top is higher in front and hangs over at the sides.
    b.bands([oval(5.75, 2.2, 0), oval(6.7, 3.3, 0.35), oval(7.75, 4.7, 0.95), oval(7.95, 5.3, 1.1), oval(7.6, 5.8, 1.15), oval(5.2, 6.15, 0.75), oval(0.4, 6.1, 0.05)], cloth)
    b.bands([[(k * x, k * y, z + dz) for x, y, z in oval(7.93, 5.2, 1.1)] for k, dz in ((0.985, -0.16), (1.02, -0.1), (1.02, 0.12), (0.985, 0.18))], navy)
    for z in (0.25, 1.75):
        b.ring((0, 0, z), 6.0, 0.2, gild, N=N)
    # The peak: a crescent that comes out in front and points down.
    rows = []
    for i in range(15):
        A = -pi / 2 + (i / 14 - 0.5) * 2.45; out = 3.6 * cos((i / 14 - 0.5) * pi) ** 0.8 + 0.12
        u = V((cos(A), sin(A), 0)); base = u * 5.75
        rows.append([base + u * out * a + V((0, 0, z)) for a, z in ((0, 0.62), (0.55, 0.3), (1, -0.45), (1, -0.8), (0.55, -0.1), (0, 0.1))])
    b.bands(rows, shadow)
    leaf = lambda A, out, turn: b.ball(V((cos(A), sin(A), 0)) * (5.75 + out) + V((0, 0, 0.55 - 0.1 * out ** 1.7)), (0.62, 0.27, 0.16), gild, (0.12, 0.3, A + turn), N=9)
    for s in both:
        for j in range(6):
            leaf(-pi / 2 + s * (0.2 + 0.13 * j), 1.95 - 0.17 * j, s * 1.2)
    # The badge, bigger than the job
    with b.group((0, -6.35, 3.2), (-0.32, 0, 0)):
        b.cyl((0, 0, 0), 1.35, 0.45, gild, FRONT, N=22)
        b.cyl((0, -0.2, 0), 1.08, 0.3, red, FRONT, N=20)
        star(b, (0, -0.42, 0), 0.92, cream, (pi / 2, 0, 0), 0.25)
        for s in both:
            for j in range(4):
                b.ball((s * (2.0 + 0.5 * (3 - j) * 0.75), 0.12 + 0.13 * (3 - j), 0.75 - 0.5 * j), (1.55 - 0.28 * j, 0.2, 0.3), gild, (0, s * -0.12 * (3 - j), s * 0.12), N=10)
    # A cord with two buttons, and a tassel that belongs on a curtain
    b.tube([V((6.15 * cos(A), 6.15 * sin(A), 1.0 - 0.45 * abs(sin(A)) ** 3)) for A in (-pi + pi * i / 18 for i in range(19))], 0.3, gild, N=7)
    for s in both:
        b.ball((s * 6.15, 0, 1.0), 0.62, gild, N=11)
    b.part("Tassel", (6.5, 0, 0.8))
    b.rod((6.5, 0, 0.9), (6.9, 0, -0.9), 0.14, gild, N=7)
    b.ball((6.92, 0, -1.0), 0.5, red, N=11)
    b.lathe((6.95, 0, -1.2), [(0.38, 0), (0.5, -0.7), (0.78, -2.0), (0.7, -2.15)], gild, 12)


def windsock(b):
    """A whole one from beside the runway. It shows where the wind comes from: from above."""
    pts = [V(p) for p in [(0, 0, 0.1), (-0.25, 0, 3.0), (0.1, -0.1, 5.8), (1.2, -0.7, 8.3), (3.1, -1.9, 10.1), (5.4, -3.4, 10.7), (7.5, -4.8, 9.7), (8.9, -5.8, 7.6), (9.5, -6.3, 5.0)]]
    rad = [6.0, 5.75, 5.3, 4.75, 4.15, 3.55, 3.05, 2.6, 2.3]
    N = 26; frames = []; u = None
    for i, p in enumerate(pts):
        w = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if i == 0:
            w = Z.copy()
        u = X.copy() if u is None else (u - w * u.dot(w)).normalized()
        frames.append((p, u, w.cross(u)))

    def ring(i, k=1.0, t=0.0):
        p, u, v = frames[i]
        if t:
            q, a, c = frames[i + 1]; p = p.lerp(q, t); u = u.lerp(a, t).normalized(); v = v.lerp(c, t).normalized()
        r = (rad[i] + ((rad[i + 1] - rad[i]) * t if t else 0)) * k
        return [p + (u * cos(tau * j / N) + v * sin(tau * j / N)) * r * (1 + 0.022 * cos(tau * j / N * 6 + i)) for j in range(N)]

    for i in range(8):
        if i == 5:  # the end wags
            b.part("Tail", tuple(pts[5]))
        b.bands([ring(i, 0.9), ring(i, 1.0), ring(i, 1.035, 0.5), ring(i + 1, 1.0), ring(i + 1, 0.9)], orange if i % 2 == 0 else cream)
    # The open end is dark, so it looks hollow.
    p, u, v = frames[-1]; w = u.cross(v).normalized()
    b.bands([[p + w * d + (u * cos(tau * j / N) + v * sin(tau * j / N)) * 2.0 * k for j in range(N)] for d, k in ((-0.1, 1), (0.06, 1), (0.06, 0.2))], shadow)
    b.bands([[p + w * d + (u * cos(tau * j / N) + v * sin(tau * j / N)) * r for j in range(N)] for d, r in ((-0.12, 2.28), (0.16, 2.42), (0.3, 2.3), (0.2, 2.05))], orange)
    # Somebody has mended it.
    b.key = "root"
    sheet = [[V(ring(i, k, s)[int(N * 0.75) + d]) for d in (-2, -1, 0, 1, 2)] for i, s in ((1, 0.35), (1, 0.75), (2, 0.15), (2, 0.5)) for k in (1.07,)]
    b.bands([[*row, *(q.lerp(pts[1], 0.06) for q in reversed(row))] for row in sheet], teal)
    for row, d in ((0, -1), (3, 1)):
        for j in range(5):
            q = sheet[row][j]; out = (q - pts[1]) * V((1, 1, 0)); out.normalize()
            b.rod(q + out * 0.12 + Z * 0.38, q + out * 0.12 - Z * 0.38, 0.11, cream, N=5)
    # The hoop and the piece of mast that came along
    b.ring((0, 0, 0.05), 6.1, 0.42, "9fb2bd", N=32)
    for j in range(8):
        A = tau * j / 8 + 0.2
        b.ball((6.12 * cos(A), 6.12 * sin(A), 0.05), 0.6, red, N=9)
    b.rod((-5.9, 1.2, -0.9), (-6.4, 1.3, 9.2), 0.42, "9fb2bd", N=11)
    b.ball((-6.42, 1.3, 9.6), 0.85, red, N=13)
    b.cyl((-6.37, 1.29, 8.6), 0.62, 0.35, cream, N=11)


def pigeon(b, at, turn, k):
    with b.group(at, (0, 0, turn), k):
        b.ball((0, 0.1, 0.55), (0.42, 0.62, 0.42), slate, (-0.16, 0, 0), N=11)
        b.box((0, 0.75, 0.6), (0.4, 0.55, 0.1), tired, 0.03, (-0.15, 0, 0))
        b.ring((0, -0.34, 0.93), 0.22, 0.13, red, (0.25, 0, 0), N=11)
        b.ball((0, -0.36, 1.22), 0.27, slate, N=11)
        b.rod((0, -0.58, 1.2), (0, -0.85, 1.12), 0.1, gild, 0.35, N=6)
        for i in both:
            b.ball((i * 0.17, -0.52, 1.29), (0.08, 0.08, 0.11), white, N=8)
            b.ball((i * 0.18, -0.59, 1.28), (0.04, 0.03, 0.06), ink, N=6)
            b.rod((i * 0.16, 0.05, 0.25), (i * 0.16, 0.0, -0.05), 0.055, orange, N=5)


def tower(b):
    """The whole control tower. Nobody has noticed yet that it is somewhere else."""
    b.lathe((0, 0, 0), [(5.7, -0.55), (5.9, -0.1), (5.6, 0.45), (4.7, 0.8), (3.75, 1.6), (3.35, 3.2), (3.5, 5.0), (4.3, 6.1), (5.3, 6.7), (5.3, 6.95)], concrete, 26)
    b.lathe((0, 0, 0), [(3.45, 2.75), (3.6, 2.85), (3.6, 3.9), (3.45, 4.0)], red, 26)
    # The door, and the sign for the only guest
    b.box((0, -4.05, 1.65), (1.9, 1.3, 2.5), navy, 0.2, (0.22, 0, 0))
    b.ball((0.6, -4.72, 1.6), 0.17, gild, N=7)
    # The gallery with its rail
    b.cyl((0, 0, 7.05), 6.2, 0.4, cream, N=26)
    b.ring((0, 0, 8.05), 6.0, 0.14, red, N=26)
    for j in range(13):
        A = tau * j / 13
        b.rod((6.0 * cos(A), 6.0 * sin(A), 7.2), (6.0 * cos(A), 6.0 * sin(A), 8.05), 0.11, red, N=5)
    # Eight big windows that lean outwards
    eight = lambda r, z: [(r * cos(tau * (i + 0.5) / 8), r * sin(tau * (i + 0.5) / 8), z) for i in range(8)]
    b.bands([eight(4.9, 7.2), eight(5.75, 10.4)], glass, smooth=False)
    b.bands([eight(5.05, 7.2), eight(5.2, 7.8), eight(4.8, 7.8)], cream, smooth=False)
    b.bands([eight(5.5, 10.1), eight(6.0, 10.15), eight(6.0, 10.45), eight(5.5, 10.5)], cream, smooth=False)
    for i in range(8):
        A = tau * (i + 0.5) / 8
        b.rod((5.03 * cos(A), 5.03 * sin(A), 7.5), (5.8 * cos(A), 5.8 * sin(A), 10.3), 0.2, cream, N=6)
    # Two sleepy blinds in front, and a mug on the sill
    for s in both:
        with b.group((s * 1.12, -5.2, 9.55), (-0.25, 0, 0)):
            b.box((0, -0.12, 0), (1.75, 0.22, 1.15), gild, 0.05)
            b.box((0, -0.16, -0.62), (1.9, 0.26, 0.2), navy, 0.05)
    b.cyl((3.0, -5.35, 7.75), 0.42, 0.9, teal, N=11)
    b.ring((3.55, -5.35, 7.75), 0.25, 0.09, teal, FRONT, N=9)
    b.lathe((0, 0, 0), [(6.5, 10.4), (6.75, 10.65), (6.6, 10.95), (4.4, 11.75), (1.4, 12.1), (0, 12.15)], orange, 26)
    pigeon(b, (-3.9, -2.6, 11.95), 0.5, 1.55)
    b.rod((3.7, 1.8, 11.6), (3.9, 1.9, 15.2), 0.14, "9fb2bd", 0.6, N=6)
    b.ball((3.9, 1.9, 15.4), 0.48, red, N=11)
    # The radar turns when the hat is knocked.
    b.part("Radar", (0, 0, 12.0))
    b.cyl((0, 0, 12.35), 0.75, 0.8, navy, N=13)
    b.rod((0, 0, 12.5), (0, 0, 13.9), 0.3, navy, N=8)
    with b.group((0, -0.35, 14.6), (pi / 2 - 0.25, 0, 0)):
        b.lathe((0, 0, 0), [(0.4, -0.75), (1.7, -0.5), (2.5, 0.15), (2.7, 0.55), (2.5, 0.55), (1.5, -0.1), (0.3, -0.3)], cream, 20)
        b.ring((0, 0, 0.5), 2.62, 0.15, red, N=20)
        b.rod((0, 0, -0.3), (0, 0, 1.5), 0.13, "9fb2bd", N=6)
        b.ball((0, 0, 1.6), 0.36, red, N=9)


# The same hop as Hat_Bounce in art/tank-hats/source/package.py: picture, height, lean to the front and to the side, how flat
BOUNCE = [(1, 0, 0, 0, 1), (3, 0, 0, 0, .84), (6, 1.05, 5, 4, 1.10), (9, 1.75, 10, 8, 1.03), (12, 1.25, 8, 5, 1.05), (15, 0, 0, -2, .86), (18, .45, -4, -4, 1.05), (20, .55, -3, -3, 1.0), (23, 0, 0, 1, .95), (26, 0, .8, 0, 1.015), (30, 0, 0, 0, 1)]


def bounce(t):
    f = 1 + 29 * t
    for a, b in zip(BOUNCE, BOUNCE[1:]):
        if f <= b[0] + 1e-6:
            k = ease((f - a[0]) / (b[0] - a[0]))
            _, up, front, side, flat = (p + (q - p) * k for p, q in zip(a, b))
            break
    wag = sin(tau * 2.5 * t) * (1 - t) ** 1.5
    return {
        "root": pose((0, 0, up), (radians(front), radians(side), 0), (flat ** -0.5, flat ** -0.5, flat)),
        "Tail": pose(r=(0.35 * wag, 0.3 * wag, 0.12 * wag)),
        "Radar": pose(r=(0, 0, tau * 2 * ease(t))),
        "Tassel": pose(r=(0.8 * wag, 0.55 * abs(wag), 0)),
    }


CLIP = [("Hat_Bounce", 29 / 30, False, bounce)]
if __name__ == "__main__":
    build("airport-hats", {"Hat_CaptainCap": (captain, CLIP), "Hat_Windsock": (windsock, CLIP), "Hat_ControlTower": (tower, CLIP)}, levels=1)
