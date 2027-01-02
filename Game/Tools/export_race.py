"""Exports the private race art (track, rivals, items) for Unreal. Run through Import-Race.ps1, or directly:

  blender -b race-coast.blend --python-exit-code 1 -P export_race.py -- race_SaltRush <ArtCache>
  blender -b dart.blend       --python-exit-code 1 -P export_race.py -- race_rivals <ArtCache>   (then float, tug)
  blender -b items.blend      --python-exit-code 1 -P export_race.py -- race_items <ArtCache>

What a track needs beyond the coast's race is in Tools/races/<Name>.json, if it has one. Never saves a .blend. Shares its helpers with export_art.py.
"""
import os, sys
sys.dont_write_bytecode = True  # the import never changes the art
HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 'export_art.py'), encoding='utf8').read().rsplit("\n{'map': do_map", 1)[0], 'export_art.py', 'exec'))
import glob, importlib.util, math
from mathutils import Matrix, Vector

_own = os.path.join(HERE, 'races', kind[5:] + '.json')
OWN = json.load(open(_own, encoding='utf8')) if os.path.exists(_own) else {}

STEP = 2.0  # metres between the samples of the driving line


# ---------------------------------------------------------------- track
def race_role(coll, name, ob=None):
    c, low = coll[:2], name.lower()
    if OWN:
        if c == '12': return 'far'  # the next map in the distance: only to look at
        if low.endswith('_solid'): return 'solid'
        # Finished pieces say themselves whether they stop a car. Plain ones go by their name.
        if c == '07' and ob and 'solid' in ob: return 'solid' if ob['solid'] else 'prop'
        if c == '07' and re.search(OWN['solid'], low): return 'solid'
    if c == '01': return 'ground'
    if c == '02': return 'road'
    if c == '04': return 'solid'
    if c == '06': return 'pebble' if 'scatter' in low or 'stone' in low else 'foliage'
    if c == '07': return 'solid' if re.match('breakaway|duck derby|boathouse|sunbreak light|redwater|reef runner', low) else 'prop'
    if c == '08': return 'knock' if low.startswith('fly_') else 'prop'
    if c == '09': return 'drop'
    return 'prop'


def paint_surfaces(me):
    """Splits the terrain into grass and loose sand. Both are slower than the packed road, so the road is the fast way."""
    n = len(me.vertices)
    attr = me.color_attributes.get('Kind') or me.color_attributes['Dye']  # finished ground keeps its plain colours in Kind
    col = np.empty(len(attr.data) * 4, np.float32); attr.data.foreach_get('color', col); col = col.reshape(-1, 4)[:, :3]
    f = len(me.polygons)
    start = np.empty(f, np.int32); me.polygons.foreach_get('loop_start', start)
    loops = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', loops)
    c = col[loops[np.stack([start, start + 1, start + 2], 1)]].mean(1)
    grass = c[:, 1] > c[:, 0] * .95
    mat = me.materials[0]; me.materials.clear()
    for nm in ('Grass', 'Sand'):
        m = mat.copy(); m.name = 'Ground_' + nm; me.materials.append(m)
    me.polygons.foreach_set('material_index', np.where(grass, 0, 1).astype(np.int32)); me.update()
    return dict(grass=int(grass.sum()), sand=int((~grass).sum()))


def finish():
    """Puts the finished pieces of the track in place of the plain shapes, with the art's own scripts. Only in memory."""
    for i, script in enumerate(OWN.get('pieces', [])):
        path = os.path.join(os.path.dirname(bpy.data.filepath), *script.split('/'))
        spec = importlib.util.spec_from_file_location(f'pieces_{i}', path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        m.place(); print('PIECES', script)
    bpy.context.view_layer.update()


def lighter(wanted):
    """The versions for far away that were made by hand: name of the piece -> meshes, from near to far. They are called X_LOD1 to X_LOD3 or X • far."""
    found = {}
    for pattern in OWN.get('lighter', []):
        for file in sorted(glob.glob(os.path.join(os.path.dirname(bpy.data.filepath), *pattern.split('/')))):
            with bpy.data.libraries.load(file) as (have, want):
                names = [(n, re.fullmatch(r'(.+?)(?:_LOD([1-9])| • far)', n)) for n in have.meshes]
                names = [(n, m) for n, m in names if m and m[1] in wanted]; want.meshes = [n for n, _ in names]
            for (_, m), me in zip(names, want.meshes): found.setdefault(m[1], []).append((int(m[2] or 1), me))
    return {n: [me for _, me in sorted(v, key=lambda k: k[0])] for n, v in found.items()}


def keep_falls(ob, name):
    """Falling water that is made for the game already keeps its shape. It brings UV 0 in metres across and down and UV 1 from 0 to 1,
    or Flow: around the stream and down it, 4 metres to 1."""
    me = ob.data.copy(); me.name = name; me.transform(ob.matrix_world); round_ = 'Flow' in me.uv_layers
    n = len(me.loops); uv = np.empty(n * 2, np.float32); me.uv_layers['Flow' if round_ else 'UVMap'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).astype(float)
    if round_:  # a stream has no sides where the water could end
        uv = uv * 4; down = uv[:, 1] - uv[:, 1].min(); part = np.stack([np.full(n, .5), 1 - down / down.max()], 1); uv = np.stack([uv[:, 0], 1 - down], 1)
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        for layer, v in (('UVMap', uv), ('Part', part)): me.uv_layers.new(name=layer).data.foreach_set('uv', v.astype(np.float32).ravel())
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(float)
    hi, lo = (co[pick].mean(0) for pick in (co[:, 2] >= np.percentile(co[:, 2], 90), co[:, 2] <= np.percentile(co[:, 2], 10)))
    face = np.array([lo[0] - hi[0], lo[1] - hi[1], 0]); face /= np.linalg.norm(face); across = np.array([-face[1], face[0], 0])
    print('FALLS', name, 'kept as it is')
    return me, dict(mesh=name, top=hi.tolist(), foot=lo.tolist(), across=across.tolist(), face=face.tolist(), width=float(np.ptp(uv[:, 0])), round=round_)


def stream(ob, falls):
    """Which way a river runs: along its length, away from the closest waterfall."""
    p = np.array([ob.matrix_world @ v.co for v in ob.data.vertices])[:, :2]; mid = (p.min(0) + p.max(0)) / 2
    way = np.linalg.svd(p - p.mean(0), full_matrices=False)[2][0]
    near = min((np.array(f['foot'][:2]) for f in falls), key=lambda f: np.linalg.norm(f - mid), default=mid)
    return (way * (1 if (mid - near) @ way >= 0 else -1)).tolist()


def tiles(me, size):
    """Cuts a big painted landscape into squares. One huge mesh takes gigabytes to import, and the game would always draw and test all of it."""
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    no = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
    me.calc_loop_triangles(); n = len(me.loop_triangles)
    tri = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
    corner = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', corner)
    whole = np.empty(n, np.int32); me.loop_triangles.foreach_get('polygon_index', whole)
    look = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', look); look = look[whole]
    dye = me.color_attributes['Dye']; col = np.empty(len(dye.data) * 4, np.float32); dye.data.foreach_get('color', col); col = col.reshape(-1, 4)
    col = col[tri.ravel() if dye.domain == 'POINT' else corner]
    col = col.reshape(-1, 3, 4)
    at = np.floor(co[tri].mean(1)[:, :2] / size).astype(int); out = []
    for n, key in enumerate(sorted({tuple(k) for k in at.tolist()})):
        pick = np.flatnonzero((at == key).all(1)); used, new = np.unique(tri[pick], return_inverse=True)
        t = bpy.data.meshes.new(f'{me.name} {n:02d}')
        t.from_pydata(co[used].tolist(), [], new.reshape(-1, 3).tolist())
        for m in me.materials: t.materials.append(m)
        t.polygons.foreach_set('material_index', look[pick]); t.polygons.foreach_set('use_smooth', np.ones(len(pick), bool))
        a = t.color_attributes.new('Dye', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color', col[pick].ravel())
        t.update(); t.normals_split_custom_set_from_vertices(no[used].tolist())  # no seams in the light between squares
        out.append(t)
    return out


def ribbon(name, rows, slot, verts, faces, slots):
    """Adds a strip of quads. rows: list of lists of points running left to right."""
    base, w = len(verts), len(rows[0])
    for r in rows: verts.extend(tuple(float(v) for v in p) for p in r)
    for j in range(len(rows) - 1):
        for i in range(w - 1):
            a = base + j * w + i
            faces.append((a, a + 1, a + 1 + w, a + w)); slots.append(slot)


def do_track():
    sys.path.insert(0, os.path.join(os.path.dirname(bpy.data.filepath), 'source'))
    import route as R
    finish()
    rivers = []
    meshes, places, used, falls, report = {}, [], {}, [], {}
    for coll in scene.collection.children:
        if coll.name[:2] in ('10', '11', '13'): continue
        for o in coll.all_objects:
            if o.type != 'MESH' or (o.hide_render and not o.data.name.endswith('_Solid')): continue
            me, water = o.data, wet(o)
            if OWN.get('rivers') and coll.name[:2] in ('03', '12'):
                if water == 'pool':
                    s = slug(me.name); meshes[me.name] = dict(file=s, role='pool', material=''); rivers.append((me.name, o))
                    places.append(dict(mesh=s, role='pool', name=o.name, matrix=[list(r) for r in o.matrix_world])); continue
                if 'Flow' in me.uv_layers or 'Part' in me.uv_layers:
                    me, info = keep_falls(o, f'Race_falls_{len(falls) + 1}'); falls.append(info)
                    meshes[me.name] = dict(file=me.name, role='falls', material='')
                    places.append(dict(mesh=me.name, role='falls', name=me.name, matrix=np.eye(4).tolist())); continue
            # The game makes its own sea, foam, birds and item boxes.
            if water == 'skip' or me.name.startswith('Box') or (coll.name[:2] == '12' and not OWN.get('distance')) or (coll.name[:2] == '03' and 'curtain' not in me.name and not (OWN.get('rivers') and water is None)): continue
            if water == 'falls' or (coll.name[:2] == '03' and water):
                me, info = make_falls(o, f'Race_falls_{len(falls) + 1}'); falls.append(info)
                meshes[me.name] = dict(file=me.name, role='falls', material='')
                places.append(dict(mesh=me.name, role='falls', name=me.name, matrix=np.eye(4).tolist())); continue
            if '_LOD0' in me.name:  # a shared plant, exported once by export_plants.py
                places.append(dict(mesh=me.name.split('_LOD0')[0], role='plant', name=o.name, matrix=[list(r) for r in o.matrix_world])); continue
            if coll.name[:2] == '01':
                report[slug(me.name)] = paint_surfaces(me)
                for t in tiles(me, 1000 if OWN.get('far_ground') and re.search(OWN['far_ground'], me.name) else 200):  # land you never reach comes in bigger pieces
                    meshes[t.name] = dict(file=slug(t.name), role='ground', material=t.materials[0].name)
                    places.append(dict(mesh=slug(t.name), role='ground', name=t.name, matrix=[list(r) for r in o.matrix_world]))
                continue
            if me.name not in meshes:
                s = slug(me.name)
                while s in used: s += '_b'
                used[s] = 1
                meshes[me.name] = dict(file=s, role=race_role(coll.name, me.name, o), material=me.materials[0].name if me.materials and me.materials[0] else '')
            places.append(dict(mesh=meshes[me.name]['file'], role=meshes[me.name]['role'], name=o.name, matrix=[list(r) for r in o.matrix_world]))

    # ---- One smooth driving surface under the planks and tyre marks, so nothing small can trip a wheel.
    verts, faces, slots = [], [], []
    lanes = []
    # A shortcut can end in a jump before it's back at the road. From there on its points lie on the ground, and nothing gets built.
    ends = [float(R.cut_end(i)) if hasattr(R, 'cut_end') else float(R.cutlen(i)) for i in range(len(R.cuts))]
    for i in range(len(R.cuts)):
        x0, y0, t0 = (float(v) for v in R.line(R.cuts[i][0])); lanes.append((x0, y0, t0, float(R.cutlen(i))))
    slip = bool(getattr(R, 'DIP', 0))  # this course's shortcuts leave the road like slip roads, see its route.py
    def under_piers(x, y, z):
        """The road's shoulder dips below a shortcut's planks where the two run side by side."""
        for i, (x0, y0, t0, d) in enumerate(lanes):
            l = (x - x0) * math.cos(t0) + (y - y0) * math.sin(t0); v = (x - x0) * math.sin(t0) - (y - y0) * math.cos(t0)
            # Next to the planks it rises gently instead of standing there like a kerb.
            if -2 < l < (d + 2 if ends[i] == d else ends[i]):
                w = float(R.shortcut_width(i, l)); lc = min(max(l, 0), d)
                # A slip road leans across, so what counts is its height right here, not along its middle.
                top = float(R.deck(i, lc, max(-w, min(w, v)), 0.)) if slip else float(R.short(i, lc)[2])
                z = min(z, top - .14 + .22 * max(abs(v) - w - .6, 0))
        return z
    # On such a course the planks come up from under the road beyond its kerb, so the whole road stays as it is.
    keep = (lambda a: float(R.racing(a)) + 1.) if slip else (lambda a: 8.)
    def across(a, us, wood=None):
        x, y, t = R.line(a)
        out = []
        for u in us:
            px, py = x + math.sin(t) * u, y - math.cos(t) * u
            z = float(R.ramp_z(wood, a, u) if wood is not None else R.surface(a, u))
            out.append((px, py, z if abs(u) < keep(a) else under_piers(px, py, z)))
        return out
    edges = [-37] + [v for p, _, _, _, gap in R.jumps for v in (p - 20, p + gap)] + [float(R.L) + 30]
    for a0, a1 in zip(edges[::2], edges[1::2]):
        # Two metres past the shoulder it meets the ground, which is level with the road there.
        ribbon('sand', [across(a, np.linspace(-1, 1, 27) * (float(R.shoulder(a)) + 2)) for a in np.linspace(a0, a1, math.ceil(a1 - a0) + 1)], 0, verts, faces, slots)
    for j, (p, *_) in enumerate(R.jumps):
        for us, slot in ((np.linspace(-15, 15, 13), 1), (np.linspace(-27, -15, 6), 0), (np.linspace(15, 27, 6), 0)):
            ribbon('deck', [across(a, us, j) for a in np.linspace(p - 20, p, 41)], slot, verts, faces, slots)
    CUT = getattr(R, 'CUT_GROUND', 'Wood')  # shortcuts are piers, unless the course says what else they are made of
    cuts = []
    for i in range(len(R.cuts)):
        d = R.cutlen(i); half = lambda l: float(R.shortcut_width(i, l))
        rows = [[(p[0], p[1], p[2]) for p in (R.short(i, l, u) for u in np.linspace(-half(l), half(l), 7))] for l in np.linspace(0, ends[i], 187)]
        lip = lambda l, at: [(p[0], p[1], p[2] - .3) for p in (R.short(i, l, u) for u in np.linspace(-half(at), half(at), 7))]
        ribbon('pier', [lip(-1.5, 0)] + rows + ([lip(d + 1.5, d)] if ends[i] == d else []), 1 if CUT == 'Wood' else 2, verts, faces, slots)
        ls = np.arange(0, d + .01, STEP)
        cuts.append(dict(start=float(R.cuts[i][0]), end=float(R.cuts[i][1]), length=float(d),
                         points=[[float(v) for v in R.short(i, l)] for l in ls], half=[half(l) for l in ls]))
    me = bpy.data.meshes.new('Track_solid'); me.from_pydata([tuple(float(c) for c in v) for v in verts], [], faces); me.update()
    for nm in ('Solid_Dirt', 'Solid_Wood') + (('Solid_' + CUT,) if CUT != 'Wood' else ()): me.materials.append(bpy.data.materials.new(nm))
    me.polygons.foreach_set('material_index', np.array(slots, np.int32)); me.update()
    meshes[me.name] = dict(file='Track_solid', role='track_solid', material='Solid_Dirt')
    places.append(dict(mesh='Track_solid', role='track_solid', name='Track_solid', matrix=np.eye(4).tolist()))

    # ---- The release plate that drops a bridge: one painted sign lying on the road.
    if 1:
        v, f, c = [], [], []
        def slab(poly, z0, z1, color):
            b = len(v); n = len(poly)
            v.extend((x, y, z0) for x, y in poly); v.extend((x, y, z1) for x, y in poly)
            for face in [tuple(b + n + i for i in range(n))] + [(b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i) for i in range(n)]:
                f.append(face); c.append(color)
        box = lambda w, h, x=0, y=0: [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]
        dia = lambda r: [(0, -r), (r, 0), (0, r), (-r, 0)]
        navy, mustard, red, cream = '0E1B28', 'FDB92A', 'F24A22', 'FBF0D0'
        slab(box(1.9, 1.9), -.05, .05, navy)
        for k in range(8):  # hazard stripes round the edge
            t = -1.55 + k * .443
            for s in (-1, 1): slab(box(.13, .16, t, s * 1.68), .05, .07, mustard); slab(box(.16, .13, s * 1.68, t), .05, .07, mustard)
        slab(dia(1.42), .05, .10, cream); slab(dia(1.24), .10, .14, red)
        slab(box(.13, .36, 0, .22), .14, .17, cream); slab(box(.13, .12, 0, -.44), .14, .17, cream)
        pm = bpy.data.meshes.new('Release_plate'); pm.from_pydata(v, [], f); pm.update()
        attr = pm.color_attributes.new('Dye', 'BYTE_COLOR', 'CORNER')
        for poly, h in zip(pm.polygons, c):
            rgb = [((int(h[i:i + 2], 16) / 255) + .055) / 1.055 for i in (0, 2, 4)]
            for li in poly.loop_indices: attr.data[li].color = (*[x ** 2.4 for x in rgb], 1)
        enamel = next(m for m in bpy.data.materials if m.name.startswith('Marine enamel'))
        pm.materials.append(enamel)
        meshes[pm.name] = dict(file='Release_plate', role='plate', material=enamel.name)

    for name, o in rivers: meshes[name]['stream'] = stream(o, falls)
    far_away = []
    if OWN:
        size = {}
        for coll in scene.collection.children:
            for o in coll.all_objects:
                if o.type == 'MESH': size[o.data.name] = max(size.get(o.data.name, 0), *o.dimensions)
        for name, info in meshes.items():
            if info['role'] not in ('prop', 'knock', 'far'): continue
            small = size.get(name, 99) < OWN['small_m']
            if small or info['role'] == 'far' or re.search(OWN['no_shadow'], name): info['shadow'] = False
            if small: info['seen_m'] = OWN['small_seen_m']
        for name, versions in lighter({n for n, i in meshes.items() if i['role'] in ('prop', 'solid', 'road', 'drop', 'knock')}).items():
            for k, me in enumerate(versions, 1):
                for i, m in enumerate(me.materials):  # they bring copies of the same paint
                    base = re.sub(r'\.\d{3}$', '', m.name)
                    if base in bpy.data.materials: me.materials[i] = bpy.data.materials[base]
                file = f"{meshes[name]['file']}_LOD{k}"; meshes[name].setdefault('lods', []).append(file); far_away.append((file, me))
    bpy.context.window.scene = bpy.data.scenes.new('Export')
    def write(file, me):
        t = temp_scene_object(file, me)
        painted = 'Dye' in me.color_attributes
        if painted:
            me.color_attributes.active_color = me.color_attributes['Dye']
            me.color_attributes.render_color_index = me.color_attributes.find('Dye')
        (bare if re.match(r'(Kip|Riptide).*00[23]$', file) else export)([t], file, export_vertex_color='ACTIVE' if painted else 'NONE', export_all_vertex_colors=False)
        bpy.data.objects.remove(t)
        return painted
    for name, info in meshes.items():
        me = bpy.data.meshes[name]
        if info['role'] == 'solid' and not OWN and (n := face_up(me)): print('UPSIDE DOWN', name, n, 'faces turned round')
        info['painted'] = write(info['file'], me)
    for file, me in far_away: write(file, me)
    shaders = {}
    for m in {m for n in meshes for m in bpy.data.meshes[n].materials if m}:
        if not m.node_tree or not any(n.type == 'VERTEX_COLOR' for n in m.node_tree.nodes): continue
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        noise = [n for n in m.node_tree.nodes if n.type == 'TEX_NOISE']; bump = [n for n in m.node_tree.nodes if n.type == 'BUMP']
        shaders[m.name] = dict(rough=b.inputs['Roughness'].default_value, glow=b.inputs['Emission Strength'].default_value,
                               freq=noise[0].inputs['Scale'].default_value if noise else 0, bump=bump[0].inputs['Distance'].default_value if bump else 0)
    marks = {}
    for coll in source.collection.children:
        if coll.name[:2] != '10': continue
        for o in coll.all_objects:
            marks[o.name] = dict(matrix=[list(r) for r in o.matrix_world], props={k: v for k, v in o.items() if isinstance(v, (int, float, str))})
    suns = [dict(matrix=[list(r) for r in o.matrix_world], energy=o.data.energy, color=list(o.data.color)) for o in source.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
    st = np.arange(-46, R.L + 60, STEP)
    x, y, t = R.line(st)
    route = dict(step=STEP, first=float(st[0]), length=float(R.L), lap=float(getattr(R, 'LAP', 0)), lap_from=float(getattr(R, 'LAP0', 0)), points=np.stack([x, y, R.grade(st)], 1).tolist(), heading=t.tolist(),
                 half=R.racing(st).tolist(), shoulder=R.shoulder(st).tolist(), bank=np.asarray(R.bank(st)).tolist(), cuts=cuts,
                 jumps=[dict(lip=float(p), gap=float(g)) for p, _, _, _, g in R.jumps], bridges=[float(m['props']['station_m']) for n, m in sorted(marks.items()) if n.startswith('Pivot')],
                 crests=[float(c[0]) for c in getattr(R, 'crests', [])])
    with open(os.path.join(out, 'layout.json'), 'w') as f:
        json.dump(dict(meshes=meshes, places=places, shaders=shaders, markers=marks, suns=suns, route=route, ground=report, falls=falls), f)
    print('RACE', len(meshes), 'meshes', len(places), 'placements', report)
    sys.path.append(HERE); import fork_planks; fork_planks.main(out)


def name_paints(path, names):
    """Blender leaves out the names along with the textures. Unreal needs them, or it melts all parts of a piece into one.
    names: the paints in the order of the parts, or a single one for everything."""
    import struct
    raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20 + n]); rest = raw[20 + n:]
    parts = [q for m in doc['meshes'] for q in m['primitives']]
    if len(names) not in (1, len(parts)): raise RuntimeError(f'{path}: {len(parts)} parts, but {len(names)} paints')
    doc['materials'] = [dict(name=x) for x in names]
    for i, q in enumerate(parts): q['material'] = i if len(names) > 1 else 0
    text = json.dumps(doc, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4)
    open(path, 'wb').write(raw[:8] + struct.pack('<I', 20 + len(text) + len(rest)) + struct.pack('<I', len(text)) + raw[16:20] + text + rest)


def bare(objs, name, **kw):
    """Exports without textures, for pieces that share the paint of another one."""
    export(objs, name, export_materials='PLACEHOLDER', **kw)
    used = []
    for o in objs:
        if o.type == 'MESH': used += [o.data.materials[i].name for i in sorted({q.material_index for q in o.data.polygons})]
    name_paints(os.path.join(out, name + '.glb'), used[:1] if len(set(used)) == 1 else used)


# ---------------------------------------------------------------- rivals
def joined(objs, name, base):
    """Copies meshes into one, in the space of `base`."""
    copies = []
    for o in objs:
        me = o.data.copy(); me.transform(base.inverted() @ o.matrix_world)
        for uv in me.uv_layers[:1]: uv.name = 'UVMap'
        copies.append(temp_scene_object(name, me))
    if len(copies) > 1:
        with bpy.context.temp_override(active_object=copies[0], object=copies[0], selected_editable_objects=copies, selected_objects=copies):
            bpy.ops.object.join()
    copies[0].name = name
    return copies[0]


def under(o):
    for c in o.children:
        yield c
        yield from under(c)


def do_rivals():
    path = os.path.join(out, os.path.splitext(os.path.basename(bpy.data.filepath))[0] + '.json')
    info = {}
    for grid in [o for o in scene.objects if o.type == 'EMPTY' and 'Grid' in o.name]:
        slot = re.split('[^A-Za-z]', grid.name)[0]
        grid.location = (0, 0, 0); grid.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        rig = next(o for o in under(grid) if o.type == 'ARMATURE')
        ride = [o for o in under(grid) if o.type == 'MESH' and o.find_armature() is None and o.parent != rig]
        wheels = [o for o in ride if 'Wheel' in o.name]
        spin = [o for o in ride if 'Propeller' in o.name]
        body = [o for o in ride if o not in wheels and o not in spin]
        e = dict(wheels=[], prop=None)
        t = joined(body, slot + '_Body', Matrix()); export([t], t.name)
        lo, hi = np.array(t.bound_box).min(0), np.array(t.bound_box).max(0); e['bounds'] = [lo.tolist(), hi.tolist()]
        bpy.data.objects.remove(t)
        for i, w in enumerate(sorted(wheels, key=lambda o: (o.matrix_world.translation.y, o.matrix_world.translation.x))):
            at = Matrix.Translation(w.matrix_world.translation)
            t = joined([w], f'{slot}_Wheel{i}', at); bare([t], t.name)  # the body brings the paint
            e['wheels'].append(dict(pos=list(w.matrix_world.translation), radius=float(max(t.dimensions.y, t.dimensions.z) / 2)))
            bpy.data.objects.remove(t)
        if spin:
            at = Matrix.Translation(spin[0].matrix_world.translation)
            t = joined(spin, slot + '_Prop', at); bare([t], t.name); e['prop'] = list(spin[0].matrix_world.translation)
            bpy.data.objects.remove(t)
        skin = [o for o in scene.objects if o.type == 'MESH' and o.find_armature() == rig]
        ad = rig.animation_data; ad.action = None
        for tr in ad.nla_tracks:
            tr.mute = False
            tr.name = 'Wipeout' if 'Wipeout' in tr.name else 'Ride'
            for s in tr.strips: s.name = tr.name
        rig.name = slot + '_Rig'
        world = rig.matrix_world.copy(); rig.parent = None; rig.matrix_world = world
        bare([rig] + skin, slot + '_Rider', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_def_bones=False)
        e['bones'] = [b.name for b in rig.data.bones]
        info[slot] = e
        print('RIVAL', slot, len(body), 'body parts', len(wheels), 'wheels', len(spin), 'propellers', [s.name for s in skin], e['bones'])
    json.dump(info, open(path, 'w'), indent=1)


# ---------------------------------------------------------------- items
def do_items():
    for m in bpy.data.objects:
        if m.animation_data:
            for tr in m.animation_data.nla_tracks: tr.mute = True
            if m.type != 'ARMATURE': m.animation_data_clear()
    bpy.context.view_layer.update()
    at = lambda n: Matrix.Translation(bpy.data.objects[n].matrix_world.translation)
    for file, names, base in (('ItemBox_Frame', ['ItemBox_Frame'], 'ItemBox_Spin'), ('ItemBox_Panels', ['ItemBox_Panels'], 'ItemBox_Spin'),
                              ('ItemBox_Question', ['ItemBox_Question'], 'ItemBox_Question'), ('ItemBox_Corner', ['ItemBox_Corner'], 'ItemBox_Corner'),
                              ('WaterBalloon', ['WaterBalloon_Mesh'], 'WaterBalloon_Mesh'), ('WaterBalloon_Scrap', ['WaterBalloon_Scrap'], 'WaterBalloon_Scrap'),
                              ('BananaBoard', ['BananaBoard_Deck', 'BananaBoard_Wheels_Front', 'BananaBoard_Wheels_Rear'], 'BananaBoard'),
                              ('MiniWave', ['MiniWave_Mesh'], 'MiniWave')):
        objs = [bpy.data.objects[n] for n in names]
        for o in objs: o.scale = (1, 1, 1); o.rotation_euler = (0, 0, 0)
        if file.startswith('ItemBox_'): bpy.data.objects['ItemBox_Spin'].rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        t = joined(objs, file, at(base)); (export if file in ('ItemBox_Frame', 'ItemBox_Panels', 'ItemBox_Question', 'MiniWave') else bare)([t], file); print('ITEM', file, [round(v, 2) for v in t.dimensions], [m.name for m in t.data.materials])
        bpy.data.objects.remove(t)
    rig = bpy.data.objects['Seagull']
    skin = [o for o in scene.objects if o.type == 'MESH' and o.find_armature() == rig]
    for tr in rig.animation_data.nla_tracks: tr.mute = False
    rig.animation_data.action = None
    rig.parent = None; rig.matrix_world = Matrix()
    bpy.context.view_layer.update()
    bare([rig] + skin, 'Seagull', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_def_bones=False)
    print('ITEM Seagull', [s.name for s in skin], [t.name for t in rig.animation_data.nla_tracks])


{'race_rivals': do_rivals, 'race_items': do_items}.get(kind, do_track)()  # anything else is a track: race_<Name>
