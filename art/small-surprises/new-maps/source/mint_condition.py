import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *

"""The moon supplies the teeth. Individual lengths pivot on their first end."""


def floss(b):
    b.box((0, 0, 1.13), (2.28, 0.985, 2.26), teal, 0.22)
    b.box((0, -0.051, 1.131), (2.19, 1.013, 2.136), mint, 0.215)
    b.cyl((0, -0.588, 1.08), 0.784, 0.11, ivory, FRONT, N=22)
    b.cyl((0, -0.655, 1.08), 0.598, 0.09, sea, FRONT, N=22)
    b.cyl((0, -0.716, 1.08), 0.481, 0.07, ice, FRONT, N=22)
    b.cyl((0, -0.771, 1.08), 0.219, 0.08, white, FRONT, N=16)
    b.cyl((0, -0.831, 1.08), 0.103, 0.059, teal, FRONT, N=12)
    b.cyl((0, 0.418, 2.158), 0.127, 1.88, ink, (0, pi / 2, 0))
    b.box((0.762, 0, 2.247), (0.341, 0.489, 0.179), ivory, 0.036)
    b.box((0.766, 0, 2.34), (0.189, 0.27, 0.082), ink, 0.028)
    b.part("Cover", (0, 0.42, 2.16))
    b.box((0, 0, 2.487), (2.324, 1.12, 0.532), mint, 0.178)
    b.box((0, -0.556, 2.349), (0.619, 0.166, 0.36), ivory, 0.064)
    if b.lod < 2:
        for i in (-1, 0, 1):
            b.box((i * 0.115, -0.648, 2.378), (0.043, 0.027, 0.151), teal)


def strand(b):
    b.rod((0, 0, 0), (1, 0, 0), 0.062, white, N=16)


def handle(b):
    b.lathe(
        (0, 0, 0),
        [(0.52, 0), (0.567, 0.151), (0.328, 0.34), (0.164, 0.52), (0.177, 1.316), (0.224, 1.702)],
        mint,
        16,
    )
    b.ring((0, 0, 1.819), 0.279, 0.126, ice, FRONT, 18)
    if b.lod < 2:
        for i in range(4):
            b.ring((0, 0, 0.618 + 0.131 * i), 0.173, 0.034, sea, N=14)


def open_lid(t):
    return {"Cover": pose(r=(-1.89 * ease(t), 0, 0))}


build(
    "mint-condition",
    {
        "MintBox": (floss, [("Mint_Open", 0.4, False, open_lid)]),
        "MintStrand": (strand, []),
        "MintPick": (handle, []),
    },
)
