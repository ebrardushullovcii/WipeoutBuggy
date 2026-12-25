import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *

"""The existing lounger and the existing rider stay separate from these rolls."""


def towel(b, color):
    b.lathe(
        (0, 0, 0),
        [(0.487, -0.51), (0.534, -0.49), (0.55, -0.445), (0.55, 0.445), (0.534, 0.49), (0.487, 0.51)],
        color,
        22,
    )
    for z in [-0.382, -0.132, 0.132, 0.382]:
        b.cyl((0, 0, z), 0.557, 0.104, ivory, N=22)
    b.box((-0.192, -0.531, 0), (0.15, 0.066, 0.96), color, 0.026, (0, 0, -0.346))
    for d in both:
        b.ring((0, 0, d * 0.476), 0.513, 0.032, ivory, N=22)
        if b.lod == 0:
            for i in range(9):
                with b.group(a=(0, 0, tau * i / 9)):
                    b.box((0, -0.503, 0.517 * d), (0.083, 0.026, 0.089), ivory, 0.009)
    # A stitched sun badge on the edge of the flap.
    if b.lod == 0:
        b.cyl((-0.179, -0.574, 0.247), 0.116, 0.027, ink, FRONT, N=14)
        b.cyl((-0.179, -0.591, 0.247), 0.081, 0.023, gold, FRONT, N=12)


build(
    "reserved",
    {
        "DeckRoll" + k: ((lambda b, h=h: towel(b, h)), [])
        for k, h in [("Coral", "fb4133"), ("Pool", "1477cb"), ("Berry", "f13475"), ("Sun", "ffad0f")]
    },
)
