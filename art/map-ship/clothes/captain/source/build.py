"""CAPTAIN GORGEOUS finally has a ship: python build.py  (Blender 5.3 as a Python module)
Reads ../../../../bosses/kite-captain.blend, which stays as it is, and writes ../captain-ship.blend: only the new parts, on his own skeleton, and his own picture in new colours, in maps/.
New parts are called like his, KC_S<damage steps>_<what>_LOD<0-2>, and share his one paint. Their colours sit in a corner of his picture that was still free."""
import io, os, random, sys
from math import *
import bpy, numpy as np
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.abspath(os.path.join(HERE, '../../../..')); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ART, 'surfers', 'crowd', 'source'))
from shapes import Shape, rot, X, Y, Z
WHITE, NAVY, GOLD, RED, BLACK, GLOVE = '#f6f8fc', '#1c3a86', '#ffb52a', '#e0263c', '#14182a', '#ffffff'
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
bpy.ops.wm.open_mainfile(filepath=os.path.join(ART, 'bosses', 'kite-captain.blend')); S = bpy.context.scene; rig = bpy.data.objects['KC_Rig']; OLD = [o for o in S.objects if o.type == 'MESH' and o.name.startswith('KC_S')]


# ---------------------------------------------------------------- his picture in new colours. What he wears is found by its bone and its colour
IMG = bpy.data.images['kite-captain_color']; pic = np.asarray(Image.open(io.BytesIO(IMG.packed_file.data)).convert('RGB')).astype(np.float32); N = pic.shape[0]
BASE = {k: rgb('#' + v) for k, v in dict(skin='d98548', suit='119aa0', lapel='fff2da', flame='ff6a22', gold='ffb52a', navy='1b3354', lime='b8e000', pink='f0148c').items()}; names = list(BASE); U = lambda c: c / (np.linalg.norm(c) + 1e-6); DIR = np.stack([U(BASE[k]) for k in names])
BODY = {'hips', 'chest', 'arm_L', 'arm_R', 'fore_L', 'fore_R', 'thigh_L', 'thigh_R', 'shin_L', 'shin_R'}; TO = dict(suit=WHITE, flame=NAVY, lapel=NAVY, lime=RED); masks = {}
def mask(k): return masks.setdefault(k, (lambda i: (i, ImageDraw.Draw(i)))(Image.new('L', (N, N), 0)))
for o in OLD:
    me = o.data; g = [q.name for q in o.vertex_groups]; top = [max(((q.weight, g[q.group]) for q in v.groups), default=(0, ''))[1] for v in me.vertices]; uv = me.uv_layers.active.data
    for p in me.polygons:
        b = top[p.vertices[0]]; c = np.array([uv[l].uv for l in p.loop_indices]); m = c.mean(0); col = pic[int((1 - m[1]) * N) % N, int(m[0] * N) % N]; k = names[int((DIR @ U(col)).argmax())]
        if k == 'flame' and b.startswith('fore') or (sum((me.vertices[v].co for v in p.vertices), V()) / len(p.vertices) - V((0, -.52, 2.34))).length < .40 and b in ('hips', 'chest') and k != 'suit': continue      # his stripes and his buckle stay
        if b in BODY and k in TO: new = TO[k]
        elif b in ('hand_L', 'hand_R') and k == 'skin': new = GLOVE
        else: continue
        q = [(x * N, (1 - y) * N) for x, y in c]; mask((new, k))[1].polygon(q, fill=255, outline=255); mask((new, k))[1].line(q + q[:1], fill=255, width=7)      # past the seams, so no old colour shines in from the side
for (new, k), (im, _) in masks.items():
    a = np.asarray(im) > 0; light = (pic[a] @ [.3, .59, .11]) / float(BASE[k] @ [.3, .59, .11]); pic[a] = np.clip(rgb(new) * np.clip(light, .35, 1.08)[:, None] ** .8, 0, 255)
cloth = Image.fromarray(pic.round().astype(np.uint8)); d = ImageDraw.Draw(cloth); x0, y0 = 820, 1764      # 256 x 256 that nothing used
KEYS = dict(white=WHITE, navy=NAVY, gold=GOLD, red=RED, black=BLACK, shade='#d5deee', shine='#ffe08a', pink='#ff5f93'); PLACE = {}
for i, (k, c) in enumerate(KEYS.items()): a, b = x0 + 4 + i % 4 * 63, y0 + 132 + i // 4 * 60; d.rectangle([a, b, a + 58, b + 56], fill=c); PLACE[k] = ((a + 29) / N, 1 - (b + 28) / N)
d.rectangle([x0, y0, x0 + 255, y0 + 127], fill=NAVY); f = ImageFont.truetype(os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf'), 200); t = 'CAPTAIN'; bb = f.getbbox(t); m = Image.new('L', (bb[2] - bb[0], bb[3] - bb[1])); ImageDraw.Draw(m).text((-bb[0], -bb[1]), t, 255, f); m = m.resize((232, 84), Image.LANCZOS); cloth.paste(Image.new('RGB', m.size, GOLD), (x0 + 12, y0 + 22), m)
sign = lambda u, v: ((x0 + 2 + 251 * u) / N, 1 - (y0 + 125 - 122 * v) / N)
MAPS = os.path.join(HERE, 'maps'); os.makedirs(MAPS, exist_ok=True); FILE = os.path.join(MAPS, 'captain-ship-color.jpg'); cloth.save(FILE, quality=93, subsampling=0)


# ---------------------------------------------------------------- new parts
body = next(o for o in OLD if o.name == 'KC_S0123_LOD0'); TREE = BVHTree.FromPolygons([v.co[:] for v in body.data.vertices], [tuple(p.vertices) for p in body.data.polygons])
def on(x, z, lift=0., y=-2.):      # a place on his chest, seen from the front
    h = TREE.ray_cast(V((x, y, z)), Y); return h[0] + h[1] * lift, h[1]
mirror = [v.co for v in body.data.vertices if any(body.vertex_groups[g.group].name == 'mirror' and g.weight > .5 for g in v.groups)]; MC = V((1.34, -1.02, 4.12)); MN = V((-.62, .72, 0)).normalized()
def cap(s, d, dent=0., tilt=(9, 11, 0), at=(.02, -.33, 5.70), w=None):
    """A captain's cap, a size too small for the hair and a size too big for the ship."""
    s.bone = w or {'quiff': .8, 'wig': .2}; T = rot(*tilt); o = V(at); n = (36, 20, 10)[d]; q = lambda x, y, z: o + T @ V((x, y, z)); ex, ey = T @ X, T @ Y
    band = [(-.06, .98), (-.05, 1.03), (.31, 1.03), (.32, 1.0)] if d < 2 else [(-.06, 1.02), (.32, 1.02)]; s.loft([(q(0, 0, z), ex * r * .96, ey * r) for z, r in band], 'navy', n, cap=3)
    crown = [(.31, 1.00), (.42, 1.10), (.62, 1.34), (.74, 1.42), (.82, 1.40), (.90, 1.18), (.95, .6), (.94, 0)] if d < 2 else [(.31, 1.0), (.72, 1.42), (.88, 1.2), (.94, 0)]
    def push(p, i):      # higher at the front, and where the net caught it
        l = T.transposed() @ (p - o); r = max(0, -l.y) / 1.4; l.z += .26 * r * min(1, max(0, (l.z - .35) / .3)); b = max(0, 1 - hypot(l.x - .75, l.y + .55) / .85); l.z -= dent * b * (1.3 if l.z > .5 else .4); l.x -= dent * .3 * b; return o + T @ l
    s.loft([(q(0, 0, z), ex * r * .96, ey * r) for z, r in crown], 'white', n, fn=push, cap=0)
    if d < 2: s.tube([push(q(cos(a) * 1.425 * .96, sin(a) * 1.425, .765), 0) for a in np.linspace(0, tau, n + 1)[:-1]] + [push(q(1.425 * .96, 0, .765), 0)], .035, 'gold', 6, cap=0)
    K = (17, 11, 6)[d]; rows = []      # the peak
    for r, z in ((.98, .02), (1.24, -.05), (1.52, -.20), (1.54, -.25), (1.22, -.12), (.98, -.05)): rows.append([s.vert(q(sin(a) * (1.0 + (r - 1.0) * .55), -cos(a) * (.98 + (r - .98) * 1.15 * cos(a) ** .5) if cos(a) > 0 else 0, z)) for a in np.linspace(-1.35, 1.35, K)])
    for a, b in zip(rows, rows[1:]): [s.face((a[i + 1], a[i], b[i], b[i + 1]), 'black', [(.5, .5)] * 4) for i in range(K - 1)]
    if d < 2:
        for g in (1, -1):      # gold leaves on it
            for i in range(4): a = g * (.22 + .22 * i); r = 1.27; p = q(sin(a) * (1.0 + (r - 1) * .55), -cos(a) * (.98 + (r - .98) * 1.15), -.035 - .01 * i); s.ball(p, (.115, .055, .022), 'gold', 7, 4, T @ rot(10, 0, degrees(a) + g * 35))
        s.tube([q(sin(a) * 1.05, -cos(a) * 1.06, .035) for a in np.linspace(-1.45, 1.45, 15)], .035, 'gold', 6)
        for g in (1, -1): s.ball(q(g * 1.03, -.12, .04), .065, 'gold', 8, 5)
    # what he always wanted to read on a hat
    if d < 2 or True:
        k = (13, 7, 3)[d]; A = np.linspace(-.62, .62, k); lo, hi = [[s.vert(q(sin(a) * 1.045 * .97, -cos(a) * 1.05, z)) for a in A] for z in (.075, .285)]; [s.face((lo[i], lo[i + 1], hi[i + 1], hi[i]), 'sign', [((i + e) / (k - 1), v) for e, v in ((0, 0), (1, 0), (1, 1), (0, 1))]) for i in range(k - 1)]
    B = lambda x, y, z: push(q(x, -1.16 - .24 * (z - .33) / .3 + y, z), 0)      # the anchor above it
    if d < 2:
        s.tube([B(0, -.05, .40), B(0, -.05, .78)], .036, 'gold', 6); s.tube([B(-.12, -.06, .70), B(.12, -.06, .70)], .028, 'gold', 6); s.tube([B(.20 * sin(a), -.05, .56 - .17 * cos(a)) for a in np.linspace(-1.35, 1.35, 9)], [.012] + [.034] * 7 + [.012], 'gold', 6)
        r = [B(.055 * cos(a), -.05, .84 + .055 * sin(a)) for a in np.linspace(0, tau, 11)]; s.tube(r, .022, 'gold', 5, cap=0)
    else: s.ball(B(0, -.02, .58), (.17, .06, .2), 'gold', 6, 4)
    if dent and d < 2:      # sticky tape keeps the rest together
        for a in (.35, -.5): p = q(sin(a) * 1.05, -cos(a) * 1.05, .30); s.ball(p, (.17, .05, .055), 'shade', 6, 4, T @ rot(0, 35, degrees(a)))
def uniform(s, d):
    """Epaulettes, buttons, medals and a lifebuoy for the mirror."""
    n = (18, 10, 6)[d]
    for g, t in ((1, '_L'), (-1, '_R')):
        s.bone = 'arm' + t; c = V((g * .80, .05, 3.40)); T = rot(0, g * 24, 0); q = lambda x, y, z: c + T @ V((x, y, z)); ex, ey = T @ X, T @ Y
        s.loft([(q(0, 0, z), ex * r, ey * r * .92) for z, r in (((-.05, .30), (-.03, .37), (.03, .38), (.07, .33), (.09, 0)) if d < 2 else ((-.05, .36), (.08, .30)))], 'gold', n, cap=1 if d < 2 else 3)
        if d < 2:
            s.loft([(q(0, 0, z), ex * r, ey * r) for z, r in ((.075, .20), (.105, .18), (.11, 0))], 'red', n, cap=0)
            m = (13, 9)[d]
            for i in range(m): a = -1.75 + 3.5 * i / (m - 1); p = lambda r, z: q(g * cos(a) * r, sin(a) * r * .92, z); s.tube([p(.35, -.01), p(.42, -.08), p(.43, -.30 - .03 * (i % 2))], [.05, .052, .040], 'shine' if i % 2 else 'gold', 5)
    s.bone = 'chest'
    for g in (1, -1):
        for z in (2.86, 2.66): p, m = on(g * .20, z, .01); s.ball(p, (.075, .04, .075), 'gold', (10, 7, 5)[d], (6, 4, 3)[d])
    if d < 2:
        for i, (c, e) in enumerate((('red', 'gold'), ('pink', 'shine'), ('navy', 'gold'))):      # best hair, best smile, best hair again
            x = -.50 - .13 * i; p, m = on(x, 3.02 - .03 * i, .03); s.tube([p + Z * .11, p], [(.05, .012)] * 2, c, 6, axis=X); s.ball(p - Z * .08, (.075, .028, .075), e, 9, 5)
    s.bone = 'mirror'; u, w = MN.cross(Z).normalized(), Z; m = (28, 16, 8)[d]; R = [MC + (u * cos(a) + w * sin(a)) * .56 for a in np.linspace(0, tau, m + 1)]
    s.tube(R, .135 if d < 2 else .14, ['red' if int(i * 8 / m) % 2 else 'white' for i in range(m)], (9, 7, 5)[d], axis=MN, cap=0)


def mesh(name, s):
    me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.materials.append(MAT); me.polygons.foreach_set('use_smooth', [True] * len(s.f)); u = me.uv_layers.new(name=body.data.uv_layers.active.name).data; i = 0
    for k, c in zip(s.key, s.uv):
        for q in c: u[i].uv = sign(*q) if k == 'sign' else PLACE[k]; i += 1
    o = bpy.data.objects.new(name, me); OUT.objects.link(o); o.parent = rig; G = {}
    for i, w in enumerate(s.w):
        for b, a in w.items(): G.setdefault(b, o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i], a, 'REPLACE')
    assert not set(G) - {b.name for b in rig.data.bones}; me.validate(); me.set_sharp_from_angle(angle=radians(50)); o.modifiers.new('Rig', 'ARMATURE').object = rig; print(name, sum(len(f) - 2 for f in s.f), 'triangles'); return o


img = bpy.data.images.load(FILE); img.name = 'captain-ship_color'; IMG.user_remap(img); MAT = body.data.materials[0]; MAT.name = 'captain-ship | atlas'
OUT = bpy.data.collections.new('Captain of the ship'); S.collection.children.link(OUT)
PARTS = {'S0123_Uniform': uniform, 'S01_Cap': cap, 'S2_Cap': lambda s, d: cap(s, d, .34, (4, 26, 10), (.12, -.30, 5.74)), 'S3_Cap': lambda s, d: cap(s, d, .5, (-6, -22, 170), (-.06, -.30, 5.74))}      # in the end it sits back to front
for name, make in PARTS.items():
    for d in range(3): s = Shape(); make(s, d); mesh(f'KC_{name}_LOD{d}', s)
bpy.context.preferences.filepaths.save_version = 0
if '--all' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath='/tmp/l/captain-all.blend'); sys.exit()      # with everything he had, to look at
for o in OLD: bpy.data.objects.remove(o)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
img.pack(); img.filepath_raw = '//source/maps/captain-ship-color.jpg'; bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, '..', 'captain-ship.blend'), compress=True)
