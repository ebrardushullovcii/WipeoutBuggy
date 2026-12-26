"""The cruise ship's animals, only to look at: python build.py  (Blender 5.3 as a Python module). Writes ship-animals.blend and .glb.

Made with the workshop of the new maps' small surprises, which is only read, and painted with the small picture that all of the ship's own models share. Metres, Z up, front is -Y."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "small-surprises" / "new-maps" / "source"), str(HERE.parent / "pieces" / "source")]
import workshop
from workshop import *
import paint

shirt, leaf, coat, belly, beak = "ff5a3c", "ffd34d", "263049", "f7f6ee", "ffa126"
grey, light, steel = "5f86b8", "dcecf5", "aebccb"
HIDDEN = 0.001


def bars(b, x, y, z, r, tilt=0):
    """Sunglasses."""
    for s in both:
        b.ball((s * x, y, z), (r * 1.25, 0.035, r), ink, (tilt, 0, 0), N=11)
    b.rod((-x * 0.6, y - 0.01, z + 0.02), (x * 0.6, y - 0.01, z + 0.02), 0.02, ink, N=5)


def penguin(b):
    """Booked the other pole. He has the shirt, the hat and the camera, and slides on his belly whenever the ship leans."""
    b.lathe((0, 0, 0), [(0.16, 0.10), (0.36, 0.16), (0.44, 0.42), (0.40, 0.76), (0.27, 1.02), (0.14, 1.12)], coat, 18)
    b.ball((0, -0.13, 0.50), (0.32, 0.34, 0.42), belly, N=15)
    # The shirt, open in front, with flowers that nobody asked for
    b.lathe((0, 0.02, 0), [(0.465, 0.36), (0.475, 0.42), (0.445, 0.76), (0.31, 1.00), (0.28, 1.00), (0.39, 0.76), (0.43, 0.42)], shirt, 18)
    for i in range(9):
        A = 0.1 + i * 2.4; z = 0.46 + 0.05 * (i * 7 % 9); r = 0.47 - 0.10 * max(0, z - 0.5)
        b.ball((r * cos(A), r * sin(A) + 0.02, z), (0.075, 0.075, 0.075), (leaf, white, mint)[i % 3], N=7)
    b.box((0, -0.45, 0.74), (0.22, 0.12, 0.15), ink, 0.02); b.cyl((0, -0.53, 0.74), 0.055, 0.08, steel, FRONT, N=10)
    for s in both:
        b.rod((s * 0.09, -0.42, 0.81), (s * 0.20, -0.16, 1.02), 0.016, ink, N=5)
    for s in both:
        b.part("Foot_L" if s < 0 else "Foot_R", (s * 0.17, 0, 0.12))
        b.ball((s * 0.18, -0.12, 0.05), (0.14, 0.24, 0.055), beak, N=10)
    for s in both:
        b.part("Fin_L" if s < 0 else "Fin_R", (s * 0.36, 0, 0.86))
        b.ball((s * 0.47, 0.02, 0.62), (0.07, 0.15, 0.31), coat, (0, -s * 0.32, 0), N=11)
    b.part("Head", (0, 0, 1.05))
    b.ball((0, 0, 1.30), (0.31, 0.30, 0.31), coat, N=16)
    for s in both:
        b.ball((s * 0.12, -0.13, 1.28), (0.17, 0.20, 0.19), belly, N=11)
    b.lathe((0, -0.26, 1.22), [(0.115, 0), (0.09, 0.12), (0.03, 0.26)], beak, 10, (pi / 2 + 0.12, 0, 0))
    bars(b, 0.125, -0.325, 1.345, 0.085)
    b.lathe((0, 0, 1.50), [(0.50, 0.0), (0.50, 0.03), (0.28, 0.07), (0.25, 0.23), (0.17, 0.27), (0.15, 0.22), (0.22, 0.05), (0.2, 0.0)], "f2d27a", 18, (-0.14, 0, 0))
    b.ring((0, 0.0, 1.585), 0.265, 0.035, shirt, (-0.14, 0, 0), N=18)


def p_idle(t):
    look = ease((t - 0.1) / 0.06) * (1 - ease((t - 0.32) / 0.06)); other = ease((t - 0.5) / 0.06) * (1 - ease((t - 0.8) / 0.06)); fan = other * sin(tau * 9 * t)
    return {"root": pose((0, 0, 0), (0, 0.05 * sin(tau * t), 0)), "Head": pose(r=(-0.1 * other, 0, 0.8 * look - 0.5 * other)), "Fin_R": pose(r=(-1.1 * other + 0.35 * fan, -0.5 * other, 0)), "Fin_L": pose(r=(0, 0.1 * sin(tau * 2 * t), 0))}


def p_walk(t):
    s = sin(tau * t)
    return {"root": pose((0, 0, 0.04 * abs(s)), (0.05, 0.20 * s, 0.12 * s)), "Head": pose(r=(0, -0.14 * s, -0.08 * s)), "Foot_L": pose((0, -0.14 * s, 0.05 * max(0, s))), "Foot_R": pose((0, 0.14 * s, 0.05 * max(0, -s))), "Fin_L": pose(r=(0, 0.45, 0)), "Fin_R": pose(r=(0, -0.45, 0))}


def lying(k, wag=0.0, up=0.0):
    return {"root": pose((0, 0.35 * k, 0.40 * k + up), (1.45 * k, 0.05 * wag, 0.06 * wag)), "Head": pose((0, 0.02 * k, 0.05 * k), (-1.15 * k, 0, 0.12 * wag)), "Foot_L": pose(r=(1.2 * k + 0.3 * wag, 0, 0)), "Foot_R": pose(r=(1.2 * k - 0.3 * wag, 0, 0)), "Fin_L": pose(r=(0.5 * k, 1.0 * k + 0.12 * wag, 0)), "Fin_R": pose(r=(0.5 * k, -1.0 * k + 0.12 * wag, 0))}


def pelican(b):
    """Room service, but the other way round: his pouch has everything in it that was on the buffet a moment ago."""
    b.ball((0, 0.12, 0.82), (0.40, 0.62, 0.42), belly, (-0.25, 0, 0), N=17)
    b.box((0, 0.78, 0.92), (0.34, 0.42, 0.09), grey, 0.03, (-0.2, 0, 0))
    # A bow tie, because he is on duty
    b.ball((0, -0.38, 1.13), (0.09, 0.09, 0.09), shirt, N=9)
    for s in both:
        b.ball((s * 0.17, -0.40, 1.13), (0.14, 0.06, 0.11), shirt, N=9)
    b.tube([(0, -0.25, 1.0), (0, -0.36, 1.22), (0, -0.24, 1.46), (0, -0.24, 1.66)], 0.15, belly, N=11)
    for s in both:
        b.part("Leg_L" if s < 0 else "Leg_R", (s * 0.16, 0.12, 0.48))
        b.rod((s * 0.16, 0.12, 0.52), (s * 0.16, 0.08, 0.06), 0.05, beak, N=7)
        b.ball((s * 0.16, -0.04, 0.045), (0.16, 0.24, 0.045), beak, N=9)
    b.part("Head", (0, -0.24, 1.62))
    b.ball((0, -0.28, 1.76), (0.21, 0.25, 0.21), belly, N=14)
    for s in both:
        b.ball((s * 0.15, -0.40, 1.83), (0.08, 0.07, 0.10), white, N=9); b.ball((s * 0.165, -0.46, 1.83), (0.035, 0.03, 0.05), ink, N=7)
    b.box((0, -0.86, 1.755), (0.20, 0.95, 0.06), beak, 0.025, (0.10, 0, 0))
    # A bellboy's hat with a strap
    b.cyl((0, -0.22, 2.0), 0.15, 0.16, shirt, (-0.1, 0, 0), N=13); b.ring((0, -0.215, 1.94), 0.155, 0.025, gold, (-0.1, 0, 0), N=14); b.ball((0, -0.23, 2.09), 0.04, gold, N=7)
    b.part("Pouch", (0, -0.42, 1.70))
    b.ball((0, -0.80, 1.60), (0.17, 0.46, 0.21), beak, (0.10, 0, 0), N=14)
    # What sticks out of it
    b.rod((0.09, -0.72, 1.70), (0.20, -0.66, 2.10), 0.018, gold, N=5)
    b.lathe((0.20, -0.66, 2.02), [(0.24, 0), (0.02, 0.13), (0.01, 0.10), (0.22, -0.02)], pink, 11, (0.15, 0.28, 0))
    b.ball((-0.12, -0.95, 1.76), 0.10, red, N=10); b.rod((-0.12, -0.95, 1.84), (-0.16, -0.95, 1.98), 0.013, "3f8f3a", N=5)
    b.rod((-0.02, -0.62, 1.72), (-0.13, -0.58, 2.02), 0.03, steel, N=6); b.ball((-0.14, -0.575, 2.06), (0.055, 0.03, 0.09), steel, N=8)
    for s in both:
        b.part("Fold_L" if s < 0 else "Fold_R", (s * 0.36, -0.10, 1.0))
        b.ball((s * 0.40, 0.20, 0.86), (0.09, 0.55, 0.28), light, (-0.28, 0, 0), N=13); b.ball((s * 0.42, 0.52, 0.80), (0.07, 0.34, 0.14), grey, (-0.28, 0, 0), N=10)
        b.part("Wing_L" if s < 0 else "Wing_R", (s * 0.30, 0, 1.02))
        b.ball((s * 0.92, 0.0, 1.05), (0.72, 0.32, 0.07), light, N=14)
        for j in range(4):
            b.ball((s * (1.25 + 0.20 * j), 0.20 - j * 0.10, 1.04), (0.42, 0.15, 0.05), grey, (0, 0, -s * 0.30), N=9)


shut = {"Wing_L": pose(s=HIDDEN), "Wing_R": pose(s=HIDDEN)}
wide = {"Fold_L": pose(s=HIDDEN), "Fold_R": pose(s=HIDDEN), "Leg_L": pose((0, 0.1, 0.1), (1.35, 0, 0)), "Leg_R": pose((0, 0.1, 0.1), (1.35, 0, 0))}


def b_idle(t):
    gulp = ease((t - 0.55) / 0.06) * (1 - ease((t - 0.74) / 0.08)); look = ease((t - 0.1) / 0.05) * (1 - ease((t - 0.4) / 0.05)); k = 1 + 0.16 * gulp * abs(sin(tau * 8 * t))
    return {**shut, "root": pose((0, 0, 0), (0.02 * sin(tau * 2 * t), 0, 0)), "Head": pose((0, 0, 0), (-0.55 * gulp, 0, 0.9 * look)), "Pouch": pose((0, 0, 0), (-0.55 * gulp, 0, 0.9 * look), (k, 1, k))}


def b_fly(t):
    s = sin(tau * t)
    return {**wide, "root": pose((0, 0, -0.12 * s), (0.10, 0, 0)), "Head": pose((0, 0.12, -0.10), (0.05, 0, 0)), "Pouch": pose((0, 0.12, -0.10), (0.05 + 0.10 * s, 0, 0)), "Wing_L": pose(r=(0, 0.10 + 0.75 * s, 0)), "Wing_R": pose(r=(0, -0.10 - 0.75 * s, 0))}


def b_glide(t):
    s = sin(tau * t)
    return {**wide, "root": pose((0, 0, 0.05 * s), (0.02 * s, 0.06 * s, 0)), "Head": pose((0, 0.12, -0.10), (0, 0, 0.4 * s)), "Pouch": pose((0, 0.12, -0.10), (0, 0, 0.4 * s)), "Wing_L": pose(r=(0, 0.16 + 0.05 * s, 0)), "Wing_R": pose(r=(0, -0.16 + 0.05 * s, 0))}


def dolphin(b):
    """Dressed for dinner. Its origin is its middle, and it swims towards -Y."""
    N = 18; body = [(-1.95, 0.0, 0.05, -0.12), (-1.75, 0.13, 0.10, -0.12), (-1.42, 0.17, 0.14, -0.10), (-1.25, 0.34, 0.34, 0.0), (-0.80, 0.48, 0.50, 0.03), (-0.1, 0.52, 0.55, 0.04), (0.6, 0.40, 0.44, 0.05), (1.15, 0.22, 0.27, 0.07), (1.5, 0.11, 0.15, 0.09)]
    ring = lambda y, w, h, z, k=1: [(w * k * cos(tau * i / N), y, z + h * k * sin(tau * i / N)) for i in range(N)]
    b.bands([ring(y, max(w, 0.02), h, z) for y, w, h, z in body[:7]], grey)
    b.ball((0, -0.35, -0.24), (0.40, 1.05, 0.38), light, N=16)
    b.bands([[(0.0 + s * w, y, z) for s, w, y, z in ((-1, 0.05, 0.30, 0.5), (1, 0.05, 0.30, 0.5), (1, 0.05, -0.28, 0.5), (-1, 0.05, -0.28, 0.5))], [(s * 0.02, y, 1.02) for s, y in ((-1, 0.50), (1, 0.50), (1, 0.30), (-1, 0.30))]], grey, smooth=False)
    for s in both:
        b.ball((s * 0.33, -1.12, 0.10), (0.05, 0.08, 0.10), white, N=9); b.ball((s * 0.365, -1.14, 0.10), (0.025, 0.045, 0.055), ink, N=7)
        b.ball((s * 0.62, -0.45, -0.18), (0.36, 0.17, 0.05), grey, (0.25, s * 0.45, -s * 0.5), N=11)
    # The bow tie and the top hat
    b.ball((0, -0.98, -0.44), 0.09, red, N=8)
    for s in both:
        b.ball((s * 0.17, -0.98, -0.42), (0.15, 0.06, 0.12), red, N=9)
    with b.group((0.03, -0.92, 0.46), (0.16, 0.10, 0)):
        b.cyl((0, 0, 0.02), 0.42, 0.05, ink, N=18); b.lathe((0, 0, 0.03), [(0.25, 0), (0.25, 0.42), (0.29, 0.55), (0.1, 0.56)], ink, 16); b.ring((0, 0, 0.10), 0.262, 0.035, red, N=16)
    b.part("Tail", (0, 0.55, 0.05))
    b.bands([ring(y, w, h, z) for y, w, h, z in ((0.45, 0.42, 0.46, 0.05), *body[6:])], grey)
    for s in both:
        b.ball((s * 0.32, 1.68, 0.10), (0.38, 0.17, 0.05), grey, (0, 0, s * 0.45), N=11)


def d_leap(t):
    return {"root": pose((0, 0, 0), (0, 0.10 * sin(tau * t), 0)), "Tail": pose(r=(0.45 * sin(tau * 2 * t), 0, 0))}


names = []
if __name__ == "__main__":
    workshop.HOME = HERE.parent
    old = workshop.atlas
    def atlas(slug, colors, out): names[:] = colors; return old(slug, colors, out)
    workshop.atlas = atlas; workshop.ART = HERE.parents[1]
    build("animals", {
        "Penguin": (penguin, [("Penguin_Idle", 6, True, p_idle), ("Penguin_Walk", 0.6, True, p_walk), ("Penguin_Slide", 0.8, True, lambda t: lying(1, sin(tau * t))), ("Penguin_Flop", 0.4, False, lambda t: lying(ease(t * 1.2), 0, 0.5 * sin(pi * t))), ("Penguin_Rise", 0.6, False, lambda t: lying(1 - ease(t), 0.6 * sin(tau * t), 0.10 * sin(pi * t)))]),
        "Pelican": (pelican, [("Pelican_Idle", 7, True, b_idle), ("Pelican_Fly", 0.7, True, b_fly), ("Pelican_Glide", 3, True, b_glide)]),
        "Dolphin": (dolphin, [("Dolphin_Leap", 1.2, True, d_leap)]),
    }, levels=1)
    # The workshop's own picture makes way for the ship's.
    toys = paint.look("Ship_Paint"); objects = [o for o in bpy.data.objects if o.type in ("MESH", "ARMATURE")]; spots = paint.place(np.array([(np.array(list(bytes.fromhex(h))) / 255) ** 2.2 for h in names]))
    for o in objects:
        if o.type != "MESH": continue
        o.data.materials.clear(); o.data.materials.append(toys)
        for l in o.data.uv_layers[0].data: l.uv = spots[int(l.uv.x * 8) + 8 * int(l.uv.y * 8)]
    for f in ("animals.blend", "animals.glb", "animals-paint.png"): (HERE / f).unlink(missing_ok=True)
    for a in [o for o in objects if o.type == "ARMATURE"]:
        for t in a.animation_data.nla_tracks: t.mute = True
    bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ship-animals.blend"), compress=True)
    for a in [o for o in objects if o.type == "ARMATURE"]:
        for t in a.animation_data.nla_tracks: t.mute = False
    paint.export(str(HERE / "ship-animals.glb"), objects)
