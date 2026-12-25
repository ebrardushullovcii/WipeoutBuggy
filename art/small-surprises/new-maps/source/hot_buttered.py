import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *

"""Sizzling ears and a single instanced flake. See the popcorn cannon for the flake silhouette."""


def cob(b):
    leaves = ["4c8b25", "8dcc26", "49a53c"]
    b.part("Husk")
    for j in range(6):
        with b.group(a=(0, 0, j * tau / 6 + 0.42)):
            # Curved leaves taper to a tip and peel away from the hot kernels.
            rows = []
            for y, z, w in [
                (0, 0.019, 0.16),
                (0.412, 0.42, 0.36),
                (0.833, 0.954, 0.39),
                (1.16, 1.44, 0.237),
                (1.38, 1.806, 0.019),
            ]:
                rows.append([(w * cos(i * pi / 3), y + w * 0.316 * sin(i * pi / 3), z) for i in range(6)])
            b.bands(rows, leaves[j % 3])
            if b.lod == 0:
                b.tube(
                    [(0, 0.53, 0.45), (0, 0.963, 0.96), (0, 1.246, 1.44), (0, 1.39, 1.806)],
                    [0.043, 0.039, 0.022, 0.009],
                    "a4df4b",
                    N=6,
                )
    b.part("Ear", (0, 0, 0.238))
    b.ball((0, 0, 1.764), (0.755, 0.755, 1.689), orange, N=14)
    rows, sides = [(9, 11), (7, 9), (5, 7)][b.lod]
    for j in range(rows):
        z = 0.64 + j * 2.606 / (rows - 1)
        rr = 0.66 * (1 - ((z - 1.93) / 1.633) ** 2) ** 0.5
        for i in range(sides):
            a = tau * i / sides
            b.ball(
                (rr * sin(a), -rr * cos(a), z),
                (0.227 * 11 / sides, 0.197, 0.208 * 9 / rows),
                (orange, red, "ff5517")[(i + j) % 3]
                if z > 2.7
                else (honey, gold, "ffac16")[(i + j * 2) % 3],
                (0, 0, a),
                N=5,
            )
    b.eyes(0, -0.881, 2.052, 1.15)
    b.ball((0, -0.875, 1.65), (0.127, 0.072, 0.177), ink, N=10)
    for i in both:
        b.ball((0.51 * i, -0.72, 1.789), (0.11, 0.082, 0.056), orange, N=9)
    for i in (-1, 0, 1):
        b.rod((i * 0.234, 0, 3.476), (i * 0.51, 0, 4.08 - 0.21 * abs(i)), 0.039, honey, 1.6, N=6)


def flake(b):
    b.ball((0, 0, 0), 0.375, honey, N=8)
    for j, (x, y, z) in enumerate(
        [
            (1, 0.1, 0.25),
            (-0.2, 0.95, 0.15),
            (-0.95, -0.2, 0.2),
            (0.3, -0.95, 0.1),
            (0.05, 0.15, 1),
            (0.45, 0.55, -0.7),
            (-0.5, -0.4, -0.8),
        ]
    ):
        if j == 5 and b.lod == 2:
            continue
        b.ball(
            V((x, y, z)).normalized() * 0.393, (0.323, 0.285, 0.341), [white, ivory, "ffefac"][j % 3], N=8
        )
    b.ball((0.215, 0.232, 0.37), (0.131, 0.095, 0.084), "c98123", N=7)


def hot(t):
    return {
        "Ear": pose(
            r=(0, 0.059 * sin(tau * t * 4), 0.093 * sin(tau * t)), s=(1, 1, 1 + 0.042 * sin(tau * t * 2))
        )
    }


def pop(t):
    k = ease(t * 2.2)
    return {
        "Ear": pose((0, 0, 0.328 * k), s=max(0.005, 1 - k)),
        "Husk": pose(s=(1 + 0.26 * k, 1 + 0.26 * k, 1 - 0.91 * ease(t))),
    }


build(
    "hot-buttered",
    {
        "HotEar": (cob, [("HotEar_Idle", 0.8, True, hot), ("HotEar_Pop", 0.4, False, pop)]),
        "ButterFlake": (flake, []),
    },
)
