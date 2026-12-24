"""The pictures of a car for the menus. side: from the side, for the garage. hero: next to the buggy, for the driver page. Both are 1600 x 1000, on the buggy's own beach.
icon: the sticker, with the stage and the finish of the other icons. It lands in ../<car>.png and to_screens.py puts it into the menus.
python garage.py <car> <side|hero|icon, or several with commas> [percent] [samples] [output folder]     Needs bpy 5.3.1, Pillow and NumPy, and runs on the processor.
The other cars' folders are only read: each car's own shots.py brings in the finished model, its pose and its driver."""
import sys, os, math
from math import radians
SRC = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(SRC)); sys.dont_write_bytecode = True
a = sys.argv[1:] + [''] * 5; CAR, SHOTS = a[0], a[1].split(','); PCT, SPP = int(a[2] or 100), int(a[3] or 64); OUT = os.path.abspath(a[4] or '%s/%s/renders' % (ART, CAR)); HOME = '%s/%s/source' % (ART, CAR)
import bpy
try: import openvdb
except ImportError: sys.modules['openvdb'] = type(sys)('openvdb')        # bpy from pip has none, and only building a model needs it
from mathutils import Matrix, Vector as V
T = Matrix.Translation; RZ = lambda d: Matrix.Rotation(radians(d), 4, 'Z')

# How each car is asked for, and where its shots.py stops being helpers. side: pose, nobody sits in it, because the player picks the driver. icon: pose and the direction we look from.
# left: moves the car this share of the picture to the left, so the garage's signs don't cover its face.
# hero: driver, pose, where the car and the buggy stand, then camera, target, lens, f-stop and focus. The numbers of a hero.jpg that already was on the beach are kept.
CARS = {
    'lawnmower': dict(make='mower', stop='if NAME in COAST: exec(open(ROOT', side=dict(blades=20), icon=(dict(blades=20), 34, 11), hero=('nana-nitro', dict(steer=-16, blades=20), RZ(0), T((-3.35, -.35, 0)) @ RZ(8), (4.4, -8.4, 2.6), (-1.15, 0, 1.02), 48, 8, 9.0)),
    'bumper-car': dict(make='car', stop='SHAPES = dict(', side=dict(pole=(90, 4), bell=(0, 12)), icon=({}, 38, 12), hero=('nana-nitro', dict(steer=16, pole=(60, 4), bell=(0, 18)), RZ(4), T((3.7, .9, 0)) @ RZ(-16), (-5.2, -6.6, 2.45), (.95, .1, 1.18), 45, 7, 7.4)),
    'swan-boat': dict(make='swan', stop="if BEACH:\n    car = D.collections", side=dict(tail=(6, 3), sign=4), icon=(dict(steer=-10), 38, 11), left=.125, hero=('nana-nitro', dict(steer=14, neck=((3, 0), (4, 1), (12, -2)), roll=4, tail=(8, 4), sign=6, crown=(3, 0)), RZ(0), T((4.1, -1.2, 0)) @ RZ(-14), (-7.4, -7.4, 2.7), (1.25, 0, 1.38), 44, 7, None)),
    'stretch-limo': dict(make='limo', stop='# point, direction, height', side=dict(flutter=(.6, -.4)), icon=(dict(flutter=(.6, -.4)), 40, 15), hero=('nana-nitro', dict(steer=14, flutter=(.7, -.5)), T((-.9, .4, 0)), T((2.9, -.6, 0)) @ RZ(-8), (-6.8, -8.6, 3.0), (.35, -.1, .95), 46, 8, 9.6)),
    'dragster': dict(make='car', stop='import json\nSIX', side={}, icon=(dict(steer=-14), 40, 13), hero=('nana-nitro', dict(steer=14), T((-.6, .2, 0)), T((3.3, .6, 0)) @ RZ(-12), (-7.6, -8.6, 3.0), (.55, -.3, 1.05), 46, 8, 10.2))}
K = CARS[CAR]; sys.path.insert(0, HOME)


def shoot(shot):
    # The top of the car's own shots.py, up to its first picture: it opens the beach and gives us the helpers.
    me = HOME + '/shots.py'; s = open(me, encoding='utf8').read(); assert K['stop'] in s, 'shots.py of %s has changed' % CAR; G = {'__name__': 'shots', '__file__': me}; av = sys.argv
    sys.argv = [me] + (['--'] if "index('--')" in s else []) + ['hero', '100', '8']; exec(compile(s[:s.index(K['stop'])], me, 'exec'), G); sys.argv = av
    if 'S' not in G:
        bpy.ops.wm.open_mainfile(filepath=ART + '/hero-buggy/buggy.blend', load_ui=False); G['S'] = bpy.context.scene; G['ACT'] = bpy.data.collections.new('Shot'); G['S'].collection.children.link(G['ACT'])
    S, ACT, D = G['S'], G['ACT'], bpy.data; hb = D.collections['HERO BUGGY']; stage = D.objects['Shoreline • turntable']; os.makedirs(OUT, exist_ok=True)

    def camera(p, t, lens, fstop, focus=None, k=1.35):
        c = D.cameras.new('shot'); o = D.objects.new('shot', c); ACT.objects.link(o); S.camera = o; o.location = p; o.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; c.clip_end = 3000; c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (V(t) - V(p)).length
        stage.rotation_euler.z = math.atan2(p[0], -p[1]); stage.scale = (k,) * 3

    hb.hide_render = shot != 'hero'; before = set(D.objects)
    if shot == 'icon':
        pose, az, el = K['icon']; G[K['make']](Matrix(), None, 10, **pose); D.batch_remove(list(before)); bpy.context.view_layer.update(); obs = [o for o in D.objects if o.type == 'MESH' and not o.hide_render]; I = {'__file__': SRC + '/common.py', '__name__': 'common'}
        exec(compile(open(SRC + '/common.py', encoding='utf8').read(), 'common.py', 'exec'), I); S.world = None; I['stage'](); S.render.threads_mode = 'AUTO'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.denoiser = 'OPENIMAGEDENOISE'; I['OUT'] = os.path.join(bpy.app.tempdir, 'icon'); I['snap'](CAR, I['view'](az, el), I['points'](obs))
        sys.path.insert(0, SRC); from finish import finish; from PIL import Image; to = '%s/%s.png' % (OUT if a[4] else os.path.dirname(SRC), CAR); os.makedirs(os.path.dirname(to), exist_ok=True); finish(Image.open('%s/%s.png' % (I['OUT'], CAR)).convert('RGBA')).save(to, optimize=True); print('RESULT picture', CAR, shot, flush=True); return
    if shot == 'hero':
        who, pose, M, B, p, t, lens, f, focus = K['hero']; G[K['make']](M, who, 10, **pose); e = D.objects.new('buggy', None); ACT.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = hb; e.matrix_world = B
        for c in S.collection.children:
            if c == hb: S.collection.children.unlink(c)
        camera(p, t, lens, f, focus)
    else:
        # The nose points right, like on the other garage pictures. The car fills five sixths of the width or four fifths of the height, and stands on the same line.
        G[K['make']](Matrix(), None, 10, **K['side']); bpy.context.view_layer.update(); P = [o.matrix_world @ V(q) for o in set(D.objects) - before if o.type == 'MESH' and not o.hide_render for q in o.bound_box]
        lo, hi = [V([f(q[i] for q in P) for i in range(3)]) for f in (min, max)]; lens = 62; far = max((hi.y - lo.y) / .84 * lens / 36, hi.z / .82 * lens / 22.5) - lo.x * .8; tall = far * 22.5 / lens
        print('RESULT size', CAR, [round(q, 2) for q in (*lo, *hi)], 'from', round(far, 1)); mid = (lo.y + hi.y) / 2 - K.get('left', 0) * far * 36 / lens
        camera((-far, mid, .16 * far), (0, mid, tall * .37), lens, 8, k=1.35 * max(1, far / 12.4))
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 5; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.cycles.texture_limit_render = '2048'
    S.render.resolution_x, S.render.resolution_y = 1600, 1000; S.render.resolution_percentage = PCT; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGB'; S.render.image_settings.compression = 90; S.render.use_persistent_data = False
    for q in dir(S.render):
        if q.startswith('use_stamp'): setattr(S.render, q, False)        # no private folder paths in the pictures
    S.render.filepath = '%s/%s.png' % (OUT, shot); bpy.ops.render.render(write_still=True); print('RESULT picture', CAR, shot, flush=True)


for shot in SHOTS: shoot(shot)
