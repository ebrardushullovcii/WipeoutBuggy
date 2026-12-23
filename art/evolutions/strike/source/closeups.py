# Large pictures on plain paper, with the surfers and the car parts put together as the game will: python run.py closeups.py <picture> [width] [samples] [folder]. Run parts.py first
import bpy, bmesh, os, sys, time; from math import *; from mathutils import Matrix, Vector as V, Euler
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); EVO = os.path.dirname(R); ART = os.path.dirname(EVO); A = sys.argv[sys.argv.index('--') + 1:]; NAME = A[0]; PX = int(A[1]) if len(A) > 1 else 900; SPP = int(A[2]) if len(A) > 2 else 16; OUT = os.path.join(R, A[3] if len(A) > 3 else 'work'); T0 = time.time(); D = bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; PIECES = []; LIB = {}; ACT = {}
ST, IC, EP, SA, FX, SU = 'evolutions/strike/strike.blend', 'evolutions/its-catching/its-catching.blend', 'evolutions/strike/work/evolved-parts.blend', 'last-weapons/sunscreen-slick.blend', 'more-weapons/frost-exhaust.blend', 'surfers/crowd/surfer-crowd.blend'
T = lambda x, y, z=0: Matrix.Translation((x, y, z)); RZ = lambda a: Matrix.Rotation(radians(a), 4, 'Z')
def lib(f):
    if f not in LIB:
        with D.libraries.load(os.path.join(ART, f)) as (a, b): b.objects = list(a.objects)
        for o in b.objects: S.collection.objects.link(o); o.hide_render = True
        LIB[f] = {o.name.split('.')[0]: o for o in b.objects}
    return LIB[f]
def snap(o, M, drop=None):
    bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); a = o.find_armature() or o; r = a
    while r.parent: r = r.parent
    me.transform(r.matrix_world.inverted() @ o.matrix_world)
    if drop and drop in o.vertex_groups: i = o.vertex_groups[drop].index; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[v.index] for v in o.data.vertices if any(g.group == i and g.weight > .5 for g in v.groups)], context='VERTS'); bm.to_mesh(me); bm.free()
    PIECES.append((me, M))
def put(f, names, clip, frame, M):
    L = lib(f)
    for n in names.split('+'):
        o = L[n]; a = o.find_armature() or o
        for x in {a, o}:
            if x.animation_data:
                x.animation_data.action = None
                for t in x.animation_data.nla_tracks: t.mute = t.name != clip
        S.frame_set(frame); snap(o, M)
def kid(who, clip, frame, M):
    L = lib(SU); k = L['surfer-crowd']; k.animation_data_create()
    if not ACT:
        for f in ('evolutions/strike/surfer-strike.blend', 'evolutions/its-catching/surfer-achoo.blend', 'last-weapons/surfer-last.blend', 'more-weapons/surfer-actions.blend'):
            with D.libraries.load(os.path.join(ART, f)) as (a, b): b.actions = list(a.actions)
            for q in b.actions: ACT.setdefault(q.name.split('.')[0], q)
    k.animation_data.action = ACT[clip]; k.animation_data.action_slot = ACT[clip].slots[0]; S.frame_set(frame); snap(L['surfer-%s_LOD0' % who], M, 'board')
def head(f, rig, clip, frame):
    a = lib(f)[rig]; a.animation_data.action = None
    for t in a.animation_data.nla_tracks: t.mute = t.name != clip
    S.frame_set(frame); bpy.context.view_layer.update(); b = a.pose.bones['head']; return b.matrix @ b.bone.matrix_local.inverted()
def bowler(who, f, M, face=1): kid(who, 'Surfer_Bowl', f, M); put(ST, 'StrikeBall_Mesh', 'Ball_Roll', face, M @ T(0, -.98, .42))
def lane(n0, n1, M, arrows=(0,)):
    for i in range(n0, n1): put(ST, 'Lane_Arrows' if i in arrows else 'Lane_Mesh', 'Lane_Land', 17, M @ T(0, 2 * i))
def germ(clip, f, hat, M): put(IC, 'Germ_Mesh+Germ_Hat_%d' % hat, clip, f, M)
def nose(who, f, hat, M, frozen=True): kid(who, 'Surfer_Frozen', 1, M); germ('Germ_Nose', f, hat, M @ T(0, -1.20, .78) @ RZ(180)); put(FX, 'IceBlock_Snow+IceBlock_Ice', 'Ice_Shake', 1, M) if frozen else None
def snowman(new, clip, f, M):
    if new: put(EP, 'Snowman_Mesh', 'Snowman_' + clip, f, M); H = head(EP, 'Snowman_Rig', 'Snowman_' + clip, f); put(IC, 'Passenger_Mesh', 'Passenger_' + clip, f, M @ H)
    else: put(FX, 'Snowman_Mesh', 'Snowman_' + clip, f, M)
def coffin(new, M):
    if new: put(EP, 'Coffin_Base+Bottle_5+Count_Mesh+CountBall_Mesh', 'Count_Idle', 5, M)
    else:
        L = lib(SA)
        for n in ('Coffin_Base', 'Count_Rig'): L[n].location.z = L['Seat_5'].location.z
        put(SA, 'Coffin_Base+Bottle_5+Count_Mesh', 'Count_Idle', 5, M)
# The car parts next to level 5 are drawn larger than they are, both by as much
LABEL = None; AZ, EL, GROUND = 18, 14, True
if NAME == 'strike-up-close':
    AZ, EL = 20, 15; lane(-1, 2, T(0, 0), (0,)); bowler('kip', 3, T(-1.1, -.7, .12) @ RZ(8)); bowler('coco', 7, T(1.5, .9, .12) @ RZ(-6)); kid('june', 'Surfer_PinFly', 5, T(3.0, .2, 2.2) @ RZ(30) @ Matrix.Rotation(radians(58), 4, 'Y'))
    put(ST, 'Pin_Mesh', 'Pin_Wobble', 7, T(-2.8, -.2, .12)); put(ST, 'Pin_Mesh', 'Pin_Wobble', 15, T(-2.9, 1.9, .12)); put(ST, 'StrikeSign_Mesh', 'Strike_Pop', 24, T(-.3, 4.2, 2.5) @ RZ(12))
if NAME == 'strike-ball': AZ, EL = 28, 12; bowler('kip', 3, T(0, 0) @ RZ(0))
if NAME == 'strike-sunshade': AZ, EL = 22, 6; coffin(True, T(0, 0))
if NAME == 'strike-next-to-level-5':
    AZ, EL = 0, 17; LABEL = ('Level 5', 'Strike!'); X = 4.9
    K = Matrix.Scale(1.5, 4); coffin(False, T(-X - 3.1, -2.4) @ RZ(14) @ K); coffin(True, T(X - 3.1, -2.4) @ RZ(14) @ K); lane(0, 2, T(X, 0), (0,)); bowler('kip', 3, T(X + .5, -.2, .12) @ RZ(14)); bowler('june', 9, T(X + 2.2, 1.9, .12) @ RZ(-8)); put(ST, 'StrikeSign_Mesh', 'Strike_Pop', 24, T(X + .7, 4.4, 2.6) @ Matrix.Scale(.85, 4))
    for i in range(0, 2): put(SA, 'Slick_Tile+Sun_Relief' if i == 0 else 'Slick_Tile', 'Slick_Land', 40, T(-X, 2 * i))
    kid('kip', 'Surfer_Slide', 4, T(-X + .5, -.2, .1) @ RZ(14)); kid('june', 'Surfer_Slide', 9, T(-X + 2.2, 1.9, .1) @ RZ(-8))
if NAME == 'its-catching-up-close':
    AZ, EL = 0, 9; nose('kip', 12, 2, T(-2.1, .3) @ RZ(74)); germ('Germ_Idle', 7, 1, T(.75, -.7) @ RZ(8)); germ('Germ_Leap', 13, 3, T(2.55, .5, .75) @ RZ(-16))
if NAME == 'its-catching-hats': AZ, EL = 0, 7; [germ(c, f, h, T(x, 0) @ RZ(a)) for c, f, h, x, a in (('Germ_Idle', 7, 1, -1.75, 14), ('Germ_Leap', 13, 2, 0, 0), ('Germ_Melt', 16, 3, 1.75, -10))]
if NAME == 'its-catching-passenger': AZ, EL = 0, 8; snowman(True, 'Sniffle', 19, T(-.42, 0) @ RZ(192)); snowman(True, 'Sneeze', 13, T(.42, 0) @ RZ(160))
if NAME == 'its-catching-next-to-level-5':
    AZ, EL = 0, 10; LABEL = ('Level 5', "It's Catching"); X = 2.6; K = Matrix.Scale(1.9, 4)
    snowman(False, 'Sniffle', 19, T(-X - 1.35, -1.0, .6) @ RZ(196) @ K); kid('kip', 'Surfer_Frozen', 1, T(-X + .75, .2) @ RZ(30)); put(FX, 'IceBlock_Snow+IceBlock_Ice', 'Ice_Shake', 1, T(-X + .75, .2) @ RZ(30))
    snowman(True, 'Sniffle', 19, T(X - 1.65, -1.0, .6) @ RZ(196) @ K); nose('kip', 12, 1, T(X - .15, .5) @ RZ(80)); germ('Germ_Leap', 13, 2, T(X + 2.5, -.4, .75) @ RZ(-14))
for o in list(D.objects): D.objects.remove(o)
OB = []
for me, M in PIECES: o = D.objects.new('piece', me); S.collection.objects.link(o); o.matrix_world = M; OB.append(o)
P = [M @ v.co for me, M in PIECES for v in me.vertices]; az, el = radians(AZ), radians(EL); v = V((sin(az) * cos(el), -cos(az) * cos(el), sin(el))); back = V((-sin(az), cos(az), 0)); side = V((cos(az), sin(az), 0)); low = max(0, min(p.z for p in P)) if 'lane' in NAME or NAME.startswith('strike-up') or NAME.startswith('strike-next') else min(p.z for p in P); mid = (V([min(p[i] for p in P) for i in range(3)]) + V([max(p[i] for p in P) for i in range(3)])) / 2; k = max(max(p[i] for p in P) - min(p[i] for p in P) for i in range(3))
def mat(c, r): m = D.materials.new('paper'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
prof = [(-9 * k, 0), (2.2 * k, 0)] + [(2.2 * k + 2 * k * sin(pi / 2 * i / 12), 2 * k * (1 - cos(pi / 2 * i / 12))) for i in range(1, 13)] + [(4.2 * k, 14 * k)]; me = D.meshes.new('paper'); me.from_pydata([V((mid.x, mid.y, low)) + back * d + side * w + V((0, 0, h)) for d, h in prof for w in (-14 * k, 14 * k)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat((.36, .47, .53), .9)); S.collection.objects.link(D.objects.new('paper', me))
for sd, h, d, w, e, c in ((-1.5, 2.0, 1.7, 1.5, 62, (1, .95, .87)), (1.9, .9, 1.4, 1.8, 20, (.80, .90, 1)), (.9, 2.0, -1.7, 1.2, 46, (.92, .97, 1))): l = D.lights.new('lamp', 'AREA'); l.size = w * k; l.energy = e * k * k; l.color = c; o = D.objects.new('lamp', l); S.collection.objects.link(o); o.location = mid + side * sd * k - back * d * k + V((0, 0, h * k)); o.rotation_euler = (mid - o.location).to_track_quat('-Z', 'Y').to_euler()
S.world = D.worlds.new('w'); S.world.use_nodes = True; w = S.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.75, .86, 1, 1); w.inputs[1].default_value = .55
cam = D.objects.new('c', D.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 85; cam.data.clip_end = 1000; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); M = cam.rotation_euler.to_matrix(); vis = [p for p in P if p.z >= low - .01]; L = [M.transposed() @ p for p in vis]; lo = [min(p[i] for p in L) for i in range(3)]; hi = [max(p[i] for p in L) for i in range(3)]; hi[1] += .16 * (hi[1] - lo[1]) if LABEL else 0
c = V([(a + b) / 2 for a, b in zip(lo, hi)]); W_, H_ = hi[0] - lo[0], hi[1] - lo[1]; asp = max(.75, min(1.9, W_ / H_)); S.render.resolution_x, S.render.resolution_y = (PX, int(PX / asp)) if asp > 1 else (int(PX * asp), PX); fov = 36 / 85; t = max(W_ / (fov * min(1, asp)), H_ / (fov / max(1, asp))) * 1.10; cam.location = M @ c + v * (t + (hi[2] - c.z) * .75)
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .4; S.render.image_settings.file_format = 'PNG'; S.render.filepath = os.path.join(OUT, NAME + '.png'); bpy.ops.render.render(write_still=True)
if LABEL:
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(S.render.filepath).convert('RGB'); g = ImageDraw.Draw(im); F = ImageFont.truetype(ART + '/screens/fonts/BowlbyOne-Regular.ttf', im.width // 24)
    for x, s_ in ((.25, LABEL[0]), (.75, LABEL[1])): g.text((im.width * x, im.height * .065), s_, font=F, anchor='mm', fill=(255, 246, 224), stroke_width=im.width // 260, stroke_fill=(38, 34, 58))
    im.save(S.render.filepath)
print('OUT', NAME, S.render.resolution_x, S.render.resolution_y, '%.0f s' % (time.time() - T0))
