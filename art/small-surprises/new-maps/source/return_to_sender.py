import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *

"""Take the UFO apart so the baked-in cow can actually go somewhere."""
sys.path[:0] = [str(ART / "map-corn" / "look"), str(ART / "map-redwater" / "look")]
import county


def ship(b):
    # Replay the original builders with solid lenses and score cards.
    # The saucer is 27 m at its mooring, 7.29 m when it comes down.
    class Hull:
        def __init__(self, seed):
            self.r = None

        def lathe(self, profile, n, h, m, smooth, caps=(True, True)):
            if profile[0][1] < -4:
                return  # moving beam gets its own origin
            with b.group(a=m or I):
                if profile[0][1] == profile[-1][1]:
                    b.cyl((0, 0, -2.62), 4, 0.12, "b8ffd0", N=24)
                elif isinstance(h, list):
                    for i, (p, q) in enumerate(zip(profile, profile[1:])):
                        # Slight inset under each lip removes coplanar end faces.
                        b.lathe((0, 0, 0), [p, (q[0], q[1] - 0.012)], h[i], n)
                else:
                    b.lathe((0, 0, 0), profile, h, n)

        def ball(self, p, r, h, n, m, k=1, mat=None):
            with b.group(a=mat or I):
                b.ball(p, (r, r, r * k), h, N=n)

        def tube(self, pts, r, n, h, m):
            with b.group(a=m):
                b.tube(pts, r, h, N=n)

        def box(self, p, size, h, m, bevel):
            with b.group(a=m):
                b.box(p, size, h, bevel)

        def write(self, word, size, h, m, depth):
            # Readable little seven-segment nines and the dissenting two.
            with b.group(a=m):
                for z in (-0.74, 0, 0.74):
                    b.box((0, -0.05, z), (0.91, 0.14, 0.16), h)
                for x, z in (
                    [(0.41, 0.37), (-0.41, 0.37), (0.41, -0.37)]
                    if word == "9"
                    else [(0.41, 0.37), (-0.41, -0.37)]
                ):
                    b.box((x, -0.05, z), (0.16, 0.14, 0.65), h)

    saved = (county.Piece, county.cow)
    try:
        county.Piece = Hull
        county.cow = lambda *args: None
        with b.group(a=(0, 0, -pi / 2), k=0.27):
            county.ufo()
    finally:
        county.Piece, county.cow = saved


def beam(b):
    b.ring((0, 0, 0.096), 2.08, 0.092, "68ffcb", N=36)
    for i in range(8):
        with b.group(a=(0, 0, i * pi / 4)):
            for d in both:
                b.rod((0, 2.28, 0.054), (0.24 * d, 2.58, 0.054), 0.069, honey, N=7)


def cow(b):
    # Bind centre at the belly, a separate swinging leg on each corner.
    black = "2f2a40"
    b.ball((0, 0, 0), (1.48, 0.811, 0.897), ivory, N=20)
    for p, k in [
        ((0.714, -0.57, 0.06), (0.57, 0.257, 0.63)),
        ((-0.34, -0.68, 0.29), (0.4, 0.16, 0.372)),
        ((-0.71, -0.48, -0.35), (0.4, 0.34, 0.37)),
        ((0.4, 0.56, 0.1), (0.72, 0.32, 0.68)),
        ((-0.5, 0.3, 0.69), (0.48, 0.36, 0.2)),
    ]:
        b.ball(p, k, black, N=12)
    b.ball((0.42, -0.07, -0.73), (0.55, 0.54, 0.35), "f1918a")
    for i in both:
        for j in both:
            b.part(("Back" if i == 1 else "Front") + ("L" if j == -1 else "R"), (i * 0.83, j * 0.41, -0.45))
            b.rod((i * 0.83, j * 0.41, -0.45), (i * 1.37, j * 0.92, -1.06), 0.208, ivory, 0.83)
            b.rod((i * 1.3, j * 0.85, -1.01), (i * 1.53, j * 1.04, -1.21), 0.22, black, 1.09)
            if b.lod < 2:
                b.rod((i * 1.25, j * 0.81, -0.94), (i * 1.3, j * 0.85, -1.01), 0.187, black)
    b.part("Switch", (1.32, 0, 0.1))
    b.tube([(1.33, 0, 0.1), (1.7, 0, 0.21), (1.92, 0, 0.47), (2.04, 0, 0.96)], 0.058, ivory)
    b.ball((2.04, 0, 1.03), (0.14, 0.13, 0.252), black)
    b.part("Bell", (-1.03, -0.41, -0.33))
    b.lathe((-1.03, -0.41, -0.67), [(0.26, -0.14), (0.22, -0.04), (0.155, 0.14), (0.066, 0.2)], gold, 12)
    b.ball((-1.03, -0.41, -0.85), 0.091, ink, N=8)
    b.rod((-1.03, -0.41, -0.55), (-1.03, -0.41, -0.21), 0.064, red)
    b.part("Moo", (-1, -0.36, 0.22))
    with b.group((-1.39, -0.6, 0.14), (0.09, -0.19, 0.41)):
        b.ball((0, 0, 0), (0.84, 0.74, 0.91), ivory, N=18)
        for i in both:
            b.ball((i * 0.85, 0, 0.34), (0.43, 0.19, 0.225), black, (0, -i * 0.28, 0))
            b.ball((i * 0.88, -0.14, 0.333), (0.31, 0.08, 0.127), "ea8d79", (0, -i * 0.28, 0))
            b.tube(
                [(i * 0.45, 0, 0.59), (i * 0.63, 0, 0.83), (i * 0.68, 0, 1.09)],
                [0.162, 0.106, 0.02],
                "ffcf82",
            )
            b.ball((i * 0.34, -0.62, 0.27), (0.234, 0.167, 0.274), white)
            b.ball((i * 0.308, -0.774, 0.22), (0.111, 0.07, 0.139), ink)
            if b.lod < 2:
                b.ball((i * 0.308 - 0.032, -0.839, 0.27), 0.037, white, N=7)
                b.rod((i * 0.22, -0.61, 0.624), (i * 0.49, -0.53, 0.573), 0.041, black, N=7)
        b.ball((0, -0.731, -0.26), (0.764, 0.46, 0.429), "ff968a", N=16)
        for i in both:
            b.ball((i * 0.29, -1.155, -0.213), (0.088, 0.047, 0.108), "732c38", N=10)
        b.ball((0, -1.017, -0.483), (0.14, 0.094, 0.148), ink)
        b.box((1.08, -0.104, 0.141), (0.165, 0.09, 0.238), gold, 0.031)


def wiggle(t):
    q = sin(t * tau)
    keys = {
        "Moo": pose(r=(0.05 * q, 0.19 * q, 0.1 * q)),
        "Bell": pose(r=(0, 0.36 * sin(tau * t * 2), 0)),
        "Switch": pose(r=(0, 0.34 * q, 0.2 * q)),
    }
    for i, key in enumerate(("BackL", "BackR", "FrontR", "FrontL")):
        keys[key] = pose(r=(0.09 * q, 0.23 * sin(t * tau + i * pi / 2), 0))
    return keys


def bounce(t):
    k = sin(pi * t)
    return {
        **wiggle(t),
        "root": pose(r=(0, 0.18 * k, 0), s=(1 + 0.1 * k, 1 + 0.1 * k, 1 - 0.22 * k)),
        "Moo": pose(r=(0.116 * k, -0.39 * k, 0)),
    }


build(
    "return-to-sender",
    {
        "ReturnCow": (cow, [("Cow_Float", 1.6, True, wiggle), ("Cow_Bounce", 0.4, False, bounce)]),
        "ReturnSaucer": (ship, []),
        "CowTarget": (beam, []),
    },
)
