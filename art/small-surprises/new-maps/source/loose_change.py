import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *

"""Bindings snag on the chairlift footrest. Origin at the clasp."""


def catch(b):
    b.ring((0, 0, 0), 0.123, 0.049, gold, (0, pi / 2, 0), 16)
    b.box((0, -0.123, -0.071), (0.186, 0.13, 0.142), ink, 0.027)
    b.box((0, -0.197, -0.079), (0.112, 0.037, 0.077), red, 0.012)
    b.part("Bindings", (0, 0, -0.126))
    for d in both:
        with b.group((d * 0.172, 0, -0.197), (0, 0, 0.104 * d)):
            b.box((0, 0.029, 0), (0.168, 1.602, 0.091), red, 0.036)
            b.box((0, 0.004, -0.051), (0.139, 1.549, 0.024), ink)
            b.box((0, -0.131, 0.055), (0.095, 1.25, 0.021), ivory)
            b.tube(
                [(0, -0.714, 0), (0, -0.856, -0.044), (0, -0.962, -0.166), (0, -0.997, -0.24)],
                [0.069, 0.081, 0.079, 0.047],
                red,
            )
            b.box((0, 0.03, -0.124), (0.214, 0.398, 0.167), sea, 0.041)
            for i in both:
                b.box((0, i * 0.154, -0.175), (0.236, 0.073, 0.143), gold, 0.026 if not b.lod else 0)
                if not b.lod:
                    b.box((0, i * 0.154, -0.247), (0.118, 0.056, 0.048), ink, 0.011)
            b.box((0, 0.662, -0.066), (0.162, 0.075, 0.03), gold)
    b.box((0, 0, -0.159), (0.508, 0.177, 0.074), mint, 0.028)


def swing(t):
    return {"Bindings": pose(r=(0.137 * sin(tau * t), 0.077 * sin(tau * t), 0))}


def shake(t):
    q = sin(t * pi)
    return {"Bindings": pose(r=(0.33 * q * sin(4 * pi * t), 0, 0))}


build(
    "loose-change",
    {"LiftSnag": (catch, [("Snag_Idle", 1.2, True, swing), ("Snag_Shake", 0.6, False, shake)])},
)
