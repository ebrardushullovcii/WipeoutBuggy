"""The approved basic surfer, rolled out like dough. Its front and back are photographed into one texture and a
thin puffy sheet is cut to that outline. Writes work/flat.blend with a full and a light version."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/surfer.blend'); S = bpy.context.scene
arm = next(o for o in D.objects if o.type == 'ARMATURE'); kip = D.objects['Kip']; arm.animation_data_clear()
# his corrected mouth: lower, with clear skin under the nose. surfer.blend itself still has the old one
im = next(i for i in D.images if i.name.startswith('face0')); new = D.images.load(ART + '/surfers/crowd/source/maps/surfer-face.png'); assert tuple(im.size) == tuple(new.size); px = np.empty(len(new.pixels), F); new.pixels.foreach_get(px); im.pixels.foreach_set(px); im.update(); im.pack(); D.images.remove(new); print('MOUTH', im.name)
for p in arm.pose.bones: p.rotation_mode = 'QUATERNION'; p.matrix_basis = Matrix()
bpy.context.view_layer.update()
def turn(tag, R):
    p = arm.pose.bones[tag]; m = p.bone.matrix_local.to_3x3(); q = p.parent; rp = q.matrix.to_3x3() @ q.bone.matrix_local.to_3x3().transposed() if q else Matrix.Identity(3)
    p.rotation_quaternion = (m.transposed() @ rp.transposed() @ R @ m).to_quaternion(); bpy.context.view_layer.update()
def aim(tag, d): b = arm.pose.bones[tag].bone; turn(tag, (b.tail_local - b.head_local).rotation_difference(V(d)).to_matrix())
turn('head', Euler((0, radians(-7), 0)).to_matrix())
for sd, s in (('L', 1), ('R', -1)):
    aim('upperarm.' + sd, (s * .93, 0, .30 if s > 0 else .12)); aim('forearm.' + sd, (s * .72, 0, .72 if s > 0 else .62)); aim('thigh.' + sd, (s * .62, 0, -.78)); aim('calf.' + sd, (s * .42, 0, -.9)); turn('foot.' + sd, Euler((radians(-62), 0, radians(s * 34))).to_matrix())
me = D.meshes.new_from_object(kip.evaluated_get(bpy.context.evaluated_depsgraph_get())); [D.objects.remove(o) for o in list(D.objects)]
c = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); print('POSED', c.min(0).round(2), c.max(0).round(2))
body = D.objects.new('body', me); S.collection.objects.link(body)
KX, KZ, H = 1.36, 1.1, 2.0                 # spread sideways and up; the photo covers 2 x 2 m of the unsquashed pose
x0, z0 = float(c[:, 0].min() + c[:, 0].max()) / 2, float(c[:, 2].min()) - .03
for m in me.materials:                     # flat paint with a little shade in the creases
    bakeable(m); nt = m.node_tree; e = nt.nodes['BAKE_COLOR']; ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .12; ao.samples = 12
    L = nt.links.new; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .5
    if e.inputs[0].is_linked: L(e.inputs[0].links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = e.inputs[0].default_value
    L(ao.outputs[0], mx.inputs[7]); L(mx.outputs[2], e.inputs[0]); L(e.outputs[0], next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL').inputs[0])
# spirals over the pupils
eye = [i for i, m in enumerate(me.materials) if m.name.startswith('Lagoon iris')] ; print('MATS', [m.name for m in me.materials])
z = D.materials.new('dizzy'); z.use_nodes = True; nt = z.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(MAPS + '/dizzy.png'); e = nt.nodes.new('ShaderNodeEmission'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = rgb('fff8e9'); nt.links.new(t.outputs[1], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], e.inputs[0]); nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0])
dk = D.materials.new('rim'); dk.use_nodes = True; e = dk.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = rgb('28111a'); dk.node_tree.links.new(e.outputs[0], dk.node_tree.nodes['Material Output'].inputs[0])
P = [(V(p.center), p.area) for p in me.polygons if p.material_index in eye]
for sg in (-1, 1):
    q = [a for a in P if sg * (a[0].x - .03) > 0]; ce = sum((a * w for a, w in q), V()) / sum(w for a, w in q); r = .093; print('EYE', ce)
    for k, mt, y in ((1.16, dk, -.6), (1, z, -.62)):
        w = D.meshes.new('e'); w.from_pydata([(ce.x, y, ce.z)] + [(ce.x + r * k * cos(a), y, ce.z + r * k * sin(a)) for a in np.linspace(0, tau, 49)[:-1]], [], [(0, i + 1, (i + 1) % 48 + 1) for i in range(48)]); u = w.uv_layers.new()
        for l in w.loops: v = w.vertices[l.vertex_index].co; u.data[l.index].uv = (.5 + sg * (v.x - ce.x) / r * .49, .5 + (v.z - ce.z) / r * .49)
        w.materials.append(mt); o = D.objects.new('e', w); S.collection.objects.link(o)
N = 1024; gpu(S, 32); S.cycles.use_denoising = True; S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = N; S.render.resolution_percentage = 100; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.render.image_settings.color_mode = 'RGBA'
cd = D.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = H; cam = D.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam; pic = []
for k, (y, rz) in enumerate(((-5, 0), (5, pi))):
    cam.location = (x0, y, z0 + H / 2); cam.rotation_euler = (pi / 2, 0, rz); S.render.filepath = WORK + '/photo%d.png' % k; bpy.ops.render.render(write_still=True)
    im = D.images.load(S.render.filepath); a = np.empty(N * N * 4, F); im.pixels.foreach_get(a); pic.append(a.reshape(N, N, 4))
pic[1] = pic[1][:, ::-1]                   # back photo mirrored, so both share the same outline
al = np.maximum(pic[0][..., 3], pic[1][..., 3])
for a in pic:                              # bleed the paint past the outline
    al_ = a[..., 3:4]; rgb_ = a[..., :3].copy(); ok = al_[..., 0] > .9
    for _ in range(26):
        s_ = np.zeros_like(rgb_); n_ = np.zeros(ok.shape, F)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)): k = np.roll(ok, (dy, dx), (0, 1)); s_ += np.roll(rgb_, (dy, dx), (0, 1)) * k[..., None]; n_ += k
        new = ~ok & (n_ > 0); rgb_[new] = s_[new] / n_[new][:, None]; ok |= new
    a[..., :3] = rgb_; a[..., 3] = 1
tex = np.concatenate(pic, 1); im = D.images.new('squashed-surfer_color', 2 * N, N); im.pixels.foreach_set(tex.ravel()); im.filepath_raw = MAPS + '/squashed-surfer_color.png'; im.file_format = 'PNG'; im.save(); im.pack()
# outline as a distance field, 128 samples across, then a sheet with rounded edges
M = 160; k = N / M; g = al[(np.arange(M) * k + k / 2).astype(int)][:, (np.arange(M) * k + k / 2).astype(int)] > .5; e = np.zeros_like(g); e[1:-1, 1:-1] = g[1:-1, 1:-1] & ~(g[:-2, 1:-1] & g[2:, 1:-1] & g[1:-1, :-2] & g[1:-1, 2:])
B = np.argwhere(e).astype(F); G = np.stack(np.meshgrid(np.arange(M), np.arange(M), indexing='ij'), -1).astype(F); d2 = np.empty((M, M), F)
for i in range(M): d2[i] = np.sqrt(((G[i][:, None] - B[None]) ** 2).sum(-1)).min(1)
d2 = np.where(g, -d2, d2) * H / M; h = H / M; ys = np.arange(-10, 11) * h; ax = [(np.arange(M) * h - H / 2 + h / 2).astype(F), ys.astype(F), (np.arange(M) * h + h / 2).astype(F)]
TH = .05; inner = d2.T[:, None, :] + .03; yy = np.abs(ys)[None, :, None] - (TH - .03); d = (np.sqrt(np.maximum(inner, 0) ** 2 + np.maximum(yy, 0) ** 2) + np.minimum(np.maximum(inner, yy), 0) - .03).astype(F)
for o in list(D.objects): D.objects.remove(o)
mt = D.materials.new('Squashed surfer'); mt.use_nodes = True; nt = mt.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.location = (-400, 200); p = nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .5
for n, tris in (('Flat', 1500), ('Flat_Low', 420)):
    o = field_mesh(n, ax, d, tris, mt, 2); me = o.data; u = me.uv_layers.new(name='UV')
    for f in me.polygons:
        back = f.normal.y > 0
        for l in f.loop_indices: v = me.vertices[me.loops[l].vertex_index].co; u.data[l].uv = ((min(max((v.x + H / 2) / H, 0), 1) + back) / 2, v.z / H)
    me.transform(Matrix.Diagonal((KX, 1, KZ, 1))); print(n, tri_count(o), [round(v, 2) for v in o.dimensions])
D.orphans_purge(do_recursive=True); S.view_settings.view_transform = 'AgX'; bpy.ops.wm.save_as_mainfile(filepath=WORK + '/flat.blend')
o = D.objects['Flat_Low']; o.location.x = 2.9; o = D.objects.new('b', D.objects['Flat'].data); S.collection.objects.link(o); o.location.x = 5.8; o.rotation_euler.z = 2.6
S.render.film_transparent = False; quick(WORK + '/flat.png', (2.9, -13, 1.6), (2.9, 0, 1.05), 62, (1000, 400), 12)
