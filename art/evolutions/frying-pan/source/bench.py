"""Tools for the evolutions frying pan and walkies: materials, the lighter versions, export, checks and close-ups. Run through run.py.
The modelling kit is the one of more-weapons, so both match the weapons they grow out of."""
import json
import os
import sys

ART = os.path.normpath(os.path.join(HERE, '..', '..', '..')); MORE = os.path.join(ART, 'more-weapons', 'source'); SUPER = os.path.join(ART, 'super-weapons', 'source')
__file__ = os.path.join(HERE, 'x.py'); ARGS_ = sys.argv[1:]
sys.argv = ['blender', '--'] + ARGS_
exec(open(MORE + '/kit.py', encoding='utf8').read())     # SRC and ROOT now point at the folder of the evolution


def materials():
    """Paint and glow share one colour map and one roughness/metal map. `water` is the tiling wind, if there is one."""
    def img(n, cs='sRGB'):
        i = bpy.data.images.load(SRC + '/maps/' + n + '.png', check_existing=True); i.colorspace_settings.name = cs; i.pack(); return i
    paint, orm = img(PRE + '_Paint'), img(PRE + '_ORM', 'Non-Color')
    wind = img(PRE + '_Wind') if os.path.exists(SRC + '/maps/%s_Wind.png' % PRE) else None
    for k, name in zip(MATS, ('Paint', 'Glow', 'Glass', 'Wind')):
        if k == 'glass' or (k == 'water' and not wind): continue
        m = bpy.data.materials.new('M_%s_%s' % (PRE, name)); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; MAT[k] = m
        a = t.nodes.new('ShaderNodeTexImage'); a.image = wind if k == 'water' else paint; a.location = (-700, 300); t.links.new(a.outputs[0], b.inputs['Base Color'])
        if k == 'water': b.inputs['Roughness'].default_value = .5
        else:
            o = t.nodes.new('ShaderNodeTexImage'); o.image = orm; o.location = (-700, -50); s = t.nodes.new('ShaderNodeSeparateColor'); s.location = (-380, -50)
            t.links.new(o.outputs[0], s.inputs[0]); t.links.new(s.outputs[1], b.inputs['Roughness']); t.links.new(s.outputs[2], b.inputs['Metallic'])
        if k != 'paint': t.links.new(a.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = GLOW if k == 'glow' else .06


GLOW = 1.1
_FONT = {}


def lettering(b, text, size, depth, sw, M, bone=None):
    """Raised letters in the game's own font, centred on M, reading along +X with +Z out of the surface"""
    c = bpy.data.curves.new('t', 'FONT'); c.font = _FONT.setdefault('f', None) or _FONT.__setitem__('f', bpy.data.fonts.load(ART + '/screens/fonts/BowlbyOne-Regular.ttf')) or _FONT['f']
    c.body = text; c.size = size; c.extrude = depth / 2; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 2; c.space_character = 1.07
    o = bpy.data.objects.new('t', c); COL.objects.link(o); bpy.context.view_layer.update(); tall = o.dimensions.y / 2 + depth * .22
    c.bevel_depth = depth * .22; c.bevel_resolution = 0; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    keep, b.bone = b.bone, bone or b.bone
    with b.on(M):
        v0, f0 = len(b.v), len(b.f)
        for v in me.vertices: b.vt((v.co.x, min(tall, max(-tall, v.co.y)), v.co.z))     # the bevel throws a spike out of the N's sharp corner
        for p in me.polygons: b.fc([v0 + i for i in p.vertices], sw)
        b.close(v0, f0)
    b.bone = keep; bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    f = _FONT.pop('f')
    if not f.users: bpy.data.fonts.remove(f)


def lighter(o, n, share):
    """A thinned copy on the same skeleton. Small loose bits go first, eyes and lettering stay longest"""
    me = o.data.copy(); ob = bpy.data.objects.new(o.name.replace('_Mesh', '') + '_LOD%d' % n, me); o.users_collection[0].objects.link(ob); ob.parent = o.parent; ob.matrix_local = o.matrix_local.copy()
    want = tris(o) * share; small = max(o.dimensions) * (.018 if n == 1 else .045); bm = bmesh.new(); bm.from_mesh(me); seen = set(); gone = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); g = []
        while st:
            a = st.pop(); g.append(a)
            for e in a.link_edges:
                q = e.other_vert(a)
                if q not in seen: seen.add(q); st.append(q)
        if max(max(p.co[k] for p in g) - min(p.co[k] for p in g) for k in range(3)) < small: gone += g
    if len(gone) < len(bm.verts) * .6: bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = ob; r = want / max(1, tris(ob))
    if r < 1: m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = r; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    for v in me.vertices:       # three weights at most, the game keeps no more
        g = sorted(((a.weight, a.group) for a in v.groups), reverse=True); t = sum(w for w, _ in g[:3]) or 1
        for w, i in g[3:]: ob.vertex_groups[i].remove([v.index])
        for w, i in g[:3]: ob.vertex_groups[i].add([v.index], w / t, 'REPLACE')
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=radians(55))
    if o.find_armature(): q = ob.modifiers.new('Rig', 'ARMATURE'); q.object = o.find_armature()
    ob.hide_render = True; ob.hide_set(True); return ob


def package():
    """<file>.blend with the full and two lighter meshes, and <file>.glb with every clip"""
    begin(); roots = build(); s = bpy.context.scene; s.frame_start, s.frame_end = 1, 48; s.frame_set(1); mine = list(bpy.data.collections)
    full = [o for c in mine for o in c.objects if o.type == 'MESH']; low = []
    for o in full:
        a, b_ = LODS.get(o.name, (.35, .12)); L = [lighter(o, 1, a), lighter(o, 2, b_)]; low += L
        print('OUT', o.name, '|', tris(o), '|', tris(L[0]), '|', tris(L[1]), '| bones', len(o.find_armature().data.bones) if o.find_armature() else 0, '|', [round(x, 2) for x in o.dimensions], [m.name for m in o.data.materials])
    for a in bpy.data.actions: a.use_fake_user = True
    for r in roots: r.location = INSPECT.get(r.name, (0, 0, 0))
    studio(); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
    tidy = {'__name__': 'tidy', '__file__': 'x'}; exec(open(SUPER + '/tidy.py', encoding='utf8').read(), tidy); tidy['tidy_save'](ROOT + '/%s.blend' % FILE)
    for o in bpy.data.objects:
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = False
    bpy.ops.object.select_all(action='DESELECT')
    for c in mine:
        for o in c.objects:
            if o not in low: o.select_set(True)
    glb(ROOT + '/%s.glb' % FILE)


def glb(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False,
                              export_optimize_animation_size=False, export_optimize_animation_keep_anim_object=True, export_optimize_animation_keep_anim_armature=True, export_extras=True, export_image_format='AUTO')
    print('OUT wrote', os.path.basename(path), round(os.path.getsize(path) / 1e6, 1), 'MB')


# ---- close-ups on a plain background, with the light of the alien abduction pictures
def bring_in(file, names, action=None, frame=1, at=I4):
    """Frozen copies of a posed piece, standing at `at`"""
    s = bpy.context.scene
    with bpy.data.libraries.load(file) as (x, y): y.objects = [n for n in x.objects if n not in ('Key', 'Rim', 'Fill')]
    new = [o for o in y.objects if o]
    for o in new: s.collection.objects.link(o)
    by = {o.name.split('.')[0]: o for o in new}
    for o in new:
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = t.name != action
    s.frame_set(int(frame)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for n in names:
        o = by[n]; r = o
        while r.parent: r = r.parent
        e = o.evaluated_get(dg); m = bpy.data.meshes.new_from_object(e, depsgraph=dg); m.transform(at @ r.matrix_world.inverted() @ e.matrix_world); out.append(m)
    for o in new: bpy.data.objects.remove(o)
    r = []
    for m in out: q = bpy.data.objects.new('still', m); s.collection.objects.link(q); r.append(q)
    return r


def P(az, el): a, e = radians(az), radians(el); return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def closeup(name, az, el, target=None, view=None, px=1600, aspect=1., spp=48, floor_=True):
    """Draws everything in the scene. target None: the middle of it all. view: width of the picture in metres, None: everything"""
    s = bpy.context.scene; pts = []; bpy.context.view_layer.update()
    for o in s.objects:
        if o.type == 'MESH': pts += [o.matrix_world @ v.co for v in list(o.data.vertices)[::2]]
    v = P(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y; low = min(p.z for p in pts)
    if target is None:
        # what is nearer to the camera looks larger, so the frame is found in a few rounds
        target = sum(pts, V((0, 0, 0))) / len(pts); wide = 1e6
        for _ in range(6):
            see = [(q_.dot(right) * k, q_.dot(up) * k) for q_, k in ((p - target, 1 / (1 - (p - target).dot(v) / (wide * 85 / 36 * 1.03))) for p in pts)]
            a, b_ = [x for x, y in see], [y for x, y in see]; target = target + right * (min(a) + max(a)) / 2 + up * (min(b_) + max(b_)) / 2; wide = max(max(a) - min(a), (max(b_) - min(b_)) * aspect) * 1.12
        view = view or wide
    target = V(target); big = view * 1.3
    if floor_:
        n = 24; prof = [(-120, 0)] + [(60 + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(90, 260)]
        g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
        m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
        o = bpy.data.objects.new('floor', g); s.collection.objects.link(o); o.rotation_euler.z = radians(az); o.location.z = min(0, low) if FLOOR is None else FLOOR; o.scale = (max(.05, view / 18),) * 3
    def soft(a_, e_, energy, colour, width):
        d = P(a_, e_); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = big * width; l.energy = energy * big * big; l.color = colour
        o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.location = target + d * big * 2.2; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    soft(az - 42, 40, 38, (1, .95, .87), 1.); soft(az + 58, 16, 13, (.80, .90, 1), 1.4); soft(az + 172, 46, 34, (1, 1, 1), .9)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.use_adaptive_sampling = True
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 85; c.data.clip_end = 3000; c.data.clip_start = .01
    c.location = target + v * view * 85 / 36 * 1.03; c.rotation_euler = q.to_euler(); s.render.resolution_x, s.render.resolution_y = px, int(px / aspect); s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.compression = 15; s.render.filepath = WORK + '/' + name + '.png'; bpy.ops.render.render(write_still=True); print('OUT picture', name, flush=True)


FLOOR = None


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; return s
