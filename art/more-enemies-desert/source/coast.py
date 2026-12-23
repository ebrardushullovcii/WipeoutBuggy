"""Loads the coast scripts of ../../more-enemies/source with a few lines swapped, and never changes them. Every swap has to fit, so a change over there is noticed here.
The kit writes into this folder instead of the coast's."""
import os, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); ART = os.path.dirname(ROOT); COAST = os.path.join(ART, 'more-enemies'); MAPS = os.path.join(HERE, 'maps')


def load(name, swaps=(), extra=None):
    t = open(os.path.join(COAST, 'source', name + '.py'), encoding='utf8').read()
    for a, b in swaps: assert t.count(a) == 1, (name, t.count(a), a); t = t.replace(a, b)
    m = types.ModuleType(name); m.__file__ = os.path.join(HERE, name + '.py'); m.__dict__.update(extra or {}); sys.modules[name] = m; exec(compile(t, 'coast ' + name, 'exec'), m.__dict__); return m


def cut(name, a, b):
    """The coast text from a up to b, to swap a whole piece."""
    t = open(os.path.join(COAST, 'source', name + '.py'), encoding='utf8').read(); i = t.index(a); return t[i:t.index(b, i)]


kit = load('kit', [("s.part = '?'", "s.part = '?'; s.tag = []"), ("s.flat.append(flat)", "s.flat.append(flat); s.tag.append(s.part)")])      # its folders come from __file__, so they are ours. Every face remembers its part, for poke.py


def pictures():
    """Flat art: ours first, then the coast's."""
    import bpy
    for d in (MAPS, os.path.join(COAST, 'source', 'maps')):
        for f in sorted(os.listdir(d)):
            if f.endswith('.png') and not f.endswith(('-color.png', '-orm.png', '-color-b.png', '-color-c.png')) and f not in bpy.data.images: bpy.data.images.load(os.path.join(d, f)).name = f


def hidden(m):
    """Leaves out faces nobody can ever see, because they sit inside something else on the same bone. This pays for the new gear."""
    from mathutils import Vector as V
    from mathutils.bvhtree import BVHTree
    from math import sin, cos, pi, sqrt
    n = 90; D = [V((sqrt(1 - z * z) * cos(i * 2.39996), sqrt(1 - z * z) * sin(i * 2.39996), z)) for i in range(n) for z in [1 - (2 * i + 1) / n]]; own = [next(iter(w)) if len(w) == 1 else None for w in m.w]; by = {}
    for i, f in enumerate(m.f):
        b = {own[v] for v in f}
        if len(b) == 1 and None not in b: by.setdefault(b.pop(), []).append(i)
    gone = set()
    for b, ids in by.items():
        T = BVHTree.FromPolygons(m.v, [m.f[i] for i in ids], epsilon=0)
        for i in ids:
            q = [m.v[v] for v in m.f[i]]; c = sum(q, V()) / len(q); no = sum(((q[j] - q[0]).cross(q[j + 1] - q[0]) for j in range(1, len(q) - 1)), V())
            if no.length < 1e-9: continue
            no.normalize(); seen = False
            for p in [c] + [c.lerp(a, .8) for a in q]:
                o = p + no * .004
                for d in D:
                    if d.dot(no) < .05: continue
                    h = T.ray_cast(o, d)
                    if h[0] is None or ids[h[2]] == i or h[3] > .6: seen = True; break      # open air, its own bent face, or a gap wide enough to look into
                if seen: break
            if not seen: gone.add(i)
    keep = [i for i in range(len(m.f)) if i not in gone]; k = sum(len(m.f[i]) - 2 for i in gone)
    for a in ('f', 'mi', 'uv', 'art', 'flat', 'tag'): setattr(m, a, [getattr(m, a)[i] for i in keep])
    use = sorted({v for f in m.f for v in f}); at = {v: i for i, v in enumerate(use)}; m.v = [m.v[i] for i in use]; m.w = [m.w[i] for i in use]; m.f = [tuple(at[v] for v in f) for f in m.f]; print('HIDDEN', k, 'triangles left out', flush=True); return m
