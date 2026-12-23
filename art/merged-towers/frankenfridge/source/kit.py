"""Mesh helpers. These are the lightning tower's own (lathe, pipe, slab, ball, zap ...), read from its kit.py and pointed at this tower's map.
Every part is modelled around its own pivot: draw, then call done(name, place in the parent, parent)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(HERE + '/../../..'); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
from tiles import GLOW as GLOWING, GRID as CELLS, NAMES as MINE, cell

code = open(ART + '/lightning-tower/source/kit.py', encoding='utf8').read()
start_, end_ = code.index("NAMES='aqua"), code.index("T={n:i"); code = code[:start_] + 'NAMES=MINE\n' + code[end_:]
code = code.replace('GLOW={spark,arc,glow};GRID=5', 'GLOW={T[n] for n in GLOWING};blue=navy').replace('m=cloud', 'm=snow')
exec(compile(code, 'lightning-tower/kit.py', 'exec'))

P, MATS = {}, []
BOXES = [cell(n) for n in MINE]


def face(ids, m, uv=None, smooth=True):
    if uv is None: uv = [(.5 + .46 * cos(tau * i / len(ids)), .5 + .46 * sin(tau * i / len(ids))) for i in range(len(ids))]
    if G.flip: ids = ids[::-1]; uv = uv[::-1]
    c, r, w = BOXES[m]; e = .012 if w == 1 else .003
    G.fs.append(ids); G.sm.append(smooth); G.mi.append(int(m in GLOW)); G.uvs.extend([((c + w * (e + (1 - 2 * e) * u)) / CELLS, (CELLS - r - w + w * (e + (1 - 2 * e) * v)) / CELLS) for u, v in uv])


def materials():
    """M_Frankenfridge_Paint and the same picture as light, M_Frankenfridge_Glow"""
    paint, orm = (bpy.data.images.load(HERE + '/maps/Frankenfridge_%s.png' % n) for n in ('Paint', 'ORM')); orm.colorspace_settings.name = 'Non-Color'; MATS.clear()
    for i in (paint, orm): i.pack()
    for name in ('M_Frankenfridge_Paint', 'M_Frankenfridge_Glow'):
        m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links.new; b = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = paint; t.location = (-810, 260); l(t.outputs[0], b.inputs[0])
        if 'Glow' in name:
            b.inputs['Roughness'].default_value = .4; l(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.15; m.use_backface_culling = True      # the violet edge of each bolt is a hull turned inside out
            x = n.new('ShaderNodeMixShader'); c = n.new('ShaderNodeBsdfTransparent'); g = n.new('ShaderNodeNewGeometry'); l(g.outputs['Backfacing'], x.inputs[0]); l(b.outputs[0], x.inputs[1]); l(c.outputs[0], x.inputs[2]); l(x.outputs[0], n['Material Output'].inputs[0])
        else:
            t = n.new('ShaderNodeTexImage'); t.image = orm; t.location = (-810, -140); s = n.new('ShaderNodeSeparateColor'); s.location = (-400, -120); l(t.outputs[0], s.inputs[0]); l(s.outputs[1], b.inputs['Roughness']); l(s.outputs[2], b.inputs['Metallic'])
        MATS.append(m)


def done(name, at=O, parent=None, angle=50):
    o = finish(name, O, None, MATS, angle); o.parent = P.get(parent); o.location = at; o.rotation_mode = 'QUATERNION'; P[name] = o; start(); return o


def empty(name, at=O, parent=None):
    o = bpy.data.objects.new(name, None); o.empty_display_size = .6; bpy.context.scene.collection.objects.link(o); o.parent = P.get(parent); o.location = at; o.rotation_mode = 'QUATERNION'; P[name] = o; return o


# ---------------------------------------------------------------- a few helpers of its own
def moved(k, m):
    """moves everything drawn since vertex number k"""
    for i in range(k, len(G.vs)): G.vs[i] = m @ G.vs[i]


def outline(w, h, r, k=5):
    """rounded rectangle with an extra point in the middle of the top and the bottom, so it can be two colours. Starts at the bottom middle, goes round by +X"""
    a, b = w / 2, h / 2; q = [(0, -b)]
    for i, j, t0 in ((1, -1, -pi / 2), (1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi)):
        if (i, j) == (-1, 1): q.append((0, b))
        q += [(i * (a - r) + r * cos(t0 + pi / 2 * n / k), j * (b - r) + r * sin(t0 + pi / 2 * n / k)) for n in range(k + 1)]
    return q


def thread(pts, normals, r=.07, each=.62, long=.42, seam=True):
    """a sewn seam along points on a surface: the thread, and stitches across it that dive into the surface at both ends"""
    pts = [V(p) for p in pts]; normals = [V(n).normalized() for n in normals]
    if seam: pipe([p + n * r * .1 for p, n in zip(pts, normals)], r * .75, stitch, 6)
    run = 0; at = each * .5; flip = 1
    for a, b, na, nb in zip(pts, pts[1:], normals, normals[1:]):
        l = (b - a).length
        while at <= run + l:
            t = (at - run) / l; p = a.lerp(b, t); n = na.lerp(nb, t).normalized(); d = (b - a).normalized(); s = (d.cross(n) + d * .28 * flip).normalized(); at += each; flip = -flip
            pipe([p - s * long - n * r * 1.2, p - s * long * .82 + n * r * .8, p + n * r * 1.7, p + s * long * .82 + n * r * .8, p + s * long + n * r * 1.2 * -1], [r * .7, r, r, r, r * .7], stitch, 6)
        run += l


def letters(text, m, height, depth, colours, gap=.10, rng=None):
    """fat fridge magnets, one colour each. m puts the middle of the word on a surface: X along the word, Y up, Z out"""
    font = bpy.data.fonts.load(ART + '/screens/fonts/BowlbyOne-Regular.ttf', check_existing=True); got = []; x = 0
    for ch in text:
        if ch == ' ': x += .5; continue
        c = bpy.data.curves.new('t', 'FONT'); c.body = ch; c.font = font; c.size = 1; c.resolution_u = 2; c.extrude = .13; c.bevel_depth = .025; c.bevel_resolution = 1; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
        v = [q.co.copy() for q in me.vertices]; f = [p.vertices[:] for p in me.polygons]; x0, x1 = min(q.x for q in v), max(q.x for q in v); y0, y1 = min(q.y for q in v), max(q.y for q in v); s = 1 / (y1 - y0)
        got.append(([V(((q.x - x0) * s + x, (q.y - (y0 + y1) / 2) * s, q.z)) for q in v], f, x + (x1 - x0) * s / 2)); x += (x1 - x0) * s + gap; bpy.data.meshes.remove(me)
    for i, (v, f, mid) in enumerate(got):
        a = Matrix.Rotation(radians(rng.uniform(-9, 9) if rng else 0), 3, 'Z'); dy = rng.uniform(-.09, .09) if rng else 0; k = len(G.vs)
        G.vs.extend([m @ V((*((a @ V((q.x - mid, q.y, 0))) + V((mid - (x - gap) / 2, dy, 0))).to_2d() * height, (q.z + .13) * depth / .26)) for q in v]); c = colours[i % len(colours)]
        for p in f: q = [v[j] for j in p]; face([k + j for j in p], c, [(.1 + .8 * min(1, max(0, (e.x - mid) + .5)), .1 + .8 * min(1, max(0, e.y + .5))) for e in q], len(p) == 4)
    bpy.data.fonts.remove(font)


def crystal(p, d, h, r, m=None, n=6):
    u, v, w = frame(d); p = V(p); m = ice if m is None else m
    join([[p + w * h * f + g * r * (u * cos(i * tau / n) + v * sin(i * tau / n)) + u * r * .2 * f for i in range(n)] for f, g in ((0, .48), (.21, 1), (.79, .91), (1, .04))], m, n, False, colors=lambda i, j: [sky, m, frost, white, ice, cobalt][(i + j) % 6])


def icicle(p, h, r, d=-Z, n=6):
    u, v, w = frame(d); p = V(p); join([[p + w * h * f + g * r * (u * cos(i * tau / n) + v * sin(i * tau / n)) + u * r * .19 * f for i in range(n)] for f, g in ((0, .69), (.16, 1), (.36, .89), (1, .035))], ice, n, False, colors=lambda i, j: frost if i % 4 == 0 else sky if i % 3 == 0 else ice)


def disk(p, d, r, h, m, n=24, b=.025): d = V(d).normalized(); p = V(p); rod(p - d * h / 2, p + d * h / 2, r, m, n, min(b, h * .22))


tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons) if o.data else 0
