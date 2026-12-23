"""Large pictures of the twins on a plain background, and the icon.  python close.py -- all|icon|<name> [percent] [samples]
The PNG goes to work. At 100 percent there is also a JPG under 400 KB in renders. The icon goes to icons."""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf8').read())
WHAT = ARGS[0]; PCT = int(ARGS[1]) if len(ARGS) > 1 else 40; SPP = int(ARGS[2]) if len(ARGS) > 2 else 16; D = bpy.data; HERE_ = os.path.dirname(SRC); DEST = HERE_ + '/work/'; [os.makedirs(HERE_ + q, exist_ok=True) for q in ('/work', '/renders', '/icons')]
sys.path.insert(0, ART + '/surfers/crowd/source')
from stage import plain, shoot, put, gpu as gpu_
FILES = {}
def figure(who, clip, f, where='coast', d=0):
    """One twin, frozen, in its own space."""
    if where not in FILES:
        with D.libraries.load(HERE_ + '/twins-%s.blend' % where) as (a, b): b.objects = [n for n in a.objects if n.startswith(('twin-', 'surfer-crowd'))]; b.actions = list(a.actions); names = list(a.actions); objects = list(b.objects)
        c = D.collections.new('cast'); bpy.context.scene.collection.children.link(c); O = dict(zip(objects, b.objects))
        for o in O.values(): c.objects.link(o); o.hide_viewport = False; o.hide_set(False); o.hide_render = True
        FILES[where] = O, dict(zip(names, b.actions))
    O, A = FILES[where]; arm = O['surfer-crowd']; a = A['%s_%s' % (clip, who[0].upper())]; k = arm.animation_data_create(); k.use_nla = False; k.action = a; k.action_slot = a.slots[0]; bpy.context.scene.frame_set(int(f)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    m = D.meshes.new_from_object(O['twin-%s_LOD%d' % (who, d)].evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); m.transform(Matrix.Translation((SIDE[who] * HALF, 0, 0))); return m
# name: pairs as (clip, frame, metres to the side, turn, map), camera turn and height in degrees, middle, width in metres, picture size
F, B_ = 'Twin_Run', 'Twin_Fight'
VIEWS = {
    'twins': ([(F, 9, 0, 0, 'coast')], 14, 5, (.12, 0, 1.30), 3.1, (1600, 1500)),
    'twins-back': ([(F, 14, 0, 0, 'coast')], 172, 9, (.05, 0, 1.30), 3.1, (1600, 1500)),
    'twins-face-tall': ([(F, 9, 0, 0, 'coast')], 34, 6, (.60, -.15, 1.86), 1.45, (1400, 1500)),
    'twins-face-short': ([(F, 9, 0, 0, 'coast')], -16, 8, (-.52, -.15, 1.72), 1.45, (1400, 1500)),
    'twins-shirt': ([(F, 9, 0, 0, 'coast')], 4, 4, (.05, -.2, .92), 1.95, (1600, 1100)),
    'twins-fight': ([(B_, 20, 0, 0, 'coast')], -8, 7, (.25, 0, 1.38), 3.5, (1600, 1500)),
    'twins-attack': ([('Twin_Attack', 21, 0, 0, 'coast')], 34, 10, (.05, -.2, 1.15), 3.6, (1600, 1400)),
    'twins-drag': ([('Twin_DragLeft', 21, 0, 0, 'coast')], 16, 9, (.12, -.1, 1.12), 3.4, (1600, 1300)),
    'twins-wake': ([('Twin_WakeRight', 38, 0, 0, 'coast')], 8, 9, (.05, -.1, 1.25), 3.6, (1600, 1400)),
    'twins-hug': ([('Twin_Down', 82, 0, 0, 'coast')], 8, 10, (.22, -.25, 1.02), 3.1, (1600, 1400)),
    'twins-desert': ([(F, 9, 0, 0, 'desert')], 14, 5, (.12, 0, 1.30), 3.1, (1600, 1500)),
    'twins-dam': ([(F, 9, 0, 0, 'dam')], 14, 5, (.12, 0, 1.42), 3.3, (1600, 1600)),
    'twins-dam-back': ([(F, 14, 0, 0, 'dam')], 172, 9, (.05, 0, 1.42), 3.3, (1600, 1600)),
}
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30
if WHAT == 'icon':
    COL = S.collection; M = [figure(w, F, 9) for w in SIDE]; S.world = D.worlds.new('w'); studio(); az, el = radians(10), radians(6)
    for m in M: m.transform(Matrix.Rotation(-az, 4, 'Z')); S.collection.objects.link(D.objects.new('v', m))
    for o in S.objects: o.hide_render = o.type == 'MESH' and o.name[:1] != 'v'
    c = D.cameras.new('c'); c.type = 'ORTHO'; o = D.objects.new('c', c); S.collection.objects.link(o); S.camera = o; o.rotation_euler = (pi / 2 - el, 0, 0); R3 = o.rotation_euler.to_matrix().transposed(); P = [R3 @ v.co for m in M for v in m.vertices]; lo, hi = ([f(p[i] for p in P) for i in range(3)] for f in (min, max)); c.ortho_scale = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.04; c.clip_end = 400; o.location = R3.transposed() @ V(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] + 20))
    gpu_(S, SPP); S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; shoot(DEST + 'icon.png', (640, 640))
    # trim, colour lift and the navy and white edge of all the other icons
    from PIL import Image, ImageFilter
    t = open(ART + '/weapons-and-items/source/finish_icons.py', encoding='utf8').read(); exec(t[t.index('def grow'):t.index('for n in N:')]); u = open(THEIRS + '/finish_icon.py', encoding='utf8').read(); u = u[u.index(" im=Image.open(R+'/work/icon_%s.png'%n)"):u.index('\nI=[')].replace("R+'/work/icon_%s.png'%n", "DEST+'icon.png'").replace("R+'/icons/'+n+'.png'", "HERE_+'/icons/get-along-twins.png'"); exec('if 1:\n' + u); print('ICON done'); sys.exit(0)
sun = plain(); gpu_(S, SPP); S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.use_adaptive_sampling = True
D.materials['sand'].node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.34, .44, .46, 1); fl = D.objects['fl']; fl.scale = (30, 30, 1); cam = D.objects.new('c', D.cameras.new('c')); S.collection.objects.link(cam); cam.data.lens = 85; cam.data.clip_start = .02; S.camera = cam
w_ = D.worlds['W'].node_tree; back = w_.nodes['Background']; far_ = w_.nodes.new('ShaderNodeBackground'); far_.inputs[0].default_value = (.42, .52, .54, 1); far_.inputs[1].default_value = .95; mix = w_.nodes.new('ShaderNodeMixShader'); w_.links.new(w_.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'], mix.inputs[0]); w_.links.new(back.outputs[0], mix.inputs[1]); w_.links.new(far_.outputs[0], mix.inputs[2]); w_.links.new(mix.outputs[0], next(q for q in w_.nodes if q.type == 'OUTPUT_WORLD').inputs[0])
todo = [n for n in VIEWS if WHAT in ('all', n)]
for name in todo:
    who, turn, high, mid, wide, size = VIEWS[name]; O = [put(figure(w, clip, f, where), (x, 0, 0), ang) for clip, f, x, ang, where in who for w in SIDE]; w, h = radians(turn), radians(high); d = V((sin(w) * cos(h), -cos(w) * cos(h), sin(h)))
    cam.data.sensor_fit = 'HORIZONTAL'; cam.location = V(mid) + d * wide / (36 / 85); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sun.rotation_euler = (.75, .1, w - .45); shoot(DEST + name + '.png', tuple(q * PCT // 100 for q in size))
    for o in O: o.hide_render = True
if PCT >= 100:
    s = S.render.image_settings; s.file_format = 'JPEG'; v = S.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0
    for name in todo:
        i = D.images.load(DEST + name + '.png'); out = HERE_ + '/renders/' + name + '.jpg'
        for q in range(94, 40, -4):
            s.quality = q; i.save_render(out)
            if os.path.getsize(out) < 395000: break
        print('JPG', name, q, os.path.getsize(out) // 1000, 'KB')
