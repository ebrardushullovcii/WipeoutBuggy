"""What the shark does to the desert, as three small separate models that share one picture:
  shark-fin     the only thing that moves while she is under the ground: fin, tail tip, pony ears, hat with snorkel, a waving hand
  sand-bulge    the warning before she bursts out, and the burst itself
  sand-wake     the bow wave around her while she swims at the surface
blender -b -P shark_sand.py -- [raw]     needs work/shark-raw.blend. raw skips the bake"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
from anim import Track, rot, ease, bump, use
from shark import SEAT
kit.unwrap.__defaults__ = (.007, 62); RAW = 'raw' in ARGS;       # wide gaps between the patches, so no paint bleeds into its neighbour
bpy.ops.wm.open_mainfile(filepath=WORK + '/shark-raw.blend'); quick_clear(); S = bpy.context.scene; S.render.fps = 30; rnd = random.Random(12); U = rnd.uniform; O = D.objects
SAND = Paint('sand', 'dd9a66', .92, wear=.35, wear_col='f3c796', grain=1.1, ao=.8, bump=.25, bump_scale=5).finish(); DEEP = Paint('sand deep', '8a4a30', .95, wear=0, grain=.8, ao=.6).finish()


def cut(name, src, z, y0, y1, tris):
    """Top part of a finished mesh, open at the bottom: it always stands in the sand."""
    o = src.copy(); o.data = src.data.copy(); o.name = o.data.name = name; o.vertex_groups.clear(); S.collection.objects.link(o); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True); bmesh.ops.delete(b, geom=[v for v in b.verts if not y0 < v.co.y < y1], context='VERTS'); b.to_mesh(o.data); b.free(); return thin(o, tris)
def thin(o, tris):
    n = tri_count(o)
    if n > tris: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; bake_mods(o)
    return o
def dup(name, src, tris): o = src.copy(); o.data = src.data.copy(); o.name = o.data.name = name; o.vertex_groups.clear(); S.collection.objects.link(o); return thin(o, tris)
def move(o, frm, to, sc=1., R=None): o.data.transform(Matrix.Translation(V(to)) @ (R.to_4x4() if R else Matrix()) @ Matrix.Scale(sc, 4) @ Matrix.Translation(-V(frm))); return o
def lump(m, c, r, mt=SAND, n=7, l=4, flat=.8): m.ball(c, (r * U(.85, 1.15), r * U(.85, 1.15), r * flat), mt, n, l, (0, 0, U(0, 3)))
def clods(name, N, r0, r1):
    m = Mesh(); own = []; at = []
    for i in range(N):
        n0 = len(m.v); c = V((0, 0, -3 - i * .01)); m.ball(c, (U(r0, r1), U(r0, r1), U(r0, r1) * .85), SAND, 6, 4, (U(0, 3), U(0, 3), 0)); own += [i] * (len(m.v) - n0); at.append(c)
    return m.build(name), np.array(own), at


# ------------------------------------------------------------------ 1 the fin
fin = cut('fin', O['SR_S0123_Body'], 4.42, 1.0, 5.2, 420); tail = cut('tail', O['SR_S0123_Body'], 4.9, 8.6, 12, 160); hat = dup('hat', O['SR_S0123_J_Hat'], 1050); ears = {t: dup('ear' + t, O[n], 260) for t, n in (('_L', 'SR_S012_Ear_L'), ('_R', 'SR_S01_Ear_R'))}; puffs = {t: dup('puff' + t, O['SR_S0123_J_Puff' + t], 170) for t in ('_L', '_R')}; hand = dup('hand', O['SR_S0123_J_Hand_L'], 330); bow = dup('bow', O['SR_S012_Bow'], 260)
HS = SEAT + V((0, 0, 2.5)); wrist = SEAT + V((1.29, -.11, 2.14)); m = Mesh(); m.tube([wrist + V((-.02, .0, -.62)), wrist + V((-.02, 0, -.2)), wrist + V((0, 0, -.02))], [.25, .23, .24], O['SR_S0123_J_Jacket'].data.materials[0], 9); sleeve = m.build('sleeve')
def ridge(P):
    """Bow wave in front, two shoulders falling back, a furrow behind."""
    x, y, z = P; ax = np.abs(x); k = np.clip((y + 6.5) / 14, 0, 1); c = F(.5) + F(3.0) * k ** F(.8); h = (F(1.3) * (1 - k) ** F(1.1) + F(.42)) * np.clip((y + 7.2) / F(1.2), 0, 1) * np.clip((F(8.5) - y) / 3, 0, 1); w = F(.75) + F(.55) * k
    top = h * np.exp(-((ax - c) / w) ** 2) + F(.1) * np.sin(y * F(2.1) + ax) * h; nose = F(1.35) * np.exp(-((x / F(1.5)) ** 2 + ((y + F(5.0)) / F(1.6)) ** 2)); return (z - np.maximum(top, nose) + F(.36) + F(.05) * np.sin(x * F(3.1) + y * F(1.7))) * F(.7)      # between the ridges it stays below the ground
wake = solid('fwake', [('+', ridge, 0)], 900, SAND, .16, box=(np.array((-5, -7.6, -.5)), np.array((5, 8.6, 1.6)))); fc, fown, fat = clods('fclods', 10, .14, .34)

# ------------------------------------------------------------------ 2 the bulge
N = 9; slabs = []; dome = lambda r: 2.5 * max(0, 1 - (r / 5.0) ** 2) ** 1.15
for i in range(N):
    m = Mesh(); a0, a1 = tau * i / N + .03, tau * (i + 1) / N - .03; g = []
    for r in (.12, 1.1, 2.1, 3.1, 3.9): g.append([V((cos(a) * r * (1 + (.09 * sin(a * 11 + r) if r > 3.5 else 0)), sin(a) * r * (1 + (.09 * sin(a * 11 + r) if r > 3.5 else 0)), dome(r) + .07 * sin(5 * a + r * 3))) for a in np.linspace(a0, a1, 5)])
    sheet(m, g, SAND, .5, DEEP); slabs.append(m.build('slab%d' % i))
def rim(P): x, y, z = P; r = np.sqrt(x * x + y * y); a = np.arctan2(y, x); return (z - F(.95) * np.exp(-((r - F(4.3)) / F(1.0)) ** 2) * (1 + F(.22) * np.sin(a * 7 + F(1)) + F(.14) * np.sin(a * 13)) + F(.05)) * F(.75)
rm = solid('rim', [('+', rim, 0), ('-', cyl((0, 0, 0), 2, 3.0, 3, .1), .1)], 900, SAND, .16, box=(np.array((-7, -7, -.5)), np.array((7, 7, 1.7)))); m = Mesh(); m.v += [V((cos(a) * 3.5, sin(a) * 3.5, .05)) for a in np.linspace(0, tau, 25)[:-1]]; m.face(range(24), DEEP); hole = m.build('hole'); bc, bown, bat = clods('bclods', 16, .2, .52)

# ------------------------------------------------------------------ 3 the wake around her
def edge(u):
    """Outline of the swimming shark at ground level, u from -1 (her right shoulder, back) over 0 (nose) to 1."""
    a = u * 2.35; y = -1.6 - cos(a) * 5.0; return V((3.05 * sin(a) * (1 if abs(a) < 1.57 else 1 - .12 * (abs(a) - 1.57)), y, 0))
m = Mesh(); us = np.linspace(-1, 1, 33); m.tube([edge(u) + V((0, 0, -.16)) for u in us], [(.7 + .55 * (1 - abs(u)) ** 1.5 + .12 * sin(u * 23), .34 + .16 * abs(sin(u * 2.6)) + .07 * sin(u * 17 + 1)) if abs(u) < .99 else (.1, .05) for u in us], SAND, 8, axis=Z.cross(Y)); base_ = m.build('wbase'); LU = [(-1 + 2 * (i + .5) / 12) for i in range(12)]; lm = Mesh(); lown = []
for i, u in enumerate(LU):
    n0 = len(lm.v)
    for _ in range(4): lump(lm, edge(u) + V((U(-.8, .8), U(-.7, .7), U(-.15, .1))), U(.25, .5) * (.75 + .5 * abs(u)), flat=.55)
    lown += [i] * (len(lm.v) - n0)
lumps = lm.build('wlumps'); lown = np.array(lown)

for o in list(D.objects):
    if o.name.startswith('SR_S'): D.objects.remove(o)
ALL = [fin, tail, hat, hand, bow, sleeve, wake, fc, rm, hole, bc, base_, lumps] + list(ears.values()) + list(puffs.values()) + slabs
if not RAW:
    for o in ALL: o['texel'] = {'hat': 1.7, 'hand': 1.5, 'fin': 1.1}.get(o.name, .55 if o in (wake, rm, base_, lumps, fc, bc, hole) or o in slabs else 1.3)
    bake_atlas('shark-sand', ALL, 2048, 12)
    for o in ALL: del o['texel']
move(fin, (0, 2.4, 4.42), (0, 1.9, -.12), 1.78); move(tail, (0, 9.8, 4.9), (0, 8.6, -.1), 1.35); move(bow, (0, 9.2, 3.95), (0, 7.7, .75), 1.2); move(hat, HS, (0, -1.55, .62), 1.32)
for t, s in (('_L', 1), ('_R', -1)): move(puffs[t], SEAT + V((s * 1.02, .2, 1.98)), (s * 1.12, -1.35, .3), 1.25); move(ears[t], (s * 1.3, -3.15, 4.8), (s * .95, -4.7, .55), 1.4)
for o in (hand, sleeve): move(o, wrist, (2.15, -1.2, 1.35), 1.6)
FB = {'root': ((0, 0, 0), (0, 0, 1), None), 'wake': ((0, -4, 0), (0, -4, .8), 'root'), 'fin': ((0, 1.9, -.1), (0, 1.9, 3), 'root'), 'tail': ((0, 8.0, -.1), (0, 8.4, 1.6), 'root'), 'hat': ((0, -1.55, .3), (0, -1.55, 1.6), 'root'), 'hand': ((2.15, -1.2, 0), (2.15, -1.2, 1.4), 'root'), 'ear_L': ((.95, -4.7, .4), (1.3, -4.6, 2.6), 'root'), 'ear_R': ((-.95, -4.7, .4), (-1.3, -4.6, 2.6), 'root')}
for i, c in enumerate(fat): FB['clod_%02d' % (i + 1)] = (tuple(c), tuple(c + Z * .4), 'root')
for o, b in ((wake, 'wake'), (fin, 'fin'), (tail, 'tail'), (bow, 'tail'), (hat, 'hat'), (puffs['_L'], 'hat'), (puffs['_R'], 'hat'), (hand, 'hand'), (sleeve, 'hand'), (ears['_L'], 'ear_L'), (ears['_R'], 'ear_R')): put(o, b)
put(fc, {'clod_%02d' % (i + 1): (fown == i).astype(float) for i in range(len(fat))}); fr = random.Random(4); FK_ = [(fr.choice((-1, 1)), fr.uniform(.7, 1.6), fr.uniform(1.5, 2.6), i / len(fat), fr.uniform(-.6, 1.4), fr.uniform(2, 4.5)) for i in range(len(fat))]
def about_(P, B): return {n: Matrix.Translation(V(off)) @ about(B[n][0], R, (0, 0, 0), sc) for n, (R, off, sc) in P.items()}
def run_pose(f, up=1.):
    t = tau * f / 24; s = lambda k, p: k * sin(t + p); d = -7.2 * (1 - up); P = {'root': (None, (0, 0, 0), 1), 'fin': (rot(s(2.5, .4), s(5, 0), s(4, .8)), (0, 0, s(.1, 1) + d), 1), 'tail': (rot(0, s(9, -1.6), s(16, -1.4)), (s(.45, -1.4), 0, s(.08, 0) + d * .8), 1), 'hat': (rot(s(5, 1.4), s(7, 1), 0), (0, 0, .1 * abs(sin(t)) + d * .7), 1), 'hand': (rot(0, 26 * sin(2 * t), 0), (0, 0, s(.08, 2) + d * .8), 1), 'wake': (rot(0, 0, s(1.2, 0)), (0, 0, s(.09, .5) - 1.6 * (1 - up)), 1)}
    for n, k in (('L', 1), ('R', -1)): P['ear_' + n] = (rot(-16 + s(9, 1 + .5 * k), k * s(5, 2), 0), (0, 0, s(.06, 0) + d * .8), 1)
    for i, (sd, vx, vz, ph, y0, vy) in enumerate(FK_): u = (f / 24 + ph) % 1; z = -.4 + vz * 3.4 * u * (1 - u) * 1.5; hid = up < .5 or z < -.25; P['clod_%02d' % (i + 1)] = (rot(400 * u, 200 * u, 0), V((sd * (.35 + vx * 2.2 * u), y0 + vy * u, z)) - V(FB['clod_%02d' % (i + 1)][0]), .001 if hid else 1 - .3 * u)
    return about_(P, FB)
CL = lambda B: tuple(n for n in B if n.startswith('clod')) + ('hole',)
def finish(name, title, obs, B, clips, lod):
    bpy.context.view_layer.update(); o = join(title + '_LOD0', obs); arm = rig(title, B, [o])
    for n, N_, lp, fn in clips: world_clip(arm, B, n, N_, lp, fn, CL(B))
    l = lighter(o, title + '_LOD1', lod); arm['forward'] = '-Y'; print('SAND', name, tri_count(o), tri_count(l), 'tris', len(B), 'bones'); return name, title, arm, o, l
SETS = [finish('shark-fin', 'SharkFin', [wake, fc, fin, tail, bow, hat, hand, sleeve] + list(ears.values()) + list(puffs.values()), FB, (('Fin_Run', 24, True, run_pose), ('Fin_Rise', 18, False, lambda f: run_pose(f + 6, 1 - (1 - ease(f / 16)) * (1 + .0))), ('Fin_Sink', 18, False, lambda f: run_pose(f, 1 - ease(f / 16)))), 1200)]

BB = {'root': ((0, 0, 0), (0, 0, 1), None), 'rim': ((0, 0, 0), (0, 0, .8), 'root'), 'hole': ((0, 0, .05), (0, 0, .5), 'root')}; mid = [tau * (i + .5) / N for i in range(N)]
for i, a in enumerate(mid): BB['slab_%d' % (i + 1)] = ((cos(a) * 3.8, sin(a) * 3.8, .6), (cos(a) * 3.8, sin(a) * 3.8, 1.4), 'root'); put(slabs[i], 'slab_%d' % (i + 1))
for i, c in enumerate(bat): BB['clod_%02d' % (i + 1)] = (tuple(c), tuple(c + Z * .4), 'root')
put(rm, 'rim'); put(hole, 'hole'); put(bc, {'clod_%02d' % (i + 1): (bown == i).astype(float) for i in range(len(bat))}); br = random.Random(7); BK = [(tau * i / len(bat) + br.uniform(-.2, .2), br.uniform(.12, .3), br.uniform(.36, .62), br.uniform(.6, 2.6), br.uniform(0, 4), br.uniform(0, 1)) for i in range(len(bat))]
def bulge(f, burst=None):
    """Frames 0-30 warn, then the burst. She breaks through at frame 30, the same moment as in her own clip Pop."""
    b = f - 30; k = ease(f / 26) if b < 0 else 1; j = (.05 + .13 * k) * (b < 0); P = {'rim': (None, (0, 0, -1.3 * (1 - k) - 1.4 * ease((b - 34) / 14)), 1), 'hole': (None, (0, 0, 0), .001 if b < 1 or b > 46 else ease(b / 4) * (1 - ease((b - 36) / 10)) + .001)}
    for i, a in enumerate(mid):
        o = V((cos(a), sin(a), 0)); ax = Matrix.Rotation(1, 4, Z).to_3x3(); q = f * 1.9 + i * 2.3; z = -3.0 * (1 - k) + j * sin(q); tip = 5 * k * (b < 0) * abs(sin(f * .5 + i)) * (f > 14)
        if b >= 0: tip = 128 * (1 - (1 - min(1, b / 11)) ** 2); z = .9 * sin(pi * min(1, b / 11)) - 3.4 * ease((b - 24 - i % 3 * 3) / 16)
        P['slab_%d' % (i + 1)] = (Matrix.Rotation(radians(tip), 3, V((-sin(a), cos(a), 0))), o * (1.0 * min(1, max(0, b) / 11)) + Z * z, 1)
    for i, (a, vh, vz, r0, t0, ph) in enumerate(BK):
        n = 'clod_%02d' % (i + 1); h = V(BB[n][0])
        if b < 0: u = ((f + ph * 12) % 12) / 12; r = 1.2 + r0; z = dome(r) - 3 * (1 - k) + .25 + 1.1 * k * u * (1 - u) * 4 * .5; P[n] = (rot(u * 300, 0, 0), V((cos(a) * r, sin(a) * r, z)) - h, (.7 if f > 8 else .001))
        else: t = max(0, b - t0 * .6); r = 1.2 + r0 + vh * 1.35 * t; z = 1.2 + vz * 1.5 * t - .5 * .042 * t * t; P[n] = (rot(t * 23, t * 11, 0), V((cos(a) * r, sin(a) * r, max(-.8, z))) - h, 1.1 if z > -.5 else .001)
    return about_({'root': (None, (0, 0, 0), 1), **P}, BB)
SETS.append(finish('sand-bulge', 'SandBulge', [rm, hole, bc] + slabs, BB, (('Bulge', 30, False, bulge), ('Burst', 50, False, lambda f: bulge(30 + f)), ('Bulge_Burst', 80, False, bulge)), 1100))

WB = {'root': ((0, 0, 0), (0, 0, 1), None), 'base': ((0, -2, 0), (0, -2, .6), 'root')}
for i, u in enumerate(LU): WB['lump_%02d' % (i + 1)] = (tuple(edge(u)), tuple(edge(u) + Z * .5), 'root')
put(base_, 'base'); put(lumps, {'lump_%02d' % (i + 1): (lown == i).astype(float) for i in range(12)})
def wpose(f):
    t = tau * f / 40; P = {'root': (None, (0, 0, 0), 1), 'base': (rot(2 * sin(t), 0, 0), (0, .15 * sin(t), .12 * sin(t - .9)), 1)}
    for i, u in enumerate(LU): q = 2 * t - abs(u) * 4.2; P['lump_%02d' % (i + 1)] = (rot(0, 0, 14 * sin(q)), V((u * .5 * (1 + sin(q)), .5 * sin(q) * (.4 + abs(u)), .34 * sin(q + .8) - .1)), 1)
    return about_(P, WB)
SETS.append(finish('sand-wake', 'SandWake', [base_, lumps], WB, (('Wake', 40, True, wpose),), 500))
D.orphans_purge(do_recursive=True)
if RAW:
    for i, s in enumerate(SETS): s[2].location.x = 22 * i
    bpy.ops.wm.save_as_mainfile(filepath=WORK + '/sand-test.blend')
else:
    bpy.ops.file.pack_all(); keep = WORK + '/sand-all.blend'; bpy.ops.wm.save_as_mainfile(filepath=keep)
    for name, title, *_ in SETS:
        bpy.ops.wm.open_mainfile(filepath=keep); arm = D.objects[title]; o, l = D.objects[title + '_LOD0'], D.objects[title + '_LOD1']
        for q in list(D.objects):
            if q not in (arm, o, l): D.objects.remove(q)
        for a in list(D.actions):
            if a.name not in [t.name for t in arm.animation_data.nla_tracks]: D.actions.remove(a)
        D.orphans_purge(do_recursive=True); export(ROOT + '/%s.glb' % name, [arm, o]); export(ROOT + '/%s-lod1.glb' % name, [arm, l], False, 'NONE'); l.hide_set(True); l.hide_render = True; use(arm, arm.animation_data.nla_tracks[0].name, 1); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/%s.blend' % name, compress=True)
