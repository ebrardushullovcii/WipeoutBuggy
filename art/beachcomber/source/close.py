"""Pictures of the finished files on a plain background: close.py <picture> [percent] [samples]. The .png goes to ../work. icon has no background, finish_icon.py does the rest."""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf8').read())
# picture: height above the ground of the middle, width in metres, camera from the left and from above in degrees, shape, then who stands where: outfit, clip, frame, sack (l lamp on, h spoon in his hand, b burst), x, y, turned by
SHOTS = {
    'looks': (1.04, 5.9, 0, 6, .46, [('coast', 'Comb_Run', 10, '2l', -1.95, 0, 25), ('desert', 'Comb_Run', 28, '2l', .10, 0, 12), ('dam', 'Comb_Run', 1, '2l', 1.95, 0, 5)]),
    'back': (1.32, 7.0, 0, 10, .46, [('coast', 'Comb_Flee', 17, '4', -2.05, 0, 152), ('desert', 'Comb_Flee', 40, '4', 0, 0, 150), ('dam', 'Comb_Flee', 17, '4', 2.15, 0, 146)]),
    'sacks': (1.24, 7.6, 0, 8, .42, [('coast', 'Comb_Run', 1, '1', -2.75, 0, 122), ('coast', 'Comb_Run', 1, '2', -1.25, 0, 122), ('coast', 'Comb_Run', 1, '3', .52, 0, 122), ('coast', 'Comb_Run', 1, '4', 2.72, 0, 122)]),
    'face': (1.44, 1.45, 18, 5, .72, [('coast', 'Comb_Beep', 21, '1l', 0, 0, 0)]),
    'face-desert': (1.36, 1.55, 22, 5, .72, [('desert', 'Comb_Beep', 21, '1l', 0, 0, 0)]),
    'face-dam': (1.40, 1.75, 22, 5, .72, [('dam', 'Comb_Beep', 21, '1l', 0, 0, 0)]),
    'detector': (.30, 2.1, 38, 22, .62, [('coast', 'Comb_Run', 10, '2l', -.10, .45, 0)]),
    'pan': (.30, 2.1, 38, 22, .62, [('desert', 'Comb_Run', 10, '2l', -.10, .45, 0)]),
    'horn': (.32, 2.1, 38, 16, .62, [('dam', 'Comb_Run', 10, '2l', -.10, .45, 0)]),
    'burst': (.76, 3.4, 0, 12, .56, [('coast', 'Comb_Burst', 91, 'bh', -.50, .2, 30)]),
    'moves': (1.22, 12.6, 0, 7, .245, [('coast', 'Comb_Run', 10, '2', -5.3, 0, 20), ('coast', 'Comb_Beep', 17, '2l', -3.65, 0, 20), ('coast', 'Comb_Beep', 34, '2', -2.0, 0, 20), ('coast', 'Comb_Full', 24, '4', .15, 0, 20), ('coast', 'Comb_Full', 73, '4', 2.55, 0, 20), ('coast', 'Comb_Flee', 17, '4', 4.95, 0, 30)]),
    'ending': (1.12, 11.2, 0, 8, .25, [('coast', 'Comb_Burst', 9, '4', -4.35, 0, 62), ('coast', 'Comb_Burst', 18, 'b', -2.1, 0, 62), ('coast', 'Comb_Burst', 50, 'b', .15, 0, 30), ('coast', 'Comb_Burst', 91, 'bh', 3.75, 0, 25)]),
    'far': (1.30, 9.0, 0, 8, .36, [('coast', 'Comb_Run', 10, '4', x, 0, 35, d) for d, x in enumerate((-2.85, -.72, 1.40, 3.5))]),
    'icon': (1.2, 0, 0, 6, 1, [('coast', 'Comb_Run', 10, '3l', 0, 0, 20)])}
NAME = ARGS[0]; PCT = int(ARGS[1]) if len(ARGS) > 1 else 50; SPP = int(ARGS[2]) if len(ARGS) > 2 else 24; MID, WIDE, SIDE, UP, TALL, WHO = SHOTS[NAME]; s = radians(SIDE); D = bpy.data; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; COL = S.collection; out = []
RIG = {}
for w in dict.fromkeys(q[0] for q in WHO):
    with D.libraries.load(ROOT + '/beachcomber%s.blend' % ('' if w == 'coast' else '-' + w)) as (a, b): b.objects = a.objects; b.actions = a.actions
    o = [q for q in b.objects if q]; [COL.objects.link(q) for q in o]; RIG[w] = next(q for q in o if q.type == 'ARMATURE'), {q.name.split('.')[0]: q for q in o if q.type == 'MESH'}, {a.name.split('.')[0]: a for a in b.actions}
    for q in o: q.hide_viewport = q.hide_render = False; q.hide_set(False)
for w, clip_, f, what, x, y, turn, *lod in WHO:
    arm, M, A = RIG[w]; d = lod[0] if lod else 0; arm.animation_data or arm.animation_data_create(); arm.animation_data.use_nla = False; arm.animation_data.action = A[clip_]; arm.animation_data.action_slot = A[clip_].slots[0]; S.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    names = ['surfer-beachcomber', 'sack_burst' if 'b' in what else 'sack_' + what[0], 'spoon_hand' if 'h' in what else 'spoon_neck'] + ['lamp_on'] * ('l' in what)
    for n in names:
        q = M.get('%s_LOD%d' % (n, d))
        if q: m = D.meshes.new_from_object(q.evaluated_get(dg)); m.transform(T((x, y, 0), (0, 0, turn))); out.append(m)
for o in list(D.objects): o.hide_render = True
for m in out: COL.objects.link(D.objects.new('v', m))
S.world = D.worlds.new('w'); studio(); S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 4; c = D.cameras.new('c'); o = D.objects.new('c', c); COL.objects.link(o); S.camera = o; c.clip_end = 500; e = radians(UP); v = V((sin(s) * cos(e), -cos(s) * cos(e), sin(e))); o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
if NAME == 'icon':
    R3 = o.rotation_euler.to_matrix().transposed(); P = [R3 @ q.co for m in out for q in m.vertices]; lo, hi = [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]; c.type = 'ORTHO'; c.ortho_scale = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.04; o.location = R3.transposed() @ V(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] + 20)); S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; S.render.resolution_x = S.render.resolution_y = 1100
else:
    c.lens = 80; o.location = V((0, 0, MID)) + v * WIDE / (36 / 80); g = D.meshes.new('floor'); W_ = [(-200, 0), (6, 0)] + [(6 + 8 * sin(radians(q)), 8 - 8 * cos(radians(q))) for q in range(5, 91, 5)] + [(14, 90)]; g.from_pydata([(x_, y_, z_) for y_, z_ in W_ for x_ in (-200, 200)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(W_) - 1)]); g.transform(Matrix.Rotation(s, 4, 'Z')); [setattr(q, 'use_smooth', True) for q in g.polygons]; m = D.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .47, .30, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; g.materials.append(m); COL.objects.link(D.objects.new('floor', g)); S.render.resolution_x = 2000; S.render.resolution_y = int(2000 * TALL)
S.render.resolution_percentage = PCT; S.render.filepath = ROOT + '/work/%s.png' % NAME; bpy.ops.render.render(write_still=True); print('RESULT', NAME)
