"""Pictures on the giant dam, with the map's own light. python scene.py <king|town|flood> [percent] [samples]"""
from foam import *
import place

ART_ = ART; NAME = sys.argv[1]; PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 40; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 8
SCENES = {      # second, lake picture of the map to use, camera, target, lens, half the width that is filled with tiles
    'king': (7.0, 0, (84, 173, 0), (76, 232, 24), 26, 400), 'town': (9.7, 1, (-112, 56, 44), (-18, 142, 18), 27, 400), 'flood': (-1, 3, (80, 179, 0), (58, 232, 19), 23, 400)}
t, lake, eye, to, lens, half = SCENES[NAME]
bpy.ops.wm.open_mainfile(filepath=ART + '/map-dam/map-dam.blend'); s = bpy.context.scene; bpy.context.view_layer.update(); ground = s.objects['Dam • ground']; inv = ground.matrix_world.inverted()
def ht(x, y): h = ground.ray_cast(inv @ V((x, y, 200)), V((0, 0, -1))); return h[1].z if h[0] else 3.


def fetch(path, want, actions=()):
    with bpy.data.libraries.load(os.path.join(ART, path)) as (a, b): b.objects = [n for n in a.objects if want(n)]; b.actions = [n for n in a.actions if n in actions]
    return [o for o in b.objects if o]


def frozen(objs, name):
    """What animated meshes look like right now, as one plain mesh that can be placed many times."""
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in objs: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name = name; out.append((me, o.matrix_world.copy()))
    return out
def put(items, m, always=True):
    for me, own in items: o = bpy.data.objects.new(me.name, me); s.collection.objects.link(o); o.matrix_world = m @ own
def at(p, turn=0, size=1., side=0, front=0): return Matrix.Translation(V(p)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(-side, 4, 'Y') @ Matrix.Rotation(front, 4, 'X') @ Matrix.Scale(size, 4)


# ---- our pieces, each held at a few moments of its clip so that neighbours differ
mine = fetch('map-dam/pieces/breaking-wave/breaking-wave.blend', lambda n: True)
for o in mine: s.collection.objects.link(o)
O = {o.name: o for o in mine}; bank = {}
for o in mine:
    if o.type == 'ARMATURE': o.location = (0, 0, 0)
def piece(name, frame=1):
    if (name, frame) not in bank:
        o = O[name]; rig = o.parent
        if rig: play(rig, next(q.name for q in rig.animation_data.nla_tracks), frame)
        o.location = (0, 0, 0); bpy.context.view_layer.update(); bank[name, frame] = [(frozen([o], name)[0][0], Matrix())]
    return bank[name, frame]


foot, H = place.wave(t); w = 9. if NAME == 'flood' else place.level(t)
for o in s.objects:
    if o.name.startswith('Ultimate wave'): o.hide_render = o.name != 'Ultimate wave 5'
    if o.name.startswith('Lake • jade'): o.hide_render = o.name != 'Lake • jade preview %d' % lake
    if o.name == 'Lake • jade preview %d' % lake: o.location.z = w - (20, 15, 10, 5)[lake - 1]
    if o.name.startswith('King stand-in'): o.hide_render = True
me = s.objects['Ultimate wave 5'].data; c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); b = place.bend(c[:, 0]); a = (c[:, 1] + b - (344 + 12 + 108)) / 90; c[:, 1] = foot + 1.2 * H + a * H - b; c[:, 2] *= H / 90; me.vertices.foreach_set('co', c.ravel()); s.objects['Ultimate wave 5'].location.z = place.w0(w); me.update()
k = 0; tiles = place.row(t, half, ht)
if NAME == 'flood': line = lambda x: 238 + 9 * sin(x * .021 + 1.) - .0009 * (x - 60) ** 2; tiles = [q for q in place.row(0, half, ht) if 'Crest' in q[0]] + place.flood(line, 210, ht, w, .52, 60)
for name, x, y, z, size, front, side, turn in tiles: k += 1; put(piece(name, 1 + 8 * ((k * 5) % 9)), at((x, y, z), turn, size, side))
size = .52 if NAME == 'flood' else H / 32
for i in range(-int(half / 24 / size), int(half / 24 / size) + 1):      # the carpet behind the front
    x = i * 24 * size; y0 = line(x) + 14 * size if NAME == 'flood' else foot + 2.35 * H - place.bend(x)
    for j in range(5): put(piece('Foam Trail ' + ('Thick' if j < 2 else 'Thin')), at((x, y0 + 24 * size * (j + .5), max(w, 0) + .12), 0, size))


def toy(name, x, dy, dz, turn=0, size=1., tilt=0, frame=10):
    """Rides on the foam at x: dy in front of the foot, dz above its water."""
    y = foot - place.bend(x); k = H / 32; put(piece(name, frame), at((x, y + dy * k, max(ht(x, y), w) + dz * k), turn, size * k, tilt))


def king(clip_, frame, step, p, turn):
    obs = fetch('bosses/surfer-king/surfer-king.blend', lambda n: n == 'KK_Rig' or n.startswith('KK_S') and str(step) in n.split('_')[1] and not n.endswith('Dizzy'), (clip_,)); rig = next(o for o in obs if o.type == 'ARMATURE')
    for o in obs: s.collection.objects.link(o); o.hide_render = o.hide_viewport = False
    ad = rig.animation_data_create(); ad.action = bpy.data.actions[clip_]; ad.action_slot = ad.action.slots[0]
    for q in ad.nla_tracks: q.mute = True
    s.frame_set(frame); rig.location = p; rig.rotation_euler.z = turn


def buggy(x, y, z, deg):
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    o = bpy.data.objects.new('car', None); s.collection.objects.link(o); o.instance_type = 'COLLECTION'; o.instance_collection = bpy.data.collections['HERO BUGGY']; o.location = (x, y, z); o.rotation_euler = (0, 0, radians(deg))


if NAME == 'king':
    toy('Soap Surfer', 47, -1.5, 9.4, .15, .85, frame=8); toy('Found Sign', 99, -1., 9.6, -.1, .75); toy('Bubble Bath Bottle', 116, -.5, 9.8, .1, .75); king('Wipeout', 192, 3, (76, 203, ht(76, 203) + .3), radians(-8))      # last, because he keeps his own frame
if NAME == 'town': toy('Soap Surfer', -56, -1.5, 8.6, -.55, 1.1, frame=8); toy('Found Sign', -24, -.6, 9.3, -.5, 1.); toy('Bubble Bath Bottle', 6, -.5, 9.6, -.45, 1.1)
if NAME == 'flood': king('Ride', 10, 1, (50, 221, w - 1.5), radians(24)); buggy(78, 191, max(w, ht(78, 191)) - .1, 164)
cam = bpy.data.objects.new('here', bpy.data.cameras.new('here')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 5000; cam.data.lens = lens
if eye:
    e = V(eye); g = ht(e.x, e.y); e.z = max(e.z, g + (2.4 if NAME == 'king' else 1.4), w + 3.4); cam.location = e; cam.rotation_euler = (V(to) - e).to_track_quat('-Z', 'Y').to_euler()
for o in mine: o.hide_render = True
s.cycles.device = 'CPU'; s.cycles.samples = SPP; s.cycles.max_bounces = 5; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.render.resolution_x, s.render.resolution_y = 1600, 900; s.render.resolution_percentage = PCT; s.render.image_settings.file_format = 'PNG'
s.render.filepath = os.path.join(ROOT, 'work', 'scene-%s.png' % NAME); print('GO', NAME, 'second', t, 'foot', round(foot), 'height', round(H), 'water', round(w, 1), flush=True); bpy.ops.render.render(write_still=True); print('OUT', NAME, flush=True)
