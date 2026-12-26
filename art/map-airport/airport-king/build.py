"""King Kelvin in the security line. The gate beeps, so he takes off his crown, then his cape, then another crown. There is one more, and that one stays on.

  blender -b --factory-startup -P art/map-airport/airport-king/build.py

Writes airport-king.blend, .glb and the one picture that all of it shares. Metres, Z up, front is -Y, 30 pictures a second.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "small-surprises" / "new-maps" / "source"))
import workshop
from workshop import *

workshop.HOME = HERE.parent
skin, robe, foam, steel, violet, cream = "e8925a", "c3182c", "f4f8ff", "9fb2bd", "7a4fa3", "fff2da"
TRAY = V((-2.35, -0.35, 1.15))


def crown(b, z, r, h, spikes):
    """Little golden surfboards all around, like his real one."""
    b.lathe((0, 0, z), [(r * 0.94, 0), (r * 1.04, 0.03), (r * 1.04, h * 0.3), (r * 0.94, h * 0.34), (r * 0.86, h * 0.3), (r * 0.86, 0)], gold, 20)
    for i in range(spikes):
        a = tau * i / spikes - pi / 2
        tall = h * (0.95 if i == 0 else 0.62)
        b.ball((r * 0.97 * cos(a), r * 0.97 * sin(a), z + h * 0.28 + tall * 0.42), (r * 0.2, 0.05, tall * 0.55), gold, (0, 0, a + pi / 2), N=10)
        b.ball((r * 1.05 * cos(a), r * 1.05 * sin(a), z + h * 0.16), r * 0.09, red if i % 2 else mint, N=8)


def king(b):
    # Legs in long stockings, and what a king wears underneath
    for i in both:
        b.rod((i * 0.38, 0, 0.95), (i * 0.36, 0, 0.16), 0.17, foam, 0.8, N=12)
        b.ball((i * 0.36, -0.14, 0.12), (0.2, 0.36, 0.13), violet, N=12)
        b.box((i * 0.36, -0.43, 0.17), (0.16, 0.06, 0.13), gold, 0.02)
    b.lathe((0, 0, 0), [(0.3, 0.78), (0.7, 0.85), (0.84, 1.1), (0.86, 1.35), (0.84, 1.42)], teal, 24)
    for k in range(9):
        a = tau * k / 9
        b.ball((0.83 * cos(a), 0.83 * sin(a), 1.12 + 0.12 * (k % 2)), 0.1, honey, N=8)
    b.lathe((0, 0, 0), [(0.82, 1.4), (0.92, 1.65), (0.9, 1.95), (0.78, 2.3), (0.6, 2.62), (0.3, 2.78)], skin, 24)
    for x, z in ((-0.12, 2.35), (0.1, 2.42), (0.02, 2.24)):  # three hairs
        b.rod((x, -0.7, z), (x * 1.6, -0.86, z - 0.09), 0.012, ink, N=5)
    b.ball((0, -0.915, 1.7), (0.06, 0.03, 0.07), "a85a30", N=8)
    b.part("Head", (0, 0, 2.72))
    b.ball((0, 0, 3.1), (0.5, 0.48, 0.56), skin, N=22)
    b.ball((0, -0.52, 3.07), (0.13, 0.2, 0.12), "d9774a", N=12)
    b.ball((0, -0.43, 2.86), (0.2, 0.09, 0.055), rose, N=12)
    for i in both:
        b.ball((i * 0.19, -0.41, 3.23), (0.12, 0.08, 0.14), white, N=12)
        b.ball((i * 0.18, -0.48, 3.21), (0.05, 0.03, 0.07), ink, N=9)
        b.ball((i * 0.19, -0.42, 3.31), (0.14, 0.1, 0.07), "6fc6d8", (0, i * 0.2, 0), N=10)
        b.ball((i * 0.2, -0.43, 3.43), (0.17, 0.07, 0.05), foam, (0, i * -0.3, 0), N=9)
        b.ball((i * 0.3, -0.38, 2.98), (0.1, 0.05, 0.07), blush, N=9)
        # The wig: rolls of sea foam on both sides
        for j, (x, z, r) in enumerate(((0.48, 3.42, 0.2), (0.57, 3.12, 0.21), (0.62, 2.82, 0.2), (0.58, 2.54, 0.17))):
            b.cyl((i * x, -0.02, z), r, 0.42, foam, FRONT, N=14)
            b.ring((i * x, -0.24, z), r * 0.55, 0.035, "c9d8ea", FRONT, N=12)
    b.ball((0, 0.12, 3.35), (0.56, 0.48, 0.42), foam, N=18)
    b.ball((0, 0.4, 2.85), (0.4, 0.2, 0.5), foam, N=14)
    # The last one. He was born with it.
    crown(b, 3.7, 0.24, 0.34, 5)
    b.part("Crown_2", (0, 0, 3.72))
    crown(b, 3.66, 0.36, 0.62, 7)
    b.part("Crown_1", (0, 0, 3.66))
    crown(b, 3.58, 0.52, 1.0, 9)
    b.part("Cape", (0, 0.2, 2.6))
    b.lathe((0, 0.02, 0), [(1.24, 0.34), (1.23, 0.6), (1.16, 1.5), (1.1, 1.95), (0.95, 2.3), (0.66, 2.64), (0.54, 2.7), (0.58, 2.6), (0.88, 2.28), (1.04, 1.95), (1.1, 1.5), (1.17, 0.6), (1.18, 0.34)], robe, 26)
    for k in range(16):
        a = tau * k / 16
        b.ball((1.22 * cos(a), 0.02 + 1.22 * sin(a), 0.34), (0.22, 0.2, 0.15), foam, N=9)
    for k in range(12):
        a = tau * k / 12
        b.ball((0.6 * cos(a), 0.02 + 0.6 * sin(a), 2.66), (0.19, 0.18, 0.13), foam, N=9)
    for k in range(7):
        z = 0.62 + 0.31 * k
        y = 0.02 - float(np.interp(z, [0.34, 0.6, 1.5, 1.95, 2.3, 2.64], [1.24, 1.23, 1.16, 1.1, 0.95, 0.66]))
        b.ball((0, y, z), (0.16, 0.1, 0.17), foam, N=9)
        b.ball((0.05 * (-1) ** k, y - 0.09, z), (0.025, 0.02, 0.06), ink, N=6)
    b.cyl((0, -0.6, 2.62), 0.15, 0.08, gold, FRONT, N=14)
    b.ball((0, -0.65, 2.62), (0.1, 0.05, 0.1), mint, N=10)
    for i, name in ((-1, "Arm_L"), (1, "Arm_R")):
        b.part(name, (i * 0.72, 0, 2.36))
        b.rod((i * 0.72, 0, 2.36), (i * 1.12, -0.1, 1.86), 0.19, skin, 0.85, N=12)
        b.rod((i * 1.12, -0.1, 1.86), (i * 1.1, -0.52, 1.6), 0.155, skin, 0.8, N=12)
        b.ball((i * 1.12, -0.1, 1.86), 0.17, skin, N=10)
        b.ball((i * 1.09, -0.62, 1.55), (0.17, 0.17, 0.14), skin, N=12)
        for j in (-1, 0, 1):
            b.ball((i * 1.09 + j * 0.1, -0.76, 1.53), (0.055, 0.12, 0.055), skin, N=8)
        b.ring((i * 1.1, -0.45, 1.63), 0.16, 0.05, foam, FRONT, N=12)


def gate(b):
    """It has never let anybody through, and the tray beside it has seen things."""
    for x in both:
        b.box((x * 1.75, 0, 2.3), (0.4, 1.0, 4.6), cream, 0.1)
        b.box((x * 1.75, 0, 0.18), (0.62, 1.25, 0.36), teal, 0.08)
        for z in (1.2, 2.2, 3.2):
            b.box((x * 1.53, 0, z), (0.06, 0.62, 0.5), mint, 0.03)
    b.box((0, 0, 4.85), (4.1, 1.05, 0.7), orange, 0.14)
    for side in both:
        b.cyl((0, side * 0.55, 4.85), 0.26, 0.1, cream, FRONT, N=16)
        # A crossed-out crown
        for x in (-0.1, 0, 0.1):
            b.lathe((x, side * 0.61, 4.78), [(0.055, 0), (0.01, 0.2)], gold, 6)
        b.box((0, side * 0.63, 4.85), (0.5, 0.04, 0.06), red, 0.01, (0, 0.8, 0))
        for x in both:
            b.cyl((x * 1.3, side * 0.55, 4.85), 0.17, 0.08, ink, FRONT, N=12)
            b.ball((x * 1.3, side * 0.6, 4.85), (0.12, 0.05, 0.12), "ffe39a", N=10)


def table(b):
    """Rollers, a tray, and a rubber duck that somebody had to leave here."""
    b.box((0, 0, 0.72), (1.5, 2.6, 0.2), steel, 0.05)
    for k in range(7):
        b.cyl((0, -1.08 + 0.36 * k, 0.86), 0.08, 1.3, "5a6577", (0, pi / 2, 0), N=8)
    for x in both:
        for y in both:
            b.cyl((x * 0.62, y * 1.1, 0.32), 0.07, 0.64, ink, N=8)
    b.box((0, 0, 0.98), (1.35, 1.7, 0.08), sea, 0.03)
    for x in both:
        b.box((x * 0.66, 0, 1.08), (0.08, 1.7, 0.26), sea, 0.03)
    for y in both:
        b.box((0, y * 0.84, 1.08), (1.35, 0.08, 0.26), sea, 0.03)
    b.ball((0.35, 1.12, 1.05), (0.15, 0.2, 0.13), honey, N=10)
    b.ball((0.35, 1.0, 1.24), 0.11, honey, N=10)
    b.ball((0.35, 0.88, 1.23), (0.06, 0.07, 0.03), orange, N=8)


def fly(t, a, name, z0, home):
    """Up off him, over to the tray in an arc, and at the end back again, one after the other."""
    k = ease((t - a) / 0.09); back = ease((t - home) / 0.05); k = k * (1 - back)
    spin = {"Crown_1": (0.35, 0, 0.8), "Crown_2": (-0.3, 0.2, 0.5), "Cape": (0, 0, 0.3)}[name]
    to = {"Crown_1": V((TRAY.x, TRAY.y - 0.45, TRAY.z + 0.05 - z0 + 0.1)), "Crown_2": V((TRAY.x, TRAY.y + 0.35, TRAY.z + 0.05 - z0 + 0.05)), "Cape": V((TRAY.x, TRAY.y, TRAY.z - 0.05 - z0))}[name]
    up = sin(pi * k) * 1.0
    s = 1
    if name == "Cape":  # folded, roughly
        s = (1 - 0.45 * k, 1 - 0.4 * k, 1 - 0.86 * k)
        to = V((TRAY.x, TRAY.y - 0.1, TRAY.z + 0.32 - z0))
    return pose((to.x * k, to.y * k, to.z * k + up), tuple(r * k for r in spin), s)


def line(t):
    out = {"root": pose((0, 0, 0.02 * abs(sin(tau * 6 * t))))}
    out["Crown_1"] = fly(t, 0.12, "Crown_1", 3.66, 0.955)
    out["Cape"] = fly(t, 0.33, "Cape", 2.6, 0.9)
    out["Crown_2"] = fly(t, 0.54, "Crown_2", 3.72, 0.93)
    # Hands go up before each thing comes off, and at the end they hold on to the last crown.
    up = max(ease((t - a + 0.07) / 0.05) * (1 - ease((t - a - 0.03) / 0.06)) for a in (0.12, 0.33, 0.54))
    hold = ease((t - 0.69) / 0.04) * (1 - ease((t - 0.86) / 0.05))
    for i, n in ((-1, "Arm_L"), (1, "Arm_R")):
        q = max(up * (0.8 if t < 0.25 or t > 0.45 else 0.35), hold)
        out[n] = pose((-i * 0.12 * q, 0, 0.1 * q), (-2.35 * q, 0, -i * 0.42 * q + 0.03 * sin(tau * 4 * t)))
    no = sum(ease((t - a) / 0.02) * (1 - ease((t - a - 0.07) / 0.02)) * sin((t - a) * 150) for a in (0.02, 0.24, 0.45, 0.72))
    out["Head"] = pose((0, 0, 0), (0.12 * hold, 0, 0.42 * no))
    return out


def bonk(t):
    """Somebody drove into the line. He goes over backward and gets up as if nothing had happened."""
    down = ease(t / 0.16) * (1 - ease((t - 0.62) / 0.3)); hop = sin(pi * clamp(t / 0.3))
    out = {"root": pose((0, 1.2 * down, 0.35 * down + 0.5 * hop), (-1.45 * down, 0, 0.12 * sin(tau * 2 * t) * down))}
    for i, n in ((-1, "Arm_L"), (1, "Arm_R")):
        out[n] = pose(r=(-1.6 * down + 0.4 * sin(tau * 5 * t) * down, 0, 0))
    toss = sin(pi * clamp(t / 0.62))
    out["Crown_1"] = pose((0.2 * toss, 0, 2.3 * toss), (0, 5 * ease(t / 0.62) if t < 0.62 else 0, 0)); out["Crown_2"] = pose((0, 0, 1.2 * toss))
    out["Cape"] = pose((0, 0, 0)); out["Head"] = pose(r=(0.5 * down, 0, 0))
    return out


build(
    "airport-king",
    {"King": (king, [("King_Line", 14, True, line), ("King_Bonk", 1.8, False, bonk)]), "Security_Gate": (gate, []), "Security_Table": (table, [])},
    levels=1,  # the import makes the lighter versions
)
