"""Pictures on the finished dam map, flooded for the last ride: python stage.py [view ...] [percent] [samples] -> work/<view>.png
Reads plughole-whirlpool.blend, the map, the buggy, the tank and the king's board. The view `film` makes the pictures of a short film in work/film."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/whirl.py', encoding='utf8').read())
MAP = os.path.join(ROOT, '..', '..'); FILE = os.getenv('BLEND', ROOT + '/plughole-whirlpool.blend'); WANT = [a for a in sys.argv[1:] if not a.isdigit()]; NUM = [int(a) for a in sys.argv[1:] if a.isdigit()]; NUM += [100, 32][len(NUM):]
SKIP, STRIDE = int(os.getenv('SKIP', '0')), int(os.getenv('STRIDE', '1'));          # to share the film between two runs
PLAN = json.load(open(MAP + '/finale.json')); ride = PLAN['board']; BEGIN = 7.0                       # second of the finale when both clips start

# view: second of the finale, camera, what it looks at (from the middle of the Plughole, at the height of the lake), lens
VIEWS = {
    'ride': (13.7, 'chase', None, 19),
    'camera': (16.0, 'high', None, 24),
    'above': (16.6, (-46, -62, 58), (0, 0, -2), 26),
    'funnel': (16.6, (-15, -25, 17), (3, 6, -4), 24),
    'top': (16.6, (0, -1, 150), (0, 0, 0), 38),
    'before': (13.7, 'chase', None, 19),
    'draining': (47.5, (-46, -62, 40), (0, 0, -3), 28),
    'burp': (55.45, (-15, -25, 17), (0, 0, -3), 24),
}


def seat(t):
    i = max(0, min(len(ride) - 2, int((t - ride[0][0]) / .25))); a, b = V(ride[i][1:]), V(ride[i + 1][1:]); p = a.lerp(b, (t - ride[i][0]) / .25); d = (b - a).normalized(); x = (-d).cross(Z).normalized(); return p - ORIGIN, Matrix((x, -d, x.cross(-d))).transposed()


def film():
    """12 pictures a second: past it on the board, the ferry goes down, and the lake runs out two and a half times as fast."""
    return [('film/a%03d' % i, (12 + i / 12, *VIEWS['camera'][1:])) for i in range(53)] + [('film/b%03d' % i, (14.2 + i / 12, *VIEWS['above'][1:])) for i in range(54)] + [('film/c%03d' % i, (42 + i / 5, *VIEWS['draining'][1:])) for i in range(72)]


def main():
    bpy.ops.wm.open_mainfile(filepath=MAP + '/map-dam.blend'); s = bpy.context.scene; new = s.collection
    def link(path, pick):
        with bpy.data.libraries.load(path) as (a, b): b.objects = [n for n in a.objects if pick(n)]
        for o in b.objects: new.objects.link(o)
        return b.objects
    jade = None
    for o in s.objects:
        n = o.name
        if n.startswith('Lake • jade') and o.type == 'MESH': jade = jade or o.data.materials[0]
        if o.type == 'MESH' and n.startswith(('Ultimate wave', 'Lake •', 'Lake preview', 'King stand-in', 'Garage', 'Tank ', 'Hoop', 'Cache', 'Blowhole')): o.hide_render = True
        if o.type == 'MESH' and hypot(o.location.x - 188, o.location.y - 238) < 34 and o.location.z > 20: o.hide_render = True          # loot is gone by now
        if n.startswith('Drum • sign do-not-pull-plug'): sign = o
    # the lake, with the round gap that the game needs as well
    n = 96; g = bpy.data.meshes.new('lake'); q = [(1100 * cos(tau * i / n), 1100 * sin(tau * i / n), 0) for i in range(n)] + [(21 * cos(tau * i / n), 21 * sin(tau * i / n), 0) for i in range(n)]; g.from_pydata(q, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); g.materials.append(jade); d = g.color_attributes.new('Dye', 'BYTE_COLOR', 'CORNER'); [setattr(c, 'color', (.015, .27, .27, 1)) for c in d.data]; lake = bpy.data.objects.new('lake', g); new.objects.link(lake); lake.location = ORIGIN
    rigs = {o.name: o for o in link(FILE, lambda n: n.startswith('Plughole') and 'LOD' not in n) if o}
    for o in rigs.values():
        if o.parent is None: o.location = ORIGIN
    tank = link(ART + '/water-tank/water-tank.blend', lambda n: n.startswith('HT_') and '0' in n.split('_')[1] and 'Blink' not in n and 'UCX' not in n); root = bpy.data.objects.new('tank', None); new.objects.link(root); root.location = (0, 0, 26)
    for o in tank:
        if o.parent is None: o.parent = root
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    car = bpy.data.objects.new('car', None); new.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = bpy.data.collections['HERO BUGGY']
    board = link(ART + '/bosses/surfer-king/kings-board.blend', lambda n: n == 'Kings_Board'); hold = bpy.data.objects.new('board', None); new.objects.link(hold)
    for o in board: o.parent = hold
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = NUM[1]; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 900, NUM[0]; s.render.use_persistent_data = True; s.view_settings.exposure += .35
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); new.objects.link(c); c.data.clip_end = 5000; s.camera = c; os.makedirs(ROOT + '/work/film', exist_ok=True)
    for v, (t, eye, to, lens) in film()[SKIP::STRIDE] if WANT == ['film'] else [(v, VIEWS[v]) for v in WANT or VIEWS]:
        p, R = seat(min(t, 41)); late = t >= 42; car.hide_render = hold.hide_render = late; car.matrix_world = Matrix.Translation(ORIGIN + p + R.col[2] * .12) @ R.to_4x4(); hold.matrix_world = Matrix.Translation(ORIGIN + p) @ R.to_4x4(); lake.location.z = float(np.interp(t, *zip(*PLAN['water_level'])))
        for k, clip in (('PlugholeWhirl_Rig', 'Whirl_Empty' if late else 'Whirl_Loop'), ('PlugholeToys_Rig', 'Toys_Empty' if late else 'Toys_Loop')):
            for a in rigs[k].animation_data.nla_tracks: a.mute = a.name != clip; a.strips[0].repeat = TOYS / LOOP if a.name == 'Whirl_Loop' else 1
        f = round((t - 42) * FPS if late else (t - BEGIN) * FPS % TOYS) + 1
        sign.hide_render = not late               # its top would stick out of the water
        for o in rigs.values(): o.hide_render = v == 'before'
        s.frame_set(f + 1); s.frame_set(f); c.data.lens = lens
        if eye == 'chase': d = -R.col[1]; eye = p - d * 11.5 + Z * 5.2; to = p + d * 12 + Z * 2.4 - V((p.x, p.y, 0)).normalized() * 5.5
        elif eye == 'high': d = -R.col[1]; out = V((p.x, p.y, 0)).normalized(); eye = p - d * 20 + out * 5 + Z * 13; to = p * .62 + d * 9
        c.location = ORIGIN + V(eye); c.rotation_euler = (V(to) - V(eye)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = ROOT + '/work/%s.png' % v; bpy.ops.render.render(write_still=True); print('OUT', v, flush=True)


main()
