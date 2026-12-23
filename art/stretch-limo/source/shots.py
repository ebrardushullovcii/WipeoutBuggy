"""One picture per run, so every job stays short: shots.py <scene> [percent] [samples] [out folder].   Reads the sibling art folders, never writes to them.
Plain background: front side back top face statue lamp tub star plant cab dials wheel plate tail window strip burrito feet roll thin lods drivers-a drivers-b weapons weapons-back.
Beach, next to the buggy: hero.   Coast map: coast, and trick, the red carpet at work.
QUIET=1 renders on the processor."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
a = sys.argv[sys.argv.index('--') + 1:]; NAME = a[0]; PCT, SPP = int((a + [45] * 2)[1]), int(a[2]) if len(a) > 2 else 12; OUT = os.path.join(ROOT, a[3] if len(a) > 3 else 'work'); FILE = ROOT + '/stretch-limo.blend'
D = bpy.data; DRIVERS = ('nana-nitro', 'captain-crumbs', 'big-tuna', 'dj-coconut', 'pinchy', 'professor-puddle', 'tina-torque', 'lucky-lou', 'sir-floats', 'kevin-the-intern'); RZ = lambda d: RT(radians(d), 4, 'Z'); COAST = NAME in ('coast', 'trick'); BEACH = NAME == 'hero'; os.makedirs(ROOT + '/work', exist_ok=True)
if COAST:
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
    o = [q for q in y.objects if q]; [ACT.objects.link(q) for q in o if q.name not in ACT.objects]; return o, y.actions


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


def weapon(n, frame=1):
    P_ = {}; exec(open(ART + '/more-weapons/source/place_list.py').read(), P_); Q = P_['PARTS'].get(n, dict(root=n)); New = {}; exec(open(ART + '/car-places/source/parts.py', encoding='utf8').read(), New); Last = {'Coffin': 'last-weapons/sunscreen-slick', 'Cat': 'last-weapons/lightning-link', 'IroningBoard': 'last-weapons/ghost-cars', 'BabySeat': 'last-weapons/roof-tower', **New['NEW']}
    path = Last[n] + '.blend' if n in Last else next(f for f, ns in P_['FILES'].items() if n in ns); o, _ = bring(ART + '/' + path); out = []
    for rn in [Q['root']] + ([Q['root2']] if Q.get('root2') else []):
        r = next(q for q in o if q.name.split('.')[0] == rn); kids = [r, *r.children_recursive]; tr = sorted({t.name for q in kids if q.animation_data for t in q.animation_data.nla_tracks}); c = next((t for t in tr if any(k in t for k in ('Idle', 'Wait', 'Rest', 'Loop'))), tr[0]) if tr else ''
        for q in kids:
            if q.animation_data: [setattr(t, 'mute', t.name != c) for t in q.animation_data.nla_tracks]
        S.frame_set(frame); out.append(freeze([q for q in kids if not any(k in q.name for k in ('RoofArms', 'BumperArms', 'HitchArms', 'Beam', '_LOD'))], r.matrix_world.inverted()))
    D.batch_remove(o); return out


def limo(M=Matrix(), who='nana-nitro', frame=10, parts=(), lod='', **k):
    """The finished limo with somebody at the wheel. parts: names of weapon parts, put where places.json has them, the way the game chooses."""
    o, _ = bring(FILE, lambda n: n.endswith(lod) if lod else 'LOD' not in n and not n.startswith('Spot')); O = {q.name.split('.')[0].replace(lod, '') if lod else q.name.split('.')[0]: q for q in o if q.type == 'MESH'}; root = D.objects.new('Limo root', None); ACT.objects.link(root)
    for q in O.values(): q.parent = None; q.hide_render = False; q.hide_viewport = False
    W_ = pose(O, **k)
    for n, q in O.items(): q.parent = root; q.matrix_parent_inverse = Matrix(); q.matrix_basis = W_[n]
    if who: put(driver(who, frame), T(C), root)
    if parts:
        P = json.load(open(ROOT + '/places.json'))['parts']; got = []
        def solve(k=0):
            if k == len(parts): return True
            for i, p in enumerate(P[parts[k]]['places']):
                if not any('%s %d' % (parts[j], got[j] + 1) in p['blocked_by'] for j in range(k)):
                    got.append(i)
                    if solve(k + 1): return True
                    got.pop()
        assert solve()
        for n, i in zip(parts, got):
            p = P[n]['places'][i]; W2 = weapon(n); print('RESULT', n, p['name'], p['at'])
            if n == 'SawFish':
                for e in P[n]['each']: put([m.copy() for m in W2[0]], T(V(e['at'])) @ RZ(e['turn_z']), root)
            else:
                for j, ms in enumerate(W2): put(ms, T(V((p['at'][0] * (-1 if j else 1), *p['at'][1:]))) @ RZ(p['turn_z']), root)
    root.matrix_world = M; bpy.context.view_layer.update(); return O, W_


def camera(p, t, lens=50, fstop=0, focus=None):
    c = D.cameras.new('shot'); o = D.objects.new('shot', c); ACT.objects.link(o); S.camera = o; o.location = p; o.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 3000; c.clip_start = .02; c.lens = lens
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (V(t) - V(p)).length


def plain(t, az, el, view, lens=85):
    """Plain sweep of paper and three soft lights around a point, and a camera that sees view metres. az 0 looks at the front, 90 at the car's left side."""
    P_ = lambda az_, el_: V((sin(radians(az_)) * cos(radians(el_)), -cos(radians(az_)) * cos(radians(el_)), sin(radians(el_)))); t = V(t); n = 24; R_ = 14.
    prof = [(-60, 0)] + [(R_ + 8 * sin(q), 8 - 8 * cos(q)) for q in [pi / 2 * k / n for k in range(n + 1)]] + [(R_ + 8, 70)]; g = D.meshes.new('paper'); g.from_pydata([(x, y, z) for y, z in prof for x in (-120, 120)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = D.objects.new('paper', g); ACT.objects.link(o); o.rotation_euler.z = radians(az); o.location.z = -.002
    m = D.materials.new('paper'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.20, .42, .50, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    w = D.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.80, .88, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; big = max(view, 1.6) * 1.3
    for az_, el_, e, col, wide in ((az - 42, 42, 36, (1, .95, .87), 1.), (az + 58, 18, 12, (.8, .9, 1), 1.4), (az + 172, 46, 32, (1, 1, 1), .9)):
        l = D.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = big * wide; l.energy = e * big * big; l.color = col; o = D.objects.new('L', l); ACT.objects.link(o); v = P_(az_, el_); o.location = t + v * big * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    camera(t + P_(az, el) * view * lens / 36 * 1.03, t, lens); S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .1


def render(px=(1600, 1000), name=None):
    gpu(S, SPP); S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 5; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.render.resolution_x, S.render.resolution_y = px; S.render.resolution_percentage = PCT; S.render.image_settings.file_format = 'PNG'; S.render.use_persistent_data = False
    for k_ in dir(S.render):
        if k_.startswith('use_stamp'): setattr(S.render, k_, False)        # no private folder paths in the pictures
    S.render.filepath = OUT + '/' + (name or NAME) + '.png'; os.makedirs(OUT, exist_ok=True); bpy.ops.render.render(write_still=True); print('RESULT picture', name or NAME, flush=True)


# point, direction, height, metres across
PLAIN = dict(front=((0, -.1, .85), -34, 17, 7.6), side=((0, 0, .85), 90, 6, 7.4), back=((0, .1, .85), 148, 20, 7.6), top=((0, 0, .9), 30, 62, 8.2), face=((0, -2.9, .80), -14, 7, 3.0), statue=((0, -2.84, 1.27), -28, 10, .85), lamp=((.62, -3.05, .88), 12, 8, 1.35), roll=((0, -3.12, .47), -22, 9, 2.3), tub=((0, 2.10, 1.22), 158, 30, 2.6), star=((.02, 2.06, 1.45), 172, 20, 1.15), plant=((.50, 2.80, 1.38), 166, 9, 1.25),
             cab=((-.05, -.86, 1.12), -152, 34, 2.3), dials=((-.27, -1.12, 1.06), 176, 34, .80), wheel=((-.98, -2.15, .60), -66, 8, 1.8), plate=((0, 3.2, .72), 172, 9, 2.4), tail=((-.93, 3.1, .92), -158, 12, 1.4), window=((.75, .45, 1.35), 74, 8, 2.2))
if NAME in PLAIN:
    t, az, el, view = PLAIN[NAME]; limo(who=None if NAME in ('dials', 'star', 'plant', 'plate') else 'nana-nitro', steer=16 if NAME in ('front', 'wheel', 'face') else 0, flutter=(.6, -.4)); plain(t, az, el, view, 22 if NAME == 'dials' else 85); render()
elif NAME.startswith('weapons'):
    limo(parts=('Flamingo', 'Octopus', 'NightShift', 'HotSauce', 'SawFish', 'MumPhone') if NAME != 'weapons-back' else ('DuckDispenser', 'BathTub', 'Mortar', 'DJBooth', 'WaveTaps', 'PinballMachine')[2:] + ('Tuba', 'JudgeDesk')); plain((0, 0, 1.25), 146 if 'back' in NAME else -36, 20, 8.4); render()
elif NAME.startswith('drivers'):
    limo(who=None, steer=6); plain((-.2, -.75, 1.42), -28, 14, 2.5)
    for who in DRIVERS[:5] if NAME[-1] == 'a' else DRIVERS[5:]:
        was = set(ACT.objects); put(driver(who, 13), T(C)); render((1000, 800), 'driver-' + who); D.batch_remove([o for o in ACT.objects if o not in was])
elif NAME in ('strip', 'burrito', 'feet'):
    o, _ = bring(ROOT + '/red-carpet.blend', lambda n: n in ('Carpet', 'CarpetBurrito')); O = {q.name: q for q in o}; O['Carpet'].location = (0, 13, 0); O['CarpetBurrito'].location = (0, -.6, .52)
    if NAME == 'strip': plain((0, 1.5, .4), -24, 16, 8.0)
    elif NAME == 'burrito': O['Carpet'].hide_render = True; plain((0, -.6, .55), -32, 14, 4.6)
    else: O['Carpet'].hide_render = True; plain((1.55, -.6, .52), 62, 8, 1.9)
    render()
elif NAME == 'thin':
    for i, left in enumerate((1, .5, .05)): limo(T(V((i * 3.4 - 3.4, 0, 0))), None, left=left, roll=i * 40)
    plain((0, -3.0, .7), 0, 10, 9.4); render((1600, 640))
elif NAME == 'lods':
    for i, l in enumerate(('', '_LOD1', '_LOD2')): limo(T(V((i * 3.6 - 3.6, 0, 0))), None, lod=l)
    plain((0, 0, .8), -24, 24, 13.0); render()
elif NAME == 'hero':
    car = D.collections['HERO BUGGY']; stage = D.objects['Shoreline • turntable']; limo(T(V((-.9, .4, 0))), 'nana-nitro', 10, steer=14, flutter=(.7, -.5)); e = D.objects.new('b', None); ACT.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = car; e.matrix_world = T(V((2.9, -.6, 0))) @ RZ(-8)
    for c in S.collection.children:
        if c == car: S.collection.children.unlink(c)
    L = (-6.8, -8.6, 3.0); stage.rotation_euler.z = math.atan2(L[0], -L[1]); stage.scale = (1.35,) * 3; camera(L, (.35, -.1, .95), 46, 8, 9.6); render()
elif COAST:
    GR = D.objects['Sunbreak • ground']
    def height(x, y): ok, p, n, f = GR.ray_cast(V((x, y, 90)), V((0, 0, -1))); return p.z if ok else 0
    on = lambda p, dz=0: V((p[0], p[1], height(p[0], p[1]) + dz)); yaw = lambda d: math.degrees(math.atan2(d.y, d.x)) + 90
    def tilt(x, y, e=1.4): n = V((height(x - e, y) - height(x + e, y), height(x, y - e) - height(x, y + e), 2 * e)).normalized(); return Z.rotation_difference(n).to_matrix().to_4x4()
    q = [p.co.to_3d() for p in D.objects['SurferPath_02'].data.splines[0].points]; p0 = q[262]; d = q[266] - q[258]; d.z = 0; d.normalize(); side = V((d.y, -d.x, 0)); at = lambda along, across: p0 - d * along + side * across          # along: in front of the limo
    put_at = lambda p, turn=0: T(on(p)) @ tilt(p.x, p.y) @ RZ(yaw(-d) + turn)

    def crowd(rows):
        """rows: (metres in front, metres to the side, turn, who, action file, action, frame)"""
        o, _ = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: 'LOD' not in n or n.endswith('_LOD0')); arm = next(x for x in o if x.type == 'ARMATURE'); ob = {x.name.split('-')[1].split('_')[0]: x for x in o if x.type == 'MESH' and x.name.startswith('surfer-')}; made = []
        if not arm.animation_data: arm.animation_data_create()
        arm.animation_data.use_nla = False
        for x in ob.values(): x.hide_render = False; x.hide_viewport = False
        for al, ac, turn, who, file, act, f in rows:
            if act not in D.actions:
                with D.libraries.load(ART + '/%s.blend' % file) as (x, y): y.actions = [act]
            arm.animation_data.action = D.actions[act]; arm.animation_data.action_slot = D.actions[act].slots[0]; S.frame_set(f)
            if 'board' in arm.pose.bones: arm.pose.bones['board'].scale = (.0001,) * 3
            made.append((freeze([ob[who]], arm.matrix_world.inverted()), at(al, ac), turn))
        D.batch_remove(o)
        for ms, p, turn in made: put(ms, T(on(p, .02)) @ tilt(p.x, p.y) @ RZ(yaw(-d) + turn))
    if NAME == 'coast':
        limo(put_at(at(0, -.6)), 'nana-nitro', 10, steer=-7, slosh=(3, 4), wave=(.5, .3), flags=(8, 8), flutter=(.7, -.5))
        with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (x, y): y.collections = ['HERO BUGGY']
        e = D.objects.new('b', None); ACT.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = y.collections[0]; y.collections[0].hide_render = False; e.matrix_world = put_at(at(-1.6, 3.6), -4)
        camera(on(at(8.6, -6.4), 2.3), on(at(-.7, .9), .95), 37, 9)
    else:
        # the red carpet at work: rolled out over the real ground, everybody on it stops and waves at cameras that aren't there
        limo(put_at(at(-1.2, 0)), 'nana-nitro', 10, left=0, roll=50, slosh=(0, 5), wave=(0, .6), flags=(-6, 6), flutter=(.7, -.5)); o, _ = bring(ROOT + '/red-carpet.blend', lambda n: n in ('Carpet', 'CarpetBurrito')); C_ = next(x for x in o if x.name == 'Carpet'); C_.location = (0, 0, 0)
        for v in C_.data.vertices: p = at(1.5 - v.co.y * .72, v.co.x); v.co = on(p, .05 + max(0, v.co.z))
        B_ = next(x for x in o if x.name == 'CarpetBurrito'); B_.matrix_world = put_at(at(7.2, 4.6), 24) @ T(V((0, 0, .5)))
        crowd([(al, ac, t, w, 'surfers/crowd/surfer-crowd', 'Cheer', f) for al, ac, t, w, f in ((4.6, -2.3, -35, 'kip', 28), (6.2, .5, 12, 'coco', 30), (8.3, -1.9, -30, 'finn', 32), (4.9, 2.6, 35, 'luna', 30), (6.6, -1.1, -5, 'june', 27), (9.3, 2.5, 25, 'bo', 30))]); camera(on(at(14.0, -2.6), 3.4), on(at(3.6, .6), .8), 30, 9)
    render()
