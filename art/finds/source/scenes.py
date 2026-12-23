"""The finds in the real maps. Reads the maps, the cars, the drivers and the crowd, and never changes them."""
from shots import *
CROWD = os.path.join(ART, 'surfers', 'crowd', 'source'); CROWD in sys.path or sys.path.append(CROWD)
def crowd_stage():
    """The crowd's own picture helpers. The truck has a file of the same name, so this one is loaded by its place."""
    import importlib.util as u
    if 'crowd_stage' not in sys.modules: s = u.spec_from_file_location('crowd_stage', os.path.join(CROWD, 'stage.py')); m = u.module_from_spec(s); sys.modules['crowd_stage'] = m; s.loader.exec_module(m)
    return sys.modules['crowd_stage']


class Map:
    def __init__(s, name):
        bpy.ops.wm.open_mainfile(filepath=os.path.join(ART, name, name + '.blend'), load_ui=False); s.S = bpy.context.scene; s.S.render.fps = 30; s.dg = bpy.context.evaluated_depsgraph_get(); s.pick = s.S.ray_cast; s.memo = {}; s.crowd = None
    def z(s, x, y, top=140):
        k = (round(x, 2), round(y, 2))
        if k not in s.memo: h = s.S.ray_cast(s.dg, V((x, y, top)), V((0, 0, -1))); s.memo[k] = h[1].z if h[0] else 0
        return s.memo[k]
    def on(s, x, y, up=0): return V((x, y, s.z(x, y) + up))
    def plan(s, pts): [s.z(*p) for p in pts]; return s      # heights first, before anything stands on the ground
    def clear(s, x, y, r, names=('Grass', 'Tussock', 'Flower', 'Bush', 'Shrub', 'Stake', 'Palm', 'Rock')):
        """Hides plants and stakes where a find stands, as the map agents will."""
        for o in s.S.objects:
            if o.type in ('MESH', 'EMPTY') and (o.matrix_world.translation.xy - V((x, y))).length < r and (max(o.dimensions) < r * 1.2): o.hide_render = True
    def snap(s, path, eye, tgt, lens, size, pct, spp, exposure=None):
        S_ = s.S; c = bpy.data.objects.new('FindCam', bpy.data.cameras.new('FindCam')); S_.collection.objects.link(c); c.location = eye; c.rotation_euler = (V(tgt) - V(eye)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 2400; c.data.clip_start = .05; S_.camera = c; gpu(S_, spp); S_.cycles.use_denoising = True; S_.cycles.max_bounces = 4; S_.render.resolution_x, S_.render.resolution_y = size; S_.render.resolution_percentage = pct; S_.render.image_settings.file_format = 'PNG'; S_.render.use_motion_blur = False
        if exposure is not None: S_.view_settings.exposure = exposure
        S_.render.filepath = path; bpy.ops.render.render(write_still=True)
    def surfers(s, spots, clip='Run', desert=False):
        """[(x, y, turn, look, frame)]"""
        st = crowd_stage()
        if not s.crowd:
            root = os.path.join(ART, 'surfers', 'crowd-desert' if desert else 'crowd'); f = 'surfer-desert.blend' if desert else 'surfer-crowd.blend'
            with bpy.data.libraries.load(os.path.join(root, f)) as (x, y): y.objects = x.objects; y.actions = x.actions
            c = bpy.data.collections.new('crowd source'); s.S.collection.children.link(c)
            for o in y.objects: c.objects.link(o); o.hide_set(False); o.hide_render = True
            s.crowd = next(o for o in y.objects if o.type == 'ARMATURE'), {(k, i): next(o for o in y.objects if o.name.startswith('surfer-%s_LOD%d' % (k, i))) for k in st.LOOKS for i in range(4)}
        arm, O = s.crowd
        for x, y, turn, look, fr, *more in spots: st.put(st.skinned(arm, O[look, 1], more[1] if len(more) > 1 else clip, fr), s.on(x, y, more[0] if more else 0), radians(turn))
def seated(rig_file='nana-nitro', clip='Seated'):
    with bpy.data.libraries.load(os.path.join(ART, 'drivers', rig_file, rig_file + '.blend')) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if clip in n]
    S_ = bpy.context.scene; [S_.collection.objects.link(o) for o in y.objects]; rig = next(o for o in y.objects if o.type == 'ARMATURE'); rig.animation_data_create(); rig.animation_data.use_nla = False; rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; S_.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); src = next(o for o in y.objects if o.type == 'MESH'); me = bpy.data.meshes.new_from_object(src.evaluated_get(dg), depsgraph=dg); o = bpy.data.objects.new('driver', me); [bpy.data.objects.remove(q) for q in y.objects]; S_.collection.objects.link(o); return o
def drive(m, x, y, turn, pitch=0, roll=0, up=0, z=None, driver=True):
    e = bpy.data.objects.new('car', None); m.S.collection.objects.link(e)
    with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy', 'buggy.blend')) as (a, b): b.collections = ['HERO BUGGY']
    e.instance_type = 'COLLECTION'; e.instance_collection = b.collections[0]; e.location = V((x, y, z if z is not None else m.z(x, y) + up)); e.rotation_euler = (Matrix.Rotation(radians(turn), 3, 'Z') @ rx(pitch) @ ry(roll)).to_euler(); bpy.context.view_layer.update()
    if driver: d = seated(); d.matrix_world = e.matrix_world.copy(); e['driver'] = d.name
    return e
def eye_of(e): d = bpy.data.objects[e['driver']]; v = np.array([tuple(p.co) for p in d.data.vertices]); top = v[:, 2].max(); h = v[v[:, 2] > top - .42]; d.hide_render = True; return e.matrix_world @ V((h[:, 0].mean(), h[:, 1].mean() - .05, top - .20))
def crowned(e, clip='Quack', t=.12, turn=0, sway=.4):
    """Pole, throne and duck on a buggy."""
    P = json.load(open(ROOT + '/duck-places.json'))['cars']['buggy']; q = bring('golden-duck', 'Pole')
    for o in q.values(): o.matrix_world = e.matrix_world @ Matrix.Translation(V(P['foot'])) @ Matrix.Diagonal((1, 1, P['pole_m'] if o.name.startswith('Pole') else 1, 1))
    t_ = bring('golden-duck', 'Throne', 'Sway', sway); t_.matrix_world = e.matrix_world @ Matrix.Translation(V(P['throne'])); d = bring('golden-duck', 'Duck', clip, t); d.matrix_world = e.matrix_world @ Matrix.Translation(V(P['duck'])) @ Matrix.Rotation(radians(turn), 4, 'Z'); return d
import json
LK = ['kip', 'coco', 'finn', 'luna', 'bo', 'june']


def s_duck(path, pct, spp):      # coast: everybody wants her
    m = Map('map-coast'); x, y = -92, 160; r = random.Random(3); F_ = V((cos(radians(215)), sin(radians(215)), 0)); L_ = V((-F_.y, F_.x, 0)); c = V((x, y, 0)); sp = []
    for i in range(46):
        for _ in range(60):
            f, l = -r.uniform(6, 34), r.gauss(0, 4.6)
            if all((f - a) ** 2 + (l - b) ** 2 > 1.7 for a, b, *_ in sp): break
        sp.append((f, l, r.choice(LK), r.randint(1, 18)))
    W = [(c + F_ * f + L_ * l, k, fr) for f, l, k, fr in sp]; m.plan([p.xy for p, _, _ in W]); z = m.z(x, y); e_ = c + F_ * 7.4 + L_ * 2.6; ze = m.z(e_.x, e_.y); m.clear(x, y, 9); e = drive(m, x, y, 215 + 90, -3); crowned(e, 'Offended', 1.2, 0); m.surfers([(p.x, p.y, 215 + 90 + r.uniform(-9, 9), k, fr) for p, k, fr in W]); m.snap(path, (e_.x, e_.y, ze + 1.5), (x, y, z + 2.5), 24, (1600, 1000), pct, spp)
def s_pond(path, pct, spp):      # Redwater: she has arrived
    m = Map('map-redwater'); x, y = -84, 68; z = m.z(x, y) + .05; m.clear(x, y, 8); a = 40; F_ = V((cos(radians(a)), sin(radians(a)), 0)); L_ = V((-F_.y, F_.x, 0)); bring('golden-duck', 'Pond', 'Greet', 1.2, (x, y, z), a - 90); e_ = V((x, y, 0)) - F_ * 11.5 - L_ * .5; b = V((x, y, 0)) - F_ * 1.6 + L_ * 7.4; zb = m.z(b.x, b.y); ze = m.z(e_.x, e_.y); drive(m, b.x, b.y, a + 90 - 65, z=zb); q = V((x, y, z)) + F_ * -1.8 + L_ * 2.2; bring('golden-duck', 'Duck', 'Leap', .62, (q.x, q.y, z + 2.0), a + 18, 1.0); m.snap(path, (e_.x, e_.y, ze + 2.3), (x + L_.x * 1.9, y + L_.y * 1.9, z + 1.35), 31, (1600, 1000), pct, spp)
def s_wheel(path, pct, spp, clip='Cheat', t=1.34):      # the dam, from the driver's seat
    m = Map('map-dam'); x, y = -142, -122; z = m.z(x, y); a = 60; m.clear(x, y, 24); bring('wheel-of-misfortune', 'Wheel', clip, t, (x, y, z), a - 90); F_ = V((cos(radians(a)), sin(radians(a)), 0)); e = drive(m, x - F_.x * .3, y - F_.y * .3, a + 90, z=z + .34); p = eye_of(e); m.snap(path, tuple(p), tuple(V((x, y, z + 4.0)) + F_ * 12), 19, (1600, 900), pct, spp)
def s_wheelside(path, pct, spp): 
    m = Map('map-dam'); x, y = -142, -122; z = m.z(x, y); a = 60; m.clear(x, y, 24); bring('wheel-of-misfortune', 'Wheel', 'Curse', .55, (x, y, z), a - 90); F_ = V((cos(radians(a)), sin(radians(a)), 0)); L_ = V((-F_.y, F_.x, 0)); drive(m, x, y, a + 90, z=z + .34); e_ = V((x, y, z + 4.2)) - F_ * 10 + L_ * 7; m.snap(path, tuple(e_), tuple(V((x, y, z + 3.2)) + F_ * 7), 30, (1600, 1000), pct, spp)
def s_castle(path, pct, spp):
    import castle as C_; m = Map('map-redwater'); x, y = -152, 74; z = m.z(x, y); a = 14; r = random.Random(8); bring('sandcastle', 'Hill', None, 0, (x, y, z), a); R_ = Matrix.Rotation(radians(a), 3, 'Z'); col = ('ef4236', '12a7b5', 'ffc21f', '3da34d'); k = 0
    for i, (kind, p, tn) in enumerate(C_.spots()):
        q = R_ @ V(p) + V((x, y, z)); bring('sandcastle', kind, 'Squash' if i in (6, 8) else ('Sway' if kind == 'Tower' else 'Squash'), {6: .30, 8: .84}.get(i, 0), q, tn + a)
        if kind == 'Tower':
            f = bring('sandcastle', 'Flag', 'Wave', .23 * i, q + V((0, 0, 8.0 if k < 3 else 6.6)), 118); mt = f.data.materials[0].copy(); f.data.materials[0] = mt; b = mt.node_tree.nodes['Principled BSDF']; [mt.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = rgb(col[k]); k += 1
    bring('sandcastle', 'Crown', 'Float', .5, (x, y, z + C_.H + 4.5)); drive(m, x, y, a + 200, z=z + C_.H + .02); sp = []
    for i in range(16): b = r.uniform(0, 360); q = r.uniform(7.2, 13); sp.append((x + q * cos(radians(b)), y + q * sin(radians(b)), b - 90, r.choice(LK), r.randint(1, 18), 0))
    m.memo.update({(round(s[0], 2), round(s[1], 2)): z + C_.height(hypot(s[0] - x, s[1] - y)) for s in sp}); m.surfers(sp, 'Run', True); m.snap(path, (x - 27, y - 13, z + 9.5), (x + 1, y + .5, z + 2.9), 33, (1600, 1000), pct, spp)
def s_leap(path, pct, spp):      # the dam's own hoop markers
    import leap as L_; m = Map('map-dam'); H = [bpy.data.objects['Hoop_0%d' % i].matrix_world.translation.copy() for i in range(1, 6)]; [setattr(o, 'hide_render', True) for o in m.S.objects if 'Hoop' in o.name and o.type == 'MESH']; d = V((H[-1].x - H[0].x, H[-1].y - H[0].y, 0)).normalized(); a = degrees(atan2(d.y, d.x)); side = V((-d.y, d.x, 0))
    for i, h in enumerate(H):
        p = -(10 + 8 * i); rot = (Matrix.Rotation(radians(a - 90), 3, 'Z') @ rx(p)).to_euler(); bring('leap-of-shame', 'Hoop_%d' % (i + 1), 'Hang', .3 * i, h, 0, 1, 0, rot); M_ = rot.to_matrix()
        for s in (1, -1): bring('leap-of-shame', 'Gull', 'Strain' if i == 1 else 'Fly', .13 * i + .11 * (s > 0), h + M_ @ V((s * 2.6, 0, 8.45)) + V((0, 0, .33 * 2.6)), a + 90, 2.6)
    c = H[1] - d * 1.5 + V((0, 0, .8)); drive(m, c.x, c.y, a + 90, 14, 4, z=c.z - 1.2); j = H[3] + side * -17; zj = m.z(j.x, j.y); bring('leap-of-shame', 'Jury', 'Score', 1.6, (j.x, j.y, zj), a + 90 + 60)
    e = H[2] + side * 30 - d * 9; m.snap(path, (e.x, e.y, H[2].z - 3), tuple(H[2] + V((0, 0, .5))), 26, (1600, 1000), pct, spp)
def s_cart(path, pct, spp):
    m = Map('map-coast'); x, y = 122, 78; z = m.z(x, y); m.clear(x, y, 7); a = 235; M_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(a + 90), 4, 'Z'); q = bring('shopping-cart', 'Cart'); bpy.context.view_layer.update(); [setattr(o, 'matrix_world', M_ @ o.matrix_basis) for o in q.values()]; d = seated(); d.matrix_world = M_ @ Matrix.Translation((0, .10, .62)); r = bring('shopping-cart', 'Receipt', 'Flutter', .3); r.matrix_world = M_ @ Matrix.Translation((-.30, 2.06, 2.10)); F_ = V((cos(radians(a)), sin(radians(a)), 0)); L_ = V((-F_.y, F_.x, 0)); e = V((x, y, 0)) + F_ * 6.6 + L_ * 3.0; m.snap(path, (e.x, e.y, m.z(e.x, e.y) + 1.9), (x, y, z + 1.35), 33, (1600, 1000), pct, spp)
def s_gnorman(path, pct, spp, t=8.95):
    m = Map('map-coast'); x, y = 8, 172; z = m.z(x, y); m.clear(x, y, 7); a = 30; g = bring('gnorman', 'Gnorman', 'TooSmall', t, (x, y, z), a); K_ = Matrix([list(r) for r in g['catch']]); at = K_.translation
    with bpy.data.libraries.load(os.path.join(ART, 'bosses', 'board-giant.blend')) as (p, q): q.objects = p.objects; q.actions = p.actions
    ob = [o for o in q.objects if o]; [m.S.collection.objects.link(o) for o in ob if o.name not in m.S.collection.objects]; rig = next(o for o in ob if o.type == 'ARMATURE'); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ms = [o for o in ob if o.type == 'MESH' and '0' in (o.name.split('_') + [''])[1]]; low = min((o.evaluated_get(dg).matrix_world @ V(c)).z for o in ms for c in o.bound_box); v = np.concatenate([np.array([tuple(o.matrix_world @ p.co) for p in o.evaluated_get(dg).data.vertices]) for o in ms]); foot = v[(v[:, 2] < low + .9) & (v[:, 0] > 0)].mean(0); T_ = Matrix.Translation(at - V((0, 0, .5))) @ Matrix.Rotation(radians(a + 150), 4, 'Z') @ Matrix.Rotation(pi, 4, 'X') @ Matrix.Translation(-V((foot[0], foot[1], low + .3)))
    for o in ms: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); w = o.matrix_world.copy(); n = bpy.data.objects.new('boss', me); m.S.collection.objects.link(n); n.matrix_world = T_ @ w
    [setattr(o, 'hide_render', True) for o in ob]; print('RESULT boss height', round(v[:, 2].max() - low, 2), 'catch', [round(c, 2) for c in at], flush=True)
    D_ = Matrix.Rotation(radians(a), 3, 'Z'); o = V((x, y, z)); e = o + D_ @ V((21, -15, 0)); e.z = max(m.z(e.x, e.y), z) + 1.6
    m.snap(path, tuple(e), tuple(o + D_ @ V((-1.5, -8.5, 10.5))), 21, (1200, 1000), pct, spp); m.snap(path[:-4] + '-close.png', tuple(o + D_ @ V((.95, -2.7, .72))), tuple(o + D_ @ V((.10, 0, .56))), 58, (800, 1000), pct, spp)
SCENES = dict(duck=s_duck, pond=s_pond, wheel=s_wheel, wheelside=s_wheelside, castle=s_castle, leap=s_leap, cart=s_cart, gnorman=s_gnorman)
