"""python assemble.py -- model            sculpts everything into work/model.blend (seconds)
python assemble.py -- bake color|orm|normal   one 2048 picture each (minutes, on the processor)
python assemble.py -- rig              right side, skeleton, clips, two lighter versions, lord-thermidor.blend and work/lord-thermidor.glb"""
from base import *
import time, lord, moves
T0 = time.time(); STEP = ARGS[0]; NAME = 'lord-thermidor'; MODEL = WORK + '/model.blend'; parts = lambda: [o for o in D.objects if o.type == 'MESH' and o.name.startswith('LT_S')]; code = lambda o: o.name.split('_')[1]
def save(p, **k): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=p, **k)
# what the lighter versions leave out, and how much of the rest they keep
DROP = {1: ('Tongue', 'Roll_'), 2: ('Tongue', 'Glint', 'Teeth', 'Chain', 'Crack', 'Patch', 'Collar_', 'Lip_Up')}; TARGET = {1: 18000, 2: 5000}
KEEP = {1: {'Feeler': 1.3, 'Eye': 1.4, 'Monocle': 1.6, 'Wheel': 1.2, 'Bib': 1.1, 'Lapels': 1.6, 'Bow': 1.3, 'Rail': 1.4, 'Head': 1.1, 'Card': 1.6, 'Chassis': .7, 'Chain': .9}, 2: {'Feeler': 1.6, 'Eye': 1.5, 'Monocle': 2.4, 'Wheel': 1.2, 'Lapels': 2, 'Bow': 1.6, 'Rail': 1.8, 'Card': 1.8, 'Claw': 1.3, 'Pincer': 1.5, 'Band': 3.2, 'Cuff': 1.2, 'Head': 1.2, 'Chassis': .7, 'Table': .7, 'Lettuce': .7, 'Water': .4, 'Fork': .8, 'Spines': .55}}

if STEP == 'model':
    M, obs = lord.make(False)
    for o in obs: o['texel'] = next((k for n, k in lord.TEXEL if n in o.name), 1)
    unwrap(obs); save(MODEL); print('PARTS', len(obs))
if STEP == 'bake':
    tag = ARGS[1]; bpy.ops.wm.open_mainfile(filepath=MODEL); S = bpy.context.scene; act = parts(); cpu(S, {'color': 20, 'orm': 6, 'normal': 2}[tag]); S.render.threads_mode = 'AUTO'; im = D.images.new('%s_%s' % (NAME, tag), 2048, 2048, alpha=False); im.generated_color = (.5, .5, 1, 1) if tag == 'normal' else (.2, .2, .2, 1)
    if tag != 'color': im.colorspace_settings.name = 'Non-Color'
    for o in S.objects: o.hide_render = o.type == 'MESH' and o not in act; o.select_set(o in act)
    bpy.context.view_layer.objects.active = act[0]
    for m in {m for o in act for m in o.data.materials}: nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(nt.nodes[{'color': 'BAKE_COLOR', 'orm': 'BAKE_ORM', 'normal': 'BAKE_SHADE'}[tag]].outputs[0], out.inputs[0])
    bpy.ops.object.bake(type='NORMAL' if tag == 'normal' else 'EMIT', margin=0, use_clear=False); spread(im, BLANK[tag]); im.filepath_raw = WORK + '/%s_%s.png' % (NAME, tag); im.file_format = 'PNG'; im.save()


def atlas():
    m = D.materials.new(NAME + ' | atlas'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; T = {}; L = nt.links.new
    for i, k in enumerate(('color', 'orm', 'normal')):
        t = T[k] = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(WORK + '/%s_%s.png' % (NAME, k)); t.image.pack(); t.location = (-900, 300 - 330 * i)
        if i: t.image.colorspace_settings.name = 'Non-Color'
    sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-500, -30); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-500, -360); L(T['color'].outputs[0], p.inputs['Base Color']); L(T['orm'].outputs[0], sp.inputs[0]); L(sp.outputs[1], p.inputs['Roughness']); L(sp.outputs[2], p.inputs['Metallic']); L(T['normal'].outputs[0], nm.inputs[1]); L(nm.outputs[0], p.inputs['Normal']); return m


if STEP == 'rig':
    bpy.ops.wm.open_mainfile(filepath=MODEL); S = bpy.context.scene; S.render.fps = 30; S.unit_settings.system = 'METRIC'; mt = atlas()
    for o in parts(): o.data.materials.clear(); o.data.materials.append(mt); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); 'texel' in o and o.__delitem__('texel')
    lord.mirrored()
    for o in list(D.objects):
        if o.name.startswith('PROJ_'): D.objects.remove(o)
    for m in list(D.materials):
        if m is not mt: D.materials.remove(m)
    obs = parts(); every = []; ref = {k: sum(tri_count(o) for o in obs if str(k) in code(o)) for k in range(4)}
    for l in (0, 1, 2):
        groups = {}
        for o in obs:
            if l and any(k in o.name for k in DROP[l]): continue
            if not l: q = o.copy(); q.data = o.data.copy(); S.collection.objects.link(q)
            else:
                k = next((v for n, v in KEEP[l].items() if n in o.name), 1); q = lighter(o, 'tmp', max(12, int(tri_count(o) * TARGET[l] / ref[0] * k * {1: 1.0, 2: 1.05}[l])))
            groups.setdefault(code(o), []).append(q)
        bpy.context.view_layer.update()
        for c in sorted(groups): every.append(join('LT_%s_Body_LOD%d' % (c, l), groups[c]))
    for o in obs: D.objects.remove(o)
    bpy.context.view_layer.update(); arm = rig('LT_Rig', lord.BONES, every)
    for n, (b, p) in lord.POINTS.items(): e = D.objects.new(n, None); S.collection.objects.link(e); e.empty_display_size = .3; e.parent = arm; e.parent_type = 'BONE'; e.parent_bone = b; bone = arm.data.bones[b]; e.matrix_parent_inverse = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted(); e.location = p
    for o in every: o['damage_steps'] = code(o)[1:]
    moves.clips(arm); arm['forward'] = '-Y'; arm['scale'] = '1 unit = 1 m'; col = D.collections.new(NAME); S.collection.children.link(col)
    for o in list(D.objects):
        for q in list(o.users_collection): q.objects.unlink(o)
        col.objects.link(o)
    bpy.context.view_layer.update(); D.orphans_purge(do_recursive=True); export(WORK + '/%s.glb' % NAME, [arm] + every + [o for o in D.objects if o.type == 'EMPTY']); moves.anim.use(arm, 'Roll', 1); S.frame_start, S.frame_end = 1, 48; S.name = NAME
    for o in every: v = '0' in code(o) and o.name.endswith('LOD0'); o.hide_render = not v; o.hide_set(not v)
    bpy.ops.file.pack_all(); save(HOME + '/%s.blend' % NAME, compress=True)
    for k in range(4): print('STATE', k, [sum(tri_count(o) for o in every if str(k) in code(o) and o.name.endswith('LOD%d' % l)) for l in range(3)])
    print('BONES', len(arm.data.bones), 'MOST BONES ON A VERTEX', max(sum(g.weight > .001 for g in v.groups) for o in every for v in o.data.vertices), 'IMAGES', [(i.name, tuple(i.size)) for i in D.images], 'MB', round(os.path.getsize(HOME + '/%s.blend' % NAME) / 1e6, 1))
print('T', STEP, round(time.time() - T0, 1))
