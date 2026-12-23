"""The whale signal: the part that bolts onto the buggy's left front wing. Built 8 times too big so the kit's paint fits, baked, then shrunk.
Writes whale-signal.blend/.glb. Faces -Y, origin at the foot of its base plate."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from effects import uv_mesh, picture
from anim import Track, rot, use
K = 8; H = 3.35; FR = -1.62         # lamp axis height and glass position, in big units
reset(); S = bpy.context.scene; S.render.fps = 30; M = {}
for k, c, r, kw in (('blue', '2a63d6', .34, dict(wear=.35, wear_col='9cc4ff', grain=.6)), ('coral', 'ff5230', .38, dict(wear=.45)), ('cream', 'fff0d2', .42, dict(wear=.3, wear_col='d8b88a', grain=.4)), ('navy', '1b3354', .5, dict(wear=.5, wear_col='7f96ad')), ('yellow', 'ffb52b', .35, dict(wear=.45)),
                    ('steel', 'c3ccd2', .28, dict(metal=.8, wear=.4)), ('wood', 'e3a45c', .6, dict(wear=.6, wear_col='ffe0a8', grain=1.1))): M[k] = Paint('WS ' + k, c, r, **kw).finish()
g = Paint('WS glass', 'ffe07a', .12, wear=0, grain=.1, ao=.1); g.decal('whale_side', projector('g', (0, FR, H - .02), X, Z, 2.35, 2.35, 2), .2); M['glass'] = g.finish()
m = Mesh(); m.lathe((0, 0, 0), Z, [(-.15, 1.15), (.16, 1.15), (.26, 1.02), (.27, 0)], M['navy'], 20)          # foot plate, stands a little into the bodywork
for i in range(6): a = tau * i / 6 + .3; m.bolt((cos(a) * .88, sin(a) * .88, .27), Z, .15, M['steel'])
foot = put(m.build('WS_Foot'), 'root')
m = Mesh(); m.lathe((0, 0, .2), Z, [(0, .55), (.5, .5), (.62, .62), (.9, .62), (1.0, .4)], M['steel'], 16)
fork = [(-1.78, 0, H + .1), (-1.78, 0, H - .9), (-1.45, 0, 1.55), (-.7, 0, 1.22), (0, 0, 1.18), (.7, 0, 1.22), (1.45, 0, 1.55), (1.78, 0, H - .9), (1.78, 0, H + .1)]; q = curve(fork, 3); m.tube(q, (.36, .16), M['yellow'], 8, axis=Y, k=.6)
for s in (-1, 1): m.lathe((s * 1.72, 0, H), (s, 0, 0), [(-.2, .46), (.24, .46), (.34, .36), (.36, 0)], M['coral'], 14)
yoke = put(m.build('WS_Fork'), 'swivel')
m = Mesh(); m.lathe((0, 0, H), Y, [(-1.45, 1.42), (-.9, 1.44), (-.2, 1.40), (.45, 1.24), (.95, .92), (1.25, .5), (1.32, 0)], M['blue'], 28)
m.lathe((0, 0, H), Y, [(-1.78, 1.36), (-1.88, 1.47), (-1.78, 1.64), (-1.5, 1.68), (-1.28, 1.58), (-1.26, 1.36)], M['coral'], 28, closed=True)
for y, r in ((-.72, 1.46), (-.38, 1.44), (-.04, 1.41)): m.lathe((0, 0, H), Y, [(y - .07, r - .06), (y - .05, r + .07), (y + .05, r + .07), (y + .07, r - .06)], M['cream'], 28, closed=True)
m.lathe((0, 0, H + 1.42), Z, [(-.1, .3), (.12, .3), (.16, .2), (.16, 0)], M['navy'], 12)                       # Flo's peg, biting the vent shut
for s in (-1, 1): m.loft([(V((s * (.13 + (0 if z < .55 else (z - .55) * .3)), 0, H + 1.45 + z)), X * a, Y * b) for z, a, b in ((0, .1, .16), (.3, .13, .19), (.55, .13, .19), (.85, .11, .18), (1.2, .08, .17))], M['wood'], 8, k=.5)
m.lathe((0, -.26, H + 1.98), Y, [(0, .15), (.52, .15)], M['steel'], 8); lamp = m.build('WS_Drum')
pr = [('+', cone((0, .85, H + .1), (0, 1.75, H + .5), .62, .34), 0), ('+', cone((0, 1.75, H + .5), (0, 2.1, H + 1.1), .34, .34), .3)]
for s in (-1, 1): pr += [('+', cone((0, 2.1, H + 1.1), (s * .8, 2.3, H + 1.62), .34, .5, ((0, -.75, .66), .36)), .2), ('+', cone((s * .8, 2.3, H + 1.62), (s * 1.62, 2.45, H + 1.7), .5, .16, ((0, -.75, .66), .36)), .2)]
tail = solid('WS_Tail', pr, 700, M['blue'], .05); lamp = put(join('WS_Lamp', [lamp, tail]), 'lamp')
m = Mesh(); m.lathe((0, 0, H), -Y, [(1.5, 1.4), (1.62, 1.38), (1.74, .9), (1.78, 0)], M['glass'], 28, False); glass = m.build('WS_Glass'); put(glass, 'lamp')
obs = [foot, yoke, lamp, glass]; glass['texel'] = 1.5; print({o.name: tri_count(o) for o in obs})
mat = bake_atlas('whale-signal', obs, 1024, 24)
lit = mat.copy(); lit.name = 'whale-signal | lit glass'; nt = lit.node_tree; p = nt.nodes['Principled BSDF']; nt.links.new(p.inputs['Base Color'].links[0].from_socket, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 2.2
glass.data.materials[0] = lit; del glass['texel']; bpy.context.view_layer.update(); o = join('WhaleSignal_Mesh', obs); o.data.transform(Matrix.Scale(1 / K, 4))
# beam: open cone, 6 m long, bright at the lamp
n = 28; rows = 5; v, f, uv = [], [], []
for i in range(rows):
    q = i / (rows - 1); r = (1.3 / K) * (1 - q) + 1.25 * q
    for j in range(n + 1): a = tau * j / n; v.append((cos(a) * r, (FR - .16) / K - 6 * q, H / K + sin(a) * r)); uv.append((j / n, .01 + .98 * q))
for i in range(rows - 1):
    for j in range(n): a = i * (n + 1) + j; f.append((a, a + 1, a + n + 2, a + n + 1))
bm_ = uv_mesh('WhaleSignal_Beam', v, f, uv, picture('Whale signal beam', MAPS + '/beam.png', True, 1, 1.5)); put(bm_, 'beam'); bm_.data.materials[0].use_backface_culling = False
P = V((0, 0, H / K)); B = {'root': ((0, 0, 0), (0, 0, .1), None), 'swivel': ((0, 0, .06), (0, 0, .2), 'root'), 'lamp': (tuple(P), tuple(P + Z * .15), 'swivel'), 'beam': (tuple(P + Y * (FR / K)), tuple(P + Y * (FR / K - .15)), 'lamp')}
arm = rig('WhaleSignal', B, [o, bm_])
T = Track(up=[(0, 12), (3, 20), (8, -72, 'in'), (12, -50, 'out'), (15, -61), (18, -57), (24, -58), (30, 12)], yaw=[(0, 0), (6, 0), (9, -10), (12, 9), (15, -6), (18, 3), (21, 0)])
def pose(f): w = {'root': Matrix(), 'swivel': about(B['swivel'][0], rot(0, 0, T('yaw', f)))}; w['lamp'] = w['swivel'] @ about(P, rot(T('up', f))); w['beam'] = w['lamp'] @ about(B['beam'][0], None, (0, 0, 0), 1 if f in (9, 10, 11, 14, 15, 16, 19, 20, 21, 22, 23) else .001); return w
world_clip(arm, B, 'Signal_Call', 30, False, pose, ('beam',)); world_clip(arm, B, 'Signal_Rest', 1, True, lambda f: pose(0), ('beam',))
S.frame_start, S.frame_end = 1, 31; arm['forward'] = '-Y'; bpy.ops.file.pack_all(); D.orphans_purge(do_recursive=True); export(ROOT + '/whale-signal.glb', [arm, o, bm_]); use(arm, 'Signal_Call', 16)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/whale-signal.blend', compress=True); print('SIGNAL', tri_count(o), tri_count(bm_), 'tris', len(B), 'bones', [round(q, 2) for q in o.dimensions])
