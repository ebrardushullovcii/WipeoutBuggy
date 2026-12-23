"""Pictures of the finished model. python shots.py valley|punch|backfire|midnight|face|heart|back|bird|damage|ending|frozen|away [percent] [samples] [out folder]
Reads the sibling art folders and never writes to them. The valley is only staging."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import klaus, moves
a = sys.argv[1:]; NAME = a[0]; PCT = int(a[1]) if len(a) > 1 else 50; SPP = int(a[2]) if len(a) > 2 else 24; OUT = a[3] if len(a) > 3 else WORK; T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; rnd = random.Random(5); rand = rnd.uniform
act = D.collections.new('Stage'); S.collection.children.link(act); BRO = os.path.dirname(os.path.dirname(ROOT))
def link(o): act.objects.link(o); return o
def holder(loc, ang=0, sc=1, pitch=0, roll=0): e = link(D.objects.new('E', None)); e.location = loc; e.scale = (sc,) * 3; e.rotation_euler = (Matrix.Rotation(ang, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y')).to_euler(); return e
def load(path, want='objects', pick=lambda n: True):
    with D.libraries.load(path) as (x, y): setattr(y, want, [n for n in getattr(x, want) if pick(n)]); y.actions = x.actions
    return getattr(y, want)
_src = {}
def source(path, tag, pick=lambda n: True):
    if tag not in _src:
        c = D.collections.new('src ' + tag); S.collection.children.link(c); obs = load(path, pick=pick); [c.objects.link(o) for o in obs]; [(o.hide_set(False), setattr(o, 'hide_viewport', False)) for o in obs]; c.hide_render = True; _src[tag] = obs
    return _src[tag]
def snap(obs):
    bpy.context.view_layer.update(); g = bpy.context.evaluated_depsgraph_get(); out = []
    for o in obs: e = o.evaluated_get(g); m = D.meshes.new_from_object(e, depsgraph=g); m.transform(e.matrix_world); out.append(m)
    return out
def put(ms, e):
    for m in ms: link(D.objects.new(m.name, m)).parent = e
    return e


def boss(clip='Tick', f=1, step=0, loc=(0, 0, 0), ang=0, clock=(11, 55), lod=0, shift=0):
    """Klaus frozen on a frame, with the two hands of klaus-props.blend put on his face like the game does it."""
    obs = source(ROOT + '/cuckoo-klaus.blend', 'klaus'); A = next(o for o in obs if o.type == 'ARMATURE'); moves.use(A, clip, f); e = holder(loc, ang); ms = snap([o for o in obs if o.name == 'CK_S%d_Body_LOD%d' % (step, lod)])
    B = {b.name: A.matrix_world @ b.matrix @ b.bone.matrix_local.inverted() for b in A.pose.bones}
    if clock:
        for o in source(ROOT + '/klaus-props.blend', 'props'):
            if 'Hand' not in o.name: continue
            h, m = clock; w = m * 6 if 'Big' in o.name else (h % 12 + m / 60) * 30; d = o.data.copy(); d.transform(B['case'] @ Matrix.Translation(klaus.TURN) @ R3(0, w, 0).to_4x4()); ms.append(d)
    put(ms, e); return e, B
_pose = {}
def surfer(loc, ang=0, f=1, sc=1, board=True, pitch=0, roll=0, m=None):
    if f not in _pose: obs = source(BRO + '/surfers/surfer.blend', 'kid'); S.frame_set(f); _pose[f] = snap([o for o in obs if o.type == 'MESH'])
    e = holder(loc, ang, sc, pitch, roll)
    if m is not None: e.rotation_mode = 'QUATERNION'; e.matrix_world = m
    return put([q for q in _pose[f] if board or 'Riptide' not in q.name], e)
def tiny(loc, ang, clip='Walk', f=10):
    obs = source(BRO + '/bosses/board-giant.blend', 'tiny'); A = next(o for o in obs if o.type == 'ARMATURE'); names = [t.name for t in A.animation_data.nla_tracks]; print('TINY', names); moves.use(A, clip if clip in names else names[0], f)
    return put(snap([o for o in obs if o.type == 'MESH' and '_S' in o.name and '0' in o.name.split('_')[1]]), holder(loc, ang))
def buggy(loc, ang=0, pitch=0, roll=0):
    c = load(BRO + '/hero-buggy/buggy.blend', 'collections', lambda n: n == 'HERO BUGGY')[0]
    obs = load(BRO + '/drivers/nana-nitro/nana-nitro.blend'); t = D.collections.new('nana'); S.collection.children.link(t); [t.objects.link(o) for o in obs]; r = next(o for o in obs if o.type == 'ARMATURE'); r.animation_data.use_nla = False; q = next(x for x in D.actions if 'Seated' in x.name); r.animation_data.action = q; r.animation_data.action_slot = q.slots[0]
    [c.objects.link(D.objects.new('Nana seated', m)) for m in snap([o for o in obs if o.type == 'MESH'])]; S.collection.children.unlink(t); c.hide_render = False; e = holder(loc, ang, 1, pitch, roll); e.instance_type = 'COLLECTION'; e.instance_collection = c; return e


# ------------------------------------------------------------------ staging
def flat(name, c, rough=.8, bump=0, scale=1., c2=None):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; rgb = lambda h: (*[((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4)], 1); p.inputs['Base Color'].default_value = rgb(c); p.inputs['Roughness'].default_value = rough
    if bump or c2:
        g = nt.nodes.new('ShaderNodeNewGeometry'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6; nt.links.new(g.outputs['Position'], n.inputs['Vector'])
        if bump: b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .3; nt.links.new(n.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal'])
        if c2: r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = rgb(c); r.color_ramp.elements[1].color = rgb(c2); r.color_ramp.elements[0].position = .4; r.color_ramp.elements[1].position = .6; nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs['Base Color'])
    return m
def grid(name, f, x0, x1, y0, y1, nx, ny, mt):
    xs, ys = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); z = f(xs, ys); me = D.meshes.new(name); i = np.arange(nx * ny).reshape(ny, nx); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); me.from_pydata(np.stack([xs, ys, z], -1).reshape(-1, 3).tolist(), [], q.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); [me.materials.append(m) for m in (mt if isinstance(mt, list) else [mt])]; return link(D.objects.new(name, me))
def waves(x, y, s, seed, n=5):
    r = np.random.RandomState(seed); o = 0
    for i in range(n):
        for _ in range(3): t = r.uniform(0, tau); o = o + .5 ** i * np.sin((x * cos(t) + y * sin(t)) * 2 ** i / s + r.uniform(0, tau))
    return o / 3
def ground(x, y): d = np.abs(x + 5 * np.sin(y / 40)); return np.clip((d - 19) / 30, 0, 1) ** 1.5 * (7 + 5 * waves(x, y, 22, 3)) + .25 * np.clip((d - 13) / 5, 0, 1) * (1 + waves(x, y, 6, 9)) - .02
def valley():
    snow = flat('snow', 'f4f9ff', .75, .25, 1.6); piste = flat('piste', 'e6f0fb', .7, .3, 3.); grid('ground', ground, -160, 160, -90, 190, 260, 230, snow)
    m = Mesh(); gr = flat('groom', 'cfe0f2', .8)      # tracks of the snow groomer
    for i in range(33):
        x = -12 + .75 * i; pts = [(V((x - 5 * sin(y / 40), y, .012)), X * .13, Z * .02) for y in np.linspace(-60, 150, 60)]; m.loft(pts, gr, 6)
    link2(m, 'groom'); rock = flat('mountain', '7d8fae', .9, .4, .08, 'f4f9ff')
    def ridge(h, s, seed): return lambda x, y: h * (.45 + .3 * waves(x, y * .3, s, seed) + .25 * np.abs(waves(x, y, s * .4, seed + 1))) * np.clip(1 - np.abs((y - 330) / 140), 0, 1) ** .8 - 6
    grid('far', ridge(190, 70, 4), -520, 520, 190, 470, 260, 60, rock)
    tr = [pine(i) for i in range(4)]; n = 0
    while n < 150:
        x, y = rand(-120, 120), rand(-20, 180); d = abs(x + 5 * sin(y / 40))
        if d < 21 or (y < 4 and d < 40): continue
        o = link(D.objects.new('pine', tr[n % 4])); o.location = (x, y, float(ground(np.float64(x), np.float64(y))) - .2); o.scale = (rand(.75, 1.4),) * 3; o.rotation_euler.z = rand(0, 6); n += 1
    m = Mesh(); red, white, w = flat('polered', 'd8362c', .5), flat('polewhite', 'ffffff', .5), flat('rope', 'ffc21f', .5)
    for s in (-1, 1):
        for y in range(-10, 120, 9):
            x = s * 15.5 - 5 * sin(y / 40); [m.lathe((x, y, .5 * i), Z, [(0, .0), (0, .09), (.5, .09), (.5, 0)], red if i % 2 else white, 8) for i in range(4)]; m.ball((x, y, 2.08), (.14,) * 3, w, 8, 6)
    link2(m, 'poles'); sky()
def link2(m, name): o = m.build(name); [c.objects.unlink(o) for c in list(o.users_collection)]; return link(o)
def pine(k):
    m = Mesh(); g, s, t = flat('pine', ('2f7d54', '39905c', '27704f', '43985a')[k], .8), flat('pinesnow', 'f4f9ff', .7), flat('trunk', '6b4a32', .9); m.lathe((0, 0, 0), Z, [(0, .4), (2, .32)], t, 8); n = 5; r = random.Random(k)
    for i in range(n):
        q = i / n; R = 3.0 * (1 - q) + .7; z = 1.3 + 7.6 * q; N = 11
        for mt, k0, dz in ((g, 1, 0), (s, .74, .88)):
            rows = []
            for a_, b_ in ((R * k0, z + dz), (R * k0 * .55, z + dz + 1.25), (.05, z + dz + 2.9)):
                ph = r.uniform(0, 6) if mt is None else i; rows.append([V((cos(tau * j / (N * 2)) * a_ * (1 if j % 2 else .8), sin(tau * j / (N * 2)) * a_ * (1 if j % 2 else .8), b_ - (.34 if j % 2 else 0) * (a_ / R))) for j in range(N * 2)])
            o = len(m.v); [m.v.extend(w) for w in rows]; L = N * 2; [m.face((o + a * L + j, o + a * L + (j + 1) % L, o + (a + 1) * L + (j + 1) % L, o + (a + 1) * L + j), mt, True) for a in range(2) for j in range(L)]
    o = m.build('pine'); d = o.data; D.objects.remove(o); return d
def world(c0, c1, strength):
    w = D.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(b.outputs[0], out.inputs[0]); g = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(g.outputs['Generated'], s.inputs[0]); nt.links.new(s.outputs[2], r.inputs[0]); r.color_ramp.elements[0].color = (*c0, 1); r.color_ramp.elements[1].color = (*c1, 1); r.color_ramp.elements[1].position = .55; nt.links.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = strength
def sun(el, az, e, c=(1, .92, .8), soft=.03): l = link(D.objects.new('sun', D.lights.new('sun', 'SUN'))); l.data.energy = e; l.data.angle = soft; l.data.color = c; l.rotation_euler = (radians(90 - el), 0, radians(az))
def sky(): world((.6, .83, 1), (.04, .27, .9), .8); sun(42, -40, 3.6)
def studio(c='bcd7ee'):
    """A plain curved background."""
    world((.8, .88, 1), (.6, .75, 1), .75); sun(48, -38, 3.2, soft=.06); m = flat('studio', c, .9); grid('studio', lambda x, y: np.clip((y - 9) / 12, 0, 1) ** 2 * 30 + np.clip(y - 21, 0, None) * 5, -150, 150, -120, 40, 3, 161, m)
def cam(p, t, lens=50, w=1600, h=1000, focus=None):
    c = link(D.objects.new('c', D.cameras.new('c'))); S.camera = c; c.location = p; c.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 2000; S.render.resolution_x, S.render.resolution_y = w, h
def puffs(p, n=5, s=1.):
    m = flat('puff', 'ffffff', 1)
    for i in range(n): me = D.meshes.new('puff'); import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=s * (.32 + .16 * i)); [setattr(f, 'smooth', True) for f in b.faces]; b.to_mesh(me); me.materials.append(m); o = link(D.objects.new('puff', me)); o.location = V(p) + V((.5 * i * .8, .3 * i, .8 * i)) * s


CH = (2.0, 1.4, 14.6)
def go():
    if NAME == 'valley':
        valley(); e, B = boss('Tick', 7, 0, (0, 6, 0), radians(8)); tiny((-13.5, 12, 0), radians(22)); buggy((4.6, -11.5, .0), radians(-10)); [surfer((x, y, 0), a_, f) for x, y, a_, f in ((-3.2, -3.5, .3, 5), (-5.2, -1.2, .5, 15), (9.5, 0, -.5, 9))]; cam((-2.5, -36, 4.6), (-2.2, 4, 7.3), 36)
    if NAME == 'punch':
        valley(); boss('Cuckoo', 7, 0, (0, 8, 0), 0); buggy((-2.2, -13.5, .35), radians(14), radians(5), radians(-9)); cam((-21, -22.5, 5.4), (-.6, -4.6, 6.4), 28)
    if NAME == 'backfire':
        valley(); e, B = boss('Backfire', 34, 1, (0, 8, 0), radians(-12)); cam((-22, -19, 9.5), (.6, 8.5, 10.6), 36)
    if NAME == 'midnight':
        valley(); e, B = boss('Midnight', 108, 0, (0, 6, 0), radians(6), (12, 0)); M = e.matrix_basis @ B['stage']; [surfer((0, 0, 0), 0, 5 + 10 * i, .8, i == 9, m=M @ Matrix.Translation(V((sin(tau * i / 3 + .5) * .72, -.95 - cos(tau * i / 3 + .5) * .72, 4.99))) @ R3(0, 0, degrees(tau * i / 3 + .5)).to_4x4() @ Matrix.Scale(.8, 4)) for i in range(3)]; cam((-6, -21, 5.4), (0, 4, 7.7), 33)
    if NAME == 'frozen': valley(); boss('Stopped', 20, 0, (0, 6, 0), radians(10)); cam((-7, -18, 7.5), (0, 4, 8.6), 36)
    if NAME == 'face': studio(); boss('Tick', 31, 0); cam((-3.2, -19, 8.6), (.0, -2.5, 10.0), 62, 1400, 1200)
    if NAME == 'heart': studio(); boss('Tick', 4, 0); cam((-5.5, -14, 1.9), (0, -.9, 3.3), 52)
    if NAME == 'back': studio(); boss('Backfire', 21, 0, ang=radians(152)); cam((-3, -31, 9), (.6, 0, 8.6), 48, 1200, 1300)
    if NAME == 'bird': studio(); boss('Door', 21, 0); cam((.2, -12.5, 12.6), (.85, -2.4, 12.75), 66)
    if NAME == 'damage': studio(); [boss('Tick' if i < 3 else 'Wipeout', 1 if i < 3 else 200, i, (-16.5 + 11 * i, 0, 0), radians(-8 + 5 * i), (11, 55) if i < 3 else None) for i in range(4)]; cam((.5, -60, 9), (.5, 0, 7), 44, 2000, 860)
    if NAME == 'worst': studio(); boss('Tick', 1, 2); cam((-7, -25, 9), (0, 0, 8.3), 48, 1300, 1300)
    if NAME == 'springs': studio(); boss('Wipeout', 56, 2); cam((-8, -26, 11), (0, 0, 9.4), 42, 1300, 1300)
    if NAME == 'ending': studio(); boss('Wipeout', 196, 3, clock=None); cam((-4.6, -15.5, 6), (.1, -.4, 2.75), 41)
    if NAME == 'far': studio(); [boss('Tick', 7, 0, (-11 + 11 * i, 0, 0), 0, lod=i) for i in range(3)]; cam((-3, -45, 8), (0, 0, 7.2), 44, 1900, 1000)
go()
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 5; S.render.resolution_percentage = PCT; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = .62
S.render.image_settings.file_format = 'PNG'; S.render.filepath = os.path.join(OUT, NAME + '.png'); print('READY', round(time.time() - T0)); bpy.ops.render.render(write_still=True); print('T', NAME, round(time.time() - T0))
