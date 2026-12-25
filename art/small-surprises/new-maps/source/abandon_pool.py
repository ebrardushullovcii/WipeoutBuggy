import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *

"""Pool drill. One shared duckling mesh, one saluting captain."""


def duck(b, captain):
    b.ball((0, 0.05, 0.614), (0.777, 0.959, 0.612), gold, N=16)
    b.ball((0, 0.797, 0.803), (0.34, 0.506, 0.265), honey, (0.53, 0, 0))
    b.ring((0, 0.073, 0.394), 0.896, 0.218, "fd5423", N=26)
    for j in range(4):
        b.ring((0, 0.073, 0.394), 0.896, 0.228, ivory, N=9, lo=j * pi / 2 - 0.225, hi=j * pi / 2 + 0.225)
    if b.lod < 2:
        b.ring((0, 0.073, 0.426), 1.125, 0.019, ivory, N=30)
        for i in range(4):
            with b.group((0, 0.073, 0.394), (0, 0, pi / 4 + i * pi / 2)):
                b.ball((1.079, 0, 0.054), (0.069, 0.083, 0.087), orange, N=8)
    for d in both:
        b.part("WingL" if d < 0 else "WingR", (d * 0.604, -0.074, 0.73))
        b.ball((d * 0.632, 0.159, 0.807), (0.231, 0.536, 0.287), "ff9c16", (0.28, 0, 0))
        if b.lod < 2:
            for j in range(3):
                b.ball(
                    (d * 0.789, 0.236 + j * 0.05, 0.711 + j * 0.097),
                    (0.093, 0.293, 0.087),
                    honey,
                    (0.232, 0, 0),
                    N=9,
                )
    b.part("Bill", (0, -0.28, 1.071))
    b.ball((0, -0.396, 1.422), (0.646, 0.609, 0.637), gold, N=18)
    b.ball((0, -1.003, 1.277), (0.382, 0.391, 0.107), "af331c")
    b.ball((0, -1.019, 1.36), (0.396, 0.397, 0.126), orange, N=14)
    for d in both:
        b.ball((d * 0.368, -0.858, 1.572), (0.095, 0.108, 0.142), ink)
        if b.lod < 2:
            b.ball((d * 0.373, -0.944, 1.624), 0.032, white, N=8)
            b.ball((d * 0.454, -0.794, 1.375), (0.111, 0.073, 0.058), "fc7945", N=9)
            b.ball((d * 0.151, -1.186, 1.462), (0.041, 0.058, 0.016), "b64616", N=8)
    if captain:
        b.part("Cap", (0, -0.31, 1.913))
        with b.group((0, -0.36, 1.911), (0.012, 0.136, 0)):
            b.cyl((0, 0, 0.089), 0.514, 0.217, ink, N=22)
            b.ball((0, -0.371, 0.047), (0.496, 0.431, 0.068), ink, N=14)
            b.lathe(
                (0, 0, 0),
                [(0.501, 0.128), (0.651, 0.256), (0.664, 0.334), (0.528, 0.421), (0.26, 0.46)],
                ivory,
                20,
            )
            b.ring((0, 0, 0.152), 0.507, 0.021, honey, N=20)
            b.cyl((0, -0.647, 0.311), 0.166, 0.041, ink, FRONT, N=14)
            if b.lod < 2:
                b.ring((0, -0.676, 0.382), 0.037, 0.013, honey, FRONT, N=12)
                b.rod((0, -0.682, 0.362), (0, -0.682, 0.218), 0.014, honey)
                b.tube(
                    [
                        (-0.092, -0.68, 0.293),
                        (-0.055, -0.68, 0.241),
                        (0, -0.68, 0.221),
                        (0.055, -0.68, 0.241),
                        (0.092, -0.68, 0.293),
                    ],
                    0.015,
                    honey,
                    N=6,
                )
    else:
        for d in both:
            b.ball((0.054 * d, -0.29, 2.043), (0.061, 0.162, 0.068), honey, (0.38, 0, d * 0.23), N=9)


def drill(t):
    v = sin(t * tau)
    return {
        "root": pose((0, 0, 0.07 * abs(v)), (0, 0.079 * v, 0)),
        "WingL": pose(r=(0.19 * v, 0, 0)),
        "WingR": pose(r=(-0.19 * v, 0, 0)),
    }


def salute(t):
    v = sin(pi * t)
    return {
        "Cap": pose((0, 0, 0.196 * v), (0.42 * v, 0.32 * v, 0)),
        "WingR": pose(r=(1.38 * v, 0, -0.46 * v)),
        "Bill": pose(r=(0.2 * v, 0, 0)),
    }


def stray(t):
    return {**drill(t), "Bill": pose(r=(0, 0, 0.43 * sin(t * tau)))}


build(
    "abandon-pool",
    {
        "PoolCaptain": (
            lambda b: duck(b, True),
            [("Captain_Idle", 1.2, True, drill), ("Captain_Salute", 0.8, False, salute)],
        ),
        "PoolDuckling": (lambda b: duck(b, False), [("Duckling_Idle", 1, True, stray)]),
    },
)
