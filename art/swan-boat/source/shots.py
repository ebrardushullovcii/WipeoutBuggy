"""The pictures: shots.py <name> [percent] [samples] [output folder]. Always from the finished .blend files.
On the beach: hero (next to the buggy), chase, takeoff, weapons. In front of a plain wall: whole face crown wings pit sign bow wheel pedals moves board board-front frog ghost ghost-back ghost-face racks lods."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
a = sys.argv[1:]; NAME = a[0]; PCT, SPP = int((a + [50] * 2)[1]), int((a + [16] * 3)[2]) if len(a) > 2 else 16; OUT = a[3] if len(a) > 3 else ROOT + '/work'; D = bpy.data
BEACH = NAME in ('hero', 'chase', 'takeoff', 'weapons')
if BEACH: bpy.ops.wm.open_mainfile(filepath=ART + '/hero-buggy/buggy.blend', load_ui=False)
else: bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; ACT = D.collections.new('Shot'); S.collection.children.link(ACT)


def bring(path, want=lambda n: True, acts=lambda n: False):
    with D.libraries.load(path) as (x, y): y.objects = [n for n in x.objects if want(n)]; y.actions = [n for n in x.actions if acts(n)]
    o = [q for q in y.objects if q]; [ACT.objects.link(q) for q in o]; return o, y.actions


def freeze(obs, inv=Matrix()):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in obs:
        if o.type == 'MESH' and not o.hide_render: e = o.evaluated_get(dg); m = D.meshes.new_from_object(e, depsgraph=dg); m.transform(inv @ e.matrix_world); out.append(m)
    return out


def put(ms, M, parent=None):
    for m in ms: o = D.objects.new(m.name, m); ACT.objects.link(o); o.parent = parent; o.matrix_local = M


def swan(M=Matrix(), who='nana-nitro', frame=10, weapons=(), file='swan-boat.blend', **k):
    """The swan with a driver, a pose and weapons on their first free places from places.json. Gives an empty that carries it."""
    names = {}; W = json.load(open(ROOT + '/places.json'))['parts'] if weapons else {}
    for n in weapons:
        for i, p in enumerate(W[n]['places']):
            if not any('%s %d' % (m, j + 1) in p['blocked_by'] for m, j in names.items()): names[n] = i; break
    racks = {r for n, i in names.items() for r in W[n]['places'][i].get('needs', ())}; o, _ = bring(ROOT + '/' + file, lambda n: n != 'Swan' and not n.startswith('Spot') and (not n.startswith('Rack_') or n in racks or NAME == 'racks')); O = {q.name.split('.')[0]: q for q in o if q.type == 'MESH'}; root = D.objects.new('Swan root', None); ACT.objects.link(root)
    for q in O.values(): q.parent = None; q.hide_render = False
    parts = {n: q for n, q in O.items() if not n.startswith('Rack_')}; Q = pose({}, **k)
    for n, q in O.items(): q.parent = root; q.matrix_parent_inverse = Matrix(); q.matrix_basis = Q.get(n, Matrix())
    if who:
        o, acts = bring(ART + '/drivers/%s/%s.blend' % (who, who), acts=lambda n: n.endswith('Drive')); rig = next(q for q in o if q.type == 'ARMATURE'); skin = [q for q in o if q.type == 'MESH' and q.find_armature() == rig]; rig.animation_data.use_nla = False; rig.animation_data.action = acts[0]; rig.animation_data.action_slot = acts[0].slots[0]; S.frame_set(frame); ms = freeze(skin); D.batch_remove(o); put(ms, T(C), root)
    for n, i in names.items():
        p = W[n]['places'][i]; spots_ = W[n].get('each') if i == 0 and W[n].get('each') else [p]
        for j, q in enumerate(spots_): put(weapon(n), T(V(q['at'])) @ RT(radians(q['turn_z']), 4, 'Z') @ Matrix.Scale(.62, 4), root)
    root.matrix_world = M; bpy.context.view_layer.update(); return root


def weapon(n):
    P_ = {}; exec(open(ART + '/more-weapons/source/place_list.py', encoding='utf8').read(), P_); Q = P_['PARTS'][n]; path = next(f for f, ns in P_['FILES'].items() if n in ns); o, _ = bring(ART + '/' + path); r = next(q for q in o if q.name.split('.')[0] == Q['root']); kids = [r, *r.children_recursive]; tr = sorted({t.name for q in kids if q.animation_data for t in q.animation_data.nla_tracks}); c = next((t for t in tr if 'Idle' in t or 'Wait' in t or 'Rest' in t), tr[0]) if tr else ''
    for q in kids:
        if q.animation_data: [setattr(t, 'mute', t.name != c) for t in q.animation_data.nla_tracks]
    S.frame_set(1); ms = freeze([q for q in kids if not any(k in q.name for k in ('RoofArms', 'BumperArms', 'HitchArms', 'Beam', '_LOD'))], r.matrix_world.inverted()); D.batch_remove(o); return ms


def camera(p, t, lens=50, fstop=0, fov=None):
    c = D.cameras.new('shot'); o = D.objects.new('shot', c); ACT.objects.link(o); S.camera = o; o.location = p; o.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 3000; c.lens = lens
    if fov: c.angle = radians(fov)
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (V(t) - V(p)).length


def render(px=(1600, 1000), name=None):
    gpu(S, SPP); S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.use_adaptive_sampling = True; S.cycles.texture_limit_render = 'OFF' if not BEACH else '4096'; S.render.resolution_x, S.render.resolution_y = px; S.render.resolution_percentage = PCT; S.render.image_settings.file_format = 'PNG'
    for k_ in dir(S.render):
        if k_.startswith('use_stamp'): setattr(S.render, k_, False)          # no private folder paths in the pictures
    S.render.filepath = OUT + '/' + (name or NAME) + '.png'; os.makedirs(OUT, exist_ok=True); bpy.ops.render.render(write_still=True); print('RESULT picture', name or NAME, flush=True)


def wall(at, r, col='a9c9d4', floor=0.):
    """Warm key light from the front left, cool rim from behind, and one colour that floor and wall share."""
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .05; w = D.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .80, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .62; az = S.camera.rotation_euler.z
    def sun(e, col_, ang, el, turn): l = D.lights.new('sun', 'SUN'); l.energy = e; l.angle = ang; l.color = col_; o = D.objects.new('sun', l); ACT.objects.link(o); o.rotation_euler = (radians(90 - el), 0, az + radians(turn))
    sun(3.6, (1, .92, .80), .09, 46, -42); sun(1.6, (.70, .88, 1), .3, 28, 160); sun(.7, (1, .86, .84), .6, 18, 62)
    n = 40; q = [(-60, 0), (4, 0)] + [(4 + 10 * sin(t), 10 - 10 * cos(t)) for t in np.linspace(.1, pi / 2, 12)] + [(14, 60)]; f = V((-sin(az), cos(az), 0)); s_ = f.cross(Z); m = D.meshes.new('wall'); m.from_pydata([V((at[0], at[1], floor)) + f * d * max(1, r) + Z * h * max(1, r) + s_ * x * 90 for d, h in q for x in (-1, 1)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(q) - 1)]); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); o = D.objects.new('wall', m); ACT.objects.link(o); M_ = D.materials.new('wall'); M_.use_nodes = True; M_.node_tree.nodes['Principled BSDF'].inputs[0].default_value = rgb(col); M_.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .85; m.materials.append(M_)


def close(p, t, lens=60, px=(1600, 1000), name=None, r=1., **k): camera(p, t, lens, **k); wall(t, r); render(px, name)


def rigged(path, rig, clip, f, keep, M=Matrix()):
    o, _ = bring(path, keep); r = next(q for q in o if q.name.split('.')[0] == rig); [setattr(t, 'mute', t.name != clip) for t in r.animation_data.nla_tracks]; r.animation_data.action = None; S.frame_set(f); bpy.context.view_layer.update(); return r, o


def surf(f=9):
    r, o = rigged(ROOT + '/swan-boat-board.blend', 'Swan Boat board rig', 'Board_Surf', f, lambda n: n.startswith(('Swan Boat', 'Board', 'Wake'))); r.location = (0, 0, 0); bpy.context.view_layer.update(); b = r.pose.bones['car']; return b.matrix @ b.bone.matrix_local.inverted()


def ghost(clip='Ghost_Drift', f=1):
    rigged(ROOT + '/swan-boat-ghost.blend', 'Ghost_SwanBoat_Rig', clip, f, lambda n: n.startswith('Ghost') and 'LOD' not in n); o, _ = bring(ROOT + '/swan-boat.blend', lambda n: n.startswith('Wheel_') or n == 'Swan')


if BEACH:
    car = D.collections['HERO BUGGY']; car.hide_render = NAME != 'hero'; stage = D.objects['Shoreline • turntable']
    def face(loc, k=1.35): stage.rotation_euler.z = math.atan2(loc[0], -loc[1]); stage.scale = (k, k, k)
    if NAME == 'hero':
        swan(steer=14, neck=((3, 0), (4, 1), (12, -2)), roll=4, tail=(8, 4), sign=6, crown=(3, 0)); e = D.objects.new('b', None); ACT.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = car; e.matrix_world = T(V((4.1, -1.2, 0))) @ RT(radians(-14), 4, 'Z')
        for c in S.collection.children:
            if c == car: S.collection.children.unlink(c)
        L = (-7.4, -7.4, 2.7); camera(L, (1.25, 0, 1.38), 44, 7); face(L)
    if NAME == 'chase': swan(neck=((-3, 0), (-4, 0), (-16, 0)), tail=(6, 5), sign=7, pedals=70, steer=6); L = (0, 6.6, 3.45); camera(L, (0, -2.4, 1.25), fov=78); face(L)
    if NAME == 'takeoff': k = takeoff(.415); k['lift'] = (-.12,) * 4; k['crown'] = (12, -6); swan(T(V((0, 0, 1.75))) @ RT(radians(-9), 4, 'X') @ RT(radians(7), 4, 'Y'), 'big-tuna', **k); L = (-3.6, -9.6, 1.7); camera(L, (0, 0, 2.95), 42, 9); face(L, 1.75)
    if NAME == 'weapons': swan(weapons=('BeachBlaster', 'Octopus', 'Rex', 'Tuba', 'Flamingo', 'Arcade'), who='sir-floats', steer=8); L = (-6.2, 6.6, 3.7); camera(L, (-.1, .1, 1.40), 50); face(L)
    render()
elif NAME == 'whole': swan(who='tina-torque', steer=12, neck=((3, 0), (4, 0), (10, 0)), roll=3); close((-6.2, -7.6, 2.7), (.05, .1, 1.52), 60, (1800, 1200))
elif NAME == 'side': swan(who='professor-puddle'); close((-11, 0, 1.7), (0, .12, 1.45), 62, (1800, 1050))
elif NAME == 'back': swan(who='lucky-lou', tail=(8, 4)); close((5.0, 7.6, 3.2), (.05, .1, 1.48), 60, (1800, 1200))
elif NAME == 'face': swan(who=None); close((-1.95, -4.15, 2.75), (.02, -1.86, 2.63), 85, (1800, 1350))
elif NAME == 'profile': swan(who=None, neck=((0, 0), (0, 0), (0, 4)), beak=20, lids=(-22, -22)); close((-4.4, -3.4, 2.65), (0, -1.86, 2.52), 90, (1800, 1350))
elif NAME == 'wing': swan(who=None); close((-4.3, .9, 1.75), (-1.05, .32, 1.06), 62, (1800, 1200))
elif NAME == 'wings-open': swan(who='pinchy', out=(90, 90), flat=(90, 90), flap=(16, 16), bend=(12, 12), beak=22, lids=(-20, -20), neck=((0, 6), (0, 4), (0, 2))); close((-5.0, 7.4, 4.6), (0, 0, 1.45), 55, (1800, 1200))
elif NAME == 'pit': swan(who=None, pedals=30); close((-.9, 2.35, 3.0), (.03, -.32, 1.1), 48, (1800, 1350))
elif NAME == 'pedals': swan(who=None, pedals=30); close((-.95, .55, 2.15), (0, -.55, 1.18), 58, (1800, 1350))
elif NAME == 'sign': swan(who=None, sign=5); close((-1.3, 5.4, 1.55), (.05, 2.1, .82), 62, (1800, 1350))
elif NAME == 'bow': swan(who=None); close((-2.7, -5.1, 1.75), (-.05, -1.75, .92), 58, (1800, 1350))
elif NAME == 'wheel': swan(who=None, steer=-12); close((-3.0, -2.75, .55), (-.75, -1.28, .42), 72, (1800, 1350))
elif NAME == 'racks': swan(who=None); close((-5.4, 6.8, 4.3), (0, 0, 1.15), 42, (1800, 1200))
elif NAME == 'lods':
    swan(who=None)
    for i, n in enumerate((1, 2)):
        o, _ = bring(ROOT + '/swan-boat-lods.blend', lambda q: q.endswith('LOD%d' % n)); [setattr(q, 'location', (3.3 * (i + 1), 0, 0)) for q in o if q.name.startswith('Swan_LOD')]
    close((-4.4, -11.5, 3.4), (3.3, 0, 1.3), 50, (2000, 1000))
elif NAME in ('board', 'board-front', 'frog'):
    M = surf(8); swan(M, 'nana-nitro', neck=((4, 0), (6, 2), (24, 6)), roll=-3); P_ = {'board': ((-3.6, 9.0, 4.3), (-.1, .75, .55), 40), 'board-front': ((-6.6, -8.0, 3.9), (0, .1, .8), 46), 'frog': ((-1.5, 6.6, 2.0), (-.66, 3.25, .12), 58)}[NAME]; camera(*P_); wall(P_[1], 1, '2f8fa3', -.18); render((1800, 1350) if NAME == 'frog' else (1800, 1200))
elif NAME.startswith('ghost'): ghost(*(('Ghost_Boo', 6) if NAME == 'ghost-boo' else ('Ghost_Drift', 1))); P_ = {'ghost': ((-5.2, -7.0, 2.8), (0, -.1, 1.45), 50), 'ghost-back': ((4.4, 7.4, 3.0), (0, .1, 1.35), 50), 'ghost-face': ((-1.7, -5.0, 2.85), (0, -1.8, 2.45), 70), 'ghost-boo': ((-5.2, -7.0, 2.8), (0, -.1, 2.0), 42)}[NAME]; camera(*P_); wall(P_[1], 1, '41557f'); S.view_settings.exposure = -.55; render((1800, 1350 if 'face' in NAME else 1200))
elif NAME == 'moves':
    for i, t in enumerate((.0, .10, .24, .34, .58, .97)): k = takeoff(t); swan(T(V((6.2 * i, 0, 0))), None, **k)
    close((15.5, -44, 6), (15.5, 0, 1.5), 41, (2600, 560))
