"""Shared by all pieces of the corn field: Redwater's modelling tools, the game's own lettering, and a few helpers.

Every piece is built around its own origin and says nothing about where it stands. So the race can take any of them, too."""
import sys, os
sys.path[:0] = ['../map-redwater/look']
from brush import *

# ---- One palette for the whole county
RED, BARN, CREAM, GOLD, ORANGE, TEAL, MINT, VIOLET, INK, WOOD, PALE, STRAW, STEEL = 'c8372d', 'a62c2a', 'fff0cf', 'ffc233', 'f0832b', '178a8c', '7fd8c2', '7b55a8', '2b2342', '9a6238', 'd9a768', 'e8c763', '9fb0b8'


def font():
    f = bpy.data.fonts.get('BowlbyOne-Regular') or bpy.data.fonts.load(os.path.abspath('../screens/fonts/BowlbyOne-Regular.ttf')); return f


class Piece(Batch):
    """A Batch that can write, and knows a few farm things."""
    def write(s, word, size, col, M, depth=.05, align='CENTER', wide=None, gap=1.):
        """Letters standing upright, facing -Y of M. wide: squeezed to fit into this many metres. No curve is rounder than it has to be."""
        cu = bpy.data.curves.new('t', 'FONT'); cu.font = font(); cu.body = word; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = depth / 2; cu.resolution_u = 1; cu.space_line = .8 * gap
        o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = [v.co.copy() for v in me.vertices]          # depth 0: only the front, a sixth of the triangles
        k = 1. if wide is None or not P else min(1., wide / max(1e-6, max(p.x for p in P) - min(p.x for p in P))); T = M @ rot('X', 90)
        s.add([(p.x * k, p.y * min(1, k * 1.15), p.z) for p in P], [list(p.vertices) for p in me.polygons], col, False, T, 0); bpy.data.objects.remove(o); bpy.data.curves.remove(cu); return s

    def beam(s, a, b, w, col, M=None, ch=.04):
        """A square timber from a to b."""
        a, b = V(a), V(b); d = b - a; T = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); s.box((0, 0, 0), (*(w if isinstance(w, (tuple, list)) else (w, w)), d.length), col, (M @ T) if M else T, ch); return s

    def ball(s, p, r, col, n=10, m=6, squash=1., M=None):
        s.lathe([(max(r * sin(pi * j / m), 0 if 0 < j < m else 1e-4), p[2] - r * squash * cos(pi * j / m)) for j in range(m + 1)], n, col, (M or Matrix()) @ at(p[0], p[1]), True, (False, False)); return s

    def board(s, x, z, w, h, col, M=None, t=.12, frame=None, y=0.):
        """A sign's plate, upright, facing -Y."""
        s.box((x, y, z), (w, t, h), col, M, .05)
        if frame:
            for k in (-1, 1): s.box((x, y - .02, z + k * h / 2), (w + .24, t + .1, .2), frame, M, .05); s.box((x + k * w / 2, y - .02, z), (.2, t + .1, h + .2), frame, M, .05)
        return s

    def bulbs(s, path, r, col=('ffe9a8', 'ffcf6b')):
        for i, p in enumerate(path): s.ball(p, r, col[i % len(col)], 6, 4)
        return s

    def bale(s, p, d=(1.6, 1., .9), turn=0., M=None):
        """A square hay bale with two strings."""
        T = (M or Matrix()) @ at(*p) @ rot('Z', turn); s.box((0, 0, d[2] / 2), d, lambda q: mix(STRAW, 'c99a3e', .5 * (.5 + .5 * sin(q.x * 9 + q.z * 13))), T, .09)
        for k in (-.28, .28): s.box((k * d[0], 0, d[2] / 2), (.07, d[1] + .03, d[2] + .03), 'b5472f', T, .01)
        return s

    def count(s): return sum(len(f) - 2 for f in s.f)
