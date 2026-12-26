"""The board giant comes back halfway at the airport as OVERSIZE BAGGAGE. Only the new parts are made here, on his own bones. Writes tiny-airport.blend:

  python oversize.py        (Blender 5.3 as a Python module, or blender -b --factory-startup -P oversize.py)

His board becomes an enormous suitcase. It hangs on the same two bones, fills the same space and is no thicker, so every move still fits: its lid snaps off where the board snapped.
Solid parts have plain colours. They take the nearest one in the giant's own picture, so they need no paint of their own."""
import sys
from math import *
from pathlib import Path
import bpy, numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[2] / 'map-coast/pieces/storm-tide/source')]
from mathutils import Matrix, Vector as V
from kit import Shape, ball, letters, loft, rgb, smooth, tube
WHITE, INK, YELLOW, ORANGE, RED, TEAL, BLUE, SHADE = 'fbf3e4', '26304a', 'f3b94f', 'ef7f45', 'dd4f3f', '3fb5b0', '2f7f96', 'c8923c'
COLOURS = (WHITE, INK, YELLOW, ORANGE, RED, TEAL, BLUE, SHADE)
FRONT, BACK, HALF, FOOT, SEAM, TOP = -3.72, -2.72, 2.02, .42, 7.35, 9.72
Z_ = V((0, 0, 1))


def turn(s, axis, deg, p=(0, 0, 0)): p = np.array(p, float); s.v = (s.v - p) @ np.array(Matrix.Rotation(radians(deg), 3, axis)).T + p; return s
def move(s, x=0, y=0, z=0): s.v = s.v + (x, y, z); return s
def lean(z): return -.0 if z < 7 else .28 * ((z - 7) / 2.7) ** 1.5          # the board's nose bends back towards him, and so does the lid


def outline(x0, x1, z0, z1, r, n=5):
    """A rounded rectangle seen from the front, starting at the bottom right. r: the four radii, bottom right first, against the clock."""
    out = []
    for (cx, cz, a), q in zip(((x1, z0, -90), (x1, z1, 0), (x0, z1, 90), (x0, z0, 180)), r):
        sx, sz = (-1 if cx == x1 else 1), (1 if cz == z0 else -1)
        for i in range(n + 1): t = radians(a + 90 * i / n); out.append((cx + sx * q + cos(t) * q, cz + sz * q + sin(t) * q))
    return out


def plate(x0, x1, z0, z1, r, y0, y1, bevel, colour, rim=None):
    """A thick rounded plate with soft edges. y0 is its front."""
    r = (r,) * 4 if isinstance(r, (int, float)) else r; rings = []
    for y, k in ((y1, 0 if rim is None else 0), (y0 + bevel, 0), (y0 + bevel * .3, bevel * .3), (y0, bevel)): rings.append([(x, y, z) for x, z in outline(x0 + k, x1 - k, z0 + k, z1 - k, [max(.01, q - k) for q in r])])
    return loft(rings, True, True).paint(colour)


def shut(s):
    for i, z in enumerate(s.v[:, 2]): s.v[i, 1] += lean(z)
    return s


def word(text, x, z, high, colour, y, wide=None, tilt=0, deep=.07):
    s = letters(text, high, deep, 1); w = np.ptp(s.v[:, 0])
    if wide and w > wide: s.v[:, 0] *= wide / w
    return move(turn(s, 'Y', tilt), x, y, z).paint(colour)


def strap(z, colour, metal=True):
    s = plate(-HALF - .09, HALF + .09, z - .3, z + .3, .12, FRONT - .14, BACK + .1, .06, colour)
    if metal: s.add(plate(-1.62, -.98, z - .42, z + .42, .12, FRONT - .24, FRONT, .06, YELLOW), plate(-1.45, -1.15, z - .24, z + .24, .05, FRONT - .27, FRONT, .03, INK))
    return s


def body(step):
    """The case itself, up to the seam."""
    s = plate(-HALF, HALF, FOOT, SEAM, (.55, .06, .06, .55), FRONT, BACK, .2, TEAL)
    s.add(plate(-HALF - .05, HALF + .05, FOOT - .04, FOOT + .75, (.58, .05, .05, .58), FRONT - .05, BACK + .02, .16, INK))                       # scuffed all the way up
    for x in (-1.78, 1.78): s.add(plate(x - .1, x + .1, 1.35, SEAM - .1, .09, FRONT - .07, FRONT + .05, .05, BLUE))
    for x in (-1.35, 1.35):                                 # four little wheels. Nobody has ever got them to roll the same way
        for y in (-3.45, -2.95): w = move(tube([(-.12, 0, 0), (.12, 0, 0)], .27, 12), x, y, .24); s.add(turn(w, 'Z', 24 if x > 0 else -35, (x, y, 0)).paint(INK), ball((x, y, .47), (.17, .17, .12), 1).paint(YELLOW))
    # the sticker that says it
    s.add(plate(-1.6, 1.6, 2.0, 6.55, .22, FRONT - .1, FRONT + .05, .04, RED), plate(-1.47, 1.47, 2.13, 6.42, .16, FRONT - .13, FRONT, .03, WHITE))
    y = FRONT - .14
    s.add(word('OVER', 0, 5.65, 1.12, RED, y, 2.7), word('SIZE', 0, 4.28, 1.12, RED, y, 2.7), plate(-1.35, 1.35, 2.62, 3.4, .1, FRONT - .16, FRONT, .03, INK), word('BAGGAGE', 0, 3.01, .46, WHITE, FRONT - .17, 2.45))
    for i in range(13): w = (.05, .09, .035, .07)[i % 4]; x = -1.2 + i * .2; s.add(plate(x - w, x + w, 2.24, 2.5, .01, FRONT - .15, FRONT, .01, INK))        # its bar code
    # handles for his hands, on the back
    for z in (3.45, 5.45): s.add(tube([(-.75, BACK, z), (-.6, BACK + .42, z), (.6, BACK + .42, z), (.75, BACK, z)], .15, 8, Z_).paint(INK))
    if step == 0: s.add(strap(SEAM - .02, INK))
    if step == 1:
        s.add(strap(SEAM - .02, INK)); s.add(sock(1.55, SEAM + .1, 20))
        for x, z, a in ((.95, 6.15, 32), (-1.15, 1.75, -28)): s.add(turn(plate(x - .85, x + .85, z - .2, z + .2, .03, FRONT - .21, FRONT, .02, YELLOW), 'Y', a, (x, 0, z)))        # parcel tape
    if step in (2, 3): s.add(burst()); s.add(turn(plate(-1.0, .9, 4.75, 5.15, .03, FRONT - .22, FRONT, .02, YELLOW), 'Y', -24, (0, 0, 4.95)), turn(plate(-1.6, .1, 1.5, 1.88, .03, FRONT - .21, FRONT, .02, YELLOW), 'Y', 18, (-.8, 0, 1.7)))
    return s


def sock(x, z, a):
    s = tube(smooth([(0, 0, -.2), (0, -.35, .1), (.02, -.45, -.35), (.02, -.45, -.95), (.1, -.62, -1.15), (.15, -.85, -1.2)], 3), .19, 8, None, .7).paint(WHITE); n = len(s.v); s.c[(s.v[:, 2] < -.45) & (s.v[:, 2] > -.75)] = rgb(RED)
    return move(turn(s, 'Y', a), x, FRONT + .1, z)


def burst():
    """What he packed: everything, unfolded. It swells out where the lid was."""
    s = Shape(); g = np.random.default_rng(9)
    for i, (x, h, c) in enumerate(((-1.55, .35, RED), (-1.0, .62, WHITE), (-.35, .5, ORANGE), (.3, .72, YELLOW), (.95, .5, RED), (1.5, .32, WHITE), (-.65, .28, BLUE), (.65, .3, ORANGE))): s.add(turn(ball((x, -3.2 + g.uniform(-.12, .1), SEAM + h * .45), (.52, .42, h), 2).paint(c), 'Y', g.uniform(-18, 18), (x, 0, SEAM)))
    s.add(sock(1.35, SEAM + .2, 14))
    # swimming trunks hang over the edge
    t = plate(-1.75, -.55, SEAM - .85, SEAM + .15, .08, FRONT - .26, FRONT - .05, .06, ORANGE); t.add(plate(-1.8, -1.2, SEAM - 1.2, SEAM - .7, .06, FRONT - .26, FRONT - .05, .06, ORANGE), plate(-1.1, -.5, SEAM - 1.2, SEAM - .7, .06, FRONT - .26, FRONT - .05, .06, ORANGE))
    for x, z in ((-1.45, -.35), (-.85, -.55), (-1.5, -.95), (-.8, -1.0), (-1.1, -.1)): t.add(ball((x, FRONT - .27, SEAM + z), (.12, .04, .12), 1).paint(WHITE))
    return s.add(t)


def lid(step):
    """The top of the case with the handle. It snaps off."""
    s = plate(-HALF, HALF, SEAM + .02, TOP - .35, (.06, .7, .7, .06), FRONT, BACK, .2, TEAL)
    for x in (-1.78, 1.78): s.add(plate(x - .1, x + .1, SEAM + .15, 8.55, .09, FRONT - .07, FRONT + .05, .05, BLUE))
    s.add(tube(smooth([(-.75, -3.2, TOP - .45), (-.72, -3.2, TOP - .02), (-.4, -3.2, TOP + .1), (.4, -3.2, TOP + .1), (.72, -3.2, TOP - .02), (.75, -3.2, TOP - .45)], 3), .15, 8, V((0, 1, 0))).paint(INK))
    y = FRONT - .11                                         # two stickers of places he didn't fit into either
    s.add(turn(tube([(-.95, FRONT + .02, 8.55), (-.95, FRONT - .09, 8.55)], .66, 18).paint(ORANGE), 'Y', 0)); s.add(tube([(-.95, FRONT, 8.55), (-.95, FRONT - .11, 8.55)], .55, 18).paint(WHITE), word('GATE', -.95, 8.75, .26, INK, y, .85), word('9', -.95, 8.4, .36, RED, y))
    s.add(turn(plate(-.05, 1.6, 8.05, 8.75, .1, FRONT - .09, FRONT + .05, .03, YELLOW).add(word('HEAVY', .78, 8.4, .4, INK, FRONT - .1, 1.4)), 'Y', -9, (.8, 0, 8.4)))
    if step == 1: s.add(turn(plate(.2, 1.7, 7.65, 8.0, .03, FRONT - .15, FRONT, .02, WHITE), 'Y', 24, (.9, 0, 7.8)))
    if step == 3: s.add(ball((-.9, -3.25, SEAM), (.7, .38, .35), 2).paint(ORANGE), ball((.5, -3.2, SEAM - .02), (.8, .36, .4), 2).paint(WHITE), ball((1.35, -3.2, SEAM), (.45, .35, .25), 2).paint(RED))
    return shut(s)


def pillow():
    """A neck pillow, open in front, so his chin keeps its room. On his back only the seam shows above the sunburn."""
    P = [(sin(a) * 1.95, .05 + cos(a) * 1.55, 9.55 + .32 * cos(a)) for a in np.linspace(-2.25, 2.25, 25)]; r = [.5 * sin(pi * (.12 + .76 * t)) ** .45 for t in np.linspace(0, 1, 25)]
    s = tube(P, r, 12, Z_, 1.0); u = np.repeat(np.arange(25), 12); s.paint(BLUE); band = np.r_[(u // 2) % 3 == 1, [False, False]][:len(s.v)]; s.c[band] = rgb(WHITE); return s


def tag():
    """The label they stuck on him: a paper loop around his wrist, and what it says."""
    s = tube([(4.78 + cos(a) * 1.02, -.6 + sin(a) * 1.02, 4.62) for a in np.linspace(0, tau, 21)], .2, 8, Z_, .25).paint(WHITE); return s


def big_tag():
    """The luggage tag on a string, in the place of his whistle."""
    s = tube(smooth([(-1.5, -.9, 9.6), (-1.15, -1.95, 9.1), (0, -2.5, 8.35), (1.15, -1.95, 9.1), (1.5, -.9, 9.6)], 5), .09, 6).paint(WHITE)
    t = plate(-.62, .62, 6.75, 8.35, (.1, .4, .4, .1), -2.72, -2.55, .04, ORANGE); t.add(plate(-.45, .45, 6.92, 7.8, .05, -2.75, -2.6, .02, WHITE), word('TINY', 0, 7.52, .28, INK, -2.76, .8), word('1.2 T', 0, 7.14, .24, RED, -2.76, .8), tube([(0, -2.78, 8.08), (0, -2.6, 8.08)], .13, 10).paint(INK)); return s.add(t)


def cap():
    """The gull is the captain now."""
    s = Shape(); c = (0, -.42, 15.72)
    s.add(tube([(c[0], c[1], c[2] - .02), (c[0], c[1], c[2] + .14)], [.33, .35], 12).paint(INK), loft([[(c[0] + cos(tau * i / 14) * r, c[1] + sin(tau * i / 14) * r - y, c[2] + z) for i in range(14)] for r, y, z in ((.35, 0, .14), (.52, .02, .27), (.5, .02, .33), (.2, 0, .4))]).paint(WHITE))
    s.add(ball((c[0], c[1] - .3, c[2] + .02), (.27, .2, .035), 1).paint(INK), ball((c[0], c[1] - .42, c[2] + .19), (.09, .05, .09), 1).paint(YELLOW)); return s


def mesh(rig, name, groups):
    whole = Shape().add(*[s for _, s in groups]); me = whole.mesh(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); at = 0
    for bone, s in groups:
        g = o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone); g.add(list(range(at, at + len(s.v))), 1, 'REPLACE'); at += len(s.v)
    me.polygons.foreach_set('use_smooth', np.ones(len(whole.f), bool)); me.set_sharp_from_angle(angle=radians(35))
    near = {h: rgb(h) for h in COLOURS}; kinds = []; index = []
    for c in whole.c[whole.f].mean(1):
        h = min(near, key=lambda k: ((near[k] - c) ** 2).sum())
        if h not in kinds: kinds.append(h)
        index.append(kinds.index(h))
    for h in kinds:
        m = bpy.data.materials.get('Oversize ' + h)
        if not m: m = bpy.data.materials.new('Oversize ' + h); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*rgb(h), 1); p.inputs['Roughness'].default_value = .5; m.diffuse_color = (*rgb(h), 1)
        me.materials.append(m)
    me.polygons.foreach_set('material_index', index); me.update(); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig; return o


def make(rig):
    out = [mesh(rig, 'BG_S0123_Airport_Things', [('chest', pillow()), ('chest', big_tag()), ('forearm_L', tag()), ('gull', cap())])]
    out += [mesh(rig, f'BG_S{k}_Airport_Case', [('board', body(k))]) for k in range(4)]
    return out + [mesh(rig, f'BG_S{k}_Airport_Lid', [('board_top', lid(k))]) for k in (0, 1, 3)]


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(HERE.parents[2] / 'bosses/board-giant.blend')) as (a, b): b.objects = ['BG_Rig']
    rig = b.objects[0]; bpy.context.scene.collection.objects.link(rig); rig.animation_data_clear()
    for x in list(bpy.data.actions): bpy.data.actions.remove(x)
    for o in make(rig): o.data.calc_loop_triangles(); print(o.name, len(o.data.loop_triangles), 'triangles')
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE.parent / 'tiny-airport.blend'), compress=True)
