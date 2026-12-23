"""One picture per run, so every job stays short: shots.py <scene> [percent] [samples] [out folder] [truck file].   Reads the sibling art folders, never writes to them.
Beach: hero side face behind hammer weapons weapons-back driversA driversB.   Coast map: chain."""
import sys, os, random, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import spots, trail
a = sys.argv[sys.argv.index('--') + 1:]; NAME = a[0]; PCT, SPP = int((a + [45] * 2)[1]), int(a[2]) if len(a) > 2 else 12; OUT = os.path.join(ROOT, a[3] if len(a) > 3 else 'work'); FILE = os.path.join(ROOT, a[4] if len(a) > 4 else 'tow-truck.blend')
D = bpy.data; DRIVERS = ('nana-nitro', 'captain-crumbs', 'big-tuna', 'dj-coconut', 'pinchy', 'professor-puddle', 'tina-torque', 'lucky-lou', 'sir-floats', 'kevin-the-intern'); ran = random.Random(7); U = ran.uniform; RZ = lambda d: RT(radians(d), 4, 'Z')
if NAME == 'chain':
    k, i = 2, 262; cut = ROOT + '/work/place_%d_%d.blend' % (k, i)
    if not os.path.exists(cut):         # a light working copy of this stretch of road
        bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False); q = D.objects['SurferPath_0%d' % k].data.splines[0].points[i].co.to_3d(); gone = []
        for o in D.objects:
            if o.type != 'MESH': continue
            c = sum((o.matrix_world @ V(b) for b in o.bound_box), V()) / 8; r = max(o.dimensions) / 2
            if (c - q).xy.length - r > (48 if r < 1.2 else 75 if r < 2.5 else 150 if r < 8 else 400): gone.append(o)
        D.batch_remove(gone); D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=cut, compress=False)
    else: bpy.ops.wm.open_mainfile(filepath=cut, load_ui=False)
else: bpy.ops.wm.open_mainfile(filepath=ART + '/hero-buggy/buggy.blend', load_ui=False)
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


def driver(name, frame=10):
    o, acts = bring(ART + '/drivers/%s/%s.blend' % (name, name), acts=lambda n: n.endswith('Drive')); rig = next(q for q in o if q.type == 'ARMATURE'); skin = [q for q in o if q.type == 'MESH' and q.find_armature() == rig]
    rig.animation_data.use_nla = False; rig.animation_data.action = acts[0]; rig.animation_data.action_slot = acts[0].slots[0]; S.frame_set(frame); ms = freeze(skin); D.batch_remove(o); return ms


def weapon(n, clip=None, frame=1):
    P_ = {}; exec(open(ART + '/more-weapons/source/place_list.py').read(), P_); Q = P_['PARTS'][n]; path = next(f for f, ns in P_['FILES'].items() if n in ns); o, _ = bring(ART + '/' + path); out = []
    for rn in [Q['root']] + ([Q['root2']] if Q.get('root2') else []):
        r = next(q for q in o if q.name.split('.')[0] == rn); kids = [r, *r.children_recursive]; tr = sorted({t.name for q in kids if q.animation_data for t in q.animation_data.nla_tracks}); c = clip or (next((t for t in tr if 'Idle' in t or 'Wait' in t or 'Rest' in t), tr[0]) if tr else '')
        for q in kids:
            if q.animation_data: [setattr(t, 'mute', t.name != c) for t in q.animation_data.nla_tracks]
        S.frame_set(frame); out.append(freeze([q for q in kids if not any(k in q.name for k in ('RoofArms', 'BumperArms', 'HitchArms', 'Beam', '_LOD'))], r.matrix_world.inverted()))
    D.batch_remove(o); return out


def truck(M=Matrix(), who='nana-nitro', frame=10, parts=('Kennel',), count=7, **k):
    o, _ = bring(FILE, lambda n: not n.startswith(('Spot', 'Trail', 'Chain', 'QL', 'PROJ')) and n != 'Truck'); O = {q.name.split('.')[0]: q for q in o if q.type == 'MESH'}; root = D.objects.new('Truck root', None); ACT.objects.link(root)
    for n, k_ in (('Count_10', count // 10), ('Count_1', count % 10)):
        for u in O[n].data.uv_layers[0].data: u.uv.x += .1 * k_
    for q in O.values(): q.parent = None
    W_ = pose(O, **k)
    for n, q in O.items(): q.parent = root; q.matrix_parent_inverse = Matrix(); q.matrix_basis = W_[n]
    if who: put(driver(who, frame), T(C), root)
    for n in parts:
        n, i = (n, 0) if isinstance(n, str) else n; p, rz, _ = spots.SPOTS[n][i]
        for j, ms in enumerate(weapon(n)): put(ms, T(V((p[0] * (-1 if j else 1), p[1], p[2]))) @ RZ(rz), root)
    root.matrix_world = M; bpy.context.view_layer.update(); return O, W_


def camera(p, t, lens=None, fstop=0, focus=None, fov=None):
    c = D.cameras.new('shot'); o = D.objects.new('shot', c); ACT.objects.link(o); S.camera = o; o.location = p; o.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 3000
    if fov: c.angle = radians(fov)
    else: c.lens = lens
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (V(t) - V(p)).length


def render(px=(1600, 1000), name=None):
    gpu(S, SPP); S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.use_adaptive_sampling = True; S.cycles.texture_limit_render = '2048'; S.render.resolution_x, S.render.resolution_y = px; S.render.resolution_percentage = PCT; S.render.image_settings.file_format = 'PNG'; S.render.use_persistent_data = False
    for k_ in dir(S.render):
        if k_.startswith('use_stamp'): setattr(S.render, k_, False)        # no private folder paths in the pictures
    S.render.filepath = OUT + '/' + (name or NAME) + '.png'; os.makedirs(OUT, exist_ok=True); bpy.ops.render.render(write_still=True); print('RESULT picture', name or NAME, flush=True)


if NAME != 'chain':
    car = D.collections['HERO BUGGY']; car.hide_render = NAME != 'hero'; stage = D.objects['Shoreline • turntable']
    def face(loc, k=1.35): stage.rotation_euler.z = math.atan2(loc[0], -loc[1]); stage.scale = (k, k, k)
    if NAME == 'hero':
        truck(RZ(0), 'nana-nitro', 10, steer=14, swing=(8, 6), curl=(3, 3), ears=(16, 10), tag=8, tongue=(18, 6)); e = D.objects.new('b', None); ACT.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = car; e.matrix_world = T(V((4.3, -1.3, 0))) @ RZ(-14)
        for c in S.collection.children:
            if c == car: S.collection.children.unlink(c)
        L = (-7.6, -7.4, 2.9); camera(L, (.35, .15, 1.35), 47, 7, 9.0); face(L)
    elif NAME == 'side': truck(); L = (11.8, .2, 1.9); camera(L, (0, .2, 1.40), 58, 8); face(L)
    elif NAME == 'face': truck(who='tina-torque', tag=5); L = (1.7, -7.0, 2.0); camera(L, (0, -1.6, 1.30), 58, 6, 4.7); face(L)
    elif NAME == 'behind': truck(swing=(6, 4), curl=(3, 2), count=42); L = (-5.0, 8.0, 3.7); camera(L, (0, .45, 1.32), 48, 8); face(L)
    elif NAME == 'hammer': truck(who='captain-crumbs', steer=24, **hammer(.6)); L = (-8.4, 6.2, 3.3); camera(L, (0, 1.0, 1.55), 44, 8); face(L)          # mid-spin, just before it lets go
    elif NAME.startswith('weapons'):
        truck(parts=('Kennel', 'WaveTaps', 'Mortar', 'DuckDispenser', 'Tuba', 'BeachBlaster') if NAME == 'weapons' else ('Kennel', 'WhaleSignal', 'RexMortar', 'HotSauce', 'FryBox', ('Octopus', 0))); L = (-5.4, 8.2, 4.7) if 'back' in NAME else (-5.2, -8.2, 4.0); camera(L, (0, .1, 1.6), 50); face(L)
    elif NAME in ('driversA', 'driversB'):       # five drivers in one go, the truck is only loaded once
        truck(who=None, parts=(), steer=6); L = (-1.7, -5.2, 2.75); camera(L, (-.12, -.1, 1.72), 60, 5, 5.0); face(L)
        for who in DRIVERS[:5] if NAME[-1] == 'A' else DRIVERS[5:]:
            was = set(ACT.objects); put(driver(who, 13), T(C)); render(name='driver-' + who); D.batch_remove([o for o in ACT.objects if o not in was])
        sys.exit(0)
    render()
else:
    GR = D.objects['Sunbreak • ground']
    def height(x, y): ok, p, n, f = GR.ray_cast(V((x, y, 90)), V((0, 0, -1))); return p.z if ok else 0
    on = lambda p, dz=0: V((p[0], p[1], height(p[0], p[1]) + dz)); yaw = lambda d: math.degrees(math.atan2(d.y, d.x)) + 90
    def tilt(x, y, e=1.4): n = V((height(x - e, y) - height(x + e, y), height(x, y - e) - height(x, y + e), 2 * e)).normalized(); return Z.rotation_difference(n).to_matrix().to_4x4()
    q = [p.co.to_3d() for p in D.objects['SurferPath_02'].data.splines[0].points]; p0 = q[262]; d = q[266] - q[258]; d.z = 0; d.normalize(); M = T(on(p0)) @ tilt(p0.x, p0.y) @ RZ(yaw(-d))
    O, W_ = truck(M, 'nana-nitro', 10, steer=-8, swing=(0, 48), curl=(0, 8), lift=(-.03, .04, .06, .03), ears=(38, 38), count=16); LOOK = ('kip', 'coco', 'finn', 'luna', 'bo', 'june'); poses = {}
    o, _ = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: 'LOD' not in n or n.endswith('_LOD0')); arm = next(x for x in o if x.type == 'ARMATURE'); ob = {l: next(x for x in o if x.name.startswith('surfer-%s_LOD0' % l)) for l in LOOK}
    with D.libraries.load(ART + '/more-weapons/surfer-actions.blend') as (x, y): y.actions = ['Surfer_Dragged']
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.use_nla = False; arm.animation_data.action = y.actions[0]; arm.animation_data.action_slot = y.actions[0].slots[0]
    for x in ob.values(): x.hide_render = False; x.hide_viewport = False
    for f in (1, 8, 16): S.frame_set(f); arm.pose.bones['board'].scale = (.0001,) * 3; poses.update({(l, f): freeze([ob[l]], arm.matrix_world.inverted()) for l in LOOK})
    D.batch_remove(o); o, acts = bring(ART + '/more-weapons/breaker-actions.blend', lambda n: n not in ('Key', 'Rim', 'Fill'), lambda n: n == 'Breaker_Dragged'); arm = next(x for x in o if x.type == 'ARMATURE'); arm.animation_data.use_nla = False; arm.animation_data.action = acts[0]; arm.animation_data.action_slot = acts[0].slots[0]; S.frame_set(4); big = freeze([x for x in o if x.parent == arm], arm.matrix_world.inverted()); D.batch_remove(o)
    o, _ = bring(ART + '/more-weapons/harpoon-chain.blend'); by = {x.name.split('.')[0]: x for x in o}; bpy.context.view_layer.update(); CH = freeze([by['Chain_Meter']], by['Chain'].matrix_world.inverted()); r = by['HarpoonDog']; [setattr(t, 'mute', t.name != 'Dog_Hold') for x in r.children_recursive if x.animation_data for t in x.animation_data.nla_tracks]; S.frame_set(9); DOG = freeze(r.children_recursive, r.matrix_world.inverted()); D.batch_remove(o)
    start = M @ W_['Hook'] @ V((0, 0, -.62)); spine = [start]; ys = [y for y, _ in trail.ROWS]
    def run_chain(p, q, sag):
        L = (p - q).length; k = max(1, round(L)); P_ = [p.lerp(q, i / k) - Z * sag * sin(pi * i / k) for i in range(k + 1)]
        for u, w in zip(P_, P_[1:]): put(CH, T(u) @ (w - u).to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((1.25, (w - u).length, 1.25, 1)))
    for y in ys: spine.append(on(M @ V((0, y - 1.5, 0)), .30))
    for p, w in zip(spine, spine[1:]): run_chain(p, w, .08)
    for i, (x, y) in enumerate(trail.TRAIL):
        v = on(M @ V((x, y, 0))); kn = spine[1 + ys.index(y)]; to = kn - v; to.z = 0; to.normalize(); b = i in (4, 11); put(big if b else poses[LOOK[(0, 1, 2, 3, 0, 5, 4, 0, 1, 3, 2, 0, 4, 0, 5, 1)[i]], (1, 8, 16)[i % 3]], T(v) @ tilt(v.x, v.y) @ RZ(yaw(-to))); end = v + to * (.42 if b else .12) + Z * (.80 if b else .42)
        if i in (0, 1): g = on(v + to * 2.02, .5); put(DOG, T(g) @ RZ(yaw(-to))); end = g + Z * .17
        run_chain(kn, end, .03)
    cam = on(p0 + d * 14.2 - V((d.y, -d.x, 0)) * 8.2, 6.2); camera(cam, on(p0 + d * 6.9, .3), 24.5); render()
