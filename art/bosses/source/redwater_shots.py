"""Pictures of the Redwater bosses on their map. blender -b -P redwater_shots.py -- percent samples outdir scene...   Reads the sibling folders, never saves them. All scenes: see the end."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
import anim; from mathutils.bvhtree import BVHTree
PCT, SPP, OUT = int(ARGS[0]), int(ARGS[1]), os.path.join(ROOT, ARGS[2]); T0 = time.time(); bpy.ops.wm.open_mainfile(filepath=ART + '/map-redwater/map-redwater.blend', load_ui=False); S = bpy.context.scene; G = D.objects['Redwater • ground']; TREE = BVHTree.FromObject(G, bpy.context.evaluated_depsgraph_get()); act = D.collections.new('Cast'); S.collection.children.link(act)
ROAD = {k: [D.objects['SurferPath_0%d' % k].matrix_world @ p.co.to_3d() for p in D.objects['SurferPath_0%d' % k].data.splines[0].points] for k in range(1, 5)}
def height(x, y): p = TREE.ray_cast(V((x, y, 90)), -Z)[0]; return p.z if p else 0
def on(p, dz=0): return V((p[0], p[1], height(p[0], p[1]) + dz))
def stand(p, d, dz=0, span=3, lean=1):
    """Matrix for something that stands at p and looks along d, tilted with the ground."""
    d = V((d[0], d[1], 0)).normalized(); s = d.cross(Z); a = on(V(p) + d * span) - on(V(p) - d * span); b = on(V(p) + s * span) - on(V(p) - s * span); n = b.cross(a).normalized(); n = n if n.z > 0 else -n; n = Z.lerp(n, lean).normalized(); y = -(d - n * n.dot(d)).normalized(); x = y.cross(n); M = Matrix((x, y, n)).transposed().to_4x4(); M.translation = on(p, dz); return M
def road(k, i, side=0, ahead=0): q = ROAD[k]; i = max(6, min(len(q) - 7, i)); d = q[i + 6] - q[i - 6]; d.z = 0; d.normalize(); n = V((d.y, -d.x, 0)); return on(q[i] + n * side + d * ahead), d, n
def put_(m, M, name='cast'): o = D.objects.new(name, m); act.objects.link(o); o.matrix_world = M; return o
_c = {}
def pose(path, clip, frame, step=0, keep=lambda o: True):
    """A frozen copy of one frame, as meshes in the model's own space."""
    k = (path, clip, frame, step)
    if k in _c: return _c[k]
    with D.libraries.load(ART + '/' + path) as (a, b): b.objects = a.objects
    L = [o for o in b.objects if o]; tmp = D.collections.new('tmp'); S.collection.children.link(tmp); [tmp.objects.link(o) for o in L]; arm = next((o for o in L if o.type == 'ARMATURE'), None); out = []
    ms = [o for o in L if o.type == 'MESH' and keep(o) and not o.name.split('.')[0].endswith(('LOD1', 'LOD2', 'LOD3')) and ('_S' not in o.name[:4] or str(step) in o.name.split('_')[1])]
    for o in ms: o.hide_viewport = False; o.hide_set(False)
    if clip: anim.use(arm, clip, frame)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in ms: e = o.evaluated_get(dg); m = D.meshes.new_from_object(e, depsgraph=dg); m.transform(e.matrix_world); out.append(m)
    D.batch_remove(L); D.collections.remove(tmp); _c[k] = out; return out
def cast(path, clip, frame, M, step=0, sc=1, **k): return [put_(m, M @ Matrix.Scale(sc, 4)) for m in pose(path, clip, frame, step, **k)]
SH, FIN, BUL, WAK, KC = 'bosses/shark-rider.blend', 'bosses/shark-fin.blend', 'bosses/sand-bulge.blend', 'bosses/sand-wake.blend', 'bosses/kite-captain.blend'
_car = []
def buggy(M):
    if not _car:
        with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
        _car.append(b.collections[0])
    e = put_(None, M, 'car'); e.instance_type = 'COLLECTION'; e.instance_collection = _car[0]; return e
def tower(i, kind='water-cannon/water-cannon.blend'):
    q = D.objects['TowerSquare_%02d' % i]; t_ = q.matrix_world.translation; e = q.matrix_world.to_euler(); M = Matrix.Translation(on(t_)) @ Matrix.Rotation(e.z, 4, 'Z'); L = cast(kind, None, 1, M, keep=lambda o: o.name[:3] in ('01 ', '02 ', '03 ')); bpy.context.view_layer.update(); print('TOWER', i, tuple(q.scale), len(L), [tuple(round(v, 1) for v in o.dimensions) for o in L]); return L, M.translation.copy()
def crowd(k, i, n, seed=3, w=4.2, gap=1.7, clip='Run'):
    r = random.Random(seed)
    for j in range(n):
        p, d, s = road(k, i, r.uniform(-w, w), -gap * j * .5 + r.uniform(-.5, .5)); who = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')[j % 6]
        for m in pose('surfers/crowd/surfer-crowd.blend', clip, 1 + (j * 5) % 18, 0, keep=lambda o, who=who: False) if False else surfer(who, j): put_(m, stand(p, d))
_s = {}
def surfer(who, j):
    if not _s:
        with D.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (a, b): b.objects = a.objects; b.actions = a.actions
        L = [o for o in b.objects if o]; tmp = D.collections.new('tmp'); S.collection.children.link(tmp); [tmp.objects.link(o) for o in L]; arm = next(o for o in L if o.type == 'ARMATURE'); act_ = next(x for x in b.actions if x.name.split('.')[0].endswith('Run')); arm.animation_data_create(); arm.animation_data.use_nla = False; arm.animation_data.action = act_; arm.animation_data.action_slot = act_.slots[0]; f0, f1 = act_.frame_range
        for f in range(4):
            S.frame_set(int(round(f0 + (f1 - f0) * f / 4))); dg = bpy.context.evaluated_depsgraph_get()
            for o in L:
                if o.type == 'MESH' and o.name.split('.')[0].endswith('LOD1'): o.hide_viewport = False; o.hide_set(False); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = D.meshes.new_from_object(e, depsgraph=dg); m.transform(e.matrix_world); _s.setdefault(o.name.split('-')[1].split('_')[0], []).append(m)
        D.batch_remove(L); D.collections.remove(tmp)
    q = _s.get(who) or next(iter(_s.values())); return [q[j % len(q)]]
def clear(): D.batch_remove(list(act.objects))
def shoot(name, loc, tgt, lens, size=(1600, 900), exposure=None):
    c = D.objects.get('Shot') or D.objects.new('Shot', D.cameras.new('Shot'))
    if c.name not in S.collection.objects: S.collection.objects.link(c)
    c.location = loc; c.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_start = .1; c.data.clip_end = 3000; S.camera = c; gpu(S, SPP); S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE' if SPP > 40 else 'OPTIX'; S.cycles.max_bounces = 4; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = *size, PCT; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGB'
    if exposure is not None: S.view_settings.exposure = exposure
    S.render.filepath = OUT + '/' + name + '.png'; bpy.ops.render.render(write_still=True); print('SHOT', name, round(time.time() - T0, 1), flush=True)
def far(M, v): return M @ V(v)
FLAT = (2, 300)       # an open stretch of road
def sites():
    """The flattest places on the roads, for close-ups."""
    r = []
    for k, q in ROAD.items():
        for i in range(30, len(q) - 30, 6): h = [height(q[i].x + 9 * cos(a), q[i].y + 9 * sin(a)) for a in np.linspace(0, tau, 13)]; r.append((round(max(h) - min(h), 2), k, i, len(q)))
    print('FLAT', sorted(r)[:10])

exec(open(HERE + '/redwater_scenes.py', encoding='utf8').read())
import traceback
for n in ARGS[3:]:
    clear()
    try: SCENES[n]()
    except Exception: print('Error in scene', n); traceback.print_exc()
