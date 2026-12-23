"""Pictures. shots.py <scene> [percent] [samples] [out folder] [truck file].   Reads the sibling art folders, never writes to them.
Beach stage: hero side face back organ weapons weapons-back lineup driver:<name>.   Coast map: queue."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import weapons, spots
a = sys.argv[sys.argv.index('--') + 1:]
if ',' in a[0]:                 # several pictures in one go, so they share one place in the queue
    me, base = open(os.path.abspath(__file__)).read(), sys.argv[:sys.argv.index('--') + 1]
    for one in a[0].split(','): sys.argv = base + [one] + a[1:]; Paint.images.clear(); exec(compile(me, __file__, 'exec'), {'__name__': 'shot', '__file__': __file__}); print('RESULT picture', one, flush=True)
    sys.exit(0)
NAME = a[0]; PCT = int(a[1]) if len(a) > 1 else 45; SPP = int(a[2]) if len(a) > 2 else 12; OUT = os.path.join(ROOT, a[3] if len(a) > 3 else 'work'); FILE = os.path.join(ROOT, a[4] if len(a) > 4 else 'ice-cream-truck.blend')
D = bpy.data; COAST = {'queue': (2, 262)}; ran = random.Random(7); U = ran.uniform
if NAME in COAST:
    k, i = COAST[NAME]; cut = ROOT + '/work/place_%d_%d.blend' % (k, i)
    if not os.path.exists(cut):         # a light working copy of this stretch of road, without far undergrowth
        bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False); q = D.objects['SurferPath_0%d' % k].data.splines[0].points[i].co.to_3d(); gone = []
        for o in D.objects:
            if o.type != 'MESH': continue
            c = sum((o.matrix_world @ V(b) for b in o.bound_box), V()) / 8; r = max(o.dimensions) / 2
            if (c - q).xy.length - r > (48 if r < 1.2 else 75 if r < 2.5 else 150 if r < 8 else 400): gone.append(o)
        D.batch_remove(gone); D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=cut, compress=False)
    else: bpy.ops.wm.open_mainfile(filepath=cut, load_ui=False)
else: bpy.ops.wm.open_mainfile(filepath=ART + '/hero-buggy/buggy.blend', load_ui=False)
S = bpy.context.scene; ACT = D.collections.new('Shot'); S.collection.children.link(ACT)


def bring(path, want=lambda n: True, acts=()):
    with D.libraries.load(path) as (x, y): y.objects = [n for n in x.objects if want(n)]; y.actions = [n for n in x.actions if any(q in n for q in acts)]
    o = [q for q in y.objects if q]; [ACT.objects.link(q) for q in o]; return o, y.actions


def freeze(obs, inv=Matrix()):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in obs:
        if o.type == 'MESH' and not o.hide_render: e = o.evaluated_get(dg); m = D.meshes.new_from_object(e, depsgraph=dg); m.transform(inv @ e.matrix_world); out.append(m)
    return out


def put(ms, M, parent=None):
    for m in ms: o = D.objects.new(m.name, m); ACT.objects.link(o); o.parent = parent; o.matrix_local = M


def driver(name, frame=10, act='Drive'):
    o, acts = bring(ART + '/drivers/%s/%s.blend' % (name, name), acts=(act,)); rig = next(q for q in o if q.type == 'ARMATURE'); skin = [q for q in o if q.type == 'MESH' and q.find_armature() == rig]; ac = next(q for q in acts if q.name.split('.')[0].endswith(act))
    rig.animation_data.use_nla = False; rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]; S.frame_set(frame); ms = freeze(skin); D.batch_remove(o); return ms


def truck(M=Matrix(), who='nana-nitro', frame=10, parts=(), at=1.42, **k):
    """at: the moment of the tune, in seconds. None keeps every scoop in its cone. parts: weapon names, or (name, which place)."""
    o, _ = bring(FILE, lambda n: not n.startswith(('Spot', 'QL', 'PROJ', 'Truck'))); O = {q.name.split('.')[0]: q for q in o if q.type == 'MESH'}; root = D.objects.new('Truck root', None); ACT.objects.link(root)
    for q in O.values(): q.parent = root; q.matrix_parent_inverse = Matrix(); q.rotation_mode = 'XYZ'
    if at is not None: h, d = music(at); k = dict(dict(hop=h, drum=d), **k)
    O['Banana'].location = BANANA; O['Tomorrow'].location = TOMORROW; O['Drum'].location = DRUM
    for i, p in enumerate(REEL): O['Reel_%d' % (i + 1)].location = p
    pose(O, **k)
    if who: put(driver(who, frame), Matrix.Translation(C), root)
    if parts:
        parts = [(p, 0) if isinstance(p, str) else p for p in parts]; W = weapons.load([p for p, _ in parts] + (['WaveTap_L', 'WaveTap_R'] if ('WaveTaps', 0) in parts else []))
        for n, i in parts:
            (x, y, z), rz, _ = spots.PLACES[n][i]
            for r, px in (((W['WaveTap_L'], x), (W['WaveTap_R'], -x)) if n == 'WaveTaps' else ((W[n], x),)):
                c = weapons.clips(r); weapons.play(r, c[0] if c else ''); S.frame_set(1); ms = freeze([q for q in r.children_recursive], r.matrix_world.inverted()); put(ms, Matrix.Translation((px, y, z)) @ Matrix.Rotation(radians(rz), 4, 'Z'), root); [setattr(q, 'hide_render', True) for q in r.children_recursive]
    root.matrix_world = M; return O


def camera(p, t, lens, fstop=0, focus=None, roll=0):
    c = D.cameras.new('shot'); o = D.objects.new('shot', c); ACT.objects.link(o); S.camera = o; o.location = p; o.rotation_euler = ((V(t) - V(p)).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(radians(roll), 3, 'Z')).to_euler(); c.lens = lens; c.clip_end = 3000
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (V(t) - V(p)).length


def render(tag='', px=(1600, 1000)):
    gpu(S, SPP); S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.use_adaptive_sampling = True; S.render.resolution_x, S.render.resolution_y = px; S.render.resolution_percentage = PCT; S.render.image_settings.file_format = 'PNG'; S.render.use_persistent_data = False
    for k_ in dir(S.render):
        if k_.startswith('use_stamp'): setattr(S.render, k_, False)        # no private folder paths in the pictures
    S.render.filepath = OUT + '/' + NAME.replace(':', '-') + tag + '.png'; os.makedirs(OUT, exist_ok=True)
    for i in range(3):
        try: bpy.ops.render.render(write_still=True); break
        except RuntimeError as e: print('RESULT no graphics memory, trying again', i); time.sleep(20)


import time
exec(open(os.path.join(ROOT, 'source', 'coast.py' if NAME in COAST else 'stage.py')).read())
