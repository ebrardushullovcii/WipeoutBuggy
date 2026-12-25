"""Moon Beach • a cheese thief in a pressure suit."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *


def burrow(b):
    b.cyl((0, 0, 0.016), 1.31, 0.095, "9e4b24", t=0.96, N=32)
    b.cyl((0, 0, 0.071), 1.16, 0.034, "482632", N=32)
    b.ring((0, 0, 0.074), 1.24, 0.112, "eb942a", N=32)
    for i in range(7):
        with b.group(a=(0, 0, i * tau / 7)):
            b.ball((1.34, 0, 0.112), (0.16, 0.21, 0.105), honey, N=8)


def mouse(b):
    fur = "a89ac7"
    # A flight pack with twin tanks. The dark seat of the collar stays still.
    b.ball((0, 0.12, 0.64), (0.78, 0.72, 0.72), ivory, N=16)
    b.box((0, 0.73, 0.75), (1.15, 0.65, 1.14), sea, 0.15)
    for d in both:
        b.ball((d * 0.48, 0.91, 0.79), (0.23, 0.23, 0.52), white, N=10)
        b.cyl((d * 0.48, 0.91, 0.81), 0.234, 0.18, teal, N=10)
        b.ball((d * 0.695, -0.165, 0.68), (0.28, 0.53, 0.315), white, (0.15, 0, 0.24 * d), N=10)
    b.lathe((0, 0, 1.03), [(0.65, -0.21), (0.835, -0.125), (0.87, 0.025), (0.83, 0.16)], ink, N=20)
    b.ring((0, 0, 1.085), 0.818, 0.071, mint, N=22)
    b.part("Tail", (0.61, 0.41, 0.29))
    b.tube(
        [
            (0.54, 0.42, 0.31),
            (1, 0.68, 0.26),
            (1.39, 0.72, 0.31),
            (1.59, 0.69, 0.63),
            (1.59, 0.68, 1.02),
            (1.73, 0.62, 1.3),
            (1.93, 0.5, 1.3),
            (2, 0.48, 1.19),
        ],
        [0.09, 0.09, 0.08, 0.074, 0.07, 0.065, 0.055, 0.045],
        pink,
    )
    b.part("Helmet", (0, 0, 1.06))
    b.ball((0, 0.07, 1.94), (1.10, 1.01, 1.06), white, N=20)
    b.ball((0, -0.19, 1.91), (1, 0.94, 0.93), "14385b", N=18)
    b.ball((0, -0.68, 1.79), (0.80, 0.66, 0.71), fur, N=18)
    # Wide ear cups, inset pink shells and a pair of little pressure gauges.
    for d in both:
        b.ball((d * 0.82, -0.35, 2.48), (0.59, 0.31, 0.59), ink, N=14)
        b.ball((d * 0.83, -0.46, 2.49), (0.551, 0.27, 0.55), fur, N=14)
        b.ball((d * 0.84, -0.669, 2.5), (0.406, 0.113, 0.404), pink, N=14)
        b.ball((d * 0.22, -1.27, 1.56), (0.33, 0.26, 0.24), ivory)
        b.box((d * 0.098, -1.483, 1.35), (0.178, 0.12, 0.29), white, 0.039)
        if b.lod < 2:
            for j in (-1, 1):
                b.rod((d * 0.34, -1.44, 1.59), (d * 0.91, -1.53, 1.58 + 0.14 * j), 0.021, ink, 0.62, N=6)
            b.ball((d * 0.48, -1.21, 1.77), (0.112, 0.055, 0.054), blush)
            b.cyl((d * 1.016, 0.04, 1.76), 0.28, 0.18, sea, (0, pi / 2, 0), N=12)
            b.cyl((d * 1.117, 0.04, 1.76), 0.193, 0.04, mint, (0, pi / 2, 0), N=10)
            b.cyl((d * 1.142, 0.04, 1.76), 0.11, 0.03, white, (0, pi / 2, 0), N=10)
    b.eyes(0, -1.28, 1.985, 1.16)
    b.ball((0, -1.51, 1.69), (0.188, 0.149, 0.137), "f34b74")
    b.rod((0.39, 0, 2.77), (0.68, 0, 3.38), 0.037, ink)
    b.ball((0.68, 0, 3.38), 0.127, red, N=10)
    if b.lod == 0:
        b.ball((0.65, -0.11, 3.42), 0.033, ivory, N=7)
        for i in (-1, 0, 1):
            b.box((0.17 * i, 1.065, 1.96), (0.088, 0.05, 0.32), teal, 0.016)
        b.ring((0, 0.91, 2.33), 0.218, 0.035, orange, FRONT, 14)
    b.part("Supper", (0, -0.61, 0.72))
    with b.group((0, -1, 0.681), (0.08, -0.17, -0.16)):
        b.add(
            [
                (-0.76, -0.38, -0.42),
                (0.75, -0.38, -0.42),
                (0.55, 0.48, -0.42),
                (-0.76, -0.38, -0.18),
                (0.75, -0.38, 0.46),
                (0.55, 0.48, 0.46),
            ],
            [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)],
            gold,
            False,
        )
        for x, z, r in [(-0.27, -0.2, 0.10), (0.327, -0.15, 0.14), (0.57, 0.17, 0.08)]:
            b.cyl((x, -0.388, z), r, 0.026, "cc6716", FRONT, N=10)
        for d in both:
            b.ball((d * 0.745, -0.125, -0.14), (0.205, 0.29, 0.215), white)
            if b.lod < 2:
                b.ball((d * 0.698, -0.305, 0), (0.12, 0.19, 0.117), ivory, N=8)
                b.rod((d * 0.756, 0.023, -0.12), (d * 0.75, 0.19, -0.09), 0.213, teal, N=12)


def nibble(t):
    bite = sin(4 * pi * t)
    return {
        "Helmet": pose((0, 0, 0.052 * bite), (-0.069 * bite, 0.061 * sin(tau * t), 0.075 * sin(tau * t))),
        "Supper": pose((0, 0, 0.078 * bite), (-0.083 * bite, 0, 0)),
        "Tail": pose(r=(0, 0.21 * sin(tau * t), 0.105 * sin(tau * t))),
    }


def bonk(t):
    j = sin(pi * min(1, t * 2))
    d = ease((t - 0.27) / 0.73)
    return {
        "root": pose((0, 0, 0.14 * j - 3.73 * d)),
        "Helmet": pose(
            (0, 0, -0.17 * j), (0.28 * j, 0.17 * j, 0), (1 + 0.08 * j, 1 + 0.08 * j, 1 - 0.19 * j)
        ),
        "Supper": pose((0, -0.17 * j, 0.21 * j), (0, -0.51 * j, 0)),
        "Tail": pose(r=(0, -0.36 * j, 0)),
    }


build(
    "crater-mice",
    {
        "CraterMouse": (mouse, [("Mouse_Idle", 1.6, True, nibble), ("Mouse_Bonk", 0.6, False, bonk)]),
        "MouseBurrow": (burrow, []),
    },
)
