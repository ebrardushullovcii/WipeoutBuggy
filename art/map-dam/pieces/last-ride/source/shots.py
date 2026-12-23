"""Pictures on the finished map, in the last minute: the lake is back, the car stands on the king's golden board.

python shots.py <view> [percent] [samples] [folder]        views: see VIEWS at the end"""
import json
from kit import *

VIEW, PCT, SPP, OUT = (sys.argv[1:] + ['50', '16', 'work'][len(sys.argv) - 2:])[:4]
DATA = json.load(open(os.path.join(HOME, 'last-ride.json'))); RIDE = json.load(open(os.path.join(ART, 'map-dam', 'finale.json'))); B = np.array(RIDE['board']); W = np.array(RIDE['water_level'])
where = lambda t: V([float(np.interp(t, B[:, 0], B[:, i])) for i in (1, 2, 3)]); level = lambda t: float(np.interp(t, W[:, 0], W[:, 1]))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ART, 'map-dam', 'map-dam.blend'), load_ui=False); s = bpy.context.scene; COL = s.collection


def heading(t): d = where(t + .1) - where(t - .1); d.z = 0; return d.normalized()
def yaw(d): return atan2(d.x, -d.y)                     # turns -Y into d
def bring_objects(file, want):
    with bpy.data.libraries.load(os.path.join(ART, file)) as (a, b): b.objects = [n for n in a.objects if want(n)]
    for o in b.objects: COL.objects.link(o)
    return {o.name.split('.')[0]: o for o in b.objects}
def put(mesh, M, name='put'): o = bpy.data.objects.new(name, mesh); COL.objects.link(o); o.matrix_world = M; return o


# ---- the lake at second 26, the king gone, the big wave spent
def water(z):
    keep = None
    for o in list(s.objects):
        if o.name.startswith(('Ultimate wave', 'King stand-in')): o.hide_render = True
        if o.name.startswith('Lake • jade'):
            if o.name.endswith('1'): keep = o
            else: o.hide_render = True
        if o.name.startswith('Lake preview'): o.hide_render = True
    c = (.015, .27, .27, 1)
    g = bpy.data.meshes.new('flood'); g.from_pydata([(-1100, -640, z), (1100, -640, z), (1100, 1100, z), (-1100, 1100, z)], [], [(0, 1, 2, 3)]); g.materials.append(keep.data.materials[0]); d = g.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='CORNER'); [setattr(q, 'color', c) for q in d.data]; put(g, Matrix(), 'flood'); keep.hide_render = True


def tank():
    """The real tank instead of the plain one, as in ../../../source/look_photo.py."""
    with bpy.data.libraries.load(os.path.join(ART, 'water-tank', 'water-tank.blend')) as (a, b): b.objects = [n for n in a.objects if n.startswith('HT_') and '0' in n.split('_')[1] and 'Blink' not in n]
    root = bpy.data.objects.new('tank here', None); COL.objects.link(root); root.location = (0, 0, 26)
    for o in b.objects:
        if o.type == 'MESH' and not o.name.startswith('HT_S0123_UCX'): COL.objects.link(o)
        if o.parent is None: o.parent = root
    for o in s.objects:
        if o.name.startswith(('Garage', 'Tank ')) and o.type == 'MESH': o.hide_render = True


with bpy.data.libraries.load(os.path.join(HOME, 'work', 'props.blend')) as (a_, b_): b_.meshes = a_.meshes                # from props.py
PROP = {m.name: m for m in b_.meshes}; WHO = ('bo', 'coco', 'finn', 'june', 'kip', 'luna')


def surfer(who, action, frame, M): return put(PROP['%s|%s|%d' % (who, action, frame)], M, who)
def piece(name, M, frame=7, action=None, rider='Lift_Wait', rf=17):
    m = PROP['%s|%s|%d' % (name, action or ('Ring_Bob' if 'Ring' in name else 'Lift_Bob'), frame)]; o = put(m, M, name)
    if 'seat' in m and rider: q = m['seat']; surfer(m['who'], rider, rf, M @ Matrix([q[i * 4:i * 4 + 4] for i in range(4)]))
    return o
def place(e, **k): return piece(e['mesh'], Matrix.Translation((e['x'], e['y'], level(e['second']))) @ rot('Z', e['yaw']), **k)


def board(t, slide=0., riders=0, wave=True, up=0.):
    """The king's board with the car, his wave underneath, and everybody who has been picked up so far."""
    d = heading(t); right = V((d.y, -d.x, 0)); p = where(t) + right * slide + V((0, 0, up)); M = Matrix.Translation(p) @ Matrix.Rotation(yaw(d), 4, 'Z')
    o = bring_objects('bosses/surfer-king/kings-board.blend', lambda n: n == 'Kings_Board')['Kings_Board']; o.matrix_world = M
    with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy', 'buggy.blend')) as (a, b): b.collections = ['HERO BUGGY']
    car = bpy.data.objects.new('car', None); COL.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = bpy.data.collections['HERO BUGGY']; car.matrix_world = M @ at(0, .1, .06)
    if wave:                                            # a wake of foam, only for the picture. In the game his own wave carries the board
        b_ = Batch(); r = brush.Random(2); z = level(t) - p.z
        for k in (-1, 1):
            for i in range(120): y = -4.6 + 13 * (i / 120) ** 1.1; q = r.uniform(.12, .42) * (1 + .5 * (y + 4.6) / 13); b_.ball((k * (1.15 + min(1.15, .55 * (y + 5)) + .17 * max(0, y) + r.uniform(-.25, .45 + .05 * max(0, y))), y, z + r.uniform(-.1, .12)), (q, q, q * .7), mix(FOAM, 'bfe6e4', r.uniform(0, .7)), 8, 5)
        o = b_.object('wake', materials()); o.matrix_world = M
    for i, (who, seat) in enumerate(list(zip(('surfer-coco', 'surfer-kip', 'surfer-luna', 'surfer-june', 'surfer-bo', 'surfer-finn'), DATA['seats']))[:riders]): surfer(who, 'Lift_Party', (1, 9, 17, 25, 33, 39)[i], M @ at(seat['x'], seat['y'], seat['z']) @ rot('Z', seat['yaw']) @ rot('X', seat['pitch']))
    return M


def crowd(M, z, spots, seed=3):
    """The others ride along. spots: metres to the right of the board and metres ahead."""
    r = brush.Random(seed); 
    for i, (x, y) in enumerate(spots):
        q = M @ V((-x, -y, 0)); kind = ('Wave_Cheer', 'Wave_Belly', 'Wave_Cheer', 'Wave_Cheer')[i % 4]; surfer('surfer-' + WHO[(i * 5 + i // 6) % 6], kind, r.choice((1, 9, 17, 25, 33)), Matrix.Translation((q.x, q.y, z - .12)) @ M.to_3x3().to_4x4() @ rot('Z', r.uniform(-12, 12)))


def camera(eye, look, lens=24):
    c = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); COL.objects.link(c); s.camera = c; c.data.lens = lens; c.data.clip_end = 4000; c.data.clip_start = .1; c.location = eye; c.rotation_euler = (V(look) - V(eye)).to_track_quat('-Z', 'Y').to_euler()


def shoot(name, w=1600, h=900):
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(SPP); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = int(PCT); s.render.image_settings.file_format = 'PNG'
    os.makedirs(os.path.join(HOME, OUT), exist_ok=True); s.render.filepath = os.path.join(HOME, OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('OUT', s.render.filepath, flush=True)


E_ = {e['second']: e for e in DATA['places']}; EXP = float(os.getenv('EXP', .35)); s.view_settings.exposure += EXP
def ahead(*q): [place(E_[t], frame=f) for t, f in q]


def rings():
    """What the player sees at second 23: a ring on the left, two passengers so far, the others all around."""
    t = 23.; water(level(t)); M = board(t, 1., 3); ahead((24, 1), (26, 21), (28, 29), (30, 13), (32, 7), (34, 37))
    crowd(M, level(t), [(-6.5, 5), (6.8, 6), (9.5, 11), (-11, 12), (13, 17), (4.5, 19), (-3, 27), (9, 25), (17, 27), (-17, 25), (12, 36), (4, 44), (22, 40), (-22, 44), (15, 55), (-9, 60), (6, 70), (27, 62)]); camera(M @ V((-.6, 11.2, 4.7)), M @ V((-1.6, -14, 1.2)), 22); shoot('rings')
def lifts():
    """Second 29: over the roofs of the town, June wants a lift on the left, the tank and the dam ahead."""
    t = 29.35; water(level(t)); tank(); M = board(t, -1.5, 3); ahead((30, 1), (32, 13), (34, 37))
    crowd(M, level(t), [(7, 4), (9.5, 9.5), (5, 14), (13, 15), (-15, 8), (8, 22), (17, 24), (1, 28), (-7, 36), (12, 33), (22, 34), (3, 44), (-14, 47), (16, 48), (9, 60), (-5, 64)]); camera(M @ V((.4, 11.2, 4.6)), M @ V((-1.0, -14, 1.7)), 22); shoot('lifts')


VIEWS = {'rings': rings, 'lifts': lifts}
if __name__ == '__main__': VIEWS[VIEW]()
