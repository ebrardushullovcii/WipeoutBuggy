# Large, plain pictures of single pieces, each filling the frame, in the same light: portrait.py size samples outfolder name|file|mesh[+mesh]|clip|frame|azimuth|height[|bone,bone...] ...
# With bones, the picture is framed on the parts that follow them. Files are relative to the art folder, so any finished weapon can be shown the same way.
import bpy, os, sys, time; from math import *; from mathutils import Vector as V
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART = os.path.dirname(os.path.dirname(R)); A = sys.argv[sys.argv.index('--') + 1:]; PX, SPP, OUT = int(A[0]), int(A[1]), os.path.join(R, A[2]); os.makedirs(OUT, exist_ok=True); T0 = time.time()
for job in A[3:]:
    q = job.split('|'); name, file, meshes, clip_, frame, az, el = q[0], q[1], q[2].replace('+riders', '').split('+'), q[3], int(q[4]), radians(float(q[5])), radians(float(q[6])); focus = q[7].split(',') if len(q) > 7 and q[7] else None
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; D = bpy.data
    with D.libraries.load(os.path.join(ART, file)) as (x, y): y.objects = list(x.objects)
    for o in y.objects: s.collection.objects.link(o); o.hide_render = True
    s.frame_set(frame); O = {o.name: o for o in y.objects}; obs = []; P = []
    for n in meshes:
        o = O[n]; a = o.find_armature()
        if a and a.animation_data and clip_:
            a.animation_data.action = None
            for t in a.animation_data.nla_tracks: t.mute = t.name != clip_
        s.frame_set(frame); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = D.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); r = a or o
        while r.parent: r = r.parent
        me.transform(r.matrix_world.inverted() @ o.matrix_world); g = [v.name for v in o.vertex_groups]; dom = [g[max(v.groups, key=lambda k: k.weight).group] if len(v.groups) else '' for v in o.data.vertices]
        P += [v.co.copy() for v, d in zip(me.vertices, dom) if d != 'streaks' and (not focus or d in focus)]
        if 'streaks' in g:     # wind lines only make sense in motion
            import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i, d in enumerate(dom) if d == 'streaks'], context='VERTS'); bm.to_mesh(me); bm.free()
        c = D.objects.new('piece', me); s.collection.objects.link(c); obs.append(c)
    if '+riders' in q[2]:     # three surfers on the seats of the coffin
        with D.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (x, y): y.objects = [n for n in x.objects if n in ('surfer-crowd', 'surfer-kip_LOD0', 'surfer-coco_LOD0', 'surfer-june_LOD0')]
        crew = {o.name.split('.')[0]: o for o in y.objects}; k = crew['surfer-crowd']; seats = a
        with D.libraries.load(R + '/surfer-bob.blend') as (x, y): y.actions = ['Surfer_BobRide', 'Surfer_BobCling']; y.objects = ['Extra_Bib']
        for o in [*crew.values(), y.objects[0]]: s.collection.objects.link(o); o.hide_render = True
        bib = y.objects[0]; bib.parent = None; k.animation_data_create()
        for m in bib.modifiers: m.object = k
        for i, (who, act, f_) in enumerate((('coco', 0, 3), ('kip', 1, 9), ('june', 0, 15))):
            s.frame_set(frame); bpy.context.view_layer.update(); pb = seats.pose.bones['seat_%d' % (i + 1)]; SM = pb.matrix @ pb.bone.matrix_local.inverted(); SM = SM @ __import__('mathutils').Matrix.Translation(pb.bone.head_local); k.animation_data.action = y.actions[act]; k.animation_data.action_slot = y.actions[act].slots[0]; s.frame_set(f_); bpy.context.view_layer.update()
            for o in (crew['surfer-%s_LOD0' % who], bib):
                import bmesh; me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(SM @ o.matrix_world); g = o.vertex_groups.get('board'); c = D.objects.new('rider', me); s.collection.objects.link(c); obs.append(c)
                if g: bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[v.index] for v in o.data.vertices if any(z.group == g.index and z.weight > .5 for z in v.groups)], context='VERTS'); bm.to_mesh(me); bm.free()
                P += [v.co.copy() for v in me.vertices]
    allp = [v.co for o in obs for v in o.data.vertices]; low = max(min(p.z for p in allp), 0 if os.environ.get('GROUND') else -99); size = max(max(p[k] for p in P) - min(p[k] for p in P) for k in range(3)); full = max(max(p[k] for p in allp) - min(p[k] for p in allp) for k in range(3))
    # one curved sheet of paper, three soft lamps that grow with the piece
    n = 48; k = full; v = V((sin(az) * cos(el), -cos(az) * cos(el), sin(el))); back = V((-sin(az), cos(az), 0)); side = V((cos(az), sin(az), 0)); prof = [(-6 * k, 0), (2.2 * k, 0)] + [(2.2 * k + 2 * k * sin(pi / 2 * i / 12), 2 * k * (1 - cos(pi / 2 * i / 12))) for i in range(1, 13)] + [(4.2 * k, 14 * k)]
    me = D.meshes.new('paper'); vs = [back * d + side * w + V((0, 0, low + h)) for d, h in prof for w in (-14 * k, 14 * k)]; me.from_pydata(vs, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); m = D.materials.new('paper'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.36, .47, .53, 1); b.inputs['Roughness'].default_value = .9; me.materials.append(m); s.collection.objects.link(D.objects.new('paper', me))
    mid = sum(allp, V()) / len(allp)
    for sd, h, d, w, e, c in ((-1.5, 2.0, 1.7, 1.5, 62, (1, .95, .87)), (1.9, .9, 1.4, 1.8, 20, (.80, .90, 1)), (.9, 2.0, -1.7, 1.2, 46, (.92, .97, 1))):
        l = D.lights.new('lamp', 'AREA'); l.size = w * k; l.energy = e * k * k; l.color = c; o = D.objects.new('lamp', l); s.collection.objects.link(o); o.location = mid + side * sd * k - back * d * k + V((0, 0, h * k)); o.rotation_euler = (mid - o.location).to_track_quat('-Z', 'Y').to_euler()
    s.world = D.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.75, .86, 1, 1); w.inputs[1].default_value = .55
    cam = D.objects.new('c', D.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 1000; cam.data.clip_start = .01; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); M = cam.rotation_euler.to_matrix(); L = [M.transposed() @ p for p in P]
    lo = [min(p[i] for p in L) for i in range(3)]; hi = [max(p[i] for p in L) for i in range(3)]; c = V([(a + b_) / 2 for a, b_ in zip(lo, hi)]); W_, H_ = hi[0] - lo[0], hi[1] - lo[1]; asp = max(.75, min(1.5, W_ / H_)); s.render.resolution_x, s.render.resolution_y = (PX, int(PX / asp)) if asp > 1 else (int(PX * asp), PX); fov = 36 / 85; t_ = max(W_ / (fov * min(1, asp)), H_ / (fov / max(1, asp))) * 1.10; cam.location = M @ c + v * (t_ + (hi[2] - c.z) * .75)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = SPP; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.render.image_settings.file_format = 'PNG'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .4; s.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('OUT', name, '%.0f s' % (time.time() - T0), flush=True)
