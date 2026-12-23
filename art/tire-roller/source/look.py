"""A quick look, a few seconds each: python look.py -- out.png <Coast|Desert|Dam> <columns> <cell width> <cell height> clip:frame:turn:height[:lod[:x,y,z]] ...      clip Rest is the skeleton at rest. EEVEE=0 uses Cycles"""
import os, sys, time; T0 = time.time(); exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py')).read())
OUT, WHERE, COLS, CW, CH_ = ARGS[0], ARGS[1], int(ARGS[2]), float(ARGS[3]), float(ARGS[4]); D = bpy.data; S = start(WHERE); PX = int(os.getenv('PX', '520')); made = {}; out = []
src = D.objects['surfer-finn_LOD3']; FEET = src.copy(); FEET.data = src.data.copy(); COL.objects.link(FEET); bm = bmesh.new(); bm.from_mesh(FEET.data); dl = bm.verts.layers.deform.active; gb = FEET.vertex_groups['board'].index; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[dl].get(gb, 0) > .5], context='VERTS'); bm.to_mesh(FEET.data); bm.free(); FEET.hide_set(False)
if ARM.animation_data: ARM.animation_data.use_nla = False; ARM.animation_data.action = None
for i, q in enumerate(ARGS[5:]):
    c, f, az, el, *m = q.split(':'); d = int(m[0]) if m and m[0] else 0; at = V([float(x) for x in m[1].split(',')]) if len(m) > 1 else V((0, 0, CH_ / 2 - .1))
    if d not in made: made[d] = [roller(WHERE, d)] + ([dizzy(d)] if d < 3 else []); print('RESULT', d, [tris(o) for o in made[d]], [round(x, 2) for x in made[d][0].dimensions], 'most bones', max(len(v.groups) for v in made[d][0].data.vertices))
    if c == 'Rest': [setattr(p, 'matrix_basis', I4.copy()) for p in ARM.pose.bones]; upd()
    else: ROLLER[c][1](ARM, int(f))
    for k, o in enumerate(made[d]):
        if k and c not in ('Tire_Dizzy', 'Tire_Down', 'Tire_Wobble'): continue
        me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(Matrix.Translation((i % COLS * CW, 0, -(i // COLS) * CH_)) @ T(r=(float(el), 0, 0)) @ T(r=(0, 0, -float(az))) @ Matrix.Translation(-at)); out.append(me)
for o in list(D.objects): o.hide_render = True
collection('show'); S.world = D.worlds.new('w'); studio(); S.render.engine = 'BLENDER_EEVEE' if os.getenv('EEVEE', '1') != '0' else 'CYCLES'
if S.render.engine == 'CYCLES': S.cycles.samples = int(os.getenv('SPP', '16'))
else: S.eevee.taa_render_samples = 8
for m in out: COL.objects.link(D.objects.new('v', m))
rows = (len(ARGS) - 6) // COLS + 1; c = D.cameras.new('c'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = COLS * CW; o = D.objects.new('c', c); COL.objects.link(o); S.camera = o; o.location = ((COLS - 1) * CW / 2, -60, -(rows - 1) * CH_ / 2); o.rotation_euler = (pi / 2, 0, 0); c.clip_end = 300
S.render.resolution_x = COLS * PX; S.render.resolution_y = int(PX * COLS * rows * CH_ / (COLS * CW)); S.render.filepath = OUT; T1 = time.time(); bpy.ops.render.render(write_still=True); print('RESULT build %.0f s, picture %.0f s' % (T1 - T0, time.time() - T1))
