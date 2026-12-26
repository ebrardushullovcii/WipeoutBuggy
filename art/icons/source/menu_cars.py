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
SIDE = {'buggy': ((8.6, 0, 1.9), None, 60), 'motorcycle': ((-5.24, -.06, 1.32), (0, .03, .77), 58), 'monster-truck': ((12.4, 0, 2.2), (0, 0, 1.55), 60), 'tow-truck': ((-11.8, .2, 1.9), (0, .2, 1.40), 58), 'ice-cream-truck': ((-12.0, 0, 2.2), (0, .1, 1.35), 62), **dict.fromkeys(('snow-cat', 'popcorn-harvester', 'runaway-piano', 'lost-luggage'), ((-9.2, .1, 1.45), (0, .1, 1.25), 50))}
# The old photos: driver, pose, where the car stands, camera, target, lens. The last one is where the buggy waits: this far to the right and this far behind, and its turn.
PHOTO = {'buggy': (None, {}, Matrix(), (4.7, -7.3, 2.55), None, 59, None), 'lawnmower': ('nana-nitro', dict(steer=-16, blades=20), Matrix(), (4.4, -8.4, 2.6), (-1.15, 0, 1.02), 48, (4.7, 4.4, 0)),
         'monster-truck': ('nana-nitro', dict(steer=-16, rear=5), Matrix(), (4.9, -9.6, 3.0), (-.95, 0, 1.40), 46, (4.9, 3.4, 0))}
# These have their driver, pose and camera in five-more-cars/source/photos.py, motorcycle/source/render.py and garage.py. The buggy waits at this x of the picture, as far back as a metre is this many pixels, just far enough forward to stand on dry sand. TURN is its turn.
FIVE = {'snow-cat': 'brrnard', 'popcorn-harvester': 'scaredy-crow', 'runaway-piano': 'bella-forte', 'lost-luggage': 'captain-jetlag', 'flying-saucer': 'auntie-gravity'}
for n, who in FIVE.items(): PHOTO[n] = (who, {}, T((-1.5, -.9, 0)) @ RZ(math.degrees(.5)), (-3.65, -7.6, 2.0), (-.35, -.4, .95), 43, (1330, 145))
PHOTO['shopping-cart'] = ('nana-nitro', {}, *PHOTO['snow-cat'][2:])
PHOTO['motorcycle'] = (None, {}, T((-3.52, -1.32, 0)) @ RZ(math.degrees(.43)), (-4.82, -8.13, 2.17), (-1.90, -.65, .89), 45, (1340, 165))
# The two trucks, with the driver, pose and camera of their own shots.py and stage.py. TRUCKS: where their shots.py stops being helpers.
TRUCKS = {'tow-truck': "if NAME != 'chain':", 'ice-cream-truck': 'import time\nexec(open('}
PHOTO['tow-truck'] = ('nana-nitro', dict(steer=14, swing=(8, 6), curl=(3, 3), ears=(16, 10), tag=8, tongue=(18, 6)), Matrix(), (-7.6, -7.4, 2.9), (.35, .15, 1.35), 47, (1330, 130))
PHOTO['ice-cream-truck'] = ('dj-coconut', dict(steer=-16, number=37), Matrix(), (5.2, -8.3, 3.0), (.05, .1, 1.30), 57, (4.9, 3.6, 0))
TURN = {'tow-truck': -14, 'bumper-car': -16, 'swan-boat': -14, 'stretch-limo': -8, 'dragster': -12}
CART = ('Body', 'Handle', 'Flyer', 'Engine', 'Face', 'Shopping', 'Cockpit', *(p + w for p in ('Fork_', 'Wheel_') for w in ('FL', 'FR', 'RL', 'RR')))
STAGE = {**dict.fromkeys((*FIVE, 'shopping-cart'), (1.72, -8.54, 1.28)), 'motorcycle': (1.5, -7.36, 1)}      # the photo's palms and islands, moved as in the older pictures
# Where the lines from the garage's four signs end on the finished side pictures, in pixels: armor, engine, suspension and one tire. Set by hand, so look again when a car, its pose or the free part changes.
POINTS = {'motorcycle': ((640, 545), (1065, 710), (822, 655), (1395, 860)),
          'monster-truck': ((580, 545), (1166, 490), (720, 585), (1365, 815)),
          'dragster': ((550, 722), (935, 663), (712, 812), (1411, 872)),
          'stretch-limo': ((806, 702), (1225, 765), (634, 788), (1335, 885)),
          'snow-cat': ((760, 650), (1200, 640), (700, 716), (1195, 840)),
          'buggy': ((600, 640), (1330, 600), (705, 690), (1345, 835)),
          'lawnmower': ((600, 540), (1270, 628), (730, 636), (1330, 858)),
          'swan-boat': ((640, 705), (1125, 690), (755, 850), (1290, 912)),
          'popcorn-harvester': ((542, 600), (935, 682), (640, 798), (1112, 830)),
          'lost-luggage': ((700, 580), (1290, 610), (655, 838), (1372, 872)),
          'shopping-cart': ((690, 520), (795, 735), (668, 800), (1318, 885)),
          'runaway-piano': ((820, 540), (1325, 670), (735, 752), (1384, 872)),
          'tow-truck': ((876, 692), (1185, 672), (596, 772), (1318, 800)),
          'ice-cream-truck': ((692, 660), (1100, 702), (596, 760), (1318, 878))}


def helpers(car, stop, args):
    # The top of the car's own shots.py, up to its first picture, as in garage.py: it opens the beach and gives us its helpers.
    me = '%s/%s/source/shots.py' % (ART, car); s = open(me, encoding='utf8').read(); assert stop in s, 'shots.py of %s has changed' % car; G = {'__name__': 'shots', '__file__': me}; av = sys.argv; sys.path.insert(0, os.path.dirname(me))
    sys.argv = [me] + (['--'] if "index('--')" in s else []) + args; exec(compile(s[:s.index(stop)], me, 'exec'), G); sys.argv = av
    if 'S' not in G: beach(); G['S'] = bpy.context.scene; G['ACT'] = D.collections.new('Shot'); G['S'].collection.children.link(G['ACT'])
    return G


def garage(car):
    text = open(SRC + '/garage.py', encoding='utf8').read(); L = {'__file__': SRC + '/garage.py', '__name__': 'garage'}; av = sys.argv; sys.argv = ['garage.py', car, 'side']; exec(compile(text[:text.index('def shoot')], 'garage.py', 'exec'), L); sys.argv = av; return L['K']


def beach(): bpy.ops.wm.open_mainfile(filepath=ART + '/hero-buggy/buggy.blend', load_ui=False)


def add(path, want=lambda n: True):
    with D.libraries.load(path) as (x, y): y.objects = [n for n in x.objects if want(n)]
    for o in y.objects: bpy.context.scene.collection.objects.link(o)
    return y.objects


def build(car, who, pose, M):
    """The beach with this car on it. Gives back what belongs to the car."""
    if car == 'buggy': beach(); return list(D.collections['HERO BUGGY'].all_objects)
    if car == 'motorcycle': beach(); before = set(D.objects); add(ART + '/motorcycle/motorcycle.blend'); D.objects['Scorchfin_Lean'].matrix_world = M @ D.objects['Scorchfin_Lean'].matrix_world; bpy.context.scene.frame_set(10)
    elif car in FIVE or car == 'shopping-cart':
        beach(); before = set(D.objects)
        if car in FIVE: made = add(ART + '/%s/%s.blend' % (car, car), lambda n: 'LOD' not in n); next(o for o in made if o.type == 'EMPTY' and not o.parent).matrix_world = M
        else:       # among the finds, without a root, and without the racks that only come with weapons
            made = add(ART + '/finds/shopping-cart.blend', lambda n: 'LOD' not in n and n in CART); root, seat = D.objects.new('Cart', None), D.objects.new('Spot_Driver', None); seat.location = (0, .10, .62)
            for o in (root, seat): bpy.context.scene.collection.objects.link(o)
            for o in [*made, seat]:
                if not o.parent: o.parent = root
            root.matrix_world = M; made.append(seat)
        for o in made: o.hide_render = False
        if who:
            with D.libraries.load(ART + '/drivers/%s/%s.blend' % (who, who)) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if n.endswith('Drive')]
            for o in y.objects: bpy.context.scene.collection.objects.link(o); o.hide_render = False
            rig = next(o for o in y.objects if o.type == 'ARMATURE'); rig.animation_data_create(); rig.animation_data.use_nla = False; rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; rig.parent = next(o for o in made if o.name.startswith('Spot_Driver')); rig.location = (0, 0, 0)
        bpy.context.scene.frame_set(9)
    elif car in TRUCKS: G = helpers(car, TRUCKS[car], ['side', '100', '8']); before = set(D.objects); G['truck'](M, who, 10, **pose)
    elif car == 'monster-truck': G = helpers(car, 'import time\nexec(open(', ['side', '100', '8']); before = set(D.objects); G['truck'](M, who or 'nana-nitro', 10, **pose)
    else:
        K = garage(car); G = helpers(car, K['stop'], ['hero', '100', '8']); before = set(D.objects); G[K['make']](M, who, 10, **(pose or K['side']))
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
    if VIEW == 'photo' and car in TURN and car not in TRUCKS: who, pose, M, _, p, t, lens = garage(car)['hero'][:7]; PHOTO[car] = (who, pose, M, p, t, lens, (1330, 145 if car in ('dragster', 'stretch-limo') else 130))
    who, pose, M, p, t, lens, wait = PHOTO[car] if VIEW == 'photo' else (None, {}, Matrix(), *(SIDE.get(car) or (None, None, 62)), None)
    obs = build(car, who, pose, M); S = bpy.context.scene; P = corners(obs); k = 1.35 if VIEW == 'photo' and car not in ('buggy', *STAGE) or car in ('monster-truck', 'lawnmower', 'dragster', 'stretch-limo', *TRUCKS) else 1
    if p is None:       # garage.py's rule for the older pictures
        lo, hi = P.min(0), P.max(0); far = max((hi[1] - lo[1]) / .84 * lens / 36, hi[2] / .82 * lens / 22.5) - lo[0] * .8; mid = (lo[1] + hi[1]) / 2; p, t = (-far, mid, .16 * far), (0, mid, far * 22.5 / lens * .37); k = 1.35 * max(1, far / 12.4)
    if t is None: c = next(o for o in D.objects if o.type == 'CAMERA' and o.name == ('view side' if VIEW == 'side' else 'view hero')); R = c.matrix_world.to_3x3().normalized(); d = -R.col[2]; t = V(p) + d * V(p).xy.length / d.xy.length
    p, t = V(p), V(t); R = look(p, t); x0, x1, y0, y1 = FREE[VIEW]
    if (car, VIEW) == ('motorcycle', 'photo'): y0 = 215       # a little smaller than it could be, so the buggy's roof fits into the picture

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
    if VIEW == 'photo' and car in STAGE: D.objects['Palms'].scale.x, D.objects['Islets'].location.x, D.objects['Islets'].scale.x = STAGE[car]
    if VIEW == 'side':
        os.makedirs(OUT, exist_ok=True); f = OUT + '/points.json'; A = json.load(open(f)) if os.path.exists(f) else {}; A[car] = {**dict(zip(('armor', 'engine', 'suspension', 'tire'), POINTS.get(car, ()))), 'car': box}; open(f, 'w', newline='\n').write('{\n' + ',\n'.join(' %s: %s' % (json.dumps(n), json.dumps(A[n])) for n in sorted(A)) + '\n}\n')
    elif wait:
        hb = D.collections['HERO BUGGY']; away = (t - q); away.z = 0; away.normalize(); right = V((-away.y, away.x, 0)) * -1; e = D.objects.new('buggy', None); S.collection.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = hb; hb.hide_render = False
        if len(wait) == 3: e.matrix_world = T(right * wait[0] + away * wait[1]) @ RZ(wait[2])
        else:
            f = lens / 36 * W; far = f / wait[1]; x = (wait[0] - dx - W / 2) / wait[1]; ahead = -r.col[2]; y = (ahead.z * far + q.z) / -r.col[1].z      # so far ahead, so far to the side, and down to the sand
            e.matrix_world = T(q + ahead * far + r.col[0] * x + r.col[1] * y) @ RZ(TURN.get(car, 0))
        if car in ('lawnmower', 'motorcycle'): D.objects['Beach pennant'].hide_render = True       # the picture's edge would cut the flag off
        for x in list(S.collection.children):
            if x == hb: S.collection.children.unlink(x)
    if not PCT: return
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 5; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.cycles.texture_limit_render = '2048'; S.render.use_motion_blur = False
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, PCT; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGB'; S.render.image_settings.compression = 90
    for n in dir(S.render):
        if n.startswith('use_stamp'): setattr(S.render, n, False)       # no private folder paths in the pictures
    S.render.filepath = '%s/%s-%s.png' % (OUT, VIEW, car); bpy.ops.render.render(write_still=True); print('RESULT picture', car, VIEW, flush=True)


shoot(CARS_[0])
