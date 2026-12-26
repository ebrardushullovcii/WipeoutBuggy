"""Three hats for the water tank that are won on the cruise ship: a cocktail glass, a silver dome with its lobster, and a penguin who has fallen asleep.

  python art/map-ship/ship-hats/build.py        (Blender as a Python module, or blender -b --factory-startup -P)

Writes ship-hats.blend, .glb and their one picture. Metres, Z up, front is -Y. A hat's origin is the middle of its opening, and the places on the tank are the ones in art/tank-hats/places.json.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "small-surprises" / "new-maps" / "source"))
import workshop
from workshop import *

workshop.HOME = HERE.parent
glassy, drink, peel, pith = "a9e2ee", "ff8a2a", "ffd13b", "fff3b8"
silver, bright, dark, paper = "b9c6d6", "e6eef6", "7d8da3", "fff2da"
shell, claw, coat, belly, beak = "e2382c", "ff6a4a", "263049", "f7f6ee", "ffa126"


def cocktail(b):
    """Upside down, and nothing has run out. The bartender has stopped asking."""
    N = 32
    b.lathe((0, 0, 0), [(5.6, 0.2), (6.35, -0.25), (6.6, 0.0), (6.35, 0.45), (5.85, 1.0)], glassy, N)
    b.lathe((0, 0, 0), [(5.85, 1.0), (1.75, 6.3)], drink, N)
    b.lathe((0, 0, 0), [(1.75, 6.3), (0.75, 7.4), (0.5, 8.2), (0.45, 12.0), (0.8, 12.7), (3.9, 13.2), (4.05, 13.45), (3.8, 13.65), (0, 13.75)], glassy, N)
    # Light on the glass
    for a, r in ((-2.25, 0.32), (-2.05, 0.2)):
        b.rod((5.25 * cos(a), 5.25 * sin(a), 1.95), (2.95 * cos(a), 2.95 * sin(a), 4.95), r, white, N=7)
    # A slice of lemon on the rim
    with b.group((4.7, -3.9, 1.3), (0, 0, -0.69)):
        b.cyl((0, 0, 0), 2.7, 0.55, peel, FRONT, N=24)
        b.cyl((0, 0, 0), 2.35, 0.66, pith, FRONT, N=24)
        for j in range(7):
            A = tau * j / 7
            b.ball((1.35 * cos(A), 0, 1.35 * sin(A)), (0.78, 0.42, 0.40), peel, (0, -A, 0), N=9)
    # An olive that got away and stayed
    b.rod((-5.6, -3.4, 4.6), (-1.2, -1.0, 6.7), 0.14, gold, N=6)
    b.ball((-4.6, -2.85, 5.1), 1.0, "7fa83a", N=13); b.ball((-5.35, -3.25, 4.72), 0.34, red, N=9)
    # The paper umbrella, for the sun
    b.part("Umbrella", (0, 0, 13.6))
    b.rod((0, 0, 13.5), (0.9, 0, 17.6), 0.13, gold, N=6)
    with b.group((0.85, 0, 17.3), (0, 0.22, 0)):
        for j in range(10):
            A, B = tau * j / 10, tau * (j + 1) / 10
            row = lambda r, z: [(r * cos(A), r * sin(A), z), (r * cos(B), r * sin(B), z)]
            b.bands([[*row(3.3, -1.1), *reversed(row(3.1, -1.3))], [*row(0.15, 0.6), *reversed(row(0.12, 0.3))]], pink if j % 2 else paper, smooth=False)
        b.ball((0, 0, 0.65), 0.24, red, N=8)


def cloche(b):
    """Today's special has seen the menu."""
    N = 34
    b.lathe((0, 0, 0), [(5.7, -0.3), (7.5, -0.55), (7.75, -0.2), (7.4, 0.1), (6.5, 0.2)], bright, N)
    # The dome is one part and lifts off when the hat is knocked.
    b.part("Dome", (0, 5.8, 0.4))
    with b.group((0, 5.8, 0.4), (-0.24, 0, 0)):
        c = (0, -5.8, 0)
        b.lathe(c, [(5.9, 0.35), (6.35, 0.05), (6.5, 0.3), (6.3, 0.7), (6.05, 0.75)], bright, N)
        b.lathe(c, [(6.05, 0.75), (6.0, 2.2), (5.45, 4.0), (4.3, 5.6), (2.5, 6.75), (0.9, 7.15)], silver, N)
        b.lathe(c, [(0.9, 7.1), (0.55, 7.5), (0.6, 7.9), (1.15, 8.4), (1.25, 9.0), (0.85, 9.6), (0, 9.75)], gold, 18)
        for a, r in ((-2.2, 0.38), (-1.98, 0.22)):
            b.tube([(c[0] + q * cos(a), c[1] + q * sin(a), z) for q, z in ((6.02, 1.6), (5.72, 3.2), (4.75, 5.0), (3.6, 6.1))], r, white, N=7)
        b.lathe(c, [(5.6, 0.4), (5.2, 0.5), (0, 0.6)], dark, 22)
    # He looks out from under it
    b.part("Lobster", (0, -4.6, 0.6))
    b.ball((0, -5.4, 1.25), (2.5, 2.0, 1.25), shell, N=17)
    b.ball((0, -7.0, 0.95), (1.5, 0.9, 0.75), claw, N=13)
    for s in both:
        b.rod((s * 0.85, -6.3, 1.7), (s * 1.0, -7.2, 2.75), 0.24, shell, N=7)
        b.ball((s * 1.0, -7.3, 3.05), 0.68, white, N=13); b.ball((s * 0.93, -7.88, 3.1), (0.3, 0.16, 0.36), ink, N=9)
        b.tube([(s * 0.5, -7.6, 1.5), (s * 1.9, -8.7, 2.7), (s * 3.9, -8.7, 3.4), (s * 5.4, -7.9, 2.9)], 0.13, shell, N=6)
    b.tube([(-0.65, -7.86, 0.85), (0, -7.98, 0.65), (0.65, -7.86, 0.85)], 0.11, ink, N=6)
    # A white bow tie: he dressed for it all the same
    for s in both:
        b.ball((s * 0.62, -7.75, 0.05), (0.62, 0.25, 0.4), white, N=9)
    b.ball((0, -7.85, 0.05), 0.25, gold, N=8)
    for s in both:
        b.part("Claw_L" if s < 0 else "Claw_R", (s * 2.6, -6.0, 0.6))
        b.tube([(s * 2.2, -5.8, 0.8), (s * 3.8, -7.4, 0.5), (s * 4.6, -7.9, 0.2)], 0.55, shell, N=9)
        with b.group((s * 5.1, -8.1, 0.3), (0, 0, s * 0.35)):
            b.ball((0, -0.3, 0.1), (1.15, 1.35, 0.75), claw, N=13)
            b.ball((s * 0.6, -1.7, 0.15), (0.5, 1.15, 0.5), claw, (0, 0, s * 0.3), N=11); b.ball((-s * 0.62, -1.55, 0.15), (0.36, 0.95, 0.4), shell, (0, 0, -s * 0.35), N=11)


def sleeper(b):
    """He lay down for five minutes. That was in port."""
    # The swimming ring he sleeps in, which is also the hat's opening
    M = 10
    for i in range(8):
        arc = [tau * (i + k / 4) / 8 for k in range(5)]
        b.bands([[((6.35 + 1.45 * cos(tau * j / M)) * cos(A), (6.35 + 1.45 * cos(tau * j / M)) * sin(A), 0.4 + 1.3 * sin(tau * j / M)) for j in range(M)] for A in arc], pink if i % 2 else white)
    # The sleeper on his belly
    b.ball((0, 0.5, 3.0), (5.0, 6.2, 3.5), coat, N=18)
    b.ball((0, -0.9, 2.1), (4.7, 5.3, 2.6), belly, N=14)
    b.box((0, 6.5, 3.0), (2.0, 2.4, 0.7), coat, 0.25, (0.35, 0, 0))
    # His shirt with the flowers
    shirt = "ff5a3c"
    b.ball((0, 0.7, 3.15), (5.12, 4.6, 3.52), shirt, N=19)
    for x, y, h in ((-2.4, 0.2, peel), (1.9, -0.6, white), (0.2, 2.2, mint), (3.4, 1.9, peel), (-3.6, 2.4, white), (-0.8, -1.2, mint)):
        z = 3.15 + 3.52 * max(0.0, 1 - (x / 5.12) ** 2 - ((y - 0.7) / 4.6) ** 2) ** 0.5
        for j in range(5):
            A = tau * j / 5
            b.ball((x + 0.42 * cos(A), y + 0.42 * sin(A), z), (0.33, 0.33, 0.16), h, N=5)
        b.ball((x, y, z + 0.08), 0.22, gold, N=7)
    for s in both:
        b.ball((s * 1.8, 7.3, 1.5), (0.95, 1.7, 0.4), beak, (-0.5, 0, s * 0.25), N=11)
        b.part("Fin_L" if s < 0 else "Fin_R", (s * 4.7, -0.5, 3.6))
        b.ball((s * 6.6, -0.7, 2.2), (0.6, 1.5, 2.9), coat, (0, -s * 0.85, 0), N=13)
    # The head rests on the edge
    b.part("Head", (0, -4.4, 3.2))
    b.ball((0, -6.2, 3.7), (3.0, 2.8, 2.7), coat, N=17)
    for s in both:
        b.ball((s * 1.15, -7.35, 3.35), (1.55, 1.7, 1.6), belly, N=13)
    b.lathe((0, -8.6, 2.75), [(1.05, 0), (0.85, 0.9), (0.25, 1.9)], beak, 12, (pi / 2 + 0.2, 0, 0))
    # A sleeping mask with eyes that are wide awake
    b.bands([[(k * 3.06 * cos(A), -6.2 + k * 2.88 * sin(A), z) for A in (tau * i / 28 for i in range(28))] for k, z in ((0.93, 3.9), (0.985, 3.95), (0.94, 4.75), (0.88, 4.8))], teal)
    for s in both:
        b.ball((s * 1.2, -8.75, 4.25), (1.15, 0.42, 0.85), teal, (-0.15, 0, -s * 0.25), N=13)
        b.ball((s * 1.2, -9.1, 4.3), (0.62, 0.2, 0.55), white, (-0.15, 0, -s * 0.25), N=11); b.ball((s * 1.15, -9.28, 4.3), (0.27, 0.1, 0.3), ink, N=8)
    # The bubble grows with every snore
    b.part("Bubble", (1.2, -9.4, 2.7))
    b.ball((2.2, -10.2, 2.7), 1.05, "cdeffa", N=12); b.ball((1.9, -11.0, 3.1), (0.24, 0.12, 0.28), white, N=6)


# The same hop as Hat_Bounce in art/tank-hats/source/package.py: picture, height, lean to the front and to the side, how flat
BOUNCE = [(1, 0, 0, 0, 1), (3, 0, 0, 0, .84), (6, 1.05, 5, 4, 1.10), (9, 1.75, 10, 8, 1.03), (12, 1.25, 8, 5, 1.05), (15, 0, 0, -2, .86), (18, .45, -4, -4, 1.05), (20, .55, -3, -3, 1.0), (23, 0, 0, 1, .95), (26, 0, .8, 0, 1.015), (30, 0, 0, 0, 1)]


def bounce(t):
    f = 1 + 29 * t
    for a, b in zip(BOUNCE, BOUNCE[1:]):
        if f <= b[0] + 1e-6:
            k = ease((f - a[0]) / (b[0] - a[0]))
            _, up, front, side, flat = (p + (q - p) * k for p, q in zip(a, b))
            break
    wag = sin(tau * 2.5 * t) * (1 - t) ** 1.5
    peek = sin(pi * t) ** 2
    return {
        "root": pose((0, 0, up), (radians(front), radians(side), 0), (flat ** -0.5, flat ** -0.5, flat)),
        "Umbrella": pose(r=(0.2 * wag, 0.25 * wag, tau * ease(t))),
        "Dome": pose(r=(-0.32 * peek, 0, 0)),
        "Lobster": pose((0, -0.5 * peek, 0.3 * peek), (0, 0.12 * wag, 0.25 * wag)),
        "Claw_L": pose(r=(-0.5 * peek, 0, 0.3 * wag)),
        "Claw_R": pose(r=(-0.5 * peek, 0, 0.3 * wag)),
        "Head": pose(r=(-0.22 * peek, 0, 0.15 * wag)),
        "Fin_L": pose(r=(0, 0.6 * peek + 0.2 * wag, 0)),
        "Fin_R": pose(r=(0, -0.6 * peek + 0.2 * wag, 0)),
        "Bubble": pose(s=1 + 0.45 * peek),
    }


CLIP = [("Hat_Bounce", 29 / 30, False, bounce)]
if __name__ == "__main__":
    build("ship-hats", {"Hat_CocktailGlass": (cocktail, CLIP), "Hat_Cloche": (cloche, CLIP), "Hat_SleepyPenguin": (sleeper, CLIP)}, levels=1)
