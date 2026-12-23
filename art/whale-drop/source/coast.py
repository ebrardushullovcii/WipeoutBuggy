"""One full drop on the coast map. Reads the sibling folders and never saves them.
blender -b -P coast.py -- probe                      finds flat, open places on the roads and photographs the best
blender -b -P coast.py -- still FRAME [percent] [samples] [out.png]
blender -b -P coast.py -- film FIRST LAST            960 x 600 frames into work/film, finished ones are skipped"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from anim import Track, ease, use
import json
T0 = time.time(); MODE = ARGS[0]; MAP = WORK + '/map-coast.blend'; bpy.ops.wm.open_mainfile(filepath=MAP if os.path.exists(MAP) else ART + '/map-coast/map-coast.blend', load_ui=False); S = bpy.context.scene
act = D.collections.new('Drop'); S.collection.children.link(act); G = D.objects['Sunbreak • ground']; rnd = random.Random(5); U = rnd.uniform
ROAD = {int(k): [V(p) for p in v] for k, v in json.load(open(ART + '/bosses/source/paths.json')).items()}
from mathutils.bvhtree import BVHTree
TREE = BVHTree.FromObject(G, bpy.context.evaluated_depsgraph_get())       # built once: casting on the object rebuilds it every frame
def height(x, y): p = TREE.ray_cast(V((x, y, 90)), V((0, 0, -1)))[0]; return p.z if p else 0
def heading(q, i): d = q[min(i + 6, len(q) - 1)] - q[max(i - 6, 0)]; d.z = 0; return d.normalized()
def under(): return [o for k in D.collections if k.name.startswith('05 |') for o in k.objects]
def camera(loc, tgt, lens):
    c = D.objects.get('Shot') or D.objects.new('Shot', D.cameras.new('Shot'))
    if c.name not in S.collection.objects: S.collection.objects.link(c)
    c.location = loc; c.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 1600; c.data.clip_start = .1; S.camera = c
def engine(px, py, spp): gpu(S, spp); S.cycles.use_denoising = True; S.cycles.denoiser = 'OPTIX'; S.cycles.max_bounces = 4; S.cycles.use_adaptive_sampling = True; S.render.use_persistent_data = MODE == 'film' or ',' in ''.join(ARGS[1:2]); S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = px, py, 100; S.render.image_settings.file_format = 'PNG'

if MODE == 'probe':
    solid_ = [(o, V(sum((V(b) for b in o.bound_box), V()) / 8)) for k in D.collections if not k.name.startswith('05 |') for o in k.objects if o.type == 'MESH' and max(o.dimensions) < 40]; P = np.array([tuple(o.matrix_world @ c) for o, c in solid_]); found = []
    for k, q in ROAD.items():
        for i in range(50, len(q) - 60, 8):
            p = q[i]; d = heading(q, i); s = np.array([(x, y, height(p.x + x, p.y + y)) for r in (3, 6, 8.5) for a in range(10) for x, y in ((r * cos(tau * a / 10), r * sin(tau * a / 10)),)]); A = np.c_[s[:, :2], np.ones(len(s))]; c, *_ = np.linalg.lstsq(A, s[:, 2], rcond=None); rough = np.abs(A @ c - s[:, 2]).max(); slope = np.hypot(*c[:2])
            near = int((np.linalg.norm(P[:, :2] - np.array(p.xy), axis=1) < 9.5).sum()); r = P[:, :2] - np.array(p.xy); al = r @ np.array(d.xy); sd = np.abs(r @ np.array((d.y, -d.x))); lane = int(((al > 8) & (al < 27) & (sd < 5) & (P[:, 2] > p.z + .6)).sum())
            found.append((rough + slope * 2 + near * .12 + lane * .25, k, i, round(float(rough), 2), round(float(slope), 3), near, lane))
    found.sort(); best = []
    for f in found:
        if all(f[1] != b[1] or abs(f[2] - b[2]) > 40 for b in best): best.append(f)
    print('PLACES', best[:8]); D.batch_remove([o for o in under() if min((o.location.xy - ROAD[b[1]][b[2]].xy).length for b in best[:6]) > 45])
    for j, f in enumerate(best[:6]):
        q = ROAD[f[1]]; p = q[f[2]]; d = heading(q, f[2]); c = p + d * 27; engine(480, 300, 8); camera((c.x, c.y, height(c.x, c.y) + 6.2), p + Z * 5, 28); S.render.filepath = WORK + '/site_%d_%d_%d.png' % (j, f[1], f[2]); bpy.ops.render.render(write_still=True); print('SITE', j, f, round(time.time() - T0, 1), flush=True)
    sys.exit()

# ------------------------------------------------------------------ cast
SITE = (2, 226); IMPACT = 44; f0 = IMPACT - 30; LAST = 199             # film frame 44 is frame 30 of Whale_Drop
q = ROAD[SITE[0]]; p0 = q[SITE[1]]; d = heading(q, SITE[1]); n = V((d.y, -d.x, 0)); face = math.atan2(d.y, d.x) + pi / 2
s = np.array([(x, y, height(p0.x + x, p0.y + y)) for r in (2, 5, 8) for a in range(12) for x, y in ((r * cos(tau * a / 12), r * sin(tau * a / 12)),)]); c, *_ = np.linalg.lstsq(np.c_[s[:, :2], np.ones(len(s))], s[:, 2], rcond=None); up = V((-c[0], -c[1], 1)).normalized(); LEAN = Z.rotation_difference(up).to_matrix().to_4x4(); P0 = V((p0.x, p0.y, height(p0.x, p0.y)))
BASE = Matrix.Translation(P0) @ LEAN @ Matrix.Rotation(face, 4, 'Z'); D.batch_remove([o for o in under() if (o.location.xy - p0.xy).length > 70])
for o in under(): o.hide_render = (o.location.xy - p0.xy).length < 8.2      # the mark needs a clean floor
for o in D.objects:
    if o.name.startswith(('Port flag', 'Course stake')) and (o.matrix_world.translation.xy - p0.xy).length < 11: o.hide_render = True
def spot(u, v, dz=0): w = p0 + n * u + d * v; return V((w.x, w.y, height(w.x, w.y) + dz))
def load(path, names=None, coll=None):
    with D.libraries.load(path) as (a, b): b.objects = [k for k in a.objects if names is None or names(k)]
    for o in b.objects: (coll or act).objects.link(o); o.hide_viewport = False; o.hide_set(False)
    return list(b.objects)
def snap(obs):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in obs: e = o.evaluated_get(dg); m = D.meshes.new_from_object(e, depsgraph=dg); m.transform(e.matrix_world); out.append(m)
    return out
def drop(obs): D.batch_remove(obs)
def ob(m, name='X'): o = D.objects.new(name, m); act.objects.link(o); return o

kid = load(ART + '/surfers/surfer.blend'); im = next(i for i in D.images if i.name.startswith('face0')); new = D.images.load(ART + '/surfers/crowd/source/maps/surfer-face.png'); px = np.empty(len(new.pixels), F); new.pixels.foreach_get(px); im.pixels.foreach_set(px); im.update(); im.pack(); D.images.remove(new)       # his corrected mouth
arm = next(o for o in kid if o.type == 'ARMATURE'); body = [o for o in kid if o.type == 'MESH']; body.sort(key=lambda o: 'Riptide' in o.name); fr = arm.animation_data.action.frame_range if arm.animation_data and arm.animation_data.action else (1, 25); print('KID', [o.name for o in body], tuple(fr), flush=True)
WALK = []; NW = 10
for i in range(NW): S.frame_set(int(round(fr[0] + (fr[1] - fr[0]) * i / NW))); WALK.append(snap(body))
S.frame_set(int(fr[0]) + 2); keep = {b.name: b.matrix_basis.copy() for b in arm.pose.bones}; arm.animation_data_clear(); GAWK = []
for tilt in (0, 14, 27, 36):
    for b in arm.pose.bones: b.matrix_basis = keep[b.name]
    bpy.context.view_layer.update(); b = arm.pose.bones['head']; m = b.matrix.copy(); h = m.to_translation(); b.matrix = Matrix.Translation(h) @ Matrix.Rotation(radians(-tilt), 4, 'X') @ Matrix.Translation(-h) @ m; GAWK.append(snap(body))
drop(kid)
sq = load(ROOT + '/squashed-surfer.blend'); arm = next(o for o in sq if o.type == 'ARMATURE'); sm = [o for o in sq if 'LOD0' in o.name]; FLAT = {}
for k, N in (('Splat', 20), ('Flat_Loop', 30), ('Peel', 47), ('Walk', 20), ('Flutter', 36)): FLAT[k] = []; [(use(arm, 'Squashed_' + k, f + 1), FLAT[k].append(snap(sm)[0])) for f in range(N + (k in ('Splat', 'Peel')))]
drop(sq)
whale = load(ROOT + '/whale.blend'); wa = next(o for o in whale if o.type == 'ARMATURE'); wa.matrix_world = BASE
spl = load(ROOT + '/splash.blend'); sa = next(o for o in spl if o.type == 'ARMATURE'); sa.matrix_world = BASE
MARK = {o.name.split('_')[1]: (o, coords(o)) for o in load(ROOT + '/marks.blend')}
for o, _ in MARK.values(): o.location = (0, 0, 0)
def lay(k, sc, turn, dz):
    o, c = MARK[k]; o.hide_render = sc <= .01; a = face + turn; w = np.stack([p0.x + sc * (c[:, 0] * cos(a) - c[:, 1] * sin(a)), p0.y + sc * (c[:, 0] * sin(a) + c[:, 1] * cos(a)), np.zeros(len(c))], 1)
    for i in range(len(w)): w[i, 2] = height(w[i, 0], w[i, 1]) + dz
    o.data.vertices.foreach_set('co', w.astype(F).ravel()); o.data.update()
# the buggy with its driver, and the lamp on its wing
with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
CAR = b.collections[0]
with D.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (a, b): b.objects = a.objects; b.actions = [k for k in a.actions if 'Seated' in k]
nana = list(b.objects); ac = b.actions[0]
for o in nana: act.objects.link(o)
r = next(o for o in nana if o.type == 'ARMATURE'); r.animation_data.use_nla = False; r.animation_data.action = ac; r.animation_data.action_slot = ac.slots[0]
for m in snap([o for o in nana if o.type == 'MESH']): CAR.objects.link(D.objects.new('Nana seated', m))
drop(nana); CAR.hide_render = False; car = ob(None, 'Car'); car.instance_type = 'COLLECTION'; car.instance_collection = CAR
lamp = load(ROOT + '/whale-signal.blend'); la = next(o for o in lamp if o.type == 'ARMATURE'); la.parent = car; la.location = (.86, -1.2, 1.14)
CARP = spot(1.2, 13.4); CARF = face + pi + .1

# in the ring: (sideways, ahead, frame it stops and looks up). The first four end up on the belly.
IN = [(-1.6, 2.6, 24), (1.5, 2.3, 21), (-1.2, -.8, 26), (1.4, -1.2, 19), (-4.4, 4.0, 18), (3.9, 4.6, 23), (.3, 6.3, 20), (-5.4, .4, 25), (5.3, .2, 22), (-3.4, -4.4, 27), (3.6, -3.9, 24), (.2, -5.6, 28), (-6.3, 3.0, 21), (6.4, 2.9, 26), (-2.4, 6.6, 27), (3.0, 6.9, 17)]
FLY = {4: (-8.8, 7.4, 6.2), 5: (8.6, 8.2, 7.4), 8: (9.4, -1.8, 5.6), 12: (-10.2, 1.4, 7), 14: (-6.4, 10.2, 5), 6: (-9.6, 12.6, 3.7), 15: (5.4, 12.8, 5.2)}      # washed away flat: sideways, ahead, height
OUT = [(-3.6, -11.2, 34), (-1.2, -12.4, 31), (1.6, -10.8, 36), (4.2, -12.2, 33), (-5.4, -13.8, 38), (.4, -14.8, 40), (2.8, -15.4, 37), (5.8, -14.6, 41), (-2.6, -16.6, 42), (-.6, -18.2, 39)]
crew = []
for j, (u, v, stop) in enumerate(IN + OUT):
    o = [ob(m, 'Surfer') for m in WALK[0]]; crew.append(dict(u=u, v=v, stop=stop, o=o, ph=rnd.randrange(NW), yaw=U(-.12, .12), inside=j < len(IN), id=j, peel=IMPACT + 82 + (j * 7) % 19, flat=ob(FLAT['Splat'][0], 'Flat'), spin=U(-.5, .5) + (pi if j % 3 == 0 else 0)))
SPEED = .125
CLOCK = [0]
def play(arm, clip, frame):
    """Every rig keeps its own time: its strip is moved so that `frame` falls on scene frame 1000."""
    for t in arm.animation_data.nla_tracks:
        t.mute = t.name != clip
        if not t.mute: t.strips[0].frame_start_ui = 1001 - frame
def stage(f):
    w = f - f0; play(wa, 'Whale_Drop', min(157, max(1, w + 1))); t = f - IMPACT
    for o in whale: o.hide_render = w < 0 or w > 156
    play(sa, 'Splash_Burst', min(37, max(1, t + 1)))
    lay('Ring', 0 if t >= 0 else ease((f - 1) / 7) * (1 + .025 * sin(f * .7)), -f * .022, .07); lay('Shadow', 0 if w < 0 or t >= 5 else .2 + .8 * min(1, w / 30) ** 1.6, 0, .09); lay('Puddle', 0 if t < 1 else .35 + .65 * ease(t / 7), 0, .06)
    play(la, 'Signal_Call', min(31, max(1, f - 1))); TT = time.time(); S.frame_set(1000); CLOCK[0] = round(time.time() - TT, 2); jolt = .34 * bump_(t, 0, 9) + .1 * bump_(t, 9, 15); car.location = CARP + Z * jolt; gx = math.atan2(height(*(CARP - d * 1.4).xy) - height(*(CARP + d * 1.4).xy), 2.8); car.rotation_euler = (gx + .1 * bump_(t, 1, 11), .02 * sin(f * 1.7), CARF)
    for k in crew:
        j = k['id']; u, v = k['u'], k['v'] - SPEED * max(0, k['stop'] - f); g = spot(u, v); M = Matrix.Translation(g); squashed = k['inside'] and t >= 0
        for q_, o in enumerate(k['o']):
            if not squashed:
                walking = f < k['stop']; ms = WALK[(int(f * NW / 24) + k['ph']) % NW] if walking else GAWK[min(3, max(0, (f - k['stop']) // 2)) if w < 46 or k['inside'] else 1]; o.data = ms[q_]
                hop = 0 if k['inside'] else .55 * bump_(t - (abs(v) - 9) * .5, 0, 9); o.matrix_world = Matrix.Translation(Z * hop) @ M @ Matrix.Rotation(face + k['yaw'], 4, 'Z')
            elif q_ == 0: o.hide_render = True
            else:       # the board stays behind, flat on the ground
                m = WALK[0][q_]; c_ = sum((V(b) for b in o.bound_box), V()) / 8; o.data = m; g2 = spot(u * 1.16 + .5, v * 1.12 + .3, .13); o.matrix_world = Matrix.Translation(g2) @ LEAN @ Matrix.Rotation(j * 1.7, 4, 'Z') @ Matrix.Rotation(pi / 2, 4, 'X') @ Matrix.Translation(-c_)
        if not squashed: k['o'][0].hide_render = False
        e = k['flat']; e.hide_render = not squashed or j < 4
        if e.hide_render: continue
        R = Matrix.Rotation(face + k['spin'], 4, 'Z'); land = 26 + j % 5; pl = k['peel'] - IMPACT
        if j in FLY and t < land:
            a = FLY[j]; x = t / land; g = spot(u, v).lerp(spot(a[0], a[1]), x); g.z += 4 * a[2] * x * (1 - x); e.data = FLAT['Flutter'][(t * 2 + j * 7) % 36]; e.matrix_world = Matrix.Translation(g) @ Matrix.Rotation((.5 * sin(x * 9 + j) + .25) * (1 if u > 0 else -1) * (1 - x), 4, d) @ Matrix.Rotation(face + k['spin'] * ease((x - .5) / .5), 4, 'Z') @ Matrix.Translation(Z) @ Matrix.Rotation(radians(72) * (1 - ease((x - .55) / .45)), 4, 'X') @ Matrix.Translation(-Z); continue       # sails upright, face to the camera, then settles on its back
        if j in FLY: g = spot(*FLY[j][:2]); t1 = t - land
        else: t1 = t
        if t < pl: e.data = FLAT['Splat'][t1] if t1 <= 20 else FLAT['Flat_Loop'][(t1 - 20) % 30]; e.matrix_world = Matrix.Translation(g + Z * .1) @ LEAN @ R; continue
        t2 = t - pl
        if t2 <= 47: turn = 0; e.data = FLAT['Peel'][t2]; e.matrix_world = Matrix.Translation(g + Z * (.1 * (1 - t2 / 47))) @ LEAN @ R; continue
        t3 = t2 - 47; g = spot((FLY[j][0] if j in FLY else u), (FLY[j][1] if j in FLY else v) + .06 * t3 * 0) ; h = Matrix.Rotation(face + k['spin'], 4, 'Z') @ V((0, -1, 0)); g = g + h * .06 * t3; g.z = height(g.x, g.y); e.data = FLAT['Walk'][t3 % 20]; e.matrix_world = Matrix.Translation(g) @ R
    look = Track(z=[(0, 2.4), (f0 - 2, 2.6), (f0 + 14, 5.4), (IMPACT - 7, 5.2), (IMPACT, 2.6, 'in'), (IMPACT + 62, 2.6), (IMPACT + 84, 7.6), (IMPACT + 100, 6), (IMPACT + 122, 2)], b=[(0, 0), (LAST, 1.6, 'l')]); shake = .34 * math.exp(-t / 6) if t >= 0 else 0
    e = CARP + d * 12 - n * 3.6; e = V((e.x, e.y, P0.z + 7.6)) - d * look('b', f); camera(e + V((sin(f * 2.9), cos(f * 2.3), sin(f * 3.7))) * shake * .5, P0 + Z * look('z', f) + V((0, 0, sin(f * 3.1))) * shake, 25); bpy.context.view_layer.update()
def bump_(t, a, b): return sin(pi * (t - a) / (b - a)) if a < t < b else 0
print('READY', round(time.time() - T0, 1), flush=True)
if MODE == 'still':
    pct = int(ARGS[2]) if len(ARGS) > 2 else 40; engine(16 * pct, 10 * pct, int(ARGS[3]) if len(ARGS) > 3 else 16)
    for f in [int(a) for a in ARGS[1].split(',')]: stage(f); print('STAGED', f, round(time.time() - T0, 1), 'of that frame_set', CLOCK, flush=True); S.camera.data.lens = 21 if len(ARGS) > 4 else 25; S.render.filepath = os.path.join(ROOT, ARGS[4]) if len(ARGS) > 4 else WORK + '/coast_%03d.png' % f; bpy.ops.render.render(write_still=True); print('SHOT', f, round(time.time() - T0, 1), flush=True)
if MODE == 'film':
    engine(960, 600, 24); os.makedirs(WORK + '/film', exist_ok=True)
    for f in range(int(ARGS[1]), int(ARGS[2]) + 1):
        o = WORK + '/film/%03d.png' % f
        if os.path.exists(o): continue
        stage(f); S.render.filepath = WORK + '/film/part.png'; bpy.ops.render.render(write_still=True); os.replace(WORK + '/film/part.png', o); print('FILM', f, round(time.time() - T0, 1), flush=True)
