"""What the airport's trick and its animals show: suitcases, the belts' arrows and buttons, frequent flyer pigeons and runway moles.

  blender -b --factory-startup -P art/map-airport/airport-pieces/build.py

Writes airport-pieces.blend, .glb and the one picture that all of them share. Metres, Z up, front is -Y, 30 pictures a second.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "small-surprises" / "new-maps" / "source"))
import workshop
from workshop import *

workshop.HOME = HERE.parent
leather, brass, cream, steel, tyre = "a8552b", "e8b23a", "fff2da", "9fb2bd", "343845"
violet, green, slate, soil = "7a4fa3", "2f9c6a", "8698b4", "7a4a2b"


# ---- Suitcases, 2.1 x 0.8 x 1.4 m. The middle is their own middle, because they tumble around it.
def wheels(b, colour=tyre):
    for x in both:
        for y in both:
            b.cyl((x * 0.8, y * 0.24, -0.72), 0.11, 0.14, colour, (0, pi / 2, 0), N=10)


def grip(b, h, w=0.34, up=0.2):
    b.tube([(-w, 0, 0.6), (-w, 0, 0.66 + up * 0.6), (-w * 0.7, 0, 0.66 + up), (w * 0.7, 0, 0.66 + up), (w, 0, 0.66 + up * 0.6), (w, 0, 0.6)], 0.062, h, N=8)


def sticker(b, x, z, r, h, side=-1, inner=None):
    b.cyl((x, side * 0.395, z), r, 0.05, h, FRONT, N=14)
    if inner:
        b.cyl((x, side * 0.415, z), r * 0.6, 0.05, inner, FRONT, N=10)


def hard_shell(b):
    """Ribbed, with a palm island and a target on it, and a baggage tag."""
    b.box((0, 0, 0), (2.06, 0.72, 1.3), red, 0.17)
    b.box((0, 0, 0), (2.11, 0.09, 1.35), dark, 0.04)
    for x in (-0.78, -0.39, 0, 0.39, 0.78):
        for y in both:
            b.box((x, y * 0.36, 0), (0.13, 0.09, 1.06), "c4222c", 0.04)
    for y in both:
        sticker(b, y * 0.52, 0.2, 0.25, cream, y, teal)
        sticker(b, -y * 0.5, -0.24, 0.2, gold, y, orange)
    grip(b, dark)
    wheels(b)
    b.box((0.47, -0.12, 0.62), (0.26, 0.06, 0.42), cream, 0.02, (0.35, 0.3, 0))


def trunk(b):
    """The old kind, with belts around it and brass corners."""
    b.box((0, 0, 0), (2.06, 0.74, 1.3), sea, 0.07)
    b.box((0, 0, 0.22), (2.1, 0.78, 0.06), dark, 0.02)
    for x in (-0.55, 0.55):
        b.box((x, 0, 0), (0.17, 0.82, 1.38), leather, 0.05)
        b.box((x, -0.43, 0.12), (0.27, 0.07, 0.25), brass, 0.03)
    for x in both:
        for y in both:
            for z in both:
                b.box((x * 0.95, y * 0.29, z * 0.57), (0.26, 0.26, 0.26), brass, 0.09)
    b.box((0, -0.4, 0.2), (0.22, 0.09, 0.27), brass, 0.04)
    grip(b, leather)


def beach_bag(b):
    """Green and overfull. A swimming ring and a flipper look out."""
    b.ball((0, 0, -0.06), (1.03, 0.41, 0.64), green, N=20)
    b.box((0, 0, 0.42), (1.46, 0.22, 0.14), dark, 0.05)
    for x in (-0.5, 0.5):
        b.ring((x, 0, -0.06), 0.63, 0.055, cream, (0, pi / 2, 0), N=20)
    b.ring((-0.42, 0, 0.5), 0.27, 0.12, pink, (pi / 2 + 0.2, 0, 0), N=16)
    b.box((0.5, 0.02, 0.58), (0.3, 0.07, 0.52), gold, 0.03, (0.12, 0.35, 0))
    b.box((0.61, 0.02, 0.84), (0.46, 0.08, 0.13), gold, 0.03, (0.12, 0.35, 0))
    sticker(b, 0, -0.08, 0.2, cream, -1, red)


def burst(b):
    """Closed by sitting on it. Socks and a striped tie hang out."""
    b.box((0, 0, -0.33), (2.06, 0.78, 0.62), gold, 0.14)
    b.box((0, 0.02, 0.37), (2.04, 0.76, 0.52), gold, 0.14, (0.09, 0.05, 0))
    b.ball((0, -0.03, 0.03), (0.95, 0.37, 0.17), cream, N=18)
    for x, h, r in ((-0.72, pink, 0.24), (-0.32, mint, -0.12), (0.3, red, 0.1), (0.7, violet, -0.25)):
        b.box((x, -0.42, -0.13), (0.19, 0.07, 0.42), h, 0.03, (0, r, 0))
        b.ball((x - r * 0.75 + 0.03, -0.47, -0.34), (0.16, 0.12, 0.09), h, N=9)
    for x in both:
        b.box((x * 0.5, -0.4, 0.34), (0.16, 0.08, 0.2), dark, 0.03)
    grip(b, dark, up=0.24)
    wheels(b, orange)


def roped(b):
    """Tied up with a rope, with a snorkel and goggles on top of it."""
    b.box((0, 0, 0), (2.06, 0.74, 1.32), violet, 0.07)
    for x in (-0.42, 0.42):
        b.box((x, 0, 0), (0.1, 0.8, 1.38), "e9cf96", 0.04)
    b.box((0, 0, 0.05), (2.12, 0.8, 0.1), "e9cf96", 0.04)
    for x in both:
        b.ball((x * 0.42, -0.42, 0.05), 0.12, "e9cf96", N=9)
        b.ring((x * 0.22, -0.02, 0.76), 0.15, 0.05, orange, (pi / 2 - 0.3, 0, 0), N=12)
        b.cyl((x * 0.22, -0.02, 0.76), 0.13, 0.05, ice, (pi / 2 - 0.3, 0, 0), N=10)
    b.tube([(0.72, 0, 0.5), (0.74, 0, 0.95), (0.7, 0, 1.12)], 0.07, mint, N=8)
    b.cyl((0.69, 0, 1.16), 0.085, 0.14, red, N=9)
    sticker(b, 0, -0.32, 0.18, gold, -1, violet)
    sticker(b, 0.72, -0.36, 0.16, mint)


# ---- The belts. The arrow points along -Y and lies on the ground, like the old bars.
def arrow(top, edge):
    """One bent bar, light around the edge, so it can be read on the dark belt from the driver's seat."""
    def draw(b):
        for grow, lo, hi, h in ((0.17, -0.03, 0.05, edge), (0, 0.03, 0.1, top)):
            w, thick, bend = 2.9 + grow, 1.05, 0.72  # half as wide, how thick along the belt, how steep
            tip = -1.35 - grow * 1.35; back = tip + thick + grow * 2.7
            ring = [(0, tip), (w, tip + w * bend), (w, back + w * bend), (0, back), (-w, back + w * bend), (-w, tip + w * bend)]
            b.bands([[(x, y, z) for x, y in ring] for z in (lo, hi)], h, smooth=False)
    return draw


def button_base(b):
    """6.8 m across, like the place that counts. Yellow and dark like everything at an airport that you shouldn't touch."""
    b.lathe((0, 0, 0), [(3.4, -0.3), (3.4, 0.05), (3.22, 0.2), (2.85, 0.22), (2.72, 0.12)], tyre, 48)
    for i in range(16):
        a = tau * i / 16
        with b.group((0, 0, 0.06), (0, 0, a)):
            b.box((3.07, 0, 0.12), (0.5, 0.62, 0.09), gold, 0.03)


def button_cap(top, sign):
    """Two arrows that go round each other: turn it around."""
    def draw(b):
        b.lathe((0, 0, 0), [(2.6, -0.3), (2.62, 0.2), (2.5, 0.36), (2.1, 0.46), (1.1, 0.53), (0, 0.55)], top, 44)
        for k in (0, pi):
            with b.group((0, 0, 0.475), (0, 0, k)):
                b.ring((0, 0, 0), 1.35, 0.13, sign, N=30, lo=0.35, hi=2.55)
                tip, away = 2.72, 1.35
                with b.group((away * cos(tip), away * sin(tip), 0.02), (0, 0, tip + pi / 2)):
                    b.bands([[(-0.12, -0.45, z), (-0.12, 0.45, z), (0.62, 0, z)][::-1] for z in (-0.12, 0.13)], sign, smooth=False)
    return draw


# ---- Pigeons with a neck pillow, a sleep mask and hand luggage
def pigeon(b):
    b.ball((0, 0.1, 0.68), (0.36, 0.56, 0.36), slate, (-0.16, 0, 0), N=18)
    b.ball((0, -0.22, 0.78), (0.3, 0.32, 0.31), "5f9f93", N=14)
    b.box((0, 0.72, 0.72), (0.38, 0.5, 0.08), "56678a", 0.03, (-0.15, 0, 0))
    b.ring((0, -0.34, 1.02), 0.21, 0.125, red, (0.25, 0, 0), N=20, lo=-1.1, hi=pi + 1.1)
    for i in both:
        b.ball((i * 0.13, -0.49, 0.99), 0.125, red, N=10)
    for i in both:
        b.part("Leg_L" if i < 0 else "Leg_R", (i * 0.15, 0.08, 0.42))
        b.rod((i * 0.15, 0.08, 0.44), (i * 0.15, 0.05, 0.06), 0.045, orange)
        b.ball((i * 0.15, -0.06, 0.045), (0.11, 0.2, 0.045), orange, N=9)
    b.part("Head", (0, -0.34, 1.05))
    b.ball((0, -0.36, 1.32), (0.25, 0.26, 0.27), slate, N=16)
    b.rod((0, -0.58, 1.3), (0, -0.83, 1.23), 0.085, "f0a04b", 0.35)
    b.ball((0, -0.6, 1.36), (0.09, 0.07, 0.05), cream, N=9)
    for i in both:
        b.ball((i * 0.17, -0.52, 1.38), (0.075, 0.075, 0.105), white, N=11)
        b.ball((i * 0.18, -0.585, 1.375), (0.035, 0.03, 0.055), ink, N=9)
        b.ball((i * 0.175, -0.525, 1.45), (0.09, 0.09, 0.055), slate, N=9)  # tired
    b.ring((0, -0.36, 1.49), 0.21, 0.035, ink, (-0.2, 0, 0), N=16)
    for i in both:
        b.ball((i * 0.1, -0.56, 1.545), (0.115, 0.045, 0.08), mint, (0.25, 0, 0), N=10)
    for i in both:
        b.part("Fold_L" if i < 0 else "Fold_R", (i * 0.33, -0.1, 0.85))
        b.ball((i * 0.35, 0.16, 0.74), (0.09, 0.47, 0.25), "a5b4cb", (-0.2, 0, 0), N=13)
        b.ball((i * 0.375, 0.4, 0.68), (0.07, 0.3, 0.13), "56678a", (-0.2, 0, 0), N=11)
        b.part("Wing_L" if i < 0 else "Wing_R", (i * 0.28, 0, 0.88))
        b.ball((i * 0.7, 0.04, 0.9), (0.5, 0.28, 0.06), "a5b4cb", N=14)
        for j in range(3):
            b.ball((i * (0.93 + 0.13 * j), 0.18 - j * 0.09, 0.89), (0.28, 0.14, 0.045), "56678a", (0, 0, -i * 0.35), N=9)
    b.part("Case", (0.2, 0.55, 0.95))
    b.rod((0.32, 0.5, 0.92), (0.32, 0.98, 0.58), 0.025, steel, N=6)
    b.box((0.32, 1.08, 0.36), (0.6, 0.34, 0.58), teal, 0.07, (-0.35, 0, 0))
    b.box((0.32, 1.08, 0.36), (0.63, 0.07, 0.61), ink, 0.02, (-0.35, 0, 0))
    b.cyl((0.2, 0.9, 0.42), 0.1, 0.03, gold, (pi / 2 - 0.35, 0, 0), N=9)
    for i in both:
        b.cyl((0.32 + i * 0.2, 1.17, 0.08), 0.075, 0.06, tyre, (0, pi / 2, 0), N=9)


HIDDEN = 0.001
closed = {"Wing_L": pose(s=HIDDEN), "Wing_R": pose(s=HIDDEN)}


def stroll(t):
    s = sin(tau * t)
    return {**closed, "Leg_L": pose(r=(0.6 * s, 0, 0)), "Leg_R": pose(r=(-0.6 * s, 0, 0)), "Head": pose((0, 0.09 * sin(2 * tau * t), 0)), "root": pose((0, 0, 0.02 * abs(s)), (0, 0.05 * s, 0)), "Case": pose(r=(0, 0.05 * sin(2 * tau * t), 0))}


def dawdle(t):
    """Nods off, wakes up, looks around."""
    nod = ease(t / 0.4) * (1 - ease((t - 0.44) / 0.05)); look = ease((t - 0.55) / 0.06) * (1 - ease((t - 0.7) / 0.06)); other = ease((t - 0.76) / 0.06) * (1 - ease((t - 0.92) / 0.06))
    return {**closed, "Head": pose((0, -0.03 * nod, -0.1 * nod), (0.6 * nod, 0, 0.8 * look - 0.8 * other)), "root": pose((0, 0, 0.01 * sin(tau * 3 * t)))}


def flutter(t):
    s = sin(tau * t)
    out = {"root": pose((0, 0, -0.08 * s), (0.2, 0, 0)), "Head": pose(r=(-0.15, 0, 0)), "Leg_L": pose(r=(0.9, 0, 0)), "Leg_R": pose(r=(0.9, 0, 0)), "Case": pose(r=(-0.6 + 0.2 * s, 0.25 * s, 0)), "Fold_L": pose(s=HIDDEN), "Fold_R": pose(s=HIDDEN)}
    for i, n in ((-1, "Wing_L"), (1, "Wing_R")):
        out[n] = pose(r=(0, -i * (0.15 + 0.85 * s), 0))
    return out


# ---- Moles of the ground crew, on a break that never ends. They come out of a hill of earth and duck when the car is near.
def mole(b):
    b.lathe((0, 0, 0), [(0.36, -0.75), (0.5, -0.4), (0.54, 0.2), (0.5, 0.6), (0.36, 0.95), (0.2, 1.1)], "5b4663", 20)
    b.lathe((0, 0, 0), [(0.55, -0.1), (0.585, 0.2), (0.545, 0.58), (0.45, 0.76), (0.42, 0.74), (0.5, 0.55), (0.54, 0.2), (0.5, -0.1)], "e6f04a", 20)
    b.lathe((0, 0, 0), [(0.592, 0.14), (0.594, 0.27), (0.57, 0.27), (0.568, 0.14)], cream, 20)
    for i in both:
        b.box((i * 0.2, -0.5, 0.52), (0.11, 0.05, 0.4), orange, 0.02, (-0.22, 0, 0))
    b.part("Head", (0, -0.05, 0.92))
    b.ball((0, -0.08, 1.17), (0.42, 0.43, 0.4), "5b4663", N=18)
    b.ball((0, -0.45, 1.08), (0.22, 0.26, 0.17), "8a6d8f", N=14)
    b.ball((0, -0.71, 1.13), (0.105, 0.09, 0.085), pink, N=12)
    for i in both:
        b.ball((i * 0.07, -0.56, 0.93), (0.055, 0.03, 0.075), white, N=8)
        for j in both:
            b.rod((i * 0.13, -0.6, 1.08), (i * 0.4, -0.62, 1.08 + j * 0.05), 0.011, ink, N=5)
        b.ring((i * 0.17, -0.45, 1.3), 0.115, 0.028, gold, FRONT, N=14)
        b.ball((i * 0.17, -0.44, 1.3), (0.1, 0.04, 0.1), white, N=11)
        b.ball((i * 0.155, -0.475, 1.295), (0.04, 0.025, 0.05), ink, N=8)
        b.cyl((i * 0.41, -0.05, 1.2), 0.19, 0.16, red, (0, pi / 2, 0), N=14)
        b.cyl((i * 0.49, -0.05, 1.2), 0.11, 0.06, ink, (0, pi / 2, 0), N=10)
    b.tube([(-0.42, -0.05, 1.3), (-0.4, -0.05, 1.5), (-0.24, -0.05, 1.63), (0, -0.05, 1.67), (0.24, -0.05, 1.63), (0.4, -0.05, 1.5), (0.42, -0.05, 1.3)], 0.045, ink, N=8)
    for i, name in ((-1, "Arm_L"), (1, "Arm_R")):
        b.part(name, (i * 0.44, -0.05, 0.62))
        b.rod((i * 0.42, -0.05, 0.62), (i * 0.56, -0.42, 0.42), 0.12, "5b4663", 0.85)
        b.ball((i * 0.55, -0.5, 0.42), (0.18, 0.17, 0.12), pink, N=12)
        for j in (-1, 0, 1):
            b.ball((i * 0.55 + j * 0.1, -0.64, 0.42), (0.05, 0.11, 0.045), pink, N=8)
    # The mug belongs to the right hand
    b.cyl((0.55, -0.62, 0.58), 0.13, 0.27, teal, N=14)
    b.cyl((0.55, -0.62, 0.7), 0.105, 0.05, "5a2f18", N=12)
    b.ring((0.7, -0.62, 0.58), 0.075, 0.024, teal, FRONT, N=12)


def mole_hill(b):
    b.lathe((0, 0, 0), [(1.35, -0.25), (1.28, 0.02), (1.0, 0.22), (0.76, 0.34), (0.6, 0.3), (0.52, 0.08), (0, 0.02)], soil, 22)
    for i in range(11):
        a = tau * i / 11 + 0.3 * sin(i * 5); r = 0.98 + 0.22 * sin(i * 7)
        b.ball((r * cos(a), r * sin(a), 0.16 + 0.07 * sin(i * 3)), (0.17 + 0.05 * sin(i * 11), 0.15, 0.13), "5f3820" if i % 2 else "8f5a35", N=8)
    b.box((0.98, 0.3, 0.2), (0.42, 0.42, 0.07), orange, 0.03, (0.1, 0.2, 0.2))
    b.lathe((0.98, 0.3, 0.2), [(0.17, 0), (0.115, 0.27), (0.085, 0.4), (0.035, 0.62)], orange, 12, (0.1, 0.2, 0.2))
    b.lathe((0.98, 0.3, 0.2), [(0.133, 0.24), (0.098, 0.38), (0.07, 0.38), (0.09, 0.24)], cream, 12, (0.1, 0.2, 0.2))


def coffee(t):
    """Two sips and a look around."""
    sip = max(ease((t - a) / 0.08) * (1 - ease((t - a - 0.13) / 0.08)) for a in (0.08, 0.62)); look = ease((t - 0.36) / 0.05) * (1 - ease((t - 0.52) / 0.05))
    return {"root": pose((0, 0, 0.012 * sin(tau * 2 * t)), (0, 0, 0)), "Arm_R": pose((-0.3 * sip, 0.02 * sip, 0.13 * sip), (-0.55 * sip, 0, 0.25 * sip)), "Head": pose(r=(-0.22 * sip, 0, 0.6 * look)), "Arm_L": pose(r=(0.1 * sin(tau * t), 0, 0))}


def pop_up(t):
    k = ease(t / 0.55); over = sin(pi * clamp((t - 0.45) / 0.55)) * 0.14
    return {"root": pose((0, 0, -1.95 * (1 - k) + over), (0, 0, 0)), "Head": pose(r=(0.25 * sin(pi * t), 0, 0))}


def duck(t):
    k = t * t
    return {"root": pose((0, 0, -1.95 * k + 0.12 * sin(pi * clamp(t / 0.4))), (0, 0, 0)), "Arm_L": pose((0, 0, 0.35 * ease(t * 4)), (-1.3 * ease(t * 4), 0, 0)), "Head": pose(r=(0.35 * ease(t * 3), 0, 0))}


build(
    "airport-pieces",
    {
        "Suitcase_1": (hard_shell, []), "Suitcase_2": (trunk, []), "Suitcase_3": (beach_bag, []), "Suitcase_4": (burst, []), "Suitcase_5": (roped, []),
        "Belt_Arrow": (arrow(gold, cream), []), "Belt_Arrow_Back": (arrow(red, cream), []),
        "Button_Base": (button_base, []), "Button_Ready": (button_cap(red, cream), []), "Button_Rest": (button_cap("8b919c", "b9bfc8"), []),
        "Pigeon": (pigeon, [("Pigeon_Walk", 0.6, True, stroll), ("Pigeon_Idle", 5, True, dawdle), ("Pigeon_Fly", 0.3, True, flutter)]),
        "Mole": (mole, [("Mole_Up", 0.5, False, pop_up), ("Mole_Idle", 6, True, coffee), ("Mole_Down", 0.3, False, duck)]),
        "Mole_Hill": (mole_hill, []),
    },
    levels=1,  # the import makes the lighter versions
)
