"""Pictures. shots.py <scene>[,scene...] [percent] [samples] [out folder] [car file].   Reads the sibling art folders, never writes to them.
Coast map: coast chase.   Beach stage: beach.   Plain background: hero side back face eyes engine mouth wheels tail umbrella insideout cockpit wheelie racks weapons weapons-back drivers-a drivers-b levels"""
import sys, os, random, time, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from place import *
a = [q for q in sys.argv[1:] if q != '--'] + [''] * 5; NAMES = a[0].split(','); PCT, SPP = int(a[1] or 45), int(a[2] or 12); OUT = os.path.join(ROOT, a[3] or 'work'); FILE = os.path.join(ROOT, a[4] or 'dragster.blend'); os.makedirs(OUT, exist_ok=True)
D = bpy.data; DRIVERS = ('nana-nitro', 'captain-crumbs', 'big-tuna', 'dj-coconut', 'pinchy', 'professor-puddle', 'tina-torque', 'lucky-lou', 'sir-floats', 'kevin-the-intern'); RZ = lambda d: RT(radians(d), 4, 'Z'); RX = lambda d: RT(radians(d), 4, 'X'); RY_ = lambda d: RT(radians(d), 4, 'Y')
sys.path.insert(0, ART + '/car-places/source'); from parts import NEW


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


def weapon(n):
    P_ = {}; exec(open(ART + '/more-weapons/source/place_list.py').read(), P_); Q = P_['PARTS'].get(n, dict(root=n)); path = NEW[n] + '.blend' if n in NEW else next(f for f, ns in P_['FILES'].items() if n in ns); o, _ = bring(ART + '/' + path); out = []
    for rn in [Q['root']] + ([Q['root2']] if Q.get('root2') else []):
        r = next(q for q in o if q.name.split('.')[0] == rn); kids = [r, *r.children_recursive]; tr = sorted({t.name for q in kids if q.animation_data for t in q.animation_data.nla_tracks}); c = next((t for t in tr if any(k in t for k in ('Idle', 'Wait', 'Rest', 'Loop'))), tr[0]) if tr else ''
        for q in kids:
            if q.animation_data: [setattr(t, 'mute', t.name != c) for t in q.animation_data.nla_tracks]
            if not any(k in q.name for k in ('_LOD',)): q.hide_viewport = False; q.hide_render = False
        S.frame_set(1); out.append(freeze([q for q in kids if not any(k in q.name for k in ('RoofArms', 'BumperArms', 'HitchArms', 'Beam', '_LOD'))], r.matrix_world.inverted()))
    D.batch_remove(o); return out


def pick(L):
    """The game's own choice of places for these parts."""
    P = json.load(open(ROOT + '/places.json'))['parts']

    def solve(got=()):
        k = len(got)
        if k == len(L): return got
        for i, p in enumerate(P[L[k]]['places']):
            if not any('%s %d' % (L[j], got[j] + 1) in p['blocked_by'] for j in range(k)):
                r = solve(got + (i,))
                if r is not None: return r
    return {n: dict(P[n]['places'][i], each=P[n].get('each') if n == 'SawFish' else None) for n, i in zip(L, solve())}


def car(M=Matrix(), who='nana-nitro', frame=10, parts=(), racks=(), level='', **k):
    o, _ = bring(FILE, lambda n: n.endswith(level) if level else 'LOD' not in n); O = {q.name.split('.')[0].replace(level, ''): q for q in o if q.type == 'MESH' or q.name.startswith('Nose')}; spare = [q for q in o if q not in O.values()]
    root = D.objects.new('Dragster root', None); ACT.objects.link(root)
    for q in O.values(): q.parent = None; q.rotation_mode = 'QUATERNION'
    W = pose(O, **k); W['Nose'] = W['Body']
    for n, q in O.items(): q.parent = root; q.matrix_parent_inverse = Matrix(); q.matrix_basis = W[n]; q.hide_render = q.hide_viewport = False
    need = set(racks); got = pick(list(parts)) if parts else {}
    for n, p in got.items():
        need |= set(p.get('needs', ())); at = V(p['at']); ms = weapon(n)
        if p['each']: [put([m.copy() for m in ms[0]], W['Body'] @ T(V(e['at'])) @ RZ(e['turn_z']), root) for e in p['each']]
        elif len(ms) == 2: put(ms[0], W['Body'] @ T(at), root); put(ms[1], W['Body'] @ T(at * 1 if n == 'x' else V((-at.x, at.y, at.z))), root)
        else: put(ms[0], W['Body'] @ T(at) @ RZ(p['turn_z']), root)
    for n, q in O.items():
        if n.startswith('Rack'): q.hide_render = n not in need and 'all' not in need
    if who: put(driver(who, frame), W['Body'] @ T(C), root)
    if spare: D.batch_remove(spare)
    root.matrix_world = M; return O


def camera(p, t, lens, fstop=0, focus=None, roll=0):
    c = D.cameras.new('shot'); o = D.objects.new('shot', c); ACT.objects.link(o); S.camera = o; o.location = p; o.rotation_euler = ((V(t) - V(p)).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(radians(roll), 3, 'Z')).to_euler(); c.lens = lens; c.clip_end = 3000
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (V(t) - V(p)).length


def aim(target, az, el, dist, lens=60): a_, e = radians(az), radians(el); camera(V(target) + V((sin(a_) * cos(e), -cos(a_) * cos(e), sin(e))) * dist, target, lens); return az


def studio(az, wide=9):
    """A plain curved backdrop that turns with the camera, one warm key light, a cool fill and a rim."""
    m = Mesh(); k = wide; prof = [(-4 * k, 0)] + [(1.3 * k + 1.2 * k * sin(t), 1.2 * k - 1.2 * k * cos(t)) for t in np.linspace(0, pi / 2, 16)] + [(2.5 * k, 6 * k)]; g = D.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-9 * k, 9 * k)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = D.objects.new('floor', g); ACT.objects.link(o); o.rotation_euler.z = radians(az)
    q = D.materials.new('floor'); q.use_nodes = True; p = q.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.24, .45, .53, 1); p.inputs['Roughness'].default_value = .85; g.materials.append(q)
    S.world = D.worlds.new('w'); S.world.use_nodes = True; N = S.world.node_tree; bg = N.nodes['Background']; t = N.nodes.new('ShaderNodeTexGradient'); co = N.nodes.new('ShaderNodeTexCoord'); mp = N.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, pi / 2, 0); mp.inputs['Location'].default_value = (.5, 0, 0); mp.inputs['Scale'].default_value = (.5, .5, .5); cr = N.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = .40, (.50, .38, .28, 1); e[1].position, e[1].color = .9, (.45, .72, 1, 1); h = e.new(.52); h.color = (1, .93, .80, 1)
    N.links.new(co.outputs['Generated'], mp.inputs[0]); N.links.new(mp.outputs[0], t.inputs[0]); N.links.new(t.outputs[0], cr.inputs[0]); N.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .42
    for da, el, en, col, w in ((-50, 42, 62, (1, .93, .82), 3.2), (62, 20, 10, (.72, .86, 1), 5), (165, 45, 48, (1, 1, 1), 3.5)):
        l = D.lights.new('l', 'AREA'); l.shape = 'DISK'; l.size = w; l.energy = en * 18; l.color = col; o = D.objects.new('l', l); ACT.objects.link(o); a_, e_ = radians(az + da), radians(el); v = V((sin(a_) * cos(e_), -cos(a_) * cos(e_), sin(e_))); o.location = V((0, 0, .8)) + v * 10; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .25


def render(name, px=(1600, 1000)):
    gpu(S, SPP); S.render.engine = 'CYCLES'; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.render.resolution_x, S.render.resolution_y = px; S.render.resolution_percentage = PCT; S.render.image_settings.file_format = 'PNG'; S.render.use_persistent_data = False
    for k_ in dir(S.render):
        if k_.startswith('use_stamp'): setattr(S.render, k_, False)        # no private folder paths in the pictures
    t0 = time.time(); S.render.filepath = OUT + '/' + name + '.png'; bpy.ops.render.render(write_still=True); print('RESULT picture', name, '%ds' % (time.time() - t0), flush=True)


import json
SIX = ('Speakers', 'Flamingo', 'PinballMachine', 'CrabTower', 'SawFish', 'Tuba'); PLAIN = {   # car settings, then azimuth, height, distance, lens, target
    'hero': (dict(steer=-14), -36, 15, 12.6, 62, (.0, -.15, 1.02)), 'side': (dict(), 90, 7, 13.5, 62, (0, 0, 1.12)), 'back': (dict(who='captain-crumbs', steer=10), 148, 17, 12.6, 62, (0, .2, 1.05)),
    'face': (dict(who='dj-coconut', steer=8, blower=20, hat=.02), -14, 11, 8.6, 62, (0, -1.2, 1.12)), 'eyes': (dict(steer=6), -24, 14, 4.4, 60, (.02, -2.75, .60)),
    'engine': (dict(blower=16), -42, 16, 5.2, 60, (0, .62, 1.52)), 'mouth': (dict(blower=28, hat=.05, who=None), -22, 10, 4.7, 60, (0, .35, 1.86)), 'wheels': (dict(steer=-12), 106, 9, 6.0, 60, (1.2, 1.2, .95)), 'frontwheel': (dict(steer=-16), -64, 9, 3.4, 60, (.72, -2.5, .48)),
    'tail': (dict(), 158, 16, 5.6, 58, (0, 1.9, .95)), 'umbrella': (dict(umbrella=1), 150, 13, 9.6, 58, (0, 1.6, 1.25)), 'insideout': (dict(umbrella=1, inside=1, nose=0, blower=28, hat=.12, shake=(1, 1.5, 0)), 118, 12, 11.4, 60, (0, 1.2, 1.35)),
    'cockpit': (dict(who='nana-nitro'), -34, 34, 4.2, 58, (0, -.62, 1.12)), 'dash': (dict(who=None), 178, 30, .55, 17, (0, -.90, .84)), 'wheelie': (dict(nose=8, who='tina-torque', blower=28, hat=.08, lift=(-.12, -.12, .05, .05), spin=20), 62, 5, 13, 62, (0, 0, 1.2)), 'racks': (dict(racks=('all',)), -36, 22, 13.4, 62, (0, -.1, .95)),
    'weapons': (dict(parts=SIX), -38, 17, 14.6, 62, (0, 0, 1.25)), 'weapons-back': (dict(parts=SIX), 146, 20, 14.6, 62, (0, 0, 1.3))}
for NAME in NAMES:
    if NAME in ('coast', 'chase'):
        k, i = 2, 262; cut = ROOT + '/work/place_%d_%d.blend' % (k, i)
        if not os.path.exists(cut):         # a light working copy of this stretch of road, without far undergrowth
            bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False); q = D.objects['SurferPath_0%d' % k].data.splines[0].points[i].co.to_3d(); gone = []
            for o in D.objects:
                if o.type != 'MESH': continue
                c = sum((o.matrix_world @ V(b) for b in o.bound_box), V()) / 8; r = max(o.dimensions) / 2
                if (c - q).xy.length - r > (48 if r < 1.2 else 75 if r < 2.5 else 150 if r < 8 else 400): gone.append(o)
            D.batch_remove(gone); D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=cut, compress=False)
        else: bpy.ops.wm.open_mainfile(filepath=cut, load_ui=False)
    elif NAME == 'beach': bpy.ops.wm.open_mainfile(filepath=ART + '/hero-buggy/buggy.blend', load_ui=False)
    else: bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene; ACT = D.collections.new('Shot'); S.collection.children.link(ACT)
    if NAME in PLAIN: kw, az, el, dist, lens, target = PLAIN[NAME]; car(**kw); aim(target, az, el, dist, lens); studio(az); render(NAME)
    elif NAME.startswith('drivers'):
        for i, w in enumerate(DRIVERS[:5] if NAME[-1] == 'a' else DRIVERS[5:]): car(T(V((3.3 * (i - 2), 0, 0))), w, 10, steer=-8)
        aim((0, -.5, 1.0), 0, 24, 21, 48); studio(0, 13); render(NAME, (2000, 800))
    elif NAME == 'levels':
        for i, l in enumerate(('', '_LOD1', '_LOD2')): car(T(V((3.6 * (i - 1), 0, 0))), None, level=l)
        aim((0, -.3, .9), -24, 18, 19, 60); studio(-24, 12); render(NAME, (1800, 900))
    elif NAME == 'beach':
        buggy = D.collections['HERO BUGGY']; stage = D.objects['Shoreline • turntable']; car(RZ(0), 'nana-nitro', 10, steer=-14)
        e = D.objects.new('b', None); ACT.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = buggy; e.matrix_world = T(V((-3.9, -.1, 0))) @ RZ(8); S.collection.children.unlink(buggy) if buggy.name in S.collection.children else None
        L = (5.6, -9.4, 2.7); stage.rotation_euler.z = math.atan2(L[0], -L[1]); stage.scale = (1.35,) * 3; camera(L, (-1.15, 0, 1.0), 44, 8, 9.6); render(NAME)
    else:
        GR = D.objects['Sunbreak • ground']

        def height(x, y): ok, p, n, f = GR.ray_cast(V((x, y, 90)), V((0, 0, -1))); return p.z if ok else 0
        def on(p, dz=0): return V((p[0], p[1], height(p[0], p[1]) + dz))
        def tilt(x, y, e=1.6): n = V((height(x - e, y) - height(x + e, y), height(x, y - e) - height(x, y + e), 2 * e)).normalized(); return Z.rotation_difference(n).to_matrix().to_4x4()
        q = [p.co.to_3d() for p in D.objects['SurferPath_0%d' % k].data.splines[0].points]; p0 = q[i]; d = q[min(i + 4, len(q) - 1)] - q[max(i - 4, 0)]; d.z = 0; d.normalize(); n = V((d.y, -d.x, 0)); yaw = math.degrees(math.atan2(-d.y, -d.x)) + 90; at = lambda p, w=0: T(on(p)) @ tilt(p.x, p.y) @ RZ(yaw + w)
        if NAME == 'coast':
            car(at(p0 + n * 2.3 + d * .3, -28), 'nana-nitro', 10, steer=-12, blower=18); b = p0 - n * 2.3 - d * .4
            with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (x, y): y.collections = ['HERO BUGGY']
            e = D.objects.new('b', None); ACT.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = y.collections[0]; e.matrix_world = at(b, -5); camera(on(p0 - d * 9.6 + n * 3.6, 2.5), on(p0) - d * .2 + n * .55 + Z * 1.05, 37)
        else:
            car(at(p0), 'captain-crumbs', 10, steer=-5, umbrella=0, blower=24, hat=.05, nose=5, lift=(-.1, -.08, .05, .04), spin=8); camera(on(p0 + d * 9.0, 4.3), p0 - d * 2.6 + Z * 1.0, 32)
        M = None; bpy.context.view_layer.update(); M = S.camera.matrix_world.inverted(); w = 18 / S.camera.data.lens * 1.25; gone = []
        for o in D.objects:
            if o.type != 'MESH' or o.hide_render or ACT in o.users_collection or o.name not in S.objects: continue
            c = M @ (sum((o.matrix_world @ V(b_) for b_ in o.bound_box), V()) / 8); r = max(o.dimensions) * .75
            if r < 20 and (c.z > r + 6 or abs(c.x) > w * max(0, -c.z) + r + 5): gone.append(o)
        D.batch_remove(gone); render(NAME)
