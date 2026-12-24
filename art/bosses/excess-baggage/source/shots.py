"""Pictures. python shots.py <shot> [percent] [samples] [raw]      100 percent goes to renders, everything smaller to work
Reads the sibling art folders, never writes to them. raw uses the unbaked models in work."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
a_ = sys.argv[1:]; SHOT = a_[0]; PCT = int(a_[1]) if len(a_) > 1 else 45; SPP = int(a_[2]) if len(a_) > 2 else 20; RAW = 'raw' in a_; T0 = time.time(); reset(); S = bpy.context.scene; rn = random.Random(7)


def empty(loc, ang=0, sc=1, pitch=0, roll=0): e = D.objects.new('E', None); S.collection.objects.link(e); e.location = loc; e.scale = (sc,) * 3; e.rotation_euler = (Matrix.Rotation(radians(ang), 3, 'Z') @ rot(pitch, roll)).to_euler(); return e


_src = {}
def source(path):
    if path not in _src:
        with D.libraries.load(path) as (x, y): y.objects = x.objects
        c = D.collections.new('src'); S.collection.children.link(c); obs = [o for o in y.objects if o]
        for o in obs: c.objects.link(o); o.hide_viewport = False; o.hide_set(False)
        _src[path] = obs
    return _src[path]


def snap(obs, e):
    """Frozen copies of what is posed right now, hung on e."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in obs: ev = o.evaluated_get(dg); me = D.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg); me.transform(ev.matrix_world); q = D.objects.new(o.name, me); S.collection.objects.link(q); q.parent = e; out.append(q)
    return out


def baggage(step, clip, frame, loc, ang=0, d1=False, lod=0, only=None, **k):
    e = empty(loc, ang, **k)
    if RAW: return snap([o for o in source(WORK + '/raw-%s.blend' % ('big', 'middle', 'small', 'small')[step]) if o.type == 'MESH' and not o.name.startswith('QL')], e)
    obs = source(ROOT + '/excess-baggage.blend'); A = next(o for o in obs if o.type == 'ARMATURE'); A.animation_data.action = None; anim.use(A, clip, frame); return snap([o for o in obs if o.type == 'MESH' and o.name.endswith('LOD%d' % lod) and str(step) in o.name.split('_S')[1].split('_')[0] and (d1 or not o.name.startswith('EB_D1')) and (not only or only in o.name)], e)


def prop(name, loc, ang=0, clip=None, frame=1, rigname=None, **k):
    obs = source(ROOT + '/baggage-props.blend')
    if clip: A = next(o for o in obs if o.name == rigname); A.animation_data.action = None; anim.use(A, clip, frame)
    return snap([o for o in obs if o.type == 'MESH' and o.name == name], empty(loc, ang, **k))


def tiny(loc, ang=0, clip='Walk', frame=5): obs = source(ART + '/bosses/board-giant.blend'); A = next(o for o in obs if o.type == 'ARMATURE'); A.animation_data.action = None; anim.use(A, clip, frame); return snap([o for o in obs if o.type == 'MESH' and '0' in o.name.split('_')[1]], empty(loc, ang))
def surfer(loc, ang=0, f=1, **k): S.frame_set(f); return snap([o for o in source(ART + '/surfers/surfer.blend') if o.type == 'MESH' and o.name in KID], empty(loc, ang, **k))
KID = None
def kid():
    global KID
    obs = source(ART + '/surfers/surfer.blend'); KID = {o.name for o in obs if o.type == 'MESH' and max(o.dimensions) < 4}
def buggy(loc, ang=0, **k):
    if 'HERO BUGGY' not in D.collections:
        with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (x, y): y.collections = ['HERO BUGGY']
        with D.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if 'Seated' in n]
        c = D.collections['HERO BUGGY']; t = D.collections.new('nana'); S.collection.children.link(t); [t.objects.link(o) for o in y.objects]; r = next(o for o in y.objects if o.type == 'ARMATURE'); r.animation_data.use_nla = False; r.animation_data.action = y.actions[0]; r.animation_data.action_slot = y.actions[0].slots[0]; e = empty((0, 0, 0)); q = snap([o for o in y.objects if o.type == 'MESH'], e)
        for o in q: o.parent = None; S.collection.objects.unlink(o); c.objects.link(o)
        [D.objects.remove(o, do_unlink=True) for o in list(y.objects)]
    e = empty(loc, ang, **k); e.instance_type = 'COLLECTION'; e.instance_collection = D.collections['HERO BUGGY']; return e


def mat(name, c, rough=.6, em=0, metal=0):
    m = D.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = rgb(c); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if em: p.inputs['Emission Color'].default_value = rgb(c); p.inputs['Emission Strength'].default_value = em
    return m


def light(sky=('f7c9d4', 'bfe0f2'), sun=4.2, turn=-.6, fill=.85):
    w = D.worlds.new('sky'); S.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs[0]); r.color_ramp.elements[0].color = rgb(sky[0]); r.color_ramp.elements[1].color = rgb(sky[1]); r.color_ramp.elements[1].position = .55; b.inputs[1].default_value = fill
    l = D.lights.new('sun', 'SUN'); l.energy = sun; l.angle = .05; l.color = (1, .93, .82); o = D.objects.new('sun', l); S.collection.objects.link(o); o.rotation_euler = (.82, .1, turn)


def airport():
    """A plain corner of Lost Luggage International in the map's colours: mint, orange, yellow, a pink morning."""
    light(); m = Mesh(); g, belt, edge, stripe, wall, glass, hill, white = [mat('stage%d' % i, c, r) for i, (c, r) in enumerate((('9fcf9a', .95), ('26334a', .6), ('ff8f3a', .5), ('ffd052', .6), ('a9dccb', .7), ('5fb0c4', .2), ('86bd7c', .95), ('fff6e6', .7)))]
    m.box((0, 60, -1), (500, 400, 1), g, .01); m.box((0, 5.5, .03), (300, 7, .05), belt, .02); [m.box((0, 5.5 + s * 7.3, .1), (300, .35, .14), edge, .05) for s in (-1, 1)]
    for i in range(-40, 41): x = i * 5.2; k = len(m.v); m.v += [V((x + a, 5.5 + b, .09)) for a, b in ((-1.6, -6.7), (-.5, -6.7), (2.3, 6.7), (1.2, 6.7))]; m.face((k, k + 1, k + 2, k + 3), stripe)
    for i in range(-9, 10): m.box((i * 16, 62, 5), (7.8, 5, 5), glass, .1); [m.box((i * 16 + d, 56.6, 5), (.5, .5, 5), white, .1) for d in (-7.8, 0)]
    m.box((0, 61, 10.6), (152, 8, 1.1), wall, .5); m.box((0, 60, 1), (152, 6.6, 1), wall, .3); [m.ball((x, 100, -6), (46, 24, z), hill, 28, 10) for x, z in ((-120, 32), (-40, 24), (52, 34), (128, 26))]
    r = random.Random(5); cs = [mat('bag%d' % i, c, .4) for i, c in enumerate(('ee3a22', '12a7a5', 'ffb41c', '7a5ac8'))]
    for i in range(9):
        x = -52 + i * 13 + r.uniform(-3, 3)
        if abs(x) < 24: continue
        h = r.uniform(1, 1.6); m.box((x, 5.5 + r.uniform(-3, 4), h + .1), (r.uniform(.8, 1.2), .55, h), cs[i % 4], .2, rot(0, 0, r.uniform(-30, 30))); 
    return m.build('stage')


def plain(c='cfe6dc'):
    light(('eef4f2', 'cfe3ee'), 3.6, fill=.9); m = mat('floor', c, .9); me = D.meshes.new('floor'); q = []; n = 24
    pr = [(-60, 0)] + [(9 + 7 * sin(t), 7 - 7 * cos(t)) for t in np.linspace(0, pi / 2, 10)] + [(16, 90)]; v = [(x, y, z) for y, z in pr for x in (-300, 300)]; me.from_pydata(v, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)]); me.shade_smooth(); me.materials.append(m); o = D.objects.new('floor', me); S.collection.objects.link(o); return o


def shoot(loc, tgt, lens, size=(1600, 1000), tag='', exposure=.35, out=None):
    for obs in _src.values():
        for o in obs: o.hide_render = True
    c = D.objects.new('Shot', D.cameras.new('Shot')); S.collection.objects.link(c); c.location = loc; c.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 1600; S.camera = c; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = exposure
    device(S, SPP); S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 4; S.cycles.use_adaptive_sampling = True; S.render.resolution_x, S.render.resolution_y = size; S.render.resolution_percentage = PCT; f = os.path.join(ROOT, 'renders') if PCT >= 100 else WORK; S.render.image_settings.file_format = 'JPEG' if PCT >= 100 else 'PNG'; S.render.image_settings.quality = 88; S.render.filepath = out or os.path.join(f, (SHOT + tag).lower() + ('.jpg' if PCT >= 100 else '.png')); bpy.ops.render.render(write_still=True); print('SHOT', SHOT + tag, round(time.time() - T0, 1), flush=True)


exec(open(os.path.join(HERE, 'scenes.py')).read())
