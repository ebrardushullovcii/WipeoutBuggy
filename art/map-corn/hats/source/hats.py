"""Three hats for the water tank, won on the corn field. They sit where the nine others sit (art/tank-hats/places.json): the origin is the middle of the opening, one unit is one metre, the front is -Y.

  python hats/source/hats.py [name] [px] [samples]     quick pictures into pieces/work
  python hats/source/hats.py build                     hats/corn-hats.blend, from art/map-corn"""
import sys
sys.path[:0] = ['pieces/source']
from rig import *

FOIL = ('c9d3dc', 'aab6c4', 'e4ebf0', '93a0b2')
# The bounce of all hats, one line for every third frame: height, lean to the front, to the side, how flat.
BOUNCE = [(0, 0, 0, 1), (.17, .01, -.01, .91), (1.43, .13, -.1, 1.08), (1.72, .17, -.13, 1.04), (.73, .1, -.05, 1), (.09, -.04, .06, .91), (.53, -.06, .07, 1.03), (.14, -.02, 0, .96), (0, .01, 0, 1), (0, .01, 0, 1.01), (0, 0, 0, 1)]


def hat(name):
    m = Model('Hat_' + name); m.part('Root'); b = m.part('Hat', (0, 0, 0), 'Root')
    def bounce(p, t):
        if p != 'Hat': return None
        q = t * 10; i = min(9, int(q)); f = q - i; h, x, y, s = [a + (c - a) * f for a, c in zip(BOUNCE[i], BOUNCE[i + 1])]; w = 1 / s ** .6
        return shift(0, 0, h) @ turn(degrees(x), degrees(y)) @ Matrix.Diagonal((w, w, s, 1))
    m.clip('Hat_Bounce', 1., bounce); return m, b


def tin_foil():
    """So nobody can read the tank's thoughts. The dish on top is only for the weather."""
    m, b = hat('TinFoil'); r = Random(8); n = 22; rings = []
    for z, w in ((-.9, 7.2), (-.2, 7.0), (.5, 6.0), (2.2, 5.5), (4.2, 4.5), (6.2, 3.2), (8.0, 1.9), (9.4, .55)): rings.append([(w * (1 + r.uniform(-.055, .055)) * cos(t), w * (1 + r.uniform(-.055, .055)) * sin(t), z + r.uniform(-.28, .28)) for t in np.arange(n) * tau / n])
    v = [p for q in rings for p in q]
    for k in range(len(rings) - 1):
        for j in range(n):
            q = [k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j]
            for tri in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]): b.add([v[i] for i in tri], [[0, 1, 2]], FOIL[r.randrange(4)], False)
    b.add(rings[0] + [(x * .8, y * .8, z + .3) for x, y, z in rings[0]], [[j, n + j, n + (j + 1) % n, (j + 1) % n] for j in range(n)], '7d8898', False)
    b.tube([(0, 0, 9.0), (.25, 0, 10.4), (.1, 0, 11.0)], [.28, .22, .2], 8, INK)      # the dish
    D = at(.1, -.2, 11.6) @ rot('Z', -24) @ rot('X', 58); b.lathe([(.3, -.3), (1.6, -.1), (2.8, .7), (3.3, 1.5), (3.4, 1.62), (3.2, 1.62), (2.6, .9), (1.5, .2), (.02, 0)], 20, [STEEL, STEEL, STEEL, RED, RED, CREAM, CREAM, CREAM], D, True, (True, False))
    for k in range(3): t = k * tau / 3 + .5; b.tube([(3.2 * cos(t), 3.2 * sin(t), 1.55), (0, 0, 3.7)], .11, 5, INK, D)
    b.ball((0, 0, 3.8), .5, RED, 10, 7, 1., D)
    N = at(0, -5.75, 2.6) @ rot('X', -16); b.box((0, 0, 0), (4.6, .16, 2.3), 'ffe26a', N @ rot('Y', 5), .05); b.write('NICE TRY,', .82, INK, N @ rot('Y', 5) @ at(0, -.14, .5), 0, wide=4.0); b.write('MARTIANS', .82, RED, N @ rot('Y', 5) @ at(0, -.14, -.48), 0, wide=4.0)
    for s in (-1, 1): b.box((s * 1.95, -.1, 1.02), (1.3, .1, .5), 'f3ead2', N @ rot('Y', 5) @ at(0, 0, 0), .02)
    return m


def hens_nest():
    """Somebody has moved in, and it isn't for rent."""
    m, b = hat('HensNest'); r = Random(3)
    b.lathe([(4.6, -.4), (6.4, .1), (7.0, 1.4), (6.7, 2.5), (5.6, 2.9), (4.9, 2.3), (3.5, 1.7), (.02, 1.5)], 24, ['a9782f', 'c9962f', 'd9ab3f', 'e2b84a', 'c9962f', 'a9782f', '8d6226'], None, True, (True, False))
    for k in range(80):
        t = r.uniform(0, tau); w = r.uniform(5.6, 7.0); z = r.uniform(.3, 2.8); d = r.choice((-1, 1)) * r.uniform(.2, .42); a = (w * cos(t), w * sin(t), z); c = ((w + .55) * cos(t + d), (w + .55) * sin(t + d), z + r.uniform(-.5, .75)); mid = ((w + .75) * cos(t + d / 2), (w + .75) * sin(t + d / 2), (a[2] + c[2]) / 2); b.tube([a, mid, c], [.13, .15, .05], 4, r.choice(('e2b84a', 'f3d880', 'c9962f', 'b0802c')))
    for x, y, z, t, c in ((-2.9, -3.3, 2.6, 24, 'fdf3dc'), (3.1, -3.2, 2.6, -20, 'f3d9b8'), (3.9, .8, 2.6, 10, 'fdf3dc')): b.lathe([(.05, -1.4), (.85, -1.0), (1.15, -.2), (.95, .75), (.5, 1.4), (.05, 1.62)], 14, c, at(x, y, z) @ rot('Y', t), True)
    b.box((-2.9, -4.35, 2.7), (.9, .1, .3), 'e9b48a', at(0, 0, 0), .04)               # one has a plaster already
    # The hen: round, red comb, one eyebrow up
    H = at(-.1, 1.0, 2.2); W = 'fdf6ea'
    b.lathe([(1.2, -.3), (2.9, .5), (3.35, 1.9), (2.8, 3.4), (1.7, 4.9), (1.35, 6.2), (1.3, 7.2), (.9, 8.1), (.05, 8.4)], 18, W, H @ Matrix.Diagonal((.95, 1.1, 1, 1)), True)
    for s in (-1, 1):
        b.lathe([(.05, -1.6), (.55, -1.0), (.75, 0), (.5, 1.2), (.05, 1.8)], 10, 'e9d9bf', H @ at(s * 3.0, .2, 2.0) @ rot('X', 62) @ Matrix.Diagonal((.6, 1.7, 1, 1)), True)
        b.ball((s * .62, -1.12, 6.9), .55, 'ffffff', 12, 8, 1.1, H); b.ball((s * .60, -1.58, 6.85), .24, INK, 8, 6, 1., H)
        b.beam((s * 1.05, -1.62, 7.75 + (.25 if s > 0 else -.12)), (s * .22, -1.75, 7.5 + (.1 if s > 0 else -.1)), .2, 'b0522a', H, .04); b.ball((s * .28, -1.55, 5.2), .42, RED, 9, 6, 1.5, H)
    b.lathe([(.55, 0), (.42, .5), (.04, 1.3)], 10, ORANGE, H @ at(0, -1.25, 6.2) @ rot('X', 98), False)
    for y, z, q in ((-.7, 8.2, .55), (0, 8.55, .72), (.75, 8.3, .55)): b.ball((0, y, z), q, RED, 10, 7, 1.15, H @ Matrix.Diagonal((.55, 1, 1, 1)))
    for k in (-1, 0, 1): b.lathe([(.05, 0), (.62, .9), (.5, 2.2), (.05, 3.0)], 9, [W, 'e9d9bf', W], H @ at(k * .6, 2.8, 2.6) @ rot('Y', k * 22) @ rot('X', -38) @ Matrix.Diagonal((1, .45, 1, 1)), True)
    for a in (0, 1): b.box((0, -3.72 + .02 * a, 1.55), ((3.2, .14, 1.1), (3.0, .16, .92))[a], (GOLD, CREAM)[a], H @ rot('X', -5), .05)
    b.write('OCCUPIED', .58, RED, H @ rot('X', -5) @ at(0, -3.84, 1.55), 0, wide=2.7); return m


def hay_bale():
    """Fresh out of the combine, with a pitchfork, and with somebody who was in it."""
    m, b = hat('HayBale'); r = Random(5)
    b.lathe([(6.3, 0), (6.5, .5), (6.5, 4.7), (6.2, 5.3)], 26, ['c9962f', 'e2b84a', 'c9962f'], None, False, (True, False))
    for k in range(6): b.lathe([(6.2 - k, 5.3), (5.75 - k, 5.42), (5.2 - k, 5.3)], 26, ['f3d880', 'dcb04a'], None, False, (False, False))
    for z in (1.3, 3.9): b.lathe([(6.56, z - .16), (6.7, z), (6.56, z + .16)], 26, RED, None, False, (False, False))
    for k in range(60): t = k * 2.399; z = .3 + 4.7 * ((k * .618) % 1); d = r.uniform(-.12, .12); b.tube([(6.4 * cos(t), 6.4 * sin(t), z), (7.2 * cos(t + d), 7.2 * sin(t + d), z + r.uniform(-.3, .6))], [.12, .03], 4, r.choice(('f3d880', 'e2b84a')))
    P = at(2.6, 1.4, 4.8) @ rot('Y', 20) @ rot('X', -8); b.tube([(0, 0, 0), (0, 0, 8.2)], .24, 8, WOOD, P); b.tube([(-1.1, 0, .9), (1.1, 0, .9)], .2, 6, STEEL, P); b.lathe([(.36, 7.6), (.36, 8.5)], 8, RED, P)
    for x in (-1.1, 0, 1.1): b.tube([(x, 0, .9), (x, 0, -.6)], .15, 6, STEEL, P)
    # Two feet and one flip-flop out of the top, still waving; and two eyes out of the front
    for s, c in ((-1, 'dba070'), (1, 'dba070')):
        b.tube([(-2.2 + s * .7, -1.0, 5.0), (-2.2 + s * .95, -1.0, 7.0), (-2.2 + s * 1.3, -1.3, 8.6)], [.72, .6, .45], 9, c); F = at(-2.2 + s * 1.36, -1.75, 9.0) @ rot('X', 24) @ rot('Y', s * 12); b.ball((0, 0, 0), .62, c, 10, 7, .5, F @ Matrix.Diagonal((.8, 1.9, 1, 1)))
        for k in range(4): b.ball((-.33 + k * .22, -1.16, .05), .17, c, 6, 4, 1., F)
        if s > 0: b.box((0, -.1, .42), (1.15, 2.7, .22), '3fb8b0', F, .08); b.tube([(-.45, .3, .3), (0, -.7, -.4), (.45, .3, .3)], .1, 5, 'f2c53d', F)
    for s in (-1, 1): b.ball((s * .85, -6.3, 2.75), .82, 'ffffff', 14, 9, 1.1); b.ball((s * .72, -7.03, 2.7), .34, INK, 9, 6); b.beam((s * 1.5, -6.95, 4.05), (s * .35, -7.0, 3.85 + .15 * s), .26, '7a4a22')
    return m


HATS = dict(TinFoil=tin_foil, HensNest=hens_nest, HayBale=hay_bale)

if __name__ == '__main__':
    import look
    names = [a for a in sys.argv[1:] if a in HATS] or list(HATS); num = [int(a) for a in sys.argv[1:] if a.isdigit()] + [500, 8][len([a for a in sys.argv[1:] if a.isdigit()]):]
    if 'build' in sys.argv:
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = FPS; mat = county_paint(); mat.name = 'County_hats'
        for i, f in enumerate(HATS.values()): m = f(); mat = bpy.data.materials['County_hats']; o, rig = m.build(mat); rig.location.x = i * 18; print('HAT', m.name, m.count(), 'triangles')
        mat.name = 'County_show'; paint_all(); mat.name = 'County_hats'; bpy.data.images['corn-pieces'].name = 'corn-hats'
        for q in list(bpy.data.fonts): bpy.data.fonts.remove(q)
        bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('hats/corn-hats.blend'), compress=True, relative_remap=True)
    else:
        for n in names: look.shoot('hat-' + n, num[0], num[1], [(HATS[n](), None, 1, (0, 0, .9), 0, 1.)], (0, 0, 5), 21, 26, 16, 1., 60)
