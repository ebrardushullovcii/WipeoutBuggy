"""Fits the sweatband to the nine other towers: which part it hangs on, where, how big and how tilted. Writes sweatband.json.
python band.py                 all nine
python band.py Kicker 3,0;0,0  shows one tower wearing it in these tiers (Blender picture in work/)"""
import bpy, sys, os, json; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import towers; from towers import *; _J = towers._J; from mathutils import Vector as V, Matrix; from math import *
INNER, TALL = .94, .47                                   # the model's own inner radius and height, see extras.py
# name, when (a = first path, b = second path), parent, meshes it goes around, (y, z) of its middle, tilt (front up, degrees), height in m, more
F, M = True, None
WEAR = {
 'Riptide': [('hose', lambda a, b: a < 3 and b < 3, '03 • Riptide nozzle [X]', M, (.75, 12.2), 63, .80, {}), ('whale', lambda a, b: a >= 3, 'F3_Whale', M, (1.3, 13.0), 58, .95, {}), ('jaws', lambda a, b: b >= 3, 'P3_Jaws', M, (.75, 12.5), 63, .80, {'size': (2.12, 2.50)})],
 'BrainFreeze': [('beanie', lambda a, b: a < 6, 'Core_Penguin_Yaw', ['Cap_Beanie'], (-.03, 13.47), 5, .62, {'size': (2.10, 2.12)}), ('mortar', lambda a, b: a == 6, 'Core_Penguin_Yaw', ['B6_SnowMortar'], (0, 13.62), 5, .62, {'size': (2.18, 2.18)})],
 'Gusto': [('eyes', lambda a, b: F, 'GF_Tilt', ['GF_Face'], (-.45, 14.0), 48, .62, {})],
 'Livewire': [('hair', lambda a, b: F, 'LW_Head', ['LW_Head', 'LW_Hair', 'S3_Hair'], (-.05, 12.95), 12, .62, {'size': (1.55, 1.72)})],
 'BigPhony': [('lifebuoy', lambda a, b: a < 6, 'BP_Body', ['BP_Lifebuoy'], (0, 11.28), 0, .95, {}), ('statue', lambda a, b: a == 6, 'BP_Body', ['A6_Statue', 'A6_Marquee'], (0, 14.4), 0, .8, {})],
 'Gurgle': [('crown', lambda a, b: a < 3 and b < 6, 'GU_Lid', ['GU_Crown', 'GU_Lid'], (-.2, 11.56), 10, .50, {'size': (1.24, 1.08)}), ('left_twin', lambda a, b: a >= 3, 'C3_Lid_L', ['C3_Crown_L'], (-.66, 8.78), 10, .42, {'x': -2.21, 'turn': -45, 'size': (1.02, .92)}), ('right_twin', lambda a, b: a >= 3, 'C3_Lid_R', ['C3_Crown_R'], (-.66, 8.78), 10, .42, {'x': 2.21, 'turn': 45, 'size': (1.02, .92)}), ('bigcrown', lambda a, b: a < 3 and b == 6, 'GU_Lid', ['P6_Crown'], (.5, 11.6), 8, .7, {})],
 'Kicker': [('head', lambda a, b: a < 3, 'KK_Head', ['KK_Head', 'KK_Headband'], (.03, 15.32), 12, .52, {'size': (1.36, 1.50)}), ('helmet', lambda a, b: a >= 3, 'KK_Head', ['S3_Helmet'], (.05, 15.75), 12, .60, {})],
 'Glare': [('roof', lambda a, b: a < 6 and b < 3, 'GL_Pitch', ['GL_Roof'], (-.02, 16.66), 9, .55, {'size': (1.45, 1.47)}), ('hat', lambda a, b: a == 6, 'GL_Pitch', ['S6_Hat'], (0, 20.6), 0, .7, {}), ('cap', lambda a, b: b >= 3 and b < 6, 'GL_Pitch', ['L3_Cap'], (-1.25, 17.98), 0, .46, {'size': (1.76, 1.76)}), ('ball', lambda a, b: b == 6, 'GL_Pitch', ['L6_Band', 'GL_Eye'], (.4, 14.2), 60, .8, {})],
 'Whistler': [('cap', lambda a, b: a < 3, 'LP_Head', ['LP_Cap'], (-.15, 15.42), 8, .50, {}), ('flames', lambda a, b: a >= 3, 'LP_Head', ['P2_SwimCap'], (-.2, 14.98), 5, .50, {'size': (1.50, 1.50)})]}
SHOW = {'Riptide': '0,0;3,0;6,0;0,3;0,6', 'BrainFreeze': '0,0;6,0;0,6', 'Gusto': '0,0;3,0;6,0;0,3;0,6', 'Livewire': '0,0;3,0;0,3;0,6', 'BigPhony': '0,0;3,0;6,0;0,3;0,6', 'Gurgle': '0,0;3,0;0,3;0,6', 'Kicker': '0,0;3,0;6,0;0,3', 'Glare': '0,0;3,0;6,0;0,3;0,6', 'Whistler': '0,0;3,0;6,0;0,6'}
def section(obs, c, ax, h):
    "where the meshes cross the band: points in the band's own plane"
    u, v, n = ax; pts = []
    for o in obs:
        w = [o.matrix_world @ q.co - c for q in o.data.vertices]; d = [q.dot(n) for q in w]
        for k in (-.4 * h, 0, .4 * h):
            for e in o.data.edges:
                i, j = e.vertices; a, b = d[i] - k, d[j] - k
                if a * b < 0: q = w[i].lerp(w[j], a / (a - b)); pts.append((q.dot(u), q.dot(v)))
    return pts
def fit(pts, more):
    lim = more.get('within', 99); pts = [p for p in pts if abs(p[0]) < lim and abs(p[1]) < more.get('deep', 99)]; cut = more.get('cut', .01)
    xs, ys = sorted(p[0] for p in pts), sorted(p[1] for p in pts); q = lambda l, f: l[min(len(l) - 1, max(0, int(f * len(l))))]
    rx = max(-q(xs, cut), q(xs, 1 - cut)); cy = (q(ys, cut) + q(ys, 1 - cut)) / 2; ry = (q(ys, 1 - cut) - q(ys, cut)) / 2
    k = sorted(hypot(x / rx, (y - cy) / ry) for x, y in pts); return rx * q(k, 1 - cut), ry * q(k, 1 - cut), cy
def worn(name, a, b): return [w for w in WEAR[name] if w[1](a, b)]
def place(name, T, a, b, w):
    vis = tier(name, T, a, b); key, _, par, mesh, (y, z), tilt, h, more = w; z += (T['GL_Crane'].location.z - T['_z']) if 'GL_Crane' in T and key in ('ball',) else 0
    if name == 'Gusto': z += T['GF_Yaw'].location.z - _J['yaw_z']
    t = radians(tilt); R = Matrix.Rotation(radians(more.get('turn', 0)), 3, 'Z'); u, n = R @ V((1, 0, 0)), R @ V((0, sin(t), cos(t))); v = n.cross(u); c = V((more.get('x', 0), y, z))
    if 'size' in more: rx, ry = more['size']; cy = 0
    else: rx, ry, cy = fit(section([T[m] for m in (mesh or [par]) if m in vis], c, (u, v, n), h), more); c += v * cy; k = more.get('loose', 1.0); rx *= k; ry *= k
    W = Matrix.Translation(c) @ Matrix((u, v, n)).transposed().to_4x4() @ Matrix.Diagonal((rx / INNER, ry / INNER, h / TALL, 1)); return key, par, W, (rx, ry, h)
def find(name, T):
    "one entry for each head he can have, fitted in the first tier that has it"
    out = {}
    for a in range(7):
        for b in range(7):
            if min(a, b) > 2: continue
            for w in worn(name, a, b):
              k = w[0]
              if k in out: continue
              key, par, W, r = place(name, T, a, b, w); L = T[par].matrix_world.inverted() @ W; p, q, s = L.decompose(); out[k] = dict(from_tier=[a, b], parent=par, position=[round(x, 4) for x in p], rotation_wxyz=[round(x, 5) for x in q], scale=[round(x, 4) for x in s], outside_m=[round(2 * r[0] * 1.105 / INNER, 2), round(2 * r[1] * 1.105 / INNER, 2), r[2]])
    return out
def moves():
    "the band's own moves for every tower: how far it lifts off (in heights of its own model), how much wider and taller it gets. Sweat flies off at the times in 'sweat'"
    def track(k): return [dict(t=t, lift=l, wide=w, tall=h) for t, l, w, h in k]
    drops = [dict(angle=a, up=u, out=o, turn=n) for a, u, o, n in ((-80, 3.2, 1.6, 20), (-55, 4.0, 2.2, -14), (-20, 2.8, 2.6, 30), (15, 3.6, 2.4, -25), (60, 3.0, 2.1, 12), (110, 3.8, 1.9, -30), (170, 3.1, 2.5, 18), (225, 3.7, 2.0, -8))]
    return dict(on=dict(seconds=.45, keys=track([(0, 6, 1.45, 1.1), (.12, .4, 1.40, 1.), (.20, 0, .93, 1.3), (.28, 0, 1.06, .85), (.36, 0, .98, 1.06), (.45, 0, 1, 1)]), sound_snap=.20), off=dict(seconds=.35, keys=track([(0, 0, 1, 1), (.10, 0, .92, 1.2), (.20, 1.2, 1.35, 1.), (.35, 7, 1.5, .01)])),
        stronger=dict(seconds=.6, loop=True, keys=track([(0, 0, 1, 1), (.10, 0, 1.05, .80), (.25, .9, .98, 1.16), (.38, 0, 1.06, .78), (.48, .18, .99, 1.05), (.6, 0, 1, 1)]), sweat=.40, drops=drops, drop_seconds=.6, drop_note='each drop starts on the band at this angle (0 = straight ahead, degrees around the band), flies with these speeds in m/s, up and out, under normal gravity, and points the way it flies'))
def band_mesh():
    "the band from build.py's saved copy, or a plain ring while there's none"
    f = HERE + '/work/band.blend'
    with bpy.data.libraries.load(f) as (a, b): b.objects = ['X_Band']
    return b.objects[0]
if __name__ == '__main__':
    A = sys.argv[1:]
    if not A:
        out = {}
        for n in WEAR: bpy.ops.wm.read_factory_settings(use_empty=True); out[n] = find(n, load(n)); print(n, {k: (v['outside_m']) for k, v in out[n].items()})
        out['_moves'] = moves(); json.dump(out, open(HERE + '/../sweatband.json', 'w'), indent=1); sys.exit()
    n = A[0]; ts = [tuple(map(int, q.split(','))) for q in (A[1] if len(A) > 1 else SHOW[n]).split(';')]; bpy.ops.wm.read_factory_settings(use_empty=True); T = load(n); s = bpy.context.scene; B = band_mesh(); BS = [B, B.copy()]; [s.collection.objects.link(q) for q in BS]
    s.render.engine = 'CYCLES'; s.cycles.samples = 8; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.resolution_x = s.render.resolution_y = 420; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; q = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); q.inputs[0].default_value = (.6, .78, 1, 1); q.inputs[1].default_value = .8
    l = bpy.data.lights.new('L', 'SUN'); l.energy = 3.4; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = (.77, 0, -.56); cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); s.collection.objects.link(c); s.camera = c; cam.lens = 60; os.makedirs(HERE + '/work', exist_ok=True); FIT = find(n, T)
    for t in ts:
        tier(n, T, *t); ks = [w[0] for w in worn(n, *t)]
        for B in BS: B.hide_render = True
        for k, B in zip(ks, BS): e = FIT[k]; B.hide_render = False; B.parent = T[e['parent']]; B.matrix_parent_inverse = Matrix(); B.location = e['position']; B.rotation_mode = 'QUATERNION'; B.rotation_quaternion = e['rotation_wxyz']; B.scale = e['scale']; print(n, t, k, e['outside_m'])
        bpy.context.view_layer.update(); m = B.matrix_world.translation; r = max(e['outside_m'][:2]) / 2
        for i, (az, up, d) in enumerate(((-32, .22, 5.2), (0, .12, 5.2), (120, .3, 5.2))): d *= max(r, 1.7); a = radians(az); c.location = m + V((d * sin(a), -d * cos(a), d * up)); c.rotation_euler = (m - V((0, 0, r * .3)) - c.location).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = HERE + '/work/band_%s_%d%d_%d.png' % (n, *t, i); bpy.ops.render.render(write_still=True)
