"""The things that stand along Abandon Ship. Each function returns a Blender mesh. Z is up, the front is -Y, one unit is one metre.

Made with the cruise ship's own kit (ship_kit.py), so the race and the map look like one ship: same paints, same letters, colour in the points, no pictures to load.
What hangs on a wall has the wall at y = 0, its foot on the floor at z = 0, and the room in front of it at y < 0."""
import random as ran
from functools import lru_cache
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector as V
import ship_kit as k
from ship_kit import Plain, lathe, rgb, words, white, cream, navy, teal, aqua, coral, gold, wood, dark, pink, orange
HERE = Path(__file__).resolve().parent
STEEL, STEEL_DARK, RED, PLANK, PLANK_DARK, INK, FOAM, COPPER, LEAF, STRAW = 'cfdbe0', '8ba0ad', 'c7402f', 'd9a061', 'b9793f', '16263a', 'f4feff', 'd9824a', '3f9a4a', 'f0c95a'
SKIN = ('f2c49b', 'c98a5c', '8a5a3c', 'f7d6b8')
at = lambda x=0., y=0., z=0., turn=0., size=1.: Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(size, 4)


class Piece(Plain):
    """One mesh in the making, with two paints: enamel, and a lamp that glows. `m` moves everything that's drawn after it."""
    def __init__(b, name): Plain.__init__(b); b.name = name; b.m = Matrix(); b.lamp = False; b.lit = []; b.sheet = 'keep'
    def add(b, v, f, c, sm=False): f = list(f); Plain.add(b, [b.m @ V(p) for p in v], f, c, sm); b.lit += [b.lamp] * len(f)
    def use(b, other, m=Matrix()):
        """Another batch, put at m."""
        n = len(b.v); m = b.m @ m; b.v += [m @ V(p) for p in other.v]; b.f += [tuple(i + n for i in q) for q in other.f]; b.c += other.c; b.sm += other.sm; b.lit += getattr(other, 'lit', None) or [b.lamp] * len(other.f); return b
    def glow(b, draw): b.lamp = True; draw(); b.lamp = False
    def lines(b, rows, x=0., y=0., z=0., size=1., gap=1.35, most=None):
        """Words one under the other, facing -Y. rows: (text, colour) or (text, colour, size)."""
        for i, r in enumerate(rows): words(b, r[0], lambda u, w: V((x + u, y, z - i * gap * size + w)), size * (r[2] if len(r) > 2 else 1), r[1], most)
    def mesh(b):
        me = bpy.data.meshes.new(b.name); me.from_pydata([tuple(p) for p in b.v], [], b.f); me.materials.append(k.enamel); a = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT')
        c = np.ones((len(b.c), 4), 'f'); c[:, :3] = np.array(b.c); a.data.foreach_set('color', c.ravel()); me.polygons.foreach_set('use_smooth', np.asarray(b.sm, bool))
        if any(b.lit): me.materials.append(k.lamp); me.polygons.foreach_set('material_index', np.asarray(b.lit, 'i'))
        me.update(); return me


class Through(Plain):
    """The kit draws some of its shapes past add(). This way they pass through a Piece's own, which moves them."""
    add = staticmethod(lambda b, *a, **kw: b.add(*a, **kw) if isinstance(b, Piece) else Plain.add(b, *a, **kw))
k.Plain = Through


@lru_cache(None)
def part(name, *more): b = k.Batch('keep'); getattr(k, name)(b, *more); return b          # a piece of the ship's kit
def arch(b, w, h, c, y=0., n=10, z=0.): b.add([(-w, y, z), (w, y, z)] + [(w * cos(t), y, z + h - w + w * sin(t)) for t in np.linspace(0, pi, n)], [tuple(range(n + 2))], c)      # a flat window with a round top, w half as wide
def board(b, w, h, face=navy, edge=gold, deep=.34): b.box((0, 0, 0), (w + .5, deep, h + .5), edge, 0, .1); b.box((0, 0, 0), (w, deep + .1, h), face, 0, .06)
def person(b, m, coat, i=0, sit=False, arms=.5, hat=None):
    """A guest, or one of the crew: round, 1.8 m tall and calm."""
    old = b.m; b.m = old @ m; h = .55 if sit else .82
    for s in (-1, 1):
        if sit: b.pole((s * .17, 0, .52), (s * .19, -.5, .5), .13, INK, .11, 6); b.pole((s * .19, -.5, .5), (s * .19, -.52, .02), .1, INK, .1, 6)
        else: b.pole((s * .16, 0, 0), (s * .15, 0, h), .12, INK, .13, 6)
        b.pole((s * .36, 0, h + .56), (s * .42, -.42, h + .1 + arms * .6), .1, coat, .08, 6); b.ball((s * .42, -.45, h + .1 + arms * .62), .1, SKIN[i % 4], 6, 3)
    b.ball((0, 0, h + .34), (.38, .3, .46), coat, 9, 6); b.ball((0, -.02, h + 1.), .27, SKIN[i % 4], 9, 6); b.ball((0, .04, h + 1.1), (.28, .27, .22), ('3a2a22', 'e8c069', '222228', 'b0573a')[i % 4], 9, 4)
    if hat: b.pole((0, 0, h + 1.2), (0, 0, h + 1.38), .27, hat, .33, 9); b.pole((0, -.06, h + 1.18), (0, -.06, h + 1.22), .34, INK, .34, 9)
    b.m = old


# ---------------------------------------------------------------- signs and gates
def sign(word, small=None, w=13., h=2.5, face=navy, tone=white):
    """Hangs from the ceiling, 0 is its middle."""
    b = Piece('Sign • ' + word.split('.')[0].title()); lift = .32 if small else 0.; board(b, w, h, face)
    for y, t in ((-.24, 0), (.14, pi)): b.m = at(turn=t); words(b, word, lambda u, v: V((u, -.245, v + lift * h / 2.5)), h * (.42 if small else .5), tone, w * .9); small and words(b, small, lambda u, v: V((u, -.245, v - h * .31)), h * .17, gold, w * .9)
    b.m = Matrix()
    for s in (-1, 1): b.pole((s * w * .4, 0, h / 2 + .2), (s * w * .4, 0, h / 2 + 2.6), .08, STEEL, .08, 6)
    b.glow(lambda: [b.ball((x, -.1, h / 2 + .42), .16, 'ffe9a8', 7, 4) for x in np.linspace(-w * .46, w * .46, int(w / 1.6))]); return b.mesh()
def post(b, x, y, z0, z1, a=navy, c=white, w=2.6, n=7):
    """A pillar in stripes with a gold ball, like the gates on the map."""
    d = (z1 - z0) / n
    for i in range(n): b.box((x, y, z0 + d * (i + .5)), (w, w, d - .02), a if i % 2 == 0 else c, 0, .03)
    b.box((x, y, z1 + .15), (w + .5, w + .5, .4), gold, 0, .08); b.ball((x, y, z1 + 1.3), 1.1, gold, 12, 7)
def gate(w, word, small, a=coral, board_h=4.):
    """w: metres from the middle to a post. The beam hangs as high as on the plain gate."""
    b = Piece('Gate • ' + word.title())
    for s in (-1, 1): post(b, s * w, 0, -4., 16.4, a); k.life_ring(b, (s * w, -1.34, 7.6), (1, 0, 0), (0, 0, 1), 1.25, .3)
    b.m = at(0, 0, 13.2); board(b, 2 * w - 3, board_h, 'fff4dc', navy, 1.2)
    for t, y in ((0, -.66), (pi, -.56)): b.m = at(0, 0, 13.2, t); words(b, word, lambda u, v: V((u, y, v + .45)), 1.9, navy, 2 * w - 7); words(b, small, lambda u, v: V((u, y, v - 1.25)), .75, coral, 2 * w - 7)
    b.m = Matrix(); n = int((2 * w - 2) / 1.6)
    for i in range(n): x0, x1 = (-w + 1 + (2 * w - 2) * j / n for j in (i, i + 1)); c = a if i % 2 else white; b.add([(x0, 0, 17.4), (x1, 0, 17.4), (x1, -1.9, 16.5), (x0, -1.9, 16.5)], [(0, 1, 2, 3)], c); b.add([(x0, -1.9, 16.5), (x1, -1.9, 16.5), ((x0 + x1) / 2, -1.9, 15.9)], [(0, 1, 2)], c); b.add([(x0, 0, 17.4), (x1, 0, 17.4), (x1, 1.9, 16.5), (x0, 1.9, 16.5)], [(0, 1, 2, 3)], c)
    return b
def start_gate(w): b = gate(w, 'EVERYBODY OUT', 'NO NEED TO HURRY. BUT DO'); return b.mesh()
def finish_gate(w): return gate(w, 'FINISH', 'LAND! WE MEANT TO DO THAT', teal).mesh()
def corn_gate():
    """The corn map's gate, seen from the ship: WELCOME ASHORE."""
    b = Piece('Gate • Ashore')
    for s in (-1, 1):
        b.m = at(s * 17, 0, 0); lathe(b, [(2.5, -4), (2.5, .6), (1.9, .8), (1.9, 5), (1.9, 5), (1.9, 7.5), (1.9, 7.5), (1.9, 12), (1.9, 12), (1.9, 14.6), (1.9, 14.6), (1.9, 17.4), (0, 17.4)], 16, [INK, INK, white, white, teal, teal, white, white, teal, teal, white, white]); b.ball((0, 0, 18.3), 1.2, gold, 12, 7)
        for z in (6.2, 10): k.life_ring(b, (0, -1.95, z), (1, 0, 0), (0, 0, 1), 1.4, .36)
    b.m = at(0, 0, 15.9); b.box((0, 0, 0), (32, 1.6, 2.6), white, 0, .1); b.box((0, 0, -.9), (32, 1.7, 1.1), teal, 0, .05); board(b, 17, 2.2, white, STEEL, 2.1); words(b, 'WELCOME ASHORE', lambda u, v: V((u, -1.12, v)), 1.25, navy, 15.5)
    b.m = at(0, 0, 12.6); b.box((0, 0, 0), (12, .4, 1.4), gold, 0, .05); words(b, 'MIND THE CORN', lambda u, v: V((u, -.22, v)), .75, RED, 10.8); [b.pole((s * 4.5, 0, .7), (s * 4.5, 0, 2.), .07, INK, n=5) for s in (-1, 1)]; b.m = Matrix(); b.use(part('pennants', (-17, 0, 19.), (17, 0, 19.), -1.6, 1.4)); return b.mesh()
def barrier():
    b = Piece('LOCK Barrier'); n = 15
    for i in range(n): b.box((-14 + 2 * i, 0, 0), (1.98, .7, 7), coral if i % 2 else white, 0, .03)
    for y, t in ((-.4, 0), (.4, pi)): b.m = at(turn=t); b.box((0, -.38, .4), (19, .12, 3.), navy, 0, .03); words(b, 'NOT WITHOUT A TICKET', lambda u, v: V((u, -.46, v + .4)), 1.3, white, 17.5)
    return b.mesh()


# ---------------------------------------------------------------- what stands beside the road, and what flies away
def bollard(): b = Piece('PASS_Post'); lathe(b, [(.17, -.4), (.17, .35), (.17, .35), (.17, .8), (.17, .8), (.17, 1.2), (0, 1.2)], 8, [white, white, coral, coral, white, white]); b.ball((0, 0, 1.3), .2, gold, 8, 4); return b.mesh()
def pennant():
    b = Piece('Sail 0'); b.pole((0, 0, -.4), (0, 0, 6.1), .12, white, .09, 7); b.ball((0, 0, 6.2), .22, gold, 7, 4)
    for i in range(4): x0, x1 = i * .62, (i + 1) * .62; h = lambda x: 1.3 * (1 - x / 2.6) + .06; s = lambda x: .16 * sin(x * 2.6); b.add([(x0, s(x0), 4.65 - h(x0)), (x1, s(x1), 4.65 - h(x1)), (x1, s(x1), 4.65 + h(x1)), (x0, s(x0), 4.65 + h(x0))], [(0, 1, 2, 3)], orange if i % 2 == 0 else gold)
    return b.mesh()
def deckchair(): b = Piece('FLY_Chair'); b.use(part('lounger', coral), at(turn=pi / 2, size=.98)); return b.mesh()
def pot():
    b = Piece('FLY_Pot'); lathe(b, [(0, 0), (.55, 0), (.62, .12), (.62, .78), (.7, .82), (.7, .9), (.4, 1.06), (0, 1.12)], 14, [COPPER, COPPER, COPPER, 'f0a56a', 'f0a56a', STEEL, STEEL]); b.ball((0, 0, 1.18), .1, INK, 6, 3)
    for s in (-1, 1): b.box((s * .74, 0, .62), (.26, .36, .1), INK, 0, .03)
    return b.mesh()
def suitcase():
    b = Piece('FLY_Case'); b.box((0, 0, .56), (1.4, .5, .96), teal, 0, .12)
    for x in (-.45, .45): b.box((x, 0, .56), (.14, .54, .99), wood, 0, .03); b.box((x, 0, .06), (.16, .3, .12), INK, 0, .03)
    b.pole((-.2, 0, 1.02), (-.2, 0, 1.2), .04, INK, n=5); b.pole((.2, 0, 1.02), (.2, 0, 1.2), .04, INK, n=5); b.box((0, 0, 1.2), (.5, .09, .08), INK, 0, .02)
    for x, z, c in ((0, .7, gold), (-.15, .35, coral), (.2, .4, white)): b.box((x, 0, z), (.26, .53, .2), c, .1, .02)
    return b.mesh()
def cone():
    b = Piece('FLY_Cone'); b.box((0, 0, .05), (.76, .76, .1), orange, 0, .03); lathe(b, [(.28, .1), (.21, .38), (.21, .38), (.13, .68), (.13, .68), (.06, .98), (0, 1.)], 10, [orange, orange, white, white, orange, orange]); return b.mesh()


# ---------------------------------------------------------------- the sun deck
def funnel():
    """The map's funnel with its captain's cap. This time the counter counts in minutes."""
    b = Piece('Funnel'); r = 12.; F = lambda a, q, z: V((q * cos(a), q * sin(a), z))
    lathe(b, [(r, 0), (r, 22), (r, 22), (r, 23), (r, 23), (r, 38), (r, 38), (r, 39), (r, 39), (r, 44)], 40, [white, white, gold, gold, coral, coral, gold, gold, white])
    for z in (5, 11, 17): lathe(b, [(r, z), (r + .12, z + .1), (r + .12, z + .5), (r, z + .6)], 40, 'dfe5e2')
    lathe(b, [(r + .3, 43.4), (r + 1.4, 44.2), (r + 1.4, 48.4), (r + 1.6, 48.6), (r + 1.6, 49.2), (r + 5., 52.2), (r + 5.4, 53.6), (r + 4.4, 55.2), (r, 56.6), (5, 57.6), (0, 57.8)], 40, [navy, navy, gold, gold, white, white, 'fbf4e4', white, white, white])
    front = radians(-112); n = 22; b.rows([[F(front + t, r + 1.2 + q * 7.6 * cos(t * 1.12) ** .8, 44.6 - q * 2.) for t in np.linspace(-1.35, 1.35, n)] for q in (0, .35, .7, 1.)], INK, True); b.rows([[F(front + t, r + 1.2 + 7.62 * cos(t * 1.12) ** .8, 42.6 + h) for t in np.linspace(-1.35, 1.35, n)] for h in (-.7, .05)], gold, True)
    words(b, '7', lambda u, v: F(front + u / r, r + 1.5, 46.4 + v), 2.8, gold)
    for face in (radians(-112), radians(68)):                 # towards the start, and away from it
        S = lambda u, v, o=.2: F(face + u / r, r + o, v); W = 14.
        for i in range(16): u0, u1 = -W + 2 * W * i / 16, -W + 2 * W * (i + 1) / 16; b.add([S(u0, 24, .1), S(u1, 24, .1), S(u1, 37.2, .1), S(u0, 37.2, .1)], [(0, 1, 2, 3)], 'fff4dc')
        words(b, 'DAYS', lambda u, v: S(u - 8.6, 34.7 + v), 2., navy, 8, 1.2); [b.add([S(-12.6 + 2 * (q + e), 34.3 + .175 * (q + e) + z, .3) for e, z in ((0, 0), (1, 0), (1, .4), (0, .4))], [(0, 1, 2, 3)], coral) for q in range(4)]
        words(b, 'MINUTES', lambda u, v: S(u + 4.4, 34.7 + v + .04 * u), 2.2, coral, 15, 1.2); words(b, 'SINCE WE SANK', lambda u, v: S(u, 31.6 + v), 2.1, navy, 24, 1.2)
        for u0 in (-4.4, .2):
            for q in range(4): b.add([S(u0 + 1.05 * e, z, .16) for e, z in ((q, 24.7), (q + 1, 24.7), (q + 1, 30.1), (q, 30.1))], [(0, 1, 2, 3)], navy)
        words(b, '0', lambda u, v: S(u - 2.3, 27.4 + v, .26), 4., white, None, 1.); words(b, '4', lambda u, v: S(u + 2.3, 27.4 + v, .26), 4., white, None, 1.)
        words(b, 'STILL', lambda u, v: S(u - 9.4, 27.4 + v), 1.5, coral, 7, 1.); words(b, 'FINE', lambda u, v: S(u + 9.4, 27.4 + v), 1.5, coral, 7, 1.)
    for i in range(6): b.ball((-4 - i * 5.5, 2 + 1.6 * i, 60 + i * 4.4 + (i % 2) * 1.4), (3.2 + i * 1.3, 2.9 + i * 1.2, 2.5 + i), [white, 'f7f3ea'][i % 2], 12, 7)
    return b.mesh()
def house(door, top):
    """The front of the ship's house with a wide door in it. door: half its width. top: height of the ceiling above the origin."""
    b = Piece('House • front'); H = top + 6
    for s in (-1, 1):
        b.box((s * (door + 14), 0, (H - 8) / 2 - 4), (28, 2, H + 8), white, 0, .05)
        for f in range(4):
            z = top - 3.2 - 5.4 * f
            b.box((s * (door + 14), -1.3, z - 2.4), (28.2, .8, .4), teal if f % 2 else coral, 0, .05)
            for i in range(5): b.box((s * (door + 3.4 + 5.3 * i), -1.05, z), (3.3, .2, 2.9), navy if (i * 7 + f * 3) % 5 else 'ffd98a', 0, .03); b.box((s * (door + 3.4 + 5.3 * i), -1.1, z), (.16, .22, 2.9), white, 0, .01)
        for i in range(int((H + 2) / 2)): b.box((s * door, -.4, -3 + 2 * i), (1.6, 2.6, 1.98), navy if i % 2 else white, 0, .03)
    b.box((0, 0, H - 2.6), (2 * door + 58, 2.4, 7.), white, 0, .1); b.box((0, -.2, H - 6.3), (2 * door + 58, 2.6, .5), gold, 0, .05); b.box((0, -.2, H + 1.1), (2 * door + 58, 2.8, .7), navy, 0, .1)
    words(b, 'ABANDON SHIP', lambda u, v: V((u, -1.24, H - 2. + v)), 3.5, coral, 40); words(b, 'THIS WAY PLEASE. BRING THE CAR', lambda u, v: V((u, -1.24, H - 5. + v)), 1.05, navy, 40)
    for s in (-1, 1): k.life_ring(b, (s * 27, -1.25, H - 2.8), (1, 0, 0), (0, 0, 1), 1.9, .46)
    n = 30; w = 2 * door / n
    for i in range(n): x = -door + w * i; c = coral if i % 2 else white; b.add([(x, -1.2, H - 6.6), (x + w, -1.2, H - 6.6), (x + w, -3.6, H - 7.9), (x, -3.6, H - 7.9)], [(0, 1, 2, 3)], c); b.add([(x, -3.6, H - 7.9), (x + w, -3.6, H - 7.9), (x + w / 2, -3.6, H - 8.7)], [(0, 1, 2)], c)
    b.glow(lambda: [b.ball((x, -1.5, H - 6.1), .24, 'ffe9a8', 7, 4) for x in np.arange(-door - 26, door + 27, 2.6)]); return b.mesh()
def quartet():
    """They play whatever happens. 7 m wide."""
    b = Piece('Quartet'); b.box((0, .2, .18), (8.4, 4., .5), PLANK, 0, .05); b.box((0, .2, .06), (8.8, 4.4, .4), navy, 0, .05); b.m = at(0, 0, .43)
    for i, x in enumerate((-2.9, -1., 1., 2.9)):
        m = at(x, .5 - .25 * abs(x), 0, -x * .22, 1.35); old = b.m; person(b, m, INK, i, True, .75); b.m = old @ m; b.box((0, .05, .24), (.5, .5, .46), wood, 0, .04); b.box((0, -.27, 1.18), (.1, .1, .3), white, 0, .02)
        big = i > 1; p = V((0, -.62, .35)) if big else V((.28, -.42, 1.24)); s = 1. if big else .5; way = V((0, .35, 1)).normalized() if big else V((.75, -.5, .2)).normalized()
        b.ball(p + way * .28 * s, (.36 * s, .16 * s + .03, .34 * s), 'a5502a', 9, 5); b.ball(p + way * .72 * s, (.27 * s, .14 * s + .03, .28 * s), 'b9642f', 9, 5); b.pole(p + way * .8 * s, p + way * 1.75 * s, .05 * s + .01, INK, n=5); b.pole(p + way * .5 * s + V((-.6, -.2 * s - .1, .1)), p + way * .5 * s + V((.55, -.2 * s - .1, -.05)), .018, cream, n=4)
        b.m = old
        for z, w in ((1.5, .7),): b.pole((x * 1.05, -1.35, 0), (x * 1.05, -1.35, z), .04, STEEL_DARK, n=5); b.box((x * 1.05, -1.3, z + .2), (w, .06, .5), white, Matrix.Rotation(-.3, 3, 'X'), .01)
    b.m = Matrix(); b.box((0, -1.85, .32), (6.6, .08, .5), white, 0, .02); words(b, 'NO REQUESTS. NO BREAKS', lambda u, v: V((u, -1.9, .32 + v)), .3, navy, 6.2); return b.mesh()


# ---------------------------------------------------------------- the kitchen
def stove():
    b = Piece('Kitchen • stove'); b.box((0, -1.1, 1.2), (6.4, 2.1, 2.4), STEEL, 0, .08); b.box((0, -1.1, 2.45), (6.6, 2.3, .14), INK, 0, .04); b.box((0, -.1, 3.1), (6.6, .16, 1.4), STEEL, 0, .04)
    for x in (-2.1, 0, 2.1): b.box((x, -2.16, 1.1), (1.8, .1, 1.5), STEEL_DARK, 0, .05); b.glow(lambda: b.box((x, -2.2, 1.0), (1.3, .08, .8), 'ff9a3c', 0, .03)); b.box((x, -2.34, 1.72), (1.4, .1, .1), white, 0, .03); [b.pole((x + q, -2.14, 2.16), (x + q, -2.32, 2.16), .13, coral, .11, 8) for q in (-.5, 0, .5)]
    for x, r, h, c in ((-2.1, .82, 1.2, COPPER), (0., .95, .7, INK), (2.1, .75, 1.7, STEEL)):
        lathe(b, [(r, 2.55), (r, 2.55 + h), (r + .1, 2.6 + h), (r * .95, 2.66 + h)], 14, [c, 'f0a56a' if c == COPPER else white, c], (x, -1.15, 0)); b.box((x - r - .3, -1.15, 2.4 + h), (.6, .24, .16), INK, 0, .04); b.box((x + r + .3, -1.15, 2.4 + h), (.6, .24, .16), INK, 0, .04)
        b.pole((x, -1.15, 2.5 + h), (x, -1.15, 2.56 + h), r * .96, ('8fd0a0', 'ffc23c', 'ff7a5a')[int(x + 3) % 3], n=14)
    for i in range(3): b.ball((2.1 + .2 * i, -1.1, 5.2 + i * .9), .5 + .16 * i, FOAM, 8, 5)
    return b.mesh()
def plate_stack(i):
    """Dirty plates, taller than the car."""
    r = ran.Random(i); b = Piece('Kitchen • plates %d' % (i + 1))
    for x, n in ((-1.75, 15 + 3 * i), (0., 22 - 4 * i), (1.75, 11 + 4 * i)):
        dx = dy = 0.; lean = r.uniform(-.045, .045)
        for j in range(n): z = .28 * j; q = .82 - .003 * j; lathe(b, [(q * .55, z), (q, z + .2), (q * .98, z + .26), (q * .5, z + .14)], 12, [('e9eef0' if j % 4 else aqua), white if j % 5 else coral, 'f4f1e8'], (x + dx, -.98 + dy, 0)); dx += lean + r.uniform(-.03, .03); dy += r.uniform(-.02, .012)
    return b.mesh()
def fridge():
    b = Piece('Kitchen • fridge'); b.box((0, -1.1, 3.1), (3.6, 2.1, 6.2), aqua, 0, .35); b.box((0, -2.16, 1.5), (3.3, .12, 2.5), '6fe3e0', 0, .06); b.box((0, -2.16, 4.4), (3.3, .12, 3.0), '6fe3e0', 0, .06)
    for z, h in ((2.2, .9), (3.7, 1.2)): b.box((1.3, -2.36, z), (.14, .22, h), white, 0, .05)
    b.box((-.35, -2.25, 4.8), (1.7, .04, 1.5), white, .0, .01); b.lines([('ICE', navy), ('IS FULL', navy)], -.35, -2.29, 5.05, .36); b.box((-.5, -2.25, 1.6), (1.4, .04, .9), gold, 0, .01); b.lines([('NOT MINE', RED)], -.5, -2.29, 1.6, .2)
    for x, z, c in ((-1.1, 5.7, coral), (.5, 5.6, gold), (.9, 3.5, pink)): b.ball((x, -2.25, z), .14, c, 7, 4)
    return b.mesh()
def sink():
    """Ten metres of dishes, and soap down to the floor."""
    r = ran.Random(4); b = Piece('Kitchen • sink'); b.box((0, -1.15, 1.2), (10, 2.2, 2.4), STEEL, 0, .1); b.box((0, -1.15, 2.4), (10.3, 2.5, .3), white, 0, .08); b.box((0, -.12, 3.3), (10, .2, 1.6), 'a8dfe0', 0, .03)
    for x in (-2.6, 2.6): b.pole((x, -.4, 2.5), (x, -.4, 4.6), .16, gold, .16, 8); b.pole((x, -.4, 4.6), (x, -1.4, 4.9), .16, gold, .16, 8); b.pole((x, -1.4, 4.9), (x, -1.4, 4.3), .16, gold, .2, 8); [b.ball((x + s * .5, -.4, 3.), .22, coral if s < 0 else '3f7fd0', 8, 4) for s in (-1, 1)]
    for i in range(46): x = r.uniform(-4.6, 4.6); y = r.uniform(-2.2, -.5); b.ball((x, y, 2.55 + r.uniform(-.1, .5)), r.uniform(.35, .75), FOAM if i % 4 else 'd9f4f8', 8, 5)
    for i in range(14): b.ball((r.uniform(-4.6, 4.6), -2.45, r.uniform(.4, 2.4)), r.uniform(.2, .45), FOAM, 7, 4)
    for x, t in ((-3.7, .5), (-1.2, -.3), (1.1, .4), (3.8, -.5)): m = at(x, -1.3, 3.2) @ Matrix.Rotation(1.2, 4, 'X') @ Matrix.Rotation(t, 4, 'Y'); b.m = m; lathe(b, [(.0, 0), (.5, .02), (.95, .2), (.95, .26), (.5, .1)], 14, [white, white, teal, white]); b.m = Matrix()
    return b.mesh()
def king_window():
    """King Kelvin does the dishes, as on the map. He has got one done."""
    b = Piece('Kitchen • king'); R = 2.5; k.porthole(b, (0, -.05, 4.4), (1, 0, 0), R, '9fd3d8', gold, False); q = np.load(HERE / 'king-window.npz'); v = q['v'].astype(float) * (.47, .3, .47); n = len(b.v)
    b.v += [V((p[0] + .55, p[1] - .8, p[2] + 3.45)) for p in v]; b.f += [tuple(int(i) + n for i in f) for f in q['t']]; b.c += list((q['c'].astype(float) / 255.) ** 2.2); b.sm += [True] * len(q['t']); b.lit += [False] * len(q['t']); r = ran.Random(3)
    for i in range(20): b.ball((r.uniform(-1.9, 1.9), -r.uniform(.5, 1.2), 2.7 + r.uniform(-.25, .3)), r.uniform(.22, .46), FOAM, 7, 4)
    words(b, 'DISHES TO GO: 40 411', lambda u, w: V((u, -.12, 1.1 + w)), .72, coral, 10); return b.mesh()
def pan_rail():
    b = Piece('Kitchen • pans'); b.pole((-5, -.7, 6.4), (5, -.7, 6.4), .1, gold, .1, 7)
    for x in (-4.6, 4.6): b.pole((x, 0, 6.4), (x, -.7, 6.4), .08, gold, n=5)
    for i, (x, r, c) in enumerate(((-3.9, .8, COPPER), (-2.1, .55, INK), (-.6, .7, COPPER), (1., .5, STEEL_DARK), (2.4, .8, COPPER), (4.1, .55, INK))): b.box((x, -.62, 5.75), (.16, .1, 1.3), INK, 0, .03); b.m = at(x, -.62, 5.1 - r) @ Matrix.Rotation(pi / 2, 4, 'X'); lathe(b, [(0, -.18), (r * .85, -.18), (r, .2), (r * .92, .2), (r * .8, -.06), (0, -.06)], 14, [c, c, white, 'f0a56a' if c == COPPER else STEEL_DARK, c]); b.m = Matrix()
    return b.mesh()
def menu():
    b = Piece('Kitchen • menu'); b.box((0, -.15, 4.4), (6.6, .24, 4.6), wood, 0, .06); b.box((0, -.2, 4.4), (6., .24, 4.), '24483f', 0, .02); b.lines([('SOUP OF THE DAY', gold, .7), ('THE SEA', white, 1.3), ('FREE REFILLS', aqua, .7)], 0, -.34, 5.6, .9, 1.35, 5.4); return b.mesh()
def buffet_side(i):
    """The buffet the shortcut drives over: what's left of it stands beside it."""
    b = Piece('Buffet • part %d' % (i + 1)); b.box((0, 0, .55), (9, 2., 1.3), white, 0, .05); b.box((0, 0, 1.25), (9.4, 2.3, .14), cream, 0, .04); r = ran.Random(i)
    for s in (-1, 1): [b.add([(-4.5 + j * .9, s * 1.17, 1.2), (-3.6 + j * .9, s * 1.17, 1.2), (-4.05 + j * .9, s * 1.19, .5)], [(0, 1, 2)], coral if j % 2 else gold) for j in range(10)]
    if i == 0:
        lathe(b, [(1.3, 1.3), (1.2, 2.), (.85, 2.6), (.4, 2.85), (0, 2.8)], 14, ['ff5a7a', 'ff6f8c', 'ff8fa6', 'ffb3c2'], (-2.8, 0, 0)); b.ball((-2.8, 0, 3.), .22, 'e8283a', 8, 5); lathe(b, [(1.1, 1.3), (1.1, 1.75), (.8, 1.8), (.8, 2.25), (.5, 2.3), (.5, 2.7), (0, 2.7)], 16, [cream, pink, cream, pink, cream, pink], (.2, 0, 0))
        b.use(part('strawberry', .55), at(.2, 0, 2.7)); b.pole((3, 0, 1.3), (3, 0, 2.4), .5, 'e0a53a', .6, 10); [b.add([(3, 0, 2.35), (3 + .25 * cos(a + .5), .25 * sin(a + .5), 2.7), (3 + .8 * cos(a), .8 * sin(a), 3.7)], [(0, 1, 2)], LEAF) for a in [tau * j / 7 for j in range(7)]]
    else:
        lathe(b, [(1.5, 1.32), (1.6, 1.46), (1.2, 1.4), (0, 1.4)], 18, STEEL, (-2.4, 0, 0)); b.ball((-2.4, 0, 1.9), (1.3, .5, .55), coral, 12, 6); [b.ball((-2.4 + s * 1.5, -.5, 1.75), (.5, .3, .25), 'ff7a5a', 8, 4) for s in (-1, 1)]; [b.pole((-3.5, s * .15, 2.1), (-4.1, s * .5, 3.1), .05, coral, .02, 5) for s in (-1, 1)]
        for j in range(12): b.ball((1.2 + r.uniform(-.8, .8), r.uniform(-.7, .7), 1.55 + .3 * (j % 3)), .3, r.choice(['ffc52e', '7ac74f', 'ff7a1f', 'e8283a']), 7, 4)
        lathe(b, [(.5, 1.3), (.55, 1.9), (.2, 2.3), (.2, 2.9)], 12, ['2f6f52', '2f6f52', '3f8a68', gold], (3.5, 0, 0))
    return b.mesh()


# ---------------------------------------------------------------- the ballroom
def table(i):
    b = Piece('Ballroom • table %d' % (i + 1)); lathe(b, [(1.45, 0), (1.3, .95), (1.36, 1.0), (0, 1.0)], 18, [[white, 'fdeee0'][i % 2], coral, white], (0, 0, 0))
    for j in range(5): a = tau * j / 5 + i; b.pole((.95 * cos(a), .95 * sin(a), 1.), (.95 * cos(a), .95 * sin(a), 1.05), .24, aqua, .3, 9)
    b.pole((0, 0, 1.), (0, 0, 1.7), .07, gold, n=6); [b.pole((s * .3, 0, 1.6), (s * .3, 0, 2.), .06, white, n=5) for s in (-1, 1)]; b.pole((-.34, 0, 1.6), (.34, 0, 1.6), .05, gold, n=5); b.glow(lambda: [b.ball((s * .3, 0, 2.1), (.07, .07, .14), 'ffd070', 6, 3) for s in (-1, 1)])
    for a in (.6, 3.7): c = V((2. * cos(a), 2. * sin(a), 0)); b.m = at(*c, a - pi / 2); b.box((0, 0, .5), (.8, .8, .14), coral, 0, .04); b.box((0, .38, 1.05), (.8, .12, 1.1), gold, 0, .04); [b.box((x, y, .22), (.09, .09, .44), gold, 0, .01) for x in (-.33, .33) for y in (-.33, .33)]; b.m = Matrix()
    return b.mesh()
def piano():
    """A grand piano on its way downhill. Its stool is ahead of it."""
    b = Piece('Ballroom • piano'); rim = [(-1.5, -1.4), (1.5, -1.4), (1.5, .2), (1.2, 1.4), (.4, 2.3), (-.5, 2.6), (-1.2, 2.4), (-1.5, 1.8)]; n = len(rim)
    b.add([(x, y, z) for z in (1.1, 1.75) for x, y in rim], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], INK); b.add([(x * .92, y * .94, 1.77) for x, y in rim], [tuple(range(n))], 'c8923c')
    m = Matrix.Translation((-1.5, 0, 1.8)) @ Matrix.Rotation(-.75, 4, 'Y'); b.add([m @ V((x + 1.5, y, 0)) for x, y in rim] + [m @ V((x + 1.5, y, .12)) for x, y in rim], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], '223a56'); b.pole((1.2, .2, 1.7), (.45, .2, 3.3), .05, gold, n=5)
    b.box((0, -1.62, 1.35), (2.9, .55, .3), INK, 0, .04); b.box((0, -1.68, 1.53), (2.6, .36, .08), white, 0, .01); [b.box((-1.2 + .18 * i, -1.6, 1.6), (.09, .22, .08), INK, 0, .01) for i in range(14) if i % 7 not in (2, 6)]
    for x, y in ((-1.2, -1.1), (1.2, -1.1), (-.5, 1.9)): b.pole((x, y, .15), (x, y, 1.1), .1, INK, .16, 7); b.ball((x, y, .12), .14, gold, 6, 3)
    b.pole((.6, -3.4, 0), (.6, -3.4, .6), .1, INK, n=6); b.pole((.6, -3.4, .6), (.6, -3.4, .78), .5, coral, .5, 12); return b.mesh()
def champagne(): b = Piece('Ballroom • champagne'); b.use(part('champagne_tower'), at(size=1.35)); return b.mesh()
def bandstand():
    b = Piece('Ballroom • banner'); b.box((0, -.25, 5.), (12, .2, 2.6), coral, 0, .05); b.box((0, -.3, 5.), (11.5, .2, 2.1), 'fff4dc', 0, .03); words(b, 'TONIGHT: LAST DANCE', lambda u, w: V((u, -.42, 5.35 + w)), .9, navy, 10.8); words(b, 'THE FLOOR IS ALREADY MOVING', lambda u, w: V((u, -.42, 4.3 + w)), .42, coral, 10.8); return b.mesh()
def chandelier():
    """Hangs 7.5 m above the road and comes down when somebody asks for it."""
    b = Piece('DROP Chandelier'); R = lambda a, r, z, s=1.: V((r * cos(a), r * s * sin(a), z)); b.pole((0, 0, 1.4), (0, 0, 4.4), .3, gold, .3, 10); b.ball((0, 0, 1.4), .8, gold, 12, 7); b.ball((0, 0, 3.3), (1., 1., .6), gold, 12, 6)
    for rx, s, z, n in ((6.6, .58, 1., 22), (3.6, .62, 2.7, 14)):
        for i in range(n): a, c = tau * i / n, tau * (i + 1) / n; b.pole(R(a, rx, z, s), R(c, rx, z, s), .3, gold, n=7); b.pole(R(a, rx, z, s), R(a, rx, z + .9, s), .2, white, .16, 6); b.glow(lambda: b.ball(R(a, rx, z + 1.2, s), (.18, .18, .36), 'ffdf8a', 7, 4)); b.ball(R(a + .5 * tau / n, rx, z - .55, s), (.16, .16, .36), 'd9f7ff', 5, 3)
        for i in range(6): a = tau * i / 6 + .3; b.pole((0, 0, z + .4), R(a, rx, z, s), .16, 'e0a21c', .14, 6)
    return b.mesh()


# ---------------------------------------------------------------- the cabins
DOORS = [('701', coral, 'DO NOT DISTURB'), ('702', teal, 'PLEASE MAKE UP BOAT'), ('703', navy, 'SEA VIEW: SOON'), ('704', coral, 'GONE SWIMMING'), ('705', teal, 'SEA VIEW: NEW'), ('706', gold, 'WAKE ME ON LAND')]
def door(i):
    number, c, note = DOORS[i]; b = Piece('Cabin door %s' % number); lit = i in (2, 4); b.box((0, -.1, 2.75), (3.9, .24, 5.7), white, 0, .08); b.box((0, -.18, 2.65), (3.1, .2, 5.2), INK if i == 3 else c, 0, .04)
    if i == 3:                                                             # this one stands open, and water runs out
        b.m = at(-1.55, -.2, 0, -1.9); b.box((1.5, 0, 2.65), (3., .16, 5.2), c, 0, .04); b.m = Matrix(); b.add([(-1.4, -.32, .4), (1.4, -.32, .4), (1.9, -2.6, .06), (-1.7, -2.6, .06)], [(0, 1, 2, 3)], aqua); b.add([(-1.5, -.3, 2.2), (1.5, -.3, 1.7), (1.5, -.3, .1), (-1.5, -.3, .1)], [(0, 1, 2, 3)], '3fb4dc')
    else:
        for z in (1.4, 3.4): b.box((0, -.3, z), (2.3, .08, 1.5), k.mix(c, 'ffffff', .22), 0, .03)
        b.ball((1.2, -.42, 2.4), .17, gold if c != gold else INK, 8, 5); b.box((1.0, -.42, 1.75), (.75, .05, .95), white, .0, .02); words(b, note, lambda u, w: V((1.0 + u, -.46, 1.75 + w)), .12, RED, .66)
    b.pole((0, -.25, 4.55), (0, -.4, 4.55), .5, white, .5, 16); words(b, number, lambda u, w: V((u, -.42, 4.55 + w)), .36, navy, .85)
    b.box((2.55, -.2, 3.9), (.24, .4, .24), gold, 0, .04); b.glow(lambda: b.ball((2.55, -.45, 4.2), (.26, .26, .4), 'ffe2a0', 8, 5)); return b.mesh()
def trolley():
    b = Piece('Cabin trolley'); b.box((0, 0, .3), (2.6, 1.3, .16), RED, 0, .05); [b.ball((x, y, .14), .15, INK, 7, 4) for x in (-1.1, 1.1) for y in (-.5, .5)]
    for y in (-.55, .55): P = [V((-1.2, y, .3)), V((-1.2, y, 1.7)), V((-.8, y, 2.4)), V((0, y, 2.6)), V((.8, y, 2.4)), V((1.2, y, 1.7)), V((1.2, y, .3))]; [b.pole(p, q, .07, gold, n=6) for p, q in zip(P, P[1:])]
    b.pole((0, -.55, 2.6), (0, .55, 2.6), .07, gold, n=6)
    for x, z, w, h, c in ((-.6, .75, 1.1, .75, teal), (.55, .7, 1.1, .65, coral), (-.3, 1.4, 1.3, .5, gold), (.4, 1.95, .9, .5, navy)): b.box((x, 0, z), (w, .8, h), c, 0, .07); b.box((x, 0, z), (.14, .84, h + .02), wood, 0, .01)
    return b.mesh()
def bed():
    b = Piece('Cabin bed'); b.box((0, 0, .5), (3.4, 4.4, .6), wood, 0, .06); b.box((0, 0, .95), (3.2, 4.2, .5), white, 0, .14); b.box((0, -.6, 1.1), (3.4, 3., .4), coral, 0, .12); [b.box((0, -1.6 + .8 * i, 1.14), (3.44, .3, .4), white, 0, .08) for i in range(3)]; b.box((0, 2.2, 1.4), (3.7, .3, 2.6), teal, 0, .1)
    for s in (-1, 1): b.box((s * .8, 1.5, 1.35), (1.3, .8, .34), cream, 0, .14)
    b.ball((0, 1.35, 1.55), .32, SKIN[0], 9, 6); b.ball((0, .3, 1.3), (.7, 1.5, .42), coral, 10, 6); b.box((0, 1.12, 1.62), (.62, .1, .16), navy, 0, .03); return b.mesh()      # somebody sleeps through it all, with a mask on
def bathtub():
    b = Piece('Cabin bathtub'); lathe(b, [(1.1, .35), (1.5, .8), (1.65, 1.5), (1.72, 1.55), (1.5, 1.5)], 18, [white, white, gold, white]); b.pole((0, 0, 1.34), (0, 0, 1.4), 1.52, 'bfeef4', n=18); [b.ball((1.1 * cos(a), 1.1 * sin(a), .3), .2, gold, 7, 4) for a in (.7, 2.3, 3.9, 5.5)]; r = ran.Random(2)
    for i in range(14): a = r.uniform(0, tau); q = r.uniform(.4, 1.4); b.ball((q * cos(a), q * sin(a), 1.5), r.uniform(.2, .42), FOAM, 7, 4)
    b.use(rubber(), at(.3, -.3, 1.45, 2.3, .13)); return b.mesh()
def doorway(w):
    """Between two cabins: a wide double door that somebody has opened with a car."""
    b = Piece('Cabin doorway'); [b.box((s * w, 0, 4.4), (1.2, 1.2, 9.2), teal, 0, .1) for s in (-1, 1)]; [b.box((s * w, 0, 1. + 2.4 * i), (1.26, 1.26, .5), gold, 0, .05) for s in (-1, 1) for i in range(4)]; b.box((0, 0, 9.4), (2 * w + 1.4, 1.3, 1.3), teal, 0, .1); b.box((0, -.1, 9.4), (6.4, 1.4, .9), white, 0, .04); words(b, 'SORRY', lambda u, v: V((u, -.82, 9.4 + v)), .6, coral)
    for s in (-1, 1): b.m = at(s * (w + .5), 0, 0, s * .5); b.box((s * 1.7, .5, 4.2), (3.4, .2, 8.2), cream, 0, .04); [b.box((s * 1.7, .5, z), (2.4, .3, 2.6), coral, 0, .04) for z in (2.2, 5.8)]; b.m = Matrix()
    return b.mesh()


# ---------------------------------------------------------------- the stairwell
def portrait(i):
    """The first six ships, each on its best day."""
    b = Piece('Portrait %d' % (i + 1)); b.box((0, -.12, 4.3), (5., .26, 4.), gold, 0, .1); b.box((0, -.18, 4.3), (4.3, .26, 3.3), '8fd6ea', 0, .02); y = -.33; b.add([(-2.15, y, 2.65), (2.15, y, 2.65), (2.15, y, 3.75), (-2.15, y, 3.75)], [(0, 1, 2, 3)], '2f86b8')
    lean = (.35, .9, 1.4, -.5, -1.1, 3.1)[i]; m = Matrix.Translation((0, y - .02, 3.9)) @ Matrix.Rotation(lean, 4, 'Y'); Q = lambda pts, c, o=0.: b.add([m @ V((x, -.015 * o, z)) for x, z in pts], [tuple(range(len(pts)))], c)
    Q([(-1.3, .1), (-1., -.5), (1., -.5), (1.5, .1)], RED); Q([(-1.35, .1), (1.5, .1), (1.6, .3), (-1.35, .3)], white, 1); Q([(-.9, .3), (.8, .3), (.8, .65), (-.9, .65)], cream, 1); Q([(-.3, .65), (.15, .65), (.1, 1.2), (-.25, 1.2)], coral, 1)
    b.add([(-2.15, y - .06, 2.65), (2.15, y - .06, 2.65), (2.15, y - .06, 3.45), (1., y - .06, 3.6), (0, y - .06, 3.4), (-1.1, y - .06, 3.6), (-2.15, y - .06, 3.45)], [tuple(range(7))], '3f9fd0')
    b.box((0, -.2, 1.75), (4.2, .16, .7), navy, 0, .04); words(b, 'UNSINKABLE %d' % (i + 1), lambda u, w: V((u, -.3, 1.75 + w)), .38, gold, 3.8); return b.mesh()
def broken_stairs(w):
    """The grand staircase, or the top of it. It hangs under the edge and ends in the air."""
    b = Piece('Stairs • broken'); r = ran.Random(5)
    for j in range(9):
        z, y = -1.2 - .62 * j, -.8 - 1. * j; lo, hi = -w + r.uniform(0, 1.2 + j * .5), w - r.uniform(0, 1.2 + j * .7); b.box(((lo + hi) / 2, y, z), (hi - lo, 1.05, .6), cream, 0, .04); b.box((0, y - .02, z + .04), (7., 1.1, .6), coral, 0, .03); [b.box((s * 3.6, y - .02, z + .05), (.3, 1.12, .6), gold, 0, .02) for s in (-1, 1)]
    for s in (-1, 1): [b.pole((s * (w - .8), -.8 - j, -1. - .62 * j), (s * (w - .8), -.8 - j, .1 - .62 * j), .12, white, .08, 6) for j in range(0, 7, 1)]; b.pole((s * (w - .8), -.4, .35), (s * (w - .8), -7., -3.7), .14, gold, n=7); b.ball((s * (w - .8), -.4, .5), .36, gold, 9, 5)
    return b.mesh()


# ---------------------------------------------------------------- the car deck
def car(b, c=coral, kind=0):
    """A toy car, 4.4 m long, its nose towards -Y."""
    L = 2.2; b.box((0, 0, .72), (1.86, 2 * L, .62), c, 0, .16)
    if kind == 0: b.box((0, .25, 1.28), (1.6, 2.2, .66), navy, 0, .2); b.box((0, .3, 1.6), (1.44, 1.7, .12), c, 0, .05)
    elif kind == 1: b.box((0, .3, 1.6), (1.84, 3.7, 1.3), cream, 0, .16); b.box((0, .2, 1.72), (1.88, 3.2, .56), navy, 0, .05); b.box((0, .3, 2.3), (1.8, 3.6, .16), c, 0, .06); b.box((0, .4, 2.55), (.6, 2.6, .16), gold, 0, .07)
    else: b.box((0, .6, 1.2), (1.5, 1.3, .4), INK, 0, .1); b.box((0, -.2, 1.35), (1.5, .08, .55), 'bfeaf2', Matrix.Rotation(-.4, 3, 'X'), .02); b.box((0, .75, 1.32), (1.3, .3, .7), cream, 0, .08)
    for x in (-.9, .9):
        for y in (-1.35, 1.35): b.pole((x - .16, y, .42), (x + .16, y, .42), .42, INK, .42, 11); b.pole((x - .18, y, .42), (x + .18, y, .42), .2, white, .2, 8)
    b.box((0, -L, .52), (1.8, .16, .2), white, 0, .05); b.box((0, L, .52), (1.8, .16, .2), white, 0, .05); b.glow(lambda: [b.ball((s * .62, -L - .02, .84), (.2, .08, .2), 'fff0b0', 8, 4) for s in (-1, 1)]); [b.box((s * .66, L + .01, .86), (.34, .08, .18), RED, 0, .02) for s in (-1, 1)]
def parked(i): c = (coral, aqua, gold, pink, '7ac74f', '3f7fd0')[i]; b = Piece('Parked car %d' % (i + 1)); car(b, c, i % 3); return b.mesh()
def cargo_car():
    """The parked car above the road. Its chain holds, more or less."""
    b = Piece('DROP Car'); b.m = at(0, 0, .2, pi / 2, 2.55); car(b, gold, 1); b.m = Matrix(); [b.box((x, 0, 3.4), (.5, 5.4, .3), coral, 0, .05) for x in (-3, 3)]; b.box((0, -2.5, 2.), (3.2, .1, .8), white, 0, .02); words(b, 'PARKED', lambda u, w: V((u, -2.57, 2. + w)), .5, RED); return b.mesh()
def cargo_boat():
    b = Piece('DROP Lifeboat'); n = 15; sec = [(x, 2.7 * sqrt(max(1 - (x / 7.4) ** 4, .02))) for x in np.linspace(-7., 7., n)]
    b.rows([[V((x, r * 1. * sin(t), 3. - 2.6 * cos(t) * (r / 2.7) ** .5)) for t in np.linspace(-pi / 2, pi / 2, 11)] for x, r in sec], orange, True); b.rows([[V((x, r * 1.05 * cos(t), 3. + 1.1 * (r / 2.7) * sin(t))) for t in np.linspace(0, pi, 11)] for x, r in sec], white, True); [b.ball((x, s * (2.72 * sqrt(max(1 - (x / 7.4) ** 4, .02))), 2.8), (.6, .16, .2), coral, 7, 4) for x in np.linspace(-6, 6, 9) for s in (-1, 1)]
    for s in (-1, 1): words(b, 'ALSO UNSINKABLE', lambda u, w: V((-s * u if s > 0 else u, s * (2.78 - .12 * (u / 6) ** 4 * 4), 1.95 + w)), .85, white, 11.)
    b.box((0, 0, .32), (12, .3, .3), RED, 0, .05); [b.ball((s * 7., 0, 3.), (.35, .95, 1.1), white, 9, 6) for s in (-1, 1)]; return b.mesh()
def leak(i):
    """A window that has given up. The bucket is a start."""
    b = Piece('Leak %d' % (i + 1)); k.porthole(b, (0, -.05, 4.6), (1, 0, 0), 1.1, '2f8fc4', gold, False); n = 12; P = [V((0, -.1 - 3.1 * t, 4.6 + .9 * t - 5. * t * t)) for t in np.linspace(0, 1, n)]
    for r, c, o in ((.46, '7fdcf2', 0), (.26, FOAM, .3)): b.rows([[p + V((r * (.7 + .5 * j / n) * cos(a), 0, r * (.7 + .5 * j / n) * sin(a) + o * .5)) for a in [tau * q / 7 for q in range(7)]] for j, p in enumerate(P)], c, True, True)
    e = P[-1]; lathe(b, [(.8, .0), (1.05, .95), (.95, .95), (.9, .6), (0, .6)], 12, [coral, white, coral, '7fdcf2'], (e.x, e.y, .02)); r = ran.Random(i)
    for j in range(9): a = tau * j / 9; b.ball((e.x + 1.05 * cos(a), e.y + 1.05 * sin(a), .8 + r.uniform(-.2, .5)), r.uniform(.14, .34), FOAM, 6, 3)
    b.box((2.9, -.12, 3.), (2.5, .16, 1.1), gold, 0, .03); b.lines([('LEAK %d' % (i + 3), navy), (('MANAGED', 'NOTED', 'ALMOST DRY')[i], RED, .6)], 2.9, -.24, 3.2, .42); return b.mesh()
def rubber():
    """The ship's iceberg: a rubber duck. 11 m long, it looks along -Y."""
    b = Piece('Rubber duck'); Y_ = 'ffd21f'; b.ball((0, 0, 2.2), (3.9, 5.2, 3.), Y_, 22, 12); b.rows([[V((0, 4. + 2.6 * t, 3.4 + 2.2 * t ** 1.5)) + V((1.7 * (1 - t) * cos(a), 0, 1.3 * (1 - t) * sin(a))) for a in [tau * i / 10 for i in range(10)]] for t in (0, .35, .7, 1.)], Y_, True, True)
    b.ball((0, -3., 6.6), (2.75, 2.7, 2.6), Y_, 20, 12); b.ball((0, -5.7, 6.2), (1.45, 1.35, .42), orange, 14, 6); b.ball((0, -5.5, 5.85), (1.2, 1.1, .3), 'e8641a', 12, 5)
    for s in (-1, 1): b.ball((s * 1.25, -5.0, 7.5), (.62, .5, .8), white, 12, 7); b.ball((s * 1.3, -5.42, 7.5), (.34, .22, .5), INK, 10, 6); b.ball((s * 1.4, -5.6, 7.75), .13, white, 6, 4); b.ball((s * 3.6, .8, 2.9), (.9, 2.9, 1.7), 'ffc400', 14, 8)
    return b
def big_duck(): b = Piece('Giant duck'); b.use(rubber()); return b.mesh()
def pillar_sign(text, small): b = Piece('Deck sign • ' + text); b.box((0, -.1, 4.6), (4.6, .16, 4.6), gold, 0, .05); b.box((0, -.15, 4.6), (4.1, .16, 4.1), navy, 0, .03); words(b, text, lambda u, w: V((u, -.26, 5.0 + w)), 2., white, 3.6); words(b, small, lambda u, w: V((u, -.26, 3.2 + w)), .5, gold, 3.6); return b.mesh()


# ---------------------------------------------------------------- the beach and the fields
def castle():
    b = Piece('Beach • castle'); c, d = 'f0cf8a', 'dcb268'
    for x, y, r, h in ((0, 0, 2.2, 3.2), (3., .6, 1.2, 3.8), (-3., .4, 1.2, 3.4), (0, 2.6, 1.2, 4.8)): lathe(b, [(r * 1.15, -.4), (r, h), (r * 1.15, h), (r * 1.15, h + .3), (0, h + .3)], 14, [c, d, c, d], (x, y, 0)); [b.box((x + r * cos(a), y + r * sin(a), h + .55), (.5, .5, .6), c, a, .05) for a in [tau * i / 6 for i in range(6)]]
    b.pole((0, 2.6, 5.), (0, 2.6, 7.4), .08, white, n=6); b.add([(0, 2.6, 7.3), (0, 2.6, 6.3), (1.5, 2.6, 6.8)], [(0, 1, 2)], coral); arch(b, .7, 1.7, 'a87f42', -2.35, z=-.2); return b.mesh()
def queue():
    """The queue for the buffet. It has moved ashore in good order."""
    b = Piece('Beach • queue'); r = ran.Random(8); coats = [coral, teal, gold, pink, aqua, white, navy, orange]
    for i in range(12): person(b, at(1.2 * i, .25 * sin(i * 1.7), 0, pi / 2 + r.uniform(-.3, .3), 1.15 + .1 * (i % 3)), coats[i % 8], i, False, r.uniform(.2, .7), [None, cream, None, gold][i % 4])
    for i in range(7): b.pole((2.2 * i - .4, -1.1, 0), (2.2 * i - .4, -1.1, 1.1), .06, gold, n=6); b.ball((2.2 * i - .4, -1.1, 1.15), .1, gold, 6, 3); i < 6 and [b.pole((2.2 * i - .4 + 2.2 * t / 4, -1.1, 1. - .35 * sin(pi * t / 4)), (2.2 * i - .4 + 2.2 * (t + 1) / 4, -1.1, 1. - .35 * sin(pi * (t + 1) / 4)), .05, RED, n=5) for t in range(4)]
    b.m = at(-1.8, 0, 0); b.pole((0, 0, 0), (0, 0, 2.8), .08, white, n=6); b.box((0, -.1, 3.), (3.4, .14, 1.4), white, 0, .04); b.lines([('BUFFET', navy), ('OPENS AT SEVEN', coral, .55)], 0, -.19, 3.25, .55, 1.25, 3.); b.m = Matrix(); return b.mesh()
def beach_set(i):
    b = Piece('Beach • set %d' % (i + 1)); b.use(part('parasol', (coral, teal, gold)[i], 3.), at(size=1.3)); b.use(part('lounger', (aqua, pink, coral)[i]), at(-2., -1.4, 0, pi / 2 + .2, 1.3)); b.use(part('lounger', (gold, aqua, teal)[i]), at(2., -1.2, 0, pi / 2 - .15, 1.3)); person(b, at(2., -1.3, .3, 0, 1.2), (coral, gold, pink)[i], i, True, .2, cream); return b.mesh()
def palm(): b = Piece('Beach • blown palm'); b.use(part('blown_palm'), at(size=1.7)); return b.mesh()
def duck_boat(i): b = Piece('Duck boat %d' % (i + 1)); b.use(part('duck_boat', (gold, coral)[i])); person(b, at(-.5, -.55, 1.2, pi / 2), (teal, navy)[i], i, True, .4, cream); person(b, at(-.5, .55, 1.2, pi / 2), (coral, gold)[i], i + 1, True, .4); return b.mesh()
def lifeboat(): b = Piece('Lifeboat on cranes'); b.use(part('boat_hanging', 'ALSO UNSINKABLE')); return b.mesh()
def wreck(i): b = Piece('Wreck %d' % (i + 1)); b.use(part('wreck', str(i + 1), (.25, .4, .3, -.2, .35, -.3)[i], i)); return b.mesh()
def cloud(i): b = Piece('Cloud %d' % (i + 1)); b.use(part('cloud', i)); return b.mesh()
def barn():
    b = Piece('Field • barn'); w, l, h = 9., 15., 9.; prof = [(-w, 0), (-w, h), (-w * .62, h + 5), (0, h + 8), (w * .62, h + 5), (w, h), (w, 0)]
    for s in (-1, 1): b.add([(x, s * l, z) for x, z in prof], [tuple(range(7))], 'b03a30')
    for i, (p, q) in enumerate(zip(prof, prof[1:])): c = 'b03a30' if i in (0, 5) else navy; e = 1.02 if c == navy else 1.; b.add([(p[0] * e, -l * e, p[1]), (q[0] * e, -l * e, q[1]), (q[0] * e, l * e, q[1]), (p[0] * e, l * e, p[1])], [(0, 1, 2, 3)], c)
    b.box((0, -l - .1, 3.6), (7.4, .3, 7.2), white, 0, .02); [b.box((s * 1.8, -l - .2, 3.5), (3.2, .3, 6.6), 'b03a30', 0, .02) for s in (-1, 1)]; b.box((0, -l - .1, 12.), (3.2, .3, 3.2), 'ffd98a', 0, .02)
    for y in (-8, 0, 8): b.box((-w - .1, y, 5.), (.3, 2.6, 2.8), 'ffd98a', 0, .02); b.box((w + .1, y, 5.), (.3, 2.6, 2.8), 'ffd98a', 0, .02)
    lathe(b, [(4, 0), (4, 21), (4, 21), (2.6, 24), (0, 25)], 16, [STEEL, coral, coral, coral], (w + 8, 4, 0)); return b.mesh()
def trees(i):
    r = ran.Random(20 + i); b = Piece('Field • trees %d' % (i + 1))
    for j in range(7):
        x, y = r.uniform(-15, 15), r.uniform(-9, 9)
        if j % 3: h = r.uniform(12, 19); lathe(b, [(.5, -1), (1.6, 1.5), (2., h * .4), (1.4, h * .75), (0, h)], 9, ['4a7f4a', '3f7a4a', '5a9a55', '7fb060'], (x, y, 0))
        else: b.pole((x, y, -1), (x, y, 5), .6, '8a5a3c', .5, 7); b.ball((x, y, 8), (5., 5., 4.), '5a9a4f', 11, 7); b.ball((x + 2, y + 1, 10), (3.4, 3.4, 3.), '79b35a', 10, 6)
    return b.mesh()
def scarecrow():
    """He waves at the ship. He has been told it wouldn't come this far."""
    b = Piece('Field • scarecrow'); b.pole((0, 0, -1), (0, 0, 7.), .22, wood, n=7); b.pole((-3.2, 0, 5.2), (3.2, 0, 6.4), .18, wood, n=7); b.box((0, 0, 4.9), (2.2, 1.1, 2.6), coral, 0, .25); b.ball((0, 0, 7.3), (1.1, 1., 1.1), 'f0cf8a', 12, 8)
    for s, z in ((-1, 5.35), (1, 6.1)): b.pole((s * .9, 0, z), (s * 2.7, 0, z + s * .3), .42, coral, .5, 8); [b.pole((s * 2.8, 0, z + s * .3), (s * 3.7, .3 * j, z + s * .4 + .3 * j), .07, STRAW, .02, 4) for j in (-1, 0, 1)]
    lathe(b, [(2.1, 7.9), (2.15, 8.), (1., 8.05), (.9, 9.2), (0, 9.4)], 14, [navy, navy, white, white]); lathe(b, [(1.02, 8.05), (1., 8.4)], 14, gold); [b.ball((s * .38, -.92, 7.45), .15, INK, 7, 4) for s in (-1, 1)]; b.box((0, -1., 6.95), (.8, .1, .12), INK, 0, .02); [b.box((s * .5, 0, 2.8), (.8, .9, 2.), navy, 0, .2) for s in (-1, 1)]
    b.box((0, -.6, 5.), (1.5, .1, .8), white, 0, .02); b.lines([('PARKING', navy), ('FULL', RED)], 0, -.67, 5.2, .24); return b.mesh()
def corn(near=True):
    """Three by three metres of corn, in the dress of the corn field: whole plants beside the road, simple ones further in."""
    r = ran.Random(6); b = Piece('Corn near' if near else 'Corn')
    for i in range(9):
        x, y = (i % 3 - 1) * 1.05 + r.uniform(-.25, .25), (i // 3 - 1) * 1.05 + r.uniform(-.25, .25); h = r.uniform(1.75, 2.35); a0 = r.uniform(0, tau); tone = r.uniform(0, .5); gold_, deep = k.mix('f2d468', 'dcae45', tone), k.mix('c9a94a', '9aa04a', tone)
        if not near:
            R = lambda q, z, e=0.: [V((x + q * cos(a0 + tau * j / 4 + e), y + q * sin(a0 + tau * j / 4 + e), z)) for j in range(4)]; lo, up = R(.2, -.3), R(.62, h * .55, .4); n = [*lo, *up, V((x, y, h))]
            b.add(n, [(j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j) for j in range(4)] + [(4 + j, 4 + (j + 1) % 4, 8) for j in range(4)], [rgb('7f8a3a')] * 4 + [deep] * 4 + [gold_]); continue
        b.pole((x, y, -.3), (x, y, h * .9), .055, '9aa04a', .03, 3)
        for j in range(5):
            a = a0 + 2.4 * j; z = h * (.22 + .14 * j); L = r.uniform(.75, 1.05); d, e = V((cos(a), sin(a), 0)), V((-sin(a), cos(a), 0)) * .13; p, q = V((x, y, z)), V((x, y, z + .42)) + d * L * .5; b.add([p, q - e, q + e, V((x, y, z + .05)) + d * L], [(0, 1, 2), (1, 3, 2)], [deep, gold_, gold_, gold_])
        a = a0 + 1.; c = V((x + .12 * cos(a), y + .12 * sin(a), h * .5)); b.add([c, c + V((.09 * cos(a + 1.5), .09 * sin(a + 1.5), .22)), c + V((.1 * cos(a), .1 * sin(a), .22)), c + V((0, 0, .5))], [(0, 1, 2), (1, 3, 2)], 'e8893a')
        for j in range(3): a = a0 + 2.1 * j; t = V((x, y, h * .88)); b.add([t, t + V((.05 * cos(a + 1.6), .05 * sin(a + 1.6), .1)), t + V((.24 * cos(a), .24 * sin(a), .42))], [(0, 1, 2)], 'f7e3a0')
    return b.mesh()
def stubble():
    """The same piece of corn after somebody has mown it: stumps up to the ankle, and the stalks lying flat between them."""
    r = ran.Random(8); b = Piece('Corn stubble')
    for i in range(9):
        x, y = (i % 3 - 1) * 1.05 + r.uniform(-.3, .3), (i // 3 - 1) * 1.05 + r.uniform(-.3, .3); tone = k.mix('f2d98a', 'd9b45e', r.uniform(0, 1)); b.pole((x, y, -.3), (x, y, r.uniform(.12, .26)), .06, 'c9ad62', .05, 3)
        for j in range(2):
            a = r.uniform(0, tau); d, e = V((cos(a), sin(a), 0)) * r.uniform(.7, 1.1), V((-sin(a), cos(a), 0)) * .08; q = V((x, y, .07 + .03 * j)); b.add([q - d - e, q - d + e, q + d + e * .4, q + d - e * .4], [(0, 3, 2, 1)], tone)
    return b.mesh()
