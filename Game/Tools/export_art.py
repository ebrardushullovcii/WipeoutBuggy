"""Exports the private Blender art to GLB files plus a layout file that Unreal rebuilds the map from.

Run through Import-Art.ps1, or directly:
  blender -b <file.blend> --python-exit-code 1 -P export_art.py -- <map|car|driver> <output folder>

Never saves the .blend. Everything is found by collection, name pattern and vertex colour,
so a newer version of the map can be exported without editing this script.
"""
import bpy, sys, os, re, json, unicodedata
import numpy as np

kind, out = sys.argv[sys.argv.index('--') + 1:][:2]
out = os.path.join(os.path.abspath(out), kind)
os.makedirs(out, exist_ok=True)
source = scene = bpy.context.scene


def slug(name):
    s = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_') or 'Mesh'


def export(objs, name, **kw):
    bpy.context.view_layer.update()
    for o in list(filter(None, bpy.context.view_layer.objects)):
        o.select_set(False)
    for o in objs:
        o.hide_set(False)
        o.hide_viewport = False
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    args = dict(filepath=os.path.join(out, name + '.glb'), export_format='GLB', use_selection=True,
                export_yup=True, export_apply=False, export_animations=False, export_normals=True,
                export_tangents=False, export_cameras=False, export_lights=False, export_extras=False, use_active_scene=True)
    args.update(kw)
    bpy.ops.export_scene.gltf(**args)


def temp_scene_object(name, mesh):
    """An object at the origin holding only this mesh, so files contain local-space geometry."""
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- map
GROUND = ('ground', 'road', 'trail', 'lane')
SRGB = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
PALETTE = {
    'Grass': ['53a938', 'c5dc44', '23855a', '97c060', '38863d', 'a2c33e'],
    'Dirt': ['de8a47', 'ffca79', 'b06d44', 'df915b', 'a76243', '90544b', 'ebc968', 'df993e'],
    'Sand': ['eeac64', 'ffe69b'],
    'Mud': ['75412f', '8f5535'],
}


def classify(me):
    """Splits a terrain mesh into Grass, Dirt, Sand and Mud slots by painted colour, height and slope."""
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    attr = me.color_attributes['Dye']
    col = np.empty(len(attr.data) * 4, np.float32); attr.data.foreach_get('color', col); col = col.reshape(-1, 4)[:, :3]
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    for _ in range(3):
        acc, cnt = col.copy(), np.ones(n, np.float32)
        for a, b in ((0, 1), (1, 0)):
            np.add.at(acc, ed[:, a], col[ed[:, b]]); np.add.at(cnt, ed[:, a], 1)
        col = acc / cnt[:, None]
    f = len(me.polygons)
    start = np.empty(f, np.int32); me.polygons.foreach_get('loop_start', start)
    loops = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', loops)
    tri = loops[np.stack([start, start + 1, start + 2], 1)]
    nor = np.empty(f * 3, np.float32); me.polygons.foreach_get('normal', nor); nz = nor.reshape(-1, 3)[:, 2]
    c = np.clip(col[tri].mean(1), 0, 1) ** (1 / 2.2)
    z = co[tri][:, :, 2].mean(1)
    names = list(PALETTE)
    dist = np.stack([np.min([((c - SRGB(h)) ** 2).sum(1) for h in PALETTE[k]], 0) for k in names], 1)
    k = dist.argmin(1)
    G, D, S, M = range(4)
    k[k == M] = D
    # Mud pools are the flat, dark brown patches up on the land. Thin dark road edges don't count.
    dark = ((c[:, 0] < .80) & (c[:, 1] < .56) & (c[:, 0] > c[:, 1] * 1.25)).astype(np.float32)
    mid = co[tri].mean(1)[:, :2]
    cell = np.floor((mid - mid.min(0)) * 2).astype(int)
    grid = np.zeros((2, *(cell.max(0) + 9)), np.float32)
    grid[0, cell[:, 0] + 4, cell[:, 1] + 4] = dark; grid[1, cell[:, 0] + 4, cell[:, 1] + 4] = 1
    wide = sum(np.roll(grid, (i, j), (1, 2)) for i in range(-3, 4) for j in range(-3, 4))
    wide = wide[0] / np.maximum(wide[1], 1)  # faces are 0.5 m in some places and 1 m in others
    pool = wide[cell[:, 0] + 4, cell[:, 1] + 4]
    k[(k == D) & (pool > .62) & (nz > .93) & (z > 3.2)] = M
    k[(k == S) & (z > 3.4)] = D
    k[(k == D) & (z < 1.6) & (nz > .9)] = S
    mat = me.materials[0]
    me.materials.clear()
    for nm in names:
        m = mat.copy(); m.name = 'Ground_' + nm; me.materials.append(m)
    me.polygons.foreach_set('material_index', k.astype(np.int32)); me.update()
    return {nm: int((k == i).sum()) for i, nm in enumerate(names)}


def trunk(me):
    """The lower part of a tree trunk as a leaning post: base, top and radius in metres."""
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    pts = []
    for h in np.linspace(0, (.42 if me.name.startswith('Coconut') else .2) * co[:, 2].max(), 5):
        near = co[np.abs(co[:, 2] - h) < .35]
        near = near[np.hypot(*(near[:, :2] - np.median(near[:, :2], 0)).T) < .6] if len(near) else near
        if len(near): pts.append([*near[:, :2].mean(0), h])
    if len(pts) < 2:
        foot = co[co[:, 2] < co[:, 2].min() + .3].mean(0); pts = [[*foot[:2], 0], [*foot[:2], 1.6]]
    return dict(a=[float(v) for v in pts[0]], b=[float(v) for v in pts[-1]], r=.24)


NOT_SOLID = re.compile(r'foundation|link_|link |pennant|sail |stake|bend|knots|berth|cache|glint|salvage|float|parasol|wayfinder|foam|falls|spring|star|crab|spray|flag', re.I)


def role(coll, name, me):
    c, low = coll[:2], name.lower()
    if c == '01': return 'ground' if 'ground' in low else 'skin'
    if c == '12': return 'tank' if re.search('base|garage|door|frame|pipe|column', low) else 'tank_trim'
    if low.startswith('lock'): return 'gate'
    if c == '02':
        if any('ripples' in m.name for m in me.materials if m): return 'water'
        return 'prop' if 'float' in low else 'effect'
    if c == '04': return 'palm'
    if c == '03': return 'solid'
    if c == '05': return 'solid_far' if 'tuff' in low else 'foliage'
    if c == '09': return 'backdrop'
    if low.startswith('drum'): return 'knock'
    return 'prop' if NOT_SOLID.search(name) else 'solid'


class Land:
    """How high the ground is anywhere on the map."""
    def __init__(self, me):
        from mathutils.bvhtree import BVHTree
        self.tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])

    def raw(self, x, y):
        hit = self.tree.ray_cast((x, y, 200), (0, 0, -1))
        return hit[0].z if hit[0] else 0.0


def markers():
    """Named gameplay points: spawns, roads, tower squares, loot, recovery spots and so on."""
    marks = {}
    for coll in source.collection.children:
        if coll.name[:2] != '11': continue
        for o in coll.all_objects:
            e = dict(matrix=[list(r) for r in o.matrix_world], props={k: v for k, v in o.items() if isinstance(v, (int, float, str))})
            if o.type == 'CURVE':
                e['points'] = [[list(o.matrix_world @ q.co.to_3d()) for q in sp.points] or [list(o.matrix_world @ q.co) for q in sp.bezier_points] for sp in o.data.splines][0]
            marks[o.name] = e
    return marks


def low_things_are_scenery(places, meshes, land, least):
    """Nothing lower than this may stop the car, so it loses its collision. Decks and ramps are meant to be driven on and stay."""
    byfile = {i['file']: n for n, i in meshes.items()}; n = 0; shape = {}
    for p in places:
        if p['role'] != 'solid' or re.search('causeway|pier|deck|ship|arch|grid', p['mesh'], re.I): continue
        me = bpy.data.meshes[byfile[p['mesh']]]; m = np.array(p['matrix'])
        if me.name not in shape: shape[me.name] = np.array([v.co[:] for v in me.vertices])
        w = shape[me.name] @ m[:3, :3].T + m[:3, 3]
        if w[:, 2].max() - land.raw(m[0, 3], m[1, 3]) < least: p['role'] = 'prop'; n += 1
    print('LOW', n, 'solid things are too low to matter')


def do_map():
    meshes, places, used, report = {}, [], {}, {}
    # The tank arrives as dozens of parts sharing one large texture. Two joined pieces are enough to drive around.
    for coll in [c for c in scene.collection.children if c.name[:2] == '12']:
        groups = {}
        for o in coll.all_objects:
            if o.type == 'MESH' and not o.hide_render: groups.setdefault(role(coll.name, o.data.name, o.data), []).append(o)
        for r, objs in groups.items():
            copies = []
            for o in objs:
                me = o.data.copy(); me.transform(o.matrix_world)
                for uv in me.uv_layers[:1]: uv.name = 'UVMap'
                copies.append(temp_scene_object('t', me))
            with bpy.context.temp_override(active_object=copies[0], object=copies[0], selected_editable_objects=copies, selected_objects=copies):
                bpy.ops.object.join()
            file = 'Water_tank' if r == 'tank' else 'Water_tank_trim'
            me = copies[0].data; me.name = file
            meshes[me.name] = dict(file=file, role=r, material='')
            places.append(dict(mesh=file, role=r, matrix=np.eye(4).tolist()))
            bpy.data.objects.remove(copies[0])
    for coll in scene.collection.children:
        if coll.name[:2] in ('08', '10', '11', '12') or 'reference' in coll.name.lower():
            continue
        for o in coll.all_objects:
            if o.type != 'MESH' or o.hide_render:
                continue
            me = o.data
            if me.name not in meshes:
                s = slug(me.name)
                while s in used: s += '_b'
                used[s] = 1
                r = role(coll.name, me.name, me)
                info = dict(file=s, role=r, material=me.materials[0].name if me.materials and me.materials[0] else '')
                if r == 'palm': info['trunk'] = trunk(me)
                meshes[me.name] = info
            m = o.matrix_world
            place = dict(mesh=meshes[me.name]['file'], role=role(coll.name, me.name, me), matrix=[list(r) for r in m])
            if 'trigger_radius_m' in o:
                place.update(role='geyser', trigger_radius_m=float(o['trigger_radius_m']))
            places.append(place)
    tune = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'map_settings.json'), encoding='utf8'))
    ground = next(n for n, i in meshes.items() if i['role'] == 'ground')
    land = Land(bpy.data.meshes[ground])
    marks = markers()
    low_things_are_scenery(places, meshes, land, tune['lowest_obstacle_m'])
    # Exporting walks the whole active scene, so work in an empty one.
    bpy.context.window.scene = bpy.data.scenes.new('Export')
    for name, info in meshes.items():
        me = bpy.data.meshes[name]
        if info['role'] in ('ground', 'skin'): report[info['file']] = classify(me)
        t = temp_scene_object(info['file'], me)
        painted = 'Dye' in me.color_attributes
        if painted:
            me.color_attributes.active_color = me.color_attributes['Dye']
            me.color_attributes.render_color_index = me.color_attributes.find('Dye')
        info['painted'] = painted
        export([t], info['file'], export_materials='EXPORT', export_vertex_color='ACTIVE' if painted else 'NONE', export_all_vertex_colors=False)
        bpy.data.objects.remove(t)
    shaders = {}
    for m in {m for n in meshes for m in bpy.data.meshes[n].materials if m}:
        if not any(n.type == 'VERTEX_COLOR' for n in m.node_tree.nodes): continue
        b = m.node_tree.nodes['Principled BSDF']
        noise = [n for n in m.node_tree.nodes if n.type == 'TEX_NOISE']
        bump = [n for n in m.node_tree.nodes if n.type == 'BUMP']
        shaders[m.name] = dict(rough=b.inputs['Roughness'].default_value, glow=b.inputs['Emission Strength'].default_value,
                               freq=noise[0].inputs['Scale'].default_value if noise else 0,
                               bump=bump[0].inputs['Distance'].default_value if bump else 0)
    cams = {o.name: [list(r) for r in o.matrix_world] for o in scene.objects if o.type == 'CAMERA'}
    suns = [dict(matrix=[list(r) for r in o.matrix_world], energy=o.data.energy, color=list(o.data.color))
            for o in scene.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
    with open(os.path.join(out, 'layout.json'), 'w') as f:
        json.dump(dict(meshes=meshes, places=places, shaders=shaders, markers=marks, cameras=cams, suns=suns, ground=report), f)
    print('MAP', len(meshes), 'meshes', len(places), 'placements', report)


# ---------------------------------------------------------------- car and driver
def do_car():
    car = next(c for c in scene.collection.children if any(o.name.startswith('Wheel_') for o in c.all_objects))
    parts = [o for o in car.all_objects if o.type == 'MESH']
    wheels = [o for o in parts if o.name.startswith('Wheel_')]
    calipers = [o for o in parts if o.name.startswith('Caliper_')]
    info = dict(wheels={o.name[-2:]: dict(pos=list(o.matrix_world.translation), radius=float(o['radius_m']),
                                          width=float(o.dimensions.x)) for o in wheels})
    for o in wheels + calipers:
        t = temp_scene_object(o.name, o.data); export([t], o.name); bpy.data.objects.remove(t)
    body = [o for o in parts if o not in wheels and o not in calipers]
    copies = []
    for o in body:
        me = o.data.copy(); me.transform(o.matrix_world)
        for uv in me.uv_layers[:1]: uv.name = 'UVMap'
        copies.append(temp_scene_object('Body_' + slug(o.name), me))
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in copies: o.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.object.join()
    copies[0].name = 'Body'
    export([copies[0]], 'Body')
    lo, hi = np.array(copies[0].bound_box).min(0), np.array(copies[0].bound_box).max(0)
    info['bounds'] = [lo.tolist(), hi.tolist()]
    with open(os.path.join(out, 'car.json'), 'w') as f: json.dump(info, f, indent=1)
    print('CAR', info)


def do_driver():
    rig = next(o for o in scene.objects if o.type == 'ARMATURE')
    skin = [o for o in scene.objects if o.type == 'MESH' and (o.parent == rig or o.find_armature() == rig)]
    act = bpy.data.actions['Nitro_Drive']
    for a in list(bpy.data.actions):
        if a != act: bpy.data.actions.remove(a)
    rig.animation_data_create(); rig.animation_data.action = act
    if act.slots: rig.animation_data.action_slot = act.slots[0]
    scene.frame_start, scene.frame_end = 1, 49
    export([rig] + skin, 'Driver', export_animations=True, export_animation_mode='ACTIVE_ACTIONS',
           export_force_sampling=True, export_skins=True, export_def_bones=False, export_frame_range=True)
    print('DRIVER', len(skin), 'skins', len(rig.data.bones), 'bones')


{'map': do_map, 'car': do_car, 'driver': do_driver}[kind]()
