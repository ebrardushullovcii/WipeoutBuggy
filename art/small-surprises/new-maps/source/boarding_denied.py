import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *

"""A portable oversize scanner. The race gate stays open during the joke."""


def scanner(b):
    for d in both:
        b.box((d * 1.99, 0, 2.26), (0.64, 1.69, 4.52), mint, 0.15)
        b.box((d * 1.99, -0.39, 0.38), (0.951, 1.691, 0.76), ink, 0.118)
        b.box((d * 1.99, -0.841, 2.251), (0.396, 0.084, 2.686), teal, 0.04)
        for j in range(6):
            b.box(
                (d * 1.99, -0.892, 1.159 + j * 0.43), (0.231, 0.053, 0.234), red, 0.021 if not b.lod else 0
            )
        if not b.lod:
            for j in range(5):
                b.box((d * 2.319, 0.006, 3.645 - j * 0.151), (0.063, 0.906, 0.073), ink, 0.016)
    b.box((0, 0, 4.55), (4.63, 1.75, 1.08), ivory, 0.21)
    b.box((0, -0.86, 4.54), (3.241, 0.143, 0.87), ink, 0.06)
    for i in [-1, 0, 1]:
        for d in both:
            b.box((i * 0.91, -0.97, 4.55), (0.13, 0.089, 0.8), red, 0.033, (0, d * 0.78, 0))
    b.box((0, 0, 5.18), (1.18, 0.61, 0.245), ink, 0.08)
    b.part("Beacon", (0, 0, 5.31))
    b.lathe((0, 0, 5.286), [(0.371, 0), (0.39, 0.13), (0.33, 0.291), (0.24, 0.331)], red, 16)
    b.box((0, -0.363, 5.413), (0.164, 0.059, 0.184), honey, 0.019)


def board(b, h):
    # Rounded rails, a thin T stringer and two wide bands of wax.
    b.ball((0, 0, 0), (3.71, 0.177, 0.49), h, (0, 0, 0), N=24)
    b.ball((0, -0.024, 0), (3.589, 0.166, 0.047), ivory, N=16)
    for d in both:
        for x, w, k in [(2.4, 0.132, 0.374), (2.66, 0.076, 0.34)]:
            b.ball((d * x, -0.034, 0), (w, 0.118, k), ivory, N=12)
        if b.lod < 2:
            b.ball((d * 1.937, -0.115, 0.196), (0.226, 0.042, 0.138), ink, N=10)
            b.ball((d * 1.937, -0.14, 0.197), (0.136, 0.031, 0.091), mint, N=9)


def turn(t):
    return {"Beacon": pose(r=(0, 0, 2 * pi * t))}


build(
    "boarding-denied",
    {
        "CarryOnGate": (scanner, [("Gate_Spin", 0.6, True, turn)]),
        **{
            "Jammed" + name: ((lambda b, h=h: board(b, h)), [])
            for name, h in [("Red", red), ("Blue", sea), ("Gold", gold)]
        },
    },
)
