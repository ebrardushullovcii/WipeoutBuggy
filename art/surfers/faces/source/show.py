"""One row per new face, all six looks. blender -b --factory-startup -P show.py -- <normal|frozen|screaming|dizzy> [far]   Draws on the processor."""
import bmesh, bpy, os, sys, time
from math import *
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); W = HERE + '/../work/'; A = sys.argv[sys.argv.index('--') + 1:]; F = A[0]; far = 'far' in A; T0 = time.time()
POSE = dict(normal=('Run', (1, 6, 11, 4, 15, 9)), frozen=('Run', (1, 6, 11, 4, 15, 9)), screaming=('Wipeout_A', (6, 7, 6, 8, 5, 8)), dizzy=('Idle', (10, 30, 50, 20, 40, 60)))[F]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, '../../crowd/surfer-crowd.blend'), load_ui=False); S = bpy.context.scene; D = bpy.data
arm = next(o for o in D.objects if o.type == 'ARMATURE'); names = [a.name for a in D.actions]; print('RESULT clips', names); clip = next(a for a in D.actions if a.name.split('|')[-1].lower().replace(' ', '_') == POSE[0].lower()); arm.animation_data.use_nla = False; arm.animation_data.action = clip; arm.animation_data.action_slot = clip.slots[0]
im = D.images.load(os.path.abspath(W + 'coast-%d.png' % ['normal', 'frozen', 'screaming', 'dizzy'].index(F))); m = D.materials.new('new'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = im; b.inputs['Roughness'].default_value = .5; col = t.outputs[0]
if F == 'frozen':          # the game's ice colour. 72% everywhere, and 36% on the face when the new number says so
    g = D.images.load(os.path.abspath(W + 'mask.png')); g.colorspace_settings.name = 'Non-Color'; q = n.new('ShaderNodeTexImage'); q.image = g; r = n.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .72; r.inputs['To Max'].default_value = .36; l.new(q.outputs[0], r.inputs['Value'])
    x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; l.new(r.outputs[0], x.inputs[0]); l.new(col, x.inputs[6]); x.inputs[7].default_value = (.35, .78, 1, 1); col = x.outputs[2]; b.inputs['Roughness'].default_value = .22
l.new(col, b.inputs['Base Color']); out = []
for i, k in enumerate(('kip', 'coco', 'finn', 'luna', 'bo', 'june')):
    o = D.objects['surfer-%s_LOD%d' % (k, 1 if far else 0)]; o.hide_viewport = False; o.hide_set(False); S.frame_set(POSE[1][i]); bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); g = o.vertex_groups['board'].index; bm = bmesh.new(); bm.from_mesh(me); L = bm.verts.layers.deform.active; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[L].get(g, 0) > .5], context='VERTS'); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(m)
    head = arm.matrix_world @ arm.pose.bones['head'].matrix; p = head @ V((0, .15, 0)); out.append((me, p))
for o in list(D.objects): o.hide_render = True; o.hide_viewport = True
C = D.collections.new('new'); S.collection.children.link(C); gap = 1.02 if not far else 1.5      # without boards, they would hide the faces
for i, (me, p) in enumerate(out): o = D.objects.new('n', me); C.objects.link(o); o.location = ((i - 2.5) * gap - p.x, -p.y, 1.55 - p.z)
w = D.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .74, .9, 1) if F != 'dizzy' else (.9, .78, .55, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75; S.world = w
s = D.lights.new('s', 'SUN'); s.energy = 2.6; s.angle = .3; o = D.objects.new('s', s); C.objects.link(o); o.rotation_euler = (radians(48), 0, radians(-28))
c = D.cameras.new('c'); o = D.objects.new('c', c); C.objects.link(o); S.camera = o; o.location = (0, -9 if not far else -10, 1.6); o.rotation_euler = (pi / 2 - .01, 0, 0); c.lens = 36 * 9 / (gap * 6) if not far else 50
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1500, 330, 100; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.render.threads_mode = 'FIXED'; S.render.threads = 4; S.cycles.samples = 12; S.cycles.use_denoising = True; S.cycles.max_bounces = 2; S.view_settings.view_transform = 'Standard'
S.render.filepath = W + F + ('-far' if far else '') + '.png'; S.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('RESULT drawn', F, '%.0f s' % (time.time() - T0))
