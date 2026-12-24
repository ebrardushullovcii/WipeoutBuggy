"""Quick looks while building: look.py out.png <where> <width> <height of the middle> <turn> <up> item ...    item = clip:frame:sack:distance, clip 'rest' is the rest pose. LOOK=pink shows faces from behind."""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py')).read())
if os.path.exists(SRC + '/moves.py'): exec(open(SRC + '/moves.py').read())
OUT, WHERE, WIDE, MID, TURN, UP = ARGS[0], ARGS[1], *map(float, ARGS[2:6]); S = start(WHERE.capitalize()); D = bpy.data; made = {}; out = []
def get(k, f):
    if k not in made: made[k] = f(); print('RESULT', k, tris(made[k]))
    return made[k]
L = ARGS[6:]
for i, q in enumerate(L):
    clip_, f, size, d = (q.split(':') + ['0', '0'])[:4]; d = int(d); turn = TURN
    if '@' in clip_: clip_, turn = clip_.split('@'); turn = float(turn)
    obs = [get(('body', d), lambda: comber(WHERE, d))]
    if size[0] in '1234': obs.append(get(('sack', size[0], d), lambda: sack(int(size[0]), d, WHERE)))
    if size[0] == 'b': obs.append(get(('burst', d), lambda: sack_burst(d, WHERE)))
    if d < 2: obs.append(get(('spoon' + ('h' if 'h' in size else 'n'), d), lambda: spoon_hand(d) if 'h' in size else spoon_neck(d, WHERE)))
    if 'l' in size: obs.append(get(('lamp', d), lambda: lamp_on(d, WHERE)))
    pose_for(clip_, int(f)) if clip_ != 'rest' else rest(ARM); ARM.animation_data.use_nla = False
    if clip_ == 'rest': ARM.animation_data.action = None
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); print('RESULT total', q, sum(tris(o) for o in obs))
    for o in obs: m = D.meshes.new_from_object(o.evaluated_get(dg)); m.transform(T(((i - (len(L) - 1) / 2) * WIDE / len(L), 0, 0), (0, 0, -turn))); out.append(m)
for o in list(D.objects): o.hide_render = True
collection('show'); S.world = D.worlds.new('w'); studio(); S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.samples = 12; S.cycles.max_bounces = 3
for m in out: COL.objects.link(D.objects.new('v', m))
if os.getenv('LOOK') == 'pink':
    t = MAT['paint'].node_tree; o = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); x = t.nodes.new('ShaderNodeMixShader'); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 1, 1); t.links.new(t.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'], x.inputs[0]); t.links.new(o.inputs[0].links[0].from_socket, x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
g = D.meshes.new('floor'); g.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); m = D.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.50, .42, .33, 1); g.materials.append(m); COL.objects.link(D.objects.new('floor', g))
c = D.cameras.new('c'); o = D.objects.new('c', c); COL.objects.link(o); S.camera = o; c.lens = 80; c.clip_end = 500; e = radians(UP); v = V((0, -cos(e), sin(e))); o.location = V((0, 0, MID)) + v * WIDE / (36 / 80); o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
S.render.resolution_x = 1500; S.render.resolution_y = int(1500 * min(1, float(os.getenv('TALL', 3.0)) / WIDE)); S.render.filepath = OUT; bpy.ops.render.render(write_still=True)
