"""What moves and marks the slopes of the ski valley: the avalanche, what it carries along, the crack and the pennants of a full slope, and the trail of the snowman's head.

  python build.py   writes events.blend. photo.py takes the pictures. The import makes the lighter versions for far away

All of them share the one small picture of ../pieces/paint.py. One unit is a metre. Downhill is +X."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'pieces'), str(HERE.parent / 'look'), str(HERE.parents[1] / 'map-redwater/look')]
import bpy, bmesh
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from kit import *
from mathutils import noise as wild
import paint as shared

HERE = Path(__file__).resolve().parent                                 # kit brings its own
bpy.ops.wm.read_factory_settings(use_empty=True)
paint = painted('Ski enamel', rough=.42)
DEEPEST = '5c93dc'


def melt(balls, voxel, faces, flat=None):
    """Snow in one piece: many lumps melted together, then thinned out to so many triangles."""
    b = bmesh.new()
    for x, y, z, r, q in balls:
        bmesh.ops.create_icosphere(b, subdivisions=3, radius=1., matrix=at(x, y, z) @ Matrix.Diagonal((r, r, r * q, 1)))
    me = bpy.data.meshes.new('lump'); b.to_mesh(me); b.free(); o = bpy.data.objects.new('lump', me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 3
    def cooked(): bpy.context.view_layer.update(); return bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    full = cooked()
    if flat is not None:                                                  # nobody sees it from below
        b = bmesh.new(); b.from_mesh(full); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, flat), plane_no=(0, 0, 1), clear_inner=True); b.to_mesh(full); b.free()
    out = []
    for n in faces:
        o.modifiers.clear(); o.data = full; d = o.modifiers.new('d', 'DECIMATE'); have = sum(len(p.vertices) - 2 for p in full.polygons); d.ratio = min(1, n / have); out.append(cooked())
    bpy.data.objects.remove(o); return full, out


def snow(name, balls, voxel, faces, low, high, flat=None, extra=None):
    """Lit snow on top, blue in every fold: how much sky a point sees is painted into it."""
    full, versions = melt(balls, voxel, faces, flat); tree = BVHTree.FromPolygons([v.co for v in full.vertices], [tuple(p.vertices) for p in full.polygons]); r = Random(5); made = []
    sky = [V((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, 1)) + .25)).normalized() for _ in range(26)]
    for k, me in enumerate(versions):
        open_ = [sum(tree.ray_cast(v.co + v.normal * .12, d, 7)[0] is None and d.dot(v.normal) > -.1 for d in sky) / len(sky) for v in me.vertices]
        def col(i, p):
            t = min(1, max(0, (p.z - low) / (high - low))); s = open_[i] * .82 + t * .3
            return mix(mix(DEEPEST, DEEP, min(1, s * 3)), mix(SHADE, SNOW, min(1, max(0, s * 1.55 - .42))), min(1, max(0, s * 2.1 - .2)))
        b = Kit(3); P = [v.co.copy() for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; b.v = P; b.f = F; b.sm = [True] * len(F); b.c = [[col(i, P[i]) for i in f] for f in F]
        if extra: extra(b, k)
        made.append(b.save(name + ('' if k == 0 else '_LOD%d' % k), paint))
    return made


def crest(seed):
    """9.4 m of an avalanche's front. It curls over like a breaking wave, and its back runs out flat."""
    r = Random(seed); B = []
    for i in range(7):                                                    # the wall
        y = -4.2 + i * 1.4
        B += [(-.6 + r.uniform(-.4, .4), y, 1.1, r.uniform(1.5, 1.9), .9), (-1.1 + r.uniform(-.4, .4), y + r.uniform(-.3, .3), 2.7 + r.uniform(-.2, .3), r.uniform(1.25, 1.6), .95)]
    for i in range(6):                                                    # the curl, thrown forward
        y = -3.9 + i * 1.56 + r.uniform(-.25, .25); h = 4.2 + r.uniform(-.45, .6); B += [(-.5, y, h, r.uniform(.95, 1.3), .9), (.75 + r.uniform(0, .5), y + .2, h + .1, r.uniform(.7, .95), .85), (1.75 + r.uniform(-.1, .5), y, h - .55, r.uniform(.42, .62), 1.)]
    for i in range(10): B.append((1.3 + r.uniform(-.4, 1.3), -4.4 + i * .97, .35 + r.uniform(0, .3), r.uniform(.6, 1.05), .85))   # rolls ahead of it
    for i in range(12): t = r.random(); B.append((-2.6 - 5.6 * t, r.uniform(-4.2, 4.2), 1.5 * (1 - t) - .25, r.uniform(1.2, 1.8) * (1 - .35 * t), .75))   # its back
    for i in range(9): B.append((r.uniform(-.8, 2.6), r.uniform(-4.4, 4.4), r.uniform(4.9, 5.7), r.uniform(.16, .34), 1.))   # spray
    return B


def ball_of_snow(seed):
    r = Random(seed); return [(0, 0, 0, .8, 1.)] + [(*(V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * .62), r.uniform(.28, .46), 1.) for _ in range(16)]


def ski(b, M, col, n):
    b.box((0, 0, .5), (.17, .05, 3.), col, M, .02)
    if n < 2: b.tube([(0, 0, 1.98), (0, -.1, 2.2), (0, -.32, 2.36)], .07, 5, col, M); b.box((0, -.02, .8), (.18, .07, .3), CREAM, M, .01)


def caught(b, k):
    """What it took along on the way down. Nobody has asked for the sledge back."""
    ski(b, rot('X', 28) @ rot('Y', 24) @ at(.15, 0, .3), RED, k); ski(b, rot('X', -152) @ rot('Y', -20) @ at(0, .1, .2), TEAL, k)
    M = rot('Y', 100) @ rot('Z', 35) @ at(0, 0, .62)                      # a young fir, head first
    for i in range(3 if k < 2 else 1): b.lathe([(.62 - .16 * i, .25 + .42 * i), (.05, .95 + .42 * i)], 8 if k == 0 else 5, ['2f7d5b' if i % 2 else '277050'], M, False, (True, False))
    if k == 2: return
    M = rot('Y', -78) @ rot('Z', 80) @ at(0, 0, .55)                      # legs with flippers, still kicking
    for f in (-1, 1): b.tube([(f * .14, 0, 0), (f * .24, .05, .55), (f * .32, -.08 * f, 1.02)], [.15, .13, .09], 7 if k == 0 else 5, 'eab08a', M); b.box((f * .34, -.26, 1.08), (.24, .6, .07), YELLOW, M, .02)
    b.tube([(-.17, 0, .05), (-.2, .02, .34)], .2, 7, 'ff4f8b', M); b.tube([(.17, 0, .05), (.2, .02, .34)], .2, 7, 'ff4f8b', M)
    M = rot('X', 95) @ rot('Z', -20) @ at(0, 0, .72)                      # half a sledge
    for x in (-.32, .32): b.tube([(x, -.5, .1), (x, .55, .1), (x, .85, .32)], .05, 5, RED, M)
    for y in (-.3, .05, .4): b.box((0, y, .26), (.86, .24, .07), WOOD, M, .02)


def crack(k):
    """4.2 m of the blue gash at the top of a full slope. Its lips are broken snow, so you see it from the air and from the valley."""
    b = Kit(41); r = Random(12); n = (15, 8, 4)[k]; Yy = [-2.1 + 4.2 * i / (n - 1) for i in range(n)]
    mid = lambda y: .17 * sin(y * 2.6) + .1 * sin(y * 5.7 + 1); wide = lambda y: .36 + .1 * sin(y * 3.3 + .6)
    a = [V((mid(y) - wide(y), y, .05)) for y in Yy]; c = [V((mid(y) + wide(y), y, .05)) for y in Yy]; m = [V((mid(y), y, .035)) for y in Yy]
    b.ribbon(m, a, '1c5fd0'); b.ribbon(c, m, '2f86ea')
    for f, L in ((-1, a), (1, c)):                                        # uphill it stands higher, that's where the slope tore off
        h = .52 if f < 0 else .26; T = [p + V((f * .16, 0, h * (.75 + .45 * r.random()))) for p in L]; O = [p + V((f * (.75 + .3 * r.random()), 0, -.12)) for p in L]
        inner, outer = (T, L) if f < 0 else (L, T); b.ribbon(inner, outer, '7fb6f2'); inner, outer = (O, T) if f < 0 else (T, O); b.ribbon(inner, outer, lambda q: mix(SHADE, SNOW, min(1, max(0, q.z / .3))), None, True)
    for i in range((9, 4, 0)[k]):
        y = r.uniform(-2, 2); f = r.choice((-1, 1)); s = r.uniform(.16, .34); b.box((mid(y) + f * (wide(y) + r.uniform(.25, .7)), y, s * .3), (s, s * 1.3, s * .9), SNOW if i % 3 else 'dcebfb', Matrix.Translation((0, 0, 0)), .04)
    return b.save('Slope_Crack' + ('' if k == 0 else '_LOD%d' % k), paint)


def pennant(k):
    """Stands at the crack of a full slope and trembles. Whoever lands here had better read it."""
    b = Kit(42); n = (9, 6, 4)[k]
    for i in range((7, 4, 2)[k]): q = 4.6 / (7, 4, 2)[k]; b.tube([(0, 0, -.6 + i * q), (0, 0, -.6 + i * q + q)], .085, n, RED if i % 2 else CREAM, None, True, False)
    m = (9, 5, 3)[k]; P = []
    for i in range(m): t = i / (m - 1); h = .58 * (1 - t) + .02; w = .2 * sin(t * 5.5) * t; P += [(w, .07 + t * 2.3, 3.42 - .15 * t + h), (w, .07 + t * 2.3, 3.42 - .15 * t - h)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m - 1)]; C = [(RED if (i // 2) % 2 == 0 else YELLOW) if k < 2 else 'ea6a3a' for i in range(m - 1)]; b.add(P, F, C, True); b.add([(x + .02, y, z) for x, y, z in P], [f[::-1] for f in F], C, True)
    b.lathe([(.14, 3.98), (.17, 4.12), (0, 4.3)], n, [YELLOW])
    for f in ((0, 180) if k < 2 else ()):                                 # the sign, on both sides
        T = at(0, 0, 1.95) @ rot('Z', 90 + f) @ rot('X', 90) @ at(0, 0, .1); b.box((0, 0, 0), (1.75, 1.05, .08), CREAM, T, .03); b.box((0, 0, .03), (1.6, .9, .05), RED, T, .02)
        b.letters('SHH!', .66, CREAM, T @ at(0, 0, .07), fit=1.4)
    if k == 2: b.box((0, 0, 1.95), (.2, 1.75, 1.05), 'e8584c', None, .02)
    b.heap(.6, .3, (10, 7, 5)[k], at(0, 0, -.06), 2)
    return b.save('Slope_Pennant' + ('' if k == 0 else '_LOD%d' % k), paint)


def groove(k):
    """7.4 m of the trail that the snowman's head leaves, rolled flat in the middle and pushed up at both edges."""
    b = Kit(43); r = Random(3); nx, ny = ((10, 23), (5, 12), (2, 5))[k]; P = []
    for i in range(nx):
        x = -3.7 + 7.4 * i / (nx - 1)
        for j in range(ny):
            t = -1 + 2 * j / (ny - 1); a = abs(t); rim = max(0, 1 - abs(a - .84) / .16); wob = wild.noise(V((x * .9, t * 3, 4))) if 0 < i < nx - 1 else 0
            P.append((x, t * 4.6, -.14 if a > .99 else .05 + rim * (.42 + .3 * wob) + (.03 * wob if a < .7 else 0)))
    F = [(i * ny + j, i * ny + ny + j, i * ny + ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]
    b.add(P, F, lambda q: mix(mix('a9c9f0', SHADE, .5 + .5 * wild.noise(q * .7)), SNOW, min(1, max(0, (q.z - .08) / .34))), True, None, 0)
    return b.save('Head_Groove' + ('' if k == 0 else '_LOD%d' % k), paint)


pieces = [snow('Avalanche_Front_A', crest(2), .16, (3000,), 0, 5.2, -.3), snow('Avalanche_Front_B', crest(8), .16, (3000,), 0, 5.2, -.3),
          snow('Avalanche_Lump', ball_of_snow(4), .07, (620,), -1.1, .8), snow('Avalanche_Catch', ball_of_snow(9), .07, (620,), -1.1, .8, None, caught),
          [crack(0)], [pennant(0)], [groove(0)]]
for i, made in enumerate(pieces):
    for k, me in enumerate(made):
        me.validate(); shared.dress(me); o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.location = (k * 14, i * 14, 0); me.calc_loop_triangles(); print(me.name, len(me.loop_triangles), 'triangles', [round(v, 2) for v in o.dimensions])
shared.finish()
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'events.blend'), compress=True)
