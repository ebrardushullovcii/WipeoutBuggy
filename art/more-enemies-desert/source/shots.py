"""Pictures. blender -b -P shots.py -- driver|chase|lineup|coast [percent] [samples]      on Redwater, with the desert crowd and the buggy
blender -b -P shots.py -- close small|kite|carrier|breaker [percent] [samples]      one enemy and its gear on a plain background
Map, buggy, driver and crowd come from the other folders, which are only read. The PNG goes to work. At 100 percent there is also a JPG under 400 KB in renders."""
import os, sys, random; HERE = os.path.dirname(os.path.abspath(__file__)); OURS = os.path.dirname(HERE); ART = os.path.dirname(OURS); a = sys.argv[sys.argv.index('--') + 1:]; NAME = a.pop(0); which = a.pop(0) if NAME == 'close' else ''; PCT = int(a[0]) if a else 40; SPP = int(a[1]) if len(a) > 1 else 12; DEST = OURS + '/work/'; os.makedirs(DEST, exist_ok=True)
CROWD = os.path.join(ART, 'surfers', 'crowd-desert', 'source'); FILES = dict(small='small-surfer', kite='kite-surfer', carrier='crowd-carrier', breaker='tower-breaker')
if NAME == 'close': sys.path.insert(0, os.path.join(ART, 'surfers', 'crowd', 'source')); from stage import *
else:
    t = open(os.path.join(CROWD, 'shots.py'), encoding='utf8').read(); g = globals(); keep = {k: g[k] for k in ('PCT', 'SPP', 'DEST', 'NAME')}; AT = [-152, 66, 4] if NAME in ('lineup', 'coast') else [-176, -102, 0]; sys.path.insert(0, CROWD)
    one = t[t.index('from desert_stage'):t.index('a = sys.argv')] + t[t.index('bpy.ops.wm.open_mainfile'):t.index("if NAME == 'lineup'")]; two = t[t.index("    with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy'"):t.index('    cam = car.matrix_world')]
    exec(compile(one, 'crowd shots', 'exec')); g.update(keep)



def small(name):
    if PCT < 100: return
    s = bpy.context.scene.render.image_settings; s.file_format = 'JPEG'; i = bpy.data.images.load(DEST + name + '.png'); v = bpy.context.scene.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; out = os.path.join(OURS, 'renders', name + '.jpg')
    for q in range(94, 40, -4):
        s.quality = q; i.save_render(out)
        if os.path.getsize(out) < 395000: break
    print('JPG', name, q, os.path.getsize(out) // 1000, 'KB')


ENEMY = {}
def enemy(k, coast=False):
    """Skeleton, clips and meshes of one kind, hidden."""
    if (k, coast) not in ENEMY:
        n = FILES[k]; p = os.path.join(OURS, n + '-desert.blend') if not coast else os.path.join(ART, 'surfers', 'animated', n + '.blend') if k == 'breaker' else os.path.join(ART, 'more-enemies', n + '.blend')
        with bpy.data.libraries.load(p) as (x, y): y.objects = [o for o in x.objects if o == n or '_LOD' in o]; names = list(x.actions); y.actions = x.actions; looks = [m for m in x.materials if m[-2:] in ('-b', '-c')]; y.materials = looks[:]
        arm = next(o for o in y.objects if o.type == 'ARMATURE'); O = {int(o.name.split('_LOD')[1][0]): o for o in y.objects if o.type == 'MESH'}
        for o in y.objects: bpy.context.scene.collection.objects.link(o); o.hide_set(False); o.hide_render = True
        ENEMY[k, coast] = arm, O, dict(zip(names, y.actions)), {m[-1]: q for m, q in zip(looks, y.materials)}
    return ENEMY[k, coast]
STILL = {}
def still(k, clip, f, lod=0, look='', coast=False):
    """One frame of a clip as a plain mesh."""
    if (k, clip, f, lod, look, coast) not in STILL:
        arm, O, A, M = enemy(k, coast); ad = arm.animation_data_create()
        if len(ad.nla_tracks):
            ad.action = None
            for q in ad.nla_tracks: q.mute = q.name != clip
        else: ad.action = A[clip]; ad.action_slot = A[clip].slots[0]
        for b in arm.pose.bones: b.matrix_basis.identity()
        arm.update_tag(); bpy.context.scene.frame_set(f); bpy.context.view_layer.update(); me = freeze(O[lod])
        if look: me.materials.clear(); me.materials.append(M[look])
        STILL[k, clip, f, lod, look, coast] = me
    return STILL[k, clip, f, lod, look, coast]


if NAME == 'close':
    # name, clip, frame, camera turn and height in degrees, middle, width in metres
    VIEWS = dict(small=[('', 'Run', 3, 25, 8, (0, 0, .78), 1.75), ('-back', 'Run', 3, 150, 14, (0, 0, .78), 1.75), ('-lolly', 'Run', 3, 32, 52, (.0, 0, 1.2), 1.6), ('-face', 'Run', 1, 12, 2, (0, -.1, .84), .80), ('-looks', '', 0, 0, 0, 0, 0)],
        kite=[('', 'Fly', 1, 28, 4, (0, .3, 2.35), 6.0), ('-vulture', 'Fly', 1, 14, -8, (0, -.1, 4.0), 2.6), ('-below', 'Fly', 1, 0, -38, (0, .4, 3.3), 6.4), ('-surfer', 'Fly', 1, 30, 14, (0, 0, .95), 2.3), ('-plate', 'Fly', 1, 35, 48, (0, -.3, .1), 1.6)],
        carrier=[('', 'Shuffle', 1, 22, 6, (0, 0, 2.0), 4.5), ('-back', 'Shuffle', 1, 155, 10, (0, 0, 2.0), 4.5), ('-hat', 'Shuffle', 1, 18, 8, (0, -.3, 3.35), 1.75), ('-flowers', 'Shuffle', 1, 62, 12, (.8, 0, 2.3), 2.0)],
        breaker=[('', 'Idle', 1, 22, 6, (0, 0, 1.4), 4.0), ('-back', 'Idle', 1, 160, 10, (0, 0, 1.4), 4.0), ('-apron', 'Idle', 1, 8, 4, (0, -.3, 1.25), 1.7), ('-egg', 'Idle', 1, 20, 24, (0, -.2, 2.35), 1.35), ('-mitt', 'Idle', 1, 48, 10, None, 1.5)])[which]
    bpy.ops.wm.read_factory_settings(use_empty=True); sun = plain(); S = bpy.context.scene; S.render.fps = 30; gpu(S, SPP); S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.render.use_persistent_data = True; bpy.data.materials['sand'].node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.60, .44, .30, 1); fl = bpy.data.objects['fl']; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 85
    wall = bpy.data.worlds['W'].node_tree; back = wall.nodes['Background']; far_ = wall.nodes.new('ShaderNodeBackground'); far_.inputs[0].default_value = (.62, .52, .42, 1); far_.inputs[1].default_value = .95; mix = wall.nodes.new('ShaderNodeMixShader'); wall.links.new(wall.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'], mix.inputs[0]); wall.links.new(back.outputs[0], mix.inputs[1]); wall.links.new(far_.outputs[0], mix.inputs[2]); wall.links.new(mix.outputs[0], next(q for q in wall.nodes if q.type == 'OUTPUT_WORLD').inputs[0])
    for tag, clip, f, turn, high, mid, wide in VIEWS:
        if tag == '-looks': L = [put(still(which, 'Run', q, 0, l), ((i - 1) * 1.5, 0, 0), .12 * (1 - i)) for i, (l, q) in enumerate((('', 3), ('b', 5), ('c', 3)))]; turn, high, mid, wide = 0, 6, (0, 0, .80), 4.4; size = (1800, 800)
        else: L = [put(still(which, clip, f), (0, 0, 0))]; size = (1400, 1400)
        if mid is None: arm = enemy(which)[0]; mid = arm.matrix_world @ arm.pose.bones['hand.L'].center + V((0, 0, -.06))
        fl.location.z = min(v.co.z for q in L for v in q.data.vertices) - (60 if high < 0 else 0); w, h = radians(turn), radians(high); d = V((sin(w) * cos(h), -cos(w) * cos(h), sin(h))); far = wide / (36 / 85); cam.location = V(mid) + d * far; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = .02; sun.rotation_euler = (.75, .1, w - .45); S.camera = cam
        shoot(DEST + FILES[which] + tag + '.png', tuple(q * PCT // 100 for q in size)); [setattr(q, 'hide_render', True) for q in L]
    [small(FILES[which] + v[0]) for v in VIEWS]
elif NAME in ('lineup', 'coast'):      # ours beside finished models. coast: the same places and camera with the coast's four
    c = NAME == 'coast'; row = [('small', 'Run', 3, -7.0, 0, .10, '', 0), ('small', 'Run', 7, -5.75, .5, .06, '' if c else 'b', 0), ('kip', 'Idle', 1, -4.55, 0, .05, '', 0), ('breaker', 'Idle', 1, -1.95, .2, .02, '', 0), ('carrier', 'Shuffle', 1, 1.55, .5, -.04, '', 0), ('kite', 'Fly', 1, 5.0, 2.2, -.10, '', 2.35)]
    exec(compile('if 1:\n' + two.replace('(x0, y0, sum(h) / 4)', '(*ground(16.6, -7.3).xy, sum(h) / 4)').replace('((1.05, 1), (1.05, -1), (-1.05, 1), (-1.05, -1))', '((15.55, -8.3), (15.55, -6.3), (17.65, -8.3), (17.65, -6.3))').replace('Matrix.Rotation(q0 + pi / 2', "Matrix.Rotation(q0 - pi / 2 - .22"), 'crowd shots', 'exec')); face = q0 - pi / 2
    for k, clip, f, x, back_, turn, look, up in row:
        w = ground(16 + back_, -x); w.z += up; put(frozen('kip', 0, clip, f) if k == 'kip' else still(k, clip, f, 0, look, c), w, face - turn)
    b = at(16, 0).z; e = V((x0, y0, b + 1.9)); final(DEST + NAME + '.png', e, V((x0, y0, b + 2.72)) + F * 16 - L * .55, 34, (1600, 860)); small(NAME)
else:
    exec(compile('if 1:\n' + two, 'crowd shots', 'exec')); cam = car.matrix_world @ (eye if NAME == 'driver' else V((.5, 7.4, 3.7))); r = random.Random(5)
    big = [('breaker', 'Run', 8, 8.6, 2.5), ('carrier', 'Shuffle', 5, 11.5, -3.6), ('breaker', 'Run', 15, 23, -4.6), ('carrier', 'Shuffle', 12, 27, 4.0), ('kite', 'Fly', 1, 19, 5.2), ('kite', 'Fly', 19, 25, -6.5), ('kite', 'Fly', 28, 40, 2.5), ('breaker', 'Run', 3, 40, 5.4), ('carrier', 'Shuffle', 9, 43, -5.2)]; taken = [(l, f, 1.7) for k, _, _, f, l in big if k != 'kite']
    def spot(room, near, far):
        for _ in range(400):
            l, f = r.gauss(0, 3.2), r.uniform(near, far)
            if abs(l) < 7.8 and all((l - m) ** 2 + ((f - n) * .8) ** 2 > (room + q) ** 2 / 2.2 for m, n, q in taken): taken.append((l, f, room)); return l, f
    def lod(d, steps): return sum(d > s for s in steps)
    for k, clip, ph, f, l in big:
        w = ground(f, l); d = (w - cam).length; w.z += 3.0 if k == 'kite' else 0; put(still(k, clip, ph, lod(d, (12, 30, 60)) if k == 'breaker' else lod(d, (18, 45))), w, face + r.uniform(-.1, .1))
    n = 0
    for i in range(26):
        p = spot(.75, 5.2 if i < 5 else 9, 11 if i < 5 else 44)
        if p: w = ground(p[1], p[0]); d = (w - cam).length; put(still('small', 'Run', r.randint(1, 10), lod(d, (15, 40)), ('', 'b', 'c')[i % 3]), w, face + r.uniform(-.15, .15)); n += 1
    m = 0
    for i in range(48):
        p = spot(1.05, 7.5, 46)
        if p: w = ground(p[1], p[0]); d = (w - cam).length; put(frozen(LOOKS[i % 6], lod(d, (12, 30, 60)), 'Run', 1 + r.randint(0, 17)), w, face + r.uniform(-.12, .12)); m += 1
    print('ON SCREEN', len(big), n, m); final(DEST + NAME + '.png', cam, ground(16, 0) + V((0, 0, 1.4 if NAME == 'driver' else .3)), 21 if NAME == 'driver' else 27, (1600, 900)); small(NAME)
