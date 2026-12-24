"""The finished pictures: python photo.py stage chase face ... (no names = all)     -> ../renders/*.jpg, needs the finished .blend files"""
from base import *
import anim
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(ROOT, 'renders'); os.makedirs(OUT, exist_ok=True); ART = os.path.abspath(ROOT + '/../..'); SPP = int(os.getenv('SPP', '64'))


def world(top, low, power, sun, turn, corn=False):
    s = bpy.context.scene; cpu(s, SPP); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .1; s.render.resolution_percentage = 100; s.render.use_persistent_data = True
    w = D.worlds.new('PH'); s.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; b = n['Background']; tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); l.new(tc.outputs['Generated'], sp.inputs[0]); l.new(sp.outputs['Z'], r.inputs[0]); l.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = power
    r.color_ramp.elements[0].color = rgb(low); r.color_ramp.elements[0].position = .02; r.color_ramp.elements[1].color = rgb(top); r.color_ramp.elements[1].position = .5
    q = D.lights.new('PH_sun', 'SUN'); q.energy = sun; q.angle = .03; q.color = (1, .9, .74); o = D.objects.new('PH_sun', q); s.collection.objects.link(o); o.rotation_euler = turn; s.collection.objects.link(D.objects.new('PH_cam', D.cameras.new('PH_cam'))); s.camera = D.objects['PH_cam']


def flat(name, col, size=400, rough=.95):
    me = D.meshes.new(name); me.from_pydata([(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [], [(0, 1, 2, 3)]); me.materials.append(plain(name, col, rough)); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def plain(name, col, rough=.8, dirt=None):
    m = D.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough; p.inputs[0].default_value = rgb(col)
    if dirt:
        n = m.node_tree.nodes; l = m.node_tree.links; t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = .35; t.inputs['Detail'].default_value = 8; g = n.new('ShaderNodeNewGeometry'); l.new(g.outputs['Position'], t.inputs['Vector']); r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = rgb(dirt); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].color = rgb(col); r.color_ramp.elements[1].position = .65; l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs[0])
    return m


def shot(name, loc, target, lens, w=1600, h=1000, save=True):
    s = bpy.context.scene; c = D.objects['PH_cam']; c.location = loc; c.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 2000; s.render.resolution_x, s.render.resolution_y = w, h; p = WORK + '/ph.png'; s.render.image_settings.file_format = 'PNG'; s.render.filepath = p; bpy.ops.render.render(write_still=True); im = Image.open(p).convert('RGB')
    if save: jpg(im, name)
    return im


def jpg(im, name):
    p = '%s/%s.jpg' % (OUT, name); q = 92
    while True:
        im.save(p, quality=q, subsampling=0 if q > 85 else 2)
        if os.path.getsize(p) < 395e3: break
        q -= 4
    print('PICTURE', name, im.size, q, os.path.getsize(p) // 1000, 'KB', flush=True)


def load(path):
    with D.libraries.load(path) as (a, b): b.objects = list(a.objects)
    for o in b.objects:
        if o: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); return [o for o in b.objects if o]


def show(step, lod=0):
    for o in D.objects:
        if o.name.startswith('BB_S'): v = str(step) in o.name.split('_')[1] and o.name.endswith('LOD%d' % lod); o.hide_render = not v; o.hide_set(not v)


def corn(field, lanes, seed=4):
    """A field of simple corn: stalks with bent leaves, a cob and a tassel, 2.6 m tall like on the map. It lies flat on the lanes."""
    rnd = random.Random(seed); col = dict(stalk=plain('stalk', 'b99a45'), leaf=plain('leaf', 'd8b44f', .7), leaf2=plain('leaf2', 'b8a048', .7), cob=plain('cob', 'ffb91f', .45), tas=plain('tas', 'c98a3a')); kinds = []
    for k in range(6):
        m = Mesh(); down = k > 3
        for i in range(5):
            x, y = rnd.uniform(-.7, .7), rnd.uniform(-.7, .7); H = rnd.uniform(2.2, 2.75) * (.75 if down else 1); d = V((rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), 1)).normalized() if not down else V((rnd.uniform(-.35, .35), 1, .045)).normalized(); p = V((x, y, .06 if down else 0)); m.tube([p, p + d * H], .035, col['stalk'], 4); u = d.orthogonal().normalized(); a0 = rnd.uniform(0, 6)
            for j in range(8):
                a = a0 + j * 2.5; q = Matrix.Rotation(a, 3, d) @ u; h = p + d * H * (.18 + .095 * j); L = rnd.uniform(.6, .95); w = d.cross(q) * .055; fl = V((1, 1, .12)) if down else V((1, 1, 1)); pt = [h, h + (q * .45 + d * .42) * L, h + (q * .85 + d * .38) * L, h + (q * 1.15 + d * .02) * L]; n = len(m.v)
                for t, z in zip(pt, (.6, 1, .8, .05)): t = V((t.x, t.y, max(.03, t.z if not down else t.z * .3 + .03))); m.v += [t - w * z, t + w * z]
                for e in range(3): m.face((n + 2 * e, n + 2 * e + 1, n + 2 * e + 3, n + 2 * e + 2), col['leaf' if j % 3 else 'leaf2'])
            c = p + d * H * .52 + u * .07; m.loft([(c + (d + u * .3) * t, u * r, d.cross(u) * r) for t, r in ((0, .03), (.06, .055), (.2, .05), (.3, .015))], col['cob'], 6)
            for j in range(4): m.tube([p + d * H, p + d * (H + .25) + V((rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), 0))], .012, col['tas'], 3)
        o = m.build('Corn%d' % k); o.hide_render = True; o.hide_set(True); kinds.append(o)
    x0, x1, y0, y1 = field; spots = [[] for _ in kinds]; near = lambda x, y: min(math.hypot(x - (a[0] + (b[0] - a[0]) * t), y - (a[1] + (b[1] - a[1]) * t)) - r for a, b, r in lanes for t in [min(1, max(0, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / max(1e-6, (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)))]); st = 1.45
    for i in range(int((x1 - x0) / st)):
        for j in range(int((y1 - y0) / st)): x, y = x0 + i * st + rnd.uniform(-.35, .35), y0 + j * st + rnd.uniform(-.35, .35); e = near(x, y); spots[rnd.randrange(4) if e > 0 else 4 + rnd.randrange(2)].append((x, y, rnd.uniform(0, 6.28) if e > 0 else rnd.gauss(0, .35) + (pi if rnd.random() < .3 else 0)))
    for o, q in zip(kinds, spots):
        for x, y, a in q: c = D.objects.new('corn', o.data); bpy.context.scene.collection.objects.link(c); c.location = (x, y, 0); c.rotation_euler.z = a; k = rnd.uniform(.9, 1.1); c.scale = (k, k, k)


def scene():
    """The corn field with the buggy, surfers and Tiny."""
    reset(); world('7466c8', 'ffc9b0', 1.1, 5.0, (.95, .05, -.75)); flat('ground', 'b48a3c').data.materials[0] = plain('soil', 'b98f42', .95, '8a6a35')
    B = load(ROOT + '/big-brenda.blend'); arm = next(o for o in B if o.name.startswith('BB_Rig')); show(0); anim.use(arm, 'Walk', 12)
    G = load(ART + '/bosses/board-giant.blend'); ga = next(o for o in G if o.type == 'ARMATURE'); anim.use(ga, 'Walk', 14)
    for o in G:
        if o.type == 'MESH' and o.name.startswith('BG_S'): o.hide_render = '0' not in o.name.split('_')[1]
        elif o.type in ('MESH', 'LIGHT') and not o.name.startswith('BG_'): o.hide_render = True
    ga.location = (15.5, 5, 0); ga.rotation_euler.z = -.25
    with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    car = D.objects.new('car', None); bpy.context.scene.collection.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = b.collections[0]
    K = load(ART + '/surfers/surfer.blend'); sa = next(o for o in K if o.type == 'ARMATURE'); D.scenes[0].frame_set(8); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pics = [(D.meshes.new_from_object(o.evaluated_get(dg)), o.matrix_world.copy()) for o in K if o.type == 'MESH']
    for o in K: o.hide_render = True
    def surfer(x, y, a):
        for me, mw in pics: o = D.objects.new('surfer', me); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z') @ mw
    bpy.context.scene.frame_set(12); return arm, ga, car, surfer


def plate(step=0, clip='Walk', frame=9, name='big-brenda', col='e3b85c', sky=('9a8be0', 'ffe0c8')):
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (ROOT, name)); world(*sky, .9, 4.0, (.85, .08, -.62)); flat('floor', col); arm = next(o for o in D.objects if o.type == 'ARMATURE')
    if name == 'big-brenda': show(step); anim.use(arm, clip, frame)
    return arm


def sheet(ims, cols, name, labels=None, pad=8):
    w, h = ims[0].size; r = -(-len(ims) // cols); S = Image.new('RGB', (cols * (w + pad) - pad, r * (h + pad) - pad), 'white'); f = ImageFont.load_default(size=26)
    for i, im in enumerate(ims):
        if labels: d = ImageDraw.Draw(im); b = d.textbbox((0, 0), labels[i], font=f); d.rounded_rectangle((12, 12, 32 + b[2], 26 + b[3]), 8, fill='white'); d.text((22, 17), labels[i], font=f, fill='#3a2a1a')
        S.paste(im, (i % cols * (w + pad), i // cols * (h + pad)))
    jpg(S, name)


def judge():
    J = load(ROOT + '/brenda-judge.blend'); ja = next(o for o in J if o.type == 'ARMATURE')
    for o in J: o.hide_render = o.name.endswith('_LOD1')
    return ja


def extra(c, f, arm):
    if c == 'Wipeout': anim.use(judge(), 'Judge', f); anim.use(arm, c, f)
    if c == 'Souvenir':      # the globe of the real tower, where Point_Globe is
        with D.libraries.load(ART + '/merged-towers/snow-globe/snow-globe.blend') as (a, b): b.objects = [n for n in a.objects if n.startswith('SurferGlobe')]
        for o in b.objects: bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(D.objects['Point_Globe'].matrix_world.translation) @ Matrix.Scale(.8, 4)
    if c in ('Lay', 'Walk_'):
        with D.libraries.load(ROOT + '/brenda-props.blend') as (a, b): b.objects = ['Brenda_Egg']
        o = b.objects[0]; bpy.context.scene.collection.objects.link(o); o.location = (0, 5.4, 1.0); o.rotation_euler = (.5, .25, .4)


MOVES = [('Entrance', 80, 0, 'Entrance: Keith crows'), ('Walk', 16, 0, 'Walk'), ('Lay', 46, 0, 'Lay: the egg'), ('Peck', 32, 0, 'Peck'), ('Flap', 60, 1, 'Flap'), ('Stare_Loop', 20, 1, 'Stare at the line'), ('Attack', 32, 1, 'Attack'), ('Stunned', 20, 2, 'Stunned'), ('Lifted', 40, 2, 'Lifted by the UFO'), ('Refuse', 45, 0, 'Refuse'), ('Wrestled', 60, 1, 'Wrestled'), ('Souvenir', 40, 1, 'Souvenir'), ('Wash', 30, 2, 'Car wash'), ('Wipeout', 60, 3, 'Her rosette is gone'), ('Wipeout', 104, 3, 'On her back'), ('Wipeout', 180, 3, 'Keith, 1st place')]
VIEW = {'Lay': ((23, 22, 8), (0, 1, 4.6), 42), 'Peck': ((-26, -14, 7), (0, -4, 4.6), 38), 'Attack': ((-26, -14, 7), (0, -4, 4.6), 38), 'Flap': ((-14, -30, 7), (0, 0, 5.4), 38), 'Stare_Loop': ((-20, -19, 6), (0, -3, 4.0), 42), 'Stunned': ((-14, -27, 9), (0, -1, 5.6), 44), 'Wipeout': ((8, -27, 8), (1.6, .5, 4.6), 37)}
want = ARGS or ['stage', 'chase', 'steps', 'face', 'weak', 'keith', 'moves', 'ending', 'pieces', 'details', 'far']


def main():
    for n in want:
        t = time.time()
        if n in ('stage', 'chase'):
            arm, ga, car, surfer = scene()
            if n == 'stage':
                corn((-60, 60, -14, 95), [((-40, -12), (40, -14), 9), ((0, -6), (0, 10), 8), ((15.5, -6), (15.5, 9), 6)]); car.location = (-9.5, -9.5, 0); car.rotation_euler.z = -.5
                for x, y, a in ((7.2, -10, -.3), (9.2, -8.8, .1), (-5.2, -11.2, .3)): surfer(x, y, a)
                arm.rotation_euler.z = -.62; shot('size', (2.6, -44, 4.6), (3.2, 0, 7.0), 41, 1800, 1000)
            else:
                ga.location = (400, 0, 0); arm.rotation_euler.z = .35; corn((-70, 70, -52, 110), [((-5, -60), (-3, -20), 3.6), ((-3, -20), (0, 0), 7), ((0, 0), (30, 40), 6)]); car.location = (-4.6, -37, 0); car.rotation_euler.z = pi - .06
                for x, y, a in ((-7.5, -19, .2), (-3.6, -16, -.2), (-6, -13, .3), (-.5, -21, 0)): surfer(x, y, a)
                shot('from-the-car', (-5.1, -45.4, 4.7), (-3.2, -26, 4.2), 18, 1600, 900)
        elif n == 'steps':
            ims = []
            for k, (c, f) in enumerate((('Walk', 9), ('Walk', 9), ('Walk', 9), ('Wipeout', 60))): plate(k, c, f); ims.append(shot('', (-17, -25, 7.6), (0, -.6, 5.9), 48, 800, 900, False))
            sheet(ims, 4, 'damage-steps', ['Healthy', 'Below 66%', 'Below 33%', 'Beaten'])
        elif n == 'face': plate(); shot('face', (-6.2, -15.5, 11.4), (0, -3.6, 10.0), 58, 1400, 1100)
        elif n == 'weak': plate().rotation_euler.z = pi - .42; shot('weak-spot', (1.5, -24, 7), (0, 0, 6.0), 47, 1400, 1100)
        elif n == 'keith': plate(); shot('keith', (-4.8, -4.4, 11.2), (0, .5, 9.6), 58, 1400, 1100)
        elif n == 'far': plate(); ims = [(show(0, k), shot('', (-19, -25, 7.6), (0, -.6, 5.9), 46, 800, 900, False))[1] for k in range(3)]; sheet(ims, 3, 'detail-levels', ['Near', 'From 35 m', 'From 80 m'])
        elif n == 'moves':
            ims = []
            for c, f, k, l in MOVES: arm = plate(k, c, f); extra(c, f, arm); p, q, z = ((-15, -26, 6), (.6, -2, 6.4), 38) if (c, f) == ('Wipeout', 60) else VIEW.get(c, ((-17, -26, 8), (0, -.8, 6.0), 47)); ims.append(shot('', p, q, z, 560, 520, False))
            sheet(ims, 4, 'moves', [m[3] for m in MOVES], 6)
        elif n == 'ending':
            ims = []
            for f, p, q, z in ((33, (-15, -22, 5), (.3, -4, 5.2), 40), (60, (-15, -24, 5), (.8, -3, 5.6), 38), (104, (-1, -27, 6), (2.6, 0, 3.1), 44), (180, (-9, -20, 4.5), (.6, -1, 3.0), 44)):
                arm = plate(2 if f < 60 else 3, 'Wipeout', f); ja = judge(); anim.use(ja, 'Judge', f); anim.use(arm, 'Wipeout', f); ims.append(shot('', p, q, z, 900, 640, False))
            sheet(ims, 2, 'ending')
        print('TOOK', n, round(time.time() - t), flush=True)


if __name__ == '__main__': main()
