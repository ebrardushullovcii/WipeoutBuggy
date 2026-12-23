"""One picture per run, so every job stays short: shots.py <scene> [percent] [samples] [out folder].   Reads the sibling art folders, never writes to them.
Beach: hero behind weapons weapons-back driversA driversB surf ghost.   Plain: side face back dash canopy ring wheel under, and the ring as plain squash puffed pushed-side.   Coast map: coast.   With weapons: run weapons.py first."""
import sys, os, random, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
a = sys.argv[sys.argv.index('--') + 1:]; NAME = a[0]; PCT, SPP = int((a + [45] * 2)[1]), int(a[2]) if len(a) > 2 else 12; OUT = os.path.join(ROOT, a[3] if len(a) > 3 else 'work'); FILE = os.path.join(ROOT, 'bumper-car.blend'); D = bpy.data
DRIVERS = ('nana-nitro', 'captain-crumbs', 'big-tuna', 'dj-coconut', 'pinchy', 'professor-puddle', 'tina-torque', 'lucky-lou', 'sir-floats', 'kevin-the-intern'); ran = random.Random(7); U = ran.uniform; RZ = lambda d: RT(radians(d), 4, 'Z')
BEACH = NAME in ('hero', 'behind', 'driversA', 'driversB', 'surf', 'ghost') or NAME.startswith('weapons')
if NAME == 'coast':
    k, i = 2, 262; cut = ROOT + '/work/place_%d_%d.blend' % (k, i)
    if not os.path.exists(cut):         # a light working copy of this stretch of road
        bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False); q = D.objects['SurferPath_0%d' % k].data.splines[0].points[i].co.to_3d(); gone = []
        for o in D.objects:
            if o.type != 'MESH': continue
            c = sum((o.matrix_world @ V(b) for b in o.bound_box), V()) / 8; r = max(o.dimensions) / 2
            if (c - q).xy.length - r > (48 if r < 1.2 else 75 if r < 2.5 else 150 if r < 8 else 400): gone.append(o)
        D.batch_remove(gone); D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=cut, compress=False)
    else: bpy.ops.wm.open_mainfile(filepath=cut, load_ui=False)
elif BEACH: bpy.ops.wm.open_mainfile(filepath=ART + '/hero-buggy/buggy.blend', load_ui=False)
else: reset()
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
    out = []
    for m in ms: o = D.objects.new(m.name, m); ACT.objects.link(o); o.parent = parent; o.matrix_local = M; out.append(o)
    return out


def driver(name, frame=10):
    o, acts = bring(ART + '/drivers/%s/%s.blend' % (name, name), acts=lambda n: n.endswith('Drive')); rig = next(q for q in o if q.type == 'ARMATURE'); skin = [q for q in o if q.type == 'MESH' and q.find_armature() == rig]
    rig.animation_data.use_nla = False; rig.animation_data.action = acts[0]; rig.animation_data.action_slot = acts[0].slots[0]; S.frame_set(frame); ms = freeze(skin); D.batch_remove(o); return ms


def car(M=Matrix(), who='nana-nitro', frame=10, load='', **k):
    o, _ = bring(FILE, lambda n: 'LOD' not in n and not n.startswith('Spot') and n not in ('Bumper', 'PoleTip')); O = {q.name.split('.')[0]: q for q in o if q.type == 'MESH'}; root = D.objects.new('Car root', None); ACT.objects.link(root); racks = set()
    for q in O.values(): q.parent = None; q.rotation_mode = 'QUATERNION'
    W_ = pose(O, **k)
    for n, q in O.items(): q.parent = root; q.matrix_parent_inverse = Matrix(); q.matrix_basis = W_[n]
    if who: put(driver(who, frame), T(C), root)
    if load:
        p, _ = bring(ROOT + '/work/weapons_%s.blend' % load)
        for q in p:
            if q.type == 'MESH': q.parent = root; q.matrix_parent_inverse = Matrix()
            else: racks.add(q.name[5:].split('.')[0])
    for n, q in O.items(): v = not n.startswith('Rack_') or n in racks; q.hide_render = not v; q.hide_set(not v)
    root.matrix_world = M; bpy.context.view_layer.update(); return O, W_


def sparks(p, n=9, size=.34, seed=3):
    """What the game's effect could look like: little yellow bolts that jump off the ball."""
    r = random.Random(seed); m = glow('Spark', 'ffe14a', 9); mb = Mesh()
    for i in range(n):
        t = r.uniform(0, tau); u = r.uniform(-.5, 1); d = V((cos(t) * sqrt(max(0, 1 - u * u)), sin(t) * sqrt(max(0, 1 - u * u)), u)); s = d.orthogonal().normalized(); L = size * r.uniform(.6, 1.2); q = p + d * .11; w = .05; mb.tube([q, q + d * L * .42 + s * w, q + d * L * .50 - s * w * .7, q + d * L], [.016, .015, .013, .003], m, 5)
    o = mb.build('sparks'); [c.objects.unlink(o) for c in list(o.users_collection)]; ACT.objects.link(o); return o


def camera(p, t, lens=None, fstop=0, focus=None):
    c = D.cameras.new('shot'); o = D.objects.new('shot', c); ACT.objects.link(o); S.camera = o; o.location = p; o.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 3000; c.lens = lens
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (V(t) - V(p)).length


def render(px=(1600, 1000), name=None):
    gpu(S, SPP); S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.use_adaptive_sampling = True; S.cycles.texture_limit_render = '4096' if not BEACH and NAME != 'coast' else '2048'; S.render.resolution_x, S.render.resolution_y = px; S.render.resolution_percentage = PCT; S.render.image_settings.file_format = 'PNG'; S.render.use_persistent_data = False
    for k_ in dir(S.render):
        if k_.startswith('use_stamp'): setattr(S.render, k_, False)        # no private folder paths in the pictures
    S.render.filepath = OUT + '/' + (name or NAME) + '.png'; os.makedirs(OUT, exist_ok=True); bpy.ops.render.render(write_still=True); print('RESULT picture', name or NAME, flush=True)


def plain(az):
    """A light blue room without corners, a warm key light, a cool fill and a rim. It turns with the camera."""
    n = 20; prof = [(9, 0)] + [(-9 - 4 * sin(t), 4 - 4 * cos(t)) for t in [pi / 2 * i / n for i in range(n + 1)]] + [(-13, 16)]; me = D.meshes.new('room'); me.from_pydata([(x, -y, z) for y, z in prof for x in (-26, 26)], [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(prof) - 1)]); me.shade_smooth(); o = D.objects.new('room', me); ACT.objects.link(o)
    m = D.materials.new('room'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = rgb('8fc3d6'); b.inputs['Roughness'].default_value = .9; me.materials.append(m); w = D.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.78, .88, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    rig = D.objects.new('rig', None); ACT.objects.link(rig); o.parent = rig; rig.rotation_euler.z = radians(az)
    for p, e, col, size in (((-4.5, -5.5, 6.5), 620, (1, .93, .82), 3), ((6, -4, 2.5), 180, (.75, .88, 1), 4), ((1.5, 6.5, 6), 420, (1, 1, 1), 3)): l = D.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size; l.energy = e; l.color = col; q = D.objects.new('L', l); ACT.objects.link(q); q.parent = rig; q.location = p; q.rotation_euler = (V((0, 0, 1)) - V(p)).to_track_quat('-Z', 'Y').to_euler()
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .1


def look(az, el, dist, target, lens=60, fstop=0): plain(az); e, z = radians(el), radians(az); p = V(target) + V((sin(z) * cos(e), -cos(z) * cos(e), sin(e))) * dist; camera(p, target, lens, fstop)


SHAPES = dict(plain={}, squash=bump(.13), puffed=ding(1.1)); SHAPES['pushed-side'] = dict(ring=dict(Squash_Right=1), pole=(180, 9))


def play(rig, clip, f):
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    S.frame_set(f); bpy.context.view_layer.update()


def buggy(M): e = D.objects.new('b', None); ACT.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = D.collections['HERO BUGGY']; e.matrix_world = M


if NAME != 'coast' and BEACH:
    hb = D.collections['HERO BUGGY']; hb.hide_render = NAME != 'hero'; stage = D.objects['Shoreline • turntable']
    def face(loc, k=1.35): stage.rotation_euler.z = math.atan2(loc[0], -loc[1]); stage.scale = (k, k, k)
    if NAME == 'hero':
        car(RZ(4), 'nana-nitro', 10, steer=16, pole=(60, 4), bell=(0, 18)); buggy(T(V((3.7, .9, 0))) @ RZ(-16))
        for c in S.collection.children:
            if c == hb: S.collection.children.unlink(c)
        L = (-5.2, -6.6, 2.45); camera(L, (.95, .1, 1.18), 45, 7, 7.4); face(L)
    elif NAME == 'behind': car(who='captain-crumbs', steer=-14, pole=(20, 4)); L = (-3.7, 5.6, 2.9); camera(L, (.05, .1, 1.42), 38, 8); face(L)
    elif NAME == 'surf':                # on its piece of fairground floor, out on the sea
        L = (0, 9, 2); face(L); bpy.context.view_layer.update(); up = json.load(open(ROOT + '/bumper-car-board.json'))['boards']['Bumper Car']['water_below_wheels']; W = T((0, -11, up)) @ RZ(212); o, _ = bring(ROOT + '/bumper-car-board.blend', lambda n: 'Bumper Car' in n); rig = next(q for q in o if q.type == 'ARMATURE'); rig.matrix_world = W; play(rig, 'Board_Surf', 9); b = rig.pose.bones['car']; car(W @ b.matrix @ b.bone.matrix_local.inverted(), 'sir-floats', 13, pole=(100, 4), bell=(90, 15)); camera((-1.6, -3.2, 2.7), (.1, -11, 1.25), 38)
    elif NAME == 'ghost':               # the sheet where the car was, on the car's own wheels
        L = (-4.4, -6.4, 2.5); face(L); o, _ = bring(ROOT + '/bumper-car-ghost.blend', lambda n: 'BumperCar' in n and 'LOD' not in n); g = next(q for q in o if q.name == 'Ghost_BumperCar'); rig = next(q for q in o if q.type == 'ARMATURE'); play(rig, 'Ghost_Drift', 12); g.matrix_world = T((-1.35, -.2, 0)) @ RZ(-8); O, W_ = car(T((-1.35, -.2, 0)) @ RZ(-8), None, steer=10)
        for n, q in O.items(): q.hide_render = not n.startswith('Wheel')
        car(T((2.75, .5, 0)) @ RZ(-14), 'nana-nitro', steer=-8); camera(L, (.55, 0, 1.3), 36)
    elif NAME.startswith('weapons'): car(who='kevin-the-intern', load=NAME); L = (-4.3, 5.6, 3.5) if 'back' in NAME else (-4.2, -5.7, 3.1); camera(L, (0, .15, 1.38), 42); face(L)
    else:
        car(who=None, steer=6); L = (-1.5, -4.6, 2.5); camera(L, (-.10, -.1, 1.38), 55, 6, 4.6); face(L)          # five drivers in one go, the car is only loaded once
        for who in DRIVERS[:5] if NAME[-1] == 'A' else DRIVERS[5:]:
            was = set(ACT.objects); put(driver(who, 13), T(C)); render(name='driver-' + who); D.batch_remove([o for o in ACT.objects if o not in was])
        sys.exit(0)
    render()
elif NAME != 'coast':
    if NAME == 'side': car(who=None); look(90, 6, 11, (0, .05, 1.48), 62)
    elif NAME == 'face': car(who=None); look(-24, 14, 5.2, (0, -.75, .92), 62)
    elif NAME == 'back': car(who=None); look(160, 22, 5.2, (0, .80, .98), 62)
    elif NAME == 'dash': car(who=None); plain(180); camera((.10, .18, 1.66), (.13, -.55, .90), 20)
    elif NAME == 'canopy': O, W_ = car(who=None, bell=(90, 24)); sparks(W_['PoleTop'] @ (TIP + Y * .02 - JOINT)); look(38, -12, 4.6, (.52, .45, 2.42), 62)
    elif NAME == 'ring': car(who=None); look(-62, 20, 3.4, (-.95, -.55, .60), 60)
    elif NAME == 'wheel': car(who=None, steer=-20); look(-52, -3, 2.6, (-.62, -.80, .30), 60)
    elif NAME in SHAPES: car(who='big-tuna', **SHAPES[NAME]); look(-62, 24, 9.8, (0, 0, 1.5), 56)
    elif NAME == 'under': car(who=None); plain(-30); D.objects['room'].hide_render = True; camera((-2.4, -3.6, -2.2), (0, 0, .45), 50)
    render()
else:
    GR = D.objects['Sunbreak • ground']
    def height(x, y): ok, p, n, f = GR.ray_cast(V((x, y, 90)), V((0, 0, -1))); return p.z if ok else 0
    on = lambda p, dz=0: V((p[0], p[1], height(p[0], p[1]) + dz)); yaw = lambda d: math.degrees(math.atan2(d.y, d.x)) + 90
    def tilt(x, y, e=1.0): n = V((height(x - e, y) - height(x + e, y), height(x, y - e) - height(x, y + e), 2 * e)).normalized(); return Z.rotation_difference(n).to_matrix().to_4x4()
    q = [p.co.to_3d() for p in D.objects['SurferPath_02'].data.splines[0].points]; p0 = q[262]; d = q[266] - q[258]; d.z = 0; d.normalize(); side = V((d.y, -d.x, 0)); at = lambda along, across, dz=0: on(p0 + d * along + side * across, dz)
    w = at(0, -.9); M = T(w) @ tilt(w.x, w.y) @ RZ(yaw(d)); k = bump(.15); O, W_ = car(M, 'nana-nitro', 10, steer=8, **k); sparks(M @ W_['PoleTop'] @ (TIP + Y * .02 - JOINT))
    o, _ = bring(ART + '/hero-buggy/buggy.blend', lambda n: False)
    with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (x, y): y.collections = ['HERO BUGGY']
    g = at(-3.4, 3.0); buggy(T(g) @ tilt(g.x, g.y) @ RZ(yaw(d) + 5)); LOOK = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')          # the crowd that was in the way
    o, _ = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: 'LOD' not in n or n.endswith('_LOD0')); arm = next(x for x in o if x.type == 'ARMATURE'); ob = {l: next(x for x in o if x.name.startswith('surfer-%s_LOD0' % l)) for l in LOOK}
    with D.libraries.load(ART + '/more-weapons/surfer-actions.blend') as (x, y): y.actions = ['Surfer_Dragged']
    if not arm.animation_data: arm.animation_data_create()
    for x in ob.values(): x.hide_render = False; x.hide_viewport = False
    def pose_crowd(act, f, l): arm.animation_data.use_nla = False; arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; S.frame_set(f); return freeze([ob[l]], arm.matrix_world.inverted())
    fly = [pose_crowd(y.actions[0], f, l) for l, f in zip(LOOK, (1, 5, 8, 12, 16, 3))]; D.batch_remove(o)
    for i, (al, ac, up, tx, ty) in enumerate(((2.9, .7, 1.3, 50, 30), (3.7, 2.0, 2.2, -60, 200), (4.6, 3.2, 1.2, 120, 80), (2.0, 3.6, 2.6, 40, -70), (5.6, 4.8, 2.1, 80, 140))): v = at(al, ac, up); put(fly[i], T(v) @ RT(radians(tx), 4, 'X') @ RZ(ty))
    cam = at(6.4, -5.6, 2.3); camera(cam, at(1.0, .75, 1.15), 32); render()
