"""Large pictures of one figure and its gear on a plain background: close.py -- rubber|leader|tough [percent] [samples]      ONLY=<name> in the environment renders one of them
The PNG goes to work. At 100 percent there is also a JPG under 400 KB in renders. DEV=CPU leaves the graphics card alone."""
import os, sys; OWN = os.path.dirname(os.path.abspath(__file__)); OURS = os.path.dirname(OWN); a = sys.argv[sys.argv.index('--') + 1:]; WHO = a[0]; PCT = int(a[1]) if len(a) > 1 else 40; SPP = int(a[2]) if len(a) > 2 else 12; DEST = OURS + '/work/'; [os.makedirs(OURS + d, exist_ok=True) for d in ('/work', '/renders')]
CAST = open(os.path.join(OWN, 'cast.py'), encoding='utf8').read().replace('ROOT', 'OURS'); HOME = os.path.dirname(OURS); sys.path.insert(0, os.path.join(HOME, 'surfers', 'crowd', 'source')); from stage import *; ART = HOME; exec(compile(CAST, 'cast', 'exec'))
# name: figures as (who, clip, frame, metres to the side, turn), camera turn and height in degrees, middle, width in metres, picture size
R, L, M = 'Rubber_Run', 'Leader_March', 'Leader_Command'
VIEWS = dict(
    rubber={'rubber-surfer': ([('rubber', R, 8, 0, 0)], 24, 6, (0, -.05, 1.42), 3.3, (1400, 1500)), 'rubber-surfer-back': ([('rubber', R, 8, 0, 0)], 155, 10, (0, -.05, 1.42), 3.3, (1400, 1500)), 'rubber-surfer-dog': ([('rubber', 'Rubber_Pump', 1, 0, 0)], 30, 6, (0, -.1, 2.16), 1.75, (1400, 1600)), 'rubber-surfer-pump': ([('rubber', 'Rubber_Pump', 12, 0, 0)], 18, 12, (0, -.15, 1.35), 3.2, (1400, 1500)), 'rubber-surfer-flat': ([('rubber', 'Rubber_Deflate', 70, 0, 0)], 60, 32, (0, -.60, .3), 4.7, (1600, 1100))},
    leader={'leader': ([('leader', L, 8, 0, 0)], 26, 5, (0, .15, 1.72), 4.2, (1400, 1500)), 'leader-back': ([('leader', L, 8, 0, 0)], 158, 6, (0, .3, 1.72), 4.2, (1400, 1500)), 'leader-chandelier': ([('leader', M, 1, 0, 0)], 20, 8, (0, -.1, 1.85), 1.6, (1400, 1300)), 'leader-hand': ([('leader', M, 1, 0, 0)], 4, 2, (-.42, -.3, 1.98), 1.25, (1400, 1300)), 'leader-beaten': ([('leader', 'Leader_Beaten', 50, 0, 0)], -30, 32, (.45, -.55, .3), 4.6, (1600, 1100))},
    tough={'tough-both-steps': ([('kip+1', 'Run', 6, -1.05, .1), ('luna+2', 'Run', 12, 1.0, 0)], 14, 6, (0, 0, 1.5), 4.6, (1800, 1400)), 'tough-back': ([('kip+1', 'Run', 6, 1.05, 0), ('luna+2', 'Run', 12, -1.0, 0)], 166, 10, (0, 0, 1.5), 4.6, (1800, 1400)), 'tough-face': ([('finn+2', 'Idle', 6, 0, 0)], 16, 5, (0, -.1, 1.62), 1.7, (1400, 1300)), 'tough-duster': ([('kip+1', 'Idle', 6, 0, 0)], 24, 8, (.13, .4, 2.35), 1.7, (1400, 1300)), 'tough-books': ([('bo+2', 'Idle', 6, 0, 0)], 14, 10, (0, -.1, .42), 1.25, (1400, 1000)), 'tough-looks': ([(k + '+2', 'Idle', 6, (i - 2.5) * 1.75, -(i - 2.5) * .05) for i, k in enumerate(('kip', 'coco', 'finn', 'luna', 'bo', 'june'))], 0, 5, (.12, 0, 1.45), 11.4, (2000, 700))})[WHO]
bpy.ops.wm.read_factory_settings(use_empty=True); sun = plain(); S = bpy.context.scene; S.render.fps = 30; gpu(S, SPP); S.cycles.denoiser = 'OPENIMAGEDENOISE'
if os.getenv('DEV') == 'CPU': S.cycles.device = 'CPU'
bpy.data.materials['sand'].node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.34, .44, .46, 1); fl = bpy.data.objects['fl']; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); cam.data.lens = 85; cam.data.clip_start = .02; S.camera = cam
w_ = bpy.data.worlds['W'].node_tree; back = w_.nodes['Background']; far_ = w_.nodes.new('ShaderNodeBackground'); far_.inputs[0].default_value = (.42, .52, .54, 1); far_.inputs[1].default_value = .95; mix = w_.nodes.new('ShaderNodeMixShader'); w_.links.new(w_.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'], mix.inputs[0]); w_.links.new(back.outputs[0], mix.inputs[1]); w_.links.new(far_.outputs[0], mix.inputs[2]); w_.links.new(mix.outputs[0], next(q for q in w_.nodes if q.type == 'OUTPUT_WORLD').inputs[0])
for name, (who, turn, high, mid, wide, size) in VIEWS.items():
    if os.getenv('ONLY', name) != name: continue
    O = [put(m, (x, 0, 0), ang) for k, clip, f, x, ang in who for m in figure(k, clip, f)]; fl.location.z = max(-.12, min(v.co.z for o in O for v in o.data.vertices)); w, h = radians(turn), radians(high); d = V((sin(w) * cos(h), -cos(w) * cos(h), sin(h))); size = tuple(q * PCT // 100 for q in size)
    cam.data.sensor_fit = 'HORIZONTAL'; cam.location = V(mid) + d * wide / (36 / 85); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sun.rotation_euler = (.75, .1, w - .45); shoot(DEST + name + '.png', size)
    for o in O: o.hide_render = True
if PCT >= 100:
    s = S.render.image_settings; s.file_format = 'JPEG'; v = S.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0
    for name in VIEWS:
        if os.getenv('ONLY', name) != name: continue
        i = bpy.data.images.load(DEST + name + '.png'); out = OURS + '/renders/' + name + '.jpg'
        for q in range(94, 40, -4):
            s.quality = q; i.save_render(out)
            if os.path.getsize(out) < 395000: break
        print('JPG', name, q, os.path.getsize(out) // 1000, 'KB')
