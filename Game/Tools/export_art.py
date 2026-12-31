"""Exports the Blender art to GLB files plus a layout file that Unreal rebuilds the map from.

Run through Import-Art.ps1, or directly:
  blender -b <file.blend> --python-exit-code 1 -P export_art.py -- <map|car|driver|rider|driver:Name> <output folder> [riding-actions.blend]

Never saves the .blend. Everything is found by collection, name pattern and vertex colour,
so a newer version of the map can be exported without editing this script.
"""
import bpy, sys, os, re, json, math, unicodedata, csv
import numpy as np
from mathutils import Vector

kind, out, *more = sys.argv[sys.argv.index('--') + 1:]
kind, _, who = kind.partition(':')
# For a map: its name, unless it's the coast
out = os.path.join(os.path.abspath(out), 'drivers', who) if who else os.path.join(os.path.abspath(out), f'map-{more[0]}' if kind == 'map' and more else kind)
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
# sim/read-ground.py shares the section from GROUND up to the trunk function.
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
    attr = me.color_attributes.get('Kind') or me.color_attributes['Dye']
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
    for h in np.linspace(0, (.42 if me.name.startswith(('Coconut', 'Palm')) else .2) * co[:, 2].max(), 5):
        near = co[np.abs(co[:, 2] - h) < .35]
        near = near[np.hypot(*(near[:, :2] - np.median(near[:, :2], 0)).T) < .6] if len(near) else near
        if len(near): pts.append([*near[:, :2].mean(0), h])
    if len(pts) < 2:
        foot = co[co[:, 2] < co[:, 2].min() + .3].mean(0); pts = [[*foot[:2], 0], [*foot[:2], 1.6]]
    return dict(a=[float(v) for v in pts[0]], b=[float(v) for v in pts[-1]], r=.24)


NOT_SOLID = re.compile(r'foundation|link_|link |pennant|sail |stake|bend|knots|berth|cache|glint|salvage|float|parasol|wayfinder|foam|falls|spring|star|crab|spray|flag|^link|^foundation', re.I)


def role(coll, name, me):
    c, low = coll[:2], name.lower()
    if c == '01': return 'ground' if 'ground' in low else 'skin'
    if c == '12': return 'tank' if re.search('base|garage|door|frame|pipe|column', low) else 'tank_trim'
    if low.startswith('lock'): return 'gate'
    if c == '02':
        return 'prop' if 'float' in low else 'effect'
    if c == '04': return 'palm'
    if c == '03': return 'solid'
    if c == '05': return 'solid_far' if 'tuff' in low else 'foliage'
    if c == '09': return 'backdrop'
    if low.startswith('drum'): return 'knock'
    return 'prop' if NOT_SOLID.search(name) else 'solid'


def wet(ob):
    """What a piece of painted water turns into. The sea itself, its foam and the birds are made by the game, which moves them."""
    mats = ' '.join(m.name.lower() for m in ob.data.materials if m)
    if 'trigger_radius_m' in ob: return 'geyser'
    if ob.data.name.startswith('Tern'): return 'skip'
    if 'ripples' not in mats and 'ice' not in mats: return None
    z = [(ob.matrix_world @ Vector(c)).z for c in ob.bound_box]
    if 'ripples' in mats: return 'pool' if min(z) > 2 else 'skip'
    return 'falls' if max(z) - min(z) > 6 else 'skip'


def make_falls(ob, name):
    """One clean sheet of falling water through the painted one. UV 0 is metres across and down, UV 1 the same from 0 to 1."""
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    m = np.array(ob.matrix_world); co = co @ m[:3, :3].T + m[:3, 3]
    # Only the long strands count, not the droplets and foam balls around them.
    ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    label = np.arange(len(co))
    while True:
        low = label.copy()
        np.minimum.at(low, ed[:, 0], label[ed[:, 1]]); np.minimum.at(low, ed[:, 1], label[ed[:, 0]]); low = low[low]
        if (low == label).all(): break
        label = low
    top, bot = np.full(len(co), -1e9), np.full(len(co), 1e9)
    np.maximum.at(top, label, co[:, 2]); np.minimum.at(bot, label, co[:, 2])
    p = co[(top - bot)[label] > .5 * (co[:, 2].max() - co[:, 2].min())]
    mid = p.mean(0); hi = p[p[:, 2] > np.percentile(p[:, 2], 90)].mean(0); lo = p[p[:, 2] < np.percentile(p[:, 2], 25)].mean(0)
    face = np.array([lo[0] - hi[0], lo[1] - hi[1], 0]); face /= np.linalg.norm(face)
    across = np.array([-face[1], face[0], 0])
    a, b = (p - mid) @ across, (p - mid) @ face
    order = np.argsort(b); levels = np.linspace(b.min(), b.max(), 34)
    height = np.interp(levels, b[order], np.convolve(np.pad(p[order, 2], 40, 'edge'), np.ones(81) / 81, 'valid'))
    height = np.minimum.accumulate(height); height[-1] = min(height[-1], p[:, 2].min())
    left, right = np.percentile(a, .5) - .35, np.percentile(a, 99.5) + .35
    # Extra rows where it drops steeply, so the sheet stays smooth.
    step = np.concatenate([[0], np.cumsum(np.hypot(np.diff(levels), np.diff(height)))])
    even = np.linspace(0, step[-1], 44); levels, height = np.interp(even, step, levels), np.interp(even, step, height)
    cols, width = 40, right - left
    v, uv0, uv1, f = [], [], [], []
    for r in range(len(even)):
        for c in range(cols + 1):
            s = c / cols
            q = mid + across * (left + width * s) + face * (levels[r] + .45 * math.sin(math.pi * s) * min(even[r] / 3, 1)); q[2] = height[r]
            v.append(q.tolist()); uv0.append((width * s, even[r])); uv1.append((s, even[r] / even[-1]))
    for r in range(len(even) - 1):
        for c in range(cols):
            i = r * (cols + 1) + c; f.append((i, i + 1, i + cols + 2, i + cols + 1))
    out_ = bpy.data.meshes.new(name); out_.from_pydata(v, [], f); out_.update()
    if sum((np.array(q.normal) @ face) for q in out_.polygons) < 0: out_.flip_normals()
    for layer, src in (('UVMap', uv0), ('Part', uv1)):
        lay = out_.uv_layers.new(name=layer)
        for lp in out_.loops: lay.data[lp.index].uv = (src[lp.vertex_index][0], 1 - src[lp.vertex_index][1])
    out_.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    out_.materials.append(bpy.data.materials.new('Falling water'))
    P = lambda b_, z_: [float(x) for x in (*(mid + across * (left + right) / 2 + face * b_)[:2], z_)]
    print('FALLS', name, 'width', round(float(width), 1), 'height', round(float(height[0] - height[-1]), 1))
    return out_, dict(mesh=name, top=P(levels[0], height[0]), foot=P(levels[-1], height[-1]), across=across.tolist(), face=face.tolist(), width=float(width))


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
        if p['role'] != 'solid' or re.search('causeway|pier|deck|ship|arch|grid|kicker|house', p['mesh'], re.I): continue
        me = bpy.data.meshes[byfile[p['mesh']]]; m = np.array(p['matrix'])
        if me.name not in shape: shape[me.name] = np.array([v.co[:] for v in me.vertices])
        w = shape[me.name] @ m[:3, :3].T + m[:3, 3]
        if w[:, 2].max() - land.raw(m[0, 3], m[1, 3]) < least: p['role'] = 'prop'; n += 1
    print('LOW', n, 'solid things are too low to matter')


def face_up(me):
    """Decks and roofs that were built upside down can be driven through, because only the side you see is solid. Turns every
    face round that looks down with nothing of the same piece above it."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    bad = [p for p in me.polygons if p.normal.z < -.25 and not tree.ray_cast(p.center + Vector((0, 0, .004)), (0, 0, 1))[0]]
    for p in bad: p.flip()
    me.update()
    return len(bad)


def lies_in(me, boxes):
    """Which vertices lie in one of these boxes: [middle x, middle y, half width, half depth, height], measured from the tank's marker."""
    p = np.array([v.co[:] for v in me.vertices]) - tank_at()
    return np.any([(abs(p[:, 0] - x) < w) & (abs(p[:, 1] - y) < d) & (p[:, 2] < h) for x, y, w, d, h in boxes], 0) & (p[:, 2] > -.02)


def tank_at():
    return np.array(source.objects['Tank'].matrix_world.translation)


def keep_faces(me, wanted):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not wanted[f.index]], context='FACES'); bm.to_mesh(me); bm.free()


def add_shapes(meshes, places, land):
    """The shapes nobody sees, from map_shapes.json. A name that ends in _Solid stops cars and is never drawn. And a few things of the map
    that stand in front of them, so a closed gap looks closed."""
    import bmesh
    def add(name, points, spots):
        bm = bmesh.new()
        for p in points: bm.verts.new(p)
        bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        meshes[name] = dict(file=name, role='solid', material='')
        places.extend(dict(mesh=name, role='solid', matrix=np.array(m, float).tolist()) for m in spots)
    at = np.eye(4); at[:3, 3] = tank_at(); here = np.eye(4); own = SHAPES.get(more[0] if more else 'Coast', {})
    for k, p in enumerate(SHAPES['tank']['shapes'], 1): add(f'Guide_logs_{k}_Solid', p, [at])
    for k, p in enumerate(own.get('shapes', []), 1): add(f'Guide_{k}_Solid', p, [here])
    e = own.get('eaves')
    if e:  # a block under the roof's edge, so that nobody drives up a slope and gets wedged below it
        add('Guide_eaves_Solid', [(x, y, z) for x in (-e['half'], e['half']) for y in (-e['half'], e['half']) for z in (e['from'], e['to'])],
            [p['matrix'] for p in places if re.search(e['houses'], p['mesh'])])
    for name, spots in own.get('copies', {}).items():
        like = next(p for p in places if p['mesh'] == name)
        for x, y, turn in spots:
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            places.append(dict(mesh=name, role=like['role'], matrix=[[c, -s, 0, x], [s, c, 0, y], [0, 0, 1, float(land.raw(x, y))], [0, 0, 0, 1]]))


SHAPES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'map_shapes.json'), encoding='utf8'))


def place_scenery(level, places):
    """Reviewed changes in metres. Match the original placement as well as the mesh
    so a later edit to the art never moves a different copy or applies a fix twice."""
    moves = {}
    with open(os.path.join(os.path.dirname(__file__), 'round_scenery.csv'), encoding='utf8') as f:
        for row in csv.DictReader(f):
            if row['Level'] == level:
                key = (row['Role'], row['Mesh'], *(float(row[k]) for k in 'XYZ'))
                moves[key] = [float(row['Move' + k]) for k in 'XYZ']
    if not moves: return
    for p in places:
        if p['role'] not in ('plant', 'backdrop', 'prop', 'foliage'): continue
        m = p['matrix']
        offset = moves.pop((p['role'], p['mesh'], *(round(r[3], 3) for r in m[:3])), None)
        if offset:
            for r, delta in zip(m, offset): r[3] += delta
    if moves: print('SCENERY no longer in the same place:', level, list(moves))


def do_map():
    meshes, places, used, report, falls = {}, [], {}, {}, []
    # The tank arrives as dozens of parts sharing one large texture. Two joined pieces are enough to drive around.
    for coll in [c for c in scene.collection.children if c.name[:2] == '12']:
        groups = {}
        for o in coll.all_objects:
            if o.type == 'MESH' and not o.hide_render: groups.setdefault(role(coll.name, o.data.name, o.data), []).append(o)
        ready = {r: [] for r in groups}
        for r, objs in groups.items():
            for o in objs:
                me = o.data.copy(); me.transform(o.matrix_world)
                for uv in me.uv_layers[:1]: uv.name = 'UVMap'
                if r == 'tank' and 'tank_trim' in groups:  # the logs in the garage are only there to be seen. add_shapes puts a hump there
                    low = lies_in(me, SHAPES['tank']['logs']); logs = np.array([all(low[i] for i in p.vertices) for p in me.polygons])
                    if logs.any():
                        only = me.copy(); keep_faces(only, logs); keep_faces(me, ~logs)
                        ready['tank_trim'].append(temp_scene_object('t', only)); print('LOGS', o.name, int(logs.sum()), 'faces only to be seen')
                ready[r].append(temp_scene_object('t', me))
        for r, copies in ready.items():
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
            if slug(o.data.name).startswith(('Cache_', 'Salvage_')): continue  # painted chests that show where loot can land. The game drops real ones there
            me, water = o.data, wet(o)
            if water == 'skip': continue
            if water == 'geyser':
                places.append(dict(mesh='', role='geyser', matrix=[list(r) for r in o.matrix_world], trigger_radius_m=float(o['trigger_radius_m']))); continue
            if water == 'falls':
                me, info = make_falls(o, f'Falls_{len(falls) + 1}'); falls.append(info)
                meshes[me.name] = dict(file=me.name, role='falls', material='')
                places.append(dict(mesh=me.name, role='falls', matrix=np.eye(4).tolist())); continue
            if '_LOD0' in me.name:  # a shared plant, exported once by export_plants.py
                places.append(dict(mesh=me.name.split('_LOD0')[0], role='plant', matrix=[list(r) for r in o.matrix_world])); continue
            if me.name not in meshes:
                s = slug(me.name)
                while s in used: s += '_b'
                used[s] = 1
                r = 'pool' if water == 'pool' else role(coll.name, me.name, me)
                # Newer maps say themselves what stops the car.
                if 'solid' in o and r in ('solid', 'solid_far', 'prop', 'foliage', 'palm'): r = 'solid' if o['solid'] else 'prop' if r in ('solid', 'solid_far') else r
                info = dict(file=s, role=r, material=me.materials[0].name if me.materials and me.materials[0] else '')
                if r == 'palm': info['trunk'] = trunk(me)
                meshes[me.name] = info
            m = o.matrix_world
            places.append(dict(mesh=meshes[me.name]['file'], role=meshes[me.name]['role'], matrix=[list(r) for r in m]))
    tune = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'map_settings.json'), encoding='utf8'))
    ground = next(n for n, i in meshes.items() if i['role'] == 'ground')
    land = Land(bpy.data.meshes[ground])
    if more and more[0] == 'Airport':
        # Each taxiway sign has its own mesh. Keep the lettering level and
        # extend just the bottom rings of its two short legs down the slope.
        for p in places:
            if not re.fullmatch(r'Way_sign_[0-3]_float', p['mesh']): continue
            me = bpy.data.meshes[next(n for n, item in meshes.items() if item['file'] == p['mesh'])]
            m = p['matrix']
            for v in me.vertices:
                if abs(v.co.z) > .001: continue
                x, y = (r[0]*v.co.x + r[1]*v.co.y + r[3] for r in m[:2])
                v.co.z = min(0., land.raw(x, y) - m[2][3] - .025)
            me.update()
    marks = markers()
    low_things_are_scenery(places, meshes, land, tune['lowest_obstacle_m'])
    if '12' in {c.name[:2] for c in scene.collection.children}: add_shapes(meshes, places, land)
    place_scenery(more[0] if more else 'Coast', places)
    # Exporting walks the whole active scene, so work in an empty one.
    bpy.context.window.scene = bpy.data.scenes.new('Export')
    for name, info in meshes.items():
        me = bpy.data.meshes[name]
        if info['role'] in ('ground', 'skin'): report[info['file']] = classify(me)
        if info['role'] == 'solid' and (n := face_up(me)): print('UPSIDE DOWN', name, n, 'faces turned round')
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
        json.dump(dict(meshes=meshes, places=places, shaders=shaders, markers=marks, cameras=cams, suns=suns, ground=report, falls=falls), f)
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
    # The buggy takes its surfboard off the roof for crowd surfing, so that stays a piece of its own.
    board = [o for o in parts if o.name == 'Surfboard']
    for o in board:
        me = o.data.copy(); me.transform(o.matrix_world)
        t = temp_scene_object('Surfboard', me); export([t], 'Surfboard'); bpy.data.objects.remove(t)
    body = [o for o in parts if o not in wheels and o not in calipers and o not in board]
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


def do_everybody(rig, skin, drive, ride):
    """One skeleton, two loops: behind a wheel and on the motorcycle."""
    for a in list(bpy.data.actions):
        if a not in (drive, ride): bpy.data.actions.remove(a)
    drive.name = 'Drive'
    if ride: ride.name = 'Ride'
    rig.animation_data_create()
    for t in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(t)
    for a in filter(None, (ride, drive)):
        a.use_fake_user = True; rig.animation_data.action = a
        if a.slots: rig.animation_data.action_slot = a.slots[0]
    scene.frame_start, scene.frame_end = 1, 49
    export([rig] + skin, 'Driver', export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_skins=True, export_def_bones=False, export_frame_range=True)
    print('DRIVER', who, len(skin), 'skins', len(rig.data.bones), 'bones', [a.name for a in bpy.data.actions])


def do_driver(name='Driver', action='Nitro_Drive'):
    rig = next(o for o in scene.objects if o.type == 'ARMATURE')
    skin = [o for o in scene.objects if o.type == 'MESH' and (o.parent == rig or o.find_armature() == rig)]
    if who:
        ride = next((a for a in bpy.data.actions if a.name.endswith('Ride')), None)
        if not ride:
            # Captain Crumbs learned to ride in the motorcycle's file.
            with bpy.data.libraries.load(os.path.join(os.path.dirname(bpy.data.filepath), '..', '..', 'motorcycle', 'riding-actions.blend')) as (there, here):
                here.actions = [n for n in there.actions if n == who.replace('Captain', '') + '_Ride']
            ride = here.actions[0] if here.actions else None
        return do_everybody(rig, skin, next(a for a in bpy.data.actions if a.name.endswith('Drive')), ride)
    act = bpy.data.actions[action]
    for a in list(bpy.data.actions):
        if a != act: bpy.data.actions.remove(a)
    rig.animation_data_create(); rig.animation_data.action = act
    if act.slots: rig.animation_data.action_slot = act.slots[0]
    scene.frame_start, scene.frame_end = 1, 49
    export([rig] + skin, name, export_animations=True, export_animation_mode='ACTIVE_ACTIONS',
           export_force_sampling=True, export_skins=True, export_def_bones=False, export_frame_range=True)
    print('DRIVER', len(skin), 'skins', len(rig.data.bones), 'bones')


def do_rider():
    """The same driver on the saddle of the motorcycle, with the move from art/motorcycle."""
    with bpy.data.libraries.load(os.path.abspath(sys.argv[-1])) as (src, dst): dst.actions = ['Nana_Ride']
    do_driver('Rider', 'Nana_Ride')


{'map': do_map, 'car': do_car, 'driver': do_driver, 'rider': do_rider}[kind]()
