"""The pictures in ../renders: python pictures.py name [name ...]   SCALE=.5 SPP=12 for a quick look, OUT=folder.
Buggy, surfers, Tiny, the Big Hunk and the snow globe are borrowed from their own files and never changed."""
import sys; A = sys.argv[1:]; sys.argv = sys.argv[:1]
from base import *
import lord, moves, random, time
from PIL import Image, ImageDraw, ImageFont
SPP, K = int(os.getenv('SPP', 40)), float(os.getenv('SCALE', 1)); OUT = os.getenv('OUT', os.path.join(HOME, 'renders')); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
SRC = {}; act = D.collections.new('act'); S.collection.children.link(act); ground = D.collections.new('ground'); S.collection.children.link(ground)


# ---------------------------------------------------------------- the ship
def color(name, hexa, rough=.6, metal=0):
    m = D.materials.get(name)
    if not m: m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*[((int(hexa[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4)], 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m


def teak():
    m = color('teak', 'c08a55', .55); t = m.node_tree; N, L = t.nodes, t.links; b = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, pi / 2); w = N.new('ShaderNodeTexBrick'); n = N.new('ShaderNodeTexNoise'); mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    L.new(g.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], w.inputs['Vector']); w.inputs['Color1'].default_value = (.50, .27, .12, 1); w.inputs['Color2'].default_value = (.60, .35, .17, 1); w.inputs['Mortar'].default_value = (.07, .04, .03, 1)
    w.inputs['Scale'].default_value = 1; w.inputs['Brick Width'].default_value = 9; w.inputs['Row Height'].default_value = .62; w.inputs['Mortar Size'].default_value = .025
    s = N.new('ShaderNodeMapping'); s.inputs['Scale'].default_value = (3, .15, 1); L.new(g.outputs['Position'], s.inputs[0]); L.new(s.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = 1.6; r = N.new('ShaderNodeMapRange'); r.inputs[3].default_value = .72; r.inputs[4].default_value = 1.16; L.new(n.outputs[0], r.inputs[0]); mix.inputs[0].default_value = 1
    L.new(w.outputs['Color'], mix.inputs['A']); L.new(r.outputs[0], mix.inputs['B']); L.new(mix.outputs['Result'], b.inputs['Base Color']); return m


def sea():
    m = color('sea', '1f86b8', .12); t = m.node_tree; N, L = t.nodes, t.links; n = N.new('ShaderNodeTexNoise'); g = N.new('ShaderNodeNewGeometry'); u = N.new('ShaderNodeBump'); n.inputs['Scale'].default_value = .16; n.inputs['Detail'].default_value = 5; u.inputs['Strength'].default_value = .5; u.inputs['Distance'].default_value = 3; L.new(g.outputs['Position'], n.inputs['Vector']); L.new(n.outputs[0], u.inputs['Height']); L.new(u.outputs[0], N['Principled BSDF'].inputs['Normal']); return m


def plane(name, x0, x1, y0, y1, z, mat):
    me = D.meshes.new(name); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); o = D.objects.new(name, me); me.materials.append(mat); ground.objects.link(o); return o


def deck(back=32, front=-90, wide=70):
    """Teak, a white railing with lifebuoys and the sea behind it."""
    plane('deck', -wide, wide, front, back, 0, teak()); plane('sea', -900, 900, back, 1800, -26, sea()); white, red, gold, navy = color('white', 'f4f1e8', .4), color('red', 'd8352a', .45), color('brass', 'd9a441', .3, .9), color('navy', '1d2f57', .5); m = Mesh()
    m.tube([V((-wide, back, .25)), V((wide, back, .25))], [.45, .45], white, 6)
    for z, r, c in ((1.5, .09, white), (2.5, .09, white), (3.6, .2, gold)): m.tube([V((-wide, back, z)), V((wide, back, z))], [r, r], c, 8)
    for i in range(-int(wide // 5), int(wide // 5) + 1): m.tube([V((i * 5, back, 0)), V((i * 5, back, 3.6))], [.16, .16], white, 8)
    for i in range(-3, 4):
        x = i * 20 + 7.5
        for q in range(8): e = np.linspace(q * tau / 8, (q + 1) * tau / 8, 6); m.tube([V((x + 1.25 * cos(a), back - .35, 2.2 + 1.25 * sin(a))) for a in e], [.34] * 6, red if q % 2 else white, 8)
    m.build('railing'); o = D.objects['railing']; [c.objects.unlink(o) for c in list(o.users_collection)]; ground.objects.link(o)


def light(power=4.0, sky=.95, sun=(48, 0, -38)):
    w = D.worlds.new('sky'); S.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; b = N['Background']; g = N.new('ShaderNodeTexCoord'); x = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); L.new(g.outputs['Generated'], x.inputs[0]); L.new(x.outputs['Z'], r.inputs[0]); L.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = sky
    e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.80, .92, 1, 1); e[1].position = .5; e[1].color = (.16, .42, .85, 1)
    s = D.objects.new('sun', D.lights.new('sun', 'SUN')); ground.objects.link(s); s.data.energy = power; s.data.angle = .05; s.data.color = (1, .94, .84); s.rotation_euler = [radians(a) for a in sun]


# ---------------------------------------------------------------- who is in it
def load(path, tag, pick=lambda n: True):
    if tag not in SRC:
        with D.libraries.load(os.path.join(ART, path)) as (x, y): y.objects = [n for n in x.objects if pick(n)]
        c = D.collections.new('src ' + tag); S.collection.children.link(c); SRC[tag] = [o for o in y.objects if o]
        for o in SRC[tag]: o.name in c.objects or c.objects.link(o); o.hide_viewport = False; o.hide_set(False); o.hide_render = True
    return SRC[tag]


def freeze(obs, place):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in obs: e = o.evaluated_get(dg); me = D.meshes.new_from_object(e, depsgraph=dg); q = D.objects.new('F', me); act.objects.link(q); q.matrix_world = place @ e.matrix_world; out.append(q)
    return out
def at(x=0, y=0, a=0, z=0, s=1): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(a), 4, 'Z') @ Matrix.Scale(s, 4)
def act_on(arm, name, frame):
    a = next(a for a in D.actions if a.name.split('.')[0] == name); d = arm.animation_data_create(); d.use_nla = False; d.action = a; d.action_slot = a.slots[0]; S.frame_set(int(frame)); bpy.context.view_layer.update()


def lord_(clip, frame, step, place=at(), lod=0):
    obs = load(os.path.join('bosses', 'lord-thermidor', 'lord-thermidor.blend'), 'lord'); arm = next(o for o in obs if o.type == 'ARMATURE'); moves.anim.use(arm, clip, frame)
    return freeze([o for o in obs if o.type == 'MESH' and str(step) in o.name.split('_')[1] and o.name.endswith('LOD%d' % lod)], place)
def bone(name): arm = next(o for o in SRC['lord'] if o.type == 'ARMATURE'); return arm.matrix_world @ arm.pose.bones[name].matrix
def tiny(place, clip='Walk', frame=8):
    obs = load('bosses/board-giant.blend', 'tiny'); arm = next(o for o in obs if o.type == 'ARMATURE')
    arm.animation_data.action = None; moves.anim.use(arm, clip, frame); return freeze([o for o in obs if o.type == 'MESH' and '0' in o.name.split('_')[1]], place)
def surfer(who, clip, frame, place, waiter=False, lod=0):
    n = 'surfer-%s_LOD%d' % (who, lod); obs = load('surfers/crowd/surfer-crowd.blend', 'crowd'); arm = next(o for o in obs if o.type == 'ARMATURE')
    if not any(a.name.split('.')[0] == clip for a in D.actions):
        with D.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (x, y): y.actions = x.actions
    act_on(arm, clip, frame); out = freeze([o for o in obs if o.name.split('.')[0] == n], place)
    if waiter:
        for p, b, l in (('Thermidor_BowTie', 'neck', (0, -.08, 1.25)), ('Thermidor_Tray', waiter, None)):
            B = arm.matrix_world @ arm.pose.bones[b].matrix; T = B @ arm.data.bones[b].matrix_local.inverted() @ Matrix.Translation(l) if l else Matrix.Translation(B @ V((0, arm.pose.bones[b].length, 0)) + V((0, 0, .04)))
            q = freeze([o for o in load(os.path.join('bosses', 'lord-thermidor', 'thermidor-props.blend'), 'props') if o.name.split('.')[0] == p], at())[0]; q.matrix_world = place @ T
    return out


CAR = []
def buggy(x, y, a, pitch=0, z=0):
    if not CAR:
        with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (p, q): q.collections = ['HERO BUGGY']
        CAR.append(q.collections[0])
        with D.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (p, q): q.objects = p.objects; q.actions = [n for n in p.actions if 'Seated' in n]
        c = D.collections.new('nana'); S.collection.children.link(c); [c.objects.link(o) for o in q.objects]; r = next(o for o in q.objects if o.type == 'ARMATURE'); r.animation_data.use_nla = False; r.animation_data.action = q.actions[0]; r.animation_data.action_slot = q.actions[0].slots[0]
        for o in freeze([o for o in q.objects if o.type == 'MESH'], at()): act.objects.unlink(o); CAR[0].objects.link(o)
        c.hide_render = True
    e = D.objects.new('buggy', None); act.objects.link(e); e.matrix_world = at(x, y, a, z) @ Matrix.Rotation(radians(pitch), 4, 'X'); e.instance_type = 'COLLECTION'; e.instance_collection = CAR[0]; return e


def shoot(name, cam, to, lens, size=(1600, 900), save=True):
    c = D.objects.get('cam') or D.objects.new('cam', D.cameras.new('cam')); c.name in S.collection.objects or S.collection.objects.link(c); S.camera = c; c.location = cam; c.rotation_euler = (V(to) - V(cam)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 4000
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 4; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.render.use_persistent_data = True
    S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = -.1; S.render.resolution_x, S.render.resolution_y = [int(q * K) for q in size]; S.render.resolution_percentage = 100; S.render.image_settings.file_format = 'PNG'; S.render.filepath = p = WORK + '/pic%d.png' % os.getpid()
    t = time.time(); bpy.ops.render.render(write_still=True); im = Image.open(p).convert('RGB'); im.load(); print('SHOT', name, round(time.time() - t), 's', flush=True)
    if save: write(im, name)
    return im
def write(im, name):
    for q in (90, 86, 82, 78, 72, 66):
        im.save(os.path.join(OUT, name + '.jpg'), quality=q, subsampling=0 if q > 80 else 2)
        if os.path.getsize(os.path.join(OUT, name + '.jpg')) < 400000: break
def clean(): [D.objects.remove(o, do_unlink=True) for o in list(act.objects)]
def sheet(name, parts, cols, size):
    """parts: (label, function that places everybody, camera, target, lens)"""
    T = []; f = ImageFont.truetype(FONT, int(size[1] * K * .058))
    for label, build, *cam in parts:
        clean(); build(); im = shoot(label, *cam, size, False); d = ImageDraw.Draw(im); d.text((14 * K, 8 * K), label, fill='white', font=f, stroke_width=max(2, int(4 * K)), stroke_fill=(29, 47, 87)); T.append(im)
    w, h = T[0].size; g = int(6 * K); s = Image.new('RGB', (w * cols + g * (cols - 1), h * -(-len(T) // cols) + g * (-(-len(T) // cols) - 1)), 'white'); [s.paste(t, (i % cols * (w + g), i // cols * (h + g))) for i, t in enumerate(T)]; write(s, name)


exec(open(os.path.join(HERE, 'scenes.py')).read())
deck(); light()
for a in A or PICTURES: clean(); PICTURES[a]()
