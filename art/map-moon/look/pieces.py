"""The things that stand on the moon, each one a function that returns a Blender mesh. Z is up, the front is -Y, one unit is one metre.

Made with the tools of the coast's storm tide (map-coast/pieces/storm-tide/source/kit.py), where the Big Cheese comes from. Colour sits in the points, in a layer called Dye, so there are no pictures to load. Only two paints: one for everything, one that glows.
A race can use them as well: import this file and call the function, or take the mesh out of moon-look.blend."""
import sys
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector as V
sys.path.append(str(Path(__file__).resolve().parents[2] / 'map-coast/pieces/storm-tide/source'))
import kit
from kit import Shape, ball, bend, carve, blob, capsule, letters, loft, mix, rgb, shade, sculpt, smax, smin, smooth, through, tube
from paint import BLUSH, BROW, CHEESE, CREAM, DEEP, HOLE, INK, LIP, MOLD, NOSE, PALE, RED, RIND, TEAL, TEAL_DARK, TONGUE, WHITE
STEEL, STEEL_DARK, NIGHT, WOOD, WOOD_DARK, POP, LILAC, SEA, LAND = 'b9c3d6', '6f7a98', '2a3352', 'c98a4a', '8a5426', 'fff0c4', 'a99ad0', '1f86c8', '4fb04a'
rng = np.random.default_rng(7)


def paint_(): return material('Moon paint', .45)
def rough_(): return material('Moon cheese', .7)
def glow_(): return material('Moon glow', .5, 1.)


def material(name, rough, glow=0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = kit.material(name, rough); m.use_backface_culling = False
    if glow: b = m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(next(n for n in m.node_tree.nodes if n.type == 'VERTEX_COLOR').outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    return m


class Piece:
    """Collects shapes, then becomes one mesh. Edges with a bigger angle than sharp stay sharp."""
    def __init__(p, name, sharp=38): p.name = name; p.parts = []; p.sharp = sharp
    def add(p, *shapes, mat=None): p.parts += [(s, mat or paint_()) for s in shapes]; return p
    def mesh(p):
        whole = Shape().add(*[s for s, _ in p.parts]); me = whole.mesh(p.name); mats = []
        for _, m in p.parts:
            if m not in mats: mats.append(m); me.materials.append(m)
        me.polygons.foreach_set('material_index', np.concatenate([np.full(len(s.f), mats.index(m)) for s, m in p.parts]).astype('i')); me.polygons.foreach_set('use_smooth', np.ones(len(whole.f), bool)); me.set_sharp_from_angle(angle=radians(p.sharp))
        a = me.color_attributes.new('Dye', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(whole.c, 0, 1), np.ones(len(whole.v))].astype('f').ravel()); me.update(); return me


# ---------------------------------------------------------------- simple shapes
def turn(s, axis, deg, at=(0, 0, 0)): at = np.array(at, float); s.v = (s.v - at) @ np.array(Matrix.Rotation(radians(deg), 3, axis)).T + at; return s
def move(s, x=0, y=0, z=0): s.v = s.v + (x, y, z); return s
def copies(s, n, axis='Z', at=(0, 0, 0)): return Shape().add(*[turn(s.copy(), axis, 360 * i / n, at) for i in range(n)])


def box(p, size, colour, chamfer=.06):
    v = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * size; f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    s = Shape(v, f)
    if chamfer: s = through(s, ('BEVEL', dict(width=min(chamfer, .45 * min(size)), segments=1, limit_method='ANGLE', angle_limit=.6)))
    return move(s, *p).paint(colour)


def lathe(profile, n, colour=None, stripes=None):
    """Turns (radius, height, colour) round Z, from the bottom up. stripes: a second colour for every other piece of the way round, k pieces wide."""
    s = loft([[(r * cos(tau * i / n), r * sin(tau * i / n), z) for i in range(n)] for r, z, *_ in profile], True, True); c = [q[2] if len(q) > 2 else colour for q in profile]; s.c[:] = rgb(colour or c[0]); s.c[:len(c) * n] = np.repeat([rgb(q) for q in c], n, 0); s.c[-2:] = rgb(c[0]), rgb(c[-1])
    if stripes:
        other, k = stripes; i = np.r_[np.tile(np.arange(n), len(profile))]; v, f, col = [], [], []
        for t in s.f:                                   # every face gets its own points, so stripes have a clean edge
            j = min(q % n for q in t if q < len(i)) if not {q % n for q in t if q < len(i)} >= {0, n - 1} else n - 1; o = len(v); v += [s.v[q] for q in t]; f.append((o, o + 1, o + 2)); col += [rgb(other) if (j // k) % 2 else s.c[q] for q in t]
        s = Shape(v, f, np.array(col))
    return s


def rod(a, b, r, colour, n=8, r1=None): return tube([V(a), V(b)], [r, r if r1 is None else r1], n).paint(colour)
def disc(x, z, r, y, colour, n=20, squash=1.): c = V((x, y, z)); s = Shape([c] + [(x + r * cos(tau * i / n), y, z + r * squash * sin(tau * i / n)) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]); return s.paint(colour)      # looks to the front
def text(t, high, p, colour, deep=.1): return move(letters(t, high, deep, 1), *p).paint(colour)
def both(s): return Shape().add(s, turn(s.copy(), 'Z', 180))


def dirt(s, reach=2., deep=DEEP, w=.45, only=None):
    """A darker shade in creases and near the ground, so things look heavy."""
    a = shade(s, reach); s.c = mix(s.c, deep, w * np.clip((.75 - a) / .75, 0, 1)); return s


def board(lines, size, face=CREAM, ink=INK, rim=RED, high=None, z=0., legs=None):
    """A sign on two thin poles. Lines are written one below the other."""
    w, h = size; out = [box((0, 0, z), (w, .22, h), rim, .05), box((0, -.09, z), (w - .3, .16, h - .3), face, .02)]; high = high or [min(.62, (h - .6) / len(lines) * .74)] * len(lines); y = z + (sum(high) + .26 * (len(lines) - 1)) / 2
    for t, k in zip(lines, high):
        s = text(t, k, (0, 0, 0), ink, .06); wide = np.ptp(s.v[:, 0]); s.v[:, 0] *= min(1, (w - .7) / wide); out.append(move(s, 0, -.2, y - k / 2)); y -= k + .26
    if legs: out += [rod((q * w * .36, .16, -legs), (q * w * .36, .16, z + h * .4), .09, WOOD_DARK, 7) for q in (-1, 1)]
    return out


# ---------------------------------------------------------------- landmarks
def swan():
    """The pedal boat rocket: a swan from the boating lake with two rockets for legs. Its shape goes over road and legs of the plain one: x is the way through, the legs stand at y = -11 and 11."""
    p = Piece('Swan rocket'); L = 'c9d8ea'
    hull = lambda P: smin(smin(blob(P, (0, 0, 10.4), (2.7, 12.6, 2.5)), blob(P, (0, -9.5, 11.4), (2.2, 4., 1.7)), 1.2), blob(P, (0, 5, 11), (2.9, 6, 2.2)), 1.)
    s = carve(lambda P: smax(hull(P), -blob(P, (0, .4, 13.6), (1.75, 4.3, 2.5)), .3), (-4, -14.5, 7), (4, 14, 15), .32, 2600); low = np.clip((10.2 - s.v[:, 2]) / .5, 0, 1); inside = (abs(s.v[:, 0]) < 1.9) & (abs(s.v[:, 1] - .4) < 4.4) & (s.v[:, 2] > 10.9); s.c = mix(WHITE, TEAL, low); s.c = mix(s.c, L, .7 * inside); p.add(dirt(s, 3., '6a86b0', .5))
    neck = smooth([(0, 8.8, 11.6), (0, 11.4, 13.6), (0, 11.2, 16.6), (0, 9.2, 18.4), (0, 9.4, 20.6)], 7); p.add(tube(neck, np.interp(np.linspace(0, 1, len(neck)), [0, .3, .75, 1], [1.7, 1.15, .95, 1.]), 14, X_).paint(WHITE))
    head = Shape(); head.add(ball((0, 10.0, 21.0), (1.45, 1.9, 1.5), 3).paint(WHITE)); beak = loft([[(cos(tau * i / 12) * r * 1.1, 11.3 + d, 20.75 + sin(tau * i / 12) * r * .72 - d * .12) for i in range(12)] for r, d in ((.85, 0), (.9, .7), (.62, 1.8), (.12, 2.7))]).paint('ff9a2a'); head.add(beak, ball((0, 11.75, 21.35), (.75, .5, .5), 2).paint(INK))
    for q in (-1, 1):
        head.add(ball((q * 1.12, 10.9, 21.55), (.42, .52, .6), 2).paint(WHITE), ball((q * 1.38, 11.15, 21.5), (.2, .3, .36), 2).paint(INK), ball((q * 1.5, 11.32, 21.68), .1, 1).paint(WHITE))
        rows = [[(q * (2.75 + .5 * sin(pi * u) * (1 - .3 * k)), 4.5 - 12.5 * u, 12.6 + 1.6 * sin(pi * min(1, u * 1.5)) - k * (2.5 - 1.3 * u)) for u in np.linspace(0, 1, 9)] for k in np.linspace(0, 1, 5)]; wing = loft(rows, False, False); wing = through(wing, ('SOLIDIFY', dict(thickness=.45, offset=0))); wing.c = mix(WHITE, 'ffb4c0', np.clip((11.5 - wing.v[:, 2]) / 2, 0, .8)); p.add(wing)
        # the legs: boosters, thin where cars pass
        y = q * 11; prof = [(1.0, -1.5, STEEL_DARK), (1.42, .35, STEEL_DARK), (1.05, 1.5, STEEL_DARK), (1.42, 1.9, STEEL), (1.42, 2.6, STEEL), (1.42, 2.62, WHITE), (1.45, 8.2, WHITE), (1.9, 8.6, RED), (1.9, 9.4, RED), (1.5, 12.2, RED), (.85, 14.2, RED), (.2, 15.2, RED)]; leg = lathe(prof[5:7], 16, WHITE, (RED, 2)); p.add(move(lathe(prof[:6], 16), 0, y, 0), move(leg, 0, y, 0), move(lathe(prof[7:], 16), 0, y, 0))
        for k in range(4): fin = Shape([(1.3, -.12, 3.2), (1.3, .12, 3.2), (1.3, -.12, 6.6), (1.3, .12, 6.6), (2.5, -.12, 1.3), (2.5, .12, 1.3), (2.5, -.12, 3.6), (2.5, .12, 3.6)], [(0, 4, 6), (0, 6, 2), (1, 7, 5), (1, 3, 7), (2, 6, 7), (2, 7, 3), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4)]).paint(TEAL); p.add(move(turn(fin, 'Z', 45 + 90 * k), 0, y, 0))
    head.v = (head.v - (0, 9.6, 20.2)) * 1.45 + (0, 9.6, 20.6); p.add(head)
    for k, (y, z, r) in enumerate(((-13.1, 12.6, .9), (-13.4, 13.4, .75), (-12.7, 14, .6))): p.add(turn(ball((0, y, z), (r * .8, 1.9, r * .55), 2).paint(WHITE), 'X', -28, (0, -12, z)))
    for x in (-.85, .85): p.add(box((x, -1.7, 12.1), (1.4, .45, 2.1), RED, .15), box((x, -.9, 11.35), (1.4, 1.5, .4), RED, .12))
    for x, y in ((-1.9, -3), (1.9, -3), (-1.9, 3.4), (1.9, 3.4)): p.add(rod((x, y, 12), (x, y, 16.4), .1, STEEL, 6))
    roof = [[(x, y, 16.4 + .9 * sin(pi * (x + 2.4) / 4.8)) for x in np.linspace(-2.4, 2.4, 9)] for y in np.linspace(-4, 4.2, 9)]; s = through(loft(roof, False, False), ('SOLIDIFY', dict(thickness=.14))); p.add(stripe(s, 1, 1.03, RED, WHITE, -4))
    for q in (90, -90): p.add(*[turn(move(k, 0, -2.5, 8.1), 'Z', q) for k in board(['PEDAL HARDER'], (10.4, 1.75), CREAM, INK, RED, [1.05])])
    return p.mesh()


X_ = V((1, 0, 0))


def stripe(s, axis, wide, a, b, start=0.):
    """Two colours in turn along an axis. Faces get points of their own, so the edge is clean."""
    t = s.v[s.f]; k = np.floor((t.mean(1)[:, axis] - start) / wide).astype(int) % 2; return Shape(t.reshape(-1, 3), np.arange(t.shape[0] * 3).reshape(-1, 3), np.repeat(np.where(k[:, None] == 0, rgb(a), rgb(b)), 3, 0))


def lever():
    """The lever for gravity, like on the bridge of a ship: LOW, HIGH and WHY. Stands over the plain post, which is 2.2 m wide."""
    p = Piece('Lever'); Z0 = 17.
    p.add(lathe([(4.2, -2, NIGHT), (4.2, .25, NIGHT), (3.6, .55, STEEL_DARK), (2.5, .9, STEEL_DARK), (2.25, 1.6, NIGHT), (2.25, 5.6, NIGHT), (2.25, 5.62, 'ffc93a')], 24)); p.add(stripe(lathe([(2.3, 5.6, 'ffc93a'), (2.3, 6.5), (2.3, 7.4), (2.3, 8.3), (2.3, 9.2)], 24, 'ffc93a'), 2, .9, 'ffc93a', NIGHT, 5.6)); p.add(lathe([(2.25, 9.2, NIGHT), (2.0, 13.5, NIGHT), (2.0, 20, NIGHT), (1.4, 21.5, STEEL_DARK)], 24))
    p.add(copies(ball((3.4, 0, .62), .24, 1).paint(STEEL), 10))
    # the dial: three slices of a half circle
    R, r = 9.6, 3.1
    def arc(a0, a1, r0, r1, y0, y1, colour, n=10):
        q = [(cos(radians(a)), sin(radians(a))) for a in np.linspace(a0, a1, n + 1)]; ring = lambda y, k: [(c * k, y, Z0 + s_ * k) for c, s_ in q]; s = loft([ring(y1, r0), ring(y0, r0), ring(y0, r1), ring(y1, r1), ring(y1, r0)], False, False); ends = Shape([V(k[i]) for i in (0, -1) for k in (ring(y1, r0), ring(y0, r0), ring(y0, r1), ring(y1, r1))], [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)]); s.add(ends)
        n_ = s.normals(); return s.paint(colour)
    p.add(arc(-14, 194, 1.2, R + .7, -2.3, -1.2, NIGHT, 34), arc(-14, 194, R + .1, R + .7, -2.9, -1.4, 'ffc93a', 34))
    for (a0, a1), t, c, k in zip(((131, 192), (71.5, 128.5), (-12, 69)), ('LOW', 'HIGH', 'WHY'), (TEAL, 'ffb52e', RED), (1.75, 1.75, 3.)):
        p.add(arc(a0, a1, r, R - .1, -2.75, -1.6, c, 14)); m = radians((a0 + a1) / 2); s = text(t, k, (0, 0, 0), WHITE, .3); turn(s, 'Y', 90 - degrees(m)); p.add(move(s, cos(m) * (r + R) / 2 * 1.03, -2.85, Z0 + sin(m) * (r + R) / 2 * 1.03))
    # the plate below, and a note
    p.add(*[move(k, 0, -2.9, 10.9) for k in board(['GRAVITY'], (11.5, 3.1), CREAM, INK, 'ffc93a', [1.9])]); n = board(['DO NOT TOUCH.', 'WE MEAN IT, KELVIN.'], (6.4, 1.9), 'ffe98a', INK, 'ffe98a', [.55, .42]); p.add(*[turn(move(k, 1.2, -3.15, 8.2), 'Y', 5, (0, 0, 8)) for k in n])
    return p.mesh()


def lever_arm():
    """Points straight up. In the game it swings to the setting that counts: 71 degrees to the left is LOW, 10 is HIGH, 61 to the right is WHY. Its origin is the hub, HUB on the lever."""
    p = Piece('Lever arm'); p.add(lathe_at([(2.3, -2.0, STEEL_DARK), (2.3, -.5, STEEL_DARK), (1.9, .4, STEEL), (.9, .8, STEEL)], (0, 0, 0), (0, -1, 0), 20))
    p.add(rod((0, 0, -2.4), (0, 0, 15.5), .62, STEEL, 12, .5), ball((0, 0, 16.8), 2.05, 3).paint(RED), ball((-.75, -1.3, 17.4), (.5, .3, .5), 2).paint('ffb0a0'), lathe_at([(.95, 0, NIGHT), (.95, .8, NIGHT), (.6, 1.2, NIGHT)], (0, 0, 14.1), (0, 0, 1), 14)); return p.mesh()


HUB = (0, -3.9, 17.)
def lathe_at(prof, p, d, n):
    s = lathe(prof, n); q = V(d).to_track_quat('Z', 'Y').to_matrix(); s.v = s.v @ np.array(q).T + np.array(p); return s


def jumper():
    """He landed in 1974 and hasn't moved since. 9 m tall, holds up his own score."""
    p = Piece('Ski jumper'); SUIT, SKIN = '2f63b8', 'f5b98a'
    f = lambda P: smin(smin(smin(blob(P, (0, 0, 4.5), (1.45, 1.2, 1.75)), blob(P, (0, .1, 2.9), (1.25, 1.1, 1.0)), .5), smin(capsule(P, (-.65, 0, 2.7), (-.85, -.1, .7), .62, .5), capsule(P, (.65, 0, 2.7), (.85, -.1, .7), .62, .5), .1), .35), smin(capsule(P, (-1.1, 0, 5.4), (-2.6, -.4, 7.2), .55, .42), smin(capsule(P, (-2.6, -.4, 7.2), (-2.3, -.7, 9.6), .42, .38), smin(capsule(P, (1.1, 0, 5.4), (2.6, -.4, 7.2), .55, .42), capsule(P, (2.6, -.4, 7.2), (2.3, -.7, 9.6), .42, .38), .1), .25), .25), .4)
    s = carve(f, (-3.6, -1.9, 0), (3.6, 1.7, 10.3), .17, 3000); x, y, z = s.v.T; s.c = mix(SUIT, WHITE, (abs(x) > 1.0) & (abs(x) < 1.32) & (z < 5.6)); s.c = np.where(((z > 5.75) & (z < 6.15) & (abs(x) > 1.2))[:, None], rgb(RED), s.c); s.c = np.where((z < 1.0)[:, None], rgb(INK), s.c); p.add(dirt(s, 1.2, '10204a', .5))
    bib = through(loft([[(x, -1.22 * sqrt(max(.05, 1 - (x / 1.5) ** 2 - ((z - 4.5) / 2.6) ** 2)) - .1, z) for x in np.linspace(-1.0, 1.0, 9)] for z in np.linspace(3.7, 5.4, 6)], False, False), ('SOLIDIFY', dict(thickness=.12, offset=0))).paint(WHITE); p.add(bib); p.add(bend(text('74', 1.05, (0, 0, 4.55), RED, .06), lambda x, y, z: (x, y - 1.22 * sqrt(max(.05, 1 - (x / 1.5) ** 2 - ((z - 4.5) / 2.6) ** 2)) - .2, z)))
    # head: a big moustache, goggles on the forehead, a bobble hat
    h = carve(lambda P: smin(blob(P, (0, -.05, 7.1), (1.12, 1.08, 1.12)), smin(blob(P, (0, -1.15, 6.95), (.36, .42, .36)), smin(blob(P, (-1.1, .05, 7.0), (.24, .2, .34)), blob(P, (1.1, .05, 7.0), (.24, .2, .34)), .05), .12), .2), (-1.5, -1.8, 5.8), (1.5, 1.3, 8.4), .12, 1600); h.c = mix(SKIN, BLUSH, .5 * np.clip(1.3 - np.linalg.norm((h.v - (0, -1.4, 6.95)) / (.5, .5, .5), axis=1), 0, 1)); p.add(h)
    for q in (-1, 1):
        m = smooth([(0, -1.2, 6.62), (q * .5, -1.22, 6.55), (q * 1.0, -.98, 6.6), (q * 1.35, -.72, 6.95)], 5); p.add(tube(m, np.interp(np.linspace(0, 1, len(m)), [0, .35, 1], [.2, .3, .05]), 10).paint('7a3b16'))
        p.add(ball((q * .42, -.98, 7.36), (.27, .17, .32), 2).paint(WHITE), ball((q * .36, -1.13, 7.34), (.13, .07, .17), 2).paint(INK), tube(smooth([(q * .15, -1.12, 7.76), (q * .45, -1.1, 7.85), (q * .8, -.9, 7.72)], 4), .09, 7).paint('7a3b16'))
        p.add(ball((q * 2.3, -.75, 10.0), (.5, .42, .55), 2).paint(RED))
        ski = loft([[(x * .34, y, .16 + z) for x in (-1, 1)] for y, z in ((3.2, 0), (0, 0), (-3.6, 0), (-4.4, .25), (-5.0, .8), (-5.3, 1.35))], False, False); ski = through(ski, ('SOLIDIFY', dict(thickness=.16))); s = stripe(ski, 1, 1.1, 'ffc93a', TEAL); p.add(turn(move(s, q * .85, 0, 0), 'Z', q * 14))
    p.add(ball((0, 0, 7.95), (1.2, 1.18, .95), 3).paint(RED), lathe([(1.18, 7.62, WHITE), (1.3, 7.75, WHITE), (1.3, 8.05, WHITE), (1.16, 8.15, WHITE)], 20), ball((0, 0, 9.05), .42, 2).paint(WHITE))
    p.add(tube(smooth([(0, -1.28, 8.15), (.7, -1.08, 8.15), (1.2, -.35, 8.12), (1.2, .4, 8.12), (0, 1.25, 8.1), (-1.2, .4, 8.12), (-1.2, -.35, 8.12), (-.7, -1.08, 8.15)], 3, True), .1, 6).paint(INK)); [p.add(ball((q * .45, -1.22, 8.28), (.4, .18, .3), 2).paint('ffc93a')) for q in (-1, 1)]
    p.add(*[move(k, 0, -1.05, 12.6) for k in board(['10', 'SINCE 1974'], (8.2, 5.2), WHITE, INK, RED, [2.7, .8])], move(box((0, 0, 0), (4.6, .3, .3), WOOD), 0, -.75, 10.0))
    return p.mesh()


def race_arch():
    """Dresses the posts and the beam where Black Run arrives. Some of its snow came along."""
    p = Piece('Black Run arrival'); ICE = 'dff1fb'
    for q in (-1, 1):
        p.add(move(stripe(lathe([(1.56, z, WHITE) for z in np.arange(0, 15.1, 2.5)], 20, WHITE), 2, 2.5, NIGHT, 'ff8a2a'), 0, q * 12, 0)); p.add(move(lathe([(2.3, -1, ICE), (2.2, .3, ICE), (1.8, .7, WHITE), (1.5, .9, WHITE)], 16), 0, q * 12, 0))
    p.add(box((0, 0, 15.7), (3.2, 27.2, 2.9), NIGHT, .2))
    top = carve(lambda P: smin(blob(P, (0, 0, 17.0), (1.9, 14.2, .75)), smin(smin(blob(P, (.2, -9, 17.5), (1.6, 3.4, 1.0)), blob(P, (-.1, 4, 17.6), (1.6, 4.2, 1.1)), .4), blob(P, (0, 11.5, 17.3), (1.6, 2.4, 1.1)), .4), .5), (-2.4, -14.8, 16), (2.4, 14.8, 19), .3, 1500); top.c = mix('b9d8ee', WHITE, np.clip((top.v[:, 2] - 16.7) / .8, 0, 1)); p.add(top)
    for y in (-12.6, -10.9, -8, -6.6, -3, 2.2, 3.4, 7.4, 9.6, 12.4):
        l = rng.uniform(.8, 2.); [p.add(rod((q * 1.72, y, 16.7), (q * 1.72, y, 16.5 - l), .26, ICE, 6, .02)) for q in (-1, 1)]
    for q in (90, -90): p.add(turn(text('BLACK RUN', 1.9, (1.6, -1.75, 15.6), WHITE, .2), 'Z', q), turn(turn(box((-8.6, -1.66, 15.65), (1.5, .3, 1.5), 'ff8a2a', .05), 'Y', 45, (-8.6, 0, 15.65)), 'Z', q))
    return p.mesh()


# ---------------------------------------------------------------- beyond the edge: huge things that tell you where you are
def cheese(name, size, holes, seed, cut=None, step=1.3, faces=2600):
    """A lump of cheese with holes, for the horizon. cut: somebody has had a slice."""
    g = np.random.default_rng(seed); a, b, c = size; H = [(q[0] * a, q[1] * b, q[2] * c, q[3]) for q in holes]
    def f(P):
        d = smin(blob(P, (0, 0, 0), (a, b, c)), blob(P, (.35 * a, .2 * b, .25 * c), (.6 * a, .62 * b, .8 * c)), 6.)
        for x, y, z, r in H: d = smax(d, -blob(P, (x, y, z), r), 1.2)
        if cut: d = smax(d, -np.maximum(-(P[..., 0] * cos(cut) + P[..., 1] * sin(cut) - .3 * a), -(P[..., 2] - .15 * c)), .8)
        return smax(d, -(P[..., 2] + .45 * c), .5)
    s = carve(f, (-1.15 * a, -1.15 * b, -.5 * c), (1.15 * a, 1.15 * b, 1.25 * c), step, faces); z = s.v[:, 2] / c; s.c = mix(RIND, CHEESE, np.clip(z * 1.6 + .4, 0, 1)); s.c = mix(s.c, PALE, np.clip((z - .45) * 1.8, 0, .9)); near = np.min([np.linalg.norm(s.v - q[:3], axis=1) / q[3] for q in H], 0); s.c = mix(s.c, HOLE, np.clip((1.12 - near) / .14, 0, .95)); return dirt(s, 14, DEEP, .6)


def peak(k):
    """Three party snacks: a cheese hill with a toothpick in it."""
    H = [[(.75, -.5, .35, 9), (-.35, -.85, .25, 11), (-.9, .1, .1, 9), (.1, -.7, .75, 6), (.4, .9, .3, 10), (-.6, .7, .5, 8), (-.45, -.3, .95, 7)], [(-.6, -.75, .3, 10), (.5, -.85, .15, 12), (.95, .1, .4, 9), (-.2, .9, .3, 11), (.0, -.6, .8, 7)], [(.2, -.95, .2, 11), (-.85, -.35, .35, 9), (.8, -.55, .5, 8), (.3, .95, .4, 10), (-.4, .5, .9, 7)]][k]
    size = ((34, 28, 30), (42, 30, 22), (26, 26, 38))[k]; p = Piece('Cheese peak %d' % (k + 1)); p.add(cheese(p.name, size, H, 30 + k, (None, radians(-60), None)[k]), mat=rough_()); top = size[2] * (1.0, .55, 1.0)[k]
    if k == 0: p.add(rod((4, 0, top - 14), (9, 0, top + 34), .8, WOOD, 8)); p.add(ball((7.4, 0, top + 19), (4.6, 4.6, 5.2), 3).paint('8fae3a'), ball((7.0, -4.1, top + 19), (1.4, .9, 1.4), 2).paint(RED))
    if k == 2:
        a, b = V((-3, 0, top - 14)), V((-5, 0, top + 34)); p.add(rod(a, b, .8, WOOD, 8)); rows = [[(-5.0 + u * 19 + .0, 1.4 * sin(u * 5), top + 33 - v * 13 * (1 - .0 * u)) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 7)]
        fl = through(loft(rows, False, False), ('SOLIDIFY', dict(thickness=.5))); p.add(stripe(fl, 2, 2.17, TEAL, CREAM, top + 20))
    return p.mesh()


def grater():
    """40 m tall. Nobody on the moon likes to talk about it."""
    p = Piece('Cheese grater'); n = 4; W0, W1, D0, D1, Hh = 13., 9.5, 9., 6.5, 38.
    side = lambda q, z: [(x * (W0 + (W1 - W0) * z / Hh), y * (D0 + (D1 - D0) * z / Hh)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))][q]
    s = loft([[(*side(q, z), z) for q in range(4)] for z in np.linspace(-14, Hh, 8)], True, True); s.c = mix('8e9ac0', 'dfe6f5', np.clip(s.v[:, 2] / Hh, 0, 1)); t = s.v[s.f]; p.add(Shape(t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3), s.c[s.f].reshape(-1, 3)))
    for q in range(4):
        a, b = side(q, 0), side((q + 1) % 4, 0); wide = hypot(b[0] - a[0], b[1] - a[1]); out = np.array((b[1] - a[1], a[0] - b[0], 0)) / wide
        for j, z in enumerate(np.arange(3, 35, 3.6)):
            f = z / Hh; A, B = np.array(side(q, z)), np.array(side((q + 1) % 4, z)); m = int(wide / 3.8)
            for i in range(m):
                u = (i + .5 + (.25 if j % 2 else -.25)) / m; c = np.r_[A + (B - A) * u, z] + out * .05; r = np.array((*(B - A) / np.hypot(*(B - A)), 0)); k = 1.05; pts = [c + r * cos(tau * h / 8) * k + np.array((0, 0, 1)) * sin(tau * h / 8) * k * .8 for h in range(8)]; hole = Shape([c + out * .02] + pts, [(0, 1 + h, 1 + (h + 1) % 8) for h in range(8)]).paint('3a4264'); lip = Shape([pts[0] , pts[1], pts[2], pts[3], pts[4], c + r * .75 + out * .9 - (0, 0, .1), c - r * .75 + out * .9 - (0, 0, .1)], [(0, 1, 5), (1, 2, 5), (2, 6, 5), (2, 3, 6), (3, 4, 6)]).paint('f3f6fd'); p.add(hole, lip)
    p.add(box((0, 0, Hh + .4), (2 * W1 + 1.6, 2 * D1 + 1.6, 1.8), RED, .4)); arch = smooth([(-7.5, 0, Hh + 1), (-7, 0, Hh + 7), (0, 0, Hh + 10), (7, 0, Hh + 7), (7.5, 0, Hh + 1)], 6); p.add(tube(arch, 1.5, 10).paint(RED)); return p.mesh()


def corn(c, r, g):
    """One popped corn: a few puffs, cream with a golden heart."""
    q = [ball(np.array(c) + r * .52 * np.array(d) + r * g.normal(size=3) * .06, r * g.uniform(.5, .66), 1) for d in ((1, 0, .2), (-.5, .85, .1), (-.5, -.85, .25), (0, 0, .9), (.1, .1, -.6))]; s = Shape().add(*q); d = np.linalg.norm(s.v - c, axis=1) / r; s.c = mix('f5b93a', 'fffaea', np.clip((d - .42) / .4, 0, 1)); return s


def bucket():
    """The moon's own popcorn, 36 m tall."""
    p = Piece('Popcorn bucket', 60); g = np.random.default_rng(3); p.add(lathe([(11, -12, WHITE), (12.4, 0, WHITE), (13.6, 10, WHITE), (14.9, 21, WHITE), (15.2, 22, WHITE)], 32, WHITE, (RED, 2)), lathe([(15.0, 21.6, 'ffd9c0'), (15.9, 22, WHITE), (15.9, 22.9, WHITE), (14.8, 22.9, 'c9b8a0')], 32))
    for i in range(70): a, r = g.uniform(0, tau), 13.6 * sqrt(g.random()); p.add(corn((r * cos(a), r * sin(a), 23.2 + 9 * (1 - (r / 14.5) ** 2) + g.uniform(-1, .6)), g.uniform(2.3, 3.2), g))
    s = text('POP', 6.4, (0, 0, 11.4), INK, .5); p.add(bend(s, lambda x, y, z: (sin(x / 14.) * (13.9 - y + .1 * (z - 11)), -cos(x / 14.) * (13.9 - y + .1 * (z - 11)), z))); p.add(lathe([(12.75, 2.6, CREAM), (13.1, 2.7, CREAM), (13.5, 6.5, CREAM), (13.2, 6.6, CREAM)], 40)); s = text('OFFICIAL SUPPLIER TO THE MOON', 1.6, (0, 0, 4.6), INK, .3); s.v[:, 0] *= 29 / np.ptp(s.v[:, 0]); p.add(bend(s, lambda x, y, z: (sin(x / 13.4) * (13.35 - y + .1 * (z - 4.6)), -cos(x / 13.4) * (13.35 - y + .1 * (z - 4.6)), z))); return p.mesh()


def fishbowl():
    """King Kelvin's spare helmet on his throne. The goldfish belongs to somebody else."""
    p = Piece('Goldfish throne'); V_, GOLD = '7a4fb5', 'ffc93a'
    p.add(box((0, 4, 5), (22, 18, 22), V_, 1.2), box((0, 12.4, 22), (22, 3.4, 30), V_, 1.2), box((0, 10.6, 24), (16, .8, 20), TONGUE, .3)); [p.add(box((q * 12.4, 3, 12), (4.4, 18, 16), GOLD, .8), ball((q * 12.4, -6.4, 19.4), 2.9, 2).paint(GOLD), ball((q * 10.2, 12.4, 38.6), 2.5, 2).paint(GOLD)) for q in (-1, 1)]
    crown = lathe([(6, 36.6, GOLD), (6.6, 40, GOLD)], 20, GOLD); p.add(move(crown, 0, 12.4, 0)); [p.add(rod((6.2 * cos(tau * i / 5 + .3), 12.4 + 6.2 * sin(tau * i / 5 + .3), 38.6), (7.2 * cos(tau * i / 5 + .3), 12.4 + 7.2 * sin(tau * i / 5 + .3), 45), 1.9, GOLD, 8, .4), ball((7.3 * cos(tau * i / 5 + .3), 12.4 + 7.3 * sin(tau * i / 5 + .3), 45.6), 1.1, 1).paint(RED)) for i in range(5)]
    b = np.array((0, 1.2, 25.2)); prof = [(4., -8.8), (6.6, -7.2), (8.8, -3.4), (9.2, .4), (8.6, 3.2)]; w = lathe([(r, z + b[2], c) for (r, z), c in zip(prof, ('2f8fc4', '3aa8d6', '58c4e4', '7fdcf0', 'a8ecf8'))], 28); p.add(move(w, 0, b[1], 0)); p.add(move(lathe([(6.7, 6.6 + b[2], WHITE), (7.6, 6.9 + b[2], WHITE), (7.6, 7.9 + b[2], WHITE), (6.7, 8.2 + b[2], 'cfeefa')], 28), 0, b[1], 0))
    for i in range(9): a = tau * i / 9 + .2; q = [(8.6, 3.2), (7.9, 5.2), (7.0, 6.7)]; p.add(tube([V((r * cos(a), b[1] + r * sin(a), z + b[2])) for r, z in q], .22, 5).paint('d8f4fb'))
    F, FL = 'ff7a1f', 'ffb14a'; f = b + (0, -.6, 9.2); s = ball(f, (3., 4.6, 3.2), 3); s.c = mix(F, FL, np.clip((s.v[:, 2] - f[2]) / -2.6, 0, 1)); p.add(turn(s, 'X', -30, f)); [p.add(ball(f + (q * 1.9, -2.9, 2.6), 1.25, 2).paint(WHITE), ball(f + (q * 2.1, -3.95, 2.8), .62, 2).paint(INK), ball(f + (q * 3.2, .4, .2), (1.7, 1.3, .4), 1).paint(FL)) for q in (-1, 1)]; p.add(ball(f + (0, -4.4, .6), (1.0, .7, .55), 2).paint(MOUTH_), ball(f + (0, .8, 3.4), (.5, 2.3, 1.8), 1).paint(FL))
    p.add(*[move(k, 0, -4.6, 8.2) for k in board(["KING'S SEAT", 'FISH: NOT INCLUDED'], (17, 6), CREAM, INK, GOLD, [2.2, 1.1])]); return p.mesh()


MOUTH_ = '7d1a33'


def knife():
    """A cheese knife somebody left in the moon."""
    p = Piece('Cheese knife'); blade = [(-5.5, -14), (6.5, -14), (7.4, 10), (6.2, 26), (2.4, 30), (-2.4, 30), (-5.5, 24)]; v = [(x, y, z) for y in (-.7, .7) for x, z in blade]; n = len(blade); f = [(0, i, i + 1) for i in range(1, n - 1)] + [(n, n + i + 1, n + i) for i in range(1, n - 1)] + [t for i in range(n) for t in ((i, n + i, n + (i + 1) % n), (i, n + (i + 1) % n, (i + 1) % n))]; s = Shape(v, f); s.f = s.f if _out(s) else s.f[:, ::-1]; p.add(flat(s.paint('d5deef')))
    for x, z, r in ((1, 2, 2.6), (.4, 11, 2.2), (.6, 19, 1.8)):
        for q in (-1, 1): d = disc(x, z, r, -.74, '39415f', 16); p.add(d if q < 0 else turn(d.copy(), 'Z', 180, (x, 0, 0)))
    p.add(lathe([(2.6, 29.4, 'ffc93a'), (3.1, 30.2, 'ffc93a'), (3.1, 32, 'ffc93a'), (2.7, 32.6, TEAL_DARK), (3.4, 38, TEAL), (3.0, 46, TEAL), (3.7, 52, TEAL), (3.3, 55, TEAL), (1.4, 56.4, TEAL)], 18)); return p.mesh()


def _out(s): t = s.v[s.f]; return np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() > 0
def flat(s): return Shape(s.v[s.f].reshape(-1, 3), np.arange(len(s.f) * 3).reshape(-1, 3), s.c[s.f].reshape(-1, 3))


def puff(k):
    """A lump of the dust cloud round the map. Soft and pale on top, lilac below."""
    g = np.random.default_rng(20 + k); c = [((0, 0, 1.5), (8.5, 6.5, 7))] + [((g.uniform(5, 9.5) * cos(a), g.uniform(3, 5.5) * sin(a), g.uniform(-1, 3.5)), (g.uniform(3.6, 5.6),) * 3) for a in np.linspace(0, tau, 7)[:-1] + g.uniform(-.3, .3, 6)] + [((g.uniform(-3, 3), 0, 7), (4.6, 4.2, 3.8))]
    s = sculpt(Shape().add(*[ball(q, r, 3) for q, r in c]), .8, 1100, 6); z = s.v[:, 2]; s.c = mix('8d7cc0', 'e8d9ee', np.clip((z + 5) / 8, 0, 1)); s.c = mix(s.c, 'fff6dc', np.clip((z - 1.5) / 6, 0, 1)); return Piece('Dust puff %d' % k).add(dirt(s, 5., '7a68b4', .45), mat=rough_()).mesh()


# ---------------------------------------------------------------- the sky
SPILL = ((205, 25), (292, 62))                          # where the milk carton floats, and where its stars run to: degrees round and up
def dir_(a, e): a, e = radians(a), radians(e); return V((cos(a) * cos(e), sin(a) * cos(e), sin(e)))
def stars():
    """All stars as one mesh, 1.6 km away. Every star is two crossed diamonds that look at the map."""
    g = np.random.default_rng(5); v, f, c = [], [], []; R = 1600.; a, b = dir_(*SPILL[0]), dir_(*SPILL[1]); milk = a.cross(b).normalized()
    def star(d, r, col):
        d = V(d).normalized(); a = d.cross(V((.3, .5, .8))).normalized(); b = d.cross(a); t = g.uniform(0, 1.5); a, b = a * cos(t) + b * sin(t), b * cos(t) - a * sin(t); o = d * R; k = len(v); w = .34; pts = [o + (a * cos(h) + b * sin(h)) * r * (1 if i % 2 == 0 else w) for i, h in enumerate(np.arange(8) * pi / 4)]; v.extend([o, *pts]); f.extend((k, k + 1 + (i + 1) % 8, k + 1 + i) for i in range(8)); c.extend([col] * 9)
    cols = ['ffffff', 'ffffff', 'fff0c0', 'cfe2ff', 'ffd6a0']; n = 0
    while n < 780:
        d = V(g.normal(size=3)).normalized()
        if d.z < -.12: continue
        near = abs(d.dot(milk)) < .05 + .10 * (1 - d.dot(a)) / 2 and d.dot(b) > -.1
        if not near and g.random() < .62: continue
        r = 2.8 + 6.5 * g.random() ** 5 + (0 if not near else 1.5 * g.random() + 3 * max(0, d.dot(a) - .8) / .2); star(d, r, rgb(cols[int(g.integers(5))]) * g.uniform(.45, 1.)); n += 1
    for d, r in (((-.5, .8, .5), 20), ((.75, .3, .62), 17), ((-.8, .35, .32), 19), ((.3, -.85, .35), 18), ((-.1, .4, .9), 15), ((.9, -.4, .22), 17)): star(d, r, rgb('fff4cc'))
    s = Shape(v, f, np.array(c)); return Piece('Stars').add(s, mat=glow_()).mesh()


def earth():
    """The Earth with the first three maps on it, so big that you can find them: the island with its palm tree, the red desert, the dam. Radius 100, its front looks along -Y."""
    p = Piece('Earth'); g = np.random.default_rng(9); R = 100.; s = ball((0, 0, 0), 1, 6); d = s.v / np.linalg.norm(s.v, axis=1)[:, None]
    spots = [((-.52, -.80, .30), .30, LAND, 1.), ((.45, -.82, .36), .36, 'd9743a', 1.), ((.12, -.93, -.35), .34, '6aa84a', 1.), ((-.75, -.35, -.55), .34, LAND, .9), ((.9, -.1, -.4), .4, '86b84a', 1.), ((-.2, -.35, .92), .34, WHITE, 1.), ((-.95, .2, .2), .4, LAND, 1.), ((.1, .9, .2), .7, LAND, 1.), ((-.1, -.25, -.96), .3, WHITE, 1.)]
    # Put the same number of points to work along the shores. A pair of close rows on either
    # side of each colour change keeps the sand crisp even on a big screen.
    from scipy.spatial import ConvexHull
    waves = [(a, g.normal(size=3) * k, g.uniform(0, 6)) for a, k in ((.5, 5), (.4, 8), (.3, 12), (.22, 18), (.16, 26))]
    noise = lambda v: sum(a * np.sin(v @ k + phase) for a, k, phase in waves)
    water = lambda v: mix(SEA, '45b6e6', .5 + .35 * noise(v))
    n = noise(d); c = water(d); lift = np.zeros(len(d)); margin = np.full(len(d), pi)
    shores = []
    for q, w, col, _ in spots:
        q = np.array(q) / np.linalg.norm(q)
        e = np.arccos(np.clip(d @ q, -1, 1)) - w + .07 * n
        margin = np.minimum(margin, abs(e - .01))
        land = lambda v: mix(col, rgb(col) * .72, np.clip(noise(v) - .3, 0, .6))
        rise = lambda v: .018 + .012 * np.clip(noise(v), 0, 1)
        inside = e < 0
        c[inside] = land(d[inside]); lift[inside] = rise(d[inside])
        # Find the original island edge along each bearing, then trace its beach.
        a = np.linspace(0, tau, round(tau * sin(w) / .035), endpoint=False)[:, None]
        x = np.cross(q, (0, 0, 1)); x /= np.linalg.norm(x)
        across = np.cos(a) * x + np.sin(a) * np.cross(q, x)
        ring = lambda r: np.cos(r) * q + np.sin(r) * across
        lo, hi = w - .13, w + .13
        for _ in range(12):
            r = (lo + hi) / 2; dry = r + .07 * noise(ring(r))[:, None] < w
            lo, hi = np.where(dry, r, lo), np.where(dry, hi, r)
        sand = lambda v: np.broadcast_to(rgb('ffe9a8'), v.shape)
        rows = [(-.016, land, .9), (-.010, sand, .7), (.032, sand, 0), (.038, water, 0)] if col != WHITE else [(-.016, land, .9), (-.010, water, .5)]
        for offset, colour, height in rows:
            v = ring(r + offset); shores.append((v, colour(v), height * rise(v)))
    keep = np.argsort(margin)[sum(len(v) for v, _, _ in shores):]
    d, c, lift = (np.concatenate(rows) for rows in zip((d[keep], c[keep], lift[keep]), *shores))
    hull = ConvexHull(d); f = hull.simplices.copy()
    a, b, z = d[f].transpose(1, 0, 2); flip = (np.cross(b - a, z - a) * a).sum(1) < 0
    f[flip] = f[flip, ::-1]
    p.add(Shape(d * (R * (1 + lift))[:, None], f, c), mat=earth_())
    def at(q, shape, size): q = V(q).normalized(); m = q.to_track_quat('Z', 'Y').to_matrix(); s = shape.copy(); s.v = (s.v * size) @ np.array(m).T + np.array(q) * R * 1.02; p.add(s, mat=earth_())
    palm = Shape().add(tube(smooth([(0, 0, -1), (.6, 0, 5), (2.2, 0, 10)], 4), .9, 7).paint(WOOD), *[turn(ball((3.6, 0, 0), (3.8, 1.2, .5), 1).paint('2f8f3a'), 'Z', 60 * i).move((2.2, 0, 10.4)) for i in range(6)]); tank = Shape().add(lathe([(3.6, 0, WOOD_DARK), (3.6, 4, WOOD_DARK), (4.2, 4.1, 'bfe6f0'), (4.2, 10, 'bfe6f0'), (4.6, 10.1, RED), (.4, 13, RED)], 14))
    at((-.60, -.76, .34), palm, 1.3); at((-.44, -.86, .22), tank, 1.); at((-.42, -.80, .42), palm, .9)
    mesa = Shape().add(lathe([(9, -1, 'b5502a'), (7.6, 3, 'e08a4a'), (7, 6, 'b5502a'), (6.6, 9, 'f0a860'), (5.6, 9.6, 'f0a860')], 11)); at((.33, -.85, .42), mesa, 1.2); at((.58, -.76, .30), mesa, .85); at((.45, -.86, .18), Shape().add(tube(smooth([(-6, 0, -1), (-5.5, 0, 6), (0, 0, 9), (5.5, 0, 6), (6, 0, -1)], 4), 2., 8).paint('e08a4a')), 1.1)
    wall = Shape().add(box((0, 0, 4), (30, 4, 12), 'c3d0d2', .4), *[box((x, -2.2, 6), (4, .6, 6), 'ff8430', .2) for x in (-9, 0, 9)], box((0, 9, 1), (28, 14, 1.2), TEAL, .3)); at((.12, -.94, -.32), wall, 1.05); at((.33, -.88, -.34), Shape().add(lathe([(6, -1, '6aa84a'), (0.6, 11, WHITE)], 7)), 1.3); at((-.10, -.90, -.40), Shape().add(lathe([(6, -1, '6aa84a'), (0.6, 11, WHITE)], 7)), 1.1)
    for q, r in (((-.15, -.95, .12), 13), ((.75, -.6, .05), 12), ((-.75, -.62, -.05), 14), ((-.1, -.75, .64), 12), ((.45, -.78, -.55), 13), ((-.42, -.72, -.62), 11)):
        q = np.array(q) / np.linalg.norm(q); a = np.cross(q, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(q, a); p.add(*[ball(q * R * 1.09 + a * u * r * .75 + b * w * r * .3, (r * k,) * 3, 2).paint('ffffff') for u, w, k in ((-1, 0, .38), (-.4, .4, .5), (.3, -.1, .55), (.95, .2, .36))], mat=earth_())
    return p.mesh()


def earth_(): return material('Earth glow', .6, .35)


def milk():
    """Where the Milky Way comes from. Somebody left the carton open."""
    p = Piece('Milk carton'); p.add(box((0, 0, 0), (26, 26, 42), WHITE, 1.), box((0, 0, -13), (26.4, 26.4, 10), SEA, 1.)); roof = Shape([(-13, -13, 21), (13, -13, 21), (13, 13, 21), (-13, 13, 21), (-13, 0, 34), (13, 0, 34)], [(0, 1, 5), (0, 5, 4), (2, 3, 4), (2, 4, 5), (1, 2, 5), (3, 0, 4)]).paint(SEA); p.add(flat(roof), box((0, 0, 36), (26, 2, 6), WHITE, .4)); [p.add(turn(text('MILK', 8, (0, -13.2, 7), SEA, .6), 'Z', q), turn(text('OOPS', 5, (0, -13.2, -2.4), RED, .6), 'Z', q)) for q in (0, 180)]
    return p.mesh()


# ---------------------------------------------------------------- small things. None of them stops a car
def cracker(link):
    """A tower's square: 8 x 8 m of salted cracker. The ones that merge have a turquoise ring."""
    p = Piece('Berth • ' + ('merging cracker' if link else 'cracker')); n = 9; e = []; H = 4.
    for (ax, ay), (bx, by) in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ((1, -1), (1, 1), (-1, 1), (-1, -1))):
        for i in range(n * 2): t = (i + .5) / (n * 2); k = H - (.0 if i % 2 else .22); e.append(((ax + (bx - ax) * t) * (k if ax == bx else H - .1), (ay + (by - ay) * t) * (k if ay == by else H - .1)))
    ring = lambda k, z: [(x * k, y * k, z) for x, y in e]; s = loft([ring(1, -.07), ring(1, .04), ring(.985, .07), ring(.93, .07)], True, False); s.c[:] = rgb('c98238'); s.c[-len(e):] = rgb('e9b565'); p.add(s)
    s = loft([ring(.93, .07), ring(.02, .07)], True, False).paint('f3cb82'); p.add(s)
    if link: [p.add(box((x, y, .075), (w, d, .03), TEAL, 0)) for x, y, w, d in ((0, -3.2, 6.8, .4), (0, 3.2, 6.8, .4), (-3.2, 0, .4, 6.0), (3.2, 0, .4, 6.0))]
    for x in (-2, 0, 2):
        for y in (-2, 0, 2): p.add(move(lathe([(.2, 0, 'a8662a'), (.17, .012, '8a4f1e')], 8), x, y, .072))
    return p.mesh()


def plate(corners, name):
    """The board under squares that belong together."""
    c = np.array(corners); n = len(c); up = [(x, y, .02) for x, y in c]; inner = c * (1 - .35 / np.linalg.norm(c, axis=1))[:, None]; s = loft([[(x, y, -.6) for x, y in c], [(x, y, .0) for x, y in c], [(x, y, .03) for x, y in inner]], True, True); s.c[:] = rgb('b5743a'); s.c[n:2 * n] = rgb(WOOD_DARK); return Piece(name).add(flat(s)).mesh()


def pad():
    """Where a rocket came down: burnt cheese with a landing cross."""
    p = Piece('Wayfinder • landing pad'); p.add(lathe([(7., -.2, '6b3410'), (7., .1, '6b3410'), (6.6, .15, '6b3410'), (5.9, .15, '6b3410')], 32), lathe([(5.9, .15, 'ff8a2a'), (5.2, .152, 'ff8a2a')], 32), lathe([(5.2, .151, '7a3e14'), (.1, .151, '7a3e14')], 32)); [p.add(turn(box((0, 0, .16 + a / 9000), (7.4, 1.1, .05), WHITE, 0), 'Z', a)) for a in (45, 135)]; return p.mesh()


def burp():
    """The hole that throws you into the right eye. He has had too much popcorn."""
    p = Piece('Burp hole • star', 60); lip = []
    for i in range(36): a = tau * i / 36; r = 5.6 + .22 * sin(a * 9); lip.append((r * cos(a), r * sin(a), .05))
    s = tube(np.array(lip + lip[:1]), 1.0, 10, None, .42); s.v[:, 2] = np.clip(s.v[:, 2], -.3, None); s.c = mix(LIP, 'ff9a4a', np.clip(s.v[:, 2] / .4, 0, 1)); p.add(s); p.add(lathe([(5.4, .06, MOUTH_), (3.2, .05, '4a0f24'), (.1, .04, '14040c')], 28)); g = np.random.default_rng(1)
    for i in range(16): a, r = g.uniform(0, tau), g.uniform(7.2, 11); p.add(corn((r * cos(a), r * sin(a), .25), g.uniform(.3, .5), g))
    for i in range(7): a, r = g.uniform(0, tau), g.uniform(1., 4.4); p.add(ball((r * cos(a), r * sin(a), .1), g.uniform(.25, .5), 1).paint('b9d86a'))
    return p.mesh()


def crumbs(k):
    """Bits of cheese on the ground."""
    g = np.random.default_rng(40 + k); p = Piece('Cheese crumbs %d shingle' % (k + 1))
    for i in range(6):
        r = g.uniform(.12, .5) * (1.25 if i == 0 else 1); s = ball((0, 0, 0), 1, 1); s.v = np.sign(s.v) * abs(s.v) ** .7 * r * g.uniform(.7, 1.1, 3); s = turn(turn(s, 'Z', g.uniform(0, 360)), 'X', g.uniform(-30, 30)); a, d = g.uniform(0, tau), 0 if i == 0 else g.uniform(.7, 2.2); s.c = mix(RIND, PALE, np.clip(s.v[:, 2] / r * .7 + .5, 0, 1)); p.add(flat(move(s, d * cos(a), d * sin(a), r * .45)))
    return p.mesh()


def popcorn(k): g = np.random.default_rng(50 + k); p = Piece('Popcorn %d shingle' % (k + 1), 60); [p.add(corn((g.uniform(-1.7, 1.7), g.uniform(-1.7, 1.7), .22), g.uniform(.28, .46), g)) for _ in range(4)]; return p.mesh()


def beach():
    """Moon Beach: a towel, a parasol, flip-flops and a cool drink. They were told there'd be a sea."""
    p = Piece('Beach towel and parasol'); s = through(loft([[(x, y, .05 + .03 * sin(x * 3 + y)) for x in np.linspace(-1, 1, 9)] for y in np.linspace(-2, 2, 11)], False, False), ('SOLIDIFY', dict(thickness=.07))); p.add(stripe(s, 1, .4, TEAL, WHITE, -2)); q = 2.1
    pole = np.array((1.7, .6, 0.)); top = pole + (-.35, 0, 3.3); p.add(rod(pole, top, .06, WHITE, 6)); u = lathe([(1.9, -.55), (1.55, -.2), (.9, .12), (.05, .3)], 16, RED, (WHITE, 2)); u = Shape().add(u, Shape(u.v - (0, 0, .03), u.f[:, ::-1], u.c * .75)); p.add(move(turn(u, 'Y', -6), *top)); p.add(ball(top + (0, 0, .34), .1, 1).paint(RED))
    for x, y, a in ((-1.5, -1.2, 10), (-1.9, -1., -14)): f = loft([[(cos(tau * i / 12) * .19 * (1 + .15 * sin(tau * i / 12)), sin(tau * i / 12) * .42, z) for i in range(12)] for z in (.0, .1)]).paint('ff8a2a'); f.add(tube(smooth([(-.13, -.02, .1), (-.02, .18, .26), (0, .24, .1)], 3), .03, 5).paint(WHITE), tube(smooth([(.13, -.02, .1), (.02, .18, .26), (0, .24, .1)], 3), .03, 5).paint(WHITE)); p.add(move(turn(f, 'Z', a), x, y, 0))
    p.add(move(lathe([(.14, 0, 'ffb52e'), (.2, .5, 'ffb52e'), (.2, .52, WHITE)], 10), -1.45, .4, 0), rod((-1.45, .4, .4), (-1.3, .45, .85), .025, RED, 5)); return p.mesh()


def chair():
    """A deck chair. Best seat for watching the Earth."""
    p = Piece('Deck chair parasol'); [p.add(rod((x, -.9, .05), (x, .95, 1.5), .05, WOOD, 6), rod((x, .75, .05), (x, -.75, .72), .05, WOOD, 6)) for x in (-.55, .55)]; c = smooth([(0, -.8, .66), (0, -.2, .38), (0, .35, .72), (0, .92, 1.46)], 5); s = through(loft([[(x, q[1], q[2]) for q in c] for x in np.linspace(-.5, .5, 7)], False, False), ('SOLIDIFY', dict(thickness=.05, offset=0))); p.add(stripe(s, 0, 1 / 6, 'ffb52e', WHITE, -.5)); return p.mesh()


def flag():
    """The flag is stiff, because there's no wind. A coat hanger helps."""
    p = Piece('Stiff flag'); p.add(rod((0, 0, -.5), (0, 0, 5.6), .07, STEEL, 7), rod((0, 0, 5.45), (3., 0, 5.45), .05, STEEL, 6), ball((0, 0, 5.7), .14, 1).paint('ffc93a')); s = through(loft([[(u * 3, .1 * sin(u * 14) * (.4 + v), 5.4 - 1.85 * v) for u in np.linspace(0, 1, 17)] for v in np.linspace(0, 1, 5)], False, False), ('SOLIDIFY', dict(thickness=.05, offset=0))).paint(TEAL); p.add(s)
    p.add(move(turn(lathe([(.62, -.17, PALE), (.62, .17, PALE)], 18), 'X', 90), 1.5, 0, 4.5)); [p.add(ball((1.5 + x, y, 4.5 + z), (r, .03, r), 1).paint(HOLE)) for x, z, r in ((-.2, .2, .14), (.25, -.1, .17), (-.1, -.3, .1)) for y in (-.17, .17)]; return p.mesh()


def meter():
    """A parking meter. It ran out in 1969."""
    p = Piece('Parking meter stake'); p.add(rod((0, 0, -.4), (0, 0, 1.5), .06, STEEL_DARK, 7), box((0, 0, 1.75), (.5, .34, .55), STEEL_DARK, .06), turn(move(lathe([(.25, -.17, STEEL_DARK), (.25, .17, STEEL_DARK)], 14), 0, 0, 0), 'X', 90).move((0, 0, 2.02)), disc(0, 2.02, .19, -.18, WHITE, 14), box((0, -.19, 2.02), (.3, .02, .1), RED, 0), text('EXPIRED', .07, (0, -.21, 1.72), WHITE, .01)); return p.mesh()


def mouse():
    """She digs and says nothing. One day she'll be a planet."""
    p = Piece('Mouse with a shovel, star'); F, B = 'a9a4b8', 'e9dff0'
    s = carve(lambda P: smin(smin(blob(P, (0, 0, .55), (.45, .42, .55)), blob(P, (0, -.12, 1.25), (.4, .42, .36)), .12), blob(P, (0, -.5, 1.17), (.17, .24, .14)), .14), (-.7, -.9, -.1), (.7, .6, 1.8), .06, 900); s.c = mix(F, B, np.clip((-s.v[:, 1] - .22) * 5, 0, 1) * (s.v[:, 2] < .95)); p.add(s)
    for q in (-1, 1): e = turn(move(lathe([(.34, -.05, F), (.37, .0, F), (.3, .05, 'ffb4c0'), (.02, .04, 'ffb4c0')], 14), 0, 0, 0), 'X', 90); p.add(move(e, q * .4, -.02, 1.68), ball((q * .17, -.5, 1.38), (.075, .05, .1), 2).paint(INK), tube([V((q * .4, -.1, .75)), V((q * .5, -.45, .62)), V((.2 + q * .16, -.7, .62 + q * .12))], .07, 6).paint(F), ball((q * .22, -.22, .05), (.15, .28, .08), 1).paint('ffb4c0'))
    p.add(ball((0, -.75, 1.2), .07, 1).paint('ff7f86'), rod((.42, -.66, 1.3), (.3, -.95, .15), .035, WOOD, 6), box((.29, -.98, .08), (.3, .06, .34), RED, .04), tube(smooth([(0, .38, .2), (.3, .8, .12), (.0, 1.15, .1), (.35, 1.4, .3)], 5), .045, 6).paint('ffb4c0')); p.add(ball((.3, -1.5, 0), (.55, .5, .3), 2).paint(PALE), ball((-.25, -1.35, 0), (.3, .3, .2), 1).paint(CHEESE)); return p.mesh()


def moon_buggy():
    """Broken down behind the edge since the last visit. Wheels are biscuits."""
    p = Piece('Moon car'); p.add(box((0, 0, 3.4), (7, 12, 1.2), STEEL, .25), box((0, -3.2, 5), (5.4, .9, 3.2), 'ff8a2a', .3), box((0, -1.4, 4.4), (5.4, 3.2, .9), 'ff8a2a', .3), box((0, 4.2, 5), (6, 3.4, 2.4), 'ffc93a', .3)); w = turn(lathe([(2.3, -.7, 'a8662a'), (2.6, -.4, 'c98238'), (2.6, .4, 'c98238'), (2.3, .7, 'f3cb82'), (.6, .55, 'a8662a')], 18), 'Y', 90); [p.add(turn(move(w.copy(), 4.4, 0, 0), 'Z', 0 if x > 0 else 180).move((0, y, 2.4))) for x in (-1, 1) for y in (-4, 4)]
    dish = lathe([(.3, 0, WHITE), (2.2, .5, WHITE), (3.4, 1.5, WHITE), (3.2, 1.55, STEEL), (.3, .25, STEEL)], 20); p.add(rod((2, 4, 5), (2, 4, 10.5), .2, STEEL_DARK, 7), move(turn(dish, 'X', 50), 2, 4, 10.5)); p.add(*[move(k, 0, -6.2, 5) for k in board(['BACK IN', '5 YEARS'], (5, 2.6), CREAM, INK, RED, [.8, .8])]); return p.mesh()


def sign(name, lines, size, legs=1.6, high=None, **k): return Piece('Sign stake • ' + name).add(*[move(q, 0, 0, legs + size[1] / 2) for q in board(lines, size, high=high, legs=legs + size[1] / 2 + .5, **k)]).mesh()


def distances(places):
    """The boards beside the ski jump's landing. places: metres, x, y, z, all in one mesh."""
    p = Piece('Sign stake • distances'); [p.add(*[turn(q, 'Z', 90).move((x, y, z + 2.6)) for q in board(['%d m' % d], (3.4, 1.5), 'ffc93a' if d >= 100 else WHITE, INK, RED, [.85], 0, 3.2)]) for d, x, y, z in places]; return p.mesh()


# ---------------------------------------------------------------- the ball beyond the ground
def rest(rim, base, extent):
    """The moon's other side, down to its south pole, with craters. rim(t) is the ground's own edge at an angle, base(x, y) its height."""
    X0, X1, Y0, Y1 = extent; m = 176; g = np.random.default_rng(12); T = sorted({*[tau * i / m for i in range(m)], *[atan2(b, a) % tau for a in (X0, X1) for b in (Y0, Y1)]}); m = len(T); prof = [(1, -.3), (1.03, -9), (1.07, -24), (1.12, -45), (1.17, -74), (1.22, -110), (1.255, -152), (1.28, -200), (1.285, -262), (1.26, -330), (1.2, -402), (1.1, -480), (.93, -554), (.7, -620), (.38, -668), (.01, -690)]
    P = np.array([[(rim(t)[0] * k, rim(t)[1] * k, (base(*rim(t)) if j < 4 else 0) * (1 - j / 4 if j else 1) + d) for t in T] for j, (k, d) in enumerate(prof)]); s = loft([[tuple(q) for q in r] for r in P], True, False); n = s.normals()
    if (n[:, :2] * s.v[:, :2]).sum() < 0: s.f = s.f[:, ::-1]
    s.c = mix(HOLE, RIND, .35 + .3 * np.sin(s.v[:, 2] / 31 + 2 * np.sin(s.v[:, 0] / 90)))
    for _ in range(46):
        q = s.v[int(g.integers(len(s.v)))]; r = g.uniform(18, 52); e = np.linalg.norm(s.v - q, axis=1) / r; s.v = s.v - s.normals() * (7 * np.clip(1 - e, 0, 1) * (s.v[:, 2] < -20))[:, None]; s.c = mix(s.c, DEEP, .85 * np.clip((1 - e) * 4, 0, 1) * (s.v[:, 2] < -12)); s.c = mix(s.c, CHEESE, .6 * np.exp(-((e - 1.12) / .12) ** 2) * (s.v[:, 2] < -12))
    return Piece('Rest of the moon').add(s, mat=rough_()).mesh()
