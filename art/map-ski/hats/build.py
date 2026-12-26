"""Three hats for the water tank that are won in the ski valley: python build.py [pictures]

- Hat_FonduePot, upside down, with the cheese still in it.
- Hat_SnowmanHead, a smaller copy of the one that rolls through the valley.
- Hat_SnowyPeak, a whole mountain with a hut, and somebody who came down the wrong side.

Bones, clip and size are like the nine hats in ../../tank-hats: Root and Hat, Hat_Bounce with 30 frames, about 14 m wide, origin where it sits. Needs Blender's Python (bpy)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'pieces')]
from rigged import *
RED, CREAM, TEAL, YELLOW, CHEESE, PINK, NAVY, SNOW, SHADE, ORANGE, BLACK, WOOD, DARK, ROCK = 'e23a3a', 'fff3dc', '1fa7a0', 'ffb92e', 'fbd83a', 'ff4f8b', '20324d', 'f4f6fb', 'c3d7f2', 'ff8a1c', '14182a', 'c07a3e', '7a4424', '5f78a8'


def fondue():
    b = Batch(); prof = [(6.3, .2), (6.45, .9), (6.35, 2.6), (5.9, 4.4), (4.9, 6.0), (3.4, 6.9), (3.3, 7.3), (.02, 7.35)]; b.lathe(prof, 32, [CREAM, RED, RED, RED, RED, CREAM, RED], None, True, (True, False))
    for i in range(7):      # hearts all around
        a = tau * i / 7 + .2; M = at(6.32 * cos(a), 6.32 * sin(a), 2.7) @ rot('Z', degrees(a) + 90) @ rot('X', 86); P = [(1.05 * sin(t) ** 3 * 1.05, (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in [tau * k / 20 for k in range(20)]]; b.add([(x, y, .02) for x, y in P] + [(x * 1.02, y * 1.02, -.5) for x, y in P], [list(range(20))[::-1]][0:0] + [list(range(20))] + [[k, 20 + k, 20 + (k + 1) % 20, (k + 1) % 20] for k in range(20)], CREAM, False, M)
    b.tube([(6.0, 1.2, 2.8), (8.0, 1.6, 3.1), (10.2, 2.1, 3.3)], [.55, .6, .8], 12, DARK)
    c = Batch(); n = 40; c.tube([((6.5 + .25 * sin(i % n * 1.7)) * cos(tau * i / n), (6.5 + .25 * sin(i % n * 1.7)) * sin(tau * i / n), .15 + .15 * sin(i % n * 2.3)) for i in range(n + 2)], .75, 9, CHEESE, None, True, False)      # the cheese runs out below
    for a, l in ((-1.9, 2.6), (-1.45, 1.4), (-1.1, 3.3), (-.3, 1.8), (.9, 2.4), (2.2, 1.6), (3.0, 2.9)): c.tube([(6.7 * cos(a), 6.7 * sin(a), .3), (6.95 * cos(a), 6.95 * sin(a), -.6), (6.95 * cos(a), 6.95 * sin(a), -.4 - l)], [.6, .5, .62], 9, CHEESE)
    for x, y, a, t, col in ((2.0, -1.2, 16, -10, TEAL), (-2.2, .4, -22, 8, PINK)): M = at(x, y, 6.6) @ turn(t, a); c.tube([(0, 0, -1), (0, 0, 4.2)], .16, 7, 'b9c4d6', M); c.tube([(0, 0, 4.0), (0, 0, 6.2)], [.32, .42], 9, col, M)
    c.box((-1.2, -3.6, 6.9), (2.3, 2.1, 2.0), 'e6b066', turn(0, 0, 0), .35); c.box((-1.2, -3.6, 7.75), (2.0, 1.8, .7), CHEESE, None, .25); return b, c


def snowman():
    b = Batch(); ball(b, (0, 0, 4.9), (6.1, 5.9, 5.4), 30, SNOW); lo, hi = rgb(SHADE), rgb(SNOW); mixed = lambda z: lo + (hi - lo) * min(1, max(0, .35 + (z + .5) / 8))      # from the shade below into the light, without the brush's squares
    b.c = [[mixed(b.v[q].z) for q in f] for f in b.f]; n = 26; b.tube([(4.7 * cos(tau * i / n), 4.6 * sin(tau * i / n), .7) for i in range(n + 2)], 1.15, 9, [RED, RED, CREAM], None, True, False); b.box((3.0, -5.3, -.6), (1.9, .7, 3.6), RED, turn(0, 8), .2); b.box((3.1, -5.35, -2.2), (1.95, .75, .7), CREAM, turn(0, 8), .1)
    b.lathe([(1.15, 0), (.95, 1.3), (.6, 3.2), (.08, 5.0)], 12, ORANGE, at(0, -5.5, 5.1) @ rot('X', 86) @ rot('Z', 12)); [ball(b, (s * 2.0, -5.05, 7.0), (.72, .45, .78), 12, BLACK) for s in (1, -1)]; [ball(b, (s * 2.0 + .2, -5.45, 7.3), .18, 7, 'ffffff') for s in (1, -1)]
    for i in range(-3, 4): x = i * .85; z = 2.35 + .16 * i * i; y = -5.85 * sqrt(max(0, 1 - (x / 6.1) ** 2 - ((z - 4.9) / 5.4) ** 2)); ball(b, (x, y, z), .36, 9, BLACK)
    h = Batch(); M = at(.7, .4, 9.5) @ turn(4, 10); h.lathe([(4.7, 0), (4.8, .3), (4.6, .55), (3.15, .7), (3.1, 1.9), (3.05, 4.4), (2.9, 4.7), (.02, 4.75)], 28, [NAVY, NAVY, NAVY, RED, NAVY, NAVY, NAVY], M); h.tube([(2.4, -2.2, 1.2), (3.2, -2.6, 2.8), (4.1, -2.5, 4.0)], [.12, .3, .06], 7, TEAL, M); ball(h, (-1.2, 0, 4.9), (2.2, 2.2, .6), 14, SNOW, M.to_3x3().to_4x4()) if 0 else None; return b, h


def peak():
    b = Batch(3); r = Random_(4); n = 13; rows = [(6.9, -.3), (6.6, 1.0), (5.2, 3.6), (4.1, 5.4), (2.9, 8.0), (1.6, 10.6), (.15, 12.8)]; pts = []
    for k, (R, z) in enumerate(rows): pts += [(R * (1 + (r.uniform(-.13, .13) if k < 6 else 0)) * cos(tau * i / n + k * .16), R * (1 + (r.uniform(-.13, .13) if k < 6 else 0)) * sin(tau * i / n + k * .16), z + (r.uniform(-.35, .35) if 1 < k < 6 else 0)) for i in range(n)]
    F, C = [], []
    for k in range(len(rows) - 1):
        for i in range(n): j = (i + 1) % n; q = [k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i]; F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; s = k >= 3 or (k in (0, 2) and i % 3 != 1); C += [SNOW if s else ROCK, (SNOW if s else '4a6291') if (i + k) % 4 else (SHADE if s else ROCK)]
    b.add(pts, F, C, False, None, .02); b.add(pts[:n], [list(range(n))[::-1]], ROCK)
    for i in range(7): a = i * tau / 7 + .5; x, y = 6.1 * cos(a), 6.1 * sin(a); z = 1.2; b.lathe([(1.0, 0), (.02, 2.0)], 7, '3d8f55', at(x, y, z)); b.lathe([(.75, 0), (.02, 1.7)], 7, SNOW if i % 2 else '3d8f55', at(x, y, z + 1.0))
    h = Batch(4); M = at(1.2, -4.3, 4.6) @ turn(0, 0, 10); h.box((0, 0, .7), (2.6, 2.0, 1.7), WOOD, M, .06); h.box((0, -1.02, .55), (.6, .08, 1.0), DARK, M, .01); [h.box((s * .85, -1.02, .8), (.5, .08, .5), YELLOW, M, .01) for s in (1, -1)]
    for s in (1, -1): h.box((s * .85, 0, 2.0), (2.2, 2.7, .28), RED, M @ at(0, 0, 0) @ at(s * .85, 0, 2.0) @ rot('Y', s * 36) @ at(-s * .85, 0, -2.0), .05)
    ball(h, (0, 0, 2.75), (.7, 1.3, .3), 9, SNOW) if 0 else None; h.box((.7, .4, 2.6), (.4, .4, 1.2), 'c9566a', M, .04)
    M = at(-3.3, -3.0, 6.4) @ turn(18, -34); [(h.tube([(s * .55, 0, -.6), (s * .75, 0, 1.5)], .42, 9, TEAL, M), h.box((s * .78, -.1, 1.9), (.75, 1.1, .55), BLACK, M, .12), h.box((s * .78 + s * .25, -.2, 2.35), (.6, 5.0, .2), PINK if s > 0 else YELLOW, M @ rot('Z', s * 11), .05)) for s in (1, -1)]; ball(h, (-3.2, -3.0, 6.0), (1.7, 1.5, .8), 12, SNOW)      # head first, as always
    h.tube([(0, 0, 12.2), (0, 0, 15.2)], .14, 7, DARK); h.add([(0, 0, 15.1), (2.6, .2, 14.4), (0, 0, 13.6), (0, .1, 15.1), (2.6, .3, 14.4), (0, .1, 13.6)], [[2, 1, 0], [3, 4, 5]], ORANGE); return b, h
from random import Random as Random_


def bounce(t):
    """The nine hats' own move: pressed flat at frame 3, highest at frame 9, down at 15, and one more hop."""
    f = t * 30; hop = lambda a, b, z: z * 4 * (f - a) * (b - f) / (b - a) ** 2 if a < f < b else 0; up = hop(3, 15, 1.75) + hop(17, 25, .5); flat = max(0, 1 - abs(f - 3) / 3) * .16 + max(0, 1 - abs(f - 16) / 2) * .10 + max(0, 1 - abs(f - 26) / 2) * .04
    return {'Hat': (turn(3 * sin(t * tau * 2) * (1 - t), 4 * sin(t * tau) * (1 - t)), (0, 0, up), (1 + flat * .5, 1 - flat, 1 + flat * .5))}


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
    for name, f in (('Hat_FonduePot', fondue), ('Hat_SnowmanHead', snowman), ('Hat_SnowyPeak', peak)): rig = make(name, [('Root', None, (0, 0, 0), (0, 0, 3)), ('Hat', 'Root', (0, 0, 0), (0, 0, 3))], [('Hat', b) for b in f()]); clip(rig, 'Hat_Bounce', 30, bounce, 1)
    shared.finish(); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'ski-hats.blend'), compress=True)
    if 'pictures' in sys.argv: photo(HERE / 'ski-hats.blend', HERE / 'renders/hats.jpg', (('Hat_FonduePot', -19, 0, 3, 14), ('Hat_SnowmanHead', 0, 0, 3, 10), ('Hat_SnowyPeak', 19, 0, 3, -6)), 1, (0, -74, 24), (0, 0, 8.6), 45)
