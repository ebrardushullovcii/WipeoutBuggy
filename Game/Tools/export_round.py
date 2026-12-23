"""Exports the towers, the water tank and the items for a round. Every piece keeps its own pivot, so it can turn, slide or be swapped.

  blender -b <file.blend> --python-exit-code 1 -P export_round.py -- <tower:WaterCannon|tower:Freezer|tower:GiantFan|tower:LightningTower|tower:RampTower|tower:Decoy|tower:MaxVolume|tower:ShirtCannon|tower:Bank|tower:HermitCrab|tower:Signpost|tank|weapons|items|snowman> <output folder>

Pieces share their textures: each GLB holds only shapes, and pieces.json says which material is which. Never saves the .blend.
"""
import bpy, json, os, re, sys, unicodedata
from mathutils import Matrix

kind, out = sys.argv[sys.argv.index('--') + 1:][:2]
name = kind.replace('tower:', '')
out = os.path.join(os.path.abspath(out), 'round', name)
os.makedirs(out, exist_ok=True)


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_') or 'Piece'


def local(o):
    """Place relative to its parent. Hidden objects have no up-to-date world matrix, so it is worked out here."""
    return (o.matrix_parent_inverse if o.parent else Matrix()) @ o.matrix_basis


def world(o, root=None):
    m = local(o)
    while o.parent and o.parent != root: o = o.parent; m = local(o) @ m
    return m


def place(m):
    """Blender to Unreal: mirror Y, metres to centimetres."""
    c = Matrix.Diagonal((1, -1, 1, 1)); m = c @ m @ c
    loc, rot, size = m.decompose()
    return dict(pivot=[round(v * 100, 3) for v in loc], rest=[round(v, 6) for v in (rot.x, rot.y, rot.z, rot.w)], scale=[round(v, 5) for v in size])


materials, images = {}, {}
for m in bpy.data.materials: m.name = slug(m.name)  # Unreal drops names with special characters


def note(mat):
    """What Unreal needs to rebuild a material: textures, colour, shine and glow."""
    if mat.name in materials: return
    tree = mat.node_tree; bsdf = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    def source(pin):
        seen, todo = set(), [l.from_node for l in bsdf.inputs[pin].links]
        while todo:
            n = todo.pop()
            if n in seen: continue
            seen.add(n)
            if n.type == 'TEX_IMAGE' and n.image: return n.image
            todo += [l.from_node for i in n.inputs for l in i.links]
    d = dict(color=list(bsdf.inputs['Base Color'].default_value), rough=bsdf.inputs['Roughness'].default_value, metal=bsdf.inputs['Metallic'].default_value,
             glow=bsdf.inputs['Emission Strength'].default_value, glow_color=list(bsdf.inputs['Emission Color'].default_value), alpha=bsdf.inputs['Alpha'].default_value)
    for key, pin in (('base', 'Base Color'), ('orm', 'Roughness'), ('glow_map', 'Emission Color')):
        img = source(pin)
        if not img: continue
        file = slug(os.path.splitext(img.name)[0]); d[key] = file
        if file not in images:
            images[file] = 1
            path = os.path.join(out, file + '.png')
            if img.packed_file: open(path, 'wb').write(img.packed_file.data)
            else: img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    if source('Alpha'): d['alpha_map'] = True
    materials[mat.name] = d


def write(file, objs, root=None):
    """One GLB from one or more objects, in the space of the first one's pivot or of a common parent."""
    copies = []
    for o in objs:
        me = o.data.copy()
        if root is not None: me.transform(world(o, root))
        for m in me.materials: note(m)
        c = bpy.data.objects.new(file, me); stage.collection.objects.link(c); copies.append(c)
    bpy.context.view_layer.update()
    for c in copies: c.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1: bpy.ops.object.join()
    c = bpy.context.view_layer.objects.active
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, file + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                              export_animations=False, export_normals=True, export_materials='EXPORT', export_image_format='NONE', export_skins=False, export_morph=False, use_active_scene=True)
    bpy.data.objects.remove(c)


def write_flat(file, o, m):
    """One GLB in the space of the whole tower."""
    keep, o.data = o.data, o.data.copy(); o.data.transform(m); write(file, [o]); o.data = keep


source = bpy.context.scene
objects = list(source.objects)
stage = bpy.data.scenes.new('Export')
bpy.context.window.scene = stage
pieces = []


def when():
    """For towers whose art comes with its own table: the tiers at which each part shows, as pairs like '30' for path A at 3 and path B at 0."""
    folder = os.path.dirname(bpy.data.filepath); legal = [(a, b) for a in range(7) for b in range(7) if min(a, b) <= 2]; out = {}
    table, rules = os.path.join(folder, 'parts.json'), os.path.join(folder, 'source', 'tiers.py')
    if name == 'GiantFan':
        t = json.load(open(table, encoding='utf8'))
        for a, b in legal:
            on = set(t['core'])
            for key in [f'H{i}' for i in range(1, a + 1)] + [f'T{i}' for i in range(1, b + 1)]: on |= set(t['tiers'][key]['show']); on -= set(t['tiers'][key]['hide'])
            for n in on: out.setdefault(n, []).append(f'{a}{b}')
    if name == 'LightningTower':
        found = {}; exec(compile(open(rules, encoding='utf8').read(), rules, 'exec'), found)
        for a, b in legal:
            for n in found['visible'](a, b): out.setdefault(n, []).append(f'{a}{b}')
    if name in ('RampTower', 'LifeguardPost', 'UrchinNursery', 'MaxVolume', 'HermitCrab', 'Signpost'):
        t = json.load(open(table, encoding='utf8')); out = {n: [] for n in [*t['parts'], *(t['extras'] if name == 'MaxVolume' else ())]}  # his cassette, sweatband and drop of sweat come along as loose pieces
        for mix, on in t['visible'].items():
            for n in on: out[n].append(mix.replace(',', ''))
        if name == 'HermitCrab':
            for n in ('HC_Root', 'HC_Frame', 'HC_House'): out[n] = [mix.replace(',', '') for mix in t['visible']]  # joints without a shape, always there
    if name in ('Decoy', 'Whirlpool', 'ShirtCannon', 'Bank'): out = json.load(open(table, encoding='utf8'))['when']
    if name == 'Bank': out = {n: on for n, on in out.items() if not n.startswith('X_')}  # her sack, coupon and contract and Mr. Please come with the weapons
    if name == 'Lighthouse':
        t = json.load(open(table, encoding='utf8')); out = {n: [] for n in t['extra']}
        for a, b in legal:
            on = set(t['base'] + t['pivots'])
            for key in [f'S{i}' for i in range(1, a + 1)] + [f'L{i}' for i in range(1, b + 1)]: on |= set(t['tiers'][key]['show']); on -= set(t['tiers'][key]['hide'])
            for n in on: out.setdefault(n, []).append(f'{a}{b}')
    return out


def lighter():
    """The same parts with fewer triangles, as {part: [first, second]}. Either in the same file with _LOD1 at the end, or in files of their own."""
    out = {}
    for k in (1, 2):
        file = bpy.data.filepath[:-6] + f'-lod{k}.blend'
        if os.path.exists(file):
            with bpy.data.libraries.load(file) as (have, want): want.objects = [n for n in have.objects if n in shows]; names = list(want.objects)
            found = dict(zip(names, want.objects))
        else: found = {o.name[:-5]: o for o in objects if o.name.endswith(f'_LOD{k}')}
        for n, o in found.items():
            if not o or o.type != 'MESH': continue
            for i, m in enumerate(o.data.materials): o.data.materials[i] = bpy.data.materials[slug(re.sub(r'\.\d+$', '', m.name))]  # a second file brings copies along
            out.setdefault(n, []).append(o)
    return out


shows = when(); places = {}
if name == 'Bank':  # all of Clamantha moves and shrinks when the building below her grows: how far, in centimetres, and her size at each pair of tiers
    t = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'parts.json'), encoding='utf8'))['place']
    places['CL_Head'] = {mix: [round(v['move'][0] * 100, 2), round(-v['move'][1] * 100, 2), round(v['move'][2] * 100, 2), v['size']] for mix, v in t.items()}
if name == 'HermitCrab':  # Sublet's chimney and shutter sit somewhere else on each house: where in the house, in centimetres, and their size
    t = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'parts.json'), encoding='utf8'))
    for mix, house in t['house'].items():
        for part, v in t['places'][house].items(): places.setdefault(part, {})[mix.replace(',', '')] = [round(v['position'][0] * 100, 2), round(-v['position'][1] * 100, 2), round(v['position'][2] * 100, 2), *v['scale']]
SPIN = {  # axis and degrees per second, from the moving parts tables of the two towers
    'GF_T6_Carousel': 'Z40', 'GF_H6_Hurricane': 'Z30', 'GF_H6_Debris': 'Z46', 'GF_T4_Blower_L': 'X500', 'GF_T4_Blower_R': 'X500', 'GF_Rotor': 'Y620', 'GF_H2_Rotor': 'Y800', 'GF_H3_RotorFront': 'Y820', 'GF_H3_RotorBack': 'Y-820',
    'GF_H3_Updraft_L': 'Z240', 'GF_H3_Updraft_R': 'Z-240', 'GF_H4_Tornado': 'Z420', 'GF_H5_Tornado_L': 'Z420', 'GF_H5_Tornado_R': 'Z-420', 'GF_H6_RotorFront': 'Y900', 'GF_T5_Pinwheel_1': 'Y200', 'GF_T5_Pinwheel_2': 'Y200', 'GF_T5_Pinwheel_3': 'Y200', 'GF_T5_Pinwheel_4': 'Y200',
    'S3_Drops': 'Z60', 'S5_Clouds': 'Z12', 'S6_Storm': 'Z26', 'S6_Core': 'Z120', 'S6_Ring_A': 'X90', 'S6_Ring_B': 'Y130', 'O1_Flywheel': 'Z420', 'O2_Stars': 'Z110', 'O6_Cells': 'Z50'}

if kind.startswith('tower:') or kind == 'tank':
    ROLE = {'02 • Slew carriage [Z]': 'yaw', 'RT_Tilt_X': 'pitch', 'Core_Penguin_Yaw': 'yaw', 'Core_Gimbal_Pitch': 'pitch', 'B3_Flipper_Heave': 'heave', 'GF_Yaw': 'yaw', 'GF_Tilt': 'pitch', 'LW_Head': 'yaw'}
    todo = [o for o in objects if o.type == 'MESH' or o.name == 'RT_Tilt_X' or (o.type == 'EMPTY' and o.name in shows)]; done = set()
    lods = lighter() if name in ('RampTower', 'Decoy', 'Whirlpool', 'LifeguardPost', 'UrchinNursery', 'MaxVolume', 'ShirtCannon', 'Bank', 'HermitCrab', 'Signpost') else {}
    if lods:
        # Shapes to bump into. Blocks are written as points, the ramp as a mesh.
        solid = [o for o in todo if (o.get('collision') or '_Col_' in o.name) and name != 'HermitCrab']; todo = [o for o in todo if o.name in shows]
        for o in solid:
            m = world(o); pts = [m @ v.co for v in o.data.vertices]; mesh = o.get('collision') == 'mesh'
            pieces.append(dict(name=slug(o.name), module='', solid=[] if mesh else [[round(v.x * 100, 2), round(-v.y * 100, 2), round(v.z * 100, 2)] for v in pts]))
            while o.data.materials and len(o.data.materials) > 1: o.data.materials.pop()
            write_flat(slug(o.name), o, m)
    if shows: print('without a tier:', [o.name for o in todo if o.name not in shows], 'missing:', [n for n in shows if n not in [o.name for o in todo]])
    while todo:  # parents first
        o = next(o for o in todo if o.parent is None or o.parent.name in done); todo.remove(o); done.add(o.name)
        p = dict(name=slug(o.name), **place(local(o)))
        if o.parent: p['parent'] = slug(o.parent.name)
        if kind == 'tank': p['states'] = o['states'].replace(',', '')
        else:
            p['module'] = str(o.get('module', o.get('Module', '')))
            if shows: p['when'] = shows.get(o.name, [])
            if o.name in places: p['places'] = places[o.name]
            if o.name in SPIN: p['spin'] = [float(a == SPIN[o.name][0]) for a in 'XYZ']; p['speed'] = float(SPIN[o.name][1:])
            if o.name in ROLE: p['role'] = ROLE[o.name]
            spin = o.get('Spin') or (o.get('Motion', '') if o.get('Motion', '').startswith('Spin') else '')
            if spin: p['spin'] = [float(a in spin[-1]) for a in 'XYZ']; p['speed'] = {'B1': 540, 'P6': 150, 'B5': 200, 'E3': 220, 'E6': 90}.get(p['module'], 45)
        if o.type == 'MESH':
            write(p['name'], [o])
            for k, l in enumerate(lods.get(o.name, [])): write(f"{p['name']}_LOD{k + 1}", [l])
            if o.name in lods: p['lods'] = len(lods[o.name])
        pieces.append(p)
elif kind == 'weapons':
    by = {o.name: o for o in objects}
    for n in ('Wave_L', 'Wave_R'): write(n, [by[n]], by['PersonalWave'])
    for s in 'LR': write('WaveTap_' + s, [by[f'WaveTap_{s}_{k}'] for k in ('Body', 'Hot', 'Cold')], by['WaveTap_' + s])
    for n in ('Wave_L', 'Wave_R', 'WaveTap_L', 'WaveTap_R'): pieces.append(dict(name=n, **place(local(by[n]))))
elif kind == 'items':
    by = {o.name: o for o in objects}
    write('XP_Small', [by['XP_Small']]); write('XP_Large', [by['XP_Large_Star'], by['XP_Large_Orbit']], by['XP_Large'])
    pieces += [dict(name=n) for n in ('XP_Small', 'XP_Large')]
elif kind == 'snowman':
    # One of the two on the freezer's plough steps down onto the road: feet at zero, and small enough that five fit side by side.
    import bmesh
    o = next(o for o in objects if o.name == 'B4_RoadBlock'); keep, o.data = o.data, o.data.copy(); o.data.transform(world(o))
    b = bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().x < 0], context='FACES')
    low = min(v.co.z for v in b.verts); bmesh.ops.transform(b, matrix=Matrix.Scale(.62, 4) @ Matrix.Translation((-2.33, 3.25, -low)), verts=b.verts)
    size = [max(v.co[i] for v in b.verts) - min(v.co[i] for v in b.verts) for i in range(3)]; print('SNOWMAN', [round(v, 2) for v in size], len(b.faces), 'faces')
    if not (1.4 < size[0] < 2.6 and 1.6 < size[2] < 3): raise SystemExit('that is not one snowman')
    b.to_mesh(o.data); b.free(); write('Snowman', [o]); o.data = keep; pieces.append(dict(name='Snowman'))
json.dump(dict(pieces=pieces, materials=materials), open(os.path.join(out, 'pieces.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print('ROUND', name, len(pieces), 'pieces', len(materials), 'materials', len(images), 'textures')
