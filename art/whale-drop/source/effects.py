"""Ground marks and splash. Writes marks.blend/.glb (three flat round meshes) and splash.blend/.glb (one clip that starts at the impact)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from anim import Track, ease, use
SPAN = 17.28


def picture(name, path, alpha=True, rough=.75, glow_=0, extension='EXTEND'):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(path); t.extension = extension; t.location = (-500, 200)
    nt.links.new(t.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    if alpha: nt.links.new(t.outputs[1], p.inputs['Alpha']); m.surface_render_method = 'BLENDED'
    if glow_: nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow_
    return m


def uv_mesh(name, v, f, uv, m):
    me = D.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); u = me.uv_layers.new(name='UV')
    for l in me.loops: u.data[l.index].uv = uv[l.vertex_index]
    me.materials.append(m); me.shade_smooth(); me.update(); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def disc(name, png, cy, rings=9, n=48):
    """Even rings, so the game can drop every vertex onto the hills."""
    v, f = [(0, cy, 0)], []
    for r in range(1, rings + 1):
        for i in range(n): a = tau * i / n; v.append((cos(a) * SPAN / 2 * r / rings, cy + sin(a) * SPAN / 2 * r / rings, 0))
    for i in range(n): f.append((0, 1 + i, 1 + (i + 1) % n))
    for r in range(rings - 1):
        for i in range(n): a, b = 1 + r * n + i, 1 + r * n + (i + 1) % n; f.append((a, a + n, b + n, b))
    return uv_mesh(name, v, f, [(.5 - x / SPAN, .5 - (y - cy) / SPAN) for x, y, z in v], picture(name, ROOT + '/decals/%s.png' % png))


def marks():
    reset(); obs = [disc('Warning_Ring', 'warning-ring', 0), disc('Whale_Shadow', 'whale-shadow', .6), disc('Whale_Puddle', 'whale-puddle', .6)]
    bpy.ops.file.pack_all(); export(ROOT + '/marks.glb', obs, False)
    for i, o in enumerate(obs): o.location.x = 19 * (i - 1)         # side by side for whoever opens the file
    bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/marks.blend', compress=True); print('MARKS', [(o.name, tri_count(o)) for o in obs])


# ------------------------------------------------------------------ splash
def water_picture():
    n = 256; v, u = np.mgrid[0:n, 0:n].astype(F) / (n - 1); stops = [(0, '2189e0'), (.3, '39aef0'), (.62, '8fdcff'), (.86, 'f4fcff'), (1, 'ffffff')]; c = np.zeros((n, n, 4), F); c[..., 3] = 1
    srgb = [tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) for _, h in stops]; q = v + .05 * np.sin(u * tau * 3) + .03 * np.sin(u * tau * 7 + 1)
    for k in range(3): c[..., k] = np.interp(q, [s for s, _ in stops], [s[k] for s in srgb])
    streak = np.clip((np.sin(u * tau * 5 + 2.2 * np.sin(v * 7)) - .72) / .12, 0, 1) * np.clip((v - .08) / .15, 0, 1) * (v < .8); c[..., :3] = c[..., :3] * (1 - .6 * streak[..., None]) + .6 * streak[..., None]
    im = D.images.new('splash_color', n, n); im.pixels.foreach_set(c.ravel()); im.filepath_raw = MAPS + '/splash.png'; im.file_format = 'PNG'; im.save(); D.images.remove(im); return MAPS + '/splash.png'


rnd_ = random.Random(3)
class Water:
    def __init__(s): s.v, s.f, s.uv, s.b = [], [], [], []
    def tongue(s, base, t, o, h, w, bend, bone, rows=7, n=8):
        r0 = len(s.v); tw = rnd_.uniform(-.35, .35)       # climbs, then hooks over outwards and to one side like the shark's splash
        at = lambda q: base + Z * (h * sin(q * pi * .64) - .7 * (1 - q)) + o * bend * q ** 2.3 + t * tw * w * q ** 2
        for i in range(rows):
            q = i / (rows - 1); c = at(q); g = (at(min(1, q + .02)) - at(max(0, q - .02))).normalized(); k = g.cross(t).normalized(); wd = w * (1 - q ** 2.6) ** .75 * (.82 + .4 * sin(pi * q)) + .05; th = .3 * (1 - q) ** .7 + .05
            for j in range(n): a = tau * j / n; e = cos(a); s.v.append(c + t * e * wd + k * (sin(a) * th - .22 * wd * e * e)); s.uv.append((abs(1 - 2 * j / n), .04 + .9 * q)); s.b.append(bone)
        for i in range(rows - 1):
            for j in range(n): a, b = r0 + i * n + j, r0 + i * n + (j + 1) % n; s.f.append((a, b, b + n, a + n))
        s.f.append(tuple(range(r0 + (rows - 1) * n, r0 + rows * n))); return at(1)
    def ball(s, c, r, bone, v=.95, n=7, l=4, flat=1):
        r0 = len(s.v); s.v.append(c - Z * r * flat); s.uv.append((.5, v)); s.b.append(bone)
        for i in range(1, l):
            a = pi * i / l - pi / 2
            for j in range(n): e = tau * j / n; s.v.append(c + V((cos(e) * cos(a) * r, sin(e) * cos(a) * r, sin(a) * r * flat))); s.uv.append((abs(1 - 2 * j / n), v)); s.b.append(bone)
        s.v.append(c + Z * r * flat); s.uv.append((.5, v)); s.b.append(bone); top = len(s.v) - 1
        for j in range(n): k = (j + 1) % n; s.f.append((r0, r0 + 1 + k, r0 + 1 + j)); s.f.append((top, top - n + j, top - n + k))
        for i in range(l - 2):
            for j in range(n): a, b = r0 + 1 + i * n + j, r0 + 1 + i * n + (j + 1) % n; s.f.append((a, b, b + n, a + n))


def splash():
    reset(); S = bpy.context.scene; rnd = random.Random(11); U = rnd.uniform; W = Water(); B = {'root': ((0, 0, 0), (0, 0, 1), None), 'foam': ((0, 0, 0), (0, 0, .8), 'root')}; info = {}; N, ND = 14, 12
    for i in range(N):
        a = tau * (i + .5) / N; p = V((sin(a) * 4.9, -.4 + cos(a) * 6.2, 0)); o = V((sin(a) / 4.9, cos(a) / 6.2, 0)).normalized(); t = Z.cross(o); n = 'sheet_%02d' % (i + 1); front = float(st(np.array(cos(a)), -.92, .15)); h = (5.6, 4.3)[i % 2] * U(.92, 1.1) * (.36 + .64 * front); w = 1.12 + .12 * (1 - front)       # low at the front, so her face stays in view
        B[n] = (tuple(p), tuple(p + Z), 'root'); info[n] = (p, o, h, U(0, 1.4), U(-2, 2))
        tips = [W.tongue(p, t, o, h, w, 2.7, n, 9)] + [W.tongue(p + t * s * .95 + o * .1, (t + o * s * .25).normalized(), (o + t * s * .5).normalized(), h * U(.5, .72), w * .6, 1.7, n, 7, 6) for s in (-1, 1)]
        for q in tips: W.ball(q, U(.2, .32), n); W.ball(q + V((U(-.4, .4), U(-.4, .4), U(.25, .6))), U(.1, .18), n, .7, 6, 3)
    for i in range(ND):
        a = tau * (i + U(.2, .8)) / ND; o = V((sin(a), cos(a), 0)); p = V((o.x * 4.6, o.y * 5.6 - .4, 0)); n = 'drop_%02d' % (i + 1); B[n] = (tuple(p), tuple(p + Z * .5), 'root'); info[n] = (p, o, U(.25, .345), U(.05, .085), U(0, 1.5))
        for _ in range(4): W.ball(p + V((U(-.7, .7), U(-.7, .7), U(-.6, .6))), U(.12, .34), n, rnd.choice((.35, .62, .95)), 9, 6)
    for i in range(34): a = tau * i / 34; k = U(.9, 1.1); W.ball(V((sin(a) * 5.0 * k, cos(a) * 5.4 * k, .1)), U(.42, .78), 'foam', rnd.choice((.9, .95, .62)), 8, 4, .7)
    o = uv_mesh('Splash_Mesh', W.v, W.f, W.uv, picture('Splash', water_picture(), False, .18)); o.data.materials[0].use_backface_culling = False
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
    who = np.array(W.b); put(o, {n: (who == n).astype(float) for n in B if n != 'root'}); arm = rig('Splash', B, [o]); END = 36
    def pose(f):
        w = {'root': Matrix()}
        for n, q in info.items():
            if n[0] == 's':
                p, ot, h, d, j = q; t = f - d; k = Track(z=[(0, -h - 1), (5, 0, 'out'), (12, .09 * h, 'out'), (30 + j, -h - 1.6, 'in')], l=[(0, -4), (5, 2), (30, 50, 'in')], y=[(0, -.5), (30, 1.7)]); gone = t <= 0 or t >= 30 + j
                w[n] = Matrix.Translation(p + ot * k('y', t) + Z * k('z', t)) @ Matrix.Rotation(radians(k('l', t)), 4, Z.cross(ot)) @ Matrix.Scale(.001 if gone else 1, 4) @ Matrix.Translation(-p)
            else:
                p, ot, vz, vh, d = q; t = max(0, f - d); z = vz * 1.25 * t - .5 * .0265 * t * t; gone = f <= d or z < -.6
                w[n] = Matrix.Translation(p + ot * vh * 1.1 * t + Z * max(z, -.6)) @ Matrix.Rotation(t * .16, 4, Z.cross(ot)) @ Matrix.Scale(.001 if gone else 1.1 - .012 * t, 4) @ Matrix.Translation(-p)
        k = Track(r=[(0, .5), (12, 1.18, 'out'), (30, 1.4, 'out')], z=[(0, -.6), (4, 0), (17, 0), (33, -1.3)]); w['foam'] = Matrix.Translation(Z * k('z', f)) @ Matrix.Scale(.001 if f <= 0 or f >= 33 else k('r', f), 4); return w
    S.render.fps = 30; world_clip(arm, B, 'Splash_Burst', END, False, pose, tuple(B)); S.frame_start, S.frame_end = 1, END + 1; arm['forward'] = '-Y'
    bpy.ops.file.pack_all(); D.orphans_purge(do_recursive=True); export(ROOT + '/splash.glb', [arm, o]); use(arm, 'Splash_Burst', 9); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/splash.blend', compress=True); print('SPLASH', tri_count(o), 'tris', len(B), 'bones')


if __name__ == '__main__': marks(); splash()
