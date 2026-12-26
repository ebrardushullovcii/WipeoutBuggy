"""King Kelvin comes back halfway on the moon, with a goldfish bowl for a helmet. Only the new parts are made here, on the king's own bones. Writes king-moon.blend:

  python king.py        (Blender 5.3 as a Python module, or blender -b --factory-startup -P king.py)

Every part hangs on the bones of his wig, which he doesn't wear under the bowl. So the bowl flies off his head in Wipeout exactly when and where the wig did. The fish hangs on the wig's side curl, which swings, so it bobs about.
Solid parts have plain colours. They take the nearest one in the king's own picture, so they need no paint of their own. Everything see-through is one part per damage step, with its colour and how solid it is in the points."""
import sys
from math import *
from pathlib import Path
import bpy, numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[2] / 'map-coast/pieces/storm-tide/source')]
from mathutils import Matrix, Vector as V
from kit import Shape, ball, letters, loft, rgb, smooth, through, tube
WHITE, INK, ORANGE, AMBER, GOLD, SAND, TEAL, STEEL, DARK, RED, SKIN, PINK = 'fffaf0', '1d2436', 'f57d28', 'f6b857', 'f7cf34', 'edc37b', '27a39a', 'b9c9d2', '343645', 'd04935', 'f3c9a0', 'f19696'
C, R, N = np.array((0, -.25, 13.95)), 2.92, 28
FOOT, TOP = 11.62, 16.25                                   # where the glass begins and ends
WATER = {0: 13.2, 1: 12.85, 2: 12.35}
at = lambda z: sqrt(max(0, R * R - (z - C[2]) ** 2))


def turn(s, axis, deg, p=(0, 0, 0)): p = np.array(p, float); s.v = (s.v - p) @ np.array(Matrix.Rotation(radians(deg), 3, axis)).T + p; return s
def move(s, x=0, y=0, z=0): s.v = s.v + (x, y, z); return s
def on(a, z, out=0.): """A point on the glass: a in degrees, 0 is the front, 90 is his left."""; r = at(z) + out; return V((sin(radians(a)) * r, C[1] - cos(radians(a)) * r, z))
def ring(z, r, w, colour, flat=1., n=N): return tube([(cos(tau * i / n) * r, C[1] + sin(tau * i / n) * r, z) for i in range(n)] + [(r, C[1], z), (cos(tau / n) * r, C[1] + sin(tau / n) * r, z)], w, 8, Z_, flat).paint(colour)
Z_ = V((0, 0, 1))


def fish(crown=False):
    """The goldfish: fat, orange and very pleased with himself. Looks to -Y, his middle is the origin, about 1.5 m long."""
    s = Shape(); s.add(ball((0, 0, 0), (.46, .66, .52), 3).paint(ORANGE), ball((0, -.1, -.2), (.4, .5, .33), 2).paint(AMBER))
    for q in (-1, 1):
        s.add(ball((q * .33, -.42, .2), (.2, .19, .24), 2).paint(WHITE), ball((q * .4, -.57, .19), (.1, .07, .14), 2).paint(INK), ball((q * .37, -.63, .25), .035, 1).paint(WHITE))
        s.add(turn(ball((q * .33, -.44, .4), (.23, .2, .09), 2).paint(ORANGE), 'Y', q * 14, (q * .33, -.44, .4)))          # the smug lids
        s.add(turn(ball((q * .62, .1, -.12), (.32, .2, .07), 2).paint(AMBER), 'Y', q * 28, (q * .4, .1, -.12)))
        s.add(turn(ball((q * .2, 1.0, .12), (.13, .46, .3), 2).paint(AMBER), 'Z', q * -24, (0, .6, 0)))
    s.add(ball((0, .1, .52), (.08, .38, .28), 2).paint(AMBER)); s.add(tube(smooth([(-.17, -.6, -.12), (-.05, -.66, -.17), (.1, -.65, -.14), (.22, -.58, -.02)], 4), .035, 6).paint(INK))
    if crown:
        for i in range(5): a = tau * i / 5; s.add(tube([(cos(a) * .21, -.15 + sin(a) * .21, .48), (cos(a) * .27, -.15 + sin(a) * .27, .9)], [.12, .015], 6).paint(GOLD))
        s.add(move(tube([(cos(tau * i / 14) * .24, sin(tau * i / 14) * .24, 0) for i in range(15)], .07, 6), 0, -.15, .52).paint(GOLD))
    return s


def solid(step):
    """The parts that aren't see-through, as (bone, shape)."""
    out = Shape(); swim = Shape(); z = WATER.get(step, 12.2)
    out.add(ring(FOOT - .02, at(FOOT) + .08, .27, GOLD), ring(FOOT - .34, at(FOOT) + .02, .2, STEEL))          # the collar of a space suit
    for i in range(8): p = V((sin(tau * i / 8) * (at(FOOT) + .32), C[1] - cos(tau * i / 8) * (at(FOOT) + .32), FOOT)); out.add(ball(p, .11, 1).paint(DARK))
    # gravel, with a castle on his right shoulder
    g = np.random.default_rng(3)
    for i in range(46): a = tau * i / 46; k = g.uniform(1.42, 1.68); out.add(ball((sin(a) * k, C[1] - cos(a) * k, FOOT + .28 + g.uniform(0, .16)), (.17, .17, .13), 1).paint((SAND, GOLD, SAND, PINK)[i % 4]))
    castle = Shape()
    for x, h in ((-.26, .75), (.26, 1.0)):
        castle.add(tube([(x, 0, 0), (x, 0, h)], [.21, .19], 9).paint(PINK), tube([(x, 0, h), (x, 0, h + .42)], [.27, .02], 9).paint(RED))
    castle.add(tube([(-.26, 0, .28), (.26, 0, .28)], .22, 8).paint(PINK), ball((0, -.2, .2), (.12, .07, .17), 2).paint(INK)); out.add(move(turn(castle, 'Z', -35), -1.86, C[1] - .95, FOOT + .5))
    if step == 0: out.add(ring(TOP, at(TOP) + .03, .15, STEEL))
    if step in (1, 2):                                     # cracks, and the plaster that is meant to stop the leak
        def crack(points, w=.045): return tube([on(a, q, .03) for a, q in points], [w * k for k in np.linspace(1.2, .35, len(points))], 5).paint(WHITE)
        for flip, base, high in ((1, 28, 15.2), *(((-1, 40, 14.9), (1, 95, 14.2)) if step == 2 else ())):
            b = flip * base
            out.add(crack([(b, high), (b + 7, high - .45), (b - 1, high - .8), (b + 8, high - 1.3)]), crack([(b, high), (b + 13, high + .15), (b + 20, high - .15)]), crack([(b, high), (b - 6, high + .5), (b + 2, high + .8)]), crack([(b, high), (b - 11, high - .2), (b - 16, high - .05)]))
            for k in (42, -42):
                p = on(b, high, .1); n = (p - V(C)).normalized(); s = through(Shape(*_box((1.15, .36, .1))), ('BEVEL', dict(width=.045, segments=2))).paint(SKIN); m = Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(radians(k), 4, 'Z'); s.move(m); out.add(s)
        if step == 1: out.add(ring(TOP, at(TOP) + .03, .15, STEEL))
    # the fish looks out next to his ear. When the bowl is broken it has taken his crown
    f = fish(step == 2); f.v *= 1.12
    swim.add(move(turn(f, 'Z', 48), 1.98, C[1] - .98, z - .02))
    return [('wig', out), ('wig.L', swim)]


def _box(size): v = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * size; return v, [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]


def glass(step):
    """Water, glass and the light on it. Returns a shape and how solid each point is."""
    z = WATER[step]; parts = []
    def add(s, a): parts.append((s, np.broadcast_to(np.asarray(a, float), len(s.v)).copy()))
    # the back of the bowl first, then the water, then the front: they're drawn in this order
    broken = lambda a: TOP if step < 2 else 14.75 + .95 * sin(a * 2 + .6) + .42 * (1 if int(a / tau * 13) % 2 else -1)
    def wall(front):
        n = 78 if step == 2 else N; k = 15; ang = [(-pi / 2 + pi * i / (n // 2)) + (0 if front else pi) for i in range(n // 2 + 1)]
        rows = []
        for j in range(k):
            row = []
            for a in ang: top = broken(a % tau); q = FOOT + (min(top, TOP) - FOOT) * j / (k - 1); r = at(q); row.append((sin(a) * r, C[1] - cos(a) * r, q))
            rows.append(row)
        s = loft(rows, False, False); n_ = s.v - C; n_ /= np.linalg.norm(n_, axis=1)[:, None]
        rim = np.clip(abs(n_[:, 0]) ** 5, 0, 1); s.paint('dff6ff'); add(s, .07 + .28 * rim + .1 * np.clip((s.v[:, 2] - TOP + .5) / .5, 0, 1)); return s
    wall(False)
    rows = [[(sin(tau * i / N) * (at(q) - .06), C[1] - cos(tau * i / N) * (at(q) - .06), q) for i in range(N)] for q in np.linspace(FOOT + .05, z, 7)]; s = loft(rows, True, False); s.paint('35b9d6'); s.c = s.c * (.75 + .25 * ((s.v[:, 2] - FOOT) / (z - FOOT)))[:, None]; add(s, .42)
    inner, outer = 1.45, at(z) - .06; wave = lambda a: .05 * sin(5 * a)
    top = loft([[(sin(tau * i / N) * r, C[1] - cos(tau * i / N) * r, z + wave(tau * i / N)) for i in range(N)] for r in (inner, outer)], True, False); top.paint('a8f1f4'); add(top, .55)
    line = tube([(sin(tau * i / N) * (outer + .02), C[1] - cos(tau * i / N) * (outer + .02), z + wave(tau * i / N)) for i in range(N + 1)], .05, 5).paint('e8ffff'); add(line, .9)
    for a, h, r in ((62, .35, .1), (70, .62, .07), (-30, .4, .09), (-38, .72, .12), (-26, .95, .06), (20, .5, .08)): p = on(a, min(FOOT + .4 + h, z - .1), -.18); add(ball(p, r, 2).paint('ffffff'), .75)
    wall(True)
    if step == 2:                                          # the broken edge catches the light
        q = [tau * i / 78 for i in range(79)]; add(tube([(sin(a) * at(broken(a % tau)), C[1] - cos(a) * at(broken(a % tau)), broken(a % tau)) for a in q], .045, 5).paint('ffffff'), .85)
    # light on the glass: the drawn kind, a long one and a short one
    def shine(a0, a1, z0, z1, w): pts = [on(a0 + (a1 - a0) * t, z0 + (z1 - z0) * t, .03) for t in np.linspace(0, 1, 9)]; add(tube(pts, [w * sin(pi * (.08 + .84 * t)) ** .6 for t in np.linspace(0, 1, 9)], 6, None, .5).paint('ffffff'), .92)
    if step < 2: shine(-52, -46, 14.3, 15.75, .15)
    shine(-56, -57, 13.45, 13.9, .13); shine(56, 40, 14.9 if step < 2 else 13.3, 15.8 if step < 2 else 13.8, .1)
    whole = Shape().add(*[s for s, _ in parts]); return whole, np.concatenate([a for _, a in parts])


def wreck():
    """What's left at the end: the bottom of the bowl floats on the puddle like a boat, with the fish as its captain and his crown on."""
    s = Shape(); s.add(ring(FOOT - .02, at(FOOT) + .08, .27, GOLD), ring(FOOT - .34, at(FOOT) + .02, .2, STEEL)); g = np.random.default_rng(3)
    for i in range(46): a = tau * i / 46; k = g.uniform(.5, 1.6); s.add(ball((sin(a) * k, C[1] - cos(a) * k, FOOT + .1 + g.uniform(0, .2)), (.2, .2, .15), 1).paint((SAND, GOLD, SAND, PINK)[i % 4]))
    f = fish(True); f.v *= 1.55; s.add(move(f, 0, C[1], FOOT + 1.1)); return [('wig', s)]


def mesh(rig, name, groups, alpha=None):
    whole = Shape().add(*[s for _, s in groups]); me = whole.mesh(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); at_ = 0
    for bone, s in groups:
        g = o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone); g.add(list(range(at_, at_ + len(s.v))), 1, 'REPLACE'); at_ += len(s.v)
    me.polygons.foreach_set('use_smooth', np.ones(len(whole.f), bool)); me.set_sharp_from_angle(angle=radians(40))
    if alpha is None:
        key = (whole.c[whole.f].mean(1) * 1e4).round().astype(int); kinds, back = np.unique(key, axis=0, return_inverse=True); names = {tuple((rgb(h) * 1e4).round().astype(int)): h for h in (WHITE, INK, ORANGE, AMBER, GOLD, SAND, TEAL, STEEL, DARK, RED, SKIN, PINK)}
        for k in kinds:
            h = names[tuple(k)]; m = bpy.data.materials.get('Moon ' + h)
            if not m: m = bpy.data.materials.new('Moon ' + h); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*rgb(h), 1); p.inputs['Roughness'].default_value = .4; m.diffuse_color = (*rgb(h), 1)
            me.materials.append(m)
        me.polygons.foreach_set('material_index', back.ravel().astype('i'))
    else:
        a = me.color_attributes.new('Dye', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[whole.c, alpha].astype('f').ravel()); m = bpy.data.materials.get('Moon glass')
        if not m:
            m = bpy.data.materials.new('Moon glass'); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Dye'; t.links.new(c.outputs[0], p.inputs['Base Color']); t.links.new(c.outputs[1], p.inputs['Alpha']); p.inputs['Roughness'].default_value = .08; m.surface_render_method = 'BLENDED'
        me.materials.append(m)
    me.update(); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig; return o


def make(rig):
    out = []
    for k in (0, 1, 2): w, a = glass(k); out += [mesh(rig, f'KK_S{k}_Moon_Bowl', solid(k)), mesh(rig, f'KK_S{k}_Moon_Glass', [('wig', w)], a)]
    return out + [mesh(rig, 'KK_S3_Moon_Wreck', wreck())]


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(HERE.parents[2] / 'bosses/surfer-king/surfer-king.blend')) as (a, b): b.objects = ['KK_Rig']
    rig = b.objects[0]; bpy.context.scene.collection.objects.link(rig); rig.animation_data_clear()
    for x in list(bpy.data.actions): bpy.data.actions.remove(x)
    for o in make(rig): o.data.calc_loop_triangles(); print(o.name, len(o.data.loop_triangles), 'triangles')
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE.parent / 'king-moon.blend'), compress=True)
