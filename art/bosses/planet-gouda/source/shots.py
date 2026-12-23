"""Stills on the moon. python shots.py face|belly|damage|moves|ending|tiny|back|props|ring|lineup|car [percent] [samples]
100 percent goes to renders as JPG, everything smaller to work. lineup and car borrow the buggy, a surfer, Tiny and King Kelvin and never change them."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from base import *
from PIL import Image, ImageDraw, ImageFont
SHOT = ARGS[0]; PCT = int(ARGS[1]) if len(ARGS) > 1 else 40; SPP = int(ARGS[2]) if len(ARGS) > 2 else 16; BIG = SHOT in ('lineup', 'car'); D = bpy.data; T0 = time.time(); TILT = radians(25)
if BIG:      # helpers of the first two bosses, run with the processor
    sys.argv = ['x', '--', 'lineup', str(PCT), str(SPP), 'work']; t = open(os.path.join(BOSS, 'shots.py'), encoding='utf8').read(); t = t[:t.index("exec(open(os.path.join(ROOT, 'source', 'scenes.py'))")]; t = t.replace("sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n", '', 1).replace('ROOT', 'BOSSES').replace('import anim\n', "import anim\ngpu = cpu\nBOSSES = os.path.dirname(BOSS)\n", 1); sys.path.insert(0, BOSS); KEEP = ROOT; HERO = cpu
    exec(compile(t, 'boss shots', 'exec')); S = bpy.context.scene
    for o in list(S.objects):
        if o.name not in act.objects and o.name not in D.collections['HERO BUGGY'].all_objects: D.objects.remove(o)
else:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(KEEP if BIG else ROOT, 'planet-gouda.blend' if SHOT != 'props' else 'gouda-props.blend')); S = bpy.context.scene
cpu(S, SPP); S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 4; S.cycles.use_adaptive_sampling = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = .55; S.render.film_transparent = False; S.use_nodes = False


def flat(name, c, rough=.9, em=0):
    m = D.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = rgb(c); p.inputs['Roughness'].default_value = rough
    if em: p.inputs['Emission Color'].default_value = rgb(c); p.inputs['Emission Strength'].default_value = em
    return m
def link(o): S.collection.objects.link(o); return o
def height(x, y):
    """Soft dunes with craters, flat where the actors stand."""
    d = max(0, min(1, (math.hypot(x, y * .8) - 26) / 60)); z = d * (3.2 * sin(x * .043 + 1) * cos(y * .037) + 2.2 * sin(x * .09 + y * .06)) + d * d * 9
    for cx, cy, r in CR:
        k = math.hypot(x - cx, y - cy) / r
        if k < 1.6: z += r * .22 * ((k * k - 1) if k < 1 else .0) + r * .13 * math.exp(-((k - 1) / .22) ** 2)
    return z
CR = [(-24, -9, 3.6), (27, 11, 6), (-34, 26, 9), (12, 34, 7), (46, 40, 14), (-62, 52, 16), (9, -20.5, 1.6), (-13, -19, 1.2), (19, -12, 2.0), (-4, 62, 12), (70, 20, 11), (-15, 21, 3)]
def moon(sun=(-.62, -.62, .72), earth=(64, 190, 78)):
    w = S.world = D.worlds.new('moon'); w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.012, .014, .030, 1); b.inputs[1].default_value = 1
    n = 220; m = Mesh(); a = [math.copysign(abs(t) ** 1.9, t) * 260 for t in np.linspace(-1, 1, n)]; m.v = [V((x, y + 20, height(x, y + 20))) for y in a for x in a]; g = flat('cheese dust', 'c99a3c', .92); [m.face((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i), g) for j in range(n - 1) for i in range(n - 1)]; m.build('Ground')
    nt = g.node_tree; q = nt.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = .22; q.inputs['Detail'].default_value = 6; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = rgb('b07d28'); r.color_ramp.elements[1].color = rgb('e3bb62'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68; nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], q.inputs[0]); nt.links.new(q.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes['Principled BSDF'].inputs[0]); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .35; bu.inputs['Distance'].default_value = .5; q2 = nt.nodes.new('ShaderNodeTexNoise'); q2.inputs['Scale'].default_value = 1.3; q2.inputs['Detail'].default_value = 8; ge = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(ge.outputs['Position'], q2.inputs[0]); nt.links.new(q2.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
    R_ = random.Random(3); m = Mesh(); star = flat('star', 'fff6dc', .5, 5); peb = flat('pebble', 'e0b04e')
    for _ in range(420): az, el = R_.uniform(-pi, pi), R_.uniform(.02, 1.2); p = V((sin(az) * cos(el), cos(az) * cos(el), sin(el))) * 800; m.ball(p, R_.choice((.7, .9, 1.2, 1.9)), star, 5, 3)
    m.build('Stars'); m = Mesh()
    for _ in range(170): x, y = R_.uniform(-60, 60), R_.uniform(-34, 60); k = R_.uniform(.08, .42); m.ball((x, y, height(x, y) + k * .2), (k, k * R_.uniform(.7, 1), k * .7), peb, 7, 4)
    m.build('Pebbles')
    if earth:
        E = V(earth); m = Mesh(); m.ball(E, 34, flat('sea', '2f7fd0', .5, .35), 48, 24); land = flat('land', '4fae4a', .8, .25); cl = flat('cloud', 'f4f8ff', .9, .4); f = (V((0, -20, 8)) - E).normalized()
        for i in range(15):      # continents from a few blobs, clouds in streaks
            q = (V((R_.uniform(-1, 1), R_.uniform(-1, 1), R_.uniform(-1, 1))).normalized() + f * .5).normalized(); s_ = q.cross(Z).normalized(); t_ = s_.cross(q); cloud = i % 3 == 0
            for k_ in range(5):
                a_, b_ = (R_.uniform(-.34, .34), R_.uniform(-.04, .04)) if cloud else (R_.uniform(-.2, .2), R_.uniform(-.22, .22)); n_ = (q + s_ * a_ + t_ * b_).normalized(); k = R_.uniform(2.4, 4.2) if cloud else R_.uniform(4, 8); m.ball(E + n_ * (34.2 if cloud else 33.4), (k * (1.5 if cloud else 1), k * R_.uniform(.6, .9), 1.1), cl if cloud else land, 14, 6, R=Matrix((s_, t_, n_)).transposed())
        m.build('Earth')
    l = D.lights.new('Sun', 'SUN'); l.energy = 4.6; l.angle = .02; l.color = (1, .95, .86); o = link(D.objects.new('Sun', l)); o.rotation_euler = V(sun).to_track_quat('Z', 'Y').to_euler()
    for p, e, c, s in (((34, -46, 24), 5200, (.55, .72, 1), 30), ((-34, 50, 16), 5200, (1, .9, .75), 30), ((-20, -50, 5), 2600, (1, .85, .6), 26)) if SHOT == 'back' else (((34, -46, 24), 5200, (.55, .72, 1), 30), ((-20, -50, 5), 2600, (1, .85, .6), 26)): l = D.lights.new('Fill', 'AREA'); l.energy = e; l.color = c; l.size = s; o = link(D.objects.new('Fill', l)); o.location = p; o.rotation_euler = (V((0, 0, 7)) - V(p)).to_track_quat('-Z', 'Y').to_euler()


RIG = lambda: D.objects['PG_Rig']
def pose(clip, f, step, lod='LOD0'):
    my.use(RIG(), clip, f)
    for o in D.objects:
        if o.name.startswith('PG_S'): o.hide_render = not (str(step) in o.name.split('_')[1] and o.name.endswith(lod)); o.hide_set(False)
def load(path, want):
    with D.libraries.load(path) as (x, y): y.objects = [n for n in x.objects if want(n)]
    return [o for o in y.objects if o]
def frozen(obs, M):
    """Meshes as they are now, moved by M."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in obs: e = o.evaluated_get(dg); me = D.meshes.new_from_object(e, depsgraph=dg); me.transform(M @ o.matrix_world); link(D.objects.new('F ' + o.name, me))
def ring(centre=(0, 0, 7), low=-58, r=12.5, king_at=None, turn=0, gone=()):
    """Her ring, low side towards the angle low (degrees, -90 is in front)."""
    P = os.path.join(KEEP if BIG else ROOT, 'gouda-props.blend'); G_ = {o.name: o for o in load(P, lambda n: n.startswith('Gouda_Ring_'))}; a = radians(low); d = V((cos(a), sin(a), 0)); u = d * cos(TILT) - Z * sin(TILT); v = Z.cross(d); nrm = u.cross(v); B = Matrix((u, v, nrm)).transposed(); C_ = V(centre); q = random.Random(5); names = ['Cheese_A', 'DeckChair', 'Satellite', 'Cheese_B', 'Goldfish', 'Surfer', 'ParkingMeter', 'Cheese_C', 'Popcorn', 'PedalBoat']
    at_ = lambda t: C_ + u * cos(t) * r + v * sin(t) * r
    for i, n in enumerate(names):
        if n in gone: continue
        t = tau * i / 10 + turn; o = D.objects.new(n, G_['Gouda_Ring_' + n].data); link(o); o.matrix_world = T4(at_(t)) @ my.rot(q.uniform(-25, 25), q.uniform(-25, 25), degrees_(t) + 90 if n in ('PedalBoat',) else q.uniform(-30, 30)).to_4x4()
    for i in range(17): t = tau * i / 17 + .1; o = D.objects.new('crumbs', G_['Gouda_Ring_Crumbs'].data); link(o); o.matrix_world = T4(at_(t)) @ (B @ Matrix.Rotation(t + pi / 2, 3, 'Z')).to_4x4() @ my.rot(q.choice((0, 180)), 0, 0).to_4x4()
    return at_
degrees_ = math.degrees
def shoot(name, loc, target, lens, size, path=None, exposure=None):
    c = D.objects.get('ShotCam') or link(D.objects.new('ShotCam', D.cameras.new('ShotCam'))); c.location = loc; c.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 2000; S.camera = c; S.render.resolution_x, S.render.resolution_y = size; S.render.resolution_percentage = PCT; S.render.image_settings.file_format = 'PNG'; S.render.filepath = path or WORK + '/shot-%s.png' % name; bpy.ops.render.render(write_still=True); return S.render.filepath
def deliver(name, im):
    im = im.convert('RGB'); p = os.path.join(KEEP if BIG else ROOT, 'renders', name + '.jpg') if PCT >= 100 else WORK + '/shot-%s.jpg' % name; q = 90; os.makedirs(os.path.dirname(p), exist_ok=True)
    while True:
        im.save(p, quality=q, optimize=True, progressive=True)
        if os.path.getsize(p) < 390000 or q < 50: break
        q -= 5
    print('SHOT', name, im.size, os.path.getsize(p) // 1000, 'KB, quality', q, 'in', round(time.time() - T0), 's', flush=True)
FONT = ImageFont.truetype(os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf'), max(10, int(34 * PCT / 100)))
def sheet(name, cells, cols, size):
    """cells: caption, (clip, frame, step), camera. One picture with captions."""
    I = []
    for i, (cap, p, cam) in enumerate(cells):
        if callable(p): p()
        else: pose(*p)
        im = Image.open(shoot(name, *cam, size)).convert('RGB'); d = ImageDraw.Draw(im); d.text((16 * PCT / 100, 8 * PCT / 100), cap, font=FONT, fill=(255, 240, 210), stroke_width=max(1, int(5 * PCT / 100)), stroke_fill=(27, 51, 84)); I.append(im)
    w, h = I[0].size; g = max(2, int(8 * PCT / 100)); rows = -(-len(I) // cols); s = Image.new('RGB', (cols * w + (cols - 1) * g, rows * h + (rows - 1) * g), (27, 51, 84)); [s.paste(im, ((k % cols) * (w + g), (k // cols) * (h + g))) for k, im in enumerate(I)]; deliver(name, s)
one = lambda name, *cam: deliver(name, Image.open(shoot(name, *cam)))


moon(**({'sun': (-.75, .5, .6)} if SHOT == 'back' else {}))
if SHOT == 'face': pose('Bounce_Walk', 14, 0); one('face', (3.2, -25, 7.6), (.2, -4, 8.6), 50, (1500, 1100))
if SHOT == 'belly': pose('Belly_Loop', 15, 0); one('belly', (-6.5, -34, 5.2), (1.2, 0, 7.4), 48, (1500, 1100))
if SHOT == 'back': pose('Bounce_Walk', 18, 0); one('back', (-22, 33, 10), (-1.2, 0, 7.9), 46, (1500, 1100))
if SHOT == 'tiny': pose('Tiny_Loop', 12, 3); one('tiny', (2.6, -9.4, 2.7), (.25, 0, 1.25), 42, (1500, 1000))
if SHOT == 'ring': pose('Burp', 22, 0); ring(); one('ring', (6, -46, 6.5), (.6, 0, 7.4), 40, (1600, 1000))
cam = ((5, -41, 6.5), (0, 0, 8.2), 50)
if SHOT == 'damage': sheet('damage', [('0  HEALTHY', ('Bounce_Walk', 12, 0), cam), ('1  BELOW 66%', ('Bounce_Walk', 12, 1), cam), ('2  BELOW 33%', ('Bounce_Walk', 12, 2), cam), ('3  BEATEN', ('Tiny_Loop', 8, 3), ((3, -13.5, 3.6), (.1, 0, 1.5), 42))], 2, (800, 640))
wide = ((5, -45, 6.5), (0, 0, 8), 46)
if SHOT == 'moves': sheet('moves', [('NEW MOON', ('Entrance', 56, 0), wide), ('BREATHE IN', ('Inhale_Loop', 6, 0), wide), ('ONE MOMENT', ('Burp', 22, 0), wide), ('BURP', ('Burp', 36, 0), wide), ('PANCAKE', ('Flat', 28, 0), wide), ('WHEEE', lambda: (pose('Air', 6, 0), setattr(RIG(), 'location', (0, 0, 3.4))), wide), ('LICK', lambda: (setattr(RIG(), 'location', (0, 0, 0)), pose('Attack', 17, 0)), wide), ('BRAIN FREEZE', ('Refuse', 54, 0), wide), ('STUNNED', ('Stunned', 14, 1), wide)], 3, (620, 500))
far = ((6, -52, 7), (0, 0, 10), 40)
def fly(f, x, z):
    def go(): pose('Wipeout', f, 2); RIG().location = (x, 4, z)
    return go
if SHOT == 'ending': sheet('ending', [('HIC', ('Wipeout', 21, 2), far), ('UH OH', ('Wipeout', 60, 2), far), ('THE LONGEST BURP', fly(66, -3, 4.5), far), ('BYE', fly(104, 9, 14), far), ('THUD', lambda: (setattr(RIG(), 'location', (0, 0, 0)), pose('Tiny_Land', 20, 3)), ((3, -15, 4), (.1, 0, 2.2), 38)), ('NIBBLE', ('Tiny_Loop', 10, 3), ((1.9, -7.4, 2.5), (.15, 0, 1.35), 42))], 3, (620, 500))
if SHOT == 'props':
    for i, n in enumerate(('Cheese_A', 'Cheese_B', 'Cheese_C', 'DeckChair', 'ParkingMeter', 'Surfer', 'PedalBoat', 'Popcorn', 'Satellite', 'Goldfish')): o = D.objects['Gouda_Ring_' + n]; o.location = ((i % 5) * 4.3 - 8.6, 0, 7.4 - 4.3 * (i // 5)); o.rotation_euler = {'PedalBoat': (0, 0, .7), 'DeckChair': (0, 0, .5), 'Satellite': (0, .15, .3), 'Cheese_B': (.5, .1, .3)}.get(n, (0, 0, .15))
    D.objects['Gouda_Ring_Crumbs'].location = (0, 6, -60); one('props', (0, -40, 5.8), (0, 0, 5.2), 62, (1600, 900))
if BIG:
    G_ = load(os.path.join(KEEP, 'planet-gouda.blend'), lambda n: n == 'PG_Rig' or n.endswith('_LOD0')); [link(o) for o in G_]; KK = load(os.path.join(ART, 'bosses/surfer-king/surfer-king.blend'), lambda n: n.startswith('KK_')); [link(o) for o in KK]; kr = next(o for o in KK if o.type == 'ARMATURE'); my.use(kr, 'Float', 12)
    def kelvin(p, a): frozen([o for o in KK if o.type == 'MESH' and '3' in o.name.split('_')[1]], T4(V(p)) @ Matrix.Rotation(radians(a), 4, 'Z') @ Matrix.Scale(.6, 4)); [setattr(o, 'hide_render', True) for o in KK]
    def go(*p):      # borrowed originals out of sight, and her own frame again
        for c in D.collections: c.hide_render = c.hide_render or c.name.startswith('src ')
        pose(*p)
    if SHOT == 'lineup':
        at_ = ring(turn=.2); kelvin(at_(.72) - Z * 1.2, 25); boss('giant', 'Walk', 6, 0, (20.5, 3, 0), radians(-22)); buggy((-15.5, -10.5, 0), radians(28)); surfer((-9.8, -13, 0), radians(12)); go('Bounce_Walk', 14, 0); one('lineup', (2.5, -52, 8), (2.5, 0, 8.2), 38, (1800, 1050))
    if SHOT == 'car':
        at_ = ring(turn=.45); kelvin(at_(.95) - Z * 1.2, 30); buggy((2.6, -28.5, 0), radians(180 - 7)); surfer((-4.5, -17.5, 1.3), radians(160), pitch=radians(70)); surfer((7.6, -15.5, 2.3), radians(-40), pitch=radians(-60), roll=.5); go('Inhale_Loop', 6, 0); one('car', (5.2, -41.5, 5.6), (.6, 0, 5.4), 27, (1600, 1000))
