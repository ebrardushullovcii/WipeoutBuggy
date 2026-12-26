"""Animals of the ski valley, only to look at: python build.py [pictures]

- Ski_Marmot sits in a hole in the snow, comes up, looks around, whistles and is gone.
- Ski_Hare hops. Whoever moves it gives it the way, the clip only goes up and down.
- Ski_Ibex chews. Somebody hung a hat on its horn.
- Ski_Chough flies around with a stolen piece of cheese.

They're about twice as big as real ones, like everything here. One unit is a metre, forward is -Y. Needs Blender's Python (bpy)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'pieces')]
from rigged import *
RED, CREAM, TEAL, YELLOW, PINK, NAVY, SNOW, SHADE, ORANGE, BLACK, FUR, FUR2, HORN = 'e23a3a', 'fff3dc', '1fa7a0', 'ffb92e', 'ff4f8b', '20324d', 'f4f6fb', 'c3d7f2', 'ff8a1c', '14182a', 'a8683a', '7a4424', 'c9a274'


def eyes(b, x, y, z, r, look=0):
    for s in (1, -1): ball(b, (s * x, y, z), r, 12, 'ffffff'); ball(b, (s * (x - look), y - r * .72, z + r * .05), r * .52, 8, BLACK); ball(b, (s * (x - look) + r * .16, y - r * 1.16, z + r * .28), r * .15, 6, 'ffffff')


def marmot():
    hole = Batch(); hole.tube([(.78 * cos(a), .78 * sin(a), .10 + .05 * sin(a * 3)) for a in [tau * i / 18 for i in range(20)]], .27, 8, [SNOW, SHADE, SNOW], None, True, False); hole.lathe([(.80, .06), (.002, .05)], 14, BLACK, None, False, (False, False))
    b = Batch(); ball(b, (0, .04, .78), (.50, .44, .80), 18, FUR); ball(b, (0, -.13, .74), (.36, .34, .64), 14, CREAM); b.tube([(.30 * cos(a), -.02 + .28 * sin(a), 1.36) for a in [tau * i / 16 for i in range(18)]], .10, 7, [RED, CREAM], None, True, False); b.box((.17, -.36, 1.12), (.17, .07, .42), RED, rot('Y', 6), .02); b.box((.19, -.36, .90), (.18, .075, .08), CREAM, rot('Y', 6), .02)
    h = Batch(); ball(h, (0, -.02, 1.72), (.42, .40, .37), 18, FUR); [ball(h, (s * .15, -.32, 1.60), (.17, .15, .14), 12, CREAM) for s in (1, -1)]; ball(h, (0, -.46, 1.70), (.075, .06, .055), 10, BLACK); [h.box((s * .042, -.44, 1.47), (.075, .04, .14), 'ffffff', None, .01) for s in (1, -1)]; eyes(h, .17, -.27, 1.86, .13, .03)
    [ball(h, (s * .33, .04, 2.00), (.10, .06, .11), 10, FUR2) for s in (1, -1)]; [h.box((s * .17, -.33, 2.02), (.20, .06, .05), FUR2, at(0, 0, 0), .015) for s in (1, -1)]
    arms = []
    for s in (1, -1): a = Batch(); a.tube([(s * .40, -.05, 1.12), (s * .52, -.24, .92), (s * .40, -.46, .98)], [.12, .11, .09], 8, FUR); ball(a, (s * .38, -.50, 1.0), .12, 10, FUR2); arms.append(a)
    rig = make('Ski_Marmot', [('root', None, (0, 0, 0), (0, 0, .3)), ('body', 'root', (0, 0, .1), (0, 0, 1.3)), ('head', 'body', (0, 0, 1.45), (0, 0, 2.0)), ('arm.L', 'body', (.40, -.05, 1.12), (.5, -.2, .9)), ('arm.R', 'body', (-.40, -.05, 1.12), (-.5, -.2, .9))], [('root', hole), ('body', b), ('head', h), ('arm.L', arms[0]), ('arm.R', arms[1])])
    def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
    def pose(t):
        up = ease(t / .09) * (1 - ease((t - .93) / .07)); peek = .55 * ease(t / .05) if t < .16 else .55 + .45 * ease((t - .16) / .05); up = min(up, peek) if t < .5 else up; look = 48 * (ease((t - .24) / .05) - 2 * ease((t - .36) / .07) + ease((t - .50) / .05)); w = ease((t - .56) / .04) * (1 - ease((t - .84) / .04)); puff = w * max(0, sin((t - .56) * 75))
        return {'body': (turn(6 * w, 0, look * .3), (0, 0, -2.35 * (1 - up)), (1 + .05 * puff, 1 - .03 * puff, 1 + .05 * puff)), 'head': (turn(-14 * w - 3 * puff, 0, look * .8), (0, 0, 0)), 'arm.L': (turn(-62 * w, -8 * w, -14 * w), (0, 0, 0)), 'arm.R': (turn(-62 * w, 8 * w, 14 * w), (0, 0, 0))}
    clip(rig, 'Peek', 180, pose)


def hare():
    b = Batch(); ball(b, (0, .18, .50), (.33, .50, .36), 16, [SHADE, SNOW, SNOW, SNOW]); ball(b, (0, .72, .60), .15, 10, SNOW); b.tube([(.22 * cos(a), -.22 + .10 * sin(a), .72 + .20 * sin(a)) for a in [tau * i / 14 for i in range(16)]], .075, 6, [TEAL, YELLOW], None, True, False)
    h = Batch(); ball(h, (0, -.42, .92), (.26, .28, .25), 16, SNOW); [ball(h, (s * .08, -.66, .84), (.10, .08, .08), 10, 'ffffff') for s in (1, -1)]; ball(h, (0, -.73, .90), (.045, .035, .035), 8, PINK); [h.box((s * .026, -.70, .75), (.045, .03, .08), 'ffffff', None, .008) for s in (1, -1)]; eyes(h, .13, -.58, 1.00, .085, .02)
    ears = []
    for s in (1, -1): e = Batch(); ball(e, (s * .12, -.34, 1.48), (.085, .06, .40), 12, SNOW, turn(0, s * 8)); ball(e, (s * .12, -.385, 1.47), (.05, .035, .31), 10, PINK, turn(0, s * 8)); ears.append(e)
    f = Batch(); [ball(f, (s * .22, -.18, .14), (.09, .17, .10), 9, SNOW) for s in (1, -1)]; k = Batch(); [(ball(k, (s * .27, .38, .30), (.13, .24, .22), 10, [SHADE, SNOW, SNOW]), ball(k, (s * .27, .22, .08), (.10, .30, .08), 9, SNOW)) for s in (1, -1)]
    rig = make('Ski_Hare', [('body', None, (0, .3, .4), (0, .3, .8)), ('head', 'body', (0, -.25, .80), (0, -.4, 1.1)), ('ear.L', 'head', (.10, -.34, 1.12), (.12, -.34, 1.5)), ('ear.R', 'head', (-.10, -.34, 1.12), (-.12, -.34, 1.5)), ('front', 'body', (0, -.15, .35), (0, -.15, .1)), ('back', 'body', (0, .42, .36), (0, .42, .1))], [('body', b), ('head', h), ('ear.L', ears[0]), ('ear.R', ears[1]), ('front', f), ('back', k)])
    def pose(t):
        a = min(1, t / .66); up = 4 * a * (1 - a) * .75; v = 1 - 2 * a if t < .66 else 0; land = max(0, sin((t - .66) / .34 * pi)) if t > .66 else 0
        return {'body': (turn(-16 * v), (0, 0, up - .05 * land), (1 + .06 * land, 1, 1 - .12 * land)), 'head': (turn(10 * v), (0, 0, 0)), 'ear.L': (turn(-38 * v - 14 * land, 0, 0), (0, 0, 0)), 'ear.R': (turn(-30 * v - 24 * land), (0, 0, 0)), 'front': (turn(-46 * (1 - abs(2 * a - 1)) if t < .66 else 0), (0, 0, 0)), 'back': (turn(58 * (1 - abs(2 * a - 1)) if t < .66 else 0), (0, 0, 0))}
    clip(rig, 'Hop', 20, pose, 1)


def ibex():
    b = Batch(); ball(b, (0, .35, 1.85), (.62, 1.10, .66), 18, [CREAM, FUR, FUR, FUR]); ball(b, (0, 1.45, 2.05), (.12, .16, .22), 9, FUR2, turn(-30)); b.tube([(0, -.42, 2.02), (0, -.80, 2.45), (0, -.95, 2.78)], [.42, .32, .26], 12, FUR)
    for s in (1, -1):
        for y, z in ((-.25, 1.55), (.95, 1.55)): b.tube([(s * .34, y, z), (s * .36, y + (.03 if y < 0 else .12), .85), (s * .36, y, .20)], [.20, .125, .10], 9, FUR); b.lathe([(.14, .0), (.13, .16), (.10, .24)], 9, BLACK, at(s * .36, y - .03, 0))
    b.box((0, .35, 2.45), (1.02, 1.0, .10), RED, None, .04); [b.box((s * .52, .35, 2.12), (.09, 1.0, .62), RED, rot('Y', 0), .03) for s in (1, -1)]; [b.box((s * .57, .35, 1.86), (.05, 1.02, .10), CREAM, None, .01) for s in (1, -1)]      # a blanket: rides for children, 5 francs
    h = Batch(); ball(h, (0, -1.02, 3.00), (.30, .34, .32), 16, FUR); ball(h, (0, -1.38, 2.86), (.21, .30, .20), 14, CREAM); ball(h, (0, -1.63, 2.94), (.13, .07, .08), 10, BLACK); eyes(h, .19, -1.24, 3.13, .125, .02)
    for s in (1, -1):
        ball(h, (s * .40, -.92, 3.06), (.20, .06, .09), 10, FUR2, turn(0, s * 20)); path = [(s * (.14 + .30 * t * t), -.98 + 1.25 * sin(t * 2.0) * .85 + .1 * t, 3.22 + 1.45 * sin(t * 2.35) - .55 * t * t) for t in [i / 11 for i in range(12)]]; h.tube(path, [.135 - .0095 * i for i in range(12)], 8, [HORN, 'a67c4c'])
        h.box((s * .19, -1.34, 3.29), (.24, .08, .06), FUR2, None, .015)
    c = path = (-.30, -.10, 4.32); h.lathe([(.36, -.30), (.38, -.12), (.33, .10), (.20, .30), (.02, .38)], 16, [CREAM, TEAL, TEAL, TEAL], at(*c) @ turn(12, -22), True); ball(h, (-.44, -.02, 4.72), .15, 10, CREAM)
    j = Batch(); ball(j, (0, -1.34, 2.68), (.17, .25, .09), 12, CREAM); j.lathe([(.01, -.52), (.09, -.22), (.11, .0)], 8, FUR2, at(0, -1.42, 2.66)); j.tube([(.06, -1.55, 2.74), (.24, -1.72, 2.80), (.42, -1.80, 2.74)], .02, 5, '3d8f4a'); ball(j, (.45, -1.81, 2.74), .07, 8, YELLOW)
    rig = make('Ski_Ibex', [('body', None, (0, .3, 1.2), (0, .3, 2.0)), ('head', 'body', (0, -.90, 2.75), (0, -1.0, 3.3)), ('jaw', 'head', (0, -1.12, 2.80), (0, -1.5, 2.75))], [('body', b), ('head', h), ('jaw', j)])
    clip(rig, 'Chew', 120, lambda t: {'body': (turn(0, 1.2 * sin(tau * t)), (0, 0, 0)), 'head': (turn(5 * sin(tau * t), 4 * sin(tau * t + 1), 26 * sin(tau * t)), (0, 0, 0)), 'jaw': (turn(9 + 9 * sin(tau * t * 6), 0, 14 * sin(tau * t * 6 + 1.4)), (.03 * sin(tau * t * 6), 0, 0))})


def chough():
    b = Batch(); ball(b, (0, .05, 0), (.27, .52, .25), 14, NAVY); ball(b, (0, -.50, .16), (.21, .22, .20), 14, NAVY); b.lathe([(.075, 0), (.055, .16), (.006, .34)], 8, YELLOW, at(0, -.66, .15) @ rot('X', 100)); eyes(b, .12, -.62, .27, .085, .015)
    b.add([(-.10, .45, .03), (.10, .45, .03), (.26, 1.02, .02), (-.26, 1.02, .02), (-.10, .45, -.03), (.10, .45, -.03), (.26, 1.02, -.02), (-.26, 1.02, -.02)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], BLACK)
    for s in (1, -1): b.tube([(s * .10, .05, -.20), (s * .11, .0, -.42)], .028, 6, RED)
    w = Batch(); P = [(-.30, -.20), (.36, -.12), (0, .34)]; z0, z1 = -.72, -.40; w.add([(x, y - .02, z) for z in (z0, z1) for x, y in P], [[2, 1, 0], [3, 4, 5], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]], YELLOW, False, None, .02, (0, 0, (z0 + z1) / 2)); [ball(w, c, r, 8, 'd98a12') for c, r in (((-.05, -.18, -.60), .06), ((.17, -.14, -.50), .045), ((-.18, .02, -.52), .05), ((0, .02, -.40), .06))]
    wings = []
    for s in (1, -1):
        q = Batch(); q.add([(s * x, y, z) for x, y, z in ((.18, -.24, .07), (.72, -.32, .09), (1.22, -.10, .07), (1.30, .16, .05), (1.05, .30, .04), (.62, .34, .05), (.18, .30, .05), (.18, .02, -.02), (.72, .02, .00))], [[0, 1, 8, 7], [1, 2, 3, 8], [8, 3, 4, 5], [7, 8, 5, 6]] if s < 0 else [[7, 8, 1, 0], [8, 3, 2, 1], [5, 4, 3, 8], [6, 5, 8, 7]], NAVY); k = len(q.f); q.f += [f[::-1] for f in q.f[:k]]; q.c += [list(c) for c in q.c[:k]]; q.sm += q.sm[:k]; wings.append(q)
    rig = make('Ski_Chough', [('body', None, (0, 0, 0), (0, 0, .3)), ('wing.L', 'body', (.16, 0, .05), (.6, 0, .05)), ('wing.R', 'body', (-.16, 0, .05), (-.6, 0, .05)), ('cheese', 'body', (0, 0, -.40), (0, 0, -.7))], [('body', b), ('wing.L', wings[0]), ('wing.R', wings[1]), ('cheese', w)])
    clip(rig, 'Fly', 18, lambda t: {'body': (turn(4 * sin(tau * t)), (0, 0, -.12 * cos(tau * t + .6))), 'wing.L': (turn(0, -8 - 42 * cos(tau * t)), (0, 0, 0)), 'wing.R': (turn(0, 8 + 42 * cos(tau * t)), (0, 0, 0)), 'cheese': (turn(8 * sin(tau * t + 1)), (0, 0, .03 * cos(tau * t)))}, 1)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; marmot(); hare(); ibex(); chough(); shared.finish(); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'animals.blend'), compress=True)
    if 'pictures' in sys.argv: photo(HERE / 'animals.blend', HERE / 'renders/animals.jpg', (('Ski_Marmot', -4.2, 0, 0, 12), ('Ski_Hare', -1.6, 0, 0, 40), ('Ski_Ibex', 1.6, .6, 0, 38), ('Ski_Chough', 4.6, 0, 2.8, 35)), 128, (0, -18, 4), (0, 0, 2.4))
