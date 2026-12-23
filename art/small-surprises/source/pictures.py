"""Pictures of the small surprises on the maps they belong to, with the buggy and finished surfers.
python pictures.py <lunch|nest|mirage|bar|derby|inspection|burps> [percent] [samples]   ->   ../work/map-<name>.png
The stages, maps, light, car and crowds belong to super-weapons and surfers. Everything outside this folder is only read."""
import os, random, sys, types
SOURCE_ = os.path.dirname(os.path.abspath(__file__)); MINE = os.path.dirname(SOURCE_); ART_ = os.path.dirname(MINE); sys.dont_write_bytecode = True; name, percent, samples = (sys.argv[1:] + ['50', '10'][len(sys.argv) - 2:])[:3]; RESULT_ = os.path.join(MINE, 'work'); os.makedirs(RESULT_, exist_ok=True)
sys.modules.setdefault('openvdb', types.ModuleType('openvdb'))      # only the bosses' own modelling needs it
COAST_ = name in ('lunch', 'nest'); FILE = lambda f: os.path.join(MINE, f + '.blend')
import bpy
if COAST_:
    script = open(ART_ + '/super-weapons/source/shot.py', encoding='utf8').read(); script = script[:script.index("exec(open(ROOT_+'/source/scene_%s.py'")]
    if not os.getenv('GPU'): script = script.replace("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'").replace("cycles.device='GPU'", "cycles.device='CPU'")
    script = script.replace("S.render.filepath='%s/%s/%s.png'%(ROOT_,WH,n)", "S.render.filepath='%s/%s.png'%(RESULT_,n)"); __file__ = ART_ + '/super-weapons/source/shot.py'; sys.argv = ['blender', '--', name, percent, samples, 'work']; exec(script); Matrix_ = Matrix
else:
    DAM_ = name in ('inspection', 'burps'); AT_ = {'mirage': (-157.5, -112.8, 171), 'bar': (-157.5, -112.8, 171), 'derby': (-157.5, -112.8, 171), 'inspection': (-125, 16, -76), 'burps': (-126, 30, -76)}[name]
    if os.getenv('PLACE'): AT_ = [float(q) for q in os.environ['PLACE'].split(',')]
    os.environ['DEV'] = os.getenv('DEV', 'CPU'); os.environ['DAM'] = ART_ + '/map-dam/map-dam.blend'; __file__ = ART_ + '/surfers/%s/source/shots.py' % ('crowd-dam' if DAM_ else 'crowd-desert'); sys.path.insert(0, os.path.dirname(__file__)); sys.argv = ['x', '--', 'chase', percent, samples, *map(str, AT_)]
    script = open(__file__, encoding='utf8').read().replace("'map-redwater.blend'", "'redwater-look.blend'"); exec(script[:script.index("    cam = car.matrix_world @ (eye if NAME")].replace("if NAME == 'lineup':", "if False:").replace("if NAME in ('lineup', 'desert'):", "if False:"))
    for o in S.objects:
        if o.name.startswith(('Lake • jade preview', 'Ultimate wave')): o.hide_render = True      # by then the lake is dry
Z_ = V((0, 0, 1)); q_ = random.Random(6)


# ---------------------------------------------------------------- figures from finished files, frozen
STAGE = bpy.data.scenes.new('poses'); _file, _still = {}, {}
def fetch(file):
    if file not in _file:
        with bpy.data.libraries.load(file) as (a, b): b.objects = a.objects; b.actions = a.actions
        c = bpy.data.collections.new('poses'); STAGE.collection.children.link(c); [c.objects.link(o) for o in b.objects if o]; [o.hide_set(False, view_layer=STAGE.view_layers[0]) for o in b.objects if o]; _file[file] = {o.name.split('.')[0]: o for o in b.objects if o}, {t.name: t.strips[0].action for o in b.objects if o and o.type == 'ARMATURE' and o.animation_data for t in o.animation_data.nla_tracks} | {n.name.split('.')[0]: n for n in b.actions if n}
    return _file[file]
def frozen_(file, mesh, clip=None, frame=1, clips_from=None):
    k = (file, mesh, clip, frame)
    if k not in _still:
        o = fetch(file)[0][mesh]; a = o.find_armature()
        if a and clip:
            act_ = fetch(clips_from or file)[1][clip]; a.animation_data_create(); a.animation_data.use_nla = False; a.animation_data.action = act_; a.animation_data.action_slot = act_.slots[0]
            for b in a.pose.bones: b.matrix_basis = Matrix.Identity(4)
        STAGE.frame_set(int(frame)); a and a.update_tag(); STAGE.view_layers[0].update(); dg_ = STAGE.view_layers[0].depsgraph; me = bpy.data.meshes.new_from_object(o.evaluated_get(dg_), preserve_all_data_layers=True, depsgraph=dg_); r = a or o; me.transform(r.matrix_world.inverted() @ o.matrix_world); _still[k] = me
    return _still[k]
def show(me, M): o = bpy.data.objects.new('shown', me); S.collection.objects.link(o); o.matrix_world = M; return o
def turned(p, ang, k=1., tilt=(0, 0, 0)): return Matrix.Translation(V(p)) @ Matrix.Rotation(ang, 4, 'Z') @ Euler_(tilt) @ Matrix.Scale(k, 4)
def Euler_(r): from mathutils import Euler; return Euler([a * pi / 180 for a in r]).to_matrix().to_4x4()
def plane(ring, p, ang=0, k=1., up=0.):
    """Stands at p, tilted like the ground around it. ring: points of that ground."""
    m = sum(ring, V((0, 0, 0))) / len(ring); xx = sum((q.x - m.x) ** 2 for q in ring); yy = sum((q.y - m.y) ** 2 for q in ring); xy = sum((q.x - m.x) * (q.y - m.y) for q in ring); xz = sum((q.x - m.x) * (q.z - m.z) for q in ring); yz = sum((q.y - m.y) * (q.z - m.z) for q in ring); d = xx * yy - xy * xy; gx, gy = (xz * yy - yz * xy) / d, (yz * xx - xz * xy) / d; n = V((-gx, -gy, 1)).normalized(); p = V((p.x, p.y, m.z + gx * (p.x - m.x) + gy * (p.y - m.y) + up)); print('OUT tilted %.3f %.3f, middle %.2f, ground against it from %.2f to %.2f' % (gx, gy, p.z, min(q.z - m.z - gx * (q.x - m.x) - gy * (q.y - m.y) for q in ring), max(q.z - m.z - gx * (q.x - m.x) - gy * (q.y - m.y) for q in ring)))
    return Matrix.Translation(p) @ Z_.rotation_difference(n).to_matrix().to_4x4() @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Scale(k, 4)
def lying(f, l, r, ang=0, k=1., up=0.): return plane([ground(f + r * t * cos(a), l + r * t * sin(a)) for t in (.5, 1) for a in [i * pi / 8 for i in range(16)]], ground(f, l), ang, k, up)
def towards(p, to): d = V(to) - V(p); return atan2(d.y, d.x) + pi / 2
from math import atan2, pi, sin, cos, hypot, radians
PEOPLE = {True: ART_ + '/surfers/crowd/surfer-crowd.blend'}.get(COAST_, ART_ + '/surfers/' + ('crowd-dam/surfer-dam.blend' if not COAST_ and DAM_ else 'crowd-desert/surfer-desert.blend')); WHO = ('kip', 'coco', 'finn', 'luna', 'bo', 'june'); _last = []
def person(p, ang, clip, frame, clips=None, extra=(), board=False, eye_=None, tilt=(0, 0, 0), k=1.):
    """One surfer. extra: pieces on the crowd's skeleton, from the same file as the clip or (file, piece)."""
    near = {n for _, n in sorted(_last, key=lambda a: (a[0] - V(p)).length)[:4]}; free = [n for n in WHO if n not in near]; who = min(free, key=lambda n: (sum(x == n for _, x in _last), q_.random())); _last.append((V(p), who)); d = (V(p) - EYE).length; lod = 0 if d < 24 else 1 if d < 45 else 2; me = frozen_(PEOPLE, 'surfer-%s_LOD%d' % (who, lod), clip, frame, clips)
    if not board and not me.get('bare'):
        import bmesh
        g = fetch(PEOPLE)[0]['surfer-%s_LOD%d' % (who, lod)]; i = g.vertex_groups['board'].index; bare = [v.index for v in g.data.vertices if any(w.group == i and w.weight > .5 for w in v.groups)]; me = me.copy(); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[v] for v in bare], context='VERTS'); bm.to_mesh(me); bm.free(); me['bare'] = 1; _still[PEOPLE, 'surfer-%s_LOD%d' % (who, lod), clip, frame] = me
    M = turned(p, ang, k, tilt); show(me, M)
    for e in extra:
        f, piece = e if isinstance(e, tuple) else (clips, e); o = fetch(f)[0]['%s_LOD%d' % (piece, 0 if d < 30 else 1)]; a = o.find_armature()
        if ('ref', f, piece, clip, frame) not in _still: act_ = fetch(clips or PEOPLE)[1][clip]; a.animation_data_create(); a.animation_data.use_nla = False; a.animation_data.action = act_; a.animation_data.action_slot = act_.slots[0]; [setattr(b, 'matrix_basis', Matrix.Identity(4)) for b in a.pose.bones]; STAGE.frame_set(int(frame)); a.update_tag(); STAGE.view_layers[0].update(); dg_ = STAGE.view_layers[0].depsgraph; _still['ref', f, piece, clip, frame] = bpy.data.meshes.new_from_object(o.evaluated_get(dg_), preserve_all_data_layers=True, depsgraph=dg_)
        show(_still['ref', f, piece, clip, frame], M)
def spots(n, inside, gap=1.4, tries=6000):
    out = []
    for _ in range(tries):
        if len(out) >= n: break
        f, l = inside()
        if all(hypot(f - a, l - b) > gap for a, b in out): out.append((f, l))
    return sorted(out)


exec(open(os.path.join(SOURCE_, 'scenes.py'), encoding='utf8').read())
