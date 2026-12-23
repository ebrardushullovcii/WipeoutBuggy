"""Large pictures of him on a plain background: close.py -- <name|all> [percent] [samples]      close.py -- list shows the names, close.py -- icon draws what finish_icon.py needs
The PNG goes to work. At 100 percent there is also a JPG under 400 KB in renders. Reads only the finished files."""
import os, sys, random; OWN = os.path.dirname(os.path.abspath(__file__)); OURS = os.path.dirname(OWN); HOME = os.path.dirname(OURS); sys.dont_write_bytecode = True
a = sys.argv[sys.argv.index('--') + 1:]; WHAT = a[0]; PCT = int(a[1]) if len(a) > 1 else 40; SPP = int(a[2]) if len(a) > 2 else 24; DEST = OURS + '/work/'; [os.makedirs(OURS + d, exist_ok=True) for d in ('/work', '/renders')]
sys.path.insert(0, os.path.join(HOME, 'surfers', 'crowd', 'source')); from stage import *; ART = HOME; exec(open(os.path.join(OWN, 'cast.py'), encoding='utf8').read())
R, C, D_, B = 'coast', 'Tire_Roll', 'desert', 'dam'
# name: figures as (who, map, clip, frame, metres to the right, turn in degrees), camera turn and height in degrees, middle, width in metres, picture size
VIEWS = {
    'tire-roller': ([('roller', R, C, 1, 0, 0)], 48, 9, (0, 0, 1.30), 3.5, (1600, 1500)),
    'tire-roller-face': ([('roller', R, C, 1, 0, 0)], 82, 3, (.36, .02, 1.64), 1.25, (1500, 1300)),
    'tire-roller-back': ([('roller', R, C, 1, 0, 0)], -122, 14, (0, 0, 1.25), 3.4, (1500, 1500)),
    'tire-roller-dizzy': ([('roller', R, 'Tire_Dizzy', 38, 0, 0)], 62, 42, (0, 0, .62), 4.1, (1600, 1300)),
    'tire-roller-up': ([('roller', R, 'Tire_Up', 44, 0, 0)], -50, 12, (-.35, 0, 1.15), 4.0, (1600, 1300)),
    'tire-roller-down': ([('roller', R, 'Tire_Down', 106, -1.3, 0)], 40, 38, (0, 0, .35), 3.6, (1600, 1200)),
    'tire-roller-thrown': ([('roller', R, 'Tire_Down', 22, 0, 0)], 62, 10, (.75, -1.15, 1.05), 5.4, (1800, 1200)),
    'desert': ([('roller', D_, C, 1, 0, 0)], 48, 9, (0, 0, 1.30), 3.5, (1600, 1500)),
    'desert-face': ([('roller', D_, C, 1, 0, 0)], 66, 5, (.36, 0, 1.62), 1.45, (1500, 1300)),
    'dam': ([('roller', B, C, 1, 0, 0)], 48, 9, (0, 0, 1.30), 3.5, (1600, 1500)),
    'dam-back': ([('roller', B, C, 1, 0, 0)], -118, 12, (0, 0, 1.25), 3.4, (1500, 1500)),
    'three-maps': ([('roller', R, C, 1, -3.0, 0), ('roller', D_, C, 1, 0, 0), ('roller', B, C, 1, 3.0, 0)], 46, 9, (0, 0, 1.25), 9.8, (2000, 960)),
    'next-to-the-others': ([('kip', R, 'Run', 6, -3.4, 0), ('rubber', R, 'Rubber_Run', 8, -1.7, 0), ('roller', R, C, 1, .55, 0), ('finn', R, 'Run', 12, 2.9, 0)], 24, 7, (-.25, 0, 1.40), 9.4, (2000, 1000)),
}
ICON = WHAT == 'icon'
if ICON: VIEWS = {'icon_tire-roller': ([('roller', R, C, 1, 0, 0)], 64, 8, (.12, 0, 1.24), 3.0, (900, 900))}; WHAT = 'all'
for q in os.getenv('TRY', '').split(';'):      # TRY=name:clip:frame:turn:height tries another view
    if q: n, c_, f_, t_, h_ = q.split(':'); VIEWS[n + '-try-' + f_ + '-' + t_] = ([(VIEWS[n][0][0][0], VIEWS[n][0][0][1], c_, int(f_), *VIEWS[n][0][0][4:])], float(t_), float(h_), *VIEWS[n][3:])
if WHAT == 'list': print(*VIEWS); sys.exit()
bpy.ops.wm.read_factory_settings(use_empty=True); sun = plain(); S = bpy.context.scene; S.render.fps = 30; gpu(S, SPP); S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.use_adaptive_sampling = True
S.view_settings.exposure = -.38
if os.getenv('DEV') == 'CPU': S.cycles.device = 'CPU'
BACK = dict(coast=(.50, .37, .22, 1), desert=(.50, .37, .22, 1), dam=(.30, .42, .46, 1)); sand = bpy.data.materials['sand'].node_tree.nodes['Principled BSDF']; fl = bpy.data.objects['fl']; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); cam.data.lens = 85; cam.data.clip_start = .02; S.camera = cam
w_ = bpy.data.worlds['W'].node_tree; back = w_.nodes['Background']; far_ = w_.nodes.new('ShaderNodeBackground'); far_.inputs[0].default_value = (.42, .56, .62, 1); far_.inputs[1].default_value = .95; mix = w_.nodes.new('ShaderNodeMixShader'); w_.links.new(w_.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'], mix.inputs[0]); w_.links.new(back.outputs[0], mix.inputs[1]); w_.links.new(far_.outputs[0], mix.inputs[2]); w_.links.new(mix.outputs[0], next(q for q in w_.nodes if q.type == 'OUTPUT_WORLD').inputs[0])
fill = bpy.data.lights.new('fill', 'AREA'); fill.energy = 150; fill.size = 5; fill.color = (.85, .93, 1); fo = bpy.data.objects.new('fill', fill); S.collection.objects.link(fo)
for name, (who, turn, high, mid, wide, size) in VIEWS.items():
    if WHAT not in ('all', name) and not (WHAT == 'try' and '-try-' in name): continue
    w, h = radians(turn), radians(high); d = V((sin(w) * cos(h), -cos(w) * cos(h), sin(h))); right = V((cos(w), sin(w), 0)); many = len(who) > 1; O = []
    for k, place, clip, f, x, ang in who:
        p = right * x if many else V((x, 0, 0)); O += [put(m, p, radians(ang)) for m in figure(k, place, clip, f)]
    sand.inputs[0].default_value = BACK[who[0][1]]; size = tuple(q * PCT // 100 for q in size)
    cam.data.sensor_fit = 'HORIZONTAL'; cam.location = V(mid) + d * wide / (36 / 85); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sun.rotation_euler = (.80, .1, w - .50); fo.location = V(mid) + d * 4 - right * -3.5 + V((0, 0, 1)); fo.rotation_euler = (V(mid) - fo.location).to_track_quat('-Z', 'Y').to_euler(); fl.hide_render = S.render.film_transparent = ICON; S.render.image_settings.color_mode = 'RGBA' if ICON else 'RGB'; shoot(DEST + name + '.png', size)
    for o in O: o.hide_render = True
    if PCT >= 100 and not ICON: jpg(name)
