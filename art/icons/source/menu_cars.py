"""Car pictures that leave room for the menus' signs, 1920 x 1080. side: for the garage. photo: for the page where you pick a car.
The scene is the one of each car's older side.png and hero.png: same beach, light, pose, view and camera height. Only the camera stands further away, until the car fits into the free part of the page.
python menu_cars.py <car,car> <side|photo> [percent] [samples] [output folder]     Needs bpy 5.3.1 and NumPy, and runs on the processor. Percent 0 only measures.
The pictures land in ../../screens/cars, and the points for the garage's lines in points.json next to them."""
import sys, os, math, json
from math import radians
SRC = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(SRC)); sys.dont_write_bytecode = True
a = sys.argv[1:] + [''] * 5; CARS_, VIEW = a[0].split(','), a[1]; PCT, SPP = int(a[2] or 100), int(a[3] or 64); OUT = os.path.abspath(a[4] or ART + '/screens/cars')
if len(CARS_) > 1:      # the cars' helpers have files of the same names, so each car gets a run of its own
    import subprocess
    for car in CARS_: subprocess.run([sys.executable, os.path.abspath(__file__), car] + sys.argv[2:], check=True)
    sys.exit()
import bpy
import numpy as np
try: import openvdb
except ImportError: sys.modules['openvdb'] = type(sys)('openvdb')
from mathutils import Matrix, Vector as V
T = Matrix.Translation; RZ = lambda d: Matrix.Rotation(radians(d), 4, 'Z'); D = bpy.data
W, H = 1920, 1080
# The free part of each page in pixels: left, right, top, and the line the wheels stand on.
FREE = {'side': (480, 1440, 250, 940), 'photo': (40, 1180, 130, 690)}
# The old side pictures: camera, target, lens. None: garage.py works them out from the car's size.
SIDE = {'buggy': ((8.6, 0, 1.9), None, 60), 'motorcycle': ((-5.24, -.06, 1.32), (0, .03, .77), 58), 'monster-truck': ((12.4, 0, 2.2), (0, 0, 1.55), 60), 'snow-cat': ((-9.2, .1, 1.45), (0, .1, 1.25), 50)}
# The old photos: driver, pose, where the car stands, camera, target, lens. The last one is where the buggy waits: this far to the right and this far behind, and its turn.
PHOTO = {'buggy': (None, {}, Matrix(), (4.7, -7.3, 2.55), None, 59, None), 'lawnmower': ('nana-nitro', dict(steer=-16, blades=20), Matrix(), (4.4, -8.4, 2.6), (-1.15, 0, 1.02), 48, (4.7, 4.4, 0)),
         'monster-truck': ('nana-nitro', dict(steer=-16, rear=5), Matrix(), (4.9, -9.6, 3.0), (-.95, 0, 1.40), 46, (4.9, 3.4, 0))}
# Where the lines from the garage's four signs end on the finished side pictures, in pixels: armor, engine, suspension and one tire. Set by hand, so look again when a car, its pose or the free part changes.
POINTS = {'motorcycle': ((640, 545), (1065, 710), (822, 655), (1395, 860)),
          'monster-truck': ((580, 545), (1166, 490), (720, 585), (1365, 815)),
          'dragster': ((550, 722), (935, 663), (712, 812), (1411, 872)),
          'stretch-limo': ((806, 702), (1225, 765), (634, 788), (1335, 885)),
          'snow-cat': ((760, 650), (1200, 640), (700, 716), (1195, 840)),
          'buggy': ((600, 640), (1330, 600), (705, 690), (1345, 835)),
          'lawnmower': ((600, 540), (1270, 628), (730, 636), (1330, 858))}


def helpers(car, stop, args):
    # The top of the car's own shots.py, up to its first picture, as in garage.py: it opens the beach and gives us its helpers.
    me = '%s/%s/source/shots.py' % (ART, car); s = open(me, encoding='utf8').read(); assert stop in s, 'shots.py of %s has changed' % car; G = {'__name__': 'shots', '__file__': me}; av = sys.argv; sys.path.insert(0, os.path.dirname(me))
    sys.argv = [me] + (['--'] if "index('--')" in s else []) + args; exec(compile(s[:s.index(stop)], me, 'exec'), G); sys.argv = av
    if 'S' not in G: beach(); G['S'] = bpy.context.scene; G['ACT'] = D.collections.new('Shot'); G['S'].collection.children.link(G['ACT'])
    return G


def beach(): bpy.ops.wm.open_mainfile(filepath=ART + '/hero-buggy/buggy.blend', load_ui=False)


def add(path, want=lambda n: True):
    with D.libraries.load(path) as (x, y): y.objects = [n for n in x.objects if want(n)]
    for o in y.objects: bpy.context.scene.collection.objects.link(o)
    return y.objects


def build(car, who, pose, M):
    """The beach with this car on it. Gives back what belongs to the car."""
    if car == 'buggy': beach(); return list(D.collections['HERO BUGGY'].all_objects)
    if car == 'motorcycle': beach(); before = set(D.objects); add(ART + '/motorcycle/motorcycle.blend'); bpy.context.scene.frame_set(10)
    elif car == 'snow-cat':
        beach(); before = set(D.objects); made = add(ART + '/snow-cat/snow-cat.blend', lambda n: 'LOD' not in n); bpy.context.scene.frame_set(9)
        for o in made: o.hide_render = False
    elif car == 'monster-truck': G = helpers(car, 'import time\nexec(open(', ['side', '100', '8']); before = set(D.objects); G['truck'](M, who or 'nana-nitro', 10, **pose)
    else:
        text = open(SRC + '/garage.py', encoding='utf8').read(); L = {'__file__': SRC + '/garage.py', '__name__': 'garage'}; av = sys.argv; sys.argv = ['garage.py', car, 'side']; exec(compile(text[:text.index('def shoot')], 'garage.py', 'exec'), L); sys.argv = av
        K = L['K']; G = helpers(car, K['stop'], ['hero', '100', '8']); before = set(D.objects); G[K['make']](M, who, 10, **(pose or K['side']))
    D.collections['HERO BUGGY'].hide_render = True
    return [o for o in D.objects if o not in before]


def corners(obs):
    """Every point of the car, as the camera will see it."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in obs:
        if o.type not in ('MESH', 'CURVE', 'FONT') or o.hide_render: continue
        e = o.evaluated_get(dg); m = e.to_mesh(); q = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', q); q = q.reshape(-1, 3); w = np.array(e.matrix_world); out.append(q @ w[:3, :3].T + w[:3, 3]); e.to_mesh_clear()
    return np.concatenate(out)


def look(p, t): return (V(t) - V(p)).to_track_quat('-Z', 'Y').to_matrix()


def seen(P, p, R, lens, wide=W, tall=H):
    q = (np.asarray(P, float).reshape(-1, 3) - np.array(p)) @ np.array(R); f = lens / 36 * wide / -q[:, 2]; return np.stack((q[:, 0] * f + wide / 2, tall / 2 - q[:, 1] * f), 1)


def shoot(car):
    who, pose, M, p, t, lens, wait = PHOTO[car] if VIEW == 'photo' else (None, {}, Matrix(), *(SIDE.get(car) or (None, None, 62)), None)
    obs = build(car, who, pose, M); S = bpy.context.scene; P = corners(obs); k = 1.35 if VIEW == 'photo' and car != 'buggy' or car in ('monster-truck', 'lawnmower', 'dragster', 'stretch-limo') else 1
    if p is None:       # garage.py's rule for the older pictures
        lo, hi = P.min(0), P.max(0); far = max((hi[1] - lo[1]) / .84 * lens / 36, hi[2] / .82 * lens / 22.5) - lo[0] * .8; mid = (lo[1] + hi[1]) / 2; p, t = (-far, mid, .16 * far), (0, mid, far * 22.5 / lens * .37); k = 1.35 * max(1, far / 12.4)
    if t is None: c = next(o for o in D.objects if o.type == 'CAMERA' and o.name == ('view side' if VIEW == 'side' else 'view hero')); R = c.matrix_world.to_3x3().normalized(); d = -R.col[2]; t = V(p) + d * V(p).xy.length / d.xy.length
    p, t = V(p), V(t); R = look(p, t); x0, x1, y0, y1 = FREE[VIEW]

    # Back along the same line at the same height, until width or height fits, whichever comes first.
    def fit(s): q = V((t.x + (p.x - t.x) * s, t.y + (p.y - t.y) * s, p.z)); r = look(q, t); e = seen(P, q, r, lens); return q, r, e.min(0), e.max(0)
    lo_, hi_ = .4, 6.
    for _ in range(40):
        s = (lo_ + hi_) / 2; q, r, a0, a1 = fit(s); big = max((a1[0] - a0[0]) / (x1 - x0), (a1[1] - a0[1]) / (y1 - y0)) > .998
        if big: lo_ = s
        else: hi_ = s
    q, r, a0, a1 = fit(hi_); dx = (x0 + x1) / 2 - (a0[0] + a1[0]) / 2; dy = y1 - a1[1]
    box = [round(float(v)) for v in (a0[0] + dx, a1[0] + dx, a0[1] + dy, a1[1] + dy)]; print('RESULT', car, VIEW, 'camera', [round(v, 2) for v in p], '->', [round(v, 2) for v in q], 'car in x %d to %d, y %d to %d' % tuple(box), flush=True)
    c = D.cameras.new('shot'); o = D.objects.new('shot', c); S.collection.objects.link(o); S.camera = o; o.location = q; o.rotation_euler = r.to_euler(); c.lens = lens; c.clip_end = 3000; c.shift_x = -dx / W; c.shift_y = dy / W
    c.dof.use_dof = True; c.dof.aperture_fstop = 8; c.dof.focus_distance = (t - q).length
    stage = D.objects['Shoreline • turntable']; stage.rotation_euler.z = math.atan2(p.x, -p.y); stage.scale = (k * hi_,) * 3
    if VIEW == 'side':
        os.makedirs(OUT, exist_ok=True); f = OUT + '/points.json'; A = json.load(open(f)) if os.path.exists(f) else {}; A[car] = {**dict(zip(('armor', 'engine', 'suspension', 'tire'), POINTS[car])), 'car': box}; open(f, 'w', newline='\n').write('{\n' + ',\n'.join(' %s: %s' % (json.dumps(n), json.dumps(A[n])) for n in sorted(A)) + '\n}\n')
    elif wait:
        hb = D.collections['HERO BUGGY']; away = (t - q); away.z = 0; away.normalize(); right = V((-away.y, away.x, 0)) * -1; e = D.objects.new('buggy', None); S.collection.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = hb; e.matrix_world = T(right * wait[0] + away * wait[1]) @ RZ(wait[2]); hb.hide_render = False
        if car == 'lawnmower': D.objects['Beach pennant'].hide_render = True       # the picture's edge would cut the flag off
        for x in list(S.collection.children):
            if x == hb: S.collection.children.unlink(x)
    if not PCT: return
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 5; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.cycles.texture_limit_render = '2048'; S.render.use_motion_blur = False
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, PCT; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGB'; S.render.image_settings.compression = 90
    for n in dir(S.render):
        if n.startswith('use_stamp'): setattr(S.render, n, False)       # no private folder paths in the pictures
    S.render.filepath = '%s/%s-%s.png' % (OUT, VIEW, car); bpy.ops.render.render(write_still=True); print('RESULT picture', car, VIEW, flush=True)


shoot(CARS_[0])
