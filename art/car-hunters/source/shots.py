"""Pictures: shots.py -- desert|dam [percent] [samples]      the goose on its map, beside a finished surfer of that crowd, with a pack behind it out to 62 metres
shots.py -- close desert|dam [percent] [samples]      the goose and its gear on a plain background
Map and crowd come from the other folders, which are only read. DAM=path names the finished dam map, DEV=CPU leaves the graphics card alone. The PNG goes to work. At 100 percent there is also a JPG under 400 KB in renders."""
import os, sys; OWN = os.path.dirname(os.path.abspath(__file__)); OURS = os.path.dirname(OWN); ART = os.path.dirname(OURS); a = sys.argv[sys.argv.index('--') + 1:]; close = a[0] == 'close'; a = a[close:]; PLACE = a[0]; PCT = int(a[1]) if len(a) > 1 else 40; SPP = int(a[2]) if len(a) > 2 else 12; DEST = OURS + '/work/'
[os.makedirs(OURS + d, exist_ok=True) for d in ('/work', '/renders')]; sys.path.insert(0, OWN); from view import goose; mine = {k: globals()[k] for k in ('OURS', 'ART', 'PCT', 'SPP', 'DEST', 'PLACE')}


def small(name):
    if PCT < 100: return
    S = bpy.context.scene; s = S.render.image_settings; s.file_format = 'JPEG'; i = bpy.data.images.load(DEST + name + '.png'); v = S.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; out = OURS + '/renders/' + name + '.jpg'
    for q in range(94, 40, -4):
        s.quality = q; i.save_render(out)
        if os.path.getsize(out) < 395000: break
    print('JPG', name, q, os.path.getsize(out) // 1000, 'KB', flush=True)


if close:      # name, clip, frame, camera turn and height in degrees, middle, width in metres, picture size
    sys.path.insert(0, os.path.join(ART, 'surfers', 'crowd', 'source')); from stage import *
    BOTH = [('', 'Run', 5, 32, 8, (0, -.7, 1.65), 5.6, (1600, 1300)), ('-back', 'Run', 12, 148, 12, (0, -.5, 1.6), 5.6, (1600, 1300)), ('-knight', 'Run', 1, 14, 4, (0, .1, 2.30 if PLACE == 'desert' else 2.12), 1.75 if PLACE == 'desert' else 1.45, (1400, 1400))]
    VIEWS = BOTH + dict(desert=[('-humps', 'Run', 1, 72, 24, (0, .3, 1.75), 2.9, (1600, 1200)), ('-snake', 'Run', 1, -38, 12, (-.38, -2.55, 1.95), 1.35, (1400, 1200)), ('-egg', 'Wipeout', 60, 150, 16, 'egg', 1.3, (1400, 1200))],
        dam=[('-doormat', 'Run', 1, 78, 24, (0, .3, 1.60), 2.9, (1600, 1200)), ('-carpet', 'Run', 1, -30, 10, (-.38, -2.4, 1.95), 1.6, (1400, 1200)), ('-boots', 'Run', 1, 40, 14, (0, -.25, .35), 1.9, (1600, 1200)), ('-wreath', 'Run', 1, 30, 4, (0, -.85, 1.25), 1.9, (1400, 1400)), ('-egg', 'Wipeout', 60, 100, 16, 'egg', 1.3, (1400, 1200))])[PLACE]
    bpy.ops.wm.read_factory_settings(use_empty=True); sun = plain(); S = bpy.context.scene; S.render.fps = 30; gpu(S, SPP); S.cycles.denoiser = 'OPENIMAGEDENOISE'
    if os.getenv('DEV') == 'CPU': S.cycles.device = 'CPU'
    warm = PLACE == 'desert'; bpy.data.materials['sand'].node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.60, .44, .30, 1) if warm else (.34, .44, .46, 1); fl = bpy.data.objects['fl']; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); cam.data.lens = 85
    w_ = bpy.data.worlds['W'].node_tree; back = w_.nodes['Background']; far_ = w_.nodes.new('ShaderNodeBackground'); far_.inputs[0].default_value = (.62, .52, .42, 1) if warm else (.42, .52, .54, 1); far_.inputs[1].default_value = .95; mix = w_.nodes.new('ShaderNodeMixShader'); w_.links.new(w_.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'], mix.inputs[0]); w_.links.new(back.outputs[0], mix.inputs[1]); w_.links.new(far_.outputs[0], mix.inputs[2]); w_.links.new(mix.outputs[0], next(q for q in w_.nodes if q.type == 'OUTPUT_WORLD').inputs[0])
    only = os.getenv('ONLY')
    for tag, clip, f, turn, high, mid, wide, size in VIEWS:
        if only and tag != only: continue
        me = goose(PLACE, clip, f); o = put(me, (0, 0, 0))
        if mid == 'egg':
            import view; arm = view.CREW[next(k for k in view.CREW if k[1] == 0)][1]; mid = arm.matrix_world @ (arm.pose.bones['egg'].matrix @ arm.data.bones['egg'].matrix_local.inverted() @ V((0, .45, 1.02)))
        fl.location.z = 0 if clip == 'Wipeout' else min(v.co.z for v in me.vertices); w, h = radians(turn), radians(high); d = V((sin(w) * cos(h), -cos(w) * cos(h), sin(h))); cam.location = V(mid) + d * wide / (36 / 85); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = .02; sun.rotation_euler = (.75, .1, w - .45); S.camera = cam
        shoot(DEST + 'car-hunter-' + PLACE + tag + '.png', tuple(q * PCT // 100 for q in size)); o.hide_render = True
    [small('car-hunter-' + PLACE + v[0]) for v in VIEWS if not only or v[0] == only]; sys.exit()
CROWD = os.path.join(ART, 'surfers', 'crowd-' + PLACE, 'source'); sys.path.insert(0, CROWD); t = open(os.path.join(CROWD, 'shots.py'), encoding='utf8').read(); NAME = 'lineup'; AT = dict(desert=[-152, 66, 4], dam=[-126, 30, -76])[PLACE]; import random
end = "if NAME == 'lineup'" if PLACE == 'desert' else "if NAME in ('lineup'"; exec(compile(t[t.index('from %s_stage' % PLACE):t.index('a = sys.argv')] + t[t.index('bpy.ops.wm.open_mainfile'):t.index(end)], 'crowd shots', 'exec')); globals().update(mine); face = q0 - pi / 2
if PLACE == 'dam': S.view_settings.exposure -= .3
if PLACE == 'dam': [setattr(o, 'hide_render', True) for o in S.objects if o.name.startswith(('Lake • jade preview', 'Ultimate wave'))]
low = ground(16, 0).z; cam = V((x0, y0, low + 2.0))
for k, f, l, turn in (('kip', 15.2, 4.1, -.12), ('luna', 16.4, 5.9, -.16)): put(frozen(k, 0, 'Run', 4 if k == 'kip' else 12), ground(f, l), face - turn)
put(goose(PLACE, 'Run', 5), ground(15.0, -.8), face - .50)
for i, (f, l) in enumerate(((25, 7.2), (28, -1.6), (33, 5.2), (36, -8), (39, .4), (44, 8.6), (46, -4.6), (50, 3.6), (54, -9.6), (56, -1.4), (60, 8), (62, 3))): w = ground(f, l); d = (w - cam).length; put(goose(PLACE, 'Run', 1 + (i * 5) % 12, sum(d > s for s in (18, 32, 45))), w, face + .05 * (-1) ** i)
final(DEST + 'pack-' + PLACE + '.png', cam, V((x0, y0, low + 1.75)) + F * 16 + L * .8, 44, (1600, 860)); small('pack-' + PLACE)
