"""blender -b -P assemble.py -- raw            quick test: rig and clips on the unpainted model (work/raw.blend)
blender -b -P assemble.py -- rawwave        the same for the wave he sends (work/raw-wave.blend)
blender -b -P assemble.py -- model              full model, ready to bake (work/model.blend)
blender -b -P assemble.py -- bake color|orm|normal   one picture at a time. DEV=GPU uses the graphics card
blender -b -P assemble.py -- rig                skeleton, clips, surfer-king.blend, kings-wave.blend and both .glb"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import king, water, bigwave, moves
a = sys.argv[sys.argv.index('--') + 1:]; step = a[0]; T0 = time.time(); S = bpy.context.scene; NAME = 'surfer-king'
dry = lambda: [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('KK_S', 'KW_')) and o.data.materials[0].name != 'King water']
robe = lambda: [o for o in dry() if 'Cloth' in o.name.split('_')[-1]]      # has pictures of its own, because everybody looks at it
def save(p, **k): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=p, **k)


def tidy(o):
    """At most four bones per vertex, adding up to one."""
    bpy.context.view_layer.objects.active = o
    for q in bpy.context.view_layer.objects: q.select_set(q is o)
    bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)


def rigged():
    king.bones(); S.render.fps = 30; S.unit_settings.system = 'METRIC'
    for o in S.objects: o.hide_set(False)
    for o in bpy.data.objects:
        if o.name in ('KK_S3_Puddle', 'KK_S3_Foam') and 'root' in o.vertex_groups: o.vertex_groups['root'].name = 'puddle'
    A = my.skeleton('KK_Rig', king.BONES); obs = [o for o in bpy.data.objects if o.name.startswith('KK_S')]; assert not [o.name for o in obs if {g.name for g in o.vertex_groups} - set(king.BONES)]
    for o in obs: tidy(o); my.bind(o, A); o['damage_steps'] = o.name.split('_')[1][1:]
    moves.clips(A); return A, obs


def lone_board():
    """The golden board on its own. The origin is on the carpet in the middle, where the car stands."""
    bpy.ops.wm.open_mainfile(filepath=WORK + '/both.blend'); S = bpy.context.scene; obs = [o for o in S.objects if o.name.startswith(('KK_S0123_Board', 'KK_S0123_Carpet', 'KK_S0123_Fins'))]; assert len(obs) == 3
    for o in list(bpy.data.objects):
        if o not in obs: bpy.data.objects.remove(o, do_unlink=True)
    for o in obs: o.modifiers.clear(); o.vertex_groups.clear(); o.parent = None; o.matrix_world = Matrix(); o.data.transform(Matrix.Translation((0, 1.45, -king.D - .05))); o.hide_set(False); o.hide_render = False; [o.__delitem__(k) for k in list(o.keys())]
    o = join('Kings_Board', obs); [bpy.data.actions.remove(x) for x in list(bpy.data.actions)]; bpy.data.orphans_purge(do_recursive=True)
    for i in bpy.data.images: i.scale(*([2048 if 'color' in i.name else 1024] * 2)); i.name = i.name.replace(NAME, 'kings-board'); i.pack()
    o.select_set(True); export(os.path.join(ROOT, 'kings-board.glb')); S.name = 'kings-board'; save(os.path.join(ROOT, 'kings-board.blend'), compress=True); print('SAVED kings-board', tri_count(o), 'tris', [round(x, 2) for x in o.dimensions])


def export(p): bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_extras=True, export_rest_position_armature=True, export_yup=True, export_image_format='AUTO', export_influence_nb=4, export_vertex_color='ACTIVE', export_all_vertex_colors=False); print('GLB', os.path.basename(p), round(os.path.getsize(p) / 1e6, 1), 'MB')


if step == 'raw':
    bpy.ops.wm.open_mainfile(filepath=WORK + '/raw.blend'); S = bpy.context.scene; rigged(); save(WORK + '/raw-rig.blend')
if step == 'rawwave':
    reset(); king.bones(); obs = bigwave.model(king.paints()); print('WAVE', sum(tri_count(o) for o in obs)); S = bpy.context.scene; S.render.fps = 30; B = my.skeleton('KW_Rig', bigwave.BONES)
    for o in obs: tidy(o); my.bind(o, B)
    bigwave.clips(B); save(WORK + '/raw-wave.blend')
if step == 'model':
    M, obs = king.make(); obs += bigwave.model(M)
    for o in obs:
        n = o.name; o['texel'] = 1.9 if any(k in n for k in ('Eye', 'Head', 'Teeth', 'Lid', 'Mole')) else 1.35 if any(k in n for k in ('Carpet', 'Hand', 'Crown', 'Ring')) else .5 if 'Foam' in n else .8 if 'Wig' in n else 1
    for n in ('KK_S0_Robe', 'KK_S1_Robe', 'KK_S23_Scrap'):      # cloth without its foam trim
        o = bpy.data.objects[n]; mine = [m.name in ('KK robe', 'KK lining') for m in o.data.materials]
        if all(mine): o.name = n + 'Cloth'; continue
        bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); sel = [mine[q.material_index] for q in o.data.polygons]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); o.data.polygons.foreach_set('select', sel); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); q = next(x for x in bpy.context.selected_objects if x is not o); q.name = q.data.name = n + 'Cloth'
    R = robe(); assert len(R) == 3, R; [o.__setitem__('texel', 1) for o in R]; unwrap([o for o in dry() if o not in R]); unwrap(R); save(WORK + '/model.blend')
if step == 'bake':
    own = a[1].startswith('robe-'); tag = a[1].split('-')[-1]; px = 4096 if tag == 'color' else 2048; bpy.ops.wm.open_mainfile(filepath=WORK + '/model.blend'); S = bpy.context.scene; every = dry(); act = [o for o in every if (o in robe()) == own]; device(S, {'color': 12, 'orm': 6, 'normal': 2}[tag]); im = bpy.data.images.new('%s-%s' % (NAME, a[1]), px, px, alpha=False); im.generated_color = (.5, .5, 1, 1) if tag == 'normal' else (.2, .2, .2, 1)
    if tag != 'color': im.colorspace_settings.name = 'Non-Color'
    for o in S.objects: o.hide_render = o.type == 'MESH' and o not in every; o.select_set(o in act)
    bpy.context.view_layer.objects.active = act[0]
    for o in S.objects:
        if o.name.startswith('KW_'): o.location.y += 80      # it stands inside him otherwise and would leave shadows
    for m in {m for o in act for m in o.data.materials}:
        nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(nt.nodes[{'color': 'BAKE_COLOR', 'orm': 'BAKE_ORM', 'normal': 'BAKE_SHADE'}[tag]].outputs[0], out.inputs[0])
    bpy.ops.object.bake(type='NORMAL' if tag == 'normal' else 'EMIT', margin=10, use_clear=False); q = np.empty(px * px * 4, F); im.pixels.foreach_get(q); q = q.reshape(-1, 4)[:, :3]; base = np.array(im.generated_color[:3]); full = float((np.abs(q - base).max(1) > .01).mean()); print('FILLED', tag, round(full, 2)); assert full > (.005 if a[1] == 'robe-normal' else .4) and (tag == 'normal' or q.max() > .5), 'empty picture'
    holes = float((q.max(1) <= 0).mean()); print('HOLES', tag, holes); assert holes < .0005, 'the graphics card ran out of memory, bake this picture again'
    im.filepath_raw = os.path.join(WORK, im.name + '.png'); im.file_format = 'PNG'; im.save()
if step == 'rig':
    bpy.ops.wm.open_mainfile(filepath=WORK + '/model.blend'); S = bpy.context.scene
    def baked(name, pre):
        m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; T = {}
        for i, k in enumerate(('color', 'orm', 'normal')):
            t = T[k] = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(WORK + '/%s-%s.png' % (pre, k)); t.image.pack(); t.location = (-900, 300 - 330 * i)
            if i: t.image.colorspace_settings.name = 'Non-Color'
        sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-500, -30); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-500, -360); L = nt.links.new; L(T['color'].outputs[0], p.inputs['Base Color']); L(T['orm'].outputs[0], sp.inputs[0]); L(sp.outputs[1], p.inputs['Roughness']); L(sp.outputs[2], p.inputs['Metallic']); L(T['normal'].outputs[0], nm.inputs[1]); L(nm.outputs[0], p.inputs['Normal']); return m
    R = robe()
    for m, obs in ((baked('surfer-king | atlas', NAME), [o for o in dry() if o not in R]), (baked('surfer-king | robe', NAME + '-robe'), R)):
        for o in obs:
            o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); [o.data.color_attributes.remove(c) for c in list(o.data.color_attributes)]; 'texel' in o and o.__delitem__('texel')
            if 'Cloth' in o.data.attributes: o.data.attributes.remove(o.data.attributes['Cloth'])
    for o in list(bpy.data.objects):
        if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
    A, obs = rigged(); B = my.skeleton('KW_Rig', bigwave.BONES); waves = [o for o in bpy.data.objects if o.name.startswith('KW_') and o.type == 'MESH']
    for o in waves: tidy(o); my.bind(o, B)
    bigwave.clips(B); [i.pack() for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]; save(WORK + '/both.blend')
    for rig, mesh, drop, f, first in ((A, obs, [B] + waves, NAME, 'Ride'), (B, waves, [A] + obs, 'kings-wave', 'Roll')):
        bpy.ops.wm.open_mainfile(filepath=WORK + '/both.blend'); S = bpy.context.scene; pre = 'KK' if f == NAME else 'KW'
        for o in list(bpy.data.objects):
            if not o.name.startswith(pre): bpy.data.objects.remove(o, do_unlink=True)
        R = bpy.data.objects[pre + '_Rig']; names = {t.name for t in R.animation_data.nla_tracks}; [bpy.data.actions.remove(x) for x in list(bpy.data.actions) if x.name not in names]; bpy.data.orphans_purge(do_recursive=True); R['forward'] = '-Y'; R['scale'] = '1 unit = 1 m'
        if pre == 'KW':      # it only needs a corner of the king's pictures
            for i in bpy.data.images:
                if i.name.startswith(NAME): i.scale(*([2048 if 'color' in i.name else 1024] * 2)); i.name = i.name.replace(NAME, f); i.pack()
        for o in S.objects: o.hide_set(False); o.select_set(True)
        for t in R.animation_data.nla_tracks: t.mute = False
        export(os.path.join(ROOT, f + '.glb')); my.use(R, first, 1); S.frame_start = 1; S.frame_end = int(next(t for t in R.animation_data.nla_tracks if t.name == first).strips[0].frame_end) - 1
        for o in S.objects:
            if o.type == 'MESH' and pre == 'KK': v = '0' in o.name.split('_')[1]; o.hide_render = not v; o.hide_set(not v)
        S.name = f; save(os.path.join(ROOT, f + '.blend'), compress=True); print('SAVED', f, sum(tri_count(o) for o in S.objects if o.type == 'MESH' and not o.hide_render), 'tris', len(R.data.bones), 'bones')
    lone_board()
print('T', step, round(time.time() - T0, 1))
