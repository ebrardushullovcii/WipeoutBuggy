"""Shapes the ski valley's pieces are built from, on top of Redwater's brush: snow that lies on things, letters in the game's font, signs, logs."""
from pathlib import Path
from brush import *
import brush
HERE = Path(__file__).resolve().parent; FONT = HERE.parents[1] / 'screens/fonts/BowlbyOne-Regular.ttf'
SNOW, SHADE, DEEP = 'f4f6fb', 'c3d7f2', '8fb4e6'                     # lit snow, snow in the shade, its undersides
RED, YELLOW, BLUE, NAVY, TEAL, ORANGE, CREAM = 'e23a3a', 'ffb92e', '2f86ea', '20324d', '1fa7a0', 'ff7a26', 'fff3dc'
WOOD, DARKWOOD, PALEWOOD, STEEL, IRON, GLASS, WARM = 'a8663a', '6e4128', 'd19a5f', '8d9cb0', '4a586c', '4f8fc0', 'ffd27a'
PISTE = ['2f86ea', 'e8323c', '2b3040', 'f2b01e']


def snowy(p, low, high): return lambda q: mix(SHADE, SNOW, min(1, max(0, (q.z - low) / max(high - low, 1e-6))))


class Kit(Batch):
    def pillow(s, x, y, z, w, d, h, M=None, n=10, m=8, over=.12, seed=0, sharp=4.):
        """Snow on a flat top: w x d metres, h thick, round at the edges, hanging over a little."""
        r = Random(seed * 977 + 13); a = [r.uniform(0, tau) for _ in range(4)]; P = []; F = []; e = lambda t: (1 - abs(t) ** sharp) ** .5 if abs(t) < 1 else 0
        U = [-cos(pi * i / n) for i in range(n + 1)]; W = [-cos(pi * j / m) for j in range(m + 1)]
        for v in W:
            for u in U:
                k = e(u) * e(v); bump = 1 + .16 * sin(u * 3.1 + a[0]) * sin(v * 2.3 + a[1]) + .1 * sin(u * 6 + a[2] + v * 4); rim = 1 + over * (1 - k); P.append((x + u * w / 2 * rim, y + v * d / 2 * rim, z + h * k * bump - (.35 * h if k == 0 else 0)))
        q = n + 1; F = [[j * q + i, j * q + i + 1, j * q + q + i + 1, j * q + q + i] for j in range(m) for i in range(n)]; s.add(P, F, lambda p: mix(SHADE, SNOW, min(1, max(0, (p.z - z) / (.6 * h) + .15))), True, M, .0); return s

    def heap(s, r, h, n=14, M=None, seed=0, squash=1.):
        """A round pile of snow against the foot of something."""
        q = Random(seed + 5); f = [q.uniform(.85, 1.15) for _ in range(n)]; P = []; K = [(1., -.25), (.93, .1 * h), (.72, .52 * h), (.42, .86 * h), (0, h)]
        for a, z in K[:-1]: P += [(r * a * f[i] * cos(tau * i / n), r * squash * a * f[i] * sin(tau * i / n), z) for i in range(n)]
        P.append((0, 0, h)); F = [[k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i] for k in range(3) for i in range(n)] + [[3 * n + i, 3 * n + (i + 1) % n, 4 * n] for i in range(n)]; s.add(P, F, lambda p: mix(SHADE, SNOW, min(1, max(0, p.z / h + .1))), True, M, 0); return s

    def letters(s, word, size, col, M, align='CENTER', gap=1.02, fit=None):
        """Flat letters in the XY plane of M that look along its +Z. fit: the widest they may get."""
        cu = bpy.data.curves.new('t', 'FONT'); cu.font = next((f for f in bpy.data.fonts if f.filepath == str(FONT)), None) or bpy.data.fonts.load(str(FONT)); cu.body = word; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'; cu.resolution_u = 2; cu.space_character = gap; cu.space_line = .88
        o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = [q.co.copy() for q in me.vertices]; f = [list(p.vertices) if p.normal.z > 0 else list(p.vertices)[::-1] for p in me.polygons]
        wide = max(q.x for q in v) - min(q.x for q in v); k = min(1, fit / wide) if fit else 1; my = (max(q.y for q in v) + min(q.y for q in v)) / 2; mx = (max(q.x for q in v) + min(q.x for q in v)) / 2 if align == 'CENTER' else 0
        s.add([V(((q.x - mx) * k, (q.y - my) * k, 0)) for q in v], f, col, False, M, 0); bpy.data.objects.remove(o); bpy.data.curves.remove(cu); return s

    def board(s, w, h, lines, M, back=NAVY, ink=CREAM, frame=CREAM, thick=.14, snow=True, seed=0, both=False):
        """A sign. M's XY plane is its face, which looks along +Z. lines: (text, height of the letters, colour or None) from the top down."""
        s.box((0, 0, -thick / 2), (w, h, thick), frame, M, .04); s.box((0, 0, 0), (w - .22, h - .22, thick * .4), back, M, .02)
        for side in ((1, -1) if both else (1,)):
            if side < 0: s.box((0, 0, -thick), (w - .22, h - .22, thick * .4), back, M, .02)
            T = sum(k[1] for k in lines) * 1.32; y = T / 2; N = M @ (Matrix.Identity(4) if side > 0 else at(0, 0, -thick) @ rot('Y', 180))
            for word, size, col in lines: y -= size * .66; s.letters(word, size * 1.18, col or ink, N @ at(0, y, thick * .2 + .025), fit=w - .5); y -= size * .66
        if snow: s.pillow(0, 0, 0, w, .5, .24, M @ at(0, h / 2 - .02, -thick / 2) @ rot('X', -90), 9, 5, .05, seed)
        return s

    def log(s, a, b, r, col=WOOD, n=8, M=None): s.tube([a, b], r, n, col, M, True, False); a, b = V(a), V(b); d = (b - a).normalized(); L = (d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); s.lathe([(r, 0), (r * .5, .02)], n, [PALEWOOD], (M or Matrix()) @ Matrix.Translation(b) @ L, False, (False, True)); s.lathe([(r * .5, -.02), (r, 0)], n, [PALEWOOD], (M or Matrix()) @ Matrix.Translation(a) @ L, False, (True, False)); return s

    def icicles(s, a, b, n, length, M=None, seed=0):
        r = Random(seed + 3); a, b = V(a), V(b)
        for i in range(n): p = a.lerp(b, (i + r.uniform(.2, .8)) / n); l = length * r.uniform(.35, 1.); q = .09 * (l / length + .4); s.lathe([(.001, -l), (q * .6, -l * .5), (q, .03)], 5, ['e8f4ff', 'bcdcf8'], (M or Matrix()) @ Matrix.Translation(p), True, (False, False))
        return s


def upright(x, y, z, deg=0.): return at(x, y, z) @ rot('Z', deg) @ rot('X', 90)        # a sheet that stands: its X to the right, its Y up, its face to -Y (deg 0)
